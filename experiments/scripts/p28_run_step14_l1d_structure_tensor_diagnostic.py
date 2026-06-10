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
    _load_json,
    _step_aligned_arrays,
)
from p28_probe_step13_curvature_estimator_revision import _box_smooth, _field_entries, _structure_tensor_data  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step14-l1d-structure-tensor-diagnostic-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step14_l1d_structure_tensor_diagnostic_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P28 Step 14 L1d structure-tensor direction diagnostic.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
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


def _shift_mask(mask: np.ndarray) -> np.ndarray:
    shift_y = max(1, mask.shape[0] // 4)
    shift_x = max(1, mask.shape[1] // 4)
    return np.roll(np.roll(mask, shift_y, axis=0), shift_x, axis=1)


def _entries(report_root: Path, step12_summary: Path, include_step12_512: bool) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    reports = sorted(report_root.glob("*/*.json"))
    for report_path in reports:
        report = json.loads(report_path.read_text(encoding="utf-8"))
        source = report["source_run"]
        entries.append(
            {
                "entry_id": f"step7::{report_path.parent.name}::{report_path.stem}",
                "source": "step7_128_report",
                "group_id": report_path.parent.name,
                "run_id": source["run_id"],
                "lane_id": source.get("lane_id"),
                "seed": source.get("seed"),
                "field_dump_ref": source["field_dump_ref"],
                "landscape_ref": report["source_landscape"]["landscape_ref"],
                "grid_label": "128",
                "runtime_envelope": report.get("runtime_envelope", {}),
            }
        )
    if include_step12_512 and step12_summary.exists():
        step12 = json.loads(step12_summary.read_text(encoding="utf-8"))
        # Step 12 used cell_1_stable only.
        landscape_ref = "configs/landscapes/cell-1-stable.json"
        for row in step12.get("analysis_rows", []):
            if row.get("resolution_mode") != "512_dense_120":
                continue
            entries.append(
                {
                    "entry_id": f"step12::{row['envelope_id']}::512_dense_120",
                    "source": "step12_512_dense",
                    "group_id": "step12_512_dense",
                    "run_id": f"cell_1_stable__{row['envelope_id']}__seed2701",
                    "lane_id": "p26h_cell_1_stable",
                    "seed": 2701,
                    "field_dump_ref": row["field_dump_ref"],
                    "landscape_ref": landscape_ref,
                    "grid_label": "512",
                    "runtime_envelope": {
                        "telemetry_grid_shape": row["grid_shape"],
                        "field_downsample": 1,
                        "field_interval": 10,
                    },
                }
            )
    return entries


def _tensor_fields(gx: np.ndarray, gy: np.ndarray) -> dict[str, np.ndarray]:
    t1 = _structure_tensor_data(gx, gy, 1)
    t2 = _structure_tensor_data(gx, gy, 2)
    t4 = _structure_tensor_data(gx, gy, 4)
    dir12 = np.abs(t1["vx"] * t2["vx"] + t1["vy"] * t2["vy"])
    dir24 = np.abs(t2["vx"] * t4["vx"] + t2["vy"] * t4["vy"])
    dir14 = np.abs(t1["vx"] * t4["vx"] + t1["vy"] * t4["vy"])
    confidence = np.minimum.reduce([t1["anisotropy"], t2["anisotropy"], t4["anisotropy"]])
    return {
        "vx": t2["vx"],
        "vy": t2["vy"],
        "direction_stability_adjacent": np.minimum(dir12, dir24),
        "direction_stability_long": dir14,
        "anisotropy_confidence": confidence,
    }


def _region_row(
    entry: dict[str, Any],
    region: dict[str, Any],
    *,
    tensor_alignment: np.ndarray,
    l0_alignment: np.ndarray,
    use_weight: np.ndarray,
    direction_stability_adjacent: np.ndarray,
    direction_stability_long: np.ndarray,
    anisotropy_confidence: np.ndarray,
) -> dict[str, Any]:
    mask2 = region["mask"]
    mask = mask2[None, :, :]
    weights = use_weight * mask
    null_mask2 = _shift_mask(mask2) if region["region_id"] != "whole_field" else None
    null_weights = use_weight * null_mask2[None, :, :] if null_mask2 is not None else None

    l1d_alignment = _weighted_mean(tensor_alignment, weights)
    l0_mean = _weighted_mean(l0_alignment, weights)
    stability_adjacent = _weighted_mean(direction_stability_adjacent, weights)
    stability_long = _weighted_mean(direction_stability_long, weights)
    confidence = _weighted_mean(anisotropy_confidence, weights)
    valid = stability_adjacent >= 0.85 and confidence >= 0.10

    null_l1d = None
    null_l0 = None
    l1d_delta = None
    l0_delta = None
    if null_weights is not None:
        null_l1d = _weighted_mean(tensor_alignment, null_weights)
        null_l0 = _weighted_mean(l0_alignment, null_weights)
        l1d_delta = l1d_alignment - null_l1d
        l0_delta = l0_mean - null_l0

    return {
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
        "mask_source": region["mask_source"],
        "mask_comparability_class": region["mask_comparability_class"],
        "resolution_label": region["resolution_label"],
        "resolution_claim_ceiling": region["resolution_claim_ceiling"],
        "mask_area_pixels": float(np.sum(mask2)),
        "l1d_tensor_direction_alignment_mean": l1d_alignment,
        "l1d_direction_stability_adjacent_mean": stability_adjacent,
        "l1d_direction_stability_long_mean": stability_long,
        "l1d_anisotropy_confidence_mean": confidence,
        "l1d_emission_status": "emitted" if valid else "unavailable",
        "l1d_reason_codes": [] if valid else ["adjacent_scale_tensor_direction_or_anisotropy_gate_not_passed"],
        "l0_alignment_mean": l0_mean,
        "null_l1d_tensor_direction_alignment_mean": null_l1d,
        "null_l0_alignment_mean": null_l0,
        "l1d_real_minus_null_delta": l1d_delta,
        "l0_real_minus_null_delta": l0_delta,
        "l1d_adds_region_specific_signal_over_l0": (
            bool(valid and abs(l1d_delta) >= abs(l0_delta or 0.0) + 0.05) if l1d_delta is not None else False
        ),
    }


def _run_entry(entry: dict[str, Any]) -> list[dict[str, Any]]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, gx, gy, _c, _steps = _step_aligned_arrays(npz)
    jmag = np.sqrt(jx * jx + jy * jy)
    gmag = np.sqrt(gx * gx + gy * gy)
    l0_alignment = -((jx * gx + jy * gy) / (jmag * gmag + 1e-12))
    use_weight = jmag * gmag
    tensor = _tensor_fields(gx, gy)
    tensor_alignment = ((jx * tensor["vx"] + jy * tensor["vy"]) ** 2) / (jmag * jmag + 1e-12)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(jx.shape[1]), int(jx.shape[2]))
    return [
        _region_row(
            entry,
            region,
            tensor_alignment=tensor_alignment,
            l0_alignment=l0_alignment,
            use_weight=use_weight,
            direction_stability_adjacent=tensor["direction_stability_adjacent"],
            direction_stability_long=tensor["direction_stability_long"],
            anisotropy_confidence=tensor["anisotropy_confidence"],
        )
        for region in regions
    ]


def _summaries(rows: list[dict[str, Any]]) -> dict[str, Any]:
    emitted = [row for row in rows if row["l1d_emission_status"] == "emitted"]
    region_rows = [row for row in rows if row["region_id"] != "whole_field"]
    emitted_regions = [row for row in region_rows if row["l1d_emission_status"] == "emitted"]
    by_group: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_group[row["group_id"]].append(row)
    group_summary = {}
    for group, items in sorted(by_group.items()):
        group_summary[group] = {
            "n": len(items),
            "emitted_count": sum(1 for item in items if item["l1d_emission_status"] == "emitted"),
            "whole_field_emitted_count": sum(
                1 for item in items if item["region_id"] == "whole_field" and item["l1d_emission_status"] == "emitted"
            ),
            "region_specific_l1d_over_l0_count": sum(
                1 for item in items if item["l1d_adds_region_specific_signal_over_l0"]
            ),
            "alignment_mean": _stats([item["l1d_tensor_direction_alignment_mean"] for item in items]),
            "anisotropy_confidence_mean": _stats([item["l1d_anisotropy_confidence_mean"] for item in items]),
        }
    return {
        "row_count": len(rows),
        "emitted_count": len(emitted),
        "region_row_count": len(region_rows),
        "emitted_region_count": len(emitted_regions),
        "whole_field_emitted_count": sum(
            1 for row in rows if row["region_id"] == "whole_field" and row["l1d_emission_status"] == "emitted"
        ),
        "region_specific_l1d_over_l0_count": sum(
            1 for row in region_rows if row["l1d_adds_region_specific_signal_over_l0"]
        ),
        "l1d_alignment_mean": _stats([row["l1d_tensor_direction_alignment_mean"] for row in emitted]),
        "l1d_adjacent_stability_mean": _stats([row["l1d_direction_stability_adjacent_mean"] for row in emitted]),
        "l1d_long_stability_mean": _stats([row["l1d_direction_stability_long_mean"] for row in emitted]),
        "l1d_anisotropy_confidence_mean": _stats([row["l1d_anisotropy_confidence_mean"] for row in emitted]),
        "group_summary": group_summary,
        "status_counts": dict(Counter(row["l1d_emission_status"] for row in rows)),
        "region_class_counts": dict(Counter(row["region_class"] for row in emitted_regions)),
    }


def _verdict(summary: dict[str, Any]) -> dict[str, Any]:
    if summary["whole_field_emitted_count"] > 0 and summary["emitted_region_count"] > 0:
        status = "L1d_structure_tensor_direction_diagnostic_emits_with_region_scope"
        interpretation = (
            "L1d emits under adjacent-scale tensor-direction and anisotropy gates for whole-field and regional masks. "
            "It is a usable direction-channel diagnostic, not a Hessian curvature-class diagnostic."
        )
    elif summary["whole_field_emitted_count"] > 0:
        status = "L1d_structure_tensor_direction_diagnostic_emits_whole_field_only"
        interpretation = (
            "L1d emits for whole-field scope but not enough regional masks pass. Regional claims remain blocked."
        )
    else:
        status = "L1d_structure_tensor_direction_diagnostic_blocked"
        interpretation = "L1d does not pass its emission gates and remains blocked."
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "L1d is flux-channel orientation alignment. It is not Hessian principal curvature, not L2 curvature classing, "
            "and not evidence for subjective experience, agency, spark, collapse, or transfer."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    v = payload["verdict"]
    lines = [
        "# P28 Step 14 L1d Structure-Tensor Direction Diagnostic",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{v['status']}`",
        f"- row_count: `{s['row_count']}`",
        f"- emitted_count: `{s['emitted_count']}`",
        f"- emitted_region_count: `{s['emitted_region_count']}`",
        f"- whole_field_emitted_count: `{s['whole_field_emitted_count']}`",
        f"- region_specific_l1d_over_l0_count: `{s['region_specific_l1d_over_l0_count']}`",
        "",
        "## Emitted Metric Means",
        "",
        f"- L1d alignment mean: `{s['l1d_alignment_mean']['mean']}`",
        f"- adjacent stability mean: `{s['l1d_adjacent_stability_mean']['mean']}`",
        f"- long-scale stability mean: `{s['l1d_long_stability_mean']['mean']}`",
        f"- anisotropy confidence mean: `{s['l1d_anisotropy_confidence_mean']['mean']}`",
        "",
        "## Group Summary",
        "",
        "| group | rows | emitted | whole-field emitted | L1d over L0 region-specific | alignment mean | confidence mean |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for group, item in s["group_summary"].items():
        lines.append(
            "| {group} | {n} | {emitted} | {whole} | {specific} | {align:.4f} | {conf:.4f} |".format(
                group=group,
                n=item["n"],
                emitted=item["emitted_count"],
                whole=item["whole_field_emitted_count"],
                specific=item["region_specific_l1d_over_l0_count"],
                align=item["alignment_mean"]["mean"] or 0.0,
                conf=item["anisotropy_confidence_mean"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", v["interpretation"], "", v["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    entries = _entries(Path(args.report_root), Path(args.step12_summary), args.include_step12_512)
    if args.limit:
        entries = entries[: args.limit]
    rows = []
    failures = []
    for entry in entries:
        try:
            rows.extend(_run_entry(entry))
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": entry.get("entry_id"), "field_dump_ref": entry.get("field_dump_ref"), "error": str(exc)})
            if args.fail_fast:
                raise
    summary = _summaries(rows)
    payload = {
        "schema_id": "p28_step14_l1d_structure_tensor_diagnostic_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_14",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Emit a bounded L1d structure-tensor direction diagnostic and test added regional signal beyond L0.",
        "source_report_root_ref": _rel(Path(args.report_root)),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "failure_count": len(failures),
        "failures": failures,
        "metric_definition": {
            "metric_id": "L1d_structure_tensor_direction_proxy",
            "formula": "A_tensor_dir = ((J_C dot e_tensor)^2) / (|J_C|^2 + eps)",
            "orientation_source": "dominant eigenvector of smoothed gradC structure tensor at radius 2",
            "adjacent_scale_gate": "min(direction_alignment_r1_r2, direction_alignment_r2_r4) >= 0.85",
            "anisotropy_gate": "mean anisotropy confidence >= 0.10",
            "null_mask_policy": "shifted_mask_same_area for non-whole-field regions",
        },
        "summary": summary,
        "verdict": _verdict(summary),
        "rows": rows,
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step14_l1d_structure_tensor_diagnostic_summary.md").write_text(
        _markdown(payload), encoding="utf-8"
    )
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
