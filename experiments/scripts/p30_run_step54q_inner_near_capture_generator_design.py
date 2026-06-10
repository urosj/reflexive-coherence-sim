#!/usr/bin/env python3
"""P30 Step 54Q: define the inner-near capture generator object."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54P_SUMMARY = (
    ROOT
    / "outputs/p30/step54p-transport-shape-boundary-classifier-v1"
    / "p30_step54p_transport_shape_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54q-inner-near-capture-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54q_inner_near_capture_generator_design_summary_v1.json"


INTRO = """\
Step 54Q defines the generator object after the Step 54 ladder.

54P retained inner-near capture magnitude as the reusable observed boundary.
That is not yet naturalization. It is a sharper object:

  support-biased substrate
  plus inner-near capture from step70 to step100
  plus reservoir by step120
  then flexible route / domain release

The next generator question is therefore not "can we raise support" and not
"can we tune the near threshold." It is whether the regime can endogenously
produce inner-near capture under declared conditions, and whether that capture
composes into the route window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 54 inner-near capture generator object.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54p-summary", type=Path, default=SOURCE_54P_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54q_inner_near_capture_generator_design")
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

    source = _load_json(args.source_54p_summary)
    post = source.get("post_result_classification") or {}
    expected = post.get("overall_class") == "inner_near_capture_magnitude_selects_route_support_bias_not_selector"
    result = {
        "schema_name": "P30Step54QInnerNearCaptureGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": "step54q_inner_near_capture_generator_object_defined_non_promoting",
        "post_result_classification": {
            "overall_class": "inner_near_capture_generator_object_defined",
            "retained_property": "endogenous_inner_near_capture_under_support_biased_substrate",
            "component_ladder": [
                {
                    "rung": "N0",
                    "class": "support_bias_only",
                    "meaning": "Support/reservoir rises but inner-near capture does not occur.",
                },
                {
                    "rung": "N1",
                    "class": "weak_or_subthreshold_inner_near_lift",
                    "meaning": "Inner-near lift appears but does not reach route-selecting magnitude.",
                },
                {
                    "rung": "N2",
                    "class": "route_selecting_inner_near_capture",
                    "meaning": "Inner-near lift magnitude separates flexible-route rows.",
                },
                {
                    "rung": "N3",
                    "class": "inner_near_capture_plus_reservoir_route_window",
                    "meaning": "Capture composes with reservoir-by120 into the flexible route.",
                },
                {
                    "rung": "N4",
                    "class": "domain_release_composition",
                    "meaning": "Route window composes into strict domain release and late context.",
                },
                {
                    "rung": "N5",
                    "class": "recurrent_native_inner_near_capture",
                    "meaning": "The regime repeatedly regenerates the capture precondition without explicit probe.",
                },
            ],
            "method_guard": (
                "Do not promote a row because an inner-near threshold passes. Promotion would require showing that "
                "the regime generates the capture precondition with availability, source specificity, and controls. "
                "The next step should test availability of the capture object, not tune the threshold."
            ),
            "interpretation": (
                "Step 54 converted the Step 53 context problem into a more local naturalization target. The "
                "route/release class is specific, but rare. The missing generator is endogenous inner-near capture "
                "under support-biased conditions."
            ),
            "next_step": {
                "step_id": "54R",
                "title": "Inner-Near Capture Availability Classifier",
                "mode": "analysis_only_first",
                "purpose": (
                    "Classify existing route/non-route rows against the N0-N4 ladder and decide whether a small "
                    "fixed CUDA availability gate is justified, or whether Step 54 should close as diagnostic."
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
            "source_54p_loaded": bool(source),
            "source_54p_expected_class": expected,
            "generator_object_defined": True,
            "analysis_only": True,
        },
        "source_artifacts": {"source_54p_summary": _rel(args.source_54p_summary)},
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
                "# P30 Step 54Q - Inner-Near Capture Generator Design",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `inner_near_capture_generator_object_defined`",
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
                "next_step": "54R",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
