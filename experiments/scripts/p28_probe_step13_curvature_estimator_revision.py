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
    _eig2,
    _hessian_components,
    _hessian_shape_classes,
    _step_aligned_arrays,
)


DEFAULT_REPORT_ROOT = ROOT / "outputs/p28/step7-retrospective-comparison-v1/reports"
DEFAULT_STEP12_SUMMARY = ROOT / "experiments/configs/p28_step12_512_readback_resolution_probe_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step13-curvature-estimator-revision-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step13_curvature_estimator_revision_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Probe revised P28 curvature estimators for L1/L2 salvage.")
    parser.add_argument("--report-root", default=str(DEFAULT_REPORT_ROOT))
    parser.add_argument("--step12-summary", default=str(DEFAULT_STEP12_SUMMARY))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary", default=str(DEFAULT_SUMMARY))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--include-step12-512", action="store_true", default=True)
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args()


def _rel(path: Path | str) -> str:
    p = Path(path)
    try:
        return str(p.resolve().relative_to(ROOT))
    except ValueError:
        return str(p)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _box_smooth(field: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0:
        return field.astype(np.float64, copy=False)
    total = np.zeros_like(field, dtype=np.float64)
    count = 0
    for dy in range(-radius, radius + 1):
        shifted_y = np.roll(field, dy, axis=1)
        for dx in range(-radius, radius + 1):
            total += np.roll(shifted_y, dx, axis=2)
            count += 1
    return total / float(count)


def _field_entries(report_root: Path, step12_summary: Path, *, include_step12_512: bool) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    reports = sorted(report_root.glob("*/*.json"))
    for report_path in reports:
        report = _load(report_path)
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
                "grid_label": "128",
            }
        )
    if include_step12_512 and step12_summary.exists():
        step12 = _load(step12_summary)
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
                    "grid_label": "512",
                }
            )
    return entries


def _load_arrays(field_dump_ref: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int]]:
    with np.load(ROOT / field_dump_ref) as npz:
        return _step_aligned_arrays(npz)


def _hessian_scale_data(c: np.ndarray, radius: int) -> dict[str, Any]:
    field = _box_smooth(c, radius)
    c_xx, c_xy, c_yy = _hessian_components(field)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    max_abs = np.maximum(np.abs(lam_hi), np.abs(lam_lo))
    threshold = max(float(np.nanpercentile(max_abs, 35.0)), 1e-9)
    cls = _hessian_shape_classes(lam_hi, lam_lo, threshold=threshold)
    return {
        "radius": radius,
        "threshold": threshold,
        "class": cls,
        "vx": vx,
        "vy": vy,
    }


def _compare_direction_and_class(left: dict[str, Any], right: dict[str, Any], weight: np.ndarray) -> dict[str, Any]:
    stable = np.isfinite(weight) & (weight > 1e-8)
    total = float(np.sum(weight[stable]))
    if total <= 0.0:
        return {
            "class_agreement_weighted": 0.0,
            "dominant_direction_alignment_weighted": 0.0,
            "status": "fail",
        }
    cls_agree = left["class"] == right["class"]
    dir_align = np.abs(left["vx"] * right["vx"] + left["vy"] * right["vy"])
    class_agreement = float(np.sum(weight[stable] * cls_agree[stable]) / total)
    direction_alignment = float(np.sum(weight[stable] * dir_align[stable]) / total)
    return {
        "class_agreement_weighted": class_agreement,
        "dominant_direction_alignment_weighted": direction_alignment,
        "status": "pass" if class_agreement >= 0.85 and direction_alignment >= 0.75 else "fail",
    }


def _structure_tensor_data(gx: np.ndarray, gy: np.ndarray, radius: int) -> dict[str, Any]:
    jxx = _box_smooth(gx * gx, radius)
    jxy = _box_smooth(gx * gy, radius)
    jyy = _box_smooth(gy * gy, radius)
    trace_half = 0.5 * (jxx + jyy)
    delta = np.sqrt(((jxx - jyy) * 0.5) ** 2 + jxy * jxy)
    lam_hi = trace_half + delta
    lam_lo = trace_half - delta
    vx = jxy
    vy = lam_hi - jxx
    norm = np.sqrt(vx * vx + vy * vy)
    fallback = norm < 1e-12
    vx = np.where(fallback, 1.0, vx / (norm + 1e-12))
    vy = np.where(fallback, 0.0, vy / (norm + 1e-12))
    anisotropy = (lam_hi - lam_lo) / (lam_hi + lam_lo + 1e-12)
    anisotropy = np.clip(anisotropy, 0.0, 1.0)
    return {"radius": radius, "vx": vx, "vy": vy, "anisotropy": anisotropy}


