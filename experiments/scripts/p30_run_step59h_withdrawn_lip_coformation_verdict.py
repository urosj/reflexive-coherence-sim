#!/usr/bin/env python3
"""P30 Step 59H: close the withdrawn-lip coformation test."""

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
    "59E": ROOT
    / "outputs/p30/step59e-capture-balance-coformation-test-design-v1"
    / "p30_step59e_capture_balance_coformation_test_design_summary.json",
    "59F": ROOT
    / "outputs/p30/step59f-withdrawn-interface-lip-coformation-cuda-test-v1"
    / "p30_step59f_withdrawn_interface_lip_coformation_cuda_test_summary.json",
    "59G": ROOT
    / "outputs/p30/step59g-withdrawn-lip-balance-route-classifier-v1"
    / "p30_step59g_withdrawn_lip_balance_route_classifier_summary.json",
}
OUT_ROOT = ROOT / "outputs/p30/step59h-withdrawn-lip-coformation-verdict-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59h_withdrawn_lip_coformation_verdict_summary_v1.json"


INTRO = """\
Step 59H closes the withdrawn-lip coformation test.

59F was a valid bounded CUDA test because it came from a named failure mode:
55J at 0.20 looked like balance-without-material, so 59F withdrew the lip
transfer to 0.10 to ask whether material could be preserved while balance
remained.

59G answered no. The candidate stayed balance-without-material in all three
rows. That is not a failed prediction to optimize around. It is a classifier:
the interface-lip mechanism is currently a balance-context control, not a
capture-balance coformation generator.
"""


EXPECTED_CLASSES = {
    "59E": "single_withdrawn_lip_coformation_cuda_candidate_defined",
    "59F": "withdrawn_interface_lip_cuda_completed_pending_balance_classifier",
    "59G": "withdrawn_lip_remains_balance_without_material",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close P30 Step 59H withdrawn lip coformation verdict.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59h_withdrawn_lip_coformation_verdict")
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
    p59g = sources["59G"].get("post_result_classification") or {}
    checks = {f"{step}_expected_class": classes.get(step) == expected for step, expected in EXPECTED_CLASSES.items()}
    checks["analysis_only_closure"] = True
    overall_class = "interface_lip_is_balance_control_not_coformation_generator"
    verdict = "step59h_interface_lip_is_balance_control_not_coformation_generator_non_promoting"
    result = {
        "schema_name": "P30Step59HWithdrawnLipCoformationVerdictSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_closure",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step_classes": classes,
            "result_counts": {
                "component_class_counts": p59g.get("component_class_counts"),
                "route_class_counts": p59g.get("route_class_counts"),
                "recovery_count": p59g.get("recovery_count"),
                "material_balance_count": p59g.get("material_balance_count"),
            },
            "interpretation": (
                "The withdrawn interface-lip candidate preserved balance but not material. This makes the lip "
                "mechanism a useful balance-only control. The missing coformation object is not weaker lip dose; "
                "it is a material-supply-preserving way to add or retain vector-context balance."
            ),
            "retained_boundary": {
                "balance_context_control": "interface_lip_family",
                "missing_component": "material_supply_or_capture_preservation",
                "blocked_next_move": "do not sweep lip transfer fraction",
                "required_next_design": (
                    "start from a material-preserving source and add balance context without draining the material floor"
                ),
            },
            "next_step": {
                "step_id": "59I",
                "title": "Material-Supply-Preserving Balance Design",
                "mode": "analysis_design_before_cuda",
                "purpose": (
                    "Define a candidate that starts from a material-preserving anchor and introduces balance context "
                    "without turning the test into a lip-dose sweep."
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
                "# P30 Step 59H - Withdrawn Lip Coformation Verdict",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; analysis-only closure over 59F/59G.",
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
                "next_step": "59I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
