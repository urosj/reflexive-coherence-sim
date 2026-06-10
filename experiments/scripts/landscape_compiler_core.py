"""Core compiler and detectability utilities for Paper-15 landscapes."""

from __future__ import annotations

import hashlib
import json
import math
import time
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Sequence

import numpy as np

from landscape_schema import SCHEMA_VERSION, normalize_and_validate_spec
from p26_representation_adequacy_contract import (
    REPRESENTATION_ADEQUACY_VERSION,
    REQUESTED_ARTIFACTS as P26_REQUESTED_ARTIFACTS,
    SCHEMA_ID as P26_ADEQUACY_SCHEMA_ID,
    validate_p26_representation_adequacy_optin,
)
from p26_rich_region_descriptor_contract import validate_p26_rich_region_descriptor


COMPILER_VERSION = "0.3.0"
EPS = 1e-12
DISTANCE_MODE_EUCLIDEAN = "euclidean"
DISTANCE_MODE_PERIODIC_TORUS = "periodic_torus"


@dataclass(frozen=True)
class Grid2D:
    nx: int
    ny: int
    dx: float
    x: np.ndarray
    y: np.ndarray


@dataclass(frozen=True)
class PrimitiveRecord:
    index: int
    prim_type: str
    name: str


def iso_utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def build_grid(nx: int, ny: int, dx: float) -> Grid2D:
    x = np.linspace(0.0, 1.0, nx, dtype=np.float32)
    y = np.linspace(0.0, 1.0, ny, dtype=np.float32)
    X, Y = np.meshgrid(x, y)
    return Grid2D(nx=nx, ny=ny, dx=dx, x=X, y=Y)


def _resolve_geometry_defaults(spec: Mapping[str, Any]) -> tuple[str, float, float]:
    geometry = spec.get("geometry", {})
    if not isinstance(geometry, Mapping):
        return DISTANCE_MODE_EUCLIDEAN, 1.0, 1.0

    mode = str(geometry.get("distance_mode", DISTANCE_MODE_EUCLIDEAN))
    period_x = float(geometry.get("period_x", 1.0))
    period_y = float(geometry.get("period_y", 1.0))
    return mode, period_x, period_y


def _resolve_primitive_distance_mode(prim: Mapping[str, Any], default_mode: str) -> str:
    override = str(prim.get("distance_mode_override", "inherit"))
    if override == "inherit":
        return default_mode
    return override


def _signed_delta_to_point(
    grid: Grid2D,
    center: Sequence[float],
    *,
    distance_mode: str = DISTANCE_MODE_EUCLIDEAN,
    period_x: float = 1.0,
    period_y: float = 1.0,
) -> tuple[np.ndarray, np.ndarray]:
    cx, cy = float(center[0]), float(center[1])
    dx = grid.x - cx
    dy = grid.y - cy
    if distance_mode == DISTANCE_MODE_EUCLIDEAN:
        return dx, dy
    if distance_mode == DISTANCE_MODE_PERIODIC_TORUS:
        if period_x <= 0.0 or period_y <= 0.0:
            raise ValueError("period_x and period_y must be positive for periodic_torus distance mode")
        dx = np.mod(dx + (0.5 * period_x), period_x) - (0.5 * period_x)
        dy = np.mod(dy + (0.5 * period_y), period_y) - (0.5 * period_y)
        return dx, dy
    raise ValueError(f"Unsupported distance mode: {distance_mode!r}")


def _distance_to_point(
    grid: Grid2D,
    center: Sequence[float],
    *,
    distance_mode: str = DISTANCE_MODE_EUCLIDEAN,
    period_x: float = 1.0,
    period_y: float = 1.0,
) -> np.ndarray:
    dx, dy = _signed_delta_to_point(
        grid,
        center,
        distance_mode=distance_mode,
        period_x=period_x,
        period_y=period_y,
    )
    return np.sqrt(dx * dx + dy * dy, dtype=np.float32)


def _ridge_distance_to_parent(
    grid: Grid2D,
    parent_center: Sequence[float],
    prim: Mapping[str, Any],
    *,
    distance_mode: str,
    period_x: float,
    period_y: float,
) -> np.ndarray:
    shape_mode = str(prim.get("shape_mode", "circular"))
    anisotropy = float(prim.get("anisotropy_ratio", 1.0))
    orientation_deg = float(prim.get("orientation_deg", 0.0))
    mod_amp = float(prim.get("angular_modulation_amplitude", 0.0))
    mod_phase_deg = float(prim.get("angular_modulation_phase_deg", 0.0))

    # Preserve the legacy path exactly for default circular ridges.
    if (
        shape_mode == "circular"
        and abs(anisotropy - 1.0) <= EPS
        and abs(mod_amp) <= EPS
    ):
        return _distance_to_point(
            grid,
            parent_center,
            distance_mode=distance_mode,
            period_x=period_x,
            period_y=period_y,
        )

    dx, dy = _signed_delta_to_point(
        grid,
        parent_center,
        distance_mode=distance_mode,
        period_x=period_x,
        period_y=period_y,
    )

    theta = math.radians(orientation_deg)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    x_rot = cos_t * dx + sin_t * dy
    y_rot = -sin_t * dx + cos_t * dy

    if shape_mode == "elliptic":
        base_r = np.sqrt((x_rot / max(EPS, anisotropy)) ** 2 + y_rot**2, dtype=np.float32)
    else:
        base_r = np.sqrt(x_rot * x_rot + y_rot * y_rot, dtype=np.float32)

    if abs(mod_amp) <= EPS:
        return base_r

    phase = math.radians(mod_phase_deg)
    angle = np.arctan2(y_rot, x_rot)
    modulation = 1.0 + mod_amp * np.cos(angle - phase)
    modulation = np.maximum(modulation, EPS)
    return (base_r / modulation).astype(np.float32, copy=False)


