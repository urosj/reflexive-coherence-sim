#!/usr/bin/env python3
"""P30 Step 59I: design a material-supply-preserving balance test."""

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


SOURCE_59H_SUMMARY = (
    ROOT
    / "outputs/p30/step59h-withdrawn-lip-coformation-verdict-v1"
    / "p30_step59h_withdrawn_lip_coformation_verdict_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59i-material-supply-preserving-balance-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59i_material_supply_preserving_balance_design_summary_v1.json"


INTRO = """\
Step 59I defines the next design boundary after the withdrawn-lip result.

59F/59G/59H show that the interface-lip family is a balance-context control:
it can keep or improve balance, but it does not supply enough material. The
next design must therefore not continue sweeping lip transfer. The missing
object is:

  material supply preserved
  plus balance context introduced or retained
  without draining the material floor.

This design step names the condition-family but does not launch it. The point
is to prevent the Step 59 arc from sliding back into dose optimization.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 59I material-supply-preserving balance test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59h-summary", type=Path, default=SOURCE_59H_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59i_material_supply_preserving_balance_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59h = _load_json(args.source_59h_summary)
    source_59c = _load_json(args.source_59c_summary)
    p59h = source_59h.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    checks = {
        "source_59h_expected_class": p59h.get("overall_class")
        == "interface_lip_is_balance_control_not_coformation_generator",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "analysis_only_design": True,
    }
    overall_class = "material_supply_preserving_balance_design_defined_not_run"
    verdict = "step59i_material_supply_preserving_balance_design_defined_not_run_non_promoting"
    result = {
        "schema_name": "P30Step59IMaterialSupplyPreservingBalanceDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "design_boundary": {
                "name": "material_supply_preserving_balance_context",
                "starting_anchor": "material-preserving family, not interface-lip family",
                "balance_context_requirement": (
                    "Introduce or retain vector-context balance without funding it by removing material support "
                    "from the region that supplies the material floor."
                ),
                "allowed_next_design_shape": [
                    "one declared mass-neutral balance-context condition",
                    "funded outside the material-supply subregion if redistribution is used",
                    "classified against material-only and balance-only controls",
                    "route outcome observed, not forced",
                ],
                "blocked_next_design_shape": [
                    "lip transfer dose sweep",
                    "support mass increase presented as naturalization",
                    "single-route optimization",
                    "threshold/margin tuning",
                    "repeat 53F or 54F alone",
                ],
            },
            "interpretation": (
                "Step 59 has now separated the design problem. The interface lip is useful as a balance-only "
                "control, but coformation requires preserving the material supply while adding balance context. "
                "The next CUDA design should start from material supply, not from lip dose."
            ),
            "next_step": {
                "step_id": "59J",
                "title": "Material-Preserving Balance Context Candidate",
                "mode": "implementation_design_before_cuda",
                "purpose": (
                    "Specify one concrete mass-neutral material-preserving balance-context candidate, or close "
                    "Step 59 if that cannot be defined without becoming a proxy sweep."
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
            "source_59h_summary": _rel(args.source_59h_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59I - Material-Supply-Preserving Balance Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: not run; design boundary only.",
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
                "next_step": "59J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
