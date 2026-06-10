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

from p29_analyze_step9_g3_g4_region_gates import (  # noqa: E402
    C_KEY,
    _control_candidates,
    _load_series,
    _masks,
    _repo_path,
)
from p29_build_step24_fingerprint_continuation_masks import (  # noqa: E402
    _geometry_affinity,
    _load_npz_array,
    _top_k,
    _weighted_fingerprint,
)
from p29_run_step28_tracked_delayed_replay import (  # noqa: E402
    DELAYED_STATES,
    LANDSCAPE,
    S0_STATE,
    TARGET_REGION,
    _downsample_mask_any,
    _scaled_c,
)
from p29_run_step28_tracked_delayed_replay import _field_paths as _step28_field_paths  # noqa: E402
from p29_build_step29_local_null_audit import _downsample_mean  # noqa: E402
from p29_run_step7_replay_harness import _rel  # noqa: E402


OUT_ROOT = ROOT / "outputs/p29/step30-structured-aftereffect-target-search-v1"
STEP28_MANIFEST = ROOT / "outputs/p29/step28-tracked-best-match-delayed-replay-v1/p29_step28_tracked_delayed_replay_manifest_v1.json"
CONTROL_POLICY = ROOT / "experiments/configs/p29_step5_control_policy_v1.json"
FIELD_SHAPE = (128, 128)
NATIVE_SHAPE = (512, 512)
NATIVE_AREA = 113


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


def _shift_no_wrap(mask: np.ndarray, *, dy: int, dx: int) -> np.ndarray:
    out = np.zeros_like(mask, dtype=bool)
    src_y0 = max(0, -dy)
    src_y1 = min(mask.shape[0], mask.shape[0] - dy)
    src_x0 = max(0, -dx)
    src_x1 = min(mask.shape[1], mask.shape[1] - dx)
    dst_y0 = src_y0 + dy
    dst_y1 = src_y1 + dy
    dst_x0 = src_x0 + dx
    dst_x1 = src_x1 + dx
    if src_y1 > src_y0 and src_x1 > src_x0:
        out[dst_y0:dst_y1, dst_x0:dst_x1] = mask[src_y0:src_y1, src_x0:src_x1]
    return out


def _shifted_candidates(mask: np.ndarray) -> list[tuple[np.ndarray, dict[str, Any]]]:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return []
    height = max(int(ys.max() - ys.min() + 1), 1)
    width = max(int(xs.max() - xs.min() + 1), 1)
    shifts = [
        (0, width),
        (0, -width),
        (height, 0),
        (-height, 0),
        (0, 2 * width),
        (0, -2 * width),
        (2 * height, 0),
        (-2 * height, 0),
        (height, width),
        (height, -width),
        (-height, width),
        (-height, -width),
        (2 * height, 2 * width),
        (2 * height, -2 * width),
        (-2 * height, 2 * width),
        (-2 * height, -2 * width),
    ]
    out = []
    target_area = float(np.sum(mask))
    for dy, dx in shifts:
        shifted = _shift_no_wrap(mask, dy=dy, dx=dx)
        area = float(np.sum(shifted))
        if area <= 0.0:
            continue
        area_ratio = area / max(target_area, 1.0)
        overlap = _overlap_fraction(shifted, mask)
        if overlap <= 0.01 and area_ratio >= 0.5:
            out.append((shifted, {"dy": dy, "dx": dx, "area_ratio": area_ratio, "target_overlap_fraction": overlap}))
    return out


def _region_delta_from_arrays(a: np.ndarray, b: np.ndarray, mask: np.ndarray) -> float:
    if a.size == 0 or b.size == 0 or not np.any(mask):
        return 0.0
    mask3 = mask[None, :, :]
    numerator = np.mean(np.abs(b - a) * mask3)
    denom = np.mean(np.abs(a) * mask3) + 1e-12
    return float(numerator / denom)


