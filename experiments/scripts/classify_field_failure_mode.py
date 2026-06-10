#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


EPS = 1e-12


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Classify field-persistence failure mode (domain/internal/mixed/undetermined).",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--artifact-dir", type=Path, help="Run directory containing field_series.npz and field_scores.json")
    g.add_argument("--field-series-npz", type=Path, help="Path to field_series.npz")

    ap.add_argument("--field-scores-json", type=Path, default=None, help="Optional field_scores.json path")
    ap.add_argument("--out-json", type=Path, default=None, help="Output classifier json path")
    ap.add_argument("--update-field-scores", action="store_true", help="Inject classifier payload into field_scores.json")
    ap.add_argument("--emit-report", action="store_true", help="Write classify_report.md next to output json")

    ap.add_argument("--tail-fraction", type=float, default=None, help="Override tail fraction (defaults to field_scores tail_fraction or 0.25)")
    ap.add_argument("--delta-rg-thr", type=float, default=1e-2)
    ap.add_argument("--delta-rm-thr", type=float, default=1e-3)
    ap.add_argument("--delta-p2r-thr", type=float, default=1e-1)
    ap.add_argument("--delta-hn-thr", type=float, default=1e-3)
    ap.add_argument("--corr-min", type=float, default=0.6)
    ap.add_argument("--rg-drop-frac-min", type=float, default=0.05)
    ap.add_argument("--rg-slope-min", type=float, default=1e-2)
    ap.add_argument("--p2r-slope-min", type=float, default=1e-2)
    ap.add_argument("--p2r-ratio-min", type=float, default=1.1)
    ap.add_argument("--hn-drop-min", type=float, default=0.01)
    ap.add_argument("--hn-slope-min", type=float, default=1e-4)
    ap.add_argument("--contractile-evidence-min", type=float, default=1e-3)
    ap.add_argument("--rm-negative-frac-min", type=float, default=0.6)
    ap.add_argument("--min-mode-samples", type=int, default=8)
    ap.add_argument("--json", action="store_true", help="Print classifier json to stdout")
    return ap.parse_args()


def _tail_indices(n: int, tail_fraction: float, min_samples: int = 3) -> np.ndarray:
    if n <= 0:
        return np.asarray([], dtype=np.int64)
    frac = min(0.9, max(0.05, float(tail_fraction)))
    want = max(1, int(math.ceil(frac * n)))
    keep = min(n, max(int(min_samples), want))
    start = max(0, n - keep)
    return np.arange(start, n, dtype=np.int64)


def _nan_corr(a: np.ndarray, b: np.ndarray) -> float:
    valid = np.isfinite(a) & np.isfinite(b)
    if valid.sum() < 3:
        return float("nan")
    aa = a[valid]
    bb = b[valid]
    if float(np.std(aa)) <= EPS or float(np.std(bb)) <= EPS:
        return float("nan")
    return float(np.corrcoef(aa, bb)[0, 1])


def _nan_corr_lag(a: np.ndarray, b: np.ndarray, lag: int) -> float:
    """Correlation between a[t-lag] and b[t] for lag >= 1."""
    k = int(lag)
    if k < 1:
        return _nan_corr(a, b)
    if a.size <= k or b.size <= k:
        return float("nan")
    return _nan_corr(a[:-k], b[k:])


def _lag_pair_count(a: np.ndarray, b: np.ndarray, lag: int) -> int:
    k = int(lag)
    if k < 1:
        valid = np.isfinite(a) & np.isfinite(b)
        return int(np.sum(valid))
    if a.size <= k or b.size <= k:
        return 0
    valid = np.isfinite(a[:-k]) & np.isfinite(b[k:])
    return int(np.sum(valid))


def _nanmean(a: np.ndarray) -> float:
    valid = np.isfinite(a)
    if not np.any(valid):
        return float("nan")
    return float(np.nanmean(a))


def _slope(y: np.ndarray, x: np.ndarray) -> float:
    valid = np.isfinite(y) & np.isfinite(x)
    if valid.sum() < 3:
        return float("nan")
    xx = x[valid].astype(np.float64)
    yy = y[valid].astype(np.float64)
    x0 = float(np.mean(xx))
    y0 = float(np.mean(yy))
    denom = float(np.sum((xx - x0) ** 2))
    if abs(denom) <= EPS:
        return float("nan")
    return float(np.sum((xx - x0) * (yy - y0)) / denom)


