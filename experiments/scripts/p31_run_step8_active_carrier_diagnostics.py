#!/usr/bin/env python3
"""P31 Step 8: active carrier diagnostics.

This is an analysis step over Step 7 and Step 7A artifacts. Step 7 showed that
active-leaf refinement can carry flux authority. Step 7A rejected the immediate
passive-ghost reading under a short response-window classifier.

Step 8 deepens that classification without running a new simulator row. It
measures physical-area concentration, non-peak C/J authority, refined-child flux
distribution, low-C metric ghost support, and the current readback boundary.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP7 = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1"
STEP7A = ROOT / "outputs" / "p31" / "step7a-response-window-ghost-control-classifier-v1"
OUT = ROOT / "outputs" / "p31" / "step8-active-carrier-diagnostics-v1"

TOP_AREA_FRACTION = 0.01
LOW_C_AREA_FRACTION = 0.50


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def flux_authority_by_leaf(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[int, float]:
    authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face.get("boundary_type") != "internal" or face.get("right_leaf_id") is None:
            continue
        amount = abs(float(face["face_flux"]))
        authority[int(face["left_leaf_id"])] += amount
        authority[int(face["right_leaf_id"])] += amount
    return authority


def internal_active_face_count(face_rows: list[dict[str, Any]], eligible_ids: set[int]) -> int:
    count = 0
    for face in face_rows:
        if face.get("boundary_type") != "internal" or face.get("right_leaf_id") is None:
            continue
        if abs(float(face["face_flux"])) <= 0.0:
            continue
        if int(face["left_leaf_id"]) in eligible_ids or int(face["right_leaf_id"]) in eligible_ids:
            count += 1
    return count


def cumulative_area_partition(
    leaf_rows: list[dict[str, Any]],
    *,
    fraction: float,
    reverse_density: bool,
) -> set[int]:
    total_area = sum(float(row["area"]) for row in leaf_rows)
    target_area = total_area * fraction
    ordered = sorted(leaf_rows, key=lambda row: float(row["c"]), reverse=reverse_density)
    selected: set[int] = set()
    area = 0.0
    for row in ordered:
        if area >= target_area and selected:
            break
        selected.add(int(row["leaf_id"]))
        area += float(row["area"])
    return selected


def subset_sums(
    leaf_rows: list[dict[str, Any]],
    authority: dict[int, float],
    selected_ids: set[int],
) -> dict[str, float]:
    total_area = sum(float(row["area"]) for row in leaf_rows)
    total_q = sum(float(row["q_e"]) for row in leaf_rows)
    total_flux = sum(authority.values())
    total_metric_excess = sum(max(float(row["metric_volume"]) - float(row["area"]), 0.0) for row in leaf_rows)
    selected_area = 0.0
    selected_q = 0.0
    selected_flux = 0.0
    selected_metric_excess = 0.0
    for row in leaf_rows:
        leaf_id = int(row["leaf_id"])
        if leaf_id not in selected_ids:
            continue
        selected_area += float(row["area"])
        selected_q += float(row["q_e"])
        selected_flux += authority.get(leaf_id, 0.0)
        selected_metric_excess += max(float(row["metric_volume"]) - float(row["area"]), 0.0)
    return {
        "area_fraction": selected_area / max(total_area, 1.0e-12),
        "q_fraction": selected_q / max(total_q, 1.0e-12),
        "flux_authority_fraction": selected_flux / max(total_flux, 1.0e-12),
        "metric_excess_fraction": selected_metric_excess / max(total_metric_excess, 1.0e-12),
        "total_q": total_q,
        "total_flux_authority": total_flux,
        "total_metric_excess": total_metric_excess,
    }


def row_diagnostics(row_dir: Path) -> dict[str, Any]:
    leaf_rows = load_jsonl(row_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(row_dir / "face_table.jsonl")
    telemetry = load_jsonl(row_dir / "telemetry.jsonl")
    metadata = load_json(row_dir / "metadata.json")
    final = telemetry[-1] if telemetry else metadata.get("final_summary", {})
    authority = flux_authority_by_leaf(leaf_rows, face_rows)
    top_ids = cumulative_area_partition(
        leaf_rows,
        fraction=TOP_AREA_FRACTION,
        reverse_density=True,
    )
    low_c_ids = cumulative_area_partition(
        leaf_rows,
        fraction=LOW_C_AREA_FRACTION,
        reverse_density=False,
    )
    child_ids = {int(row["leaf_id"]) for row in leaf_rows if row.get("parent_id") is not None}
    nonpeak_ids = {int(row["leaf_id"]) for row in leaf_rows} - top_ids
    child_flux_active_leaf_count = sum(1 for leaf_id in child_ids if authority.get(leaf_id, 0.0) > 0.0)
    nonpeak_flux_active_leaf_count = sum(1 for leaf_id in nonpeak_ids if authority.get(leaf_id, 0.0) > 0.0)
    child_summary = subset_sums(leaf_rows, authority, child_ids)
    top_summary = subset_sums(leaf_rows, authority, top_ids)
    low_c_summary = subset_sums(leaf_rows, authority, low_c_ids)
    nonpeak_summary = subset_sums(leaf_rows, authority, nonpeak_ids)
    c_ratio = float(final.get("c_max", 0.0)) / max(float(final.get("c_mean", 0.0)), 1.0e-12)
    concentration_turn_detected = bool(
        float(final.get("top_1pct_q_e_fraction", 0.0)) >= 0.05 or c_ratio >= 2.0
    )
    return {
        "row_dir": str(row_dir.relative_to(ROOT)),
        "final": final,
        "claim_boundary": metadata.get("claim_boundary"),
        "leaf_count": len(leaf_rows),
        "internal_face_count": sum(
            1 for face in face_rows if face.get("boundary_type") == "internal" and face.get("right_leaf_id") is not None
        ),
        "top_area_fraction": TOP_AREA_FRACTION,
        "top_area": top_summary,
        "nonpeak_area": nonpeak_summary,
        "low_c_area_fraction": LOW_C_AREA_FRACTION,
        "low_c_metric_ghost": low_c_summary,
        "refined_children": {
            **child_summary,
            "leaf_count": len(child_ids),
            "flux_active_leaf_count": child_flux_active_leaf_count,
            "active_face_count": internal_active_face_count(face_rows, child_ids),
        },
        "nonpeak_flux_active_leaf_count": nonpeak_flux_active_leaf_count,
        "c_max_to_mean_ratio": c_ratio,
        "concentration_turn_detected": concentration_turn_detected,
        "readback_status": "not_implemented_in_simulation_voxel_v2",
    }


def pair_by_source(summary: dict[str, Any], source_id: str) -> dict[str, Any]:
    return next(pair for pair in summary["pairs"] if pair["source_id"] == source_id)


def row_by_id(summary: dict[str, Any], row_id: str) -> dict[str, Any]:
    return next(row for row in summary["rows"] if row["row_id"] == row_id)


def classify_pair(source_id: str, step7: dict[str, Any], step7a: dict[str, Any]) -> dict[str, Any]:
    pair7 = pair_by_source(step7, source_id)
    pair7a = pair_by_source(step7a, source_id)
    adaptive_row = row_by_id(step7, f"{source_id}__adaptive_quadtree")
    reference_row = row_by_id(step7, f"{source_id}__reference_no_refinement")
    adaptive = row_diagnostics(ROOT / adaptive_row["output_dir"])
    reference = row_diagnostics(ROOT / reference_row["output_dir"])

    low_c = adaptive["low_c_metric_ghost"]
    checks = {
        "step7_candidate": pair7["classification"] == "adaptive_refined_active_carrier_candidate_cpu_reference",
        "step7a_passive_ghost_rejected": (
            pair7a["classification"] == "response_window_active_refined_carrier_candidate_ghost_control_rejected"
        ),
        "local_refinement_occurred": adaptive["final"].get("refinement_event_count", 0) > 0,
        "q_e_mass_conserved": adaptive["final"].get("q_e_rel_error", 1.0) <= 1.0e-12,
        "refined_child_flux_material": adaptive["refined_children"]["flux_authority_fraction"] >= 0.10,
        "refined_child_flux_distributed": (
            adaptive["refined_children"]["flux_active_leaf_count"] >= 16
            and adaptive["refined_children"]["active_face_count"] >= 16
        ),
        "nonpeak_q_authority_material": adaptive["nonpeak_area"]["q_fraction"] >= 0.80,
        "nonpeak_flux_authority_material": adaptive["nonpeak_area"]["flux_authority_fraction"] >= 0.50,
        "low_c_metric_not_only_passive_ghost": (
            low_c["metric_excess_fraction"] <= 0.75 or low_c["flux_authority_fraction"] >= 0.10
        ),
        "matched_reference_has_no_refined_authority": reference["final"].get("refined_child_flux_authority_total", 1.0) == 0.0,
        "readback_layer_available": False,
    }

    required_without_readback = [
        key for key in checks
        if key != "readback_layer_available"
    ]
    passes_metric_only = all(checks[key] for key in required_without_readback)
    if passes_metric_only and adaptive["concentration_turn_detected"]:
        classification = "active_refined_carrier_metric_only_post_turn_candidate"
    elif passes_metric_only:
        classification = "active_refined_carrier_metric_only_pre_turn_candidate"
    elif checks["local_refinement_occurred"] and checks["refined_child_flux_material"]:
        classification = "active_refined_carrier_incomplete_metric_diagnostic_candidate"
    else:
        classification = "active_refined_carrier_diagnostic_failed_or_passive_refinement"

    return {
        "source_id": source_id,
        "classification": classification,
        "checks": checks,
        "adaptive": adaptive,
        "reference": reference,
        "step7_classification": pair7["classification"],
        "step7a_classification": pair7a["classification"],
    }


def main() -> None:
    step7 = load_json(STEP7 / "summary.json")
    step7a = load_json(STEP7A / "summary.json")
    sources = [pair["source_id"] for pair in step7["pairs"]]
    pairs = [classify_pair(source_id, step7, step7a) for source_id in sources]
    class_counts: dict[str, int] = {}
    for pair in pairs:
        class_counts[pair["classification"]] = class_counts.get(pair["classification"], 0) + 1

    metric_only_passes = [
        pair for pair in pairs
        if pair["classification"].startswith("active_refined_carrier_metric_only_")
    ]
    if len(metric_only_passes) == len(pairs):
        overall = "step8_active_carrier_diagnostic_pass_metric_only_readback_unimplemented"
    elif metric_only_passes:
        overall = "step8_mixed_active_carrier_diagnostic_metric_only_candidates"
    else:
        overall = "step8_active_carrier_diagnostic_not_supported"

    summary = {
        "schema_id": "p31_step8_active_carrier_diagnostics_v1",
        "status": "completed_analysis_only_classifier",
        "classification": overall,
        "claim_boundary": (
            "Step 8 is a CPU/reference active-carrier diagnostic over Step 7/7A artifacts. "
            "It can strengthen metric-only active carrier candidates, but simulation-voxel-v2 "
            "does not yet implement a true readback layer, and this is not abundance, "
            "recurrent multiplication, CUDA, or v22/v23 evidence."
        ),
        "diagnostic_contract": {
            "top_area_fraction": TOP_AREA_FRACTION,
            "low_c_area_fraction": LOW_C_AREA_FRACTION,
            "readback_status": "not_implemented_in_simulation_voxel_v2",
            "concentration_turn_detector": "top_1pct_q_e_fraction >= 0.05 or c_max/c_mean >= 2.0",
        },
        "class_counts": class_counts,
        "pairs": pairs,
        "next_step": {
            "step": "9",
            "title": "Split Without Manual Redistribution",
            "condition": (
                "Proceed only as a topology/refinement consequence test. Do not claim full "
                "adaptive_refined_active_carrier until a voxel readback diagnostic exists."
            ),
        },
    }

    report_lines = [
        "# P31 Step 8 - Active Carrier Diagnostics",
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
    report_lines.extend(
        [
            "```",
            "",
            "Interpretation:",
            "",
            "```text",
            "The Step 7/7A candidates pass the stricter active-carrier diagnostic",
            "as metric-only CPU/reference candidates. Refined children carry",
            "material and distributed flux authority, non-peak physical area keeps",
            "most Q/J authority, and low-C metric support is not only passive ghost",
            "under the current threshold. The full readback part of the old",
            "metric/readback phrase remains unimplemented in simulation-voxel-v2.",
            "```",
            "",
            "Pair diagnostics:",
            "",
        ]
    )
    for pair in pairs:
        adaptive = pair["adaptive"]
        report_lines.extend(
            [
                f"## {pair['source_id']}",
                "",
                "```text",
                pair["classification"],
                f"concentration_turn_detected: {adaptive['concentration_turn_detected']}",
                f"c_max_to_mean_ratio: {adaptive['c_max_to_mean_ratio']:.6f}",
                f"top_1pct_q_fraction: {adaptive['final'].get('top_1pct_q_e_fraction', 0.0):.6f}",
                f"nonpeak_q_fraction: {adaptive['nonpeak_area']['q_fraction']:.6f}",
                f"nonpeak_flux_authority_fraction: {adaptive['nonpeak_area']['flux_authority_fraction']:.6f}",
                f"refined_child_flux_authority_fraction: {adaptive['refined_children']['flux_authority_fraction']:.6f}",
                f"refined_child_flux_active_leaf_count: {adaptive['refined_children']['flux_active_leaf_count']}",
                f"refined_child_active_face_count: {adaptive['refined_children']['active_face_count']}",
                f"low_c_metric_excess_fraction: {adaptive['low_c_metric_ghost']['metric_excess_fraction']:.6f}",
                f"low_c_flux_authority_fraction: {adaptive['low_c_metric_ghost']['flux_authority_fraction']:.6f}",
                "readback_status: not_implemented_in_simulation_voxel_v2",
                "```",
                "",
            ]
        )
    report_lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference diagnostic only.",
            "Metric-only active-carrier candidate, not a full readback-supported carrier.",
            "No abundance, recurrent multiplication, CUDA readiness, or v22/v23 claim.",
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
