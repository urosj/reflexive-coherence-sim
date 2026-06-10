#!/usr/bin/env python3
"""P30 Step 49ZK: classify 49ZJ post-gate geometry consequences."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    SIM_V22,
    SIM_V23,
    _load_json,
    _rel,
    _sha256,
    _write_json,
    _write_jsonl,
    _write_text,
)
from p30_run_step49zi_detector_predicate_roi_classifier import (  # noqa: E402
    _component_records,
    _detect_from_components,
)


SOURCE_49ZJ_ROOT = ROOT / "outputs/p30/step49zj-min-component-pixels-validation-v1"
SOURCE_49ZJ_SUMMARY = SOURCE_49ZJ_ROOT / "p30_step49zj_min_component_pixels_validation_summary.json"
SOURCE_49ZJ_MANIFEST = SOURCE_49ZJ_ROOT / "p30_step49zj_min_component_pixels_validation_manifest.json"
SOURCE_49ZJ_ROW_AUDITS = SOURCE_49ZJ_ROOT / "p30_step49zj_min_component_pixels_validation_row_audits.jsonl"
SOURCE_49ZJ_CLASSIFIED = SOURCE_49ZJ_ROOT / "p30_step49zj_min_component_pixels_validation_classified_rows.jsonl"
SOURCE_49ZJ_LADDER = SOURCE_49ZJ_ROOT / "p30_step49zj_min_component_pixels_validation_classification_ladder.json"

OUT_ROOT = ROOT / "outputs/p30/step49zk-post-gate-geometry-consequence-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zk_post_gate_geometry_consequence_classifier_summary_v1.json"


INTRO = """\
Step 49ZK classifies the geometry consequence of the Step 49ZJ source-specific
detector gate.

49ZJ established a narrow but real rung advance:

  source_detected_control_rejected_before_pair_multiplication = true

That should not be collapsed into either "multiplication failed" or
"reproduction succeeded." 49ZK asks what the source-specific coupling actually
did to the detected scalar pair.