def _compare_structure_tensor(left: dict[str, Any], right: dict[str, Any], weight: np.ndarray) -> dict[str, Any]:
    confidence = np.minimum(left["anisotropy"], right["anisotropy"])
    stable_weight = weight * confidence
    stable = np.isfinite(stable_weight) & (stable_weight > 1e-8)
    total = float(np.sum(stable_weight[stable]))
    if total <= 0.0:
        return {
            "dominant_direction_alignment_weighted": 0.0,
            "anisotropy_confidence_mean": 0.0,
            "status": "fail",
        }
    align = np.abs(left["vx"] * right["vx"] + left["vy"] * right["vy"])
    direction_alignment = float(np.sum(stable_weight[stable] * align[stable]) / total)
    confidence_mean = float(np.sum(weight[stable] * confidence[stable]) / np.sum(weight[stable]))
    return {
        "dominant_direction_alignment_weighted": direction_alignment,
        "anisotropy_confidence_mean": confidence_mean,
        "status": "pass" if direction_alignment >= 0.85 and confidence_mean >= 0.10 else "fail",
    }


def _run_entry(entry: dict[str, Any]) -> dict[str, Any]:
    jx, jy, gx, gy, c, steps = _load_arrays(entry["field_dump_ref"])
    weight = np.sqrt(jx * jx + jy * jy)
    hessian = {radius: _hessian_scale_data(c, radius) for radius in (1, 2, 4)}
    hessian_pairs = {
        "box3_vs_box5": _compare_direction_and_class(hessian[1], hessian[2], weight),
        "box5_vs_box9": _compare_direction_and_class(hessian[2], hessian[4], weight),
        "box3_vs_box9": _compare_direction_and_class(hessian[1], hessian[4], weight),
    }
    tensor = {radius: _structure_tensor_data(gx, gy, radius) for radius in (1, 2, 4)}
    tensor_pairs = {
        "tensor3_vs_tensor5": _compare_structure_tensor(tensor[1], tensor[2], weight),
        "tensor5_vs_tensor9": _compare_structure_tensor(tensor[2], tensor[4], weight),
        "tensor3_vs_tensor9": _compare_structure_tensor(tensor[1], tensor[4], weight),
    }
    hessian_conservative = "pass" if all(item["status"] == "pass" for item in hessian_pairs.values()) else "fail"
    hessian_adjacent = "pass" if all(
        hessian_pairs[pair]["status"] == "pass" for pair in ("box3_vs_box5", "box5_vs_box9")
    ) else "fail"
    tensor_conservative = "pass" if all(item["status"] == "pass" for item in tensor_pairs.values()) else "fail"
    tensor_adjacent = "pass" if all(
        tensor_pairs[pair]["status"] == "pass" for pair in ("tensor3_vs_tensor5", "tensor5_vs_tensor9")
    ) else "fail"
    return {
        **entry,
        "sampled_step_count": len(steps),
        "sampled_steps_head": [int(step) for step in steps[:5]],
        "grid_shape": [int(c.shape[1]), int(c.shape[2])],
        "hessian_scale_space": {
            "radii": [1, 2, 4],
            "pair_results": hessian_pairs,
            "conservative_all_pair_status": hessian_conservative,
            "adjacent_pair_status": hessian_adjacent,
        },
        "structure_tensor_proxy": {
            "radii": [1, 2, 4],
            "pair_results": tensor_pairs,
            "conservative_all_pair_status": tensor_conservative,
            "adjacent_pair_status": tensor_adjacent,
        },
    }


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


