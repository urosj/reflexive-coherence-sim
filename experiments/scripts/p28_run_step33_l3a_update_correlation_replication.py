from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from p28_compute_flux_curvature_experience import _build_masks, _eig2, _hessian_components, _load_json, _step_aligned_arrays  # noqa: E402
from p28_probe_step13_curvature_estimator_revision import _box_smooth  # noqa: E402
from p28_run_step29_l2_neutral_class_feasibility import _entry_index  # noqa: E402


DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP32_SUMMARY = ROOT / "experiments/configs/p28_step32_l3_curvature_update_feasibility_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step33-l3a-update-correlation-replication-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step33_l3a_update_correlation_replication_summary_v1.json"
WINDOWS = (1, 2, 3)
SCALARS = ("hessian_frobenius", "max_abs_eigenvalue", "hessian_anisotropy", "direction_stability")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 33 L3a update-correlation replication.")
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step32-summary", default=str(DEFAULT_STEP32_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(value) for value in values if value is not None and math.isfinite(float(value))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _pearson(xs: np.ndarray, ys: np.ndarray) -> float | None:
    valid = np.isfinite(xs) & np.isfinite(ys)
    if int(np.sum(valid)) < 4:
        return None
    xv = xs[valid].astype(np.float64)
    yv = ys[valid].astype(np.float64)
    if float(np.std(xv)) <= 1e-12 or float(np.std(yv)) <= 1e-12:
        return None
    return float(np.corrcoef(xv, yv)[0, 1])


def _masked_mean_per_step(values: np.ndarray, mask_2d: np.ndarray) -> np.ndarray:
    mask = np.asarray(mask_2d, dtype=bool)
    area = float(np.sum(mask))
    if area <= 0.0:
        return np.zeros(values.shape[0], dtype=np.float64)
    return np.sum(values * mask[None, :, :], axis=(1, 2)) / area


def _curvature_scalars(c: np.ndarray, radius: int = 2) -> dict[str, np.ndarray]:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx2, vy2 = _eig2(c_xx, c_xy, c_yy)
    strength = np.maximum(np.abs(lam_hi), np.abs(lam_lo))
    weak = np.minimum(np.abs(lam_hi), np.abs(lam_lo))
    anisotropy = np.clip((strength - weak) / (strength + weak + 1e-12), 0.0, 1.0)

    field_wide = _box_smooth(c, radius * 2)
    w_xx, w_xy, w_yy = _hessian_components(field_wide)
    _w_hi, _w_lo, wx2, wy2 = _eig2(w_xx, w_xy, w_yy)
    direction_stability = np.abs(vx2 * wx2 + vy2 * wy2)

    return {
        "hessian_frobenius": np.sqrt(c_xx * c_xx + 2.0 * c_xy * c_xy + c_yy * c_yy),
        "max_abs_eigenvalue": strength,
        "hessian_anisotropy": anisotropy,
        "direction_stability": direction_stability,
    }


def _region_series(entry: dict[str, Any], region_id: str) -> dict[str, Any]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, _gx, _gy, c, steps = _step_aligned_arrays(npz)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(c.shape[1]), int(c.shape[2]))
    by_id = {region["region_id"]: region for region in regions}
    if region_id not in by_id:
        raise KeyError(f"region {region_id!r} not found in {entry['landscape_ref']}")
    region = by_id[region_id]
    mask = np.asarray(region["mask"], dtype=bool)
    jmag = np.sqrt(jx * jx + jy * jy)
    scalars = _curvature_scalars(c, radius=2)
    return {
        "region_id": region_id,
        "region_class": region["region_class"],
        "mask_area_pixels": float(np.sum(mask)),
        "sample_count": int(len(steps)),
        "snapshot_cadence_steps": float(np.median(np.diff(np.asarray(steps, dtype=np.float64)))) if len(steps) > 1 else None,
        "use": _masked_mean_per_step(jmag, mask),
        "scalars": {name: _masked_mean_per_step(values, mask) for name, values in scalars.items()},
    }


