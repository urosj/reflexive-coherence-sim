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

from p30_build_step1g_operating_map import _mean_bool_downsample  # noqa: E402
from p30_build_step28_e4_replay_evolution_audit import _load_c_final, _row_stage_field_dumps  # noqa: E402
from p30_analyze_step5_c_distribution import _centroid, _distance  # noqa: E402
from p30_run_step1b_background_coherence import _region_mask  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402


DEFAULT_STEP27_MANIFEST = (
    ROOT / "outputs/p30/step27-e4-pulse-dose-ablation-v1/p30_step27_e4_pulse_dose_ablation_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step30-evolved-subpocket-evidence-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step30_evolved_subpocket_evidence_gate_v1.json"
DEFAULT_LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
TARGET_REGION = "east_organelle_pressure_baffle"
ACTIVE_NULL_REGIONS = ["west_organelle_pressure_baffle", "south_organelle_pressure_baffle"]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build P30 Step 30 evolved-subpocket evidence/comparator gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step27-manifest", type=Path, default=DEFAULT_STEP27_MANIFEST)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=TARGET_REGION)
    parser.add_argument("--active-null-regions", nargs="+", default=ACTIVE_NULL_REGIONS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    return parser.parse_args()


def _region_top_mask(arr: np.ndarray, region: np.ndarray, fraction: float = 0.10) -> np.ndarray:
    vals = np.asarray(arr[region], dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    out = np.zeros_like(region, dtype=bool)
    if vals.size == 0:
        return out
    count = max(1, int(round(vals.size * fraction)))
    threshold = float(np.partition(vals, vals.size - count)[-count])
    out[region & np.isfinite(arr) & (arr >= threshold)] = True
    return out


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    if union == 0:
        return float("nan")
    return float(np.sum(a & b) / union)


def _mean(arr: np.ndarray, mask: np.ndarray) -> float:
    if not np.any(mask):
        return float("nan")
    return float(np.nanmean(arr[mask]))


def _mask_for_region(region_id: str, landscape: Path, shape: tuple[int, int]) -> np.ndarray:
    native, _meta = _region_mask(landscape_path=landscape, region_id=region_id, ny=512, nx=512)
    return _mean_bool_downsample(native, shape)


def _continuity_score(metrics: dict[str, Any]) -> float:
    jaccard = float(metrics["region_top10_p0_p1_jaccard"])
    mass_frac = float(metrics["region_top10_mass_fraction_p1"])
    shift = float(metrics["region_top10_centroid_shift_px"])
    shift_score = 1.0 / (1.0 + max(0.0, shift) / 8.0)
    return float(0.45 * jaccard + 0.35 * mass_frac + 0.20 * shift_score)


def _region_metrics(p0: np.ndarray, p1: np.ndarray, region: np.ndarray) -> dict[str, Any]:
    top0 = _region_top_mask(p0, region)
    top1 = _region_top_mask(p1, region)
    c0 = _centroid(p0, top0)
    c1 = _centroid(p1, top1)
    p1_region_mass = float(np.nansum(p1[region]))
    p1_top_mass = float(np.nansum(p1[top1]))
    metrics = {
        "region_mean_p0": _mean(p0, region),
        "region_mean_p1": _mean(p1, region),
        "region_mean_delta": _mean(p1, region) - _mean(p0, region),
        "region_top10_p0_p1_jaccard": _jaccard(top0, top1),
        "region_top10_centroid_shift_px": _distance(c0, c1),
        "region_top10_mass_fraction_p1": p1_top_mass / p1_region_mass if abs(p1_region_mass) > 1.0e-12 else float("nan"),
    }
    metrics["continuity_score"] = _continuity_score(metrics)
    metrics["tracking_candidate"] = (
        float(metrics["region_top10_p0_p1_jaccard"]) >= 0.45
        and float(metrics["region_top10_mass_fraction_p1"]) >= 0.25
        and float(metrics["region_top10_centroid_shift_px"]) <= 8.0
    )
    return metrics


def _analyze_row(row: dict[str, Any], landscape: Path, target_region: str, active_null_regions: list[str]) -> dict[str, Any]:
    dumps = _row_stage_field_dumps(row)
    p0 = _load_c_final(dumps["P_at_S0"])
    p1 = _load_c_final(dumps["P_at_S1"])
    target_mask = _mask_for_region(target_region, landscape, p0.shape)
    target_metrics = _region_metrics(p0, p1, target_mask)
    nulls = []
    for region_id in active_null_regions:
        region_mask = _mask_for_region(region_id, landscape, p0.shape)
        metrics = _region_metrics(p0, p1, region_mask)
        nulls.append({"region_id": region_id, **metrics})
    max_null_score = max(float(item["continuity_score"]) for item in nulls)
    target_score = float(target_metrics["continuity_score"])
    target_minus_max_null = target_score - max_null_score
    return {
        "row_id": row["row_id"],
        "seed": int(row["seed"]),
        "pulse_fraction_under_test": float(row.get("pulse_fraction_under_test", row.get("pulse_fraction", 0.0))),
        "profile_under_test": row.get("profile_under_test"),
        "target_region": target_region,
        "target_metrics": target_metrics,
        "active_null_metrics": nulls,
        "target_minus_max_active_null_continuity_score": target_minus_max_null,
        "target_beats_active_null": target_minus_max_null >= 0.05,
        "target_tracking_candidate": bool(target_metrics["tracking_candidate"]),
    }


def _mean_finite(values: list[float]) -> float:
    vals = np.asarray(values, dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    return float(np.nanmean(vals)) if vals.size else float("nan")


def _summarize(rows: list[dict[str, Any]], source_manifest: Path) -> dict[str, Any]:
    row_count = len(rows)
    tracking_count = sum(1 for row in rows if row["target_tracking_candidate"])
    active_win_count = sum(1 for row in rows if row["target_beats_active_null"])
    both_count = sum(1 for row in rows if row["target_tracking_candidate"] and row["target_beats_active_null"])
    by_pulse: dict[str, Any] = {}
    for pulse in sorted({float(row["pulse_fraction_under_test"]) for row in rows}):
        sub = [row for row in rows if float(row["pulse_fraction_under_test"]) == pulse]
        by_pulse[f"{pulse:.6g}"] = {
            "row_count": len(sub),
            "tracking_candidate_count": sum(1 for row in sub if row["target_tracking_candidate"]),
            "active_null_win_count": sum(1 for row in sub if row["target_beats_active_null"]),
            "mean_target_minus_max_active_null_score": _mean_finite([
                float(row["target_minus_max_active_null_continuity_score"]) for row in sub
            ]),
            "mean_target_continuity_score": _mean_finite([
                float(row["target_metrics"]["continuity_score"]) for row in sub
            ]),
        }
    if tracking_count >= int(np.ceil(0.75 * row_count)) and active_win_count >= int(np.ceil(0.60 * row_count)):
        verdict = "evolved_subpocket_supported_against_active_nulls_non_promoting"
    elif tracking_count >= int(np.ceil(0.75 * row_count)):
        verdict = "evolved_subpocket_trackable_but_active_null_specificity_weak"
    else:
        verdict = "evolved_subpocket_evidence_insufficient"
    return {
        "schema_name": "P30Step30EvolvedSubpocketEvidenceGate",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(source_manifest),
        "rows": rows,
        "gate": {
            "row_count": row_count,
            "target_tracking_candidate_count": tracking_count,
            "target_tracking_candidate_fraction": tracking_count / row_count if row_count else 0.0,
            "active_null_win_count": active_win_count,
            "active_null_win_fraction": active_win_count / row_count if row_count else 0.0,
            "tracking_and_active_null_win_count": both_count,
            "mean_target_minus_max_active_null_continuity_score": _mean_finite([
                float(row["target_minus_max_active_null_continuity_score"]) for row in rows
            ]),
            "by_pulse_fraction": by_pulse,
            "active_null_regions": ACTIVE_NULL_REGIONS,
        },
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "evolved_subpocket_evidence_gate_only": True,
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
    summary_json = out_root / "p30_step30_evolved_subpocket_evidence_gate_summary.json"
    summary_md = out_root / "p30_step30_evolved_subpocket_evidence_gate_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    gate = summary["gate"]
    lines = [
        "# P30 Step 30 - Evolved-Subpocket Evidence and Comparator Gate",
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
        "P29 and P30 already showed that evolved high-C pockets can be more relevant than the full authored mask.",
        "Step 30 asks whether the current E4/bg0.45 evolved subpocket is justified enough to be a future experimental object.",
        "That requires both continuity and same-run active-null comparison; presence alone is not enough.",
        "```",
        "",
        "## Gate Summary",
        "",
        "```text",
        f"rows: {gate['row_count']}",
        f"target tracking candidates: {gate['target_tracking_candidate_count']} / {gate['row_count']}",
        f"active-null wins: {gate['active_null_win_count']} / {gate['row_count']}",
        f"tracking + active-null wins: {gate['tracking_and_active_null_win_count']} / {gate['row_count']}",
        f"mean target-minus-max-active-null continuity score: {_fmt(gate['mean_target_minus_max_active_null_continuity_score'])}",
        "```",
        "",
        "## Pulse Summary",
        "",
        "| pulse | rows | tracking candidates | active-null wins | mean target-null score | mean target score |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for pulse, item in gate["by_pulse_fraction"].items():
        lines.append(
            f"| {pulse} | {item['row_count']} | {item['tracking_candidate_count']} | "
            f"{item['active_null_win_count']} | {_fmt(item['mean_target_minus_max_active_null_score'])} | "
            f"{_fmt(item['mean_target_continuity_score'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            "Step 30 is an evidence gate, not a P29 retry.",
            "If active-null specificity is weak, the evolved subpocket can remain trackable but not yet authorized as a strong aftereffect target.",
            "If it passes active-null comparison, it can be handed forward only as a future P29 target candidate, not as learning evidence.",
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
        _analyze_row(row, landscape, args.target_region, list(args.active_null_regions))
        for row in manifest.get("runs", [])
        if row.get("status") == "pass"
    ]
    _write(out_root, _summarize(rows, manifest_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
