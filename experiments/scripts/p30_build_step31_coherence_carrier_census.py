#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, defaultdict, deque
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_build_step1g_operating_map import _mean_bool_downsample  # noqa: E402
from p30_build_step28_e4_replay_evolution_audit import _load_c_final, _row_stage_field_dumps  # noqa: E402
from p30_analyze_step5_c_distribution import _centroid, _distance  # noqa: E402
from p30_run_step1b_background_coherence import _region_mask  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402


DEFAULT_STEP27_MANIFEST = (
    ROOT / "outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step31-coherence-carrier-census-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step31_coherence_carrier_census_v1.json"
DEFAULT_LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
TARGET_REGION = "east_organelle_pressure_baffle"
ACTIVE_NULL_REGIONS = ["west_organelle_pressure_baffle", "south_organelle_pressure_baffle"]
TOP_FRACTIONS = [0.01, 0.05]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 31 full-grid coherence carrier census from Step 27 replay fields.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step27-manifest", type=Path, default=DEFAULT_STEP27_MANIFEST)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--top-fractions", nargs="+", type=float, default=TOP_FRACTIONS)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    return parser.parse_args()


def _top_mask(arr: np.ndarray, fraction: float) -> np.ndarray:
    vals = np.asarray(arr, dtype=np.float64)
    finite = vals[np.isfinite(vals)]
    out = np.zeros_like(vals, dtype=bool)
    if finite.size == 0:
        return out
    count = max(1, int(round(finite.size * fraction)))
    threshold = float(np.partition(finite, finite.size - count)[-count])
    out[np.isfinite(vals) & (vals >= threshold)] = True
    return out


def _components(mask: np.ndarray, min_area: int = 3) -> list[np.ndarray]:
    mask = np.asarray(mask, dtype=bool)
    visited = np.zeros_like(mask, dtype=bool)
    comps: list[np.ndarray] = []
    h, w = mask.shape
    for y in range(h):
        for x in range(w):
            if visited[y, x] or not mask[y, x]:
                continue
            q: deque[tuple[int, int]] = deque([(y, x)])
            visited[y, x] = True
            coords: list[tuple[int, int]] = []
            while q:
                cy, cx = q.popleft()
                coords.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        ny = cy + dy
                        nx = cx + dx
                        if ny < 0 or nx < 0 or ny >= h or nx >= w:
                            continue
                        if visited[ny, nx] or not mask[ny, nx]:
                            continue
                        visited[ny, nx] = True
                        q.append((ny, nx))
            if len(coords) < min_area:
                continue
            comp = np.zeros_like(mask, dtype=bool)
            yy, xx = zip(*coords)
            comp[np.asarray(yy), np.asarray(xx)] = True
            comps.append(comp)
    return comps


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    if union == 0:
        return float("nan")
    return float(np.sum(a & b) / union)


def _overlap_fraction(comp: np.ndarray, region: np.ndarray) -> float:
    area = int(np.sum(comp))
    if area == 0:
        return float("nan")
    return float(np.sum(comp & region) / area)


def _region_masks(landscape: Path, shape: tuple[int, int], target_region: str, active_null_regions: list[str]) -> dict[str, np.ndarray]:
    masks: dict[str, np.ndarray] = {}
    for region_id in [target_region, *active_null_regions]:
        native, _meta = _region_mask(landscape_path=landscape, region_id=region_id, ny=512, nx=512)
        masks[region_id] = _mean_bool_downsample(native, shape)
    return masks


def _carrier_label(comp: np.ndarray, target_region: str, active_null_regions: list[str], masks: dict[str, np.ndarray]) -> str:
    overlaps = {region_id: _overlap_fraction(comp, mask) for region_id, mask in masks.items()}
    best_region = max(overlaps, key=lambda region_id: overlaps[region_id])
    best_overlap = float(overlaps[best_region])
    if best_overlap < 0.10:
        return "background_or_unmapped_carrier"
    if best_region == target_region:
        return "authored_target_carrier"
    if best_region in active_null_regions:
        return f"active_null_carrier::{best_region}"
    return f"other_region_carrier::{best_region}"