def _delta_first_last(y: np.ndarray) -> float:
    vals = y[np.isfinite(y)]
    if vals.size < 4:
        return float("nan")
    mid = vals.size // 2
    if mid == 0:
        return float("nan")
    return float(np.median(vals[mid:]) - np.median(vals[:mid]))


def _head_tail_medians(y: np.ndarray) -> tuple[float, float]:
    vals = y[np.isfinite(y)]
    if vals.size < 4:
        return float("nan"), float("nan")
    mid = vals.size // 2
    if mid <= 0 or mid >= vals.size:
        return float("nan"), float("nan")
    return float(np.median(vals[:mid])), float(np.median(vals[mid:]))


def _clip01(x: float) -> float:
    if not np.isfinite(x):
        return 0.0
    return float(max(0.0, min(1.0, x)))


def _norm_margin(value: float, scale: float) -> float:
    if not np.isfinite(value):
        return 0.0
    return _clip01(value / (abs(scale) + EPS))


def _fmt_report_value(v: Any) -> str:
    if isinstance(v, bool):
        return str(v)
    if isinstance(v, (int, float, np.floating, np.integer)):
        try:
            return f"{float(v):.6g}"
        except Exception:
            return str(v)
    return str(v)


def _load_json(path: Path | None) -> dict[str, Any]:
    if path is None or not path.exists():
        return {}
    payload = json.loads(path.read_text(encoding="utf-8"))
    return payload if isinstance(payload, dict) else {}


def _mask_provenance_from_scores(field_scores: dict[str, Any], rm: np.ndarray) -> tuple[bool, bool, str]:
    mask_available = bool(field_scores.get("fp_mask_available")) if "fp_mask_available" in field_scores else bool(
        np.isfinite(rm).any()
    )
    mask_is_synthetic = bool(field_scores.get("fp_mask_is_synthetic", False))
    src = field_scores.get("fp_mask_evidence_source")
    if isinstance(src, str) and src.strip():
        return mask_available, mask_is_synthetic, src.strip()
    if not mask_available:
        return mask_available, mask_is_synthetic, "none"
    return mask_available, mask_is_synthetic, ("derived" if mask_is_synthetic else "telemetry")


