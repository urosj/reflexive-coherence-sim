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
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries, _shift_mask, _tensor_fields  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step17-l1d-to-l1-direction-bridge-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step17_l1d_to_l1_direction_bridge_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe L1d-gated Hessian direction bridge feasibility.")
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


def _axial_mean(vx: np.ndarray, vy: np.ndarray, weight: np.ndarray) -> tuple[float, float, float]:
    total = float(np.sum(weight))
    if total <= 0.0:
        return 1.0, 0.0, 0.0
    # Axial orientation: theta and theta+pi are equivalent. Average double-angle.
    cos2 = vx * vx - vy * vy
    sin2 = 2.0 * vx * vy
    c = float(np.sum(weight * cos2) / total)
    s = float(np.sum(weight * sin2) / total)
    strength = math.sqrt(c * c + s * s)
    angle = 0.5 * math.atan2(s, c)
    return math.cos(angle), math.sin(angle), strength


def _hessian_direction_fields(c: np.ndarray) -> dict[str, np.ndarray]:
    # Radius 2 matches the emitted L1d tensor orientation scale.
    field = _box_smooth(c, 2)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    abs_hi = np.abs(lam_hi)
    abs_lo = np.abs(lam_lo)
    strength = np.maximum(abs_hi, abs_lo)
    anisotropy = np.clip((strength - np.minimum(abs_hi, abs_lo)) / (strength + np.minimum(abs_hi, abs_lo) + 1e-12), 0.0, 1.0)
    threshold = max(float(np.nanpercentile(strength, 65.0)), 1e-9)
    eligible = (strength >= threshold) & (anisotropy >= 0.25)
    return {
        "vx": vx,
        "vy": vy,
        "strength": strength,
        "anisotropy": anisotropy,
        "eligible": eligible,
        "strength_threshold": np.asarray(threshold),
    }


