#!/usr/bin/env python3
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_analyze_step9_g3_g4_region_gates import _masks  # noqa: E402
from p29_build_step24_fingerprint_continuation_masks import (  # noqa: E402
    _geometry_affinity,
    _load_npz_array,
    _top_k,
    _weighted_fingerprint,
)


OUT_ROOT = ROOT / "outputs/p29/step27-structure-tracking-gate-v1"
S0_STATE = ROOT / "outputs/p26/p26h-stage-a-fields-512/cell_4_stable_withtransit/init_field.npz"
LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"
TARGET_REGION = "east_organelle_pressure_baffle"
AREA = 113

STATES = {
    2701: {
        "S3": ROOT / "outputs/p29/step13e1-fixed-absolute-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701_r2/P_at_S2/native_c_checkpoints/v22-v22-seed-2701-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2701-step600-declared_checkpoint-eeb66041.npz",
        "S3_delay600": ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2701/delay600_recovery/native_c_checkpoints/v22-v22-seed-2701-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2701-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2701-step600-S1-eeb66041.npz",
    },
    2702: {
        "S3": ROOT / "outputs/p29/step18-seed-replication-v1/seed2702/13e1_curvature_fixed/P_at_S2/native_c_checkpoints/v22-v22-seed-2702-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2702-step600-declared_checkpoint-eeb66041.npz",
        "S3_delay600": ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2702/delay600_recovery/native_c_checkpoints/v22-v22-seed-2702-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2702-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2702-step600-S1-eeb66041.npz",
    },
    2703: {
        "S3": ROOT / "outputs/p29/step20-evolved-pocket-support-v1/seed2703/13e1_curvature_fixed/P_at_S2/native_c_checkpoints/v22-v22-seed-2703-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2703-step600-declared_checkpoint-eeb66041.npz",
        "S3_delay600": ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1/seed2703/delay600_recovery/native_c_checkpoints/v22-v22-seed-2703-nx-512-ny-512-steps-600/p29c-native-C-v22-v22-seed-2703-nx-512-ny-512-steps-600-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2703-step600-S1-eeb66041.npz",
    },
}

FIXED_MASKS = {
    2701: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/masks/pressure_baffle_seed2701__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/masks/pressure_baffle_seed2701__fingerprint_geometry_times_laterC.npz",
    },
    2702: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/masks/pressure_baffle_seed2702__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/masks/pressure_baffle_seed2702__fingerprint_geometry_times_laterC.npz",
    },
    2703: {
        "geometry_only": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/masks/pressure_baffle_seed2703__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/masks/pressure_baffle_seed2703__fingerprint_geometry_times_laterC.npz",
    },
}


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _centroid(mask: np.ndarray) -> tuple[float, float]:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return (float("nan"), float("nan"))
    return (float((np.mean(xs) + 0.5) / mask.shape[1]), float((np.mean(ys) + 0.5) / mask.shape[0]))


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = np.logical_or(a, b)
    if not np.any(union):
        return 0.0
    return float(np.sum(np.logical_and(a, b)) / np.sum(union))


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return float(np.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2))


def _mask_metrics(c: np.ndarray, region: np.ndarray, mask: np.ndarray, affinity: np.ndarray) -> dict[str, Any]:
    mass = float(np.sum(c[mask]))
    region_mass = float(np.sum(c[region]))
    return {
        "area": int(np.sum(mask)),
        "centroid_xy": list(_centroid(mask)),
        "mass": mass,
        "region_mass": region_mass,
        "mass_fraction_of_region": float(mass / max(region_mass, 1e-12)),
        "mean_C": float(np.mean(c[mask])) if np.any(mask) else 0.0,
        "region_mean_C": float(np.mean(c[region])) if np.any(region) else 0.0,
        "fingerprint_affinity_mean": float(np.mean(affinity[mask])) if np.any(mask) else 0.0,
    }


def _best_masks(c: np.ndarray, region: np.ndarray, affinity: np.ndarray) -> dict[str, np.ndarray]:
    later_nonnegative = np.clip(c, 0.0, None)
    if float(np.max(later_nonnegative[region])) > 0.0:
        later_scaled = later_nonnegative / float(np.max(later_nonnegative[region]))
    else:
        later_scaled = later_nonnegative
    return {
        "geometry_only_best": _top_k(affinity, region, AREA),
        "geometry_times_C_best": _top_k(affinity * later_scaled, region, AREA),
        "high_C_best": _top_k(later_nonnegative, region, AREA),
    }