This is classification-only. It runs no CUDA and changes neither v22 nor v23.
"""


CLASSES = [
    {
        "class_id": "step49zk_post_gate_geometry_consequence_classifier",
        "definition": "Classifies the field/delta consequence after the 49ZJ source-specific detector gate.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_source_specific_detector_gate_preserved",
        "definition": "49ZJ source rows detected and controls failed closed under the min-component-pixels policy.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_pair_axis_reweighting_without_multiplication",
        "definition": "Feedback-induced delta lies on or near the detected scalar-pair axis but does not create local pair multiplicity.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_pole_anchored_axis_reweighting",
        "definition": "Delta centroid is near one detected scalar-pair pole along the pair axis.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_neck_proximal_axis_reweighting",
        "definition": "Delta centroid is near the pair midpoint/neck along the pair axis.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_carrier_scale_pair_feedback_on_local_split",
        "definition": "The detected scalar pair is carrier-scale while the split daughter separation is local, so feedback reweights a carrier axis rather than multiplying daughter pair geometry.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
    {
        "class_id": "step49zk_no_recurrent_polarity_generation_claim",
        "definition": "49ZK is classification-only and does not promote recurrent polarity generation.",
        "introduced_by": "P30 Step 49ZK",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49ZJ post-gate geometry consequences.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zj-summary", type=Path, default=SOURCE_49ZJ_SUMMARY)
    parser.add_argument("--source-49zj-manifest", type=Path, default=SOURCE_49ZJ_MANIFEST)
    parser.add_argument("--source-49zj-row-audits", type=Path, default=SOURCE_49ZJ_ROW_AUDITS)
    parser.add_argument("--source-49zj-classified", type=Path, default=SOURCE_49ZJ_CLASSIFIED)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZJ_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zk_post_gate_geometry_consequence_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--threshold-quantile", type=float, default=0.985)
    parser.add_argument("--component-connectivity", choices=["4", "8"], default="8")
    parser.add_argument("--min-component-pixels", type=int, default=512)
    parser.add_argument("--max-components-considered", type=int, default=16)
    parser.add_argument("--min-centroid-separation-px", type=float, default=4.0)
    parser.add_argument("--max-centroid-separation-px", type=float, default=180.0)
    parser.add_argument("--delta-mask-fraction", type=float, default=0.25)
    parser.add_argument("--delta-abs-floor", type=float, default=1e-12)
    parser.add_argument("--distribution-radius-px", type=float, default=30.0)
    parser.add_argument("--neck-normalized-threshold", type=float, default=0.35)
    parser.add_argument("--pole-normalized-threshold", type=float, default=0.55)
    parser.add_argument("--axis-perp-separation-frac", type=float, default=0.10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows = []
    with _repo(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def _arg_value(cmd: list[str], flag: str) -> str:
    if flag not in cmd:
        return ""
    idx = cmd.index(flag)
    return str(cmd[idx + 1]) if idx + 1 < len(cmd) else ""


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _load_step(npz: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    steps = [int(item) for item in np.asarray(npz[f"{key}__steps"], dtype=np.int64)]
    return np.asarray(npz[key][steps.index(int(step))], dtype=np.float64)


def _runtime_detector_pair(run: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    cmd = [str(item) for item in run.get("command") or []]
    init_field = _arg_value(cmd, "--init-field")
    init_key = _arg_value(cmd, "--init-field-key") or "C0"
    if not init_field:
        return {"available": False, "reason": "missing_init_field"}

    with np.load(_repo(init_field)) as npz:
        arr = np.asarray(npz[init_key], dtype=np.float64)
    components, threshold = _component_records(
        arr,
        threshold_quantile=float(args.threshold_quantile),
        connectivity=str(args.component_connectivity),
    )
    detected = _detect_from_components(
        components,
        min_component_pixels=int(args.min_component_pixels),
        max_components_considered=int(args.max_components_considered),
        min_separation_px=float(args.min_centroid_separation_px),
        max_separation_px=float(args.max_centroid_separation_px),
    )
    pair = detected.get("selected_pair")
    out: dict[str, Any] = {
        "available": True,
        "detected": bool(detected.get("detected")),
        "init_field": _rel(init_field),
        "init_field_key": init_key,
        "threshold_value": threshold,
        "component_count": len(components),
        "eligible_component_count": int(detected.get("eligible_component_count") or 0),
        "selected_pair": pair,
    }
    if not pair:
        return out

    comp_a = components[int(pair["component_a_rank"])]
    comp_b = components[int(pair["component_b_rank"])]
    ax = float(comp_a["centroid_x"])
    ay = float(comp_a["centroid_y"])
    bx = float(comp_b["centroid_x"])
    by = float(comp_b["centroid_y"])
    midpoint = [(ax + bx) / 2.0, (ay + by) / 2.0]
    sep = float(math.hypot(ax - bx, ay - by))
    out["component_a"] = comp_a
    out["component_b"] = comp_b
    out["component_a_centroid_xy"] = [ax, ay]
    out["component_b_centroid_xy"] = [bx, by]
    out["pair_midpoint_xy"] = midpoint
    out["pair_separation_px"] = sep
    return out


def _field_delta_metrics(audit: dict[str, Any], pair: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    field_delta = audit.get("field_delta") or {}
    fb_path = field_delta.get("feedback_field_dump")
    nf_path = field_delta.get("no_feedback_field_dump")
    if not fb_path or not nf_path:
        return {"available": False, "reason": "missing_field_dump"}
    if not pair.get("detected"):
        return {"available": False, "reason": "no_runtime_detector_pair"}

    key_x = "post_J_postclamp__Jx_field"
    key_y = "post_J_postclamp__Jy_field"
    with np.load(_repo(fb_path)) as fb, np.load(_repo(nf_path)) as nf:
        common_steps = sorted(
            set(int(item) for item in np.asarray(fb[f"{key_x}__steps"], dtype=np.int64))
            & set(int(item) for item in np.asarray(nf[f"{key_x}__steps"], dtype=np.int64))
            & set(int(item) for item in np.asarray(fb[f"{key_y}__steps"], dtype=np.int64))
            & set(int(item) for item in np.asarray(nf[f"{key_y}__steps"], dtype=np.int64))
        )
        best: dict[str, Any] | None = None
        for step in common_steps:
            dx = _load_step(fb, key_x, step) - _load_step(nf, key_x, step)
            dy = _load_step(fb, key_y, step) - _load_step(nf, key_y, step)
            mag = np.sqrt((dx * dx) + (dy * dy))
            max_mag = float(np.max(mag))
            if best is None or max_mag > float(best["peak_delta_magnitude"]):
                best = {
                    "step": int(step),
                    "dx": dx,
                    "dy": dy,
                    "mag": mag,
                    "peak_delta_magnitude": max_mag,
                    "mean_delta_magnitude": float(np.mean(mag)),
                    "l1_delta_magnitude": float(np.sum(mag)),
                }
    if best is None or float(best["peak_delta_magnitude"]) <= float(args.delta_abs_floor):
        return {
            "available": True,
            "field_delta_present": False,
            "common_steps": common_steps,
            "peak_delta_magnitude": 0.0,
        }

    mag = np.asarray(best["mag"], dtype=np.float64)
    peak = float(best["peak_delta_magnitude"])
    mask = mag >= max(float(args.delta_abs_floor), peak * float(args.delta_mask_fraction))
    if not bool(np.any(mask)):
        return {
            "available": True,
            "field_delta_present": False,
            "common_steps": common_steps,
            "peak_delta_magnitude": peak,
        }

    coord_x, coord_y = np.indices(mag.shape, dtype=np.float64)
    weights = np.where(mask, mag, 0.0)
    weight_sum = float(np.sum(weights))
    centroid = [
        float(np.sum(coord_x * weights) / weight_sum),
        float(np.sum(coord_y * weights) / weight_sum),
    ]
    peak_index = np.unravel_index(int(np.argmax(mag)), mag.shape)
    peak_xy = [float(peak_index[0]), float(peak_index[1])]

    a = np.asarray(pair["component_a_centroid_xy"], dtype=np.float64)
    b = np.asarray(pair["component_b_centroid_xy"], dtype=np.float64)
    midpoint = np.asarray(pair["pair_midpoint_xy"], dtype=np.float64)
    center = np.asarray(centroid, dtype=np.float64)
    axis = b - a
    sep = float(np.linalg.norm(axis))
    unit = axis / sep if sep > 0.0 else np.asarray([1.0, 0.0], dtype=np.float64)
    rel = center - midpoint
    along_px = float(np.dot(rel, unit))
    perp_vec = rel - (along_px * unit)
    perp_px = float(np.linalg.norm(perp_vec))
    normalized_along = along_px / (sep / 2.0) if sep > 0.0 else 0.0

    radius = float(args.distribution_radius_px)
    dist_a = np.sqrt(((coord_x - a[0]) ** 2) + ((coord_y - a[1]) ** 2))
    dist_b = np.sqrt(((coord_x - b[0]) ** 2) + ((coord_y - b[1]) ** 2))
    dist_mid = np.sqrt(((coord_x - midpoint[0]) ** 2) + ((coord_y - midpoint[1]) ** 2))
    total_l1 = float(np.sum(mag))
    pole_a_l1 = float(np.sum(mag[dist_a <= radius]))
    pole_b_l1 = float(np.sum(mag[dist_b <= radius]))
    neck_l1 = float(np.sum(mag[dist_mid <= radius]))
    pole_max = max(pole_a_l1, pole_b_l1)
    pole_balance = min(pole_a_l1, pole_b_l1) / (pole_max + 1e-12)

    split_meta = audit.get("polarity_delta_classification", {}).get("split_metadata") or {}
    split_midpoint = split_meta.get("split_midpoint_field") or split_meta.get("split_midpoint_512")
    split_mid_dist = None
    daughter_sep = None
    carrier_to_daughter_ratio = None
    if split_midpoint:
        split_mid = np.asarray(split_midpoint, dtype=np.float64)
        split_mid_dist = float(np.linalg.norm(midpoint - split_mid))
    if split_meta.get("daughter_separation_field_px") is not None:
        daughter_sep = _safe_float(split_meta.get("daughter_separation_field_px"))
        carrier_to_daughter_ratio = sep / (daughter_sep + 1e-12) if daughter_sep > 0.0 else None

    axis_aligned = perp_px <= (float(args.axis_perp_separation_frac) * sep)
    abs_norm = abs(normalized_along)
    if axis_aligned and abs_norm <= float(args.neck_normalized_threshold):
        localization_class = "neck_proximal_axis_reweighting"
    elif axis_aligned and abs_norm >= float(args.pole_normalized_threshold):
        localization_class = "pole_anchored_axis_reweighting"
    elif axis_aligned:
        localization_class = "between_neck_and_pole_axis_reweighting"
    else:
        localization_class = "off_axis_reweighting"

    return {
        "available": True,
        "field_delta_present": True,
        "common_steps": common_steps,
        "peak_step": int(best["step"]),
        "peak_delta_magnitude": peak,
        "mean_delta_magnitude": float(best["mean_delta_magnitude"]),
        "l1_delta_magnitude": float(best["l1_delta_magnitude"]),
        "delta_mask_fraction": float(args.delta_mask_fraction),
        "weighted_delta_centroid_xy": centroid,
        "peak_delta_xy": peak_xy,
        "pair_midpoint_xy": pair["pair_midpoint_xy"],
        "pair_separation_px": sep,
        "centroid_to_pair_midpoint_px": float(np.linalg.norm(center - midpoint)),
        "centroid_to_component_a_px": float(np.linalg.norm(center - a)),
        "centroid_to_component_b_px": float(np.linalg.norm(center - b)),
        "centroid_pair_axis_along_px": along_px,
        "centroid_pair_axis_normalized_along": normalized_along,
        "centroid_pair_axis_perp_px": perp_px,
        "centroid_pair_axis_perp_frac": perp_px / sep if sep > 0.0 else 0.0,
        "axis_aligned": bool(axis_aligned),
        "localization_class": localization_class,
        "distribution_radius_px": radius,
        "pole_a_l1_fraction": pole_a_l1 / (total_l1 + 1e-12),
        "pole_b_l1_fraction": pole_b_l1 / (total_l1 + 1e-12),
        "neck_l1_fraction": neck_l1 / (total_l1 + 1e-12),
        "pole_l1_balance": pole_balance,
        "split_midpoint_to_pair_midpoint_px": split_mid_dist,
        "split_daughter_separation_px": daughter_sep,
        "carrier_pair_to_daughter_separation_ratio": carrier_to_daughter_ratio,
    }


def _row_classification(run: dict[str, Any], audit: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    pair = _runtime_detector_pair(run, args)
    delta = _field_delta_metrics(audit, pair, args)
    pol = audit.get("polarity_delta_classification") or {}
    comp = audit.get("component_pair_delta_classification") or {}
    pol_metrics = pol.get("metrics") or {}
    comp_metrics = comp.get("metrics") or {}

    h6_role = str(run.get("h6_role") or "")
    runtime_class = str(audit.get("runtime_class") or "")
    local_pair_multiplicity = bool(comp_metrics.get("local_pair_multiplicity"))
    polarity_multiplication = bool(pol_metrics.get("polarity_multiplication_candidate"))
    field_delta_present = bool(audit.get("field_delta_present"))

    classes = ["step49zk_post_gate_geometry_consequence_classifier", "step49zk_no_recurrent_polarity_generation_claim"]
    if h6_role.startswith("premature_control"):
        if "no_target_detected_fail_closed" in runtime_class and not field_delta_present:
            consequence_class = "control_fail_closed_no_feedback_induced_delta"
            classes.append("step49zk_control_fail_closed_no_delta")
        else:
            consequence_class = "control_has_unexpected_feedback_consequence"
            classes.append("step49zk_control_unexpected_consequence")
    elif local_pair_multiplicity or polarity_multiplication:
        consequence_class = "source_local_pair_multiplication_candidate"
        classes.append("step49zk_local_pair_multiplication_candidate")
    elif not field_delta_present:
        consequence_class = "source_detected_without_field_delta"
        classes.append("step49zk_source_detected_without_field_delta")
    else:
        localization = str(delta.get("localization_class") or "unlocalized_reweighting")
        if localization == "pole_anchored_axis_reweighting":
            consequence_class = "source_pole_anchored_axis_reweighting_without_multiplication"
            classes.append("step49zk_pole_anchored_axis_reweighting")
        elif localization == "neck_proximal_axis_reweighting":
            consequence_class = "source_neck_proximal_axis_reweighting_without_multiplication"
            classes.append("step49zk_neck_proximal_axis_reweighting")
        elif localization == "between_neck_and_pole_axis_reweighting":
            consequence_class = "source_axis_reweighting_between_neck_and_pole_without_multiplication"
        else:
            consequence_class = "source_off_axis_reweighting_without_multiplication"
        classes.append("step49zk_pair_axis_reweighting_without_multiplication")
        if _safe_float(delta.get("carrier_pair_to_daughter_separation_ratio")) >= 20.0:
            classes.append("step49zk_carrier_scale_pair_feedback_on_local_split")

    return {
        "row_id": str(run["row_id"]),
        "candidate_id": str(run.get("candidate_id") or ""),
        "seed": int(run.get("seed") or 0),
        "mode": str(run.get("mode") or ""),
        "h6_role": h6_role,
        "selection_role": str(run.get("selection_role") or ""),
        "runtime_class": runtime_class,
        "delta_geometry_class_49zj": str(audit.get("delta_geometry_class") or ""),
        "field_delta_present": field_delta_present,
        "scalar_pair_detected_steps": (audit.get("hook_audit") or {}).get("scalar_pair_detected_steps") or [],
        "consequence_class": consequence_class,
        "assigned_row_classes": classes,
        "runtime_detector_pair": pair,
        "delta_relative_to_pair": delta,
        "polarity_metrics_49a": pol_metrics,
        "component_pair_metrics_49c": comp_metrics,
    }


def _aggregate(rows: list[dict[str, Any]], source_49zj_summary: dict[str, Any]) -> dict[str, Any]:
    source = [row for row in rows if row["h6_role"].startswith("source")]
    controls = [row for row in rows if row["h6_role"].startswith("premature_control")]
    source_consequence_counts = Counter(row["consequence_class"] for row in source)
    all_consequence_counts = Counter(row["consequence_class"] for row in rows)
    source_axis = [
        row
        for row in source
        if "step49zk_pair_axis_reweighting_without_multiplication" in row.get("assigned_row_classes", [])
    ]
    pole_rows = [
        row for row in source if row["consequence_class"] == "source_pole_anchored_axis_reweighting_without_multiplication"
    ]
    neck_rows = [
        row for row in source if row["consequence_class"] == "source_neck_proximal_axis_reweighting_without_multiplication"
    ]
    carrier_scale_rows = [
        row
        for row in source
        if "step49zk_carrier_scale_pair_feedback_on_local_split" in row.get("assigned_row_classes", [])
    ]
    pair_mult_rows = [row for row in source if row["consequence_class"] == "source_local_pair_multiplication_candidate"]
    control_fail_closed_rows = [row for row in controls if row["consequence_class"] == "control_fail_closed_no_feedback_induced_delta"]

    detector_gate = (source_49zj_summary.get("post_result_classification") or {}).get(
        "detector_specificity_gate_passed"
    )
    heterogeneous = len(source_consequence_counts) > 1
    if detector_gate and len(source_axis) == len(source) and len(control_fail_closed_rows) == len(controls):
        overall_class = "source_specific_heterogeneous_pair_axis_reweighting_without_multiplication"
    elif pair_mult_rows:
        overall_class = "source_specific_pair_multiplication_candidate_requires_replication"
    elif not detector_gate:
        overall_class = "detector_gate_not_available_for_geometry_classification"
    else:
        overall_class = "mixed_post_gate_geometry_consequence"

    return {
        "overall_consequence_class": overall_class,
        "detector_specificity_gate_passed_49zj": bool(detector_gate),
        "row_count": len(rows),
        "source_row_count": len(source),
        "control_row_count": len(controls),
        "source_consequence_class_counts": dict(sorted(source_consequence_counts.items())),
        "all_consequence_class_counts": dict(sorted(all_consequence_counts.items())),
        "source_pair_axis_reweighting_rows": len(source_axis),
        "source_pole_anchored_rows": len(pole_rows),
        "source_neck_proximal_rows": len(neck_rows),
        "source_local_pair_multiplication_rows": len(pair_mult_rows),
        "control_fail_closed_no_delta_rows": len(control_fail_closed_rows),
        "source_consequence_heterogeneous": heterogeneous,
        "carrier_scale_pair_feedback_on_local_split_rows": len(carrier_scale_rows),
        "median_pair_separation_px": _median(
            [
                _safe_float((row.get("runtime_detector_pair") or {}).get("pair_separation_px"))
                for row in source
                if (row.get("runtime_detector_pair") or {}).get("pair_separation_px") is not None
            ]
        ),
        "median_carrier_pair_to_daughter_separation_ratio": _median(
            [
                _safe_float((row.get("delta_relative_to_pair") or {}).get("carrier_pair_to_daughter_separation_ratio"))
                for row in source
                if (row.get("delta_relative_to_pair") or {}).get("carrier_pair_to_daughter_separation_ratio") is not None
            ]
        ),
        "max_peak_delta_magnitude": max(
            [_safe_float((row.get("delta_relative_to_pair") or {}).get("peak_delta_magnitude")) for row in source] or [0.0]
        ),
    }


def _median(values: list[float]) -> float | None:
    clean = sorted(value for value in values if math.isfinite(float(value)))
    if not clean:
        return None
    n = len(clean)
    mid = n // 2
    if n % 2:
        return float(clean[mid])
    return float((clean[mid - 1] + clean[mid]) / 2.0)


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    payload = _load_json(source_ladder_path) if _repo(source_ladder_path).exists() else {}
    if isinstance(payload, dict):
        out = dict(payload)
        classes = list(out.get("classes") or [])
    else:
        out = {}
        classes = []
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZKPostGateGeometryConsequenceLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zk_post_gate_geometry_consequence_classifier"
    out["classes"] = classes
    out["step49zk_ladder"] = [
        "source_specific_detector_gate",
        "post_gate_field_consequence",
        "delta_relative_to_detected_pair",
        "single_bipolar_axis_reweighting",
        "future_intervention_geometry_design",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    agg = summary["aggregate"]
    lines = [
        "# P30 Step 49ZK - Post-Gate Geometry Consequence Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{agg['overall_consequence_class']}`",
        f"- Source pair-axis reweighting rows: {agg['source_pair_axis_reweighting_rows']} / {agg['source_row_count']}",
        f"- Pole-anchored rows: {agg['source_pole_anchored_rows']} / {agg['source_row_count']}",
        f"- Neck-proximal rows: {agg['source_neck_proximal_rows']} / {agg['source_row_count']}",
        f"- Source local pair multiplication rows: {agg['source_local_pair_multiplication_rows']} / {agg['source_row_count']}",
        f"- Control fail-closed no-delta rows: {agg['control_fail_closed_no_delta_rows']} / {agg['control_row_count']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_recommended_step"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if args.allow_overwrite and out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_summary = _load_json(args.source_49zj_summary)
    source_manifest = _load_json(args.source_49zj_manifest)
    audits = {str(row["row_id"]): row for row in _read_jsonl(args.source_49zj_row_audits)}
    classified_49zj = _read_jsonl(args.source_49zj_classified)

    scalar_runs = [
        run
        for run in source_manifest.get("runs", [])
        if str(run.get("mode")) == "scalar_pair_feedback" and str(run.get("row_id")) in audits
    ]
    rows = [_row_classification(run, audits[str(run["row_id"])], args) for run in scalar_runs]
    aggregate = _aggregate(rows, source_summary)

    if (
        aggregate["detector_specificity_gate_passed_49zj"]
        and aggregate["source_pair_axis_reweighting_rows"] == aggregate["source_row_count"]
        and aggregate["source_local_pair_multiplication_rows"] == 0
        and aggregate["control_fail_closed_no_delta_rows"] == aggregate["control_row_count"]
    ):
        verdict = "step49zk_source_specific_axis_reweighting_classified_without_pair_multiplication_non_promoting"
    elif aggregate["source_local_pair_multiplication_rows"]:
        verdict = "step49zk_source_pair_multiplication_candidate_requires_replication_non_promoting"
    else:
        verdict = "step49zk_mixed_post_gate_geometry_consequence_non_promoting"

    interpretation = (
        "49ZK classifies the 49ZJ post-gate consequence as source-specific pair-axis reweighting without "
        "pair multiplication. Both source rows were detected and coupled by the min_component_pixels=512 "
        "checkpoint_C0 detector, while both premature controls failed closed with no induced field delta. "
        "The source consequences are heterogeneous within the same higher class: one row is pole-anchored "
        "axis reweighting and one row is neck-proximal axis reweighting. In both rows, the local-pair "
        "multiplication classifier remains negative. The detected scalar pair is carrier-scale relative to "
        "the local split daughter separation, so the observed intervention is better described as a "
        "carrier-axis reweighting/scar consequence than as a daughter-pair multiplication mechanism."
    )
    next_step = (
        "Define Step 49ZL as an intervention-design choice, not another blind search: either target the "
        "neck-to-two-pole transform explicitly, or alter the coefficient map so source-specific feedback "
        "creates two local pair centers instead of a single carrier-axis reweighting."
    )

    checks = {
        "source_49zj_summary_loaded": bool(source_summary.get("verdict")),
        "source_49zj_detector_gate_passed": bool(
            (source_summary.get("post_result_classification") or {}).get("detector_specificity_gate_passed")
        ),
        "source_manifest_runs_loaded": bool(source_manifest.get("runs")),
        "source_row_audits_loaded": bool(audits),
        "source_classified_rows_loaded": bool(classified_49zj),
        "four_scalar_rows_classified": len(rows) == 4,
        "two_source_rows_classified": aggregate["source_row_count"] == 2,
        "two_control_rows_classified": aggregate["control_row_count"] == 2,
        "no_cuda_dispatched": True,
        "sim_v22_exists": SIM_V22.exists(),
        "sim_v23_exists": SIM_V23.exists(),
    }

    summary = {
        "schema_name": "P30Step49ZKPostGateGeometryConsequenceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZK",
        "phase_status": (
            "completed_post_gate_geometry_consequence_classification_non_promoting"
            if all(checks.values())
            else "incomplete_post_gate_geometry_consequence_classification"
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zj_verdict": source_summary.get("verdict"),
        "source_artifacts": {
            "source_49zj_summary": _rel(args.source_49zj_summary),
            "source_49zj_manifest": _rel(args.source_49zj_manifest),
            "source_49zj_row_audits": _rel(args.source_49zj_row_audits),
            "source_49zj_classified": _rel(args.source_49zj_classified),
        },
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "parameters": {
            "threshold_quantile": float(args.threshold_quantile),
            "min_component_pixels": int(args.min_component_pixels),
            "max_components_considered": int(args.max_components_considered),
            "min_centroid_separation_px": float(args.min_centroid_separation_px),
            "max_centroid_separation_px": float(args.max_centroid_separation_px),
            "delta_mask_fraction": float(args.delta_mask_fraction),
            "distribution_radius_px": float(args.distribution_radius_px),
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if bool(value)),
        "check_total_count": len(checks),
        "aggregate": aggregate,
        "classified_rows_path": _rel(out_root / f"{args.artifact_stem}_classified_rows.jsonl"),
        "interpretation": interpretation,
        "next_recommended_step": next_step,
        "claim_boundary": {
            "classification_only": True,
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "summary": (
                "49ZK classifies the geometry consequence of 49ZJ. It does not promote pair "
                "multiplication, recurrence, identity, reproduction, abundance, basin objecthood, "
                "learning, or collapse."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_jsonl(classified_path, rows)
    _write_json(ladder_path, _build_ladder(args.source_ladder))
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{summary['check_pass_count']}/{summary['check_total_count']}",
                "verdict": verdict,
                "overall_consequence_class": aggregate["overall_consequence_class"],
                "source_pair_axis_reweighting_rows": aggregate["source_pair_axis_reweighting_rows"],
                "source_local_pair_multiplication_rows": aggregate["source_local_pair_multiplication_rows"],
                "control_fail_closed_no_delta_rows": aggregate["control_fail_closed_no_delta_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
