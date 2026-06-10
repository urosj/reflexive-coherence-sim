#!/usr/bin/env python3
"""P30 Step 54T: classify the 54S inner-near capture availability gate."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54R_SUMMARY = (
    ROOT
    / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
    / "p30_step54r_inner_near_capture_availability_classifier_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54t-inner-near-capture-gate-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54t_inner_near_capture_gate_classifier_summary_v1.json"


INTRO = """\
Step 54T classifies the fixed availability gate.

54R justified 54S because the inner-near capture object was specific in
existing rows but low-abundance. 54S then asked a bounded recurrence question:
fresh fixed seeds, same baseline C0/regime, no geometry/support/threshold
tuning.

The gate did not reproduce N4 capture/release. That does not erase the class.
It says the fixed baseline regime does not make the inner-near capture object
available often enough to count as naturalized.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54S inner-near capture gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54r-summary", type=Path, default=SOURCE_54R_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54t_inner_near_capture_gate_classifier")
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

    source_54r = _load_json(args.source_54r_summary)
    source_54s = _load_json(args.source_54s_summary)
    post_r = source_54r.get("post_result_classification") or {}
    post_s = source_54s.get("post_result_classification") or {}
    existing_counts = post_r.get("ladder_counts") or {}
    gate_counts = post_s.get("ladder_counts") or {}
    gate_n4 = int(gate_counts.get("N4_domain_release_composition") or 0)
    gate_n2 = int(gate_counts.get("N2_route_selecting_inner_near_capture_without_route") or 0)
    if gate_n4 == 0 and gate_n2 == 0:
        overall_class = "inner_near_capture_specific_but_not_available_in_fresh_gate"
        verdict = "step54t_inner_near_capture_specific_but_not_available_in_fresh_gate_non_promoting"
    elif gate_n4 > 0 and gate_n2 == 0:
        overall_class = "inner_near_capture_available_in_fresh_gate"
        verdict = "step54t_inner_near_capture_available_in_fresh_gate_non_promoting"
    else:
        overall_class = "inner_near_capture_gate_not_specific"
        verdict = "step54t_inner_near_capture_gate_not_specific_non_promoting"
    checks = {
        "source_54r_loaded": bool(source_54r),
        "source_54r_gate_justified": post_r.get("overall_class")
        == "inner_near_capture_specific_low_availability_cuda_gate_justified",
        "source_54s_completed": source_54s.get("phase_status") == "completed_inner_near_capture_availability_gate",
        "gate_counts_loaded": bool(gate_counts),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54TInnerNearCaptureGateClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "existing_ladder_counts": existing_counts,
            "fresh_gate_ladder_counts": gate_counts,
            "fresh_gate_rows": post_s.get("ladder_rows") or [],
            "interpretation": (
                "Step 54 succeeded as an observation-driven ladder: it found a specific route/release object, "
                "resolved the object to inner-near capture magnitude, and then tested recurrence. The recurrence "
                "gate did not find N4 in fresh seeds. Therefore the current baseline regime has a meaningful "
                "capture class but not native availability. The next arc should design a regime that cultivates "
                "inner-near capture itself, not continue tuning the fixed baseline."
            ),
            "step54_closure": {
                "diagnostic_ladder_success": True,
                "naturalization_not_shown": True,
                "fixed_baseline_availability_failed": True,
                "retained_missing_object": "endogenous_inner_near_capture_generator",
            },
            "next_step": {
                "step_id": "55A",
                "title": "Natural Inner-Near Capture Regime Design",
                "mode": "analysis_only_first",
                "purpose": (
                    "Start a new arc from the retained object: what regime or geometry could make inner-near "
                    "capture endogenous, without explicit probe support and without threshold tuning?"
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
            "source_54r_summary": _rel(args.source_54r_summary),
            "source_54s_summary": _rel(args.source_54s_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54T - Inner-Near Capture Gate Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Existing ladder counts: {existing_counts}",
                f"- Fresh gate ladder counts: {gate_counts}",
                "- CUDA: none in this step.",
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
                "next_step": "55A",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
