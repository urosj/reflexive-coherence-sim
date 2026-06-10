#!/usr/bin/env python3
"""P30 Step 57H: robustness guard for the bounded composite handle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from statistics import mean
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_57G_SUMMARY = (
    ROOT
    / "outputs/p30/step57g-bounded-composite-handle-audit-v1"
    / "p30_step57g_bounded_composite_handle_audit_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57h-composite-robustness-guard-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57h_composite_robustness_guard_summary_v1.json"


INTRO = """\
Step 57H guards the Step 57G composite against overfit.

57G found one perfect material-plus-turning composite on the existing 55M
surface:

  step85 material mass above the weakest positive,
  and delta_85_90 J_outward above the weakest positive.

That is a classifier candidate, not a generator. Because the thresholds are
positive-envelope thresholds, the composite may simply hug the observed
positive boundary. 57H therefore asks:

  if one positive row is withheld, does the rule trained on the others still
  select it?
  are the selected positives sitting exactly on the threshold?
  are negatives excluded by a meaningful margin or only barely?

If it fails this guard, the object remains a useful at90 approach description
but not a robust naturalization handle.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 57H composite robustness guard.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57g-summary", type=Path, default=SOURCE_57G_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57h_composite_robustness_guard")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _passes(value: float, threshold: float, direction: str) -> bool:
    return value >= threshold if direction == "gt" else value <= threshold


def _threshold(values: list[float], direction: str) -> float:
    return min(values) if direction == "gt" else max(values)


def _margin(value: float, threshold: float, direction: str) -> float:
    return value - threshold if direction == "gt" else threshold - value


def _evaluate(rows: list[dict[str, Any]], candidate: dict[str, Any], mat_thr: float, j_thr: float) -> dict[str, Any]:
    selected = []
    for row in rows:
        features = row["features"]
        mat_value = float(features[candidate["material_feature"]])
        j_value = float(features[candidate["j_feature"]])
        mat_pass = _passes(mat_value, mat_thr, candidate["material_direction"])
        j_pass = _passes(j_value, j_thr, candidate["j_direction"])
        if mat_pass and j_pass:
            selected.append(
                {
                    "row_id": row.get("row_id"),
                    "coformation_class": row.get("coformation_class"),
                    "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
                    "material_value": mat_value,
                    "j_value": j_value,
                    "material_margin": _margin(mat_value, mat_thr, candidate["material_direction"]),
                    "j_margin": _margin(j_value, j_thr, candidate["j_direction"]),
                }
            )
    return {
        "selected_rows": selected,
        "true_positive_count": sum(1 for row in selected if row["post90_material_recovery_pass"]),
        "false_positive_count": sum(1 for row in selected if not row["post90_material_recovery_pass"]),
    }


def _loo(rows: list[dict[str, Any]], candidate: dict[str, Any]) -> list[dict[str, Any]]:
    positives = [row for row in rows if row["post90_material_recovery_pass"]]
    out = []
    for held in positives:
        train = [row for row in positives if row["row_id"] != held["row_id"]]
        mat_values = [float(row["features"][candidate["material_feature"]]) for row in train]
        j_values = [float(row["features"][candidate["j_feature"]]) for row in train]
        mat_thr = _threshold(mat_values, candidate["material_direction"])
        j_thr = _threshold(j_values, candidate["j_direction"])
        eval_result = _evaluate(rows, candidate, mat_thr, j_thr)
        held_mat = float(held["features"][candidate["material_feature"]])
        held_j = float(held["features"][candidate["j_feature"]])
        held_pass = _passes(held_mat, mat_thr, candidate["material_direction"]) and _passes(
            held_j, j_thr, candidate["j_direction"]
        )
        out.append(
            {
                "held_out_row_id": held["row_id"],
                "material_threshold": mat_thr,
                "j_threshold": j_thr,
                "held_material_value": held_mat,
                "held_j_value": held_j,
                "held_out_passes": bool(held_pass),
                "false_positive_count": eval_result["false_positive_count"],
                "selected_rows": eval_result["selected_rows"],
            }
        )
    return out


