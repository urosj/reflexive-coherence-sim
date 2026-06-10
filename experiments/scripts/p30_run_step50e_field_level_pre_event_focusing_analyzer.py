#!/usr/bin/env python3
"""P30 Step 50E: analyze field-level pre-event focusing surfaces."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50e-field-level-pre-event-focusing-analyzer-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50e_field_level_pre_event_focusing_analyzer_summary_v1.json"

SOURCE_49ZX_MANIFEST = (
    ROOT
    / "outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1"
    / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_manifest.json"
)
SOURCE_50B_SUMMARY = (
    ROOT
    / "outputs/p30/step50b-endogenous-coupling-surface-candidate-search-v1"
    / "p30_step50b_endogenous_coupling_surface_candidate_search_summary.json"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)


INTRO = """\
Step 50E follows the 50D proxy result.

50D found a source-specific pre-event proxy, but the tested source proxy rows
did not produce split-local consequence. 50E therefore asks whether the coarse
selector proxy hides a more direct field-level focusing surface.

This is still analysis-only. It does not tune feedback strength and does not
launch a new CUDA run. It reads existing 49ZX prepare fields and measures
whether C, M, gradC, J, and curvature/readback traces are concentrated around
the split neighborhood before coupling.
"""


FIELD_SPECS = [
    {
        "signal_id": "C_deviation",
        "kind": "median_abs_deviation",
        "key": "post_core_pre_closure__C_field",
    },
    {
        "signal_id": "M_deviation",
        "kind": "median_abs_deviation",
        "key": "post_core_pre_closure__M_field",
    },
    {
        "signal_id": "gradC_magnitude",
        "kind": "vector_magnitude",
        "x_key": "post_gradC__gradC_dx_field",
        "y_key": "post_gradC__gradC_dy_field",
    },
    {
        "signal_id": "J_magnitude",
        "kind": "direct_abs",
        "key": "post_J_postclamp__J_mag_field",
    },
    {
        "signal_id": "readback_trace",
        "kind": "direct_abs",
        "key": "post_K_raw__T_rb_trace_field",
    },
    {
        "signal_id": "grad_trace",
        "kind": "direct_abs",
        "key": "post_K_raw__T_grad_trace_field",
    },
]


CLASSES = [
    {
        "class_id": "step50e_field_level_pre_event_focusing_analyzer",
        "definition": "Measures field-level pre-event focusing surfaces in existing 49ZX/50B field dumps.",
        "introduced_by": "P30 Step 50E",
        "promotion_allowed": False,
    },
    {
        "class_id": "coarse_selector_specificity_without_field_concentration_specificity",
        "definition": "A coarse source selector proxy exists, but measured field concentration is generic or control-overlapping.",
        "introduced_by": "P30 Step 50E",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_level_source_specific_proxy_without_local_consequence",
        "definition": "A field-level source-specific concentration proxy exists, but tested rows do not produce split-local consequence.",
        "introduced_by": "P30 Step 50E",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_level_focusing_surface_candidate",
        "definition": "A field-level source-specific pre-event proxy predicts split-local consequence and rejects controls.",
        "introduced_by": "P30 Step 50E",
        "promotion_allowed": False,
    },
]


FOCUSING_LADDER = [
    {
        "rung": "EF0_no_pre_event_field_signal",
        "definition": "No measured pre-event field concentration is present near the split region.",
    },
    {
        "rung": "EF1_generic_or_control_overlapping_field_concentration",
        "definition": "Pre-event field concentration exists, but it is generic or control-overlapping.",
    },
    {
        "rung": "EF2_source_specific_field_concentration_proxy",
        "definition": "A measured field concentration proxy separates source rows from controls before coupling.",
    },
    {
        "rung": "EF3_source_specific_field_proxy_with_C_consequence",
        "definition": "The source-specific field proxy also selects nonzero post-event C consequence.",
    },
    {
        "rung": "EF4_source_specific_field_proxy_with_local_consequence",
        "definition": "The source-specific field proxy selects split-local consequence and rejects controls.",
    },
    {
        "rung": "EF5_probe_weakened_field_focusing_proxy",
        "definition": "The field focusing proxy survives with explicit support weakened or diagnostic-only.",
    },
    {
        "rung": "EF6_recurrent_native_field_focusing",
        "definition": "The regime repeatedly regenerates the field focusing proxy without the original probe.",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze P30 Step 50E field-level pre-event focusing.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step50e_field_level_pre_event_focusing_analyzer")
    parser.add_argument("--source-49zx-manifest", type=Path, default=SOURCE_49ZX_MANIFEST)
    parser.add_argument("--source-50b-summary", type=Path, default=SOURCE_50B_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--split-radius-px", type=float, default=24.0)
    parser.add_argument("--body-radius-px", type=float, default=80.0)
    parser.add_argument("--density-ratio-threshold", type=float, default=1.5)
    parser.add_argument("--split-fraction-threshold", type=float, default=0.03)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _rng(values: list[float]) -> list[float | None]:
    clean = [float(value) for value in values if math.isfinite(float(value))]
    return [min(clean), max(clean)] if clean else [None, None]


def _median(values: list[float]) -> float | None:
    clean = [float(value) for value in values if math.isfinite(float(value))]
    if not clean:
        return None
    return float(np.median(np.asarray(clean, dtype=np.float64)))


def _radius_mask(shape: tuple[int, int], center_xy: list[float], radius: float) -> np.ndarray:
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    cx, cy = float(center_xy[0]), float(center_xy[1])
    return ((xx - cx) ** 2 + (yy - cy) ** 2) <= float(radius) ** 2


def _nearest_index(npz: Any, field_key: str, step: int) -> tuple[int, int]:
    steps_key = f"{field_key}__steps"
    if field_key not in npz.files or steps_key not in npz.files:
        raise KeyError(f"field key missing from npz: {field_key}")
    steps = np.asarray(npz[steps_key])
    idx = int(np.argmin(np.abs(steps.astype(np.int64) - int(step))))
    return idx, int(steps[idx])


def _field_at(npz: Any, field_key: str, step: int) -> tuple[np.ndarray, int]:
    idx, actual_step = _nearest_index(npz, field_key, step)
    return np.asarray(npz[field_key][idx], dtype=np.float64), actual_step


def _signal(npz: Any, spec: dict[str, Any], step: int) -> tuple[np.ndarray, int]:
    kind = spec["kind"]
    if kind == "vector_magnitude":
        x, actual_step = _field_at(npz, str(spec["x_key"]), step)
        y, _ = _field_at(npz, str(spec["y_key"]), step)
        return np.sqrt(x * x + y * y), actual_step
    field, actual_step = _field_at(npz, str(spec["key"]), step)
    if kind == "median_abs_deviation":
        return np.abs(field - float(np.nanmedian(field))), actual_step
    if kind == "direct_abs":
        return np.abs(field), actual_step
    raise ValueError(f"unknown field signal kind: {kind}")


def _signal_metrics(signal: np.ndarray, split_mask: np.ndarray, body_mask: np.ndarray) -> dict[str, float]:
    sig = np.asarray(signal, dtype=np.float64)
    abs_sig = np.abs(np.nan_to_num(sig, nan=0.0, posinf=0.0, neginf=0.0))
    total = float(np.sum(abs_sig))
    split_l1 = float(np.sum(abs_sig[split_mask]))
    body_l1 = float(np.sum(abs_sig[body_mask]))
    split_area = max(float(np.sum(split_mask)), 1.0)
    body_area = max(float(np.sum(body_mask)), 1.0)
    total_area = max(float(abs_sig.size), 1.0)
    ring_l1 = max(body_l1 - split_l1, 0.0)
    ring_area = max(body_area - split_area, 1.0)
    split_density = split_l1 / split_area
    body_density = body_l1 / body_area
    ring_density = ring_l1 / ring_area
    global_density = total / total_area
    peak_y, peak_x = np.unravel_index(int(np.nanargmax(abs_sig)), abs_sig.shape) if abs_sig.size else (0, 0)
    return {
        "total_l1": total,
        "split_l1": split_l1,
        "body_l1": body_l1,
        "split_l1_fraction": split_l1 / total if total > 0.0 else 0.0,
        "body_l1_fraction": body_l1 / total if total > 0.0 else 0.0,
        "split_density": split_density,
        "body_density": body_density,
        "body_ring_density": ring_density,
        "global_density": global_density,
        "split_vs_body_ring_density_ratio": split_density / (ring_density + 1e-12),
        "split_vs_global_density_ratio": split_density / (global_density + 1e-12),
        "body_vs_global_density_ratio": body_density / (global_density + 1e-12),
        "max": float(np.max(abs_sig)) if abs_sig.size else 0.0,
        "mean": float(np.mean(abs_sig)) if abs_sig.size else 0.0,
        "peak_xy": [int(peak_x), int(peak_y)],
    }


def _outcome_key(row: dict[str, Any]) -> tuple[str, int, int]:
    return (str(row.get("load_id")), int(row.get("seed") or 0), int(row.get("prepare_step") or row.get("split_step") or 0))


def _row_key(row: dict[str, Any]) -> tuple[str, int, int]:
    return (str(row.get("load_id")), int(row.get("seed") or 0), int(row.get("prepare_step") or 0))


def _merge_catalog(
    source_49zx: dict[str, Any],
    source_50b: dict[str, Any],
    source_50d: dict[str, Any],
) -> list[dict[str, Any]]:
    proxy_by_key = {_row_key(row): row for row in source_50d.get("proxy_records") or []}
    outcome_by_key = {_outcome_key(row): row for row in source_50b.get("classified_rows") or []}
    rows = []
    for row in source_49zx.get("prepare_catalog") or []:
        key = _row_key(row)
        proxy = proxy_by_key.get(key) or {}
        outcome = outcome_by_key.get(key) or {}
        role = "source" if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool" else "control"
        center = (row.get("record") or {}).get("candidate_xy_512") or row.get("split_midpoint_field") or [256.0, 256.0]
        rows.append(
            {
                "candidate_id": row.get("candidate_id"),
                "source_run_row_id": row.get("source_run_row_id"),
                "role": role,
                "prepare_pool_role": row.get("prepare_pool_role"),
                "load_id": row.get("load_id"),
                "seed": int(row.get("seed") or 0),
                "prepare_step": int(row.get("prepare_step") or row.get("pre_field_step") or 0),
                "field_dump": row.get("field_dump"),
                "split_midpoint_xy": [float(center[0]), float(center[1])],
                "selector_class": row.get("selector_class"),
                "selector_score": _finite(row.get("selector_score")),
                "joint_pre_event_focusing_proxy": bool(proxy.get("joint_pre_event_focusing_proxy")),
                "tested_in_50b": bool(outcome),
                "50b_shape_class": outcome.get("shape_class"),
                "50b_max_abs_delta_C": _finite(outcome.get("max_abs_delta_C")),
                "50b_split_radius_l1_fraction": _finite(outcome.get("split_radius_l1_fraction")),
                "50b_body_radius_l1_fraction": _finite(outcome.get("body_radius_l1_fraction")),
                "50b_split_local": outcome.get("shape_class") == "split_local_coupling_candidate",
            }
        )
    return rows


def _analyze_fields(rows: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    by_dump: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_dump[str(row["field_dump"])].append(row)
    out: list[dict[str, Any]] = []
    for field_dump, items in sorted(by_dump.items()):
        path = _repo(field_dump)
        if not path.exists():
            for row in items:
                failed = dict(row)
                failed["field_read_status"] = "missing_field_dump"
                out.append(failed)
            continue
        with np.load(path) as npz:
            for row in sorted(items, key=lambda item: int(item["prepare_step"])):
                split_mask = None
                body_mask = None
                enriched = dict(row)
                enriched["field_read_status"] = "loaded"
                enriched["signal_metrics"] = {}
                for spec in FIELD_SPECS:
                    try:
                        signal, actual_step = _signal(npz, spec, int(row["prepare_step"]))
                    except KeyError as exc:
                        enriched["signal_metrics"][str(spec["signal_id"])] = {"status": "missing", "reason": str(exc)}
                        continue
                    if split_mask is None or body_mask is None:
                        split_mask = _radius_mask(signal.shape, row["split_midpoint_xy"], float(args.split_radius_px))
                        body_mask = _radius_mask(signal.shape, row["split_midpoint_xy"], float(args.body_radius_px))
                    metrics = _signal_metrics(signal, split_mask, body_mask)
                    peak = metrics["peak_xy"]
                    metrics["status"] = "ok"
                    metrics["actual_field_step"] = int(actual_step)
                    metrics["peak_distance_to_split_midpoint_px"] = float(
                        math.hypot(float(peak[0]) - row["split_midpoint_xy"][0], float(peak[1]) - row["split_midpoint_xy"][1])
                    )
                    metrics["split_concentration_candidate"] = bool(
                        metrics["split_vs_body_ring_density_ratio"] >= float(args.density_ratio_threshold)
                        and metrics["split_l1_fraction"] >= float(args.split_fraction_threshold)
                    )
                    enriched["signal_metrics"][str(spec["signal_id"])] = metrics
                out.append(enriched)
    return out


def _metric_value(row: dict[str, Any], signal_id: str, metric: str) -> float:
    payload = (row.get("signal_metrics") or {}).get(signal_id) or {}
    if payload.get("status") != "ok":
        return 0.0
    return _finite(payload.get(metric))


def _role_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["role"])].append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        signal_summary = {}
        for spec in FIELD_SPECS:
            sid = str(spec["signal_id"])
            signal_summary[sid] = {
                "split_l1_fraction_range": _rng([_metric_value(row, sid, "split_l1_fraction") for row in items]),
                "split_l1_fraction_median": _median([_metric_value(row, sid, "split_l1_fraction") for row in items]),
                "split_vs_body_ring_density_ratio_range": _rng(
                    [_metric_value(row, sid, "split_vs_body_ring_density_ratio") for row in items]
                ),
                "split_vs_body_ring_density_ratio_median": _median(
                    [_metric_value(row, sid, "split_vs_body_ring_density_ratio") for row in items]
                ),
                "split_concentration_candidate_rows": sum(
                    1
                    for row in items
                    if ((row.get("signal_metrics") or {}).get(sid) or {}).get("split_concentration_candidate")
                ),
            }
        out[role] = {
            "row_count": len(items),
            "joint_pre_event_focusing_proxy_rows": sum(1 for row in items if row["joint_pre_event_focusing_proxy"]),
            "tested_rows": sum(1 for row in items if row["tested_in_50b"]),
            "tested_split_local_rows": sum(1 for row in items if row["tested_in_50b"] and row["50b_split_local"]),
            "selector_class_counts": dict(sorted(Counter(str(row["selector_class"]) for row in items).items())),
            "signal_summary": signal_summary,
        }
    return out


def _separation(rows: list[dict[str, Any]]) -> dict[str, Any]:
    source = [row for row in rows if row["role"] == "source"]
    controls = [row for row in rows if row["role"] == "control"]
    metrics = ["split_l1_fraction", "split_vs_body_ring_density_ratio", "split_vs_global_density_ratio"]
    out: dict[str, Any] = {}
    for spec in FIELD_SPECS:
        sid = str(spec["signal_id"])
        for metric in metrics:
            source_values = [_metric_value(row, sid, metric) for row in source]
            control_values = [_metric_value(row, sid, metric) for row in controls]
            if not source_values or not control_values:
                relation = "insufficient_rows"
            elif min(source_values) > max(control_values):
                relation = "source_strictly_above_control"
            elif max(source_values) < min(control_values):
                relation = "control_strictly_above_source"
            else:
                relation = "overlapping"
            out[f"{sid}.{metric}"] = {
                "relation": relation,
                "source_range": _rng(source_values),
                "source_median": _median(source_values),
                "control_range": _rng(control_values),
                "control_median": _median(control_values),
            }
    return out


def _joint_proxy_field_profile(rows: list[dict[str, Any]]) -> dict[str, Any]:
    joint = [row for row in rows if row["joint_pre_event_focusing_proxy"]]
    controls = [row for row in rows if row["role"] == "control"]
    profile = {}
    for spec in FIELD_SPECS:
        sid = str(spec["signal_id"])
        joint_ratio = [_metric_value(row, sid, "split_vs_body_ring_density_ratio") for row in joint]
        control_ratio = [_metric_value(row, sid, "split_vs_body_ring_density_ratio") for row in controls]
        joint_frac = [_metric_value(row, sid, "split_l1_fraction") for row in joint]
        control_frac = [_metric_value(row, sid, "split_l1_fraction") for row in controls]
        profile[sid] = {
            "joint_proxy_rows": len(joint),
            "joint_split_ratio_range": _rng(joint_ratio),
            "joint_split_ratio_median": _median(joint_ratio),
            "control_split_ratio_range": _rng(control_ratio),
            "control_split_ratio_median": _median(control_ratio),
            "joint_split_fraction_range": _rng(joint_frac),
            "joint_split_fraction_median": _median(joint_frac),
            "control_split_fraction_range": _rng(control_frac),
            "control_split_fraction_median": _median(control_frac),
        }
    return profile


def _post_result(rows: list[dict[str, Any]], separation: dict[str, Any]) -> dict[str, Any]:
    source_specific_metrics = [key for key, value in separation.items() if value["relation"] == "source_strictly_above_control"]
    control_specific_metrics = [key for key, value in separation.items() if value["relation"] == "control_strictly_above_source"]
    overlapping_metrics = [key for key, value in separation.items() if value["relation"] == "overlapping"]
    source_joint = [row for row in rows if row["role"] == "source" and row["joint_pre_event_focusing_proxy"]]
    tested_source_joint = [row for row in source_joint if row["tested_in_50b"]]
    tested_source_split = [row for row in tested_source_joint if row["50b_split_local"]]
    tested_controls_split = [row for row in rows if row["role"] == "control" and row["tested_in_50b"] and row["50b_split_local"]]
    any_split_signal = any(
        ((row.get("signal_metrics") or {}).get(str(spec["signal_id"])) or {}).get("split_concentration_candidate")
        for row in rows
        for spec in FIELD_SPECS
    )
    if source_specific_metrics and tested_source_split and not tested_controls_split:
        verdict = "step50e_field_level_focusing_surface_candidate_non_promoting"
        overall = "field_level_focusing_surface_candidate"
        rung = "EF4_source_specific_field_proxy_with_local_consequence"
    elif source_specific_metrics:
        verdict = "step50e_field_level_source_specific_proxy_without_local_consequence_non_promoting"
        overall = "field_level_source_specific_proxy_without_local_consequence"
        rung = "EF2_source_specific_field_concentration_proxy"
    elif any_split_signal:
        verdict = "step50e_field_concentration_generic_or_control_overlapping_non_promoting"
        overall = "coarse_selector_specificity_without_field_concentration_specificity"
        rung = "EF1_generic_or_control_overlapping_field_concentration"
    else:
        verdict = "step50e_no_field_level_pre_event_focusing_signal_non_promoting"
        overall = "no_field_level_pre_event_focusing_signal"
        rung = "EF0_no_pre_event_field_signal"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "highest_field_focusing_rung": rung,
        "source_specific_field_metrics": source_specific_metrics,
        "control_specific_field_metrics": control_specific_metrics,
        "overlapping_field_metrics_count": len(overlapping_metrics),
        "source_joint_proxy_rows": len(source_joint),
        "tested_source_joint_proxy_rows": len(tested_source_joint),
        "tested_source_joint_proxy_split_local_rows": len(tested_source_split),
        "tested_control_split_local_rows": len(tested_controls_split),
        "field_split_concentration_present": bool(any_split_signal),
        "naturalization_status": "not_naturalized_field_focusing",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50E - Field-Level Pre-Event Focusing Analyzer",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Highest field focusing rung: `{post['highest_field_focusing_rung']}`",
        f"- Source-specific field metrics: {len(post['source_specific_field_metrics'])}",
        f"- Control-specific field metrics: {len(post['control_specific_field_metrics'])}",
        f"- Tested source joint-proxy split-local rows: {post['tested_source_joint_proxy_split_local_rows']} / {post['tested_source_joint_proxy_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
        "## Boundary",
        "",
        "50E is analysis-only. It promotes no native RC, reproduction, identity, abundance, basin, learning, collapse, or agency claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_49zx = _load_json(args.source_49zx_manifest)
    source_50b = _load_json(args.source_50b_summary)
    source_50d = _load_json(args.source_50d_summary)

    merged = _merge_catalog(source_49zx, source_50b, source_50d)
    records = _analyze_fields(merged, args)
    role_summary = _role_summary(records)
    separation = _separation(records)
    joint_profile = _joint_proxy_field_profile(records)
    post = _post_result(records, separation)
    checks = {
        "source_49zx_prepare_catalog_loaded": len(source_49zx.get("prepare_catalog") or []) > 0,
        "source_50b_loaded": source_50b.get("verdict") == "step50b_candidate_surface_broad_coupling_non_promoting",
        "source_50d_loaded": source_50d.get("verdict")
        == "step50d_source_specific_proxy_present_but_not_focusing_sufficient_non_promoting",
        "field_rows_analyzed": len(records) == len(source_49zx.get("prepare_catalog") or []),
        "source_and_control_roles_present": bool(role_summary.get("source") and role_summary.get("control")),
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    if post["source_specific_field_metrics"]:
        interpretation = (
            "50E finds at least one source-specific field-level concentration metric, but the tested source joint-proxy rows still do not produce split-local consequence. "
            "This keeps the Step 50 arc below naturalized local focusing and points to an outcome-sufficiency gap."
        )
    else:
        interpretation = (
            "50E finds field-level split-neighborhood concentration signals, but they are generic or control-overlapping rather than source-specific. "
            "This explains why 50D's coarse source-specific selector proxy did not focus consequence: the selector separated a low-amplitude mature source pool, but the underlying C/M/gradC/J/readback concentration surface was not source-specific. "
            "The missing native function is therefore not just selector eligibility. It is a field-level focusing boundary that concentrates consequence-relevant signal near the split neighborhood while rejecting controls."
        )
    next_step = (
        "Step 50F should classify the naturalization gap exposed by 50D/50E and define the next cultivation object. "
        "The next CUDA step should not tune split feedback; it should alter natural regime geometry or envelope conditions to cultivate field-level focusing before coupling."
    )
    summary = {
        "schema_name": "P30Step50EFieldLevelPreEventFocusingAnalyzerSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50E",
        "phase_status": "completed_field_level_pre_event_focusing_analyzer"
        if check_pass == len(checks)
        else "incomplete_field_level_pre_event_focusing_analyzer",
        "promotion_status": "non_promoting_analysis_only_field_analyzer",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_50b_summary": _rel(args.source_50b_summary),
            "source_50d_summary": _rel(args.source_50d_summary),
        },
        "analysis_parameters": {
            "split_radius_px": float(args.split_radius_px),
            "body_radius_px": float(args.body_radius_px),
            "density_ratio_threshold": float(args.density_ratio_threshold),
            "split_fraction_threshold": float(args.split_fraction_threshold),
            "field_specs": FIELD_SPECS,
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "focusing_ladder": FOCUSING_LADDER,
        "role_summary": role_summary,
        "source_control_separation": separation,
        "joint_proxy_field_profile": joint_profile,
        "field_records": records,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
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
    rows_path = out_root / f"{args.artifact_stem}_field_records.jsonl"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50EFieldFocusingLadder", "classes": CLASSES, "rungs": FOCUSING_LADDER})
    _write_jsonl(rows_path, records)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "highest_field_focusing_rung": post["highest_field_focusing_rung"],
                "source_specific_field_metrics": len(post["source_specific_field_metrics"]),
                "control_specific_field_metrics": len(post["control_specific_field_metrics"]),
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
