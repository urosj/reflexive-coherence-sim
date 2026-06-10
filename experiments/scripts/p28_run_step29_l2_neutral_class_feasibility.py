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

from p28_compute_flux_curvature_experience import (  # noqa: E402
    _build_masks,
    _eig2,
    _hessian_components,
    _load_json,
    _step_aligned_arrays,
)
from p28_probe_step13_curvature_estimator_revision import _box_smooth  # noqa: E402
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries  # noqa: E402
from p28_search_step21_hessian_stable_geometry import _extend_step20_entries, _rel  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_STEP20_SUMMARY = ROOT / "experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json"
DEFAULT_STEP24_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
DEFAULT_STEP28_SUMMARY = ROOT / "experiments/configs/p28_step28_l1r_generalization_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step29-l2-neutral-class-feasibility-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step29_l2_neutral_class_feasibility_summary_v1.json"

NEUTRAL_CLASSES = ("positive_definite", "negative_definite", "indefinite", "flat_or_weak", "ill_conditioned")
CLASS_IDS = {name: idx for idx, name in enumerate(NEUTRAL_CLASSES)}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 29 neutral L2 class feasibility on L1r regions.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--step20-summary", default=str(DEFAULT_STEP20_SUMMARY))
    parser.add_argument("--step24-summary", default=str(DEFAULT_STEP24_SUMMARY))
    parser.add_argument("--step28-summary", default=str(DEFAULT_STEP28_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--include-step20-512", action="store_true", default=True)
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


def _hessian_scale(c: np.ndarray, radius: int) -> dict[str, np.ndarray]:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, _vx, _vy = _eig2(c_xx, c_xy, c_yy)
    strength = np.maximum(np.abs(lam_hi), np.abs(lam_lo))
    weak = np.minimum(np.abs(lam_hi), np.abs(lam_lo))
    anisotropy = np.clip((strength - weak) / (strength + weak + 1e-12), 0.0, 1.0)
    threshold = max(float(np.nanpercentile(strength, 65.0)), 1e-9)
    labels = np.full(lam_hi.shape, CLASS_IDS["ill_conditioned"], dtype=np.int8)
    finite = np.isfinite(lam_hi) & np.isfinite(lam_lo) & np.isfinite(strength)
    labels[finite & (strength < threshold)] = CLASS_IDS["flat_or_weak"]
    strong = finite & (strength >= threshold)
    labels[strong & (lam_hi > 0.0) & (lam_lo > 0.0)] = CLASS_IDS["positive_definite"]
    labels[strong & (lam_hi < 0.0) & (lam_lo < 0.0)] = CLASS_IDS["negative_definite"]
    labels[strong & (lam_hi * lam_lo < 0.0)] = CLASS_IDS["indefinite"]
    unresolved = strong & ~(
        ((lam_hi > 0.0) & (lam_lo > 0.0))
        | ((lam_hi < 0.0) & (lam_lo < 0.0))
        | (lam_hi * lam_lo < 0.0)
    )
    labels[unresolved] = CLASS_IDS["ill_conditioned"]
    return {
        "labels": labels,
        "strength": strength,
        "anisotropy": anisotropy,
        "threshold": np.asarray(threshold),
    }


def _dominant_class(labels: np.ndarray, weights: np.ndarray) -> tuple[str, float, dict[str, float]]:
    total = float(np.sum(weights))
    if total <= 0.0:
        return "ill_conditioned", 0.0, {name: 0.0 for name in NEUTRAL_CLASSES}
    fractions = {}
    for name, class_id in CLASS_IDS.items():
        fractions[name] = float(np.sum(weights[labels == class_id]) / total)
    dominant = max(fractions.items(), key=lambda item: item[1])
    return dominant[0], dominant[1], fractions


def _region_l2_row(entry: dict[str, Any], region_id: str) -> dict[str, Any]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        _jx, _jy, _gx, _gy, c, _steps = _step_aligned_arrays(npz)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(c.shape[1]), int(c.shape[2]))
    by_id = {region["region_id"]: region for region in regions}
    if region_id not in by_id:
        raise KeyError(f"region {region_id!r} not found in {entry['landscape_ref']}")
    region = by_id[region_id]
    mask = region["mask"][None, :, :].astype(bool)
    h1 = _hessian_scale(c, 1)
    h2 = _hessian_scale(c, 2)
    h4 = _hessian_scale(c, 4)
    weights = np.where(mask, h2["strength"] * (0.25 + h2["anisotropy"]), 0.0)
    agreement12 = _weighted_mean((h1["labels"] == h2["labels"]).astype(np.float64), weights)
    agreement24 = _weighted_mean((h2["labels"] == h4["labels"]).astype(np.float64), weights)
    agreement14 = _weighted_mean((h1["labels"] == h4["labels"]).astype(np.float64), weights)
    adjacent = min(agreement12, agreement24)
    dominant, dominant_fraction, class_fractions = _dominant_class(h2["labels"], weights)
    non_flat_fraction = 1.0 - class_fractions["flat_or_weak"]
    anisotropy_mean = _weighted_mean(h2["anisotropy"], weights)
    stable_neutral_class = (
        adjacent >= 0.70
        and dominant_fraction >= 0.55
        and non_flat_fraction >= 0.20
        and dominant != "ill_conditioned"
    )
    return {
        "region_id": region_id,
        "region_class": region["region_class"],
        "mask_area_pixels": float(np.sum(region["mask"])),
        "dominant_neutral_class": dominant,
        "dominant_class_fraction": dominant_fraction,
        "neutral_class_fractions": class_fractions,
        "class_agreement_1_2": agreement12,
        "class_agreement_2_4": agreement24,
        "class_agreement_1_4": agreement14,
        "class_agreement_adjacent": adjacent,
        "non_flat_fraction": non_flat_fraction,
        "hessian_anisotropy_mean": anisotropy_mean,
        "stable_neutral_class": stable_neutral_class,
    }


def _entry_index() -> dict[str, dict[str, Any]]:
    entries = _entries(DEFAULT_REPORT_ROOT, DEFAULT_STEP12_SUMMARY, True)
    entries = _extend_step20_entries(entries, DEFAULT_STEP20_SUMMARY, True)
    return {entry["entry_id"]: entry for entry in entries}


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
            real = _region_l2_row(entry, source["region_id"])
            active = _region_l2_row(entry, source["active_null_region_id"])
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
                "same_neutral_class_as_active_null": real["dominant_neutral_class"] == active["dominant_neutral_class"],
                "class_agreement_delta": real["class_agreement_adjacent"] - active["class_agreement_adjacent"],
                "dominant_fraction_delta": real["dominant_class_fraction"] - active["dominant_class_fraction"],
                "non_flat_fraction_delta": real["non_flat_fraction"] - active["non_flat_fraction"],
                "real_beats_active_null_neutral_class": (
                    real["stable_neutral_class"]
                    and real["class_agreement_adjacent"] - active["class_agreement_adjacent"] >= 0.05
                    and real["dominant_class_fraction"] - active["dominant_class_fraction"] >= 0.0
                ),
            }
            rows.append(row)
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": source.get("entry_id"), "region_id": source.get("region_id"), "error": str(exc)})
    return rows, failures


