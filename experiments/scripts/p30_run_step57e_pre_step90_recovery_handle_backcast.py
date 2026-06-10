#!/usr/bin/env python3
"""P30 Step 57E: search the historical contrast for a pre-step90 handle."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from statistics import mean
from typing import Any, Callable

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_57D_SUMMARY = (
    ROOT
    / "outputs/p30/step57d-recovery-axis-decomposition-v1"
    / "p30_step57d_recovery_axis_decomposition_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57e-pre-step90-recovery-handle-backcast-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57e_pre_step90_recovery_handle_backcast_summary_v1.json"


INTRO = """\
Step 57E asks whether the integrated historical contrast has an earlier handle.

57D found that the 52E-positive/52J-negative difference is not support area or
raw outward J at step90. It is a material-floor plus post90 turning relation.
The next bounded question is whether that relation has any pre-step90 handle
inside the same historical contrast.

This does not contradict Step 56K. 56K asked for a general pre90 precursor
across the full 55M surface and found none. 57E asks a smaller integration
question:

  within the fixed Step 52 historical contrast,
  did any pre90 material or local phase feature already separate
  the rows that later became post90 recovery positives?

Any positive here is therefore a small-slice generator-handle candidate only.
It must later be reconciled with the broader 56K negative result.
"""


PRE90_STEPS = [70, 80, 85]
AT90_STEPS = [90]
FEATURE_BASES = [
    "inner_high_mass",
    "inner_high_density",
    "inner_high_positive_fraction",
    "j_outward_mean",
    "j_outward_high_weighted_mean",
    "j_outward_positive_fraction",
    "j_outward_high_positive_fraction",
    "j_mag_high_weighted_mean",
    "grad_outward_mean",
    "grad_outward_high_weighted_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backcast P30 Step 57E pre-step90 handles in the historical contrast.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57d-summary", type=Path, default=SOURCE_57D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57e_pre_step90_recovery_handle_backcast")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _flatten(row: dict[str, Any]) -> dict[str, float]:
    trajectory = {int(item["step"]): item for item in row.get("trajectory") or []}
    out: dict[str, float] = {}
    for step in PRE90_STEPS + AT90_STEPS:
        if step not in trajectory:
            continue
        for key in FEATURE_BASES:
            if key in trajectory[step]:
                out[f"step{step}__{key}"] = float(trajectory[step][key])
    for a, b in [(70, 80), (80, 85), (70, 85), (85, 90), (70, 90), (80, 90)]:
        if a not in trajectory or b not in trajectory:
            continue
        for key in FEATURE_BASES:
            if key in trajectory[a] and key in trajectory[b]:
                out[f"delta_{a}_{b}__{key}"] = float(trajectory[b][key] - trajectory[a][key])
    return out


def _rank(rows: list[dict[str, Any]], allowed: Callable[[str], bool]) -> list[dict[str, Any]]:
    pos = [row for row in rows if row["post90_material_recovery_pass"]]
    neg = [row for row in rows if not row["post90_material_recovery_pass"]]
    if not pos or not neg:
        return []
    keys = sorted(k for k in rows[0]["features"] if allowed(k))
    ranked = []
    for key in keys:
        pos_vals = [float(row["features"][key]) for row in pos]
        neg_vals = [float(row["features"][key]) for row in neg]
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        pooled = (float(np.std(pos_vals)) + float(np.std(neg_vals)) + 1e-12) / 2.0
        ranked.append(
            {
                "feature": key,
                "positive_mean": float(mean(pos_vals)),
                "negative_mean": float(mean(neg_vals)),
                "effect_size_rough": float(abs(mean(pos_vals) - mean(neg_vals)) / pooled),
                "perfect_separation": perfect,
                "positive_values": pos_vals,
                "negative_values": neg_vals,
            }
        )
    return sorted(ranked, key=lambda item: (item["perfect_separation"] is None, -float(item["effect_size_rough"])))


def _is_pre90(key: str) -> bool:
    return "step90" not in key and "_85_90" not in key and "_70_90" not in key and "_80_90" not in key


def _material_handle(row: dict[str, Any]) -> bool:
    return "inner_high_mass" in row["feature"] or "inner_high_density" in row["feature"]


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57d = _load_json(args.source_57d_summary)
    p57d = source_57d.get("post_result_classification") or {}
    source_rows = p57d.get("recovery_axis_rows") or []
    rows = []
    for row in source_rows:
        rows.append(
            {
                "row_id": row.get("row_id"),
                "load_id": row.get("load_id"),
                "row_family": row.get("row_family"),
                "row_role": row.get("row_role"),
                "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
                "phase_class": row.get("phase_class"),
                "features": _flatten(row),
            }
        )
    pre90_ranked = _rank(rows, _is_pre90)
    at90_ranked = _rank(rows, lambda key: True)
    pre90_perfect = [row for row in pre90_ranked if row["perfect_separation"]]
    at90_perfect = [row for row in at90_ranked if row["perfect_separation"]]
    pre90_material_perfect = [row for row in pre90_perfect if _material_handle(row)]
    if pre90_material_perfect:
        overall_class = "small_slice_pre90_material_growth_handle_for_historical_recovery_axis"
        verdict = "step57e_small_slice_pre90_material_growth_handle_for_historical_recovery_axis_non_promoting"
        next_title = "Local Handle Versus General Precursor Reconciliation"
        next_purpose = (
            "Reconcile the Step 52 small-slice pre90 material handle with the broader Step 56K no-precursor result."
        )
    elif pre90_perfect:
        overall_class = "small_slice_pre90_nonmaterial_handle_for_historical_recovery_axis"
        verdict = "step57e_small_slice_pre90_nonmaterial_handle_for_historical_recovery_axis_non_promoting"
        next_title = "Local Handle Versus General Precursor Reconciliation"
        next_purpose = "Reconcile the local pre90 handle with the broader 56K negative result."
    elif at90_perfect:
        overall_class = "historical_recovery_axis_visible_only_at90_in_small_slice"
        verdict = "step57e_historical_recovery_axis_visible_only_at90_in_small_slice_non_promoting"
        next_title = "At90 Boundary Interrogation"
        next_purpose = "No pre90 handle exists in the historical contrast; use at90 boundary design only."
    else:
        overall_class = "historical_recovery_axis_has_no_local_pre90_handle"
        verdict = "step57e_historical_recovery_axis_has_no_local_pre90_handle_non_promoting"
        next_title = "Step90 Boundary Interrogation"
        next_purpose = "The historical contrast provides positives but no earlier handle."

    checks = {
        "source_57d_expected_class": p57d.get("overall_class")
        == "material_floor_plus_post90_turning_separates_recovery_axis_not_area",
        "three_rows_loaded": len(rows) == 3,
        "small_slice_marked": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57EPreStep90RecoveryHandleBackcastSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "handle_rows": rows,
            "pre90_top_features": pre90_ranked[:16],
            "pre90_perfect_features": pre90_perfect[:16],
            "pre90_material_perfect_features": pre90_material_perfect[:16],
            "at90_top_features": at90_ranked[:16],
            "at90_perfect_features": at90_perfect[:16],
            "evidence_limits": {
                "small_slice": True,
                "positive_count": sum(1 for row in rows if row["post90_material_recovery_pass"]),
                "negative_count": sum(1 for row in rows if not row["post90_material_recovery_pass"]),
                "must_reconcile_with_step56k": True,
            },
            "interpretation": (
                "57E finds whether the historical Step 52 contrast has an earlier local handle. A positive result "
                "is useful only as bounded integration evidence: it may explain why 52E carried the recovery object, "
                "but it cannot override the broader 56K result without a reconciliation step."
            ),
            "next_step": {
                "step_id": "57F",
                "title": next_title,
                "mode": "analysis_only",
                "purpose": next_purpose,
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
            "source_57d_summary": _rel(args.source_57d_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_handle_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57E - Pre-Step90 Recovery Handle Backcast",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Pre90 perfect features: {len(pre90_perfect)}",
                f"- Pre90 material perfect features: {len(pre90_material_perfect)}",
                "- Evidence limit: small Step 52 slice only.",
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
                "pre90_perfect_count": len(pre90_perfect),
                "pre90_material_perfect_count": len(pre90_material_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
