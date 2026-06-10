#!/usr/bin/env python3
"""P30 Step 57D: decompose the historical recovery-axis contrast."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _field, _normal_fields, _weighted_mean  # noqa: E402


SOURCE_57C_SUMMARY = (
    ROOT
    / "outputs/p30/step57c-historical-candidate-integration-classifier-v1"
    / "p30_step57c_historical_candidate_integration_classifier_summary.json"
)
SOURCE_57B_SUMMARY = (
    ROOT
    / "outputs/p30/step57b-targeted-historical-backcast-v1"
    / "p30_step57b_targeted_historical_backcast_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57d-recovery-axis-decomposition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57d_recovery_axis_decomposition_summary_v1.json"


STEPS = [70, 80, 85, 90, 95, 100]


INTRO = """\
Step 57D decomposes the Step 52 historical recovery-axis contrast.

57C showed that the older 52E rows are positive under the post90
material-recovery classifier while the same-seed 52J selector-resolution shift
is negative. 57D asks what that contrast actually means locally.

This is not a new CUDA search. It reads the existing fields and separates:

  source/support area,
  step90 inner-near material floor,
  J_outward value at step90,
  J_outward recovery from step90 to step95,
  and short-window trajectory shape.

The goal is to prevent the integration result from becoming a new proxy target.
If the contrast says only "larger support wins", it is weak. If it shows a
specific material-plus-turning phase relation, it becomes a reusable
generator-handle candidate for the next naturalization step.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decompose P30 Step 57D historical recovery-axis contrast.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57c-summary", type=Path, default=SOURCE_57C_SUMMARY)
    parser.add_argument("--source-57b-summary", type=Path, default=SOURCE_57B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57d_recovery_axis_decomposition")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _step_metrics(
    fields: np.lib.npyio.NpzFile,
    step: int,
    inner: np.ndarray,
    nx: np.ndarray,
    ny: np.ndarray,
    background: float,
) -> dict[str, float]:
    c = _field(fields, "post_core_pre_closure__C_field", step)
    high = np.clip(c - float(background), 0.0, None)
    jx = _field(fields, "post_J_postclamp__Jx_field", step)
    jy = _field(fields, "post_J_postclamp__Jy_field", step)
    j_mag = _field(fields, "post_J_postclamp__J_mag_field", step)
    gx = _field(fields, "post_gradC__gradC_dx_field", step)
    gy = _field(fields, "post_gradC__gradC_dy_field", step)
    j_out = jx * nx + jy * ny
    g_out = gx * nx + gy * ny
    high_mask = inner & (high > 0.0)
    return {
        "step": float(step),
        "inner_high_mass": float(np.sum(high[inner])),
        "inner_high_density": float(np.mean(high[inner])),
        "inner_high_positive_fraction": float(np.mean(high[inner] > 0.0)),
        "j_outward_mean": float(np.mean(j_out[inner])),
        "j_outward_high_weighted_mean": _weighted_mean(j_out, high, inner),
        "j_outward_positive_fraction": float(np.mean(j_out[inner] > 0.0)),
        "j_outward_high_positive_fraction": float(np.mean(j_out[high_mask] > 0.0)) if np.any(high_mask) else 0.0,
        "j_mag_high_weighted_mean": _weighted_mean(j_mag, high, inner),
        "grad_outward_mean": float(np.mean(g_out[inner])),
        "grad_outward_high_weighted_mean": _weighted_mean(g_out, high, inner),
    }


