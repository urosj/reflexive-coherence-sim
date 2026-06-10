#!/usr/bin/env python3
"""P30 Step 55D: classify the orientation boundary found by 55C."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_55C_SUMMARY = (
    ROOT
    / "outputs/p30/step55c-existing-inner-near-flux-orientation-audit-v1"
    / "p30_step55c_existing_inner_near_flux_orientation_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55d-orientation-axis-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55d_orientation_axis_boundary_classifier_summary_v1.json"


INTRO = """\
Step 55D classifies the orientation result from 55C.

55C found a perfect separator in the existing 11-row set:

  delta_80_100__j_outward_unweighted_mean

That should not be promoted yet. It is a narrow late-window outward-J turn,
not a broad proof of native capture. 55D therefore records it as a candidate
boundary and defines the immediate negative-control backtest using the fresh
54S rows that failed inner-near capture recurrence.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55 orientation axis boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55c-summary", type=Path, default=SOURCE_55C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55d_orientation_axis_boundary_classifier")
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


def _candidate(source: dict[str, Any]) -> dict[str, Any]:
    post = source.get("post_result_classification") or {}
    candidates = post.get("route_perfect_orientation_features") or post.get("capture_perfect_orientation_features") or []
    return candidates[0] if candidates else {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_55c_summary)
    post = source.get("post_result_classification") or {}
    candidate = _candidate(source)
    pos = [float(value) for value in candidate.get("positive_values") or []]
    neg = [float(value) for value in candidate.get("negative_values") or []]
    threshold = float((min(pos) + max(neg)) / 2.0) if pos and neg else 0.0
    if candidate and str(candidate.get("feature")) == "delta_80_100__j_outward_unweighted_mean":
        overall_class = "late_window_outward_j_turn_selects_inner_capture_candidate"
        verdict = "step55d_late_window_outward_j_turn_selects_inner_capture_candidate_non_promoting"
    elif candidate:
        overall_class = "orientation_boundary_candidate_available"
        verdict = "step55d_orientation_boundary_candidate_available_non_promoting"
    else:
        overall_class = "orientation_boundary_not_available"
        verdict = "step55d_orientation_boundary_not_available_non_promoting"
    checks = {
        "source_55c_loaded": bool(source),
        "source_55c_expected_candidate": post.get("overall_class") == "orientation_feature_selects_inner_near_capture_candidate",
        "candidate_feature_defined": bool(candidate),
        "threshold_defined": threshold > 0.0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55DOrientationAxisBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate_feature": candidate.get("feature"),
            "candidate_threshold": threshold,
            "positive_values": pos,
            "negative_values": neg,
            "interpretation": (
                "The selected orientation boundary is a late-window outward J turn from step80 to step100. It is "
                "a useful local function candidate because it is vectorial and capture-adjacent. It is still "
                "non-promoting because it may be a narrow window marker. The next step must backtest it on fresh "
                "54S rows that failed capture recurrence."
            ),
            "next_step": {
                "step_id": "55E",
                "title": "Orientation Boundary Fresh-Gate Backtest",
                "mode": "analysis_only",
                "purpose": (
                    "Apply the 55D orientation threshold to the fresh 54S rows and classify whether they reject "
                    "or falsely pass the orientation boundary."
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
        "source_artifacts": {"source_55c_summary": _rel(args.source_55c_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55D - Orientation Axis Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Candidate feature: `{candidate.get('feature')}`",
                f"- Candidate threshold: {threshold}",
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
                "candidate_feature": candidate.get("feature"),
                "candidate_threshold": threshold,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