def _summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(rows),
        "real_stable_count": sum(1 for row in rows if row["real"]["stable_neutral_class"]),
        "active_null_stable_count": sum(1 for row in rows if row["active_null"]["stable_neutral_class"]),
        "real_beats_active_null_count": sum(1 for row in rows if row["real_beats_active_null_neutral_class"]),
        "same_neutral_class_as_active_null_count": sum(1 for row in rows if row["same_neutral_class_as_active_null"]),
        "class_agreement_delta": _stats([row["class_agreement_delta"] for row in rows]),
        "dominant_fraction_delta": _stats([row["dominant_fraction_delta"] for row in rows]),
        "non_flat_fraction_delta": _stats([row["non_flat_fraction_delta"] for row in rows]),
        "real_class_agreement_adjacent": _stats([row["real"]["class_agreement_adjacent"] for row in rows]),
        "real_dominant_class_fraction": _stats([row["real"]["dominant_class_fraction"] for row in rows]),
    }


def _by_key(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[str(row[key])].append(row)
    return {name: _summarize(items) for name, items in sorted(groups.items())}


def _class_counts(rows: list[dict[str, Any]], field: str = "real") -> dict[str, int]:
    return dict(Counter(row[field]["dominant_neutral_class"] for row in rows))


def _verdict(rows: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(rows)
    wins = summary["real_beats_active_null_count"]
    stable = summary["real_stable_count"]
    if rows and stable >= 18 and wins >= 14:
        status = "neutral_L2_feasible_in_L1r_regions"
        interpretation = (
            "Neutral Hessian-shape classes are stable inside enough L1r regions and beat active nulls often enough to justify a "
            "neutral L2 feasibility result. Semantic class names remain blocked."
        )
    elif rows and stable >= 8:
        status = "neutral_L2_exploratory_in_L1r_regions"
        interpretation = (
            "Some L1r regions have stable neutral Hessian-shape labels, but active-null competition or coverage prevents L2 "
            "promotion."
        )
    else:
        status = "neutral_L2_blocked_in_L1r_regions"
        interpretation = (
            "Neutral Hessian-shape labels are not stable enough inside L1r regions, or do not beat active nulls enough, to emit L2."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 29 uses neutral Hessian-shape labels only. It does not emit basin/ridge/saddle semantics, subjective experience, "
            "agency, spark, collapse, transfer, leakage proof, transit proof, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    lines = [
        "# P28 Step 29 - L2 Neutral Curvature-Class Feasibility",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- row_count: `{payload['row_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Overall",
        "",
        "| rows | real stable | active-null stable | real beats active-null | same neutral class | mean class-agreement delta |",
        "|---:|---:|---:|---:|---:|---:|",
        "| {n} | {rs} | {ans} | {wins} | {same} | {delta:.4f} |".format(
            n=overall["n"],
            rs=overall["real_stable_count"],
            ans=overall["active_null_stable_count"],
            wins=overall["real_beats_active_null_count"],
            same=overall["same_neutral_class_as_active_null_count"],
            delta=overall["class_agreement_delta"]["mean"] or 0.0,
        ),
        "",
        "## Neutral Class Counts",
        "",
        f"- real: `{payload['real_neutral_class_counts']}`",
        f"- active_null: `{payload['active_null_neutral_class_counts']}`",
        "",
        "## Boundary",
        "",
        payload["verdict"]["claim_boundary"],
    ]
    return "\n".join(lines) + "\n"


def run(args: argparse.Namespace) -> dict[str, Any]:
    step24 = json.loads(Path(args.step24_summary).read_text(encoding="utf-8"))
    step28 = json.loads(Path(args.step28_summary).read_text(encoding="utf-8"))
    rows, failures = _run_rows(step24)
    payload = {
        "schema_id": "p28_step29_l2_neutral_class_feasibility_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_29",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test neutral Hessian-shape class feasibility only inside L1r-qualified regions.",
        "step24_active_null_ref": _rel(Path(args.step24_summary)),
        "step28_l1_boundary_ref": _rel(Path(args.step28_summary)),
        "step28_verdict": step28.get("verdict", {}).get("status"),
        "neutral_class_policy": {
            "allowed_labels": list(NEUTRAL_CLASSES),
            "semantic_labels_blocked": ["basin_like", "ridge_like", "saddle_like"],
            "hessian_scales": [1, 2, 4],
            "stable_neutral_class_gate": "adjacent class agreement >= 0.70, dominant class fraction >= 0.55, non-flat fraction >= 0.20",
            "active_null_gate": "real class agreement beats active null by >= 0.05 and dominant fraction is not worse",
        },
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_region_class": _by_key(rows, "region_class"),
        "by_source_family": _by_key(rows, "source_family"),
        "by_envelope": _by_key(rows, "envelope"),
        "real_neutral_class_counts": _class_counts(rows, "real"),
        "active_null_neutral_class_counts": _class_counts(rows, "active_null"),
        "rows": rows,
    }
    payload["verdict"] = _verdict(rows)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step29_l2_neutral_class_feasibility.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
