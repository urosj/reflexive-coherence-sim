#!/usr/bin/env python3
"""P31 Step 12J: post-split consequence audit over Step 12F/12H outputs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP12F = ROOT / "outputs" / "p31" / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1" / "summary.json"
STEP12H = ROOT / "outputs" / "p31" / "step12h-clean-envelope-split-support-check-v1" / "summary.json"
OUT = ROOT / "outputs" / "p31" / "step12j-post-split-consequence-audit-v1"


def rel_delta(split_value: float, control_value: float) -> float:
    return (split_value - control_value) / max(abs(control_value), 1.0e-12)


def row_delta(no_split: dict[str, Any], split: dict[str, Any]) -> dict[str, float]:
    return {
        "face_flux_l1_rel_delta": rel_delta(float(split["final"]["face_flux_l1"]), float(no_split["final"]["face_flux_l1"])),
        "face_flux_l1_abs_delta": float(split["final"]["face_flux_l1"]) - float(no_split["final"]["face_flux_l1"]),
        "omega_h_component_count_delta": float(split["final"]["omega_h_component_count"]) - float(no_split["final"]["omega_h_component_count"]),
        "split_pressure_max_rel_delta": rel_delta(float(split["final"]["split_pressure_max"]), float(no_split["final"]["split_pressure_max"])),
        "split_pressure_max_abs_delta": float(split["final"]["split_pressure_max"]) - float(no_split["final"]["split_pressure_max"]),
        "split_barrier_face_count_delta": float(split["final"]["split_barrier_face_count"]) - float(no_split["final"]["split_barrier_face_count"]),
        "leaf_count_delta": float(split["final"]["leaf_count"]) - float(no_split["final"]["leaf_count"]),
    }


def classify_source(source_id: str, no_rows: dict[str, dict[str, Any]], split_rows: dict[str, dict[str, Any]], step12h_source: dict[str, Any]) -> dict[str, Any]:
    deltas = {branch: row_delta(no_rows[branch], split_rows[branch]) for branch in ("fixed_coarse", "adaptive_on", "fixed_fine_budget")}
    adaptive = deltas["adaptive_on"]
    fixed_max_face_flux_abs_rel = max(
        abs(deltas["fixed_coarse"]["face_flux_l1_rel_delta"]),
        abs(deltas["fixed_fine_budget"]["face_flux_l1_rel_delta"]),
    )
    adaptive_flux_rechannel = abs(adaptive["face_flux_l1_rel_delta"]) >= 0.10
    fixed_flux_stable = fixed_max_face_flux_abs_rel <= 0.10
    adaptive_barrier_created = adaptive["split_barrier_face_count_delta"] > 0.0
    adaptive_refined_split = step12h_source["comparisons"]["adaptive_split_parent_refined_leaf_fraction"] >= 0.90
    freeze_coupled = adaptive["leaf_count_delta"] < 0.0 and bool(split_rows["adaptive_on"]["config"].get("split_freeze_refinement_after_execute", False))
    if adaptive_flux_rechannel and fixed_flux_stable and adaptive_barrier_created and adaptive_refined_split and freeze_coupled:
        classification = "adaptive_refined_child_split_consequence_candidate_freeze_coupled"
    elif adaptive_flux_rechannel and fixed_flux_stable and adaptive_barrier_created:
        classification = "adaptive_split_consequence_candidate"
    elif adaptive_barrier_created:
        classification = "split_barrier_without_clear_adaptive_consequence"
    else:
        classification = "broad_split_execution_without_adaptive_consequence"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "adaptive_flux_rechannel": adaptive_flux_rechannel,
            "fixed_flux_stable": fixed_flux_stable,
            "adaptive_barrier_created": adaptive_barrier_created,
            "adaptive_refined_split": adaptive_refined_split,
            "freeze_coupled": freeze_coupled,
        },
        "deltas": deltas,
    }


def classify_overall(source_rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for row in source_rows:
        counts[row["classification"]] = counts.get(row["classification"], 0) + 1
    if counts.get("adaptive_refined_child_split_consequence_candidate_freeze_coupled", 0) == len(source_rows):
        return "step12j_paired_adaptive_refined_child_split_consequence_candidate_freeze_coupled", counts
    if counts.get("adaptive_refined_child_split_consequence_candidate_freeze_coupled", 0):
        return "step12j_mixed_adaptive_refined_child_split_consequence_candidate_freeze_coupled", counts
    if counts.get("adaptive_split_consequence_candidate", 0):
        return "step12j_adaptive_split_consequence_candidate", counts
    return "step12j_broad_split_execution_without_adaptive_consequence", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12J - Post-Split Consequence Audit",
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
        lines.extend(
            [
                f"## {row['source_id']}",
                "",
                "```text",
                row["classification"],
                f"adaptive_flux_rechannel: {row['checks']['adaptive_flux_rechannel']}",
                f"fixed_flux_stable: {row['checks']['fixed_flux_stable']}",
                f"adaptive_barrier_created: {row['checks']['adaptive_barrier_created']}",
                f"adaptive_refined_split: {row['checks']['adaptive_refined_split']}",
                f"freeze_coupled: {row['checks']['freeze_coupled']}",
                f"adaptive_face_flux_l1_rel_delta: {row['deltas']['adaptive_on']['face_flux_l1_rel_delta']:.6e}",
                f"fixed_coarse_face_flux_l1_rel_delta: {row['deltas']['fixed_coarse']['face_flux_l1_rel_delta']:.6e}",
                f"fixed_fine_face_flux_l1_rel_delta: {row['deltas']['fixed_fine_budget']['face_flux_l1_rel_delta']:.6e}",
                f"adaptive_leaf_count_delta: {row['deltas']['adaptive_on']['leaf_count_delta']:.6e}",
                f"adaptive_split_barrier_face_count_delta: {row['deltas']['adaptive_on']['split_barrier_face_count_delta']:.6e}",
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
    step12f = json.loads(STEP12F.read_text(encoding="utf-8"))
    step12h = json.loads(STEP12H.read_text(encoding="utf-8"))
    no_rows: dict[str, dict[str, dict[str, Any]]] = {}
    split_rows: dict[str, dict[str, dict[str, Any]]] = {}
    h_classes = {row["source_id"]: row for row in step12h["source_classes"]}
    for row in step12f["rows"]:
        no_rows.setdefault(row["source_id"], {})[row["branch"]] = row
    for row in step12h["rows"]:
        split_rows.setdefault(row["source_id"], {})[row["branch"]] = row
    source_rows = [
        classify_source(source_id, no_rows[source_id], split_rows[source_id], h_classes[source_id])
        for source_id in sorted(no_rows)
    ]
    classification, class_counts = classify_overall(source_rows)
    if "freeze_coupled" in classification:
        interpretation = (
            "Adaptive split execution produces a post-split consequence relative to no-split controls: large adaptive face-flux "
            "rechanneling while fixed branches remain nearly unchanged. The consequence is not yet clean proof because it is "
            "coupled to split_freeze_refinement_after_execute and must be separated from the barrier effect."
        )
        next_step = {
            "id": "Step 12K",
            "title": "Split barrier versus refinement-freeze ablation",
            "rationale": "Rerun the clean split rows with refinement freeze disabled to separate barrier consequence from refinement-cadence consequence.",
        }
    else:
        interpretation = (
            "The broad split policy did not produce a clear adaptive-specific post-split consequence."
        )
        next_step = {
            "id": "Step 12K",
            "title": "Split policy boundary review",
            "rationale": "Do not tune split policy until the missing consequence class is identified.",
        }
    summary = {
        "schema_id": "p31_step12j_post_split_consequence_audit_summary",
        "status": "completed_analysis_only_post_split_audit",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 analysis-only consequence audit over Step 12F/12H outputs",
        "source_rows": source_rows,
        "interpretation": interpretation,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
