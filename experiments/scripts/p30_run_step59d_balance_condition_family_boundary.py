#!/usr/bin/env python3
"""P30 Step 59D: decide the balance condition-family boundary."""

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
    "59A": ROOT
    / "outputs/p30/step59a-bounded-balance-margin-naturalization-test-design-v1"
    / "p30_step59a_bounded_balance_margin_naturalization_test_design_summary.json",
    "59B": ROOT
    / "outputs/p30/step59b-existing-balance-route-family-audit-v1"
    / "p30_step59b_existing_balance_route_family_audit_summary.json",
    "59C": ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json",
}
OUT_ROOT = ROOT / "outputs/p30/step59d-balance-condition-family-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59d_balance_condition_family_boundary_summary_v1.json"


INTRO = """\
Step 59D decides whether the balance-margin object is ready for CUDA.

59B showed that route plurality is cross-family, not native to one existing
family. 59C showed that material and balance fail independently:

  material without balance exists,
  balance without material exists,
  and positives require both.

Therefore the next CUDA step must not repeat one family and call that
naturalization. The condition-family must be a coformation family: something
that can bring capture/material and vector-context balance into the same local
support ecology without forcing one route.
"""


EXPECTED_CLASSES = {
    "59A": "bounded_balance_margin_naturalization_contract_defined",
    "59B": "route_plurality_cross_family_not_family_native",
    "59C": "balance_margin_requires_coupled_material_and_balance",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decide P30 Step 59D balance condition-family boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59d_balance_condition_family_boundary")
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
    overall_class = "cuda_not_ready_condition_family_must_coform_capture_and_balance"
    verdict = "step59d_cuda_not_ready_condition_family_must_coform_capture_and_balance_non_promoting"
    result = {
        "schema_name": "P30Step59DBalanceConditionFamilyBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_boundary",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step_classes": classes,
            "why_not_cuda_yet": [
                "No current family contains positive route plurality.",
                "The material-led and ambient-led positive routes are cross-family evidence.",
                "Material-only and balance-only controls show the components can fail independently.",
                "Repeating one family would measure single-route abundance, not balance-property naturalization.",
            ],
            "retained_generator_object": {
                "name": "capture_balance_coformation_family",
                "definition": (
                    "A declared condition-family that lets sparse material capture and local vector-context "
                    "balance co-form in one support ecology, while preserving material-only and balance-only controls."
                ),
                "must_not_be": [
                    "53F-only replication",
                    "54F-only replication",
                    "threshold lift",
                    "support-mass increase",
                    "one-route optimization",
                ],
                "must_preserve": [
                    "route plurality or explicit route-collapse classification",
                    "material_without_balance control",
                    "balance_without_material control",
                    "non-promoting diagnostic ceiling",
                ],
            },
            "interpretation": (
                "59D is a useful negative boundary. The analysis did not prohibit CUDA; it blocked the wrong CUDA. "
                "A valid next CUDA step must test a coformation condition-family, not repeat one current source family "
                "or tune a scalar margin."
            ),
            "next_step": {
                "step_id": "59E",
                "title": "Capture-Balance Coformation Test Design",
                "mode": "analysis_design_before_cuda",
                "purpose": (
                    "Define the smallest concrete condition-family that could co-form sparse material capture and "
                    "subregion balance without collapsing to one route."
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
                "# P30 Step 59D - Balance Condition-Family Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; boundary says the next CUDA must be a coformation-family test.",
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
                "next_step": "59E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
