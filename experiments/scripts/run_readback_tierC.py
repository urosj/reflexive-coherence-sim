#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import subprocess
import sys
from typing import Any

EPS = 1e-12


def _safe_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    vals = sorted(values)
    n = len(vals)
    mid = n // 2
    if n % 2 == 1:
        return float(vals[mid])
    return float(0.5 * (vals[mid - 1] + vals[mid]))


def _quantile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    vals = sorted(values)
    if q <= 0.0:
        return float(vals[0])
    if q >= 1.0:
        return float(vals[-1])
    pos = (len(vals) - 1) * q
    lo = int(pos)
    hi = min(lo + 1, len(vals) - 1)
    frac = pos - lo
    return float(vals[lo] * (1.0 - frac) + vals[hi] * frac)


def _extract_conditioning_witness_from_telemetry(
    telemetry_path: Path,
    *,
    detk_floor: float,
    detg_floor: float,
    detk_floor_value: float,
    detk_floor_pin_rel_eps: float,
) -> dict[str, float | int | None]:
    detk_mean_vals: list[float] = []
    detk_min_vals: list[float] = []
    detk_clamp_hit_frac_vals: list[float] = []
    detk_used_floor_frac_vals: list[float] = []
    detk_postshift_abs_lt_floor_frac_vals: list[float] = []
    detk_postshift_q10_vals: list[float] = []
    detk_postshift_q50_vals: list[float] = []
    detk_postshift_q90_vals: list[float] = []
    lambda2_post_q10_vals: list[float] = []
    lambda2_post_q50_vals: list[float] = []
    lambda2_post_q90_vals: list[float] = []
    detk_reg_floor_frac_vals: list[float] = []
    eig_shift_mean_vals: list[float] = []
    eig_shift_max_vals: list[float] = []
    detk_raw_mean_vals: list[float] = []
    detk_raw_min_vals: list[float] = []
    detk_raw_q10_vals: list[float] = []
    detk_raw_q50_vals: list[float] = []
    detk_raw_q90_vals: list[float] = []
    detk_raw_abs_lt_floor_frac_vals: list[float] = []
    detk_raw_neg_frac_vals: list[float] = []
    k_xx_abs_median_vals: list[float] = []
    k_yy_abs_median_vals: list[float] = []
    tracek_median_vals: list[float] = []
    frok_median_vals: list[float] = []
    lambda1_raw_median_vals: list[float] = []
    lambda2_raw_median_vals: list[float] = []
    lambda2_raw_q10_vals: list[float] = []
    lambda2_raw_q50_vals: list[float] = []
    lambda2_raw_q90_vals: list[float] = []
    detg_mean_vals: list[float] = []
    detg_min_vals: list[float] = []
    t_rb_rms_vals: list[float] = []
    t_grad_rms_vals: list[float] = []
    t_id_rms_vals: list[float] = []
    t_rb_cv_vals: list[float] = []
    rb_vs_grad_vals: list[float] = []
    k_raw_component_sum_vals: list[float] = []

    with telemetry_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except Exception:
                continue
            stage = row.get("stage")
            if stage == "post_K_regularized":
                v_mean = _safe_float(row.get("detK_mean"))
                v_min = _safe_float(row.get("detK_min"))
                v_hit = _safe_float(row.get("detK_clamp_hit_frac"))
                v_used_floor = _safe_float(row.get("detK_used_floor_frac"))
                v_floor = _safe_float(row.get("detK_reg_floor_frac"))
                v_postshift_floor = _safe_float(row.get("detK_postshift_abs_lt_floor_frac"))
                v_postshift_q10 = _safe_float(row.get("detK_postshift_q10"))
                v_postshift_q50 = _safe_float(row.get("detK_postshift_q50"))
                v_postshift_q90 = _safe_float(row.get("detK_postshift_q90"))
                v_l2_post_q10 = _safe_float(row.get("lambda2_post_q10"))
                v_l2_post_q50 = _safe_float(row.get("lambda2_post_q50"))
                v_l2_post_q90 = _safe_float(row.get("lambda2_post_q90"))
                v_shift_mean = _safe_float(row.get("eig_shift_mean"))
                v_shift_max = _safe_float(row.get("eig_shift_max"))
                if v_mean is not None:
                    detk_mean_vals.append(v_mean)
                if v_min is not None:
                    detk_min_vals.append(v_min)
                if v_hit is not None:
                    detk_clamp_hit_frac_vals.append(v_hit)
                if v_used_floor is not None:
                    detk_used_floor_frac_vals.append(v_used_floor)
                if v_floor is not None:
                    detk_reg_floor_frac_vals.append(v_floor)
                if v_postshift_floor is not None:
                    detk_postshift_abs_lt_floor_frac_vals.append(v_postshift_floor)
                if v_postshift_q10 is not None:
                    detk_postshift_q10_vals.append(v_postshift_q10)
                if v_postshift_q50 is not None:
                    detk_postshift_q50_vals.append(v_postshift_q50)
                if v_postshift_q90 is not None:
                    detk_postshift_q90_vals.append(v_postshift_q90)
                if v_l2_post_q10 is not None:
                    lambda2_post_q10_vals.append(v_l2_post_q10)
                if v_l2_post_q50 is not None:
                    lambda2_post_q50_vals.append(v_l2_post_q50)
                if v_l2_post_q90 is not None:
                    lambda2_post_q90_vals.append(v_l2_post_q90)
                if v_shift_mean is not None:
                    eig_shift_mean_vals.append(v_shift_mean)
                if v_shift_max is not None:
                    eig_shift_max_vals.append(v_shift_max)
            elif stage == "post_g_postblend":
                v_mean = _safe_float(row.get("detg_mean"))
                v_min = _safe_float(row.get("detg_min"))
                if v_mean is not None:
                    detg_mean_vals.append(v_mean)
                if v_min is not None:
                    detg_min_vals.append(v_min)
            elif stage == "post_K_raw":
                detk_raw_mean = _safe_float(row.get("detK_raw_mean"))
                detk_raw_min = _safe_float(row.get("detK_raw_min"))
                detk_raw_q10 = _safe_float(row.get("detK_raw_q10"))
                detk_raw_q50 = _safe_float(row.get("detK_raw_q50"))
                detk_raw_q90 = _safe_float(row.get("detK_raw_q90"))
                detk_raw_abs_lt_floor_frac = _safe_float(row.get("detK_raw_abs_lt_floor_frac"))
                detk_raw_neg_frac = _safe_float(row.get("detK_raw_neg_frac"))
                k_xx_abs_median = _safe_float(row.get("K_xx_abs_median"))
                k_yy_abs_median = _safe_float(row.get("K_yy_abs_median"))
                tracek_median = _safe_float(row.get("traceK_median"))
                frok_median = _safe_float(row.get("froK_median"))
                lambda1_raw_median = _safe_float(row.get("lambda1_raw_median"))
                lambda2_raw_median = _safe_float(row.get("lambda2_raw_median"))
                lambda2_raw_q10 = _safe_float(row.get("lambda2_raw_q10"))
                lambda2_raw_q50 = _safe_float(row.get("lambda2_raw_q50"))
                lambda2_raw_q90 = _safe_float(row.get("lambda2_raw_q90"))
                t_rb = _safe_float(row.get("T_rb_rms"))
                t_grad = _safe_float(row.get("T_grad_rms"))
                t_id = _safe_float(row.get("T_id_rms"))
                t_cv = _safe_float(row.get("T_rb_cv"))
                rb_vs_grad = _safe_float(row.get("rb_vs_grad"))
                if detk_raw_mean is not None:
                    detk_raw_mean_vals.append(detk_raw_mean)
                if detk_raw_min is not None:
                    detk_raw_min_vals.append(detk_raw_min)
                if detk_raw_q10 is not None:
                    detk_raw_q10_vals.append(detk_raw_q10)
                if detk_raw_q50 is not None:
                    detk_raw_q50_vals.append(detk_raw_q50)
                if detk_raw_q90 is not None:
                    detk_raw_q90_vals.append(detk_raw_q90)
                if detk_raw_abs_lt_floor_frac is not None:
                    detk_raw_abs_lt_floor_frac_vals.append(detk_raw_abs_lt_floor_frac)
                if detk_raw_neg_frac is not None:
                    detk_raw_neg_frac_vals.append(detk_raw_neg_frac)
                if k_xx_abs_median is not None:
                    k_xx_abs_median_vals.append(k_xx_abs_median)
                if k_yy_abs_median is not None:
                    k_yy_abs_median_vals.append(k_yy_abs_median)
                if tracek_median is not None:
                    tracek_median_vals.append(tracek_median)
                if frok_median is not None:
                    frok_median_vals.append(frok_median)
                if lambda1_raw_median is not None:
                    lambda1_raw_median_vals.append(lambda1_raw_median)
                if lambda2_raw_median is not None:
                    lambda2_raw_median_vals.append(lambda2_raw_median)
                if lambda2_raw_q10 is not None:
                    lambda2_raw_q10_vals.append(lambda2_raw_q10)
                if lambda2_raw_q50 is not None:
                    lambda2_raw_q50_vals.append(lambda2_raw_q50)
                if lambda2_raw_q90 is not None:
                    lambda2_raw_q90_vals.append(lambda2_raw_q90)
                if t_rb is not None:
                    t_rb_rms_vals.append(t_rb)
                if t_grad is not None:
                    t_grad_rms_vals.append(t_grad)
                if t_id is not None:
                    t_id_rms_vals.append(t_id)
                if t_cv is not None:
                    t_rb_cv_vals.append(t_cv)
                if rb_vs_grad is not None:
                    rb_vs_grad_vals.append(rb_vs_grad)
                if t_rb is not None and t_grad is not None and t_id is not None:
                    k_raw_component_sum_vals.append(t_rb + t_grad + t_id)

    deg_detk_frac: float | None = None
    if detk_min_vals:
        deg_detk_frac = float(sum(v <= detk_floor for v in detk_min_vals)) / float(len(detk_min_vals))
    deg_detg_frac: float | None = None
    if detg_min_vals:
        deg_detg_frac = float(sum(v <= detg_floor for v in detg_min_vals)) / float(len(detg_min_vals))

    detk_floor_pin_threshold = float(detk_floor_value) * (1.0 + float(detk_floor_pin_rel_eps))
    detk_floor_pinned_frac: float | None = None
    if detk_min_vals:
        detk_floor_pinned_frac = float(sum(v <= detk_floor_pin_threshold for v in detk_min_vals)) / float(len(detk_min_vals))

    detk_min_q10 = _quantile(detk_min_vals, 0.10)
    detk_floor_pinned_q10: bool | None = None
    if detk_min_q10 is not None:
        detk_floor_pinned_q10 = bool(detk_min_q10 <= detk_floor_pin_threshold)

    log_detk_mean_vals: list[float] = []
    for v in detk_mean_vals:
        if v is None:
            continue
        vv = max(float(v), 1e-18)
        # Natural-log witness to avoid saturation of raw det scales.
        log_detk_mean_vals.append(float(math.log(vv)))

    return {
        "detK_mean_median_ref": _median(detk_mean_vals),
        "detK_min_median_ref": _median(detk_min_vals),
        "detK_mean_q10_ref": _quantile(detk_mean_vals, 0.10),
        "detK_mean_q90_ref": _quantile(detk_mean_vals, 0.90),
        "detK_min_q10_ref": detk_min_q10,
        "detK_min_q90_ref": _quantile(detk_min_vals, 0.90),
        "log_detK_mean_median_ref": _median(log_detk_mean_vals),
        "detK_clamp_hit_frac_median_ref": _median(detk_clamp_hit_frac_vals),
        "detK_reg_floor_frac_median_ref": _median(detk_reg_floor_frac_vals),
        "eig_shift_mean_median_ref": _median(eig_shift_mean_vals),
        "eig_shift_max_median_ref": _median(eig_shift_max_vals),
        "detK_raw_mean_median_ref": _median(detk_raw_mean_vals),
        "detK_raw_min_median_ref": _median(detk_raw_min_vals),
        "detK_raw_q10_median_ref": _median(detk_raw_q10_vals),
        "detK_raw_q50_median_ref": _median(detk_raw_q50_vals),
        "detK_raw_q90_median_ref": _median(detk_raw_q90_vals),
        "detK_raw_abs_lt_floor_frac_median_ref": _median(detk_raw_abs_lt_floor_frac_vals),
        "detK_raw_neg_frac_median_ref": _median(detk_raw_neg_frac_vals),
        "K_xx_abs_median_ref": _median(k_xx_abs_median_vals),
        "K_yy_abs_median_ref": _median(k_yy_abs_median_vals),
        "traceK_median_ref": _median(tracek_median_vals),
        "froK_median_ref": _median(frok_median_vals),
        "lambda1_raw_median_ref": _median(lambda1_raw_median_vals),
        "lambda2_raw_median_ref": _median(lambda2_raw_median_vals),
        "lambda2_raw_q10_median_ref": _median(lambda2_raw_q10_vals),
        "lambda2_raw_q50_median_ref": _median(lambda2_raw_q50_vals),
        "lambda2_raw_q90_median_ref": _median(lambda2_raw_q90_vals),
        "detK_postshift_abs_lt_floor_frac_median_ref": _median(detk_postshift_abs_lt_floor_frac_vals),
        "detK_postshift_q10_median_ref": _median(detk_postshift_q10_vals),
        "detK_postshift_q50_median_ref": _median(detk_postshift_q50_vals),
        "detK_postshift_q90_median_ref": _median(detk_postshift_q90_vals),
        "lambda2_post_q10_median_ref": _median(lambda2_post_q10_vals),
        "lambda2_post_q50_median_ref": _median(lambda2_post_q50_vals),
        "lambda2_post_q90_median_ref": _median(lambda2_post_q90_vals),
        "detK_used_floor_frac_median_ref": _median(detk_used_floor_frac_vals),
        "detK_floor_value": float(detk_floor_value),
        "detK_floor_pin_rel_eps": float(detk_floor_pin_rel_eps),
        "detK_floor_pin_threshold": detk_floor_pin_threshold,
        "detK_floor_pinned_q10": detk_floor_pinned_q10,
        "detK_floor_pinned_frac": detk_floor_pinned_frac,
        "detK_floor_pinned_frac_source": "step_detK_min_proxy",
        "detg_mean_median_ref": _median(detg_mean_vals),
        "detg_min_median_ref": _median(detg_min_vals),
        "deg_detK_frac_ref": deg_detk_frac,
        "deg_detg_frac_ref": deg_detg_frac,
        "T_rb_rms_median_ref": _median(t_rb_rms_vals),
        "T_grad_rms_median_ref": _median(t_grad_rms_vals),
        "T_id_rms_median_ref": _median(t_id_rms_vals),
        "T_rb_cv_median_ref": _median(t_rb_cv_vals),
        "rb_vs_grad_median_ref": _median(rb_vs_grad_vals),
        "K_raw_component_sum_median_ref": _median(k_raw_component_sum_vals),
        "conditioning_samples_ref": int(max(len(detk_min_vals), len(detg_min_vals))),
    }


