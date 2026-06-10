#!/usr/bin/env python3
"""P31 Step 7A: response-window and ghost-control classifier.

This is an analysis step over Step 7 artifacts. It checks whether the
adaptive-refined active carrier candidate persists across saved response
windows and whether refined-child flux authority separates from passive
top-area concentration.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP7 = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1"
OUT = ROOT / "outputs" / "p31" / "step7a-response-window-ghost-control-classifier-v1"


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def row_response_class(row_dir: Path) -> dict[str, Any]:
    telemetry = load_jsonl(row_dir / "telemetry.jsonl")
    metadata = load_json(row_dir / "metadata.json")
    rows_after_refinement = [
        row for row in telemetry if row.get("refinement_event_count", 0) > 0
    ]
    if rows_after_refinement:
        min_refined_flux = min(float(row.get("refined_child_flux_authority_total", 0.0)) for row in rows_after_refinement)
        min_omega = min(int(row.get("omega_h_active_leaf_count", 0)) for row in rows_after_refinement)
        min_nonzero_face_flux = min(float(row.get("face_flux_l1", 0.0)) for row in rows_after_refinement)
    else:
        min_refined_flux = 0.0
        min_omega = 0
        min_nonzero_face_flux = 0.0
    final = telemetry[-1] if telemetry else {}
    persistence = bool(rows_after_refinement) and min_refined_flux > 0.0 and min_omega > 0 and min_nonzero_face_flux > 0.0
    return {
        "row_dir": str(row_dir.relative_to(ROOT)),
        "metadata_claim_boundary": metadata.get("claim_boundary"),
        "telemetry_steps": [row.get("step") for row in telemetry],
        "post_refinement_window_count": len(rows_after_refinement),
        "min_refined_child_flux_authority_total": min_refined_flux,
        "min_omega_h_active_leaf_count": min_omega,
        "min_face_flux_l1_after_refinement": min_nonzero_face_flux,
        "response_window_persistent": persistence,
        "final": final,
    }


def main() -> None:
    step7 = load_json(STEP7 / "summary.json")
    pair_classes: list[dict[str, Any]] = []
    for pair in step7["pairs"]:
        adaptive_row = next(row for row in step7["rows"] if row["row_id"] == f"{pair['source_id']}__adaptive_quadtree")
        reference_row = next(row for row in step7["rows"] if row["row_id"] == f"{pair['source_id']}__reference_no_refinement")
        adaptive_window = row_response_class(ROOT / adaptive_row["output_dir"])
        reference_window = row_response_class(ROOT / reference_row["output_dir"])

        adaptive_metrics = pair["adaptive_metrics"]
        reference_metrics = pair["reference_metrics"]
        checks = {
            "candidate_from_step7": pair["classification"] == "adaptive_refined_active_carrier_candidate_cpu_reference",
            "response_window_persistent": adaptive_window["response_window_persistent"],
            "reference_has_no_refined_flux": reference_metrics["refined_child_flux_authority_fraction"] == 0.0,
            "adaptive_refined_flux_material": adaptive_metrics["refined_child_flux_authority_fraction"] >= 0.10,
            "adaptive_nonpeak_flux_survives": adaptive_metrics["nonpeak_flux_authority_fraction_by_physical_area"] >= 0.50,
            "top_area_not_primary_explanation": pair["comparison"]["top_physical_area_q_fraction_delta"] <= 0.005,
            "mass_conserved": pair["adaptive_final"]["q_e_rel_error"] <= 1.0e-12,
        }
        if all(checks.values()):
            cls = "response_window_active_refined_carrier_candidate_ghost_control_rejected"
        elif checks["candidate_from_step7"] and checks["response_window_persistent"]:
            cls = "response_window_candidate_but_ghost_control_incomplete"
        else:
            cls = "step7_candidate_not_response_window_persistent"
        pair_classes.append(
            {
                "source_id": pair["source_id"],
                "classification": cls,
                "checks": checks,
                "adaptive_window": adaptive_window,
                "reference_window": reference_window,
                "step7_pair_classification": pair["classification"],
                "adaptive_metrics": adaptive_metrics,
                "reference_metrics": reference_metrics,
                "comparison": pair["comparison"],
            }
        )

    class_counts: dict[str, int] = {}
    for item in pair_classes:
        class_counts[item["classification"]] = class_counts.get(item["classification"], 0) + 1

    all_pass = all(
        item["classification"] == "response_window_active_refined_carrier_candidate_ghost_control_rejected"
        for item in pair_classes
    )
    if all_pass:
        overall = "step7a_response_window_candidate_stable_and_passive_ghost_control_rejected"
    else:
        overall = "step7a_response_window_or_ghost_control_incomplete"

    summary = {
        "schema_id": "p31_step7a_response_window_ghost_control_classifier_v1",
        "status": "completed_analysis_only_classifier",
        "classification": overall,
        "claim_boundary": (
            "Step 7A strengthens or rejects Step 7 CPU/reference candidates. "
            "It still does not prove abundance, recurrent multiplication, or CUDA readiness."
        ),
        "class_counts": class_counts,
        "pairs": pair_classes,
        "next_step": {
            "step": "8",
            "title": "Active Carrier Diagnostics",
            "condition": "Proceed only if Step 7A rejects passive-ghost interpretation across candidates.",
        },
    }

    report_lines = [
        "# P31 Step 7A - Response-Window and Ghost-Control Classifier",
        "",
        "Classification:",
        "",
        "```text",
        overall,
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for cls, count in sorted(class_counts.items()):
        report_lines.append(f"{cls}: {count}")
    report_lines.extend(["```", "", "Pair results:", ""])
    for item in pair_classes:
        report_lines.extend(
            [
                f"## {item['source_id']}",
                "",
                "```text",
                item["classification"],
                f"post_refinement_window_count: {item['adaptive_window']['post_refinement_window_count']}",
                f"min_refined_child_flux_authority_total: {item['adaptive_window']['min_refined_child_flux_authority_total']:.6f}",
                f"refined_child_flux_fraction: {item['adaptive_metrics']['refined_child_flux_authority_fraction']:.6f}",
                f"top_area_q_fraction_delta: {item['comparison']['top_physical_area_q_fraction_delta']:.6f}",
                "```",
                "",
            ]
        )
    report_lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference response-window classifier only.",
            "No abundance, recurrent multiplication, or CUDA readiness claim.",
            "```",
            "",
        ]
    )

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": overall, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
