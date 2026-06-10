#!/usr/bin/env python3
"""P31 Step 24E: long-window refined topology activity boundary.

Step 24D classified the 24B/24C result as observable support capacity and
policy-active topology preservation, with active-null specificity unresolved.

Step 24E keeps the geometry, field, and policy stack fixed and varies only the
response horizon. It asks whether the adaptive refined support/topology object
remains materially active through a longer concentration window, and whether
target/local-specific support separates from active-null-generic support over
time.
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
OUT = ROOT / "outputs" / "p31" / "step24e-long-window-refined-topology-activity-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"
MASK_DIR = OUT / "support_masks"
DOMAIN_SIZE = 32.0


def load_step24b() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step24b_helpers_for_step24e", STEP24B_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP24B_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step24b_helpers_for_step24e"] = module
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.SOURCE_DIR = SOURCE_DIR
    module.RUN_DIR = RUN_DIR
    module.MASK_DIR = MASK_DIR
    return module


def run_adaptive_horizon_row(
    helper: Any,
    sim: Any,
    horizon: int,
    args: argparse.Namespace,
    field_path: Path,
) -> dict[str, Any]:
    row_id = f"policy_adaptive_128_l1_steps{horizon:03d}"
    output_dir = RUN_DIR / row_id
    print(f"[step24e] running {row_id}", flush=True)
    config = sim.VoxelV8Config(
        nx=int(args.base_n),
        ny=int(args.base_n),
        dx=DOMAIN_SIZE / float(args.base_n),
        dy=DOMAIN_SIZE / float(args.base_n),
        dt=float(args.dt),
        steps=int(horizon),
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
        refinement_mode="quadtree",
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
        "horizon_steps": int(horizon),
        "n": int(args.base_n),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "elapsed_seconds": elapsed,
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "support": support,
    }


def run_row_task(task: dict[str, Any]) -> tuple[int, dict[str, Any]]:
    helper = load_step24b()
    sim = helper.load_sim_v8()
    args = argparse.Namespace(**task["args"])
    horizon = int(task["horizon"])
    field_path = Path(str(task["field_path"]))
    return horizon, run_adaptive_horizon_row(helper, sim, horizon, args, field_path)


def branch_clean(row: dict[str, Any]) -> bool:
    final = row["support"]["final"]
    limiter = row["support"]["limiter"]
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["face_antisymmetry_error"]) <= 1.0e-12
        and float(limiter["global_flux_limited_fraction_max"]) <= 0.20
        and float(limiter["global_max_outflow_fraction_max"]) <= 1.50
    )


def compact_row(row: dict[str, Any]) -> dict[str, Any]:
    support = row["support"]
    final = support["final"]
    parts = support["global_parts"]
    margins = support["target_margins"]
    regions = support["regions"]
    target = regions["target_west"]
    east = regions["active_null_east"]
    north = regions["active_null_north"]
    return {
        "row_id": row["row_id"],
        "horizon_steps": int(row["horizon_steps"]),
        "elapsed_seconds": float(row["elapsed_seconds"]),
        "leaf_count": int(final["leaf_count"]),
        "face_count": int(final["face_count"]),
        "q_e_rel_error": float(final["q_e_rel_error"]),
        "limiter_fraction_max": float(support["limiter"]["global_flux_limited_fraction_max"]),
        "max_outflow_fraction_max": float(support["limiter"]["global_max_outflow_fraction_max"]),
        "split_event_count": int(final.get("split_event_count", 0)),
        "refinement_event_count": int(final["refinement_event_count"]),
        "refined_child_active_leaf_count": int(final["refined_child_active_leaf_count"]),
        "refined_child_flux_authority_total": float(final["refined_child_flux_authority_total"]),
        "active_leaf_count": int(final["omega_h_active_leaf_count"]),
        "active_component_count": int(final["omega_h_component_count"]),
        "top_1pct_q_e_fraction": float(final["top_1pct_q_e_fraction"]),
        "topology_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0))
        + int(final.get("topology_split_boundary_face_count", 0)),
        "topology_owner_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0)),
        "topology_split_boundary_face_count": int(final.get("topology_split_boundary_face_count", 0)),
        "topology_boundary_tension_l1": float(final.get("topology_boundary_tension_l1", 0.0)),
        "topology_readback_tension_signal_l1": float(final.get("topology_readback_tension_signal_l1", 0.0)),
        "topology_tensor_norm_max": float(final.get("topology_tensor_norm_max", 0.0)),
        "topology_boundary_actual_flux_l1": float(final.get("topology_boundary_actual_flux_l1", 0.0)),
        "active_area_fraction": float(parts["active_support"]["area_fraction"]),
        "active_flux_fraction": float(parts["active_support"]["flux_fraction"]),
        "body_flux_fraction": float(parts["body_top10_minus_peak"]["flux_fraction"]),
        "body_q_fraction": float(parts["body_top10_minus_peak"]["q_fraction"]),
        "peak_q_fraction": float(parts["peak_top01"]["q_fraction"]),
        "ghost_flux_fraction": float(parts["low_c_metric_ghost"]["flux_fraction"]),
        "ghost_q_fraction": float(parts["low_c_metric_ghost"]["q_fraction"]),
        "refined_area_fraction": float(parts["refined_support"]["area_fraction"]),
        "refined_flux_fraction": float(parts["refined_support"]["flux_fraction"]),
        "refined_active_area_coverage": float(parts["refined_support"]["active_area_coverage"]),
        "target_minus_max_null_flux": float(margins["target_minus_max_active_null_flux_fraction"]),
        "target_minus_max_null_q": float(margins["target_minus_max_active_null_q_fraction"]),
        "target_minus_max_null_active": float(margins["target_minus_max_active_null_active_coverage"]),
        "target_minus_max_null_refined": float(margins["target_minus_max_active_null_refined_coverage"]),
        "target_refined_coverage": float(target["refined_area_coverage"]),
        "east_null_refined_coverage": float(east["refined_area_coverage"]),
        "north_null_refined_coverage": float(north["refined_area_coverage"]),
        "target_active_coverage": float(target["active_area_coverage"]),
        "east_null_active_coverage": float(east["active_area_coverage"]),
        "north_null_active_coverage": float(north["active_area_coverage"]),
        "target_flux_fraction": float(target["flux_fraction"]),
        "east_null_flux_fraction": float(east["flux_fraction"]),
        "north_null_flux_fraction": float(north["flux_fraction"]),
    }


def monotonic_nonincreasing(values: list[float], tolerance: float = 1.0e-9) -> bool:
    return all(values[idx + 1] <= values[idx] + tolerance for idx in range(len(values) - 1))


def monotonic_nondecreasing(values: list[float], tolerance: float = 1.0e-9) -> bool:
    return all(values[idx + 1] + tolerance >= values[idx] for idx in range(len(values) - 1))


def classify(rows: dict[int, dict[str, Any]]) -> tuple[str, dict[str, Any], str, dict[str, Any]]:
    compact = [compact_row(rows[horizon]) for horizon in sorted(rows)]
    late = compact[-1]
    all_clean = all(branch_clean(row) for row in rows.values())
    all_policy_active = all(
        item["split_event_count"] >= 1
        and item["topology_boundary_face_count"] > 0
        and item["topology_readback_tension_signal_l1"] > 0.0
        and item["topology_tensor_norm_max"] > 0.0
        for item in compact
    )
    refined_material_all = all(
        item["refined_area_fraction"] > 0.0
        and item["refined_flux_fraction"] >= 0.25
        and item["refined_active_area_coverage"] >= 0.50
        for item in compact
    )
    topology_flux_material_late = late["topology_boundary_actual_flux_l1"] > 0.0
    target_specific_late = (
        late["target_minus_max_null_flux"] > 0.01
        and late["target_minus_max_null_active"] > 0.0
        and late["target_minus_max_null_refined"] > 0.05
    )
    refined_target_local_late = late["target_minus_max_null_refined"] > 0.05
    active_null_blocker_late = late["target_minus_max_null_active"] <= 0.0
    refined_flux_values = [item["refined_flux_fraction"] for item in compact]
    active_area_values = [item["active_area_fraction"] for item in compact]
    peak_q_values = [item["peak_q_fraction"] for item in compact]
    concentration_pressure_visible = monotonic_nondecreasing(peak_q_values) or monotonic_nonincreasing(
        active_area_values
    )
    refined_flux_persists = min(refined_flux_values) >= 0.25
    if not all_clean:
        classification = "step24e_long_window_invalid_mass_or_limiter"
        interpretation = "At least one horizon failed the clean Q_E/limiter gate."
    elif all_policy_active and refined_material_all and target_specific_late:
        classification = "step24e_long_window_target_specific_refined_topology_activity_candidate"
        interpretation = (
            "Refined support and topology remain active through the horizon ladder, and the late row separates the "
            "target from active nulls on flux, active coverage, and refined coverage."
        )
    elif all_policy_active and refined_material_all and refined_target_local_late and active_null_blocker_late:
        classification = "step24e_long_window_refined_topology_activity_persists_active_null_specificity_unresolved"
        interpretation = (
            "Refined support and topology remain materially active through the longer window, and target refined "
            "coverage remains stronger than active nulls, but active support coverage is still not target-specific."
        )
    elif all_policy_active and refined_material_all:
        classification = "step24e_long_window_refined_topology_activity_persists_generic_support"
        interpretation = (
            "Refined support and topology remain active, but the region relation is active-null-generic rather than "
            "target/local-specific."
        )
    elif all_policy_active:
        classification = "step24e_long_window_topology_policy_active_refined_support_not_persistent"
        interpretation = "The topology/readback policy remains active, but refined support does not stay materially active."
    else:
        classification = "step24e_long_window_policy_or_topology_activity_incomplete"
        interpretation = "The long-window run did not keep the declared topology/readback policy surface active."
    checks = {
        "all_rows_clean": all_clean,
        "all_policy_active": all_policy_active,
        "refined_material_all_horizons": refined_material_all,
        "refined_flux_persists_above_threshold": refined_flux_persists,
        "topology_flux_material_late": topology_flux_material_late,
        "target_specific_late": target_specific_late,
        "refined_target_local_late": refined_target_local_late,
        "active_null_blocker_late": active_null_blocker_late,
        "concentration_pressure_visible": concentration_pressure_visible,
        "refined_flux_fraction_min": float(min(refined_flux_values)),
        "refined_flux_fraction_max": float(max(refined_flux_values)),
        "active_area_fraction_min": float(min(active_area_values)),
        "active_area_fraction_max": float(max(active_area_values)),
        "peak_q_fraction_min": float(min(peak_q_values)),
        "peak_q_fraction_max": float(max(peak_q_values)),
    }
    trajectory = {
        "horizons": [item["horizon_steps"] for item in compact],
        "refined_flux_fraction": refined_flux_values,
        "refined_area_fraction": [item["refined_area_fraction"] for item in compact],
        "target_minus_max_null_flux": [item["target_minus_max_null_flux"] for item in compact],
        "target_minus_max_null_active": [item["target_minus_max_null_active"] for item in compact],
        "target_minus_max_null_refined": [item["target_minus_max_null_refined"] for item in compact],
        "topology_readback_tension_signal_l1": [item["topology_readback_tension_signal_l1"] for item in compact],
        "topology_tensor_norm_max": [item["topology_tensor_norm_max"] for item in compact],
        "topology_boundary_actual_flux_l1": [item["topology_boundary_actual_flux_l1"] for item in compact],
        "active_area_fraction": active_area_values,
        "peak_q_fraction": peak_q_values,
        "ghost_flux_fraction": [item["ghost_flux_fraction"] for item in compact],
        "body_flux_fraction": [item["body_flux_fraction"] for item in compact],
    }
    return classification, checks, interpretation, {"compact_rows": compact, "trajectory": trajectory}


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24E - Long-Window Refined Topology Activity",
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
        "Trajectory:",
        "",
        "```json",
        json.dumps(summary["trajectory"], indent=2, sort_keys=True),
        "```",
        "",
        "Compact rows:",
        "",
    ]
    for item in summary["compact_rows"]:
        lines.extend(
            [
                f"## {item['row_id']}",
                "",
                "```text",
                f"horizon_steps: {item['horizon_steps']}",
                f"q_e_rel_error: {item['q_e_rel_error']}",
                f"limiter_fraction_max: {item['limiter_fraction_max']}",
                f"max_outflow_fraction_max: {item['max_outflow_fraction_max']}",
                f"leaf_count: {item['leaf_count']}",
                f"refinement_event_count: {item['refinement_event_count']}",
                f"split_event_count: {item['split_event_count']}",
                f"topology_boundary_face_count: {item['topology_boundary_face_count']}",
                f"topology_readback_tension_signal_l1: {item['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {item['topology_tensor_norm_max']}",
                f"topology_boundary_actual_flux_l1: {item['topology_boundary_actual_flux_l1']}",
                f"active_area_fraction: {item['active_area_fraction']}",
                f"peak_q_fraction: {item['peak_q_fraction']}",
                f"body_flux_fraction: {item['body_flux_fraction']}",
                f"ghost_flux_fraction: {item['ghost_flux_fraction']}",
                f"refined_area_fraction: {item['refined_area_fraction']}",
                f"refined_flux_fraction: {item['refined_flux_fraction']}",
                f"refined_active_area_coverage: {item['refined_active_area_coverage']}",
                f"target_minus_max_null_flux: {item['target_minus_max_null_flux']}",
                f"target_minus_max_null_active: {item['target_minus_max_null_active']}",
                f"target_minus_max_null_refined: {item['target_minus_max_null_refined']}",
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
    parser.add_argument("--eval-n", type=int, default=256)
    parser.add_argument("--horizons", type=int, nargs="+", default=[16, 32, 48])
    parser.add_argument("--dt", type=float, default=0.0015)
    parser.add_argument("--core-mobility", type=float, default=0.20)
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.995)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=64)
    parser.add_argument("--snapshot-interval", type=int, default=8)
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
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    horizons = sorted({int(horizon) for horizon in args.horizons})
    helper = load_step24b()
    field_paths = helper.build_source_fields(int(args.base_n), int(args.base_n))
    field_path = field_paths[int(args.base_n)]
    arg_payload = vars(args).copy()
    tasks = [{"horizon": horizon, "args": arg_payload, "field_path": str(field_path)} for horizon in horizons]
    worker_count = max(1, min(int(args.max_workers), len(tasks)))
    rows: dict[int, dict[str, Any]] = {}
    if worker_count == 1:
        for task in tasks:
            horizon, row = run_row_task(task)
            rows[horizon] = row
    else:
        with ProcessPoolExecutor(max_workers=worker_count) as executor:
            futures = [executor.submit(run_row_task, task) for task in tasks]
            for future in as_completed(futures):
                horizon, row = future.result()
                rows[horizon] = row
    classification, checks, interpretation, derived = classify(rows)
    summary = {
        "schema_id": "p31_step24e_long_window_refined_topology_activity_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24e_long_window_refined_topology_activity.py",
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "design_contract": {
            "question": (
                "Does the 24C adaptive refined support/topology object remain active through a longer concentration "
                "window, and does target/local support separate from active-null-generic support over time?"
            ),
            "method": "same geometry and policy stack; horizon ladder only; no geometry/gain parameter search",
            "horizons": horizons,
            "base_n": int(args.base_n),
            "eval_n": int(args.eval_n),
            "dt": float(args.dt),
            "max_workers": int(args.max_workers),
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
        },
        "checks": checks,
        "compact_rows": derived["compact_rows"],
        "trajectory": derived["trajectory"],
        "rows": {str(horizon): rows[horizon] for horizon in sorted(rows)},
        "interpretation": interpretation,
        "claim_ceiling": (
            "CPU/reference v8 horizon-ladder evidence only. Supports persistence or loss of refined support/topology "
            "activity under the declared 24C policy stack and may identify a single-fixture target-specific candidate. "
            "Does not prove fixed-dx material limitation, native topology memory, replicated target-specific preservation, "
            "abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "Because the late horizon becomes target-specific in this single adaptive policy fixture, the next step should "
            "run matched horizon controls or replication, not tune the same geometry: check whether fixed/no-policy or "
            "fresh-seed rows reproduce, weaken, or erase the target-specific late relation."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