def _path_points(path_type: str, p0: Sequence[float], p1: Sequence[float], control_points: Sequence[Sequence[float]]) -> np.ndarray:
    points: List[np.ndarray] = []
    p0a = np.asarray(p0, dtype=np.float32)
    p1a = np.asarray(p1, dtype=np.float32)

    if path_type == "straight" or not control_points:
        return np.vstack([p0a, p1a])

    cps = [np.asarray(cp, dtype=np.float32) for cp in control_points]

    if path_type == "polyline":
        return np.vstack([p0a, *cps, p1a])

    # bezier path
    t = np.linspace(0.0, 1.0, 256, dtype=np.float32)
    if len(cps) == 1:
        c0 = cps[0]
        for tau in t:
            points.append((1.0 - tau) ** 2 * p0a + 2.0 * (1.0 - tau) * tau * c0 + tau**2 * p1a)
    elif len(cps) >= 2:
        c0, c1 = cps[0], cps[1]
        for tau in t:
            points.append(
                (1.0 - tau) ** 3 * p0a
                + 3.0 * (1.0 - tau) ** 2 * tau * c0
                + 3.0 * (1.0 - tau) * tau**2 * c1
                + tau**3 * p1a
            )
    else:
        return np.vstack([p0a, p1a])

    return np.vstack(points).astype(np.float32)


def _polyline_distance(
    grid: Grid2D,
    points: np.ndarray,
    *,
    distance_mode: str = DISTANCE_MODE_EUCLIDEAN,
    period_x: float = 1.0,
    period_y: float = 1.0,
) -> np.ndarray:
    if points.shape[0] < 2:
        raise ValueError("Polyline requires at least two points.")

    best = np.full((grid.ny, grid.nx), np.inf, dtype=np.float32)
    px = grid.x
    py = grid.y
    path_points = points
    shift_pairs: Iterable[tuple[float, float]] = [(0.0, 0.0)]

    if distance_mode == DISTANCE_MODE_PERIODIC_TORUS:
        # Unwrap polyline into a shortest-step representation, then measure
        # distance against nearby tiled lifts of that one representative path.
        unwrapped = np.asarray(points, dtype=np.float32).copy()
        for j in range(1, unwrapped.shape[0]):
            raw_dx = float(points[j, 0] - points[j - 1, 0])
            raw_dy = float(points[j, 1] - points[j - 1, 1])
            wrapped_dx = raw_dx - round(raw_dx / max(EPS, period_x)) * period_x
            wrapped_dy = raw_dy - round(raw_dy / max(EPS, period_y)) * period_y
            unwrapped[j, 0] = unwrapped[j - 1, 0] + wrapped_dx
            unwrapped[j, 1] = unwrapped[j - 1, 1] + wrapped_dy
        path_points = unwrapped
        shift_pairs = (
            (sx * period_x, sy * period_y)
            for sx in (-1, 0, 1)
            for sy in (-1, 0, 1)
        )
    elif distance_mode != DISTANCE_MODE_EUCLIDEAN:
        raise ValueError(f"Unsupported distance mode: {distance_mode!r}")

    for i in range(path_points.shape[0] - 1):
        ax, ay = path_points[i]
        bx, by = path_points[i + 1]

        for shift_x, shift_y in shift_pairs:
            axt = ax + shift_x
            ayt = ay + shift_y
            bxt = bx + shift_x
            byt = by + shift_y
            abx = bxt - axt
            aby = byt - ayt
            denom = abx * abx + aby * aby
            if denom <= EPS:
                d2 = (px - axt) ** 2 + (py - ayt) ** 2
            else:
                t = ((px - axt) * abx + (py - ayt) * aby) / denom
                t = np.clip(t, 0.0, 1.0)
                qx = axt + t * abx
                qy = ayt + t * aby
                d2 = (px - qx) ** 2 + (py - qy) ** 2
            np.minimum(best, d2, out=best)
    return np.sqrt(best, dtype=np.float32)


def _compose(c0: np.ndarray, contrib: np.ndarray, mask: np.ndarray, mode: str) -> None:
    if mode == "overwrite":
        c0[mask] = contrib[mask]
    elif mode == "blend":
        c0[mask] = 0.5 * c0[mask] + 0.5 * contrib[mask]
    elif mode == "max":
        c0[mask] = np.maximum(c0[mask], contrib[mask])
    elif mode == "min":
        c0[mask] = np.minimum(c0[mask], contrib[mask])
    else:
        raise ValueError(f"Unsupported composition mode: {mode}")


def _make_value_mapper(spec: Mapping[str, Any]):
    potential = spec.get("potential", {})
    compile_policy = potential.get("compile_policy", {}) if isinstance(potential, Mapping) else {}
    transform = compile_policy.get("profile_transform", "none")
    if transform != "band_remap":
        return lambda v: float(v)

    remap = compile_policy.get("band_remap", {})
    src = remap.get("source", [0.0, 1.0])
    dst = remap.get("target", [0.0, 1.0])
    s0, s1 = float(src[0]), float(src[1])
    d0, d1 = float(dst[0]), float(dst[1])
    scale = (d1 - d0) / max(EPS, (s1 - s0))

    def mapper(v: float) -> float:
        vc = float(v)
        vr = d0 + (vc - s0) * scale
        return float(np.clip(vr, min(d0, d1), max(d0, d1)))

    return mapper


