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
from p28_run_step29_l2_neutral_class_feasibility import (  # noqa: E402
    CLASS_IDS,
    DEFAULT_REPORT_ROOT,
    DEFAULT_STEP12_SUMMARY,
    DEFAULT_STEP20_SUMMARY,
    _entry_index,
)
from p28_search_step21_hessian_stable_geometry import _rel  # noqa: E402


DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP29_SUMMARY = ROOT / "experiments/configs/p28_step29_l2_neutral_class_feasibility_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step30-indefinite-class-refinement-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step30_indefinite_class_refinement_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 30 indefinite-class refinement on L1r regions.")
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step29-summary", default=str(DEFAULT_STEP29_SUMMARY))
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


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(np.sum(values * weights) / total)


def _hessian_direction(c: np.ndarray, radius: int) -> dict[str, np.ndarray]:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    strength = np.maximum(np.abs(lam_hi), np.abs(lam_lo))
    weak = np.minimum(np.abs(lam_hi), np.abs(lam_lo))
    anisotropy = np.clip((strength - weak) / (strength + weak + 1e-12), 0.0, 1.0)
    balance = weak / (strength + 1e-12)
    threshold = max(float(np.nanpercentile(strength, 65.0)), 1e-9)
    indefinite = (strength >= threshold) & np.isfinite(lam_hi) & np.isfinite(lam_lo) & (lam_hi * lam_lo < 0.0)
    return {
        "lam_hi": lam_hi,
        "lam_lo": lam_lo,
        "vx": vx,
        "vy": vy,
        "strength": strength,
        "anisotropy": anisotropy,
        "balance": balance,
        "indefinite": indefinite,
    }


def _region_metrics(entry: dict[str, Any], region_id: str) -> dict[str, Any]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, _gx, _gy, c, _steps = _step_aligned_arrays(npz)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(c.shape[1]), int(c.shape[2]))
    by_id = {region["region_id"]: region for region in regions}
    if region_id not in by_id:
        raise KeyError(f"region {region_id!r} not found in {entry['landscape_ref']}")
    region = by_id[region_id]
    mask = region["mask"][None, :, :].astype(bool)
    h1 = _hessian_direction(c, 1)
    h2 = _hessian_direction(c, 2)
    h4 = _hessian_direction(c, 4)
    indefinite = mask & h1["indefinite"] & h2["indefinite"] & h4["indefinite"]
    direction12 = np.abs(h1["vx"] * h2["vx"] + h1["vy"] * h2["vy"])
    direction24 = np.abs(h2["vx"] * h4["vx"] + h2["vy"] * h4["vy"])
    direction_stability = np.minimum(direction12, direction24)
    jmag = np.sqrt(jx * jx + jy * jy)
    flux_hessian = ((jx * h2["vx"] + jy * h2["vy"]) ** 2) / (jmag * jmag + 1e-12)
    curvature_weight = np.where(indefinite, h2["strength"] * (0.25 + h2["anisotropy"]), 0.0)
    flux_weight = curvature_weight * jmag
    mask_volume = float(np.sum(mask))
    indefinite_fraction = float(np.sum(indefinite) / mask_volume) if mask_volume > 0.0 else 0.0
    return {
        "region_id": region_id,
        "region_class": region["region_class"],
        "mask_area_pixels": float(np.sum(region["mask"])),
        "indefinite_fraction": indefinite_fraction,
        "direction_stability_mean": _weighted_mean(direction_stability, curvature_weight),
        "anisotropy_mean": _weighted_mean(h2["anisotropy"], curvature_weight),
        "eigen_balance_mean": _weighted_mean(h2["balance"], curvature_weight),
        "curvature_strength_mean": _weighted_mean(h2["strength"], curvature_weight),
        "flux_hessian_alignment_indefinite": _weighted_mean(flux_hessian, flux_weight),
        "flux_weight_sum_indefinite": float(np.sum(flux_weight)),
        "indefinite_refinement_stable": bool(
            indefinite_fraction >= 0.20
            and _weighted_mean(direction_stability, curvature_weight) >= 0.75
            and _weighted_mean(h2["anisotropy"], curvature_weight) >= 0.50
        ),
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
            real = _region_metrics(entry, source["region_id"])
            active = _region_metrics(entry, source["active_null_region_id"])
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
                "indefinite_fraction_delta": real["indefinite_fraction"] - active["indefinite_fraction"],
                "direction_stability_delta": real["direction_stability_mean"] - active["direction_stability_mean"],
                "anisotropy_delta": real["anisotropy_mean"] - active["anisotropy_mean"],
                "eigen_balance_delta": real["eigen_balance_mean"] - active["eigen_balance_mean"],
                "curvature_strength_delta": real["curvature_strength_mean"] - active["curvature_strength_mean"],
                "flux_hessian_indefinite_delta": (
                    real["flux_hessian_alignment_indefinite"] - active["flux_hessian_alignment_indefinite"]
                ),
            }
            row["real_beats_active_null_indefinite_refinement"] = (
                real["indefinite_refinement_stable"]
                and row["direction_stability_delta"] >= 0.03
                and row["anisotropy_delta"] >= 0.0
                and row["flux_hessian_indefinite_delta"] >= 0.05
            )
            rows.append(row)
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": source.get("entry_id"), "region_id": source.get("region_id"), "error": str(exc)})
    return rows, failures


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "real_stable_count": sum(1 for row in rows if row["real"]["indefinite_refinement_stable"]),
        "active_null_stable_count": sum(1 for row in rows if row["active_null"]["indefinite_refinement_stable"]),
        "real_beats_active_null_count": sum(1 for row in rows if row["real_beats_active_null_indefinite_refinement"]),
        "indefinite_fraction_delta": _stats([row["indefinite_fraction_delta"] for row in rows]),
        "direction_stability_delta": _stats([row["direction_stability_delta"] for row in rows]),
        "anisotropy_delta": _stats([row["anisotropy_delta"] for row in rows]),
        "eigen_balance_delta": _stats([row["eigen_balance_delta"] for row in rows]),
        "curvature_strength_delta": _stats([row["curvature_strength_delta"] for row in rows]),
        "flux_hessian_indefinite_delta": _stats([row["flux_hessian_indefinite_delta"] for row in rows]),
        "real_direction_stability": _stats([row["real"]["direction_stability_mean"] for row in rows]),
        "real_anisotropy": _stats([row["real"]["anisotropy_mean"] for row in rows]),
        "real_flux_hessian_indefinite": _stats([row["real"]["flux_hessian_alignment_indefinite"] for row in rows]),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: _summarize(items) for name, items in sorted(groups.items())}


