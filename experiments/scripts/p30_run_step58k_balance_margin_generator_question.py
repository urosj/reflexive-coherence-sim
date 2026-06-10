#!/usr/bin/env python3
"""P30 Step 58K: define the balance-margin generator question."""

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


SOURCES = {
    "58E": ROOT
    / "outputs/p30/step58e-emergence-conditions-arc-closure-v1"
    / "p30_step58e_emergence_conditions_arc_closure_summary.json",
    "58G": ROOT
    / "outputs/p30/step58g-spatial-synchronized-coarrival-audit-v1"
    / "p30_step58g_spatial_synchronized_coarrival_audit_summary.json",
    "58H": ROOT
    / "outputs/p30/step58h-region-level-coarrival-reclassification-v1"
    / "p30_step58h_region_level_coarrival_reclassification_summary.json",
    "58I": ROOT
    / "outputs/p30/step58i-complementary-subregion-context-audit-v1"
    / "p30_step58i_complementary_subregion_context_audit_summary.json",
    "58J": ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json",
}
OUT_ROOT = ROOT / "outputs/p30/step58k-balance-margin-generator-question-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58k_balance_margin_generator_question_summary_v1.json"


INTRO = """\
Step 58K translates the Step 58 finding into a generator question.

The arc began with:

  what conditions need to be present so that robustness emerges?

The answer is not a single stable structure, not one function, and not a
cellwise overlap rule. The reusable condition appears to be subregion balance:

  sparse material cells in a local support band
  plus a net vector-context balance across material and ambient subregions.

There are at least two observed positive routes. Material-led rows can offset
ambient drag; the surplus row can offset material drag with ambient support.
The common property is not the route. It is that enough material is present
while the local band does not cross the collapse boundary.
"""


EXPECTED_CLASSES = {
    "58E": "robustness_reframed_as_synchronized_condition_coarrival",
    "58G": "spatial_coarrival_separates_surplus_reference_only",
    "58H": "region_level_coarrival_without_cellwise_colocalization",
    "58I": "complementary_subregion_context_unresolved",
    "58J": "coarrival_is_subregion_balance_with_route_plurality",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 58K balance-margin generator question.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58k_balance_margin_generator_question")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _class(summary: dict[str, Any]) -> str:
    return str((summary.get("post_result_classification") or {}).get("overall_class"))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sources = {step: _load_json(path) for step, path in SOURCES.items()}
    classes = {step: _class(summary) for step, summary in sources.items()}
    checks = {f"{step}_expected_class": classes.get(step) == expected for step, expected in EXPECTED_CLASSES.items()}
    checks["analysis_only"] = True
    overall_class = "balance_margin_generator_question_defined"
    verdict = "step58k_balance_margin_generator_question_defined_non_promoting"
    result = {
        "schema_name": "P30Step58KBalanceMarginGeneratorQuestionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step_classes": classes,
            "retained_condition_pattern": {
                "name": "sparse_material_subregion_balance",
                "conditions": [
                    "sparse material-bearing cells are present in the local support band",
                    "the band-level J_outward approach does not collapse past the observed recovery boundary",
                    "material and ambient subregions compensate each other through at least one route",
                    "material without balance fails",
                    "balance without material fails",
                ],
                "observed_routes": [
                    "material_led_against_ambient_drag",
                    "ambient_led_against_material_drag",
                ],
                "blocked_simplifications": [
                    "cellwise material/J co-location",
                    "ambient support alone",
                    "material support alone",
                    "single-route geometry",
                    "threshold optimization",
                ],
            },
            "generator_question": (
                "What regime conditions make sparse material and subregion vector balance co-emerge "
                "with surplus margin, without forcing one observed route or directly tuning the scalar "
                "thresholds?"
            ),
            "minimal_future_test_contract": {
                "mode": "cuda_allowed_but_bounded",
                "guard": "Do not run a broad parameter search. Test one declared condition-family against route-preserving controls.",
                "required_controls": [
                    "material_without_balance_control",
                    "balance_without_material_control",
                    "route_A_material_led_reference",
                    "route_B_ambient_led_reference",
                ],
                "success_shape": [
                    "more than one row has positive material and positive balance margin",
                    "at least one route remains material-led and at least one route remains ambient-led, or the route shift is explicitly classified",
                    "controls preserve the distinction between material-only and balance-only failure",
                    "the result is classified as condition emergence, not proof of naturalization",
                ],
                "stop_conditions": [
                    "only one route survives after tuning",
                    "positive rows sit on zero balance margin",
                    "material-only or balance-only controls become indistinguishable from positives",
                    "hardware/backend sensitivity reappears at the class boundary",
                ],
            },
            "method_lesson": (
                "Step 58 shows how condition-of-emergence work differs from the Step 50 local-minimum trap. "
                "The useful object was not made narrower until a proxy passed. It was decomposed until the "
                "route plurality became visible. The reusable target is now the balance function, not a "
                "specific geometry or a scalar score."
            ),
            "next_step": {
                "step_id": "59A",
                "title": "Bounded Balance-Margin Naturalization Test Design",
                "mode": "analysis_first_then_small_cuda_if_warranted",
                "purpose": (
                    "Design a small declared condition-family test for whether sparse material/subregion balance "
                    "margin can be made more common while preserving route plurality and controls."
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
        "source_artifacts": {step: _rel(path) for step, path in SOURCES.items()},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58K - Balance-Margin Generator Question",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- Retained pattern: `sparse_material_subregion_balance`",
                "- Next: Step 59A bounded balance-margin naturalization test design.",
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
                "next_step": "59A",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
