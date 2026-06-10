#!/usr/bin/env python3
"""P31 Step 19: topology response taxonomy and claim review.

This is an analysis-only consolidation step over Steps 16-18A. It audits the
Step 18A fixture boundary, names the partial bipolar-neck class, and records the
bounded claim ladder earned by v7 topology coupling.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step19-topology-response-taxonomy-claim-review-v1"
STEP18A = ROOT / "outputs" / "p31" / "step18a-v7-self-generated-topology-fixture-diversification-v1"

SOURCES = {
    "step16a": ROOT / "outputs" / "p31" / "step16a-v7-topology-permeability-bridge-smoke-v1" / "summary.json",
    "step16c": ROOT / "outputs" / "p31" / "step16c-v7-topology-tension-readback-bridge-v1" / "summary.json",
    "step16d": ROOT / "outputs" / "p31" / "step16d-v7-topology-tensor-metric-bridge-v1" / "summary.json",
    "step16e": ROOT / "outputs" / "p31" / "step16e-v7-constitutive-bridge-validation-v1" / "summary.json",
    "step17": ROOT / "outputs" / "p31" / "step17-v7-same-topology-response-window-v1" / "summary.json",
    "step17a": ROOT / "outputs" / "p31" / "step17a-v7-lower-gain-topology-response-selector-v1" / "summary.json",
    "step17b": ROOT / "outputs" / "p31" / "step17b-v7-topology-coupling-control-ladder-v1" / "summary.json",
    "step18": ROOT / "outputs" / "p31" / "step18-v7-self-generated-topology-coupling-response-v1" / "summary.json",
    "step18_post": ROOT / "outputs" / "p31" / "step18-post-audit-v1" / "summary.json",
    "step18a": STEP18A / "summary.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def first_nonzero_step(telemetry: list[dict[str, Any]], field: str) -> int | None:
    for row in telemetry:
        if abs(float(row.get(field, 0.0))) > 0.0:
            return int(row["step"])
    return None


def topology_face_counts(face_rows: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"split_boundary": 0, "owner_boundary": 0, "coarse_fine": 0}
    for row in face_rows:
        state = str(row.get("topology_state", "none"))
        if state in counts:
            counts[state] += 1
    counts["split_or_owner_boundary"] = counts["split_boundary"] + counts["owner_boundary"]
    return counts


def owner_counts(leaf_rows: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in leaf_rows:
        owner = str(row.get("split_owner", "none"))
        counts[owner] = counts.get(owner, 0) + 1
    return counts


def owner_component_counts(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[str, int]:
    owners = {int(row["leaf_id"]): str(row.get("split_owner", "none")) for row in leaf_rows}
    adjacency: dict[int, set[int]] = {leaf_id: set() for leaf_id, owner in owners.items() if owner != "none"}
    for face in face_rows:
        right = face.get("right_leaf_id")
        if right is None:
            continue
        left_id = int(face["left_leaf_id"])
        right_id = int(right)
        if left_id not in adjacency or right_id not in adjacency:
            continue
        if owners[left_id] != owners[right_id]:
            continue
        adjacency[left_id].add(right_id)
        adjacency[right_id].add(left_id)

    visited: set[int] = set()
    counts: dict[str, int] = {}
    for leaf_id in sorted(adjacency):
        if leaf_id in visited:
            continue
        owner = owners[leaf_id]
        stack = [leaf_id]
        visited.add(leaf_id)
        while stack:
            current = stack.pop()
            for neighbor in adjacency[current]:
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        counts[owner] = counts.get(owner, 0) + 1
    return counts


def row_audit(row: dict[str, Any]) -> dict[str, Any]:
    run_dir = ROOT / row["output_dir"]
    final = row["final"]
    telemetry = row["telemetry"]
    leaf_rows = load_jsonl(run_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(run_dir / "face_table.jsonl")
    omega = load_json(run_dir / "omega_h_components.json") if (run_dir / "omega_h_components.json").exists() else {}
    return {
        "row_id": row["row_id"],
        "split_event_count": int(final["split_event_count"]),
        "refinement_event_count": int(final["refinement_event_count"]),
        "leaf_count": int(final["leaf_count"]),
        "topology_boundary_face_count_final": int(final["topology_owner_boundary_face_count"])
        + int(final["topology_split_boundary_face_count"]),
        "topology_owner_boundary_face_count_final": int(final["topology_owner_boundary_face_count"]),
        "topology_split_boundary_face_count_final": int(final["topology_split_boundary_face_count"]),
        "topology_adjacent_leaf_count": None,
        "owner_assignment_counts": owner_counts(leaf_rows),
        "owner_component_counts": owner_component_counts(leaf_rows, face_rows),
        "omega_h_component_count": int(final["omega_h_component_count"]),
        "omega_h_serialized_component_count": len(omega.get("components", [])),
        "topology_face_counts_from_table": topology_face_counts(face_rows),
        "first_split_step": first_nonzero_step(telemetry, "split_event_count"),
        "first_topology_tension_step": first_nonzero_step(telemetry, "topology_boundary_tension_l1"),
        "first_readback_signal_step": first_nonzero_step(telemetry, "topology_readback_tension_signal_l1"),
    }


def fixture_audit(fixture: dict[str, Any]) -> dict[str, Any]:
    rows = {row["row_id"]: row for row in fixture["rows"]}
    row_audits = {row_id: row_audit(row) for row_id, row in rows.items()}
    topology_adjacent = fixture["classifier"].get("topology_adjacent_leaf_counts", {})
    for row_id, count in topology_adjacent.items():
        if row_id in row_audits:
            row_audits[row_id]["topology_adjacent_leaf_count"] = int(count)

    geometry_vs_owner = fixture["classifier"]["geometry_deltas_vs_owner_p25"]
    geometry_vs_hard = fixture["classifier"]["geometry_deltas_vs_hard_barrier"]
    timing_rows = ["readback_w50_p25", "combined_w1_p25"]
    timing = {row_id: row_audits[row_id] for row_id in timing_rows if row_id in row_audits}
    readback_timing_valid = True
    for audit in timing.values():
        split_step = audit["first_split_step"]
        tension_step = audit["first_topology_tension_step"]
        readback_step = audit["first_readback_signal_step"]
        if readback_step is None:
            continue
        if split_step is None or tension_step is None or not (split_step <= tension_step <= readback_step):
            readback_timing_valid = False

    q_localized_endpoint_rows = fixture["classifier"].get("q_localized_transport_rows", [])
    endpoint_q_localized = bool(q_localized_endpoint_rows)
    persistent_q_localized_audited = False
    q_locality_criterion = {
        "endpoint_material_q_delta_threshold": 1.0e-3,
        "endpoint_near_dominance_threshold": 2.0,
        "required_rows": "transport rows compared against hard_barrier_control",
        "persistent_response_window_locality": "not audited by current Step 18A artifacts",
    }
    split_comparability = {
        "split_event_counts": {row_id: audit["split_event_count"] for row_id, audit in row_audits.items()},
        "refinement_event_counts": {row_id: audit["refinement_event_count"] for row_id, audit in row_audits.items()},
        "topology_boundary_face_counts": {
            row_id: audit["topology_boundary_face_count_final"] for row_id, audit in row_audits.items()
        },
        "topology_adjacent_leaf_counts": {
            row_id: audit["topology_adjacent_leaf_count"] for row_id, audit in row_audits.items()
        },
        "owner_component_counts": {row_id: audit["owner_component_counts"] for row_id, audit in row_audits.items()},
        "same_geometry_keys_vs_owner_p25": {
            row_id: metrics["same_geometry_keys"] for row_id, metrics in geometry_vs_owner.items()
        },
        "same_geometry_keys_vs_hard_barrier": {
            row_id: metrics["same_geometry_keys"] for row_id, metrics in geometry_vs_hard.items()
        },
    }
    return {
        "fixture_id": fixture["fixture_id"],
        "classification": fixture["classification"],
        "material_classes": fixture["material_classes"],
        "checks": fixture["classifier"]["checks"],
        "split_comparability": split_comparability,
        "readback_timing_valid_when_present": readback_timing_valid,
        "readback_timing_rows": timing,
        "q_locality_criterion": q_locality_criterion,
        "endpoint_q_localized": endpoint_q_localized,
        "endpoint_q_localized_rows": q_localized_endpoint_rows,
        "persistent_q_localized_audited": persistent_q_localized_audited,
        "row_audits": row_audits,
    }


def source_classifications(sources: dict[str, dict[str, Any]]) -> dict[str, str]:
    classifications: dict[str, str] = {}
    for step, summary in sources.items():
        classifications[step] = str(summary.get("classification", "missing_classification"))
    return classifications


def build_taxonomy(sources: dict[str, dict[str, Any]], fixture_audits: list[dict[str, Any]]) -> dict[str, Any]:
    step18a = sources["step18a"]
    full_fixtures = step18a["aggregate"]["pass_fixtures"]
    partial_fixtures = step18a["aggregate"]["partial_transport_metric_fixtures"]
    endpoint_q_localized = [
        audit["fixture_id"] for audit in fixture_audits if audit["endpoint_q_localized"]
    ]
    readback_timing_valid = all(
        audit["readback_timing_valid_when_present"]
        for audit in fixture_audits
        if "self_generated_topology_readback_policy_loop_effect" in audit["material_classes"]
    )

    stable_classes = {
        "topology_metadata": {
            "status": "supported",
            "evidence": ["step16e", "step17b"],
            "claim": "topology labels can be represented and audited separately from ordinary coarse-fine faces",
        },
        "topology_labels_alone": {
            "status": "not_material",
            "evidence": ["step17b"],
            "claim": "owner/topology metadata without tension or constitutive surface is not a material driver",
        },
        "topology_transport_coupling": {
            "status": "supported_across_all_step18a_fixtures",
            "evidence": ["step16e", "step17", "step17a", "step17b", "step18", "step18a"],
            "claim": "generated topology can participate as a conservative permeability/tension transport surface",
        },
        "topology_metric_operator_coupling": {
            "status": "supported_across_all_step18a_fixtures",
            "evidence": ["step16e", "step17", "step17a", "step18", "step18a"],
            "claim": "generated topology can participate in K/g as a local operator surface under declared weights",
        },
        "topology_readback_signal": {
            "status": "supported_as_signal_not_fixed_topology_driver",
            "evidence": ["step16c", "step17a", "step17b"],
            "claim": "topology tension can enter readback, but readback-only did not independently drive fixed-topology future response",
        },
        "readback_policy_loop_effect": {
            "status": "fixture_sensitive",
            "evidence": ["step18", "step18_post", "step18a"],
            "claim": "readback-only can become material through the event/refinement policy loop when topology is allowed to evolve, but this is not universal",
            "full_fixtures": full_fixtures,
            "partial_without_readback_fixtures": partial_fixtures,
        },
        "endpoint_localized_q_response": {
            "status": "fixture_sensitive_endpoint_only",
            "evidence": ["step18_post", "step18a"],
            "claim": "localized Q response appears in some fixtures by endpoint criterion, but persistent localized daughter-body response is not audited",
            "endpoint_localized_fixtures": endpoint_q_localized,
        },
        "self_generated_topology_participation": {
            "status": "supported_as_declared_constitutive_surface",
            "evidence": ["step18", "step18a"],
            "claim": "split/refinement topology generated during the run can participate in later PDE dynamics through declared v7 surfaces",
        },
    }
    blocked_claims = {
        "native_topology_memory": "unsupported: coupling weights and readback/metric channels are declared by policy",
        "self_calibrated_topology_geometry": "unsupported: no endogenous calibration of topology coupling weights",
        "abundance_reproduction_identity": "unsupported: no recurrence, lineage multiplication, or identity persistence audit in v7",
        "universal_local_q_daughter_body": "unsupported: Q locality is fixture-sensitive and only endpoint-audited here",
        "readback_policy_loop_universality": "unsupported: bipolar-neck separates transport+metric response from readback policy-loop materiality",
    }
    earned_statement = (
        "v7 has shown that adaptive topology can become an endogenous constitutive surface in PDE-RC voxel dynamics: "
        "the topology is generated during the run, then declared transport and metric/operator surfaces participate in "
        "later dynamics across multiple fixtures. This is not native topology memory or self-calibrated topology geometry."
    )
    checks = {
        "step18a_reference_and_non_reference_full_pass": bool(full_fixtures)
        and "multi_gaussian_reference" in full_fixtures
        and any(fixture != "multi_gaussian_reference" for fixture in full_fixtures),
        "transport_supported_all_fixtures": step18a["aggregate"]["checks"]["transport_response_fixture_count"]
        == step18a["aggregate"]["checks"]["fixture_count"],
        "metric_supported_all_fixtures": step18a["aggregate"]["checks"]["metric_response_fixture_count"]
        == step18a["aggregate"]["checks"]["fixture_count"],
        "readback_policy_loop_fixture_sensitive": bool(full_fixtures) and bool(partial_fixtures),
        "readback_timing_valid_for_full_fixtures": readback_timing_valid,
        "persistent_q_locality_not_audited": all(not audit["persistent_q_localized_audited"] for audit in fixture_audits),
    }
    classification = (
        "step19_topology_response_taxonomy_constitutive_surface_supported_native_claims_blocked"
        if all(checks.values())
        else "step19_topology_response_taxonomy_boundary_incomplete"
    )
    return {
        "classification": classification,
        "checks": checks,
        "stable_classes": stable_classes,
        "blocked_claims": blocked_claims,
        "earned_statement": earned_statement,
        "named_boundary_class": {
            "class_id": "self_generated_topology_transport_metric_without_readback_policy_loop",
            "fixture": "bipolar_neck_field",
            "meaning": (
                "Generated topology can participate in transport and metric/operator surfaces while failing to "
                "produce readback policy-loop materiality. This is a morphology-sensitive boundary, not a weak failure."
            ),
        },
    }


def write_report(summary: dict[str, Any]) -> None:
    taxonomy = summary["taxonomy"]
    lines = [
        "# P31 Step 19 - Topology Response Taxonomy and Claim Review",
        "",
        "Classification:",
        "",
        "```text",
        taxonomy["classification"],
        "```",
        "",
        "Earned statement:",
        "",
        "```text",
        taxonomy["earned_statement"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(taxonomy["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Source classifications:",
        "",
        "```json",
        json.dumps(summary["source_classifications"], indent=2, sort_keys=True),
        "```",
        "",
        "Stable / bounded classes:",
        "",
    ]
    for class_id, item in taxonomy["stable_classes"].items():
        lines.extend(
            [
                f"## {class_id}",
                "",
                "```text",
                f"status: {item['status']}",
                f"claim: {item['claim']}",
                f"evidence: {', '.join(item['evidence'])}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Blocked claims:",
            "",
            "```json",
            json.dumps(taxonomy["blocked_claims"], indent=2, sort_keys=True),
            "```",
            "",
            "Named boundary class:",
            "",
            "```json",
            json.dumps(taxonomy["named_boundary_class"], indent=2, sort_keys=True),
            "```",
            "",
            "Step 18A fixture audit:",
            "",
        ]
    )
    for audit in summary["step18a_fixture_audits"]:
        lines.extend(
            [
                f"## {audit['fixture_id']}",
                "",
                "```text",
                f"classification: {audit['classification']}",
                f"material_classes: {', '.join(audit['material_classes'])}",
                f"endpoint_q_localized: {audit['endpoint_q_localized']}",
                f"endpoint_q_localized_rows: {audit['endpoint_q_localized_rows']}",
                f"persistent_q_localized_audited: {audit['persistent_q_localized_audited']}",
                f"readback_timing_valid_when_present: {audit['readback_timing_valid_when_present']}",
                "```",
                "",
                "Split/topology comparability:",
                "",
                "```json",
                json.dumps(audit["split_comparability"], indent=2, sort_keys=True),
                "```",
                "",
                "Readback timing rows:",
                "",
                "```json",
                json.dumps(audit["readback_timing_rows"], indent=2, sort_keys=True),
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {step: load_json(path) for step, path in SOURCES.items()}
    fixture_audits = [fixture_audit(fixture) for fixture in sources["step18a"]["fixtures"]]
    taxonomy = build_taxonomy(sources, fixture_audits)
    summary = {
        "schema_id": "p31_step19_topology_response_taxonomy_claim_review_summary",
        "status": "completed",
        "source_artifacts": {step: str(path.relative_to(ROOT)) for step, path in SOURCES.items()},
        "source_classifications": source_classifications(sources),
        "classification": taxonomy["classification"],
        "taxonomy": taxonomy,
        "step18a_fixture_audits": fixture_audits,
        "claim_ceiling": (
            "P31 analysis-only taxonomy over v7 CPU/reference results. Supports generated topology as a declared "
            "constitutive surface across multiple fixtures; does not support native topology memory, self-calibrated "
            "topology geometry, abundance, reproduction, or identity claims."
        ),
        "next_step": {
            "id": "Step 20 candidate",
            "title": "Native calibration or recurrence boundary",
            "rationale": (
                "After taxonomy consolidation, the next experimental branch should decide whether to test recurrence "
                "of generated topology surfaces or endogenous calibration of coupling strength. It should not add "
                "another mechanism until this claim target is declared."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": taxonomy["classification"]}, indent=2))


if __name__ == "__main__":
    main()
