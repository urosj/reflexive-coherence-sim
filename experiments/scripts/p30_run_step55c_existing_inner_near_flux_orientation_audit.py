#!/usr/bin/env python3
"""P30 Step 55C: audit existing rows for inner-near flux/gradient orientation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
import shutil
import sys
from typing import Any, Callable

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53J_SUMMARY = (
    ROOT
    / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
    / "p30_step53j_fixed_context_role_availability_gate_summary.json"
)
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
SOURCE_54F_SUMMARY = (
    ROOT
    / "outputs/p30/step54f-early-route-availability-gate-v1"
    / "p30_step54f_early_route_availability_gate_summary.json"
)
SOURCE_54H_SUMMARY = (
    ROOT
    / "outputs/p30/step54h-flexible-route-window-classifier-v1"
    / "p30_step54h_flexible_route_window_classifier_summary.json"
)
SOURCE_54R_SUMMARY = (
    ROOT
    / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
    / "p30_step54r_inner_near_capture_availability_classifier_summary.json"
)
SOURCE_55B_SUMMARY = (
    ROOT
    / "outputs/p30/step55b-capture-function-axis-selection-v1"
    / "p30_step55b_capture_function_axis_selection_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55c-existing-inner-near-flux-orientation-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55c_existing_inner_near_flux_orientation_audit_summary_v1.json"


INTRO = """\
Step 55C audits the selected local vector-orientation axis using existing rows.

The retained Step 54 object is inner-near capture, not support amount. 55B
selected the local gradient/flux orientation axis because the field dumps
include Jx/Jy and gradC_dx/gradC_dy. 55C therefore measures whether the
inner-near band has a directed outward orientation from the support body during
the step70-to-step100 capture window.

