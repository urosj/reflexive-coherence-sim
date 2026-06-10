#!/usr/bin/env python3
"""P30 Step 55H: classify oriented-material coupling as a boundary candidate."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_55G_SUMMARY = (
    ROOT
    / "outputs/p30/step55g-orientation-capture-maturation-coupling-audit-v1"
    / "p30_step55g_orientation_capture_maturation_coupling_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55h-oriented-material-coupling-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55h_oriented_material_coupling_boundary_classifier_summary_v1.json"


INTRO = """\
Step 55H classifies what survived after the orientation backtest.

Orientation alone was too loose when expressed as a midpoint gate: fresh seed
2754 passed the boundary without capture. Across all 14 rows, however, the N4
rows still have a higher orientation floor, and coupling orientation to
inner-near material gives a much wider margin.

So the retained object is not raw orientation. It is oriented material
coupling: outward J turn with enough inner-near material in the capture window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55 oriented-material coupling boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55g-summary", type=Path, default=SOURCE_55G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55h_oriented_material_coupling_boundary_classifier")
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


def _gap(boundary: dict[str, Any]) -> float:
    return float(boundary.get("positive_min") or 0.0) - float(boundary.get("negative_max") or 0.0)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_55g_summary)
    post = source.get("post_result_classification") or {}
    boundaries = post.get("feature_boundaries") or {}
    orientation = boundaries.get("orientation_value") or {}
    coupled = boundaries.get("orientation_material_coupling_step90") or {}
    orientation_gap = _gap(orientation)
    coupled_gap = _gap(coupled)
    if coupled.get("separates") and coupled_gap > orientation_gap:
        overall_class = "oriented_material_coupling_wider_margin_capture_boundary_candidate"
        verdict = "step55h_oriented_material_coupling_wider_margin_capture_boundary_candidate_non_promoting"
    elif coupled.get("separates"):
        overall_class = "oriented_material_coupling_capture_boundary_candidate"
        verdict = "step55h_oriented_material_coupling_capture_boundary_candidate_non_promoting"
    else:
        overall_class = "oriented_material_coupling_boundary_unresolved"
        verdict = "step55h_oriented_material_coupling_boundary_unresolved_non_promoting"
    checks = {
        "source_55g_loaded": bool(source),
        "source_55g_expected_class": post.get("overall_class") == "orientation_material_coupling_selects_inner_capture",
        "coupled_boundary_classified": bool(coupled),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55HOrientedMaterialCouplingBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "retained_object": "oriented_material_coupling_for_inner_near_capture",
            "orientation_boundary_gap": orientation_gap,
            "coupled_boundary_gap": coupled_gap,
            "orientation_boundary": orientation,
            "coupled_boundary": coupled,
            "interpretation": (
                "The useful object is now a coupled local function: outward J turn with material available in the "
                "inner-near band. This is more reusable than raw support or raw orientation, but still not "
                "naturalization. It defines what a regime or geometry should generate."
            ),
            "next_step": {
                "step_id": "55I",
                "title": "Oriented-Material Capture Regime Design",
                "mode": "analysis_only",
                "purpose": (
                    "Translate the oriented-material coupling object into the smallest natural regime/geometry "
                    "design question, without launching a broad parameter search."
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
        "source_artifacts": {"source_55g_summary": _rel(args.source_55g_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55H - Oriented Material Coupling Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Orientation gap: {orientation_gap}",
                f"- Coupled gap: {coupled_gap}",
                "- CUDA: none; analysis-only.",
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
                "orientation_boundary_gap": orientation_gap,
                "coupled_boundary_gap": coupled_gap,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
