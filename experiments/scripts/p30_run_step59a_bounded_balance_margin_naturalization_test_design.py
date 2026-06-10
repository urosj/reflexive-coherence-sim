#!/usr/bin/env python3
"""P30 Step 59A: define the bounded balance-margin naturalization test."""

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


SOURCE_58K_SUMMARY = (
    ROOT
    / "outputs/p30/step58k-balance-margin-generator-question-v1"
    / "p30_step58k_balance_margin_generator_question_summary.json"
)
SOURCE_58J_SUMMARY = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59a-bounded-balance-margin-naturalization-test-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59a_bounded_balance_margin_naturalization_test_design_summary_v1.json"


INTRO = """\
Step 59A starts the balance-margin naturalization arc.

Step 58 changed the RC geometry object. The target is no longer a specific
region shape. The target is the balance relation a region can express:

  sparse material cells
  plus material/ambient vector-context balance
  above the collapse boundary.

59A therefore defines a bounded naturalization test. The goal is not to tune
the 58A thresholds, pick the best seed, or force one observed route. The goal
is to ask whether a declared condition-family can make balance-margin
co-emergence more common while preserving the distinction between:

  material without balance,
  balance without material,
  material-led balance,
  and ambient-led balance.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 59A bounded balance-margin naturalization test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58k-summary", type=Path, default=SOURCE_58K_SUMMARY)
    parser.add_argument("--source-58j-summary", type=Path, default=SOURCE_58J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59a_bounded_balance_margin_naturalization_test_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58k = _load_json(args.source_58k_summary)
    source_58j = _load_json(args.source_58j_summary)
    p58k = source_58k.get("post_result_classification") or {}
    p58j = source_58j.get("post_result_classification") or {}
    checks = {
        "source_58k_expected_class": p58k.get("overall_class") == "balance_margin_generator_question_defined",
        "source_58j_expected_class": p58j.get("overall_class")
        == "coarrival_is_subregion_balance_with_route_plurality",
        "route_plurality_present": set(p58j.get("positive_route_classes") or [])
        == {"ambient_led_against_material_drag", "material_led_against_ambient_drag"},
        "analysis_only": True,
    }
    overall_class = "bounded_balance_margin_naturalization_contract_defined"
    verdict = "step59a_bounded_balance_margin_naturalization_contract_defined_non_promoting"
    result = {
        "schema_name": "P30Step59ABoundedBalanceMarginNaturalizationTestDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "naturalization_question": (
                "Can the regime make sparse-material/subregion-balance co-emergence more common and "
                "higher-margin without forcing one observed route or tuning the scalar threshold envelope?"
            ),
            "test_contract": {
                "object": "sparse_material_subregion_balance",
                "must_preserve": [
                    "material_without_balance_control",
                    "balance_without_material_control",
                    "material_led_against_ambient_drag route",
                    "ambient_led_against_material_drag route",
                ],
                "must_not_optimize": [
                    "single region shape",
                    "single route",
                    "observed scalar threshold",
                    "seed identity",
                    "split telemetry",
                    "support mass alone",
                ],
                "minimum_evidence_for_cuda": [
                    "existing rows show whether route plurality is within one family or only cross-family",
                    "failure modes identify which component is missing",
                    "a declared condition-family can be named before launching",
                    "controls remain distinguishable before and after validation",
                ],
                "success_shape": [
                    "more than one row expresses material plus positive balance margin",
                    "route plurality survives or route collapse is explicitly classified",
                    "material-only and balance-only controls remain non-promoting",
                    "classification remains about condition emergence, not proof of identity or learning",
                ],
            },
            "next_step": {
                "step_id": "59B",
                "title": "Existing Balance-Route Family Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Ask whether existing rows already contain a route-plurality family or whether "
                    "positive balance routes are only cross-family singleton evidence."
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
            "source_58k_summary": _rel(args.source_58k_summary),
            "source_58j_summary": _rel(args.source_58j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59A - Bounded Balance-Margin Naturalization Test Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; analysis-only design.",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