def _component_metrics(
    arr: np.ndarray,
    comp: np.ndarray,
    component_id: str,
    target_region: str,
    active_null_regions: list[str],
    masks: dict[str, np.ndarray],
) -> dict[str, Any]:
    area = int(np.sum(comp))
    mass = float(np.nansum(arr[comp]))
    mean = float(np.nanmean(arr[comp])) if area else float("nan")
    centroid = _centroid(arr, comp)
    overlaps = {region_id: _overlap_fraction(comp, mask) for region_id, mask in masks.items()}
    return {
        "component_id": component_id,
        "area": area,
        "mass": mass,
        "mean_C": mean,
        "centroid_xy": centroid,
        "label": _carrier_label(comp, target_region, active_null_regions, masks),
        "region_overlaps": overlaps,
    }


def _lineage_score(jaccard: float, mass_ratio: float, centroid_shift: float) -> float:
    if not np.isfinite(jaccard):
        jaccard = 0.0
    if not np.isfinite(mass_ratio):
        mass_ratio = 0.0
    if not np.isfinite(centroid_shift):
        centroid_shift = 1.0e6
    mass_score = min(max(mass_ratio, 0.0), 1.5) / 1.5
    shift_score = 1.0 / (1.0 + max(0.0, centroid_shift) / 12.0)
    return float(0.55 * jaccard + 0.25 * mass_score + 0.20 * shift_score)


