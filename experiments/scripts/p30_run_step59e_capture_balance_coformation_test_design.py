#!/usr/bin/env python3
"""P30 Step 59E: design a bounded capture-balance coformation test."""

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


SOURCE_59D_SUMMARY = (
    ROOT
    / "outputs/p30/step59d-balance-condition-family-boundary-v1"
    / "p30_step59d_balance_condition_family_boundary_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
SOURCE_55J_SUMMARY = (
    ROOT
    / "outputs/p30/step55j-interface-capture-lip-design-probe-v1"
    / "p30_step55j_interface_capture_lip_design_probe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59e-capture-balance-coformation-test-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59e_capture_balance_coformation_test_design_summary_v1.json"


INTRO = """\
Step 59E defines the first concrete capture-balance coformation test.

The design is intentionally small. 59D says the next CUDA step must not repeat
one existing family. 59C says the missing relation is coupled material plus
balance. The closest prior intervention was 55J:

  interface capture lip, mass-preserving,
  shoulder transfer fraction 0.20.

That probe produced balance-without-material rows. Interpreted through Step
59, the probe likely over-withdrew material support while introducing useful
vector-context structure. 59E therefore defines one withdrawn candidate:

  interface capture lip,
  mass-preserving,
  shoulder transfer fraction 0.10.

This is not a dose sweep. It is a single bounded withdrawal test: preserve more
of the material support while keeping a reduced lip context, then classify
whether material and balance co-form.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 59E capture-balance coformation test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59d-summary", type=Path, default=SOURCE_59D_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59e_capture_balance_coformation_test_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59d = _load_json(args.source_59d_summary)
    source_59c = _load_json(args.source_59c_summary)
    source_55j = _load_json(args.source_55j_summary)
    p59d = source_59d.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    p55j = source_55j.get("post_result_classification") or {}
    checks = {
        "source_59d_expected_class": p59d.get("overall_class")
        == "cuda_not_ready_condition_family_must_coform_capture_and_balance",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "source_55j_available": bool(source_55j),
        "analysis_only_design": True,
    }
    overall_class = "single_withdrawn_lip_coformation_cuda_candidate_defined"
    verdict = "step59e_single_withdrawn_lip_coformation_cuda_candidate_defined_non_promoting"
    result = {
        "schema_name": "P30Step59ECaptureBalanceCoformationTestDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "source_55j_class": p55j.get("overall_class"),
            "candidate": {
                "step_id": "59F",
                "name": "withdrawn_interface_lip_capture_balance_coformation",
                "basis": "55J interface lip produced balance without material; Step 59 asks whether weaker lip support preserves material while retaining balance.",
                "candidate_parameters": {
                    "lip_radius": 4,
                    "shoulder_transfer_fraction": 0.10,
                    "mass_policy": "mass_preserving_shoulder_to_inner_lip_no_total_increase",
                    "seeds": [2752, 2753, 2754],
                    "steps": 360,
                    "field_interval": 5,
                    "field_downsample": 1,
                },
                "required_classification": [
                    "material_plus_balance_positive",
                    "material_without_balance",
                    "balance_without_material",
                    "route_class",
                    "route_collapse_or_route_plurality",
                ],
                "success_shape": [
                    "at least one row reaches material_plus_balance_positive",
                    "material floor improves relative to 55J 0.20 rows",
                    "balance margin is not lost relative to balance-only controls",
                    "route outcome is classified rather than forced",
                ],
                "failure_shape": [
                    "still balance_without_material",
                    "reverts to material_without_balance",
                    "only threshold-edge singleton",
                    "controls collapse into indistinguishable positives",
                ],
            },
            "why_single_candidate": (
                "The candidate is selected from a named failure mode, not from a parameter sweep. "
                "55J at 0.20 supplied balance without enough material; 59F should withdraw half the "
                "lip transfer to test coformation preservation."
            ),
            "next_step": {
                "step_id": "59F",
                "title": "Withdrawn Interface-Lip Coformation CUDA Test",
                "mode": "bounded_cuda_single_candidate",
                "purpose": (
                    "Run the single 0.10 mass-preserving interface-lip candidate and classify it through "
                    "the Step 59 material/balance route ladder."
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
            "source_59d_summary": _rel(args.source_59d_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
            "source_55j_summary": _rel(args.source_55j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59E - Capture-Balance Coformation Test Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- Candidate: `withdrawn_interface_lip_capture_balance_coformation`",
                "- CUDA: not run in this design step.",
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
                "next_step": "59F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
