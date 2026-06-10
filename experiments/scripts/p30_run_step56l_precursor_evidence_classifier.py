#!/usr/bin/env python3
"""P30 Step 56L: classify precursor evidence for post-90 recovery."""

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


SOURCE_56J_SUMMARY = (
    ROOT
    / "outputs/p30/step56j-post90-recovery-evidence-classifier-v1"
    / "p30_step56j_post90_recovery_evidence_classifier_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56l-precursor-evidence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56l_precursor_evidence_classifier_summary_v1.json"


INTRO = """\
Step 56L classifies the precursor audit.

56J found a reusable local field-phase classifier:

  material floor at step90
  + positive local J recovery from step90 to step95.

56K then asked whether this classifier has a clean pre90 or at90 precursor
across the full 17-row surface. It does not. That is an important boundary:
we can classify the local recovery after it begins, but we do not yet know how
the baseline regime generates it before the recovery interval.

The next move should therefore be interrogation at the step90 release point,
not another source-geometry optimization.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 56L precursor evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-56j-summary", type=Path, default=SOURCE_56J_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56l_precursor_evidence_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_56j = _load_json(args.source_56j_summary)
    source_56k = _load_json(args.source_56k_summary)
    post_56k = source_56k.get("post_result_classification") or {}
    pre90_count = len(post_56k.get("pre90_perfect_features") or [])
    at90_count = len(post_56k.get("at90_perfect_features") or [])
    if pre90_count == 0 and at90_count == 0:
        overall_class = "post90_recovery_reusable_classifier_without_pre90_generator_handle"
        verdict = "step56l_post90_recovery_reusable_classifier_without_pre90_generator_handle_non_promoting"
    else:
        overall_class = "post90_recovery_precursor_candidate_present"
        verdict = "step56l_post90_recovery_precursor_candidate_present_non_promoting"
    checks = {
        "source_56j_expected_class": (source_56j.get("post_result_classification") or {}).get("overall_class")
        == "post90_material_recovery_reusable_local_phase_classifier",
        "source_56k_expected_class": post_56k.get("overall_class") == "post90_recovery_precursor_unresolved",
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56LPrecursorEvidenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "retained_classifier": "post90_material_recovery",
            "blocked_generator_handle": "pre90_or_at90_local_scalar_precursor",
            "interpretation": (
                "56L separates classification from generation. We can now classify the coformation boundary cleanly, "
                "but the available pre90/at90 local scalar features do not explain how to generate it. The next "
                "object should be a bounded step90 interrogation: ask what has to change at the release point for "
                "a material-only state to recover outward rather than decay."
            ),
            "next_step": {
                "step_id": "57A",
                "title": "Step90 Boundary Interrogation Design",
                "mode": "analysis_first",
                "purpose": (
                    "Define a bounded C-initialized step90 interrogation from the TM1 material-only row, with "
                    "clear probe markings and no proof claims."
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
            "source_56j_summary": _rel(args.source_56j_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56L - Precursor Evidence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Pre90 perfect features: {pre90_count}",
                f"- At90 perfect features: {at90_count}",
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
                "next_step": "57A",
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
