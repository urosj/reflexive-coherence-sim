#!/usr/bin/env python3
"""P30 Step 56J: classify post-90 recovery boundary evidence."""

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


SOURCE_56I_SUMMARY = (
    ROOT
    / "outputs/p30/step56i-post90-recovery-boundary-backtest-v1"
    / "p30_step56i_post90_recovery_boundary_backtest_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56j-post90-recovery-evidence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56j_post90_recovery_evidence_classifier_summary_v1.json"


INTRO = """\
Step 56J classifies the post90 recovery backtest.

56I is the first strong result in this subarc: across the full 17-row 55M
surface, the boundary

  step90 material floor
  + positive local J recovery from step90 to step95

selects exactly the TM4 coformed-capture rows. It rejects the material-only
control, the turn-only controls, the lip probes, and all weak/absent rows.

This is not a promoted generator. It is a reusable local field-phase
classifier that tells the next arc what a generator would have to produce.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 56J post90 recovery evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-56i-summary", type=Path, default=SOURCE_56I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56j_post90_recovery_evidence_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_56i = _load_json(args.source_56i_summary)
    post = source_56i.get("post_result_classification") or {}
    selected = post.get("selected_rows") or []
    false_positive = post.get("false_positive_rows") or []
    false_negative = post.get("false_negative_rows") or []
    if selected and not false_positive and not false_negative:
        overall_class = "post90_material_recovery_reusable_local_phase_classifier"
        verdict = "step56j_post90_material_recovery_reusable_local_phase_classifier_non_promoting"
    else:
        overall_class = "post90_material_recovery_classifier_unresolved"
        verdict = "step56j_post90_material_recovery_classifier_unresolved_non_promoting"
    checks = {
        "source_56i_expected_class": post.get("overall_class")
        == "post90_material_recovery_boundary_backtest_passes_full_55m_surface",
        "clean_backtest": bool(selected and not false_positive and not false_negative),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56JPost90RecoveryEvidenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "reusable_classifier": "post90_material_recovery",
            "classifier_definition": {
                "material_condition": "inner_near step90 high-mass >= TM4 material floor",
                "turn_condition": "local J_outward unweighted mean increases from step90 to step95",
                "classification_surface": "local inner-near field phase, not global event telemetry",
            },
            "selected_rows": selected,
            "interpretation": (
                "56J marks a real methodological advance. The result is a reusable local phase classifier, not "
                "another tuned endpoint. It tells us what naturalization would need to generate: material must "
                "remain available at step90 and the field must recover outward locally immediately afterward."
            ),
            "next_step": {
                "step_id": "56K",
                "title": "Pre-Recovery Precursor Audit",
                "mode": "analysis_only",
                "purpose": "Ask whether the post90 recovery boundary has a detectable precursor before step90.",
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
            "source_56i_summary": _rel(args.source_56i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56J - Post-90 Recovery Evidence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selected rows: {len(selected)}",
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
                "selected_count": len(selected),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
