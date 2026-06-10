#!/usr/bin/env python3
"""P30 Step 49C: classify Step 49B polarity-multiplication candidates."""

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
from p30_run_step49a_polarity_transform_audit import (  # noqa: E402
    JX_KEY,
    JY_KEY,
    _divergence,
    _principal_axis,
    _repo,
    _roi_slices,
    _safe_float,
    _unit,
)


STEP49B_SUMMARY = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/"
    / "p30_step49b_resolvable_polarity_probe_summary.json"
)
STEP49B_FEEDBACK_SUMMARY = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/feedback_execute/"
    / "p30_step49b_feedback_execute_summary.json"
)
STEP49B_LADDER = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/"
    / "p30_step49b_classification_ladder_v20.json"
)
OUT_ROOT = ROOT / "outputs/p30/step49c-polarity-multiplication-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49c_polarity_multiplication_classifier_summary_v1.json"


STEP49C_INTRO = """\
Step 49C keeps the observation-first method after the native-resolution 49B
result.

49B reached a candidate rung: some rows became resolved bipolar transform
candidates, and two northcap30 rows became polarity multiplication candidates.
49C does not predict that those candidates are meaningful identity splits. It
asks what kind of multiplicity was actually observed.

The classifier opens the native-resolution delta-J fields and asks whether the
signed components form multiple local opposite-polarity pairs. That separates:

  a resolved two-lobe / long-axis bipolar scar,
  fragmented polarity texture without transform,
  local polarity-pair multiplicity candidate.

This is still a post-split geometry classification. It does not promote basin,
identity, abundance, learning, collapse, or recurrent polarity generation.
"""


