#!/usr/bin/env python3
"""P31 Step 12G: classify the clean adaptive-refinement object from Step 12F."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
IN = ROOT / "outputs" / "p31" / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1" / "summary.json"
OUT = ROOT / "outputs" / "p31" / "step12g-localized-flux-amplification-classifier-v1"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def pressure_metrics(row: dict[str, Any]) -> dict[str, float]:
    leaves = load_jsonl(ROOT / row["output_dir"] / "leaf_table.jsonl")
    child_ids = {int(leaf["leaf_id"]) for leaf in leaves if leaf["parent_id"] is not None}
    metrics: dict[str, float] = {}
    for field in ("spark_score", "split_pressure"):
        values = np.asarray([max(float(leaf[field]), 0.0) for leaf in leaves], dtype=np.float64)
        child_sum = sum(max(float(leaf[field]), 0.0) for leaf in leaves if int(leaf["leaf_id"]) in child_ids)
        total_sum = float(np.sum(values))
        metrics[f"{field}_max"] = float(np.max(values)) if values.size else 0.0
        metrics[f"{field}_q99"] = float(np.quantile(values, 0.99)) if values.size else 0.0
        metrics[f"{field}_total"] = total_sum
        metrics[f"{field}_child_fraction"] = child_sum / max(total_sum, 1.0e-12)
    return metrics


def classify_source(source_class: dict[str, Any], branch_rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    adaptive = branch_rows["adaptive_on"]
    fixed_coarse = branch_rows["fixed_coarse"]
    fixed_fine = branch_rows["fixed_fine_budget"]

    adaptive_pressure = pressure_metrics(adaptive)
    coarse_pressure = pressure_metrics(fixed_coarse)
    fine_pressure = pressure_metrics(fixed_fine)
    comparisons = source_class["comparisons"]
    adaptive_vs_coarse_face_flux_ratio = (
        source_class["branch_metrics"]["adaptive_on"]["face_flux_l1"]
        / max(source_class["branch_metrics"]["fixed_coarse"]["face_flux_l1"], 1.0e-12)
    )
    adaptive_vs_fine_face_flux_ratio = (
        source_class["branch_metrics"]["adaptive_on"]["face_flux_l1"]
        / max(source_class["branch_metrics"]["fixed_fine_budget"]["face_flux_l1"], 1.0e-12)
    )
    split_max_vs_coarse = adaptive_pressure["split_pressure_max"] / max(coarse_pressure["split_pressure_max"], 1.0e-12)
    split_max_vs_fine = adaptive_pressure["split_pressure_max"] / max(fine_pressure["split_pressure_max"], 1.0e-12)
    spark_max_vs_coarse = adaptive_pressure["spark_score_max"] / max(coarse_pressure["spark_score_max"], 1.0e-12)
    spark_max_vs_fine = adaptive_pressure["spark_score_max"] / max(fine_pressure["spark_score_max"], 1.0e-12)

    distributed_authority_lost = (
        comparisons["adaptive_vs_coarse_score_delta"] < 0.0
        and comparisons["adaptive_vs_fine_score_delta"] < 0.0
    )
    localized_flux_amplified = adaptive_vs_coarse_face_flux_ratio >= 100.0 and adaptive_vs_fine_face_flux_ratio >= 100.0
    event_pressure_amplified = split_max_vs_coarse >= 10.0 and split_max_vs_fine >= 10.0
    event_pressure_in_children = (
        adaptive_pressure["split_pressure_child_fraction"] >= 0.90
        and adaptive_pressure["spark_score_child_fraction"] >= 0.90
    )
    if (
        source_class["checks"]["all_branches_clean"]
        and source_class["checks"]["refined_transport_ok"]
        and distributed_authority_lost
        and localized_flux_amplified
        and event_pressure_amplified
        and event_pressure_in_children
    ):
        classification = "clean_refined_flux_localization_event_pressure_precursor"
    elif localized_flux_amplified and distributed_authority_lost:
        classification = "clean_refined_flux_localization_without_event_pressure_confirmation"
    elif distributed_authority_lost:
        classification = "clean_adaptive_refinement_distributed_authority_loss"
    else:
        classification = "unclassified_clean_adaptive_refinement_object"

    return {
        "source_id": source_class["source_id"],
        "classification": classification,
        "checks": {
            "all_branches_clean": source_class["checks"]["all_branches_clean"],
            "refined_transport_ok": source_class["checks"]["refined_transport_ok"],
            "distributed_authority_lost": distributed_authority_lost,
            "localized_flux_amplified": localized_flux_amplified,
            "event_pressure_amplified": event_pressure_amplified,
            "event_pressure_in_children": event_pressure_in_children,
        },
        "comparisons": {
            "adaptive_vs_coarse_face_flux_ratio": adaptive_vs_coarse_face_flux_ratio,
            "adaptive_vs_fine_face_flux_ratio": adaptive_vs_fine_face_flux_ratio,
            "split_max_vs_coarse": split_max_vs_coarse,
            "split_max_vs_fine": split_max_vs_fine,
            "spark_max_vs_coarse": spark_max_vs_coarse,
            "spark_max_vs_fine": spark_max_vs_fine,
            "adaptive_vs_coarse_score_delta": comparisons["adaptive_vs_coarse_score_delta"],
            "adaptive_vs_fine_score_delta": comparisons["adaptive_vs_fine_score_delta"],
        },
        "adaptive_pressure": adaptive_pressure,
        "fixed_coarse_pressure": coarse_pressure,
        "fixed_fine_pressure": fine_pressure,
    }


def classify_overall(rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    class_counts: dict[str, int] = {}
    for row in rows:
        class_counts[row["classification"]] = class_counts.get(row["classification"], 0) + 1
    if class_counts.get("clean_refined_flux_localization_event_pressure_precursor", 0) == len(rows):
        return "step12g_paired_clean_refined_flux_localization_event_pressure_precursor", class_counts
    if class_counts.get("clean_refined_flux_localization_event_pressure_precursor", 0):
        return "step12g_single_source_clean_refined_flux_localization_event_pressure_precursor", class_counts
    if class_counts.get("clean_refined_flux_localization_without_event_pressure_confirmation", 0):
        return "step12g_clean_refined_flux_localization_without_event_pressure_confirmation", class_counts
    return "step12g_no_reusable_clean_refined_flux_localization_object", class_counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12G - Localized Flux Amplification Classifier",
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
    lines.extend(["```", "", "Source classifications:", ""])
    for row in summary["source_rows"]:
        c = row["comparisons"]
        p = row["adaptive_pressure"]
        lines.extend(
            [
                f"## {row['source_id']}",
                "",
                "```text",
                row["classification"],
                f"distributed_authority_lost: {row['checks']['distributed_authority_lost']}",
                f"localized_flux_amplified: {row['checks']['localized_flux_amplified']}",
                f"event_pressure_amplified: {row['checks']['event_pressure_amplified']}",
                f"event_pressure_in_children: {row['checks']['event_pressure_in_children']}",
                f"adaptive_vs_coarse_face_flux_ratio: {c['adaptive_vs_coarse_face_flux_ratio']:.6e}",
                f"adaptive_vs_fine_face_flux_ratio: {c['adaptive_vs_fine_face_flux_ratio']:.6e}",
                f"split_max_vs_coarse: {c['split_max_vs_coarse']:.6e}",
                f"split_max_vs_fine: {c['split_max_vs_fine']:.6e}",
                f"spark_max_vs_coarse: {c['spark_max_vs_coarse']:.6e}",
                f"spark_max_vs_fine: {c['spark_max_vs_fine']:.6e}",
                f"adaptive_split_pressure_child_fraction: {p['split_pressure_child_fraction']:.6e}",
                f"adaptive_spark_score_child_fraction: {p['spark_score_child_fraction']:.6e}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Interpretation:",
            "",
            "```text",
            summary["interpretation"],
            "```",
            "",
            "Next step:",
            "",
            "```text",
            summary["next_step"]["title"],
            summary["next_step"]["rationale"],
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    step12f = json.loads(IN.read_text(encoding="utf-8"))
    branch_rows_by_source: dict[str, dict[str, dict[str, Any]]] = {}
    for row in step12f["rows"]:
        branch_rows_by_source.setdefault(row["source_id"], {})[row["branch"]] = row
    source_rows = [
        classify_source(source_class, branch_rows_by_source[source_class["source_id"]])
        for source_class in step12f["source_classes"]
    ]
    classification, class_counts = classify_overall(source_rows)
    if classification == "step12g_paired_clean_refined_flux_localization_event_pressure_precursor":
        interpretation = (
            "The clean adaptive voxel object is not distributed carrier improvement. It is localized flux amplification "
            "whose spark/split pressure is concentrated in refined children. This makes the next P31 target event-locality "
            "and split-support capacity, not fixed-dx carrier authority."
        )
        next_step = {
            "id": "Step 12H",
            "title": "Event-locality comparison under the clean envelope",
            "rationale": (
                "Use the same clean dt_half envelope to compare whether adaptive support improves spark/split locality "
                "and split-readiness over fixed controls, instead of scoring it as distributed abundance."
            ),
        }
    else:
        interpretation = (
            "Step 12F's adaptive object did not classify as a reusable event-locality precursor. "
            "The voxel line remains clean but lacks a clear next target."
        )
        next_step = {
            "id": "Step 12H",
            "title": "Revisit voxel target taxonomy before more runs",
            "rationale": "Do not add geometry until the clean adaptive-refinement object has a stable interpretation.",
        }
    summary = {
        "schema_id": "p31_step12g_localized_flux_amplification_classifier_summary",
        "status": "completed_analysis_only_classifier",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 analysis-only classification over Step 12F outputs",
        "source_rows": source_rows,
        "interpretation": interpretation,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
