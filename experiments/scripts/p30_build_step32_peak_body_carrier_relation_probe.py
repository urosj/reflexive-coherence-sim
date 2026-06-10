#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_analyze_step5_c_distribution import _centroid, _distance  # noqa: E402
from p30_build_step28_e4_replay_evolution_audit import _load_c_final, _row_stage_field_dumps  # noqa: E402
from p30_build_step31_coherence_carrier_census import (  # noqa: E402
    _carrier_label,
    _components,
    _jaccard,
    _lineage_score,
    _mean_finite,
    _overlap_fraction,
    _region_masks,
    _top_mask,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402


DEFAULT_STEP27_MANIFEST = (
    ROOT / "outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step32-peak-body-carrier-relation-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step32_peak_body_carrier_relation_probe_v1.json"
DEFAULT_LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
TARGET_REGION = "east_organelle_pressure_baffle"
ACTIVE_NULL_REGIONS = ["west_organelle_pressure_baffle", "south_organelle_pressure_baffle"]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 32 peak/body carrier relation probe from Step 27 replay fields.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step27-manifest", type=Path, default=DEFAULT_STEP27_MANIFEST)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--min-component-area", type=int, default=3)
    return parser.parse_args()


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
    return {
        "component_id": component_id,
        "area": area,
        "mass": mass,
        "mean_C": float(np.nanmean(arr[comp])) if area else float("nan"),
        "centroid_xy": _centroid(arr, comp),
        "label": _carrier_label(comp, target_region, active_null_regions, masks),
        "region_overlaps": {region_id: _overlap_fraction(comp, mask) for region_id, mask in masks.items()},
    }


def _largest_by_mass(metrics: list[dict[str, Any]]) -> int | None:
    if not metrics:
        return None
    return max(range(len(metrics)), key=lambda idx: float(metrics[idx]["mass"]))


def _body_for_peak(peak: np.ndarray, bodies: list[np.ndarray]) -> int | None:
    if not bodies:
        return None
    peak_area = int(np.sum(peak))
    if peak_area == 0:
        return None
    return max(range(len(bodies)), key=lambda idx: int(np.sum(peak & bodies[idx])))


def _stage_relation(
    arr: np.ndarray,
    target_region: str,
    active_null_regions: list[str],
    masks: dict[str, np.ndarray],
    min_component_area: int,
    stage: str,
) -> dict[str, Any]:
    peak_components = _components(_top_mask(arr, 0.01), min_component_area)
    body_components = _components(_top_mask(arr, 0.05), min_component_area)
    peak_metrics = [
        _component_metrics(arr, comp, f"{stage}_peak_c{idx:03d}", target_region, active_null_regions, masks)
        for idx, comp in enumerate(peak_components)
    ]
    body_metrics = [
        _component_metrics(arr, comp, f"{stage}_body_c{idx:03d}", target_region, active_null_regions, masks)
        for idx, comp in enumerate(body_components)
    ]
    peak_idx = _largest_by_mass(peak_metrics)
    if peak_idx is None:
        return {"stage": stage, "relation_available": False}
    body_idx = _body_for_peak(peak_components[peak_idx], body_components)
    if body_idx is None:
        return {"stage": stage, "relation_available": False}
    peak = peak_components[peak_idx]
    body = body_components[body_idx]
    peak_area = int(np.sum(peak))
    body_area = int(np.sum(body))
    peak_mass = float(peak_metrics[peak_idx]["mass"])
    body_mass = float(body_metrics[body_idx]["mass"])
    peak_body_area_fraction = float(np.sum(peak & body) / peak_area) if peak_area else float("nan")
    return {
        "stage": stage,
        "relation_available": True,
        "peak": peak_metrics[peak_idx],
        "body": body_metrics[body_idx],
        "peak_body_area_fraction": peak_body_area_fraction,
        "peak_area_fraction_of_body": peak_area / body_area if body_area else float("nan"),
        "peak_mass_fraction_of_body": peak_mass / body_mass if abs(body_mass) > 1.0e-12 else float("nan"),
        "peak_body_centroid_distance_px": _distance(
            peak_metrics[peak_idx]["centroid_xy"], body_metrics[body_idx]["centroid_xy"]
        ),
        "_peak_mask": peak,
        "_body_mask": body,
    }


def _relation_class(p0: dict[str, Any], p1: dict[str, Any]) -> str:
    if not p0.get("relation_available") or not p1.get("relation_available"):
        return "relation_unavailable"
    peak_label = str(p0["peak"]["label"])
    body_label = str(p0["body"]["label"])
    p1_peak_label = str(p1["peak"]["label"])
    p1_body_label = str(p1["body"]["label"])
    if peak_label == "authored_target_carrier" and body_label == "background_or_unmapped_carrier":
        if p1_peak_label == "authored_target_carrier" and p1_body_label == "background_or_unmapped_carrier":
            return "persistent_target_peak_on_background_body"
        return "target_peak_on_background_body_stage_changed"
    if peak_label == "authored_target_carrier" and body_label == "authored_target_carrier":
        return "target_peak_on_target_body"
    if body_label == "background_or_unmapped_carrier":
        return "non_target_peak_on_background_body"
    return "other_peak_body_relation"


def _lineage(p0_relation: dict[str, Any], p1_relation: dict[str, Any], key: str) -> dict[str, Any]:
    if not p0_relation.get("relation_available") or not p1_relation.get("relation_available"):
        return {"available": False}
    comp0 = p0_relation[f"_{key}_mask"]
    comp1 = p1_relation[f"_{key}_mask"]
    m0 = p0_relation[key]
    m1 = p1_relation[key]
    j = _jaccard(comp0, comp1)
    shift = _distance(m0["centroid_xy"], m1["centroid_xy"])
    mass0 = float(m0["mass"])
    mass1 = float(m1["mass"])
    ratio = mass1 / mass0 if abs(mass0) > 1.0e-12 else float("nan")
    score = _lineage_score(j, ratio, shift)
    return {
        "available": True,
        "jaccard": j,
        "centroid_shift_px": shift,
        "mass_ratio_p1_over_p0": ratio,
        "lineage_score": score,
        "stable": bool(j >= 0.20 and shift <= 16.0 and ratio >= 0.05),
    }


def _public_relation(relation: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in relation.items() if not k.startswith("_")}


def _analyze_row(
    row: dict[str, Any],
    landscape: Path,
    target_region: str,
    active_null_regions: list[str],
    min_component_area: int,
) -> dict[str, Any]:
    dumps = _row_stage_field_dumps(row)
    p0 = _load_c_final(dumps["P_at_S0"])
    p1 = _load_c_final(dumps["P_at_S1"])
    masks = _region_masks(landscape, p0.shape, target_region, active_null_regions)
    p0_relation = _stage_relation(p0, target_region, active_null_regions, masks, min_component_area, "p0")
    p1_relation = _stage_relation(p1, target_region, active_null_regions, masks, min_component_area, "p1")
    peak_lineage = _lineage(p0_relation, p1_relation, "peak")
    body_lineage = _lineage(p0_relation, p1_relation, "body")
    relation_class = _relation_class(p0_relation, p1_relation)
    peak_body_coupled = (
        p0_relation.get("relation_available")
        and p1_relation.get("relation_available")
        and float(p0_relation["peak_body_area_fraction"]) >= 0.95
        and float(p1_relation["peak_body_area_fraction"]) >= 0.95
        and bool(peak_lineage.get("stable"))
        and bool(body_lineage.get("stable"))
    )
    return {
        "row_id": row["row_id"],
        "seed": int(row["seed"]),
        "pulse_fraction_under_test": float(row.get("pulse_fraction_under_test", row.get("pulse_fraction", 0.0))),
        "profile_under_test": row.get("profile_under_test"),
        "p0_relation": _public_relation(p0_relation),
        "p1_relation": _public_relation(p1_relation),
        "peak_lineage": peak_lineage,
        "body_lineage": body_lineage,
        "relation_class": relation_class,
        "peak_body_coupled": bool(peak_body_coupled),
    }


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    class_counts = dict(Counter(str(row["relation_class"]) for row in rows))
    return {
        "row_count": len(rows),
        "relation_class_counts": class_counts,
        "peak_body_coupled_count": sum(1 for row in rows if row["peak_body_coupled"]),
        "peak_stable_count": sum(1 for row in rows if row["peak_lineage"].get("stable")),
        "body_stable_count": sum(1 for row in rows if row["body_lineage"].get("stable")),
        "mean_peak_lineage_score": _mean_finite([
            float(row["peak_lineage"]["lineage_score"]) for row in rows if row["peak_lineage"].get("available")
        ]),
        "mean_body_lineage_score": _mean_finite([
            float(row["body_lineage"]["lineage_score"]) for row in rows if row["body_lineage"].get("available")
        ]),
        "mean_p0_peak_mass_fraction_of_body": _mean_finite([
            float(row["p0_relation"]["peak_mass_fraction_of_body"])
            for row in rows
            if row["p0_relation"].get("relation_available")
        ]),
        "mean_p1_peak_mass_fraction_of_body": _mean_finite([
            float(row["p1_relation"]["peak_mass_fraction_of_body"])
            for row in rows
            if row["p1_relation"].get("relation_available")
        ]),
    }


def _summarize(rows: list[dict[str, Any]], source_manifest: Path) -> dict[str, Any]:
    row_count = len(rows)
    group = _group(rows)
    relation_counts = Counter(str(row["relation_class"]) for row in rows)
    persistent_split = int(relation_counts.get("persistent_target_peak_on_background_body", 0))
    coupled = int(group["peak_body_coupled_count"])
    if persistent_split >= int(np.ceil(0.75 * row_count)) and coupled >= int(np.ceil(0.75 * row_count)):
        verdict = "peak_body_carrier_relation_confirmed_non_promoting"
    elif persistent_split >= int(np.ceil(0.50 * row_count)):
        verdict = "peak_body_relation_present_but_coupling_partial"
    else:
        verdict = "peak_body_relation_not_stable_enough"
    by_pulse: dict[str, Any] = {}
    for pulse in sorted({float(row["pulse_fraction_under_test"]) for row in rows}):
        by_pulse[f"{pulse:.6g}"] = _group([row for row in rows if float(row["pulse_fraction_under_test"]) == pulse])
    return {
        "schema_name": "P30Step32PeakBodyCarrierRelationProbe",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(source_manifest),
        "rows": rows,
        "gate": {
            **group,
            "persistent_target_peak_on_background_body_count": persistent_split,
            "persistent_target_peak_on_background_body_fraction": persistent_split / row_count if row_count else 0.0,
            "peak_body_coupled_fraction": coupled / row_count if row_count else 0.0,
        },
        "by_pulse_fraction": by_pulse,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "peak_body_relation_probe_only": True,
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
    summary_json = out_root / "p30_step32_peak_body_carrier_relation_probe_summary.json"
    summary_md = out_root / "p30_step32_peak_body_carrier_relation_probe_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    gate = summary["gate"]
    lines = [
        "# P30 Step 32 - Peak-Body Carrier Relation Probe",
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
        "Step 31 found a split object: top-1 target peak, top-5 background/unmapped body.",
        "Step 32 tests whether this is a coupled peak-body carrier relation or a threshold artifact.",
        "```",
        "",
        "## Gate Summary",
        "",
        "```text",
        f"rows: {gate['row_count']}",
        f"relation class counts: {gate['relation_class_counts']}",
        f"persistent target-peak/background-body rows: {gate['persistent_target_peak_on_background_body_count']} / {gate['row_count']}",
        f"peak-body coupled rows: {gate['peak_body_coupled_count']} / {gate['row_count']}",
        f"peak stable rows: {gate['peak_stable_count']} / {gate['row_count']}",
        f"body stable rows: {gate['body_stable_count']} / {gate['row_count']}",
        f"mean peak lineage score: {_fmt(gate['mean_peak_lineage_score'])}",
        f"mean body lineage score: {_fmt(gate['mean_body_lineage_score'])}",
        f"mean P0 peak mass fraction of body: {_fmt(gate['mean_p0_peak_mass_fraction_of_body'])}",
        f"mean P1 peak mass fraction of body: {_fmt(gate['mean_p1_peak_mass_fraction_of_body'])}",
        "```",
        "",
        "## Pulse Summary",
        "",
        "| pulse | rows | persistent split | coupled | peak stable | body stable | peak score | body score |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for pulse, item in summary["by_pulse_fraction"].items():
        lines.append(
            f"| {pulse} | {item['row_count']} | "
            f"{item['relation_class_counts'].get('persistent_target_peak_on_background_body', 0)} | "
            f"{item['peak_body_coupled_count']} | {item['peak_stable_count']} | {item['body_stable_count']} | "
            f"{_fmt(item['mean_peak_lineage_score'])} | {_fmt(item['mean_body_lineage_score'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Step 32 is still carrier ecology, not P29 evidence.",
            "A confirmed peak-body relation would mean future perturbations should target the carrier relation rather than only the authored mask.",
            "A partial relation means the peak/body split is real but not stable enough to carry future aftereffect claims without more object selection.",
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
    rows = [
        _analyze_row(row, landscape, args.target_region, list(args.active_null_regions), int(args.min_component_area))
        for row in manifest.get("runs", [])
        if row.get("status") == "pass"
    ]
    _write(out_root, _summarize(rows, manifest_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
