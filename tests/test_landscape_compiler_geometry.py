from __future__ import annotations

import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from landscape_compiler_core import build_grid, compile_landscape  # noqa: E402
from landscape_schema import SCHEMA_VERSION  # noqa: E402


def _base_spec(primitives: list[dict]) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "meta": {
            "name": "geom-test",
            "author": "unit-test",
            "date": "2026-02-16",
            "description": "compiler geometry contract",
            "domain": "2d",
        },
        "params": {
            "lambda_C": 1.0,
            "xi_C": 1.0,
            "zeta_C": 0.5,
            "kappa_C": 1.0,
            "dt": 0.001,
        },
        "potential": {
            "type": "double_well",
            "params": {"a": 1.0, "b": 1.2},
            "compile_policy": {"profile_transform": "none"},
        },
        "compile": {
            "composition_mode": "blend",
            "value_range": {"mode": "clamp", "min": 0.0, "max": 1.0},
            "mass_normalization": {"mode": "none"},
        },
        "initial_flux": {
            "enabled": False,
            "direction": "none",
            "magnitude": 0.0,
            "channels": [],
        },
        "primitives": primitives,
    }


def _distance_to_segment_map(nx: int, ny: int, p0: tuple[float, float], p1: tuple[float, float]) -> np.ndarray:
    x = np.linspace(0.0, 1.0, nx, dtype=np.float32)
    y = np.linspace(0.0, 1.0, ny, dtype=np.float32)
    xx, yy = np.meshgrid(x, y)

    ax, ay = p0
    bx, by = p1
    abx = float(bx - ax)
    aby = float(by - ay)
    denom = abx * abx + aby * aby

    if denom <= 1e-12:
        return np.sqrt((xx - ax) ** 2 + (yy - ay) ** 2, dtype=np.float32)

    t = ((xx - ax) * abx + (yy - ay) * aby) / denom
    t = np.clip(t, 0.0, 1.0)
    qx = ax + t * abx
    qy = ay + t * aby
    return np.sqrt((xx - qx) ** 2 + (yy - qy) ** 2, dtype=np.float32)


def test_basin_rasterization_matches_expected_disk_mask() -> None:
    nx = ny = 96
    basin_center = (0.5, 0.5)
    basin_radius = 0.22

    spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(basin_center),
                "radius": basin_radius,
                "coherence": 0.8,
            }
        ]
    )

    compiled = compile_landscape(spec, nx=nx, ny=ny, dx=0.1)
    labels = np.asarray(compiled["basin_labels"], dtype=np.int32)

    grid = build_grid(nx=nx, ny=ny, dx=0.1)
    dist = np.sqrt((grid.x - basin_center[0]) ** 2 + (grid.y - basin_center[1]) ** 2, dtype=np.float32)
    expected = dist <= basin_radius

    assert np.array_equal(labels == 1, expected)
    assert compiled["primitive_pixel_counts"]["b0"] == int(np.count_nonzero(expected))


def test_ridge_rasterization_matches_expected_annulus_mask() -> None:
    nx = ny = 96
    basin_center = (0.5, 0.5)
    inner = 0.25
    outer = 0.31

    spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(basin_center),
                "radius": inner,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r0",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": inner,
                "outer_radius": outer,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
            },
        ]
    )

    compiled = compile_landscape(spec, nx=nx, ny=ny, dx=0.1)
    ridge_mask = np.asarray(compiled["ridge_mask"], dtype=bool)

    grid = build_grid(nx=nx, ny=ny, dx=0.1)
    dist = np.sqrt((grid.x - basin_center[0]) ** 2 + (grid.y - basin_center[1]) ** 2, dtype=np.float32)
    expected = (dist >= inner) & (dist <= outer)

    assert np.array_equal(ridge_mask, expected)
    assert compiled["primitive_pixel_counts"]["r0"] == int(np.count_nonzero(expected))


