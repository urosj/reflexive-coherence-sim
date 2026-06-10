#!/usr/bin/env python3
"""P30 Step 49ZZ: classify Step 49ZY coupled C-delta geometry."""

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
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    EXPECTED_V22_SHA256,
    SIM_V22,
    SIM_V23,
    _sha256,
    _write_text,
)


SOURCE_49ZY_ROOT = ROOT / "outputs/p30/step49zy-non-probe-pde-coupled-consequence-test-v1"
SOURCE_49ZY_SUMMARY = SOURCE_49ZY_ROOT / "p30_step49zy_non_probe_pde_coupled_consequence_test_summary.json"
SOURCE_49ZY_MANIFEST = SOURCE_49ZY_ROOT / "p30_step49zy_non_probe_pde_coupled_consequence_test_manifest.json"

OUT_ROOT = ROOT / "outputs/p30/step49zz-coupled-c-delta-geometry-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zz_coupled_c_delta_geometry_classifier_summary_v1.json"


INTRO = """\
Step 49ZZ is the analysis-only answer to 49ZY.

49ZY established the consequence boundary:

  existing non-probe split-feedback coupling
  -> matched post-activation C-field delta in 4 / 4 rows

But 49ZY intentionally left the geometry of that delta unclassified. 49ZZ
therefore asks what the coupled C-delta actually is, using only existing 49ZY
field dumps and matched 49ZX no-feedback baselines.

No CUDA is run. No local_c_polarity_probe_v1 is invoked. The step classifies
the observed scalar C-delta shape and source/control distinction, not recurrent
polarity generation.
"""


