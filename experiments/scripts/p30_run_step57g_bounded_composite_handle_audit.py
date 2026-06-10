#!/usr/bin/env python3
"""P30 Step 57G: bounded composite handle audit over existing rows."""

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


SOURCE_57F_SUMMARY = (
    ROOT
    / "outputs/p30/step57f-local-handle-general-precursor-reconciliation-v1"
    / "p30_step57f_local_handle_general_precursor_reconciliation_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57g-bounded-composite-handle-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57g_bounded_composite_handle_audit_summary_v1.json"


INTRO = """\
Step 57G tests one bounded composite class over existing rows.

57F showed that pre90 material growth is a real local handle but leaks on the
broader 55M surface. It also identified the missing object as turning-readiness
or context coupling beyond material growth.

57G therefore does not run a new CUDA panel and does not search arbitrary
features. It tests only conjunctive rules of the form:

  material-readiness feature
  AND
  J_outward / J_turning-readiness feature

The thresholds are positive-envelope thresholds over the existing 56K labels.
That makes the result a classifier candidate only. If a composite separates
the existing surface, the next step must audit robustness and overfit before
any naturalization claim or new design run.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 57G bounded material-plus-turning composite handles.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57f-summary", type=Path, default=SOURCE_57F_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57g_bounded_composite_handle_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _direction(pos: list[float], neg: list[float]) -> str:
    return "gt" if mean(pos) > mean(neg) else "lt"


def _threshold(pos: list[float], direction: str) -> float:
    return min(pos) if direction == "gt" else max(pos)


def _passes(value: float, threshold: float, direction: str) -> bool:
    return value >= threshold if direction == "gt" else value <= threshold


def _phase(feature: str) -> str:
    if "step90" in feature or "_85_90" in feature or "_70_90" in feature or "_80_90" in feature:
        return "at90_approach"
    return "pre90"


def _candidate_rule(rows: list[dict[str, Any]], material_feature: str, j_feature: str) -> dict[str, Any]:
    pos_rows = [row for row in rows if row["post90_material_recovery_pass"]]
    neg_rows = [row for row in rows if not row["post90_material_recovery_pass"]]
    mat_pos = [float(row["features"][material_feature]) for row in pos_rows]
    mat_neg = [float(row["features"][material_feature]) for row in neg_rows]
    j_pos = [float(row["features"][j_feature]) for row in pos_rows]
    j_neg = [float(row["features"][j_feature]) for row in neg_rows]
    mat_dir = _direction(mat_pos, mat_neg)
    j_dir = _direction(j_pos, j_neg)
    mat_thr = _threshold(mat_pos, mat_dir)
    j_thr = _threshold(j_pos, j_dir)
    selected = []
    for row in rows:
        mat_pass = _passes(float(row["features"][material_feature]), mat_thr, mat_dir)
        j_pass = _passes(float(row["features"][j_feature]), j_thr, j_dir)
        if mat_pass and j_pass:
            selected.append(
                {
                    "row_id": row.get("row_id"),
                    "coformation_class": row.get("coformation_class"),
                    "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
                    "material_value": row["features"][material_feature],
                    "j_value": row["features"][j_feature],
                }
            )
    tp = sum(1 for row in selected if row["post90_material_recovery_pass"])
    fp = sum(1 for row in selected if not row["post90_material_recovery_pass"])
    fn = sum(1 for row in pos_rows if row["row_id"] not in {item["row_id"] for item in selected})
    return {
        "material_feature": material_feature,
        "j_feature": j_feature,
        "material_direction": mat_dir,
        "j_direction": j_dir,
        "material_threshold": mat_thr,
        "j_threshold": j_thr,
        "phase_class": "at90_approach" if _phase(material_feature) == "at90_approach" or _phase(j_feature) == "at90_approach" else "pre90",
        "true_positive_count": tp,
        "false_positive_count": fp,
        "false_negative_count": fn,
        "selected_count": len(selected),
        "selected_rows": selected,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57f = _load_json(args.source_57f_summary)
    source_56k = _load_json(args.source_56k_summary)
    p57f = source_57f.get("post_result_classification") or {}
    p56k = source_56k.get("post_result_classification") or {}
    rows = p56k.get("precursor_rows") or []
    material_features = sorted({row["full_feature"] for row in p57f.get("material_feature_rows") or []})
    all_features = sorted(rows[0]["features"].keys()) if rows else []
    j_features = [feature for feature in all_features if "j_out" in feature]
    candidates = [_candidate_rule(rows, mat, j) for mat in material_features for j in j_features]
    candidates = sorted(
        candidates,
        key=lambda row: (
            int(row["false_positive_count"]),
            int(row["false_negative_count"]),
            0 if row["phase_class"] == "pre90" else 1,
            row["material_feature"],
            row["j_feature"],
        ),
    )
    perfect = [row for row in candidates if row["false_positive_count"] == 0 and row["false_negative_count"] == 0]
    pre90_perfect = [row for row in perfect if row["phase_class"] == "pre90"]
    at90_perfect = [row for row in perfect if row["phase_class"] == "at90_approach"]
    best = candidates[0] if candidates else None

    if pre90_perfect:
        overall_class = "pre90_material_turning_composite_selects_post90_recovery_existing_surface"
        verdict = "step57g_pre90_material_turning_composite_selects_post90_recovery_existing_surface_non_promoting"
        next_title = "Composite Robustness Guard"
        next_purpose = "Audit overfit and robustness of the pre90 composite before any new run."
    elif at90_perfect:
        overall_class = "at90_approach_material_turning_composite_selects_post90_recovery_existing_surface"
        verdict = "step57g_at90_approach_material_turning_composite_selects_post90_recovery_existing_surface_non_promoting"
        next_title = "Composite Robustness Guard"
        next_purpose = (
            "Audit whether the at90-approach composite is a stable classifier or only a label-envelope artifact."
        )
    elif best:
        overall_class = "bounded_composite_reduces_leakage_but_does_not_select_recovery"
        verdict = "step57g_bounded_composite_reduces_leakage_but_does_not_select_recovery_non_promoting"
        next_title = "Composite Reclassification"
        next_purpose = "Classify why the composite reduces leakage without becoming a selector."
    else:
        overall_class = "bounded_composite_handle_absent"
        verdict = "step57g_bounded_composite_handle_absent_non_promoting"
        next_title = "Post90 Coupling Boundary Design"
        next_purpose = "No existing composite handle; return to post90 coupling rather than material growth."

    checks = {
        "source_57f_expected_class": p57f.get("overall_class")
        == "pre90_material_growth_is_local_handle_but_general_non_specific",
        "seventeen_rows_loaded": len(rows) == 17,
        "bounded_feature_families": bool(material_features and j_features),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57GBoundedCompositeHandleAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "material_features": material_features,
            "j_features": j_features,
            "candidate_count": len(candidates),
            "top_composite_candidates": candidates[:16],
            "perfect_composite_candidates": perfect[:16],
            "pre90_perfect_composite_candidates": pre90_perfect[:16],
            "at90_perfect_composite_candidates": at90_perfect[:16],
            "best_candidate": best,
            "interpretation": (
                "57G finds whether a bounded material-plus-turning composite can select post90 recovery on the "
                "existing 55M surface. A perfect result is still a classifier candidate only because thresholds "
                "are label-envelope thresholds over existing rows; it must pass a robustness guard before guiding "
                "any new CUDA design."
            ),
            "next_step": {
                "step_id": "57H",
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
            "source_57f_summary": _rel(args.source_57f_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_composite_candidates.jsonl", candidates)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57G - Bounded Composite Handle Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Candidate rules: {len(candidates)}",
                f"- Perfect composites: {len(perfect)}",
                f"- Pre90 perfect composites: {len(pre90_perfect)}",
                f"- At90-approach perfect composites: {len(at90_perfect)}",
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
                "candidate_count": len(candidates),
                "perfect_count": len(perfect),
                "pre90_perfect_count": len(pre90_perfect),
                "at90_perfect_count": len(at90_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
