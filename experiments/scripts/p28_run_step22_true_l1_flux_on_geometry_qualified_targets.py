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

from p28_compute_flux_curvature_experience import _build_masks, _load_json, _step_aligned_arrays  # noqa: E402
from p28_probe_step19_targeted_organelle_baffle_l1_bridge import _local_null_mask  # noqa: E402
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries, _tensor_fields  # noqa: E402
from p28_search_step21_hessian_stable_geometry import (  # noqa: E402
    _extend_step20_entries,
    _hessian_fields,
    _source_context,
)


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_STEP20_SUMMARY = ROOT / "experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json"
DEFAULT_STEP21_SUMMARY = ROOT / "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step22-true-l1-flux-on-geometry-qualified-targets-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
PRIMARY_REGION_IDS = {
    "east_organelle_pressure_baffle",
    "east_organelle_internal_damping_pocket",
    "east_organelle_moderate_membrane",
}
PRIMARY_SOURCE_FAMILIES = {
    "p26h_stage_b_envelope_replicate::cell_3_stable_withtransit",
    "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 22 true-L1 flux test on Step-21 geometry-qualified targets.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--step20-summary", default=str(DEFAULT_STEP20_SUMMARY))
    parser.add_argument("--step21-summary", default=str(DEFAULT_STEP21_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--include-step20-512", action="store_true", default=True)
    parser.add_argument("--all-step21-qualified", action="store_true", help="Disable the primary Step-22 scope filter.")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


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


def _per_step_weighted(values: np.ndarray, weights: np.ndarray) -> list[float | None]:
    out: list[float | None] = []
    for idx in range(values.shape[0]):
        total = float(np.sum(weights[idx]))
        out.append(float(np.sum(values[idx] * weights[idx]) / total) if total > 0.0 else None)
    return out


def _geometry_and_flux_row(
    entry: dict[str, Any],
    region: dict[str, Any],
    *,
    jx: np.ndarray,
    jy: np.ndarray,
    tensor: dict[str, np.ndarray],
    h1: dict[str, np.ndarray],
    h2: dict[str, np.ndarray],
    h4: dict[str, np.ndarray],
    mask2: np.ndarray,
    null: bool,
    null_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    mask = mask2[None, :, :].astype(bool)
    h12 = np.abs(h1["vx"] * h2["vx"] + h1["vy"] * h2["vy"])
    h24 = np.abs(h2["vx"] * h4["vx"] + h2["vy"] * h4["vy"])
    h14 = np.abs(h1["vx"] * h4["vx"] + h1["vy"] * h4["vy"])
    hessian_stability_adjacent = np.minimum(h12, h24)
    tensor_hessian = np.abs(tensor["vx"] * h2["vx"] + tensor["vy"] * h2["vy"])
    geometry_gate = (
        mask
        & (tensor["direction_stability_adjacent"] >= 0.85)
        & (tensor["anisotropy_confidence"] >= 0.10)
        & h1["eligible"]
        & h2["eligible"]
        & h4["eligible"]
    )
    geometry_weight = np.where(
        geometry_gate,
        h2["strength"] * h2["anisotropy"] * tensor["anisotropy_confidence"],
        0.0,
    )
    jmag = np.sqrt(jx * jx + jy * jy)
    flux_weight = geometry_weight * jmag
    flux_hessian = ((jx * h2["vx"] + jy * h2["vy"]) ** 2) / (jmag * jmag + 1e-12)
    flux_tensor = ((jx * tensor["vx"] + jy * tensor["vy"]) ** 2) / (jmag * jmag + 1e-12)

    mask_area = float(np.sum(mask2))
    eligible_fraction = float(np.sum(geometry_gate) / (mask_area * h2["strength"].shape[0])) if mask_area > 0 else 0.0
    hessian_stability = _weighted_mean(hessian_stability_adjacent, geometry_weight)
    hessian_long_stability = _weighted_mean(h14, geometry_weight)
    hessian_anisotropy = _weighted_mean(h2["anisotropy"], geometry_weight)
    tensor_stability = _weighted_mean(tensor["direction_stability_adjacent"], geometry_weight)
    tensor_hessian_alignment = _weighted_mean(tensor_hessian, geometry_weight)
    geometry_status = (
        eligible_fraction >= 0.05
        and hessian_stability >= 0.85
        and hessian_anisotropy >= 0.30
        and tensor_stability >= 0.85
        and tensor_hessian_alignment >= 0.75
    )

    flux_hessian_steps = _per_step_weighted(flux_hessian, flux_weight)
    flux_tensor_steps = _per_step_weighted(flux_tensor, flux_weight)
    row = {
        "entry_id": entry["entry_id"],
        "source": entry["source"],
        "group_id": entry["group_id"],
        "run_id": entry["run_id"],
        "lane_id": entry.get("lane_id"),
        "seed": entry.get("seed"),
        "grid_label": entry["grid_label"],
        "field_dump_ref": entry["field_dump_ref"],
        "landscape_ref": entry["landscape_ref"],
        "region_id": region["region_id"],
        "region_class": region["region_class"],
        "null": null,
        "mask_area_pixels": mask_area,
        "geometry_eligible_fraction": eligible_fraction,
        "hessian_direction_stability_adjacent": hessian_stability,
        "hessian_direction_stability_long": hessian_long_stability,
        "hessian_anisotropy_mean": hessian_anisotropy,
        "tensor_direction_stability_mean": tensor_stability,
        "tensor_hessian_direction_alignment": tensor_hessian_alignment,
        "geometry_status": "pass" if geometry_status else "fail",
        "flux_hessian_alignment": _weighted_mean(flux_hessian, flux_weight),
        "flux_tensor_alignment": _weighted_mean(flux_tensor, flux_weight),
        "flux_hessian_step_values": flux_hessian_steps,
        "flux_tensor_step_values": flux_tensor_steps,
        "flux_weight_sum": float(np.sum(flux_weight)),
        "claim_boundary": "regional_true_l1_direction_only_no_curvature_class",
    }
    row.update(_source_context(entry))
    if null_meta:
        row["local_null_metadata"] = null_meta
    return row


def _run_entry(entry: dict[str, Any], *, primary_scope: bool) -> list[dict[str, Any]]:
    if primary_scope and _source_context(entry)["source_family"] not in PRIMARY_SOURCE_FAMILIES:
        return []
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, gx, gy, c, _steps = _step_aligned_arrays(npz)
    tensor = _tensor_fields(gx, gy)
    h1 = _hessian_fields(c, 1)
    h2 = _hessian_fields(c, 2)
    h4 = _hessian_fields(c, 4)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(c.shape[1]), int(c.shape[2]))
    rows = []
    for region in regions:
        if region["region_id"] == "whole_field":
            continue
        if primary_scope and region["region_id"] not in PRIMARY_REGION_IDS:
            continue
        rows.append(
            _geometry_and_flux_row(
                entry,
                region,
                jx=jx,
                jy=jy,
                tensor=tensor,
                h1=h1,
                h2=h2,
                h4=h4,
                mask2=region["mask"],
                null=False,
            )
        )
        local_mask, local_meta = _local_null_mask(region, regions)
        rows.append(
            _geometry_and_flux_row(
                entry,
                region,
                jx=jx,
                jy=jy,
                tensor=tensor,
                h1=h1,
                h2=h2,
                h4=h4,
                mask2=local_mask,
                null=True,
                null_meta=local_meta,
            )
        )
    return rows


def _pair_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_key: dict[tuple[str, str], dict[bool, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        by_key[(row["entry_id"], row["region_id"])][bool(row["null"])] = row
    pairs = []
    for (entry_id, region_id), pair in by_key.items():
        if False not in pair or True not in pair:
            continue
        real = pair[False]
        null = pair[True]
        hessian_stability_delta = real["hessian_direction_stability_adjacent"] - null["hessian_direction_stability_adjacent"]
        tensor_hessian_delta = real["tensor_hessian_direction_alignment"] - null["tensor_hessian_direction_alignment"]
        hessian_anisotropy_delta = real["hessian_anisotropy_mean"] - null["hessian_anisotropy_mean"]
        geometry_qualified = (
            real["geometry_status"] == "pass"
            and hessian_stability_delta >= 0.05
            and tensor_hessian_delta >= 0.05
            and hessian_anisotropy_delta >= -0.05
        )
        flux_hessian_delta = real["flux_hessian_alignment"] - null["flux_hessian_alignment"]
        real_steps = real["flux_hessian_step_values"]
        null_steps = null["flux_hessian_step_values"]
        paired_step_deltas = [
            float(r - n)
            for r, n in zip(real_steps, null_steps, strict=False)
            if r is not None and n is not None and math.isfinite(float(r)) and math.isfinite(float(n))
        ]
        persistence_margin_005 = (
            sum(1 for delta in paired_step_deltas if delta >= 0.05) / len(paired_step_deltas) if paired_step_deltas else None
        )
        item = {
            "entry_id": entry_id,
            "group_id": real["group_id"],
            "source_family": real["source_family"],
            "envelope": real["envelope"],
            "cell_family": real["cell_family"],
            "run_id": real["run_id"],
            "grid_label": real["grid_label"],
            "region_id": region_id,
            "region_class": real["region_class"],
            "geometry_qualification": {
                "qualification_source": "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json",
                "step21_region_id": region_id,
                "hessian_stability_pass": real["geometry_status"] == "pass",
                "real_beats_local_null_geometry": geometry_qualified,
                "hessian_stability_delta": hessian_stability_delta,
                "tensor_hessian_delta": tensor_hessian_delta,
                "hessian_anisotropy_delta": hessian_anisotropy_delta,
                "real_geometry_eligible_fraction": real["geometry_eligible_fraction"],
                "real_tensor_hessian_alignment": real["tensor_hessian_direction_alignment"],
                "local_null_tensor_hessian_alignment": null["tensor_hessian_direction_alignment"],
            },
            "real_flux_hessian_alignment": real["flux_hessian_alignment"],
            "local_null_flux_hessian_alignment": null["flux_hessian_alignment"],
            "flux_hessian_delta": flux_hessian_delta,
            "real_flux_tensor_alignment": real["flux_tensor_alignment"],
            "local_null_flux_tensor_alignment": null["flux_tensor_alignment"],
            "flux_tensor_delta": real["flux_tensor_alignment"] - null["flux_tensor_alignment"],
            "paired_step_count": len(paired_step_deltas),
            "flux_hessian_delta_persistence_margin_005": persistence_margin_005,
            "local_null_metadata": null.get("local_null_metadata", {}),
        }
        item["flux_real_beats_local_null_005"] = geometry_qualified and flux_hessian_delta >= 0.05
        item["flux_real_beats_local_null_010"] = geometry_qualified and flux_hessian_delta >= 0.10
        item["flux_real_beats_local_null_015"] = geometry_qualified and flux_hessian_delta >= 0.15
        item["flux_real_beats_local_null_020"] = geometry_qualified and flux_hessian_delta >= 0.20
        pairs.append(item)
    return pairs


def _qualified(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [item for item in items if item["geometry_qualification"]["real_beats_local_null_geometry"]]


def _summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(items),
        "geometry_qualified_count": sum(1 for item in items if item["geometry_qualification"]["real_beats_local_null_geometry"]),
        "flux_win_005_count": sum(1 for item in items if item["flux_real_beats_local_null_005"]),
        "flux_win_010_count": sum(1 for item in items if item["flux_real_beats_local_null_010"]),
        "flux_win_015_count": sum(1 for item in items if item["flux_real_beats_local_null_015"]),
        "flux_win_020_count": sum(1 for item in items if item["flux_real_beats_local_null_020"]),
        "flux_hessian_delta": _stats([item["flux_hessian_delta"] for item in items]),
        "real_flux_hessian_alignment": _stats([item["real_flux_hessian_alignment"] for item in items]),
        "local_null_flux_hessian_alignment": _stats([item["local_null_flux_hessian_alignment"] for item in items]),
        "flux_hessian_delta_persistence_margin_005": _stats([item["flux_hessian_delta_persistence_margin_005"] for item in items]),
        "geometry_tensor_hessian_delta": _stats([item["geometry_qualification"]["tensor_hessian_delta"] for item in items]),
        "geometry_hessian_stability_delta": _stats([item["geometry_qualification"]["hessian_stability_delta"] for item in items]),
        "local_null_target_overlap": _stats([item["local_null_metadata"].get("target_overlap_fraction") for item in items]),
        "local_null_same_class_overlap": _stats([item["local_null_metadata"].get("same_class_overlap_fraction") for item in items]),
    }


def _by_key(items: list[dict[str, Any]], key: str, *, min_n: int = 1) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[str(item[key])].append(item)
    summaries = {k: _summarize(v) for k, v in sorted(grouped.items()) if len(v) >= min_n}
    return dict(
        sorted(
            summaries.items(),
            key=lambda kv: (kv[1]["flux_win_015_count"], kv[1]["flux_win_005_count"], kv[1]["geometry_qualified_count"]),
            reverse=True,
        )
    )


def _top_candidates(items: list[dict[str, Any]], *, limit: int = 40) -> list[dict[str, Any]]:
    candidates = list(items)
    candidates.sort(
        key=lambda p: (
            p["flux_real_beats_local_null_015"],
            p["flux_real_beats_local_null_005"],
            p["flux_hessian_delta"],
            p["geometry_qualification"]["tensor_hessian_delta"],
        ),
        reverse=True,
    )
    return candidates[:limit]


def _verdict(qualified: list[dict[str, Any]]) -> dict[str, str]:
    wins_005 = sum(1 for item in qualified if item["flux_real_beats_local_null_005"])
    wins_015 = sum(1 for item in qualified if item["flux_real_beats_local_null_015"])
    positive_regions = {item["region_id"] for item in qualified if item["flux_real_beats_local_null_015"]}
    positive_strata = {item["source_family"] for item in qualified if item["flux_real_beats_local_null_015"]}
    if wins_015 >= 10 and len(positive_regions) >= 2 and len(positive_strata) >= 2:
        status = "true_L1_direction_feasible_in_geometry_qualified_regions"
        interpretation = (
            "Geometry-qualified regions beat local nulls on flux-Hessian alignment with enough strict-margin support across "
            "multiple regions and source strata to support a bounded regional true-L1 direction feasibility result."
        )
    elif wins_015 >= 5 and positive_regions:
        status = "true_L1_direction_feasible_in_selected_geometry_qualified_regions"
        interpretation = (
            "A selected geometry-qualified subset beats local nulls on flux-Hessian alignment at strict margins. The result is "
            "regional and selected-target only, not a general true-L1 report layer."
        )
    elif wins_005 > 0:
        status = "true_L1_direction_still_exploratory_after_geometry_filter"
        interpretation = (
            "Geometry filtering preserves some flux-Hessian wins, but strict-margin support is too weak for true-L1 direction "
            "promotion."
        )
    elif qualified:
        status = "geometry_stability_not_sufficient_for_flux_alignment"
        interpretation = (
            "Step-21 geometry qualification does not translate into flux-Hessian wins against local nulls under the current "
            "policy."
        )
    else:
        status = "requires_new_hessian_stable_geometry_design"
        interpretation = (
            "No Step-21 geometry-qualified targets are available under the current filter. New Hessian-stable geometry design is "
            "required."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 22 is regional true-L1 direction feasibility only. It does not emit L2 curvature classes, basin/ridge/saddle "
            "semantics, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["qualified_overall"]
    lines = [
        "# P28 Step 22 True-L1 Flux Test on Geometry-Qualified Targets",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- pair_count: `{payload['pair_count']}`",
        f"- geometry_qualified_count: `{payload['geometry_qualified_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Qualified Overall",
        "",
        "| n | win >=0.05 | win >=0.10 | win >=0.15 | win >=0.20 | mean flux-Hessian delta | mean persistence >=0.05 |",
        "|---:|---:|---:|---:|---:|---:|---:|",
        "| {n} | {w05} | {w10} | {w15} | {w20} | {delta:.4f} | {persist:.4f} |".format(
            n=overall["n"],
            w05=overall["flux_win_005_count"],
            w10=overall["flux_win_010_count"],
            w15=overall["flux_win_015_count"],
            w20=overall["flux_win_020_count"],
            delta=overall["flux_hessian_delta"]["mean"] or 0.0,
            persist=overall["flux_hessian_delta_persistence_margin_005"]["mean"] or 0.0,
        ),
        "",
        "## Top Region IDs",
        "",
        "| region | n | win >=0.05 | win >=0.15 | mean flux-Hessian delta |",
        "|---|---:|---:|---:|---:|",
    ]
    for region_id, item in list(payload["qualified_by_region_id"].items())[:12]:
        lines.append(
            "| {region} | {n} | {w05} | {w15} | {delta:.4f} |".format(
                region=region_id,
                n=item["n"],
                w05=item["flux_win_005_count"],
                w15=item["flux_win_015_count"],
                delta=item["flux_hessian_delta"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", payload["verdict"]["interpretation"], "", payload["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step21_payload = json.loads(Path(args.step21_summary).read_text(encoding="utf-8"))
    entries = _entries(Path(args.report_root), Path(args.step12_summary), args.include_step12_512)
    entries = _extend_step20_entries(entries, Path(args.step20_summary), args.include_step20_512)
    if args.limit:
        entries = entries[: args.limit]
    rows = []
    failures = []
    for entry in entries:
        try:
            rows.extend(_run_entry(entry, primary_scope=not args.all_step21_qualified))
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": entry.get("entry_id"), "field_dump_ref": entry.get("field_dump_ref"), "error": str(exc)})
            if args.fail_fast:
                raise
    pairs = _pair_rows(rows)
    qualified = _qualified(pairs)
    payload = {
        "schema_id": "p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_22",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test flux-Hessian alignment only inside Step-21 geometry-qualified target regions.",
        "step21_summary_ref": _rel(Path(args.step21_summary)),
        "step21_verdict": step21_payload.get("verdict", {}).get("status"),
        "source_report_root_ref": _rel(Path(args.report_root)),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "step20_summary_ref": _rel(Path(args.step20_summary)) if args.include_step20_512 else None,
        "execution_policy": {
            "filter": (
                "Primary Step-22 source strata and region ids, then Step-21 geometry-qualified real/local-null pairs"
                if not args.all_step21_qualified
                else "All Step-21 geometry-qualified real/local-null pairs"
            ),
            "primary_scope_enabled": not args.all_step21_qualified,
            "primary_region_ids": sorted(PRIMARY_REGION_IDS),
            "primary_source_families": sorted(PRIMARY_SOURCE_FAMILIES),
            "geometry_qualification_carry_through": True,
            "flux_metric": "squared flux alignment with radius-2 Hessian principal direction, weighted by geometry gate and |J_C|",
            "local_null_policy": "same nearby no-wrap local null as Step 19/21",
            "strict_margins": [0.05, 0.10, 0.15, 0.20],
        },
        "entry_count": len(entries),
        "row_count": len(rows),
        "pair_count": len(pairs),
        "geometry_qualified_count": len(qualified),
        "failure_count": len(failures),
        "failures": failures,
        "all_pairs_overall": _summarize(pairs),
        "qualified_overall": _summarize(qualified),
        "qualified_by_region_class": _by_key(qualified, "region_class"),
        "qualified_by_region_id": _by_key(qualified, "region_id"),
        "qualified_by_source_family": _by_key(qualified, "source_family", min_n=1),
        "qualified_by_envelope": _by_key(qualified, "envelope", min_n=1),
        "top_qualified_pairs": _top_candidates(qualified),
        "status_counts": {
            "geometry_qualified_flux_win_005": dict(Counter(str(item["flux_real_beats_local_null_005"]) for item in qualified)),
            "geometry_qualified_flux_win_015": dict(Counter(str(item["flux_real_beats_local_null_015"]) for item in qualified)),
        },
    }
    payload["verdict"] = _verdict(qualified)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step22_true_l1_flux_on_geometry_qualified_targets_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