def _cell_response(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return np.mean(np.abs(b - a), axis=0) / (np.mean(np.abs(a), axis=0) + 1e-12)


def _normalize(field: np.ndarray, region: np.ndarray) -> np.ndarray:
    values = np.asarray(field, dtype=np.float64)
    if not np.any(region):
        return np.zeros_like(values)
    vmin = float(np.min(values[region]))
    vmax = float(np.max(values[region]))
    if vmax <= vmin:
        return np.zeros_like(values)
    return (values - vmin) / (vmax - vmin)


def _candidate_scores(response: np.ndarray, delayed_c: np.ndarray, affinity: np.ndarray, region: np.ndarray) -> dict[str, np.ndarray]:
    response_n = _normalize(response, region)
    c_n = _normalize(np.clip(delayed_c, 0.0, None), region)
    affinity_n = _normalize(affinity, region)
    return {
        "response_top": response_n,
        "response_times_affinity": response_n * affinity_n,
        "response_times_C": response_n * c_n,
        "response_times_affinity_times_C": response_n * affinity_n * c_n,
        "affinity_times_C": affinity_n * c_n,
    }


def _best_local_null(c_a: np.ndarray, c_b: np.ndarray, mask: np.ndarray) -> dict[str, Any]:
    candidates = _shifted_candidates(mask)
    if not candidates:
        return {
            "available": False,
            "max_C_response_delta": None,
            "target_minus_max_shifted_C_response_delta": None,
            "max_shift_metadata": None,
        }
    scored = []
    for shifted, meta in candidates:
        scored.append((_region_delta_from_arrays(c_a, c_b, shifted), meta))
    scored.sort(key=lambda item: item[0], reverse=True)
    return {
        "available": True,
        "max_C_response_delta": float(scored[0][0]),
        "max_shift_metadata": scored[0][1],
        "candidate_count": len(scored),
    }


def _active_margin(
    *,
    c_a: np.ndarray,
    c_b: np.ndarray,
    score: np.ndarray,
    target_delta: float,
    control_policy: dict[str, Any],
    active_regions: dict[str, np.ndarray],
    area: int,
) -> dict[str, Any]:
    rows = []
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        rid = str(candidate["region_id"])
        if rid not in active_regions:
            rows.append({
                "active_null_region_id": rid,
                "eligibility_status": "unavailable_missing_region",
            })
            continue
        region = active_regions[rid]
        if int(np.sum(region)) < area:
            rows.append({
                "active_null_region_id": rid,
                "eligibility_status": "unavailable_region_too_small",
            })
            continue
        mask = _top_k(score, region, area)
        delta = _region_delta_from_arrays(c_a, c_b, mask)
        rows.append({
            "active_null_region_id": rid,
            "eligibility_status": "eligible",
            "C_response_delta": delta,
            "priority": candidate.get("priority"),
        })
    eligible = [row for row in rows if row["eligibility_status"] == "eligible"]
    max_active = max((float(row["C_response_delta"]) for row in eligible), default=None)
    return {
        "active_nulls": rows,
        "max_active_C_response_delta": max_active,
        "target_minus_max_active_null_C_response_delta": None if max_active is None else float(target_delta - max_active),
    }


def _native_candidate_mask(ds_mask: np.ndarray, native_score: np.ndarray) -> np.ndarray:
    upsampled = np.kron(ds_mask.astype(bool), np.ones((4, 4), dtype=bool))
    allowed = upsampled[: native_score.shape[0], : native_score.shape[1]]
    if int(np.sum(allowed)) < NATIVE_AREA:
        raise ValueError("candidate mask cannot be expanded to native area")
    return _top_k(native_score, allowed, NATIVE_AREA)


def _save_candidate(path: Path, ds_mask: np.ndarray, native_mask: np.ndarray, metadata: dict[str, Any]) -> dict[str, str]:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, mask=native_mask.astype(np.uint8), mask_downsampled=ds_mask.astype(np.uint8))
    path.with_suffix(".json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"mask_npz": _rel(path), "mask_json": _rel(path.with_suffix(".json"))}


def _row_field_paths(row_root: Path) -> tuple[Path, Path]:
    return _step28_field_paths(row_root)


def _classify_candidate(row: dict[str, Any]) -> tuple[str, list[str]]:
    local_margin = row["target_minus_max_shifted_C_response_delta"]
    active_margin = row["target_minus_max_active_null_C_response_delta"]
    reasons = []
    if local_margin is None or local_margin < 0.05:
        reasons.append("local_shifted_margin_failed")
    if active_margin is None or active_margin < 0.05:
        reasons.append("active_null_margin_failed")
    if not reasons:
        return "structured_candidate_found_requires_rerun", []
    if active_margin is not None and active_margin >= 0.05:
        return "active_null_positive_local_null_blocked", reasons
    if local_margin is not None and local_margin >= 0.05:
        return "local_specific_active_null_blocked", reasons
    return "not_candidate", reasons


def _analyze_replay(
    *,
    seed: int,
    replay_selector: str,
    row_root: Path,
    control_policy: dict[str, Any],
    target_region_ds: np.ndarray,
    active_regions_ds: dict[str, np.ndarray],
    delayed_c_ds: np.ndarray,
    affinity_ds: np.ndarray,
    native_score: np.ndarray,
) -> list[dict[str, Any]]:
    field_a, field_b = _row_field_paths(row_root)
    c_a, _steps_a = _load_series(field_a, C_KEY)
    c_b, _steps_b = _load_series(field_b, C_KEY)
    response = _cell_response(c_a, c_b)
    area = 12 if seed in {2701, 2703} else 13
    rows = []
    for candidate_selector, score in _candidate_scores(response, delayed_c_ds, affinity_ds, target_region_ds).items():
        mask = _top_k(score, target_region_ds, area)
        target_delta = _region_delta_from_arrays(c_a, c_b, mask)
        local = _best_local_null(c_a, c_b, mask)
        local_margin = None
        if local["max_C_response_delta"] is not None:
            local_margin = float(target_delta - float(local["max_C_response_delta"]))
        active = _active_margin(
            c_a=c_a,
            c_b=c_b,
            score=score,
            target_delta=target_delta,
            control_policy=control_policy,
            active_regions=active_regions_ds,
            area=area,
        )
        native_mask = _native_candidate_mask(mask, native_score)
        row = {
            "seed": seed,
            "replay_selector": replay_selector,
            "candidate_selector": candidate_selector,
            "target_area_downsampled": int(np.sum(mask)),
            "target_area_native": int(np.sum(native_mask)),
            "target_C_response_delta": target_delta,
            "max_shifted_C_response_delta": local["max_C_response_delta"],
            "target_minus_max_shifted_C_response_delta": local_margin,
            "shifted_null": local,
            "max_active_C_response_delta": active["max_active_C_response_delta"],
            "target_minus_max_active_null_C_response_delta": active[
                "target_minus_max_active_null_C_response_delta"
            ],
            "active_nulls": active["active_nulls"],
            "score": None,
            "candidate_mask_refs": {},
        }
        classification, reasons = _classify_candidate(row)
        row["classification"] = classification
        row["reason_codes"] = reasons
        row["search_score"] = (
            0.45 * max(float(row["target_minus_max_shifted_C_response_delta"] or -1.0), -1.0)
            + 0.35 * max(float(row["target_minus_max_active_null_C_response_delta"] or -1.0), -1.0)
            + 0.20 * float(target_delta)
        )
        mask_dir = OUT_ROOT / "candidate_masks" / f"seed{seed}" / replay_selector
        refs = _save_candidate(
            mask_dir / f"{candidate_selector}.npz",
            mask,
            native_mask,
            {
                "seed": seed,
                "replay_selector": replay_selector,
                "candidate_selector": candidate_selector,
                "source": "step30_structured_aftereffect_target_search",
                "downsampled_area": int(np.sum(mask)),
                "native_area": int(np.sum(native_mask)),
                "classification": classification,
                "reason_codes": reasons,
            },
        )
        row["candidate_mask_refs"] = refs
        rows.append(row)
    rows.sort(key=lambda item: float(item["search_score"]), reverse=True)
    return rows


def main() -> int:
    OUT_ROOT.mkdir(parents=True, exist_ok=True)
    manifest = _load_json(STEP28_MANIFEST)
    control_policy = _load_json(CONTROL_POLICY)
    c0 = _load_npz_array(S0_STATE, "C0").astype(np.float64)
    region_ids = {TARGET_REGION}
    for candidate in _control_candidates(control_policy, TARGET_REGION):
        region_ids.add(str(candidate["region_id"]))
    native_regions = _masks(LANDSCAPE, ny=c0.shape[0], nx=c0.shape[1], region_ids=region_ids)
    target_region_native = native_regions[TARGET_REGION]
    fingerprint = _weighted_fingerprint(c0, target_region_native, regularization=1e-5)
    affinity_native = _geometry_affinity(c0.shape, fingerprint)
    target_region_ds = _downsample_mask_any(target_region_native, FIELD_SHAPE)
    active_regions_ds = {
        rid: _downsample_mask_any(mask, FIELD_SHAPE)
        for rid, mask in native_regions.items()
        if rid != TARGET_REGION
    }

    all_rows = []
    for replay in manifest.get("replays", []):
        if replay.get("status") != "pass":
            continue
        seed = int(replay["seed"])
        replay_selector = str(replay["selector"])
        delayed_native = _load_npz_array(DELAYED_STATES[seed], "C0").astype(np.float64)
        delayed_c_ds = _downsample_mean(delayed_native, FIELD_SHAPE)
        native_score = affinity_native * _scaled_c(delayed_native, target_region_native)
        rows = _analyze_replay(
            seed=seed,
            replay_selector=replay_selector,
            row_root=_repo_path(replay["row_root"]),
            control_policy=control_policy,
            target_region_ds=target_region_ds,
            active_regions_ds=active_regions_ds,
            delayed_c_ds=delayed_c_ds,
            affinity_ds=_downsample_mean(affinity_native, FIELD_SHAPE),
            native_score=native_score,
        )
        all_rows.extend(rows)

    found = [row for row in all_rows if row["classification"] == "structured_candidate_found_requires_rerun"]
    active_positive = [row for row in all_rows if row["classification"] == "active_null_positive_local_null_blocked"]
    local_positive = [row for row in all_rows if row["classification"] == "local_specific_active_null_blocked"]
    by_selector = {}
    for selector in sorted({row["candidate_selector"] for row in all_rows}):
        subset = [row for row in all_rows if row["candidate_selector"] == selector]
        by_selector[selector] = {
            "row_count": len(subset),
            "structured_candidate_count": sum(
                1 for row in subset if row["classification"] == "structured_candidate_found_requires_rerun"
            ),
            "active_positive_local_blocked_count": sum(
                1 for row in subset if row["classification"] == "active_null_positive_local_null_blocked"
            ),
            "local_positive_active_blocked_count": sum(
                1 for row in subset if row["classification"] == "local_specific_active_null_blocked"
            ),
            "best_search_score": max((float(row["search_score"]) for row in subset), default=None),
        }
    verdict = (
        "structured_aftereffect_candidates_found_requires_rerun"
        if found
        else "structured_search_active_positive_but_local_null_blocked"
        if active_positive
        else "structured_search_local_positive_but_active_null_blocked"
        if local_positive
        else "structured_aftereffect_candidate_not_found"
    )
    all_rows.sort(key=lambda item: float(item["search_score"]), reverse=True)
    summary = {
        "schema_name": "P29Step30StructuredAftereffectTargetSearchSummary",
        "schema_version": "1.0.0",
        "step": "29A_step30",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "aggregate": {
            "row_count": len(all_rows),
            "structured_candidate_count": len(found),
            "active_positive_local_blocked_count": len(active_positive),
            "local_positive_active_blocked_count": len(local_positive),
            "by_candidate_selector": by_selector,
        },
        "top_rows": all_rows[:12],
        "rows": all_rows,
        "input_refs": {
            "step28_manifest": _rel(STEP28_MANIFEST),
            "control_policy": _rel(CONTROL_POLICY),
        },
        "claim_boundary": {
            "G3_G4_promotion_emitted": False,
            "G5_G6_promotion_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "purpose": "Target discovery only; any candidate requires rerun as the actual perturbation mask.",
        },
    }
    json_path = OUT_ROOT / "p29_step30_structured_aftereffect_target_search_summary_v1.json"
    json_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = [
        "# P29 Step 30 - Structured Aftereffect Target Search",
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
        f"rows: {len(all_rows)}",
        f"structured candidates: {len(found)}",
        f"active-positive/local-blocked: {len(active_positive)}",
        f"local-positive/active-blocked: {len(local_positive)}",
        "```",
        "",
        "Top rows:",
        "",
    ]
    for row in all_rows[:12]:
        md.extend([
            "```text",
            f"seed {row['seed']} / replay {row['replay_selector']} / candidate {row['candidate_selector']}:",
            f"  classification {row['classification']}",
            f"  target C response {row['target_C_response_delta']:.6f}",
            f"  target-minus-shifted {row['target_minus_max_shifted_C_response_delta']}",
            f"  target-minus-active {row['target_minus_max_active_null_C_response_delta']}",
            f"  search score {row['search_score']:.6f}",
            f"  mask {row['candidate_mask_refs']['mask_npz']}",
            "```",
            "",
        ])
    md.extend([
        "Boundary:",
        "",
        "```text",
        "This step discovers candidate pockets only. It does not promote G3/G4 or G5/G6 because the selected candidate was not used as the actual perturbation mask in this analysis.",
        "```",
        "",
    ])
    (OUT_ROOT / "p29_step30_structured_aftereffect_target_search_summary_v1.md").write_text("\n".join(md), encoding="utf-8")
    print(f"[P29_STEP30] summary={_rel(json_path)} verdict={verdict}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