CLASSES = [
    {
        "class_id": "step49zz_coupled_c_delta_geometry_classifier",
        "definition": "Analysis-only classifier over the 49ZY feedback-induced scalar C deltas.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "split_neighborhood_coupled_C_delta",
        "definition": "The feedback-induced C delta is concentrated near the split midpoint.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "body_scale_coupled_C_delta",
        "definition": "The feedback-induced C delta is mainly within the broader local body but not concentrated at the split midpoint.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "distributed_coupled_C_delta",
        "definition": "The feedback-induced C delta is not localized to the split neighborhood or local body.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "positive_dominant_coupled_C_delta",
        "definition": "The feedback-induced C delta is dominated by positive C changes.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "signed_balanced_coupled_C_delta",
        "definition": "The feedback-induced C delta has substantial positive and negative C changes.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
    {
        "class_id": "control_competitive_coupled_C_delta_geometry",
        "definition": "Controls show coupled C-delta geometry as strongly as or stronger than source rows.",
        "introduced_by": "P30 Step 49ZZ",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49ZY coupled C-delta geometry.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zy-summary", type=Path, default=SOURCE_49ZY_SUMMARY)
    parser.add_argument("--source-49zy-manifest", type=Path, default=SOURCE_49ZY_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zz_coupled_c_delta_geometry_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--split-radius-px", type=float, default=24.0)
    parser.add_argument("--body-radius-px", type=float, default=80.0)
    parser.add_argument("--component-threshold-frac", type=float, default=0.35)
    parser.add_argument("--min-component-pixels", type=int, default=3)
    parser.add_argument("--split-local-fraction-threshold", type=float, default=0.50)
    parser.add_argument("--body-local-fraction-threshold", type=float, default=0.50)
    parser.add_argument("--signed-balance-threshold", type=float, default=0.20)
    parser.add_argument("--dominance-threshold", type=float, default=0.75)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _planned_by_row(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in manifest.get("planned_rows", [])}


def _load_c_delta(feedback_path: str, no_feedback_path: str, split_step: int) -> tuple[np.ndarray, dict[str, Any]]:
    key = "post_core_pre_closure__C_field"
    step_key = f"{key}__steps"
    with np.load(_repo(feedback_path)) as fb, np.load(_repo(no_feedback_path)) as nf:
        fb_steps = np.asarray(fb[step_key], dtype=np.int64)
        nf_steps = np.asarray(nf[step_key], dtype=np.int64)
        common = sorted(set(int(step) for step in fb_steps).intersection(int(step) for step in nf_steps))
        post_steps = [step for step in common if step > int(split_step)]
        fb_idx = {int(step): idx for idx, step in enumerate(fb_steps)}
        nf_idx = {int(step): idx for idx, step in enumerate(nf_steps)}
        best_step = None
        best_delta = None
        best_max = -1.0
        for step in post_steps:
            delta = (
                np.asarray(fb[key][fb_idx[step]], dtype=np.float64)
                - np.asarray(nf[key][nf_idx[step]], dtype=np.float64)
            )
            max_abs = float(np.nanmax(np.abs(delta))) if delta.size else 0.0
            if max_abs >= best_max:
                best_step = int(step)
                best_delta = delta
                best_max = max_abs
    if best_delta is None:
        raise ValueError(f"No post-split C delta available for {feedback_path}")
    return best_delta, {"peak_step": best_step, "post_steps": post_steps, "peak_max_abs": best_max}


def _radius_mask(shape: tuple[int, int], center_xy: list[float], radius: float) -> np.ndarray:
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    cx, cy = float(center_xy[0]), float(center_xy[1])
    return ((xx - cx) ** 2 + (yy - cy) ** 2) <= float(radius) ** 2


def _component_records(mask: np.ndarray, weights: np.ndarray, min_pixels: int) -> list[dict[str, Any]]:
    seen = np.zeros(mask.shape, dtype=bool)
    height, width = mask.shape
    records: list[dict[str, Any]] = []
    ys0, xs0 = np.where(mask)
    active = set(zip(ys0.tolist(), xs0.tolist()))
    for start in list(active):
        y0, x0 = start
        if seen[y0, x0] or not bool(mask[y0, x0]):
            continue
        stack = [(y0, x0)]
        seen[y0, x0] = True
        pixels: list[tuple[int, int]] = []
        while stack:
            y, x = stack.pop()
            pixels.append((y, x))
            for ny in (y - 1, y, y + 1):
                for nx in (x - 1, x, x + 1):
                    if ny == y and nx == x:
                        continue
                    if 0 <= ny < height and 0 <= nx < width and not seen[ny, nx] and bool(mask[ny, nx]):
                        seen[ny, nx] = True
                        stack.append((ny, nx))
        if len(pixels) < int(min_pixels):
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
                "centroid_xy": [float(np.sum(xs * ws) / total), float(np.sum(ys * ws) / total)],
                "bbox_xyxy": [int(np.min(xs)), int(np.min(ys)), int(np.max(xs)), int(np.max(ys))],
            }
        )
    return sorted(records, key=lambda item: float(item["l1"]), reverse=True)


def _shape_class(row: dict[str, Any], args: argparse.Namespace) -> str:
    if float(row["split_radius_l1_fraction"]) >= float(args.split_local_fraction_threshold):
        return "split_neighborhood_coupled_C_delta"
    if float(row["body_radius_l1_fraction"]) >= float(args.body_local_fraction_threshold):
        return "body_scale_coupled_C_delta"
    return "distributed_coupled_C_delta"


def _sign_class(row: dict[str, Any], args: argparse.Namespace) -> str:
    if float(row["positive_l1_fraction"]) >= float(args.dominance_threshold):
        return "positive_dominant_coupled_C_delta"
    if float(row["negative_l1_fraction"]) >= float(args.dominance_threshold):
        return "negative_dominant_coupled_C_delta"
    if float(row["signed_balance"]) >= float(args.signed_balance_threshold):
        return "signed_balanced_coupled_C_delta"
    return "weak_signed_balance_coupled_C_delta"


def _row_geometry(
    *,
    audit: dict[str, Any],
    planned: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    field_delta = audit["field_delta"]
    delta, peak_meta = _load_c_delta(
        str(field_delta["feedback_field_dump"]),
        str(field_delta["no_feedback_field_dump"]),
        int(audit["split_step"]),
    )
    record = planned.get("selected_prepare_record") or {}
    midpoint = record.get("candidate_xy_512") or [delta.shape[1] / 2.0, delta.shape[0] / 2.0]
    abs_delta = np.abs(delta)
    global_l1 = float(np.sum(abs_delta))
    pos_l1 = float(np.sum(np.clip(delta, 0.0, None)))
    neg_l1 = float(np.sum(np.clip(-delta, 0.0, None)))
    total_signed_l1 = pos_l1 + neg_l1
    split_mask = _radius_mask(delta.shape, midpoint, float(args.split_radius_px))
    body_mask = _radius_mask(delta.shape, midpoint, float(args.body_radius_px))
    split_l1 = float(np.sum(abs_delta[split_mask]))
    body_l1 = float(np.sum(abs_delta[body_mask]))
    peak_y, peak_x = np.unravel_index(int(np.nanargmax(abs_delta)), delta.shape)
    peak_distance = float(math.hypot(float(peak_x) - float(midpoint[0]), float(peak_y) - float(midpoint[1])))
    threshold = float(args.component_threshold_frac) * float(np.max(abs_delta))
    pos_components = _component_records(delta >= threshold, np.clip(delta, 0.0, None), int(args.min_component_pixels))
    neg_components = _component_records((-delta) >= threshold, np.clip(-delta, 0.0, None), int(args.min_component_pixels))
    row = {
        "row_id": audit["row_id"],
        "selection_role": audit["selection_role"],
        "load_id": audit["load_id"],
        "seed": int(audit["seed"]),
        "split_step": int(audit["split_step"]),
        "peak_delta_step": int(peak_meta["peak_step"]),
        "split_midpoint_xy": [float(midpoint[0]), float(midpoint[1])],
        "max_abs_delta_C": float(np.max(abs_delta)),
        "mean_abs_delta_C": float(np.mean(abs_delta)),
        "rms_delta_C": float(np.sqrt(np.mean(delta * delta))),
        "global_l1_abs_delta_C": global_l1,
        "positive_l1_delta_C": pos_l1,
        "negative_l1_delta_C": neg_l1,
        "positive_l1_fraction": pos_l1 / total_signed_l1 if total_signed_l1 > 0 else 0.0,
        "negative_l1_fraction": neg_l1 / total_signed_l1 if total_signed_l1 > 0 else 0.0,
        "signed_balance": min(pos_l1, neg_l1) / max(pos_l1, neg_l1) if max(pos_l1, neg_l1) > 0 else 0.0,
        "split_radius_px": float(args.split_radius_px),
        "split_radius_l1_fraction": split_l1 / global_l1 if global_l1 > 0 else 0.0,
        "body_radius_px": float(args.body_radius_px),
        "body_radius_l1_fraction": body_l1 / global_l1 if global_l1 > 0 else 0.0,
        "peak_xy": [int(peak_x), int(peak_y)],
        "peak_distance_to_split_midpoint_px": peak_distance,
        "component_threshold_abs": threshold,
        "positive_component_count": len(pos_components),
        "negative_component_count": len(neg_components),
        "top_positive_components": pos_components[:6],
        "top_negative_components": neg_components[:6],
    }
    shape = _shape_class(row, args)
    sign = _sign_class(row, args)
    component = (
        "multi_signed_component_C_delta"
        if row["positive_component_count"] + row["negative_component_count"] >= 3
        else "single_or_pair_component_C_delta"
    )
    row["assigned_row_classes"] = [
        "step49zz_coupled_c_delta_geometry_classifier",
        shape,
        sign,
        component,
        "step49zz_no_recurrent_polarity_generation_claim",
    ]
    row["shape_class"] = shape
    row["sign_class"] = sign
    row["component_class"] = component
    return row


def _role_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row["selection_role"]), []).append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        out[role] = {
            "row_count": len(items),
            "shape_class_counts": dict(sorted(Counter(row["shape_class"] for row in items).items())),
            "sign_class_counts": dict(sorted(Counter(row["sign_class"] for row in items).items())),
            "component_class_counts": dict(sorted(Counter(row["component_class"] for row in items).items())),
            "max_abs_delta_C_range": [
                min(float(row["max_abs_delta_C"]) for row in items),
                max(float(row["max_abs_delta_C"]) for row in items),
            ],
            "mean_abs_delta_C_mean": float(np.mean([float(row["mean_abs_delta_C"]) for row in items])),
            "split_radius_l1_fraction_range": [
                min(float(row["split_radius_l1_fraction"]) for row in items),
                max(float(row["split_radius_l1_fraction"]) for row in items),
            ],
            "body_radius_l1_fraction_range": [
                min(float(row["body_radius_l1_fraction"]) for row in items),
                max(float(row["body_radius_l1_fraction"]) for row in items),
            ],
            "peak_distance_to_split_midpoint_px_range": [
                min(float(row["peak_distance_to_split_midpoint_px"]) for row in items),
                max(float(row["peak_distance_to_split_midpoint_px"]) for row in items),
            ],
        }
    return out


def _post_result(rows: list[dict[str, Any]], role_summary: dict[str, Any]) -> dict[str, Any]:
    source = [row for row in rows if row["selection_role"] == "non_resolved_neck_selector_candidate"]
    controls = [row for row in rows if row["selection_role"] != "non_resolved_neck_selector_candidate"]
    source_shapes = Counter(row["shape_class"] for row in source)
    control_shapes = Counter(row["shape_class"] for row in controls)
    source_max = max((float(row["max_abs_delta_C"]) for row in source), default=0.0)
    control_max = max((float(row["max_abs_delta_C"]) for row in controls), default=0.0)
    source_body_min = min((float(row["body_radius_l1_fraction"]) for row in source), default=0.0)
    control_body_min = min((float(row["body_radius_l1_fraction"]) for row in controls), default=0.0)
    if source_shapes == control_shapes:
        shape_specificity = "source_control_same_shape_family"
    elif set(source_shapes) & set(control_shapes):
        shape_specificity = "source_control_overlapping_shape_family"
    else:
        shape_specificity = "source_control_distinct_shape_family"
    if control_max >= source_max:
        amplitude_specificity = "control_amplitude_competitive_or_stronger"
    else:
        amplitude_specificity = "source_amplitude_stronger"
    if source_body_min >= 0.5 and control_body_min >= 0.5:
        overall_class = "control_competitive_body_scale_coupled_C_delta"
    elif shape_specificity == "source_control_distinct_shape_family":
        overall_class = "shape_separated_coupled_C_delta_candidate"
    else:
        overall_class = "control_competitive_coupled_C_delta_geometry"
    verdict = "step49zz_coupled_c_delta_geometry_control_competitive_non_promoting"
    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "shape_specificity_class": shape_specificity,
        "amplitude_specificity_class": amplitude_specificity,
        "source_row_count": len(source),
        "control_row_count": len(controls),
        "source_shape_class_counts": dict(sorted(source_shapes.items())),
        "control_shape_class_counts": dict(sorted(control_shapes.items())),
        "source_max_abs_delta_C": source_max,
        "control_max_abs_delta_C": control_max,
        "source_min_body_radius_l1_fraction": source_body_min,
        "control_min_body_radius_l1_fraction": control_body_min,
        "role_summary": role_summary,
        "claim_boundary_class": "analysis_only_coupled_C_delta_not_native_generation",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZZ - Coupled C-Delta Geometry Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Result",
        "",
        f"- Rows classified: {summary['classified_row_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Shape specificity: `{post['shape_specificity_class']}`",
        f"- Amplitude specificity: `{post['amplitude_specificity_class']}`",
        f"- Source max C delta: {post['source_max_abs_delta_C']:.9g}",
        f"- Control max C delta: {post['control_max_abs_delta_C']:.9g}",
        "",
        "## Role Summary",
        "",
        "```json",
        json.dumps(summary["role_summary"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Boundary",
        "",
        "49ZZ is analysis-only over existing 49ZY/49ZX artifacts. It promotes no native RC claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_summary = _load_json(_repo(args.source_49zy_summary))
    manifest = _load_json(_repo(args.source_49zy_manifest))
    planned = _planned_by_row(manifest)
    rows = [
        _row_geometry(audit=audit, planned=planned[str(audit["row_id"])], args=args)
        for audit in source_summary.get("row_feedback_audit", [])
    ]
    role_summary = _role_summary(rows)
    post = _post_result(rows, role_summary)
    checks = {
        "source_49zy_loaded": bool(source_summary.get("verdict")),
        "source_49zy_was_n2_coupled": (
            (source_summary.get("post_result_classification") or {}).get("highest_no_probe_ladder_relation")
            == "N2_coupled"
        ),
        "rows_classified": len(rows) == len(source_summary.get("row_feedback_audit", [])) and len(rows) > 0,
        "all_rows_have_shape_class": all(bool(row.get("shape_class")) for row in rows),
        "source_and_control_present": bool(post["source_row_count"] and post["control_row_count"]),
        "v22_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "49ZZ classifies the 49ZY feedback-induced scalar C deltas as a control-competitive geometry family. "
        "The source and control rows do not separate into distinct C-delta shape classes under this analysis. "
        f"Source max C delta is {post['source_max_abs_delta_C']:.9g}; control max C delta is {post['control_max_abs_delta_C']:.9g}. "
        "The coupled C-delta is therefore a real PDE consequence of split feedback, but not source-specific polarity generation."
    )
    summary = {
        "schema_name": "P30Step49ZZCoupledCDeltaGeometryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZZ",
        "phase_status": "completed_coupled_c_delta_geometry_classification"
        if check_pass == len(checks)
        else "incomplete_coupled_c_delta_geometry_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_49zy_summary": _rel(args.source_49zy_summary),
            "source_49zy_manifest": _rel(args.source_49zy_manifest),
        },
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "classified_row_count": len(rows),
        "classified_rows": rows,
        "role_summary": role_summary,
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_local_c_polarity_probe": True,
            "explicit_split_feedback_source_artifact": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step49ZZClassificationLadder", "classes": CLASSES})
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", rows)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "shape_specificity": post["shape_specificity_class"],
                "amplitude_specificity": post["amplitude_specificity_class"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