def _post_process(c0: np.ndarray, compile_cfg: Mapping[str, Any], dx: float) -> Dict[str, Any]:
    details: Dict[str, Any] = {}

    mass_cfg = compile_cfg.get("mass_normalization", {}) if isinstance(compile_cfg, Mapping) else {}
    mode = mass_cfg.get("mode", "none")
    target = float(mass_cfg.get("target", 0.0)) if isinstance(mass_cfg, Mapping) else 0.0
    if mode == "target_mass":
        current_mass = float(np.sum(c0, dtype=np.float64) * dx * dx)
        details["mass_before"] = current_mass
        if current_mass > EPS:
            c0 *= float(target / current_mass)
        details["mass_after"] = float(np.sum(c0, dtype=np.float64) * dx * dx)
    elif mode == "target_mean":
        current_mean = float(np.mean(c0, dtype=np.float64))
        details["mean_before"] = current_mean
        if current_mean > EPS:
            c0 *= float(target / current_mean)
        details["mean_after"] = float(np.mean(c0, dtype=np.float64))

    value_cfg = compile_cfg.get("value_range", {}) if isinstance(compile_cfg, Mapping) else {}
    if isinstance(value_cfg, Mapping) and value_cfg.get("mode") == "clamp":
        vmin = float(value_cfg.get("min", 0.0))
        vmax = float(value_cfg.get("max", 1.0))
        np.clip(c0, vmin, vmax, out=c0)
        details["clamp"] = {"min": vmin, "max": vmax}

    return details


def compile_landscape(spec: Mapping[str, Any], *, nx: int, ny: int, dx: float) -> Dict[str, Any]:
    normalized, errors = normalize_and_validate_spec(spec)
    if errors:
        raise ValueError("Invalid LandscapeSpec: " + "; ".join(errors))

    grid = build_grid(nx=nx, ny=ny, dx=dx)
    c0 = np.zeros((ny, nx), dtype=np.float32)
    ridge_mask = np.zeros((ny, nx), dtype=bool)
    valley_mask = np.zeros((ny, nx), dtype=bool)
    basin_labels = np.zeros((ny, nx), dtype=np.int32)

    composition_mode = str(normalized.get("compile", {}).get("composition_mode", "blend"))
    map_value = _make_value_mapper(normalized)
    default_distance_mode, period_x, period_y = _resolve_geometry_defaults(normalized)

    basins_by_name: Dict[str, Mapping[str, Any]] = {}
    basin_label_by_name: Dict[str, int] = {}
    primitive_records: List[PrimitiveRecord] = []
    primitive_pixel_counts: Dict[str, int] = {}

    basin_counter = 0
    for idx, prim in enumerate(normalized["primitives"]):
        prim_type = str(prim["type"])
        name = str(prim["name"])
        primitive_records.append(PrimitiveRecord(index=idx, prim_type=prim_type, name=name))

        if prim_type == "basin":
            basin_counter += 1
            basins_by_name[name] = prim
            basin_label_by_name[name] = basin_counter

            distance_mode = _resolve_primitive_distance_mode(prim, default_distance_mode)
            dist = _distance_to_point(
                grid,
                prim["center"],
                distance_mode=distance_mode,
                period_x=period_x,
                period_y=period_y,
            )
            mask = dist <= float(prim["radius"])
            contrib = np.full_like(c0, map_value(float(prim["coherence"])), dtype=np.float32)
            _compose(c0, contrib, mask, composition_mode)
            basin_labels[mask] = basin_counter
            primitive_pixel_counts[name] = int(np.count_nonzero(mask))

        elif prim_type == "ridge":
            parent = str(prim["parent"])
            parent_basin = basins_by_name[parent]
            distance_mode = _resolve_primitive_distance_mode(prim, default_distance_mode)
            dist = _ridge_distance_to_parent(
                grid,
                parent_basin["center"],
                prim,
                distance_mode=distance_mode,
                period_x=period_x,
                period_y=period_y,
            )
            inner = float(prim["inner_radius"])
            outer = float(prim["outer_radius"])
            annulus = (dist >= inner) & (dist <= outer)
            t = np.clip((dist - inner) / max(EPS, outer - inner), 0.0, 1.0)
            interior = map_value(float(prim["interior_coherence"]))
            exterior = map_value(float(prim["exterior_coherence"]))
            ridge_values = interior * (1.0 - t) + exterior * t
            _compose(c0, ridge_values.astype(np.float32), annulus, composition_mode)
            ridge_mask |= annulus
            primitive_pixel_counts[name] = int(np.count_nonzero(annulus))

        elif prim_type == "valley":
            src = basins_by_name[str(prim["from"])]["center"]
            dst = basins_by_name[str(prim["to"])]["center"]
            points = _path_points(
                str(prim["path_type"]),
                src,
                dst,
                prim.get("control_points", []),
            )
            distance_mode = _resolve_primitive_distance_mode(prim, default_distance_mode)
            dist = _polyline_distance(
                grid,
                points,
                distance_mode=distance_mode,
                period_x=period_x,
                period_y=period_y,
            )
            half_w = 0.5 * float(prim["width"])
            mask = dist <= half_w
            contrib = np.full_like(c0, map_value(float(prim["coherence"])), dtype=np.float32)
            _compose(c0, contrib, mask, composition_mode)
            valley_mask |= mask
            primitive_pixel_counts[name] = int(np.count_nonzero(mask))

    post = _post_process(c0, normalized.get("compile", {}), dx)

    return {
        "C0": c0.astype(np.float32, copy=False),
        "ridge_mask": ridge_mask,
        "valley_mask": valley_mask,
        "basin_labels": basin_labels,
        "primitive_records": primitive_records,
        "primitive_pixel_counts": primitive_pixel_counts,
        "basin_label_by_name": basin_label_by_name,
        "normalized_spec": normalized,
        "postprocess": post,
    }


