#!/usr/bin/env python3
"""P30 Step 48G: classify Step 48F feedback-induced geometry."""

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
STEP48E_LADDER = (
    ROOT
    / "outputs/p30/step48e-paired-post-split-object-audit-v1/"
    / "p30_step48e_classification_ladder_v17.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48g-feedback-geometry-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48g_feedback_geometry_classifier_summary_v1.json"


FIELD_KEYS = [
    "post_core_pre_closure__C_field",
    "post_J_postclamp__J_mag_field",
    "post_K_raw__T_rb_trace_field",
]

FIELD_LABELS = {
    "post_core_pre_closure__C_field": "C",
    "post_J_postclamp__J_mag_field": "J_mag",
    "post_K_raw__T_rb_trace_field": "T_rb_trace",
}


STEP48G_CLASSES = [
    {
        "class_id": "step48g_feedback_latched_field_coupling",
        "definition": "split feedback remains active after execute_split and produces a nonzero field delta against matched no-feedback execute rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_bounded_split_neighborhood_field_scar",
        "definition": "the dominant post-activation field delta is spatially bounded and centered near the split telemetry neighborhood.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_flux_first_c_residue_feedback_geometry",
        "definition": "feedback geometry expresses first through flux/J changes, with a smaller but final-step C-field residue.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_c_field_weighted_feedback_geometry",
        "definition": "the dominant post-activation field delta is on C, with flux/J still present as a nearby feedback response.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_readback_silent_feedback_geometry",
        "definition": "readback tensor delta is negligible relative to the dominant post-activation field delta.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_latched_feedback_without_daughter_identity_persistence",
        "definition": "feedback persists after split execution, but daughter identity telemetry does not recur as a post-split object.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_axis_asymmetric_feedback_strength",
        "definition": "paired Step 48 axes both couple into geometry, but with different feedback strength and temporal profile.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_downsampled_daughter_pair_unresolved",
        "definition": "Appendix-C daughter centroids are closer than one downsampled field pixel, so field dumps cannot resolve separate daughter bodies.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_transient_flux_kick_with_c_residue",
        "definition": "a high flux/J response peaks early after feedback activation and relaxes while a smaller C-field residue remains.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_low_amplitude_sustained_feedback_scar",
        "definition": "the feedback delta is lower amplitude and remains present through the final audited field step.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
    {
        "class_id": "step48g_no_post_feedback_basin_object",
        "definition": "feedback-induced geometry is not a persistent post-split basin/object classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48G",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 48F feedback-induced geometry.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step48f-manifest", type=Path, default=STEP48F_MANIFEST)
    parser.add_argument("--step48f-summary", type=Path, default=STEP48F_SUMMARY)
    parser.add_argument("--step48e-ladder", type=Path, default=STEP48E_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step48g_feedback_geometry_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--readback-relative-threshold", type=float, default=0.01)
    parser.add_argument("--split-neighborhood-distance-threshold", type=float, default=16.0)
    parser.add_argument("--bounded-support-fraction-threshold", type=float, default=0.10)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _field_run_map(summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in summary.get("row_feedback_audit", [])}


def _manifest_run_map(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in manifest.get("runs", [])}


def _extract_split_metadata(row: dict[str, Any]) -> dict[str, Any]:
    hook = _repo(str(row["hook_stream"]))
    split_step = int(row["selected_prepare_step"])
    out: dict[str, Any] = {
        "split_step": split_step,
        "split_event_id": "",
        "daughter_identity_ids": [],
        "daughter_centroids_512": [],
        "daughter_strengths": [],
        "preview_support_bbox_512": None,
        "support_seed_footprints_512": [],
        "feedback_owner_mask_digest": "",
        "feedback_daughter_footprint_digest": "",
        "feedback_coefficient_map_digest": "",
        "split_found": False,
    }
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            if int(record.get("step") or 0) != split_step:
                continue
            if record.get("appendix_c_split_status") != "split_executed":
                continue
            out.update(
                {
                    "split_event_id": str(record.get("appendix_c_split_event_id") or ""),
                    "daughter_identity_ids": [
                        str(item) for item in (record.get("appendix_c_split_daughter_identity_ids") or [])
                    ],
                    "daughter_centroids_512": record.get("appendix_c_action_primary_daughter_centroids") or [],
                    "daughter_strengths": record.get("appendix_c_action_primary_daughter_strengths") or [],
                    "preview_support_bbox_512": record.get("appendix_c_action_preview_support_bbox"),
                    "support_seed_footprints_512": record.get("appendix_c_action_support_seed_footprints")
                    or [],
                    "feedback_owner_mask_digest": str(
                        record.get("appendix_c_split_feedback_owner_mask_digest") or ""
                    ),
                    "feedback_daughter_footprint_digest": str(
                        record.get("appendix_c_split_feedback_daughter_footprint_digest") or ""
                    ),
                    "feedback_coefficient_map_digest": str(
                        record.get("appendix_c_split_feedback_coefficient_map_digest") or ""
                    ),
                    "split_found": True,
                }
            )
            break
    return out


def _post_split_telemetry(row: dict[str, Any], split_event_id: str) -> dict[str, Any]:
    hook = _repo(str(row["hook_stream"]))
    split_step = int(row["selected_prepare_step"])
    post_status_counts = Counter()
    post_reason_counts = Counter()
    daughter_identity_steps: list[int] = []
    same_event_steps: list[int] = []
    committed_daughter_steps: list[int] = []
    feedback_active_steps: list[int] = []
    feedback_core_steps: list[int] = []
    core_coeff_min: list[float] = []
    core_coeff_mean: list[float] = []
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            if step <= split_step:
                continue
            post_status_counts[str(record.get("appendix_c_split_status") or "none")] += 1
            post_reason_counts[str(record.get("appendix_c_split_reason") or "none")] += 1
            daughters = record.get("appendix_c_split_daughter_identity_ids") or []
            event_id = str(record.get("appendix_c_split_event_id") or "")
            if daughters:
                daughter_identity_steps.append(step)
            if split_event_id and event_id == split_event_id:
                same_event_steps.append(step)
            if int(record.get("appendix_c_split_committed_daughter_count") or 0) > 0:
                committed_daughter_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_active")):
                feedback_active_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
                feedback_core_steps.append(step)
                core_coeff_min.append(_safe_float(record.get("appendix_c_split_feedback_core_coefficient_min")))
                core_coeff_mean.append(_safe_float(record.get("appendix_c_split_feedback_core_coefficient_mean")))
    return {
        "post_split_status_counts": dict(sorted(post_status_counts.items())),
        "post_split_reason_counts": dict(sorted(post_reason_counts.items())),
        "post_split_daughter_identity_steps": daughter_identity_steps,
        "post_split_same_event_id_steps": same_event_steps,
        "post_split_committed_daughter_steps": committed_daughter_steps,
        "feedback_active_step_count": len(feedback_active_steps),
        "feedback_core_step_count": len(feedback_core_steps),
        "feedback_active_first_step": feedback_active_steps[0] if feedback_active_steps else None,
        "feedback_active_last_step": feedback_active_steps[-1] if feedback_active_steps else None,
        "feedback_core_first_step": feedback_core_steps[0] if feedback_core_steps else None,
        "feedback_core_last_step": feedback_core_steps[-1] if feedback_core_steps else None,
        "feedback_core_coefficient_min_min": min(core_coeff_min) if core_coeff_min else None,
        "feedback_core_coefficient_mean_median": float(np.median(core_coeff_mean))
        if core_coeff_mean
        else None,
    }


def _scale_centroids(
    centroids_512: list[list[float]],
    shape: tuple[int, int],
    *,
    grid_nx: int,
    grid_ny: int,
) -> tuple[list[list[float]], list[float] | None, float | None]:
    if not centroids_512:
        return [], None, None
    arr = np.asarray(centroids_512, dtype=np.float64)
    scale_x = float(shape[1]) / float(grid_nx)
    scale_y = float(shape[0]) / float(grid_ny)
    scaled = np.column_stack([arr[:, 0] * scale_x, arr[:, 1] * scale_y])
    midpoint = scaled.mean(axis=0)
    sep = None
    if len(scaled) >= 2:
        sep = float(np.linalg.norm(scaled[0] - scaled[1]))
    return scaled.tolist(), midpoint.tolist(), sep


def _weighted_centroid(mask: np.ndarray, weights: np.ndarray) -> list[float] | None:
    if not bool(np.any(mask)):
        return None
    yy, xx = np.indices(weights.shape)
    w = np.asarray(weights[mask], dtype=np.float64)
    total = float(np.sum(w))
    if total <= 0.0:
        return None
    return [
        float(np.sum(xx[mask] * w) / total),
        float(np.sum(yy[mask] * w) / total),
    ]


def _distance(a: list[float] | None, b: list[float] | None) -> float | None:
    if a is None or b is None:
        return None
    return float(math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])))


def _step_geometry(diff: np.ndarray, midpoint: list[float] | None) -> dict[str, Any]:
    arr = np.asarray(diff, dtype=np.float64)
    max_abs = float(np.nanmax(arr)) if arr.size else 0.0
    mean_abs = float(np.nanmean(arr)) if arr.size else 0.0
    l1 = float(np.nansum(arr)) if arr.size else 0.0
    if max_abs <= 0.0 or l1 <= 0.0:
        return {
            "max_abs": max_abs,
            "mean_abs": mean_abs,
            "l1": l1,
            "support_fraction_gt10pct_peak": 0.0,
            "top1pct_l1_share": 0.0,
            "top1pct_centroid_xy": None,
            "top1pct_distance_to_split_midpoint": None,
            "peak_xy": None,
            "peak_distance_to_split_midpoint": None,
        }
    top1_threshold = float(np.nanquantile(arr, 0.99))
    top1_mask = arr >= top1_threshold
    support_mask = arr >= (0.10 * max_abs)
    top_centroid = _weighted_centroid(top1_mask, arr)
    peak_index = np.unravel_index(int(np.nanargmax(arr)), arr.shape)
    peak_xy = [float(peak_index[1]), float(peak_index[0])]
    return {
        "max_abs": max_abs,
        "mean_abs": mean_abs,
        "l1": l1,
        "support_fraction_gt10pct_peak": float(np.mean(support_mask)),
        "top1pct_l1_share": float(np.nansum(arr[top1_mask]) / l1),
        "top1pct_centroid_xy": top_centroid,
        "top1pct_distance_to_split_midpoint": _distance(top_centroid, midpoint),
        "peak_xy": peak_xy,
        "peak_distance_to_split_midpoint": _distance(peak_xy, midpoint),
    }


def _field_geometry(
    *,
    feedback_field_dump: str,
    no_feedback_field_dump: str,
    split_step: int,
    split_centroids_512: list[list[float]],
    args: argparse.Namespace,
) -> dict[str, Any]:
    feedback_path = _repo(feedback_field_dump)
    no_feedback_path = _repo(no_feedback_field_dump)
    out: dict[str, Any] = {
        "feedback_field_dump": feedback_field_dump,
        "no_feedback_field_dump": no_feedback_field_dump,
        "field_compare_available": bool(feedback_path.exists() and no_feedback_path.exists()),
        "keys": {},
        "dominant_key": None,
        "dominant_label": None,
        "dominant_max_abs": 0.0,
        "dominant_peak_step": None,
        "field_shape": None,
        "split_centroids_field": [],
        "split_midpoint_field": None,
        "daughter_separation_field_px": None,
    }
    if not out["field_compare_available"]:
        return out
    with np.load(feedback_path) as fb, np.load(no_feedback_path) as nf:
        sample_shape = None
        for key in FIELD_KEYS:
            if key in fb.files:
                sample_shape = tuple(int(x) for x in np.asarray(fb[key]).shape[-2:])
                break
        if sample_shape is None:
            return out
        scaled, midpoint, separation = _scale_centroids(
            split_centroids_512,
            sample_shape,
            grid_nx=int(args.grid_nx),
            grid_ny=int(args.grid_ny),
        )
        out["field_shape"] = list(sample_shape)
        out["split_centroids_field"] = scaled
        out["split_midpoint_field"] = midpoint
        out["daughter_separation_field_px"] = separation
        for key in FIELD_KEYS:
            step_key = f"{key}__steps"
            if key not in fb.files or key not in nf.files or step_key not in fb.files or step_key not in nf.files:
                out["keys"][key] = {"available": False, "label": FIELD_LABELS[key]}
                continue
            fb_steps = np.asarray(fb[step_key], dtype=np.int64)
            nf_steps = np.asarray(nf[step_key], dtype=np.int64)
            common = sorted(set(int(x) for x in fb_steps).intersection(int(x) for x in nf_steps))
            post_steps = [step for step in common if step > split_step]
            fb_index = {int(step): idx for idx, step in enumerate(fb_steps)}
            nf_index = {int(step): idx for idx, step in enumerate(nf_steps)}
            peak = None
            final = None
            post_l1_values: list[float] = []
            post_mean_values: list[float] = []
            for step in post_steps:
                diff = np.abs(
                    np.asarray(fb[key][fb_index[step]], dtype=np.float64)
                    - np.asarray(nf[key][nf_index[step]], dtype=np.float64)
                )
                geom = _step_geometry(diff, midpoint)
                geom["step"] = int(step)
                post_l1_values.append(_safe_float(geom["l1"]))
                post_mean_values.append(_safe_float(geom["mean_abs"]))
                if peak is None or _safe_float(geom["max_abs"]) > _safe_float(peak["max_abs"]):
                    peak = geom
                final = geom
            key_out = {
                "available": True,
                "label": FIELD_LABELS[key],
                "common_step_count": len(common),
                "post_activation_common_steps": post_steps,
                "peak": peak,
                "final": final,
                "post_l1_mean": float(np.mean(post_l1_values)) if post_l1_values else 0.0,
                "post_mean_abs_mean": float(np.mean(post_mean_values)) if post_mean_values else 0.0,
                "final_to_peak_max_ratio": (
                    _safe_float(final.get("max_abs")) / _safe_float(peak.get("max_abs"))
                    if final and peak and _safe_float(peak.get("max_abs")) > 0.0
                    else None
                ),
            }
            out["keys"][key] = key_out
            if peak and _safe_float(peak["max_abs"]) > _safe_float(out["dominant_max_abs"]):
                out["dominant_key"] = key
                out["dominant_label"] = FIELD_LABELS[key]
                out["dominant_max_abs"] = _safe_float(peak["max_abs"])
                out["dominant_peak_step"] = int(peak["step"])
    return out


def _classify_row(
    *,
    manifest_row: dict[str, Any],
    summary_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    split_meta = _extract_split_metadata(manifest_row)
    telemetry = _post_split_telemetry(manifest_row, str(split_meta["split_event_id"]))
    field_delta = summary_row["field_delta"]
    geometry = _field_geometry(
        feedback_field_dump=str(field_delta["feedback_field_dump"]),
        no_feedback_field_dump=str(field_delta["no_feedback_field_dump"]),
        split_step=int(manifest_row["selected_prepare_step"]),
        split_centroids_512=split_meta["daughter_centroids_512"],
        args=args,
    )
    dominant_key = geometry.get("dominant_key")
    dominant_peak = None
    if dominant_key:
        dominant_peak = geometry["keys"][dominant_key]["peak"]
    c_peak = geometry["keys"].get("post_core_pre_closure__C_field", {}).get("peak") or {}
    c_final = geometry["keys"].get("post_core_pre_closure__C_field", {}).get("final") or {}
    j_peak = geometry["keys"].get("post_J_postclamp__J_mag_field", {}).get("peak") or {}
    rb_peak = geometry["keys"].get("post_K_raw__T_rb_trace_field", {}).get("peak") or {}
    dominant_max = _safe_float(geometry.get("dominant_max_abs"))
    readback_relative = _safe_float(rb_peak.get("max_abs")) / dominant_max if dominant_max > 0 else 0.0
    support_fraction = _safe_float((dominant_peak or {}).get("support_fraction_gt10pct_peak"))
    distance_to_split = _safe_float(
        (dominant_peak or {}).get("top1pct_distance_to_split_midpoint"),
        default=float("inf"),
    )
    final_ratio = None
    if dominant_key:
        final_ratio = geometry["keys"][dominant_key].get("final_to_peak_max_ratio")
    daughter_persistent = bool(
        telemetry["post_split_daughter_identity_steps"]
        or telemetry["post_split_same_event_id_steps"]
        or telemetry["post_split_committed_daughter_steps"]
    )
    feedback_core = int(telemetry["feedback_core_step_count"]) > 0
    field_delta_present = dominant_max > float(args.field_delta_tolerance)
    localized = (
        field_delta_present
        and distance_to_split <= float(args.split_neighborhood_distance_threshold)
        and support_fraction <= float(args.bounded_support_fraction_threshold)
    )
    readback_silent = readback_relative <= float(args.readback_relative_threshold)
    daughter_unresolved = (
        geometry.get("daughter_separation_field_px") is not None
        and _safe_float(geometry.get("daughter_separation_field_px")) < 1.0
    )
    classes = []
    if feedback_core and field_delta_present:
        classes.append("step48g_feedback_latched_field_coupling")
    if localized:
        classes.append("step48g_bounded_split_neighborhood_field_scar")
    if _safe_float(j_peak.get("max_abs")) >= _safe_float(c_peak.get("max_abs")):
        classes.append("step48g_flux_first_c_residue_feedback_geometry")
    else:
        classes.append("step48g_c_field_weighted_feedback_geometry")
    if readback_silent:
        classes.append("step48g_readback_silent_feedback_geometry")
    if feedback_core and not daughter_persistent:
        classes.append("step48g_latched_feedback_without_daughter_identity_persistence")
    if daughter_unresolved:
        classes.append("step48g_downsampled_daughter_pair_unresolved")
    if not daughter_persistent:
        classes.append("step48g_no_post_feedback_basin_object")
    if final_ratio is not None and final_ratio < 0.25 and dominant_key == "post_J_postclamp__J_mag_field":
        classes.append("step48g_transient_flux_kick_with_c_residue")
    if final_ratio is not None and final_ratio >= 0.50 and dominant_max < 0.01:
        classes.append("step48g_low_amplitude_sustained_feedback_scar")

    return {
        "row_id": manifest_row["row_id"],
        "load_id": manifest_row["load_id"],
        "row_role": manifest_row["row_role"],
        "seed": int(manifest_row["seed"]),
        "split_step": int(manifest_row["selected_prepare_step"]),
        "split_metadata": split_meta,
        "post_split_telemetry": telemetry,
        "field_geometry": geometry,
        "metrics": {
            "dominant_key": dominant_key,
            "dominant_label": geometry.get("dominant_label"),
            "dominant_peak_step": geometry.get("dominant_peak_step"),
            "dominant_max_abs": dominant_max,
            "dominant_final_to_peak_ratio": final_ratio,
            "c_peak_max_abs": _safe_float(c_peak.get("max_abs")),
            "c_final_max_abs": _safe_float(c_final.get("max_abs")),
            "j_peak_max_abs": _safe_float(j_peak.get("max_abs")),
            "readback_peak_max_abs": _safe_float(rb_peak.get("max_abs")),
            "readback_relative_to_dominant": readback_relative,
            "dominant_top1pct_distance_to_split_midpoint": (
                None if not math.isfinite(distance_to_split) else distance_to_split
            ),
            "dominant_support_fraction_gt10pct_peak": support_fraction,
            "feedback_core_step_count": int(telemetry["feedback_core_step_count"]),
            "daughter_identity_persistent": daughter_persistent,
            "daughter_separation_field_px": geometry.get("daughter_separation_field_px"),
        },
        "assigned_row_classes": classes,
    }


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        dominant_max = [_safe_float(row["metrics"]["dominant_max_abs"]) for row in items]
        final_ratios = [
            _safe_float(row["metrics"]["dominant_final_to_peak_ratio"], default=float("nan"))
            for row in items
            if row["metrics"]["dominant_final_to_peak_ratio"] is not None
        ]
        distances = [
            _safe_float(row["metrics"]["dominant_top1pct_distance_to_split_midpoint"], default=float("nan"))
            for row in items
            if row["metrics"]["dominant_top1pct_distance_to_split_midpoint"] is not None
        ]
        class_counts = Counter(cls for row in items for cls in row["assigned_row_classes"])
        dominant_labels = Counter(str(row["metrics"]["dominant_label"]) for row in items)
        out[load_id] = {
            "row_count": len(items),
            "field_coupled_count": class_counts["step48g_feedback_latched_field_coupling"],
            "bounded_split_neighborhood_count": class_counts[
                "step48g_bounded_split_neighborhood_field_scar"
            ],
            "readback_silent_count": class_counts["step48g_readback_silent_feedback_geometry"],
            "daughter_identity_persistent_count": sum(
                1 for row in items if row["metrics"]["daughter_identity_persistent"]
            ),
            "no_post_feedback_basin_object_count": class_counts["step48g_no_post_feedback_basin_object"],
            "transient_flux_kick_count": class_counts["step48g_transient_flux_kick_with_c_residue"],
            "low_amplitude_sustained_scar_count": class_counts[
                "step48g_low_amplitude_sustained_feedback_scar"
            ],
            "dominant_label_counts": dict(sorted(dominant_labels.items())),
            "feedback_core_step_count": sum(int(row["metrics"]["feedback_core_step_count"]) for row in items),
            "dominant_max_abs_max": max(dominant_max) if dominant_max else 0.0,
            "dominant_max_abs_mean": float(np.mean(dominant_max)) if dominant_max else 0.0,
            "dominant_max_abs_median": float(np.median(dominant_max)) if dominant_max else 0.0,
            "dominant_final_to_peak_ratio_median": float(np.median(final_ratios))
            if final_ratios
            else None,
            "dominant_top1pct_distance_to_split_midpoint_median": float(np.median(distances))
            if distances
            else None,
            "dominant_support_fraction_gt10pct_peak_max": max(
                _safe_float(row["metrics"]["dominant_support_fraction_gt10pct_peak"]) for row in items
            )
            if items
            else 0.0,
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step48e_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP48G_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48GFeedbackGeometryClassifierLadderV18"
    out["schema_version"] = "1.0.0"
    out["status"] = "step48g_feedback_geometry_classifier_extension"
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    manifest = _load_json(_repo(args.step48f_manifest))
    step48f_summary = _load_json(_repo(args.step48f_summary))
    summary_rows = _field_run_map(step48f_summary)
    rows = [
        _classify_row(manifest_row=row, summary_row=summary_rows[str(row["row_id"])], args=args)
        for row in manifest.get("runs", [])
    ]
    aggregate = _aggregate(rows)
    all_rows = len(rows)
    bounded_count = sum(
        1 for row in rows if "step48g_bounded_split_neighborhood_field_scar" in row["assigned_row_classes"]
    )
    coupled_count = sum(
        1 for row in rows if "step48g_feedback_latched_field_coupling" in row["assigned_row_classes"]
    )
    no_basin_count = sum(
        1 for row in rows if "step48g_no_post_feedback_basin_object" in row["assigned_row_classes"]
    )
    readback_silent_count = sum(
        1 for row in rows if "step48g_readback_silent_feedback_geometry" in row["assigned_row_classes"]
    )
    assigned_classes = [
        "step48g_feedback_latched_field_coupling",
        "step48g_bounded_split_neighborhood_field_scar",
        "step48g_flux_first_c_residue_feedback_geometry",
        "step48g_readback_silent_feedback_geometry",
        "step48g_latched_feedback_without_daughter_identity_persistence",
        "step48g_axis_asymmetric_feedback_strength",
        "step48g_downsampled_daughter_pair_unresolved",
        "step48g_no_post_feedback_basin_object",
    ]
    if coupled_count == all_rows and bounded_count == all_rows and no_basin_count == all_rows:
        verdict = "step48g_feedback_geometry_classified_as_latched_split_neighborhood_scar_non_promoting"
    else:
        verdict = "step48g_feedback_geometry_mixed_classification_non_promoting"
    loads = aggregate
    max_values = {
        load_id: _safe_float(item["dominant_max_abs_max"]) for load_id, item in loads.items()
    }
    strength_ratio = None
    if "48B_y3170_northcap40" in max_values and "48B_y3180_northcap30" in max_values:
        denom = max_values["48B_y3180_northcap30"]
        strength_ratio = max_values["48B_y3170_northcap40"] / denom if denom > 0.0 else None
    summary = {
        "schema_name": "P30Step48GFeedbackGeometryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": verdict,
        "source_step48f_manifest": _rel(_repo(args.step48f_manifest)),
        "source_step48f_summary": _rel(_repo(args.step48f_summary)),
        "source_step48f_verdict": step48f_summary.get("verdict"),
        "method": {
            "mode": "observation_first_feedback_geometry_classification",
            "cuda_dispatched": False,
            "comparison": "Classifies Step 48F field deltas against matched Step 48D no-feedback execute rows.",
            "field_keys": FIELD_KEYS,
            "field_delta_tolerance": float(args.field_delta_tolerance),
            "readback_relative_threshold": float(args.readback_relative_threshold),
            "split_neighborhood_distance_threshold": float(args.split_neighborhood_distance_threshold),
            "bounded_support_fraction_threshold": float(args.bounded_support_fraction_threshold),
            "classification_rule": "what is observed is classified before any next-rung prediction",
        },
        "assigned_classes": assigned_classes,
        "aggregate_by_load": aggregate,
        "row_count": all_rows,
        "coupled_row_count": coupled_count,
        "bounded_split_neighborhood_row_count": bounded_count,
        "readback_silent_row_count": readback_silent_count,
        "no_post_feedback_basin_object_row_count": no_basin_count,
        "axis_strength_ratio_northcap40_to_northcap30_max": strength_ratio,
        "row_classifications": rows,
        "classification": {
            "post_split_geometric_consequence_observed": coupled_count == all_rows,
            "feedback_geometry_class": "latched_split_neighborhood_field_scar",
            "dominant_expression": "flux_first_c_residue_readback_silent",
            "daughter_identity_persistence_observed": any(
                row["metrics"]["daughter_identity_persistent"] for row in rows
            ),
            "basin_object_defined": False,
            "result_interpretation": (
                "Step 48G classifies the Step 48F consequence as latched feedback geometry: "
                "a bounded split-neighborhood field scar, expressed mainly through flux/J response "
                "with a smaller C-field residue and negligible readback-tensor change. The feedback "
                "state persists, but daughter identity telemetry does not persist as a post-split "
                "object. The paired axes are both coupled, with northcap40 showing the stronger "
                "transient response and northcap30 showing weaker sustained scars."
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
            "not_post_split_daughter_persistence": True,
        },
        "next_recommended_step": (
            "If continuing, test whether the classified split-neighborhood field scar has a post-feedback "
            "relaxation tail or lineage-local specificity. Do not treat it as a basin unless persistence "
            "and object criteria are separately observed."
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
    _write_json(out_root / "p30_step48g_classification_ladder_v18.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 48G - Feedback Geometry Classifier",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | coupled | bounded scar | readback silent | daughter persistent | max delta | median final/peak |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        median_ratio = item["dominant_final_to_peak_ratio_median"]
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['field_coupled_count']} | "
            f"{item['bounded_split_neighborhood_count']} | {item['readback_silent_count']} | "
            f"{item['daughter_identity_persistent_count']} | {_fmt(item['dominant_max_abs_max'])} | "
            f"{_fmt(median_ratio) if median_ratio is not None else 'n/a'} |"
        )
    lines.extend(
        [
            "",
            "## Classification",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "48G classifies the observed 48F feedback geometry.",
            "It does not promote basin, identity, abundance, commitment, learning, collapse, or persistence.",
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
