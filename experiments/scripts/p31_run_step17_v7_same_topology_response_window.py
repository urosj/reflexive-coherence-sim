#!/usr/bin/env python3
"""P31 Step 17: v7 same-topology response-window validation.

Step 16 validated the v7 topology bridges as mechanisms. Step 17 asks a
separate question: when the exact same prepared split/topology surface is held
fixed, do the topology bridges participate in a short future response window?

This remains a bounded CPU/reference validation. It is not a native or
self-calibrated topology-memory claim.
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
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
OUT = ROOT / "outputs" / "p31" / "step17-v7-same-topology-response-window-v1"
EPS = 1.0e-12


def load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v7_step17", SIM_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v7_step17"] = module
    spec.loader.exec_module(module)
    return module


def clean(final: dict[str, Any]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["flux_limited_fraction"]) <= 0.10
        and float(final["max_outflow_fraction"]) <= 1.25
        and float(final["det_k_raw_negative_fraction"]) == 0.0
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), EPS)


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


def prepare_state(sim: Any) -> tuple[Any, list[dict[str, Any]], Any]:
    config = sim.VoxelV7Config(
        nx=16,
        ny=16,
        steps=7,
        dt=0.001,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        init_mode="multi_gaussian",
        background=0.45,
        amplitude=0.10,
        sigma=3.0,
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=8,
        refinement_max_level=2,
        split_mode="execute",
        split_start_step=2,
        split_max_events=1,
        split_support_quantile=0.65,
        split_min_leaf_count=4,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=0.0,
        topology_coupling_mode="off",
        snapshot_interval=1,
    )
    state, telemetry = sim.run_simulation(config)
    return state, telemetry, config


def window_config(sim: Any, prepare_config: Any, **overrides: Any) -> Any:
    values = asdict(prepare_config)
    values.update(
        {
            "steps": 8,
            "refinement_mode": "off",
            "refinement_max_events_per_step": 0,
            "split_mode": "off",
            "split_max_events": 0,
            "split_freeze_refinement_after_execute": True,
            "snapshot_interval": 1,
        }
    )
    values.update(overrides)
    return sim.VoxelV7Config(**values)


def fork_state_for_config(sim: Any, prepared_state: Any, config: Any) -> Any:
    state = copy.deepcopy(prepared_state)
    state.faces = sim.build_face_table(state.leaves, config, split_barrier_pairs=state.split_barrier_pairs)
    sim.update_geometry(state.leaves, state.faces, config)
    sim.set_state_faces_from_transport(state, config)
    return state


def run_window(sim: Any, prepared_state: Any, config: Any, output_dir: Path) -> tuple[Any, list[dict[str, Any]]]:
    state = fork_state_for_config(sim, prepared_state, config)
    initial_mass = sim.total_q_e(state.leaves)
    rows = [sim.summarize_state(state, config, initial_mass)]
    initial_refinement_events = len(state.refinement_events or [])
    initial_split_events = len(state.split_events or [])
    for _ in range(int(config.steps)):
        state = sim.step_state(state, config)
        rows.append(sim.summarize_state(state, config, initial_mass))
        if len(state.refinement_events or []) != initial_refinement_events:
            raise RuntimeError("Step 17 response window mutated topology through refinement")
        if len(state.split_events or []) != initial_split_events:
            raise RuntimeError("Step 17 response window mutated topology through split execution")
    sim.serialize_state(state, config, output_dir, rows)
    return state, rows


def leaf_delta_metrics(base_state: Any, variant_state: Any, near_ids: set[int]) -> dict[str, float]:
    base = base_state.leaves
    variant = variant_state.leaves
    common = set(base) & set(variant)
    if common != set(base) or common != set(variant):
        return {
            "same_leaf_ids": 0.0,
            "q_e_l1_total": math.inf,
            "c_l1_total": math.inf,
            "near_q_e_l1_mean": math.inf,
            "far_q_e_l1_mean": math.inf,
            "near_operator_det_l1_mean": math.inf,
            "far_operator_det_l1_mean": math.inf,
            "near_rb_norm_l1_mean": math.inf,
            "far_rb_norm_l1_mean": math.inf,
            "near_dominance_q_e": 0.0,
            "near_dominance_operator_det": 0.0,
            "near_dominance_rb": 0.0,
        }
    near = common & near_ids
    far = common - near

    def values(ids: set[int], field: str) -> list[float]:
        if field == "rb_norm":
            return [
                abs(
                    math.sqrt(variant[i].rb_x * variant[i].rb_x + variant[i].rb_y * variant[i].rb_y)
                    - math.sqrt(base[i].rb_x * base[i].rb_x + base[i].rb_y * base[i].rb_y)
                )
                for i in ids
            ]
        return [abs(float(getattr(variant[i], field)) - float(getattr(base[i], field))) for i in ids]

    def mean(ids: set[int], field: str) -> float:
        vals = values(ids, field)
        return float(np.mean(vals)) if vals else 0.0

    near_q = mean(near, "q_e")
    far_q = mean(far, "q_e")
    near_op = mean(near, "operator_det_k")
    far_op = mean(far, "operator_det_k")
    near_rb = mean(near, "rb_norm")
    far_rb = mean(far, "rb_norm")
    return {
        "same_leaf_ids": 1.0,
        "common_leaf_count": float(len(common)),
        "near_leaf_count": float(len(near)),
        "far_leaf_count": float(len(far)),
        "q_e_l1_total": float(sum(abs(variant[i].q_e - base[i].q_e) for i in common)),
        "c_l1_total": float(sum(abs(variant[i].c - base[i].c) for i in common)),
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


FIELDS = [
    "q_e_rel_error",
    "face_flux_l1",
    "topology_boundary_tension_l1",
    "topology_readback_tension_signal_l1",
    "topology_tensor_norm_max",
    "rb_vector_norm_p95",
    "rb_term_trace_p95",
    "det_k_raw_mean",
    "operator_det_k_mean",
    "split_pressure_max",
    "c_max",
    "top_1pct_q_e_fraction",
]


def classify(
    rows: list[dict[str, Any]],
    diagnostics: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    base = by_id["hard_barrier_control"]["final"]
    deltas = {
        row_id: {field: rel_delta(float(row["final"][field]), float(base[field])) for field in FIELDS}
        for row_id, row in by_id.items()
        if row_id != "hard_barrier_control"
    }
    leaf_deltas = diagnostics["leaf_deltas_vs_hard_barrier"]
    material_qe_rows = [
        row_id
        for row_id, metrics in leaf_deltas.items()
        if float(metrics["q_e_l1_total"]) > 1.0e-6
    ]
    localized_operator_rows = [
        row_id
        for row_id, metrics in leaf_deltas.items()
        if float(metrics["near_dominance_operator_det"]) >= 2.0
        and float(metrics["near_operator_det_l1_mean"]) > 1.0e-6
    ]
    localized_readback_rows = [
        row_id
        for row_id, metrics in leaf_deltas.items()
        if float(metrics["near_dominance_rb"]) >= 2.0
        and float(metrics["near_rb_norm_l1_mean"]) > 1.0e-6
    ]
    checks = {
        "prepared_split_exists": bool(diagnostics["prepared"]["split_event_count"] >= 1),
        "prepared_topology_boundary_exists": bool(diagnostics["prepared"]["topology_boundary_face_count"] > 0),
        "all_clean": all(bool(row["clean"]) for row in rows),
        "same_leaf_ids_all_rows": all(
            float(metrics["same_leaf_ids"]) == 1.0 for metrics in leaf_deltas.values()
        ),
        "response_window_topology_fixed": all(
            int(row["final"]["refinement_event_count"]) == int(row["initial"]["refinement_event_count"])
            and int(row["final"]["split_event_count"]) == int(row["initial"]["split_event_count"])
            for row in rows
        ),
        "topology_tension_present_in_enabled_rows": all(
            float(row["final"]["topology_boundary_tension_l1"]) > 0.0
            for row in rows
            if row["row_id"] != "hard_barrier_control"
        ),
        "material_future_qe_response": bool(material_qe_rows),
        "localized_operator_or_readback_response": bool(localized_operator_rows or localized_readback_rows),
    }
    if all(checks.values()):
        return (
            "step17_v7_same_topology_response_window_participation_gain_calibrated_pass",
            "With the same prepared topology held fixed, topology-enabled forks produce clean future "
            "trajectory differences relative to the hard-barrier control. Operator/readback deltas are "
            "topology-local in at least one bridge row, so Step 17 supports response-window participation. "
            "The claim remains gain-calibrated and bounded; it is not native or self-calibrated topology memory.",
            {
                "checks": checks,
                "summary_deltas_vs_hard_barrier": deltas,
                "material_qe_rows": material_qe_rows,
                "localized_operator_rows": localized_operator_rows,
                "localized_readback_rows": localized_readback_rows,
            },
        )
    return (
        "step17_v7_same_topology_response_window_participation_incomplete",
        "The same-topology response-window gates did not all pass. The result remains diagnostic.",
        {
            "checks": checks,
            "summary_deltas_vs_hard_barrier": deltas,
            "material_qe_rows": material_qe_rows,
            "localized_operator_rows": localized_operator_rows,
            "localized_readback_rows": localized_readback_rows,
        },
    )


def main() -> None:
    sim = load_sim_module()
    OUT.mkdir(parents=True, exist_ok=True)

    prepared_state, prepare_rows, prepare_config = prepare_state(sim)
    probe_config = window_config(
        sim,
        prepare_config,
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
    )
    probe_state = fork_state_for_config(sim, prepared_state, probe_config)
    near_ids = topology_adjacent_leaf_ids(probe_state.faces)

    variants = [
        ("hard_barrier_control", window_config(sim, prepare_config, topology_coupling_mode="off")),
        (
            "permeability_p25",
            window_config(
                sim,
                prepare_config,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
            ),
        ),
        (
            "permeability_p50",
            window_config(
                sim,
                prepare_config,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.50,
                topology_owner_boundary_permeability=0.50,
            ),
        ),
        (
            "readback_w100_p25",
            window_config(
                sim,
                prepare_config,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=100.0,
            ),
        ),
        (
            "metric_w100_p25",
            window_config(
                sim,
                prepare_config,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=100.0,
            ),
        ),
        (
            "combined_w100_p25",
            window_config(
                sim,
                prepare_config,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=100.0,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=100.0,
            ),
        ),
    ]

    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    for row_id, config in variants:
        run_dir = OUT / "runs" / row_id
        state, telemetry = run_window(sim, prepared_state, config, run_dir)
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

    base_state = states["hard_barrier_control"]
    leaf_deltas = {
        row_id: leaf_delta_metrics(base_state, state, near_ids)
        for row_id, state in states.items()
        if row_id != "hard_barrier_control"
    }
    diagnostics = {
        "prepared": {
            "prepare_config": asdict(prepare_config),
            "telemetry": prepare_rows,
            "split_event_count": len(prepared_state.split_events or []),
            "split_barrier_pair_count": len(prepared_state.split_barrier_pairs or set()),
            "leaf_count": len(prepared_state.leaves),
            "topology_boundary_face_count": len(topology_boundary_faces(probe_state.faces)),
            "topology_adjacent_leaf_count": len(near_ids),
        },
        "leaf_deltas_vs_hard_barrier": leaf_deltas,
    }
    classification, interpretation, classifier = classify(rows, diagnostics)
    summary = {
        "schema_id": "p31_step17_v7_same_topology_response_window_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference same-topology response-window validation only",
        "classification": classification,
        "interpretation": interpretation,
        "rows": rows,
        "diagnostics": diagnostics,
        "classifier": classifier,
        "next_step": {
            "id": "Step 18",
            "title": "Lower-gain/native boundary selection",
            "rationale": (
                "If Step 17 passes, the bridge participates in a response window under bounded, explicit gains. "
                "The next rung should not declare native topology memory; it should test whether lower-gain or "
                "self-generated topology surfaces express the same response without explicit amplification."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# P31 Step 17 - v7 Same-Topology Response Window",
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
        "Classifier:",
        "",
        "```json",
        json.dumps(classifier, indent=2, sort_keys=True),
        "```",
        "",
        "Prepared topology:",
        "",
        "```json",
        json.dumps(diagnostics["prepared"], indent=2, sort_keys=True),
        "```",
        "",
        "Leaf deltas vs hard-barrier control:",
        "",
        "```json",
        json.dumps(leaf_deltas, indent=2, sort_keys=True),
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
                f"face_flux_l1: {final['face_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"rb_term_trace_p95: {final['rb_term_trace_p95']}",
                f"operator_det_k_mean: {final['operator_det_k_mean']}",
                f"split_pressure_max: {final['split_pressure_max']}",
                f"top_1pct_q_e_fraction: {final['top_1pct_q_e_fraction']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
