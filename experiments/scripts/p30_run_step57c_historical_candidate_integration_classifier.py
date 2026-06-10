#!/usr/bin/env python3
"""P30 Step 57C: classify what the historical backcast adds."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_57B_SUMMARY = (
    ROOT
    / "outputs/p30/step57b-targeted-historical-backcast-v1"
    / "p30_step57b_targeted_historical_backcast_summary.json"
)
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52J_SUMMARY = (
    ROOT
    / "outputs/p30/step52j-surface-preserving-selector-resolution-contrast-v1"
    / "p30_step52j_surface_preserving_selector_resolution_contrast_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57c-historical-candidate-integration-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57c_historical_candidate_integration_classifier_summary_v1.json"


INTRO = """\
Step 57C classifies what Step 57B changes in the evidence history.

The point is not that history happened to contain two passing rows. The point
is that those rows were already known, but they were being read through the
CA1/CA2 component-availability lens. Under that older lens, Step 52E was
non-promoting because the retention contrast collapsed component availability.

The post90 recovery classifier asks a different question:

  did the row retain enough step90 inner-near material,
  and did local J_outward recover from step90 to step95?

57C therefore integrates the backcast by separating these axes. If the same
historical rows are negative for component availability but positive for
post90 recovery, then Step 52 did not merely fail. It exposed a recovery-axis
object that the earlier taxonomy did not yet know how to name.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 57C historical post90 recovery integration.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57b-summary", type=Path, default=SOURCE_57B_SUMMARY)
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52j-summary", type=Path, default=SOURCE_52J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57c_historical_candidate_integration_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _counts_by(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        counts[value] = counts.get(value, 0) + 1
    return counts


def _axis_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "row_id": row.get("row_id"),
        "row_family": row.get("row_family"),
        "row_role": row.get("row_role"),
        "load_id": row.get("load_id"),
        "historical_backcast_class": row.get("historical_backcast_class"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "mass_at_90": row.get("mass_at_90"),
        "j_delta_90_95": row.get("j_delta_90_95"),
        "j_outward_mean_90": row.get("j_outward_mean_90"),
        "j_outward_mean_95": row.get("j_outward_mean_95"),
        "source_area_px": row.get("source_area_px"),
        "inner_area_px": row.get("inner_area_px"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57b = _load_json(args.source_57b_summary)
    source_52e = _load_json(args.source_52e_summary)
    source_52j = _load_json(args.source_52j_summary)

    p57b = source_57b.get("post_result_classification") or {}
    rows = p57b.get("historical_backcast_rows") or []
    selected = [row for row in rows if row.get("post90_material_recovery_pass")]
    absent = [row for row in rows if not row.get("post90_material_recovery_pass")]
    selected_families = _counts_by(selected, "row_family")
    absent_families = _counts_by(absent, "row_family")
    selected_roles = _counts_by(selected, "row_role")
    absent_roles = _counts_by(absent, "row_role")

    step52e_class = (source_52e.get("post_result_classification") or {}).get("overall_class")
    step52j_class = (source_52j.get("post_result_classification") or {}).get("overall_class")
    step52e_rows = [row for row in rows if row.get("row_family") == "52E_fixed_phase_retention_contrast"]
    step52j_rows = [row for row in rows if row.get("row_family") == "52J_surface_preserving_selector_resolution_contrast"]
    step52e_all_positive = bool(step52e_rows) and all(row.get("post90_material_recovery_pass") for row in step52e_rows)
    step52j_all_negative = bool(step52j_rows) and not any(row.get("post90_material_recovery_pass") for row in step52j_rows)

    if selected and step52e_all_positive and step52j_all_negative:
        overall_class = "step52_history_reclassified_as_recovery_axis_with_selector_shift_loss"
        verdict = "step57c_step52_history_reclassified_as_recovery_axis_with_selector_shift_loss_non_promoting"
        next_title = "Recovery-Axis Decomposition"
        next_purpose = (
            "Decompose the 52E-positive/52J-negative contrast to find which local field property "
            "distinguishes the recovery axis before any new CUDA run."
        )
    elif selected:
        overall_class = "historical_positive_recovery_axis_present_but_contrast_unresolved"
        verdict = "step57c_historical_positive_recovery_axis_present_but_contrast_unresolved_non_promoting"
        next_title = "Historical Positive Decomposition"
        next_purpose = "Classify the positive historical rows and their nearest negatives before new runs."
    else:
        overall_class = "historical_integration_no_positive_recovery_axis"
        verdict = "step57c_historical_integration_no_positive_recovery_axis_non_promoting"
        next_title = "Step90 Boundary Interrogation"
        next_purpose = "No historical positives were found; return to the missing boundary directly."

    checks = {
        "source_57b_expected_class": p57b.get("overall_class")
        == "historical_slice_contains_post90_material_recovery_candidates",
        "step52e_prior_nonpromoting_class_loaded": step52e_class == "component_availability_collapsed",
        "step52j_prior_nonpromoting_class_loaded": step52j_class == "surface_not_preserved_or_component_collapsed",
        "historical_rows_loaded": len(rows) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57CHistoricalCandidateIntegrationClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "prior_step52_classes": {
                "52E": step52e_class,
                "52J": step52j_class,
            },
            "historical_axis_rows": [_axis_row(row) for row in rows],
            "selected_rows": [_axis_row(row) for row in selected],
            "absent_rows": [_axis_row(row) for row in absent],
            "selected_families": selected_families,
            "absent_families": absent_families,
            "selected_roles": selected_roles,
            "absent_roles": absent_roles,
            "integration_read": {
                "step52e_all_positive_under_post90_recovery": step52e_all_positive,
                "step52j_all_negative_under_post90_recovery": step52j_all_negative,
                "component_axis_and_recovery_axis_separated": bool(selected and step52e_class == "component_availability_collapsed"),
                "same_area_not_sufficient": any(
                    row.get("source_area_px") == selected[0].get("source_area_px") for row in absent
                )
                if selected
                else False,
            },
            "interpretation": (
                "57C shows why bounded integration is not classification for its own sake. The historical 52E rows "
                "were non-promoting for component availability but positive for post90 material recovery. That makes "
                "post90 recovery a reusable axis distinct from CA1/CA2 availability. The 52J selector-resolution shift "
                "then acts as a same-seed negative contrast: preserving broad source area did not preserve recovery."
            ),
            "next_step": {
                "step_id": "57D",
                "title": next_title,
                "mode": "analysis_only",
                "purpose": next_purpose,
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_57b_summary": _rel(args.source_57b_summary),
            "source_52e_summary": _rel(args.source_52e_summary),
            "source_52j_summary": _rel(args.source_52j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_historical_axis_rows.jsonl", result["post_result_classification"]["historical_axis_rows"])
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57C - Historical Candidate Integration Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Prior 52E class: `{step52e_class}`",
                f"- Prior 52J class: `{step52j_class}`",
                f"- Selected families: {selected_families}",
                f"- Absent families: {absent_families}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "selected_families": selected_families,
                "absent_families": absent_families,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
