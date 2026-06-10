#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np

from field_persistence_schema import SCHEMA_NAME, SCHEMA_VERSION


EPS = 1e-12


def _parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Extract Paper-13B field-persistence metrics from run artifacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--artifact-dir", type=Path, help="Run directory containing fields.npz")
    g.add_argument("--fields-npz", type=Path, help="Path to fields.npz")

    ap.add_argument("--telemetry-jsonl", type=Path, default=None, help="Optional telemetry.jsonl path")
    ap.add_argument("--out-dir", type=Path, default=None, help="Output dir (default: artifact-dir or fields parent)")

    ap.add_argument("--support-mode", choices=["topq", "tau"], default="topq")
    ap.add_argument("--support-q", type=float, default=0.05, help="Top-q support fraction for support-mode=topq")
    ap.add_argument("--support-tau", type=float, default=0.0, help="Threshold tau for support-mode=tau")
    ap.add_argument("--tail-fraction", type=float, default=0.25, help="Tail window fraction for summaries")
    ap.add_argument("--boundary-radius", type=int, default=1, help="Binary morphology radius for boundary band")

    ap.add_argument("--delta-rg-thr", type=float, default=1e-2, help="Classifier delta threshold for Rg")
    ap.add_argument("--delta-rm-thr", type=float, default=1e-3, help="Classifier delta threshold for R_M")
    ap.add_argument("--delta-p2r-thr", type=float, default=1e-1, help="Classifier delta threshold for p2r")
    ap.add_argument("--delta-hn-thr", type=float, default=1e-3, help="Classifier delta threshold for Hn")

    ap.add_argument("--json", action="store_true", help="Print field_scores.json content to stdout")
    return ap.parse_args()


def _load_stage_series(npz_path: Path, key: str) -> dict[int, np.ndarray]:
    out: dict[int, np.ndarray] = {}
    with np.load(npz_path) as data:
        if key not in data:
            return out
        step_key = f"{key}__steps"
        if step_key not in data:
            return out
        frames = np.asarray(data[key], dtype=np.float32)
        steps = np.asarray(data[step_key], dtype=np.int64)
        # keep last frame for duplicate step keys
        for idx, step in enumerate(steps):
            out[int(step)] = frames[idx]
    return out


def _load_hook_metadata(telemetry_jsonl: Path) -> dict[str, Any]:
    if not telemetry_jsonl.exists():
        return {}
    try:
        with telemetry_jsonl.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                if isinstance(row, dict) and row.get("record_type") == "hook_stream_metadata":
                    return row
    except Exception:
        return {}
    return {}


def _infer_domain_mode_from_manifest(artifact_dir: Path) -> str | None:
    manifest_path = artifact_dir / "manifest.json"
    if not manifest_path.exists():
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(manifest, dict):
        return None
    sim_args = manifest.get("sim_args")
    if not isinstance(sim_args, list):
        return None
    resolved: str | None = None
    for idx, token in enumerate(sim_args):
        if token == "--domain-mode" and idx + 1 < len(sim_args):
            nxt = sim_args[idx + 1]
            if isinstance(nxt, str):
                resolved = nxt.strip()
    return resolved


def _manifest_sim_arg(artifact_dir: Path, flag: str) -> str | None:
    manifest_path = artifact_dir / "manifest.json"
    if not manifest_path.exists():
        return None
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    if not isinstance(manifest, dict):
        return None
    sim_args = manifest.get("sim_args")
    if not isinstance(sim_args, list):
        return None
    val: str | None = None
    for idx, token in enumerate(sim_args):
        if token == flag and idx + 1 < len(sim_args):
            nxt = sim_args[idx + 1]
            if isinstance(nxt, str):
                val = nxt.strip()
    return val