def _classify_gain_stability(
    *,
    frg_ratio_b: float | None,
    ratio_min: float,
    ratio_max: float,
) -> tuple[bool | None, str, str, float | None, float | None]:
    gain_stability_pass_b: bool | None = None
    margin_min: float | None = None
    margin_max: float | None = None
    if frg_ratio_b is not None:
        margin_min = frg_ratio_b - ratio_min
        margin_max = ratio_max - frg_ratio_b
        gain_stability_pass_b = bool(margin_min >= 0.0 and margin_max >= 0.0)

    if gain_stability_pass_b is None:
        decision_gain_stability_b = "Insufficient-data"
    else:
        decision_gain_stability_b = "Pass" if gain_stability_pass_b else "Fail"

    if frg_ratio_b is None:
        regime_b = "unknown"
    elif frg_ratio_b < ratio_min:
        regime_b = "concave/kink"
    elif frg_ratio_b > ratio_max:
        regime_b = "superlinear/kink"
    else:
        regime_b = "linear-ish"
    return gain_stability_pass_b, decision_gain_stability_b, regime_b, margin_min, margin_max


def _refine_regime_with_witness(
    *,
    frg_ratio_b: float | None,
    ratio_min: float,
    ratio_max: float,
    detk_used_floor_frac_ref: float | None,
    clamp_floor_frac_threshold: float = 0.05,
    floor_near_zero_threshold: float = 1.0e-6,
) -> str:
    """Refine Suite-B regime label using detK-floor usage witness."""
    if frg_ratio_b is None:
        return "unknown"
    if frg_ratio_b < ratio_min:
        if detk_used_floor_frac_ref is None:
            return "concave/kink"
        if detk_used_floor_frac_ref >= clamp_floor_frac_threshold:
            return "clamp-dominated concavity"
        if detk_used_floor_frac_ref <= floor_near_zero_threshold:
            return "transport-dominated concavity"
        return "mixed-source concavity"
    if frg_ratio_b > ratio_max:
        if detk_used_floor_frac_ref is not None and detk_used_floor_frac_ref >= clamp_floor_frac_threshold:
            return "clamp-dominated superlinear/kink"
        return "superlinear/kink"
    return "linear-ish"