STEP49C_CLASSES = [
    {
        "class_id": "step49c_polarity_multiplication_component_classifier",
        "definition": "49C classifies Step 49B native-resolution polarity candidates by local signed-component pairing.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_local_polarity_pair_multiplicity_candidate",
        "definition": "Post-split delta geometry contains at least two separated local opposite-sign component pairs.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_resolved_local_polarity_pair_multiplicity_candidate",
        "definition": "Local polarity-pair multiplicity occurs in a row that also passed Step 49B resolved bipolar-transform classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_component_pair_texture_without_resolved_transform",
        "definition": "Local opposite-sign component pairs are present, but the row did not pass Step 49B resolved bipolar-transform classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_resolved_single_bipolar_transform_without_pair_multiplication",
        "definition": "Post-split delta geometry is a resolved bipolar transform candidate but does not organize into multiple local polarity pairs.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_fragmented_polarity_components_without_resolved_transform",
        "definition": "Post-split delta geometry contains signed component fragments but lacks resolved bipolar transform structure.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_unresolved_polarity_scar_after_native_readback",
        "definition": "Native-resolution polarity remains an unresolved split-neighborhood scar under 49C component pairing.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_northcap30_pair_multiplicity_family_candidate",
        "definition": "The northcap30 family expresses local polarity-pair multiplicity in at least two tested rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
    {
        "class_id": "step49c_no_recurrent_polarity_generation_yet",
        "definition": "49C classifies a candidate family but does not test repeatable/recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49C",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 49B polarity-multiplication candidates by local component pairing.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step49b-summary", type=Path, default=STEP49B_SUMMARY)
    parser.add_argument("--step49b-feedback-summary", type=Path, default=STEP49B_FEEDBACK_SUMMARY)
    parser.add_argument("--step49b-ladder", type=Path, default=STEP49B_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49c_polarity_multiplication_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    return parser.parse_args()


def _distance(a: list[float], b: list[float]) -> float:
    return float(math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])))


def _component_records(
    mask: np.ndarray,
    weights: np.ndarray,
    *,
    offset_x: int,
    offset_y: int,
    min_pixels: int,
) -> list[dict[str, Any]]:
    seen = np.zeros(mask.shape, dtype=bool)
    height, width = mask.shape
    records: list[dict[str, Any]] = []
    for y in range(height):
        for x in range(width):
            if seen[y, x] or not bool(mask[y, x]):
                continue
            stack = [(y, x)]
            seen[y, x] = True
            pixels: list[tuple[int, int]] = []
            while stack:
                cy, cx = stack.pop()
                pixels.append((cy, cx))
                for ny in (cy - 1, cy, cy + 1):
                    for nx in (cx - 1, cx, cx + 1):
                        if ny == cy and nx == cx:
                            continue
                        if 0 <= ny < height and 0 <= nx < width and not seen[ny, nx] and bool(mask[ny, nx]):
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if len(pixels) < min_pixels:
                continue
            ys = np.asarray([item[0] for item in pixels], dtype=np.int64)
            xs = np.asarray([item[1] for item in pixels], dtype=np.int64)
            ws = np.asarray(weights[ys, xs], dtype=np.float64)
            total = float(np.sum(ws))
            if total <= 0.0:
                continue
            records.append(
                {
                    "component_id": len(records),
                    "pixel_count": int(len(pixels)),
                    "l1": total,
                    "peak": float(np.max(ws)),
                    "centroid_xy": [
                        float(offset_x + np.sum(xs * ws) / total),
                        float(offset_y + np.sum(ys * ws) / total),
                    ],
                    "bbox_xyxy": [
                        int(offset_x + np.min(xs)),
                        int(offset_y + np.min(ys)),
                        int(offset_x + np.max(xs)),
                        int(offset_y + np.max(ys)),
                    ],
                }
            )
    return sorted(records, key=lambda item: float(item["l1"]), reverse=True)


def _greedy_pairs(
    positives: list[dict[str, Any]],
    negatives: list[dict[str, Any]],
    *,
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for pos in positives:
        for neg in negatives:
            distance = _distance(pos["centroid_xy"], neg["centroid_xy"])
            if distance < float(args.min_local_pair_separation) or distance > float(args.max_local_pair_separation):
                continue
            balance = min(float(pos["l1"]), float(neg["l1"])) / max(float(pos["l1"]), float(neg["l1"]))
            if balance < float(args.min_pair_balance):
                continue
            center = [
                0.5 * (float(pos["centroid_xy"][0]) + float(neg["centroid_xy"][0])),
                0.5 * (float(pos["centroid_xy"][1]) + float(neg["centroid_xy"][1])),
            ]
            score = balance * min(float(pos["l1"]), float(neg["l1"])) / max(distance, 1e-6)
            candidates.append(
                {
                    "positive_component_id": int(pos["component_id"]),
                    "negative_component_id": int(neg["component_id"]),
                    "distance_px": distance,
                    "balance": balance,
                    "pair_l1": float(pos["l1"]) + float(neg["l1"]),
                    "center_xy": center,
                    "score": score,
                }
            )
    selected: list[dict[str, Any]] = []
    used_pos: set[int] = set()
    used_neg: set[int] = set()
    for item in sorted(candidates, key=lambda value: float(value["score"]), reverse=True):
        pos_id = int(item["positive_component_id"])
        neg_id = int(item["negative_component_id"])
        if pos_id in used_pos or neg_id in used_neg:
            continue
        used_pos.add(pos_id)
        used_neg.add(neg_id)
        selected.append(item)
    return selected


def _pair_center_spread(pairs: list[dict[str, Any]]) -> float:
    if len(pairs) < 2:
        return 0.0
    centers = [item["center_xy"] for item in pairs]
    return max(_distance(a, b) for i, a in enumerate(centers) for b in centers[i + 1 :])


def _surface_component_analysis(
    signed: np.ndarray,
    *,
    args: argparse.Namespace,
    offset_x: int,
    offset_y: int,
) -> dict[str, Any]:
    arr = np.asarray(signed, dtype=np.float64)
    pos_max = max(0.0, float(np.nanmax(arr))) if arr.size else 0.0
    neg_max = max(0.0, float(-np.nanmin(arr))) if arr.size else 0.0
    pos_mask = arr >= float(args.sign_threshold_frac) * pos_max if pos_max > 0.0 else np.zeros(arr.shape, dtype=bool)
    neg_mask = arr <= -float(args.sign_threshold_frac) * neg_max if neg_max > 0.0 else np.zeros(arr.shape, dtype=bool)
    pos_weights = np.where(pos_mask, arr, 0.0)
    neg_weights = np.where(neg_mask, -arr, 0.0)
    positives = _component_records(
        pos_mask,
        pos_weights,
        offset_x=offset_x,
        offset_y=offset_y,
        min_pixels=int(args.min_component_pixels),
    )
    negatives = _component_records(
        neg_mask,
        neg_weights,
        offset_x=offset_x,
        offset_y=offset_y,
        min_pixels=int(args.min_component_pixels),
    )
    pairs = _greedy_pairs(positives, negatives, args=args)
    spread = _pair_center_spread(pairs)
    total_l1 = float(sum(item["l1"] for item in positives) + sum(item["l1"] for item in negatives))
    paired_l1 = float(sum(item["pair_l1"] for item in pairs))
    paired_fraction = paired_l1 / total_l1 if total_l1 > 0.0 else 0.0
    pair_multiplicity = bool(
        len(pairs) >= 2
        and spread >= float(args.min_pair_center_spread)
        and paired_fraction >= float(args.min_paired_l1_fraction)
    )
    return {
        "positive_component_count": len(positives),
        "negative_component_count": len(negatives),
        "positive_component_total_l1": float(sum(item["l1"] for item in positives)),
        "negative_component_total_l1": float(sum(item["l1"] for item in negatives)),
        "component_total_l1": total_l1,
        "local_pair_count": len(pairs),
        "local_pair_center_spread_px": spread,
        "local_pair_paired_l1_fraction": paired_fraction,
        "local_pair_multiplicity": pair_multiplicity,
        "top_positive_components": positives[:8],
        "top_negative_components": negatives[:8],
        "local_pairs": pairs[:12],
    }


def _load_delta_fields(summary_row: dict[str, Any], step: int) -> tuple[np.ndarray, np.ndarray]:
    field_delta = summary_row.get("field_delta") or {}
    fb_path = _repo(str(field_delta.get("feedback_field_dump") or ""))
    nf_path = _repo(str(field_delta.get("no_feedback_field_dump") or ""))
    with np.load(fb_path) as fb, np.load(nf_path) as nf:
        fb_steps = [int(value) for value in np.asarray(fb[f"{JX_KEY}__steps"], dtype=np.int64)]
        nf_steps = [int(value) for value in np.asarray(nf[f"{JX_KEY}__steps"], dtype=np.int64)]
        fb_index = {value: index for index, value in enumerate(fb_steps)}
        nf_index = {value: index for index, value in enumerate(nf_steps)}
        if int(step) not in fb_index or int(step) not in nf_index:
            raise ValueError(f"step {step} missing from paired fields for {summary_row['row_id']}")
        d_jx = np.asarray(fb[JX_KEY][fb_index[int(step)]], dtype=np.float64) - np.asarray(
            nf[JX_KEY][nf_index[int(step)]], dtype=np.float64
        )
        d_jy = np.asarray(fb[JY_KEY][fb_index[int(step)]], dtype=np.float64) - np.asarray(
            nf[JY_KEY][nf_index[int(step)]], dtype=np.float64
        )
    return d_jx, d_jy


def _component_surfaces(
    *,
    row: dict[str, Any],
    feedback_summary_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    step = int(row["peak_delta_step"])
    d_jx, d_jy = _load_delta_fields(feedback_summary_row, step)
    split_meta = row["split_metadata"]
    midpoint = split_meta["split_midpoint_field"]
    split_axis = _unit(np.asarray(split_meta["split_axis_xy"], dtype=np.float64))
    y_slice, x_slice = _roi_slices(midpoint, tuple(int(x) for x in d_jx.shape), int(args.roi_radius))
    local_jx = np.asarray(d_jx[y_slice, x_slice], dtype=np.float64)
    local_jy = np.asarray(d_jy[y_slice, x_slice], dtype=np.float64)
    offset_x = int(x_slice.start or 0)
    offset_y = int(y_slice.start or 0)
    principal = _principal_axis(local_jx, local_jy, split_axis)
    surfaces = {
        "principal_projection": local_jx * principal[0] + local_jy * principal[1],
        "split_axis_projection": local_jx * split_axis[0] + local_jy * split_axis[1],
        "divergence_source_sink": _divergence(local_jx, local_jy),
    }
    return {
        name: _surface_component_analysis(surface, args=args, offset_x=offset_x, offset_y=offset_y)
        for name, surface in surfaces.items()
    }


def _feedback_summary_map(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in payload.get("row_feedback_audit", [])}


def _classify_row(
    *,
    row: dict[str, Any],
    feedback_summary_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    surfaces = _component_surfaces(row=row, feedback_summary_row=feedback_summary_row, args=args)
    multiplicity_surfaces = [
        name for name, analysis in surfaces.items() if bool(analysis["local_pair_multiplicity"])
    ]
    local_pair_count_max = max(int(item["local_pair_count"]) for item in surfaces.values())
    pair_spread_max = max(_safe_float(item["local_pair_center_spread_px"]) for item in surfaces.values())
    paired_fraction_max = max(_safe_float(item["local_pair_paired_l1_fraction"]) for item in surfaces.values())
    component_count_max = max(
        int(item["positive_component_count"]) + int(item["negative_component_count"])
        for item in surfaces.values()
    )
    metrics = row["metrics"]
    classes = ["step49c_polarity_multiplication_component_classifier"]
    if multiplicity_surfaces:
        classes.append("step49c_local_polarity_pair_multiplicity_candidate")
        if bool(metrics.get("bipolar_transform_candidate")):
            classes.append("step49c_resolved_local_polarity_pair_multiplicity_candidate")
        else:
            classes.append("step49c_component_pair_texture_without_resolved_transform")
    elif bool(metrics.get("bipolar_transform_candidate")):
        classes.append("step49c_resolved_single_bipolar_transform_without_pair_multiplication")
    elif component_count_max >= 4 or bool(metrics.get("raw_component_multiplicity")):
        classes.append("step49c_fragmented_polarity_components_without_resolved_transform")
    else:
        classes.append("step49c_unresolved_polarity_scar_after_native_readback")
    classes.append("step49c_no_recurrent_polarity_generation_yet")

    return {
        "row_id": row["row_id"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "split_step": int(row["split_step"]),
        "peak_delta_step": int(row["peak_delta_step"]),
        "step49b_classes": row["assigned_row_classes"],
        "step49b_metrics": metrics,
        "component_pair_surfaces": surfaces,
        "metrics": {
            "local_pair_multiplicity": bool(multiplicity_surfaces),
            "multiplicity_surfaces": multiplicity_surfaces,
            "local_pair_count_max": local_pair_count_max,
            "local_pair_center_spread_max": pair_spread_max,
            "local_pair_paired_l1_fraction_max": paired_fraction_max,
            "component_count_max": component_count_max,
            "step49b_bipolar_transform_candidate": bool(metrics.get("bipolar_transform_candidate")),
            "step49b_polarity_multiplication_candidate": bool(metrics.get("polarity_multiplication_candidate")),
            "peak_delta_magnitude_max": _safe_float(metrics.get("peak_delta_magnitude_max")),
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
            "local_pair_multiplicity_rows": class_counts["step49c_local_polarity_pair_multiplicity_candidate"],
            "resolved_local_pair_multiplicity_rows": class_counts[
                "step49c_resolved_local_polarity_pair_multiplicity_candidate"
            ],
            "component_pair_texture_without_resolved_transform_rows": class_counts[
                "step49c_component_pair_texture_without_resolved_transform"
            ],
            "resolved_single_bipolar_rows": class_counts[
                "step49c_resolved_single_bipolar_transform_without_pair_multiplication"
            ],
            "fragmented_without_transform_rows": class_counts[
                "step49c_fragmented_polarity_components_without_resolved_transform"
            ],
            "unresolved_scar_rows": class_counts["step49c_unresolved_polarity_scar_after_native_readback"],
            "step49b_multiplication_candidate_rows": sum(
                1 for row in items if row["metrics"]["step49b_polarity_multiplication_candidate"]
            ),
            "local_pair_count_max": max(int(row["metrics"]["local_pair_count_max"]) for row in items) if items else 0,
            "local_pair_center_spread_max": max(
                _safe_float(row["metrics"]["local_pair_center_spread_max"]) for row in items
            )
            if items
            else 0.0,
            "peak_delta_magnitude_max": max(
                _safe_float(row["metrics"]["peak_delta_magnitude_max"]) for row in items
            )
            if items
            else 0.0,
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step49b_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP49C_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49CPolarityMultiplicationClassifierLadderV21"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49c_polarity_multiplication_component_classifier_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    step49b = _load_json(_repo(args.step49b_summary))
    feedback_summary = _load_json(_repo(args.step49b_feedback_summary))
    feedback_rows = _feedback_summary_map(feedback_summary)
    rows = [
        _classify_row(row=row, feedback_summary_row=feedback_rows[str(row["row_id"])], args=args)
        for row in step49b.get("row_classifications", [])
    ]
    aggregate = _aggregate(rows)
    total_pair_rows = sum(
        1 for row in rows if "step49c_local_polarity_pair_multiplicity_candidate" in row["assigned_row_classes"]
    )
    northcap30_pair_rows = int(
        aggregate.get("48B_y3180_northcap30", {}).get("local_pair_multiplicity_rows") or 0
    )
    northcap30_resolved_pair_rows = int(
        aggregate.get("48B_y3180_northcap30", {}).get("resolved_local_pair_multiplicity_rows") or 0
    )
    northcap30_row_count = int(aggregate.get("48B_y3180_northcap30", {}).get("row_count") or 0)
    if northcap30_pair_rows >= 3 and northcap30_resolved_pair_rows >= 2:
        verdict = "step49c_northcap30_component_pair_family_with_resolved_multiplication_subclass_non_promoting"
    elif northcap30_pair_rows >= 2:
        verdict = "step49c_northcap30_local_polarity_pair_multiplicity_family_candidate_non_promoting"
    elif total_pair_rows > 0:
        verdict = "step49c_local_polarity_pair_multiplicity_observed_requires_replication_non_promoting"
    else:
        verdict = "step49c_reclassifies_49b_multiplication_as_nonpaired_scar_non_promoting"

    assigned = [
        "step49c_polarity_multiplication_component_classifier",
        "step49c_no_recurrent_polarity_generation_yet",
    ]
    if total_pair_rows:
        assigned.append("step49c_local_polarity_pair_multiplicity_candidate")
    if northcap30_resolved_pair_rows:
        assigned.append("step49c_resolved_local_polarity_pair_multiplicity_candidate")
    if any("step49c_component_pair_texture_without_resolved_transform" in row["assigned_row_classes"] for row in rows):
        assigned.append("step49c_component_pair_texture_without_resolved_transform")
    if northcap30_pair_rows >= 2:
        assigned.append("step49c_northcap30_pair_multiplicity_family_candidate")
    if any("step49c_resolved_single_bipolar_transform_without_pair_multiplication" in row["assigned_row_classes"] for row in rows):
        assigned.append("step49c_resolved_single_bipolar_transform_without_pair_multiplication")
    if any("step49c_fragmented_polarity_components_without_resolved_transform" in row["assigned_row_classes"] for row in rows):
        assigned.append("step49c_fragmented_polarity_components_without_resolved_transform")

    interpretation = (
        "Step 49C refines the 49B multiplication signal. Northcap30 expresses "
        f"component-level local polarity-pair multiplicity in {northcap30_pair_rows} / {northcap30_row_count} rows; "
        f"{northcap30_resolved_pair_rows} / {northcap30_row_count} also remain resolved local pair multiplicity "
        "candidates under the Step 49B bipolar-transform gate. That makes northcap30 a "
        "post-split local polarity-pair family candidate, with a resolved multiplication "
        "subclass but not recurrent polarity generation. Northcap40 contributes a weaker "
        "component-pair texture row and otherwise remains a resolved single-bipolar or "
        "long-axis scar. No identity or abundance claim is promoted."
        if northcap30_pair_rows >= 2
        else "Step 49C does not find a stable local polarity-pair multiplicity family in the 49B rows."
    )
    summary = {
        "schema_name": "P30Step49CPolarityMultiplicationClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": STEP49C_INTRO,
        "source_step49b_summary": _rel(_repo(args.step49b_summary)),
        "source_step49b_feedback_summary": _rel(_repo(args.step49b_feedback_summary)),
        "source_step49b_ladder": _rel(_repo(args.step49b_ladder)),
        "method": {
            "mode": "observation_first_component_pair_classifier",
            "cuda_dispatched": False,
            "field_source": "existing Step 49B native-resolution paired feedback/no-feedback fields",
            "roi_radius": int(args.roi_radius),
            "sign_threshold_frac": float(args.sign_threshold_frac),
            "min_component_pixels": int(args.min_component_pixels),
            "min_local_pair_separation": float(args.min_local_pair_separation),
            "max_local_pair_separation": float(args.max_local_pair_separation),
            "min_pair_balance": float(args.min_pair_balance),
            "min_pair_center_spread": float(args.min_pair_center_spread),
            "min_paired_l1_fraction": float(args.min_paired_l1_fraction),
        },
        "assigned_classes": assigned,
        "aggregate_by_load": aggregate,
        "row_count": len(rows),
        "local_pair_multiplicity_row_count": total_pair_rows,
        "northcap30_local_pair_multiplicity_row_count": northcap30_pair_rows,
        "northcap30_resolved_local_pair_multiplicity_row_count": northcap30_resolved_pair_rows,
        "row_classifications": rows,
        "classification": {
            "local_polarity_pair_multiplicity_candidate_observed": total_pair_rows > 0,
            "northcap30_family_candidate_observed": northcap30_pair_rows >= 2,
            "northcap30_resolved_multiplication_subclass_observed": northcap30_resolved_pair_rows >= 2,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "post_split_geometry_class_only": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Step 49D should replicate northcap30 local polarity-pair multiplicity "
            "with fresh seeds or altered split placements before any recurrent "
            "polarity-generation claim."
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
    _write_json(out_root / "p30_step49c_classification_ladder_v21.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49C - Polarity Multiplication Classifier",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | 49B mult | pair mult | resolved pair mult | pair texture | single bipolar | fragmented | peak delta max | max pair count |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['step49b_multiplication_candidate_rows']} | "
            f"{item['local_pair_multiplicity_rows']} | "
            f"{item['resolved_local_pair_multiplicity_rows']} | "
            f"{item['component_pair_texture_without_resolved_transform_rows']} | "
            f"{item['resolved_single_bipolar_rows']} | "
            f"{item['fragmented_without_transform_rows']} | "
            f"{_fmt(item['peak_delta_magnitude_max'])} | "
            f"{item['local_pair_count_max']} |"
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
            "49C is a component-pair classifier over existing 49B native-resolution fields.",
            "A local polarity-pair multiplicity candidate is a post-split geometry class only.",
            "No basin, identity, abundance, learning, collapse, or recurrent polarity-generation claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _summary(args)
    _write_outputs(summary, rows, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