def connected_components(mask: np.ndarray, *, connectivity: int = 8) -> tuple[np.ndarray, List[int]]:
    if mask.ndim != 2:
        raise ValueError("connected_components expects a 2D mask")

    ny, nx = mask.shape
    labels = np.zeros((ny, nx), dtype=np.int32)
    sizes: List[int] = []

    if connectivity == 4:
        nbrs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    else:
        nbrs = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1),
        ]

    label = 0
    for y in range(ny):
        for x in range(nx):
            if not mask[y, x] or labels[y, x] != 0:
                continue
            label += 1
            q = deque([(y, x)])
            labels[y, x] = label
            size = 0
            while q:
                cy, cx = q.popleft()
                size += 1
                for dy, dx in nbrs:
                    nyy, nxx = cy + dy, cx + dx
                    if nyy < 0 or nyy >= ny or nxx < 0 or nxx >= nx:
                        continue
                    if not mask[nyy, nxx] or labels[nyy, nxx] != 0:
                        continue
                    labels[nyy, nxx] = label
                    q.append((nyy, nxx))
            sizes.append(size)
    return labels, sizes


def _dilate_one(mask: np.ndarray) -> np.ndarray:
    out = mask.copy()
    out[1:, :] |= mask[:-1, :]
    out[:-1, :] |= mask[1:, :]
    out[:, 1:] |= mask[:, :-1]
    out[:, :-1] |= mask[:, 1:]
    out[1:, 1:] |= mask[:-1, :-1]
    out[1:, :-1] |= mask[:-1, 1:]
    out[:-1, 1:] |= mask[1:, :-1]
    out[:-1, :-1] |= mask[1:, 1:]
    return out


def detectability_metrics(
    c0: np.ndarray,
    ridge_mask: np.ndarray,
    valley_mask: np.ndarray,
    basin_labels: np.ndarray,
    *,
    spec: Mapping[str, Any] | None = None,
) -> Dict[str, Any]:
    if c0.shape != ridge_mask.shape or c0.shape != valley_mask.shape or c0.shape != basin_labels.shape:
        raise ValueError("Shape mismatch in detectability inputs")

    ridge_comp_labels, ridge_sizes = connected_components(ridge_mask, connectivity=8)
    valley_comp_labels, valley_sizes = connected_components(valley_mask, connectivity=8)

    basin_ids, basin_counts = np.unique(basin_labels[basin_labels > 0], return_counts=True)
    basin_areas = {int(b): int(a) for b, a in zip(basin_ids, basin_counts)}

    dominant_basins = 0
    if basin_counts.size:
        largest = int(np.max(basin_counts))
        cutoff = max(16, int(0.15 * largest))
        dominant_basins = int(np.count_nonzero(basin_counts >= cutoff))

    # ridge loops: connected components not touching domain border
    ridge_loop_count = 0
    for comp_id in range(1, len(ridge_sizes) + 1):
        ys, xs = np.where(ridge_comp_labels == comp_id)
        if ys.size == 0:
            continue
        touches = bool(np.any(ys == 0) or np.any(ys == c0.shape[0] - 1) or np.any(xs == 0) or np.any(xs == c0.shape[1] - 1))
        if not touches:
            ridge_loop_count += 1

    # valley-basin adjacency graph
    adjacency: Dict[int, set[int]] = defaultdict(set)
    for comp_id in range(1, len(valley_sizes) + 1):
        comp = valley_comp_labels == comp_id
        if not np.any(comp):
            continue
        dil = _dilate_one(comp)
        touched = np.unique(basin_labels[dil & (basin_labels > 0)])
        touched_list = [int(x) for x in touched.tolist()]
        for i in range(len(touched_list)):
            for j in range(i + 1, len(touched_list)):
                a = touched_list[i]
                b = touched_list[j]
                adjacency[a].add(b)
                adjacency[b].add(a)

    basin_degree = {int(k): int(len(v)) for k, v in adjacency.items()}
    junction_count = int(sum(1 for deg in basin_degree.values() if deg >= 3))

    metrics: Dict[str, Any] = {
        "basin_count": int(len(basin_areas)),
        "dominant_basin_count": int(dominant_basins),
        "basin_areas": basin_areas,
        "ridge_component_count": int(len(ridge_sizes)),
        "ridge_loop_count": int(ridge_loop_count),
        "ridge_component_sizes": [int(x) for x in ridge_sizes],
        "valley_component_count": int(len(valley_sizes)),
        "valley_component_sizes": [int(x) for x in valley_sizes],
        "junction_count": int(junction_count),
        "basin_degree": basin_degree,
        "c0_mean": float(np.mean(c0, dtype=np.float64)),
        "c0_mass": float(np.sum(c0, dtype=np.float64)),
    }

    if spec is not None:
        grid = build_grid(nx=c0.shape[1], ny=c0.shape[0], dx=1.0)
        grad_y, grad_x = np.gradient(c0.astype(np.float32))
        grad_mag = np.sqrt(grad_x * grad_x + grad_y * grad_y, dtype=np.float32)
        grad_thresh = float(np.percentile(grad_mag, 75.0) * 0.5)
        default_distance_mode, period_x, period_y = _resolve_geometry_defaults(spec)

        primitives = list(spec.get("primitives", [])) if isinstance(spec, Mapping) else []
        basins = {str(p["name"]): p for p in primitives if isinstance(p, Mapping) and p.get("type") == "basin"}

        ridge_scores: Dict[str, float] = {}
        detected_ridges = 0
        declared_ridges = 0
        for prim in primitives:
            if not isinstance(prim, Mapping) or prim.get("type") != "ridge":
                continue
            declared_ridges += 1
            name = str(prim["name"])
            parent = str(prim["parent"])
            parent_basin = basins[parent]
            distance_mode = _resolve_primitive_distance_mode(prim, default_distance_mode)
            dist = _ridge_distance_to_parent(
                grid,
                parent_basin["center"],
                prim,
                distance_mode=distance_mode,
                period_x=period_x,
                period_y=period_y,
            )
            inner = float(prim["inner_radius"])
            outer = float(prim["outer_radius"])
            annulus = (dist >= inner) & (dist <= outer)
            if not np.any(annulus):
                ridge_scores[name] = 0.0
                continue
            score = float(np.mean(grad_mag[annulus], dtype=np.float64))
            ridge_scores[name] = score
            if score >= grad_thresh:
                detected_ridges += 1

        valley_scores: Dict[str, float] = {}
        detected_valleys = 0
        declared_valleys = 0
        declared_graph: Dict[str, set[str]] = defaultdict(set)
        for prim in primitives:
            if not isinstance(prim, Mapping) or prim.get("type") != "valley":
                continue
            declared_valleys += 1
            name = str(prim["name"])
            src_name = str(prim["from"])
            dst_name = str(prim["to"])
            src = basins[src_name]["center"]
            dst = basins[dst_name]["center"]
            declared_graph[src_name].add(dst_name)
            declared_graph[dst_name].add(src_name)
            points = _path_points(str(prim["path_type"]), src, dst, prim.get("control_points", []))
            distance_mode = _resolve_primitive_distance_mode(prim, default_distance_mode)
            dist = _polyline_distance(
                grid,
                points,
                distance_mode=distance_mode,
                period_x=period_x,
                period_y=period_y,
            )
            half_w = 0.5 * float(prim["width"])
            core = dist <= half_w
            ring = (dist > half_w) & (dist <= max(half_w + 1.0 / max(c0.shape), float(prim["width"])))
            if not np.any(core):
                valley_scores[name] = 0.0
                continue
            core_mean = float(np.mean(c0[core], dtype=np.float64))
            ring_mean = float(np.mean(c0[ring], dtype=np.float64)) if np.any(ring) else core_mean
            contrast = ring_mean - core_mean
            valley_scores[name] = contrast
            if contrast >= 0.005:
                detected_valleys += 1

        metrics["declared_ridge_count"] = int(declared_ridges)
        metrics["detected_ridge_count"] = int(detected_ridges)
        metrics["ridge_scores"] = ridge_scores
        metrics["declared_valley_count"] = int(declared_valleys)
        metrics["detected_valley_count"] = int(detected_valleys)
        metrics["valley_scores"] = valley_scores
        metrics["ridge_gradient_threshold"] = grad_thresh
        metrics["declared_basin_degree"] = {k: int(len(v)) for k, v in declared_graph.items()}
        metrics["declared_junction_count"] = int(sum(1 for v in declared_graph.values() if len(v) >= 3))

    return metrics