def _pair_summary(rows: list[dict[str, Any]], section: str, metric_key: str) -> dict[str, Any]:
    pair_names = sorted({pair for row in rows for pair in row[section]["pair_results"]})
    out: dict[str, Any] = {}
    for pair in pair_names:
        items = [row[section]["pair_results"][pair] for row in rows]
        key = "dominant_direction_alignment_weighted"
        out[pair] = {
            "pass_count": sum(1 for item in items if item["status"] == "pass"),
            "fail_count": sum(1 for item in items if item["status"] == "fail"),
            key: _stats([item[key] for item in items]),
        }
        if metric_key in items[0]:
            out[pair][metric_key] = _stats([item[metric_key] for item in items])
    return out


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        groups[row["source"]].append(row)
    out: dict[str, Any] = {}
    for group, items in sorted(groups.items()):
        out[group] = {
            "n": len(items),
            "grid_label_counts": dict(Counter(str(item["grid_label"]) for item in items)),
            "hessian_conservative_pass_count": sum(
                1 for item in items if item["hessian_scale_space"]["conservative_all_pair_status"] == "pass"
            ),
            "hessian_adjacent_pass_count": sum(
                1 for item in items if item["hessian_scale_space"]["adjacent_pair_status"] == "pass"
            ),
            "structure_tensor_conservative_pass_count": sum(
                1 for item in items if item["structure_tensor_proxy"]["conservative_all_pair_status"] == "pass"
            ),
            "structure_tensor_adjacent_pass_count": sum(
                1 for item in items if item["structure_tensor_proxy"]["adjacent_pair_status"] == "pass"
            ),
        }
    return out


def _verdict(rows: list[dict[str, Any]]) -> dict[str, Any]:
    total = len(rows)
    h_cons = sum(1 for row in rows if row["hessian_scale_space"]["conservative_all_pair_status"] == "pass")
    h_adj = sum(1 for row in rows if row["hessian_scale_space"]["adjacent_pair_status"] == "pass")
    t_cons = sum(1 for row in rows if row["structure_tensor_proxy"]["conservative_all_pair_status"] == "pass")
    t_adj = sum(1 for row in rows if row["structure_tensor_proxy"]["adjacent_pair_status"] == "pass")
    if h_cons > 0:
        status = "L1_L2_feasible_with_revised_scale_space_hessian_on_subset"
        interpretation = (
            "A revised scale-space Hessian passed on at least one run subset. L1/L2 should remain gated until "
            "the pass subset is audited for scope, but Hessian-based curvature layers are no longer globally blocked."
        )
    elif h_adj > 0:
        status = "L1_L2_partial_hessian_feasibility_requires_policy_review"
        interpretation = (
            "Adjacent scale-space Hessian pairs pass on at least one run, but conservative all-pair stability does not. "
            "L1/L2 remain non-promoting pending a declared scale policy."
        )
    elif t_cons > 0 or t_adj > 0:
        status = "hessian_L1_L2_blocked_structure_tensor_direction_proxy_feasible"
        interpretation = (
            "Scale-space Hessian class stability remains blocked, but the structure-tensor direction proxy is stable on "
            "at least one subset. This supports a possible L1-direction proxy, not L2 curvature-class emission."
        )
    else:
        status = "L1_L2_blocked_after_estimator_revision_probe"
        interpretation = (
            "Neither revised Hessian scale-space nor structure-tensor proxy passes the declared stability gates. "
            "P28 should keep L1/L2 blocked and move to a different curvature design or lower the goal to L0/L3."
        )
    return {
        "status": status,
        "total_rows": total,
        "hessian_conservative_pass_count": h_cons,
        "hessian_adjacent_pass_count": h_adj,
        "structure_tensor_conservative_pass_count": t_cons,
        "structure_tensor_adjacent_pass_count": t_adj,
        "interpretation": interpretation,
        "claim_boundary": (
            "Step 13 is an estimator feasibility probe. It does not emit semantic basin/ridge/saddle claims or promote "
            "subjective experience, agency, spark, collapse, or transfer language."
        ),
    }


