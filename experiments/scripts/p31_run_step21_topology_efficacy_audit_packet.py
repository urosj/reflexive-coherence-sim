#!/usr/bin/env python3
"""P31 Step 21: topology efficacy audit packet.

This is an analysis-only packet over existing v7 evidence. It adapts the
Paper-14 readback audit discipline to topology/readback efficacy without adding
new topology mechanics and without importing experience, identity, or native
memory claims.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step21-topology-efficacy-audit-packet-v1"

STEP17B = ROOT / "outputs" / "p31" / "step17b-v7-topology-coupling-control-ladder-v1" / "summary.json"
STEP18A = ROOT / "outputs" / "p31" / "step18a-v7-self-generated-topology-fixture-diversification-v1" / "summary.json"
STEP19 = ROOT / "outputs" / "p31" / "step19-topology-response-taxonomy-claim-review-v1" / "summary.json"
STEP20 = ROOT / "outputs" / "p31" / "step20-legacy-readback-reuse-audit-v1" / "summary.json"

EPS = 1.0e-12
TRAJECTORY_FIELDS = [
    "face_flux_l1",
    "topology_boundary_actual_flux_l1",
    "topology_boundary_base_flux_l1",
    "topology_boundary_tension_l1",
    "topology_tensor_norm_max",
    "topology_readback_tension_signal_l1",
    "operator_det_k_mean",
    "rb_vector_norm_p95",
    "top_1pct_q_e_fraction",
]
TRAJECTORY_THRESHOLDS = {
    "face_flux_l1": 1.0e-6,
    "topology_boundary_actual_flux_l1": 1.0e-9,
    "topology_boundary_base_flux_l1": 1.0e-9,
    "topology_boundary_tension_l1": 1.0e-9,
    "topology_tensor_norm_max": 1.0e-9,
    "topology_readback_tension_signal_l1": 1.0e-9,
    "operator_det_k_mean": 1.0e-6,
    "rb_vector_norm_p95": 1.0e-6,
    "top_1pct_q_e_fraction": 1.0e-8,
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def first_nonzero_step(telemetry: list[dict[str, Any]], field: str, threshold: float = 0.0) -> int | None:
    for row in telemetry:
        if abs(float(row.get(field, 0.0))) > threshold:
            return int(row["step"])
    return None


def trajectory_delta(row: dict[str, Any], base_row: dict[str, Any]) -> dict[str, Any]:
    row_by_step = {int(item["step"]): item for item in row["telemetry"]}
    base_by_step = {int(item["step"]): item for item in base_row["telemetry"]}
    common_steps = sorted(set(row_by_step) & set(base_by_step))
    max_abs_delta: dict[str, float] = {}
    first_material_step_by_field: dict[str, int | None] = {}
    for field in TRAJECTORY_FIELDS:
        deltas = [
            abs(float(row_by_step[step].get(field, 0.0)) - float(base_by_step[step].get(field, 0.0)))
            for step in common_steps
        ]
        max_abs_delta[field] = float(max(deltas, default=0.0))
        first_step = None
        for step in common_steps:
            delta = abs(float(row_by_step[step].get(field, 0.0)) - float(base_by_step[step].get(field, 0.0)))
            if delta > TRAJECTORY_THRESHOLDS[field]:
                first_step = step
                break
        first_material_step_by_field[field] = first_step
    any_steps = [step for step in first_material_step_by_field.values() if step is not None]
    return {
        "reference_row": base_row["row_id"],
        "variant_row": row["row_id"],
        "common_step_count": len(common_steps),
        "first_material_step_any_field": min(any_steps) if any_steps else None,
        "first_material_step_by_field": first_material_step_by_field,
        "max_abs_delta": max_abs_delta,
    }


def row_run_dir(row: dict[str, Any]) -> Path:
    return ROOT / row["output_dir"]


def topology_face_alignment_proxy(row: dict[str, Any]) -> dict[str, Any]:
    run_dir = row_run_dir(row)
    face_rows = load_jsonl(run_dir / "face_table.jsonl")
    leaf_rows = {int(item["leaf_id"]): item for item in load_jsonl(run_dir / "leaf_table.jsonl")}
    topology_faces = [
        face
        for face in face_rows
        if face.get("right_leaf_id") is not None
        and face.get("topology_state") in {"split_boundary", "owner_boundary"}
    ]
    all_face_flux_l1 = sum(abs(float(face.get("face_flux", 0.0))) for face in face_rows)
    topology_flux_l1 = sum(abs(float(face.get("face_flux", 0.0))) for face in topology_faces)
    topology_base_flux_l1 = sum(abs(float(face.get("base_face_flux", 0.0))) for face in topology_faces)
    topology_tension_l1 = sum(abs(float(face.get("topology_tension", 0.0))) for face in topology_faces)
    axis_counts = {"x": 0, "y": 0}
    rb_alignments: list[float] = []
    j_alignments: list[float] = []
    tensor_normal_fractions: list[float] = []

    def add_leaf_alignment(leaf: dict[str, Any], axis: str) -> None:
        rb_x = float(leaf.get("rb_x", 0.0))
        rb_y = float(leaf.get("rb_y", 0.0))
        rb_norm = math.hypot(rb_x, rb_y)
        if rb_norm > EPS:
            rb_alignments.append(abs(rb_x if axis == "x" else rb_y) / rb_norm)

        j_x = float(leaf.get("j_x", 0.0))
        j_y = float(leaf.get("j_y", 0.0))
        j_norm = math.hypot(j_x, j_y)
        if j_norm > EPS:
            j_alignments.append(abs(j_x if axis == "x" else j_y) / j_norm)

        t_xx = float(leaf.get("topo_tensor_xx", 0.0))
        t_xy = float(leaf.get("topo_tensor_xy", 0.0))
        t_yy = float(leaf.get("topo_tensor_yy", 0.0))
        fro = math.sqrt(t_xx * t_xx + 2.0 * t_xy * t_xy + t_yy * t_yy)
        if fro > EPS:
            ntn = abs(t_xx if axis == "x" else t_yy)
            tensor_normal_fractions.append(ntn / fro)

    for face in topology_faces:
        axis = str(face.get("axis", ""))
        if axis in axis_counts:
            axis_counts[axis] += 1
        left = leaf_rows.get(int(face["left_leaf_id"]))
        right = leaf_rows.get(int(face["right_leaf_id"]))
        if left is not None and axis in {"x", "y"}:
            add_leaf_alignment(left, axis)
        if right is not None and axis in {"x", "y"}:
            add_leaf_alignment(right, axis)

    def mean(values: list[float]) -> float | None:
        if not values:
            return None
        return float(sum(values) / len(values))

    return {
        "topology_boundary_face_count": len(topology_faces),
        "axis_counts": axis_counts,
        "topology_boundary_flux_l1": float(topology_flux_l1),
        "topology_boundary_base_flux_l1": float(topology_base_flux_l1),
        "topology_boundary_tension_l1_from_faces": float(topology_tension_l1),
        "topology_boundary_flux_fraction_of_all_faces": float(topology_flux_l1 / max(all_face_flux_l1, EPS)),
        "flux_attenuation_actual_over_base": float(topology_flux_l1 / max(topology_base_flux_l1, EPS)),
        "rb_vector_boundary_normal_alignment_mean": mean(rb_alignments),
        "j_vector_boundary_normal_alignment_mean": mean(j_alignments),
        "topology_tensor_boundary_normal_fraction_mean": mean(tensor_normal_fractions),
        "alignment_proxy_scope": "final face/leaf table endpoint proxy only",
    }


def fixture_packet(fixture: dict[str, Any]) -> dict[str, Any]:
    rows = {row["row_id"]: row for row in fixture["rows"]}
    classifier = fixture["classifier"]
    hard = rows["hard_barrier_control"]
    owner = rows["owner_p25"]
    metric = rows["metric_w0p01_p25"]
    readback = rows["readback_w50_p25"]
    combined = rows["combined_w1_p25"]
    open_row = rows["open_topology_p100"]

    final_owner = owner["final"]
    final_metric = metric["final"]
    final_readback = readback["final"]
    final_combined = combined["final"]

    channel_presence = {
        "topology_boundary_face_count": int(final_owner["topology_owner_boundary_face_count"])
        + int(final_owner["topology_split_boundary_face_count"]),
        "topology_owner_boundary_face_count": int(final_owner["topology_owner_boundary_face_count"]),
        "topology_split_boundary_face_count": int(final_owner["topology_split_boundary_face_count"]),
        "topology_boundary_tension_l1": float(final_owner["topology_boundary_tension_l1"]),
        "topology_tensor_norm_max_metric_row": float(final_metric["topology_tensor_norm_max"]),
        "topology_readback_signal_l1_readback_row": float(final_readback["topology_readback_tension_signal_l1"]),
        "topology_readback_signal_l1_combined_row": float(final_combined["topology_readback_tension_signal_l1"]),
        "topology_surface_present": bool(classifier["checks"]["generated_topology_tension_present"]),
        "topology_tensor_present": float(final_metric["topology_tensor_norm_max"]) > 0.0
        or float(final_combined["topology_tensor_norm_max"]) > 0.0,
        "topology_readback_signal_present": float(final_readback["topology_readback_tension_signal_l1"]) > 0.0
        or float(final_combined["topology_readback_tension_signal_l1"]) > 0.0,
    }

    operator_sensitivity = {
        "operator_localized_rows_vs_hard": classifier["operator_localized_rows"],
        "material_metric_rows_vs_owner_p25": classifier["material_metric_rows"],
        "metric_geometry_delta_vs_owner_p25": classifier["geometry_deltas_vs_owner_p25"].get("metric_w0p01_p25", {}),
        "combined_geometry_delta_vs_owner_p25": classifier["geometry_deltas_vs_owner_p25"].get("combined_w1_p25", {}),
        "regularization_audit": classifier["regularization_audit"],
        "metric_regularization_floor_not_dominant": bool(
            classifier["checks"]["metric_regularization_floor_not_dominant"]
        ),
        "operator_sensitive": bool(classifier["checks"]["self_generated_metric_response"]),
    }

    transport_sensitivity = {
        "material_transport_rows_vs_hard": classifier["material_transport_rows"],
        "q_localized_transport_rows_endpoint_only": classifier["q_localized_transport_rows"],
        "owner_p001_q_delta_vs_hard": classifier["geometry_deltas_vs_hard_barrier"].get("owner_p001", {}),
        "owner_p25_q_delta_vs_hard": classifier["geometry_deltas_vs_hard_barrier"].get("owner_p25", {}),
        "open_topology_q_delta_vs_hard": classifier["geometry_deltas_vs_hard_barrier"].get("open_topology_p100", {}),
        "hard_barrier_topology_boundary_actual_flux_l1": float(hard["final"]["topology_boundary_actual_flux_l1"]),
        "owner_p25_topology_boundary_actual_flux_l1": float(final_owner["topology_boundary_actual_flux_l1"]),
        "open_topology_topology_boundary_actual_flux_l1": float(open_row["final"]["topology_boundary_actual_flux_l1"]),
        "transport_sensitive": bool(classifier["checks"]["self_generated_transport_response"]),
        "q_locality_scope": "endpoint-only geometry delta; persistent response-window Q locality is not available",
    }

    lagged_effect = {
        "owner_p25_vs_hard_barrier": trajectory_delta(owner, hard),
        "metric_w0p01_p25_vs_owner_p25": trajectory_delta(metric, owner),
        "readback_w50_p25_vs_owner_p25": trajectory_delta(readback, owner),
        "combined_w1_p25_vs_owner_p25": trajectory_delta(combined, owner),
        "first_owner_tension_step": first_nonzero_step(owner["telemetry"], "topology_boundary_tension_l1", 1.0e-12),
        "first_metric_tensor_step": first_nonzero_step(metric["telemetry"], "topology_tensor_norm_max", 1.0e-12),
        "first_readback_signal_step": first_nonzero_step(
            readback["telemetry"], "topology_readback_tension_signal_l1", 1.0e-12
        ),
        "lagged_effect_supported": bool(classifier["checks"]["self_generated_transport_response"])
        and bool(classifier["checks"]["self_generated_metric_response"]),
        "lagged_q_locality_scope": "aggregate telemetry plus endpoint leaf table; no per-step leaf-local Q trajectory",
    }

    ali = {
        row_id: topology_face_alignment_proxy(rows[row_id])
        for row_id in ["owner_p25", "metric_w0p01_p25", "readback_w50_p25", "combined_w1_p25"]
    }

    return {
        "fixture_id": fixture["fixture_id"],
        "fixture_classification": fixture["classification"],
        "material_classes": fixture["material_classes"],
        "topology_channel_presence": channel_presence,
        "topology_operator_sensitivity": operator_sensitivity,
        "topology_transport_sensitivity": transport_sensitivity,
        "topology_lagged_effect": lagged_effect,
        "topology_ali": {
            "alignment_proxies": ali,
            "redundancy_interpretation": (
                "Endpoint normal-alignment proxies are available for flux/J/readback/tensor channels. "
                "They diagnose orientation and possible redundancy, but they are not truth scores."
            ),
        },
    }


def build_cai(step17b: dict[str, Any], step18a: dict[str, Any]) -> dict[str, Any]:
    c = step17b["classifier"]
    return {
        "suite_source": "Step 17B fixed-topology control ladder plus Step 18A self-generated fixtures",
        "label_only_or_formal_channel": {
            "status": "not_promoted_as_material",
            "evidence": (
                "Step 17B separates topology labels/open-face equivalence from material tension/permeability surfaces."
            ),
        },
        "hard_barrier": {
            "status": "negative_control",
            "meaning": "hard barrier defines the blocked topology endpoint comparator",
        },
        "permeability_ladder": {
            "first_material_row": c["first_open_material_row"],
            "q_delta_monotonic_with_opening": c["checks"]["q_delta_monotonic_with_opening"],
            "tension_monotonic_with_opening": c["checks"]["tension_monotonic_with_opening"],
            "owner_permeability_ladder_order": c["owner_permeability_ladder_order"],
            "owner_permeability_q_e_l1_vs_hard": c["owner_permeability_q_e_l1_vs_hard"],
            "owner_permeability_tension_l1": c["owner_permeability_tension_l1"],
        },
        "ordinary_open_face": {
            "open_topology_matches_ordinary_open_face": c["checks"]["open_topology_matches_ordinary_open_face"],
            "ordinary_open_delta_vs_open_topology_p100": c["ordinary_open_delta_vs_open_topology_p100"],
        },
        "metric_only_ladder": {
            "first_material_row": c["metric_first_material_row"],
            "regularization_audit": c["metric_regularization_audit"],
        },
        "readback_only_ladder": {
            "signal_rows": c["readback_long_signal_rows"],
            "future_consequence_rows": c["readback_long_future_consequence_rows"],
            "fixed_topology_future_consequence_supported": bool(c["readback_long_future_consequence_rows"]),
        },
        "self_generated_policy_loop": {
            "full_readback_policy_loop_fixtures": step18a["aggregate"]["readback_policy_loop_fixtures"],
            "partial_without_readback_policy_loop_fixtures": step18a["aggregate"]["partial_transport_metric_fixtures"],
        },
        "attenuation_class": (
            "topology_permeability_metric_effective_readback_fixed_topology_attenuated_policy_loop_fixture_sensitive"
        ),
    }


def build_negative_controls(step17b: dict[str, Any], step18a: dict[str, Any]) -> dict[str, Any]:
    c = step17b["classifier"]["checks"]
    step18_checks = step18a["aggregate"]["checks"]
    return {
        "hard_barrier_control": "available in Step 17B and Step 18A",
        "ordinary_open_face_control": {
            "available": True,
            "open_topology_matches_ordinary_open_face": c["open_topology_matches_ordinary_open_face"],
        },
        "topology_label_only_control": {
            "available": "bounded_via_open_face_and_formal/effective_channel_separation",
            "status": "not a standalone Step 21 row",
        },
        "wrong_boundary_topology_mask": {
            "available": False,
            "status": "not feasible from current artifacts without a new run",
        },
        "shuffled_owner_labels": {
            "available": False,
            "status": "not feasible from current artifacts without a new run",
        },
        "readback_only_fixed_topology_control": {
            "available": True,
            "no_independent_future_consequence": c["readback_long_no_independent_future_consequence"],
        },
        "all_step18a_fixtures_clean_and_split": step18_checks["all_fixtures_clean_and_split"],
        "negative_control_status": (
            "passed_with_missing_wrong_boundary_and_shuffle_controls"
            if c["open_topology_matches_ordinary_open_face"]
            and c["readback_long_no_independent_future_consequence"]
            and step18_checks["all_fixtures_clean_and_split"]
            else "negative_control_failure"
        ),
    }


def classify_packet(
    step17b: dict[str, Any],
    step18a: dict[str, Any],
    fixture_packets: list[dict[str, Any]],
    negative_controls: dict[str, Any],
) -> tuple[str, dict[str, bool], str]:
    checks = {
        "all_sources_completed": all(
            item.get("status") == "completed" for item in [step17b, step18a]
        ),
        "topology_channel_present": all(
            item["topology_channel_presence"]["topology_surface_present"] for item in fixture_packets
        ),
        "operator_sensitive_all_fixtures": all(
            item["topology_operator_sensitivity"]["operator_sensitive"] for item in fixture_packets
        ),
        "transport_sensitive_all_fixtures": all(
            item["topology_transport_sensitivity"]["transport_sensitive"] for item in fixture_packets
        ),
        "lagged_transport_metric_supported_all_fixtures": all(
            item["topology_lagged_effect"]["lagged_effect_supported"] for item in fixture_packets
        ),
        "negative_controls_pass_core": negative_controls["negative_control_status"]
        == "passed_with_missing_wrong_boundary_and_shuffle_controls",
        "readback_policy_loop_not_universal": bool(step18a["aggregate"]["partial_transport_metric_fixtures"]),
        "mass_parity_clean": step18a["aggregate"]["checks"]["all_fixtures_clean_and_split"],
    }
    if not checks["mass_parity_clean"]:
        classification = "topology_mass_or_parity_failure"
    elif not checks["negative_controls_pass_core"]:
        classification = "topology_negative_control_failure"
    elif not checks["topology_channel_present"]:
        classification = "topology_channel_absent"
    elif checks["operator_sensitive_all_fixtures"] and checks["transport_sensitive_all_fixtures"]:
        classification = "topology_local_efficacy_packet_pass_readback_policy_fixture_sensitive"
    elif checks["transport_sensitive_all_fixtures"]:
        classification = "topology_transport_sensitive"
    elif checks["operator_sensitive_all_fixtures"]:
        classification = "topology_operator_sensitive"
    else:
        classification = "topology_formal_channel_only"

    interpretation = (
        "Step 21 supports a topology/readback efficacy packet for v7 under declared constitutive surfaces: "
        "the topology channel is present, transport and metric/operator channels are material across Step 18A "
        "fixtures, lagged aggregate/operator/flux responses are visible, and core negative controls are not "
        "collapsed into the same packet. Readback policy-loop materiality remains fixture-sensitive, Q locality "
        "remains endpoint-only and not universal, and wrong-boundary/shuffled-owner controls are not available "
        "from existing artifacts."
        if classification == "topology_local_efficacy_packet_pass_readback_policy_fixture_sensitive"
        else "Step 21 did not satisfy the bounded topology efficacy packet."
    )
    return classification, checks, interpretation


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 21 - Topology Efficacy Audit Packet",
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
        "Claim ceiling:",
        "",
        "```text",
        summary["claim_ceiling"],
        "```",
        "",
        "Control and attenuation packet:",
        "",
        "```json",
        json.dumps(
            {
                "topology_cai": summary["topology_cai"],
                "negative_control_status": summary["negative_control_status"],
                "suite_labels": summary["suite_labels"],
            },
            indent=2,
            sort_keys=True,
        ),
        "```",
        "",
        "Fixture packets:",
        "",
    ]
    for packet in summary["fixture_packets"]:
        lines.extend(
            [
                f"## {packet['fixture_id']}",
                "",
                "```text",
                f"classification: {packet['fixture_classification']}",
                f"material_classes: {', '.join(packet['material_classes'])}",
                "```",
                "",
                "Channel presence:",
                "",
                "```json",
                json.dumps(packet["topology_channel_presence"], indent=2, sort_keys=True),
                "```",
                "",
                "Operator sensitivity:",
                "",
                "```json",
                json.dumps(packet["topology_operator_sensitivity"], indent=2, sort_keys=True),
                "```",
                "",
                "Transport sensitivity:",
                "",
                "```json",
                json.dumps(packet["topology_transport_sensitivity"], indent=2, sort_keys=True),
                "```",
                "",
                "Lagged effect:",
                "",
                "```json",
                json.dumps(packet["topology_lagged_effect"], indent=2, sort_keys=True),
                "```",
                "",
                "ALI / redundancy proxies:",
                "",
                "```json",
                json.dumps(packet["topology_ali"], indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    step17b = load_json(STEP17B)
    step18a = load_json(STEP18A)
    step19 = load_json(STEP19)
    step20 = load_json(STEP20)
    fixture_packets = [fixture_packet(fixture) for fixture in step18a["fixtures"]]
    topology_cai = build_cai(step17b, step18a)
    negative_controls = build_negative_controls(step17b, step18a)
    classification, checks, interpretation = classify_packet(step17b, step18a, fixture_packets, negative_controls)
    summary = {
        "schema_id": "p31_step21_topology_efficacy_audit_packet_summary",
        "status": "completed",
        "classification": classification,
        "interpretation": interpretation,
        "checks": checks,
        "source_artifacts": {
            "step17b": str(STEP17B.relative_to(ROOT)),
            "step18a": str(STEP18A.relative_to(ROOT)),
            "step19": str(STEP19.relative_to(ROOT)),
            "step20": str(STEP20.relative_to(ROOT)),
        },
        "source_classifications": {
            "step17b": step17b["classification"],
            "step18a": step18a["classification"],
            "step19": step19["classification"],
            "step20": step20["classification"],
        },
        "topology_cai": topology_cai,
        "negative_control_status": negative_controls,
        "suite_labels": {
            "step17b": "fixed_topology_control_ladder_local_gain_suite",
            "step18a": "self_generated_topology_fixture_diversification_global_effect_suite",
            "step19": "taxonomy_and_claim_review_suite",
            "step20": "legacy_method_reuse_audit_suite",
        },
        "fixture_packets": fixture_packets,
        "unsupported_or_missing": {
            "wrong_boundary_topology_mask": "not available without a new diagnostic run",
            "shuffled_owner_labels": "not available without a new diagnostic run",
            "persistent_leaf_local_q_response_window": "not available from Step 18A endpoint artifacts",
            "native_topology_memory": "unsupported: coupling surfaces and gains remain declared",
            "self_calibrated_topology_geometry": "unsupported",
            "identity_reproduction_abundance": "unsupported",
        },
        "claim_ceiling": (
            "P31 analysis-only topology/readback efficacy packet over existing v7 CPU/reference evidence. "
            "Supports declared topology constitutive-surface efficacy; does not support subjective experience, "
            "native topology memory, self-calibrated geometry, identity, reproduction, abundance, or a fixed-dx "
            "material-limiter conclusion."
        ),
        "next_step": {
            "id": "Step 22 candidate",
            "title": "Topology efficacy missing-control audit or recurrence boundary",
            "rationale": (
                "After Step 21, the next boundary should either add the missing wrong-boundary/shuffled-owner "
                "diagnostic controls or move to recurrence only after a declared native-function target is stated."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
