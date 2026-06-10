#!/usr/bin/env python3
"""P30 Step 55I: design a bounded oriented-material capture regime test."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_55H_SUMMARY = (
    ROOT
    / "outputs/p30/step55h-oriented-material-coupling-boundary-classifier-v1"
    / "p30_step55h_oriented_material_coupling_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55i-oriented-material-capture-regime-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55i_oriented_material_capture_regime_design_summary_v1.json"


INTRO = """\
Step 55I translates the retained object into a bounded regime-design test.

55H retained:

  oriented material coupling for inner-near capture

The next test must not be a seed sweep or support-mass search. It should make
one minimal designed condition that could plausibly generate the function:
material at a releasable interface plus an outward J turn.

This remains design, not proof. A designed source geometry can show that the
condition is coherent, but naturalization would still require withdrawal,
availability, and recurrence gates.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 55I oriented-material capture regime design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55h-summary", type=Path, default=SOURCE_55H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55i_oriented_material_capture_regime_design")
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

    source = _load_json(args.source_55h_summary)
    post = source.get("post_result_classification") or {}
    expected = post.get("overall_class") == "oriented_material_coupling_wider_margin_capture_boundary_candidate"
    result = {
        "schema_name": "P30Step55IOrientedMaterialCaptureRegimeDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_design",
        "verdict": "step55i_oriented_material_capture_regime_design_defined_non_promoting",
        "post_result_classification": {
            "overall_class": "oriented_material_capture_regime_design_defined",
            "retained_object": "oriented_material_coupling_for_inner_near_capture",
            "selected_design": {
                "design_id": "interface_capture_lip_mass_preserving",
                "design_type": "source_geometry_design_probe",
                "description": (
                    "Redistribute a small fixed fraction of the baseline shoulder mass from the support shoulder "
                    "to an immediately adjacent inner-near lip. Total applied mass is preserved. The test asks "
                    "whether a boundary-coupled material interface can generate the oriented material coupling "
                    "class without runtime feedback or split intervention."
                ),
                "claim_ceiling": (
                    "Designed source-geometry condition only. Passing rows would show that the condition is "
                    "coherent, not that the fixed baseline has naturalized it."
                ),
            },
            "why_not_other_axes_first": [
                {
                    "axis": "support_mass_search",
                    "reason": "Support amount was already demoted to bias, not selector.",
                },
                {
                    "axis": "seed_panel",
                    "reason": "54S showed fixed-baseline availability is low; more seeds would only estimate rarity.",
                },
                {
                    "axis": "phase_only",
                    "reason": "Phase matters, but without a local material-coupling function it becomes another route proxy.",
                },
            ],
            "minimal_cuda_gate": {
                "step_id": "55J",
                "title": "Interface Capture Lip Design Probe",
                "mode": "bounded_cuda_design_probe",
                "rows": [
                    "same three seeds as 54S: 2752/2753/2754",
                    "one mass-preserving interface-capture-lip geometry",
                    "54S baseline rows reused as controls, not rerun",
                ],
                "classification": [
                    "N0 support bias only",
                    "N1 weak/subthreshold inner lift",
                    "N2 route-selecting inner capture without route",
                    "N3 capture plus reservoir route window",
                    "N4 domain release composition",
                    "OM0 no oriented material coupling",
                    "OM1 weak orientation or weak material alone",
                    "OM2 oriented material coupling candidate",
                    "OM3 oriented material coupling plus N3/N4",
                ],
                "allowed": [
                    "source C0 geometry design",
                    "mass-preserving redistribution",
                    "fixed seeds",
                    "same regime/cadence as 54S",
                ],
                "disallowed": [
                    "runtime probe support",
                    "split feedback",
                    "threshold tuning",
                    "support total mass increase",
                    "broad geometry panel",
                ],
            },
            "next_step": {
                "step_id": "55J",
                "title": "Interface Capture Lip Design Probe",
                "mode": "bounded_cuda_design_probe",
                "purpose": (
                    "Run one mass-preserving source-geometry design against the 54S seeds and classify whether "
                    "it increases oriented material coupling and N-rung maturity."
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
            "source_55h_loaded": bool(source),
            "source_55h_expected_boundary": expected,
            "regime_design_defined": True,
            "analysis_only": True,
        },
        "source_artifacts": {"source_55h_summary": _rel(args.source_55h_summary)},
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
                "# P30 Step 55I - Oriented Material Capture Regime Design",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `oriented_material_capture_regime_design_defined`",
                "- CUDA: none; analysis-only design.",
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
                "next_step": "55J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
