#!/usr/bin/env python3
"""P31 Step 14D: owner-boundary consequence classifier.

Classify Step 14C clean-control rows to determine whether v6 daughter-local
topology changes material transport only when it creates new owner-boundary
barrier faces, or whether ownership retention alone is enough.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
IN_SUMMARY = ROOT / "outputs" / "p31" / "step14c-v6-clean-coupling-controls-v1" / "summary.json"
OUT = ROOT / "outputs" / "p31" / "step14d-owner-boundary-consequence-classifier-v1"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def classify_item(item: dict[str, Any]) -> str:
    c = item["comparisons"]
    flux_delta = abs(float(c["daughter_vs_barrier_face_flux_l1_rel_delta"]))
    owner_gain = int(c["owner_retention_gain"])
    barrier_gain = int(c["owner_barrier_gain"])
    if owner_gain <= 0:
        return "no_owner_retention_gain"
    if barrier_gain <= 0 and flux_delta <= 1.0e-6:
        return "ownership_retention_label_only_no_transport_consequence"
    if barrier_gain > 0 and flux_delta < 0.10:
        return "owner_boundary_barrier_gain_submaterial_transport_consequence"
    if barrier_gain > 0 and flux_delta >= 0.10:
        return "owner_boundary_barrier_gain_material_transport_consequence"
    return "unclassified_owner_boundary_relation"


def classify_overall(items: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in items:
        counts[item["owner_boundary_classification"]] = counts.get(item["owner_boundary_classification"], 0) + 1
    if counts.get("owner_boundary_barrier_gain_material_transport_consequence", 0):
        return "step14d_owner_boundary_barrier_gain_can_be_material", counts
    if counts.get("owner_boundary_barrier_gain_submaterial_transport_consequence", 0):
        return "step14d_owner_boundary_barrier_gain_is_transport_relevant_but_submaterial", counts
    if counts.get("ownership_retention_label_only_no_transport_consequence", 0):
        return "step14d_ownership_retention_alone_is_not_transport_coupling", counts
    return "step14d_no_owner_boundary_consequence_signal", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14D - Owner-Boundary Consequence Classifier",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for key, value in sorted(summary["class_counts"].items()):
        lines.append(f"{key}: {value}")
    lines.extend(["```", "", "Rows:", ""])
    for item in summary["items"]:
        c = item["comparisons"]
        lines.extend(
            [
                f"## {item['source_id']} / {item['envelope_id']}",
                "",
                "```text",
                item["owner_boundary_classification"],
                f"owner_retention_gain: {c['owner_retention_gain']}",
                f"owner_barrier_gain: {c['owner_barrier_gain']}",
                f"daughter_vs_barrier_face_flux_l1_rel_delta: {c['daughter_vs_barrier_face_flux_l1_rel_delta']:.6e}",
                f"daughter_total_coupling_refinements: {c['daughter_total_coupling_refinements']}",
                "```",
                "",
            ]
        )
    lines.extend(["Interpretation:", "", "```text", summary["interpretation"], "```", ""])
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    source = load_json(IN_SUMMARY)
    OUT.mkdir(parents=True, exist_ok=True)
    items = []
    for item in source["envelope_classes"]:
        updated = dict(item)
        updated["owner_boundary_classification"] = classify_item(item)
        items.append(updated)
    classification, class_counts = classify_overall(items)
    if classification == "step14d_owner_boundary_barrier_gain_is_transport_relevant_but_submaterial":
        interpretation = (
            "Ownership retention alone is not transport coupling. The only nonzero daughter-vs-barrier flux delta appears when "
            "daughter-local refinement creates additional owner-boundary barrier faces, but the observed effect is still below "
            "the material consequence threshold. The next test should vary split support/capacity to see whether owner-boundary "
            "barrier gain can be strengthened without leaving the clean envelope."
        )
    elif classification == "step14d_ownership_retention_alone_is_not_transport_coupling":
        interpretation = (
            "Step 14C mostly changed labels and owner inheritance, not the transport graph. v6 needs a mechanism that creates "
            "new owner-boundary transport boundaries or couples ownership to readback/metric state."
        )
    else:
        interpretation = "The owner-boundary relation did not produce a clear next v6 test from Step 14C."
    summary = {
        "schema_id": "p31_step14d_owner_boundary_consequence_classifier_summary",
        "status": "completed_analysis_only",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "input_summary": str(IN_SUMMARY.relative_to(ROOT)),
        "items": items,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
