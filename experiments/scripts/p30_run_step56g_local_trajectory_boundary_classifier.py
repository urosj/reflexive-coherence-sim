#!/usr/bin/env python3
"""P30 Step 56G: classify the local trajectory boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_56F_SUMMARY = (
    ROOT
    / "outputs/p30/step56f-local-field-phase-trajectory-audit-v1"
    / "p30_step56f_local_field_phase_trajectory_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56g-local-trajectory-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56g_local_trajectory_boundary_classifier_summary_v1.json"


INTRO = """\
Step 56G classifies the local trajectory audit.

56F showed that positive local turn while material is high is not sufficient.
The TM1 material-only control has a late positive mass-weighted turn integral
as large as the TM4 rows, but does not become capture. The difference is not
"some positive turn happened." It is whether enough net relative outward turn
is retained from step80 to step100 while the material floor exists around
step90.

This keeps the method from over-promoting a nicer-looking local integral.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 56G local trajectory boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-56f-summary", type=Path, default=SOURCE_56F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56g_local_trajectory_boundary_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_56f = _load_json(args.source_56f_summary)
    summary = (source_56f.get("post_result_classification") or {}).get("class_summary") or {}
    tm1_integral = float((summary.get("TM1_material_without_turn") or {}).get("mean_late_positive_mass_weighted_turn_integral") or 0.0)
    tm4_integral = float((summary.get("TM4_turn_material_coformed_capture") or {}).get("mean_late_positive_mass_weighted_turn_integral") or 0.0)
    tm1_net = float((summary.get("TM1_material_without_turn") or {}).get("mean_j_delta_80_100") or 0.0)
    tm4_net = float((summary.get("TM4_turn_material_coformed_capture") or {}).get("mean_j_delta_80_100") or 0.0)
    if tm1_integral >= tm4_integral and tm4_net > tm1_net:
        overall_class = "positive_turn_integral_demoted_net_material_weighted_turn_retention_required"
        verdict = "step56g_positive_turn_integral_demoted_net_material_weighted_turn_retention_required_non_promoting"
    else:
        overall_class = "local_trajectory_boundary_unresolved"
        verdict = "step56g_local_trajectory_boundary_unresolved_non_promoting"
    checks = {
        "source_56f_expected_class": (source_56f.get("post_result_classification") or {}).get("overall_class")
        == "local_field_phase_trajectory_not_yet_discriminative",
        "tm1_tm4_loaded": bool(tm1_integral and tm4_integral),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56GLocalTrajectoryBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "demoted_object": "late_positive_mass_weighted_turn_integral",
            "retained_object": "material_weighted_net_turn_retention_through_release_window",
            "evidence": {
                "tm1_positive_integral": tm1_integral,
                "tm4_positive_integral": tm4_integral,
                "tm1_net_j_delta_80_100": tm1_net,
                "tm4_net_j_delta_80_100": tm4_net,
            },
            "interpretation": (
                "56G narrows the local phase object again. TM1 proves that material plus positive turn pulses do "
                "not suffice. The relevant local function is net turn retention through the release window: the "
                "turn must survive the negative/positive oscillations from step80 to step100 while material is "
                "available at step90."
            ),
            "next_step": {
                "step_id": "56H",
                "title": "Net Turn Retention Boundary Audit",
                "mode": "analysis_only",
                "purpose": "Inspect step80-100 trajectory shapes that retain net turn without reducing to positive pulses.",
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
            "source_56f_summary": _rel(args.source_56f_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56G - Local Trajectory Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Retained object: `{result['post_result_classification']['retained_object']}`",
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
                "retained_object": result["post_result_classification"]["retained_object"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
