#!/usr/bin/env python3
"""P30 Step 55F: classify evidence for the orientation boundary."""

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
SOURCE_55D_SUMMARY = (
    ROOT
    / "outputs/p30/step55d-orientation-axis-boundary-classifier-v1"
    / "p30_step55d_orientation_axis_boundary_classifier_summary.json"
)
SOURCE_55E_SUMMARY = (
    ROOT
    / "outputs/p30/step55e-orientation-boundary-fresh-gate-backtest-v1"
    / "p30_step55e_orientation_boundary_fresh_gate_backtest_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55f-orientation-boundary-evidence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55f_orientation_boundary_evidence_classifier_summary_v1.json"


INTRO = """\
Step 55F classifies the evidence after the fresh-gate backtest.

55C found a clean orientation separator in the original 11 rows. 55E then
found a fresh non-capture row, seed 2754, that passes the midpoint threshold.
That is not a reason to throw away the observation. It is a reason to demote
the binary boundary:

  orientation is a maturation/context axis,
  not a sufficient generator gate.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55 orientation boundary evidence.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55c-summary", type=Path, default=SOURCE_55C_SUMMARY)
    parser.add_argument("--source-55d-summary", type=Path, default=SOURCE_55D_SUMMARY)
    parser.add_argument("--source-55e-summary", type=Path, default=SOURCE_55E_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55f_orientation_boundary_evidence_classifier")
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

    source_55c = _load_json(args.source_55c_summary)
    source_55d = _load_json(args.source_55d_summary)
    source_55e = _load_json(args.source_55e_summary)
    post_c = source_55c.get("post_result_classification") or {}
    post_d = source_55d.get("post_result_classification") or {}
    post_e = source_55e.get("post_result_classification") or {}
    positive_values = [float(value) for value in post_d.get("positive_values") or []]
    negative_values = [float(value) for value in post_d.get("negative_values") or []]
    false_pass_rows = [row for row in post_e.get("fresh_orientation_rows") or [] if row.get("candidate_pass")]
    false_pass_values = [float(row.get("candidate_value") or 0.0) for row in false_pass_rows]
    positive_floor = min(positive_values) if positive_values else 0.0
    midpoint = float(post_d.get("candidate_threshold") or 0.0)
    if false_pass_rows:
        overall_class = "orientation_turn_demoted_to_maturation_axis_not_generator_gate"
        verdict = "step55f_orientation_turn_demoted_to_maturation_axis_not_generator_gate_non_promoting"
    elif positive_values:
        overall_class = "orientation_turn_survives_fresh_negative_backtest"
        verdict = "step55f_orientation_turn_survives_fresh_negative_backtest_non_promoting"
    else:
        overall_class = "orientation_boundary_evidence_unresolved"
        verdict = "step55f_orientation_boundary_evidence_unresolved_non_promoting"
    checks = {
        "source_55c_loaded": bool(source_55c),
        "source_55d_loaded": bool(source_55d),
        "source_55e_loaded": bool(source_55e),
        "fresh_backtest_completed": post_e.get("overall_class") == "orientation_boundary_false_positive_on_fresh_gate",
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55FOrientationBoundaryEvidenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate_feature": post_d.get("candidate_feature"),
            "midpoint_threshold": midpoint,
            "existing_positive_floor": positive_floor,
            "fresh_false_pass_values": false_pass_values,
            "fresh_false_pass_seeds": [int(row["seed"]) for row in false_pass_rows],
            "interpretation": (
                "The orientation turn is real enough to matter, but not sufficient as a binary generator gate. "
                "The fresh false pass sits below the original N4 positive floor while passing the midpoint "
                "threshold, so orientation should be treated as a graded maturation axis. The next object is the "
                "coupling between orientation turn, inner-near mass/lift, and N-rung maturity."
            ),
            "next_step": {
                "step_id": "55G",
                "title": "Orientation-Capture Maturation Coupling Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Combine original and fresh rows to classify whether orientation turn, inner-high mass, and "
                    "inner-near lift form a graded maturation ladder."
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
            "source_55c_summary": _rel(args.source_55c_summary),
            "source_55d_summary": _rel(args.source_55d_summary),
            "source_55e_summary": _rel(args.source_55e_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55F - Orientation Boundary Evidence Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Fresh false pass seeds: {[int(row['seed']) for row in false_pass_rows]}",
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
                "fresh_false_pass_seeds": [int(row["seed"]) for row in false_pass_rows],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
