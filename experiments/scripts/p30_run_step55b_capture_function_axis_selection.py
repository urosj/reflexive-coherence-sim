#!/usr/bin/env python3
"""P30 Step 55B: select the first capture-function axis for Step 55."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_55A_SUMMARY = (
    ROOT
    / "outputs/p30/step55a-natural-inner-near-capture-regime-design-v1"
    / "p30_step55a_natural_inner_near_capture_regime_design_summary.json"
)
SOURCE_54M_SUMMARY = (
    ROOT
    / "outputs/p30/step54m-near-lift-driver-candidate-audit-v1"
    / "p30_step54m_near_lift_driver_candidate_audit_summary.json"
)
SOURCE_54P_SUMMARY = (
    ROOT
    / "outputs/p30/step54p-transport-shape-boundary-classifier-v1"
    / "p30_step54p_transport_shape_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55b-capture-function-axis-selection-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55b_capture_function_axis_selection_summary_v1.json"


INTRO = """\
Step 55B chooses the first capture-generating function to test.

55A listed four possible axes. Step 55B must avoid two traps:

  do not continue support or threshold tuning,
  and do not jump to CUDA before the function is named.

The first axis should be measurable in existing rows, close to the retained
object, and capable of becoming a reusable design principle rather than a
single-row proxy.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Select P30 Step 55 capture-function axis.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55a-summary", type=Path, default=SOURCE_55A_SUMMARY)
    parser.add_argument("--source-54m-summary", type=Path, default=SOURCE_54M_SUMMARY)
    parser.add_argument("--source-54p-summary", type=Path, default=SOURCE_54P_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55b_capture_function_axis_selection")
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

    source_55a = _load_json(args.source_55a_summary)
    source_54m = _load_json(args.source_54m_summary)
    source_54p = _load_json(args.source_54p_summary)
    post_55a = source_55a.get("post_result_classification") or {}
    axes = post_55a.get("candidate_axes") or []
    axis_review = [
        {
            "axis": "interface_capture_geometry",
            "status": "defer_until_orientation_boundary_known",
            "reason": (
                "Geometry is likely important, but all current rows share the same baseline geometry. Changing "
                "geometry now would risk becoming a broad design search before we know what local function the "
                "geometry should generate."
            ),
        },
        {
            "axis": "pre_domain_phase_alignment",
            "status": "retain_as_context_not_first_axis",
            "reason": (
                "The route window already showed that timing matters. As a first Step 55 axis, phase risks "
                "collapsing back into route-window proxy tuning unless paired with a concrete local transport "
                "function."
            ),
        },
        {
            "axis": "local_gradient_or_flux_orientation",
            "status": "selected_first",
            "reason": (
                "This is closest to the retained object. Inner-near capture is a local transport/capture process, "
                "and the field dumps include Jx/Jy and gradC_dx/gradC_dy, so we can audit directed carrier motion "
                "without changing PDE logic or launching a new run."
            ),
        },
        {
            "axis": "support_body_release_shape",
            "status": "defer_support_is_bias_not_selector",
            "reason": (
                "54M and 54P demoted support from selector to bias. Support shape may matter later, but making it "
                "the first axis would repeat the Step 50-style support optimization trap."
            ),
        },
    ]
    selected = "local_gradient_or_flux_orientation"
    checks = {
        "source_55a_loaded": bool(source_55a),
        "source_55a_expected_design": post_55a.get("overall_class") == "natural_inner_near_capture_regime_design_defined",
        "candidate_axes_present": len(axes) >= 4,
        "source_54m_support_demoted": (source_54m.get("post_result_classification") or {}).get("overall_class")
        == "support_bias_accompanies_near_lift_not_selective_driver",
        "source_54p_inner_capture_retained": (source_54p.get("post_result_classification") or {}).get("overall_class")
        == "inner_near_capture_magnitude_selects_route_support_bias_not_selector",
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55BCaptureFunctionAxisSelectionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": "step55b_local_gradient_flux_orientation_axis_selected_non_promoting",
        "post_result_classification": {
            "overall_class": "local_gradient_flux_orientation_axis_selected",
            "selected_axis": selected,
            "axis_review": axis_review,
            "function_to_test": (
                "Does the route-selecting inner-near capture require directed local flux/gradient orientation into "
                "the support-to-inner-near interface during the step70-to-step100 window?"
            ),
            "minimal_gate": {
                "step_id": "55C",
                "title": "Existing Inner-Near Flux Orientation Audit",
                "mode": "analysis_only",
                "measurements": [
                    "J vector normal alignment in the inner-near band",
                    "gradC normal alignment in the inner-near band",
                    "inward/outward signed flux across the support boundary",
                    "alignment deltas from step70 to step100",
                ],
                "classification_ladder": [
                    "O0 orientation_absent_or_relaxing",
                    "O1 support_biased_without_inner_capture_orientation",
                    "O2 inner_near_capture_with_orientation_candidate",
                    "O3 orientation_plus_capture_route_window",
                    "O4 orientation_capture_domain_release_composition",
                ],
            },
            "method_guard": (
                "55C must use existing rows first. If orientation does not separate route/capture rows, Step 55 "
                "must reclassify the missing object instead of launching geometry or seed sweeps."
            ),
            "next_step": {
                "step_id": "55C",
                "title": "Existing Inner-Near Flux Orientation Audit",
                "mode": "analysis_only",
                "purpose": "Audit whether local vector orientation distinguishes route-selecting inner-near capture.",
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
            "source_55a_summary": _rel(args.source_55a_summary),
            "source_54m_summary": _rel(args.source_54m_summary),
            "source_54p_summary": _rel(args.source_54p_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55B - Capture-Function Axis Selection",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `local_gradient_flux_orientation_axis_selected`",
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
                "selected_axis": selected,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