def test_valley_rasterization_matches_straight_channel_width() -> None:
    nx = ny = 128
    src = (0.35, 0.50)
    dst = (0.70, 0.50)
    width = 0.08

    spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "left",
                "parent": None,
                "center": list(src),
                "radius": 0.12,
                "coherence": 0.85,
            },
            {
                "type": "basin",
                "name": "right",
                "parent": None,
                "center": list(dst),
                "radius": 0.12,
                "coherence": 0.85,
            },
            {
                "type": "valley",
                "name": "v0",
                "from": "left",
                "to": "right",
                "path_type": "straight",
                "width": width,
                "coherence": 0.30,
            },
        ]
    )

    compiled = compile_landscape(spec, nx=nx, ny=ny, dx=0.1)
    valley_mask = np.asarray(compiled["valley_mask"], dtype=bool)

    expected_dist = _distance_to_segment_map(nx=nx, ny=ny, p0=src, p1=dst)
    expected = expected_dist <= (0.5 * width)

    # Rasterization should closely match the analytic channel mask.
    inter = int(np.count_nonzero(valley_mask & expected))
    union = int(np.count_nonzero(valley_mask | expected))
    iou = float(inter / max(1, union))

    assert iou >= 0.995
    assert compiled["primitive_pixel_counts"]["v0"] == int(np.count_nonzero(valley_mask))
    assert int(np.count_nonzero(valley_mask)) > 0


def test_periodic_basin_wraps_across_domain_seam() -> None:
    nx = ny = 128
    basin_center = (0.98, 0.50)
    basin_radius = 0.06

    primitives = [
        {
            "type": "basin",
            "name": "edge",
            "parent": None,
            "center": list(basin_center),
            "radius": basin_radius,
            "coherence": 0.8,
        }
    ]

    euclidean_spec = _base_spec(primitives)
    periodic_spec = _base_spec(primitives)
    periodic_spec["geometry"] = {
        "distance_mode": "periodic_torus",
        "period_x": 1.0,
        "period_y": 1.0,
    }

    euclidean = compile_landscape(euclidean_spec, nx=nx, ny=ny, dx=0.1)
    periodic = compile_landscape(periodic_spec, nx=nx, ny=ny, dx=0.1)

    euclidean_mask = np.asarray(euclidean["basin_labels"], dtype=np.int32) == 1
    periodic_mask = np.asarray(periodic["basin_labels"], dtype=np.int32) == 1

    left_strip = slice(None), slice(0, int(0.03 * nx))
    assert int(np.count_nonzero(euclidean_mask[left_strip])) == 0
    assert int(np.count_nonzero(periodic_mask[left_strip])) > 0
    assert not np.array_equal(euclidean_mask, periodic_mask)


def test_periodic_valley_prefers_seam_spanning_channel() -> None:
    nx = ny = 160
    left = (0.95, 0.50)
    right = (0.05, 0.50)
    width = 0.05

    primitives = [
        {
            "type": "basin",
            "name": "left",
            "parent": None,
            "center": list(left),
            "radius": 0.08,
            "coherence": 0.8,
        },
        {
            "type": "basin",
            "name": "right",
            "parent": None,
            "center": list(right),
            "radius": 0.08,
            "coherence": 0.8,
        },
        {
            "type": "valley",
            "name": "seam",
            "from": "left",
            "to": "right",
            "path_type": "straight",
            "width": width,
            "coherence": 0.3,
        },
    ]

    euclidean_spec = _base_spec(primitives)
    periodic_spec = _base_spec(primitives)
    periodic_spec["geometry"] = {
        "distance_mode": "periodic_torus",
        "period_x": 1.0,
        "period_y": 1.0,
    }

    euclidean = np.asarray(compile_landscape(euclidean_spec, nx=nx, ny=ny, dx=0.1)["valley_mask"], dtype=bool)
    periodic = np.asarray(compile_landscape(periodic_spec, nx=nx, ny=ny, dx=0.1)["valley_mask"], dtype=bool)

    assert not np.array_equal(euclidean, periodic)

    boundary_band = (slice(None), slice(0, int(0.12 * nx)))
    boundary_band_2 = (slice(None), slice(int(0.88 * nx), nx))
    center_band = (slice(None), slice(int(0.45 * nx), int(0.55 * nx)))

    euclidean_boundary = int(np.count_nonzero(euclidean[boundary_band])) + int(np.count_nonzero(euclidean[boundary_band_2]))
    euclidean_center = int(np.count_nonzero(euclidean[center_band]))
    periodic_boundary = int(np.count_nonzero(periodic[boundary_band])) + int(np.count_nonzero(periodic[boundary_band_2]))
    periodic_center = int(np.count_nonzero(periodic[center_band]))

    assert euclidean_center > 0
    assert periodic_boundary > 0
    assert periodic_center < euclidean_center
    assert periodic_center == 0