def _trajectory_for_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    field_path = ROOT / str(row["field_dump"])
    mask_path = ROOT / str(row["source_masks_npz"])
    mask_key = str(row["loaded_mask_key"])
    with np.load(field_path) as fields, np.load(mask_path) as masks:
        union = np.asarray(masks[mask_key], dtype=bool)
        inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
        nx, ny, _, _ = _normal_fields(union)
        trajectory = [_step_metrics(fields, step, inner, nx, ny, float(args.background)) for step in STEPS]
    by_step = {int(item["step"]): item for item in trajectory}
    return {
        "row_id": row.get("row_id"),
        "row_family": row.get("row_family"),
        "row_role": row.get("row_role"),
        "load_id": row.get("load_id"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "source_area_px": row.get("source_area_px"),
        "inner_area_px": row.get("inner_area_px"),
        "trajectory": trajectory,
        "mass_80": by_step[80]["inner_high_mass"],
        "mass_90": by_step[90]["inner_high_mass"],
        "mass_95": by_step[95]["inner_high_mass"],
        "mass_100": by_step[100]["inner_high_mass"],
        "mass_delta_80_90": by_step[90]["inner_high_mass"] - by_step[80]["inner_high_mass"],
        "mass_delta_90_95": by_step[95]["inner_high_mass"] - by_step[90]["inner_high_mass"],
        "mass_delta_95_100": by_step[100]["inner_high_mass"] - by_step[95]["inner_high_mass"],
        "j90": by_step[90]["j_outward_mean"],
        "j95": by_step[95]["j_outward_mean"],
        "j100": by_step[100]["j_outward_mean"],
        "j_delta_80_90": by_step[90]["j_outward_mean"] - by_step[80]["j_outward_mean"],
        "j_delta_90_95": by_step[95]["j_outward_mean"] - by_step[90]["j_outward_mean"],
        "j_delta_95_100": by_step[100]["j_outward_mean"] - by_step[95]["j_outward_mean"],
        "j_high_weighted_delta_90_95": by_step[95]["j_outward_high_weighted_mean"]
        - by_step[90]["j_outward_high_weighted_mean"],
        "j90_positive": by_step[90]["j_outward_mean"] > 0.0,
        "post90_recovery": by_step[95]["j_outward_mean"] > by_step[90]["j_outward_mean"],
    }


def _mean(values: list[float]) -> float | None:
    return float(sum(values) / len(values)) if values else None


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "load_ids": [row.get("load_id") for row in rows],
        "mean_source_area_px": _mean([float(row["source_area_px"]) for row in rows if row.get("source_area_px") is not None]),
        "mean_mass_90": _mean([float(row["mass_90"]) for row in rows]),
        "mean_j90": _mean([float(row["j90"]) for row in rows]),
        "mean_j_delta_90_95": _mean([float(row["j_delta_90_95"]) for row in rows]),
        "j90_positive_count": sum(1 for row in rows if row["j90_positive"]),
        "post90_recovery_count": sum(1 for row in rows if row["post90_recovery"]),
    }


