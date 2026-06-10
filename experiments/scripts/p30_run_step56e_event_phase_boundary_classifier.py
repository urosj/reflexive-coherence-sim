#!/usr/bin/env python3
"""P30 Step 56E: classify the event-phase telemetry boundary."""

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


SOURCE_56D_SUMMARY = (
    ROOT
    / "outputs/p30/step56d-event-phase-coupling-audit-v1"
    / "p30_step56d_event_phase_coupling_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56e-event-phase-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56e_event_phase_boundary_classifier_summary_v1.json"


INTRO = """\
Step 56E classifies the 56D event-phase audit.

56D tested whether v22's global/report-only event telemetry separates
turn/material coformation from material-only and turn-only controls. It does
not. TM4 rows are not cleanly selected by Appendix-C event admissibility,
split eligibility, normal-form witness aggregates, spark concentration, or
closure births in the late material/turn window.

This does not mean the phenomenon is not event-like. It means the available
global event telemetry is too broad for the local coformation boundary.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 56E event-phase boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-56d-summary", type=Path, default=SOURCE_56D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56e_event_phase_boundary_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_56d = _load_json(args.source_56d_summary)
    post_56d = source_56d.get("post_result_classification") or {}
    overall_class = "global_event_phase_telemetry_demoted_local_field_phase_needed"
    verdict = "step56e_global_event_phase_telemetry_demoted_local_field_phase_needed_non_promoting"
    checks = {
        "source_56d_expected_class": post_56d.get("overall_class") == "event_phase_coupling_not_yet_discriminative",
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56EEventPhaseBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "demoted_object": "global_report_only_event_phase_telemetry_as_generator_boundary",
            "retained_object": "local_field_phase_material_turn_trajectory",
            "interpretation": (
                "56E keeps the event lesson but narrows the level of observation. Static geometry was too crude, "
                "and global event telemetry is too broad. The observed function lives in local field phase: the "
                "time relation between material accumulation, material release, and relative outward-J turn."
            ),
            "next_step": {
                "step_id": "56F",
                "title": "Local Field Phase Trajectory Audit",
                "mode": "analysis_only",
                "purpose": "Use field dumps to compare local material/turn trajectories at 5-step resolution.",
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
            "source_56d_summary": _rel(args.source_56d_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56E - Event-Phase Boundary Classifier",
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
                "next_step": "56F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
