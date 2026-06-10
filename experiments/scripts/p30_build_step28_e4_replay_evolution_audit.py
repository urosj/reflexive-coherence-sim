#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_analyze_step5_c_distribution import _centroid, _distance  # noqa: E402
from p30_build_step1g_operating_map import _mean_bool_downsample  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step19_shifted_pocket_pair_replication import _dilate  # noqa: E402


DEFAULT_STEP27_MANIFEST = (
    ROOT / "outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step28-e4-replay-evolution-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step28_e4_replay_evolution_audit_v1.json"
C_FIELD_KEY = "post_core_pre_closure__C_field"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 28 replay evolution/surviving-structure audit from Step 27 artifacts.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step27-manifest", type=Path, default=DEFAULT_STEP27_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    return parser.parse_args()


def _load_c_final(field_dump: Path) -> np.ndarray:
    with np.load(field_dump) as z:
        c = np.asarray(z[C_FIELD_KEY], dtype=np.float64)
    if c.ndim != 3 or c.shape[0] == 0:
        raise ValueError(f"{field_dump} has invalid {C_FIELD_KEY} shape {c.shape}")
    return c[-1]


def _top_mask(arr: np.ndarray, fraction: float) -> np.ndarray:
    vals = np.asarray(arr, dtype=np.float64)
    finite = vals[np.isfinite(vals)]
    if finite.size == 0:
        return np.zeros_like(vals, dtype=bool)
    count = max(1, int(round(finite.size * fraction)))
    threshold = float(np.partition(finite, finite.size - count)[-count])
    return np.isfinite(vals) & (vals >= threshold)


def _mass_fraction(arr: np.ndarray, mask: np.ndarray) -> float:
    total = float(np.nansum(arr))
    if not np.isfinite(total) or abs(total) < 1.0e-12:
        return float("nan")
    return float(np.nansum(arr[mask]) / total)


def _mean(arr: np.ndarray, mask: np.ndarray) -> float:
    if not np.any(mask):
        return float("nan")
    return float(np.nanmean(arr[mask]))


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    if union == 0:
        return float("nan")
    return float(np.sum(a & b) / union)


def _overlap_fraction(mask: np.ndarray, region: np.ndarray) -> float:
    area = int(np.sum(mask))
    if area == 0:
        return float("nan")
    return float(np.sum(mask & region) / area)


def _row_stage_field_dumps(row: dict[str, Any]) -> dict[str, Path]:
    manifest = _load_json(ROOT / row["harness_manifest"])
    runs = manifest["runs"][0]["runs"]
    out: dict[str, Path] = {}
    for stage in ("P_at_S0", "P_at_S1"):
        ref = runs.get(stage, {}).get("field_dump")
        if not ref:
            raise ValueError(f"{row['row_id']} missing {stage} field dump")
        path = ROOT / ref
        if not path.exists():
            raise FileNotFoundError(path)
        out[stage] = path
    return out


def _classify(row: dict[str, Any]) -> str:
    target_delta = float(row["authored_mask_mean_delta"])
    p1_top_target = float(row["p1_top1_overlap_authored"])
    p1_top_near = float(row["p1_top1_overlap_near"])
    top_jaccard = float(row["top1_p0_p1_jaccard"])
    centroid_shift = float(row["top1_centroid_shift_px"])
    if target_delta > 0.0:
        return "authored_mask_preserved"
    if p1_top_target >= 0.10:
        return "authored_subpocket_survives"
    if p1_top_near >= 0.10:
        return "near_halo_or_edge_survives"
    if top_jaccard >= 0.25 and centroid_shift <= 12.0:
        return "migrated_but_shape_overlap_persists"
    return "authored_mask_depleted_structure_relocates"


def _analyze_row(row: dict[str, Any]) -> dict[str, Any]:
    field_dumps = _row_stage_field_dumps(row)
    sidecar = _load_json(ROOT / row["init_sidecar"])
    with np.load(ROOT / sidecar["masks_npz"]) as z:
        target_native = np.asarray(z["pocket_mask"]).astype(bool)
    p0 = _load_c_final(field_dumps["P_at_S0"])
    p1 = _load_c_final(field_dumps["P_at_S1"])
    target = _mean_bool_downsample(target_native, p0.shape)
    near = _dilate(target, 2) & ~target
    far = ~_dilate(target, 8)
    p0_top1 = _top_mask(p0, 0.01)
    p1_top1 = _top_mask(p1, 0.01)
    p0_top5 = _top_mask(p0, 0.05)
    p1_top5 = _top_mask(p1, 0.05)
    p0_c = _centroid(p0, p0_top1)
    p1_c = _centroid(p1, p1_top1)
    row_out: dict[str, Any] = {
        "row_id": row["row_id"],
        "seed": int(row["seed"]),
        "pulse_fraction_under_test": float(row.get("pulse_fraction_under_test", row.get("pulse_fraction", 0.0))),
        "profile_under_test": row.get("profile_under_test"),
        "field_dumps": {stage: _rel(path) for stage, path in field_dumps.items()},
        "authored_mask_mean_p0": _mean(p0, target),
        "authored_mask_mean_p1": _mean(p1, target),
        "authored_mask_mean_delta": _mean(p1, target) - _mean(p0, target),
        "near_mean_p0": _mean(p0, near),
        "near_mean_p1": _mean(p1, near),
        "far_mean_p0": _mean(p0, far),
        "far_mean_p1": _mean(p1, far),
        "authored_mass_fraction_p0": _mass_fraction(p0, target),
        "authored_mass_fraction_p1": _mass_fraction(p1, target),
        "near_mass_fraction_p0": _mass_fraction(p0, near),
        "near_mass_fraction_p1": _mass_fraction(p1, near),
        "top1_p0_p1_jaccard": _jaccard(p0_top1, p1_top1),
        "top5_p0_p1_jaccard": _jaccard(p0_top5, p1_top5),
        "p0_top1_overlap_authored": _overlap_fraction(p0_top1, target),
        "p1_top1_overlap_authored": _overlap_fraction(p1_top1, target),
        "p0_top1_overlap_near": _overlap_fraction(p0_top1, near),
        "p1_top1_overlap_near": _overlap_fraction(p1_top1, near),
        "p0_top1_centroid_xy": p0_c,
        "p1_top1_centroid_xy": p1_c,
        "top1_centroid_shift_px": _distance(p0_c, p1_c),
    }
    row_out["surviving_structure_class"] = _classify(row_out)
    return row_out


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "row_count": len(rows),
        "classes": dict(Counter(str(row["surviving_structure_class"]) for row in rows)),
        "mean_authored_mask_delta": _mean_finite([float(row["authored_mask_mean_delta"]) for row in rows]),
        "mean_top1_jaccard": _mean_finite([float(row["top1_p0_p1_jaccard"]) for row in rows]),
        "mean_top5_jaccard": _mean_finite([float(row["top5_p0_p1_jaccard"]) for row in rows]),
        "mean_p1_top1_overlap_authored": _mean_finite([float(row["p1_top1_overlap_authored"]) for row in rows]),
        "mean_p1_top1_overlap_near": _mean_finite([float(row["p1_top1_overlap_near"]) for row in rows]),
        "mean_top1_centroid_shift_px": _mean_finite([float(row["top1_centroid_shift_px"]) for row in rows]),
    }