def _region_bridge_row(
    entry: dict[str, Any],
    region: dict[str, Any],
    *,
    jx: np.ndarray,
    jy: np.ndarray,
    tensor: dict[str, np.ndarray],
    hessian: dict[str, np.ndarray],
    mask2: np.ndarray,
    null: bool,
) -> dict[str, Any]:
    mask = mask2[None, :, :]
    jmag = np.sqrt(jx * jx + jy * jy)
    tensor_gate = (tensor["direction_stability_adjacent"] >= 0.85) & (tensor["anisotropy_confidence"] >= 0.10)
    hessian_gate = hessian["eligible"]
    eligible = mask.astype(bool) & tensor_gate & hessian_gate & (jmag > 1e-8)
    eligible_weight = jmag * hessian["strength"] * hessian["anisotropy"] * tensor["anisotropy_confidence"]
    eligible_weight = np.where(eligible, eligible_weight, 0.0)
    eligible_weight_sum = float(np.sum(eligible_weight))
    mask_area = float(np.sum(mask2))
    eligible_fraction = float(np.sum(eligible) / eligible.size) if eligible.size else 0.0
    region_eligible_fraction = float(np.sum(eligible) / (mask_area * jx.shape[0])) if mask_area > 0 else 0.0

    tx, ty, tensor_coherence = _axial_mean(tensor["vx"], tensor["vy"], eligible_weight)
    hx, hy, hessian_coherence = _axial_mean(hessian["vx"], hessian["vy"], eligible_weight)
    tensor_hessian_alignment = abs(tx * hx + ty * hy)
    flux_tensor = ((jx * tensor["vx"] + jy * tensor["vy"]) ** 2) / (jmag * jmag + 1e-12)
    flux_hessian = ((jx * hessian["vx"] + jy * hessian["vy"]) ** 2) / (jmag * jmag + 1e-12)
    flux_tensor_alignment = _weighted_mean(flux_tensor, eligible_weight)
    flux_hessian_alignment = _weighted_mean(flux_hessian, eligible_weight)
    pass_status = (
        eligible_weight_sum > 0.0
        and region_eligible_fraction >= 0.02
        and tensor_coherence >= 0.25
        and hessian_coherence >= 0.20
        and tensor_hessian_alignment >= 0.75
        and flux_tensor_alignment >= 0.50
        and flux_hessian_alignment >= 0.50
    )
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
        "null": null,
        "mask_area_pixels": mask_area,
        "eligible_weight_sum": eligible_weight_sum,
        "eligible_fraction": eligible_fraction,
        "region_eligible_fraction": region_eligible_fraction,
        "tensor_region_orientation_coherence": tensor_coherence,
        "hessian_region_orientation_coherence": hessian_coherence,
        "tensor_hessian_direction_alignment": tensor_hessian_alignment,
        "flux_tensor_alignment": flux_tensor_alignment,
        "flux_hessian_alignment": flux_hessian_alignment,
        "bridge_status": "pass" if pass_status else "fail",
        "claim_boundary": "regional_direction_only_no_curvature_class",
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
        if region["region_id"] == "whole_field":
            continue
        rows.append(_region_bridge_row(entry, region, jx=jx, jy=jy, tensor=tensor, hessian=hessian, mask2=region["mask"], null=False))
        rows.append(
            _region_bridge_row(
                entry,
                region,
                jx=jx,
                jy=jy,
                tensor=tensor,
                hessian=hessian,
                mask2=_shift_mask(region["mask"]),
                null=True,
            )
        )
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
        pairs.append(
            {
                "entry_id": entry_id,
                "group_id": real["group_id"],
                "run_id": real["run_id"],
                "region_id": region_id,
                "region_class": real["region_class"],
                "grid_label": real["grid_label"],
                "real_status": real["bridge_status"],
                "null_status": null["bridge_status"],
                "real_tensor_hessian_alignment": real["tensor_hessian_direction_alignment"],
                "null_tensor_hessian_alignment": null["tensor_hessian_direction_alignment"],
                "alignment_delta": real["tensor_hessian_direction_alignment"] - null["tensor_hessian_direction_alignment"],
                "real_flux_hessian_alignment": real["flux_hessian_alignment"],
                "null_flux_hessian_alignment": null["flux_hessian_alignment"],
                "flux_hessian_delta": real["flux_hessian_alignment"] - null["flux_hessian_alignment"],
                "real_region_eligible_fraction": real["region_eligible_fraction"],
                "null_region_eligible_fraction": null["region_eligible_fraction"],
                "real_beats_null": (
                    real["bridge_status"] == "pass"
                    and real["tensor_hessian_direction_alignment"] >= null["tensor_hessian_direction_alignment"] + 0.05
                    and real["flux_hessian_alignment"] >= null["flux_hessian_alignment"] + 0.05
                ),
            }
        )
    return pairs


def _summaries(rows: list[dict[str, Any]], pairs: list[dict[str, Any]]) -> dict[str, Any]:
    real = [row for row in rows if not row["null"]]
    null = [row for row in rows if row["null"]]
    real_pass = [row for row in real if row["bridge_status"] == "pass"]
    null_pass = [row for row in null if row["bridge_status"] == "pass"]
    by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for pair in pairs:
        by_class[pair["region_class"]].append(pair)
    class_summary = {}
    for cls, items in sorted(by_class.items()):
        class_summary[cls] = {
            "n": len(items),
            "real_pass_count": sum(1 for item in items if item["real_status"] == "pass"),
            "null_pass_count": sum(1 for item in items if item["null_status"] == "pass"),
            "real_beats_null_count": sum(1 for item in items if item["real_beats_null"]),
            "alignment_delta": _stats([item["alignment_delta"] for item in items]),
            "flux_hessian_delta": _stats([item["flux_hessian_delta"] for item in items]),
        }
    return {
        "row_count": len(rows),
        "real_row_count": len(real),
        "null_row_count": len(null),
        "real_pass_count": len(real_pass),
        "null_pass_count": len(null_pass),
        "pair_count": len(pairs),
        "real_beats_null_count": sum(1 for item in pairs if item["real_beats_null"]),
        "real_tensor_hessian_alignment": _stats([row["tensor_hessian_direction_alignment"] for row in real_pass]),
        "real_flux_hessian_alignment": _stats([row["flux_hessian_alignment"] for row in real_pass]),
        "real_region_eligible_fraction": _stats([row["region_eligible_fraction"] for row in real_pass]),
        "region_class_summary": class_summary,
        "status_counts": {
            "real": dict(Counter(row["bridge_status"] for row in real)),
            "null": dict(Counter(row["bridge_status"] for row in null)),
        },
    }


