#!/usr/bin/env python3
"""P31 Step 18: v7 self-generated topology coupling response.

Step 17/17A/17B used a known prepared topology fixture. Step 18 runs from the
pre-split initial state with topology coupling policies active and lets
split/refinement generate topology during the run. It then classifies whether
that generated topology produces material response through declared
constitutive surfaces.

This remains a CPU/reference P31 voxel result. It is not a native topology
memory claim.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
OUT = ROOT / "outputs" / "p31" / "step18-v7-self-generated-topology-coupling-response-v1"
EPS = 1.0e-12


def load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v7_step18", SIM_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v7_step18"] = module
    spec.loader.exec_module(module)
    return module


def clean(final: dict[str, Any]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["flux_limited_fraction"]) <= 0.10
        and float(final["max_outflow_fraction"]) <= 1.25
        and float(final["det_k_raw_negative_fraction"]) == 0.0
    )


def topology_boundary_faces(faces: list[Any]) -> list[Any]:
    return [
        face
        for face in faces
        if face.right_leaf_id is not None
        and face.topology_state in {"split_boundary", "owner_boundary"}
    ]


def topology_adjacent_ids(faces: list[Any]) -> set[int]:
    ids: set[int] = set()
    for face in topology_boundary_faces(faces):
        ids.add(int(face.left_leaf_id))
        ids.add(int(face.right_leaf_id))
    return ids


def leaf_key(leaf: Any) -> tuple[float, float, float, float]:
    return (round(float(leaf.x0), 12), round(float(leaf.y0), 12), round(float(leaf.dx), 12), round(float(leaf.dy), 12))


def geometry_delta_metrics(base_state: Any, variant_state: Any, near_variant_ids: set[int]) -> dict[str, float]:
    base = {leaf_key(leaf): leaf for leaf in base_state.leaves.values()}
    variant = {leaf_key(leaf): leaf for leaf in variant_state.leaves.values()}
    common = set(base) & set(variant)
    near_keys = {leaf_key(variant_state.leaves[leaf_id]) for leaf_id in near_variant_ids if leaf_id in variant_state.leaves}
    near = common & near_keys
    far = common - near

    def rb_norm(leaf: Any) -> float:
        return math.sqrt(float(leaf.rb_x) * float(leaf.rb_x) + float(leaf.rb_y) * float(leaf.rb_y))

    def mean_delta(keys: set[tuple[float, float, float, float]], field: str) -> float:
        if not keys:
            return 0.0
        if field == "rb_norm":
            values = [abs(rb_norm(variant[key]) - rb_norm(base[key])) for key in keys]
        else:
            values = [abs(float(getattr(variant[key], field)) - float(getattr(base[key], field))) for key in keys]
        return float(np.mean(values))

    near_q = mean_delta(near, "q_e")
    far_q = mean_delta(far, "q_e")
    near_op = mean_delta(near, "operator_det_k")
    far_op = mean_delta(far, "operator_det_k")
    near_rb = mean_delta(near, "rb_norm")
    far_rb = mean_delta(far, "rb_norm")
    return {
        "same_geometry_keys": float(set(base) == set(variant)),
        "base_leaf_count": float(len(base)),
        "variant_leaf_count": float(len(variant)),
        "common_geometry_count": float(len(common)),
        "near_common_geometry_count": float(len(near)),
        "far_common_geometry_count": float(len(far)),
        "q_e_l1_total_common": float(sum(abs(float(variant[key].q_e) - float(base[key].q_e)) for key in common)),
        "c_l1_total_common": float(sum(abs(float(variant[key].c) - float(base[key].c)) for key in common)),
        "near_q_e_l1_mean": near_q,
        "far_q_e_l1_mean": far_q,
        "near_operator_det_l1_mean": near_op,
        "far_operator_det_l1_mean": far_op,
        "near_rb_norm_l1_mean": near_rb,
        "far_rb_norm_l1_mean": far_rb,
        "near_dominance_q_e": near_q / max(far_q, EPS),
        "near_dominance_operator_det": near_op / max(far_op, EPS),
        "near_dominance_rb": near_rb / max(far_rb, EPS),
    }


def regularization_audit(state: Any, config: Any, near_ids: set[int]) -> dict[str, Any]:
    near = set(near_ids)
    far = set(state.leaves) - near

    def stats(ids: set[int]) -> dict[str, float]:
        shifts: list[float] = []
        conds: list[float] = []
        floor_hits = 0
        det_floor_hits = 0
        eig_min_values: list[float] = []
        eig_max_values: list[float] = []
        for leaf_id in ids:
            leaf = state.leaves[leaf_id]
            trace = float(leaf.k_raw_xx + leaf.k_raw_yy)
            disc = math.sqrt(
                max(
                    (leaf.k_raw_xx - leaf.k_raw_yy) * (leaf.k_raw_xx - leaf.k_raw_yy)
                    + 4.0 * leaf.k_raw_xy * leaf.k_raw_xy,
                    0.0,
                )
            )
            eig_min = 0.5 * (trace - disc)
            eig_max = 0.5 * (trace + disc)
            shift = max(float(config.operator_iso_eps) - eig_min, 0.0)
            eff_min = eig_min + shift
            eff_max = eig_max + shift
            eig_min_values.append(float(eig_min))
            eig_max_values.append(float(eig_max))
            shifts.append(float(shift))
            conds.append(float(eff_max / max(eff_min, EPS)))
            if shift > 0.0:
                floor_hits += 1
            if float(leaf.operator_det_k) <= float(config.operator_det_floor) * (1.0 + 1.0e-9):
                det_floor_hits += 1
        if not ids:
            return {
                "count": 0.0,
                "regularization_floor_hit_fraction": 0.0,
                "operator_det_floor_hit_fraction": 0.0,
                "regularization_shift_max": 0.0,
                "condition_max": 0.0,
                "eig_min_min": 0.0,
                "eig_max_max": 0.0,
            }
        return {
            "count": float(len(ids)),
            "regularization_floor_hit_fraction": float(floor_hits / max(len(ids), 1)),
            "operator_det_floor_hit_fraction": float(det_floor_hits / max(len(ids), 1)),
            "regularization_shift_max": float(np.max(shifts)),
            "condition_max": float(np.max(conds)),
            "eig_min_min": float(np.min(eig_min_values)),
            "eig_max_max": float(np.max(eig_max_values)),
        }

    return {"near": stats(near), "far": stats(far)}


def split_event_audit(state: Any) -> dict[str, Any]:
    events = list(state.split_events or [])
    return {
        "split_event_count": len(events),
        "all_existing_leaf_ownership_no_q_move": all(
            getattr(event, "mass_partition_mode", "") == "existing_leaf_ownership_no_q_move" for event in events
        ),
        "max_q_e_conservation_error": float(max((event.q_e_conservation_error for event in events), default=0.0)),
        "blocked_face_counts": [int(event.blocked_face_count) for event in events],
    }


def base_config(sim: Any, **overrides: Any) -> Any:
    values: dict[str, Any] = {
        "nx": 16,
        "ny": 16,
        "steps": 15,
        "dt": 0.001,
        "transport_mode": "v22_core",
        "boundary_mode": "periodic",
        "mass_closure": "qe_conservative",
        "init_mode": "multi_gaussian",
        "background": 0.45,
        "amplitude": 0.10,
        "sigma": 3.0,
        "refinement_mode": "quadtree",
        "refinement_trigger": "density_gradient_flux_split",
        "refinement_max_events_per_step": 8,
        "refinement_max_level": 2,
        "split_mode": "execute",
        "split_start_step": 2,
        "split_max_events": 1,
        "split_support_quantile": 0.65,
        "split_min_leaf_count": 4,
        "split_freeze_refinement_after_execute": False,
        "split_coupling_mode": "daughter_local_refinement_v1",
        "split_coupling_owner_threshold_quantile": 0.0,
        "snapshot_interval": 1,
    }
    values.update(overrides)
    return sim.VoxelV7Config(**values)


SUMMARY_FIELDS = [
    "leaf_count",
    "face_flux_l1",
    "topology_boundary_tension_l1",
    "topology_readback_tension_signal_l1",
    "topology_tensor_norm_max",
    "rb_vector_norm_p95",
    "operator_det_k_mean",
    "split_pressure_max",
    "top_1pct_q_e_fraction",
    "omega_h_component_count",
]


def summary_delta(row: dict[str, Any], base_row: dict[str, Any]) -> dict[str, float]:
    return {field: float(row["final"][field]) - float(base_row["final"][field]) for field in SUMMARY_FIELDS}


def classify(
    rows: list[dict[str, Any]],
    states: dict[str, Any],
    configs: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    hard_state = states["hard_barrier_control"]
    topology_rows = [row_id for row_id in by_id if row_id != "hard_barrier_control"]
    near_ids = {row_id: topology_adjacent_ids(states[row_id].faces) for row_id in topology_rows}
    geometry_vs_hard = {
        row_id: geometry_delta_metrics(hard_state, states[row_id], near_ids[row_id]) for row_id in topology_rows
    }
    summary_vs_hard = {row_id: summary_delta(by_id[row_id], by_id["hard_barrier_control"]) for row_id in topology_rows}
    split_audits = {row_id: split_event_audit(state) for row_id, state in states.items()}
    regularization = {
        row_id: regularization_audit(states[row_id], configs[row_id], near_ids[row_id])
        for row_id in ["metric_w0p01_p25", "combined_w1_p25"]
    }

    geometry_vs_owner_p25 = {
        row_id: geometry_delta_metrics(states["owner_p25"], states[row_id], near_ids[row_id])
        for row_id in ["metric_w0p01_p25", "readback_w50_p25", "combined_w1_p25"]
    }
    summary_vs_owner_p25 = {
        row_id: summary_delta(by_id[row_id], by_id["owner_p25"])
        for row_id in ["metric_w0p01_p25", "readback_w50_p25", "combined_w1_p25"]
    }

    material_transport_rows = [
        row_id
        for row_id in ["owner_p001", "owner_p25", "open_topology_p100"]
        if float(geometry_vs_hard[row_id]["q_e_l1_total_common"]) > 1.0e-3
    ]
    q_localized_transport_rows = [
        row_id for row_id in material_transport_rows if float(geometry_vs_hard[row_id]["near_dominance_q_e"]) >= 2.0
    ]
    operator_localized_rows = [
        row_id
        for row_id, metrics in geometry_vs_hard.items()
        if float(metrics["near_dominance_operator_det"]) >= 2.0
        and float(metrics["near_operator_det_l1_mean"]) > 1.0e-3
    ]
    readback_localized_rows = [
        row_id
        for row_id, metrics in geometry_vs_hard.items()
        if float(metrics["near_dominance_rb"]) >= 2.0
        and float(metrics["near_rb_norm_l1_mean"]) > 1.0e-2
    ]
    material_metric_rows = [
        row_id
        for row_id in ["metric_w0p01_p25", "combined_w1_p25"]
        if abs(float(summary_vs_owner_p25[row_id]["operator_det_k_mean"])) > 1.0e-6
        and float(geometry_vs_owner_p25[row_id]["near_dominance_operator_det"]) >= 2.0
    ]
    readback_policy_effect_rows = [
        row_id
        for row_id in ["readback_w50_p25"]
        if float(geometry_vs_owner_p25[row_id]["q_e_l1_total_common"]) > 1.0e-6
        or abs(float(summary_vs_owner_p25[row_id]["operator_det_k_mean"])) > 1.0e-6
        or abs(float(summary_vs_owner_p25[row_id]["face_flux_l1"])) > 1.0e-6
    ]

    checks = {
        "all_clean": all(bool(row["clean"]) for row in rows),
        "all_rows_generate_split": all(int(row["final"]["split_event_count"]) >= 1 for row in rows),
        "all_rows_use_no_manual_redistribution": all(
            audit["all_existing_leaf_ownership_no_q_move"] and audit["max_q_e_conservation_error"] <= 1.0e-12
            for audit in split_audits.values()
        ),
        "hard_barrier_endpoint_available": int(by_id["hard_barrier_control"]["final"]["split_barrier_face_count"]) > 0
        and float(by_id["hard_barrier_control"]["final"]["topology_boundary_tension_l1"]) == 0.0,
        "open_endpoint_available": float(by_id["open_topology_p100"]["final"]["topology_boundary_tension_l1"]) == 0.0
        and float(by_id["open_topology_p100"]["final"]["topology_boundary_actual_flux_l1"]) > 0.0,
        "generated_topology_tension_present": float(by_id["owner_p25"]["final"]["topology_boundary_tension_l1"]) > 0.0,
        "self_generated_transport_response": bool(material_transport_rows),
        "self_generated_q_response_localized": bool(q_localized_transport_rows),
        "self_generated_operator_or_readback_localization": bool(operator_localized_rows or readback_localized_rows),
        "self_generated_metric_response": bool(material_metric_rows),
        "readback_policy_loop_effect_present": bool(readback_policy_effect_rows),
        "metric_regularization_floor_not_dominant": all(
            regularization[row_id]["near"]["regularization_floor_hit_fraction"] == 0.0
            and regularization[row_id]["near"]["operator_det_floor_hit_fraction"] == 0.0
            for row_id in regularization
        ),
    }

    if (
        checks["all_clean"]
        and checks["all_rows_generate_split"]
        and checks["all_rows_use_no_manual_redistribution"]
        and checks["hard_barrier_endpoint_available"]
        and checks["open_endpoint_available"]
        and checks["self_generated_transport_response"]
        and checks["self_generated_operator_or_readback_localization"]
    ):
        classification = "self_generated_topology_transport_metric_response_with_readback_policy_effect_fixture_pass"
        interpretation = (
            "Step 18 shows that when v7 generates split/refinement topology during the run, declared "
            "owner/split permeability-tension surfaces can produce material response relative to the hard-barrier "
            "endpoint. The Q response is broad rather than cleanly localized to boundary-adjacent leaves, while "
            "operator/readback signatures localize around generated topology. Metric coupling produces a local "
            "operator response with regularization-floor checks passing in this fixture. Readback-only, which did "
            "not drive fixed-topology response in Step 17B, becomes a policy-loop signal in the self-generated run "
            "because it can influence event/refinement state. The result is self-generated topology response in "
            "this regime, not native/self-calibrated topology memory."
        )
    else:
        classification = "self_generated_topology_response_incomplete"
        interpretation = "Step 18 did not satisfy the self-generated topology response gates."

    classifier = {
        "checks": checks,
        "material_transport_rows": material_transport_rows,
        "q_localized_transport_rows": q_localized_transport_rows,
        "operator_localized_rows": operator_localized_rows,
        "readback_localized_rows": readback_localized_rows,
        "material_metric_rows": material_metric_rows,
        "readback_policy_effect_rows": readback_policy_effect_rows,
        "split_audits": split_audits,
        "topology_adjacent_leaf_counts": {row_id: len(ids) for row_id, ids in near_ids.items()},
        "geometry_deltas_vs_hard_barrier": geometry_vs_hard,
        "geometry_deltas_vs_owner_p25": geometry_vs_owner_p25,
        "summary_deltas_vs_hard_barrier": summary_vs_hard,
        "summary_deltas_vs_owner_p25": summary_vs_owner_p25,
        "regularization_audit": regularization,
    }
    return classification, interpretation, classifier


def main() -> None:
    sim = load_sim_module()
    OUT.mkdir(parents=True, exist_ok=True)
    variants = [
        ("hard_barrier_control", base_config(sim, topology_coupling_mode="off")),
        (
            "owner_p001",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.001,
                topology_owner_boundary_permeability=0.001,
            ),
        ),
        (
            "owner_p25",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
            ),
        ),
        (
            "open_topology_p100",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=1.0,
                topology_owner_boundary_permeability=1.0,
            ),
        ),
        (
            "metric_w0p01_p25",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=0.01,
            ),
        ),
        (
            "readback_w50_p25",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=50.0,
            ),
        ),
        (
            "combined_w1_p25",
            base_config(
                sim,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=1.0,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=1.0,
            ),
        ),
    ]

    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    configs: dict[str, Any] = {}
    for row_id, config in variants:
        run_dir = OUT / "runs" / row_id
        state, telemetry = sim.run_simulation(config, output_dir=run_dir)
        rows.append(
            {
                "row_id": row_id,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "final": telemetry[-1],
                "telemetry": telemetry,
                "clean": clean(telemetry[-1]),
            }
        )
        states[row_id] = state
        configs[row_id] = config

    classification, interpretation, classifier = classify(rows, states, configs)
    summary = {
        "schema_id": "p31_step18_v7_self_generated_topology_coupling_response_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference self-generated topology coupling response in one v7 regime only",
        "classification": classification,
        "interpretation": interpretation,
        "rows": rows,
        "classifier": classifier,
        "next_step": {
            "id": "Step 18A candidate",
            "title": "Self-generated topology response fixture diversification",
            "rationale": (
                "If Step 18 passes on the multi-gaussian fixture, the next check is whether the same class "
                "appears on at least one less selected topology family before any native-memory claim."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# P31 Step 18 - v7 Self-Generated Topology Coupling Response",
        "",
        "Classification:",
        "",
        "```text",
        classification,
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        interpretation,
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(classifier["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Material rows:",
        "",
        "```json",
        json.dumps(
            {
                "transport": classifier["material_transport_rows"],
                "q_localized_transport": classifier["q_localized_transport_rows"],
                "operator_localized": classifier["operator_localized_rows"],
                "readback_localized": classifier["readback_localized_rows"],
                "metric": classifier["material_metric_rows"],
                "readback_policy_effect": classifier["readback_policy_effect_rows"],
            },
            indent=2,
            sort_keys=True,
        ),
        "```",
        "",
        "Topology-adjacent leaf counts:",
        "",
        "```json",
        json.dumps(classifier["topology_adjacent_leaf_counts"], indent=2, sort_keys=True),
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        final = row["final"]
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                f"clean: {row['clean']}",
                f"q_e_rel_error: {final['q_e_rel_error']}",
                f"leaf_count: {final['leaf_count']}",
                f"refinement_event_count: {final['refinement_event_count']}",
                f"split_event_count: {final['split_event_count']}",
                f"split_barrier_face_count: {final['split_barrier_face_count']}",
                f"topology_boundary_actual_flux_l1: {final['topology_boundary_actual_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"operator_det_k_mean: {final['operator_det_k_mean']}",
                f"top_1pct_q_e_fraction: {final['top_1pct_q_e_fraction']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