def _summary(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    by_pulse: dict[str, Any] = {}
    by_profile: dict[str, Any] = {}
    by_class = dict(Counter(str(row["surviving_structure_class"]) for row in rows))
    for pulse in sorted({float(row["pulse_fraction_under_test"]) for row in rows}):
        by_pulse[f"{pulse:.6g}"] = _group([row for row in rows if float(row["pulse_fraction_under_test"]) == pulse])
    for profile in sorted({str(row["profile_under_test"]) for row in rows}):
        by_profile[profile] = _group([row for row in rows if str(row["profile_under_test"]) == profile])
    target_preserved = int(by_class.get("authored_mask_preserved", 0))
    if target_preserved:
        verdict = "e4_replay_authored_mask_partially_preserved"
    elif by_class.get("authored_subpocket_survives", 0) or by_class.get("near_halo_or_edge_survives", 0):
        verdict = "e4_replay_depletes_authored_mask_but_surviving_structure_detected"
    else:
        verdict = "e4_replay_depletes_authored_mask_structure_relocation_dominates"
    return {
        "schema_name": "P30Step28E4ReplayEvolutionAudit",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "rows": rows,
        "by_class": by_class,
        "by_pulse_fraction": by_pulse,
        "by_profile": by_profile,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "replay_evolution_audit_only": True,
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
    summary_json = out_root / "p30_step28_e4_replay_evolution_audit_summary.json"
    summary_md = out_root / "p30_step28_e4_replay_evolution_audit_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 28 - E4 Replay Evolution and Surviving-Structure Audit",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Class Counts",
        "",
        "```json",
        json.dumps(summary["by_class"], indent=2, sort_keys=True),
        "```",
        "",
        "## Pulse Summary",
        "",
        "| pulse | rows | classes | mean authored delta | mean top1 Jaccard | mean P1 top1 authored | mean P1 top1 near | mean top1 shift |",
        "|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for pulse, item in summary["by_pulse_fraction"].items():
        lines.append(
            f"| {pulse} | {item['row_count']} | {json.dumps(item['classes'], sort_keys=True)} | "
            f"{_fmt(item['mean_authored_mask_delta'])} | {_fmt(item['mean_top1_jaccard'])} | "
            f"{_fmt(item['mean_p1_top1_overlap_authored'])} | {_fmt(item['mean_p1_top1_overlap_near'])} | "
            f"{_fmt(item['mean_top1_centroid_shift_px'])} |"
        )
    lines.extend(
        [
            "",
            "## Profile Summary",
            "",
            "| profile | rows | classes | mean authored delta | mean top1 Jaccard | mean P1 top1 authored | mean P1 top1 near | mean top1 shift |",
            "|---|---:|---|---:|---:|---:|---:|---:|",
        ]
    )
    for profile, item in summary["by_profile"].items():
        lines.append(
            f"| {profile} | {item['row_count']} | {json.dumps(item['classes'], sort_keys=True)} | "
            f"{_fmt(item['mean_authored_mask_delta'])} | {_fmt(item['mean_top1_jaccard'])} | "
            f"{_fmt(item['mean_p1_top1_overlap_authored'])} | {_fmt(item['mean_p1_top1_overlap_near'])} | "
            f"{_fmt(item['mean_top1_centroid_shift_px'])} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 28 is a replay-evolution audit over Step 27 artifacts.",
            "It emits no P29 G-rung, candidate learning, or landscape-readiness claim.",
            "It does not rescue same-authored-mask preservation; it asks where support moves or persists.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    manifest_path = ROOT / args.step27_manifest if not args.step27_manifest.is_absolute() else args.step27_manifest
    manifest = _load_json(manifest_path)
    rows = [_analyze_row(row) for row in manifest.get("runs", []) if row.get("status") == "pass"]
    _write(ROOT / args.out_root if not args.out_root.is_absolute() else args.out_root, _summary(rows, manifest_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
