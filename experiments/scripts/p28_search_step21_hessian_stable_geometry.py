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
from p28_probe_step19_targeted_organelle_baffle_l1_bridge import _local_null_mask  # noqa: E402
from p28_run_step14_l1d_structure_tensor_diagnostic import _entries, _tensor_fields  # noqa: E402


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_STEP20_SUMMARY = ROOT / "experiments/configs/p28_step20_targeted_organelle_readback_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step21-hessian-stable-geometry-search-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search existing P28 artifacts for Hessian-stable geometry-first targets.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--step20-summary", default=str(DEFAULT_STEP20_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--include-step20-512", action="store_true", default=True)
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


def _extend_step20_entries(entries: list[dict[str, Any]], step20_summary: Path, include: bool) -> list[dict[str, Any]]:
    if not include or not step20_summary.exists():
        return entries
    payload = json.loads(step20_summary.read_text(encoding="utf-8"))
    for run in payload.get("runs", []):
        if run.get("status") != "pass" or not run.get("field_dump"):
            continue
        entries.append(
            {
                "entry_id": f"step20::{run['run_id']}",
                "source": "step20_512_high_cadence",
                "group_id": "step20_targeted_organelle_probe",
                "run_id": run["run_id"],
                "lane_id": run["alias_id"],
                "seed": run["seed"],
                "field_dump_ref": run["field_dump"],
                "landscape_ref": run["landscape_ref"],
                "grid_label": "512_high_cadence",
                "runtime_envelope": {
                    "readback_interval": payload.get("readback_override", {}).get("RC_READBACK_FIELD_INTERVAL"),
                    "step_id": "step_20",
                },
            }
        )
    return entries


def _hessian_fields(c: np.ndarray, radius: int) -> dict[str, np.ndarray]:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    abs_hi = np.abs(lam_hi)
    abs_lo = np.abs(lam_lo)
    strength = np.maximum(abs_hi, abs_lo)
    weak = np.minimum(abs_hi, abs_lo)
    anisotropy = np.clip((strength - weak) / (strength + weak + 1e-12), 0.0, 1.0)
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


def _source_context(entry: dict[str, Any]) -> dict[str, str]:
    run_id = str(entry.get("run_id", ""))
    group_id = str(entry.get("group_id", ""))
    source_family = group_id
    envelope = "not_envelope_matrix"
    cell_family = "not_cell_envelope"
    if "__" in run_id:
        parts = run_id.split("__")
        if len(parts) >= 2 and parts[1].startswith("E"):
            cell_family = parts[0]
            envelope = parts[1]
            source_family = f"{group_id}::{cell_family}"
    return {"source_family": source_family, "envelope": envelope, "cell_family": cell_family}


def _geometry_row(
    entry: dict[str, Any],
    region: dict[str, Any],
    *,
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
    weight = np.where(
        geometry_gate,
        h2["strength"] * h2["anisotropy"] * tensor["anisotropy_confidence"],
        0.0,
    )
    mask_area = float(np.sum(mask2))
    eligible_fraction = float(np.sum(geometry_gate) / (mask_area * h2["strength"].shape[0])) if mask_area > 0 else 0.0
    hessian_stability = _weighted_mean(hessian_stability_adjacent, weight)
    hessian_long_stability = _weighted_mean(h14, weight)
    hessian_anisotropy = _weighted_mean(h2["anisotropy"], weight)
    tensor_stability = _weighted_mean(tensor["direction_stability_adjacent"], weight)
    tensor_hessian_alignment = _weighted_mean(tensor_hessian, weight)
    geometry_status = (
        eligible_fraction >= 0.05
        and hessian_stability >= 0.85
        and hessian_anisotropy >= 0.30
        and tensor_stability >= 0.85
        and tensor_hessian_alignment >= 0.75
    )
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
        "claim_boundary": "geometry_first_no_flux_no_curvature_class",
    }
    row.update(_source_context(entry))
    if null_meta:
        row["local_null_metadata"] = null_meta
    return row


def _run_entry(entry: dict[str, Any]) -> list[dict[str, Any]]:
    with np.load(ROOT / entry["field_dump_ref"]) as npz:
        _jx, _jy, gx, gy, c, _steps = _step_aligned_arrays(npz)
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
        rows.append(_geometry_row(entry, region, tensor=tensor, h1=h1, h2=h2, h4=h4, mask2=region["mask"], null=False))
        local_mask, local_meta = _local_null_mask(region, regions)
        rows.append(
            _geometry_row(
                entry,
                region,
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
            "real_status": real["geometry_status"],
            "local_null_status": null["geometry_status"],
            "real_hessian_stability": real["hessian_direction_stability_adjacent"],
            "local_null_hessian_stability": null["hessian_direction_stability_adjacent"],
            "hessian_stability_delta": real["hessian_direction_stability_adjacent"] - null["hessian_direction_stability_adjacent"],
            "real_tensor_hessian_alignment": real["tensor_hessian_direction_alignment"],
            "local_null_tensor_hessian_alignment": null["tensor_hessian_direction_alignment"],
            "tensor_hessian_delta": real["tensor_hessian_direction_alignment"] - null["tensor_hessian_direction_alignment"],
            "real_hessian_anisotropy": real["hessian_anisotropy_mean"],
            "local_null_hessian_anisotropy": null["hessian_anisotropy_mean"],
            "hessian_anisotropy_delta": real["hessian_anisotropy_mean"] - null["hessian_anisotropy_mean"],
            "real_geometry_eligible_fraction": real["geometry_eligible_fraction"],
            "local_null_geometry_eligible_fraction": null["geometry_eligible_fraction"],
            "local_null_metadata": null.get("local_null_metadata", {}),
        }
        item["real_beats_local_null_geometry"] = (
            item["real_status"] == "pass"
            and item["hessian_stability_delta"] >= 0.05
            and item["tensor_hessian_delta"] >= 0.05
            and item["hessian_anisotropy_delta"] >= -0.05
        )
        pairs.append(item)
    return pairs


def _summarize(items: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "n": len(items),
        "real_pass_count": sum(1 for item in items if item["real_status"] == "pass"),
        "local_null_pass_count": sum(1 for item in items if item["local_null_status"] == "pass"),
        "real_beats_local_null_count": sum(1 for item in items if item["real_beats_local_null_geometry"]),
        "hessian_stability_delta": _stats([item["hessian_stability_delta"] for item in items]),
        "tensor_hessian_delta": _stats([item["tensor_hessian_delta"] for item in items]),
        "hessian_anisotropy_delta": _stats([item["hessian_anisotropy_delta"] for item in items]),
        "real_hessian_stability": _stats([item["real_hessian_stability"] for item in items]),
        "real_tensor_hessian_alignment": _stats([item["real_tensor_hessian_alignment"] for item in items]),
        "real_hessian_anisotropy": _stats([item["real_hessian_anisotropy"] for item in items]),
        "real_geometry_eligible_fraction": _stats([item["real_geometry_eligible_fraction"] for item in items]),
        "local_null_target_overlap": _stats([item["local_null_metadata"].get("target_overlap_fraction") for item in items]),
        "local_null_same_class_overlap": _stats([item["local_null_metadata"].get("same_class_overlap_fraction") for item in items]),
        "local_null_all_region_overlap": _stats([item["local_null_metadata"].get("all_region_overlap_fraction") for item in items]),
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


def _top_candidates(pairs: list[dict[str, Any]], *, limit: int = 40) -> list[dict[str, Any]]:
    candidates = [p for p in pairs if p["real_status"] == "pass"]
    candidates.sort(
        key=lambda p: (
            p["real_beats_local_null_geometry"],
            p["tensor_hessian_delta"],
            p["hessian_stability_delta"],
            p["real_tensor_hessian_alignment"],
        ),
        reverse=True,
    )
    return candidates[:limit]


def _verdict(summary: dict[str, Any]) -> dict[str, str]:
    real_pass = int(summary["overall"]["real_pass_count"])
    wins = int(summary["overall"]["real_beats_local_null_count"])
    if wins >= 25:
        status = "hessian_stable_targets_found_true_L1_test_ready"
        interpretation = (
            "Existing artifacts contain enough geometry-first Hessian-stable targets that beat local nulls to justify a true-L1 "
            "flux-alignment test over those targets."
        )
    elif real_pass > 0 and wins > 0:
        status = "hessian_stable_targets_partial_requires_targeted_design"
        interpretation = (
            "Some regions pass geometry-first gates and beat local nulls, but support is too sparse for immediate true-L1 testing. "
            "Use the top candidates to design or search cleaner Hessian-stable geometries."
        )
    elif real_pass > 0:
        status = "only_L1d_stable_no_Hessian_targets"
        interpretation = (
            "Some regions pass real geometry gates, but they do not beat local nulls. L1d remains the stable layer; true Hessian "
            "L1 needs new geometry design."
        )
    else:
        status = "requires_new_geometry_design"
        interpretation = (
            "No existing regions pass the geometry-first Hessian-stability gates. True L1 requires purpose-built Hessian-stable "
            "calibration geometry."
        )
    return {
        "status": status,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 21 is geometry-first and no-flux. It does not emit true L1 flux alignment, L2 curvature classes, leakage proof, "
            "transit proof, subjective experience, agency, spark, collapse, transfer, or PyGRC-equivalent event semantics."
        ),
    }


def _markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 21 Hessian-Stable Geometry Search",
        "",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- verdict: `{payload['verdict']['status']}`",
        f"- pair_count: `{payload['pair_count']}`",
        f"- failure_count: `{payload['failure_count']}`",
        "",
        "## Overall",
        "",
        "| n | real pass | local-null pass | real beats local null | hessian stability delta | tensor-Hessian delta |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    overall = payload["overall"]
    lines.append(
        "| {n} | {real} | {null} | {wins} | {hs:.4f} | {th:.4f} |".format(
            n=overall["n"],
            real=overall["real_pass_count"],
            null=overall["local_null_pass_count"],
            wins=overall["real_beats_local_null_count"],
            hs=overall["hessian_stability_delta"]["mean"] or 0.0,
            th=overall["tensor_hessian_delta"]["mean"] or 0.0,
        )
    )
    lines.extend(
        [
            "",
            "## Top Region Classes",
            "",
            "| class | n | real pass | local-null pass | wins | real tensor-Hessian | tensor-Hessian delta |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for cls, item in list(payload["by_region_class"].items())[:12]:
        lines.append(
            "| {cls} | {n} | {real} | {null} | {wins} | {rth:.4f} | {dth:.4f} |".format(
                cls=cls,
                n=item["n"],
                real=item["real_pass_count"],
                null=item["local_null_pass_count"],
                wins=item["real_beats_local_null_count"],
                rth=item["real_tensor_hessian_alignment"]["mean"] or 0.0,
                dth=item["tensor_hessian_delta"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", payload["verdict"]["interpretation"], "", payload["verdict"]["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    entries = _entries(Path(args.report_root), Path(args.step12_summary), args.include_step12_512)
    entries = _extend_step20_entries(entries, Path(args.step20_summary), args.include_step20_512)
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
    pairs = _pair_rows(rows)
    overall = _summarize(pairs)
    payload = {
        "schema_id": "p28_step21_hessian_stable_geometry_search_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_21",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Find geometry-first Hessian-stable targets before any true-L1 flux alignment test.",
        "source_report_root_ref": _rel(Path(args.report_root)),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "step20_summary_ref": _rel(Path(args.step20_summary)) if args.include_step20_512 else None,
        "geometry_gate_policy": {
            "ordering": "G0-G4 before any flux-alignment test",
            "hessian_scales": "box-smoothed radii 1, 2, and 4",
            "G1_hessian_scale_stability": "weighted adjacent Hessian direction stability >= 0.85",
            "G2_curvature_channel": "Hessian anisotropy mean >= 0.30 and regional eligible fraction >= 0.05",
            "G3_tensor_hessian_agreement": "tensor-Hessian direction alignment >= 0.75",
            "G4_local_null_geometry_control": "real geometry mask beats local null by >= 0.05 on Hessian stability and tensor-Hessian agreement",
            "flux_use": "not used in Step 21 gates",
        },
        "entry_count": len(entries),
        "row_count": len(rows),
        "pair_count": len(pairs),
        "failure_count": len(failures),
        "failures": failures,
        "overall": overall,
        "by_region_class": _by_key(pairs, "region_class"),
        "by_source_family": _by_key(pairs, "source_family", min_n=3),
        "by_envelope": _by_key(pairs, "envelope", min_n=3),
        "by_region_id": _by_key(pairs, "region_id", min_n=3),
        "top_candidate_pairs": _top_candidates(pairs),
        "status_counts": {
            "real": dict(Counter(row["geometry_status"] for row in rows if not row["null"])),
            "local_null": dict(Counter(row["geometry_status"] for row in rows if row["null"])),
        },
    }
    payload["verdict"] = _verdict(payload)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step21_hessian_stable_geometry_search_summary.md").write_text(_markdown(payload), encoding="utf-8")
    return payload


def main() -> int:
    args = _parse_args()
    payload = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": payload["verdict"]["status"]}, indent=2))
    return 0 if payload["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
