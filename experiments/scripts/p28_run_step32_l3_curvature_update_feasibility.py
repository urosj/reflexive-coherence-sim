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

from p28_compute_flux_curvature_experience import _build_masks, _hessian_components, _load_json, _step_aligned_arrays  # noqa: E402
from p28_probe_step13_curvature_estimator_revision import _box_smooth  # noqa: E402
from p28_run_step29_l2_neutral_class_feasibility import _entry_index  # noqa: E402


DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP31_SUMMARY = ROOT / "experiments/configs/p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step32-l3-curvature-update-feasibility-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step32_l3_curvature_update_feasibility_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 32 L3 curvature-update feasibility over L1r targets.")
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step31-summary", default=str(DEFAULT_STEP31_SUMMARY))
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


def _curvature_strength(c: np.ndarray, radius: int = 2) -> np.ndarray:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    # Frobenius norm of the symmetric 2D Hessian.
    return np.sqrt(c_xx * c_xx + 2.0 * c_xy * c_xy + c_yy * c_yy)


def _masked_mean_per_step(values: np.ndarray, mask_2d: np.ndarray) -> np.ndarray:
    mask = np.asarray(mask_2d, dtype=bool)
    area = float(np.sum(mask))
    if area <= 0.0:
        return np.zeros(values.shape[0], dtype=np.float64)
    return np.sum(values * mask[None, :, :], axis=(1, 2)) / area


def _high_low_delta(use: np.ndarray, delta: np.ndarray) -> float | None:
    valid = np.isfinite(use) & np.isfinite(delta)
    if int(np.sum(valid)) < 6:
        return None
    use_v = use[valid]
    delta_v = delta[valid]
    high = use_v >= np.quantile(use_v, 0.67)
    low = use_v <= np.quantile(use_v, 0.33)
    if int(np.sum(high)) == 0 or int(np.sum(low)) == 0:
        return None
    return float(np.mean(delta_v[high]) - np.mean(delta_v[low]))


def _classify_update(corr: float | None, high_low: float | None, mean_delta: float | None) -> str:
    if corr is None or high_low is None or mean_delta is None:
        return "unavailable"
    if corr >= 0.20 and high_low > 0.0 and mean_delta >= 0.0:
        return "reinforcement"
    if corr <= -0.20 and high_low < 0.0 and mean_delta <= 0.0:
        return "erosion"
    if abs(corr) < 0.20 and abs(high_low) < 1e-6:
        return "no_change"
    return "mixed"


def _region_l3_metrics(entry: dict[str, Any], region_id: str) -> dict[str, Any]:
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
    kappa = _curvature_strength(c, radius=2)
    use = _masked_mean_per_step(jmag, mask)
    curvature = _masked_mean_per_step(kappa, mask)
    if len(use) < 2 or len(curvature) < 2:
        delta = np.asarray([], dtype=np.float64)
        use_for_update = np.asarray([], dtype=np.float64)
    else:
        delta = np.diff(curvature)
        use_for_update = use[:-1]
    corr = _pearson(use_for_update, delta)
    high_low = _high_low_delta(use_for_update, delta)
    mean_delta = float(np.mean(delta)) if len(delta) else None
    update_class = _classify_update(corr, high_low, mean_delta)
    cadence = None
    if len(steps) > 1:
        diffs = np.diff(np.asarray(steps, dtype=np.float64))
        cadence = float(np.median(diffs))
    return {
        "region_id": region_id,
        "region_class": region["region_class"],
        "mask_area_pixels": float(np.sum(mask)),
        "sample_count": int(len(use)),
        "update_pair_count": int(max(0, len(use) - 1)),
        "snapshot_cadence_steps": cadence,
        "flux_use_mean": float(np.mean(use)) if len(use) else None,
        "curvature_mean": float(np.mean(curvature)) if len(curvature) else None,
        "curvature_delta_mean": mean_delta,
        "curvature_delta_abs_mean": float(np.mean(np.abs(delta))) if len(delta) else None,
        "flux_curvature_update_corr": corr,
        "high_minus_low_flux_curvature_delta": high_low,
        "l3_update_class": update_class,
        "l3_update_class_reportable": bool(update_class in {"reinforcement", "erosion", "no_change"} and len(delta) >= 6),
    }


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
            real = _region_l3_metrics(entry, source["region_id"])
            active = _region_l3_metrics(entry, source["active_null_region_id"])
            corr_delta = None
            if real["flux_curvature_update_corr"] is not None and active["flux_curvature_update_corr"] is not None:
                corr_delta = real["flux_curvature_update_corr"] - active["flux_curvature_update_corr"]
            high_low_delta = None
            if (
                real["high_minus_low_flux_curvature_delta"] is not None
                and active["high_minus_low_flux_curvature_delta"] is not None
            ):
                high_low_delta = real["high_minus_low_flux_curvature_delta"] - active["high_minus_low_flux_curvature_delta"]
            class_differs = real["l3_update_class"] != active["l3_update_class"]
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
                "real": real,
                "active_null": active,
                "update_corr_delta": corr_delta,
                "high_low_delta_advantage": high_low_delta,
                "l3_class_differs_from_active_null": class_differs,
                "real_l3_beats_active_null": bool(
                    real["l3_update_class_reportable"]
                    and active["l3_update_class_reportable"]
                    and corr_delta is not None
                    and high_low_delta is not None
                    and abs(corr_delta) >= 0.10
                    and abs(high_low_delta) > 0.0
                    and class_differs
                ),
            }
            rows.append(row)
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": source.get("entry_id"), "region_id": source.get("region_id"), "error": str(exc)})
    return rows, failures


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "real_reportable_count": sum(1 for row in rows if row["real"]["l3_update_class_reportable"]),
        "active_null_reportable_count": sum(1 for row in rows if row["active_null"]["l3_update_class_reportable"]),
        "class_differs_count": sum(1 for row in rows if row["l3_class_differs_from_active_null"]),
        "real_beats_active_null_count": sum(1 for row in rows if row["real_l3_beats_active_null"]),
        "real_update_class_counts": dict(Counter(row["real"]["l3_update_class"] for row in rows)),
        "active_null_update_class_counts": dict(Counter(row["active_null"]["l3_update_class"] for row in rows)),
        "update_corr_delta": _stats([row["update_corr_delta"] for row in rows]),
        "high_low_delta_advantage": _stats([row["high_low_delta_advantage"] for row in rows]),
        "real_update_corr": _stats([row["real"]["flux_curvature_update_corr"] for row in rows]),
        "active_null_update_corr": _stats([row["active_null"]["flux_curvature_update_corr"] for row in rows]),
        "real_curvature_delta_abs_mean": _stats([row["real"]["curvature_delta_abs_mean"] for row in rows]),
        "real_sample_count": _stats([row["real"]["sample_count"] for row in rows]),
        "real_update_pair_count": _stats([row["real"]["update_pair_count"] for row in rows]),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: _summarize(items) for name, items in sorted(groups.items())}


