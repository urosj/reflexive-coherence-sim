from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any

import numpy as np

from p28_flux_curvature_experience_report_contract import validate_p28_flux_curvature_experience_report


ROOT = Path(__file__).resolve().parents[2]
ANALYZER_VERSION = "p28_l0_l2_analyzer_v1"

JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"
GX_KEY = "post_gradC__gradC_dx_field"
GY_KEY = "post_gradC__gradC_dy_field"
C_KEY = "post_core_pre_closure__C_field"

SIGN_POLICY_REF = "experiments/configs/p28_flux_reconstruction_sign_policy_v1.json"
MASK_POLICY_REF = "experiments/configs/p28_region_mask_policy_v1.json"

REGION_CLASS_HINTS: list[tuple[str, tuple[str, ...]]] = [
    ("nucleus_identity_anchor", ("nucleus", "nuclear", "identity_anchor", "moderate_nuclear_interior", "central_30ac_nucleus")),
    ("membrane_boundary", ("membrane", "boundary", "confinement_shell", "outer_cell_membrane", "hard_inner_membrane")),
    ("cytoplasm_support", ("cytoplasmic", "perinuclear", "pressure_shell", "carrier", "cell_carrier", "parent_spindle_shell")),
    ("valley_corridor", ("valley", "channel", "corridor", "relief_band", "separatrix", "branch")),
    ("reserve_shoulder_buffer", ("reserve_shoulder", "counterpart_buffer", "inner_daughter_buffer", "buffer")),
    ("daughter_support", ("daughter_support",)),
    ("organelle_baffle", ("organelle", "baffle", "damping_pocket")),
    ("routing_hub", ("hub", "routing")),
]


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            h.update(chunk)
    return "sha256:" + h.hexdigest()


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl_header(path: Path | None) -> dict[str, Any]:
    if path is None or not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        first = handle.readline()
    if not first.strip():
        return {}
    try:
        payload = json.loads(first)
    except json.JSONDecodeError:
        return {}
    return payload if isinstance(payload, dict) else {}


def _require_keys(npz: np.lib.npyio.NpzFile, keys: list[str]) -> None:
    missing = [key for key in keys if key not in npz.files]
    if missing:
        raise ValueError(f"missing required field keys: {', '.join(missing)}")


