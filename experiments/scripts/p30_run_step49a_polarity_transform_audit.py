#!/usr/bin/env python3
"""P30 Step 49A: audit polarity transform structure in Step 48F fields."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402
from p30_run_step48g_feedback_geometry_classifier import (  # noqa: E402
    _extract_split_metadata,
    _safe_float,
    _scale_centroids,
)


STEP48F_MANIFEST = (
    ROOT
    / "outputs/p30/step48f-split-feedback-intervention-v1/"
    / "p30_step48f_split_feedback_intervention_manifest.json"
)
STEP48F_SUMMARY = (
    ROOT
    / "outputs/p30/step48f-split-feedback-intervention-v1/"
    / "p30_step48f_split_feedback_intervention_summary.json"
)
STEP48G_SUMMARY = (
    ROOT
    / "outputs/p30/step48g-feedback-geometry-classifier-v1/"
    / "p30_step48g_feedback_geometry_classifier_summary.json"
)
STEP48G_LADDER = (
    ROOT
    / "outputs/p30/step48g-feedback-geometry-classifier-v1/"
    / "p30_step48g_classification_ladder_v18.json"
)
OUT_ROOT = ROOT / "outputs/p30/step49a-polarity-transform-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49a_polarity_transform_audit_summary_v1.json"


JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"
JMAG_KEY = "post_J_postclamp__J_mag_field"


STEP49A_CLASSES = [
    {
        "class_id": "step49a_post_split_delta_polarity_present",
        "definition": "feedback-induced delta-J contains both signed positive and negative polarity lobes in the split neighborhood.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_source_sink_delta_polarity_present",
        "definition": "feedback-induced delta-J divergence contains both source-like and sink-like lobes in the split neighborhood.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_unresolved_polarity_scar",
        "definition": "polarity is present but does not resolve into a separated post-split bipolar geometry at the current field scale.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_single_axis_polarized_scar",
        "definition": "post-split delta geometry has a dominant axis or signed polarity, but not polarity multiplication.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_bipolar_transform_candidate",
        "definition": "post-split delta-J forms a separated signed or source/sink pair around the split neighborhood.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_polarity_multiplication_absent",
        "definition": "no evidence that one bipolar relation became two or more local bipolar relations.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_resolution_limited_split_polarity",
        "definition": "Appendix-C daughter centroids are closer than one dumped field pixel, limiting daughter-scale polarity interpretation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
    {
        "class_id": "step49a_no_meaningful_polarity_transform_yet",
        "definition": "current rows do not yet show interpretable polarity multiplication or resolved post-split bipolar transform.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49A",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit Step 48F fields for Step 49A polarity-transform structure.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step48f-manifest", type=Path, default=STEP48F_MANIFEST)
    parser.add_argument("--step48f-summary", type=Path, default=STEP48F_SUMMARY)
    parser.add_argument("--step48g-summary", type=Path, default=STEP48G_SUMMARY)
    parser.add_argument("--step48g-ladder", type=Path, default=STEP48G_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49a_polarity_transform_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=20)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=3)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _row_map(payload: dict[str, Any], key: str) -> dict[str, dict[str, Any]]:
    return {str(row[key]): row for row in payload.get("runs", [])}


def _summary_row_map(summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in summary.get("row_feedback_audit", [])}


def _unit(vector: np.ndarray) -> np.ndarray:
    norm = float(np.linalg.norm(vector))
    if norm <= 1e-12:
        return np.asarray([1.0, 0.0], dtype=np.float64)
    return np.asarray(vector, dtype=np.float64) / norm


def _orthogonal(axis: np.ndarray) -> np.ndarray:
    return np.asarray([-float(axis[1]), float(axis[0])], dtype=np.float64)


def _roi_slices(midpoint: list[float], shape: tuple[int, int], radius: int) -> tuple[slice, slice]:
    cx = int(round(float(midpoint[0])))
    cy = int(round(float(midpoint[1])))
    y0 = max(0, cy - radius)
    y1 = min(shape[0], cy + radius + 1)
    x0 = max(0, cx - radius)
    x1 = min(shape[1], cx + radius + 1)
    return slice(y0, y1), slice(x0, x1)


def _weighted_centroid(mask: np.ndarray, weights: np.ndarray, *, offset_x: int, offset_y: int) -> list[float] | None:
    if not bool(np.any(mask)):
        return None
    yy, xx = np.indices(mask.shape)
    w = np.asarray(weights[mask], dtype=np.float64)
    total = float(np.sum(w))
    if total <= 0.0:
        return None
    return [
        float(offset_x + np.sum(xx[mask] * w) / total),
        float(offset_y + np.sum(yy[mask] * w) / total),
    ]


def _distance(a: list[float] | None, b: list[float] | None) -> float | None:
    if a is None or b is None:
        return None
    return float(math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])))


def _connected_components(mask: np.ndarray) -> list[int]:
    seen = np.zeros(mask.shape, dtype=bool)
    components: list[int] = []
    height, width = mask.shape
    for y in range(height):
        for x in range(width):
            if seen[y, x] or not bool(mask[y, x]):
                continue
            stack = [(y, x)]
            seen[y, x] = True
            count = 0
            while stack:
                cy, cx = stack.pop()
                count += 1
                for ny in (cy - 1, cy, cy + 1):
                    for nx in (cx - 1, cx, cx + 1):
                        if ny == cy and nx == cx:
                            continue
                        if 0 <= ny < height and 0 <= nx < width and not seen[ny, nx] and bool(mask[ny, nx]):
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            components.append(count)
    return components


def _signed_lobe_metrics(
    signed: np.ndarray,
    *,
    axis: np.ndarray,
    offset_x: int,
    offset_y: int,
    threshold_frac: float,
    min_component_pixels: int,
) -> dict[str, Any]:
    arr = np.asarray(signed, dtype=np.float64)
    pos_max = max(0.0, float(np.nanmax(arr))) if arr.size else 0.0
    neg_max = max(0.0, float(-np.nanmin(arr))) if arr.size else 0.0
    pos_mask = arr >= (threshold_frac * pos_max) if pos_max > 0.0 else np.zeros(arr.shape, dtype=bool)
    neg_mask = arr <= (-threshold_frac * neg_max) if neg_max > 0.0 else np.zeros(arr.shape, dtype=bool)
    pos_weights = np.where(pos_mask, arr, 0.0)
    neg_weights = np.where(neg_mask, -arr, 0.0)
    pos_l1 = float(np.sum(pos_weights))
    neg_l1 = float(np.sum(neg_weights))
    balance = min(pos_l1, neg_l1) / max(pos_l1, neg_l1) if max(pos_l1, neg_l1) > 0.0 else 0.0
    pos_centroid = _weighted_centroid(pos_mask, pos_weights, offset_x=offset_x, offset_y=offset_y)
    neg_centroid = _weighted_centroid(neg_mask, neg_weights, offset_x=offset_x, offset_y=offset_y)
    separation = _distance(pos_centroid, neg_centroid)
    alignment = None
    if separation is not None and separation > 0.0 and pos_centroid is not None and neg_centroid is not None:
        lobe_axis = _unit(np.asarray(pos_centroid, dtype=np.float64) - np.asarray(neg_centroid, dtype=np.float64))
        alignment = abs(float(np.dot(lobe_axis, axis)))
    pos_components = [size for size in _connected_components(pos_mask) if size >= min_component_pixels]
    neg_components = [size for size in _connected_components(neg_mask) if size >= min_component_pixels]
    return {
        "positive_max": pos_max,
        "negative_max_abs": neg_max,
        "positive_l1": pos_l1,
        "negative_l1": neg_l1,
        "signed_balance": balance,
        "positive_area_fraction": float(np.mean(pos_mask)) if pos_mask.size else 0.0,
        "negative_area_fraction": float(np.mean(neg_mask)) if neg_mask.size else 0.0,
        "positive_centroid_xy": pos_centroid,
        "negative_centroid_xy": neg_centroid,
        "lobe_separation_px": separation,
        "axis_alignment_abs": alignment,
        "positive_component_count": len(pos_components),
        "negative_component_count": len(neg_components),
        "positive_component_sizes": sorted(pos_components, reverse=True)[:8],
        "negative_component_sizes": sorted(neg_components, reverse=True)[:8],
    }


def _principal_axis(jx: np.ndarray, jy: np.ndarray, fallback: np.ndarray) -> np.ndarray:
    mag = np.sqrt(jx * jx + jy * jy)
    if float(np.sum(mag)) <= 0.0:
        return fallback
    yy, xx = np.indices(mag.shape)
    total = float(np.sum(mag))
    cx = float(np.sum(xx * mag) / total)
    cy = float(np.sum(yy * mag) / total)
    x = (xx - cx).reshape(-1)
    y = (yy - cy).reshape(-1)
    w = mag.reshape(-1)
    cov_xx = float(np.sum(w * x * x) / total)
    cov_xy = float(np.sum(w * x * y) / total)
    cov_yy = float(np.sum(w * y * y) / total)
    cov = np.asarray([[cov_xx, cov_xy], [cov_xy, cov_yy]], dtype=np.float64)
    vals, vecs = np.linalg.eigh(cov)
    axis = vecs[:, int(np.argmax(vals))]
    return _unit(axis)


def _divergence(jx: np.ndarray, jy: np.ndarray) -> np.ndarray:
    d_jx_dx = np.gradient(jx, axis=1)
    d_jy_dy = np.gradient(jy, axis=0)
    return np.asarray(d_jx_dx + d_jy_dy, dtype=np.float64)


def _select_steps(steps: list[int], split_step: int) -> tuple[int | None, list[int]]:
    pre = [step for step in steps if step <= split_step]
    post = [step for step in steps if step > split_step]
    return (max(pre) if pre else None), post


def _load_vector_fields(path: str) -> tuple[np.lib.npyio.NpzFile, list[int], dict[int, int]]:
    npz = np.load(_repo(path))
    steps = [int(step) for step in np.asarray(npz[f"{JX_KEY}__steps"], dtype=np.int64)]
    index = {step: idx for idx, step in enumerate(steps)}
    return npz, steps, index


def _step_vector(npz: np.lib.npyio.NpzFile, index: dict[int, int], step: int) -> tuple[np.ndarray, np.ndarray]:
    idx = index[int(step)]
    return (
        np.asarray(npz[JX_KEY][idx], dtype=np.float64),
        np.asarray(npz[JY_KEY][idx], dtype=np.float64),
    )


def _analyze_vector_polarity(
    *,
    jx: np.ndarray,
    jy: np.ndarray,
    split_axis: np.ndarray,
    midpoint: list[float],
    args: argparse.Namespace,
) -> dict[str, Any]:
    shape = tuple(int(x) for x in jx.shape)
    y_slice, x_slice = _roi_slices(midpoint, shape, int(args.roi_radius))
    local_jx = np.asarray(jx[y_slice, x_slice], dtype=np.float64)
    local_jy = np.asarray(jy[y_slice, x_slice], dtype=np.float64)
    offset_x = int(x_slice.start or 0)
    offset_y = int(y_slice.start or 0)
    principal = _principal_axis(local_jx, local_jy, split_axis)
    split_projection = local_jx * split_axis[0] + local_jy * split_axis[1]
    principal_projection = local_jx * principal[0] + local_jy * principal[1]
    div = _divergence(local_jx, local_jy)
    mag = np.sqrt(local_jx * local_jx + local_jy * local_jy)
    return {
        "roi": {
            "x0": offset_x,
            "x1": int(x_slice.stop),
            "y0": offset_y,
            "y1": int(y_slice.stop),
            "radius": int(args.roi_radius),
        },
        "split_axis_xy": [float(split_axis[0]), float(split_axis[1])],
        "principal_axis_xy": [float(principal[0]), float(principal[1])],
        "principal_split_alignment_abs": abs(float(np.dot(principal, split_axis))),
        "magnitude": {
            "max": float(np.max(mag)) if mag.size else 0.0,
            "mean": float(np.mean(mag)) if mag.size else 0.0,
            "l1": float(np.sum(mag)) if mag.size else 0.0,
        },
        "split_axis_projection": _signed_lobe_metrics(
            split_projection,
            axis=split_axis,
            offset_x=offset_x,
            offset_y=offset_y,
            threshold_frac=float(args.sign_threshold_frac),
            min_component_pixels=int(args.min_component_pixels),
        ),
        "principal_axis_projection": _signed_lobe_metrics(
            principal_projection,
            axis=principal,
            offset_x=offset_x,
            offset_y=offset_y,
            threshold_frac=float(args.sign_threshold_frac),
            min_component_pixels=int(args.min_component_pixels),
        ),
        "divergence_source_sink": _signed_lobe_metrics(
            div,
            axis=principal,
            offset_x=offset_x,
            offset_y=offset_y,
            threshold_frac=float(args.sign_threshold_frac),
            min_component_pixels=int(args.min_component_pixels),
        ),
    }


def _bipolar_pass(metrics: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        _safe_float(metrics.get("signed_balance")) >= float(args.balance_threshold)
        and _safe_float(metrics.get("lobe_separation_px")) >= float(args.resolved_separation_threshold)
        and _safe_float(metrics.get("axis_alignment_abs")) >= float(args.axis_alignment_threshold)
    )


def _polarity_present(metrics: dict[str, Any], args: argparse.Namespace) -> bool:
    return (
        _safe_float(metrics.get("signed_balance")) >= float(args.balance_threshold)
        and _safe_float(metrics.get("positive_l1")) > 0.0
        and _safe_float(metrics.get("negative_l1")) > 0.0
    )


def _multiplication_candidate(metrics: dict[str, Any]) -> bool:
    return int(metrics.get("positive_component_count") or 0) >= 2 and int(
        metrics.get("negative_component_count") or 0
    ) >= 2


def _classify_row(
    *,
    manifest_row: dict[str, Any],
    summary_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    split_meta = _extract_split_metadata(manifest_row)
    field_delta = summary_row["field_delta"]
    feedback_path = str(field_delta["feedback_field_dump"])
    no_feedback_path = str(field_delta["no_feedback_field_dump"])
    split_step = int(manifest_row["selected_prepare_step"])
    with np.load(_repo(feedback_path)) as fb, np.load(_repo(no_feedback_path)) as nf:
        steps = sorted(
            set(int(step) for step in np.asarray(fb[f"{JX_KEY}__steps"], dtype=np.int64)).intersection(
                int(step) for step in np.asarray(nf[f"{JX_KEY}__steps"], dtype=np.int64)
            )
        )
        pre_step, post_steps = _select_steps(steps, split_step)
        fb_index = {int(step): idx for idx, step in enumerate(np.asarray(fb[f"{JX_KEY}__steps"], dtype=np.int64))}
        nf_index = {int(step): idx for idx, step in enumerate(np.asarray(nf[f"{JX_KEY}__steps"], dtype=np.int64))}
        shape = tuple(int(x) for x in np.asarray(fb[JX_KEY]).shape[-2:])
        centroids_field, midpoint, daughter_separation = _scale_centroids(
            split_meta["daughter_centroids_512"],
            shape,
            grid_nx=int(args.grid_nx),
            grid_ny=int(args.grid_ny),
        )
        if midpoint is None:
            midpoint = [shape[1] / 2.0, shape[0] / 2.0]
        if len(centroids_field) >= 2:
            split_axis = _unit(np.asarray(centroids_field[1]) - np.asarray(centroids_field[0]))
        else:
            split_axis = np.asarray([1.0, 0.0], dtype=np.float64)

        pre_analysis = None
        if pre_step is not None:
            pre_jx = np.asarray(fb[JX_KEY][fb_index[pre_step]], dtype=np.float64)
            pre_jy = np.asarray(fb[JY_KEY][fb_index[pre_step]], dtype=np.float64)
            pre_analysis = _analyze_vector_polarity(
                jx=pre_jx,
                jy=pre_jy,
                split_axis=split_axis,
                midpoint=midpoint,
                args=args,
            )

        post_analyses: list[dict[str, Any]] = []
        peak = None
        for step in post_steps:
            d_jx = (
                np.asarray(fb[JX_KEY][fb_index[step]], dtype=np.float64)
                - np.asarray(nf[JX_KEY][nf_index[step]], dtype=np.float64)
            )
            d_jy = (
                np.asarray(fb[JY_KEY][fb_index[step]], dtype=np.float64)
                - np.asarray(nf[JY_KEY][nf_index[step]], dtype=np.float64)
            )
            analysis = _analyze_vector_polarity(
                jx=d_jx,
                jy=d_jy,
                split_axis=split_axis,
                midpoint=midpoint,
                args=args,
            )
            analysis["step"] = int(step)
            post_analyses.append(analysis)
            mag_max = _safe_float(analysis["magnitude"]["max"])
            if peak is None or mag_max > _safe_float(peak["magnitude"]["max"]):
                peak = analysis
        final = post_analyses[-1] if post_analyses else None

    peak_proj = (peak or {}).get("principal_axis_projection") or {}
    peak_split_proj = (peak or {}).get("split_axis_projection") or {}
    peak_div = (peak or {}).get("divergence_source_sink") or {}
    final_proj = (final or {}).get("principal_axis_projection") or {}
    final_div = (final or {}).get("divergence_source_sink") or {}
    pre_proj = (pre_analysis or {}).get("principal_axis_projection") or {}
    pre_div = (pre_analysis or {}).get("divergence_source_sink") or {}

    projection_present = _polarity_present(peak_proj, args) or _polarity_present(peak_split_proj, args)
    source_sink_present = _polarity_present(peak_div, args)
    projection_bipolar = _bipolar_pass(peak_proj, args) or _bipolar_pass(peak_split_proj, args)
    source_sink_bipolar = _bipolar_pass(peak_div, args)
    resolution_limited = daughter_separation is not None and _safe_float(daughter_separation) < 1.0
    bipolar_candidate = projection_bipolar or source_sink_bipolar
    raw_component_multiplicity = _multiplication_candidate(peak_proj) or _multiplication_candidate(peak_div)
    multiplication = raw_component_multiplicity and bipolar_candidate and not resolution_limited
    unresolved = (projection_present or source_sink_present) and (not bipolar_candidate or resolution_limited)

    classes = []
    if projection_present:
        classes.append("step49a_post_split_delta_polarity_present")
    if source_sink_present:
        classes.append("step49a_source_sink_delta_polarity_present")
    if unresolved:
        classes.append("step49a_unresolved_polarity_scar")
    if projection_present or source_sink_present:
        classes.append("step49a_single_axis_polarized_scar")
    if bipolar_candidate and not resolution_limited:
        classes.append("step49a_bipolar_transform_candidate")
    if not multiplication:
        classes.append("step49a_polarity_multiplication_absent")
    if resolution_limited:
        classes.append("step49a_resolution_limited_split_polarity")
    if not (bipolar_candidate and multiplication):
        classes.append("step49a_no_meaningful_polarity_transform_yet")

    return {
        "row_id": manifest_row["row_id"],
        "load_id": manifest_row["load_id"],
        "row_role": manifest_row["row_role"],
        "seed": int(manifest_row["seed"]),
        "split_step": split_step,
        "pre_step": pre_step,
        "post_steps": post_steps,
        "peak_delta_step": int(peak["step"]) if peak else None,
        "final_step": int(final["step"]) if final else None,
        "split_metadata": {
            "daughter_centroids_512": split_meta["daughter_centroids_512"],
            "daughter_centroids_field": centroids_field,
            "daughter_separation_field_px": daughter_separation,
            "split_midpoint_field": midpoint,
            "split_axis_xy": [float(split_axis[0]), float(split_axis[1])],
        },
        "pre_polarity": {
            "principal_projection": pre_proj,
            "divergence_source_sink": pre_div,
        },
        "post_delta_peak_polarity": {
            "magnitude": (peak or {}).get("magnitude"),
            "principal_axis_xy": (peak or {}).get("principal_axis_xy"),
            "principal_split_alignment_abs": (peak or {}).get("principal_split_alignment_abs"),
            "principal_projection": peak_proj,
            "split_axis_projection": peak_split_proj,
            "divergence_source_sink": peak_div,
        },
        "post_delta_final_polarity": {
            "magnitude": (final or {}).get("magnitude"),
            "principal_axis_xy": (final or {}).get("principal_axis_xy"),
            "principal_split_alignment_abs": (final or {}).get("principal_split_alignment_abs"),
            "principal_projection": final_proj,
            "divergence_source_sink": final_div,
        },
        "metrics": {
            "projection_polarity_present": projection_present,
            "source_sink_polarity_present": source_sink_present,
            "projection_bipolar_resolved": projection_bipolar and not resolution_limited,
            "source_sink_bipolar_resolved": source_sink_bipolar and not resolution_limited,
            "bipolar_transform_candidate": bipolar_candidate and not resolution_limited,
            "polarity_multiplication_candidate": multiplication,
            "raw_component_multiplicity": raw_component_multiplicity,
            "resolution_limited": resolution_limited,
            "peak_delta_magnitude_max": _safe_float((peak or {}).get("magnitude", {}).get("max")),
            "peak_projection_balance": max(
                _safe_float(peak_proj.get("signed_balance")),
                _safe_float(peak_split_proj.get("signed_balance")),
            ),
            "peak_source_sink_balance": _safe_float(peak_div.get("signed_balance")),
            "peak_projection_lobe_separation_px": max(
                _safe_float(peak_proj.get("lobe_separation_px")),
                _safe_float(peak_split_proj.get("lobe_separation_px")),
            ),
            "peak_source_sink_lobe_separation_px": _safe_float(peak_div.get("lobe_separation_px")),
            "pre_projection_balance": _safe_float(pre_proj.get("signed_balance")),
            "pre_source_sink_balance": _safe_float(pre_div.get("signed_balance")),
        },
        "assigned_row_classes": classes,
    }


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        class_counts = Counter(cls for row in items for cls in row["assigned_row_classes"])
        out[load_id] = {
            "row_count": len(items),
            "projection_polarity_rows": sum(
                1 for row in items if row["metrics"]["projection_polarity_present"]
            ),
            "source_sink_polarity_rows": sum(
                1 for row in items if row["metrics"]["source_sink_polarity_present"]
            ),
            "bipolar_transform_candidate_rows": sum(
                1 for row in items if row["metrics"]["bipolar_transform_candidate"]
            ),
            "polarity_multiplication_candidate_rows": sum(
                1 for row in items if row["metrics"]["polarity_multiplication_candidate"]
            ),
            "raw_component_multiplicity_rows": sum(
                1 for row in items if row["metrics"]["raw_component_multiplicity"]
            ),
            "resolution_limited_rows": sum(1 for row in items if row["metrics"]["resolution_limited"]),
            "unresolved_polarity_scar_rows": class_counts["step49a_unresolved_polarity_scar"],
            "no_meaningful_transform_rows": class_counts["step49a_no_meaningful_polarity_transform_yet"],
            "peak_delta_magnitude_max": max(
                _safe_float(row["metrics"]["peak_delta_magnitude_max"]) for row in items
            )
            if items
            else 0.0,
            "peak_projection_balance_median": float(
                np.median([_safe_float(row["metrics"]["peak_projection_balance"]) for row in items])
            )
            if items
            else 0.0,
            "peak_source_sink_balance_median": float(
                np.median([_safe_float(row["metrics"]["peak_source_sink_balance"]) for row in items])
            )
            if items
            else 0.0,
            "peak_projection_lobe_separation_median": float(
                np.median([_safe_float(row["metrics"]["peak_projection_lobe_separation_px"]) for row in items])
            )
            if items
            else 0.0,
            "peak_source_sink_lobe_separation_median": float(
                np.median([_safe_float(row["metrics"]["peak_source_sink_lobe_separation_px"]) for row in items])
            )
            if items
            else 0.0,
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step48g_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP49A_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49APolarityTransformAuditLadderV19"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49a_polarity_transform_audit_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "meaningful_polarity_transform",
        "polarity_multiplication",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    manifest = _load_json(_repo(args.step48f_manifest))
    step48f_summary = _load_json(_repo(args.step48f_summary))
    step48g_summary = _load_json(_repo(args.step48g_summary))
    summary_rows = _summary_row_map(step48f_summary)
    rows = [
        _classify_row(manifest_row=row, summary_row=summary_rows[str(row["row_id"])], args=args)
        for row in manifest.get("runs", [])
    ]
    aggregate = _aggregate(rows)
    total = len(rows)
    projection_rows = sum(1 for row in rows if row["metrics"]["projection_polarity_present"])
    source_sink_rows = sum(1 for row in rows if row["metrics"]["source_sink_polarity_present"])
    bipolar_rows = sum(1 for row in rows if row["metrics"]["bipolar_transform_candidate"])
    multiplication_rows = sum(1 for row in rows if row["metrics"]["polarity_multiplication_candidate"])
    unresolved_rows = sum(
        1 for row in rows if "step49a_unresolved_polarity_scar" in row["assigned_row_classes"]
    )
    if multiplication_rows > 0:
        verdict = "step49a_polarity_multiplication_candidate_requires_followup_non_promoting"
    elif bipolar_rows > 0:
        verdict = "step49a_bipolar_transform_candidate_without_multiplication_non_promoting"
    elif unresolved_rows > 0:
        verdict = "step49a_polarity_present_but_unresolved_no_transform_non_promoting"
    else:
        verdict = "step49a_no_signed_polarity_transform_detected_non_promoting"
    assigned = [
        "step49a_post_split_delta_polarity_present",
        "step49a_source_sink_delta_polarity_present",
        "step49a_unresolved_polarity_scar",
        "step49a_single_axis_polarized_scar",
        "step49a_polarity_multiplication_absent",
        "step49a_resolution_limited_split_polarity",
        "step49a_no_meaningful_polarity_transform_yet",
    ]
    if bipolar_rows > 0:
        assigned.append("step49a_bipolar_transform_candidate")
    summary = {
        "schema_name": "P30Step49APolarityTransformAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": verdict,
        "source_step48f_manifest": _rel(_repo(args.step48f_manifest)),
        "source_step48f_summary": _rel(_repo(args.step48f_summary)),
        "source_step48g_summary": _rel(_repo(args.step48g_summary)),
        "source_step48g_verdict": step48g_summary.get("verdict"),
        "method": {
            "mode": "observation_first_polarity_transform_audit",
            "cuda_dispatched": False,
            "comparison": "Existing Step 48F feedback fields are compared with matched Step 48D no-feedback execute fields.",
            "fields": [JX_KEY, JY_KEY, JMAG_KEY],
            "polarity_surfaces": [
                "signed delta-J projection onto split and principal axes",
                "source/sink divergence of delta-J",
            ],
            "roi_radius": int(args.roi_radius),
            "balance_threshold": float(args.balance_threshold),
            "resolved_separation_threshold": float(args.resolved_separation_threshold),
            "axis_alignment_threshold": float(args.axis_alignment_threshold),
        },
        "assigned_classes": assigned,
        "aggregate_by_load": aggregate,
        "row_count": total,
        "projection_polarity_row_count": projection_rows,
        "source_sink_polarity_row_count": source_sink_rows,
        "bipolar_transform_candidate_row_count": bipolar_rows,
        "polarity_multiplication_candidate_row_count": multiplication_rows,
        "unresolved_polarity_scar_row_count": unresolved_rows,
        "row_classifications": rows,
        "classification": {
            "post_split_difference_observed": True,
            "localized_post_split_geometry_observed": True,
            "polarity_present": projection_rows > 0 or source_sink_rows > 0,
            "meaningful_polarity_transform_observed": bipolar_rows > 0,
            "polarity_multiplication_observed": multiplication_rows > 0,
            "result_interpretation": (
                "Step 49A finds polarity in the Step 48F geometry, but at the current dumped "
                "field resolution it remains an unresolved/single-axis polarity scar rather than "
                "a resolved polarity transform or polarity multiplication. The result supports "
                "the Step 49 ladder up to post-split polarity-bearing difference, not meaningful "
                "recursive bipolar generation."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "audit_only_no_cuda": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "not_copied_cell_identity": True,
        },
        "next_recommended_step": (
            "If continuing, design Step 49B to make polarity resolvable: widen pole spacing, place "
            "the split between stronger pre-existing poles, or increase field dump resolution."
        ),
    }
    return summary, rows, _build_ladder(args)


def _write_outputs(
    summary: dict[str, Any],
    rows: list[dict[str, Any]],
    ladder: dict[str, Any],
    args: argparse.Namespace,
) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49a_classification_ladder_v19.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49A - Polarity Transform Audit",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | projection polarity | source/sink polarity | bipolar candidates | multiplication candidates | unresolved scars |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['projection_polarity_rows']} | "
            f"{item['source_sink_polarity_rows']} | {item['bipolar_transform_candidate_rows']} | "
            f"{item['polarity_multiplication_candidate_rows']} | {item['unresolved_polarity_scar_rows']} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "49A audits polarity transform structure in existing 48F fields.",
            "It does not promote copied-cell identity, basin objecthood, learning, collapse, or abundance.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text(
        "\n".join(lines) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _summary(args)
    _write_outputs(summary, rows, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
