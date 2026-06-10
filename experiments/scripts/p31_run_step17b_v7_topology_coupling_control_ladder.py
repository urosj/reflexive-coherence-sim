#!/usr/bin/env python3
"""P31 Step 17B: v7 topology coupling control ladder.

Step 17A showed low-gain response on a known prepared topology fixture. Step
17B checks the main ambiguities before treating that as a stable boundary:

* is the low-gain transport pass merely hard-barrier opening?
* does p=1 topology equal an ordinary open face?
* is low-gain metric response regularization-sensitive?
* does readback-only gain create a delayed fixed-topology consequence?

This is still a bounded fixture audit, not a native topology-memory claim.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import math
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP17_PATH = ROOT / "experiments" / "scripts" / "p31_run_step17_v7_same_topology_response_window.py"
OUT = ROOT / "outputs" / "p31" / "step17b-v7-topology-coupling-control-ladder-v1"
EPS = 1.0e-12


def load_step17_module():
    spec = importlib.util.spec_from_file_location("p31_step17_helpers_for_17b", STEP17_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP17_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step17_helpers_for_17b"] = module
    spec.loader.exec_module(module)
    return module


def clear_topology_on_same_leaf_complex(state: Any) -> Any:
    cleared = copy.deepcopy(state)
    cleared.split_barrier_pairs = set()
    for leaf_id, leaf in list(cleared.leaves.items()):
        cleared.leaves[leaf_id] = replace(leaf, split_owner="none")
    return cleared


def topology_boundary_faces(faces: list[Any]) -> list[Any]:
    return [
        face
        for face in faces
        if face.right_leaf_id is not None
        and face.topology_state in {"split_boundary", "owner_boundary"}
    ]


def topology_adjacent_leaf_ids(faces: list[Any]) -> set[int]:
    ids: set[int] = set()
    for face in topology_boundary_faces(faces):
        ids.add(int(face.left_leaf_id))
        ids.add(int(face.right_leaf_id))
    return ids


def clean(final: dict[str, Any]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["flux_limited_fraction"]) <= 0.10
        and float(final["max_outflow_fraction"]) <= 1.25
        and float(final["det_k_raw_negative_fraction"]) == 0.0
    )


def abs_summary_delta(row: dict[str, Any], base: dict[str, Any], fields: list[str]) -> dict[str, float]:
    return {field: float(row["final"][field]) - float(base["final"][field]) for field in fields}


def regularization_audit(state: Any, config: Any, near_ids: set[int]) -> dict[str, Any]:
    near = set(near_ids)
    far = set(state.leaves) - near

    def leaf_values(ids: set[int]) -> dict[str, float]:
        shifts: list[float] = []
        eig_mins: list[float] = []
        eig_maxs: list[float] = []
        conds: list[float] = []
        floor_hits = 0
        det_floor_hits = 0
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
            eig_mins.append(float(eig_min))
            eig_maxs.append(float(eig_max))
            shifts.append(float(shift))
            conds.append(float(eff_max / max(eff_min, EPS)))
            if shift > 0.0:
                floor_hits += 1
            if float(leaf.operator_det_k) <= float(config.operator_det_floor) * (1.0 + 1.0e-9):
                det_floor_hits += 1
        if not ids:
            return {
                "count": 0.0,
                "regularization_shift_mean": 0.0,
                "regularization_shift_max": 0.0,
                "regularization_floor_hit_fraction": 0.0,
                "operator_det_floor_hit_fraction": 0.0,
                "eig_min_min": 0.0,
                "eig_max_max": 0.0,
                "condition_mean": 0.0,
                "condition_max": 0.0,
            }
        return {
            "count": float(len(ids)),
            "regularization_shift_mean": float(np.mean(shifts)),
            "regularization_shift_max": float(np.max(shifts)),
            "regularization_floor_hit_fraction": float(floor_hits / max(len(ids), 1)),
            "operator_det_floor_hit_fraction": float(det_floor_hits / max(len(ids), 1)),
            "eig_min_min": float(np.min(eig_mins)),
            "eig_max_max": float(np.max(eig_maxs)),
            "condition_mean": float(np.mean(conds)),
            "condition_max": float(np.max(conds)),
        }

    def face_mobility_values() -> dict[str, float]:
        near_values: list[float] = []
        topo_values: list[float] = []
        far_values: list[float] = []
        for face in state.faces:
            if face.boundary_type != "internal" or face.right_leaf_id is None:
                continue
            left = state.leaves[face.left_leaf_id]
            right = state.leaves[int(face.right_leaf_id)]
            if face.axis == "x":
                value = 0.5 * (left.g_xx + right.g_xx)
            else:
                value = 0.5 * (left.g_yy + right.g_yy)
            if face.topology_state in {"split_boundary", "owner_boundary"}:
                topo_values.append(float(value))
            elif face.left_leaf_id in near or int(face.right_leaf_id) in near:
                near_values.append(float(value))
            else:
                far_values.append(float(value))

        def stats(values: list[float]) -> dict[str, float]:
            if not values:
                return {"count": 0.0, "min": 0.0, "mean": 0.0, "max": 0.0}
            return {
                "count": float(len(values)),
                "min": float(np.min(values)),
                "mean": float(np.mean(values)),
                "max": float(np.max(values)),
            }

        return {
            "topology_face_mobility": stats(topo_values),
            "near_non_topology_face_mobility": stats(near_values),
            "far_face_mobility": stats(far_values),
        }

    return {
        "near": leaf_values(near),
        "far": leaf_values(far),
        "face_mobility": face_mobility_values(),
    }


SUMMARY_FIELDS = [
    "face_flux_l1",
    "topology_boundary_tension_l1",
    "topology_readback_tension_signal_l1",
    "topology_tensor_norm_max",
    "rb_vector_norm_p95",
    "operator_det_k_mean",
    "split_pressure_max",
    "top_1pct_q_e_fraction",
]


def first_material_row(row_ids: list[str], metrics: dict[str, dict[str, float]]) -> str | None:
    for row_id in row_ids:
        row = metrics[row_id]
        if float(row["q_e_l1_total"]) > 1.0e-6 and float(row["near_dominance_q_e"]) >= 2.0:
            return row_id
    return None


def monotonic(values: list[float], *, increasing: bool) -> bool:
    pairs = zip(values, values[1:])
    if increasing:
        return all(b >= a - 1.0e-12 for a, b in pairs)
    return all(b <= a + 1.0e-12 for a, b in pairs)


def classify(
    rows: list[dict[str, Any]],
    states: dict[str, Any],
    configs: dict[str, Any],
    diagnostics: dict[str, Any],
    step17: Any,
) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    near_ids = set(diagnostics["prepared"]["topology_adjacent_leaf_ids"])
    ladder_ids = ["owner_p001", "owner_p003", "owner_p01", "owner_p03", "owner_p10", "owner_p25", "owner_p50", "open_topology_p100"]
    metric_ids = ["metric_w0p01_p25", "metric_w0p03_p25", "metric_w0p1_p25", "metric_w0p3_p25", "metric_w1_p25"]
    readback_long_ids = ["readback_long_w0p1_p25", "readback_long_w1_p25", "readback_long_w10_p25", "readback_long_w50_p25"]

    leaf_vs_hard = {
        row_id: step17.leaf_delta_metrics(states["hard_barrier_control"], states[row_id], near_ids)
        for row_id in ladder_ids
    }
    leaf_vs_open = {
        row_id: step17.leaf_delta_metrics(states["ordinary_open_face_control"], states[row_id], near_ids)
        for row_id in [*ladder_ids, "open_topology_p100"]
    }
    leaf_vs_p25 = {
        row_id: step17.leaf_delta_metrics(states["owner_p25"], states[row_id], near_ids)
        for row_id in metric_ids
    }
    leaf_vs_long_p25 = {
        row_id: step17.leaf_delta_metrics(states["long_transport_p25"], states[row_id], near_ids)
        for row_id in readback_long_ids
    }
    summary_vs_p25 = {
        row_id: abs_summary_delta(by_id[row_id], by_id["owner_p25"], SUMMARY_FIELDS)
        for row_id in metric_ids
    }
    summary_vs_long_p25 = {
        row_id: abs_summary_delta(by_id[row_id], by_id["long_transport_p25"], SUMMARY_FIELDS)
        for row_id in readback_long_ids
    }
    q_ladder = [leaf_vs_hard[row_id]["q_e_l1_total"] for row_id in ladder_ids]
    tension_ladder = [float(by_id[row_id]["final"]["topology_boundary_tension_l1"]) for row_id in ladder_ids]
    first_open_material = first_material_row(ladder_ids, leaf_vs_hard)
    ordinary_open_delta = step17.leaf_delta_metrics(
        states["ordinary_open_face_control"],
        states["open_topology_p100"],
        near_ids,
    )

    metric_regularization = {
        row_id: regularization_audit(states[row_id], configs[row_id], near_ids)
        for row_id in metric_ids
    }
    metric_first_material = None
    for row_id in metric_ids:
        metrics = leaf_vs_p25[row_id]
        if (
            float(metrics["q_e_l1_total"]) > 1.0e-6
            and float(metrics["near_operator_det_l1_mean"]) > 1.0e-3
            and float(metrics["near_dominance_operator_det"]) >= 2.0
        ):
            metric_first_material = row_id
            break

    readback_future_rows = [
        row_id
        for row_id in readback_long_ids
        if float(leaf_vs_long_p25[row_id]["q_e_l1_total"]) > 1.0e-6
        or abs(float(summary_vs_long_p25[row_id]["operator_det_k_mean"])) > 1.0e-6
        or abs(float(summary_vs_long_p25[row_id]["face_flux_l1"])) > 1.0e-6
    ]
    readback_signal_rows = [
        row_id
        for row_id in readback_long_ids
        if float(leaf_vs_long_p25[row_id]["near_rb_norm_l1_mean"]) > 1.0e-2
        or abs(float(summary_vs_long_p25[row_id]["rb_vector_norm_p95"])) > 1.0e-6
    ]

    checks = {
        "all_clean": all(bool(row["clean"]) for row in rows),
        "same_leaf_ids_all_compared_rows": all(
            float(metrics["same_leaf_ids"]) == 1.0
            for metrics in [
                *leaf_vs_hard.values(),
                *leaf_vs_open.values(),
                *leaf_vs_p25.values(),
                *leaf_vs_long_p25.values(),
                ordinary_open_delta,
            ]
        ),
        "response_window_topology_fixed": all(
            int(row["final"]["refinement_event_count"]) == int(row["initial"]["refinement_event_count"])
            and int(row["final"]["split_event_count"]) == int(row["initial"]["split_event_count"])
            for row in rows
        ),
        "first_nonzero_permeability_material": first_open_material == "owner_p001",
        "q_delta_monotonic_with_opening": monotonic(q_ladder, increasing=True),
        "tension_monotonic_with_opening": monotonic(tension_ladder, increasing=False),
        "open_topology_matches_ordinary_open_face": float(ordinary_open_delta["q_e_l1_total"]) <= 1.0e-12
        and float(ordinary_open_delta["near_operator_det_l1_mean"]) <= 1.0e-12
        and float(ordinary_open_delta["near_rb_norm_l1_mean"]) <= 1.0e-12,
        "metric_low_gain_material": metric_first_material in {"metric_w0p01_p25", "metric_w0p03_p25", "metric_w0p1_p25"},
        "readback_long_no_independent_future_consequence": not readback_future_rows,
        "readback_long_signal_present": bool(readback_signal_rows),
    }

    if (
        checks["all_clean"]
        and checks["same_leaf_ids_all_compared_rows"]
        and checks["response_window_topology_fixed"]
        and checks["first_nonzero_permeability_material"]
        and checks["open_topology_matches_ordinary_open_face"]
        and checks["readback_long_no_independent_future_consequence"]
    ):
        classification = "step17b_topology_coupling_control_ladder_hard_barrier_opening_with_metric_regularization_audit"
        interpretation = (
            "Step 17B resolves the main Step 17A ambiguity: the low-gain transport pass is primarily a "
            "hard-barrier-opening result. The first nonzero owner permeability is already material relative "
            "to hard barrier, while p=1 topology matches an ordinary open face on the same leaf complex. "
            "Thus topology metadata alone is neutral when tension is zero; the active transport object is "
            "the constitutive permeability/tension surface. The longer readback-only ladder still produces "
            "signal without independent fixed-topology Q/operator/flux consequence. Metric low-gain response "
            "remains supported but must be read with the regularization audit."
        )
    else:
        classification = "step17b_topology_coupling_control_ladder_incomplete"
        interpretation = "One or more Step 17B control gates failed; the Step 17A boundary remains provisional."

    classifier = {
        "checks": checks,
        "first_open_material_row": first_open_material,
        "owner_permeability_ladder_order": ladder_ids,
        "owner_permeability_q_e_l1_vs_hard": dict(zip(ladder_ids, q_ladder)),
        "owner_permeability_tension_l1": dict(zip(ladder_ids, tension_ladder)),
        "ordinary_open_delta_vs_open_topology_p100": ordinary_open_delta,
        "metric_first_material_row": metric_first_material,
        "metric_regularization_audit": metric_regularization,
        "readback_long_signal_rows": readback_signal_rows,
        "readback_long_future_consequence_rows": readback_future_rows,
        "leaf_deltas_vs_hard_barrier": leaf_vs_hard,
        "leaf_deltas_vs_ordinary_open": leaf_vs_open,
        "leaf_deltas_metric_vs_owner_p25": leaf_vs_p25,
        "leaf_deltas_readback_long_vs_long_transport_p25": leaf_vs_long_p25,
        "summary_deltas_metric_vs_owner_p25": summary_vs_p25,
        "summary_deltas_readback_long_vs_long_transport_p25": summary_vs_long_p25,
    }
    return classification, interpretation, classifier


def main() -> None:
    step17 = load_step17_module()
    sim = step17.load_sim_module()
    OUT.mkdir(parents=True, exist_ok=True)

    prepared_state, prepare_rows, prepare_config = step17.prepare_state(sim)
    probe_config = step17.window_config(
        sim,
        prepare_config,
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
    )
    probe_state = step17.fork_state_for_config(sim, prepared_state, probe_config)
    near_ids = topology_adjacent_leaf_ids(probe_state.faces)
    ordinary_state = clear_topology_on_same_leaf_complex(prepared_state)

    variants: list[tuple[str, Any, Any]] = [
        ("hard_barrier_control", prepared_state, step17.window_config(sim, prepare_config, topology_coupling_mode="off")),
        (
            "ordinary_open_face_control",
            ordinary_state,
            step17.window_config(
                sim,
                prepare_config,
                split_coupling_mode="off",
                topology_coupling_mode="off",
            ),
        ),
    ]
    permeability_rows = [
        ("owner_p001", 0.001),
        ("owner_p003", 0.003),
        ("owner_p01", 0.01),
        ("owner_p03", 0.03),
        ("owner_p10", 0.10),
        ("owner_p25", 0.25),
        ("owner_p50", 0.50),
        ("open_topology_p100", 1.00),
    ]
    for row_id, permeability in permeability_rows:
        variants.append(
            (
                row_id,
                prepared_state,
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=permeability,
                    topology_owner_boundary_permeability=permeability,
                ),
            )
        )
    for row_id, weight in [
        ("metric_w0p01_p25", 0.01),
        ("metric_w0p03_p25", 0.03),
        ("metric_w0p1_p25", 0.10),
        ("metric_w0p3_p25", 0.30),
        ("metric_w1_p25", 1.00),
    ]:
        variants.append(
            (
                row_id,
                prepared_state,
                step17.window_config(
                    sim,
                    prepare_config,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=0.25,
                    topology_owner_boundary_permeability=0.25,
                    topology_metric_mode="tension_tensor_v1",
                    topology_metric_tensor_weight=weight,
                ),
            )
        )
    long_base = step17.window_config(
        sim,
        prepare_config,
        steps=32,
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
    )
    variants.append(("long_transport_p25", prepared_state, long_base))
    for row_id, weight in [
        ("readback_long_w0p1_p25", 0.10),
        ("readback_long_w1_p25", 1.00),
        ("readback_long_w10_p25", 10.00),
        ("readback_long_w50_p25", 50.00),
    ]:
        variants.append(
            (
                row_id,
                prepared_state,
                step17.window_config(
                    sim,
                    prepare_config,
                    steps=32,
                    topology_coupling_mode="permeability_v1",
                    topology_split_boundary_permeability=0.25,
                    topology_owner_boundary_permeability=0.25,
                    topology_readback_mode="tension_v1",
                    topology_readback_tension_weight=weight,
                ),
            )
        )

    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    configs: dict[str, Any] = {}
    for row_id, source_state, config in variants:
        run_dir = OUT / "runs" / row_id
        state, telemetry = step17.run_window(sim, source_state, config, run_dir)
        rows.append(
            {
                "row_id": row_id,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "initial": telemetry[0],
                "final": telemetry[-1],
                "telemetry": telemetry,
                "clean": clean(telemetry[-1]),
            }
        )
        states[row_id] = state
        configs[row_id] = config

    diagnostics = {
        "prepared": {
            "prepare_config": asdict(prepare_config),
            "telemetry": prepare_rows,
            "split_event_count": len(prepared_state.split_events or []),
            "split_barrier_pair_count": len(prepared_state.split_barrier_pairs or set()),
            "leaf_count": len(prepared_state.leaves),
            "topology_boundary_face_count": len(topology_boundary_faces(probe_state.faces)),
            "topology_adjacent_leaf_count": len(near_ids),
            "topology_adjacent_leaf_ids": sorted(near_ids),
        },
    }
    classification, interpretation, classifier = classify(rows, states, configs, diagnostics, step17)
    summary = {
        "schema_id": "p31_step17b_v7_topology_coupling_control_ladder_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference Step 17 fixture control ladder only",
        "classification": classification,
        "interpretation": interpretation,
        "rows": rows,
        "diagnostics": diagnostics,
        "classifier": classifier,
        "next_step": {
            "id": "Step 18 candidate",
            "title": "Less-selected topology surface repeat",
            "rationale": (
                "If Step 17B confirms the Step 17A fixture boundary, the next rung should test whether "
                "comparable low-gain topology response appears on less selected or self-generated topology "
                "surfaces rather than adding more gain tuning."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# P31 Step 17B - v7 Topology Coupling Control Ladder",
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
        "Owner permeability ladder q_e_l1 vs hard barrier:",
        "",
        "```json",
        json.dumps(classifier["owner_permeability_q_e_l1_vs_hard"], indent=2, sort_keys=True),
        "```",
        "",
        "Owner permeability ladder topology tension:",
        "",
        "```json",
        json.dumps(classifier["owner_permeability_tension_l1"], indent=2, sort_keys=True),
        "```",
        "",
        "Ordinary open vs open topology p100:",
        "",
        "```json",
        json.dumps(classifier["ordinary_open_delta_vs_open_topology_p100"], indent=2, sort_keys=True),
        "```",
        "",
        "Metric regularization audit:",
        "",
        "```json",
        json.dumps(classifier["metric_regularization_audit"], indent=2, sort_keys=True),
        "```",
        "",
        "Readback long-window rows:",
        "",
        "```json",
        json.dumps(
            {
                "signal_rows": classifier["readback_long_signal_rows"],
                "future_consequence_rows": classifier["readback_long_future_consequence_rows"],
                "summary_deltas": classifier["summary_deltas_readback_long_vs_long_transport_p25"],
            },
            indent=2,
            sort_keys=True,
        ),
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
                f"split_owned_leaf_count: {final['split_owned_leaf_count']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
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