def _shift_no_wrap(mask: np.ndarray, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(mask, dtype=bool)
    y0 = max(0, dy)
    y1 = mask.shape[0] + min(0, dy)
    x0 = max(0, dx)
    x1 = mask.shape[1] + min(0, dx)
    if y1 <= y0 or x1 <= x0:
        return out
    out[y0:y1, x0:x1] = mask[y0 - dy:y1 - dy, x0 - dx:x1 - dx]
    return out


def _dilate(mask: np.ndarray, radius: int) -> np.ndarray:
    out = mask.astype(bool, copy=True)
    for _ in range(max(0, radius)):
        nxt = out.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                nxt |= _shift_no_wrap(out, dy, dx)
        out = nxt
    return out


def _erode(mask: np.ndarray, radius: int) -> np.ndarray:
    out = mask.astype(bool, copy=True)
    for _ in range(max(0, radius)):
        nxt = out.copy()
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                nxt &= _shift_no_wrap(out, dy, dx)
        out = nxt
    return out


def _boundary_band(mask: np.ndarray, radius: int) -> np.ndarray:
    if not np.any(mask):
        return np.zeros_like(mask, dtype=bool)
    d = _dilate(mask, radius)
    e = _erode(mask, radius)
    return d & (~e)


def _nan_summary(arr: np.ndarray) -> dict[str, float]:
    valid = np.isfinite(arr)
    if valid.sum() == 0:
        return {
            "median": float("nan"),
            "mean": float("nan"),
            "std": float("nan"),
            "cv": float("nan"),
        }
    vals = arr[valid]
    mean = float(np.mean(vals))
    std = float(np.std(vals))
    return {
        "median": float(np.median(vals)),
        "mean": mean,
        "std": std,
        "cv": float(std / (abs(mean) + EPS)),
    }


def _tail_indices(n: int, tail_fraction: float, min_samples: int = 3) -> np.ndarray:
    if n <= 0:
        return np.asarray([], dtype=np.int64)
    frac = min(0.9, max(0.05, float(tail_fraction)))
    want = max(1, int(math.ceil(frac * n)))
    keep = min(n, max(int(min_samples), want))
    start = max(0, n - keep)
    return np.arange(start, n, dtype=np.int64)


def _delta_first_last(arr: np.ndarray, tail_idx: np.ndarray) -> float:
    vals = arr[tail_idx]
    vals = vals[np.isfinite(vals)]
    if vals.size < 4:
        return float("nan")
    mid = vals.size // 2
    if mid == 0:
        return float("nan")
    first = float(np.median(vals[:mid]))
    last = float(np.median(vals[mid:]))
    return last - first


def _nan_corr(a: np.ndarray, b: np.ndarray) -> float:
    valid = np.isfinite(a) & np.isfinite(b)
    if valid.sum() < 3:
        return float("nan")
    aa = a[valid]
    bb = b[valid]
    if float(np.std(aa)) <= EPS or float(np.std(bb)) <= EPS:
        return float("nan")
    return float(np.corrcoef(aa, bb)[0, 1])


def _to_float(x: Any) -> float:
    if isinstance(x, (int, float)):
        return float(x)
    return float("nan")


def _compute_metrics_for_frame(
    field: np.ndarray,
    *,
    support_mode: str,
    support_q: float,
    support_tau: float,
    boundary_radius: int,
    j_field: np.ndarray | None,
) -> dict[str, float]:
    f = np.asarray(field, dtype=np.float32)
    f = np.nan_to_num(f, nan=0.0, posinf=0.0, neginf=0.0)
    f_pos = np.clip(f, 0.0, None)

    if support_mode == "topq":
        q = min(0.99, max(1e-4, float(support_q)))
        thresh = float(np.quantile(f_pos, 1.0 - q))
        support = f_pos >= thresh
        w = np.where(support, f_pos, 0.0)
    else:
        thresh = float(support_tau)
        support = f_pos > thresh
        w = np.maximum(f_pos - thresh, 0.0)

    if float(np.sum(w)) <= EPS:
        support = f_pos > 0.0
        w = np.where(support, f_pos, 0.0)

    if float(np.sum(w)) <= EPS:
        support = np.ones_like(f_pos, dtype=bool)
        w = np.ones_like(f_pos, dtype=np.float32)

    yy, xx = np.indices(f_pos.shape, dtype=np.float32)
    w_sum = float(np.sum(w))
    mux = float(np.sum(w * xx) / (w_sum + EPS))
    muy = float(np.sum(w * yy) / (w_sum + EPS))
    rg2 = float(np.sum(w * ((xx - mux) ** 2 + (yy - muy) ** 2)) / (w_sum + EPS))
    rg = float(math.sqrt(max(0.0, rg2)))

    aq = float(np.mean(support))
    perim = float(
        (np.abs(np.diff(support.astype(np.float32), axis=0)).sum()
         + np.abs(np.diff(support.astype(np.float32), axis=1)).sum())
        / float(support.size)
    )

    rms = float(np.sqrt(np.mean(np.square(f_pos), dtype=np.float64) + EPS))
    peak = float(np.max(f_pos))
    p2r = peak / rms

    flat = f_pos.ravel().astype(np.float64, copy=False)
    flat_sum = float(np.sum(flat))
    if flat_sum <= EPS:
        hn = 0.0
    else:
        p = flat / flat_sum
        p = p[p > 0.0]
        h = float(-np.sum(p * np.log(p)))
        hn = float(h / (math.log(flat.size) + EPS))

    gy, gx = np.gradient(f_pos)
    grad = np.hypot(gx, gy)
    band = _boundary_band(support, boundary_radius)
    support_grad = float(np.mean(grad[support])) if np.any(support) else float(np.mean(grad))
    ring = float(np.mean(grad[band]) / (support_grad + EPS)) if np.any(band) else float("nan")

    cortexj = float("nan")
    if j_field is not None:
        j = np.asarray(j_field, dtype=np.float32)
        j = np.nan_to_num(j, nan=0.0, posinf=0.0, neginf=0.0)
        j_abs = np.abs(j)
        if np.any(support) and np.any(band):
            cortexj = float(np.mean(j_abs[band]) / (float(np.mean(j_abs[support])) + EPS))

    return {
        "Rg": rg,
        "Aq": aq,
        "perimeter": perim,
        "p2r": p2r,
        "Hn": hn,
        "ring": ring,
        "cortexJ": cortexj,
    }


def main() -> int:
    args = _parse_args()

    if args.artifact_dir is not None:
        artifact_dir = args.artifact_dir.expanduser().resolve()
        fields_npz = artifact_dir / "fields.npz"
        telemetry_jsonl = (
            args.telemetry_jsonl.expanduser().resolve()
            if args.telemetry_jsonl is not None
            else (artifact_dir / "telemetry.jsonl")
        )
        out_dir = args.out_dir.expanduser().resolve() if args.out_dir is not None else artifact_dir
    else:
        fields_npz = args.fields_npz.expanduser().resolve()
        artifact_dir = fields_npz.parent
        telemetry_jsonl = (
            args.telemetry_jsonl.expanduser().resolve()
            if args.telemetry_jsonl is not None
            else (artifact_dir / "telemetry.jsonl")
        )
        out_dir = args.out_dir.expanduser().resolve() if args.out_dir is not None else artifact_dir

    if not fields_npz.exists():
        raise FileNotFoundError(f"fields.npz not found: {fields_npz}")
    out_dir.mkdir(parents=True, exist_ok=True)

    with np.load(fields_npz) as data:
        keys = set(data.files)

    key_c = "post_core_pre_closure__C_field"
    key_j = "post_J_postclamp__J_mag_field"
    key_mask = None
    mask_candidates = sorted(
        k for k in keys if k.endswith("__M_field") or k.endswith("__mask_field") or "domain_mask" in k
    )
    if mask_candidates:
        key_mask = mask_candidates[0]

    source_field = "C_direct" if key_c in keys else ("J_proxy" if key_j in keys else None)
    if source_field is None:
        raise RuntimeError("No supported field key found. Expected C_field or J_mag_field in fields.npz.")

    primary_key = key_c if source_field == "C_direct" else key_j
    primary = _load_stage_series(fields_npz, primary_key)
    j_series = _load_stage_series(fields_npz, key_j) if key_j in keys else {}
    mask_series = _load_stage_series(fields_npz, key_mask) if key_mask is not None else {}
    domain_mode = _infer_domain_mode_from_manifest(artifact_dir)
    hook_meta = _load_hook_metadata(telemetry_jsonl)

    steps = np.asarray(sorted(primary.keys()), dtype=np.int64)
    if steps.size == 0:
        raise RuntimeError(f"No frames found for primary key: {primary_key}")

    rg = np.full(steps.shape, np.nan, dtype=np.float64)
    aq = np.full(steps.shape, np.nan, dtype=np.float64)
    perim = np.full(steps.shape, np.nan, dtype=np.float64)
    p2r = np.full(steps.shape, np.nan, dtype=np.float64)
    hn = np.full(steps.shape, np.nan, dtype=np.float64)
    ring = np.full(steps.shape, np.nan, dtype=np.float64)
    cortexj = np.full(steps.shape, np.nan, dtype=np.float64)
    am = np.full(steps.shape, np.nan, dtype=np.float64)
    rm = np.full(steps.shape, np.nan, dtype=np.float64)
    churn = np.full(steps.shape, np.nan, dtype=np.float64)

    prev_mask: np.ndarray | None = None
    mask_frames_seen = 0
    mask_update_events = 0
    first_shape = None
    for idx, step in enumerate(steps.tolist()):
        field = primary[int(step)]
        if first_shape is None:
            first_shape = tuple(int(v) for v in field.shape)
        j_field = j_series.get(int(step))
        m = _compute_metrics_for_frame(
            field,
            support_mode=args.support_mode,
            support_q=float(args.support_q),
            support_tau=float(args.support_tau),
            boundary_radius=max(1, int(args.boundary_radius)),
            j_field=j_field,
        )
        rg[idx] = _to_float(m["Rg"])
        aq[idx] = _to_float(m["Aq"])
        perim[idx] = _to_float(m["perimeter"])
        p2r[idx] = _to_float(m["p2r"])
        hn[idx] = _to_float(m["Hn"])
        ring[idx] = _to_float(m["ring"])
        cortexj[idx] = _to_float(m["cortexJ"])

        if mask_series:
            mask_frame = mask_series.get(int(step))
            if mask_frame is not None:
                mask_frames_seen += 1
                cur = np.asarray(mask_frame > 0.5, dtype=bool)
                a = float(np.mean(cur))
                am[idx] = a
                rm[idx] = float(math.sqrt(max(0.0, a / math.pi)))
                if prev_mask is not None:
                    union = np.logical_or(cur, prev_mask)
                    changed = bool(np.any(np.logical_xor(cur, prev_mask)))
                    if changed:
                        mask_update_events += 1
                    if np.any(union):
                        churn[idx] = float(np.mean(np.logical_xor(cur, prev_mask)[union]))
                    else:
                        churn[idx] = 0.0
                prev_mask = cur

    fp_mask_available = bool(mask_frames_seen > 0)
    fp_mask_is_synthetic = bool(fp_mask_available and domain_mode == "fixed")
    fp_mask_evidence_source = "none"
    if fp_mask_available:
        fp_mask_evidence_source = "derived" if fp_mask_is_synthetic else "telemetry"
    fp_mask_update_events = int(mask_update_events)
    fp_mask_update_event_frac = (
        float(mask_update_events / max(1, mask_frames_seen - 1)) if fp_mask_available else float("nan")
    )

    tail_idx = _tail_indices(steps.size, args.tail_fraction, min_samples=3)
    fp_tail_samples = int(tail_idx.size)
    rg_grid_shape = [int(first_shape[0]), int(first_shape[1])] if first_shape is not None else None
    rg_field_downsample = hook_meta.get("field_metric_downsample")
    rg_base_nx_raw = _manifest_sim_arg(artifact_dir, "--nx")
    rg_base_ny_raw = _manifest_sim_arg(artifact_dir, "--ny")
    rg_base_grid_shape = None
    try:
        if rg_base_nx_raw is not None and rg_base_ny_raw is not None:
            rg_base_grid_shape = [int(rg_base_nx_raw), int(rg_base_ny_raw)]
    except Exception:
        rg_base_grid_shape = None

    metrics_full = {
        "Rg_median": _nan_summary(rg)["median"],
        "Aq_median": _nan_summary(aq)["median"],
        "perimeter_median": _nan_summary(perim)["median"],
        "p2r_median": _nan_summary(p2r)["median"],
        "Hn_median": _nan_summary(hn)["median"],
        "ring_median": _nan_summary(ring)["median"],
        "cortexJ_median": _nan_summary(cortexj)["median"],
        "R_M_median": _nan_summary(rm)["median"],
        "mask_churn_median": _nan_summary(churn)["median"],
    }
    metrics_tail = {
        "Rg_median": _nan_summary(rg[tail_idx])["median"],
        "Aq_median": _nan_summary(aq[tail_idx])["median"],
        "perimeter_median": _nan_summary(perim[tail_idx])["median"],
        "p2r_median": _nan_summary(p2r[tail_idx])["median"],
        "Hn_median": _nan_summary(hn[tail_idx])["median"],
        "ring_median": _nan_summary(ring[tail_idx])["median"],
        "cortexJ_median": _nan_summary(cortexj[tail_idx])["median"],
        "R_M_median": _nan_summary(rm[tail_idx])["median"],
        "mask_churn_median": _nan_summary(churn[tail_idx])["median"],
    }

    delta_rg_tail = _delta_first_last(rg, tail_idx)
    delta_rm_tail = _delta_first_last(rm, tail_idx)
    delta_p2r_tail = _delta_first_last(p2r, tail_idx)
    delta_hn_tail = _delta_first_last(hn, tail_idx)
    corr_rm_rg_tail = _nan_corr(rm[tail_idx], rg[tail_idx])

    mode = "undetermined"
    if np.isfinite(delta_rm_tail) and np.isfinite(delta_rg_tail) and np.isfinite(corr_rm_rg_tail):
        if (
            delta_rm_tail < -abs(float(args.delta_rm_thr))
            and delta_rg_tail < -abs(float(args.delta_rg_thr))
            and corr_rm_rg_tail > 0.6
        ):
            mode = "domain_contractile"
    if mode == "undetermined":
        if (
            np.isfinite(delta_rm_tail)
            and np.isfinite(delta_rg_tail)
            and np.isfinite(delta_p2r_tail)
            and np.isfinite(delta_hn_tail)
            and abs(delta_rm_tail) <= abs(float(args.delta_rm_thr))
            and delta_rg_tail < -abs(float(args.delta_rg_thr))
            and delta_p2r_tail > abs(float(args.delta_p2r_thr))
            and delta_hn_tail < -abs(float(args.delta_hn_thr))
        ):
            mode = "internal_implosion"
    if mode == "undetermined":
        if (
            np.isfinite(delta_rm_tail)
            and np.isfinite(delta_rg_tail)
            and np.isfinite(delta_p2r_tail)
            and np.isfinite(delta_hn_tail)
            and delta_rm_tail < -abs(float(args.delta_rm_thr))
            and delta_rg_tail < -abs(float(args.delta_rg_thr))
            and (delta_p2r_tail > abs(float(args.delta_p2r_thr)) or delta_hn_tail < -abs(float(args.delta_hn_thr)))
        ):
            mode = "mixed"

    field_series_npz = out_dir / "field_series.npz"
    np.savez_compressed(
        field_series_npz,
        step=steps,
        Rg=rg,
        Aq=aq,
        perimeter=perim,
        p2r=p2r,
        Hn=hn,
        ring=ring,
        cortexJ=cortexj,
        A_M=am,
        R_M=rm,
        mask_churn=churn,
    )

    field_scores_json = out_dir / "field_scores.json"
    field_report_md = out_dir / "field_report.md"
    packet = {
        "schema_name": SCHEMA_NAME,
        "schema_version": SCHEMA_VERSION,
        "source_field": source_field,
        "fp_mask_available": fp_mask_available,
        "fp_mask_is_synthetic": fp_mask_is_synthetic,
        "fp_mask_evidence_source": fp_mask_evidence_source,
        "fp_mask_frames_seen": int(mask_frames_seen),
        "fp_mask_update_events": fp_mask_update_events,
        "fp_mask_update_event_frac": fp_mask_update_event_frac,
        "rg_coordinate_space": "pixel_index",
        "rg_grid_shape": rg_grid_shape,
        "rg_base_grid_shape": rg_base_grid_shape,
        "rg_field_downsample": rg_field_downsample,
        "primary_field_key": primary_key,
        "mask_field_key": key_mask,
        "support_mode": args.support_mode,
        "support_q": float(args.support_q),
        "support_tau": float(args.support_tau),
        "tail_fraction": float(args.tail_fraction),
        "fp_tail_samples": fp_tail_samples,
        "boundary_radius": int(args.boundary_radius),
        "n_frames": int(steps.size),
        "steps_first": int(steps[0]),
        "steps_last": int(steps[-1]),
        "metrics_full": metrics_full,
        "metrics_tail": metrics_tail,
        "classifier": {
            "mode": mode,
            "corr_RM_Rg_tail": corr_rm_rg_tail,
            "delta_Rg_tail": delta_rg_tail,
            "delta_RM_tail": delta_rm_tail,
            "delta_p2r_tail": delta_p2r_tail,
            "delta_Hn_tail": delta_hn_tail,
        },
        "paths": {
            "artifact_dir": str(artifact_dir),
            "fields_npz": str(fields_npz),
            "telemetry_jsonl": str(telemetry_jsonl) if telemetry_jsonl.exists() else None,
            "field_series_npz": str(field_series_npz),
            "field_scores_json": str(field_scores_json),
            "field_report_md": str(field_report_md),
        },
    }
    field_scores_json.write_text(json.dumps(packet, indent=2, sort_keys=True), encoding="utf-8")

    lines = [
        "# Field Persistence Report",
        "",
        "## 0) Run Metadata",
        "",
        f"- schema: `{SCHEMA_NAME}` `{SCHEMA_VERSION}`",
        f"- source_field: `{source_field}` ({primary_key})",
        f"- fp_mask_available: `{fp_mask_available}`",
        f"- fp_mask_is_synthetic: `{fp_mask_is_synthetic}`",
        f"- fp_mask_evidence_source: `{fp_mask_evidence_source}`",
        f"- fp_mask_frames_seen: `{mask_frames_seen}`",
        f"- fp_mask_update_events: `{fp_mask_update_events}`",
        f"- fp_mask_update_event_frac: `{fp_mask_update_event_frac}`",
        f"- rg_coordinate_space: `pixel_index`",
        f"- rg_grid_shape: `{rg_grid_shape}`",
        f"- rg_base_grid_shape: `{rg_base_grid_shape}`",
        f"- rg_field_downsample: `{rg_field_downsample}`",
        f"- frames: `{steps.size}` (`{steps[0]}` -> `{steps[-1]}`)",
        f"- support_mode: `{args.support_mode}`",
        f"- support_q: `{args.support_q}`",
        f"- support_tau: `{args.support_tau}`",
        f"- tail_fraction: `{args.tail_fraction}`",
        f"- fp_tail_samples: `{fp_tail_samples}`",
        "",
        "## 1) Identity Persistence (External)",
        "",
        "- Identity persistence is scored separately by `score_persistence.py` (Paper-13).",
        "- This report covers the field-persistence axis only.",
        "",
        "## 2) Field Persistence (Full vs Tail)",
        "",
        "| metric | full_median | tail_median |",
        "|---|---:|---:|",
    ]
    for mkey in [
        "Rg_median",
        "Aq_median",
        "perimeter_median",
        "p2r_median",
        "Hn_median",
        "ring_median",
        "cortexJ_median",
        "R_M_median",
        "mask_churn_median",
    ]:
        lines.append(
            f"| {mkey} | {metrics_full.get(mkey, float('nan')):.6g} | {metrics_tail.get(mkey, float('nan')):.6g} |"
        )
    lines.extend(
        [
            "",
            "## 3) Failure-Mode Classifier",
            "",
            f"- mode: `{mode}`",
            f"- corr(R_M, R_g) tail: `{corr_rm_rg_tail:.6g}`",
            f"- delta_Rg_tail: `{delta_rg_tail:.6g}`",
            f"- delta_RM_tail: `{delta_rm_tail:.6g}`",
            f"- delta_p2r_tail: `{delta_p2r_tail:.6g}`",
            f"- delta_Hn_tail: `{delta_hn_tail:.6g}`",
            "",
            "## 4) Artifacts",
            "",
            f"- `field_series.npz`: `{field_series_npz}`",
            f"- `field_scores.json`: `{field_scores_json}`",
        ]
    )
    field_report_md.write_text("\n".join(lines), encoding="utf-8")

    if args.json:
        print(json.dumps(packet, indent=2, sort_keys=True))
    else:
        print(f"[field_persistence] source_field={source_field} frames={steps.size} mode={mode}")
        print(f"[field_persistence] field_scores={field_scores_json}")
        print(f"[field_persistence] field_series={field_series_npz}")
        print(f"[field_persistence] field_report={field_report_md}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