def test_elliptic_ridge_anisotropy_extends_major_axis() -> None:
    nx = ny = 192
    center = (0.5, 0.5)

    circular_spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(center),
                "radius": 0.22,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r_circ",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
            },
        ]
    )
    elliptic_spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(center),
                "radius": 0.22,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r_ell",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
                "shape_mode": "elliptic",
                "anisotropy_ratio": 1.8,
                "orientation_deg": 0.0,
            },
        ]
    )

    circular_mask = np.asarray(compile_landscape(circular_spec, nx=nx, ny=ny, dx=0.1)["ridge_mask"], dtype=bool)
    elliptic_mask = np.asarray(compile_landscape(elliptic_spec, nx=nx, ny=ny, dx=0.1)["ridge_mask"], dtype=bool)

    row = ny // 2
    col = nx // 2
    circular_x_span = int(np.count_nonzero(circular_mask[row, :]))
    circular_y_span = int(np.count_nonzero(circular_mask[:, col]))
    elliptic_x_span = int(np.count_nonzero(elliptic_mask[row, :]))
    elliptic_y_span = int(np.count_nonzero(elliptic_mask[:, col]))

    assert abs(circular_x_span - circular_y_span) <= 2
    assert elliptic_x_span > elliptic_y_span
    assert elliptic_x_span > circular_x_span


def test_ridge_angular_modulation_breaks_left_right_symmetry() -> None:
    nx = ny = 192
    center = (0.5, 0.5)

    symmetric_spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(center),
                "radius": 0.22,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r_sym",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
            },
        ]
    )
    modulated_spec = _base_spec(
        [
            {
                "type": "basin",
                "name": "b0",
                "parent": None,
                "center": list(center),
                "radius": 0.22,
                "coherence": 0.8,
            },
            {
                "type": "ridge",
                "name": "r_mod",
                "parent": "b0",
                "ridge_type": "boundary",
                "inner_radius": 0.24,
                "outer_radius": 0.30,
                "interior_coherence": 0.85,
                "exterior_coherence": 0.15,
                "angular_modulation_amplitude": 0.5,
                "angular_modulation_phase_deg": 0.0,
            },
        ]
    )

    sym = np.asarray(compile_landscape(symmetric_spec, nx=nx, ny=ny, dx=0.1)["ridge_mask"], dtype=bool)
    mod = np.asarray(compile_landscape(modulated_spec, nx=nx, ny=ny, dx=0.1)["ridge_mask"], dtype=bool)

    left = (slice(None), slice(0, nx // 2))
    right = (slice(None), slice(nx // 2, nx))
    sym_delta = abs(int(np.count_nonzero(sym[left])) - int(np.count_nonzero(sym[right])))
    mod_delta = abs(int(np.count_nonzero(mod[left])) - int(np.count_nonzero(mod[right])))

    assert mod_delta > sym_delta


def test_distance_mode_override_uses_primitive_local_mode() -> None:
    nx = ny = 160
    left = (0.95, 0.50)
    right = (0.05, 0.50)

    periodic_with_override = _base_spec(
        [
            {
                "type": "basin",
                "name": "left",
                "parent": None,
                "center": list(left),
                "radius": 0.08,
                "coherence": 0.8,
            },
            {
                "type": "basin",
                "name": "right",
                "parent": None,
                "center": list(right),
                "radius": 0.08,
                "coherence": 0.8,
            },
            {
                "type": "valley",
                "name": "override_euclidean",
                "from": "left",
                "to": "right",
                "path_type": "straight",
                "width": 0.05,
                "coherence": 0.3,
                "distance_mode_override": "euclidean",
            },
        ]
    )
    periodic_with_override["geometry"] = {
        "distance_mode": "periodic_torus",
        "period_x": 1.0,
        "period_y": 1.0,
    }

    pure_euclidean = _base_spec(
        [
            {
                "type": "basin",
                "name": "left",
                "parent": None,
                "center": list(left),
                "radius": 0.08,
                "coherence": 0.8,
            },
            {
                "type": "basin",
                "name": "right",
                "parent": None,
                "center": list(right),
                "radius": 0.08,
                "coherence": 0.8,
            },
            {
                "type": "valley",
                "name": "baseline",
                "from": "left",
                "to": "right",
                "path_type": "straight",
                "width": 0.05,
                "coherence": 0.3,
            },
        ]
    )

    override_mask = np.asarray(
        compile_landscape(periodic_with_override, nx=nx, ny=ny, dx=0.1)["valley_mask"],
        dtype=bool,
    )
    baseline_mask = np.asarray(
        compile_landscape(pure_euclidean, nx=nx, ny=ny, dx=0.1)["valley_mask"],
        dtype=bool,
    )
    assert np.array_equal(override_mask, baseline_mask)