def main() -> int:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    c0 = _load_npz_array(S0_STATE, "C0").astype(np.float64)
    region = _masks(LANDSCAPE, ny=c0.shape[0], nx=c0.shape[1], region_ids={TARGET_REGION})[TARGET_REGION]
    fp = _weighted_fingerprint(c0, region, regularization=1e-5)
    affinity = _geometry_affinity(c0.shape, fp)

    rows = []
    for seed, paths in STATES.items():
        s3 = _load_npz_array(paths["S3"], "C0").astype(np.float64)
        delayed = _load_npz_array(paths["S3_delay600"], "C0").astype(np.float64)
        for policy, fixed_path in FIXED_MASKS[seed].items():
            fixed = _load_npz_array(fixed_path, "mask").astype(bool)
            s3_best = _best_masks(s3, region, affinity)
            delayed_best = _best_masks(delayed, region, affinity)
            fixed_metrics_s3 = _mask_metrics(s3, region, fixed, affinity)
            fixed_metrics_delay = _mask_metrics(delayed, region, fixed, affinity)
            row = {
                "seed": seed,
                "policy": policy,
                "fixed_mask_npz": _rel(fixed_path),
                "source_s3_npz": _rel(paths["S3"]),
                "delay600_npz": _rel(paths["S3_delay600"]),
                "fixed_mask_s3": fixed_metrics_s3,
                "fixed_mask_delay600": fixed_metrics_delay,
                "fixed_mass_retention_ratio": float(fixed_metrics_delay["mass"] / max(fixed_metrics_s3["mass"], 1e-12)),
                "fixed_region_mass_retention_ratio": float(fixed_metrics_delay["region_mass"] / max(fixed_metrics_s3["region_mass"], 1e-12)),
                "best_masks": {},
            }
            for name, mask in delayed_best.items():
                metrics = _mask_metrics(delayed, region, mask, affinity)
                metrics["jaccard_with_fixed_mask"] = _jaccard(mask, fixed)
                metrics["centroid_shift_from_fixed_s3"] = _dist(tuple(fixed_metrics_s3["centroid_xy"]), tuple(metrics["centroid_xy"]))
                metrics["jaccard_with_s3_same_selector"] = _jaccard(mask, s3_best[name])
                metrics["centroid_shift_from_s3_same_selector"] = _dist(_centroid(mask), _centroid(s3_best[name]))
                row["best_masks"][name] = metrics
            fixed_stable = (
                row["fixed_mass_retention_ratio"] >= 0.5
                and row["fixed_region_mass_retention_ratio"] >= 0.5
                and row["best_masks"]["geometry_only_best"]["jaccard_with_fixed_mask"] >= 0.5
            )
            trackable = any(metrics["jaccard_with_fixed_mask"] >= 0.25 for metrics in row["best_masks"].values())
            row["gate"] = {
                "fixed_mask_delay_interpretation_allowed": fixed_stable,
                "tracked_best_match_required": not fixed_stable,
                "trackable_under_best_match": trackable,
                "reason_codes": []
                if fixed_stable
                else ["fixed_mask_structure_not_stable_under_delay600"],
            }
            rows.append(row)

    fixed_allowed = sum(1 for row in rows if row["gate"]["fixed_mask_delay_interpretation_allowed"])
    trackable = sum(1 for row in rows if row["gate"]["trackable_under_best_match"])
    summary = {
        "schema_name": "P29Step27StructureTrackingGateSummary",
        "schema_version": "1.0.0",
        "step": "29A_step27",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "target_region": TARGET_REGION,
        "area": AREA,
        "aggregate": {
            "row_count": len(rows),
            "fixed_mask_delay_interpretation_allowed_count": fixed_allowed,
            "tracked_best_match_required_count": len(rows) - fixed_allowed,
            "trackable_under_best_match_count": trackable,
        },
        "verdict": (
            "fixed_mask_delay_claim_blocked_tracking_required"
            if fixed_allowed < len(rows)
            else "fixed_mask_delay_claim_allowed"
        ),
        "rows": rows,
        "claim_boundary": {
            "same_object_persistence_claim_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "purpose": "gate delayed-window interpretation before stronger G5/G6 persistence claims",
        },
    }
    json_path = OUT_ROOT / "p29_step27_structure_tracking_gate_summary_v1.json"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    md = [
        "# P29 Step 27 - Structure-Stability and Tracking Gate",
        "",
        "Verdict:",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "Aggregate:",
        "",
        "```text",
        f"rows: {len(rows)}",
        f"fixed-mask delay interpretation allowed: {fixed_allowed}",
        f"tracked best-match required: {len(rows) - fixed_allowed}",
        f"trackable under best-match: {trackable}",
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        md.extend(
            [
                "```text",
                f"seed {row['seed']} / {row['policy']}:",
                f"  fixed mass retention ratio {row['fixed_mass_retention_ratio']:.6f}",
                f"  fixed region mass retention ratio {row['fixed_region_mass_retention_ratio']:.6f}",
                f"  geometry_only_best jaccard with fixed {row['best_masks']['geometry_only_best']['jaccard_with_fixed_mask']:.6f}",
                f"  geometry_times_C_best jaccard with fixed {row['best_masks']['geometry_times_C_best']['jaccard_with_fixed_mask']:.6f}",
                f"  high_C_best jaccard with fixed {row['best_masks']['high_C_best']['jaccard_with_fixed_mask']:.6f}",
                f"  gate {row['gate']}",
                "```",
                "",
            ]
        )
    md.extend(
        [
            "Interpretation:",
            "",
            "```text",
            "If fixed-mask structure is not stable, Step 26 delay margins are fixed-area delayed replay diagnostics, not evidence for persistence of the same structure.",
            "```",
            "",
        ]
    )
    (OUT_ROOT / "p29_step27_structure_tracking_gate_summary_v1.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[P29_STEP27] summary={_rel(json_path)} verdict={summary['verdict']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
