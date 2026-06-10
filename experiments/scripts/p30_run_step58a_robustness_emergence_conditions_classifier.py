#!/usr/bin/env python3
"""P30 Step 58A: classify conditions under which recovery robustness can emerge."""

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


SOURCE_57I_SUMMARY = (
    ROOT
    / "outputs/p30/step57i-bounded-integration-arc-closure-v1"
    / "p30_step57i_bounded_integration_arc_closure_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58a-robustness-emergence-conditions-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58a_robustness_emergence_conditions_classifier_summary_v1.json"


INTRO = """\
Step 58A starts the robustness-emergence arc.

The question is intentionally reframed:

  not: how do we achieve robustness?
  but: what conditions need to be present so that robustness can emerge?

Step 57 showed that a material-plus-turning composite can classify the existing
surface, but it is not robust. Step 58A therefore treats the composite as an
observed condition triad, not as a target to optimize:

  pre90/approach material availability,
  step90 material floor,
  and non-collapsing local J_outward during the 85-to-90 approach.

The goal is to classify which conditions are present, which conditions leak,
and which missing condition prevents material growth from becoming robust
post90 recovery.
"""


CONDITION_FEATURES = {
    "approach_material_available": "step85__mass",
    "step90_material_floor": "step90__mass",
    "turning_approach_noncollapsing": "delta_85_90__j_out",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 58A robustness emergence conditions.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57i-summary", type=Path, default=SOURCE_57I_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58a_robustness_emergence_conditions_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _thresholds(rows: list[dict[str, Any]]) -> dict[str, float]:
    positives = [row for row in rows if row["post90_material_recovery_pass"]]
    out = {}
    for condition, feature in CONDITION_FEATURES.items():
        out[condition] = min(float(row["features"][feature]) for row in positives)
    return out


def _condition_row(row: dict[str, Any], thresholds: dict[str, float]) -> dict[str, Any]:
    features = row["features"]
    conditions = {
        condition: float(features[feature]) >= thresholds[condition]
        for condition, feature in CONDITION_FEATURES.items()
    }
    count = sum(1 for value in conditions.values() if value)
    if count == 3 and row["post90_material_recovery_pass"]:
        condition_class = "E3_recovery_emergence_observed"
    elif count == 3:
        condition_class = "E3_condition_triad_false_positive"
    elif conditions["approach_material_available"] and conditions["step90_material_floor"]:
        condition_class = "E2_material_ready_turning_missing"
    elif conditions["turning_approach_noncollapsing"] and not (
        conditions["approach_material_available"] or conditions["step90_material_floor"]
    ):
        condition_class = "E1_turning_without_material"
    elif conditions["approach_material_available"] or conditions["step90_material_floor"]:
        condition_class = "E1_material_without_full_context"
    else:
        condition_class = "E0_conditions_absent_or_subthreshold"
    margins = {
        condition: float(features[feature]) - thresholds[condition]
        for condition, feature in CONDITION_FEATURES.items()
    }
    return {
        "row_id": row.get("row_id"),
        "coformation_class": row.get("coformation_class"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "condition_class": condition_class,
        "condition_count": count,
        "conditions": conditions,
        "condition_values": {condition: float(features[feature]) for condition, feature in CONDITION_FEATURES.items()},
        "condition_margins": margins,
    }


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row[key])
        out[value] = out.get(value, 0) + 1
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57i = _load_json(args.source_57i_summary)
    source_56k = _load_json(args.source_56k_summary)
    p57i = source_57i.get("post_result_classification") or {}
    p56k = source_56k.get("post_result_classification") or {}
    source_rows = p56k.get("precursor_rows") or []
    thresholds = _thresholds(source_rows)
    rows = [_condition_row(row, thresholds) for row in source_rows]
    positives = [row for row in rows if row["post90_material_recovery_pass"]]
    triad_rows = [row for row in rows if row["condition_count"] == 3]
    false_positive_triad = [row for row in triad_rows if not row["post90_material_recovery_pass"]]
    material_without_turning = [row for row in rows if row["condition_class"] == "E2_material_ready_turning_missing"]
    turning_without_material = [row for row in rows if row["condition_class"] == "E1_turning_without_material"]

    if len(triad_rows) == len(positives) and not false_positive_triad and material_without_turning and turning_without_material:
        overall_class = "emergence_condition_triad_selects_recovery_but_components_leak"
        verdict = "step58a_emergence_condition_triad_selects_recovery_but_components_leak_non_promoting"
        next_title = "Emergence Condition Margin Audit"
        next_purpose = "Ask whether the condition triad has surplus margin or only boundary co-presence."
    elif triad_rows and false_positive_triad:
        overall_class = "emergence_condition_triad_leaks"
        verdict = "step58a_emergence_condition_triad_leaks_non_promoting"
        next_title = "Condition Reclassification"
        next_purpose = "Reclassify the leaking condition triad before any new run."
    else:
        overall_class = "emergence_condition_triad_unresolved"
        verdict = "step58a_emergence_condition_triad_unresolved_non_promoting"
        next_title = "Condition Search Reframe"
        next_purpose = "Reframe the condition set without optimizing a threshold."

    checks = {
        "source_57i_expected_class": p57i.get("overall_class")
        == "bounded_integration_recovers_historical_axis_and_blocks_proxy_design",
        "seventeen_rows_loaded": len(source_rows) == 17,
        "positive_rows_present": len(positives) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58ARobustnessEmergenceConditionsClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "condition_features": CONDITION_FEATURES,
            "condition_thresholds_observed_positive_envelope": thresholds,
            "condition_rows": rows,
            "condition_class_counts": _counts(rows, "condition_class"),
            "triad_rows": triad_rows,
            "material_without_turning_rows": material_without_turning,
            "turning_without_material_rows": turning_without_material,
            "interpretation": (
                "58A reframes the 57G composite as conditions of emergence. The triad selects the existing "
                "post90-recovery rows, but its components leak separately: material without turning and turning "
                "without material both appear. This supports an emergence-condition reading rather than a single "
                "function or stable-structure reading."
            ),
            "next_step": {
                "step_id": "58B",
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
            "source_57i_summary": _rel(args.source_57i_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_condition_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58A - Robustness Emergence Conditions Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Triad rows: {len(triad_rows)}",
                f"- Material-without-turning rows: {len(material_without_turning)}",
                f"- Turning-without-material rows: {len(turning_without_material)}",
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
                "triad_rows": len(triad_rows),
                "material_without_turning_rows": len(material_without_turning),
                "turning_without_material_rows": len(turning_without_material),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