def main() -> int:
    args = _parse_args()

    if args.artifact_dir is not None:
        artifact_dir = args.artifact_dir.expanduser().resolve()
        field_series_npz = artifact_dir / "field_series.npz"
        field_scores_json = (
            args.field_scores_json.expanduser().resolve()
            if args.field_scores_json is not None
            else artifact_dir / "field_scores.json"
        )
        out_json = args.out_json.expanduser().resolve() if args.out_json is not None else artifact_dir / "classifier.json"
    else:
        field_series_npz = args.field_series_npz.expanduser().resolve()
        artifact_dir = field_series_npz.parent
        field_scores_json = (
            args.field_scores_json.expanduser().resolve()
            if args.field_scores_json is not None
            else artifact_dir / "field_scores.json"
        )
        out_json = args.out_json.expanduser().resolve() if args.out_json is not None else artifact_dir / "classifier.json"

    if not field_series_npz.exists():
        raise FileNotFoundError(f"field_series missing: {field_series_npz}")

    field_scores = _load_json(field_scores_json)
    tail_fraction = (
        float(args.tail_fraction)
        if args.tail_fraction is not None
        else float(field_scores.get("tail_fraction", 0.25))
    )

    with np.load(field_series_npz) as data:
        step = np.asarray(data["step"], dtype=np.float64)
        rg = np.asarray(data["Rg"], dtype=np.float64)
        rm = np.asarray(data["R_M"], dtype=np.float64)
        p2r = np.asarray(data["p2r"], dtype=np.float64)
        hn = np.asarray(data["Hn"], dtype=np.float64)
        mask_churn = np.asarray(data["mask_churn"], dtype=np.float64)

    fp_mask_available, fp_mask_is_synthetic, fp_mask_evidence_source = _mask_provenance_from_scores(
        field_scores, rm
    )
    fp_mode_evidence_missing: list[str] = []
    if fp_mask_evidence_source != "telemetry":
        fp_mode_evidence_missing.append("mask")

    tail_idx = _tail_indices(step.size, tail_fraction, min_samples=3)
    fp_tail_samples = int(tail_idx.size)
    x_tail = step[tail_idx]
    rg_tail = rg[tail_idx]
    rm_tail = rm[tail_idx]
    p2r_tail = p2r[tail_idx]
    hn_tail = hn[tail_idx]
    churn_tail = mask_churn[tail_idx]
    x_full = step
    rg_full = rg
    rm_full = rm
    p2r_full = p2r
    hn_full = hn
    churn_full = mask_churn

    delta_rg = _delta_first_last(rg_tail)
    delta_rm = _delta_first_last(rm_tail)
    delta_p2r = _delta_first_last(p2r_tail)
    delta_hn = _delta_first_last(hn_tail)
    corr_rm_rg = _nan_corr(rm_tail, rg_tail)

    slope_rg = _slope(rg_tail, x_tail)
    slope_rm = _slope(rm_tail, x_tail)
    slope_p2r = _slope(p2r_tail, x_tail)
    slope_hn = _slope(hn_tail, x_tail)
    churn_med = float(np.nanmedian(churn_tail)) if np.isfinite(churn_tail).any() else float("nan")
    delta_rg_full = _delta_first_last(rg_full)
    delta_rm_full = _delta_first_last(rm_full)
    delta_p2r_full = _delta_first_last(p2r_full)
    delta_hn_full = _delta_first_last(hn_full)
    corr_rm_rg_full = _nan_corr(rm_full, rg_full)
    slope_rg_full = _slope(rg_full, x_full)
    slope_rm_full = _slope(rm_full, x_full)
    slope_p2r_full = _slope(p2r_full, x_full)
    slope_hn_full = _slope(hn_full, x_full)
    churn_full_mean = float(np.nanmean(churn_full)) if np.isfinite(churn_full).any() else float("nan")
    churn_full_max = float(np.nanmax(churn_full)) if np.isfinite(churn_full).any() else float("nan")
    corr_rm_lag1_rg_full = _nan_corr_lag(rm_full, rg_full, 1)
    corr_rm_lag2_rg_full = _nan_corr_lag(rm_full, rg_full, 2)
    corr_rm_lag5_rg_full = _nan_corr_lag(rm_full, rg_full, 5)
    corr_rm_lag1_pairs = _lag_pair_count(rm_full, rg_full, 1)
    corr_rm_lag2_pairs = _lag_pair_count(rm_full, rg_full, 2)
    corr_rm_lag5_pairs = _lag_pair_count(rm_full, rg_full, 5)
    corr_lag_max_supported = max(
        [lag for lag, n in ((1, corr_rm_lag1_pairs), (2, corr_rm_lag2_pairs), (5, corr_rm_lag5_pairs)) if n >= 3],
        default=0,
    )

    # Event-conditioned witnesses around mask update events.
    update_idx = np.where(np.isfinite(churn_full) & (churn_full > 0.0))[0]
    update_idx = update_idx[update_idx > 0]
    delta_rg_after_update_mean = float("nan")
    delta_rm_at_update_mean = float("nan")
    update_frame_indices: list[int] = []
    update_prev_frame_indices: list[int] = []
    update_step_values: list[int] = []
    update_prev_step_values: list[int] = []
    rm_before_update: list[float] = []
    rm_after_update: list[float] = []
    rg_before_update: list[float] = []
    rg_after_update: list[float] = []
    delta_rm_per_update: list[float] = []
    delta_rg_per_update: list[float] = []
    if update_idx.size > 0:
        delta_rg_after_update_mean = _nanmean(rg_full[update_idx] - rg_full[update_idx - 1])
        delta_rm_at_update_mean = _nanmean(rm_full[update_idx] - rm_full[update_idx - 1])
        update_frame_indices = update_idx.astype(int).tolist()
        update_prev_frame_indices = (update_idx - 1).astype(int).tolist()
        update_step_values = [int(step[i]) for i in update_idx.tolist()]
        update_prev_step_values = [int(step[i - 1]) for i in update_idx.tolist()]
        rm_before_update = rm_full[update_idx - 1].astype(float).tolist()
        rm_after_update = rm_full[update_idx].astype(float).tolist()
        rg_before_update = rg_full[update_idx - 1].astype(float).tolist()
        rg_after_update = rg_full[update_idx].astype(float).tolist()
        delta_rm_per_update = (rm_full[update_idx] - rm_full[update_idx - 1]).astype(float).tolist()
        delta_rg_per_update = (rg_full[update_idx] - rg_full[update_idx - 1]).astype(float).tolist()
    mask_update_event_count_from_churn = int(update_idx.size)

    rg_head_med, rg_tail_med_full = _head_tail_medians(rg_full)
    p2r_head_med, p2r_tail_med_full = _head_tail_medians(p2r_full)
    hn_head_med, hn_tail_med_full = _head_tail_medians(hn_full)
    rg_drop_frac = (
        (rg_head_med - rg_tail_med_full) / max(abs(rg_head_med), EPS)
        if np.isfinite(rg_head_med) and np.isfinite(rg_tail_med_full)
        else float("nan")
    )
    p2r_ratio_full = (
        p2r_tail_med_full / max(abs(p2r_head_med), EPS)
        if np.isfinite(p2r_head_med) and np.isfinite(p2r_tail_med_full)
        else float("nan")
    )
    hn_drop_full = (
        hn_head_med - hn_tail_med_full
        if np.isfinite(hn_head_med) and np.isfinite(hn_tail_med_full)
        else float("nan")
    )

    delta_rm_update_min = float("nan")
    delta_rm_update_frac_negative = float("nan")
    delta_rg_update_mean_given_rm_shrink = float("nan")
    contractile_evidence = float("nan")
    if delta_rm_per_update:
        rm_arr = np.asarray(delta_rm_per_update, dtype=np.float64)
        delta_rm_update_min = float(np.nanmin(rm_arr)) if np.isfinite(rm_arr).any() else float("nan")
        delta_rm_update_frac_negative = float(np.mean(rm_arr < 0.0))
        rm_mean = float(np.nanmean(rm_arr))
        contractile_evidence = max(0.0, -rm_mean) * (
            delta_rm_update_frac_negative if np.isfinite(delta_rm_update_frac_negative) else 0.0
        )
        rg_shrink = [rg for rm, rg in zip(delta_rm_per_update, delta_rg_per_update) if rm < 0.0]
        if rg_shrink:
            delta_rg_update_mean_given_rm_shrink = float(np.nanmean(np.asarray(rg_shrink, dtype=np.float64)))

    thr_rg = abs(float(args.delta_rg_thr))
    thr_rm = abs(float(args.delta_rm_thr))
    thr_p2r = abs(float(args.delta_p2r_thr))
    thr_hn = abs(float(args.delta_hn_thr))
    corr_min = float(args.corr_min)
    rg_drop_frac_min = abs(float(args.rg_drop_frac_min))
    rg_slope_min = abs(float(args.rg_slope_min))
    p2r_slope_min = abs(float(args.p2r_slope_min))
    p2r_ratio_min = float(args.p2r_ratio_min)
    hn_drop_min = abs(float(args.hn_drop_min))
    hn_slope_min = abs(float(args.hn_slope_min))
    contractile_evidence_min = abs(float(args.contractile_evidence_min))
    rm_negative_frac_min = float(args.rm_negative_frac_min)
    min_mode_samples = max(4, int(args.min_mode_samples))
    field_source = str(field_scores.get("source_field", "unknown"))
    is_c_direct = field_source == "C_direct"
    mode_sample_ok = int(step.size) >= min_mode_samples

    margin_domain_rm = -delta_rm - thr_rm if np.isfinite(delta_rm) else float("nan")
    margin_domain_rg = -delta_rg - thr_rg if np.isfinite(delta_rg) else float("nan")
    margin_domain_corr = corr_rm_rg - corr_min if np.isfinite(corr_rm_rg) else float("nan")
    score_domain = np.mean(
        [
            _norm_margin(margin_domain_rm, thr_rm),
            _norm_margin(margin_domain_rg, thr_rg),
            _norm_margin(margin_domain_corr, max(0.1, 1.0 - corr_min)),
        ]
    )

    size_signal = (
        (np.isfinite(slope_rg_full) and slope_rg_full <= -rg_slope_min)
        or (np.isfinite(rg_drop_frac) and rg_drop_frac >= rg_drop_frac_min)
        or (np.isfinite(delta_rg_full) and delta_rg_full <= -thr_rg)
    )
    peak_signal = (
        (np.isfinite(slope_p2r_full) and slope_p2r_full >= p2r_slope_min)
        or (np.isfinite(p2r_ratio_full) and p2r_ratio_full >= p2r_ratio_min)
    )
    entropy_signal = (
        (np.isfinite(hn_drop_full) and hn_drop_full >= hn_drop_min)
        or (np.isfinite(slope_hn_full) and slope_hn_full <= -hn_slope_min)
    )

    domain_driver_contractile = (
        fp_mask_evidence_source == "telemetry"
        and (
            (
                np.isfinite(contractile_evidence)
                and contractile_evidence >= contractile_evidence_min
                and np.isfinite(delta_rg_update_mean_given_rm_shrink)
                and delta_rg_update_mean_given_rm_shrink < 0.0
            )
            or (
                np.isfinite(delta_rm_update_frac_negative)
                and delta_rm_update_frac_negative >= rm_negative_frac_min
                and np.isfinite(delta_rm_update_min)
                and delta_rm_update_min <= -thr_rm
                and np.isfinite(delta_rg_update_mean_given_rm_shrink)
                and delta_rg_update_mean_given_rm_shrink < 0.0
            )
        )
    )

    margin_internal_rmflat = thr_rm - abs(delta_rm) if np.isfinite(delta_rm) else float("nan")
    margin_internal_rg = max(
        (-slope_rg_full - rg_slope_min) if np.isfinite(slope_rg_full) else float("-inf"),
        (rg_drop_frac - rg_drop_frac_min) if np.isfinite(rg_drop_frac) else float("-inf"),
        (-delta_rg_full - thr_rg) if np.isfinite(delta_rg_full) else float("-inf"),
    )
    margin_internal_p2r = max(
        (slope_p2r_full - p2r_slope_min) if np.isfinite(slope_p2r_full) else float("-inf"),
        (p2r_ratio_full - p2r_ratio_min) if np.isfinite(p2r_ratio_full) else float("-inf"),
    )
    margin_internal_hn = max(
        (hn_drop_full - hn_drop_min) if np.isfinite(hn_drop_full) else float("-inf"),
        (-slope_hn_full - hn_slope_min) if np.isfinite(slope_hn_full) else float("-inf"),
    )
    score_internal = np.mean(
        [
            _norm_margin(margin_internal_rg, max(rg_slope_min, rg_drop_frac_min, thr_rg)),
            _norm_margin(max(margin_internal_p2r, margin_internal_hn), max(p2r_slope_min, hn_drop_min)),
            1.0 if not domain_driver_contractile else 0.0,
        ]
    )

    margin_mixed_rm = -delta_rm - thr_rm if np.isfinite(delta_rm) else float("nan")
    margin_mixed_rg = -delta_rg - thr_rg if np.isfinite(delta_rg) else float("nan")
    margin_mixed_shape = max(
        (delta_p2r - thr_p2r) if np.isfinite(delta_p2r) else float("-inf"),
        (-delta_hn - thr_hn) if np.isfinite(delta_hn) else float("-inf"),
    )
    score_mixed = np.mean(
        [
            _norm_margin(margin_mixed_rm, thr_rm),
            _norm_margin(margin_mixed_rg, thr_rg),
            _norm_margin(margin_mixed_shape, max(thr_p2r, thr_hn)),
        ]
    )

    domain_cond_base = (
        mode_sample_ok
        and fp_tail_samples >= 3
        and np.isfinite(delta_rm)
        and np.isfinite(delta_rg)
        and np.isfinite(corr_rm_rg)
        and delta_rm < -thr_rm
        and delta_rg < -thr_rg
        and corr_rm_rg > corr_min
    )
    domain_cond = domain_cond_base or domain_driver_contractile
    internal_signal_c_direct = size_signal and (peak_signal or entropy_signal)
    internal_signal_proxy = size_signal and peak_signal and entropy_signal
    internal_signal = internal_signal_c_direct if is_c_direct else internal_signal_proxy
    internal_signal_count = int(bool(size_signal)) + int(bool(peak_signal)) + int(bool(entropy_signal))
    internal_signal_strength = float(internal_signal_count) / 3.0
    domain_evidence = float(contractile_evidence) if np.isfinite(contractile_evidence) else 0.0
    mixed_cond = (
        mode_sample_ok
        and fp_tail_samples >= 3
        and domain_cond
        and internal_signal
    )
    internal_cond = mode_sample_ok and fp_tail_samples >= 3 and internal_signal and not domain_cond

    mixed_driver_hint = "unclear"
    if fp_mask_evidence_source == "telemetry" and delta_rm_per_update and delta_rg_per_update and update_step_values:
        t_shrink_first = next(
            (step_i for step_i, rm_i in zip(update_step_values, delta_rm_per_update) if rm_i < -thr_rm),
            None,
        )
        t_implode_first = next(
            (step_i for step_i, rg_i in zip(update_step_values, delta_rg_per_update) if rg_i < -thr_rg),
            None,
        )
        if t_shrink_first is not None and t_implode_first is not None:
            if t_shrink_first < t_implode_first:
                mixed_driver_hint = "domain_first"
            elif t_implode_first < t_shrink_first:
                mixed_driver_hint = "internal_first"
        elif t_implode_first is not None:
            mixed_driver_hint = "internal_first"

    mode = "undetermined"
    confidence = 0.0
    if mixed_cond:
        mode = "mixed"
        confidence = float(score_mixed)
    elif domain_cond:
        mode = "domain_contractile"
        confidence = float(score_domain)
    elif internal_cond:
        mode = "internal_implosion"
        confidence = float(score_internal)
    else:
        confidence = float(max(score_domain, score_internal, score_mixed) * 0.5)
    fp_failure_detected = mode in {"domain_contractile", "internal_implosion", "mixed"}

    undetermined_reason: list[str] = []
    if mode == "undetermined":
        if fp_tail_samples < 3:
            undetermined_reason.append("tail_window_too_short")
        if int(step.size) < min_mode_samples:
            undetermined_reason.append("series_too_short_for_mode")
        if corr_lag_max_supported < 5:
            undetermined_reason.append("corr_insufficient_samples")
        if fp_mask_evidence_source != "telemetry":
            undetermined_reason.append("mask_evidence_missing")
        elif np.isfinite(churn_full_max) and churn_full_max <= 0.0:
            undetermined_reason.append("mask_static")
        elif np.isfinite(churn_full_max) and churn_full_max > 0.0:
            has_contractile_rm = (
                (np.isfinite(delta_rm_full) and delta_rm_full < -thr_rm)
                or (np.isfinite(delta_rm) and delta_rm < -thr_rm)
                or (np.isfinite(delta_rm_at_update_mean) and delta_rm_at_update_mean < -thr_rm)
                or (np.isfinite(slope_rm_full) and slope_rm_full < -thr_rm)
            )
            has_coupled_rm_rg = (
                (np.isfinite(corr_rm_rg_full) and corr_rm_rg_full > corr_min)
                or (np.isfinite(corr_rm_rg) and corr_rm_rg > corr_min)
                or any(
                    np.isfinite(v) and v > corr_min
                    for v in (corr_rm_lag1_rg_full, corr_rm_lag2_rg_full, corr_rm_lag5_rg_full)
                )
            )
            if not has_contractile_rm:
                undetermined_reason.append("mask_updates_without_net_contraction")
            elif not has_coupled_rm_rg:
                undetermined_reason.append("mask_updates_without_coupled_Rg_response")
        if fp_tail_samples >= 3 and not size_signal:
            undetermined_reason.append("no_size_collapse_signal")
        if fp_tail_samples >= 3 and not peak_signal:
            undetermined_reason.append("no_peakiness_rise")
        if fp_tail_samples >= 3 and not entropy_signal:
            undetermined_reason.append("no_entropy_drop")
        if not is_c_direct and fp_tail_samples >= 3 and (size_signal and (peak_signal or entropy_signal)):
            undetermined_reason.append("mode2_proxy_evidence_weak")
        if fp_tail_samples >= 3 and not (np.isfinite(slope_rg) and slope_rg < -thr_rg):
            undetermined_reason.append("no_strong_Rg_slope")
        if domain_driver_contractile and mode == "undetermined":
            undetermined_reason.append("domain_driver_present")
        if not undetermined_reason:
            undetermined_reason.append("weak_or_mixed_signal")

    payload: dict[str, Any] = {
        "mode": mode,
        "confidence": _clip01(confidence),
        "fp_failure_detected": fp_failure_detected,
        "undetermined_reason": undetermined_reason,
        "fp_mask_available": fp_mask_available,
        "fp_mask_is_synthetic": fp_mask_is_synthetic,
        "fp_mask_evidence_source": fp_mask_evidence_source,
        "fp_mode_evidence_missing": fp_mode_evidence_missing,
        "fp_tail_samples": fp_tail_samples,
        "tail_fraction": tail_fraction,
        "mixed_driver_hint": mixed_driver_hint,
        "mode_evidence": {
            "domain": domain_evidence,
            "internal": internal_signal_strength,
            "domain_cond": bool(domain_cond),
            "internal_signal": bool(internal_signal),
            "internal_signal_count": int(internal_signal_count),
        },
        "features": {
            "corr_RM_Rg_tail": corr_rm_rg,
            "corr_RM_Rg_full": corr_rm_rg_full,
            "delta_Rg_tail": delta_rg,
            "delta_RM_tail": delta_rm,
            "delta_p2r_tail": delta_p2r,
            "delta_Hn_tail": delta_hn,
            "delta_Rg_full": delta_rg_full,
            "delta_RM_full": delta_rm_full,
            "delta_p2r_full": delta_p2r_full,
            "delta_Hn_full": delta_hn_full,
            "Rg_drop_frac_full": rg_drop_frac,
            "p2r_ratio_full": p2r_ratio_full,
            "Hn_drop_full": hn_drop_full,
            "slope_Rg_tail": slope_rg,
            "slope_RM_tail": slope_rm,
            "slope_p2r_tail": slope_p2r,
            "slope_Hn_tail": slope_hn,
            "slope_Rg_full": slope_rg_full,
            "slope_RM_full": slope_rm_full,
            "slope_p2r_full": slope_p2r_full,
            "slope_Hn_full": slope_hn_full,
            "mask_churn_tail_median": churn_med,
            "mask_churn_fullrun_mean": churn_full_mean,
            "mask_churn_max": churn_full_max,
            "corr_RM_lag1_Rg_full": corr_rm_lag1_rg_full,
            "corr_RM_lag2_Rg_full": corr_rm_lag2_rg_full,
            "corr_RM_lag5_Rg_full": corr_rm_lag5_rg_full,
            "corr_RM_lag1_pairs": corr_rm_lag1_pairs,
            "corr_RM_lag2_pairs": corr_rm_lag2_pairs,
            "corr_RM_lag5_pairs": corr_rm_lag5_pairs,
            "corr_lag_max_supported": corr_lag_max_supported,
            "delta_Rg_after_update_mean": delta_rg_after_update_mean,
            "delta_RM_at_update_mean": delta_rm_at_update_mean,
            "delta_RM_update_min": delta_rm_update_min,
            "delta_RM_update_frac_negative": delta_rm_update_frac_negative,
            "delta_Rg_update_mean_given_RM_shrink": delta_rg_update_mean_given_rm_shrink,
            "contractile_evidence": contractile_evidence,
            "mask_update_event_count_from_churn": mask_update_event_count_from_churn,
            "internal_size_signal": bool(size_signal),
            "internal_peak_signal": bool(peak_signal),
            "internal_entropy_signal": bool(entropy_signal),
            "internal_signal": bool(internal_signal),
            "domain_driver_contractile": bool(domain_driver_contractile),
            "mode_evidence_domain": domain_evidence,
            "mode_evidence_internal": internal_signal_strength,
            "mixed_driver_hint": mixed_driver_hint,
            "data_source_field": field_source,
        },
        "thresholds": {
            "delta_rg_thr": thr_rg,
            "delta_rm_thr": thr_rm,
            "delta_p2r_thr": thr_p2r,
            "delta_hn_thr": thr_hn,
            "corr_min": corr_min,
            "rg_drop_frac_min": rg_drop_frac_min,
            "rg_slope_min": rg_slope_min,
            "p2r_slope_min": p2r_slope_min,
            "p2r_ratio_min": p2r_ratio_min,
            "hn_drop_min": hn_drop_min,
            "hn_slope_min": hn_slope_min,
            "contractile_evidence_min": contractile_evidence_min,
            "rm_negative_frac_min": rm_negative_frac_min,
            "min_mode_samples": float(min_mode_samples),
        },
        "margins": {
            "domain_rm": margin_domain_rm,
            "domain_rg": margin_domain_rg,
            "domain_corr": margin_domain_corr,
            "internal_rm_flat": margin_internal_rmflat,
            "internal_rg": margin_internal_rg,
            "internal_p2r": margin_internal_p2r,
            "internal_hn": margin_internal_hn,
            "mixed_rm": margin_mixed_rm,
            "mixed_rg": margin_mixed_rg,
            "mixed_shape": margin_mixed_shape,
        },
        "mode_scores": {
            "domain_contractile": float(score_domain),
            "internal_implosion": float(score_internal),
            "mixed": float(score_mixed),
        },
        "paths": {
            "artifact_dir": str(artifact_dir),
            "field_series_npz": str(field_series_npz),
            "field_scores_json": str(field_scores_json) if field_scores_json.exists() else None,
            "classifier_json": str(out_json),
        },
        "event_audit": {
            "mask_update_frame_idxs": update_frame_indices,
            "mask_update_prev_frame_idxs": update_prev_frame_indices,
            "mask_update_steps": update_step_values,
            "mask_update_prev_steps": update_prev_step_values,
            "RM_before_update": rm_before_update,
            "RM_after_update": rm_after_update,
            "delta_RM_per_update": delta_rm_per_update,
            "Rg_before_update": rg_before_update,
            "Rg_after_update": rg_after_update,
            "delta_Rg_per_update": delta_rg_per_update,
        },
    }

    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")

    if args.update_field_scores and field_scores_json.exists():
        fs = _load_json(field_scores_json)
        fs["fp_mask_available"] = fp_mask_available
        fs["fp_mask_is_synthetic"] = fp_mask_is_synthetic
        fs["fp_mask_evidence_source"] = fp_mask_evidence_source
        fs["fp_mode_evidence_missing"] = fp_mode_evidence_missing
        fs["fp_tail_samples"] = fp_tail_samples
        fs["fp_failure_detected"] = fp_failure_detected
        fs["undetermined_reason"] = undetermined_reason
        fs["classifier"] = {
            "mode": payload["mode"],
            "confidence": payload["confidence"],
            "fp_failure_detected": fp_failure_detected,
            "undetermined_reason": undetermined_reason,
            "fp_tail_samples": fp_tail_samples,
            "fp_mask_evidence_source": fp_mask_evidence_source,
            "fp_mode_evidence_missing": fp_mode_evidence_missing,
            "mode_evidence": payload["mode_evidence"],
            "mixed_driver_hint": payload["mixed_driver_hint"],
            "mask_update_frame_idxs": update_frame_indices,
            "mask_update_steps": update_step_values,
            "delta_RM_per_update": delta_rm_per_update,
            **payload["features"],
        }
        fs["classifier_detailed"] = payload
        field_scores_json.write_text(json.dumps(fs, indent=2, sort_keys=True), encoding="utf-8")

    if args.emit_report:
        report_path = out_json.with_name("classify_report.md")
        lines = [
            "# Field Failure-Mode Classifier",
            "",
            "## 0) Decision",
            "",
            f"- mode: `{payload['mode']}`",
            f"- confidence: `{payload['confidence']:.4f}`",
            "",
            "## 1) Tail Features",
            "",
            f"- fp_mask_available: `{fp_mask_available}`",
            f"- fp_mask_is_synthetic: `{fp_mask_is_synthetic}`",
            f"- fp_mask_evidence_source: `{fp_mask_evidence_source}`",
            f"- fp_mode_evidence_missing: `{fp_mode_evidence_missing}`",
            f"- fp_tail_samples: `{fp_tail_samples}`",
            f"- fp_failure_detected: `{fp_failure_detected}`",
            f"- undetermined_reason: `{undetermined_reason}`",
        ]
        for k, v in payload["features"].items():
            lines.append(f"- {k}: `{_fmt_report_value(v)}`")
        lines.extend(
            [
                "",
                "## 2) Thresholds",
                "",
            ]
        )
        for k, v in payload["thresholds"].items():
            lines.append(f"- {k}: `{_fmt_report_value(v)}`")
        lines.extend(
            [
                "",
                "## 3) Margins",
                "",
            ]
        )
        for k, v in payload["margins"].items():
            lines.append(f"- {k}: `{_fmt_report_value(v)}`")
        report_path.write_text("\n".join(lines), encoding="utf-8")

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(f"[field_classifier] mode={payload['mode']} confidence={payload['confidence']:.4f}")
        print(f"[field_classifier] out={out_json}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