def _verdict(summary: dict[str, Any]) -> dict[str, Any]:
    real_pass = int(summary["real_pass_count"])
    real_beats_null = int(summary["real_beats_null_count"])
    null_pass = int(summary["null_pass_count"])
    if real_beats_null >= 50 and real_pass > null_pass:
        status = "L1_direction_feasible_in_L1d_gated_regions"
        interpretation = (
            "L1d-gated regional Hessian direction agrees with tensor orientation and flux alignment in enough real masks, "
            "and real masks beat shifted nulls often enough to support a bounded regional L1-direction diagnostic."
        )
    elif real_pass > 0:
        status = "L1_direction_region_only_exploratory"
        interpretation = (
            "Some real regions pass the L1d-to-Hessian direction bridge, but null comparison or sample support is not strong "
            "enough for report-contract promotion. Treat as exploratory regional direction evidence."
        )
    else:
        status = "L1_direction_blocked_L1d_remains_proxy"
        interpretation = (
            "No real regions pass the L1d-to-Hessian direction bridge. L1d remains an orientation-channel proxy rather than "
            "a path to Hessian L1."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 17 is regional direction-only. It does not emit signed curvature, basin/ridge/saddle classes, leakage proof, "
            "transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    v = payload["verdict"]
    lines = [
        "# P28 Step 17 L1d-to-L1 Direction Bridge Feasibility",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{v['status']}`",
        f"- real_pass_count: `{s['real_pass_count']}`",
        f"- null_pass_count: `{s['null_pass_count']}`",
        f"- real_beats_null_count: `{s['real_beats_null_count']}`",
        "",
        "## Region-Class Bridge Summary",
        "",
        "| region class | pairs | real pass | null pass | real beats null | alignment delta mean | flux-Hessian delta mean |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for cls, item in s["region_class_summary"].items():
        lines.append(
            "| {cls} | {n} | {real} | {null} | {beats} | {align:.4f} | {flux:.4f} |".format(
                cls=cls,
                n=item["n"],
                real=item["real_pass_count"],
                null=item["null_pass_count"],
                beats=item["real_beats_null_count"],
                align=item["alignment_delta"]["mean"] or 0.0,
                flux=item["flux_hessian_delta"]["mean"] or 0.0,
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
    pairs = _pair_real_null(rows)
    summary = _summaries(rows, pairs)
    payload = {
        "schema_id": "p28_step17_l1d_to_l1_direction_bridge_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_17",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether L1d-certified regional orientation can bridge to Hessian principal-direction readback without L2 class semantics.",
        "source_report_root_ref": _rel(Path(args.report_root)),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "failure_count": len(failures),
        "failures": failures,
        "bridge_policy": {
            "scope": "regional_direction_only",
            "tensor_gate": "direction_stability_adjacent >= 0.85 and tensor anisotropy >= 0.10",
            "hessian_gate": "smoothed radius-2 Hessian strength >= 65th percentile and Hessian anisotropy >= 0.25",
            "region_pass": "eligible_fraction >= 0.02, tensor/hessian coherence gates, tensor-Hessian alignment >= 0.75, flux alignment with tensor and Hessian >= 0.50",
            "null_policy": "shifted same-area mask must not match real bridge signal for promotion",
        },
        "summary": summary,
        "verdict": _verdict(summary),
        "pairs": pairs,
    }
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step17_l1d_to_l1_direction_bridge_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
