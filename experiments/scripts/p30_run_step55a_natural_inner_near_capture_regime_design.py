#!/usr/bin/env python3
"""P30 Step 55A: design the natural inner-near capture regime question."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54T_SUMMARY = (
    ROOT
    / "outputs/p30/step54t-inner-near-capture-gate-classifier-v1"
    / "p30_step54t_inner_near_capture_gate_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55a-natural-inner-near-capture-regime-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55a_natural_inner_near_capture_regime_design_summary_v1.json"


INTRO = """\
Step 55A starts a new arc from the Step 54 closure.

Step 54 found a meaningful object:

  inner-near capture magnitude
  under support-biased substrate

but the fresh fixed-baseline gate did not make it available. Therefore Step 55
must not keep tuning the fixed baseline. It must ask what regime or geometry
could make inner-near capture a native precondition.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 55A natural inner-near capture regime design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54t-summary", type=Path, default=SOURCE_54T_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55a_natural_inner_near_capture_regime_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54t_summary)
    post = source.get("post_result_classification") or {}
    expected = post.get("overall_class") == "inner_near_capture_specific_but_not_available_in_fresh_gate"
    result = {
        "schema_name": "P30Step55ANaturalInnerNearCaptureRegimeDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": "step55a_natural_inner_near_capture_regime_design_defined_non_promoting",
        "post_result_classification": {
            "overall_class": "natural_inner_near_capture_regime_design_defined",
            "source_boundary": post.get("overall_class"),
            "retained_object": "endogenous_inner_near_capture_under_support_biased_substrate",
            "not_the_object": [
                "more support mass",
                "fixed baseline seed search",
                "near threshold tuning",
                "outer-near expansion",
                "split eligibility",
            ],
            "regime_design_question": (
                "What local geometry/regime condition makes the field generate inner-near capture between steps "
                "70 and 100 while preserving RC cadence and without explicit probe support?"
            ),
            "candidate_axes": [
                {
                    "axis": "interface_capture_geometry",
                    "question": (
                        "Does the support boundary contain a catchment shape that converts support-biased mass into "
                        "inner-near structured mass rather than leaving it trapped in support?"
                    ),
                },
                {
                    "axis": "pre_domain_phase_alignment",
                    "question": (
                        "Does capture require a phase relation between early relaxation and the protected domain "
                        "update window, rather than an absolute support level?"
                    ),
                },
                {
                    "axis": "local_gradient_or_flux_orientation",
                    "question": (
                        "Does the inner-near band need a local flux/gradient direction that points into the carrier "
                        "boundary, not merely high C mass near the source?"
                    ),
                },
                {
                    "axis": "support_body_release_shape",
                    "question": (
                        "Does the reservoir need a releasable body/shoulder shape, as opposed to a compact support "
                        "pile-up that remains support-local?"
                    ),
                },
            ],
            "method_guard": (
                "Step 55 should test one declared capture-generating function at a time. A CUDA run is allowed "
                "only after the analysis step specifies which function is being tested and what classification "
                "would count as N0/N1/N2/N3/N4. Do not run broad seed or geometry panels to chase N4."
            ),
            "next_step": {
                "step_id": "55B",
                "title": "Capture-Function Axis Selection",
                "mode": "analysis_only",
                "purpose": (
                    "Choose the first reusable capture-generating function to test and define the smallest "
                    "classification gate before any CUDA run."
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
        "checks": {
            "source_54t_loaded": bool(source),
            "source_54t_expected_closure": expected,
            "regime_design_defined": True,
            "analysis_only": True,
        },
        "source_artifacts": {"source_54t_summary": _rel(args.source_54t_summary)},
    }
    result["check_pass_count"] = sum(1 for value in result["checks"].values() if value)
    result["check_total_count"] = len(result["checks"])
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55A - Natural Inner-Near Capture Regime Design",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `natural_inner_near_capture_regime_design_defined`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": result["verdict"],
                "class": result["post_result_classification"]["overall_class"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "55B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
