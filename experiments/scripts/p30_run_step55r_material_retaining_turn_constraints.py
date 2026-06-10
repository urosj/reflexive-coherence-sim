#!/usr/bin/env python3
"""P30 Step 55R: define constraints for material-retaining turn formation."""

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


SOURCE_55M_SUMMARY = (
    ROOT
    / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
    / "p30_step55m_outward_j_turn_formation_driver_audit_summary.json"
)
SOURCE_55Q_SUMMARY = (
    ROOT
    / "outputs/p30/step55q-synchrony-probe-evidence-classifier-v1"
    / "p30_step55q_synchrony_probe_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55r-material-retaining-turn-constraints-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55r_material_retaining_turn_constraints_summary_v1.json"


INTRO = """\
Step 55R turns the failed lip conversion into a reusable design contract.

55Q showed why the lip is not a synchrony generator: it increases the late
relative outward-J turn while depleting the step90 material floor and dropping
the N ladder. That kind of "improvement" is exactly the proxy-localization
trap Step 50 exposed.

55R therefore defines the next acceptance surface in functional terms. A
future design must not merely raise orientation or coupling. It must retain
the material floor while forming the turn, and it must not lower the observed
capture ladder relative to the matched control.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 55 material-retaining turn constraints.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--source-55q-summary", type=Path, default=SOURCE_55Q_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55r_material_retaining_turn_constraints")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55m = _load_json(args.source_55m_summary)
    source_55q = _load_json(args.source_55q_summary)
    thresholds = (
        (source_55m.get("post_result_classification") or {})
        .get("coformation_boundary", {})
        .get("thresholds", {})
    )
    comparison = (source_55q.get("post_result_classification") or {}).get("baseline_vs_design_comparison") or {}
    constraints = {
        "reject_proxy_orientation_gain_with_material_loss": {
            "rule": "Do not count orientation gain as progress if step90 material falls below the TM4 material floor.",
            "evidence": {
                "55p_orientation_gain": comparison.get("orientation_gain"),
                "55p_step90_material_change": comparison.get("step90_material_change"),
                "55p_design_class": comparison.get("design_class"),
            },
        },
        "material_floor_retention": {
            "rule": "A candidate must keep step90 inner-near high mass at or above the TM4 positive floor.",
            "threshold": thresholds.get("material_positive_floor"),
        },
        "late_relative_turn_formation": {
            "rule": "A candidate must reach the observed TM4 floor for delta_80_100__j_outward_unweighted_mean.",
            "threshold": thresholds.get("orientation_positive_floor"),
        },
        "coupled_window_floor": {
            "rule": "A candidate must reach the observed TM4 floor for step90 material multiplied by late relative turn.",
            "threshold": thresholds.get("coupling_positive_floor"),
        },
        "ladder_non_regression": {
            "rule": "A designed row must not drop below the matched control's N rung while claiming functional progress.",
            "baseline_ladder_rung": comparison.get("baseline_ladder_rung"),
            "55p_design_ladder_rung": comparison.get("design_ladder_rung"),
        },
    }
    overall_class = "material_retaining_turn_formation_constraints_defined"
    verdict = "step55r_material_retaining_turn_formation_constraints_defined_non_promoting"
    checks = {
        "source_55q_expected_class": (source_55q.get("post_result_classification") or {}).get("overall_class")
        == "lip_induces_turn_by_depleting_material_floor",
        "thresholds_loaded": bool(thresholds),
        "constraint_contract_defined": len(constraints) == 5,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55RMaterialRetainingTurnConstraintsSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "retained_function": "material_retaining_late_relative_outward_j_turn_formation",
            "constraints": constraints,
            "demoted_objects": [
                "orientation_gain_alone",
                "lip_mass_transfer_alone",
                "midpoint_coupling_pass_without_material_floor",
                "N_ladder_regression_with_vector_improvement",
            ],
            "interpretation": (
                "55R closes the current lip branch. The next useful object is not a stronger lip, but a mechanism "
                "that lets the field turn while retaining material. This preserves the observation-first method: "
                "the acceptance rule follows what the TM1/TM2/TM4 controls showed, not a predicted parameter target."
            ),
            "next_step": {
                "step_id": "56A",
                "title": "Material-Retaining Turn Generator Design",
                "mode": "analysis_first",
                "purpose": (
                    "Start a new bounded design arc from the retained function, selecting one candidate mechanism "
                    "that can form turn without spending the material reservoir."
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
            "source_55m_summary": _rel(args.source_55m_summary),
            "source_55q_summary": _rel(args.source_55q_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55R - Material-Retaining Turn Constraints",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Retained function: `{result['post_result_classification']['retained_function']}`",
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
                "retained_function": result["post_result_classification"]["retained_function"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56A",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
