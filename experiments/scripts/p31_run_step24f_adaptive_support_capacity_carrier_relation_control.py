#!/usr/bin/env python3
"""P31 Step 24F: adaptive support-capacity carrier relation control.

Step 24E found a single-fixture late target-specific refined-topology activity
candidate in the adaptive policy row. Step 24F asks the sharper P31 substrate
question:

Does adaptive local dx / support capacity change the carrier relation compared
with matched fixed dx controls?

This is a control comparison, not a tuning pass. It keeps the source field,
policy family, and horizons fixed, reuses existing endpoints where available,
and runs only missing matched controls.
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
OUT = ROOT / "outputs" / "p31" / "step24f-adaptive-support-capacity-carrier-relation-control-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"
MASK_DIR = OUT / "support_masks"
DOMAIN_SIZE = 32.0

STEP24B_SUMMARY = ROOT / "outputs" / "p31" / "step24b-v8-high-res-support-ecology-comparison-v1" / "summary.json"
STEP24C_SUMMARY = ROOT / "outputs" / "p31" / "step24c-v8-policy-enabled-support-ecology-comparison-v1" / "summary.json"
STEP24E_SUMMARY = ROOT / "outputs" / "p31" / "step24e-long-window-refined-topology-activity-v1" / "summary.json"

BRANCHES = {
    "adaptive_policy": {
        "n_key": "base",
        "refinement_mode": "quadtree",
        "policy_enabled": True,
        "description": "adaptive 128x128 base + one-level quadtree + full 24C policy stack",
    },
    "adaptive_no_policy": {
        "n_key": "base",
        "refinement_mode": "quadtree",
        "policy_enabled": False,
        "description": "adaptive 128x128 base + one-level quadtree, no split/topology/readback policy",
    },
    "fixed128_policy": {
        "n_key": "base",
        "refinement_mode": "off",
        "policy_enabled": True,
        "description": "fixed 128x128 dx control + full 24C policy stack",
    },
    "fixed256_policy": {
        "n_key": "fine",
        "refinement_mode": "off",
        "policy_enabled": True,
        "description": "fixed 256x256 dx control + full 24C policy stack",
    },
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_step24b() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step24b_helpers_for_step24f", STEP24B_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP24B_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step24b_helpers_for_step24f"] = module
    spec.loader.exec_module(module)
    module.OUT = OUT
    module.SOURCE_DIR = SOURCE_DIR
    module.RUN_DIR = RUN_DIR
    module.MASK_DIR = MASK_DIR
    return module


def copied_row(row: dict[str, Any], branch_family: str, horizon: int, reuse_source: str) -> dict[str, Any]:
    item = json.loads(json.dumps(row))
    item["branch_family"] = branch_family
    item["horizon_steps"] = int(horizon)
    item["reuse_source"] = reuse_source
    return item


def reusable_existing_rows(horizons: list[int]) -> dict[str, dict[int, dict[str, Any]]]:
    rows: dict[str, dict[int, dict[str, Any]]] = {branch: {} for branch in BRANCHES}
    if STEP24E_SUMMARY.exists():
        step24e = load_json(STEP24E_SUMMARY)
        for horizon_key, row in step24e.get("rows", {}).items():
            horizon = int(horizon_key)
            if horizon in horizons:
                rows["adaptive_policy"][horizon] = copied_row(
                    row,
                    "adaptive_policy",
                    horizon,
                    str(STEP24E_SUMMARY.relative_to(ROOT)),
                )
    if 16 in horizons and STEP24C_SUMMARY.exists():
        step24c = load_json(STEP24C_SUMMARY)
        if "policy_fixed_128" in step24c.get("rows", {}):
            rows["fixed128_policy"][16] = copied_row(
                step24c["rows"]["policy_fixed_128"],
                "fixed128_policy",
                16,
                str(STEP24C_SUMMARY.relative_to(ROOT)),
            )
        if "policy_fixed_256" in step24c.get("rows", {}):
            rows["fixed256_policy"][16] = copied_row(
                step24c["rows"]["policy_fixed_256"],
                "fixed256_policy",
                16,
                str(STEP24C_SUMMARY.relative_to(ROOT)),
            )
    if 16 in horizons and STEP24B_SUMMARY.exists():
        step24b = load_json(STEP24B_SUMMARY)
        if "adaptive_128_l1" in step24b.get("rows", {}):
            rows["adaptive_no_policy"][16] = copied_row(
                step24b["rows"]["adaptive_128_l1"],
                "adaptive_no_policy",
                16,
                str(STEP24B_SUMMARY.relative_to(ROOT)),
            )
    return rows


def run_control_row(
    helper: Any,
    sim: Any,
    branch_family: str,
    horizon: int,
    args: argparse.Namespace,
    field_path: Path,
) -> dict[str, Any]:
    branch = BRANCHES[branch_family]
    n = int(args.base_n if branch["n_key"] == "base" else args.fine_n)
    row_id = f"{branch_family}_steps{horizon:03d}"
    output_dir = RUN_DIR / row_id
    policy_enabled = bool(branch["policy_enabled"])
    print(f"[step24f] running {row_id}", flush=True)
    config = sim.VoxelV8Config(
        nx=n,
        ny=n,
        dx=DOMAIN_SIZE / float(n),
        dy=DOMAIN_SIZE / float(n),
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
        refinement_mode=str(branch["refinement_mode"]),
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=float(args.refinement_threshold_quantile),
        refinement_max_events_per_step=int(args.refinement_max_events_per_step),
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="execute" if policy_enabled else "off",
        split_start_step=int(args.split_start_step),
        split_max_events=1,
        split_support_quantile=float(args.split_support_quantile),
        split_min_leaf_count=int(args.split_min_leaf_count),
        split_freeze_refinement_after_execute=False if policy_enabled else True,
        split_coupling_mode="daughter_local_refinement_v1" if policy_enabled else "off",
        split_coupling_owner_threshold_quantile=float(args.split_coupling_owner_threshold_quantile),
        split_coupling_background_events_per_step=0,
        topology_coupling_mode="permeability_v1" if policy_enabled else "off",
        topology_owner_boundary_permeability=float(args.topology_permeability),
        topology_split_boundary_permeability=float(args.topology_permeability),
        topology_coarse_fine_permeability=1.0,
        topology_readback_mode="tension_v1" if policy_enabled else "off",
        topology_readback_tension_weight=float(args.topology_readback_tension_weight),
        topology_metric_mode="tension_tensor_v1" if policy_enabled else "off",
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
        "branch_family": branch_family,
        "horizon_steps": int(horizon),
        "n": n,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "elapsed_seconds": elapsed,
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "support": support,
    }


def run_row_task(task: dict[str, Any]) -> tuple[str, int, dict[str, Any]]:
    helper = load_step24b()
    sim = helper.load_sim_v8()
    args = argparse.Namespace(**task["args"])
    branch_family = str(task["branch_family"])
    horizon = int(task["horizon"])
    field_path = Path(str(task["field_path"]))
    row = run_control_row(helper, sim, branch_family, horizon, args, field_path)
    return branch_family, horizon, row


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
        "branch_family": row["branch_family"],
        "horizon_steps": int(row["horizon_steps"]),
        "reuse_source": row.get("reuse_source"),
        "elapsed_seconds": float(row.get("elapsed_seconds", 0.0)),
        "leaf_count": int(final["leaf_count"]),
        "face_count": int(final["face_count"]),
        "q_e_rel_error": float(final["q_e_rel_error"]),
        "limiter_fraction_max": float(support["limiter"]["global_flux_limited_fraction_max"]),
        "max_outflow_fraction_max": float(support["limiter"]["global_max_outflow_fraction_max"]),
        "split_event_count": int(final.get("split_event_count", 0)),
        "refinement_event_count": int(final["refinement_event_count"]),
        "active_leaf_count": int(final["omega_h_active_leaf_count"]),
        "active_component_count": int(final["omega_h_component_count"]),
        "top_1pct_q_e_fraction": float(final["top_1pct_q_e_fraction"]),
        "topology_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0))
        + int(final.get("topology_split_boundary_face_count", 0)),
        "topology_owner_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0)),
        "topology_split_boundary_face_count": int(final.get("topology_split_boundary_face_count", 0)),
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
        "target_flux_fraction": float(target["flux_fraction"]),
        "east_null_flux_fraction": float(east["flux_fraction"]),
        "north_null_flux_fraction": float(north["flux_fraction"]),
        "target_active_coverage": float(target["active_area_coverage"]),
        "east_null_active_coverage": float(east["active_area_coverage"]),
        "north_null_active_coverage": float(north["active_area_coverage"]),
        "target_refined_coverage": float(target["refined_area_coverage"]),
        "east_null_refined_coverage": float(east["refined_area_coverage"]),
        "north_null_refined_coverage": float(north["refined_area_coverage"]),
    }


def flux_active_target_specific(row: dict[str, Any]) -> bool:
    return row["target_minus_max_null_flux"] > 0.01 and row["target_minus_max_null_active"] > 0.0


def refined_target_specific(row: dict[str, Any]) -> bool:
    return row["target_minus_max_null_refined"] > 0.05 and row["refined_area_fraction"] > 0.0


def material_refined_support(row: dict[str, Any]) -> bool:
    return row["refined_area_fraction"] > 0.0 and row["refined_flux_fraction"] >= 0.25


def classify(rows_by_branch: dict[str, dict[int, dict[str, Any]]], horizons: list[int]) -> tuple[str, dict[str, Any], str, dict[str, Any]]:
    compact_by_branch = {
        branch: [compact_row(rows_by_branch[branch][h]) for h in horizons] for branch in BRANCHES
    }
    late_horizon = max(horizons)
    late = {branch: compact_row(rows_by_branch[branch][late_horizon]) for branch in BRANCHES}
    all_clean = all(branch_clean(row) for branch_rows in rows_by_branch.values() for row in branch_rows.values())
    complete = all(all(horizon in rows_by_branch[branch] for horizon in horizons) for branch in BRANCHES)
    late_target_specific = {branch: flux_active_target_specific(row) for branch, row in late.items()}
    late_refined_specific = {branch: refined_target_specific(row) for branch, row in late.items()}
    late_material_refined = {branch: material_refined_support(row) for branch, row in late.items()}
    policy_topology_active_late = {
        branch: (
            late[branch]["split_event_count"] >= 1
            and late[branch]["topology_boundary_face_count"] > 0
            and late[branch]["topology_readback_tension_signal_l1"] > 0.0
            and late[branch]["topology_tensor_norm_max"] > 0.0
        )
        for branch in ("adaptive_policy", "fixed128_policy", "fixed256_policy")
    }
    fixed_any_target_specific = late_target_specific["fixed128_policy"] or late_target_specific["fixed256_policy"]
    adaptive_any_target_specific = late_target_specific["adaptive_policy"] or late_target_specific["adaptive_no_policy"]
    adaptive_policy_only = late_target_specific["adaptive_policy"] and not late_target_specific["adaptive_no_policy"]
    adaptive_local_dx_general = late_target_specific["adaptive_policy"] and late_target_specific["adaptive_no_policy"]
    adaptive_support_capacity_specific = adaptive_any_target_specific and not fixed_any_target_specific
    if not complete:
        classification = "step24f_control_matrix_incomplete"
        interpretation = "At least one required branch/horizon row is missing."
    elif not all_clean:
        classification = "step24f_control_matrix_invalid_mass_or_limiter"
        interpretation = "At least one control row failed the clean Q_E/limiter gate."
    elif adaptive_support_capacity_specific and adaptive_local_dx_general:
        classification = "step24f_adaptive_local_dx_changes_carrier_relation_policy_not_required_candidate"
        interpretation = (
            "Both adaptive rows express the late target-specific carrier relation while fixed dx controls do not. "
            "This supports adaptive local dx/support capacity as the material axis in this fixture, without requiring "
            "the topology policy surface as the sole cause."
        )
    elif adaptive_support_capacity_specific and adaptive_policy_only:
        classification = "step24f_adaptive_policy_support_capacity_changes_carrier_relation_candidate"
        interpretation = (
            "Only the adaptive policy row expresses the late target-specific carrier relation. Fixed dx policy controls "
            "and adaptive no-policy do not reproduce it, so the candidate appears to require adaptive support capacity "
            "coupled to the declared topology/readback policy surface."
        )
    elif fixed_any_target_specific and late_target_specific["adaptive_policy"]:
        classification = "step24f_late_target_specific_relation_not_adaptive_specific"
        interpretation = (
            "The adaptive policy row remains target-specific, but at least one fixed dx policy control also becomes "
            "target-specific. The late relation is not adaptive-support-capacity-specific in this fixture."
        )
    elif adaptive_any_target_specific:
        classification = "step24f_adaptive_target_specific_relation_mixed_controls"
        interpretation = (
            "An adaptive row becomes target-specific, but the fixed/adaptive control pattern is mixed and does not cleanly "
            "isolate support capacity or policy."
        )
    else:
        classification = "step24f_no_late_target_specific_carrier_relation_under_controls"
        interpretation = "No branch expresses the late target-specific carrier relation under the 24F classifier."
    trajectories = {}
    for branch, rows in compact_by_branch.items():
        trajectories[branch] = {
            "horizons": [row["horizon_steps"] for row in rows],
            "target_minus_max_null_flux": [row["target_minus_max_null_flux"] for row in rows],
            "target_minus_max_null_active": [row["target_minus_max_null_active"] for row in rows],
            "target_minus_max_null_refined": [row["target_minus_max_null_refined"] for row in rows],
            "refined_area_fraction": [row["refined_area_fraction"] for row in rows],
            "refined_flux_fraction": [row["refined_flux_fraction"] for row in rows],
            "active_area_fraction": [row["active_area_fraction"] for row in rows],
            "body_flux_fraction": [row["body_flux_fraction"] for row in rows],
            "ghost_flux_fraction": [row["ghost_flux_fraction"] for row in rows],
            "peak_q_fraction": [row["peak_q_fraction"] for row in rows],
            "topology_readback_tension_signal_l1": [row["topology_readback_tension_signal_l1"] for row in rows],
            "topology_tensor_norm_max": [row["topology_tensor_norm_max"] for row in rows],
        }
    checks = {
        "complete_matrix": complete,
        "all_rows_clean": all_clean,
        "late_horizon": late_horizon,
        "late_target_specific_flux_active": late_target_specific,
        "late_refined_target_specific": late_refined_specific,
        "late_material_refined_support": late_material_refined,
        "policy_topology_active_late": policy_topology_active_late,
        "fixed_any_target_specific": fixed_any_target_specific,
        "adaptive_any_target_specific": adaptive_any_target_specific,
        "adaptive_policy_only": adaptive_policy_only,
        "adaptive_local_dx_general": adaptive_local_dx_general,
        "adaptive_support_capacity_specific": adaptive_support_capacity_specific,
    }
    derived = {
        "compact_rows": compact_by_branch,
        "late_rows": late,
        "trajectories": trajectories,
    }
    return classification, checks, interpretation, derived


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24F - Adaptive Support-Capacity Carrier Relation Control",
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
        "Trajectories:",
        "",
        "```json",
        json.dumps(summary["trajectories"], indent=2, sort_keys=True),
        "```",
        "",
        "Late rows:",
        "",
        "```json",
        json.dumps(summary["late_rows"], indent=2, sort_keys=True),
        "```",
        "",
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
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-n", type=int, default=128)
    parser.add_argument("--fine-n", type=int, default=256)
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
    parser.add_argument("--no-reuse-existing", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    horizons = sorted({int(horizon) for horizon in args.horizons})
    helper = load_step24b()
    field_paths = helper.build_source_fields(int(args.base_n), int(args.fine_n))
    rows_by_branch = {branch: {} for branch in BRANCHES}
    if not args.no_reuse_existing:
        rows_by_branch = reusable_existing_rows(horizons)
    arg_payload = vars(args).copy()
    tasks: list[dict[str, Any]] = []
    for branch_family, branch in BRANCHES.items():
        n = int(args.base_n if branch["n_key"] == "base" else args.fine_n)
        for horizon in horizons:
            if horizon not in rows_by_branch[branch_family]:
                tasks.append(
                    {
                        "branch_family": branch_family,
                        "horizon": horizon,
                        "field_path": str(field_paths[n]),
                        "args": arg_payload,
                    }
                )
    worker_count = max(1, min(int(args.max_workers), len(tasks))) if tasks else 1
    if tasks:
        if worker_count == 1:
            for task in tasks:
                branch_family, horizon, row = run_row_task(task)
                rows_by_branch[branch_family][horizon] = row
        else:
            with ProcessPoolExecutor(max_workers=worker_count) as executor:
                futures = [executor.submit(run_row_task, task) for task in tasks]
                for future in as_completed(futures):
                    branch_family, horizon, row = future.result()
                    rows_by_branch[branch_family][horizon] = row
    classification, checks, interpretation, derived = classify(rows_by_branch, horizons)
    summary = {
        "schema_id": "p31_step24f_adaptive_support_capacity_carrier_relation_control_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24f_adaptive_support_capacity_carrier_relation_control.py",
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "design_contract": {
            "question": (
                "Does adaptive local dx / support capacity change the carrier relation compared with matched "
                "fixed dx controls?"
            ),
            "method": "fixed source and horizons; compare adaptive/fixed and policy/no-policy controls; no geometry tuning",
            "horizons": horizons,
            "branches": BRANCHES,
            "reuse_existing": not args.no_reuse_existing,
            "task_count_run": len(tasks),
            "max_workers": int(args.max_workers),
        },
        "checks": checks,
        "interpretation": interpretation,
        "compact_rows": derived["compact_rows"],
        "late_rows": derived["late_rows"],
        "trajectories": derived["trajectories"],
        "rows": {
            branch: {str(horizon): rows_by_branch[branch][horizon] for horizon in horizons}
            for branch in BRANCHES
        },
        "claim_ceiling": (
            "CPU/reference v8 matched-control evidence only. Supports or rejects an adaptive local-dx/support-capacity "
            "carrier-relation candidate in this fixture. Does not prove fixed-dx material limitation broadly, native "
            "topology memory, abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "If adaptive support capacity is isolated, replicate the winning branch family with fresh seeds or a second "
            "fixture. If fixed controls also express the relation, reclassify it as longer-horizon carrier relaxation "
            "rather than an adaptive-dx effect."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