def family_expectations(family_name: str) -> Dict[str, Dict[str, int | str]]:
    name = family_name.strip().lower()
    if name in {"cell-0", "cell0"}:
        return {
            "basin_count": {"op": "eq", "value": 1},
            "detected_ridge_count": {"op": "min", "value": 1},
            "detected_valley_count": {"op": "eq", "value": 0},
            "declared_junction_count": {"op": "eq", "value": 0},
        }
    if name in {"cell-1", "cell1"}:
        return {
            "basin_count": {"op": "eq", "value": 2},
            "detected_ridge_count": {"op": "min", "value": 2},
            "detected_valley_count": {"op": "eq", "value": 0},
            "declared_junction_count": {"op": "eq", "value": 0},
        }
    if name in {"cell-2", "cell2"}:
        return {
            "basin_count": {"op": "eq", "value": 5},
            "detected_ridge_count": {"op": "min", "value": 5},
            "detected_valley_count": {"op": "eq", "value": 0},
            "declared_junction_count": {"op": "eq", "value": 0},
        }
    if name in {"cell-3", "cell3"}:
        return {
            "basin_count": {"op": "eq", "value": 5},
            "detected_ridge_count": {"op": "min", "value": 5},
            "detected_valley_count": {"op": "min", "value": 3},
            "declared_junction_count": {"op": "eq", "value": 0},
        }
    if name in {"cell-4", "cell4"}:
        return {
            "basin_count": {"op": "eq", "value": 6},
            "detected_ridge_count": {"op": "min", "value": 6},
            "detected_valley_count": {"op": "min", "value": 4},
            "declared_junction_count": {"op": "min", "value": 1},
        }
    raise ValueError(f"Unknown family name: {family_name}")


def evaluate_expectations(
    metrics: Mapping[str, Any],
    expected: Mapping[str, Mapping[str, int | str]],
) -> tuple[bool, List[str]]:
    failures: List[str] = []
    for key, rule in expected.items():
        op = str(rule["op"])
        want = int(rule["value"])
        got = int(metrics.get(key, -1))
        if op == "eq":
            if got != want:
                failures.append(f"{key}: expected == {want}, got {got}")
        elif op == "min":
            if got < want:
                failures.append(f"{key}: expected >= {want}, got {got}")
        else:
            failures.append(f"{key}: unsupported rule op {op!r}")

    return len(failures) == 0, failures


def dump_meta_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")


def _primitive_type_counts(normalized: Mapping[str, Any]) -> Dict[str, int]:
    counts = {"basin": 0, "ridge": 0, "valley": 0}
    for prim in normalized.get("primitives", []):
        if not isinstance(prim, Mapping):
            continue
        prim_type = str(prim.get("type", ""))
        if prim_type in counts:
            counts[prim_type] += 1
    return counts


def _basin_pixel_counts(labels: np.ndarray, label_by_name: Mapping[str, Any]) -> Dict[str, int]:
    counts: Dict[str, int] = {}
    for name, label in label_by_name.items():
        try:
            label_id = int(label)
        except Exception:
            continue
        counts[str(name)] = int(np.count_nonzero(labels == label_id))
    return counts


def _declared_compatibility_hints(normalized: Mapping[str, Any]) -> Dict[str, Any]:
    declared_corridors: List[Dict[str, str]] = []
    corridor_pairs: set[tuple[str, str]] = set()
    basin_names: list[str] = []
    for prim in normalized.get("primitives", []):
        if not isinstance(prim, Mapping):
            continue
        prim_type = str(prim.get("type", ""))
        if prim_type == "basin":
            basin_names.append(str(prim.get("name", "")))
        if prim_type != "valley":
            continue
        src = str(prim.get("from", ""))
        dst = str(prim.get("to", ""))
        if not src or not dst:
            continue
        pair = tuple(sorted((src, dst)))
        corridor_pairs.add(pair)
        declared_corridors.append(
            {
                "name": str(prim.get("name", "")),
                "from": src,
                "to": dst,
                "status": "corridor_linked",
            }
        )

    isolated = sorted(
        name for name in basin_names if name and all(name not in pair for pair in corridor_pairs)
    )
    return {
        "declared_corridors": sorted(
            declared_corridors,
            key=lambda item: (item["from"], item["to"], item["name"]),
        ),
        "isolated_basins": isolated,
    }


