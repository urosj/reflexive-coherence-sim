#!/usr/bin/env python3
"""P30 Step 58G: audit spatial synchronized co-arrival in existing fields."""

from __future__ import annotations

import argparse
from statistics import mean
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


SOURCE_58F_SUMMARY = (
    ROOT
    / "outputs/p30/step58f-synchronized-coarrival-minimal-test-design-v1"
    / "p30_step58f_synchronized_coarrival_minimal_test_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58g-spatial-synchronized-coarrival-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58g_spatial_synchronized_coarrival_audit_summary_v1.json"


INTRO = """\
Step 58G runs the minimal spatial synchronized co-arrival audit defined by
58F.

The audit deliberately avoids another parameter search. It does not tune the
58A scalar thresholds. It asks whether the retained Step 58 object has spatial
content:

  when material and non-collapsing J_outward co-arrive temporally,
  do they also meet in the same local support band?

The fixed cohort contains the surplus positive, the two edge positives, the
material-ready/turning-collapse near miss, turning-without-material controls,
partial-material controls, and subthreshold controls. A reusable robustness
condition would be stronger if positive references share a spatial co-arrival
signature that controls do not.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 58G spatial synchronized co-arrival.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58f-summary", type=Path, default=SOURCE_58F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58g_spatial_synchronized_coarrival_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): idx for idx, step in enumerate(np.asarray(steps).tolist())}


def _field(fields: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    step_index = _index_by_step(fields[f"{key}__steps"])
    return np.asarray(fields[key][step_index[int(step)]], dtype=np.float32)


def _dilate_mask(mask: np.ndarray, radius: int) -> np.ndarray:
    source = np.asarray(mask, dtype=bool)
    out = np.zeros_like(source, dtype=bool)
    height, width = source.shape
    r = int(radius)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy > r * r:
                continue
            src_y0 = max(0, -dy)
            src_y1 = height - max(0, dy)
            dst_y0 = max(0, dy)
            dst_y1 = height - max(0, -dy)
            src_x0 = max(0, -dx)
            src_x1 = width - max(0, dx)
            dst_x0 = max(0, dx)
            dst_x1 = width - max(0, -dx)
            out[dst_y0:dst_y1, dst_x0:dst_x1] |= source[src_y0:src_y1, src_x0:src_x1]
    return out


def _normal_fields(union: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    yy, xx = np.indices(union.shape)
    coords = np.argwhere(union)
    cy, cx = coords.mean(axis=0)
    nx = xx.astype(np.float32) - float(cx)
    ny = yy.astype(np.float32) - float(cy)
    norm = np.sqrt(nx * nx + ny * ny) + 1e-12
    return nx / norm, ny / norm


def _weighted_mean(values: np.ndarray, weights: np.ndarray, mask: np.ndarray) -> float:
    w = np.asarray(weights[mask], dtype=np.float64)
    v = np.asarray(values[mask], dtype=np.float64)
    denom = float(np.sum(w)) + 1e-12
    return float(np.sum(v * w) / denom)


def _mass_fraction(weights: np.ndarray, numerator_mask: np.ndarray, denominator_mask: np.ndarray) -> float:
    denom = float(np.sum(weights[denominator_mask])) + 1e-12
    return float(np.sum(weights[numerator_mask & denominator_mask]) / denom)


def _mean(values: list[float]) -> float | None:
    return float(mean(values)) if values else None


def _row_metrics(row: dict[str, Any], *, background: float, inner_radius: int) -> dict[str, Any]:
    field_path = ROOT / str(row["field_dump"])
    masks_path = ROOT / str(row["source_masks_npz"])
    if not field_path.exists() or not masks_path.exists() or not row.get("loaded_mask_key"):
        return {
            **row,
            "audit_status": "missing_field_or_mask",
            "metrics": {},
        }

    with np.load(masks_path) as masks:
        mask_key = str(row["loaded_mask_key"])
        if mask_key not in masks.files:
            return {
                **row,
                "audit_status": "missing_loaded_mask_key",
                "metrics": {},
            }
        union = np.asarray(masks[mask_key], dtype=bool)
    band = _dilate_mask(union, int(inner_radius)) & ~union
    nx, ny = _normal_fields(union)

    with np.load(field_path) as fields:
        c85 = _field(fields, "post_core_pre_closure__C_field", 85)
        c90 = _field(fields, "post_core_pre_closure__C_field", 90)
        jx85 = _field(fields, "post_J_postclamp__Jx_field", 85)
        jy85 = _field(fields, "post_J_postclamp__Jy_field", 85)
        jx90 = _field(fields, "post_J_postclamp__Jx_field", 90)
        jy90 = _field(fields, "post_J_postclamp__Jy_field", 90)

    high85 = np.clip(c85 - float(background), 0.0, None)
    high90 = np.clip(c90 - float(background), 0.0, None)
    j85 = jx85 * nx + jy85 * ny
    j90 = jx90 * nx + jy90 * ny
    dj = j90 - j85
    high85_mask = band & (high85 > 0.0)
    high90_mask = band & (high90 > 0.0)
    dj_positive = dj > 0.0
    j90_outward = j90 > 0.0
    metrics = {
        "band_cells": int(np.count_nonzero(band)),
        "mass85": float(np.sum(high85[band])),
        "mass90": float(np.sum(high90[band])),
        "mass_delta_85_90": float(np.sum(high90[band]) - np.sum(high85[band])),
        "j85_high85_weighted": _weighted_mean(j85, high85, band),
        "j90_high85_weighted": _weighted_mean(j90, high85, band),
        "dj_high85_weighted": _weighted_mean(dj, high85, band),
        "dj_high90_weighted": _weighted_mean(dj, high90, band),
        "dj_mean": float(np.mean(dj[band])),
        "dj_positive_fraction": float(np.mean(dj[band] > 0.0)),
        "dj_positive_fraction_high85_cells": float(np.mean(dj[high85_mask] > 0.0)) if np.any(high85_mask) else 0.0,
        "dj_positive_fraction_high90_cells": float(np.mean(dj[high90_mask] > 0.0)) if np.any(high90_mask) else 0.0,
        "noncollapse_mass_fraction85": _mass_fraction(high85, dj_positive, band),
        "noncollapse_mass_fraction90": _mass_fraction(high90, dj_positive, band),
        "outward_j90_mass_fraction85": _mass_fraction(high85, j90_outward, band),
        "outward_j90_mass_fraction90": _mass_fraction(high90, j90_outward, band),
        "positive_dj_mass85": float(np.sum(high85[band] * np.clip(dj[band], 0.0, None))),
        "positive_dj_mass90": float(np.sum(high90[band] * np.clip(dj[band], 0.0, None))),
    }
    metrics["spatial_coarrival_score85"] = metrics["positive_dj_mass85"] / (metrics["mass85"] + 1e-12)
    metrics["spatial_coarrival_score90"] = metrics["positive_dj_mass90"] / (metrics["mass90"] + 1e-12)
    return {
        **row,
        "audit_status": "pass",
        "metrics": metrics,
    }


def _role_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    roles = sorted({str(row.get("role")) for row in rows})
    metric_keys = sorted(set().union(*[(row.get("metrics") or {}).keys() for row in rows]))
    out: dict[str, Any] = {}
    for role in roles:
        role_rows = [row for row in rows if row.get("role") == role]
        out[role] = {
            "row_count": len(role_rows),
            "row_ids": [row["row_id"] for row in role_rows],
            "audit_pass_count": sum(1 for row in role_rows if row.get("audit_status") == "pass"),
            "metric_means": {
                key: _mean([float(row["metrics"][key]) for row in role_rows if key in row.get("metrics", {})])
                for key in metric_keys
            },
        }
    return out


def _separation(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pass_rows = [row for row in rows if row.get("audit_status") == "pass"]
    positives = [row for row in pass_rows if row.get("role") in {"surplus_positive_reference", "edge_positive_reference"}]
    controls = [row for row in pass_rows if row not in positives]
    surplus = [row for row in pass_rows if row.get("role") == "surplus_positive_reference"]
    non_surplus = [row for row in pass_rows if row.get("role") != "surplus_positive_reference"]
    if not positives or not controls or not surplus:
        return []
    metric_keys = sorted(set().union(*[(row.get("metrics") or {}).keys() for row in pass_rows]))
    out: list[dict[str, Any]] = []
    for key in metric_keys:
        pos_vals = [float(row["metrics"][key]) for row in positives if key in row.get("metrics", {})]
        ctl_vals = [float(row["metrics"][key]) for row in controls if key in row.get("metrics", {})]
        surplus_vals = [float(row["metrics"][key]) for row in surplus if key in row.get("metrics", {})]
        non_surplus_vals = [float(row["metrics"][key]) for row in non_surplus if key in row.get("metrics", {})]
        if len(pos_vals) != len(positives) or len(ctl_vals) != len(controls):
            continue
        positive_reference_perfect = None
        if min(pos_vals) > max(ctl_vals):
            positive_reference_perfect = "positive_gt_control"
        elif max(pos_vals) < min(ctl_vals):
            positive_reference_perfect = "positive_lt_control"
        surplus_unique = None
        if surplus_vals and len(non_surplus_vals) == len(non_surplus):
            if min(surplus_vals) > max(non_surplus_vals):
                surplus_unique = "surplus_gt_non_surplus"
            elif max(surplus_vals) < min(non_surplus_vals):
                surplus_unique = "surplus_lt_non_surplus"
        pooled = (float(np.std(pos_vals)) + float(np.std(ctl_vals)) + 1e-12) / 2.0
        out.append(
            {
                "metric": key,
                "positive_reference_mean": _mean(pos_vals),
                "control_mean": _mean(ctl_vals),
                "positive_minus_control": float(mean(pos_vals) - mean(ctl_vals)),
                "rough_effect_size": float((mean(pos_vals) - mean(ctl_vals)) / pooled),
                "positive_reference_perfect": positive_reference_perfect,
                "surplus_unique": surplus_unique,
                "surplus_value": surplus_vals[0] if surplus_vals else None,
                "control_min": float(min(ctl_vals)),
                "control_max": float(max(ctl_vals)),
                "positive_min": float(min(pos_vals)),
                "positive_max": float(max(pos_vals)),
            }
        )
    out.sort(
        key=lambda item: (
            item["positive_reference_perfect"] is not None,
            item["surplus_unique"] is not None,
            abs(float(item["rough_effect_size"])),
        ),
        reverse=True,
    )
    return out


def _spatial_metrics() -> set[str]:
    return {
        "dj_high85_weighted",
        "dj_high90_weighted",
        "dj_positive_fraction",
        "dj_positive_fraction_high85_cells",
        "dj_positive_fraction_high90_cells",
        "noncollapse_mass_fraction85",
        "noncollapse_mass_fraction90",
        "outward_j90_mass_fraction85",
        "outward_j90_mass_fraction90",
        "positive_dj_mass85",
        "positive_dj_mass90",
        "spatial_coarrival_score85",
        "spatial_coarrival_score90",
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58f = _load_json(args.source_58f_summary)
    p58f = source_58f.get("post_result_classification") or {}
    cohort = p58f.get("cohort_rows") or []
    audited_rows = [
        _row_metrics(row, background=float(args.background), inner_radius=int(args.inner_radius))
        for row in cohort
    ]
    role_summary = _role_summary(audited_rows)
    separation = _separation(audited_rows)
    spatial_separators = [
        row
        for row in separation
        if row["metric"] in _spatial_metrics() and row["positive_reference_perfect"] is not None
    ]
    surplus_unique_spatial = [
        row
        for row in separation
        if row["metric"] in _spatial_metrics() and row["surplus_unique"] is not None
    ]
    if spatial_separators:
        overall_class = "spatial_coarrival_selects_positive_references"
        verdict = "step58g_spatial_coarrival_selects_positive_references_non_promoting"
        next_purpose = (
            "Use the separating spatial co-arrival metrics to define a bounded generator question, "
            "without tuning scalar thresholds."
        )
    elif surplus_unique_spatial:
        overall_class = "spatial_coarrival_separates_surplus_reference_only"
        verdict = "step58g_spatial_coarrival_separates_surplus_reference_only_non_promoting"
        next_purpose = (
            "Treat the surplus row as a fragile spatial candidate and classify whether it is reusable "
            "before any CUDA validation."
        )
    else:
        overall_class = "scalar_coarrival_without_spatial_discriminant"
        verdict = "step58g_scalar_coarrival_without_spatial_discriminant_non_promoting"
        next_purpose = (
            "Reclassify synchronized co-arrival as temporal/scalar-only in this surface; do not design "
            "a spatial generator from it."
        )

    checks = {
        "source_58f_expected_class": p58f.get("overall_class") == "minimal_spatial_coarrival_test_ready",
        "seventeen_rows_loaded": len(audited_rows) == 17,
        "all_rows_audited": all(row.get("audit_status") == "pass" for row in audited_rows),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58GSpatialSynchronizedCoarrivalAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "audited_rows": audited_rows,
            "role_summary": role_summary,
            "separation": separation[:12],
            "spatial_separators": spatial_separators,
            "surplus_unique_spatial": surplus_unique_spatial,
            "interpretation": (
                "58G tests whether the synchronized co-arrival object has spatial content in the existing "
                "field rows. The result should govern the next move: if positive references separate spatially, "
                "we can ask for a condition generator; if only the surplus row separates, the candidate remains "
                "fragile; if neither separates, the object is temporal/scalar on this surface."
            ),
            "next_step": {
                "step_id": "58H",
                "title": "Co-Arrival Generator Reclassification",
                "mode": "analysis_first",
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
            "source_58f_summary": _rel(args.source_58f_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_spatial_rows.jsonl", audited_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58G - Spatial Synchronized Co-Arrival Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Spatial positive-reference separators: {len(spatial_separators)}",
                f"- Surplus-only spatial separators: {len(surplus_unique_spatial)}",
                "- CUDA: none; analysis-only over existing field dumps.",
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
                "spatial_separators": len(spatial_separators),
                "surplus_unique_spatial": len(surplus_unique_spatial),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