def _upsert_suite_b_section(report_path: Path, suite_b_lines: list[str]) -> None:
    marker_start = "<!-- TIERC_SUITE_B_START -->"
    marker_end = "<!-- TIERC_SUITE_B_END -->"
    block = "\n".join([marker_start, *suite_b_lines, marker_end]).strip() + "\n"
    original = report_path.read_text(encoding="utf-8") if report_path.exists() else ""
    if marker_start in original and marker_end in original:
        start = original.index(marker_start)
        end = original.index(marker_end) + len(marker_end)
        merged = original[:start].rstrip() + "\n\n" + block
    else:
        suffix = "\n\n" if original and not original.endswith("\n\n") else ""
        merged = original + suffix + block
    report_path.write_text(merged, encoding="utf-8")


def _run(cmd: list[str], *, cwd: Path) -> None:
    proc = subprocess.run(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"TierC failed while running TierB.\nCommand: {' '.join(cmd)}\nOutput:\n{proc.stdout}")
    print(proc.stdout, end="")


def main() -> int:
    parser = argparse.ArgumentParser(description="Run Paper-14 Tier C gain-stability wrapper (Suite B).")
    parser.add_argument("--sim-script", default="simulations/active/simulation-v16-cuda.py")
    parser.add_argument("--python-bin", default=str(Path("venv/bin/python")))
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--nx", type=int, default=128)
    parser.add_argument("--ny", type=int, default=128)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--storage-mode", default="memory")
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--beta-star", type=float, default=1.0)
    parser.add_argument("--beta-delta", type=float, default=0.1)
    parser.add_argument("--ocr-mask-q", type=float, default=5.0)
    parser.add_argument("--frg-ratio-b-min", type=float, default=0.8)
    parser.add_argument("--frg-ratio-b-max", type=float, default=1.25)
    parser.add_argument("--field-interval", type=int, default=1)
    parser.add_argument("--field-downsample", type=int, default=2)
    parser.add_argument("--run-noise-floor", action="store_true", help="Enable TierB same-beta baseline repeat to estimate FRG noise floor.")
    parser.add_argument(
        "--rotation-mode-mismatch-allowed",
        action="store_true",
        help="Allow rotation envelope mismatch across baseline/rb/rb2 (default: strict disallow).",
    )
    parser.add_argument(
        "--homeostat-mode-mismatch-allowed",
        action="store_true",
        help="Allow homeostat envelope mismatch across baseline/rb/rb2 (default: strict disallow).",
    )
    parser.add_argument("--out-dir", default="outputs/readback-baseline/tierC-smoke")
    parser.add_argument("--sim-extra-args", default="")

    parser.add_argument("--thresholds-json", default="")
    parser.add_argument("--ocr-active-min", type=float, default=None)
    parser.add_argument("--frg-min", type=float, default=None)
    parser.add_argument("--frg1-min", type=float, default=None)
    parser.add_argument("--frg2-min", type=float, default=None)
    parser.add_argument("--frg-saturation-ratio-min", type=float, default=None)
    parser.add_argument("--ali-redundant-min", type=float, default=None)
    parser.add_argument("--lce-auc-min", type=float, default=None)
    parser.add_argument("--delta-rli-auc-abs-min", type=float, default=None)
    parser.add_argument("--seed-var-max", type=float, default=None)
    parser.add_argument("--deg-detk-floor", type=float, default=1.1e-6)
    parser.add_argument("--deg-detg-floor", type=float, default=1.1e-6)
    parser.add_argument("--detk-floor-value", type=float, default=1.0e-6)
    parser.add_argument("--detk-floor-pin-rel-eps", type=float, default=1.0e-6)
    args = parser.parse_args()

    if args.beta_delta <= 0.0:
        parser.error("--beta-delta must be > 0.")
    if args.frg_ratio_b_max < args.frg_ratio_b_min:
        parser.error("--frg-ratio-b-max must be >= --frg-ratio-b-min.")

    beta_star = float(args.beta_star)
    beta_delta = float(args.beta_delta)
    beta_triplet = [beta_star, beta_star + beta_delta, beta_star + 2.0 * beta_delta]

    root_dir = Path(__file__).resolve().parent.parent.parent
    tierb_script = root_dir / "experiments/scripts/run_readback_tierB.py"

    cmd = [
        str(Path(args.python_bin)),
        str(tierb_script),
        "--sim-script",
        args.sim_script,
        "--python-bin",
        args.python_bin,
        "--seed",
        str(args.seed),
        "--nx",
        str(args.nx),
        "--ny",
        str(args.ny),
        "--dx",
        str(args.dx),
        "--snapshot-interval",
        str(args.snapshot_interval),
        "--storage-mode",
        args.storage_mode,
        "--steps",
        str(args.steps),
        "--beta-rb-baseline",
        f"{beta_triplet[0]:.12g}",
        "--beta-rb",
        f"{beta_triplet[1]:.12g}",
        "--frg-beta2",
        f"{beta_triplet[2]:.12g}",
        "--frg-suite",
        "A",
        "--active-q-pct",
        f"{float(args.ocr_mask_q):.12g}",
        "--field-interval",
        str(args.field_interval),
        "--field-downsample",
        str(args.field_downsample),
        "--out-dir",
        args.out_dir,
        "--sim-extra-args",
        args.sim_extra_args,
    ]
    if args.run_noise_floor:
        cmd.append("--run-noise-floor")
    if args.rotation_mode_mismatch_allowed:
        cmd.append("--rotation-mode-mismatch-allowed")
    if args.homeostat_mode_mismatch_allowed:
        cmd.append("--homeostat-mode-mismatch-allowed")
    if args.thresholds_json:
        cmd.extend(["--thresholds-json", args.thresholds_json])
    for opt, val in [
        ("--ocr-active-min", args.ocr_active_min),
        ("--frg-min", args.frg_min),
        ("--frg1-min", args.frg1_min),
        ("--frg2-min", args.frg2_min),
        ("--frg-saturation-ratio-min", args.frg_saturation_ratio_min),
        ("--ali-redundant-min", args.ali_redundant_min),
        ("--lce-auc-min", args.lce_auc_min),
        ("--delta-rli-auc-abs-min", args.delta_rli_auc_abs_min),
        ("--seed-var-max", args.seed_var_max),
    ]:
        if val is not None:
            cmd.extend([opt, str(val)])

    _run(cmd, cwd=root_dir)

    out_root = (root_dir / args.out_dir / Path(args.sim_script).stem / f"seed-{args.seed}").resolve()
    tierb_scores_path = out_root / "scores.json"
    if not tierb_scores_path.exists():
        raise RuntimeError(f"TierC expected TierB scores at {tierb_scores_path}, but file is missing.")
    tierb_scores = json.loads(tierb_scores_path.read_text(encoding="utf-8"))

    frg1_b = _safe_float(tierb_scores.get("FRG1_median"))
    frg2_b = _safe_float(tierb_scores.get("FRG2_median"))
    frg_ratio_b = _safe_float(tierb_scores.get("FRG_saturation_ratio"))
    frg_ratio_b_stepwise_median = _safe_float(tierb_scores.get("FRG_saturation_ratio_stepwise_median"))
    frg_inc_delta_to_2delta = _safe_float(tierb_scores.get("FRG_inc_1to2"))
    frg_ratio_b_agg_gap: float | None = None
    if frg_ratio_b_stepwise_median is not None and frg_ratio_b is not None:
        frg_ratio_b_agg_gap = float(frg_ratio_b_stepwise_median - frg_ratio_b)

    ocr_active_b = _safe_float(tierb_scores.get("OCR_active_median_rb"))
    ocr_global_b = _safe_float(tierb_scores.get("OCR_global_median_rb"))
    active_mask_overlap_rb_ref_median = _safe_float(tierb_scores.get("active_mask_overlap_rb_ref_median"))
    active_mask_overlap_rb2_ref_median = _safe_float(tierb_scores.get("active_mask_overlap_rb2_ref_median"))
    active_mask_overlap_rb2_rb_median = _safe_float(tierb_scores.get("active_mask_overlap_rb2_rb_median"))
    frg_noise = _safe_float(tierb_scores.get("FRG_noise"))
    frg_noise_samples = int(tierb_scores.get("FRG_noise_samples") or 0)
    frg_noise_enabled = bool(tierb_scores.get("FRG_noise_enabled") or False)
    frg_envelope_clean = bool(tierb_scores.get("frg_envelope_clean", True))
    frg_attribution = str(tierb_scores.get("frg_attribution") or "beta_only_attributable")
    rotation_envelope_issues = tierb_scores.get("rotation_envelope_issues") or []
    rotation_envelope_warnings = tierb_scores.get("rotation_envelope_warnings") or []
    homeostat_envelope_issues = tierb_scores.get("homeostat_envelope_issues") or []
    homeostat_envelope_warnings = tierb_scores.get("homeostat_envelope_warnings") or []
    homeostat_envelope_clean = bool(tierb_scores.get("homeostat_envelope_clean", True))
    rotation_config_hash = tierb_scores.get("rotation_config_hash")
    homeostat_config_hash = tierb_scores.get("homeostat_config_hash")
    rotation_mode_by_branch = tierb_scores.get("rotation_mode_by_branch") or {}
    rot_params_resolved_by_branch = tierb_scores.get("rot_params_resolved_by_branch") or {}
    dt_policy_by_branch = tierb_scores.get("dt_policy_by_branch") or {}
    homeostat_mode_by_branch = tierb_scores.get("homeostat_mode_by_branch") or {}
    homeostat_source_by_branch = tierb_scores.get("homeostat_source_by_branch") or {}
    homeostat_params_resolved_by_branch = tierb_scores.get("homeostat_params_resolved_by_branch") or {}
    homeostat_semantics_manifest_by_branch = tierb_scores.get("homeostat_semantics_manifest_by_branch") or {}
    homeostat_semantics_missing_by_branch = tierb_scores.get("homeostat_semantics_missing_by_branch") or {}
    homeostat_dt_policy_by_branch = tierb_scores.get("homeostat_dt_policy_by_branch") or {}
    homeostat_dt_hash_by_branch = tierb_scores.get("homeostat_dt_hash_by_branch") or {}
    dt_sample_count_by_branch = tierb_scores.get("dt_sample_count_by_branch") or {}
    dt_step_indices_by_branch = tierb_scores.get("dt_step_indices_by_branch") or {}
    dt_common_sample_count_by_branch = tierb_scores.get("dt_common_sample_count_by_branch") or {}
    dt_first_divergence_step_by_branch = tierb_scores.get("dt_first_divergence_step_by_branch") or {}
    homeostat_enabled_step_indices_by_branch = tierb_scores.get("homeostat_enabled_step_indices_by_branch") or {}
    homeostat_enabled_step_count_by_branch = tierb_scores.get("homeostat_enabled_step_count_by_branch") or {}
    rotation_sidecar_by_branch = tierb_scores.get("rotation_sidecar_by_branch") or {}
    homeostat_sidecar_by_branch = tierb_scores.get("homeostat_sidecar_by_branch") or {}
    rot_vortex_json_hash_by_branch = tierb_scores.get("rot_vortex_json_hash_by_branch") or {}
    rot_vortex_json_path_by_branch = tierb_scores.get("rot_vortex_json_path_by_branch") or {}
    frg_noise_over_frg1_b: float | None = None
    frg_noise_over_frg2_b: float | None = None
    if frg_noise is not None and frg1_b is not None:
        frg_noise_over_frg1_b = float(frg_noise / (frg1_b + EPS))
    if frg_noise is not None and frg2_b is not None:
        frg_noise_over_frg2_b = float(frg_noise / (frg2_b + EPS))

    gain_stability_pass_b, decision_gain_stability_b, regime_b_base, margin_min, margin_max = _classify_gain_stability(
        frg_ratio_b=frg_ratio_b,
        ratio_min=float(args.frg_ratio_b_min),
        ratio_max=float(args.frg_ratio_b_max),
    )

    thresholds = tierb_scores.get("thresholds") or {}
    ocr_thresh = _safe_float(thresholds.get("OCR_active_min"))
    informational_margin_ocr: float | None = None
    if ocr_active_b is not None and ocr_thresh is not None:
        informational_margin_ocr = ocr_active_b - ocr_thresh

    # Conditioning witness (reference branch): prefer direct scorer fields if available,
    # otherwise derive robust det-based summaries from reference telemetry.
    artifacts = tierb_scores.get("artifacts") or {}
    video_path_by_branch = tierb_scores.get("video_path_by_branch")
    if not isinstance(video_path_by_branch, dict):
        video_path_by_branch = artifacts.get("video_path_by_branch") or {}
    baseline_telemetry = artifacts.get("baseline_telemetry")
    op_condk_max_median_ref = _safe_float(tierb_scores.get("op_condK_max_median"))
    conditioning_witness = {
        "op_condK_max_median_ref": op_condk_max_median_ref,
        "detK_mean_median_ref": None,
        "detK_min_median_ref": None,
        "detK_clamp_hit_frac_median_ref": None,
        "detK_reg_floor_frac_median_ref": None,
        "eig_shift_mean_median_ref": None,
        "eig_shift_max_median_ref": None,
        "detK_raw_mean_median_ref": None,
        "detK_raw_min_median_ref": None,
        "detK_raw_q10_median_ref": None,
        "detK_raw_q50_median_ref": None,
        "detK_raw_q90_median_ref": None,
        "detK_raw_abs_lt_floor_frac_median_ref": None,
        "detK_raw_neg_frac_median_ref": None,
        "K_xx_abs_median_ref": None,
        "K_yy_abs_median_ref": None,
        "traceK_median_ref": None,
        "froK_median_ref": None,
        "lambda1_raw_median_ref": None,
        "lambda2_raw_median_ref": None,
        "lambda2_raw_q10_median_ref": None,
        "lambda2_raw_q50_median_ref": None,
        "lambda2_raw_q90_median_ref": None,
        "detK_postshift_abs_lt_floor_frac_median_ref": None,
        "detK_postshift_q10_median_ref": None,
        "detK_postshift_q50_median_ref": None,
        "detK_postshift_q90_median_ref": None,
        "lambda2_post_q10_median_ref": None,
        "lambda2_post_q50_median_ref": None,
        "lambda2_post_q90_median_ref": None,
        "detK_used_floor_frac_median_ref": None,
        "detg_mean_median_ref": None,
        "detg_min_median_ref": None,
        "deg_detK_frac_ref": None,
        "deg_detg_frac_ref": None,
        "conditioning_samples_ref": 0,
    }
    if baseline_telemetry:
        tele_path = Path(str(baseline_telemetry))
        if tele_path.exists():
            conditioning_witness.update(
                _extract_conditioning_witness_from_telemetry(
                    tele_path,
                    detk_floor=float(args.deg_detk_floor),
                    detg_floor=float(args.deg_detg_floor),
                    detk_floor_value=float(args.detk_floor_value),
                    detk_floor_pin_rel_eps=float(args.detk_floor_pin_rel_eps),
                )
            )

    detk_used_floor_frac_ref = _safe_float(conditioning_witness.get("detK_used_floor_frac_median_ref"))
    regime_b = _refine_regime_with_witness(
        frg_ratio_b=frg_ratio_b,
        ratio_min=float(args.frg_ratio_b_min),
        ratio_max=float(args.frg_ratio_b_max),
        detk_used_floor_frac_ref=detk_used_floor_frac_ref,
    )

    scores_b = {
        "frg_suite": "B",
        "sim_script": args.sim_script,
        "seed": int(args.seed),
        "steps": int(args.steps),
        "beta_star": beta_star,
        "beta_delta": beta_delta,
        "beta_triplet": beta_triplet,
        "FRG1_B": frg1_b,
        "FRG2_B": frg2_b,
        "FRG_ratio_B": frg_ratio_b,
        "FRG_ratio_B_ratio_of_medians": frg_ratio_b,
        "FRG_ratio_B_stepwise_median": frg_ratio_b_stepwise_median,
        "FRG_ratio_B_aggregation_gap": frg_ratio_b_agg_gap,
        "FRG_inc_delta_to_2delta": frg_inc_delta_to_2delta,
        "frg_envelope_clean": frg_envelope_clean,
        "homeostat_envelope_clean": homeostat_envelope_clean,
        "frg_attribution": frg_attribution,
        "rotation_envelope_issues": rotation_envelope_issues,
        "rotation_envelope_warnings": rotation_envelope_warnings,
        "homeostat_envelope_issues": homeostat_envelope_issues,
        "homeostat_envelope_warnings": homeostat_envelope_warnings,
        "rotation_config_hash": rotation_config_hash,
        "homeostat_config_hash": homeostat_config_hash,
        "rotation_mode_by_branch": rotation_mode_by_branch,
        "homeostat_mode_by_branch": homeostat_mode_by_branch,
        "homeostat_source_by_branch": homeostat_source_by_branch,
        "rot_params_resolved_by_branch": rot_params_resolved_by_branch,
        "dt_policy_by_branch": dt_policy_by_branch,
        "homeostat_params_resolved_by_branch": homeostat_params_resolved_by_branch,
        "homeostat_semantics_manifest_by_branch": homeostat_semantics_manifest_by_branch,
        "homeostat_semantics_missing_by_branch": homeostat_semantics_missing_by_branch,
        "homeostat_dt_policy_by_branch": homeostat_dt_policy_by_branch,
        "homeostat_dt_hash_by_branch": homeostat_dt_hash_by_branch,
        "dt_sample_count_by_branch": dt_sample_count_by_branch,
        "dt_step_indices_by_branch": dt_step_indices_by_branch,
        "dt_common_sample_count_by_branch": dt_common_sample_count_by_branch,
        "dt_first_divergence_step_by_branch": dt_first_divergence_step_by_branch,
        "homeostat_enabled_step_indices_by_branch": homeostat_enabled_step_indices_by_branch,
        "homeostat_enabled_step_count_by_branch": homeostat_enabled_step_count_by_branch,
        "rotation_sidecar_by_branch": rotation_sidecar_by_branch,
        "homeostat_sidecar_by_branch": homeostat_sidecar_by_branch,
        "rot_vortex_json_hash_by_branch": rot_vortex_json_hash_by_branch,
        "rot_vortex_json_path_by_branch": rot_vortex_json_path_by_branch,
        "OCR_active_B": ocr_active_b,
        "OCR_global_B": ocr_global_b,
        "active_mask_overlap_rb_ref_median": active_mask_overlap_rb_ref_median,
        "active_mask_overlap_rb2_ref_median": active_mask_overlap_rb2_ref_median,
        "active_mask_overlap_rb2_rb_median": active_mask_overlap_rb2_rb_median,
        "ocr_mask_q": float(args.ocr_mask_q),
        "ocr_mask_source": "reference",
        "informational_margin_OCR": informational_margin_ocr,
        "FRG_noise": frg_noise,
        "FRG_noise_samples": frg_noise_samples,
        "FRG_noise_enabled": frg_noise_enabled,
        "FRG_noise_over_FRG1_B": frg_noise_over_frg1_b,
        "FRG_noise_over_FRG2_B": frg_noise_over_frg2_b,
        "gain_stability_pass_B": gain_stability_pass_b,
        "decision_gain_stability": decision_gain_stability_b,
        "decision_gain_stability_B": decision_gain_stability_b,
        "regime_B_base": regime_b_base,
        "regime_B": regime_b,
        "ratio_band_min_B": float(args.frg_ratio_b_min),
        "ratio_band_max_B": float(args.frg_ratio_b_max),
        "margin_ratio_min_B": margin_min,
        "margin_ratio_max_B": margin_max,
        "thresholds_source": tierb_scores.get("thresholds_source"),
        "thresholds": thresholds,
        "op_condK_max_median_ref": conditioning_witness.get("op_condK_max_median_ref"),
        "detK_mean_median_ref": conditioning_witness.get("detK_mean_median_ref"),
        "detK_min_median_ref": conditioning_witness.get("detK_min_median_ref"),
        "detK_mean_q10_ref": conditioning_witness.get("detK_mean_q10_ref"),
        "detK_mean_q90_ref": conditioning_witness.get("detK_mean_q90_ref"),
        "detK_min_q10_ref": conditioning_witness.get("detK_min_q10_ref"),
        "detK_min_q90_ref": conditioning_witness.get("detK_min_q90_ref"),
        "log_detK_mean_median_ref": conditioning_witness.get("log_detK_mean_median_ref"),
        "detK_clamp_hit_frac_median_ref": conditioning_witness.get("detK_clamp_hit_frac_median_ref"),
        "detK_reg_floor_frac_median_ref": conditioning_witness.get("detK_reg_floor_frac_median_ref"),
        "eig_shift_mean_median_ref": conditioning_witness.get("eig_shift_mean_median_ref"),
        "eig_shift_max_median_ref": conditioning_witness.get("eig_shift_max_median_ref"),
        "detK_raw_mean_median_ref": conditioning_witness.get("detK_raw_mean_median_ref"),
        "detK_raw_min_median_ref": conditioning_witness.get("detK_raw_min_median_ref"),
        "detK_raw_q10_median_ref": conditioning_witness.get("detK_raw_q10_median_ref"),
        "detK_raw_q50_median_ref": conditioning_witness.get("detK_raw_q50_median_ref"),
        "detK_raw_q90_median_ref": conditioning_witness.get("detK_raw_q90_median_ref"),
        "detK_raw_abs_lt_floor_frac_median_ref": conditioning_witness.get("detK_raw_abs_lt_floor_frac_median_ref"),
        "detK_raw_neg_frac_median_ref": conditioning_witness.get("detK_raw_neg_frac_median_ref"),
        "K_xx_abs_median_ref": conditioning_witness.get("K_xx_abs_median_ref"),
        "K_yy_abs_median_ref": conditioning_witness.get("K_yy_abs_median_ref"),
        "traceK_median_ref": conditioning_witness.get("traceK_median_ref"),
        "froK_median_ref": conditioning_witness.get("froK_median_ref"),
        "lambda1_raw_median_ref": conditioning_witness.get("lambda1_raw_median_ref"),
        "lambda2_raw_median_ref": conditioning_witness.get("lambda2_raw_median_ref"),
        "lambda2_raw_q10_median_ref": conditioning_witness.get("lambda2_raw_q10_median_ref"),
        "lambda2_raw_q50_median_ref": conditioning_witness.get("lambda2_raw_q50_median_ref"),
        "lambda2_raw_q90_median_ref": conditioning_witness.get("lambda2_raw_q90_median_ref"),
        "detK_postshift_abs_lt_floor_frac_median_ref": conditioning_witness.get("detK_postshift_abs_lt_floor_frac_median_ref"),
        "detK_postshift_q10_median_ref": conditioning_witness.get("detK_postshift_q10_median_ref"),
        "detK_postshift_q50_median_ref": conditioning_witness.get("detK_postshift_q50_median_ref"),
        "detK_postshift_q90_median_ref": conditioning_witness.get("detK_postshift_q90_median_ref"),
        "lambda2_post_q10_median_ref": conditioning_witness.get("lambda2_post_q10_median_ref"),
        "lambda2_post_q50_median_ref": conditioning_witness.get("lambda2_post_q50_median_ref"),
        "lambda2_post_q90_median_ref": conditioning_witness.get("lambda2_post_q90_median_ref"),
        "detK_used_floor_frac_median_ref": conditioning_witness.get("detK_used_floor_frac_median_ref"),
        "detK_floor_value": conditioning_witness.get("detK_floor_value"),
        "detK_floor_pin_rel_eps": conditioning_witness.get("detK_floor_pin_rel_eps"),
        "detK_floor_pin_threshold": conditioning_witness.get("detK_floor_pin_threshold"),
        "detK_floor_pinned_q10": conditioning_witness.get("detK_floor_pinned_q10"),
        "detK_floor_pinned_frac": conditioning_witness.get("detK_floor_pinned_frac"),
        "detK_floor_pinned_frac_source": conditioning_witness.get("detK_floor_pinned_frac_source"),
        "detg_mean_median_ref": conditioning_witness.get("detg_mean_median_ref"),
        "detg_min_median_ref": conditioning_witness.get("detg_min_median_ref"),
        "deg_detK_frac_ref": conditioning_witness.get("deg_detK_frac_ref"),
        "deg_detg_frac_ref": conditioning_witness.get("deg_detg_frac_ref"),
        "T_rb_rms_median_ref": conditioning_witness.get("T_rb_rms_median_ref"),
        "T_grad_rms_median_ref": conditioning_witness.get("T_grad_rms_median_ref"),
        "T_id_rms_median_ref": conditioning_witness.get("T_id_rms_median_ref"),
        "T_rb_cv_median_ref": conditioning_witness.get("T_rb_cv_median_ref"),
        "rb_vs_grad_median_ref": conditioning_witness.get("rb_vs_grad_median_ref"),
        "K_raw_component_sum_median_ref": conditioning_witness.get("K_raw_component_sum_median_ref"),
        "conditioning_samples_ref": conditioning_witness.get("conditioning_samples_ref"),
        "conditioning_witness_source": "tierb_scores+baseline_telemetry",
        "tierb_scores_path": str(tierb_scores_path),
        "tierb_report_path": str(out_root / "report.md"),
        "video_path_by_branch": video_path_by_branch,
    }

    tierc_scores_path = out_root / "tierC_scores.json"
    scores_b_path = out_root / "scores_B.json"
    tierc_scores_path.write_text(json.dumps(scores_b, indent=2), encoding="utf-8")
    scores_b_path.write_text(json.dumps(scores_b, indent=2), encoding="utf-8")

    report_lines = [
        "# Tier C Gain-Stability Report (Suite B)",
        "",
        "#### 0) Run metadata",
        f"- sim_script: `{args.sim_script}`",
        f"- seed: `{args.seed}`",
        f"- nx,ny,dx: `{args.nx},{args.ny},{args.dx}`",
        f"- steps: `{args.steps}`",
        "",
        "#### 1) Suite and beta envelope",
        "- frg_suite: `B`",
        f"- beta_star: `{beta_star}`",
        f"- beta_delta: `{beta_delta}`",
        f"- beta_triplet: `{beta_triplet}`",
        "",
        "#### 2) Gain-stability outputs",
        f"- FRG1_B: `{frg1_b}`",
        f"- FRG2_B: `{frg2_b}`",
        f"- FRG_ratio_B (ratio-of-medians): `{frg_ratio_b}`",
        f"- FRG_ratio_B (per-step ratio median): `{frg_ratio_b_stepwise_median}`",
        f"- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `{frg_ratio_b_agg_gap}`",
        f"- FRG_inc_delta_to_2delta: `{frg_inc_delta_to_2delta}`",
        f"- frg_envelope_clean: `{frg_envelope_clean}`",
        f"- homeostat_envelope_clean: `{homeostat_envelope_clean}`",
        f"- frg_attribution: `{frg_attribution}`",
        f"- rotation_envelope_issues: `{rotation_envelope_issues}`",
        f"- rotation_envelope_warnings: `{rotation_envelope_warnings}`",
        f"- homeostat_envelope_issues: `{homeostat_envelope_issues}`",
        f"- homeostat_envelope_warnings: `{homeostat_envelope_warnings}`",
        f"- rotation_config_hash: `{rotation_config_hash}`",
        f"- homeostat_config_hash: `{homeostat_config_hash}`",
        f"- gain_stability_pass_B: `{gain_stability_pass_b}`",
        f"- decision_gain_stability_B: `{decision_gain_stability_b}`",
        f"- decision_gain_stability: `{decision_gain_stability_b}`",
        f"- regime_B_base: `{regime_b_base}`",
        f"- regime_B: `{regime_b}`",
        f"- ratio_band_min_B: `{args.frg_ratio_b_min}`",
        f"- ratio_band_max_B: `{args.frg_ratio_b_max}`",
        f"- margin_ratio_min_B: `{margin_min}`",
        f"- margin_ratio_max_B: `{margin_max}`",
        "",
        "#### 3) OCR (informational only)",
        "- OCR in Suite B is informational and uses reference-branch active mask.",
        f"- OCR_active_B: `{ocr_active_b}`",
        f"- OCR_global_B: `{ocr_global_b}`",
        f"- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `{active_mask_overlap_rb_ref_median}` / `{active_mask_overlap_rb2_ref_median}` / `{active_mask_overlap_rb2_rb_median}`",
        f"- ocr_mask_source: `reference`",
        f"- ocr_mask_q: `{args.ocr_mask_q}`",
        f"- informational_margin_OCR: `{informational_margin_ocr}`",
        f"- FRG_noise (same-beta repeat): `{frg_noise}` (enabled: `{frg_noise_enabled}`, samples: `{frg_noise_samples}`)",
        f"- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `{frg_noise_over_frg1_b}` / `{frg_noise_over_frg2_b}`",
        "",
        "#### 4) Conditioning witness (reference branch)",
        f"- op_condK_max_median_ref: `{conditioning_witness.get('op_condK_max_median_ref')}`",
        f"- detK_mean_median_ref: `{conditioning_witness.get('detK_mean_median_ref')}`",
        f"- log_detK_mean_median_ref: `{conditioning_witness.get('log_detK_mean_median_ref')}`",
        f"- K_xx_abs_median_ref / K_yy_abs_median_ref: `{conditioning_witness.get('K_xx_abs_median_ref')}` / `{conditioning_witness.get('K_yy_abs_median_ref')}`",
        f"- traceK_median_ref / froK_median_ref: `{conditioning_witness.get('traceK_median_ref')}` / `{conditioning_witness.get('froK_median_ref')}`",
        f"- lambda1_raw_median_ref / lambda2_raw_median_ref: `{conditioning_witness.get('lambda1_raw_median_ref')}` / `{conditioning_witness.get('lambda2_raw_median_ref')}`",
        f"- lambda2_raw_q10/q50/q90 medians: `{conditioning_witness.get('lambda2_raw_q10_median_ref')}` / `{conditioning_witness.get('lambda2_raw_q50_median_ref')}` / `{conditioning_witness.get('lambda2_raw_q90_median_ref')}`",
        f"- detK_mean_q10_ref / detK_mean_q90_ref: `{conditioning_witness.get('detK_mean_q10_ref')}` / `{conditioning_witness.get('detK_mean_q90_ref')}`",
        f"- detK_raw_q10/q50/q90 medians: `{conditioning_witness.get('detK_raw_q10_median_ref')}` / `{conditioning_witness.get('detK_raw_q50_median_ref')}` / `{conditioning_witness.get('detK_raw_q90_median_ref')}`",
        f"- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `{conditioning_witness.get('detK_raw_neg_frac_median_ref')}` / `{conditioning_witness.get('detK_raw_abs_lt_floor_frac_median_ref')}`",
        f"- detK_postshift_q10/q50/q90 medians: `{conditioning_witness.get('detK_postshift_q10_median_ref')}` / `{conditioning_witness.get('detK_postshift_q50_median_ref')}` / `{conditioning_witness.get('detK_postshift_q90_median_ref')}`",
        f"- detK_postshift_abs_lt_floor_frac_median_ref: `{conditioning_witness.get('detK_postshift_abs_lt_floor_frac_median_ref')}`",
        f"- lambda2_post_q10/q50/q90 medians: `{conditioning_witness.get('lambda2_post_q10_median_ref')}` / `{conditioning_witness.get('lambda2_post_q50_median_ref')}` / `{conditioning_witness.get('lambda2_post_q90_median_ref')}`",
        f"- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `{conditioning_witness.get('detK_clamp_hit_frac_median_ref')}` / `{conditioning_witness.get('detK_reg_floor_frac_median_ref')}`",
        f"- detK_used_floor_frac_median_ref: `{conditioning_witness.get('detK_used_floor_frac_median_ref')}`",
        f"- eig_shift_mean_median_ref / eig_shift_max_median_ref: `{conditioning_witness.get('eig_shift_mean_median_ref')}` / `{conditioning_witness.get('eig_shift_max_median_ref')}`",
        f"- detK_floor_value / pin_threshold: `{conditioning_witness.get('detK_floor_value')}` / `{conditioning_witness.get('detK_floor_pin_threshold')}`",
        f"- detK_floor_pinned_q10 / detK_floor_pinned_frac: `{conditioning_witness.get('detK_floor_pinned_q10')}` / `{conditioning_witness.get('detK_floor_pinned_frac')}`",
        f"- detg_mean_median_ref: `{conditioning_witness.get('detg_mean_median_ref')}`",
        f"- deg_detK_frac_ref: `{conditioning_witness.get('deg_detK_frac_ref')}`",
        f"- deg_detg_frac_ref: `{conditioning_witness.get('deg_detg_frac_ref')}`",
        f"- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `{conditioning_witness.get('T_rb_rms_median_ref')}` / `{conditioning_witness.get('T_grad_rms_median_ref')}` / `{conditioning_witness.get('T_id_rms_median_ref')}`",
        f"- rb_vs_grad_median_ref / T_rb_cv_median_ref: `{conditioning_witness.get('rb_vs_grad_median_ref')}` / `{conditioning_witness.get('T_rb_cv_median_ref')}`",
        f"- conditioning_samples_ref: `{conditioning_witness.get('conditioning_samples_ref')}`",
        "",
        "#### 5) Interpretation",
        "- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.",
        "- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.",
        "- Regime refinement:",
        "  - `clamp-dominated concavity`: low ratio with high detK floor usage.",
        "  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.",
        "  - `mixed-source concavity`: low ratio with intermediate floor usage.",
        "",
        "#### 6) Linked TierB artifacts",
        f"- tierB scores: `{tierb_scores_path}`",
        f"- tierB report: `{out_root / 'report.md'}`",
        f"- tierB video_path_by_branch: `{video_path_by_branch}`",
        "",
    ]
    report_b_path = out_root / "report_B.md"
    report_b_path.write_text("\n".join(report_lines), encoding="utf-8")
    suite_b_appendix = [
        "## Suite B (Gain-Stability Around Operating Point)",
        "",
        f"- frg_suite: `B`",
        f"- beta_triplet: `{beta_triplet}`",
        f"- FRG1_B / FRG2_B / FRG_ratio_B: `{frg1_b}` / `{frg2_b}` / `{frg_ratio_b}`",
        f"- FRG_ratio_B_stepwise_median: `{frg_ratio_b_stepwise_median}`",
        f"- FRG_ratio_B_aggregation_gap: `{frg_ratio_b_agg_gap}`",
        f"- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `{active_mask_overlap_rb_ref_median}` / `{active_mask_overlap_rb2_ref_median}` / `{active_mask_overlap_rb2_rb_median}`",
        f"- FRG_noise: `{frg_noise}` (enabled: `{frg_noise_enabled}`)",
        f"- gain_stability_pass_B: `{gain_stability_pass_b}`",
        f"- decision_gain_stability: `{decision_gain_stability_b}`",
        f"- regime_B_base: `{regime_b_base}`",
        f"- regime_B: `{regime_b}`",
        f"- ocr_mask_source / ocr_mask_q: `reference` / `{args.ocr_mask_q}` (informational only)",
        f"- conditioning witness (op_condK_max_median_ref / deg_detK_frac_ref / deg_detg_frac_ref): `{conditioning_witness.get('op_condK_max_median_ref')}` / `{conditioning_witness.get('deg_detK_frac_ref')}` / `{conditioning_witness.get('deg_detg_frac_ref')}`",
        "- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.",
    ]
    _upsert_suite_b_section(out_root / "report.md", suite_b_appendix)

    print(f"[OK] Tier C run complete: {out_root}")
    print(f"[OK] tierC_scores.json: {tierc_scores_path}")
    print(f"[OK] report_B.md: {report_b_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