def _verdict(rows: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(rows)
    wins = summary["real_beats_active_null_count"]
    reportable = summary["real_reportable_count"]
    corr_delta = summary["update_corr_delta"]["mean"]
    real_corr = summary["real_update_corr"]["mean"]
    if rows and reportable >= 18 and wins >= 12:
        status = "L3_curvature_update_classification_feasible_in_selected_L1r_regions"
        interpretation = (
            "Selected L1r regions show reportable curvature-update classes that separate from active nulls often enough "
            "for L3 continuation."
        )
    elif rows and reportable == 0 and corr_delta is not None and real_corr is not None and corr_delta >= 0.10 and real_corr >= 0.30:
        status = "L3_mixed_update_positive_correlation_signal_no_class_promotion"
        interpretation = (
            "Selected L1r regions show stronger positive flux-to-curvature-update correlation than active nulls, but all "
            "rows remain mixed under the declared reinforcement/erosion/no-change classifier."
        )
    elif rows and reportable >= 8:
        status = "L3_curvature_update_exploratory_partial_signal"
        interpretation = (
            "Selected L1r regions emit temporal curvature-update classes, but active-null separation is partial."
        )
    else:
        status = "L3_curvature_update_not_supported_on_current_artifacts"
        interpretation = (
            "Current selected L1r artifacts do not provide enough reportable curvature-update signal for L3."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 32 classifies temporal curvature-update behavior only. It does not classify experience, agency, "
            "spark, collapse, transfer, leakage proof, transit proof, semantic basin/ridge/saddle classes, or "
            "PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    lines = [
        "# P28 Step 32 - L3 Curvature-Update Classification Feasibility",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- row_count: `{payload['row_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Overall",
        "",
        "| rows | real reportable | active-null reportable | class differs | real beats active-null | mean corr delta |",
        "|---:|---:|---:|---:|---:|---:|",
        "| {n} | {rr} | {ar} | {cd} | {wins} | {corr:.4f} |".format(
            n=overall["n"],
            rr=overall["real_reportable_count"],
            ar=overall["active_null_reportable_count"],
            cd=overall["class_differs_count"],
            wins=overall["real_beats_active_null_count"],
            corr=overall["update_corr_delta"]["mean"] or 0.0,
        ),
        "",
        "## Real Update Classes",
        "",
    ]
    for key, value in sorted(overall["real_update_class_counts"].items()):
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Active-Null Update Classes", ""])
    for key, value in sorted(overall["active_null_update_class_counts"].items()):
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Boundary", "", payload["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def main() -> None:
    args = _parse_args()
    step24 = _load_json(Path(args.step24_summary))
    step31 = _load_json(Path(args.step31_summary))
    rows, failures = _run_rows(step24)
    if failures and args.fail_fast:
        raise RuntimeError(failures[:3])
    payload = {
        "schema_id": "p28_step32_l3_curvature_update_feasibility_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_32",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test L3 curvature-update classification feasibility over selected L1r regions and active nulls.",
        "step24_active_null_ref": _rel(Path(args.step24_summary)) if "_rel" in globals() else str(args.step24_summary),
        "step31_ladder_closeout_ref": _rel(Path(args.step31_summary)) if "_rel" in globals() else str(args.step31_summary),
        "step31_verdict": step31["verdict"]["status"],
        "l3_policy": {
            "classification_scope": "temporal curvature update only",
            "curvature_scalar": "Hessian Frobenius norm after radius-2 box smoothing",
            "flux_use": "regional mean |J_C|",
            "temporal_rule": "correlate flux_use(t) with curvature(t+1)-curvature(t)",
            "classes": ["reinforcement", "erosion", "no_change", "mixed", "unavailable"],
            "semantic_labels_blocked": ["experience", "agency", "spark", "collapse", "transfer", "basin_like", "ridge_like", "saddle_like"],
        },
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_region_class": _by_key(rows, "region_class"),
        "by_source_family": _by_key(rows, "source_family"),
        "by_envelope": _by_key(rows, "envelope"),
        "verdict": _verdict(rows),
        "rows": rows,
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    markdown_path = out_root / "p28_step32_l3_curvature_update_feasibility.md"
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