This is still analysis-only. If orientation does not separate capture rows,
Step 55 must reclassify the missing object rather than launching a geometry
or seed search.
"""


STEPS = [70, 80, 90, 100]
FEATURE_KEYS = [
    "j_outward_high_weighted_mean",
    "j_outward_unweighted_mean",
    "j_outward_positive_fraction",
    "j_outward_high_positive_fraction",
    "j_tangential_abs_high_weighted_mean",
    "grad_outward_high_weighted_mean",
    "grad_outward_unweighted_mean",
    "grad_outward_positive_fraction",
    "grad_outward_high_positive_fraction",
    "grad_tangential_abs_high_weighted_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 55C existing inner-near flux orientation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54h-summary", type=Path, default=SOURCE_54H_SUMMARY)
    parser.add_argument("--source-54r-summary", type=Path, default=SOURCE_54R_SUMMARY)
    parser.add_argument("--source-55b-summary", type=Path, default=SOURCE_55B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55c_existing_inner_near_flux_orientation_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _runs(*sources: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    for source in sources:
        for run in source.get("prepare_runs") or []:
            if run.get("status") == "pass" and run.get("field_dump") and run.get("source_masks_npz"):
                out[int(run["seed"])] = dict(run)
    return out


def _labels(source_54h: dict[str, Any], source_54r: dict[str, Any]) -> dict[int, dict[str, Any]]:
    labels: dict[int, dict[str, Any]] = {}
    for row in (source_54h.get("post_result_classification") or {}).get("route_rows") or []:
        labels[int(row["seed"])] = {
            "flex_route_class": row.get("flex_route_class"),
            "flex_route_available": bool(row.get("flex_route_available")),
            "strict_domain_release": bool(row.get("strict_domain_release")),
        }
    for row in (source_54r.get("post_result_classification") or {}).get("ladder_rows") or []:
        labels.setdefault(int(row["seed"]), {})
        labels[int(row["seed"])]["ladder_rung"] = row.get("ladder_rung")
        labels[int(row["seed"])]["inner_capture"] = bool(row.get("inner_capture"))
    return labels


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): idx for idx, step in enumerate(np.asarray(steps).tolist())}


def _field(fields: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    index = _index_by_step(fields[f"{key}__steps"])
    return np.asarray(fields[key][index[int(step)]])


def _normal_fields(union: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    yy, xx = np.indices(union.shape)
    coords = np.argwhere(union)
    cy, cx = coords.mean(axis=0)
    nx = xx.astype(np.float32) - float(cx)
    ny = yy.astype(np.float32) - float(cy)
    norm = np.sqrt(nx * nx + ny * ny) + 1e-12
    nx = nx / norm
    ny = ny / norm
    tx = -ny
    ty = nx
    return nx, ny, tx, ty


def _weighted_mean(values: np.ndarray, weights: np.ndarray, mask: np.ndarray) -> float:
    w = np.asarray(weights[mask], dtype=np.float64)
    v = np.asarray(values[mask], dtype=np.float64)
    denom = float(np.sum(w)) + 1e-12
    return float(np.sum(v * w) / denom)


def _step_orientation(
    fields: np.lib.npyio.NpzFile,
    step: int,
    mask: np.ndarray,
    nx: np.ndarray,
    ny: np.ndarray,
    tx: np.ndarray,
    ty: np.ndarray,
    background: float,
) -> dict[str, float]:
    c = _field(fields, "post_core_pre_closure__C_field", step)
    high = np.clip(c - background, 0.0, None)
    jx = _field(fields, "post_J_postclamp__Jx_field", step)
    jy = _field(fields, "post_J_postclamp__Jy_field", step)
    gx = _field(fields, "post_gradC__gradC_dx_field", step)
    gy = _field(fields, "post_gradC__gradC_dy_field", step)
    j_out = jx * nx + jy * ny
    j_tan = jx * tx + jy * ty
    g_out = gx * nx + gy * ny
    g_tan = gx * tx + gy * ty
    high_mask = mask & (high > 0.0)
    return {
        "step": float(step),
        "inner_high_mass": float(np.sum(high[mask])),
        "j_outward_high_weighted_mean": _weighted_mean(j_out, high, mask),
        "j_outward_unweighted_mean": float(np.mean(j_out[mask])),
        "j_outward_positive_fraction": float(np.mean(j_out[mask] > 0.0)),
        "j_outward_high_positive_fraction": float(np.mean(j_out[high_mask] > 0.0)) if np.any(high_mask) else 0.0,
        "j_tangential_abs_high_weighted_mean": _weighted_mean(np.abs(j_tan), high, mask),
        "grad_outward_high_weighted_mean": _weighted_mean(g_out, high, mask),
        "grad_outward_unweighted_mean": float(np.mean(g_out[mask])),
        "grad_outward_positive_fraction": float(np.mean(g_out[mask] > 0.0)),
        "grad_outward_high_positive_fraction": float(np.mean(g_out[high_mask] > 0.0)) if np.any(high_mask) else 0.0,
        "grad_tangential_abs_high_weighted_mean": _weighted_mean(np.abs(g_tan), high, mask),
    }


def _audit_run(run: dict[str, Any], label: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks_npz = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks_npz[MASK_KEY], dtype=bool)
    inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
    nx, ny, tx, ty = _normal_fields(union)
    rows = [_step_orientation(fields, step, inner, nx, ny, tx, ty, float(args.background)) for step in STEPS]
    by_step = {int(row["step"]): row for row in rows}
    flat: dict[str, float] = {}
    for row in rows:
        step = int(row["step"])
        for key, value in row.items():
            if key != "step":
                flat[f"step{step}__{key}"] = float(value)
    for key in FEATURE_KEYS:
        flat[f"delta_70_100__{key}"] = float(by_step[100][key] - by_step[70][key])
        flat[f"delta_80_100__{key}"] = float(by_step[100][key] - by_step[80][key])
    return {
        "seed": int(run["seed"]),
        "row_id": run.get("row_id"),
        "flex_route_available": bool(label.get("flex_route_available")),
        "strict_domain_release": bool(label.get("strict_domain_release")),
        "ladder_rung": label.get("ladder_rung"),
        "inner_capture": bool(label.get("inner_capture")),
        "orientation_rows": rows,
        "flat_orientation_features": flat,
    }


def _separation(rows: list[dict[str, Any]], predicate: Callable[[dict[str, Any]], bool]) -> list[dict[str, Any]]:
    pos = [row for row in rows if predicate(row)]
    neg = [row for row in rows if not predicate(row)]
    if not pos or not neg:
        return []
    keys = sorted(set().union(*(row["flat_orientation_features"].keys() for row in rows)))
    out = []
    for key in keys:
        pos_vals = [float(row["flat_orientation_features"][key]) for row in pos if key in row["flat_orientation_features"]]
        neg_vals = [float(row["flat_orientation_features"][key]) for row in neg if key in row["flat_orientation_features"]]
        if len(pos_vals) != len(pos) or len(neg_vals) != len(neg):
            continue
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        pooled = (np.std(pos_vals) + np.std(neg_vals) + 1e-12) / 2.0
        out.append(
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
    return sorted(out, key=lambda row: (row["perfect_separation"] is None, -float(row["effect_size_rough"])))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54h = _load_json(args.source_54h_summary)
    source_54r = _load_json(args.source_54r_summary)
    source_55b = _load_json(args.source_55b_summary)
    runs = _runs(source_53f, source_53j, source_53p, source_54f)
    labels = _labels(source_54h, source_54r)
    rows = [_audit_run(runs[seed], labels[seed], args) for seed in sorted(labels) if seed in runs]
    route_sep = _separation(rows, lambda row: bool(row["flex_route_available"]))
    capture_sep = _separation(rows, lambda row: bool(row["inner_capture"]))
    route_perfect = [row for row in route_sep if row["perfect_separation"]]
    capture_perfect = [row for row in capture_sep if row["perfect_separation"]]
    top = route_sep[0] if route_sep else {}
    if route_perfect or capture_perfect:
        overall_class = "orientation_feature_selects_inner_near_capture_candidate"
        verdict = "step55c_orientation_feature_selects_inner_near_capture_candidate_non_promoting"
    elif top and float(top.get("effect_size_rough") or 0.0) >= 2.0:
        overall_class = "orientation_bias_accompanies_inner_near_capture_not_selector"
        verdict = "step55c_orientation_bias_accompanies_inner_near_capture_not_selector_non_promoting"
    else:
        overall_class = "orientation_axis_unresolved_for_inner_near_capture"
        verdict = "step55c_orientation_axis_unresolved_for_inner_near_capture_non_promoting"
    checks = {
        "source_55b_expected_axis": (source_55b.get("post_result_classification") or {}).get("overall_class")
        == "local_gradient_flux_orientation_axis_selected",
        "eleven_rows_loaded": len(rows) == 11,
        "orientation_features_computed": bool(route_sep),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55CExistingInnerNearFluxOrientationAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "orientation_rows": rows,
            "route_top_orientation_features": route_sep[:12],
            "route_perfect_orientation_features": route_perfect[:12],
            "capture_top_orientation_features": capture_sep[:12],
            "capture_perfect_orientation_features": capture_perfect[:12],
            "interpretation": (
                "55C asks whether vector orientation is the missing local function behind inner-near capture. "
                "A perfect separator would make orientation a candidate generator boundary; otherwise the axis "
                "remains only a bias or unresolved companion."
            ),
            "next_step": {
                "step_id": "55D",
                "title": "Orientation Axis Boundary Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether vector orientation is a reusable generator object or should be demoted.",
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
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_53j_summary": _rel(args.source_53j_summary),
            "source_53p_summary": _rel(args.source_53p_summary),
            "source_54f_summary": _rel(args.source_54f_summary),
            "source_54h_summary": _rel(args.source_54h_summary),
            "source_54r_summary": _rel(args.source_54r_summary),
            "source_55b_summary": _rel(args.source_55b_summary),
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
                "# P30 Step 55C - Existing Inner-Near Flux Orientation Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Perfect route orientation features: {len(route_perfect)}",
                f"- Perfect capture orientation features: {len(capture_perfect)}",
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
                "perfect_route_orientation_count": len(route_perfect),
                "perfect_capture_orientation_count": len(capture_perfect),
                "top_route_orientation_feature": top.get("feature") if top else None,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
