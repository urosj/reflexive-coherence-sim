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

from p29_analyze_step9_g3_g4_region_gates import _masks, _shifted_local_null  # noqa: E402
from p29_build_step24_fingerprint_continuation_masks import (  # noqa: E402
    _geometry_affinity,
    _load_npz_array,
    _top_k,
    _weighted_fingerprint,
)
from p29_run_step28_tracked_delayed_replay import (  # noqa: E402
    AREA,
    DELAYED_STATES,
    LANDSCAPE,
    S0_STATE,
    TARGET_REGION,
    _downsample_mask_any,
    _scaled_c,
)
from p29_run_step7_replay_harness import _rel  # noqa: E402


OUT_ROOT = ROOT / "outputs/p29/step29-local-null-audit-v1"
STEP28_SUMMARY = ROOT / "outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_summary_v1.json"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _overlap_fraction(a: np.ndarray, b: np.ndarray) -> float:
    denom = float(np.sum(a))
    if denom <= 0.0:
        return 0.0
    return float(np.sum(a & b) / denom)


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = a | b
    if not np.any(union):
        return 0.0
    return float(np.sum(a & b) / np.sum(union))


def _centroid(mask: np.ndarray) -> tuple[float, float]:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return (float("nan"), float("nan"))
    return (float((np.mean(xs) + 0.5) / mask.shape[1]), float((np.mean(ys) + 0.5) / mask.shape[0]))


def _dist(a: tuple[float, float], b: tuple[float, float]) -> float:
    return float(np.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2))


def _downsample_mean(field: np.ndarray, target_shape: tuple[int, int]) -> np.ndarray:
    if field.shape == target_shape:
        return field.astype(np.float64)
    if field.shape[0] % target_shape[0] != 0 or field.shape[1] % target_shape[1] != 0:
        raise ValueError(f"cannot downsample field shape {field.shape} to {target_shape}")
    fy = field.shape[0] // target_shape[0]
    fx = field.shape[1] // target_shape[1]
    return field.reshape(target_shape[0], fy, target_shape[1], fx).mean(axis=(1, 3))


def _mask_stats(field: np.ndarray, mask: np.ndarray) -> dict[str, float | int]:
    if not np.any(mask):
        return {"area": 0, "sum": 0.0, "mean": 0.0, "max": 0.0}
    return {
        "area": int(np.sum(mask)),
        "sum": float(np.sum(field[mask])),
        "mean": float(np.mean(field[mask])),
        "max": float(np.max(field[mask])),
    }


def _selector_mask(selector: str, c: np.ndarray, region: np.ndarray, affinity: np.ndarray) -> np.ndarray:
    if selector == "geometry_times_C_best":
        return _top_k(affinity * _scaled_c(c, region), region, AREA)
    if selector == "high_C_best":
        return _top_k(np.clip(c, 0.0, None), region, AREA)
    if selector == "geometry_only_best":
        return _top_k(affinity, region, AREA)
    raise ValueError(f"unsupported selector {selector!r}")


def _classify(row: dict[str, Any]) -> tuple[str, list[str]]:
    reasons = []
    shifted_fraction_same_scaffold = row["shifted_overlap"]["fraction_inside_authored_target_region"]
    shifted_overlap_delayed_high_c = row["shifted_overlap"]["jaccard_with_delayed_high_C_best"]
    shifted_c_ratio = row["delayed_C_context"]["shifted_mean_over_target_mean"]
    target_minus_shifted = row["step28_metrics"]["target_minus_shifted_C_response_delta"]
    if shifted_fraction_same_scaffold >= 0.50:
        reasons.append("shifted_null_samples_same_authored_scaffold")
    if shifted_overlap_delayed_high_c >= 0.25:
        reasons.append("shifted_null_overlaps_delayed_high_C_pocket")
    if shifted_c_ratio >= 1.25:
        reasons.append("shifted_null_has_higher_delayed_C_context")
    if reasons:
        return "shifted_local_null_confounded", reasons
    if target_minus_shifted is not None and target_minus_shifted < 0.05:
        reason = "target_does_not_beat_shifted_margin"
        if target_minus_shifted < -0.05:
            reason = "valid_shifted_null_response_stronger_than_target"
        return "shifted_local_null_valid_but_target_margin_insufficient", [reason]
    return "shifted_local_null_valid", []