def _step_aligned_arrays(npz: np.lib.npyio.NpzFile) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, list[int]]:
    _require_keys(
        npz,
        [
            JX_KEY,
            JY_KEY,
            GX_KEY,
            GY_KEY,
            C_KEY,
            f"{JX_KEY}__steps",
            f"{GX_KEY}__steps",
            f"{C_KEY}__steps",
        ],
    )
    j_steps = [int(x) for x in npz[f"{JX_KEY}__steps"].tolist()]
    g_steps = [int(x) for x in npz[f"{GX_KEY}__steps"].tolist()]
    c_steps = [int(x) for x in npz[f"{C_KEY}__steps"].tolist()]
    common = sorted(set(j_steps).intersection(g_steps).intersection(c_steps))
    if not common:
        raise ValueError("stored J, gradC, and C steps have empty intersection")
    # post_J_postclamp is emitted twice per sampled step in v22 telemetry.
    # Step 3B sign calibration used the first occurrence, so keep that
    # convention until a future policy explicitly versions another phase.
    j_index: dict[int, int] = {}
    for idx, step in enumerate(j_steps):
        j_index.setdefault(step, idx)
    g_index = {step: idx for idx, step in enumerate(g_steps)}
    c_index = {step: idx for idx, step in enumerate(c_steps)}
    j_idx = [j_index[step] for step in common]
    g_idx = [g_index[step] for step in common]
    c_idx = [c_index[step] for step in common]
    jx = npz[JX_KEY][j_idx].astype(np.float64, copy=False)
    jy = npz[JY_KEY][j_idx].astype(np.float64, copy=False)
    gx = npz[GX_KEY][g_idx].astype(np.float64, copy=False)
    gy = npz[GY_KEY][g_idx].astype(np.float64, copy=False)
    c = npz[C_KEY][c_idx].astype(np.float64, copy=False)
    shapes = {arr.shape for arr in (jx, jy, gx, gy, c)}
    if len(shapes) != 1:
        raise ValueError(f"inconsistent aligned field shapes: {sorted(map(str, shapes))}")
    return jx, jy, gx, gy, c, common


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _primitive_center(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> tuple[float, float] | None:
    center = primitive.get("center")
    if isinstance(center, list) and len(center) == 2:
        return (float(center[0]), float(center[1]))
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
    dx = x - center[0]
    dy = y - center[1]
    theta = math.radians(orientation_deg)
    ct = math.cos(theta)
    st = math.sin(theta)
    xr = ct * dx + st * dy
    yr = -st * dx + ct * dy
    a = max(float(anisotropy), 1e-6)
    return np.sqrt((xr / a) ** 2 + (yr * a) ** 2)


def _distance_to_segment(
    x: np.ndarray,
    y: np.ndarray,
    p0: tuple[float, float],
    p1: tuple[float, float],
) -> np.ndarray:
    x0, y0 = p0
    x1, y1 = p1
    vx = x1 - x0
    vy = y1 - y0
    denom = vx * vx + vy * vy
    if denom <= 1e-18:
        return np.sqrt((x - x0) ** 2 + (y - y0) ** 2)
    t = ((x - x0) * vx + (y - y0) * vy) / denom
    t = np.clip(t, 0.0, 1.0)
    px = x0 + t * vx
    py = y0 + t * vy
    return np.sqrt((x - px) ** 2 + (y - py) ** 2)


def _polyline_points(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> list[tuple[float, float]] | None:
    start_name = primitive.get("from")
    end_name = primitive.get("to")
    if not isinstance(start_name, str) or not isinstance(end_name, str):
        return None
    if start_name not in by_name or end_name not in by_name:
        return None
    start = _primitive_center(by_name[start_name], by_name)
    end = _primitive_center(by_name[end_name], by_name)
    if start is None or end is None:
        return None
    points = [start]
    controls = primitive.get("control_points") or []
    if isinstance(controls, list):
        for item in controls:
            if isinstance(item, list) and len(item) == 2:
                points.append((float(item[0]), float(item[1])))
    points.append(end)
    return points


def _primitive_mask(
    primitive: dict[str, Any],
    by_name: dict[str, dict[str, Any]],
    x: np.ndarray,
    y: np.ndarray,
) -> tuple[np.ndarray, float | None]:
    kind = str(primitive.get("type") or "")
    if kind == "basin":
        center = _primitive_center(primitive, by_name)
        if center is None:
            raise ValueError(f"basin {primitive.get('name')} has no reconstructable center")
        radius = float(primitive.get("radius"))
        dist = _ellipse_radius(
            x,
            y,
            center,
            anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
            orientation_deg=float(primitive.get("orientation_deg", 0.0)),
        )
        return (dist <= radius).astype(np.float64), 2.0 * radius
    if kind == "ridge":
        center = _primitive_center(primitive, by_name)
        if center is None:
            raise ValueError(f"ridge {primitive.get('name')} has no reconstructable center")
        inner = float(primitive.get("inner_radius"))
        outer = float(primitive.get("outer_radius"))
        dist = _ellipse_radius(
            x,
            y,
            center,
            anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
            orientation_deg=float(primitive.get("orientation_deg", 0.0)),
        )
        return ((dist >= inner) & (dist <= outer)).astype(np.float64), max(0.0, outer - inner)
    if kind == "valley":
        points = _polyline_points(primitive, by_name)
        if points is None or len(points) < 2:
            raise ValueError(f"valley {primitive.get('name')} has no reconstructable path")
        width = float(primitive.get("width"))
        dist = np.full_like(x, np.inf, dtype=np.float64)
        for p0, p1 in zip(points, points[1:]):
            dist = np.minimum(dist, _distance_to_segment(x, y, p0, p1))
        return (dist <= width).astype(np.float64), width
    raise ValueError(f"unsupported primitive type for mask reconstruction: {kind}")


def _region_class(primitive: dict[str, Any]) -> str:
    name = str(primitive.get("name") or "").lower()
    kind = str(primitive.get("type") or "").lower()
    for region_class, hints in REGION_CLASS_HINTS:
        if any(hint in name for hint in hints):
            return region_class
    if kind == "ridge":
        return "membrane_boundary"
    if kind == "valley":
        return "valley_corridor"
    return "carrier_support" if primitive.get("parent") is None else "cytoplasm_support"


def _resolution(width_domain: float | None, mask_area: float, nx: int) -> tuple[str, str, float | None]:
    if width_domain is None:
        return "whole_field", "whole_field_only", None
    width_px = float(width_domain) * float(nx)
    if width_px < 2.0 or mask_area < 16.0:
        return "under_resolved", "resolution_limited", width_px
    if width_px < 4.0:
        return "marginal", "component_exploratory", width_px
    return "well_resolved", "broad_region_diagnostic", width_px


def _build_masks(landscape: dict[str, Any], ny: int, nx: int) -> list[dict[str, Any]]:
    x, y = _grid(ny, nx)
    regions: list[dict[str, Any]] = [
        {
            "region_id": "whole_field",
            "region_class": "whole_field",
            "source_primitive_refs": [],
            "mask_source": "whole_field",
            "mask_projection_method": "telemetry_grid_identity",
            "mask_comparability_class": "whole_field_only",
            "mask": np.ones((ny, nx), dtype=np.float64),
            "min_component_width_pixels": None,
            "resolution_label": "whole_field",
            "resolution_claim_ceiling": "whole_field_only",
        }
    ]
    primitives = landscape.get("primitives") or []
    if not isinstance(primitives, list):
        raise ValueError("landscape primitives must be an array")
    by_name = {
        str(item.get("name")): item
        for item in primitives
        if isinstance(item, dict) and isinstance(item.get("name"), str)
    }
    for primitive in primitives:
        if not isinstance(primitive, dict) or not isinstance(primitive.get("name"), str):
            continue
        try:
            mask, width_domain = _primitive_mask(primitive, by_name, x, y)
        except ValueError:
            continue
        area = float(mask.sum())
        if area <= 0:
            continue
        resolution_label, claim_ceiling, width_px = _resolution(width_domain, area, nx)
        regions.append(
            {
                "region_id": str(primitive["name"]),
                "region_class": _region_class(primitive),
                "source_primitive_refs": [str(primitive["name"])],
                "mask_source": "landscape_primitive_reconstruction",
                "mask_projection_method": "primitive_geometry_on_telemetry_grid_nearest_binary",
                "mask_comparability_class": "reconstructed_same_method",
                "mask": mask,
                "min_component_width_pixels": width_px,
                "resolution_label": resolution_label,
                "resolution_claim_ceiling": claim_ceiling,
            }
        )
    return regions


def _weighted_stats(values: np.ndarray, weights: np.ndarray) -> tuple[float, float]:
    total = float(np.sum(weights))
    if total <= 0.0:
        return 0.0, 0.0
    mean = float(np.sum(values * weights) / total)
    var = float(np.sum(((values - mean) ** 2) * weights) / total)
    return mean, float(math.sqrt(max(var, 0.0)))


def _per_step_alignment_tension(
    alignment: np.ndarray,
    weights: np.ndarray,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    weight_by_step = np.sum(weights, axis=(1, 2))
    align_by_step = np.divide(
        np.sum(alignment * weights, axis=(1, 2)),
        weight_by_step,
        out=np.zeros_like(weight_by_step, dtype=np.float64),
        where=weight_by_step > 0.0,
    )
    tension_weight = np.sum(np.where(alignment < 0.0, weights, 0.0), axis=(1, 2))
    tension_by_step = np.divide(
        tension_weight,
        weight_by_step,
        out=np.zeros_like(weight_by_step, dtype=np.float64),
        where=weight_by_step > 0.0,
    )
    return align_by_step, tension_by_step, weight_by_step


def _smooth3(field: np.ndarray) -> np.ndarray:
    total = np.zeros_like(field, dtype=np.float64)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            total += np.roll(np.roll(field, dy, axis=1), dx, axis=2)
    return total / 9.0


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


def _hessian_components(c: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    _, ny, nx = c.shape
    dx = 1.0 / float(nx)
    dy = 1.0 / float(ny)
    c_xx = (np.roll(c, -1, axis=2) - 2.0 * c + np.roll(c, 1, axis=2)) / (dx * dx)
    c_yy = (np.roll(c, -1, axis=1) - 2.0 * c + np.roll(c, 1, axis=1)) / (dy * dy)
    c_xy = (
        np.roll(np.roll(c, -1, axis=1), -1, axis=2)
        - np.roll(np.roll(c, -1, axis=1), 1, axis=2)
        - np.roll(np.roll(c, 1, axis=1), -1, axis=2)
        + np.roll(np.roll(c, 1, axis=1), 1, axis=2)
    ) / (4.0 * dx * dy)
    return c_xx, c_xy, c_yy


def _eig2(c_xx: np.ndarray, c_xy: np.ndarray, c_yy: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    trace_half = 0.5 * (c_xx + c_yy)
    delta = np.sqrt(((c_xx - c_yy) * 0.5) ** 2 + c_xy * c_xy)
    lam_hi = trace_half + delta
    lam_lo = trace_half - delta
    use_hi = np.abs(lam_hi) >= np.abs(lam_lo)
    lam_dom = np.where(use_hi, lam_hi, lam_lo)
    # Eigenvector for selected eigenvalue. Degenerate points fall back to x-axis.
    vx = c_xy
    vy = lam_dom - c_xx
    norm = np.sqrt(vx * vx + vy * vy)
    fallback = norm < 1e-12
    vx = np.where(fallback, 1.0, vx / (norm + 1e-12))
    vy = np.where(fallback, 0.0, vy / (norm + 1e-12))
    return lam_hi, lam_lo, vx, vy


def _hessian_shape_classes(
    lam_hi: np.ndarray,
    lam_lo: np.ndarray,
    *,
    threshold: float,
) -> np.ndarray:
    max_abs = np.maximum(np.abs(lam_hi), np.abs(lam_lo))
    out = np.full(lam_hi.shape, "flat_or_weak", dtype=object)
    strong = max_abs >= threshold
    out[strong & (lam_hi > threshold) & (lam_lo > threshold)] = "positive_definite"
    out[strong & (lam_hi < -threshold) & (lam_lo < -threshold)] = "negative_definite"
    out[strong & (lam_hi * lam_lo < 0.0)] = "indefinite"
    return out


def _hessian_layer_data(c: np.ndarray, jx: np.ndarray, jy: np.ndarray, *, eps: float) -> dict[str, Any]:
    c_xx, c_xy, c_yy = _hessian_components(c)
    lam_hi, lam_lo, vx, vy = _eig2(c_xx, c_xy, c_yy)
    smooth_c = _smooth3(c)
    s_xx, s_xy, s_yy = _hessian_components(smooth_c)
    s_hi, s_lo, svx, svy = _eig2(s_xx, s_xy, s_yy)

    threshold = float(np.nanpercentile(np.maximum(np.abs(lam_hi), np.abs(lam_lo)), 35.0))
    threshold = max(threshold, 1e-9)
    raw_class = _hessian_shape_classes(lam_hi, lam_lo, threshold=threshold)
    smooth_class = _hessian_shape_classes(s_hi, s_lo, threshold=threshold)
    class_agreement = raw_class == smooth_class
    eig_alignment = np.abs(vx * svx + vy * svy)

    j_mag_sq = jx * jx + jy * jy
    weight = np.sqrt(j_mag_sq)
    stable_mask = np.isfinite(eig_alignment) & (weight > 1e-8)
    total = float(np.sum(weight[stable_mask]))
    if total <= 0.0:
        class_agreement_weighted = 0.0
        eig_alignment_weighted = 0.0
    else:
        class_agreement_weighted = float(np.sum(weight[stable_mask] * class_agreement[stable_mask]) / total)
        eig_alignment_weighted = float(np.sum(weight[stable_mask] * eig_alignment[stable_mask]) / total)
    status = "pass" if class_agreement_weighted >= 0.85 and eig_alignment_weighted >= 0.75 else "exploratory"
    principal = ((jx * vx + jy * vy) ** 2) / (j_mag_sq + eps)
    return {
        "status": status,
        "threshold": threshold,
        "class_agreement_weighted": class_agreement_weighted,
        "eig_alignment_weighted": eig_alignment_weighted,
        "principal_alignment": principal,
        "hessian_shape_class": raw_class,
    }


def _structure_tensor_data(gx: np.ndarray, gy: np.ndarray, radius: int) -> dict[str, np.ndarray]:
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
    anisotropy = np.clip((lam_hi - lam_lo) / (lam_hi + lam_lo + 1e-12), 0.0, 1.0)
    return {"vx": vx, "vy": vy, "anisotropy": anisotropy}


def _l1d_layer_data(jx: np.ndarray, jy: np.ndarray, gx: np.ndarray, gy: np.ndarray, *, eps: float) -> dict[str, Any]:
    t1 = _structure_tensor_data(gx, gy, 1)
    t2 = _structure_tensor_data(gx, gy, 2)
    t4 = _structure_tensor_data(gx, gy, 4)
    dir12 = np.abs(t1["vx"] * t2["vx"] + t1["vy"] * t2["vy"])
    dir24 = np.abs(t2["vx"] * t4["vx"] + t2["vy"] * t4["vy"])
    dir14 = np.abs(t1["vx"] * t4["vx"] + t1["vy"] * t4["vy"])
    confidence = np.minimum.reduce([t1["anisotropy"], t2["anisotropy"], t4["anisotropy"]])
    j_mag_sq = jx * jx + jy * jy
    return {
        "alignment": ((jx * t2["vx"] + jy * t2["vy"]) ** 2) / (j_mag_sq + eps),
        "adjacent_stability": np.minimum(dir12, dir24),
        "long_stability": dir14,
        "anisotropy_confidence": confidence,
    }


def _region_metrics(
    region: dict[str, Any],
    *,
    alignment: np.ndarray,
    use_weight: np.ndarray,
    c: np.ndarray,
    steps: list[int],
    hessian_data: dict[str, Any] | None,
    emit_l1_l2: bool,
    l1d_data: dict[str, Any] | None,
    emit_l1d: bool,
    persist_alignment_min: float,
    persist_tension_max: float,
) -> dict[str, Any]:
    mask2 = region["mask"]
    mask = mask2[None, :, :]
    weights = use_weight * mask
    align_mean, align_std = _weighted_stats(alignment, weights)
    total_weight = float(np.sum(weights))
    tension = float(np.sum(weights[alignment < 0.0]) / total_weight) if total_weight > 0.0 else 0.0
    align_by_step, tension_by_step, weight_by_step = _per_step_alignment_tension(alignment, weights)
    valid_steps = weight_by_step > 0.0
    persist_hits = valid_steps & (align_by_step >= persist_alignment_min) & (tension_by_step <= persist_tension_max)
    persistence = float(np.sum(persist_hits) / np.sum(valid_steps)) if np.any(valid_steps) else 0.0
    occupancy_by_step = np.sum(c * mask, axis=(1, 2))
    null_results = _null_mask_results(
        region,
        alignment=alignment,
        l1d_alignment=(l1d_data["alignment"] if l1d_data is not None else None),
        use_weight=use_weight,
        c=c,
    )
    principal_mean = None
    hessian_shape_use: dict[str, float] = {}
    curvature_class_use: dict[str, float] = {}
    l1d_alignment = None
    l1d_adjacent = None
    l1d_long = None
    l1d_confidence = None
    l1d_null = None
    l1d_delta = None
    l1d_added = False
    l1d_status = "unavailable"
    l1d_reasons = ["l1d_layer_not_emitted"]
    if emit_l1_l2 and hessian_data is not None:
        principal_mean, _ = _weighted_stats(hessian_data["principal_alignment"], weights)
        classes = hessian_data["hessian_shape_class"]
        for cls in ("positive_definite", "negative_definite", "indefinite", "flat_or_weak"):
            hessian_shape_use[cls] = float(np.sum(weights[classes == cls]))
        total_class = sum(hessian_shape_use.values())
        if total_class > 0.0:
            hessian_shape_use = {key: value / total_class for key, value in hessian_shape_use.items()}
        curvature_class_use = dict(hessian_shape_use)
    if emit_l1d and l1d_data is not None:
        l1d_alignment, _ = _weighted_stats(l1d_data["alignment"], weights)
        l1d_adjacent, _ = _weighted_stats(l1d_data["adjacent_stability"], weights)
        l1d_long, _ = _weighted_stats(l1d_data["long_stability"], weights)
        l1d_confidence, _ = _weighted_stats(l1d_data["anisotropy_confidence"], weights)
        l1d_status = "emitted" if l1d_adjacent >= 0.85 and l1d_confidence >= 0.10 else "unavailable"
        l1d_reasons = [] if l1d_status == "emitted" else ["adjacent_scale_tensor_direction_or_anisotropy_gate_not_passed"]
        if null_results and null_results[0].get("l1d_tensor_direction_alignment_mean") is not None:
            l1d_null = float(null_results[0]["l1d_tensor_direction_alignment_mean"])
            l1d_delta = float(l1d_alignment - l1d_null)
            l0_delta = null_results[0].get("alignment_mean")
            if l0_delta is not None:
                l0_delta = align_mean - float(l0_delta)
                l1d_added = bool(l1d_status == "emitted" and abs(l1d_delta) >= abs(l0_delta) + 0.05)
    return {
        "region_id": region["region_id"],
        "region_class": region["region_class"],
        "source_primitive_refs": region["source_primitive_refs"],
        "mask_source": region["mask_source"],
        "mask_projection_method": region["mask_projection_method"],
        "mask_comparability_class": region["mask_comparability_class"],
        "telemetry_grid_shape": [int(mask2.shape[0]), int(mask2.shape[1])],
        "mask_area_pixels": float(np.sum(mask2)),
        "min_component_width_pixels": region["min_component_width_pixels"],
        "resolution_label": region["resolution_label"],
        "resolution_claim_ceiling": region["resolution_claim_ceiling"],
        "alignment_mean": align_mean,
        "alignment_std": align_std,
        "tension_fraction": tension,
        "persistence_fraction": persistence,
        "use_integral": float(np.mean(np.sum(weights, axis=(1, 2)))),
        "occupancy_integral": float(np.mean(occupancy_by_step)),
        "principal_curvature_alignment_mean": principal_mean,
        "l1d_tensor_direction_alignment_mean": l1d_alignment,
        "l1d_adjacent_scale_stability_mean": l1d_adjacent,
        "l1d_long_scale_stability_mean": l1d_long,
        "l1d_anisotropy_confidence_mean": l1d_confidence,
        "l1d_real_null_delta": l1d_delta,
        "l1d_added_value_over_l0": l1d_added,
        "l1d_emission_status": l1d_status,
        "l1d_reason_codes": l1d_reasons,
        "curvature_class_use": curvature_class_use,
        "hessian_shape_class_use": hessian_shape_use,
        "interpreted_geometry_class_use": {},
        "curvature_update_correlation": None,
        "induced_geometry_alignment_mean": None,
        "sampled_steps": steps,
        "null_mask_results": null_results,
        "interpretation": {
            "evidence_label": "measured_outcome",
            "summary": (
                "Diagnostic flux-gradient and neutral Hessian-shape readback. Region-specific mechanism claims remain blocked "
                "until null-mask comparison and, for fine components, sufficient resolution are available. Interpreted geometry "
                "classes are intentionally not emitted without C/energy convention promotion."
            ),
            "blocked_claims": [
                "region_specific_signal_without_null_mask",
                "fine_component_mechanism_without_resolution",
            ],
        },
    }


def _null_mask_results(
    region: dict[str, Any],
    *,
    alignment: np.ndarray,
    l1d_alignment: np.ndarray | None = None,
    use_weight: np.ndarray,
    c: np.ndarray,
) -> list[dict[str, Any]]:
    mask2 = region["mask"]
    if region["region_id"] == "whole_field" or region["mask_source"] == "whole_field":
        return [
            {
                "null_type": "not_applicable",
                "status": "not_applicable",
                "alignment_mean": None,
                "tension_fraction": None,
                "use_integral": None,
                "occupancy_integral": None,
                "l1d_tensor_direction_alignment_mean": None,
                "interpretation": "Whole-field region has no spatially shifted null mask.",
            }
        ]
    shift_y = max(1, mask2.shape[0] // 4)
    shift_x = max(1, mask2.shape[1] // 4)
    shifted = np.roll(np.roll(mask2, shift_y, axis=0), shift_x, axis=1)
    weights = use_weight * shifted[None, :, :]
    align_mean, _ = _weighted_stats(alignment, weights)
    total_weight = float(np.sum(weights))
    tension = float(np.sum(weights[alignment < 0.0]) / total_weight) if total_weight > 0.0 else 0.0
    occupancy_by_step = np.sum(c * shifted[None, :, :], axis=(1, 2))
    l1d_null_mean = None
    if l1d_alignment is not None:
        l1d_null_mean, _ = _weighted_stats(l1d_alignment, weights)
    return [
        {
            "null_type": "shifted_mask_same_area",
            "status": "pass",
            "alignment_mean": align_mean,
            "tension_fraction": tension,
            "use_integral": float(np.mean(np.sum(weights, axis=(1, 2)))),
            "occupancy_integral": float(np.mean(occupancy_by_step)),
            "l1d_tensor_direction_alignment_mean": l1d_null_mean,
            "interpretation": "Deterministic shifted-mask control on the same telemetry grid; used to bound region-specific interpretation.",
        }
    ]


def _infer_run_id(field_dump: Path) -> str:
    parent = field_dump.parent.parent
    return parent.name if parent.name else field_dump.stem


def _infer_jsonl(field_dump: Path) -> Path | None:
    candidate = field_dump.with_suffix("").with_suffix(".jsonl")
    if candidate.exists():
        return candidate
    matches = sorted(field_dump.parent.glob("*.jsonl"))
    return matches[0] if matches else None


def _infer_seed(header: dict[str, Any], run_id: str) -> int:
    seed = header.get("seed")
    if isinstance(seed, int):
        return seed
    for token in run_id.replace("_", "-").split("-"):
        if token.startswith("seed"):
            suffix = token.removeprefix("seed")
            if suffix.isdigit():
                return int(suffix)
        if token.isdigit() and len(token) == 4:
            return int(token)
    return 0


def _infer_perturbation(run_id: str) -> float | None:
    if "minus025" in run_id:
        return -0.025
    if "plus000" in run_id:
        return 0.0
    if "plus050" in run_id:
        return 0.05
    return None


def _infer_lane(run_id: str) -> str:
    for lane in ("control", "positive", "holdout"):
        if lane in run_id:
            return lane
    return "unknown"


def build_report(args: argparse.Namespace) -> dict[str, Any]:
    field_dump = Path(args.field_dump)
    landscape_path = Path(args.landscape)
    if not field_dump.exists():
        raise FileNotFoundError(f"field dump not found: {field_dump}")
    if not landscape_path.exists():
        raise FileNotFoundError(f"landscape config not found: {landscape_path}")
    telemetry_jsonl = Path(args.telemetry_jsonl) if args.telemetry_jsonl else _infer_jsonl(field_dump)
    header = _load_jsonl_header(telemetry_jsonl)
    landscape = _load_json(landscape_path)

    with np.load(field_dump) as npz:
        jx, jy, gx, gy, c, steps = _step_aligned_arrays(npz)

    eps = float(args.eps)
    j_mag = np.sqrt(jx * jx + jy * jy)
    grad_mag = np.sqrt(gx * gx + gy * gy)
    denom = j_mag * grad_mag + eps
    raw_alignment = (jx * gx + jy * gy) / denom
    compatible_alignment = -raw_alignment
    use_weight = j_mag * grad_mag
    hessian_data = _hessian_layer_data(c, jx, jy, eps=eps)
    emit_l1_l2 = hessian_data["status"] == "pass"
    l1d_data = _l1d_layer_data(jx, jy, gx, gy, eps=eps)
    l1d_global_adjacent, _ = _weighted_stats(l1d_data["adjacent_stability"], j_mag)
    l1d_global_confidence, _ = _weighted_stats(l1d_data["anisotropy_confidence"], j_mag)
    emit_l1d = l1d_global_adjacent >= 0.85 and l1d_global_confidence >= 0.10

    _, ny, nx = c.shape
    regions = _build_masks(landscape, ny, nx)
    region_reports = [
        _region_metrics(
            region,
            alignment=compatible_alignment,
            use_weight=use_weight,
            c=c,
            steps=steps,
            hessian_data=hessian_data,
            emit_l1_l2=emit_l1_l2,
            l1d_data=l1d_data,
            emit_l1d=emit_l1d,
            persist_alignment_min=float(args.persist_alignment_min),
            persist_tension_max=float(args.persist_tension_max),
        )
        for region in regions
    ]

    cadence = int(np.median(np.diff(steps))) if len(steps) > 1 else int(header.get("field_metric_downsample") or 1)
    runtime_family = str(header.get("sim_version") or header.get("sim_family") or "simulation-v22-cuda")
    field_downsample = int(header.get("field_metric_downsample") or args.field_downsample)
    source_shape = [int(ny * field_downsample), int(nx * field_downsample)]
    run_id = args.run_id or _infer_run_id(field_dump)
    telemetry_ref = _rel(telemetry_jsonl) if telemetry_jsonl is not None else ""

    report = {
        "schema_id": "p28_flux_curvature_experience_report_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "report_id": args.report_id or f"p28_l0_{run_id}",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_run": {
            "run_id": run_id,
            "campaign_ref": args.campaign_ref,
            "field_dump_ref": _rel(field_dump),
            "telemetry_jsonl_ref": telemetry_ref,
            "lane_id": args.lane_id or _infer_lane(run_id),
            "seed": int(args.seed) if args.seed is not None else _infer_seed(header, run_id),
            "perturbation": float(args.perturbation) if args.perturbation is not None else _infer_perturbation(run_id),
            "steps": int(args.steps) if args.steps is not None else int(max(steps)),
        },
        "source_landscape": {
            "landscape_ref": _rel(landscape_path),
            "landscape_schema_version": str(landscape.get("schema_version") or "unknown"),
            "mask_policy_ref": MASK_POLICY_REF,
        },
        "runtime_envelope": {
            "runtime_code_surface": str(header.get("sim_script") or "simulations/active/simulation-v22-cuda.py"),
            "runtime_family": runtime_family,
            "telemetry_grid_shape": [int(ny), int(nx)],
            "source_grid_shape": source_shape,
            "field_downsample": field_downsample,
            "field_interval": cadence,
        },
        "detector_scope": {
            "detector_surface": "Paper-28 L0 retrospective flux-gradient diagnostic",
            "claim_gate_status": "diagnostic_only",
            "non_promoting": True,
        },
        "metric_layers": {
            "L0_flux_gradient": {"status": "emitted", "reason_codes": []},
            "L1d_structure_tensor_direction_proxy": {
                "status": "emitted" if emit_l1d else "unavailable",
                "reason_codes": [] if emit_l1d else ["structure_tensor_direction_or_anisotropy_gate_not_passed"],
            },
            "L1r_true_hessian_direction_geometry_qualified_region": {
                "status": "unavailable",
                "reason_codes": ["selected_region_geometry_qualified_active_null_layer_not_run"],
            },
            "L3a_targeted_update_correlation_cell4_E1": {
                "status": "unavailable",
                "reason_codes": ["targeted_l3a_step34_layer_not_run"],
            },
            "L1_principal_curvature": {
                "status": "emitted" if emit_l1_l2 else "unavailable",
                "reason_codes": [] if emit_l1_l2 else ["hessian_stability_not_passed"],
            },
            "L2_curvature_classes": {
                "status": "emitted" if emit_l1_l2 else "unavailable",
                "reason_codes": [] if emit_l1_l2 else ["hessian_stability_not_passed", "C_energy_convention_not_calibrated"],
            },
            "L3_curvature_update": {"status": "unavailable", "reason_codes": ["curvature_update_not_implemented"]},
            "L4_induced_geometry": {"status": "unavailable", "reason_codes": ["operator_alignment_contract_not_implemented"]},
        },
        "analysis_provenance": {
            "analyzer_version": ANALYZER_VERSION,
            "input_artifact_hashes": {
                "field_dump_ref": _sha256(field_dump),
                "landscape_ref": _sha256(landscape_path),
                **({"telemetry_jsonl_ref": _sha256(telemetry_jsonl)} if telemetry_jsonl is not None and telemetry_jsonl.exists() else {}),
            },
            "snapshot_cadence": cadence,
            "sampled_step_ids": steps,
            "gradient_method": "stored_post_gradC",
            "hessian_method": "central_difference_periodic_vs_smooth3_central_difference_stability_check",
            "hessian_stability_status": hessian_data["status"],
            "flux_source": "stored",
            "flux_field_keys": [JX_KEY, JY_KEY],
            "gradient_field_keys": [GX_KEY, GY_KEY],
            "C_field_key": C_KEY,
            "stored_step_intersection": steps,
            "compatible_alignment_sign": -1,
            "sign_calibration_ref": SIGN_POLICY_REF,
            "duplicate_J_step_policy": "first_post_J_postclamp_occurrence_per_step",
            "raw_alignment_formula": "A_raw = (J_C dot grad C) / (|J_C| |grad C| + eps)",
            "compatible_alignment_formula": "A_compatible = -A_raw",
            "boundary_condition": "stored_runtime_telemetry_grid",
            "curvature_thresholds": {
                "flat_or_weak_abs_eigenvalue_threshold": hessian_data["threshold"],
                "class_agreement_weighted": hessian_data["class_agreement_weighted"],
                "principal_eigenvector_alignment_weighted": hessian_data["eig_alignment_weighted"],
                "stability_class_agreement_min": 0.85,
                "stability_eigenvector_alignment_min": 0.75,
                "l1d_adjacent_scale_stability_weighted": l1d_global_adjacent,
                "l1d_anisotropy_confidence_weighted": l1d_global_confidence,
                "l1d_adjacent_scale_stability_min": 0.85,
                "l1d_anisotropy_confidence_min": 0.10,
                "C_energy_convention_status": "not_promoted_to_interpreted_geometry_classes",
            },
            "unavailable_layers": (
                ([] if emit_l1d else ["L1d"])
                + ["L1r", "L3a"]
                + (["L3", "L4"] if emit_l1_l2 else ["L1", "L2", "L3", "L4"])
            ),
            "eps": eps,
            "thresholds": {
                "minimum_reportable_mask_area_pixels": 16,
                "minimum_component_width_pixels_for_component_claim": 2.0,
                "persistence_alignment_min": float(args.persist_alignment_min),
                "persistence_tension_max": float(args.persist_tension_max),
            },
            "null_mask_policy": "required_for_region_specific_signal",
        },
        "regions": region_reports,
        "claim_ceiling": "diagnostic",
        "blocked_claims": [
            "subjective_experience",
            "agency",
            "semantic_transfer",
            "formal_collapse",
            "formal_spark",
            "pygrc_equivalent_event_semantics",
            "region_specific_signal_without_null_mask",
            "global_true_l1_from_selected_region_l1r",
            "persistent_experience_from_l1r_direction_only",
        ],
        "report_status": "diagnostic_complete",
    }
    errors = validate_p28_flux_curvature_experience_report(report)
    if errors:
        raise ValueError("generated report failed validation: " + "; ".join(errors))
    return report


def write_summary(report: dict[str, Any], path: Path) -> None:
    whole = next((region for region in report["regions"] if region["region_id"] == "whole_field"), report["regions"][0])
    under = [region for region in report["regions"] if region["resolution_label"] == "under_resolved"]
    emitted = [
        key.split("_", 1)[0]
        for key, value in report["metric_layers"].items()
        if value["status"] == "emitted"
    ]
    lines = [
        f"# {report['report_id']}",
        "",
        f"- source_run: `{report['source_run']['run_id']}`",
        f"- landscape: `{report['source_landscape']['landscape_ref']}`",
        f"- claim_ceiling: `{report['claim_ceiling']}`",
        f"- emitted_layers: `{', '.join(emitted)}`",
        f"- whole_field_alignment_mean: `{whole['alignment_mean']:.6f}`",
        f"- whole_field_tension_fraction: `{whole['tension_fraction']:.6f}`",
        f"- whole_field_persistence_fraction: `{whole['persistence_fraction']:.6f}`",
        f"- whole_field_principal_curvature_alignment_mean: `{whole['principal_curvature_alignment_mean']}`",
        f"- hessian_stability_status: `{report['analysis_provenance']['hessian_stability_status']}`",
        f"- region_count: `{len(report['regions'])}`",
        f"- under_resolved_region_count: `{len(under)}`",
        "",
        "Interpretation boundary: L0 is a diagnostic flux-gradient readback. Region-specific and fine-component claims remain blocked until null-mask and resolution gates pass.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compute Paper-28 L0 flux-curvature diagnostic report.")
    parser.add_argument("--field-dump", required=True, help="Path to .fields.npz telemetry dump")
    parser.add_argument("--landscape", required=True, help="Path to LandscapeSpec JSON")
    parser.add_argument("--out", required=True, help="Output JSON report path")
    parser.add_argument("--summary-out", default=None, help="Optional markdown summary path")
    parser.add_argument("--telemetry-jsonl", default=None, help="Optional telemetry JSONL path")
    parser.add_argument("--campaign-ref", default="", help="Campaign root/reference for report provenance")
    parser.add_argument("--report-id", default=None)
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--lane-id", default=None)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--perturbation", type=float, default=None)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--eps", type=float, default=1e-8)
    parser.add_argument("--persist-alignment-min", type=float, default=0.5)
    parser.add_argument("--persist-tension-max", type=float, default=0.1)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    report = build_report(args)
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    if args.summary_out:
        summary_out = Path(args.summary_out)
        summary_out.parent.mkdir(parents=True, exist_ok=True)
        write_summary(report, summary_out)
    print(f"[P28] wrote {out}")
    if args.summary_out:
        print(f"[P28] wrote {args.summary_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
