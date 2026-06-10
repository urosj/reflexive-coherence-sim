#!/usr/bin/env python3
"""P30 Step 55Q: classify the minimal synchrony probe evidence."""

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


SOURCE_55O_SUMMARY = (
    ROOT
    / "outputs/p30/step55o-coformation-temporal-order-contrast-audit-v1"
    / "p30_step55o_coformation_temporal_order_contrast_audit_summary.json"
)
SOURCE_55P_SUMMARY = (
    ROOT
    / "outputs/p30/step55p-minimal-synchrony-conversion-probe-v1"
    / "p30_step55p_minimal_synchrony_conversion_probe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55q-synchrony-probe-evidence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55q_synchrony_probe_evidence_classifier_summary_v1.json"


INTRO = """\
Step 55Q classifies the 55P one-row synchrony probe.

55P did not try to optimize a parameter surface. It asked whether the known
lip condition could convert a material-only control into turn/material
coformation. The answer was no: the lip lifted the relative outward-J turn,
but the material floor collapsed below the TM4 range and the N ladder dropped.

55Q records the methodological consequence. The missing object is not a
stronger lip or a higher orientation score. It is material-retaining turn
formation: a regime function that forms the late relative turn without
spending the local material reservoir needed for capture.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55P synchrony probe evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55o-summary", type=Path, default=SOURCE_55O_SUMMARY)
    parser.add_argument("--source-55p-summary", type=Path, default=SOURCE_55P_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55q_synchrony_probe_evidence_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _first_design_row(source_55p: dict[str, Any]) -> dict[str, Any]:
    rows = (source_55p.get("post_result_classification") or {}).get("design_rows") or []
    return rows[0] if rows else {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55o = _load_json(args.source_55o_summary)
    source_55p = _load_json(args.source_55p_summary)
    post_55p = source_55p.get("post_result_classification") or {}
    baseline = post_55p.get("baseline_material_only_control") or {}
    design = _first_design_row(source_55p)
    comparison = {
        "baseline_class": baseline.get("coformation_class"),
        "design_class": design.get("coformation_class"),
        "baseline_ladder_rung": baseline.get("ladder_rung"),
        "design_ladder_rung": design.get("ladder_rung"),
        "orientation_gain": float(design.get("orientation_value") or 0.0)
        - float(baseline.get("orientation_value") or 0.0),
        "step90_material_change": float(design.get("step90_inner_high_mass") or 0.0)
        - float(baseline.get("step90_inner_high_mass") or 0.0),
        "coupling_change": float(design.get("orientation_material_coupling_step90") or 0.0)
        - float(baseline.get("orientation_material_coupling_step90") or 0.0),
        "baseline_orientation_value": baseline.get("orientation_value"),
        "design_orientation_value": design.get("orientation_value"),
        "baseline_step90_inner_high_mass": baseline.get("step90_inner_high_mass"),
        "design_step90_inner_high_mass": design.get("step90_inner_high_mass"),
        "baseline_coupling": baseline.get("orientation_material_coupling_step90"),
        "design_coupling": design.get("orientation_material_coupling_step90"),
    }
    if comparison["baseline_class"] == "TM1_material_without_turn" and comparison["design_class"] == "TM2_turn_without_material":
        overall_class = "lip_induces_turn_by_depleting_material_floor"
        verdict = "step55q_lip_induces_turn_by_depleting_material_floor_non_promoting"
    elif comparison["design_class"] == "TM4_turn_material_coformed_capture":
        overall_class = "lip_converts_material_control_to_coformation"
        verdict = "step55q_lip_converts_material_control_to_coformation_non_promoting"
    else:
        overall_class = "synchrony_probe_evidence_unresolved"
        verdict = "step55q_synchrony_probe_evidence_unresolved_non_promoting"

    checks = {
        "source_55o_expected_class": (source_55o.get("post_result_classification") or {}).get("overall_class")
        == "late_window_material_turn_synchrony_required",
        "source_55p_expected_class": post_55p.get("overall_class")
        == "lip_converts_material_control_into_turn_only_not_synchrony",
        "baseline_and_design_loaded": bool(baseline and design),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55QSynchronyProbeEvidenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "baseline_vs_design_comparison": comparison,
            "interpretation": (
                "55Q demotes the lip condition as a synchrony generator. It increases the late relative outward-J "
                "turn but spends the material floor, so the system moves from material-only to turn-only rather "
                "than into coformation. The retained generator target is material-retaining turn formation."
            ),
            "next_step": {
                "step_id": "55R",
                "title": "Material-Retaining Turn Formation Constraints",
                "mode": "analysis_only",
                "purpose": (
                    "Define non-negotiable constraints for any next design: preserve the material floor while "
                    "raising late relative outward turn, and reject orientation gains that lower the N rung."
                ),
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
            "source_55o_summary": _rel(args.source_55o_summary),
            "source_55p_summary": _rel(args.source_55p_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55Q - Synchrony Probe Evidence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Orientation gain: {comparison['orientation_gain']:.6f}",
                f"- Step90 material change: {comparison['step90_material_change']:.6f}",
                f"- Coupling change: {comparison['coupling_change']:.6f}",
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
                "comparison": comparison,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55R",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
