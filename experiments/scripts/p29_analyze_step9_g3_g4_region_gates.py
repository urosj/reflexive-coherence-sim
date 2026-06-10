#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MANIFEST = ROOT / "outputs/p29/step7-replay-harness-smoke-v2/p29_step7_replay_harness_manifest_v1.json"
DEFAULT_CONTROL_POLICY = ROOT / "experiments/configs/p29_step5_control_policy_v1.json"
DEFAULT_OUT_DIR = ROOT / "outputs/p29/step9-g3-g4-region-gates-v1"
SUMMARY_PATH = ROOT / "experiments/configs/p29_step9_g3_g4_region_gate_summary_v1.json"
ANALYZER_VERSION = "p29_step9_g3_g4_region_gate_analyzer_v1"

C_KEY = "post_core_pre_closure__C_field"
J_KEY = "post_J_postclamp__J_mag_field"
RB_XX = "post_K_raw__rb_term_xx_field"
RB_XY = "post_K_raw__rb_term_xy_field"
RB_YY = "post_K_raw__rb_term_yy_field"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze Paper 29 Step 9 G3/G4 regional and active-null gates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--control-policy", type=Path, default=DEFAULT_CONTROL_POLICY)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--summary-path", type=Path, default=SUMMARY_PATH)
    parser.add_argument("--required-response-end-step", type=int, default=120)
    parser.add_argument("--target-regions", nargs="+", default=None)
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path | str) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _primitive_center(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> tuple[float, float] | None:
    center = primitive.get("center")
    if isinstance(center, list) and len(center) == 2:
        return float(center[0]), float(center[1])
    parent = primitive.get("parent")
    if isinstance(parent, str) and parent in by_name:
        return _primitive_center(by_name[parent], by_name)
    return None


def _ellipse_radius(
    x: np.ndarray,
    y: np.ndarray,
    center: tuple[float, float],
    *,
    anisotropy: float = 1.0,
    orientation_deg: float = 0.0,
) -> np.ndarray:
    theta = math.radians(float(orientation_deg))
    ct = math.cos(theta)
    st = math.sin(theta)
    dx = x - center[0]
    dy = y - center[1]
    xr = ct * dx + st * dy
    yr = -st * dx + ct * dy
    a = max(float(anisotropy), 1e-6)
    return np.sqrt((xr / a) ** 2 + (yr * a) ** 2)


def _primitive_mask(
    primitive: dict[str, Any],
    by_name: dict[str, dict[str, Any]],
    *,
    ny: int,
    nx: int,
) -> np.ndarray:
    center = _primitive_center(primitive, by_name)
    if center is None:
        raise ValueError(f"region {primitive.get('name')!r} has no reconstructable center")
    x, y = _grid(ny, nx)
    dist = _ellipse_radius(
        x,
        y,
        center,
        anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
        orientation_deg=float(primitive.get("orientation_deg", 0.0)),
    )
    kind = str(primitive.get("type") or "")
    if kind == "basin":
        return dist <= float(primitive["radius"])
    if kind == "ridge":
        return (dist >= float(primitive["inner_radius"])) & (dist <= float(primitive["outer_radius"]))
    raise ValueError(f"unsupported primitive type {kind!r} for region {primitive.get('name')!r}")


def _masks(landscape_path: Path, *, ny: int, nx: int, region_ids: set[str]) -> dict[str, np.ndarray]:
    landscape = _load_json(landscape_path)
    primitives = [item for item in landscape.get("primitives", []) if isinstance(item, dict)]
    by_name = {str(item["name"]): item for item in primitives if isinstance(item.get("name"), str)}
    out = {}
    for region_id in region_ids:
        if region_id not in by_name:
            continue
        try:
            mask = _primitive_mask(by_name[region_id], by_name, ny=ny, nx=nx)
        except ValueError:
            continue
        if np.any(mask):
            out[region_id] = mask
    return out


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


def _shifted_local_null(mask: np.ndarray) -> tuple[np.ndarray, dict[str, Any]]:
    ys, xs = np.where(mask)
    if len(xs) == 0:
        raise ValueError("cannot shift empty mask")
    height = max(int(ys.max() - ys.min() + 1), 1)
    width = max(int(xs.max() - xs.min() + 1), 1)
    shifts = [
        (0, 2 * width),
        (0, -2 * width),
        (2 * height, 0),
        (-2 * height, 0),
        (2 * height, 2 * width),
        (-2 * height, -2 * width),
    ]
    for dy, dx in shifts:
        candidate = _shift_no_wrap(mask, dy=dy, dx=dx)
        if np.sum(candidate) <= 0:
            continue
        overlap = _overlap_fraction(candidate, mask)
        area_ratio = float(np.sum(candidate)) / max(float(np.sum(mask)), 1.0)
        if overlap <= 0.01 and area_ratio >= 0.5:
            return candidate, {"dy": dy, "dx": dx, "area_ratio": area_ratio, "target_overlap_fraction": overlap}
    return np.zeros_like(mask, dtype=bool), {"dy": None, "dx": None, "area_ratio": 0.0, "target_overlap_fraction": 1.0}


def _load_series(path: Path, key: str) -> tuple[np.ndarray, np.ndarray]:
    with np.load(path) as npz:
        if key not in npz:
            raise KeyError(f"{path} missing {key}")
        steps_key = f"{key}__steps"
        if steps_key not in npz:
            raise KeyError(f"{path} missing {steps_key}")
        return np.asarray(npz[key], dtype=np.float64), np.asarray(npz[steps_key], dtype=np.int64)


def _common_series(path_a: Path, path_b: Path, key: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, steps_a = _load_series(path_a, key)
    b, steps_b = _load_series(path_b, key)
    common = sorted(set(int(x) for x in steps_a).intersection(int(x) for x in steps_b))
    idx_a = {int(step): i for i, step in enumerate(steps_a)}
    idx_b = {int(step): i for i, step in enumerate(steps_b)}
    return (
        np.asarray(common, dtype=np.int64),
        a[[idx_a[step] for step in common]],
        b[[idx_b[step] for step in common]],
    )


def _overlap_fraction(mask_a: np.ndarray, mask_b: np.ndarray) -> float:
    denom = float(np.sum(mask_a))
    if denom <= 0.0:
        return 1.0
    return float(np.sum(mask_a.astype(bool) & mask_b.astype(bool)) / denom)


def _region_delta(values_a: np.ndarray, values_b: np.ndarray, mask: np.ndarray) -> float:
    if values_a.size == 0 or values_b.size == 0 or np.sum(mask) <= 0:
        return 0.0
    mask3 = mask[None, :, :]
    numerator = np.mean(np.abs(values_b - values_a) * mask3)
    denom = np.mean(np.abs(values_a) * mask3) + 1e-12
    return float(numerator / denom)


def _region_flux_weight(j_a: np.ndarray, j_b: np.ndarray, mask: np.ndarray) -> float:
    if j_a.size == 0 or j_b.size == 0 or np.sum(mask) <= 0:
        return 0.0
    mask3 = mask[None, :, :]
    return float(np.sum((np.abs(j_a) + np.abs(j_b)) * mask3))


def _rb_frob(path: Path) -> tuple[np.ndarray, np.ndarray]:
    xx, sx = _load_series(path, RB_XX)
    xy, sy = _load_series(path, RB_XY)
    yy, syy = _load_series(path, RB_YY)
    if not (np.array_equal(sx, sy) and np.array_equal(sx, syy)):
        raise ValueError(f"{path} rb-term tensor steps are not aligned")
    return np.sqrt(xx * xx + 2.0 * xy * xy + yy * yy), sx


def _common_rb(path_a: Path, path_b: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    a, steps_a = _rb_frob(path_a)
    b, steps_b = _rb_frob(path_b)
    common = sorted(set(int(x) for x in steps_a).intersection(int(x) for x in steps_b))
    idx_a = {int(step): i for i, step in enumerate(steps_a)}
    idx_b = {int(step): i for i, step in enumerate(steps_b)}
    return (
        np.asarray(common, dtype=np.int64),
        a[[idx_a[step] for step in common]],
        b[[idx_b[step] for step in common]],
    )


def _control_candidates(control_policy: dict[str, Any], target_region: str) -> list[dict[str, Any]]:
    active = control_policy["control_set"]["active_null_region_control"]
    by_target = active["target_to_candidate_active_nulls"].get(target_region, {})
    out = []
    for priority in ("primary", "secondary", "tertiary_exploratory"):
        for item in by_target.get(priority, []):
            row = dict(item)
            row["priority"] = priority
            out.append(row)
    return out


def _area_comparability(area_ratio: float) -> str:
    if 0.75 <= area_ratio <= 1.33:
        return "strict"
    if 0.25 <= area_ratio <= 4.0:
        return "relaxed_exploratory"
    return "failed"


def _region_rows(
    *,
    field_a: Path,
    field_b: Path,
    masks: dict[str, np.ndarray],
) -> dict[str, dict[str, Any]]:
    c_steps, c_a, c_b = _common_series(field_a, field_b, C_KEY)
    j_steps, j_a, j_b = _common_series(field_a, field_b, J_KEY)
    rb_steps, rb_a, rb_b = _common_rb(field_a, field_b)
    rows = {}
    for region_id, mask in masks.items():
        rows[region_id] = {
            "region_id": region_id,
            "mask_area": int(np.sum(mask)),
            "C_response_delta": _region_delta(c_a, c_b, mask),
            "J_response_delta": _region_delta(j_a, j_b, mask),
            "rb_term_frob_delta": _region_delta(rb_a, rb_b, mask),
            "flux_weight": _region_flux_weight(j_a, j_b, mask),
            "common_C_steps": [int(x) for x in c_steps.tolist()],
            "common_J_steps": [int(x) for x in j_steps.tolist()],
            "common_rb_steps": [int(x) for x in rb_steps.tolist()],
        }
    return rows


def _target_analysis(
    *,
    target_region: str,
    target_mask: np.ndarray,
    rows: dict[str, dict[str, Any]],
    masks: dict[str, np.ndarray],
    shifted_meta: dict[str, Any],
    shifted_row: dict[str, Any] | None,
    candidates: list[dict[str, Any]],
    response_window_satisfied: bool,
) -> dict[str, Any]:
    target = rows[target_region]
    g3_delta = None
    if shifted_row:
        g3_delta = float(target["C_response_delta"] - shifted_row["C_response_delta"])

    active_results = []
    for candidate in candidates:
        rid = candidate["region_id"]
        if rid not in rows or rid not in masks:
            active_results.append({
                "active_null_region_id": rid,
                "eligibility_status": "unavailable_missing_mask_or_row",
                "failed_gate_id": candidate.get("failed_gate_id"),
            })
            continue
        active = rows[rid]
        area_ratio = active["mask_area"] / max(float(target["mask_area"]), 1.0)
        flux_ratio = active["flux_weight"] / max(float(target["flux_weight"]), 1e-12)
        target_overlap = _overlap_fraction(masks[rid], target_mask)
        comparability = _area_comparability(area_ratio)
        eligible = (
            target_overlap <= 0.01
            and comparability != "failed"
            and bool(candidate.get("failed_geometry_or_target_gate_required"))
            and flux_ratio >= 0.10
        )
        target_minus_null = float(target["C_response_delta"] - active["C_response_delta"])
        active_results.append({
            "active_null_region_id": rid,
            "priority": candidate.get("priority"),
            "eligibility_status": "eligible" if eligible and response_window_satisfied else "eligible_window_limited" if eligible else "ineligible",
            "activity_pass": bool(flux_ratio >= 0.10),
            "flux_weight_ratio": flux_ratio,
            "target_overlap_fraction": target_overlap,
            "area_ratio": area_ratio,
            "area_comparability": comparability,
            "failed_geometry_or_target_gate": bool(candidate.get("failed_geometry_or_target_gate_required")),
            "failed_gate_id": candidate.get("failed_gate_id"),
            "target_C_response_delta": target["C_response_delta"],
            "active_null_C_response_delta": active["C_response_delta"],
            "target_minus_active_null_C_response_delta": target_minus_null,
            "candidate_margin_pass_005": bool(target_minus_null >= 0.05 and eligible and response_window_satisfied),
            "strong_margin_pass_015": bool(target_minus_null >= 0.15 and eligible and response_window_satisfied),
        })

    eligible_active = [row for row in active_results if row.get("eligibility_status") == "eligible"]
    max_active = max((row["active_null_C_response_delta"] for row in eligible_active), default=None)
    g4_delta = float(target["C_response_delta"] - max_active) if max_active is not None else None
    if not response_window_satisfied:
        g4_status = "window_limited_unavailable"
    elif max_active is None:
        g4_status = "unavailable_no_eligible_active_null"
    elif g4_delta is not None and g4_delta >= 0.05:
        g4_status = "emitted"
    else:
        g4_status = "failed_margin"
    if not response_window_satisfied:
        g3_status = "would_require_full_response_window"
    elif g3_delta is not None and g3_delta >= 0.05:
        g3_status = "emitted"
    elif g3_delta is None:
        g3_status = "unavailable_missing_shifted_null"
    else:
        g3_status = "failed_margin"
    return {
        "target_region": target_region,
        "target_metrics": target,
        "shifted_local_null": {
            "metadata": shifted_meta,
            "metrics": shifted_row,
            "target_minus_shifted_C_response_delta": g3_delta,
            "G3_gate_status": g3_status,
        },
        "active_nulls": active_results,
        "target_minus_max_active_null_C_response_delta": g4_delta,
        "G4_gate_status": g4_status,
    }


def _write_markdown(path: Path, payload: dict[str, Any]) -> None:
    lines = [
        "# P29 Step 9 - G3/G4 Region and Active-Null Gates",
        "",
        f"Date: {payload['date']}",
        "",
        "## Verdict",
        "",
        f"`{payload['verdict']['status']}`",
        "",
        payload["verdict"]["interpretation"],
        "",
        "## Gate Status",
        "",
        f"- G3 emitted: `{payload['aggregate']['G3_emitted_count']}`",
        f"- G4 emitted: `{payload['aggregate']['G4_emitted_count']}`",
        f"- Target analyses: `{payload['aggregate']['target_analysis_count']}`",
        "",
        "The analyzer validates target, shifted/local, and active-null gate machinery. The Step-7 smoke remains window-limited, so no selected-region aftereffect claim is emitted.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    manifest_path = _repo_path(args.manifest)
    control_path = _repo_path(args.control_policy)
    manifest = _load_json(manifest_path)
    control_policy = _load_json(control_path)
    out_dir = _repo_path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    target_regions = args.target_regions
    if target_regions is None:
        stack = control_policy.get("target_stack", {})
        target_regions = [
            str(stack.get("primary_target_region", "east_organelle_pressure_baffle")),
            str(stack.get("companion_target_region", "east_organelle_moderate_membrane")),
        ]
    target_regions = [x for x in target_regions if x]

    rows_out = []
    for run in manifest.get("runs", []):
        p0 = run.get("runs", {}).get("P_at_S0", {})
        p1 = run.get("runs", {}).get("P_at_S1", {})
        if not p0.get("field_dump") or not p1.get("field_dump"):
            continue
        field_a = _repo_path(p0["field_dump"])
        field_b = _repo_path(p1["field_dump"])
        c_steps, c_a, _c_b = _common_series(field_a, field_b, C_KEY)
        if c_a.ndim != 3:
            raise ValueError(f"{field_a} {C_KEY} must be rank 3")
        ny, nx = int(c_a.shape[1]), int(c_a.shape[2])
        landscape_path = _repo_path(run["landscape_ref"])
        region_ids = set(target_regions)
        for target in target_regions:
            for candidate in _control_candidates(control_policy, target):
                region_ids.add(str(candidate["region_id"]))
        masks = _masks(landscape_path, ny=ny, nx=nx, region_ids=region_ids)
        rows = _region_rows(field_a=field_a, field_b=field_b, masks=masks)
        max_step = int(max(c_steps.tolist())) if len(c_steps) else None
        response_window_satisfied = bool(max_step is not None and max_step >= args.required_response_end_step)
        for target in target_regions:
            if target not in rows or target not in masks:
                rows_out.append({
                    "seed": run.get("seed"),
                    "target_region": target,
                    "status": "unavailable_missing_target_mask_or_row",
                })
                continue
            shifted_mask, shifted_meta = _shifted_local_null(masks[target])
            shifted_row = None
            if np.any(shifted_mask):
                shifted_row = _region_rows(
                    field_a=field_a,
                    field_b=field_b,
                    masks={"__shifted_local_null__": shifted_mask},
                )["__shifted_local_null__"]
                shifted_row["area_ratio_to_target"] = (
                    float(shifted_row["mask_area"]) / max(float(rows[target]["mask_area"]), 1.0)
                )
            analysis = _target_analysis(
                target_region=target,
                target_mask=masks[target],
                rows=rows,
                masks=masks,
                shifted_meta=shifted_meta,
                shifted_row=shifted_row,
                candidates=_control_candidates(control_policy, target),
                response_window_satisfied=response_window_satisfied,
            )
            analysis.update({
                "seed": int(run["seed"]),
                "alias_id": run["alias_id"],
                "envelope_id": run["envelope_id"],
                "max_common_step": max_step,
                "response_window_satisfied": response_window_satisfied,
                "status": "computed_window_limited" if not response_window_satisfied else "computed",
            })
            rows_out.append(analysis)

    aggregate = {
        "target_analysis_count": len(rows_out),
        "G3_emitted_count": sum(
            1
            for row in rows_out
            if (row.get("shifted_local_null") or {}).get("G3_gate_status") == "emitted"
        ),
        "G4_emitted_count": sum(1 for row in rows_out if row.get("G4_gate_status") == "emitted"),
        "eligible_active_null_smoke_count": sum(
            1
            for row in rows_out
            for active in row.get("active_nulls", [])
            if active.get("eligibility_status") in {"eligible", "eligible_window_limited"}
        ),
    }
    if aggregate["G4_emitted_count"]:
        verdict_status = "G3_G4_region_active_null_gates_emitted_non_promoting"
        interpretation = "The analyzer emitted region and active-null gate evidence for the full panel using target-minus-max-eligible-active-null policy. This remains bounded aftereffect evidence, not a learning claim."
    elif aggregate["G3_emitted_count"]:
        verdict_status = "G3_region_gate_emitted_G4_not_emitted"
        interpretation = "The analyzer emitted shifted/local-null regional evidence, but active-null replication did not emit."
    else:
        verdict_status = "G3_G4_region_active_null_gates_validated_no_claim_emission"
        interpretation = "The analyzer constructed target, shifted/local, and active-null comparisons, but no G3/G4 evidence emitted under the declared gates."
    payload = {
        "schema_name": "P29Step9G3G4RegionGateSummary",
        "schema_version": "1.0.0",
        "step": "29A_step9",
        "date": "2026-05-13",
        "analyzer_version": ANALYZER_VERSION,
        "verdict": {
            "status": verdict_status,
            "interpretation": interpretation
        },
        "manifest_ref": _rel(manifest_path),
        "control_policy_ref": _rel(control_path),
        "artifact_hashes": {
            _rel(manifest_path): _sha256(manifest_path),
            _rel(control_path): _sha256(control_path),
        },
        "aggregate": aggregate,
        "rows": rows_out,
        "claim_boundary": {
            "G3_region_specific_aftereffect_emitted": False,
            "G4_active_null_replicated_aftereffect_emitted": False,
            "candidate_geometric_learning_claim_emitted": False,
            "active_null_controls_required_for_G4_plus": True,
        },
        "next_valid_action": {
            "step": "29A_step10",
            "purpose": "Add persistence and functional-retuning checks for G5-G6; they remain unavailable until G4 and full-window evidence exist."
        },
    }
    summary_path = _repo_path(args.summary_path)
    _write_json(summary_path, payload)
    _write_json(out_dir / "p29_step9_g3_g4_region_gate_summary_v1.json", payload)
    _write_markdown(out_dir / "p29_step9_g3_g4_region_gates.md", payload)
    print(f"[P29_STEP9] summary={_rel(summary_path)} rows={len(rows_out)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