def _markdown(summary: dict[str, Any]) -> str:
    v = summary["verdict"]
    lines = [
        "# P28 Step 13 Curvature Estimator Revision Probe",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- row_count: `{summary['row_count']}`",
        f"- verdict: `{v['status']}`",
        f"- hessian_conservative_pass_count: `{v['hessian_conservative_pass_count']}`",
        f"- hessian_adjacent_pass_count: `{v['hessian_adjacent_pass_count']}`",
        f"- structure_tensor_conservative_pass_count: `{v['structure_tensor_conservative_pass_count']}`",
        f"- structure_tensor_adjacent_pass_count: `{v['structure_tensor_adjacent_pass_count']}`",
        "",
        "## Hessian Scale-Space Pair Summary",
        "",
        "| pair | pass | class agreement mean | direction alignment mean |",
        "|---|---:|---:|---:|",
    ]
    for pair, item in summary["hessian_pair_summary"].items():
        lines.append(
            "| {pair} | {passes} | {cls:.4f} | {direction:.4f} |".format(
                pair=pair,
                passes=item["pass_count"],
                cls=item["class_agreement_weighted"]["mean"] or 0.0,
                direction=item["dominant_direction_alignment_weighted"]["mean"] or 0.0,
            )
        )
    lines.extend(
        [
            "",
            "## Structure-Tensor Direction Proxy Pair Summary",
            "",
            "| pair | pass | direction alignment mean | anisotropy confidence mean |",
            "|---|---:|---:|---:|",
        ]
    )
    for pair, item in summary["structure_tensor_pair_summary"].items():
        lines.append(
            "| {pair} | {passes} | {direction:.4f} | {conf:.4f} |".format(
                pair=pair,
                passes=item["pass_count"],
                direction=item["dominant_direction_alignment_weighted"]["mean"] or 0.0,
                conf=item["anisotropy_confidence_mean"]["mean"] or 0.0,
            )
        )
    lines.extend(["", "## Interpretation", "", v["interpretation"], "", v["claim_boundary"], ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    report_root = Path(args.report_root)
    out_root = Path(args.out_root)
    summary_path = Path(args.summary)
    entries = _field_entries(report_root, Path(args.step12_summary), include_step12_512=args.include_step12_512)
    if args.limit:
        entries = entries[: args.limit]
    rows = []
    failures = []
    for entry in entries:
        try:
            rows.append(_run_entry(entry))
        except Exception as exc:  # noqa: BLE001
            failures.append({"entry_id": entry.get("entry_id"), "field_dump_ref": entry.get("field_dump_ref"), "error": str(exc)})
            if args.fail_fast:
                raise
    summary = {
        "schema_id": "p28_step13_curvature_estimator_revision_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_13",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Test whether revised Hessian scale-space or structure-tensor direction estimators can salvage L1/L2 feasibility.",
        "source_report_root_ref": _rel(report_root),
        "step12_summary_ref": _rel(Path(args.step12_summary)),
        "row_count": len(rows),
        "failure_count": len(failures),
        "failures": failures,
        "estimator_policy": {
            "hessian_scale_space": {
                "smoothing": "box filter before central-difference Hessian",
                "radii": [1, 2, 4],
                "class_agreement_min": 0.85,
                "dominant_direction_alignment_min": 0.75,
                "threshold": "per-scale 35th percentile max absolute Hessian eigenvalue",
            },
            "structure_tensor_proxy": {
                "smoothing": "box filter over gradC structure tensor components",
                "radii": [1, 2, 4],
                "dominant_direction_alignment_min": 0.85,
                "anisotropy_confidence_mean_min": 0.10,
                "claim_boundary": "direction proxy only; no Hessian class or semantic basin/ridge/saddle claim",
            },
        },
        "group_summary": _group_summary(rows),
        "hessian_pair_summary": _pair_summary(rows, "hessian_scale_space", "class_agreement_weighted"),
        "structure_tensor_pair_summary": _pair_summary(rows, "structure_tensor_proxy", "anisotropy_confidence_mean"),
        "verdict": _verdict(rows),
        "rows": rows,
    }
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    (out_root / "p28_step13_curvature_estimator_revision_summary.md").write_text(_markdown(summary), encoding="utf-8")
    return summary


def main() -> int:
    args = _parse_args()
    summary = run(args)
    print(json.dumps({"summary": _rel(Path(args.summary)), "verdict": summary["verdict"]["status"]}, indent=2))
    return 0 if summary["failure_count"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