def _corr_for_window(use: np.ndarray, scalar: np.ndarray, window: int) -> float | None:
    if len(use) <= window or len(scalar) <= window:
        return None
    return _pearson(use[:-window], scalar[window:] - scalar[:-window])


def _run_rows(step24: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    entries = _entry_index()
    rows = []
    failures = []
    for source in step24.get("rows", []):
        if source.get("active_null_status") != "available":
            continue
        entry = entries.get(source["entry_id"])
        if entry is None:
            failures.append({"entry_id": source.get("entry_id"), "error": "entry_not_found"})
            continue
        try:
            real = _region_series(entry, source["region_id"])
            active = _region_series(entry, source["active_null_region_id"])
            correlations = []
            for scalar in SCALARS:
                for window in WINDOWS:
                    real_corr = _corr_for_window(real["use"], real["scalars"][scalar], window)
                    active_corr = _corr_for_window(active["use"], active["scalars"][scalar], window)
                    delta = None if real_corr is None or active_corr is None else real_corr - active_corr
                    correlations.append(
                        {
                            "scalar": scalar,
                            "window": window,
                            "real_corr": real_corr,
                            "active_null_corr": active_corr,
                            "corr_delta": delta,
                            "real_beats_active_null": bool(delta is not None and delta >= 0.10),
                        }
                    )
            row = {
                "entry_id": source["entry_id"],
                "source_family": source["source_family"],
                "envelope": source["envelope"],
                "run_id": source["run_id"],
                "seed": source["run_id"].rsplit("seed", 1)[-1] if "seed" in source["run_id"] else "unknown",
                "region_id": source["region_id"],
                "region_class": source["region_class"],
                "active_null_region_id": source["active_null_region_id"],
                "active_null_region_class": source["active_null_region_class"],
                "sample_count": real["sample_count"],
                "snapshot_cadence_steps": real["snapshot_cadence_steps"],
                "correlations": correlations,
            }
            wins = [item for item in correlations if item["real_beats_active_null"]]
            positive_windows = {item["window"] for item in wins}
            positive_scalars = {item["scalar"] for item in wins}
            row["win_count"] = len(wins)
            row["positive_window_count"] = len(positive_windows)
            row["positive_scalar_count"] = len(positive_scalars)
            row["mean_corr_delta"] = statistics.fmean(
                item["corr_delta"] for item in correlations if item["corr_delta"] is not None
            )
            row["l3a_row_replicated"] = (
                row["win_count"] >= 6
                and (row["positive_window_count"] >= 2 or row["positive_scalar_count"] >= 2)
                and row["mean_corr_delta"] >= 0.10
            )
            rows.append(row)
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": source.get("entry_id"), "region_id": source.get("region_id"), "error": str(exc)})
    return rows, failures


def _flatten(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    flat = []
    for row in rows:
        for item in row["correlations"]:
            flat.append(
                {
                    "region_id": row["region_id"],
                    "region_class": row["region_class"],
                    "source_family": row["source_family"],
                    "envelope": row["envelope"],
                    **item,
                }
            )
    return flat


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    flat = _flatten(rows)
    return {
        "n": len(rows),
        "correlation_count": len(flat),
        "row_replicated_count": sum(1 for row in rows if row["l3a_row_replicated"]),
        "row_win_count": _stats([row["win_count"] for row in rows]),
        "positive_window_count": _stats([row["positive_window_count"] for row in rows]),
        "positive_scalar_count": _stats([row["positive_scalar_count"] for row in rows]),
        "mean_corr_delta_by_row": _stats([row["mean_corr_delta"] for row in rows]),
        "corr_delta": _stats([item["corr_delta"] for item in flat]),
        "real_corr": _stats([item["real_corr"] for item in flat]),
        "active_null_corr": _stats([item["active_null_corr"] for item in flat]),
        "correlation_win_count": sum(1 for item in flat if item["real_beats_active_null"]),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: _summarize(items) for name, items in sorted(groups.items())}


def _by_scalar_window(rows: list[dict[str, Any]]) -> dict[str, Any]:
    flat = _flatten(rows)
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in flat:
        groups[f"{item['scalar']}__dt{item['window']}"].append(item)
    return {
        name: {
            "n": len(items),
            "win_count": sum(1 for item in items if item["real_beats_active_null"]),
            "corr_delta": _stats([item["corr_delta"] for item in items]),
            "real_corr": _stats([item["real_corr"] for item in items]),
            "active_null_corr": _stats([item["active_null_corr"] for item in items]),
        }
        for name, items in sorted(groups.items())
    }


def _verdict(rows: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(rows)
    replicated = summary["row_replicated_count"]
    if rows and replicated >= 16:
        status = "L3a_update_correlation_replicated_selected_regions"
        interpretation = "The L3a update-correlation advantage replicates across windows/scalars in selected L1r regions."
    elif rows and replicated >= 6:
        status = "L3a_update_correlation_exploratory_partial_replication"
        interpretation = "The L3a update-correlation advantage partially replicates, but not enough for report-layer promotion."
    else:
        status = "L3a_update_correlation_not_replicated"
        interpretation = "The Step-32 update-correlation signal does not replicate across windows/scalars under the Step-33 gate."
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 33 tests L3a update-correlation replication only. L3b reinforcement/erosion/no-change classes remain blocked "
            "unless separately emitted by a class-stable gate. No experience, agency, spark, collapse, transfer, leakage, transit, "
            "or semantic curvature claims are promoted."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    lines = [
        "# P28 Step 33 - L3a Update-Correlation Replication",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- row_count: `{payload['row_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Overall",
        "",
        "| rows | replicated rows | correlations | correlation wins | mean corr delta |",
        "|---:|---:|---:|---:|---:|",
        "| {n} | {rep} | {corrs} | {wins} | {delta:.4f} |".format(
            n=overall["n"],
            rep=overall["row_replicated_count"],
            corrs=overall["correlation_count"],
            wins=overall["correlation_win_count"],
            delta=overall["corr_delta"]["mean"] or 0.0,
        ),
        "",
        "## Boundary",
        "",
        payload["verdict"]["claim_boundary"],
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    args = _parse_args()
    step24 = _load_json(Path(args.step24_summary))
    step32 = _load_json(Path(args.step32_summary))
    rows, failures = _run_rows(step24)
    if failures and args.fail_fast:
        raise RuntimeError(failures[:3])
    payload = {
        "schema_id": "p28_step33_l3a_update_correlation_replication_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_33",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether the Step-32 mixed L3 update-correlation signal replicates across windows and curvature scalars.",
        "step24_active_null_ref": _rel(Path(args.step24_summary)),
        "step32_l3_feasibility_ref": _rel(Path(args.step32_summary)),
        "step32_verdict": step32["verdict"]["status"],
        "l3a_policy": {
            "classification_scope": "update-correlation advantage only",
            "windows": list(WINDOWS),
            "curvature_scalars": list(SCALARS),
            "row_replication_gate": ">=6 scalar-window wins, >=2 windows or >=2 scalars, mean corr delta >=0.10",
            "l3b_classes_blocked": ["reinforcement", "erosion", "no_change"],
        },
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_region_class": _by_key(rows, "region_class"),
        "by_source_family": _by_key(rows, "source_family"),
        "by_envelope": _by_key(rows, "envelope"),
        "by_scalar_window": _by_scalar_window(rows),
        "verdict": _verdict(rows),
        "rows": rows,
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    markdown_path = out_root / "p28_step33_l3a_update_correlation_replication.md"
    markdown_path.write_text(_markdown(payload), encoding="utf-8")
    print(summary_path)
    print(markdown_path)


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


if __name__ == "__main__":
    main()