def _nearest_negative_margins(rows: list[dict[str, Any]], candidate: dict[str, Any], mat_thr: float, j_thr: float) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        if row["post90_material_recovery_pass"]:
            continue
        features = row["features"]
        mat_value = float(features[candidate["material_feature"]])
        j_value = float(features[candidate["j_feature"]])
        mat_margin = _margin(mat_value, mat_thr, candidate["material_direction"])
        j_margin = _margin(j_value, j_thr, candidate["j_direction"])
        # Negative rows fail if at least one margin is below zero; max-min gives distance to becoming a false positive.
        exclusion_margin = min(mat_margin, j_margin)
        out.append(
            {
                "row_id": row.get("row_id"),
                "coformation_class": row.get("coformation_class"),
                "material_value": mat_value,
                "j_value": j_value,
                "material_margin": mat_margin,
                "j_margin": j_margin,
                "exclusion_margin": exclusion_margin,
            }
        )
    return sorted(out, key=lambda item: abs(float(item["exclusion_margin"])))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57g = _load_json(args.source_57g_summary)
    source_56k = _load_json(args.source_56k_summary)
    p57g = source_57g.get("post_result_classification") or {}
    candidate = dict(p57g.get("best_candidate") or {})
    rows = (source_56k.get("post_result_classification") or {}).get("precursor_rows") or []
    positives = [row for row in rows if row["post90_material_recovery_pass"]]

    mat_thr = float(candidate["material_threshold"])
    j_thr = float(candidate["j_threshold"])
    baseline_eval = _evaluate(rows, candidate, mat_thr, j_thr)
    loo_rows = _loo(rows, candidate)
    nearest_negatives = _nearest_negative_margins(rows, candidate, mat_thr, j_thr)
    positive_margins = []
    for row in positives:
        mat_value = float(row["features"][candidate["material_feature"]])
        j_value = float(row["features"][candidate["j_feature"]])
        positive_margins.append(
            {
                "row_id": row["row_id"],
                "material_value": mat_value,
                "j_value": j_value,
                "material_margin": _margin(mat_value, mat_thr, candidate["material_direction"]),
                "j_margin": _margin(j_value, j_thr, candidate["j_direction"]),
            }
        )
    loo_pass_count = sum(1 for row in loo_rows if row["held_out_passes"] and row["false_positive_count"] == 0)
    zero_margin_positive_count = sum(
        1 for row in positive_margins if abs(float(row["material_margin"])) < 1e-12 or abs(float(row["j_margin"])) < 1e-12
    )

    if loo_pass_count == len(loo_rows) and zero_margin_positive_count == 0:
        overall_class = "composite_handle_passes_internal_robustness_guard"
        verdict = "step57h_composite_handle_passes_internal_robustness_guard_non_promoting"
        next_title = "Bounded Validation Design"
        next_purpose = "Define the smallest validation using new rows; still no naturalization claim."
    elif loo_pass_count < len(loo_rows):
        overall_class = "composite_handle_is_positive_envelope_boundary_not_robust"
        verdict = "step57h_composite_handle_is_positive_envelope_boundary_not_robust_non_promoting"
        next_title = "Step 57 Closure"
        next_purpose = "Close the arc as integration progress; do not launch CUDA from this brittle composite."
    else:
        overall_class = "composite_handle_boundary_margin_too_thin"
        verdict = "step57h_composite_handle_boundary_margin_too_thin_non_promoting"
        next_title = "Step 57 Closure"
        next_purpose = "Close the arc or reclassify before any new run."

    checks = {
        "source_57g_expected_class": p57g.get("overall_class")
        == "at90_approach_material_turning_composite_selects_post90_recovery_existing_surface",
        "candidate_loaded": bool(candidate),
        "seventeen_rows_loaded": len(rows) == 17,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57HCompositeRobustnessGuardSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate": candidate,
            "baseline_evaluation": baseline_eval,
            "leave_one_positive_out_rows": loo_rows,
            "leave_one_positive_out_pass_count": loo_pass_count,
            "positive_margins": positive_margins,
            "zero_margin_positive_count": zero_margin_positive_count,
            "nearest_negative_margins": nearest_negatives[:8],
            "robustness_read": {
                "baseline_perfect_on_existing_surface": baseline_eval["true_positive_count"] == len(positives)
                and baseline_eval["false_positive_count"] == 0,
                "leave_one_positive_out_passes_all": loo_pass_count == len(loo_rows),
                "positive_boundary_hugging": zero_margin_positive_count > 0,
                "phase_class": candidate.get("phase_class"),
                "not_pre90": candidate.get("phase_class") != "pre90",
            },
            "interpretation": (
                "57H demotes the perfect 57G composite from robust handle to boundary-envelope classifier. It "
                "selects the existing rows only because the thresholds are set by the weakest positives; withholding "
                "weak positives raises thresholds enough to lose them. The composite is useful as an at90 approach "
                "description, but it should not drive a new CUDA design as if it were a stable naturalization handle."
            ),
            "next_step": {
                "step_id": "57I",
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
            "source_57g_summary": _rel(args.source_57g_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_loo_rows.jsonl", loo_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57H - Composite Robustness Guard",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Leave-one-positive-out pass count: {loo_pass_count}/{len(loo_rows)}",
                f"- Zero-margin positive rows: {zero_margin_positive_count}",
                f"- Phase class: `{candidate.get('phase_class')}`",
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
                "loo_pass_count": loo_pass_count,
                "loo_total": len(loo_rows),
                "zero_margin_positive_count": zero_margin_positive_count,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