def _verdict(rows: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(rows)
    wins = summary["real_beats_active_null_count"]
    if rows and wins >= 14:
        status = "indefinite_refinement_feasible_for_L2_continuation"
        interpretation = (
            "Within the shared indefinite regime, real L1r targets separate from active nulls strongly enough to justify a "
            "finer neutral L2 continuation."
        )
    elif rows and wins >= 6:
        status = "indefinite_refinement_exploratory_partial_signal"
        interpretation = (
            "Within the shared indefinite regime, some real-vs-active-null separation exists, but it is too weak for L2 promotion."
        )
    else:
        status = "indefinite_refinement_not_discriminating"
        interpretation = (
            "Within the shared indefinite regime, refinement features do not reliably separate real L1r targets from active nulls."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 30 is a neutral within-indefinite refinement probe. It does not emit semantic basin/ridge/saddle classes, "
            "experience, agency, spark, collapse, transfer, leakage proof, transit proof, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    lines = [
        "# P28 Step 30 - Indefinite-Class Refinement",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- row_count: `{payload['row_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Overall",
        "",
        "| rows | real stable | active-null stable | real beats active-null | direction delta | anisotropy delta | flux-Hessian delta |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        "| {n} | {rs} | {ans} | {wins} | {dd:.4f} | {ad:.4f} | {fd:.4f} |".format(
            n=overall["n"],
            rs=overall["real_stable_count"],
            ans=overall["active_null_stable_count"],
            wins=overall["real_beats_active_null_count"],
            dd=overall["direction_stability_delta"]["mean"] or 0.0,
            ad=overall["anisotropy_delta"]["mean"] or 0.0,
            fd=overall["flux_hessian_indefinite_delta"]["mean"] or 0.0,
        ),
        "",
        "## Boundary",
        "",
        payload["verdict"]["claim_boundary"],
    ]
    return "\n".join(lines) + "\n"


def run(args: argparse.Namespace) -> dict[str, Any]:
    step24 = json.loads(Path(args.step24_summary).read_text(encoding="utf-8"))
    step29 = json.loads(Path(args.step29_summary).read_text(encoding="utf-8"))
    rows, failures = _run_rows(step24)
    payload = {
        "schema_id": "p28_step30_indefinite_class_refinement_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_30",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Refine the shared indefinite neutral class to test whether real L1r targets differ from active nulls.",
        "step24_active_null_ref": _rel(Path(args.step24_summary)),
        "step29_l2_neutral_ref": _rel(Path(args.step29_summary)),
        "step29_verdict": step29.get("verdict", {}).get("status"),
        "refinement_policy": {
            "class_scope": "indefinite only",
            "features": [
                "indefinite_fraction",
                "direction_stability",
                "anisotropy",
                "eigen_balance",
                "curvature_strength",
                "flux_hessian_alignment_conditioned_on_indefinite",
            ],
            "semantic_labels_blocked": ["basin_like", "ridge_like", "saddle_like"],
            "promotion_gate": "real stable indefinite refinement, direction delta >= 0.03, anisotropy delta >= 0, flux-Hessian delta >= 0.05",
        },
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_region_class": _by_key(rows, "region_class"),
        "by_source_family": _by_key(rows, "source_family"),
        "by_envelope": _by_key(rows, "envelope"),
        "rows": rows,
    }
    payload["verdict"] = _verdict(rows)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step30_indefinite_class_refinement.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
