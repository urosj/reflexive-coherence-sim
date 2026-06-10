#!/usr/bin/env python3
"""P31 Step 14G: transport/readback consequence classifier for v6 split tests.

Step 14C-F established clean daughter-local topology and submaterial face-flux
effects. Step 14G checks whether the consequence appears instead in readback,
curvature, or operator diagnostics.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step14g-transport-readback-consequence-classifier-v1"
INPUTS = [
    ROOT / "outputs" / "p31" / "step14c-v6-clean-coupling-controls-v1" / "summary.json",
    ROOT / "outputs" / "p31" / "step14f-coupling-duration-capacity-ladder-v1" / "summary.json",
]
TRANSPORT_READBACK_FIELDS = [
    "face_flux_l1",
    "rb_vector_norm_p95",
    "rb_term_trace_p95",
    "hessian_norm_p95",
    "det_k_raw_mean",
    "operator_det_k_mean",
]
EVENT_PRESSURE_FIELDS = [
    "split_pressure_max",
]
FIELDS = TRANSPORT_READBACK_FIELDS + EVENT_PRESSURE_FIELDS


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= 0.10
        and row["limiter"]["global_max_outflow_fraction_max"] <= 1.25
    )


def classify_pair(label: str, barrier: dict[str, Any], daughter: dict[str, Any]) -> dict[str, Any]:
    deltas = {
        field: rel_delta(float(daughter["final"].get(field, 0.0)), float(barrier["final"].get(field, 0.0)))
        for field in FIELDS
    }
    material_transport_readback_fields = {
        field: deltas[field]
        for field in TRANSPORT_READBACK_FIELDS
        if abs(deltas[field]) >= 0.10
    }
    material_event_pressure_fields = {
        field: deltas[field]
        for field in EVENT_PRESSURE_FIELDS
        if abs(deltas[field]) >= 0.10
    }
    owner_gain = int(daughter["final"]["split_owned_leaf_count"]) - int(barrier["final"]["split_owned_leaf_count"])
    owner_barrier_gain = (
        int(daughter["final"]["split_owner_boundary_barrier_face_count"])
        - int(barrier["final"]["split_owner_boundary_barrier_face_count"])
    )
    if not clean(barrier) or not clean(daughter):
        classification = "transport_readback_limiter_or_conservation_invalid"
    elif material_transport_readback_fields:
        classification = "transport_readback_material_diagnostic_consequence"
    elif material_event_pressure_fields and owner_barrier_gain > 0:
        classification = "event_pressure_diagnostic_consequence_without_material_transport_readback"
    elif owner_gain > 0 and owner_barrier_gain > 0:
        classification = "topology_boundary_consequence_without_material_transport_readback"
    elif owner_gain > 0:
        classification = "topology_label_consequence_without_material_transport_readback"
    else:
        classification = "no_transport_readback_or_topology_consequence"
    return {
        "label": label,
        "classification": classification,
        "deltas": deltas,
        "material_transport_readback_fields": material_transport_readback_fields,
        "material_event_pressure_fields": material_event_pressure_fields,
        "owner_retention_gain": owner_gain,
        "owner_barrier_gain": owner_barrier_gain,
        "barrier_row_id": barrier["row_id"],
        "daughter_row_id": daughter["row_id"],
    }


def pairs_from_step14c(summary: dict[str, Any]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for row in summary["rows"]:
        grouped.setdefault((row["source_id"], row["envelope_id"]), {})[row["branch"]] = row
    pairs = []
    for key, rows in sorted(grouped.items()):
        pairs.append((f"14C/{key[0]}/{key[1]}", rows["barrier_only"], rows["daughter_local"]))
    return pairs


def pairs_from_step14f(summary: dict[str, Any]) -> list[tuple[str, dict[str, Any], dict[str, Any]]]:
    grouped: dict[str, dict[str, dict[str, Any]]] = {}
    for row in summary["rows"]:
        grouped.setdefault(row["variant_id"], {})[row["branch"]] = row
    pairs = []
    for key, rows in sorted(grouped.items()):
        pairs.append((f"14F/{key}", rows["barrier_only"], rows["daughter_local"]))
    return pairs


def classify_overall(items: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in items:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("transport_readback_material_diagnostic_consequence", 0):
        return "step14g_v6_has_material_transport_or_readback_consequence", counts
    if counts.get("event_pressure_diagnostic_consequence_without_material_transport_readback", 0):
        return "step14g_v6_event_pressure_only_no_material_transport_readback", counts
    if counts.get("topology_boundary_consequence_without_material_transport_readback", 0):
        return "step14g_v6_topology_boundary_only_no_material_transport_readback", counts
    if counts.get("topology_label_consequence_without_material_transport_readback", 0):
        return "step14g_v6_topology_label_only_no_material_transport_readback", counts
    return "step14g_v6_no_consequence_after_clean_controls", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14G - Transport/Readback Consequence Classifier",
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
    lines.extend(["```", "", "Pairs:", ""])
    for item in summary["items"]:
        lines.extend(
            [
                f"## {item['label']}",
                "",
                "```text",
                item["classification"],
                f"owner_retention_gain: {item['owner_retention_gain']}",
                f"owner_barrier_gain: {item['owner_barrier_gain']}",
                "material_transport_readback_fields: " + json.dumps(item["material_transport_readback_fields"], sort_keys=True),
                "material_event_pressure_fields: " + json.dumps(item["material_event_pressure_fields"], sort_keys=True),
                "deltas: " + json.dumps(item["deltas"], sort_keys=True),
                "```",
                "",
            ]
        )
    lines.extend(["Interpretation:", "", "```text", summary["interpretation"], "```", ""])
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summaries = [load_json(path) for path in INPUTS]
    pairs: list[tuple[str, dict[str, Any], dict[str, Any]]] = []
    pairs.extend(pairs_from_step14c(summaries[0]))
    pairs.extend(pairs_from_step14f(summaries[1]))
    items = [classify_pair(label, barrier, daughter) for label, barrier, daughter in pairs]
    classification, class_counts = classify_overall(items)
    if classification == "step14g_v6_event_pressure_only_no_material_transport_readback":
        interpretation = (
            "Across clean Step 14C/14F pairs, v6 daughter-local coupling can change event-pressure diagnostics when it "
            "adds owner-boundary barriers, but it still does not produce material deltas in face flux, readback, curvature, "
            "or operator state. This should be treated as an event-pressure/topology consequence, not as transport/readback consequence."
        )
    elif classification == "step14g_v6_topology_boundary_only_no_material_transport_readback":
        interpretation = (
            "Across clean Step 14C/14F pairs, v6 daughter-local coupling naturalizes daughter-local topology and sometimes "
            "adds owner-boundary barriers, but it does not produce material deltas in face flux, readback, curvature, operator, "
            "or split-pressure diagnostics. The next simulator mechanism must couple daughter-local topology to transport/readback "
            "state, not merely preserve ownership through refinement."
        )
    elif classification == "step14g_v6_has_material_transport_or_readback_consequence":
        interpretation = "At least one clean v6 pair has a material transport/readback diagnostic consequence."
    else:
        interpretation = "The Step 14G classifier did not find a reusable v6 consequence class."
    summary = {
        "schema_id": "p31_step14g_transport_readback_consequence_classifier_summary",
        "status": "completed_analysis_only",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "input_summaries": [str(path.relative_to(ROOT)) for path in INPUTS],
        "fields": FIELDS,
        "items": items,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
