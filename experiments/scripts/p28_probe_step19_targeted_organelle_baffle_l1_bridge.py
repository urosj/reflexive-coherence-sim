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
from p28_probe_step17_l1d_to_l1_direction_bridge import (  # noqa: E402
    _hessian_direction_fields,
    _region_bridge_row,
)
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries, _tensor_fields  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step19-targeted-organelle-baffle-l1-bridge-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step19_targeted_organelle_baffle_l1_bridge_summary_v1.json"
PRIMARY_CLASS = "organelle_baffle"
SECONDARY_CLASS = "valley_corridor"
TARGET_CLASSES = (PRIMARY_CLASS, SECONDARY_CLASS)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe targeted organelle-baffle L1 bridge with local null masks.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _stats(values: list[float | int | None]) -> dict[str, Any]:
    xs = [float(v) for v in values if v is not None and math.isfinite(float(v))]
    if not xs:
        return {"n": 0, "mean": None, "std": None, "min": None, "max": None}
    return {
        "n": len(xs),
        "mean": statistics.fmean(xs),
        "std": statistics.pstdev(xs) if len(xs) > 1 else 0.0,
        "min": min(xs),
        "max": max(xs),
    }


def _shift_no_wrap(mask: np.ndarray, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(mask)
    src_y0 = max(0, -dy)
    src_y1 = min(mask.shape[0], mask.shape[0] - dy)
    dst_y0 = max(0, dy)
    dst_y1 = min(mask.shape[0], mask.shape[0] + dy)
    src_x0 = max(0, -dx)
    src_x1 = min(mask.shape[1], mask.shape[1] - dx)
    dst_x0 = max(0, dx)
    dst_x1 = min(mask.shape[1], mask.shape[1] + dx)
    if src_y1 <= src_y0 or src_x1 <= src_x0:
        return out
    out[dst_y0:dst_y1, dst_x0:dst_x1] = mask[src_y0:src_y1, src_x0:src_x1]
    return out


def _bbox(mask: np.ndarray) -> tuple[int, int, int, int]:
    ys, xs = np.where(mask > 0)
    if ys.size == 0:
        return 0, 0, 0, 0
    return int(ys.min()), int(ys.max()), int(xs.min()), int(xs.max())


def _local_null_mask(region: dict[str, Any], regions: list[dict[str, Any]]) -> tuple[np.ndarray, dict[str, Any]]:
    mask = region["mask"].astype(bool)
    area = float(np.sum(mask))
    if area <= 0:
        return mask.astype(np.float64), {"status": "failed_empty_mask"}
    y0, y1, x0, x1 = _bbox(mask)
    height = max(1, y1 - y0 + 1)
    width = max(1, x1 - x0 + 1)
    base = max(3, int(round(max(height, width) * 0.85)))
    same_class_union = np.zeros_like(mask, dtype=bool)
    all_region_union = np.zeros_like(mask, dtype=bool)
    for other in regions:
        if other["region_id"] == "whole_field":
            continue
        omask = other["mask"].astype(bool)
        all_region_union |= omask
        if other["region_class"] == region["region_class"]:
            same_class_union |= omask

    directions = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
    multipliers = (1.0, 1.4, 1.8, 2.3, 2.8, 3.4)
    candidates = []
    for mult in multipliers:
        dist = max(1, int(round(base * mult)))
        for sy, sx in directions:
            dy = sy * dist
            dx = sx * dist
            shifted = _shift_no_wrap(mask, dy, dx).astype(bool)
            shifted_area = float(np.sum(shifted))
            if shifted_area <= 0:
                continue
            area_ratio = shifted_area / area
            if area_ratio < 0.82:
                continue
            target_overlap = float(np.sum(shifted & mask)) / shifted_area
            same_class_overlap = float(np.sum(shifted & same_class_union)) / shifted_area
            all_overlap = float(np.sum(shifted & all_region_union)) / shifted_area
            # Prefer nearby masks that avoid the target and same-class structure. Some all-region overlap is tolerated
            # because dense functional cells leave little empty local substrate.
            score = (
                target_overlap * 8.0
                + same_class_overlap * 4.0
                + all_overlap * 0.75
                + abs(1.0 - area_ratio) * 2.0
                + mult * 0.05
            )
            candidates.append(
                {
                    "mask": shifted.astype(np.float64),
                    "dy": dy,
                    "dx": dx,
                    "distance_pixels": dist,
                    "area_ratio": area_ratio,
                    "target_overlap_fraction": target_overlap,
                    "same_class_overlap_fraction": same_class_overlap,
                    "all_region_overlap_fraction": all_overlap,
                    "score": score,
                }
            )
    if not candidates:
        return mask.astype(np.float64), {"status": "failed_no_candidate"}
    candidates.sort(key=lambda c: c["score"])
    best = candidates[0]
    meta = {k: v for k, v in best.items() if k != "mask"}
    meta["status"] = "selected_nearby_no_wrap_offset"
    meta["candidate_count"] = len(candidates)
    return best["mask"], meta


def _context(pair: dict[str, Any]) -> dict[str, str]:
    run_id = str(pair.get("run_id", ""))
    group_id = str(pair.get("group_id", ""))
    source_family = group_id
    envelope = "not_envelope_matrix"
    cell_family = "not_cell_envelope"
    if "__" in run_id:
        parts = run_id.split("__")
        if len(parts) >= 2 and parts[1].startswith("E"):
            cell_family = parts[0]
            envelope = parts[1]
            source_family = f"{group_id}::{cell_family}"
    return {
        "source_family": source_family,
        "envelope": envelope,
        "cell_family": cell_family,
    }


def _run_entry(entry: dict[str, Any]) -> list[dict[str, Any]]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        jx, jy, gx, gy, c, _steps = _step_aligned_arrays(npz)
    tensor = _tensor_fields(gx, gy)
    hessian = _hessian_direction_fields(c)
    landscape = _load_json(ROOT / entry["landscape_ref"])
    regions = _build_masks(landscape, int(jx.shape[1]), int(jx.shape[2]))
    rows = []
    for region in regions:
        if region["region_class"] not in TARGET_CLASSES:
            continue
        real = _region_bridge_row(entry, region, jx=jx, jy=jy, tensor=tensor, hessian=hessian, mask2=region["mask"], null=False)
        real["null_type"] = "real_mask"
        real.update(_context(real))
        rows.append(real)
        local_mask, local_meta = _local_null_mask(region, regions)
        local = _region_bridge_row(entry, region, jx=jx, jy=jy, tensor=tensor, hessian=hessian, mask2=local_mask, null=True)
        local["null_type"] = "local_nearby_no_wrap_same_shape"
        local["local_null_metadata"] = local_meta
        local.update(_context(local))
        rows.append(local)
    return rows


def _pair_real_null(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_key: dict[tuple[str, str], dict[bool, dict[str, Any]]] = defaultdict(dict)
    for row in rows:
        by_key[(row["entry_id"], row["region_id"])][bool(row["null"])] = row
    pairs = []
    for (entry_id, region_id), pair in by_key.items():
        if False not in pair or True not in pair:
            continue
        real = pair[False]
        null = pair[True]
        item = {
            "entry_id": entry_id,
            "group_id": real["group_id"],
            "source_family": real["source_family"],
            "envelope": real["envelope"],
            "cell_family": real["cell_family"],
            "run_id": real["run_id"],
            "region_id": region_id,
            "region_class": real["region_class"],
            "grid_label": real["grid_label"],
            "real_status": real["bridge_status"],
            "local_null_status": null["bridge_status"],
            "real_tensor_hessian_alignment": real["tensor_hessian_direction_alignment"],
            "local_null_tensor_hessian_alignment": null["tensor_hessian_direction_alignment"],
            "alignment_delta": real["tensor_hessian_direction_alignment"] - null["tensor_hessian_direction_alignment"],
            "real_flux_hessian_alignment": real["flux_hessian_alignment"],
            "local_null_flux_hessian_alignment": null["flux_hessian_alignment"],
            "flux_hessian_delta": real["flux_hessian_alignment"] - null["flux_hessian_alignment"],
            "real_region_eligible_fraction": real["region_eligible_fraction"],
            "local_null_region_eligible_fraction": null["region_eligible_fraction"],
            "local_null_metadata": null.get("local_null_metadata", {}),
        }
        item["real_beats_local_null"] = (
            item["real_status"] == "pass"
            and item["alignment_delta"] >= 0.05
            and item["flux_hessian_delta"] >= 0.05
        )
        pairs.append(item)
    return pairs


def _summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(items),
        "real_pass_count": sum(1 for p in items if p["real_status"] == "pass"),
        "local_null_pass_count": sum(1 for p in items if p["local_null_status"] == "pass"),
        "real_beats_local_null_count": sum(1 for p in items if p["real_beats_local_null"]),
        "alignment_delta": _stats([p["alignment_delta"] for p in items]),
        "flux_hessian_delta": _stats([p["flux_hessian_delta"] for p in items]),
        "real_tensor_hessian_alignment": _stats([p["real_tensor_hessian_alignment"] for p in items]),
        "real_flux_hessian_alignment": _stats([p["real_flux_hessian_alignment"] for p in items]),
        "real_region_eligible_fraction": _stats([p["real_region_eligible_fraction"] for p in items]),
        "local_null_target_overlap": _stats([p["local_null_metadata"].get("target_overlap_fraction") for p in items]),
        "local_null_same_class_overlap": _stats([p["local_null_metadata"].get("same_class_overlap_fraction") for p in items]),
        "local_null_all_region_overlap": _stats([p["local_null_metadata"].get("all_region_overlap_fraction") for p in items]),
    }


def _by_key(items: list[dict[str, Any]], key: str, *, min_n: int = 1) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item in items:
        grouped[str(item[key])].append(item)
    summaries = {k: _summarize(v) for k, v in sorted(grouped.items()) if len(v) >= min_n}
    return dict(
        sorted(
            summaries.items(),
            key=lambda kv: (kv[1]["real_beats_local_null_count"], kv[1]["real_pass_count"]),
            reverse=True,
        )
    )


def _strict_counts(items: list[dict[str, Any]]) -> dict[str, int]:
    out = {}
    for margin in (0.05, 0.10, 0.15, 0.20):
        out[f"real_pass_and_both_local_deltas_ge_{margin:.2f}"] = sum(
            1
            for p in items
            if p["real_status"] == "pass"
            and p["alignment_delta"] >= margin
            and p["flux_hessian_delta"] >= margin
        )
    return out


def _verdict(summary: dict[str, Any]) -> dict[str, str]:
    primary = summary["by_region_class"].get(PRIMARY_CLASS, {})
    real_pass = int(primary.get("real_pass_count", 0))
    local_pass = int(primary.get("local_null_pass_count", 0))
    wins = int(primary.get("real_beats_local_null_count", 0))
    strict_015 = int(summary["strict_win_counts_by_class"].get(PRIMARY_CLASS, {}).get("real_pass_and_both_local_deltas_ge_0.15", 0))
    align_mean = primary.get("alignment_delta", {}).get("mean")
    flux_mean = primary.get("flux_hessian_delta", {}).get("mean")
    if real_pass > local_pass and wins >= 50 and strict_015 >= 25 and align_mean is not None and align_mean >= 0.0 and flux_mean is not None and flux_mean > 0.15:
        status = "targeted_organelle_bridge_survives_local_nulls_direction_only"
        interpretation = (
            "Organelle-baffle masks beat stricter local nulls strongly enough to justify a targeted regional direction-only "
            "bridge candidate. This still does not emit L2 or semantic curvature classes."
        )
    elif real_pass > 0 and wins > 0:
        status = "targeted_organelle_bridge_mixed_local_nulls_no_l1_promotion"
        interpretation = (
            "Organelle-baffle masks retain some local-null wins, but pass counts, strict margins, or tensor-Hessian deltas are "
            "not strong enough for true L1 promotion."
        )
    else:
        status = "targeted_organelle_bridge_blocked_by_local_nulls"
        interpretation = (
            "The organelle-baffle bridge signal does not survive local-null reanalysis. L1d remains a proxy and true L1 remains blocked."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 19 is targeted regional direction-only. It does not emit signed curvature, Hessian curvature classes, "
            "basin/ridge/saddle classes, leakage proof, transit proof, subjective experience, agency, spark, collapse, "
            "transfer, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 19 Targeted Organelle-Baffle L1 Bridge Probe",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- pair_count: `{payload['pair_count']}`",
        "",
        "## Region-Class Summary",
        "",
        "| class | n | real pass | local-null pass | wins | align delta | flux-Hessian delta |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cls, summary in payload["by_region_class"].items():
        lines.append(
            "| {cls} | {n} | {real} | {null} | {wins} | {align:.4f} | {flux:.4f} |".format(
                cls=cls,
                n=summary["n"],
                real=summary["real_pass_count"],
                null=summary["local_null_pass_count"],
                wins=summary["real_beats_local_null_count"],
                align=summary["alignment_delta"]["mean"] or 0.0,
                flux=summary["flux_hessian_delta"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Strict Local-Null Win Counts", ""])
    for cls, counts in payload["strict_win_counts_by_class"].items():
        lines.append(f"### {cls}")
        for key, value in counts.items():
            lines.append(f"- {key}: `{value}`")
        lines.append("")
    lines.extend(
        [
            "## Interpretation",
            "",
            payload["verdict"]["interpretation"],
            "",
            payload["verdict"]["claim_boundary"],
            "",
        ]
    )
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
    pairs = _pair_real_null(rows)
    by_region_class = _by_key(pairs, "region_class")
    by_source_family = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "source_family", min_n=2) for cls in TARGET_CLASSES}
    by_envelope = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "envelope", min_n=2) for cls in TARGET_CLASSES}
    by_region_id = {cls: _by_key([p for p in pairs if p["region_class"] == cls], "region_id", min_n=2) for cls in TARGET_CLASSES}
    strict_counts = {cls: _strict_counts([p for p in pairs if p["region_class"] == cls]) for cls in TARGET_CLASSES}
    payload = {
        "schema_id": "p28_step19_targeted_organelle_baffle_l1_bridge_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_19",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether the strongest Step-18 target class survives stricter nearby local-null reanalysis.",
        "source_report_root_ref": _rel(Path(args.report_root)),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "failure_count": len(failures),
        "failures": failures,
        "target_classes": list(TARGET_CLASSES),
        "local_null_policy": {
            "null_type": "local_nearby_no_wrap_same_shape",
            "selection": "choose nearby no-wrap offset preserving at least 82 percent area and minimizing target, same-class, and all-region overlap",
            "promotion_gate": "real masks must beat local nulls; strict wins must survive at 0.15 or 0.20; tensor-Hessian alignment delta must be non-negative or remain explicitly exploratory",
        },
        "row_count": len(rows),
        "pair_count": len(pairs),
        "by_region_class": by_region_class,
        "by_source_family": by_source_family,
        "by_envelope": by_envelope,
        "by_region_id": by_region_id,
        "strict_win_counts_by_class": strict_counts,
        "status_counts": {
            "real": dict(Counter(row["bridge_status"] for row in rows if not row["null"])),
            "local_null": dict(Counter(row["bridge_status"] for row in rows if row["null"])),
        },
        "pairs": pairs,
    }
    payload["verdict"] = _verdict(payload)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step19_targeted_organelle_baffle_l1_bridge_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