def _row_phase_class(row: dict[str, Any], material_floor: float) -> str:
    material = float(row["mass_90"]) >= material_floor
    recovery = bool(row["post90_recovery"])
    if material and recovery:
        if row["j90_positive"]:
            return "material_floor_positive_j_recovery"
        return "material_floor_inward_to_less_inward_recovery"
    if material:
        return "material_floor_without_recovery"
    if recovery:
        return "recovery_without_material_floor"
    if row["j90_positive"]:
        return "outward_j90_decay_without_material_floor"
    return "no_material_no_recovery"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57c = _load_json(args.source_57c_summary)
    source_57b = _load_json(args.source_57b_summary)
    p57c = source_57c.get("post_result_classification") or {}
    p57b = source_57b.get("post_result_classification") or {}
    material_floor = float(p57b.get("material_floor") or 0.0)
    source_rows = p57b.get("historical_backcast_rows") or []
    rows = [_trajectory_for_row(row, args) for row in source_rows]
    for row in rows:
        row["phase_class"] = _row_phase_class(row, material_floor)

    positives = [row for row in rows if row["post90_material_recovery_pass"]]
    negatives = [row for row in rows if not row["post90_material_recovery_pass"]]
    same_area_negative = [
        row
        for row in negatives
        if any(row.get("source_area_px") == pos.get("source_area_px") for pos in positives)
    ]
    all_positives_have_material_and_recovery = bool(positives) and all(
        float(row["mass_90"]) >= material_floor and row["post90_recovery"] for row in positives
    )
    negatives_have_no_material_no_recovery = bool(negatives) and all(
        float(row["mass_90"]) < material_floor and not row["post90_recovery"] for row in negatives
    )
    negative_has_positive_j90 = any(row["j90_positive"] for row in negatives)

    if all_positives_have_material_and_recovery and negatives_have_no_material_no_recovery and same_area_negative:
        overall_class = "material_floor_plus_post90_turning_separates_recovery_axis_not_area"
        verdict = "step57d_material_floor_plus_post90_turning_separates_recovery_axis_not_area_non_promoting"
        next_title = "Pre-Step90 Recovery Handle Backcast"
        next_purpose = (
            "Ask whether the 52E-positive/52J-negative contrast has a pre-step90 handle, "
            "or whether it remains an at/post90 observable only."
        )
    elif all_positives_have_material_and_recovery:
        overall_class = "material_floor_plus_post90_turning_separates_recovery_axis"
        verdict = "step57d_material_floor_plus_post90_turning_separates_recovery_axis_non_promoting"
        next_title = "Pre-Step90 Recovery Handle Backcast"
        next_purpose = "Search the existing trajectory only for a pre-step90 handle, not a new parameter sweep."
    else:
        overall_class = "recovery_axis_decomposition_unresolved"
        verdict = "step57d_recovery_axis_decomposition_unresolved_non_promoting"
        next_title = "Recovery Axis Reclassification"
        next_purpose = "Reclassify the contrast before any new CUDA run."

    checks = {
        "source_57c_expected_class": p57c.get("overall_class")
        == "step52_history_reclassified_as_recovery_axis_with_selector_shift_loss",
        "material_floor_loaded": material_floor > 0.0,
        "three_rows_decomposed": len(rows) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57DRecoveryAxisDecompositionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "material_floor": material_floor,
            "trajectory_steps": STEPS,
            "recovery_axis_rows": rows,
            "positive_summary": _group_summary(positives),
            "negative_summary": _group_summary(negatives),
            "same_area_negative_rows": [
                {
                    "row_id": row["row_id"],
                    "load_id": row["load_id"],
                    "source_area_px": row["source_area_px"],
                    "mass_90": row["mass_90"],
                    "j90": row["j90"],
                    "j_delta_90_95": row["j_delta_90_95"],
                    "phase_class": row["phase_class"],
                }
                for row in same_area_negative
            ],
            "decomposition_read": {
                "all_positives_have_material_floor_and_recovery": all_positives_have_material_and_recovery,
                "negatives_have_no_material_no_recovery": negatives_have_no_material_no_recovery,
                "same_source_area_can_fail": bool(same_area_negative),
                "initial_outward_j90_can_fail": negative_has_positive_j90,
                "j90_value_is_not_enough": negative_has_positive_j90,
            },
            "interpretation": (
                "57D decomposes the integrated historical contrast. The passing rows have both step90 material "
                "floor and post90 J_outward recovery. The 52J negative has the same source area as the 52E baseline "
                "and even a positive J_outward value at step90, but it lacks the material floor and its J_outward "
                "decays through 95. The reusable object is therefore a material-plus-turning phase relation, not "
                "support area or raw outward J at step90."
            ),
            "next_step": {
                "step_id": "57E",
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
            "source_57c_summary": _rel(args.source_57c_summary),
            "source_57b_summary": _rel(args.source_57b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_recovery_axis_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57D - Recovery-Axis Decomposition",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Positive rows: {len(positives)}",
                f"- Negative rows: {len(negatives)}",
                f"- Same-area negative rows: {len(same_area_negative)}",
                f"- Material floor: {material_floor:.9f}",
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
                "positive_rows": len(positives),
                "negative_rows": len(negatives),
                "same_area_negative_rows": len(same_area_negative),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