def _effective_measure_proxy(c0: np.ndarray, threshold: float) -> Dict[str, Any]:
    support = c0 > float(threshold)
    area_pixels = int(np.count_nonzero(support))
    total_pixels = int(c0.size)
    return {
        "threshold": float(threshold),
        "area_pixels": area_pixels,
        "area_fraction": float(area_pixels / max(1, total_pixels)),
        "c0_max": float(np.max(c0, initial=0.0)),
        "c0_mean": float(np.mean(c0, dtype=np.float64)),
    }


def _load_rich_region_descriptor(ref: str) -> Dict[str, Any]:
    path = Path(ref)
    if not path.exists():
        raise ValueError(f"rich_region_descriptor_ref does not exist: {ref}")
    payload = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_p26_rich_region_descriptor(payload)
    if errors:
        raise ValueError("Invalid P26 rich region descriptor: " + "; ".join(errors))
    return payload


def _rich_region_descriptor_report(
    descriptor: Mapping[str, Any],
    *,
    descriptor_ref: str,
    compiled: Mapping[str, Any],
    total_pixels: int,
) -> Dict[str, Any]:
    authorability = descriptor.get("authorability_gate", {})
    basin_descriptors = list(descriptor.get("basin_descriptors", []))
    region_roles = list(descriptor.get("region_roles", []))
    corridors = list(descriptor.get("transport_corridor_descriptors", []))
    compatibility = list(descriptor.get("compatibility_descriptors", []))
    primitive_pixel_counts = compiled.get("primitive_pixel_counts", {})
    normalized = compiled.get("normalized_spec", {})
    primitive_types = {
        str(prim.get("name", "")): str(prim.get("type", ""))
        for prim in normalized.get("primitives", [])
        if isinstance(prim, Mapping)
    }

    descriptor_ids: list[str] = []
    expected_diagnostics: set[str] = set()
    non_claims: set[str] = set(str(item) for item in descriptor.get("bundle_non_claims", []))
    region_proxy_entries: list[dict[str, Any]] = []

    for item in basin_descriptors:
        if isinstance(item, Mapping):
            descriptor_id = str(item.get("descriptor_id", ""))
            primitive_ref = str(item.get("landscape_primitive_ref", ""))
            descriptor_ids.append(descriptor_id)
            expected_diagnostics.update(str(x) for x in item.get("expected_diagnostics", []))
            non_claims.update(str(x) for x in item.get("non_claims", []))
            support_pixels = int(primitive_pixel_counts.get(primitive_ref, 0))
            region_proxy_entries.append(
                {
                    "descriptor_id": descriptor_id,
                    "descriptor_kind": "basin_descriptor",
                    "landscape_primitive_ref": primitive_ref,
                    "landscape_primitive_type": primitive_types.get(primitive_ref, "unknown"),
                    "role": str(item.get("basin_role", "")),
                    "support_pixels": support_pixels,
                    "support_fraction": float(support_pixels / max(1, total_pixels)),
                    "expected_diagnostics": [str(x) for x in item.get("expected_diagnostics", [])],
                    "non_claims": [str(x) for x in item.get("non_claims", [])],
                    "proxy_status": "computed_from_compiled_primitive_support",
                }
            )
    for item in region_roles:
        if isinstance(item, Mapping):
            role_id = str(item.get("role_id", ""))
            primitive_ref = str(item.get("landscape_primitive_ref", ""))
            descriptor_ids.append(role_id)
            expected_diagnostics.update(str(x) for x in item.get("expected_diagnostics", []))
            non_claims.update(str(x) for x in item.get("non_claims", []))
            support_pixels = int(primitive_pixel_counts.get(primitive_ref, 0))
            region_proxy_entries.append(
                {
                    "descriptor_id": role_id,
                    "descriptor_kind": "region_role",
                    "landscape_primitive_ref": primitive_ref,
                    "landscape_primitive_type": primitive_types.get(primitive_ref, "unknown"),
                    "role": str(item.get("region_role", "")),
                    "support_pixels": support_pixels,
                    "support_fraction": float(support_pixels / max(1, total_pixels)),
                    "expected_diagnostics": [str(x) for x in item.get("expected_diagnostics", [])],
                    "non_claims": [str(x) for x in item.get("non_claims", [])],
                    "proxy_status": "computed_from_compiled_primitive_support",
                }
            )
    for item in corridors:
        if isinstance(item, Mapping):
            descriptor_ids.append(str(item.get("corridor_id", "")))
            expected_diagnostics.update(str(x) for x in item.get("expected_flux_diagnostics", []))
            non_claims.update(str(x) for x in item.get("non_claims", []))
    for item in compatibility:
        if isinstance(item, Mapping):
            descriptor_ids.append(str(item.get("compatibility_id", "")))
            expected_diagnostics.update(str(x) for x in item.get("expected_diagnostic_refs", []))
            blocked = item.get("blocked_inference")
            if isinstance(blocked, str) and blocked.strip():
                non_claims.add(blocked)

    source_authority = bool(authorability.get("source_authority", False))
    return {
        "descriptor_ref": descriptor_ref,
        "descriptor_bundle_id": str(descriptor["descriptor_bundle_id"]),
        "descriptor_status": str(descriptor["descriptor_status"]),
        "authorability_outcome": str(authorability.get("authorability_outcome", "")),
        "source_authority": source_authority,
        "lowering_status": (
            "source_authoritative_descriptor_lowering_ready"
            if source_authority
            else "descriptor_attached_precondition_only"
        ),
        "basin_descriptor_count": len(basin_descriptors),
        "region_role_count": len(region_roles),
        "transport_corridor_descriptor_count": len(corridors),
        "compatibility_descriptor_count": len(compatibility),
        "descriptor_ids": sorted(item for item in descriptor_ids if item),
        "expected_diagnostics": sorted(item for item in expected_diagnostics if item),
        "non_claims": sorted(item for item in non_claims if item),
        "descriptor_region_proxies": sorted(
            region_proxy_entries,
            key=lambda item: str(item.get("descriptor_id", "")),
        ),
    }


