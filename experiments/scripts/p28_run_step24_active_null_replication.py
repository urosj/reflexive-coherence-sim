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
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries, _tensor_fields  # noqa: E402
from p28_run_step22_true_l1_flux_on_geometry_qualified_targets import (  # noqa: E402
    _geometry_and_flux_row,
    _per_step_weighted,
    _rel,
    _stats,
)
from p28_search_step21_hessian_stable_geometry import _extend_step20_entries, _hessian_fields, _source_context  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_STEP20_SUMMARY = ROOT / "experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json"
DEFAULT_STEP22_SUMMARY = ROOT / "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json"
DEFAULT_STEP23_SUMMARY = ROOT / "experiments/configs/p28_step23_regional_true_l1_direction_feasibility_synthesis_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step24-active-null-replication-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
TARGET_REGION_IDS = {
    "east_organelle_pressure_baffle",
    "east_organelle_moderate_membrane",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 24 active-null replication for selected true-L1 targets.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--step20-summary", default=str(DEFAULT_STEP20_SUMMARY))
    parser.add_argument("--step22-summary", default=str(DEFAULT_STEP22_SUMMARY))
    parser.add_argument("--step23-summary", default=str(DEFAULT_STEP23_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--include-step20-512", action="store_true", default=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0
    return float(np.sum(values * weights) / total)


def _target_keys(step22: dict[str, Any]) -> set[tuple[str, str]]:
    keys = set()
    for pair in step22.get("top_qualified_pairs", []):
        if pair.get("region_id") in TARGET_REGION_IDS and pair.get("flux_real_beats_local_null_020"):
            keys.add((pair["entry_id"], pair["region_id"]))
    return keys


def _overlap_fraction(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    denom = float(np.sum(mask_a))
    if denom <= 0.0:
        return 1.0
    return float(np.sum(mask_a.astype(bool) & mask_b.astype(bool)) / denom)


def _active_null_candidates(
    *,
    target_row: dict[str, Any],
    target_mask: np.ndarray,
    rows: dict[str, dict[str, Any]],
    masks: dict[str, np.ndarray],
) -> list[dict[str, Any]]:
    candidates = []
    target_area = max(float(np.sum(target_mask)), 1.0)
    target_flux_weight = max(float(target_row["flux_weight_sum"]), 1e-12)
    for region_id, row in rows.items():
        if region_id == target_row["region_id"]:
            continue
        mask = masks[region_id]
        area = float(np.sum(mask))
        if area <= 0.0:
            continue
        target_overlap = _overlap_fraction(mask, target_mask)
        if target_overlap > 0.01:
            continue
        if row["geometry_status"] != "fail":
            continue
        flux_weight_ratio = float(row["flux_weight_sum"]) / target_flux_weight
        if flux_weight_ratio < 0.02:
            continue
        area_ratio = area / target_area
        if area_ratio < 0.25 or area_ratio > 4.0:
            continue
        comparability = "strict_area" if 0.5 <= area_ratio <= 2.0 else "relaxed_area"
        # Select the hardest active null: strong flux-Hessian support but failed geometry qualification.
        score = (
            float(row["flux_hessian_alignment"]) * 5.0
            + min(flux_weight_ratio, 2.0)
            - abs(math.log(max(area_ratio, 1e-9))) * 0.25
        )
        candidates.append(
            {
                "region_id": region_id,
                "region_class": row["region_class"],
                "area_ratio": area_ratio,
                "comparability": comparability,
                "target_overlap_fraction": target_overlap,
                "flux_weight_ratio": flux_weight_ratio,
                "flux_hessian_alignment": row["flux_hessian_alignment"],
                "flux_tensor_alignment": row["flux_tensor_alignment"],
                "geometry_status": row["geometry_status"],
                "tensor_hessian_alignment": row["tensor_hessian_direction_alignment"],
                "hessian_stability": row["hessian_direction_stability_adjacent"],
                "score": score,
                "row": row,
            }
        )
    candidates.sort(key=lambda item: item["score"], reverse=True)
    return candidates


def _entry_rows(entry: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], dict[str, np.ndarray]]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, gx, gy, c, _steps = _step_aligned_arrays(npz)
    tensor = _tensor_fields(gx, gy)
    h1 = _hessian_fields(c, 1)
    h2 = _hessian_fields(c, 2)
    h4 = _hessian_fields(c, 4)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(c.shape[1]), int(c.shape[2]))
    rows: dict[str, dict[str, Any]] = {}
    masks: dict[str, np.ndarray] = {}
    for region in regions:
        if region["region_id"] == "whole_field":
            continue
        rows[region["region_id"]] = _geometry_and_flux_row(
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
        masks[region["region_id"]] = region["mask"]
    return rows, masks


def _pair_step_delta(real: dict[str, Any], active: dict[str, Any]) -> float | None:
    real_steps = real["flux_hessian_step_values"]
    active_steps = active["flux_hessian_step_values"]
    deltas = [
        float(r - a)
        for r, a in zip(real_steps, active_steps, strict=False)
        if r is not None and a is not None and math.isfinite(float(r)) and math.isfinite(float(a))
    ]
    if not deltas:
        return None
    return sum(1 for delta in deltas if delta >= 0.05) / len(deltas)


def _run_entry(entry: dict[str, Any], target_keys: set[tuple[str, str]]) -> list[dict[str, Any]]:
    rows, masks = _entry_rows(entry)
    out = []
    for target_id in TARGET_REGION_IDS:
        key = (entry["entry_id"], target_id)
        if key not in target_keys or target_id not in rows:
            continue
        target = rows[target_id]
        candidates = _active_null_candidates(target_row=target, target_mask=masks[target_id], rows=rows, masks=masks)
        if not candidates:
            out.append(
                {
                    "entry_id": entry["entry_id"],
                    "group_id": entry["group_id"],
                    "source_family": _source_context(entry)["source_family"],
                    "envelope": _source_context(entry)["envelope"],
                    "run_id": entry["run_id"],
                    "grid_label": entry["grid_label"],
                    "region_id": target_id,
                    "region_class": target["region_class"],
                    "active_null_status": "unavailable",
                    "reason": "no_nonoverlapping_active_geometry_failed_null_with_usable_flux_support",
                }
            )
            continue
        active = candidates[0]
        active_row = active["row"]
        flux_delta = float(target["flux_hessian_alignment"] - active_row["flux_hessian_alignment"])
        tensor_delta = float(target["flux_tensor_alignment"] - active_row["flux_tensor_alignment"])
        item = {
            "entry_id": entry["entry_id"],
            "group_id": entry["group_id"],
            "source_family": _source_context(entry)["source_family"],
            "envelope": _source_context(entry)["envelope"],
            "cell_family": _source_context(entry)["cell_family"],
            "run_id": entry["run_id"],
            "grid_label": entry["grid_label"],
            "region_id": target_id,
            "region_class": target["region_class"],
            "active_null_status": "available",
            "active_null_region_id": active["region_id"],
            "active_null_region_class": active["region_class"],
            "active_null_comparability": active["comparability"],
            "active_null_area_ratio": active["area_ratio"],
            "active_null_target_overlap_fraction": active["target_overlap_fraction"],
            "active_null_flux_weight_ratio": active["flux_weight_ratio"],
            "active_null_geometry_status": active["geometry_status"],
            "real_flux_hessian_alignment": target["flux_hessian_alignment"],
            "active_null_flux_hessian_alignment": active_row["flux_hessian_alignment"],
            "flux_hessian_delta": flux_delta,
            "real_flux_tensor_alignment": target["flux_tensor_alignment"],
            "active_null_flux_tensor_alignment": active_row["flux_tensor_alignment"],
            "flux_tensor_delta": tensor_delta,
            "real_geometry_status": target["geometry_status"],
            "real_tensor_hessian_alignment": target["tensor_hessian_direction_alignment"],
            "active_null_tensor_hessian_alignment": active_row["tensor_hessian_direction_alignment"],
            "real_hessian_stability": target["hessian_direction_stability_adjacent"],
            "active_null_hessian_stability": active_row["hessian_direction_stability_adjacent"],
            "flux_hessian_delta_persistence_margin_005": _pair_step_delta(target, active_row),
            "geometry_qualification": {
                "qualification_source": "experiments/configs/p28_step22_true_l1_flux_on_geometry_qualified_targets_summary_v1.json",
                "step22_region_id": target_id,
                "promoted_by_step23": target_id in TARGET_REGION_IDS,
                "active_null_failed_geometry_qualification": active_row["geometry_status"] == "fail",
            },
        }
        item["flux_real_beats_active_null_005"] = flux_delta >= 0.05
        item["flux_real_beats_active_null_010"] = flux_delta >= 0.10
        item["flux_real_beats_active_null_015"] = flux_delta >= 0.15
        item["flux_real_beats_active_null_020"] = flux_delta >= 0.20
        out.append(item)
    return out


def _summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
    available = [item for item in items if item.get("active_null_status") == "available"]
    return {
        "n": len(items),
        "active_null_available_count": len(available),
        "flux_win_005_count": sum(1 for item in available if item["flux_real_beats_active_null_005"]),
        "flux_win_010_count": sum(1 for item in available if item["flux_real_beats_active_null_010"]),
        "flux_win_015_count": sum(1 for item in available if item["flux_real_beats_active_null_015"]),
        "flux_win_020_count": sum(1 for item in available if item["flux_real_beats_active_null_020"]),
        "flux_hessian_delta": _stats([item.get("flux_hessian_delta") for item in available]),
        "real_flux_hessian_alignment": _stats([item.get("real_flux_hessian_alignment") for item in available]),
        "active_null_flux_hessian_alignment": _stats([item.get("active_null_flux_hessian_alignment") for item in available]),
        "flux_hessian_delta_persistence_margin_005": _stats([item.get("flux_hessian_delta_persistence_margin_005") for item in available]),
        "active_null_flux_weight_ratio": _stats([item.get("active_null_flux_weight_ratio") for item in available]),
        "active_null_area_ratio": _stats([item.get("active_null_area_ratio") for item in available]),
        "active_null_target_overlap_fraction": _stats([item.get("active_null_target_overlap_fraction") for item in available]),
    }


def _by_key(items: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[str(item.get(key))].append(item)
    return dict(
        sorted(
            ((k, _summarize(v)) for k, v in grouped.items()),
            key=lambda kv: (kv[1]["flux_win_015_count"], kv[1]["flux_win_005_count"]),
            reverse=True,
        )
    )


def _verdict(items: list[dict[str, Any]]) -> dict[str, str]:
    summary = _summarize(items)
    available = int(summary["active_null_available_count"])
    wins_005 = int(summary["flux_win_005_count"])
    wins_015 = int(summary["flux_win_015_count"])
    mean_delta = summary["flux_hessian_delta"]["mean"]
    if available == 0:
        status = "active_nulls_unavailable_requires_new_controls"
        interpretation = "No active nulls with usable support were available under the declared policy."
    elif wins_015 >= max(4, math.ceil(available * 0.60)) and (mean_delta or 0.0) >= 0.15:
        status = "true_L1_direction_survives_active_null_replication"
        interpretation = "Selected true-L1 targets beat active nulls with strong strict-margin support."
    elif wins_005 >= max(4, math.ceil(available * 0.50)) and (mean_delta or 0.0) > 0.0:
        status = "true_L1_direction_reduced_but_still_feasible_under_active_nulls"
        interpretation = "Active nulls reduce the Step-22 effect, but selected targets still beat them often enough to remain feasible."
    else:
        status = "true_L1_direction_erased_by_active_nulls"
        interpretation = "Active nulls erase the Step-22 selected-target advantage under the declared policy."
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 24 is active-null replication for selected regional true-L1 direction feasibility only. It does not emit L2 "
            "curvature classes, basin/ridge/saddle semantics, subjective experience, agency, spark, collapse, transfer, or "
            "PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    overall = payload["overall"]
    lines = [
        "# P28 Step 24 Active-Null Replication",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- active_null_available_count: `{overall['active_null_available_count']}`",
        "",
        "## Overall",
        "",
        "| n | active nulls | win >=0.05 | win >=0.15 | win >=0.20 | mean flux-Hessian delta |",
        "|---:|---:|---:|---:|---:|---:|",
        "| {n} | {avail} | {w05} | {w15} | {w20} | {delta:.4f} |".format(
            n=overall["n"],
            avail=overall["active_null_available_count"],
            w05=overall["flux_win_005_count"],
            w15=overall["flux_win_015_count"],
            w20=overall["flux_win_020_count"],
            delta=overall["flux_hessian_delta"]["mean"] or 0.0,
        ),
        "",
        "## By Region",
        "",
        "| region | active nulls | win >=0.05 | win >=0.15 | mean delta |",
        "|---|---:|---:|---:|---:|",
    ]
    for region_id, item in payload["by_region_id"].items():
        lines.append(
            "| {region} | {avail} | {w05} | {w15} | {delta:.4f} |".format(
                region=region_id,
                avail=item["active_null_available_count"],
                w05=item["flux_win_005_count"],
                w15=item["flux_win_015_count"],
                delta=item["flux_hessian_delta"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", payload["verdict"]["interpretation"], "", payload["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step22 = json.loads(Path(args.step22_summary).read_text(encoding="utf-8"))
    step23 = json.loads(Path(args.step23_summary).read_text(encoding="utf-8"))
    target_keys = _target_keys(step22)
    entries = _entries(Path(args.report_root), Path(args.step12_summary), args.include_step12_512)
    entries = _extend_step20_entries(entries, Path(args.step20_summary), args.include_step20_512)
    if args.limit:
        entries = entries[: args.limit]
    rows = []
    failures = []
    for entry in entries:
        if not any(key[0] == entry["entry_id"] for key in target_keys):
            continue
        try:
            rows.extend(_run_entry(entry, target_keys))
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": entry.get("entry_id"), "field_dump_ref": entry.get("field_dump_ref"), "error": str(exc)})
            if args.fail_fast:
                raise
    payload = {
        "schema_id": "p28_step24_active_null_replication_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_24",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test selected Step-22 true-L1 direction targets against active nulls with usable flux support.",
        "step22_summary_ref": _rel(Path(args.step22_summary)),
        "step22_verdict": step22["verdict"]["status"],
        "step23_summary_ref": _rel(Path(args.step23_summary)),
        "step23_continuation_decision": step23["continuation_decision"]["status"],
        "active_null_policy": {
            "source_scope": "same entry/run/source stratum/envelope",
            "target_regions": sorted(TARGET_REGION_IDS),
            "active_support": "active null flux_weight_sum >= 2% of target flux_weight_sum",
            "geometry_filter": "active null must fail Step-21 geometry status",
            "overlap_filter": "active null target overlap <= 0.01",
            "area_filter": "active null area ratio between 0.25 and 4.0; 0.5-2.0 marked strict_area",
            "selection": "hardest active null by flux-Hessian alignment/support score",
        },
        "target_key_count": len(target_keys),
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "overall": _summarize(rows),
        "by_region_id": _by_key(rows, "region_id"),
        "by_source_family": _by_key(rows, "source_family"),
        "by_active_null_region_id": _by_key([row for row in rows if row.get("active_null_status") == "available"], "active_null_region_id"),
        "rows": rows,
    }
    payload["verdict"] = _verdict(rows)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step24_active_null_replication_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
