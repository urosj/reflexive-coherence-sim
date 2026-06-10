#!/usr/bin/env python3
"""P30 Step 55E: backtest the orientation boundary on fresh 54S rows."""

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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _audit_run  # noqa: E402


SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55D_SUMMARY = (
    ROOT
    / "outputs/p30/step55d-orientation-axis-boundary-classifier-v1"
    / "p30_step55d_orientation_axis_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55e-orientation-boundary-fresh-gate-backtest-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55e_orientation_boundary_fresh_gate_backtest_summary_v1.json"


INTRO = """\
Step 55E backtests the 55D orientation boundary on fresh 54S rows.

54S is useful here because it provides fresh fixed-seed rows that did not
reproduce inner-near capture. If the 55D orientation boundary is meaningful,
these rows should reject it. If they pass it anyway, the orientation boundary
is likely a window artifact rather than a capture-generating function.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backtest P30 Step 55 orientation boundary on fresh 54S rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55d-summary", type=Path, default=SOURCE_55D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55e_orientation_boundary_fresh_gate_backtest")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _label_by_seed(source_54s: dict[str, Any]) -> dict[int, dict[str, Any]]:
    labels = {}
    for row in (source_54s.get("post_result_classification") or {}).get("ladder_rows") or []:
        labels[int(row["seed"])] = {
            "flex_route_available": bool(row.get("flex_route_available")),
            "strict_domain_release": bool(row.get("strict_domain_release")),
            "ladder_rung": row.get("ladder_rung"),
            "inner_capture": bool(row.get("inner_capture")),
        }
    return labels


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54s = _load_json(args.source_54s_summary)
    source_55d = _load_json(args.source_55d_summary)
    post_d = source_55d.get("post_result_classification") or {}
    feature = str(post_d.get("candidate_feature") or "")
    threshold = float(post_d.get("candidate_threshold") or 0.0)
    labels = _label_by_seed(source_54s)
    runs = [
        run
        for run in source_54s.get("prepare_runs") or []
        if run.get("status") == "pass" and int(run["seed"]) in labels
    ]
    rows = []
    for run in sorted(runs, key=lambda item: int(item["seed"])):
        row = _audit_run(run, labels[int(run["seed"])], args)
        value = float(row["flat_orientation_features"].get(feature, 0.0))
        row["candidate_feature"] = feature
        row["candidate_value"] = value
        row["candidate_threshold"] = threshold
        row["candidate_pass"] = bool(value >= threshold)
        rows.append(row)
    false_passes = [row for row in rows if row["candidate_pass"] and not row["inner_capture"]]
    if rows and not false_passes:
        overall_class = "orientation_boundary_rejects_fresh_non_capture_gate"
        verdict = "step55e_orientation_boundary_rejects_fresh_non_capture_gate_non_promoting"
    elif false_passes:
        overall_class = "orientation_boundary_false_positive_on_fresh_gate"
        verdict = "step55e_orientation_boundary_false_positive_on_fresh_gate_non_promoting"
    else:
        overall_class = "orientation_boundary_backtest_incomplete"
        verdict = "step55e_orientation_boundary_backtest_incomplete_non_promoting"
    checks = {
        "source_55d_expected_boundary": post_d.get("overall_class")
        == "late_window_outward_j_turn_selects_inner_capture_candidate",
        "source_54s_completed": source_54s.get("phase_status") == "completed_inner_near_capture_availability_gate",
        "fresh_rows_loaded": len(rows) == 3,
        "candidate_feature_backtested": bool(feature) and threshold > 0.0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55EOrientationBoundaryFreshGateBacktestSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate_feature": feature,
            "candidate_threshold": threshold,
            "fresh_orientation_rows": rows,
            "false_pass_seeds": [int(row["seed"]) for row in false_passes],
            "interpretation": (
                "The fresh 54S gate is a negative-control backtest for the 55D orientation boundary. Passing this "
                "backtest does not prove naturalization; it only says the orientation feature is not immediately "
                "invalidated by fresh non-capture rows."
            ),
            "next_step": {
                "step_id": "55F",
                "title": "Orientation Boundary Evidence Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Combine existing positive rows and fresh negative rows to decide whether orientation is a "
                    "usable generator-boundary candidate or still only a diagnostic marker."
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
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55d_summary": _rel(args.source_55d_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_orientation_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55E - Orientation Boundary Fresh-Gate Backtest",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- False pass seeds: {[int(row['seed']) for row in false_passes]}",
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
                "candidate_feature": feature,
                "false_pass_seeds": [int(row["seed"]) for row in false_passes],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