def _build_p26_compiled_adequacy_report(
    *,
    representation_adequacy: Mapping[str, Any],
    spec_path: Path,
    spec_sha256: str,
    npz_path: Path,
    npz_sha256: str,
    compiled: Mapping[str, Any],
    nx: int,
    ny: int,
    dx: float,
    compile_seconds: float,
) -> Dict[str, Any]:
    normalized = compiled["normalized_spec"]
    c0 = np.asarray(compiled["C0"], dtype=np.float32)
    labels = np.asarray(compiled["basin_labels"], dtype=np.int32)
    label_by_name = compiled.get("basin_label_by_name", {})
    requested = [item for item in representation_adequacy["requested_artifacts"] if item in P26_REQUESTED_ARTIFACTS]
    reports: Dict[str, Any] = {}

    if "basin_assignment_seed_report" in requested:
        reports["basin_assignment_seed_report"] = {
            "basin_label_by_name": label_by_name,
            "basin_pixel_counts": _basin_pixel_counts(labels, label_by_name),
            "nonzero_label_count": int(np.count_nonzero(labels > 0)),
        }
    if "compatibility_hints_report" in requested:
        reports["compatibility_hints_report"] = _declared_compatibility_hints(normalized)
    if "effective_measure_proxy_report" in requested:
        threshold = float(representation_adequacy["proxy_settings"]["effective_support_threshold"])
        reports["effective_measure_proxy_report"] = _effective_measure_proxy(c0, threshold)
    if "geometry_summary_report" in requested:
        geometry = normalized.get("geometry", {}) if isinstance(normalized.get("geometry"), Mapping) else {}
        reports["geometry_summary_report"] = {
            "primitive_type_counts": _primitive_type_counts(normalized),
            "primitive_pixel_counts": compiled.get("primitive_pixel_counts", {}),
            "composition_mode": str(normalized.get("compile", {}).get("composition_mode", "blend")),
            "distance_mode": str(geometry.get("distance_mode", DISTANCE_MODE_EUCLIDEAN)),
            "ridge_asymmetry_primitive_names": sorted(
                [
                    str(prim.get("name", ""))
                    for prim in normalized.get("primitives", [])
                    if isinstance(prim, Mapping)
                    and str(prim.get("type", "")) == "ridge"
                    and any(
                        key in prim
                        for key in (
                            "shape_mode",
                            "anisotropy_ratio",
                            "orientation_deg",
                            "angular_modulation_amplitude",
                            "angular_modulation_phase_deg",
                        )
                    )
                ]
            ),
        }
    if "rich_region_descriptor_report" in requested:
        descriptor_ref = str(representation_adequacy["rich_region_descriptor_ref"])
        descriptor = _load_rich_region_descriptor(descriptor_ref)
        reports["rich_region_descriptor_report"] = _rich_region_descriptor_report(
            descriptor,
            descriptor_ref=descriptor_ref,
            compiled=compiled,
            total_pixels=int(c0.size),
        )

    return {
        "schema_id": "p26_compiled_field_adequacy_report_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "representation_adequacy_version": REPRESENTATION_ADEQUACY_VERSION,
        "compile_timestamp_utc": iso_utc_now(),
        "compiler_version": COMPILER_VERSION,
        "spec_path": str(spec_path),
        "spec_sha256": spec_sha256,
        "init_field_path": str(npz_path),
        "init_field_sha256": npz_sha256,
        "nx": int(nx),
        "ny": int(ny),
        "dx": float(dx),
        "compile_seconds": float(compile_seconds),
        "declared_lane_role": representation_adequacy["declared_lane_role"],
        "matched_comparator_bundle_id": representation_adequacy["matched_comparator_bundle_id"],
        "source_bundle_id": representation_adequacy["source_bundle_id"],
        "source_adequacy_contract_ref": representation_adequacy["source_adequacy_contract_ref"],
        "source_semantics_mode": representation_adequacy["source_semantics_mode"],
        "translation_mode": representation_adequacy["translation_mode"],
        "lowering_lane": representation_adequacy["lowering_lane"],
        "semantic_authority": representation_adequacy["semantic_authority"],
        "diagnostic_pack_version": representation_adequacy["diagnostic_pack_version"],
        "requested_artifacts": requested,
        "emitted_artifacts": sorted(reports.keys()),
        "required_diagnostic_channels_emitted": sorted(reports.keys()) == sorted(requested),
        "interpretation_cautions": (
            ["explicit_enrichment_not_direct_source"]
            if representation_adequacy["semantic_authority"] == "explicit_enrichment"
            else (["runtime_only_not_direct_source"] if representation_adequacy["semantic_authority"] == "runtime_only" else [])
        ),
        "reports": reports,
    }