def main() -> int:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    step28 = _load_json(STEP28_SUMMARY)
    c0 = _load_npz_array(S0_STATE, "C0").astype(np.float64)
    native_regions = _masks(LANDSCAPE, ny=c0.shape[0], nx=c0.shape[1], region_ids={TARGET_REGION})
    target_region_native = native_regions[TARGET_REGION]
    fingerprint = _weighted_fingerprint(c0, target_region_native, regularization=1e-5)
    affinity_native = _geometry_affinity(c0.shape, fingerprint)

    rows = []
    for source_row in step28["rows"]:
        seed = int(source_row["seed"])
        selector = str(source_row["selector"])
        target_npz = Path(source_row["tracked_masks"][TARGET_REGION]["mask_npz"])
        target_native = _load_npz_array(ROOT / target_npz, "mask").astype(bool)
        target_shape = tuple(source_row["target_metrics"]["mask_area"] for _ in range(0))
        delayed_native = _load_npz_array(DELAYED_STATES[seed], "C0").astype(np.float64)
        field_shape = (128, 128)
        target_ds = _downsample_mask_any(target_native, field_shape)
        shifted_ds, shifted_meta = _shifted_local_null(target_ds)
        target_region_ds = _downsample_mask_any(target_region_native, field_shape)
        affinity_ds = _downsample_mean(affinity_native, field_shape)
        delayed_c_ds = _downsample_mean(delayed_native, field_shape)
        high_c_native = _selector_mask("high_C_best", delayed_native, target_region_native, affinity_native)
        geometry_times_c_native = _selector_mask("geometry_times_C_best", delayed_native, target_region_native, affinity_native)
        high_c_ds = _downsample_mask_any(high_c_native, field_shape)
        geometry_times_c_ds = _downsample_mask_any(geometry_times_c_native, field_shape)

        target_c_stats = _mask_stats(delayed_c_ds, target_ds)
        shifted_c_stats = _mask_stats(delayed_c_ds, shifted_ds)
        target_affinity_stats = _mask_stats(affinity_ds, target_ds)
        shifted_affinity_stats = _mask_stats(affinity_ds, shifted_ds)

        row = {
            "seed": seed,
            "selector": selector,
            "target_mask_npz": _rel(ROOT / target_npz),
            "step28_metrics": {
                "G3_gate_status": source_row["shifted_local_null"]["G3_gate_status"],
                "G4_gate_status": source_row["G4_gate_status"],
                "target_C_response_delta": source_row["target_metrics"]["C_response_delta"],
                "shifted_C_response_delta": source_row["shifted_local_null"]["metrics"]["C_response_delta"],
                "target_minus_shifted_C_response_delta": source_row["shifted_local_null"]["target_minus_shifted_C_response_delta"],
                "target_minus_max_active_null_C_response_delta": source_row["target_minus_max_active_null_C_response_delta"],
            },
            "shifted_null_metadata": shifted_meta,
            "mask_geometry": {
                "target_area_downsampled": int(np.sum(target_ds)),
                "shifted_area_downsampled": int(np.sum(shifted_ds)),
                "target_centroid_xy": list(_centroid(target_ds)),
                "shifted_centroid_xy": list(_centroid(shifted_ds)),
                "centroid_distance_xy": _dist(_centroid(target_ds), _centroid(shifted_ds)),
            },
            "shifted_overlap": {
                "fraction_inside_authored_target_region": _overlap_fraction(shifted_ds, target_region_ds),
                "jaccard_with_target_mask": _jaccard(shifted_ds, target_ds),
                "jaccard_with_delayed_high_C_best": _jaccard(shifted_ds, high_c_ds),
                "jaccard_with_delayed_geometry_times_C_best": _jaccard(shifted_ds, geometry_times_c_ds),
            },
            "delayed_C_context": {
                "target": target_c_stats,
                "shifted": shifted_c_stats,
                "shifted_mean_over_target_mean": float(shifted_c_stats["mean"] / max(float(target_c_stats["mean"]), 1e-12)),
                "shifted_sum_over_target_sum": float(shifted_c_stats["sum"] / max(float(target_c_stats["sum"]), 1e-12)),
            },
            "fingerprint_affinity_context": {
                "target": target_affinity_stats,
                "shifted": shifted_affinity_stats,
                "shifted_mean_over_target_mean": float(shifted_affinity_stats["mean"] / max(float(target_affinity_stats["mean"]), 1e-12)),
            },
        }
        classification, reasons = _classify(row)
        row["classification"] = classification
        row["reason_codes"] = reasons
        rows.append(row)

    confounded = [row for row in rows if row["classification"] == "shifted_local_null_confounded"]
    valid_insufficient = [
        row for row in rows if row["classification"] == "shifted_local_null_valid_but_target_margin_insufficient"
    ]
    valid = [row for row in rows if row["classification"] == "shifted_local_null_valid"]
    by_selector = {}
    for selector in sorted({row["selector"] for row in rows}):
        subset = [row for row in rows if row["selector"] == selector]
        by_selector[selector] = {
            "row_count": len(subset),
            "confounded_count": sum(1 for row in subset if row["classification"] == "shifted_local_null_confounded"),
            "valid_margin_insufficient_count": sum(
                1 for row in subset if row["classification"] == "shifted_local_null_valid_but_target_margin_insufficient"
            ),
            "valid_count": sum(1 for row in subset if row["classification"] == "shifted_local_null_valid"),
        }
    verdict = (
        "tracked_shifted_local_null_confounded_policy_revision_required"
        if confounded
        else "tracked_shifted_local_null_valid_target_margin_insufficient"
        if valid_insufficient
        else "tracked_shifted_local_null_valid"
    )
    summary = {
        "schema_name": "P29Step29LocalNullAuditSummary",
        "schema_version": "1.0.0",
        "step": "29A_step29",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "aggregate": {
            "row_count": len(rows),
            "confounded_count": len(confounded),
            "valid_margin_insufficient_count": len(valid_insufficient),
            "valid_count": len(valid),
            "by_selector": by_selector,
        },
        "rows": rows,
        "input_refs": {
            "step28_summary": _rel(STEP28_SUMMARY),
        },
        "claim_boundary": {
            "G3_G4_promotion_emitted": False,
            "G5_G6_promotion_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "purpose": "Audit shifted/local-null conflict before interpreting Step 28 tracked delayed margins.",
        },
    }
    json_path = OUT_ROOT / "p29_step29_local_null_audit_summary_v1.json"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    md = [
        "# P29 Step 29 - Shifted/Local-Null Audit",
        "",
        "Verdict:",
        "",
        "```text",
        verdict,
        "```",
        "",
        "Aggregate:",
        "",
        "```text",
        f"rows: {len(rows)}",
        f"confounded: {len(confounded)}",
        f"valid but margin insufficient: {len(valid_insufficient)}",
        f"valid: {len(valid)}",
        "```",
        "",
        "Selector split:",
        "",
    ]
    for selector, stats in by_selector.items():
        md.extend([
            "```text",
            f"{selector}: {stats}",
            "```",
            "",
        ])
    md.extend(["Rows:", ""])
    for row in rows:
        md.extend([
            "```text",
            f"seed {row['seed']} / {row['selector']}:",
            f"  classification {row['classification']}",
            f"  reasons {row['reason_codes']}",
            f"  target-minus-shifted {row['step28_metrics']['target_minus_shifted_C_response_delta']}",
            f"  shifted inside authored target {row['shifted_overlap']['fraction_inside_authored_target_region']:.6f}",
            f"  shifted/high-C jaccard {row['shifted_overlap']['jaccard_with_delayed_high_C_best']:.6f}",
            f"  shifted/geometry-times-C jaccard {row['shifted_overlap']['jaccard_with_delayed_geometry_times_C_best']:.6f}",
            f"  shifted mean C / target mean C {row['delayed_C_context']['shifted_mean_over_target_mean']:.6f}",
            "```",
            "",
        ])
    md.extend([
        "Boundary:",
        "",
        "```text",
        "This audit does not promote G3/G4 or G5/G6. It only determines whether the Step 28 shifted/local-null conflict is a valid blocker or a null-construction problem.",
        "```",
        "",
    ])
    (OUT_ROOT / "p29_step29_local_null_audit_summary_v1.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[P29_STEP29] summary={_rel(json_path)} verdict={verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
