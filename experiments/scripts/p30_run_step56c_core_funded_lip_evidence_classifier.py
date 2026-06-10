#!/usr/bin/env python3
"""P30 Step 56C: classify the core-funded lip donor-surface contrast."""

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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_55P_SUMMARY = (
    ROOT
    / "outputs/p30/step55p-minimal-synchrony-conversion-probe-v1"
    / "p30_step55p_minimal_synchrony_conversion_probe_summary.json"
)
SOURCE_56B_SUMMARY = (
    ROOT
    / "outputs/p30/step56b-core-funded-lip-synchrony-conversion-probe-v1"
    / "p30_step56b_core_funded_lip_synchrony_conversion_probe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56c-core-funded-lip-evidence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56c_core_funded_lip_evidence_classifier_summary_v1.json"


INTRO = """\
Step 56C classifies the donor-surface contrast.

The shoulder-funded lip from 55P produced turn while spending material. The
core-funded lip from 56B preserved the shoulder but lost both the turn and the
material/capture route. Therefore the lip is not an independent static
generator of material-retaining turn formation.

This closes a possible local-minimum path: do not tune lip dose or donor
placement next. The observed TM4 rows were produced by live phase/event
dynamics in the baseline regime, so the next useful object is event-phase
coupling around the late material/turn window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 56C core-funded lip evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55p-summary", type=Path, default=SOURCE_55P_SUMMARY)
    parser.add_argument("--source-56b-summary", type=Path, default=SOURCE_56B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56c_core_funded_lip_evidence_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _row(source: dict[str, Any]) -> dict[str, Any]:
    rows = (source.get("post_result_classification") or {}).get("design_rows") or []
    return rows[0] if rows else {}


def _compact(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "row_id": row.get("row_id"),
        "coformation_class": row.get("coformation_class"),
        "ladder_rung": row.get("ladder_rung"),
        "om_class": row.get("om_class"),
        "orientation_value": row.get("orientation_value"),
        "step90_inner_high_mass": row.get("step90_inner_high_mass"),
        "orientation_material_coupling_step90": row.get("orientation_material_coupling_step90"),
        "inner_near_delta_70_100": row.get("inner_near_delta_70_100"),
        "support_delta_70_100": row.get("support_delta_70_100"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55p = _load_json(args.source_55p_summary)
    source_56b = _load_json(args.source_56b_summary)
    shoulder_funded = _compact(_row(source_55p))
    core_funded = _compact(_row(source_56b))
    comparison = {
        "shoulder_funded_lip": shoulder_funded,
        "core_funded_lip": core_funded,
        "orientation_change_core_minus_shoulder": float(core_funded.get("orientation_value") or 0.0)
        - float(shoulder_funded.get("orientation_value") or 0.0),
        "material_change_core_minus_shoulder": float(core_funded.get("step90_inner_high_mass") or 0.0)
        - float(shoulder_funded.get("step90_inner_high_mass") or 0.0),
        "support_delta_change_core_minus_shoulder": float(core_funded.get("support_delta_70_100") or 0.0)
        - float(shoulder_funded.get("support_delta_70_100") or 0.0),
    }
    if shoulder_funded.get("coformation_class") == "TM2_turn_without_material" and core_funded.get("coformation_class") == "TM0_no_turn_material_coformation":
        overall_class = "lip_family_demoted_static_geometry_not_material_retaining_turn_generator"
        verdict = "step56c_lip_family_demoted_static_geometry_not_material_retaining_turn_generator_non_promoting"
    else:
        overall_class = "lip_family_evidence_unresolved"
        verdict = "step56c_lip_family_evidence_unresolved_non_promoting"
    checks = {
        "source_55p_expected_class": (source_55p.get("post_result_classification") or {}).get("overall_class")
        == "lip_converts_material_control_into_turn_only_not_synchrony",
        "source_56b_expected_class": (source_56b.get("post_result_classification") or {}).get("overall_class")
        == "core_funded_lip_does_not_form_material_retaining_turn",
        "rows_loaded": bool(shoulder_funded and core_funded),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56CCoreFundedLipEvidenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "comparison": comparison,
            "demoted_design_family": "static_inner_lip_rebalance",
            "retained_missing_object": "live_event_phase_material_retaining_turn_coupling",
            "interpretation": (
                "56C demotes lip tuning as the next path. The two lip probes show a tradeoff surface, not a "
                "generator: shoulder funding makes turn by spending material, while core funding loses the route. "
                "The natural TM4 rows must therefore be inspected as live phase/event outcomes rather than static "
                "source-shape products."
            ),
            "next_step": {
                "step_id": "56D",
                "title": "Event-Phase Coupling Audit",
                "mode": "analysis_only",
                "purpose": "Compare hook/event timing in TM1/TM2/TM4 rows around the late material/turn window.",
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
            "source_55p_summary": _rel(args.source_55p_summary),
            "source_56b_summary": _rel(args.source_56b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56C - Core-Funded Lip Evidence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Retained missing object: `{result['post_result_classification']['retained_missing_object']}`",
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
                "retained_missing_object": result["post_result_classification"]["retained_missing_object"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
