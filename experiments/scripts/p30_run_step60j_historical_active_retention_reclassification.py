#!/usr/bin/env python3
"""P30 Step 60J: historical active-retention reclassification."""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
from pathlib import Path
from statistics import mean, median
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60j-historical-active-retention-reclassification-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60j_historical_active_retention_reclassification_summary_v1.json"
SOURCE_60I = (
    ROOT
    / "outputs/p30/step60i-minimal-active-retention-condition-v1"
    / "p30_step60i_minimal_active_retention_condition_summary.json"
)
CALIBRATION_STEP = "step60e-long-gaussian-relaxation-turning-point-v1"


INTRO = """\
Step 60J applies the Step 60I minimal active-retention condition to accessible
historical field dumps before proposing geometry or running CUDA.

60I found a clean observed condition inside Step 60E/60G:

  delayed turn window,
  post-turn non-peak C/J authority,
  active metric overlap,
  ghost not dominant.

60J asks whether that condition appears anywhere else in the currently
accessible P30 field history, or whether it remains restricted to the Step 60E
legacy blob source mode. Step 60E rows are kept as calibration rows; all other
field dumps are treated as historical rows.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apply the 60I active-retention condition to historical P30 field dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60i", type=Path, default=SOURCE_60I)
    parser.add_argument("--field-root", type=Path, default=ROOT / "outputs/p30")
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60j_historical_active_retention_reclassification")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--baseline-mode", choices=("auto", "fixed", "quantile"), default="auto")
    parser.add_argument("--baseline-quantile", type=float, default=0.05)
    parser.add_argument("--low-c-threshold", type=float, default=0.02)
    parser.add_argument("--top-frac", type=float, default=0.01)
    parser.add_argument("--metric-top-frac", type=float, default=0.05)
    parser.add_argument("--readback-top-frac", type=float, default=0.05)
    parser.add_argument("--turning-peak-threshold", type=float, default=0.35)
    parser.add_argument("--turning-effective-area-threshold", type=float, default=0.10)
    parser.add_argument("--turning-top-delta", type=float, default=0.02)
    parser.add_argument("--turning-effective-area-drop", type=float, default=0.05)
    parser.add_argument("--delayed-turn-min-step", type=int, default=250)
    parser.add_argument("--pre-turn-sample-min", type=int, default=24)
    parser.add_argument("--active-score-min", type=float, default=0.50)
    parser.add_argument("--body-c-share-min", type=float, default=0.50)
    parser.add_argument("--body-j-share-min", type=float, default=0.60)
    parser.add_argument("--metric-active-overlap-min", type=float, default=0.20)
    parser.add_argument("--metric-ghost-max", type=float, default=0.60)
    parser.add_argument("--readback-ghost-max", type=float, default=0.20)
    parser.add_argument("--max-files", type=int, default=None)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_sanitize(payload), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(_json_sanitize(row), sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _json_sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _json_sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_sanitize(v) for v in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    return value


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(idx) for idx, step in enumerate(steps.tolist())}


def _top_mask(values: np.ndarray, frac: float) -> np.ndarray:
    flat = np.asarray(values, dtype=np.float32).reshape(-1)
    n = int(flat.size)
    k = max(1, int(round(float(frac) * n)))
    if k >= n:
        threshold = float(np.nanmin(flat))
    else:
        threshold = float(np.partition(np.nan_to_num(flat, nan=0.0), n - k)[n - k])
    return np.asarray(values) >= threshold


def _centered_support(values: np.ndarray | None, frac: float) -> np.ndarray | None:
    if values is None:
        return None
    arr = np.asarray(values, dtype=np.float32)
    centered = np.abs(arr - np.nanmedian(arr))
    if float(np.nanmax(centered)) <= 1.0e-12:
        return np.zeros(arr.shape, dtype=bool)
    return _top_mask(np.nan_to_num(centered, nan=0.0), frac)


def _optional_series(z: np.lib.npyio.NpzFile, key: str) -> tuple[np.ndarray, dict[int, int]] | None:
    step_key = f"{key}__steps"
    if key not in z.files or step_key not in z.files:
        return None
    return np.asarray(z[key], dtype=np.float32), _index_by_step(z[step_key])


def _select(series: tuple[np.ndarray, dict[int, int]] | None, step: int) -> np.ndarray | None:
    if series is None:
        return None
    arr, index = series
    idx = index.get(int(step))
    if idx is None:
        return None
    return np.asarray(arr[idx], dtype=np.float32)


def _baseline(C: np.ndarray, row_id: str, args: argparse.Namespace) -> float:
    if str(args.baseline_mode) == "fixed":
        return float(args.background)
    if str(args.baseline_mode) == "auto" and row_id.startswith("60e_controlled_"):
        return float(args.background)
    return float(np.quantile(C, float(args.baseline_quantile)))


def _support_fractions(
    *,
    mask: np.ndarray | None,
    c_support: np.ndarray,
    body: np.ndarray,
    peak: np.ndarray,
    Jv: np.ndarray,
) -> dict[str, float | None]:
    if mask is None:
        return {
            "top_low_c_fraction": None,
            "top_low_c_low_j_fraction": None,
            "top_active_body_fraction": None,
            "top_peak_fraction": None,
        }
    count = max(int(np.count_nonzero(mask)), 1)
    low_j_threshold = float(np.quantile(Jv[c_support], 0.25)) if np.any(c_support) else float(np.quantile(Jv, 0.25))
    low_c = ~c_support
    low_c_low_j = low_c & (Jv <= low_j_threshold)
    return {
        "top_low_c_fraction": float(np.count_nonzero(mask & low_c) / count),
        "top_low_c_low_j_fraction": float(np.count_nonzero(mask & low_c_low_j) / count),
        "top_active_body_fraction": float(np.count_nonzero(mask & body) / count),
        "top_peak_fraction": float(np.count_nonzero(mask & peak) / count),
    }


def _sample_metrics(
    *,
    row_id: str,
    source_step: str,
    step: int,
    C: np.ndarray,
    J: np.ndarray | None,
    G: np.ndarray | None,
    RB: np.ndarray | None,
    args: argparse.Namespace,
) -> dict[str, Any]:
    values = np.asarray(C, dtype=np.float32)
    baseline = _baseline(values, row_id, args)
    excess = np.clip(values - baseline, 0.0, None)
    total_c = float(np.sum(excess, dtype=np.float64))
    n = int(excess.size)
    peak = _top_mask(excess, float(args.top_frac)) if total_c > 1.0e-12 else np.zeros(excess.shape, dtype=bool)
    c_support = excess > float(args.low_c_threshold)
    body = c_support & (~peak)
    Jv = np.asarray(J, dtype=np.float32) if J is not None else np.zeros(excess.shape, dtype=np.float32)
    j_support_sum = float(np.sum(Jv[c_support], dtype=np.float64))
    metric_top = _centered_support(G, float(args.metric_top_frac))
    readback_top = _centered_support(RB, float(args.readback_top_frac))

    peak_c_mass = float(np.sum(excess[peak], dtype=np.float64))
    body_c_mass = float(np.sum(excess[body], dtype=np.float64))
    peak_j_sum = float(np.sum(Jv[peak], dtype=np.float64))
    body_j_sum = float(np.sum(Jv[body], dtype=np.float64))
    body_c_mass_share = float(body_c_mass / (total_c + 1.0e-12)) if total_c > 0.0 else 0.0
    peak_c_mass_share = float(peak_c_mass / (total_c + 1.0e-12)) if total_c > 0.0 else 0.0
    body_j_authority_share = float(body_j_sum / (j_support_sum + 1.0e-12)) if j_support_sum > 0.0 else 0.0
    peak_j_authority_share = float(peak_j_sum / (j_support_sum + 1.0e-12)) if j_support_sum > 0.0 else 0.0
    active_support_score = math.sqrt(max(body_c_mass_share, 0.0) * max(body_j_authority_share, 0.0))
    metric_fracs = _support_fractions(mask=metric_top, c_support=c_support, body=body, peak=peak, Jv=Jv)
    readback_fracs = _support_fractions(mask=readback_top, c_support=c_support, body=body, peak=peak, Jv=Jv)
    sum_sq = float(np.sum(excess * excess, dtype=np.float64))
    effective_area_fraction = (
        float((total_c * total_c) / ((sum_sq + 1.0e-12) * float(n))) if total_c > 0.0 else 0.0
    )
    return {
        "row_id": row_id,
        "source_step": source_step,
        "step": int(step),
        "baseline": baseline,
        "structured_mass": total_c,
        "effective_area_fraction": effective_area_fraction,
        "peak_c_mass_share": peak_c_mass_share,
        "body_c_mass_share": body_c_mass_share,
        "peak_j_authority_share": peak_j_authority_share,
        "body_j_authority_share": body_j_authority_share,
        "active_support_score": active_support_score,
        "metric_top_active_body_fraction": metric_fracs["top_active_body_fraction"],
        "metric_top_low_c_fraction": metric_fracs["top_low_c_fraction"],
        "readback_top_active_body_fraction": readback_fracs["top_active_body_fraction"],
        "readback_top_low_c_fraction": readback_fracs["top_low_c_fraction"],
    }


def _find_field_dumps(root: Path, max_files: int | None) -> list[Path]:
    files: list[Path] = []
    for dirpath, _, filenames in os.walk(root, followlinks=False):
        for name in filenames:
            if name.endswith(".fields.npz"):
                files.append(Path(dirpath) / name)
    files = sorted(files)
    if max_files is not None:
        files = files[: max(0, int(max_files))]
    return files


def _ids(path: Path) -> tuple[str, str, bool]:
    rel = _rel(path)
    parts = Path(rel).parts
    if len(parts) > 2 and parts[0] == "outputs" and parts[1] == "p30":
        source_step = parts[2]
    elif len(parts) > 1 and parts[0] == "outputs":
        source_step = parts[1]
    else:
        source_step = parts[0]
    row_id = path.parent.parent.name if path.parent.name == "telemetry" else path.stem
    is_calibration = CALIBRATION_STEP in parts
    return row_id, source_step, is_calibration


def _mean(rows: list[dict[str, Any]], key: str) -> float | None:
    vals = [float(row[key]) for row in rows if row.get(key) is not None and math.isfinite(float(row[key]))]
    return float(sum(vals) / len(vals)) if vals else None


def _condition_parts(summary: dict[str, Any], args: argparse.Namespace) -> dict[str, bool]:
    return {
        "delayed_turn_window": int(summary.get("pre_turn_sample_count") or 0) >= int(args.pre_turn_sample_min)
        and float(summary.get("turning_point_step") or 0.0) >= float(args.delayed_turn_min_step),
        "post_turn_active_body_authority": float(summary.get("post_turn_active_support_score_mean") or 0.0)
        >= float(args.active_score_min)
        and float(summary.get("post_turn_body_c_mass_share_mean") or 0.0) >= float(args.body_c_share_min)
        and float(summary.get("post_turn_body_j_authority_share_mean") or 0.0) >= float(args.body_j_share_min),
        "active_geometry_overlap": float(summary.get("post_turn_metric_active_body_overlap_mean") or 0.0)
        >= float(args.metric_active_overlap_min),
        "ghost_not_dominant": (
            summary.get("post_turn_metric_ghost_fraction_mean") is not None
            and float(summary.get("post_turn_metric_ghost_fraction_mean")) <= float(args.metric_ghost_max)
            and summary.get("post_turn_readback_ghost_fraction_mean") is not None
            and float(summary.get("post_turn_readback_ghost_fraction_mean")) <= float(args.readback_ghost_max)
        ),
    }


def _classify_parts(summary: dict[str, Any], parts: dict[str, bool]) -> str:
    if all(parts.values()):
        return "active_retention_condition_pass"
    if not parts["delayed_turn_window"] and parts["post_turn_active_body_authority"]:
        return "active_body_without_delayed_turn_window"
    if parts["delayed_turn_window"] and not parts["post_turn_active_body_authority"]:
        return "delayed_turn_without_active_body_authority"
    if parts["post_turn_active_body_authority"] and not parts["active_geometry_overlap"]:
        return "active_body_metric_decoupled"
    if parts["post_turn_active_body_authority"] and not parts["ghost_not_dominant"]:
        return "active_body_with_dominant_ghost"
    if float(summary.get("post_turn_metric_ghost_fraction_mean") or 0.0) > 0.60:
        return "passive_metric_ghost_or_peak_dominant"
    return "condition_absent_or_weak"


def _analyze_file(path: Path, args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    row_id, source_step, is_calibration = _ids(path)
    c_key = "post_core_pre_closure__C_field"
    samples: list[dict[str, Any]] = []
    with np.load(path) as z:
        c_pair = _optional_series(z, c_key)
        if c_pair is None:
            return (
                {
                    "row_id": row_id,
                    "source_step": source_step,
                    "field_dump": _rel(path),
                    "is_calibration": is_calibration,
                    "analysis_status": "missing_C_field",
                    "condition_class": "missing_C_field",
                },
                samples,
            )
        c_series, c_index = c_pair
        j_series = _optional_series(z, "post_J_postclamp__J_mag_field")
        g_series = _optional_series(z, "post_g_postblend__G_frob_field")
        rb_series = _optional_series(z, "post_K_raw__T_rb_trace_field")
        for step in sorted(c_index):
            C = np.asarray(c_series[c_index[step]], dtype=np.float32)
            samples.append(
                _sample_metrics(
                    row_id=row_id,
                    source_step=source_step,
                    step=int(step),
                    C=C,
                    J=_select(j_series, int(step)),
                    G=_select(g_series, int(step)),
                    RB=_select(rb_series, int(step)),
                    args=args,
                )
            )
    if not samples:
        return (
            {
                "row_id": row_id,
                "source_step": source_step,
                "field_dump": _rel(path),
                "is_calibration": is_calibration,
                "analysis_status": "no_samples",
                "condition_class": "no_samples",
            },
            samples,
        )

    first = samples[0]
    concentrated = [
        float(sample["peak_c_mass_share"]) >= float(args.turning_peak_threshold)
        or float(sample["effective_area_fraction"]) <= float(args.turning_effective_area_threshold)
        for sample in samples
    ]
    if concentrated[0]:
        turn_idx = 0
        relaxation_class = "already_concentrated_at_first_observed_sample"
    else:
        turn_idx = None
        relaxation_class = "no_concentration_turn_observed"
        for idx, sample in enumerate(samples[1:], start=1):
            top_delta = float(sample["peak_c_mass_share"]) - float(first["peak_c_mass_share"])
            eff_drop = float(first["effective_area_fraction"]) - float(sample["effective_area_fraction"])
            if concentrated[idx] or top_delta >= float(args.turning_top_delta) or eff_drop >= float(args.turning_effective_area_drop):
                turn_idx = idx
                relaxation_class = "delayed_concentration_turning_point_observed"
                break
    post = samples[turn_idx:] if turn_idx is not None else []
    pre = samples[:turn_idx] if turn_idx is not None else samples
    summary = {
        "row_id": row_id,
        "source_step": source_step,
        "field_dump": _rel(path),
        "is_calibration": is_calibration,
        "analysis_status": "classified",
        "sample_count": len(samples),
        "first_step": int(first["step"]),
        "last_step": int(samples[-1]["step"]),
        "turning_point_step": None if turn_idx is None else int(samples[turn_idx]["step"]),
        "pre_turn_sample_count": len(pre),
        "post_turn_sample_count": len(post),
        "relaxation_class": relaxation_class,
        "early_active_support_score": float(first["active_support_score"]),
        "last_active_support_score": float(samples[-1]["active_support_score"]),
        "post_turn_active_support_score_mean": _mean(post, "active_support_score"),
        "post_turn_body_c_mass_share_mean": _mean(post, "body_c_mass_share"),
        "post_turn_body_j_authority_share_mean": _mean(post, "body_j_authority_share"),
        "post_turn_metric_active_body_overlap_mean": _mean(post, "metric_top_active_body_fraction"),
        "post_turn_metric_ghost_fraction_mean": _mean(post, "metric_top_low_c_fraction"),
        "post_turn_readback_ghost_fraction_mean": _mean(post, "readback_top_low_c_fraction"),
    }
    parts = _condition_parts(summary, args)
    summary["condition_parts"] = parts
    summary["condition_pass"] = all(parts.values())
    summary["condition_class"] = _classify_parts(summary, parts)
    return summary, samples


def _counter(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return dict(sorted(out.items()))


def _stats(values: list[float | None]) -> dict[str, float | None]:
    vals = [float(v) for v in values if v is not None and math.isfinite(float(v))]
    if not vals:
        return {"min": None, "median": None, "mean": None, "max": None}
    return {"min": min(vals), "median": median(vals), "mean": mean(vals), "max": max(vals)}


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_step: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_step.setdefault(str(row.get("source_step")), []).append(row)
    out: dict[str, Any] = {}
    for source_step, group in sorted(by_step.items()):
        out[source_step] = {
            "row_count": len(group),
            "class_counts": _counter(group, "condition_class"),
            "condition_pass_count": sum(1 for row in group if row.get("condition_pass")),
            "post_turn_active_support_score": _stats(
                [row.get("post_turn_active_support_score_mean") for row in group]
            ),
            "post_turn_metric_ghost_fraction": _stats(
                [row.get("post_turn_metric_ghost_fraction_mean") for row in group]
            ),
        }
    return out


def _markdown_report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 60J - Historical Active-Retention Reclassification",
        "",
        INTRO.rstrip(),
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']}`",
        "",
        "## Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Counts",
        "",
        f"- Calibration rows: {post['calibration_row_count']}",
        f"- Calibration condition passes: {post['calibration_condition_pass_count']}",
        f"- Historical rows: {post['historical_row_count']}",
        f"- Historical condition passes: {post['historical_condition_pass_count']}",
        "",
        "## Interpretation",
        "",
        post["interpretation"],
        "",
        "## Next",
        "",
        f"`{post['next_step']['step_id']}` - {post['next_step']['title']}",
        "",
        post["next_step"]["purpose"],
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    s60i = _load_json(args.source_60i)
    p60i = _post(s60i)
    files = _find_field_dumps(_repo(args.field_root), args.max_files)
    row_summaries: list[dict[str, Any]] = []
    sample_metrics: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []
    for path in files:
        try:
            summary, samples = _analyze_file(path, args)
            row_summaries.append(summary)
            sample_metrics.extend(samples)
        except Exception as exc:  # pragma: no cover - diagnostic should continue.
            row_id, source_step, is_calibration = _ids(path)
            failed.append(
                {
                    "field_dump": _rel(path),
                    "row_id": row_id,
                    "source_step": source_step,
                    "is_calibration": is_calibration,
                    "error": str(exc),
                }
            )

    classified = [row for row in row_summaries if row.get("analysis_status") == "classified"]
    calibration = [row for row in classified if row.get("is_calibration")]
    historical = [row for row in classified if not row.get("is_calibration")]
    calibration_pass = [row for row in calibration if row.get("condition_pass")]
    historical_pass = [row for row in historical if row.get("condition_pass")]
    historical_active_without_window = [
        row for row in historical if row.get("condition_class") == "active_body_without_delayed_turn_window"
    ]
    historical_near = [
        row
        for row in historical
        if not row.get("condition_pass")
        and row.get("condition_class")
        in {
            "active_body_without_delayed_turn_window",
            "active_body_metric_decoupled",
            "active_body_with_dominant_ghost",
            "delayed_turn_without_active_body_authority",
        }
    ]
    if historical_pass:
        overall_class = "historical_active_retention_condition_candidates_found"
        verdict = "step60j_historical_active_retention_candidates_found_non_promoting"
    elif historical_active_without_window:
        overall_class = "historical_active_body_authority_present_but_delayed_turn_window_absent"
        verdict = "step60j_historical_active_body_present_delayed_window_absent_non_promoting"
    elif historical_near:
        overall_class = "historical_active_retention_condition_absent_but_near_half_objects_found"
        verdict = "step60j_historical_active_retention_absent_near_half_objects_found_non_promoting"
    else:
        overall_class = "historical_active_retention_condition_absent_in_accessible_field_dumps"
        verdict = "step60j_historical_active_retention_condition_absent_non_promoting"

    interpretation = (
        "60J applies the 60I condition without new CUDA. Calibration rows check whether the condition is still "
        "recognized in Step 60E. Historical rows test whether the same active carrier relation appears elsewhere. "
        "A historical pass would be a candidate for reanalysis, not promotion; absence or half-objects would mean "
        "the current condition remains source-mode specific or not visible in accessible dumps."
    )
    checks = {
        "analysis_only": True,
        "source_60i_expected": p60i.get("overall_class")
        == "minimal_active_retention_condition_is_delayed_turn_body_cj_authority_with_active_geometry_overlap",
        "field_dumps_found": len(files) > 0,
        "rows_classified": len(classified) > 0,
        "calibration_rows_present": len(calibration) > 0,
        "historical_rows_present": len(historical) > 0,
        "calibration_condition_recovered": len(calibration_pass) >= 3,
        "failed_files_below_half": len(failed) < max(len(files) / 2.0, 1.0),
        "no_cuda_or_geometry": True,
    }
    result = {
        "schema_name": "P30Step60JHistoricalActiveRetentionReclassificationSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_historical_active_retention_reclassification",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "field_dump_count": len(files),
            "classified_row_count": len(classified),
            "failed_file_count": len(failed),
            "calibration_row_count": len(calibration),
            "calibration_condition_pass_count": len(calibration_pass),
            "historical_row_count": len(historical),
            "historical_condition_pass_count": len(historical_pass),
            "historical_active_without_delayed_window_count": len(historical_active_without_window),
            "historical_near_half_object_count": len(historical_near),
            "calibration_class_counts": _counter(calibration, "condition_class"),
            "historical_class_counts": _counter(historical, "condition_class"),
            "historical_pass_rows": historical_pass,
            "historical_active_without_delayed_window_rows": historical_active_without_window[:30],
            "historical_near_rows": historical_near[:30],
            "historical_group_summary": _group_summary(historical),
            "thresholds": {
                "baseline_mode": str(args.baseline_mode),
                "background": float(args.background),
                "delayed_turn_min_step": int(args.delayed_turn_min_step),
                "pre_turn_sample_min": int(args.pre_turn_sample_min),
                "active_score_min": float(args.active_score_min),
                "body_c_share_min": float(args.body_c_share_min),
                "body_j_share_min": float(args.body_j_share_min),
                "metric_active_overlap_min": float(args.metric_active_overlap_min),
                "metric_ghost_max": float(args.metric_ghost_max),
                "readback_ghost_max": float(args.readback_ghost_max),
            },
            "interpretation": interpretation,
            "not_claimed": [
                "causal proof",
                "new geometry",
                "CUDA validation",
                "naturalization",
                "abundance",
                "semantic basin identity",
                "source-mode independence",
            ],
            "next_step": {
                "step_id": "60K",
                "title": "Delayed-Turn Source-Mode Cause Audit",
                "mode": "analysis_first",
                "purpose": (
                    "Compare historical early-turn active-body rows against Step 60E delayed-turn legacy rows to "
                    "identify what controls the delayed-turn window: source-mode path, baseline/background, "
                    "material arrival cadence, or metric/readback timing."
                ),
            },
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60i": _rel(args.source_60i),
            "field_root": _rel(args.field_root),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_jsonl(out_root / f"{args.artifact_stem}_row_summaries.jsonl", row_summaries)
    _write_jsonl(out_root / f"{args.artifact_stem}_sample_metrics.jsonl", sample_metrics)
    _write_jsonl(out_root / f"{args.artifact_stem}_failed_files.jsonl", failed)
    _write_text(out_root / f"{args.artifact_stem}_report.md", _markdown_report(result))
    _write_json(_repo(args.summary_config), result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