def _track_components(
    p0: np.ndarray,
    p1: np.ndarray,
    p0_components: list[np.ndarray],
    p1_components: list[np.ndarray],
    p0_metrics: list[dict[str, Any]],
    p1_metrics: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    lineages: list[dict[str, Any]] = []
    for idx0, comp0 in enumerate(p0_components):
        best: dict[str, Any] | None = None
        for idx1, comp1 in enumerate(p1_components):
            j = _jaccard(comp0, comp1)
            shift = _distance(p0_metrics[idx0]["centroid_xy"], p1_metrics[idx1]["centroid_xy"])
            mass0 = float(p0_metrics[idx0]["mass"])
            mass1 = float(p1_metrics[idx1]["mass"])
            mass_ratio = mass1 / mass0 if abs(mass0) > 1.0e-12 else float("nan")
            score = _lineage_score(j, mass_ratio, shift)
            candidate = {
                "p0_component_id": p0_metrics[idx0]["component_id"],
                "p1_component_id": p1_metrics[idx1]["component_id"],
                "p0_label": p0_metrics[idx0]["label"],
                "p1_label": p1_metrics[idx1]["label"],
                "jaccard": j,
                "centroid_shift_px": shift,
                "mass_ratio_p1_over_p0": mass_ratio,
                "lineage_score": score,
                "stable_lineage": bool(j >= 0.20 and shift <= 16.0 and mass_ratio >= 0.10),
            }
            if best is None or score > float(best["lineage_score"]):
                best = candidate
        if best is not None:
            lineages.append(best)
    return lineages


def _analyze_row(
    row: dict[str, Any],
    landscape: Path,
    target_region: str,
    active_null_regions: list[str],
    top_fraction: float,
    min_component_area: int,
) -> dict[str, Any]:
    dumps = _row_stage_field_dumps(row)
    p0 = _load_c_final(dumps["P_at_S0"])
    p1 = _load_c_final(dumps["P_at_S1"])
    masks = _region_masks(landscape, p0.shape, target_region, active_null_regions)
    p0_components = _components(_top_mask(p0, top_fraction), min_component_area)
    p1_components = _components(_top_mask(p1, top_fraction), min_component_area)
    p0_metrics = [
        _component_metrics(p0, comp, f"p0_c{idx:03d}", target_region, active_null_regions, masks)
        for idx, comp in enumerate(p0_components)
    ]
    p1_metrics = [
        _component_metrics(p1, comp, f"p1_c{idx:03d}", target_region, active_null_regions, masks)
        for idx, comp in enumerate(p1_components)
    ]
    lineages = _track_components(p0, p1, p0_components, p1_components, p0_metrics, p1_metrics)
    stable = [item for item in lineages if item["stable_lineage"]]
    top_lineage = max(lineages, key=lambda item: float(item["lineage_score"])) if lineages else None
    return {
        "row_id": row["row_id"],
        "seed": int(row["seed"]),
        "pulse_fraction_under_test": float(row.get("pulse_fraction_under_test", row.get("pulse_fraction", 0.0))),
        "profile_under_test": row.get("profile_under_test"),
        "top_fraction": top_fraction,
        "p0_component_count": len(p0_components),
        "p1_component_count": len(p1_components),
        "stable_lineage_count": len(stable),
        "p0_label_counts": dict(Counter(item["label"] for item in p0_metrics)),
        "p1_label_counts": dict(Counter(item["label"] for item in p1_metrics)),
        "stable_lineage_label_counts": dict(Counter(item["p0_label"] for item in stable)),
        "top_lineage": top_lineage,
        "top_p0_components": sorted(p0_metrics, key=lambda item: float(item["mass"]), reverse=True)[:5],
        "top_p1_components": sorted(p1_metrics, key=lambda item: float(item["mass"]), reverse=True)[:5],
        "lineages": sorted(lineages, key=lambda item: float(item["lineage_score"]), reverse=True)[:10],
    }


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _merge_counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    counts: Counter[str] = Counter()
    for row in rows:
        counts.update({str(k): int(v) for k, v in row.get(key, {}).items()})
    return dict(counts)


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    top_labels = Counter()
    for row in rows:
        top = row.get("top_lineage")
        if top:
            top_labels[str(top["p0_label"])] += 1
    target_top = int(top_labels.get("authored_target_carrier", 0))
    active_top = sum(count for label, count in top_labels.items() if label.startswith("active_null_carrier::"))
    background_top = int(top_labels.get("background_or_unmapped_carrier", 0))
    return {
        "row_count": len(rows),
        "mean_p0_component_count": _mean_finite([float(row["p0_component_count"]) for row in rows]),
        "mean_p1_component_count": _mean_finite([float(row["p1_component_count"]) for row in rows]),
        "mean_stable_lineage_count": _mean_finite([float(row["stable_lineage_count"]) for row in rows]),
        "top_lineage_label_counts": dict(top_labels),
        "target_top_lineage_count": target_top,
        "active_null_top_lineage_count": active_top,
        "background_top_lineage_count": background_top,
        "p0_label_counts": _merge_counts(rows, "p0_label_counts"),
        "p1_label_counts": _merge_counts(rows, "p1_label_counts"),
        "stable_lineage_label_counts": _merge_counts(rows, "stable_lineage_label_counts"),
        "mean_top_lineage_score": _mean_finite([
            float(row["top_lineage"]["lineage_score"]) for row in rows if row.get("top_lineage")
        ]),
    }


def _summarize(rows: list[dict[str, Any]], source_manifest: Path, top_fractions: list[float]) -> dict[str, Any]:
    by_fraction: dict[str, Any] = {}
    all_groups: list[dict[str, Any]] = []
    for fraction in sorted(set(float(item) for item in top_fractions)):
        sub = [row for row in rows if float(row["top_fraction"]) == fraction]
        by_pulse: dict[str, Any] = {}
        for pulse in sorted({float(row["pulse_fraction_under_test"]) for row in sub}):
            by_pulse[f"{pulse:.6g}"] = _group([row for row in sub if float(row["pulse_fraction_under_test"]) == pulse])
        group = _group(sub)
        group["by_pulse_fraction"] = by_pulse
        by_fraction[f"{fraction:.6g}"] = group
        all_groups.append(group)

    target_top = sum(int(group["target_top_lineage_count"]) for group in all_groups)
    active_top = sum(int(group["active_null_top_lineage_count"]) for group in all_groups)
    background_top = sum(int(group["background_top_lineage_count"]) for group in all_groups)
    row_total = sum(int(group["row_count"]) for group in all_groups)
    top1 = by_fraction.get("0.01", {})
    top5 = by_fraction.get("0.05", {})
    top1_target_fraction = (
        float(top1.get("target_top_lineage_count", 0)) / float(top1.get("row_count", 1))
        if top1.get("row_count")
        else 0.0
    )
    top5_background_fraction = (
        float(top5.get("background_top_lineage_count", 0)) / float(top5.get("row_count", 1))
        if top5.get("row_count")
        else 0.0
    )
    if top1_target_fraction >= 0.75 and top5_background_fraction >= 0.75:
        verdict = "sharp_target_peak_broad_background_carrier_split"
    elif target_top >= int(np.ceil(0.50 * row_total)) and target_top > active_top:
        verdict = "target_carrier_candidate_detected_non_promoting"
    elif active_top > target_top:
        verdict = "active_null_or_background_carriers_dominate"
    else:
        verdict = "no_clear_endogenous_carrier_candidate"
    return {
        "schema_name": "P30Step31CoherenceCarrierCensus",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(source_manifest),
        "rows": rows,
        "by_top_fraction": by_fraction,
        "gate": {
            "analyzed_row_entries": row_total,
            "top_lineage_target_count": target_top,
            "top_lineage_active_null_count": active_top,
            "top_lineage_background_count": background_top,
            "top_lineage_target_fraction": target_top / row_total if row_total else 0.0,
            "top_lineage_active_null_fraction": active_top / row_total if row_total else 0.0,
            "top_lineage_background_fraction": background_top / row_total if row_total else 0.0,
            "top1_target_fraction": top1_target_fraction,
            "top5_background_fraction": top5_background_fraction,
        },
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "carrier_census_only": True,
            "no_new_simulation": True,
            "no_p29_G_rung_evidence": True,
            "no_candidate_learning_claim": True,
            "no_landscape_readiness_claim": True,
            "C_initialized_replay_only": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step31_coherence_carrier_census_summary.json"
    summary_md = out_root / "p30_step31_coherence_carrier_census_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    gate = summary["gate"]
    lines = [
        "# P30 Step 31 - Coherence Carrier Census and Lineage Tracking",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Why This Step Exists",
        "",
        "```text",
        "Step 30 showed that the chosen target evolved pocket was not active-null competitive.",
        "Step 31 stops assuming authored regions are the objects and instead detects endogenous high-C carriers across the full grid.",
        "The question is where the PDE itself preserves coherence carriers from P@S0 to P@S1.",
        "```",
        "",
        "## Gate Summary",
        "",
        "```text",
        f"analyzed row entries: {gate['analyzed_row_entries']}",
        f"top lineage target count: {gate['top_lineage_target_count']}",
        f"top lineage active-null count: {gate['top_lineage_active_null_count']}",
        f"top lineage background/unmapped count: {gate['top_lineage_background_count']}",
        f"top lineage target fraction: {_fmt(gate['top_lineage_target_fraction'])}",
        f"top lineage active-null fraction: {_fmt(gate['top_lineage_active_null_fraction'])}",
        f"top lineage background/unmapped fraction: {_fmt(gate['top_lineage_background_fraction'])}",
        f"top-1 target fraction: {_fmt(gate['top1_target_fraction'])}",
        f"top-5 background/unmapped fraction: {_fmt(gate['top5_background_fraction'])}",
        "```",
        "",
        "## Threshold Summary",
        "",
        "| top fraction | rows | mean P0 comps | mean P1 comps | mean stable lineages | target top | active-null top | background top | mean top score |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for fraction, item in summary["by_top_fraction"].items():
        lines.append(
            f"| {fraction} | {item['row_count']} | {_fmt(item['mean_p0_component_count'])} | "
            f"{_fmt(item['mean_p1_component_count'])} | {_fmt(item['mean_stable_lineage_count'])} | "
            f"{item['target_top_lineage_count']} | {item['active_null_top_lineage_count']} | "
            f"{item['background_top_lineage_count']} | "
            f"{_fmt(item['mean_top_lineage_score'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Step 31 is a carrier-ecology census, not a new stimulation experiment.",
            "A positive target result would mean the target region contains the dominant endogenous carrier often enough to justify a future P29 retry.",
            "An active-null/background result means the field is preserving carriers elsewhere, so the next work should search carrier formation rules rather than pulse the authored mask again.",
            "The split verdict means the target region often contains the sharp top-1% carrier peak, while the broader top-5% carrier support is usually background/unmapped.",
            "This suggests the current object is a peak-on-carrier relation, not a self-contained same-mask carrier.",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "No P29 G-rung evidence.",
            "No candidate geometric learning claim.",
            "No landscape-readiness claim.",
            "No same-authored-mask persistence claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    manifest_path = ROOT / args.step27_manifest if not args.step27_manifest.is_absolute() else args.step27_manifest
    landscape = ROOT / args.landscape if not args.landscape.is_absolute() else args.landscape
    out_root = ROOT / args.out_root if not args.out_root.is_absolute() else args.out_root
    manifest = _load_json(manifest_path)
    rows = []
    for row in manifest.get("runs", []):
        if row.get("status") != "pass":
            continue
        for fraction in args.top_fractions:
            rows.append(
                _analyze_row(
                    row=row,
                    landscape=landscape,
                    target_region=args.target_region,
                    active_null_regions=list(args.active_null_regions),
                    top_fraction=float(fraction),
                    min_component_area=int(args.min_component_area),
                )
            )
    _write(out_root, _summarize(rows, manifest_path, list(args.top_fractions)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
