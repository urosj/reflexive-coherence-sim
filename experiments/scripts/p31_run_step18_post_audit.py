#!/usr/bin/env python3
"""P31 Step 18 post-audit.

Audits Step 18 artifacts before fixture diversification. The target is not a
new run; it checks geometry divergence, topology/event similarity, readback
timing, broad-Q classification, and metric-row purity from the existing Step 18
summary and run artifacts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP18 = ROOT / "outputs" / "p31" / "step18-v7-self-generated-topology-coupling-response-v1"
OUT = ROOT / "outputs" / "p31" / "step18-post-audit-v1"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            rows.append(json.loads(line))
    return rows


def owner_assignments(run_dir: Path) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in load_jsonl(run_dir / "leaf_table.jsonl"):
        owner = str(row["split_owner"])
        counts[owner] = counts.get(owner, 0) + 1
    return counts


def topology_boundary_count(run_dir: Path) -> dict[str, int]:
    counts = {"split_boundary": 0, "owner_boundary": 0, "coarse_fine": 0}
    for row in load_jsonl(run_dir / "face_table.jsonl"):
        state = str(row.get("topology_state", "none"))
        if state in counts:
            counts[state] += 1
    return counts


def first_nonzero_step(telemetry: list[dict[str, Any]], field: str) -> int | None:
    for row in telemetry:
        if abs(float(row.get(field, 0.0))) > 0.0:
            return int(row["step"])
    return None


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = json.loads((STEP18 / "summary.json").read_text(encoding="utf-8"))
    rows = {row["row_id"]: row for row in summary["rows"]}
    classifier = summary["classifier"]
    run_dirs = {row_id: ROOT / row["output_dir"] for row_id, row in rows.items()}

    topology_event_audit: dict[str, Any] = {}
    for row_id, row in rows.items():
        final = row["final"]
        telemetry = row["telemetry"]
        topology_event_audit[row_id] = {
            "split_event_count": int(final["split_event_count"]),
            "refinement_event_count": int(final["refinement_event_count"]),
            "split_barrier_face_count": int(final["split_barrier_face_count"]),
            "topology_boundary_actual_flux_l1": float(final["topology_boundary_actual_flux_l1"]),
            "topology_boundary_tension_l1": float(final["topology_boundary_tension_l1"]),
            "topology_adjacent_leaf_count": int(classifier.get("topology_adjacent_leaf_counts", {}).get(row_id, 0)),
            "owner_assignment_counts": owner_assignments(run_dirs[row_id]),
            "topology_face_counts": topology_boundary_count(run_dirs[row_id]),
            "first_split_step": first_nonzero_step(telemetry, "split_event_count"),
            "first_topology_tension_step": first_nonzero_step(telemetry, "topology_boundary_tension_l1"),
            "first_readback_signal_step": first_nonzero_step(telemetry, "topology_readback_tension_signal_l1"),
            "first_topology_tensor_step": first_nonzero_step(telemetry, "topology_tensor_norm_max"),
        }

    geometry_vs_owner = classifier["geometry_deltas_vs_owner_p25"]
    geometry_vs_hard = classifier["geometry_deltas_vs_hard_barrier"]
    broad_q_rows = [
        row_id
        for row_id, metrics in geometry_vs_hard.items()
        if float(metrics["q_e_l1_total_common"]) > 1.0e-3
        and float(metrics["near_dominance_q_e"]) < 2.0
    ]
    localized_q_rows = [
        row_id
        for row_id, metrics in geometry_vs_hard.items()
        if float(metrics["q_e_l1_total_common"]) > 1.0e-3
        and float(metrics["near_dominance_q_e"]) >= 2.0
    ]
    metric_purity = {
        "same_geometry_keys": geometry_vs_owner["metric_w0p01_p25"]["same_geometry_keys"],
        "q_e_l1_total_common": geometry_vs_owner["metric_w0p01_p25"]["q_e_l1_total_common"],
        "near_operator_det_dominance": geometry_vs_owner["metric_w0p01_p25"]["near_dominance_operator_det"],
        "regularization": classifier["regularization_audit"]["metric_w0p01_p25"],
    }
    readback_policy_loop = {
        "same_geometry_keys_vs_owner_p25": geometry_vs_owner["readback_w50_p25"]["same_geometry_keys"],
        "q_e_l1_total_common_vs_owner_p25": geometry_vs_owner["readback_w50_p25"]["q_e_l1_total_common"],
        "near_q_e_dominance_vs_owner_p25": geometry_vs_owner["readback_w50_p25"]["near_dominance_q_e"],
        "near_rb_dominance_vs_owner_p25": geometry_vs_owner["readback_w50_p25"]["near_dominance_rb"],
        "summary_delta_vs_owner_p25": classifier["summary_deltas_vs_owner_p25"]["readback_w50_p25"],
        "timing": topology_event_audit["readback_w50_p25"],
    }
    checks = {
        "readback_geometry_diverges_vs_owner": readback_policy_loop["same_geometry_keys_vs_owner_p25"] == 0.0,
        "readback_signal_after_split_or_topology": (
            readback_policy_loop["timing"]["first_readback_signal_step"] is not None
            and readback_policy_loop["timing"]["first_split_step"] is not None
            and readback_policy_loop["timing"]["first_readback_signal_step"]
            >= readback_policy_loop["timing"]["first_split_step"]
        ),
        "owner_p25_q_response_broad": "owner_p25" in broad_q_rows,
        "metric_row_cleanest_local_constitutive_evidence": (
            metric_purity["same_geometry_keys"] == 1.0
            and metric_purity["near_operator_det_dominance"] >= 2.0
            and metric_purity["regularization"]["near"]["regularization_floor_hit_fraction"] == 0.0
            and metric_purity["regularization"]["near"]["operator_det_floor_hit_fraction"] == 0.0
        ),
    }
    classification = (
        "step18_post_audit_confirms_broad_q_metric_local_readback_policy_loop_boundary"
        if all(checks.values())
        else "step18_post_audit_boundary_incomplete"
    )
    interpretation = (
        "Step 18 post-audit confirms the bounded reading: Q response is broad/systemic; "
        "metric_w0p01_p25 is the cleanest same-geometry local constitutive evidence; "
        "readback_w50_p25 is a policy-loop effect with generated-topology geometry divergence, "
        "not a fixed-topology direct actuator."
    )
    output = {
        "schema_id": "p31_step18_post_audit_summary",
        "status": "completed",
        "source_artifact": str(STEP18.relative_to(ROOT)),
        "classification": classification,
        "interpretation": interpretation,
        "checks": checks,
        "topology_event_audit": topology_event_audit,
        "broad_q_rows": broad_q_rows,
        "localized_q_rows": localized_q_rows,
        "metric_purity": metric_purity,
        "readback_policy_loop": readback_policy_loop,
        "claim_ceiling": (
            "Self-generated topology response is supported in the current multi-gaussian fixture under declared "
            "v7 constitutive surfaces. Metric/operator localization is cleanest. Transport response is material "
            "but Q response is broad. Readback-only is material only as a policy-loop effect when topology evolves. "
            "Native/self-calibrated topology memory remains unsupported."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P31 Step 18 Post-Audit",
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
        json.dumps(checks, indent=2, sort_keys=True),
        "```",
        "",
        "Claim ceiling:",
        "",
        "```text",
        output["claim_ceiling"],
        "```",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