def save_compiled_artifact(
    *,
    out_dir: Path,
    spec_path: Path,
    spec_sha256: str,
    nx: int,
    ny: int,
    dx: float,
    compiled: Mapping[str, Any],
    compile_seconds: float,
    representation_adequacy: Mapping[str, Any] | None = None,
) -> Dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)

    c0 = np.asarray(compiled["C0"], dtype=np.float32)
    ridge = np.asarray(compiled["ridge_mask"], dtype=np.uint8)
    valley = np.asarray(compiled["valley_mask"], dtype=np.uint8)
    labels = np.asarray(compiled["basin_labels"], dtype=np.int32)

    npz_path = out_dir / "init_field.npz"
    np.savez_compressed(
        npz_path,
        C0=c0,
        ridge_mask=ridge,
        valley_mask=valley,
        basin_labels=labels,
    )

    npz_sha = sha256_file(npz_path)

    normalized = compiled["normalized_spec"]
    geometry = normalized.get("geometry", {}) if isinstance(normalized.get("geometry"), Mapping) else {}
    geometry_mode = str(geometry.get("distance_mode", DISTANCE_MODE_EUCLIDEAN))
    geometry_period_x = float(geometry.get("period_x", 1.0))
    geometry_period_y = float(geometry.get("period_y", 1.0))

    primitive_distance_mode_overrides: Dict[str, str] = {}
    ridge_asymmetry_primitives: Dict[str, Dict[str, float | str]] = {}
    for prim in normalized.get("primitives", []):
        if not isinstance(prim, Mapping):
            continue
        pname = str(prim.get("name", ""))
        if not pname:
            continue
        override = str(prim.get("distance_mode_override", "inherit"))
        if override != "inherit":
            primitive_distance_mode_overrides[pname] = override

        if str(prim.get("type")) != "ridge":
            continue
        ridge_entry: Dict[str, float | str] = {}
        if "shape_mode" in prim:
            ridge_entry["shape_mode"] = str(prim["shape_mode"])
        if "anisotropy_ratio" in prim:
            ridge_entry["anisotropy_ratio"] = float(prim["anisotropy_ratio"])
        if "orientation_deg" in prim:
            ridge_entry["orientation_deg"] = float(prim["orientation_deg"])
        if "angular_modulation_amplitude" in prim:
            ridge_entry["angular_modulation_amplitude"] = float(prim["angular_modulation_amplitude"])
        if "angular_modulation_phase_deg" in prim:
            ridge_entry["angular_modulation_phase_deg"] = float(prim["angular_modulation_phase_deg"])
        if ridge_entry:
            ridge_asymmetry_primitives[pname] = ridge_entry
    meta = {
        "schema_name": "CompiledInitField",
        "schema_version": SCHEMA_VERSION,
        "compiler_version": COMPILER_VERSION,
        "landscape_spec_schema_version": str(normalized.get("schema_version", SCHEMA_VERSION)),
        "compile_timestamp_utc": iso_utc_now(),
        "spec_path": str(spec_path),
        "spec_sha256": spec_sha256,
        "init_field_path": str(npz_path),
        "init_field_sha256": npz_sha,
        "nx": int(nx),
        "ny": int(ny),
        "dx": float(dx),
        "dtype": "float32",
        "channels": ["C0", "ridge_mask", "valley_mask", "basin_labels"],
        "value_range": normalized.get("compile", {}).get("value_range", {"mode": "none"}),
        "mass_normalization": normalized.get("compile", {}).get("mass_normalization", {"mode": "none"}),
        "postprocess": compiled.get("postprocess", {}),
        "primitive_pixel_counts": compiled.get("primitive_pixel_counts", {}),
        "basin_label_by_name": compiled.get("basin_label_by_name", {}),
        "landscape_geometry": {
            "distance_mode": geometry_mode,
            "period_x": geometry_period_x,
            "period_y": geometry_period_y,
        },
        "primitive_distance_mode_overrides": dict(sorted(primitive_distance_mode_overrides.items())),
        "ridge_asymmetry_primitives": dict(sorted(ridge_asymmetry_primitives.items())),
        "compile_seconds": float(compile_seconds),
    }
    if representation_adequacy is not None:
        adequacy_payload = dict(representation_adequacy)
        adequacy_errors = validate_p26_representation_adequacy_optin(adequacy_payload)
        if adequacy_errors:
            raise ValueError(
                "Invalid P26 representation adequacy opt-in: " + "; ".join(adequacy_errors)
            )
        report = _build_p26_compiled_adequacy_report(
            representation_adequacy=adequacy_payload,
            spec_path=spec_path,
            spec_sha256=spec_sha256,
            npz_path=npz_path,
            npz_sha256=npz_sha,
            compiled=compiled,
            nx=nx,
            ny=ny,
            dx=dx,
            compile_seconds=compile_seconds,
        )
        sidecar_path = out_dir / "p26_compiled_field_adequacy_report.json"
        dump_meta_json(sidecar_path, report)
        meta["representation_adequacy"] = {
            "enabled": True,
            "schema_id": P26_ADEQUACY_SCHEMA_ID,
            "representation_adequacy_version": REPRESENTATION_ADEQUACY_VERSION,
            "declared_lane_role": adequacy_payload["declared_lane_role"],
            "translation_mode": adequacy_payload["translation_mode"],
            "lowering_lane": adequacy_payload["lowering_lane"],
            "semantic_authority": adequacy_payload["semantic_authority"],
            "diagnostic_pack_version": adequacy_payload["diagnostic_pack_version"],
            "requested_artifacts": adequacy_payload["requested_artifacts"],
            "sidecar_path": str(sidecar_path),
        }
    dump_meta_json(out_dir / "meta.json", meta)
    return meta


def compile_from_spec_path(spec_path: Path, *, nx: int, ny: int, dx: float) -> Dict[str, Any]:
    raw = json.loads(spec_path.read_text(encoding="utf-8"))
    spec_sha = sha256_file(spec_path)
    start = time.perf_counter()
    compiled = compile_landscape(raw, nx=nx, ny=ny, dx=dx)
    duration = time.perf_counter() - start
    return {
        "compiled": compiled,
        "spec": raw,
        "spec_sha256": spec_sha,
        "compile_seconds": float(duration),
    }
