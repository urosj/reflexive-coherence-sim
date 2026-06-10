#!/usr/bin/env python3
"""P31 Step 22: topology efficacy negative-control completion.

Step 21 produced a bounded efficacy packet but recorded two missing controls:
wrong-boundary topology masks and shuffled owner labels. Step 22 adds those
controls on the same fixed prepared topology window used by Step 17B. The goal
is relation-specificity, not a new topology mechanism.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
STEP17_PATH = ROOT / "experiments" / "scripts" / "p31_run_step17_v7_same_topology_response_window.py"
OUT = ROOT / "outputs" / "p31" / "step22-topology-negative-control-completion-v1"
EPS = 1.0e-12


def load_step17_module() -> Any:
    spec = importlib.util.spec_from_file_location("p31_step17_helpers_for_22", STEP17_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {STEP17_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["p31_step17_helpers_for_22"] = module
    spec.loader.exec_module(module)
    return module


def clear_topology(state: Any) -> Any:
    cleared = copy.deepcopy(state)
    cleared.split_barrier_pairs = set()
    for leaf in cleared.leaves.values():
        leaf.split_owner = "none"
    return cleared


def topology_pair(face: Any) -> tuple[int, int]:
    return tuple(sorted((int(face.left_leaf_id), int(face.right_leaf_id))))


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


def rebuild_state_for_config(sim: Any, state: Any, config: Any) -> Any:
    rebuilt = copy.deepcopy(state)
    rebuilt.faces = sim.build_face_table(rebuilt.leaves, config, split_barrier_pairs=rebuilt.split_barrier_pairs)
    sim.update_geometry(rebuilt.leaves, rebuilt.faces, config)
    sim.set_state_faces_from_transport(rebuilt, config)
    return rebuilt


def choose_wrong_boundary_pairs(
    sim: Any,
    prepared_state: Any,
    config: Any,
    true_pairs: set[tuple[int, int]],
    true_near_ids: set[int],
    count: int,
) -> tuple[set[tuple[int, int]], dict[str, Any]]:
    cleared = clear_topology(prepared_state)
    open_state = rebuild_state_for_config(sim, cleared, config)
    true_state = rebuild_state_for_config(sim, prepared_state, config)
    true_faces = topology_boundary_faces(true_state.faces)
    target_flux = float(np.mean([abs(face.base_face_flux) for face in true_faces])) if true_faces else 0.0
    true_x = float(np.mean([prepared_state.leaves[i].center_x for i in true_near_ids])) if true_near_ids else 0.0
    true_y = float(np.mean([prepared_state.leaves[i].center_y for i in true_near_ids])) if true_near_ids else 0.0

    scored: list[tuple[float, float, tuple[int, int], Any]] = []
    for face in open_state.faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        pair = topology_pair(face)
        if pair in true_pairs:
            continue
        if int(face.left_leaf_id) in true_near_ids or int(face.right_leaf_id) in true_near_ids:
            continue
        if face.topology_state not in {"internal", "same_owner"}:
            continue
        left = open_state.leaves[int(face.left_leaf_id)]
        right = open_state.leaves[int(face.right_leaf_id)]
        cx = 0.5 * (left.center_x + right.center_x)
        cy = 0.5 * (left.center_y + right.center_y)
        distance = math.hypot(cx - true_x, cy - true_y)
        flux_gap = abs(abs(float(face.face_flux)) - target_flux)
        scored.append((flux_gap, -distance, pair, face))

    selected: set[tuple[int, int]] = set()
    used_leaves: set[int] = set()
    for _flux_gap, _neg_distance, pair, face in sorted(scored):
        if int(face.left_leaf_id) in used_leaves or int(face.right_leaf_id) in used_leaves:
            continue
        selected.add(pair)
        used_leaves.add(int(face.left_leaf_id))
        used_leaves.add(int(face.right_leaf_id))
        if len(selected) >= count:
            break
    if len(selected) < count:
        for _flux_gap, _neg_distance, pair, _face in sorted(scored):
            selected.add(pair)
            if len(selected) >= count:
                break

    return selected, {
        "requested_pair_count": count,
        "selected_pair_count": len(selected),
        "true_boundary_base_flux_abs_mean": target_flux,
        "true_topology_adjacent_leaf_count": len(true_near_ids),
        "selection_rule": "flux_matched_non_adjacent_internal_faces",
        "selected_pairs": sorted([list(pair) for pair in selected]),
    }


def wrong_boundary_state(prepared_state: Any, wrong_pairs: set[tuple[int, int]]) -> Any:
    state = clear_topology(prepared_state)
    state.split_barrier_pairs = set(wrong_pairs)
    return state


def shuffled_owner_state(prepared_state: Any) -> tuple[Any, dict[str, Any]]:
    state = copy.deepcopy(prepared_state)
    state.split_barrier_pairs = set()
    owned_ids = sorted([leaf_id for leaf_id, leaf in state.leaves.items() if leaf.split_owner != "none"])
    original_labels = [state.leaves[leaf_id].split_owner for leaf_id in owned_ids]
    rng = np.random.default_rng(22031)
    shuffled_labels = list(original_labels)
    for _ in range(16):
        rng.shuffle(shuffled_labels)
        changed = sum(a != b for a, b in zip(original_labels, shuffled_labels))
        if changed >= max(1, int(0.75 * len(original_labels))):
            break
    for leaf_id, label in zip(owned_ids, shuffled_labels):
        state.leaves[leaf_id].split_owner = label
    return state, {
        "owned_leaf_count": len(owned_ids),
        "label_counts_before": {label: original_labels.count(label) for label in sorted(set(original_labels))},
        "label_counts_after": {label: shuffled_labels.count(label) for label in sorted(set(shuffled_labels))},
        "changed_label_count": sum(a != b for a, b in zip(original_labels, shuffled_labels)),
        "split_barrier_pairs_cleared": True,
    }


def run_window_from_state(
    sim: Any,
    step17: Any,
    row_id: str,
    initial_state: Any,
    config: Any,
) -> tuple[Any, dict[str, Any]]:
    run_dir = OUT / "runs" / row_id
    state, telemetry = step17.run_window(sim, initial_state, config, run_dir)
    row = {
        "row_id": row_id,
        "output_dir": str(run_dir.relative_to(ROOT)),
        "config": asdict(config),
        "initial": telemetry[0],
        "final": telemetry[-1],
        "telemetry": telemetry,
        "clean": clean(telemetry[-1]),
    }
    return state, row


def final_topology_diagnostics(state: Any) -> dict[str, Any]:
    faces = topology_boundary_faces(state.faces)
    return {
        "topology_boundary_face_count": len(faces),
        "topology_adjacent_leaf_count": len(topology_adjacent_leaf_ids(state.faces)),
        "topology_split_boundary_face_count": sum(1 for face in faces if face.topology_state == "split_boundary"),
        "topology_owner_boundary_face_count": sum(1 for face in faces if face.topology_state == "owner_boundary"),
        "topology_boundary_pairs": sorted([list(topology_pair(face)) for face in faces]),
    }


def row_packet(
    step17: Any,
    hard_state: Any,
    open_state: Any,
    row_state: Any,
    true_near_ids: set[int],
    row_near_ids: set[int],
) -> dict[str, Any]:
    return {
        "vs_hard_true_region": step17.leaf_delta_metrics(hard_state, row_state, true_near_ids),
        "vs_hard_own_region": step17.leaf_delta_metrics(hard_state, row_state, row_near_ids),
        "vs_open_true_region": step17.leaf_delta_metrics(open_state, row_state, true_near_ids),
        "vs_open_own_region": step17.leaf_delta_metrics(open_state, row_state, row_near_ids),
        "own_near_leaf_count": len(row_near_ids),
    }


def packet_like(metrics: dict[str, float], true_reference: dict[str, float] | None = None) -> bool:
    operator_ok = (
        float(metrics["near_operator_det_l1_mean"]) > 1.0e-3
        and float(metrics["near_dominance_operator_det"]) >= 2.0
    )
    q_ok = float(metrics["q_e_l1_total"]) > 1.0e-6
    if true_reference is not None:
        operator_ok = operator_ok and float(metrics["near_operator_det_l1_mean"]) >= 0.50 * float(
            true_reference["near_operator_det_l1_mean"]
        )
        q_ok = q_ok and float(metrics["near_q_e_l1_mean"]) >= 0.50 * float(true_reference["near_q_e_l1_mean"])
    return operator_ok and q_ok


def classify(
    rows: list[dict[str, Any]],
    states: dict[str, Any],
    diagnostics: dict[str, Any],
    packets: dict[str, Any],
) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    true_region = packets["true_topology_mask"]["vs_open_true_region"]
    row_region_packet_like = {
        row_id: packet_like(packet["vs_open_own_region"])
        for row_id, packet in packets.items()
        if row_id not in {"hard_barrier_control", "ordinary_open_face_control"}
    }
    true_region_packet_like = {
        row_id: packet_like(packet["vs_open_true_region"], true_region)
        for row_id, packet in packets.items()
        if row_id not in {"hard_barrier_control", "ordinary_open_face_control"}
    }
    wrong_controls_fail_true_region = not true_region_packet_like["wrong_boundary_mask"] and not true_region_packet_like[
        "shuffled_owner_labels"
    ]
    wrong_controls_have_wrong_or_scrambled_surface = (
        diagnostics["final_topology"]["wrong_boundary_mask"]["topology_boundary_face_count"] > 0
        and diagnostics["final_topology"]["shuffled_owner_labels"]["topology_boundary_face_count"] > 0
    )
    ordinary_final = by_id["ordinary_open_face_control"]["final"]
    checks = {
        "all_clean": all(bool(row["clean"]) for row in rows),
        "all_q_e_conserved": all(float(row["final"]["q_e_rel_error"]) <= 1.0e-12 for row in rows),
        "same_leaf_ids_all_compared_rows": all(
            float(packet["vs_hard_true_region"]["same_leaf_ids"]) == 1.0 for packet in packets.values()
        ),
        "response_window_topology_fixed": all(
            int(row["final"]["refinement_event_count"]) == int(row["initial"]["refinement_event_count"])
            and int(row["final"]["split_event_count"]) == int(row["initial"]["split_event_count"])
            for row in rows
        ),
        "true_topology_packet_present": row_region_packet_like["true_topology_mask"]
        and true_region_packet_like["true_topology_mask"]
        and float(by_id["true_topology_mask"]["final"]["topology_readback_tension_signal_l1"]) > 0.0
        and float(by_id["true_topology_mask"]["final"]["topology_tensor_norm_max"]) > 0.0,
        "ordinary_open_has_no_topology_channel": int(ordinary_final["topology_owner_boundary_face_count"])
        + int(ordinary_final["topology_split_boundary_face_count"])
        == 0
        and float(ordinary_final["topology_tensor_norm_max"]) == 0.0
        and float(ordinary_final["topology_readback_tension_signal_l1"]) == 0.0,
        "wrong_controls_have_boundary_surfaces": wrong_controls_have_wrong_or_scrambled_surface,
        "wrong_controls_fail_true_region_packet": wrong_controls_fail_true_region,
        "wrong_controls_localize_to_own_or_scrambled_regions": row_region_packet_like["wrong_boundary_mask"]
        or row_region_packet_like["shuffled_owner_labels"],
    }
    if (
        checks["all_clean"]
        and checks["all_q_e_conserved"]
        and checks["same_leaf_ids_all_compared_rows"]
        and checks["response_window_topology_fixed"]
        and checks["true_topology_packet_present"]
        and checks["ordinary_open_has_no_topology_channel"]
        and checks["wrong_controls_have_boundary_surfaces"]
        and checks["wrong_controls_fail_true_region_packet"]
    ):
        classification = "topology_efficacy_relation_specific_negative_controls_pass"
        interpretation = (
            "Step 22 completes the main negative controls for the Step 21 packet on a fixed prepared topology. "
            "The true topology relation produces the transport/operator/readback packet, ordinary open face has "
            "no topology channel, and wrong-boundary/shuffled-owner controls do not reproduce the packet in the "
            "true topology region. Their effects either attenuate or localize to their own artificial relation. "
            "This supports relation-specific declared constitutive-surface efficacy, not native memory or abundance."
        )
    else:
        classification = "topology_efficacy_relation_specific_negative_controls_incomplete"
        interpretation = (
            "Step 22 did not satisfy the relation-specific negative-control gates. The Step 21 packet remains "
            "bounded but not completed by wrong-boundary/shuffled-owner controls."
        )
    classifier = {
        "checks": checks,
        "row_region_packet_like": row_region_packet_like,
        "true_region_packet_like": true_region_packet_like,
        "relation_specificity": {
            "true_region_reference": true_region,
            "baseline": "ordinary_open_face_control",
            "hard_barrier_retained_as_endpoint_control": True,
            "wrong_boundary_true_region": packets["wrong_boundary_mask"]["vs_open_true_region"],
            "wrong_boundary_own_region": packets["wrong_boundary_mask"]["vs_open_own_region"],
            "shuffled_owner_true_region": packets["shuffled_owner_labels"]["vs_open_true_region"],
            "shuffled_owner_own_region": packets["shuffled_owner_labels"]["vs_open_own_region"],
        },
    }
    return classification, interpretation, classifier


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 22 - Topology Negative-Control Completion",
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
        "Classifier:",
        "",
        "```json",
        json.dumps(summary["classifier"], indent=2, sort_keys=True),
        "```",
        "",
        "Control construction:",
        "",
        "```json",
        json.dumps(summary["control_construction"], indent=2, sort_keys=True),
        "```",
        "",
        "Final topology diagnostics:",
        "",
        "```json",
        json.dumps(summary["diagnostics"]["final_topology"], indent=2, sort_keys=True),
        "```",
        "",
        "Packets:",
        "",
        "```json",
        json.dumps(summary["packets"], indent=2, sort_keys=True),
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in summary["rows"]:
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
                f"topology_boundary_actual_flux_l1: {final['topology_boundary_actual_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"operator_det_k_mean: {final['operator_det_k_mean']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    step17 = load_step17_module()
    sim = step17.load_sim_module()
    prepared_state, prepare_rows, prepare_config = step17.prepare_state(sim)
    coupled_config = step17.window_config(
        sim,
        prepare_config,
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
        topology_readback_mode="tension_v1",
        topology_readback_tension_weight=50.0,
        topology_metric_mode="tension_tensor_v1",
        topology_metric_tensor_weight=0.01,
    )
    hard_config = step17.window_config(sim, prepare_config, topology_coupling_mode="off")
    true_probe = rebuild_state_for_config(sim, prepared_state, coupled_config)
    true_faces = topology_boundary_faces(true_probe.faces)
    true_pairs = {topology_pair(face) for face in true_faces}
    true_near_ids = topology_adjacent_leaf_ids(true_probe.faces)
    wrong_pair_count = len(true_faces)
    wrong_pairs, wrong_selection = choose_wrong_boundary_pairs(
        sim,
        prepared_state,
        coupled_config,
        true_pairs,
        true_near_ids,
        wrong_pair_count,
    )
    wrong_state = wrong_boundary_state(prepared_state, wrong_pairs)
    shuffled_state, shuffle_diagnostics = shuffled_owner_state(prepared_state)
    ordinary_open_state = clear_topology(prepared_state)

    variants = [
        ("hard_barrier_control", prepared_state, hard_config),
        ("ordinary_open_face_control", ordinary_open_state, coupled_config),
        ("true_topology_mask", prepared_state, coupled_config),
        ("wrong_boundary_mask", wrong_state, coupled_config),
        ("shuffled_owner_labels", shuffled_state, coupled_config),
    ]

    rows: list[dict[str, Any]] = []
    states: dict[str, Any] = {}
    for row_id, state, config in variants:
        final_state, row = run_window_from_state(sim, step17, row_id, state, config)
        rows.append(row)
        states[row_id] = final_state

    hard_state = states["hard_barrier_control"]
    open_state = states["ordinary_open_face_control"]
    row_near_ids = {
        row_id: topology_adjacent_leaf_ids(state.faces)
        for row_id, state in states.items()
    }
    packets = {
        row_id: row_packet(step17, hard_state, open_state, state, true_near_ids, row_near_ids[row_id])
        for row_id, state in states.items()
    }
    diagnostics = {
        "prepared": {
            "prepare_config": asdict(prepare_config),
            "telemetry": prepare_rows,
            "leaf_count": len(prepared_state.leaves),
            "split_event_count": len(prepared_state.split_events or []),
            "true_topology_boundary_face_count": len(true_faces),
            "true_topology_adjacent_leaf_count": len(true_near_ids),
            "true_topology_pairs": sorted([list(pair) for pair in true_pairs]),
        },
        "final_topology": {row_id: final_topology_diagnostics(state) for row_id, state in states.items()},
        "row_near_leaf_counts": {row_id: len(ids) for row_id, ids in row_near_ids.items()},
    }
    control_construction = {
        "wrong_boundary_mask": wrong_selection,
        "shuffled_owner_labels": shuffle_diagnostics,
        "ordinary_open_face": "cleared split_barrier_pairs and split_owner labels on same leaf complex",
        "true_topology_mask": "unchanged prepared split_barrier_pairs and split_owner labels",
    }
    classification, interpretation, classifier = classify(rows, states, diagnostics, packets)
    summary = {
        "schema_id": "p31_step22_topology_negative_control_completion_summary",
        "status": "completed",
        "classification": classification,
        "interpretation": interpretation,
        "claim_ceiling": (
            "P31 fixed prepared topology negative-control completion only. Supports relation-specific declared "
            "constitutive-surface efficacy if gates pass; does not support native topology memory, self-calibrated "
            "geometry, identity, reproduction, abundance, or experience claims."
        ),
        "rows": rows,
        "control_construction": control_construction,
        "diagnostics": diagnostics,
        "packets": packets,
        "classifier": classifier,
        "next_step": {
            "id": "Step 23 candidate",
            "title": "Native topology-function target declaration",
            "rationale": (
                "If relation-specific efficacy passes, the next branch should declare which topology function would "
                "need to become endogenous before testing native memory, recurrence, or abundance. Do not add more "
                "mechanics without a native-function target."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
