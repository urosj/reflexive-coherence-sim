#!/usr/bin/env python3
"""P31 Step 24C: v8 policy-enabled support-ecology comparison.

Step 24B compared fixed/adaptive support ecology with split and topology
policies off. Step 24C reruns the same comparison with the v7-derived topology
policy stack enabled: execute split, daughter-local split coupling, topology
permeability, topology tension readback, and topology metric tensor coupling.

This asks whether the full declared topology/readback bridge changes the
support-ecology classification. It remains policy-enabled evidence, not native
topology memory.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP24B_PATH = ROOT / "experiments" / "scripts" / "p31_run_step24b_v8_high_res_support_ecology_comparison.py"
OUT = ROOT / "outputs" / "p31" / "step24c-v8-policy-enabled-support-ecology-comparison-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"
MASK_DIR = OUT / "support_masks"
DOMAIN_SIZE = 32.0


def load_step24b() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step24b_helpers_for_step24c", STEP24B_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP24B_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step24b_helpers_for_step24c"] = module
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.SOURCE_DIR = SOURCE_DIR
    module.RUN_DIR = RUN_DIR
    module.MASK_DIR = MASK_DIR
    return module


def run_policy_row(
    helper: Any,
    sim: Any,
    row_id: str,
    n: int,
    field_path: Path,
    refinement_mode: str,
    args: argparse.Namespace,
) -> dict[str, Any]:
    output_dir = RUN_DIR / row_id
    print(f"[step24c] running {row_id}", flush=True)
    config = sim.VoxelV8Config(
        nx=n,
        ny=n,
        dx=DOMAIN_SIZE / float(n),
        dy=DOMAIN_SIZE / float(n),
        dt=float(args.dt),
        steps=int(args.steps),
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        projection_mode="off",
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=float(args.core_mobility),
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode=refinement_mode,
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=float(args.refinement_threshold_quantile),
        refinement_max_events_per_step=int(args.refinement_max_events_per_step),
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="execute",
        split_start_step=int(args.split_start_step),
        split_max_events=1,
        split_support_quantile=float(args.split_support_quantile),
        split_min_leaf_count=int(args.split_min_leaf_count),
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=float(args.split_coupling_owner_threshold_quantile),
        split_coupling_background_events_per_step=0,
        topology_coupling_mode="permeability_v1",
        topology_owner_boundary_permeability=float(args.topology_permeability),
        topology_split_boundary_permeability=float(args.topology_permeability),
        topology_coarse_fine_permeability=1.0,
        topology_readback_mode="tension_v1",
        topology_readback_tension_weight=float(args.topology_readback_tension_weight),
        topology_metric_mode="tension_tensor_v1",
        topology_metric_tensor_weight=float(args.topology_metric_tensor_weight),
        snapshot_interval=max(1, int(args.snapshot_interval)),
    )
    start = time.perf_counter()
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    elapsed = time.perf_counter() - start
    support = helper.row_support_ecology(output_dir, row_id, int(args.eval_n))
    return {
        "row_id": row_id,
        "branch": row_id,
        "n": n,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "elapsed_seconds": elapsed,
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "support": support,
    }


def run_row_task(task: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    helper = load_step24b()
    sim = helper.load_sim_v8()
    args = argparse.Namespace(**task["args"])
    key = str(task["key"])
    row = run_policy_row(
        helper,
        sim,
        str(task["row_id"]),
        int(task["n"]),
        Path(task["field_path"]),
        str(task["refinement_mode"]),
        args,
    )
    return key, row


def branch_clean(row: dict[str, Any]) -> bool:
    final = row["support"]["final"]
    limiter = row["support"]["limiter"]
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["face_antisymmetry_error"]) <= 1.0e-12
        and float(limiter["global_flux_limited_fraction_max"]) <= 0.20
        and float(limiter["global_max_outflow_fraction_max"]) <= 1.50
    )


def classify(rows: dict[str, dict[str, Any]], comparisons: dict[str, dict[str, float]]) -> tuple[str, dict[str, Any], str]:
    adaptive = rows["policy_adaptive_128_l1"]
    fixed128 = rows["policy_fixed_128"]
    all_clean = all(branch_clean(row) for row in rows.values())
    all_split = all(int(row["support"]["final"]["split_event_count"]) >= 1 for row in rows.values())
    all_topology_boundary = all(
        int(row["support"]["final"]["topology_owner_boundary_face_count"])
        + int(row["support"]["final"]["topology_split_boundary_face_count"])
        > 0
        for row in rows.values()
    )
    all_readback_signal = all(
        float(row["support"]["final"]["topology_readback_tension_signal_l1"]) > 0.0 for row in rows.values()
    )
    all_metric_signal = all(float(row["support"]["final"]["topology_tensor_norm_max"]) > 0.0 for row in rows.values())
    adaptive_final = adaptive["support"]["final"]
    adaptive_refined = (
        int(adaptive_final["refinement_event_count"]) > 0
        and int(adaptive_final["leaf_count"]) > int(fixed128["support"]["final"]["leaf_count"])
        and adaptive["support"]["global_parts"]["refined_support"]["flux_fraction"] > 0.0
    )
    coarse_mask_diff = (
        comparisons["adaptive_vs_fixed128"]["active_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed128"]["body_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed128"]["flux_density_l1_mean"] > 1.0e-4
    )
    fine_mask_diff = (
        comparisons["adaptive_vs_fixed256"]["active_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed256"]["body_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed256"]["flux_density_l1_mean"] > 1.0e-4
    )
    adaptive_margin = adaptive["support"]["target_margins"]
    fixed128_margin = fixed128["support"]["target_margins"]
    specificity_shift = any(
        abs(float(adaptive_margin[key]) - float(fixed128_margin[key])) >= 0.01
        for key in (
            "target_minus_max_active_null_flux_fraction",
            "target_minus_max_active_null_q_fraction",
            "target_minus_max_active_null_active_coverage",
            "target_minus_max_active_null_refined_coverage",
        )
    )
    target_specific = (
        adaptive_margin["target_minus_max_active_null_flux_fraction"] > 0.01
        and adaptive_margin["target_minus_max_active_null_active_coverage"] > 0.0
    )
    policy_active = all_split and all_topology_boundary and all_readback_signal and all_metric_signal
    if not all_clean:
        classification = "step24c_policy_enabled_support_ecology_invalid_limiter_or_mass"
        interpretation = "At least one policy-enabled branch failed the clean mass/limiter gate."
    elif not policy_active:
        classification = "step24c_policy_enabled_surface_incomplete_readback_or_metric_absent"
        interpretation = (
            "The policy-enabled run did not activate the full split/topology/readback/metric surface in every branch."
        )
    elif adaptive_refined and coarse_mask_diff and fine_mask_diff and target_specific:
        classification = "step24c_policy_enabled_target_specific_support_ecology_candidate"
        interpretation = (
            "The full policy stack is active, adaptive support differs from both fixed controls, and target margins beat "
            "active nulls. This is still policy-enabled evidence, not native topology memory."
        )
    elif adaptive_refined and coarse_mask_diff and fine_mask_diff:
        classification = "step24c_policy_enabled_support_ecology_difference_fixed_dx_unresolved"
        interpretation = (
            "The full policy stack is active and adaptive support differs from both fixed controls, but the result is not "
            "target-specific against active nulls."
        )
    elif adaptive_refined and coarse_mask_diff:
        classification = "step24c_policy_enabled_adaptive_differs_from_fixed128_but_not_fixed256"
        interpretation = "The policy-enabled adaptive row differs from fixed 128 but not from fixed 256."
    elif adaptive_refined:
        classification = "step24c_policy_enabled_refinement_without_material_support_mask_difference"
        interpretation = "The policy stack is active, but adaptive refinement does not materially change support masks."
    else:
        classification = "step24c_policy_enabled_no_adaptive_support_ecology_difference"
        interpretation = "The policy stack did not produce an adaptive support-ecology difference in this slice."
    checks = {
        "all_branches_clean": all_clean,
        "all_split_executed": all_split,
        "all_topology_boundary_present": all_topology_boundary,
        "all_topology_readback_signal_present": all_readback_signal,
        "all_topology_metric_signal_present": all_metric_signal,
        "policy_active": policy_active,
        "adaptive_refined": adaptive_refined,
        "coarse_mask_diff": coarse_mask_diff,
        "fine_mask_diff": fine_mask_diff,
        "specificity_shift_vs_fixed128": specificity_shift,
        "adaptive_target_specific_margin_positive": target_specific,
    }
    return classification, checks, interpretation


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24C - v8 Policy-Enabled Support Ecology Comparison",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Mask comparisons:",
        "",
        "```json",
        json.dumps(summary["comparisons"], indent=2, sort_keys=True),
        "```",
        "",
        "Branch summaries:",
        "",
    ]
    for branch, row in summary["rows"].items():
        final = row["support"]["final"]
        margins = row["support"]["target_margins"]
        parts = row["support"]["global_parts"]
        lines.extend(
            [
                f"## {branch}",
                "",
                "```text",
                f"leaf_count: {final['leaf_count']}",
                f"face_count: {final['face_count']}",
                f"q_e_rel_error: {final['q_e_rel_error']}",
                f"flux_limited_fraction_global_max: {row['support']['limiter']['global_flux_limited_fraction_max']}",
                f"split_event_count: {final['split_event_count']}",
                f"topology_boundary_face_count: {final['topology_owner_boundary_face_count'] + final['topology_split_boundary_face_count']}",
                f"topology_owner_boundary_face_count: {final['topology_owner_boundary_face_count']}",
                f"topology_split_boundary_face_count: {final['topology_split_boundary_face_count']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"refinement_event_count: {final['refinement_event_count']}",
                f"active_area_fraction: {parts['active_support']['area_fraction']}",
                f"active_flux_fraction: {parts['active_support']['flux_fraction']}",
                f"peak_q_fraction: {parts['peak_top01']['q_fraction']}",
                f"body_flux_fraction: {parts['body_top10_minus_peak']['flux_fraction']}",
                f"refined_area_fraction: {parts['refined_support']['area_fraction']}",
                f"refined_flux_fraction: {parts['refined_support']['flux_fraction']}",
                f"target_minus_max_null_flux: {margins['target_minus_max_active_null_flux_fraction']}",
                f"target_minus_max_null_active: {margins['target_minus_max_active_null_active_coverage']}",
                f"target_minus_max_null_refined: {margins['target_minus_max_active_null_refined_coverage']}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Claim ceiling:",
            "",
            "```text",
            summary["claim_ceiling"],
            "```",
            "",
            "Next step:",
            "",
            "```text",
            summary["next_step"],
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-n", type=int, default=128)
    parser.add_argument("--fine-n", type=int, default=256)
    parser.add_argument("--eval-n", type=int, default=256)
    parser.add_argument("--steps", type=int, default=16)
    parser.add_argument("--dt", type=float, default=0.0015)
    parser.add_argument("--core-mobility", type=float, default=0.20)
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.995)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=64)
    parser.add_argument("--snapshot-interval", type=int, default=4)
    parser.add_argument("--split-start-step", type=int, default=4)
    parser.add_argument("--split-support-quantile", type=float, default=0.65)
    parser.add_argument("--split-min-leaf-count", type=int, default=8)
    parser.add_argument("--split-coupling-owner-threshold-quantile", type=float, default=0.0)
    parser.add_argument("--topology-permeability", type=float, default=0.25)
    parser.add_argument("--topology-readback-tension-weight", type=float, default=50.0)
    parser.add_argument("--topology-metric-tensor-weight", type=float, default=0.01)
    parser.add_argument("--max-workers", type=int, default=8)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    helper = load_step24b()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = helper.build_source_fields(int(args.base_n), int(args.fine_n))
    arg_payload = vars(args).copy()
    tasks = [
        {
            "key": "policy_fixed_128",
            "row_id": "policy_fixed_128",
            "n": int(args.base_n),
            "field_path": str(field_paths[int(args.base_n)]),
            "refinement_mode": "off",
            "args": arg_payload,
        },
        {
            "key": "policy_adaptive_128_l1",
            "row_id": "policy_adaptive_128_l1",
            "n": int(args.base_n),
            "field_path": str(field_paths[int(args.base_n)]),
            "refinement_mode": "quadtree",
            "args": arg_payload,
        },
        {
            "key": "policy_fixed_256",
            "row_id": "policy_fixed_256",
            "n": int(args.fine_n),
            "field_path": str(field_paths[int(args.fine_n)]),
            "refinement_mode": "off",
            "args": arg_payload,
        },
    ]
    worker_count = max(1, min(int(args.max_workers), len(tasks)))
    rows: dict[str, dict[str, Any]] = {}
    if worker_count == 1:
        for task in tasks:
            key, row = run_row_task(task)
            rows[key] = row
    else:
        with ProcessPoolExecutor(max_workers=worker_count) as executor:
            futures = [executor.submit(run_row_task, task) for task in tasks]
            for future in as_completed(futures):
                key, row = future.result()
                rows[key] = row
    comparisons = {
        "adaptive_vs_fixed128": helper.compare_masks(rows["policy_adaptive_128_l1"], rows["policy_fixed_128"]),
        "adaptive_vs_fixed256": helper.compare_masks(rows["policy_adaptive_128_l1"], rows["policy_fixed_256"]),
        "fixed256_vs_fixed128": helper.compare_masks(rows["policy_fixed_256"], rows["policy_fixed_128"]),
    }
    classification, checks, interpretation = classify(rows, comparisons)
    summary = {
        "schema_id": "p31_step24c_v8_policy_enabled_support_ecology_comparison_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24c_v8_policy_enabled_support_ecology_comparison.py",
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "design_contract": {
            "question": (
                "Does the v7-derived split/topology/readback/metric policy stack change the high-resolution "
                "fixed/adaptive/fine support-ecology comparison?"
            ),
            "base_n": int(args.base_n),
            "fine_n": int(args.fine_n),
            "eval_n": int(args.eval_n),
            "steps": int(args.steps),
            "dt": float(args.dt),
            "max_workers": int(args.max_workers),
            "execution_model": "row_parallel_process_pool_for_independent_branches",
            "policy_stack": {
                "split_mode": "execute",
                "split_coupling_mode": "daughter_local_refinement_v1",
                "topology_coupling_mode": "permeability_v1",
                "topology_permeability": float(args.topology_permeability),
                "topology_readback_mode": "tension_v1",
                "topology_readback_tension_weight": float(args.topology_readback_tension_weight),
                "topology_metric_mode": "tension_tensor_v1",
                "topology_metric_tensor_weight": float(args.topology_metric_tensor_weight),
            },
            "branches": list(rows),
            "region_specs": helper.REGION_SPECS,
        },
        "checks": checks,
        "comparisons": comparisons,
        "rows": rows,
        "interpretation": interpretation,
        "claim_ceiling": (
            "CPU/reference v8 policy-enabled support-ecology comparison only. The topology/readback/metric "
            "surface is explicitly declared. This does not prove native topology memory, fixed-dx material "
            "limitation, abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "Step 24D should classify 24B and 24C together against P30 evidence: evolved-area ambiguity, "
            "active-null specificity, peak/body/ghost support, and whether voxel support preserves support area "
            "or topology patterns better than fixed-grid P30 runs."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
