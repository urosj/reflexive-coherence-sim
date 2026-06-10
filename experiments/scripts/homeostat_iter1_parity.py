#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np


DT_DECIMALS = 12
MORPH_KEYS = (
    "C_mass",
    "Rg_C",
    "Aq_C",
    "p2r_C",
    "Hn_C",
    "A_M",
    "R_M",
    "mask_churn",
)


def _load_jsonl(path: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    metadata: dict[str, Any] = {}
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("record_type") == "hook_stream_metadata":
                metadata = row
                continue
            rows.append(row)
    return metadata, rows


def dt_policy_and_summary(dt_values: list[float]) -> tuple[str, dict[str, Any]]:
    clean = [float(v) for v in dt_values if np.isfinite(v) and float(v) > 0.0]
    if not clean:
        return "unknown", {
            "dt_min": None,
            "dt_median": None,
            "dt_max": None,
            "dt_mean": None,
            "dt_count": 0,
            "dt_unique_rounded": 0,
            "dt_hash": None,
        }
    arr = np.asarray(clean, dtype=np.float64)
    rounded = np.round(arr, decimals=DT_DECIMALS)
    unique_count = int(np.unique(rounded).size)
    policy = "fixed" if unique_count <= 1 else "adaptive"
    dt_hash = hashlib.sha256(rounded.tobytes()).hexdigest()
    return policy, {
        "dt_min": float(np.min(arr)),
        "dt_median": float(np.median(arr)),
        "dt_max": float(np.max(arr)),
        "dt_mean": float(np.mean(arr)),
        "dt_count": int(arr.size),
        "dt_unique_rounded": unique_count,
        "dt_hash": dt_hash,
    }


def _finite_float(value: Any) -> float | None:
    try:
        out = float(value)
    except Exception:
        return None
    if not np.isfinite(out):
        return None
    return out


def morphology_summary(rows: list[dict[str, Any]], *, tail_window: int = 10) -> dict[str, Any]:
    stage_rows = [r for r in rows if r.get("stage") == "post_core_pre_closure"]
    series: dict[str, list[float]] = {key: [] for key in MORPH_KEYS}
    for row in stage_rows:
        for key in MORPH_KEYS:
            val = _finite_float(row.get(key))
            if val is not None:
                series[key].append(val)

    n_samples = min((len(v) for v in series.values()), default=0)
    if n_samples <= 0:
        return {
            "samples": 0,
            "tail_window": int(max(1, tail_window)),
            "metrics_tail_median": {},
            "metrics_final": {},
            "ratios": {},
        }

    tw = max(1, min(int(tail_window), n_samples))
    metrics_tail_median = {
        key: float(np.median(np.asarray(values[-tw:], dtype=np.float64)))
        for key, values in series.items()
        if len(values) >= tw
    }
    metrics_final = {
        key: float(values[-1])
        for key, values in series.items()
        if values
    }

    ratios: dict[str, float | None] = {}
    if series["Rg_C"]:
        denom = series["Rg_C"][0]
        ratios["R_tail_over_init"] = (float(series["Rg_C"][-1] / denom) if abs(denom) > 1e-20 else None)
    if series["Aq_C"]:
        denom = series["Aq_C"][0]
        ratios["A_tail_over_init"] = (float(series["Aq_C"][-1] / denom) if abs(denom) > 1e-20 else None)
    if series["p2r_C"]:
        denom = series["p2r_C"][0]
        ratios["p2r_tail_over_init"] = (float(series["p2r_C"][-1] / denom) if abs(denom) > 1e-20 else None)

    return {
        "samples": int(n_samples),
        "tail_window": int(tw),
        "metrics_tail_median": metrics_tail_median,
        "metrics_final": metrics_final,
        "ratios": ratios,
    }


def build_summary_pack(*, telemetry_path: Path) -> dict[str, Any]:
    metadata, rows = _load_jsonl(telemetry_path)
    dt_values = []
    for row in rows:
        if row.get("stage") != "post_core_pre_closure":
            continue
        dt = _finite_float(row.get("dt"))
        if dt is not None:
            dt_values.append(dt)

    dt_policy, dt_summary = dt_policy_and_summary(dt_values)
    morph = morphology_summary(rows)
    return {
        "telemetry_path": str(telemetry_path.resolve()),
        "sim_version": metadata.get("sim_version"),
        "seed": metadata.get("seed"),
        "model_class": metadata.get("model_class"),
        "homeostat_mode": metadata.get("homeostat_mode"),
        "homeostat_source": metadata.get("homeostat_source"),
        "homeostat_params_resolved": metadata.get("homeostat_params_resolved"),
        "dt_policy": dt_policy,
        "dt_summary": dt_summary,
        "morphology_summary": morph,
    }


def _metric_diffs(
    left: dict[str, Any],
    right: dict[str, Any],
    *,
    tol: float,
) -> tuple[dict[str, float], bool]:
    diffs: dict[str, float] = {}
    ok = True
    keys = sorted(set(left.keys()) | set(right.keys()))
    for key in keys:
        lv = _finite_float(left.get(key))
        rv = _finite_float(right.get(key))
        if lv is None or rv is None:
            continue
        d = abs(lv - rv)
        diffs[key] = float(d)
        if d > tol:
            ok = False
    return diffs, ok


def build_parity_report(
    *,
    v16_pack: dict[str, Any],
    v18_pack: dict[str, Any],
    morph_tol: float,
) -> dict[str, Any]:
    v16_dt = v16_pack.get("dt_summary", {})
    v18_dt = v18_pack.get("dt_summary", {})
    dt_policy_match = (v16_pack.get("dt_policy") == v18_pack.get("dt_policy"))
    dt_hash_match = (v16_dt.get("dt_hash") == v18_dt.get("dt_hash"))
    dt_count_match = (v16_dt.get("dt_count") == v18_dt.get("dt_count"))

    v16_morph = (v16_pack.get("morphology_summary") or {}).get("metrics_tail_median", {})
    v18_morph = (v18_pack.get("morphology_summary") or {}).get("metrics_tail_median", {})
    morph_tail_diffs, morph_tail_ok = _metric_diffs(v16_morph, v18_morph, tol=morph_tol)

    v16_morph_final = (v16_pack.get("morphology_summary") or {}).get("metrics_final", {})
    v18_morph_final = (v18_pack.get("morphology_summary") or {}).get("metrics_final", {})
    morph_final_diffs, morph_final_ok = _metric_diffs(v16_morph_final, v18_morph_final, tol=morph_tol)

    dt_ok = dt_policy_match and dt_hash_match and dt_count_match
    morph_ok = morph_tail_ok and morph_final_ok
    return {
        "checks": {
            "dt_policy_match": bool(dt_policy_match),
            "dt_hash_match": bool(dt_hash_match),
            "dt_count_match": bool(dt_count_match),
            "dt_ok": bool(dt_ok),
            "morph_tail_within_tolerance": bool(morph_tail_ok),
            "morph_final_within_tolerance": bool(morph_final_ok),
            "morph_ok": bool(morph_ok),
            "off_parity_pass": bool(dt_ok and morph_ok),
        },
        "morph_tolerance": float(morph_tol),
        "dt": {
            "v16": {
                "policy": v16_pack.get("dt_policy"),
                "summary": v16_dt,
            },
            "v18": {
                "policy": v18_pack.get("dt_policy"),
                "summary": v18_dt,
            },
        },
        "morphology": {
            "tail_metric_abs_diffs": morph_tail_diffs,
            "final_metric_abs_diffs": morph_final_diffs,
            "v16_tail": v16_morph,
            "v18_tail": v18_morph,
            "v16_final": v16_morph_final,
            "v18_final": v18_morph_final,
        },
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Paper-17 Iteration-1 off-parity summary pack builder")
    ap.add_argument("--v16-telemetry", required=True, type=Path)
    ap.add_argument("--v18-telemetry", required=True, type=Path)
    ap.add_argument("--out-dir", required=True, type=Path)
    ap.add_argument("--morph-tol", type=float, default=1e-12)
    args = ap.parse_args()

    out_dir = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    v16_pack = build_summary_pack(telemetry_path=args.v16_telemetry.resolve())
    v18_pack = build_summary_pack(telemetry_path=args.v18_telemetry.resolve())
    parity = build_parity_report(v16_pack=v16_pack, v18_pack=v18_pack, morph_tol=float(args.morph_tol))

    (out_dir / "v16_summary_pack.json").write_text(json.dumps(v16_pack, indent=2, sort_keys=True), encoding="utf-8")
    (out_dir / "v18_off_summary_pack.json").write_text(json.dumps(v18_pack, indent=2, sort_keys=True), encoding="utf-8")
    (out_dir / "off_parity_report.json").write_text(json.dumps(parity, indent=2, sort_keys=True), encoding="utf-8")

    status = "PASS" if parity["checks"]["off_parity_pass"] else "FAIL"
    print(f"[PARITY] off_parity={status} dt_ok={parity['checks']['dt_ok']} morph_ok={parity['checks']['morph_ok']}")
    print(f"[PARITY] report={out_dir / 'off_parity_report.json'}")
    return 0 if parity["checks"]["off_parity_pass"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
