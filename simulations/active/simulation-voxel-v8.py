#!/usr/bin/env python3
"""CPU reference active-leaf quadtree RC-loop solver for P31 voxel RC.

V8 preserves the v7 topology-coupled constitutive transport semantics while
replacing all-pairs face construction with indexed edge matching. The goal is
high-resolution support-ecology audits where 128/256/512 base grids are
feasible enough for CPU/reference diagnostics.

It is still a 2D CPU/reference implementation, not a CUDA backend and not a
replacement for simulation-v22-cuda.py/v23.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np


SCHEMA_ID = "simulation_voxel_v8"
DEFAULT_OUTPUT_DIR = Path("outputs/p31/simulation-voxel-v8-step24a-scalable-face-index-smoke-v1")
EPS = 1.0e-12
GEOM_TOL = 1.0e-10
MASS_CLOSURES = {"qe_conservative", "metric_mass_projection", "none_diagnostic", "auto"}
SPLIT_COUPLING_MODES = {"off", "daughter_local_refinement_v1"}
TOPOLOGY_COUPLING_MODES = {"off", "permeability_v1"}
TOPOLOGY_READBACK_MODES = {"off", "tension_v1"}
TOPOLOGY_METRIC_MODES = {"off", "tension_tensor_v1"}


@dataclass(frozen=True)
class VoxelV8Config:
    nx: int = 32
    ny: int = 32
    dx: float = 1.0
    dy: float = 1.0
    dt: float = 0.05
    steps: int = 20
    transport_mode: str = "diffusion"
    boundary_mode: str = "closed"
    mass_closure: str = "qe_conservative"
    projection_mode: str = "off"
    diffusivity: float = 0.05
    metric_strength: float = 0.25
    metric_clip: float = 4.0
    lam_pot: float = 0.10
    kappa_grad: float = 2.0
    core_mobility: float = 0.20
    xi_grad: float = 0.20
    zeta_flux: float = 0.001
    metric_blend: float = 0.0225
    v_guard_ref_quantile: float = 0.95
    v_guard_ref_multiplier: float = 1.25
    v_guard_radius_min: float = 1.0e-6
    j_guard_radius_max: float = math.sqrt(2.0) * 10.0
    j_guard_radius_eps: float = 1.0e-12
    grad_beta: float = 0.40
    curvature_beta: float = 0.20
    readback_beta: float = 0.60
    readback_decay: float = 0.80
    operator_iso_eps: float = 1.0e-3
    operator_det_floor: float = 1.0e-9
    spark_quantile: float = 0.985
    split_pressure_quantile: float = 0.99
    background: float = 0.05
    amplitude: float = 1.0
    sigma: float = 8.0
    seed: int = 0
    init_mode: str = "gaussian"
    init_field: str | None = None
    init_field_key: str = "C0"
    source_mode: str = "closed"
    metric_lag_mode: str = "previous_step"
    refinement_mode: str = "off"
    refinement_trigger: str = "density_gradient"
    refinement_threshold_quantile: float = 0.99
    refinement_max_events_per_step: int = 4
    refinement_max_level: int = 1
    refinement_child_init: str = "equal"
    split_mode: str = "off"
    split_start_step: int = 20
    split_max_events: int = 1
    split_support_quantile: float = 0.85
    split_min_leaf_count: int = 8
    split_freeze_refinement_after_execute: bool = True
    split_coupling_mode: str = "off"
    split_coupling_owner_threshold_quantile: float = 0.75
    split_coupling_background_events_per_step: int = 0
    topology_coupling_mode: str = "off"
    topology_owner_boundary_permeability: float = 0.25
    topology_split_boundary_permeability: float = 0.25
    topology_coarse_fine_permeability: float = 1.0
    topology_readback_mode: str = "off"
    topology_readback_tension_weight: float = 1.0
    topology_metric_mode: str = "off"
    topology_metric_tensor_weight: float = 1.0
    snapshot_interval: int = 10


@dataclass
class Leaf:
    leaf_id: int
    parent_id: int | None
    level: int
    x0: float
    y0: float
    dx: float
    dy: float
    q_e: float
    grad_x: float = 0.0
    grad_y: float = 0.0
    hessian_xx: float = 0.0
    hessian_xy: float = 0.0
    hessian_yy: float = 0.0
    laplacian: float = 0.0
    rb_x: float = 0.0
    rb_y: float = 0.0
    rb_term_xx: float = 0.0
    rb_term_xy: float = 0.0
    rb_term_yy: float = 0.0
    phi: float = 0.0
    v_x: float = 0.0
    v_y: float = 0.0
    j_x: float = 0.0
    j_y: float = 0.0
    k_raw_xx: float = 1.0
    k_raw_xy: float = 0.0
    k_raw_yy: float = 1.0
    det_k_raw: float = 1.0
    trace_k_raw: float = 2.0
    topo_tensor_xx: float = 0.0
    topo_tensor_xy: float = 0.0
    topo_tensor_yy: float = 0.0
    g_xx: float = 1.0
    g_xy: float = 0.0
    g_yy: float = 1.0
    operator_det_k: float = 1.0
    operator_trace_k: float = 2.0
    spark_score: float = 0.0
    split_pressure: float = 0.0
    metric_mobility: float = 1.0
    metric_volume: float = 1.0
    split_owner: str = "none"

    @property
    def x1(self) -> float:
        return self.x0 + self.dx

    @property
    def y1(self) -> float:
        return self.y0 + self.dy

    @property
    def center_x(self) -> float:
        return self.x0 + 0.5 * self.dx

    @property
    def center_y(self) -> float:
        return self.y0 + 0.5 * self.dy

    @property
    def area(self) -> float:
        return self.dx * self.dy

    @property
    def c(self) -> float:
        return self.q_e / max(self.area, EPS)


@dataclass
class Face:
    face_id: int
    left_leaf_id: int
    right_leaf_id: int | None
    axis: str
    face_length: float
    center_distance: float
    boundary_type: str
    face_flux: float = 0.0
    topology_state: str = "none"
    topology_permeability: float = 1.0
    base_face_flux: float = 0.0
    topology_tension: float = 0.0


@dataclass
class RefinementEvent:
    event_id: str
    step: int
    parent_leaf_id: int
    child_leaf_ids: list[int]
    parent_q_e: float
    parent_area: float
    trigger: str
    trigger_score: float
    child_init: str
    child_q_e: list[float]
    child_area: list[float]
    q_e_conservation_error: float
    inherited_mass_only: bool = True


@dataclass
class SplitEvent:
    event_id: str
    step: int
    parent_leaf_ids: list[int]
    daughter_a_leaf_ids: list[int]
    daughter_b_leaf_ids: list[int]
    parent_q_e: float
    daughter_a_q_e: float
    daughter_b_q_e: float
    parent_leaf_count: int
    daughter_a_leaf_count: int
    daughter_b_leaf_count: int
    split_axis_x: float
    split_axis_y: float
    split_center_x: float
    split_center_y: float
    split_pressure_max: float
    split_pressure_threshold: float
    blocked_face_count: int
    q_e_conservation_error: float
    mass_partition_mode: str = "existing_leaf_ownership_no_q_move"
    topology_mutation: str = "cross_daughter_faces_become_split_barriers"


@dataclass
class VoxelV8State:
    leaves: dict[int, Leaf]
    faces: list[Face]
    next_leaf_id: int
    step: int = 0
    initial_q_e_total: float | None = None
    target_metric_mass: float | None = None
    refinement_events: list[RefinementEvent] | None = None
    split_events: list[SplitEvent] | None = None
    split_barrier_pairs: set[tuple[int, int]] | None = None
    flux_limiter_stats: dict[str, float] | None = None
    split_coupling_stats: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.refinement_events is None:
            self.refinement_events = []
        if self.split_events is None:
            self.split_events = []
        if self.split_barrier_pairs is None:
            self.split_barrier_pairs = set()
        if self.flux_limiter_stats is None:
            self.flux_limiter_stats = zero_flux_limiter_stats()
        if self.split_coupling_stats is None:
            self.split_coupling_stats = zero_split_coupling_stats()


def _stable_hash(payload: Any) -> str:
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def resolve_mass_closure(config: VoxelV8Config) -> str:
    if config.mass_closure not in MASS_CLOSURES:
        raise ValueError(f"simulation-voxel-v8 supports mass_closure values {sorted(MASS_CLOSURES)}")
    if config.mass_closure != "auto":
        return config.mass_closure
    if config.projection_mode == "metric_mass":
        return "metric_mass_projection"
    if config.projection_mode == "q_e":
        return "qe_conservative"
    if config.projection_mode == "off":
        return "none_diagnostic"
    raise ValueError("simulation-voxel-v8 supports projection_mode='off', 'q_e', or 'metric_mass'")


def closure_projection_label(config: VoxelV8Config) -> str:
    closure = resolve_mass_closure(config)
    if closure == "metric_mass_projection":
        return "metric_mass"
    if closure == "qe_conservative":
        return "qe_conservative"
    return "off"


def zero_flux_limiter_stats() -> dict[str, float]:
    return {
        "max_outflow_fraction": 0.0,
        "limited_leaf_count": 0.0,
        "limited_face_count": 0.0,
        "total_flux_before_limiting": 0.0,
        "total_flux_after_limiting": 0.0,
        "flux_limited_fraction": 0.0,
        "dt_cfl_suggested": 0.0,
    }


def zero_split_coupling_stats() -> dict[str, Any]:
    return {
        "mode": "off",
        "active": False,
        "refined_leaf_count": 0,
        "refined_by_owner": {},
        "owner_count": 0,
        "background_refined_count": 0,
        "owner_threshold_quantile": 0.0,
        "owner_boundary_barrier_enabled": False,
        "reason": "not_evaluated",
    }


def split_coupling_enabled(config: VoxelV8Config) -> bool:
    if config.split_coupling_mode not in SPLIT_COUPLING_MODES:
        raise ValueError(f"simulation-voxel-v8 supports split_coupling_mode values {sorted(SPLIT_COUPLING_MODES)}")
    return config.split_coupling_mode == "daughter_local_refinement_v1"


def topology_coupling_enabled(config: VoxelV8Config) -> bool:
    if config.topology_coupling_mode not in TOPOLOGY_COUPLING_MODES:
        raise ValueError(
            f"simulation-voxel-v8 supports topology_coupling_mode values {sorted(TOPOLOGY_COUPLING_MODES)}"
        )
    return config.topology_coupling_mode == "permeability_v1"


def topology_readback_enabled(config: VoxelV8Config) -> bool:
    if config.topology_readback_mode not in TOPOLOGY_READBACK_MODES:
        raise ValueError(
            f"simulation-voxel-v8 supports topology_readback_mode values {sorted(TOPOLOGY_READBACK_MODES)}"
        )
    return config.topology_readback_mode == "tension_v1"


def topology_metric_enabled(config: VoxelV8Config) -> bool:
    if config.topology_metric_mode not in TOPOLOGY_METRIC_MODES:
        raise ValueError(
            f"simulation-voxel-v8 supports topology_metric_mode values {sorted(TOPOLOGY_METRIC_MODES)}"
        )
    return config.topology_metric_mode == "tension_tensor_v1"


def _density_at(x: float, y: float, config: VoxelV8Config, rng: np.random.Generator | None = None) -> float:
    cx = 0.5 * config.nx * config.dx
    cy = 0.5 * config.ny * config.dy
    if config.init_mode == "gaussian":
        r2 = (x - cx) ** 2 + (y - cy) ** 2
        return float(config.background + config.amplitude * math.exp(-0.5 * r2 / max(config.sigma**2, EPS)))
    if config.init_mode == "multi_gaussian":
        density = config.background
        offsets = [(-0.22, -0.18), (0.18, 0.14), (-0.05, 0.26)]
        for idx, (ox, oy) in enumerate(offsets):
            px = cx + ox * config.nx * config.dx
            py = cy + oy * config.ny * config.dy
            sigma = config.sigma * (0.75 + 0.2 * idx)
            r2 = (x - px) ** 2 + (y - py) ** 2
            density += (config.amplitude / len(offsets)) * math.exp(-0.5 * r2 / max(sigma**2, EPS))
        return float(density)
    if config.init_mode == "uniform":
        return float(config.background + config.amplitude)
    if config.init_mode == "random":
        if rng is None:
            raise ValueError("rng required for random init")
        return float(config.background + config.amplitude * rng.random())
    raise ValueError(f"unsupported init_mode for point density: {config.init_mode!r}")


def _load_init_field(config: VoxelV8Config) -> np.ndarray | None:
    if config.init_mode != "field":
        return None
    if not config.init_field:
        raise ValueError("--init-field is required when --init-mode field")
    with np.load(config.init_field) as data:
        if config.init_field_key not in data:
            raise KeyError(f"init field key {config.init_field_key!r} not found in {config.init_field}")
        field = np.asarray(data[config.init_field_key], dtype=np.float64)
    if field.shape != (config.ny, config.nx):
        raise ValueError(f"init field shape {field.shape} does not match (ny, nx)=({config.ny}, {config.nx})")
    return np.maximum(field, 0.0)


def initialize_state(config: VoxelV8Config) -> VoxelV8State:
    rng = np.random.default_rng(config.seed)
    init_field = _load_init_field(config)
    leaves: dict[int, Leaf] = {}
    next_id = 0
    for j in range(config.ny):
        for i in range(config.nx):
            x0 = i * config.dx
            y0 = j * config.dy
            if init_field is None:
                density = _density_at(x0 + 0.5 * config.dx, y0 + 0.5 * config.dy, config, rng)
            else:
                density = float(init_field[j, i])
            q_e = max(density, 0.0) * config.dx * config.dy
            leaves[next_id] = Leaf(
                leaf_id=next_id,
                parent_id=None,
                level=0,
                x0=x0,
                y0=y0,
                dx=config.dx,
                dy=config.dy,
                q_e=q_e,
                metric_volume=config.dx * config.dy,
            )
            next_id += 1
    faces = build_face_table(leaves, config)
    update_geometry(leaves, faces, config)
    faces, _ = compute_closed_face_fluxes(leaves, faces, config)
    update_readback_from_flux(leaves, faces, config)
    update_geometry(leaves, faces, config)
    faces, limiter_stats = compute_closed_face_fluxes(leaves, faces, config)
    initial_q = total_q_e(leaves)
    return VoxelV8State(
        leaves=leaves,
        faces=faces,
        next_leaf_id=next_id,
        step=0,
        initial_q_e_total=initial_q,
        target_metric_mass=metric_mass(leaves),
        flux_limiter_stats=limiter_stats,
    )


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def _face_boundary_type(
    leaves: dict[int, Leaf],
    left_id: int,
    right_id: int,
    split_barrier_pairs: set[tuple[int, int]] | None,
    owner_boundary_barriers: bool,
) -> str:
    if split_barrier_pairs and tuple(sorted((left_id, right_id))) in split_barrier_pairs:
        return "split_barrier"
    if owner_boundary_barriers:
        left_owner = leaves[left_id].split_owner
        right_owner = leaves[right_id].split_owner
        if left_owner != "none" and right_owner != "none" and left_owner != right_owner:
            return "split_barrier"
    return "internal"


def _face_topology_state(
    leaves: dict[int, Leaf],
    left_id: int,
    right_id: int,
    split_barrier_pairs: set[tuple[int, int]] | None,
) -> str:
    if split_barrier_pairs and tuple(sorted((left_id, right_id))) in split_barrier_pairs:
        return "split_boundary"
    left = leaves[left_id]
    right = leaves[right_id]
    if left.split_owner != "none" and right.split_owner != "none":
        if left.split_owner != right.split_owner:
            return "owner_boundary"
        return "same_owner"
    if left.level != right.level:
        return "coarse_fine"
    return "internal"


def _transport_boundary_type(raw_boundary_type: str, topology_state: str, config: VoxelV8Config) -> str:
    if topology_coupling_enabled(config) and raw_boundary_type == "split_barrier":
        if topology_state in {"split_boundary", "owner_boundary"}:
            return "internal"
    return raw_boundary_type


def _coord_key(value: float) -> int:
    return int(round(float(value) / GEOM_TOL))


def _sorted_edges(edges: list[tuple[float, float, int, Leaf]]) -> list[tuple[float, float, int, Leaf]]:
    return sorted(edges, key=lambda item: (item[0], item[1], item[2]))


def _append_face(
    faces: list[Face],
    face_id: int,
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
    split_barrier_pairs: set[tuple[int, int]] | None,
    owner_boundary_barriers: bool,
    *,
    left_id: int,
    right_id: int,
    axis: str,
    face_length: float,
    center_distance: float,
) -> int:
    raw_boundary_type = _face_boundary_type(leaves, left_id, right_id, split_barrier_pairs, owner_boundary_barriers)
    topology_state = _face_topology_state(leaves, left_id, right_id, split_barrier_pairs)
    faces.append(
        Face(
            face_id=face_id,
            left_leaf_id=left_id,
            right_leaf_id=right_id,
            axis=axis,
            face_length=face_length,
            center_distance=center_distance,
            boundary_type=_transport_boundary_type(raw_boundary_type, topology_state, config),
            topology_state=topology_state,
        )
    )
    return face_id + 1


def _append_x_interval_faces(
    faces: list[Face],
    face_id: int,
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
    split_barrier_pairs: set[tuple[int, int]] | None,
    owner_boundary_barriers: bool,
    left_cell_edges: list[tuple[float, float, int, Leaf]],
    right_cell_edges: list[tuple[float, float, int, Leaf]],
    *,
    periodic_domain_width: float | None = None,
) -> int:
    left_edges = _sorted_edges(left_cell_edges)
    right_edges = _sorted_edges(right_cell_edges)
    i = 0
    j = 0
    while i < len(left_edges) and j < len(right_edges):
        left_start, left_end, left_id, left_leaf = left_edges[i]
        right_start, right_end, right_id, right_leaf = right_edges[j]
        start = max(left_start, right_start)
        end = min(left_end, right_end)
        length = end - start
        if length > GEOM_TOL:
            if periodic_domain_width is None:
                distance = abs(right_leaf.center_x - left_leaf.center_x)
            else:
                distance = max((periodic_domain_width - left_leaf.center_x) + right_leaf.center_x, EPS)
            face_id = _append_face(
                faces,
                face_id,
                leaves,
                config,
                split_barrier_pairs,
                owner_boundary_barriers,
                left_id=left_id,
                right_id=right_id,
                axis="x",
                face_length=length,
                center_distance=distance,
            )
        if left_end <= right_end + GEOM_TOL:
            i += 1
        else:
            j += 1
    return face_id


def _append_y_interval_faces(
    faces: list[Face],
    face_id: int,
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
    split_barrier_pairs: set[tuple[int, int]] | None,
    owner_boundary_barriers: bool,
    lower_cell_edges: list[tuple[float, float, int, Leaf]],
    upper_cell_edges: list[tuple[float, float, int, Leaf]],
    *,
    periodic_domain_height: float | None = None,
) -> int:
    lower_edges = _sorted_edges(lower_cell_edges)
    upper_edges = _sorted_edges(upper_cell_edges)
    i = 0
    j = 0
    while i < len(lower_edges) and j < len(upper_edges):
        lower_start, lower_end, lower_id, lower_leaf = lower_edges[i]
        upper_start, upper_end, upper_id, upper_leaf = upper_edges[j]
        start = max(lower_start, upper_start)
        end = min(lower_end, upper_end)
        length = end - start
        if length > GEOM_TOL:
            if periodic_domain_height is None:
                distance = abs(upper_leaf.center_y - lower_leaf.center_y)
            else:
                distance = max((periodic_domain_height - lower_leaf.center_y) + upper_leaf.center_y, EPS)
            face_id = _append_face(
                faces,
                face_id,
                leaves,
                config,
                split_barrier_pairs,
                owner_boundary_barriers,
                left_id=lower_id,
                right_id=upper_id,
                axis="y",
                face_length=length,
                center_distance=distance,
            )
        if lower_end <= upper_end + GEOM_TOL:
            i += 1
        else:
            j += 1
    return face_id


def build_face_table(
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
    include_boundaries: bool = True,
    split_barrier_pairs: set[tuple[int, int]] | None = None,
) -> list[Face]:
    face_id = 0
    faces: list[Face] = []
    leaf_items = sorted(leaves.items())
    owner_boundary_barriers = split_coupling_enabled(config)

    x_right_edges: dict[int, list[tuple[float, float, int, Leaf]]] = {}
    x_left_edges: dict[int, list[tuple[float, float, int, Leaf]]] = {}
    y_top_edges: dict[int, list[tuple[float, float, int, Leaf]]] = {}
    y_bottom_edges: dict[int, list[tuple[float, float, int, Leaf]]] = {}
    for leaf_id, leaf in leaf_items:
        x_left_edges.setdefault(_coord_key(leaf.x0), []).append((leaf.y0, leaf.y1, leaf_id, leaf))
        x_right_edges.setdefault(_coord_key(leaf.x1), []).append((leaf.y0, leaf.y1, leaf_id, leaf))
        y_bottom_edges.setdefault(_coord_key(leaf.y0), []).append((leaf.x0, leaf.x1, leaf_id, leaf))
        y_top_edges.setdefault(_coord_key(leaf.y1), []).append((leaf.x0, leaf.x1, leaf_id, leaf))

    for key in sorted(set(x_right_edges) & set(x_left_edges)):
        face_id = _append_x_interval_faces(
            faces,
            face_id,
            leaves,
            config,
            split_barrier_pairs,
            owner_boundary_barriers,
            x_right_edges[key],
            x_left_edges[key],
        )
    for key in sorted(set(y_top_edges) & set(y_bottom_edges)):
        face_id = _append_y_interval_faces(
            faces,
            face_id,
            leaves,
            config,
            split_barrier_pairs,
            owner_boundary_barriers,
            y_top_edges[key],
            y_bottom_edges[key],
        )

    if include_boundaries and config.boundary_mode == "periodic":
        domain_x1 = config.nx * config.dx
        domain_y1 = config.ny * config.dy
        face_id = _append_x_interval_faces(
            faces,
            face_id,
            leaves,
            config,
            split_barrier_pairs,
            owner_boundary_barriers,
            x_right_edges.get(_coord_key(domain_x1), []),
            x_left_edges.get(_coord_key(0.0), []),
            periodic_domain_width=domain_x1,
        )
        face_id = _append_y_interval_faces(
            faces,
            face_id,
            leaves,
            config,
            split_barrier_pairs,
            owner_boundary_barriers,
            y_top_edges.get(_coord_key(domain_y1), []),
            y_bottom_edges.get(_coord_key(0.0), []),
            periodic_domain_height=domain_y1,
        )
    elif include_boundaries:
        if config.boundary_mode != "closed":
            raise ValueError("simulation-voxel-v8 supports boundary_mode='closed' or 'periodic'")
        domain_x1 = config.nx * config.dx
        domain_y1 = config.ny * config.dy
        for leaf_id, leaf in leaf_items:
            if abs(leaf.x0) <= GEOM_TOL:
                faces.append(Face(face_id, leaf_id, None, "x", leaf.dy, 0.5 * leaf.dx, "closed_left"))
                face_id += 1
            if abs(leaf.x1 - domain_x1) <= GEOM_TOL:
                faces.append(Face(face_id, leaf_id, None, "x", leaf.dy, 0.5 * leaf.dx, "closed_right"))
                face_id += 1
            if abs(leaf.y0) <= GEOM_TOL:
                faces.append(Face(face_id, leaf_id, None, "y", leaf.dx, 0.5 * leaf.dy, "closed_bottom"))
                face_id += 1
            if abs(leaf.y1 - domain_y1) <= GEOM_TOL:
                faces.append(Face(face_id, leaf_id, None, "y", leaf.dx, 0.5 * leaf.dy, "closed_top"))
                face_id += 1
    return faces


def _quantile_scale(values: list[float] | np.ndarray, quantile: float = 0.95) -> float:
    arr = np.asarray(values, dtype=np.float64)
    if arr.size == 0:
        return 1.0
    return float(np.quantile(np.abs(arr), quantile) + EPS)


def _regularized_inverse_metric(
    k_xx: float,
    k_xy: float,
    k_yy: float,
    config: VoxelV8Config,
) -> tuple[float, float, float, float, float]:
    trace = k_xx + k_yy
    disc = math.sqrt(max((k_xx - k_yy) * (k_xx - k_yy) + 4.0 * k_xy * k_xy, 0.0))
    eig_min = 0.5 * (trace - disc)
    shift = max(config.operator_iso_eps - eig_min, 0.0)
    eff_xx = k_xx + shift
    eff_xy = k_xy
    eff_yy = k_yy + shift
    det = eff_xx * eff_yy - eff_xy * eff_xy
    det = max(det, config.operator_det_floor)
    g_xx = eff_yy / det
    g_xy = -eff_xy / det
    g_yy = eff_xx / det
    return g_xx, g_xy, g_yy, det, eff_xx + eff_yy


def _metric_det(leaf: Leaf) -> float:
    return max(leaf.g_xx * leaf.g_yy - leaf.g_xy * leaf.g_xy, EPS)


def metric_mass(leaves: dict[int, Leaf]) -> float:
    return float(sum(leaf.c * leaf.area * math.sqrt(_metric_det(leaf)) for leaf in leaves.values()))


def project_to_metric_mass(leaves: dict[int, Leaf], target_metric_mass: float) -> dict[int, Leaf]:
    current = metric_mass(leaves)
    delta = target_metric_mass - current
    if abs(delta) <= EPS:
        return leaves
    weights = {
        leaf_id: max(leaf.c, 1.0e-12) * leaf.area * math.sqrt(_metric_det(leaf))
        for leaf_id, leaf in leaves.items()
    }
    weight_sum = sum(weights.values())
    if weight_sum <= EPS:
        return leaves
    corrected: dict[int, Leaf] = {}
    for leaf_id, leaf in leaves.items():
        delta_metric_mass = delta * weights[leaf_id] / max(weight_sum, EPS)
        delta_q = delta_metric_mass / max(math.sqrt(_metric_det(leaf)), EPS)
        corrected[leaf_id] = replace(leaf, q_e=max(leaf.q_e + delta_q, 0.0))
    return corrected


def update_field_differentials(leaves: dict[int, Leaf], faces: list[Face]) -> None:
    grad_x_acc = {leaf_id: 0.0 for leaf_id in leaves}
    grad_y_acc = {leaf_id: 0.0 for leaf_id in leaves}
    hess_xx_acc = {leaf_id: 0.0 for leaf_id in leaves}
    hess_yy_acc = {leaf_id: 0.0 for leaf_id in leaves}
    weight_x = {leaf_id: 0.0 for leaf_id in leaves}
    weight_y = {leaf_id: 0.0 for leaf_id in leaves}

    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        grad = (right.c - left.c) / max(face.center_distance, EPS)
        left_second = 2.0 * (right.c - left.c) / max(face.center_distance * face.center_distance, EPS)
        right_second = -left_second
        if face.axis == "x":
            grad_x_acc[left.leaf_id] += grad * face.face_length
            grad_x_acc[right.leaf_id] += grad * face.face_length
            hess_xx_acc[left.leaf_id] += left_second * face.face_length
            hess_xx_acc[right.leaf_id] += right_second * face.face_length
            weight_x[left.leaf_id] += face.face_length
            weight_x[right.leaf_id] += face.face_length
        else:
            grad_y_acc[left.leaf_id] += grad * face.face_length
            grad_y_acc[right.leaf_id] += grad * face.face_length
            hess_yy_acc[left.leaf_id] += left_second * face.face_length
            hess_yy_acc[right.leaf_id] += right_second * face.face_length
            weight_y[left.leaf_id] += face.face_length
            weight_y[right.leaf_id] += face.face_length

    grad_norms = []
    for leaf_id, leaf in leaves.items():
        gx = grad_x_acc[leaf_id] / max(weight_x[leaf_id], EPS)
        gy = grad_y_acc[leaf_id] / max(weight_y[leaf_id], EPS)
        leaf.grad_x = gx
        leaf.grad_y = gy
        leaf.hessian_xx = hess_xx_acc[leaf_id] / max(weight_x[leaf_id], EPS)
        leaf.hessian_yy = hess_yy_acc[leaf_id] / max(weight_y[leaf_id], EPS)
        grad_norms.append(math.sqrt(gx * gx + gy * gy))

    hxy_acc = {leaf_id: 0.0 for leaf_id in leaves}
    hxy_weight = {leaf_id: 0.0 for leaf_id in leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        if face.axis == "x":
            mixed = (right.grad_y - left.grad_y) / max(face.center_distance, EPS)
        else:
            mixed = (right.grad_x - left.grad_x) / max(face.center_distance, EPS)
        hxy_acc[left.leaf_id] += mixed * face.face_length
        hxy_acc[right.leaf_id] += mixed * face.face_length
        hxy_weight[left.leaf_id] += face.face_length
        hxy_weight[right.leaf_id] += face.face_length
    for leaf_id, leaf in leaves.items():
        leaf.hessian_xy = hxy_acc[leaf_id] / max(hxy_weight[leaf_id], EPS)
        leaf.laplacian = leaf.hessian_xx + leaf.hessian_yy


def update_geometry(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> None:
    update_field_differentials(leaves, faces)
    update_topology_tensors(leaves, faces, config)
    if config.transport_mode == "v22_core":
        update_metric_v22_core(leaves, config)
    elif config.transport_mode == "diffusion":
        update_metric_v3_diagnostic(leaves, config)
    else:
        raise ValueError("simulation-voxel-v8 supports transport_mode='diffusion' or 'v22_core'")


def update_topology_tensors(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> None:
    for leaf in leaves.values():
        leaf.topo_tensor_xx = 0.0
        leaf.topo_tensor_xy = 0.0
        leaf.topo_tensor_yy = 0.0
    if not topology_metric_enabled(config):
        return
    weight = float(config.topology_metric_tensor_weight)
    if abs(weight) <= EPS:
        return
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        if face.topology_state not in {"split_boundary", "owner_boundary"}:
            continue
        tension_density = abs(float(face.topology_tension)) / max(face.face_length, EPS)
        if tension_density <= EPS:
            continue
        if face.axis == "x":
            xx, xy, yy = tension_density, 0.0, 0.0
        else:
            xx, xy, yy = 0.0, 0.0, tension_density
        left = leaves[face.left_leaf_id]
        right = leaves[int(face.right_leaf_id)]
        left.topo_tensor_xx += weight * xx / max(left.area, EPS)
        left.topo_tensor_xy += weight * xy / max(left.area, EPS)
        left.topo_tensor_yy += weight * yy / max(left.area, EPS)
        right.topo_tensor_xx += weight * xx / max(right.area, EPS)
        right.topo_tensor_xy += weight * xy / max(right.area, EPS)
        right.topo_tensor_yy += weight * yy / max(right.area, EPS)


def update_metric_v3_diagnostic(leaves: dict[int, Leaf], config: VoxelV8Config) -> None:
    grad_norms = [math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y) for leaf in leaves.values()]
    scale = float(np.median(np.asarray(grad_norms, dtype=np.float64)) + EPS)
    hessian_norms = [
        math.sqrt(leaf.hessian_xx * leaf.hessian_xx + 2.0 * leaf.hessian_xy * leaf.hessian_xy + leaf.hessian_yy * leaf.hessian_yy)
        for leaf in leaves.values()
    ]
    rb_norms = [math.sqrt(leaf.rb_x * leaf.rb_x + leaf.rb_y * leaf.rb_y) for leaf in leaves.values()]
    h_scale = _quantile_scale(hessian_norms)
    rb_scale = _quantile_scale(rb_norms)

    for leaf in leaves.values():
        norm = math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y)
        h_norm = math.sqrt(
            leaf.hessian_xx * leaf.hessian_xx
            + 2.0 * leaf.hessian_xy * leaf.hessian_xy
            + leaf.hessian_yy * leaf.hessian_yy
        )
        rb_norm = math.sqrt(leaf.rb_x * leaf.rb_x + leaf.rb_y * leaf.rb_y)
        leaf.rb_term_xx = config.readback_beta * leaf.rb_x * leaf.rb_x / max(rb_scale * rb_scale, EPS)
        leaf.rb_term_xy = config.readback_beta * leaf.rb_x * leaf.rb_y / max(rb_scale * rb_scale, EPS)
        leaf.rb_term_yy = config.readback_beta * leaf.rb_y * leaf.rb_y / max(rb_scale * rb_scale, EPS)

        id_scale = config.operator_iso_eps + config.lam_pot * max(leaf.c, 0.0)
        grad_x = leaf.grad_x / max(scale, EPS)
        grad_y = leaf.grad_y / max(scale, EPS)
        h_xx = leaf.hessian_xx / max(h_scale, EPS)
        h_xy = leaf.hessian_xy / max(h_scale, EPS)
        h_yy = leaf.hessian_yy / max(h_scale, EPS)
        leaf.k_raw_xx = (
            id_scale
            + config.grad_beta * grad_x * grad_x
            + config.curvature_beta * abs(h_xx)
            + leaf.rb_term_xx
            + leaf.topo_tensor_xx
        )
        leaf.k_raw_xy = (
            config.grad_beta * grad_x * grad_y
            + config.curvature_beta * h_xy
            + leaf.rb_term_xy
            + leaf.topo_tensor_xy
        )
        leaf.k_raw_yy = (
            id_scale
            + config.grad_beta * grad_y * grad_y
            + config.curvature_beta * abs(h_yy)
            + leaf.rb_term_yy
            + leaf.topo_tensor_yy
        )
        leaf.det_k_raw = leaf.k_raw_xx * leaf.k_raw_yy - leaf.k_raw_xy * leaf.k_raw_xy
        leaf.trace_k_raw = leaf.k_raw_xx + leaf.k_raw_yy
        leaf.g_xx, leaf.g_xy, leaf.g_yy, leaf.operator_det_k, leaf.operator_trace_k = _regularized_inverse_metric(
            leaf.k_raw_xx,
            leaf.k_raw_xy,
            leaf.k_raw_yy,
            config,
        )
        directionality = norm / max(scale, EPS)
        curvature = h_norm / max(h_scale, EPS)
        readback = rb_norm / max(rb_scale, EPS)
        leaf.spark_score = directionality + curvature + readback
        leaf.split_pressure = leaf.spark_score * (1.0 + abs(leaf.g_xx - leaf.g_yy) + 2.0 * abs(leaf.g_xy))
        mobility = config.metric_strength * max(leaf.g_xx + leaf.g_yy, EPS) * 0.5
        leaf.metric_mobility = float(np.clip(mobility, 1.0 / max(config.metric_clip, 1.0), config.metric_clip))
        leaf.metric_volume = leaf.area * math.sqrt(_metric_det(leaf))


def update_metric_v22_core(leaves: dict[int, Leaf], config: VoxelV8Config) -> None:
    grad_norms = [math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y) for leaf in leaves.values()]
    scale = float(np.median(np.asarray(grad_norms, dtype=np.float64)) + EPS)
    rb_norms = [math.sqrt(leaf.rb_x * leaf.rb_x + leaf.rb_y * leaf.rb_y) for leaf in leaves.values()]
    rb_scale = _quantile_scale(rb_norms)
    hessian_norms = [
        math.sqrt(leaf.hessian_xx * leaf.hessian_xx + 2.0 * leaf.hessian_xy * leaf.hessian_xy + leaf.hessian_yy * leaf.hessian_yy)
        for leaf in leaves.values()
    ]
    h_scale = _quantile_scale(hessian_norms)

    for leaf in leaves.values():
        jx = leaf.j_x if abs(leaf.j_x) > EPS or abs(leaf.j_y) > EPS else leaf.rb_x
        jy = leaf.j_y if abs(leaf.j_x) > EPS or abs(leaf.j_y) > EPS else leaf.rb_y
        leaf.rb_term_xx = config.zeta_flux * jx * jx
        leaf.rb_term_xy = config.zeta_flux * jx * jy
        leaf.rb_term_yy = config.zeta_flux * jy * jy

        grad_term_xx = config.xi_grad * leaf.grad_x * leaf.grad_x
        grad_term_xy = config.xi_grad * leaf.grad_x * leaf.grad_y
        grad_term_yy = config.xi_grad * leaf.grad_y * leaf.grad_y
        leaf.k_raw_xx = (
            config.lam_pot * max(leaf.c, 0.0) * leaf.g_xx
            + grad_term_xx
            + leaf.rb_term_xx
            + leaf.topo_tensor_xx
        )
        leaf.k_raw_xy = (
            config.lam_pot * max(leaf.c, 0.0) * leaf.g_xy
            + grad_term_xy
            + leaf.rb_term_xy
            + leaf.topo_tensor_xy
        )
        leaf.k_raw_yy = (
            config.lam_pot * max(leaf.c, 0.0) * leaf.g_yy
            + grad_term_yy
            + leaf.rb_term_yy
            + leaf.topo_tensor_yy
        )
        leaf.det_k_raw = leaf.k_raw_xx * leaf.k_raw_yy - leaf.k_raw_xy * leaf.k_raw_xy
        leaf.trace_k_raw = leaf.k_raw_xx + leaf.k_raw_yy

        new_g_xx, new_g_xy, new_g_yy, det, trace = _regularized_inverse_metric(
            leaf.k_raw_xx,
            leaf.k_raw_xy,
            leaf.k_raw_yy,
            config,
        )
        blend = float(np.clip(config.metric_blend, 0.0, 1.0))
        g_xx = (1.0 - blend) * leaf.g_xx + blend * new_g_xx
        g_xy = (1.0 - blend) * leaf.g_xy + blend * new_g_xy
        g_yy = (1.0 - blend) * leaf.g_yy + blend * new_g_yy
        det_g = g_xx * g_yy - g_xy * g_xy
        if not math.isfinite(det_g) or det_g <= EPS:
            g_xx, g_xy, g_yy = new_g_xx, new_g_xy, new_g_yy
        leaf.g_xx, leaf.g_xy, leaf.g_yy = g_xx, g_xy, g_yy
        leaf.operator_det_k = det
        leaf.operator_trace_k = trace

        norm = math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y)
        h_norm = math.sqrt(
            leaf.hessian_xx * leaf.hessian_xx
            + 2.0 * leaf.hessian_xy * leaf.hessian_xy
            + leaf.hessian_yy * leaf.hessian_yy
        )
        rb_norm = math.sqrt(leaf.rb_x * leaf.rb_x + leaf.rb_y * leaf.rb_y)
        leaf.spark_score = norm / max(scale, EPS) + h_norm / max(h_scale, EPS) + rb_norm / max(rb_scale, EPS)
        leaf.split_pressure = leaf.spark_score * (1.0 + abs(leaf.g_xx - leaf.g_yy) + 2.0 * abs(leaf.g_xy))
        mobility = config.metric_strength * max(leaf.g_xx + leaf.g_yy, EPS) * 0.5
        leaf.metric_mobility = float(np.clip(mobility, 1.0 / max(config.metric_clip, 1.0), config.metric_clip))
        leaf.metric_volume = leaf.area * math.sqrt(_metric_det(leaf))


def compute_scalar_gradient(
    leaves: dict[int, Leaf],
    faces: list[Face],
    values: dict[int, float],
) -> tuple[dict[int, float], dict[int, float]]:
    grad_x_acc = {leaf_id: 0.0 for leaf_id in leaves}
    grad_y_acc = {leaf_id: 0.0 for leaf_id in leaves}
    weight_x = {leaf_id: 0.0 for leaf_id in leaves}
    weight_y = {leaf_id: 0.0 for leaf_id in leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        left_id = face.left_leaf_id
        right_id = face.right_leaf_id
        grad = (values[right_id] - values[left_id]) / max(face.center_distance, EPS)
        if face.axis == "x":
            grad_x_acc[left_id] += grad * face.face_length
            grad_x_acc[right_id] += grad * face.face_length
            weight_x[left_id] += face.face_length
            weight_x[right_id] += face.face_length
        else:
            grad_y_acc[left_id] += grad * face.face_length
            grad_y_acc[right_id] += grad * face.face_length
            weight_y[left_id] += face.face_length
            weight_y[right_id] += face.face_length
    grad_x = {leaf_id: grad_x_acc[leaf_id] / max(weight_x[leaf_id], EPS) for leaf_id in leaves}
    grad_y = {leaf_id: grad_y_acc[leaf_id] / max(weight_y[leaf_id], EPS) for leaf_id in leaves}
    return grad_x, grad_y


def compute_diffusion_face_fluxes(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> list[Face]:
    updated: list[Face] = []
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            updated.append(_apply_topology_permeability(face, 0.0, leaves, config))
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        if face.axis == "x":
            nx, ny = 1.0, 0.0
        else:
            nx, ny = 0.0, 1.0
        g_xx = 0.5 * (left.g_xx + right.g_xx)
        g_xy = 0.5 * (left.g_xy + right.g_xy)
        g_yy = 0.5 * (left.g_yy + right.g_yy)
        mobility = g_xx * nx * nx + 2.0 * g_xy * nx * ny + g_yy * ny * ny
        mobility = float(np.clip(mobility, 1.0 / max(config.metric_clip, 1.0), config.metric_clip))
        flux = -config.diffusivity * mobility * (right.c - left.c) * face.face_length / max(face.center_distance, EPS)
        updated.append(_apply_topology_permeability(face, float(flux), leaves, config))
    return updated


def _topology_permeability(face: Face, leaves: dict[int, Leaf], config: VoxelV8Config) -> float:
    if face.right_leaf_id is None or not topology_coupling_enabled(config):
        return 1.0
    if face.topology_state == "split_boundary":
        value = config.topology_split_boundary_permeability
    elif face.topology_state == "owner_boundary":
        value = config.topology_owner_boundary_permeability
    elif face.topology_state == "coarse_fine":
        value = config.topology_coarse_fine_permeability
    else:
        value = 1.0
    return float(np.clip(value, 0.0, 1.0))


def _apply_topology_permeability(
    face: Face,
    base_flux: float,
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
) -> Face:
    permeability = _topology_permeability(face, leaves, config)
    actual_flux = float(base_flux) * permeability
    tension = float(base_flux) - actual_flux
    if not topology_coupling_enabled(config) or face.topology_state in {"none", "internal"}:
        tension = 0.0
    return replace(
        face,
        face_flux=actual_flux,
        topology_permeability=permeability,
        base_face_flux=float(base_flux),
        topology_tension=tension,
    )


def compute_v22_core_face_fluxes(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> list[Face]:
    phi = {
        leaf_id: -config.kappa_grad * leaf.laplacian + config.lam_pot * (leaf.c - leaf.c * leaf.c)
        for leaf_id, leaf in leaves.items()
    }
    grad_phi_x, grad_phi_y = compute_scalar_gradient(leaves, faces, phi)
    v_pre: dict[int, tuple[float, float]] = {}
    v_mags = []
    for leaf_id, leaf in leaves.items():
        grad_up_x = leaf.g_xx * grad_phi_x[leaf_id] + leaf.g_xy * grad_phi_y[leaf_id]
        grad_up_y = leaf.g_xy * grad_phi_x[leaf_id] + leaf.g_yy * grad_phi_y[leaf_id]
        vx = -config.core_mobility * grad_up_x
        vy = -config.core_mobility * grad_up_y
        v_pre[leaf_id] = (vx, vy)
        v_mags.append(math.sqrt(vx * vx + vy * vy))
    if v_mags:
        radius = max(
            float(np.quantile(np.asarray(v_mags, dtype=np.float64), config.v_guard_ref_quantile))
            * config.v_guard_ref_multiplier,
            config.v_guard_radius_min,
        )
    else:
        radius = config.v_guard_radius_min

    j_mags = []
    for leaf_id, leaf in leaves.items():
        vx, vy = v_pre[leaf_id]
        scale = min(1.0, radius / max(math.sqrt(vx * vx + vy * vy), EPS))
        vx *= scale
        vy *= scale
        jx = leaf.c * (leaf.g_xx * vx + leaf.g_xy * vy)
        jy = leaf.c * (leaf.g_xy * vx + leaf.g_yy * vy)
        leaf.phi = phi[leaf_id]
        leaf.v_x = vx
        leaf.v_y = vy
        leaf.j_x = jx
        leaf.j_y = jy
        j_mags.append(math.sqrt(jx * jx + jy * jy + config.j_guard_radius_eps))

    for leaf, j_mag in zip(leaves.values(), j_mags):
        scale = min(1.0, config.j_guard_radius_max / max(j_mag, EPS))
        leaf.j_x *= scale
        leaf.j_y *= scale

    updated: list[Face] = []
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            updated.append(_apply_topology_permeability(face, 0.0, leaves, config))
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        if face.axis == "x":
            normal_flux = 0.5 * (left.j_x + right.j_x)
        else:
            normal_flux = 0.5 * (left.j_y + right.j_y)
        updated.append(_apply_topology_permeability(face, float(normal_flux * face.face_length), leaves, config))
    return updated


def compute_face_fluxes(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> list[Face]:
    if config.transport_mode == "v22_core":
        return compute_v22_core_face_fluxes(leaves, faces, config)
    if config.transport_mode == "diffusion":
        return compute_diffusion_face_fluxes(leaves, faces, config)
    raise ValueError("simulation-voxel-v8 supports transport_mode='diffusion' or 'v22_core'")


def update_readback_from_flux(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV8Config) -> None:
    rb_x_acc = {leaf_id: 0.0 for leaf_id in leaves}
    rb_y_acc = {leaf_id: 0.0 for leaf_id in leaves}
    tension_weight = float(config.topology_readback_tension_weight) if topology_readback_enabled(config) else 0.0
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        direction_x = 1.0 if face.axis == "x" else 0.0
        direction_y = 1.0 if face.axis == "y" else 0.0
        signal = float(face.face_flux) / max(face.face_length, EPS)
        if tension_weight and face.topology_state in {"split_boundary", "owner_boundary"}:
            signal += tension_weight * float(face.topology_tension) / max(face.face_length, EPS)
        rb_x_acc[face.left_leaf_id] += signal * direction_x
        rb_y_acc[face.left_leaf_id] += signal * direction_y
        rb_x_acc[face.right_leaf_id] += signal * direction_x
        rb_y_acc[face.right_leaf_id] += signal * direction_y
    decay = float(np.clip(config.readback_decay, 0.0, 1.0))
    fresh = 1.0 - decay
    for leaf_id, leaf in leaves.items():
        leaf.rb_x = decay * leaf.rb_x + fresh * rb_x_acc[leaf_id] / max(leaf.area, EPS)
        leaf.rb_y = decay * leaf.rb_y + fresh * rb_y_acc[leaf_id] / max(leaf.area, EPS)


def face_flux_authority_by_leaf(leaves: dict[int, Leaf], faces: list[Face]) -> dict[int, float]:
    authority = {leaf_id: 0.0 for leaf_id in leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        amount = abs(face.face_flux)
        authority[face.left_leaf_id] += amount
        authority[face.right_leaf_id] += amount
    return authority


def total_q_e(leaves: dict[int, Leaf]) -> float:
    return float(sum(leaf.q_e for leaf in leaves.values()))


def face_antisymmetry_error(faces: list[Face]) -> float:
    # Faces are stored once and applied with opposite signs. The implied
    # directed pair is exactly antisymmetric by construction.
    return 0.0


def refinement_scores(state: VoxelV8State, config: VoxelV8Config) -> dict[int, float]:
    densities = np.asarray([leaf.c for leaf in state.leaves.values()], dtype=np.float64)
    grad_norms = np.asarray(
        [math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y) for leaf in state.leaves.values()],
        dtype=np.float64,
    )
    c_scale = float(np.quantile(densities, 0.95) - np.quantile(densities, 0.05) + EPS)
    g_scale = float(np.quantile(grad_norms, 0.95) + EPS)
    flux_authority = face_flux_authority_by_leaf(state.leaves, state.faces)
    f_values = np.asarray(list(flux_authority.values()), dtype=np.float64)
    f_scale = float(np.quantile(f_values, 0.95) + EPS)
    spark_values = np.asarray([leaf.spark_score for leaf in state.leaves.values()], dtype=np.float64)
    split_values = np.asarray([leaf.split_pressure for leaf in state.leaves.values()], dtype=np.float64)
    spark_scale = float(np.quantile(spark_values, 0.95) + EPS)
    split_scale = float(np.quantile(split_values, 0.95) + EPS)
    c_median = float(np.median(densities))
    scores: dict[int, float] = {}
    for leaf_id, leaf in state.leaves.items():
        c_score = (leaf.c - c_median) / c_scale
        g_score = math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y) / g_scale
        f_score = flux_authority[leaf_id] / f_scale
        spark_score = leaf.spark_score / spark_scale
        split_score = leaf.split_pressure / split_scale
        if config.refinement_trigger == "density":
            score = c_score
        elif config.refinement_trigger == "gradient":
            score = g_score
        elif config.refinement_trigger == "density_gradient":
            score = c_score + g_score
        elif config.refinement_trigger == "density_gradient_flux":
            score = c_score + g_score + f_score
        elif config.refinement_trigger == "spark_pressure":
            score = spark_score
        elif config.refinement_trigger == "split_pressure":
            score = split_score
        elif config.refinement_trigger == "density_gradient_flux_split":
            score = c_score + g_score + f_score + split_score
        else:
            raise ValueError(f"unknown refinement_trigger {config.refinement_trigger!r}")
        scores[leaf_id] = float(score)
    return scores


def refine_leaf(state: VoxelV8State, leaf_id: int, config: VoxelV8Config, trigger_score: float = 0.0) -> RefinementEvent:
    if config.refinement_child_init != "equal":
        raise ValueError("simulation-voxel-v8 only supports refinement_child_init='equal'")
    parent = state.leaves[leaf_id]
    child_dx = parent.dx * 0.5
    child_dy = parent.dy * 0.5
    child_q = parent.q_e / 4.0
    child_ids: list[int] = []
    child_q_values: list[float] = []
    child_area_values: list[float] = []
    child_origins = [
        (parent.x0, parent.y0),
        (parent.x0 + child_dx, parent.y0),
        (parent.x0, parent.y0 + child_dy),
        (parent.x0 + child_dx, parent.y0 + child_dy),
    ]
    del state.leaves[leaf_id]
    for x0, y0 in child_origins:
        child_id = state.next_leaf_id
        state.next_leaf_id += 1
        child = Leaf(
            leaf_id=child_id,
            parent_id=parent.leaf_id,
            level=parent.level + 1,
            x0=x0,
            y0=y0,
            dx=child_dx,
            dy=child_dy,
            q_e=child_q,
            rb_x=parent.rb_x,
            rb_y=parent.rb_y,
            rb_term_xx=parent.rb_term_xx,
            rb_term_xy=parent.rb_term_xy,
            rb_term_yy=parent.rb_term_yy,
            phi=parent.phi,
            v_x=parent.v_x,
            v_y=parent.v_y,
            j_x=parent.j_x,
            j_y=parent.j_y,
            k_raw_xx=parent.k_raw_xx,
            k_raw_xy=parent.k_raw_xy,
            k_raw_yy=parent.k_raw_yy,
            det_k_raw=parent.det_k_raw,
            trace_k_raw=parent.trace_k_raw,
            g_xx=parent.g_xx,
            g_xy=parent.g_xy,
            g_yy=parent.g_yy,
            operator_det_k=parent.operator_det_k,
            operator_trace_k=parent.operator_trace_k,
            metric_mobility=parent.metric_mobility,
            metric_volume=child_dx * child_dy,
            split_owner=parent.split_owner if split_coupling_enabled(config) else "none",
        )
        state.leaves[child_id] = child
        child_ids.append(child_id)
        child_q_values.append(child_q)
        child_area_values.append(child.area)
    event = RefinementEvent(
        event_id=f"refine-s{state.step}-leaf{parent.leaf_id}",
        step=state.step,
        parent_leaf_id=parent.leaf_id,
        child_leaf_ids=child_ids,
        parent_q_e=parent.q_e,
        parent_area=parent.area,
        trigger=config.refinement_trigger,
        trigger_score=trigger_score,
        child_init=config.refinement_child_init,
        child_q_e=child_q_values,
        child_area=child_area_values,
        q_e_conservation_error=abs(sum(child_q_values) - parent.q_e),
    )
    assert state.refinement_events is not None
    state.refinement_events.append(event)
    return event


def _refresh_after_refinement(state: VoxelV8State, config: VoxelV8Config) -> None:
    state.faces = build_face_table(state.leaves, config, split_barrier_pairs=state.split_barrier_pairs)
    update_geometry(state.leaves, state.faces, config)
    set_state_faces_from_transport(state, config)
    update_readback_from_flux(state.leaves, state.faces, config)
    update_geometry(state.leaves, state.faces, config)
    set_state_faces_from_transport(state, config)


def _refine_ranked_candidates(
    state: VoxelV8State,
    config: VoxelV8Config,
    ranked: list[tuple[float, int]],
    budget: int,
) -> int:
    refined = 0
    for score, leaf_id in ranked:
        if refined >= budget:
            break
        if leaf_id not in state.leaves:
            continue
        refine_leaf(state, leaf_id, config, trigger_score=score)
        refined += 1
    return refined


def _apply_global_refinement_policy(state: VoxelV8State, config: VoxelV8Config) -> int:
    if config.refinement_mode != "quadtree":
        raise ValueError("simulation-voxel-v8 supports refinement_mode='off' or 'quadtree'")
    eligible = [leaf for leaf in state.leaves.values() if leaf.level < config.refinement_max_level]
    if not eligible or config.refinement_max_events_per_step <= 0:
        return 0
    scores = refinement_scores(state, config)
    threshold = float(np.quantile(np.asarray([scores[leaf.leaf_id] for leaf in eligible]), config.refinement_threshold_quantile))
    ranked = sorted(
        ((scores[leaf.leaf_id], leaf.leaf_id) for leaf in eligible if scores[leaf.leaf_id] >= threshold),
        key=lambda item: (-item[0], item[1]),
    )
    refined = _refine_ranked_candidates(state, config, ranked, config.refinement_max_events_per_step)
    if refined:
        _refresh_after_refinement(state, config)
    return refined


def _apply_daughter_local_refinement_policy(state: VoxelV8State, config: VoxelV8Config) -> int:
    if config.refinement_mode != "quadtree":
        raise ValueError("simulation-voxel-v8 supports refinement_mode='off' or 'quadtree'")
    max_events = int(config.refinement_max_events_per_step)
    if max_events <= 0:
        state.split_coupling_stats = {
            **zero_split_coupling_stats(),
            "mode": config.split_coupling_mode,
            "reason": "zero_refinement_budget",
        }
        return 0
    scores = refinement_scores(state, config)
    eligible = [leaf for leaf in state.leaves.values() if leaf.level < config.refinement_max_level]
    owner_groups: dict[str, list[Leaf]] = {}
    background: list[Leaf] = []
    for leaf in eligible:
        if leaf.split_owner == "none":
            background.append(leaf)
        else:
            owner_groups.setdefault(leaf.split_owner, []).append(leaf)
    owners = sorted(owner_groups)
    if not owners:
        state.split_coupling_stats = {
            **zero_split_coupling_stats(),
            "mode": config.split_coupling_mode,
            "reason": "no_split_owned_eligible_leaves",
        }
        return _apply_global_refinement_policy(state, config)

    background_budget = min(max(int(config.split_coupling_background_events_per_step), 0), max_events)
    owner_budget = max(max_events - background_budget, 0)
    if owner_budget <= 0:
        state.split_coupling_stats = {
            **zero_split_coupling_stats(),
            "mode": config.split_coupling_mode,
            "active": True,
            "owner_count": len(owners),
            "reason": "owner_budget_exhausted_by_background_budget",
        }
        return 0

    base_quota = max(1, owner_budget // len(owners))
    remainder = max(owner_budget - base_quota * len(owners), 0)
    refined_by_owner: dict[str, int] = {}
    refined = 0
    owner_quantile = float(np.clip(config.split_coupling_owner_threshold_quantile, 0.0, 1.0))
    for owner_idx, owner in enumerate(owners):
        if refined >= owner_budget:
            break
        group = owner_groups[owner]
        quota = base_quota + (1 if owner_idx < remainder else 0)
        quota = min(quota, owner_budget - refined)
        if quota <= 0:
            continue
        values = np.asarray([scores[leaf.leaf_id] for leaf in group], dtype=np.float64)
        threshold = float(np.quantile(values, owner_quantile)) if values.size else math.inf
        ranked = sorted(
            ((scores[leaf.leaf_id], leaf.leaf_id) for leaf in group if scores[leaf.leaf_id] >= threshold),
            key=lambda item: (-item[0], item[1]),
        )
        count = _refine_ranked_candidates(state, config, ranked, quota)
        refined += count
        refined_by_owner[owner] = count

    background_refined = 0
    if background_budget > 0 and background:
        values = np.asarray([scores[leaf.leaf_id] for leaf in background], dtype=np.float64)
        threshold = float(np.quantile(values, config.refinement_threshold_quantile)) if values.size else math.inf
        ranked = sorted(
            ((scores[leaf.leaf_id], leaf.leaf_id) for leaf in background if scores[leaf.leaf_id] >= threshold),
            key=lambda item: (-item[0], item[1]),
        )
        background_refined = _refine_ranked_candidates(state, config, ranked, min(background_budget, max_events - refined))
        refined += background_refined

    state.split_coupling_stats = {
        "mode": config.split_coupling_mode,
        "active": True,
        "refined_leaf_count": int(refined),
        "refined_by_owner": refined_by_owner,
        "owner_count": len(owners),
        "background_refined_count": int(background_refined),
        "owner_threshold_quantile": owner_quantile,
        "owner_boundary_barrier_enabled": True,
        "reason": "daughter_local_refinement_applied",
    }
    if refined:
        _refresh_after_refinement(state, config)
    return refined


def apply_refinement_policy(state: VoxelV8State, config: VoxelV8Config) -> int:
    state.split_coupling_stats = {
        **zero_split_coupling_stats(),
        "mode": config.split_coupling_mode,
        "owner_boundary_barrier_enabled": split_coupling_enabled(config),
        "reason": "not_active",
    }
    if config.refinement_mode == "off":
        state.split_coupling_stats["reason"] = "refinement_off"
        return 0
    if (
        config.split_freeze_refinement_after_execute
        and state.split_events
        and len(state.split_events) > 0
    ):
        state.split_coupling_stats["reason"] = "split_freeze_refinement_after_execute"
        return 0
    if split_coupling_enabled(config) and state.split_events and len(state.split_events) > 0:
        return _apply_daughter_local_refinement_policy(state, config)
    return _apply_global_refinement_policy(state, config)


def _adjacency_for_ids(state: VoxelV8State, ids: set[int]) -> dict[int, set[int]]:
    adjacency: dict[int, set[int]] = {leaf_id: set() for leaf_id in ids}
    for face in state.faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        left_id = face.left_leaf_id
        right_id = face.right_leaf_id
        if left_id in ids and right_id in ids:
            adjacency[left_id].add(right_id)
            adjacency[right_id].add(left_id)
    return adjacency


def _component_containing(adjacency: dict[int, set[int]], seed_id: int) -> set[int]:
    if seed_id not in adjacency:
        return set()
    seen = {seed_id}
    stack = [seed_id]
    while stack:
        cur = stack.pop()
        for nxt in sorted(adjacency[cur]):
            if nxt not in seen:
                seen.add(nxt)
                stack.append(nxt)
    return seen


def _principal_axis_partition(leaves: dict[int, Leaf], parent_ids: set[int]) -> tuple[set[int], set[int], tuple[float, float], tuple[float, float]]:
    ids = sorted(parent_ids)
    coords = np.asarray([[leaves[leaf_id].center_x, leaves[leaf_id].center_y] for leaf_id in ids], dtype=np.float64)
    pressures = np.asarray([max(leaves[leaf_id].split_pressure, 0.0) for leaf_id in ids], dtype=np.float64)
    masses = np.asarray([max(leaves[leaf_id].q_e, 0.0) for leaf_id in ids], dtype=np.float64)
    pressure_scale = float(np.max(pressures) + EPS)
    weights = masses * (1.0 + pressures / pressure_scale)
    if float(np.sum(weights)) <= EPS:
        weights = np.ones_like(masses)
    center = np.average(coords, axis=0, weights=weights)
    centered = coords - center
    cov = (centered * weights[:, None]).T @ centered / max(float(np.sum(weights)), EPS)
    if not np.all(np.isfinite(cov)) or float(np.max(np.abs(cov))) <= EPS:
        span = np.max(coords, axis=0) - np.min(coords, axis=0)
        axis = np.asarray([1.0, 0.0], dtype=np.float64) if span[0] >= span[1] else np.asarray([0.0, 1.0], dtype=np.float64)
    else:
        eigvals, eigvecs = np.linalg.eigh(cov)
        axis = np.asarray(eigvecs[:, int(np.argmax(eigvals))], dtype=np.float64)
    axis_norm = float(np.linalg.norm(axis))
    if axis_norm <= EPS:
        axis = np.asarray([1.0, 0.0], dtype=np.float64)
    else:
        axis = axis / axis_norm
    projections = centered @ axis
    daughter_a = {ids[idx] for idx, value in enumerate(projections) if value <= 0.0}
    daughter_b = set(ids) - daughter_a
    if not daughter_a or not daughter_b:
        order = np.argsort(projections)
        midpoint = max(1, len(order) // 2)
        daughter_a = {ids[int(idx)] for idx in order[:midpoint]}
        daughter_b = set(ids) - daughter_a
    return daughter_a, daughter_b, (float(axis[0]), float(axis[1])), (float(center[0]), float(center[1]))


def apply_split_policy(state: VoxelV8State, config: VoxelV8Config) -> int:
    if config.split_mode == "off":
        return 0
    if config.split_mode != "execute":
        raise ValueError("simulation-voxel-v8 supports split_mode='off' or 'execute'")
    if state.step < config.split_start_step:
        return 0
    if len(state.split_events or []) >= config.split_max_events:
        return 0
    if not state.leaves:
        return 0

    active = active_support_ids(state)
    if len(active) < max(config.split_min_leaf_count, 2):
        return 0
    seed_id = max(active, key=lambda leaf_id: state.leaves[leaf_id].split_pressure)
    split_values = np.asarray([state.leaves[leaf_id].split_pressure for leaf_id in active], dtype=np.float64)
    split_threshold = float(np.quantile(split_values, config.split_support_quantile))
    support = {leaf_id for leaf_id in active if state.leaves[leaf_id].split_pressure >= split_threshold}
    if seed_id not in support:
        support.add(seed_id)
    support_component = _component_containing(_adjacency_for_ids(state, support), seed_id)
    if len(support_component) < config.split_min_leaf_count:
        support_component = _component_containing(_adjacency_for_ids(state, active), seed_id)
    if len(support_component) < max(config.split_min_leaf_count, 2):
        return 0

    daughter_a, daughter_b, axis, center = _principal_axis_partition(state.leaves, support_component)
    if not daughter_a or not daughter_b:
        return 0

    new_barriers = {
        tuple(sorted((face.left_leaf_id, int(face.right_leaf_id))))
        for face in state.faces
        if face.boundary_type == "internal"
        and face.right_leaf_id is not None
        and (
            (face.left_leaf_id in daughter_a and int(face.right_leaf_id) in daughter_b)
            or (face.left_leaf_id in daughter_b and int(face.right_leaf_id) in daughter_a)
        )
    }
    if not new_barriers:
        return 0

    event_index = len(state.split_events or [])
    owner_a = f"split{event_index}_daughter_a"
    owner_b = f"split{event_index}_daughter_b"
    for leaf_id in daughter_a:
        state.leaves[leaf_id].split_owner = owner_a
    for leaf_id in daughter_b:
        state.leaves[leaf_id].split_owner = owner_b

    parent_q = float(sum(state.leaves[leaf_id].q_e for leaf_id in support_component))
    daughter_a_q = float(sum(state.leaves[leaf_id].q_e for leaf_id in daughter_a))
    daughter_b_q = float(sum(state.leaves[leaf_id].q_e for leaf_id in daughter_b))
    event = SplitEvent(
        event_id=f"split-s{state.step}-{event_index}",
        step=state.step,
        parent_leaf_ids=sorted(support_component),
        daughter_a_leaf_ids=sorted(daughter_a),
        daughter_b_leaf_ids=sorted(daughter_b),
        parent_q_e=parent_q,
        daughter_a_q_e=daughter_a_q,
        daughter_b_q_e=daughter_b_q,
        parent_leaf_count=len(support_component),
        daughter_a_leaf_count=len(daughter_a),
        daughter_b_leaf_count=len(daughter_b),
        split_axis_x=axis[0],
        split_axis_y=axis[1],
        split_center_x=center[0],
        split_center_y=center[1],
        split_pressure_max=float(max(state.leaves[leaf_id].split_pressure for leaf_id in support_component)),
        split_pressure_threshold=split_threshold,
        blocked_face_count=len(new_barriers),
        q_e_conservation_error=abs((daughter_a_q + daughter_b_q) - parent_q),
    )
    assert state.split_events is not None
    assert state.split_barrier_pairs is not None
    state.split_events.append(event)
    state.split_barrier_pairs.update(new_barriers)
    state.faces = build_face_table(state.leaves, config, split_barrier_pairs=state.split_barrier_pairs)
    update_geometry(state.leaves, state.faces, config)
    set_state_faces_from_transport(state, config)
    return 1


def face_flux_deltas(leaves: dict[int, Leaf], faces: list[Face]) -> dict[int, float]:
    deltas = {leaf_id: 0.0 for leaf_id in leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        deltas[face.left_leaf_id] -= face.face_flux
        deltas[face.right_leaf_id] += face.face_flux
    return deltas


def limit_face_fluxes_for_qe(
    leaves: dict[int, Leaf],
    faces: list[Face],
    config: VoxelV8Config,
) -> tuple[list[Face], dict[str, float]]:
    outflow_transfer = {leaf_id: 0.0 for leaf_id in leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None or abs(face.face_flux) <= EPS:
            continue
        transfer = config.dt * abs(float(face.face_flux))
        if face.face_flux > 0.0:
            outflow_transfer[face.left_leaf_id] += transfer
        else:
            outflow_transfer[int(face.right_leaf_id)] += transfer

    scales: dict[int, float] = {}
    max_outflow_fraction = 0.0
    limited_leaf_count = 0
    for leaf_id, outflow in outflow_transfer.items():
        leaf_q = max(float(leaves[leaf_id].q_e), 0.0)
        fraction = outflow / max(leaf_q, EPS)
        max_outflow_fraction = max(max_outflow_fraction, fraction)
        if outflow > leaf_q + 1.0e-14:
            scales[leaf_id] = leaf_q / max(outflow, EPS)
            limited_leaf_count += 1
        else:
            scales[leaf_id] = 1.0

    limited_faces: list[Face] = []
    limited_face_count = 0
    total_before = 0.0
    total_after = 0.0
    for face in faces:
        raw = float(face.face_flux)
        total_before += abs(raw)
        if face.boundary_type == "internal" and face.right_leaf_id is not None and abs(raw) > EPS:
            donor_id = face.left_leaf_id if raw > 0.0 else int(face.right_leaf_id)
            scale = float(np.clip(scales.get(donor_id, 1.0), 0.0, 1.0))
            if scale < 1.0 - 1.0e-12:
                limited_face_count += 1
            raw *= scale
        total_after += abs(raw)
        limited_faces.append(replace(face, face_flux=raw))

    stats = {
        "max_outflow_fraction": float(max_outflow_fraction),
        "limited_leaf_count": float(limited_leaf_count),
        "limited_face_count": float(limited_face_count),
        "total_flux_before_limiting": float(total_before),
        "total_flux_after_limiting": float(total_after),
        "flux_limited_fraction": float(max(0.0, 1.0 - total_after / max(total_before, EPS))),
        "dt_cfl_suggested": float(config.dt / max(max_outflow_fraction, 1.0)) if math.isfinite(max_outflow_fraction) else 0.0,
    }
    return limited_faces, stats


def apply_mass_closure_to_faces(
    leaves: dict[int, Leaf],
    faces: list[Face],
    config: VoxelV8Config,
) -> tuple[list[Face], dict[str, float]]:
    if resolve_mass_closure(config) == "qe_conservative":
        return limit_face_fluxes_for_qe(leaves, faces, config)
    return faces, zero_flux_limiter_stats()


def compute_closed_face_fluxes(
    leaves: dict[int, Leaf],
    faces: list[Face],
    config: VoxelV8Config,
) -> tuple[list[Face], dict[str, float]]:
    raw_faces = compute_face_fluxes(leaves, faces, config)
    return apply_mass_closure_to_faces(leaves, raw_faces, config)


def set_state_faces_from_transport(state: VoxelV8State, config: VoxelV8Config) -> None:
    state.faces, state.flux_limiter_stats = compute_closed_face_fluxes(state.leaves, state.faces, config)


def _apply_projection_if_requested(
    leaves: dict[int, Leaf],
    config: VoxelV8Config,
    target_metric_mass: float | None,
) -> dict[int, Leaf]:
    closure = resolve_mass_closure(config)
    if closure in {"none_diagnostic", "qe_conservative"}:
        return leaves
    if closure == "metric_mass_projection":
        if target_metric_mass is None:
            return leaves
        return project_to_metric_mass(leaves, target_metric_mass)
    raise ValueError(f"unsupported mass_closure {closure!r}")


def _step_state_v22_core(state: VoxelV8State, config: VoxelV8Config) -> VoxelV8State:
    if resolve_mass_closure(config) == "qe_conservative":
        return _step_state_v22_core_qe_conservative(state, config)

    faces1 = compute_face_fluxes(state.leaves, state.faces, config)
    deltas1 = face_flux_deltas(state.leaves, faces1)
    tilde_leaves = {
        leaf_id: replace(leaf, q_e=max(leaf.q_e + config.dt * deltas1[leaf_id], 0.0))
        for leaf_id, leaf in state.leaves.items()
    }
    tilde_faces = build_face_table(tilde_leaves, config, split_barrier_pairs=state.split_barrier_pairs)
    update_field_differentials(tilde_leaves, tilde_faces)
    faces2 = compute_face_fluxes(tilde_leaves, tilde_faces, config)
    deltas2 = face_flux_deltas(tilde_leaves, faces2)
    new_leaves = {
        leaf_id: replace(
            state.leaves[leaf_id],
            q_e=max(state.leaves[leaf_id].q_e + 0.5 * config.dt * (deltas1[leaf_id] + deltas2[leaf_id]), 0.0),
        )
        for leaf_id in state.leaves
    }
    new_leaves = _apply_projection_if_requested(new_leaves, config, state.target_metric_mass)
    next_state = VoxelV8State(
        leaves=new_leaves,
        faces=build_face_table(new_leaves, config, split_barrier_pairs=state.split_barrier_pairs),
        next_leaf_id=state.next_leaf_id,
        step=state.step + 1,
        initial_q_e_total=state.initial_q_e_total,
        target_metric_mass=state.target_metric_mass,
        refinement_events=list(state.refinement_events or []),
        split_events=list(state.split_events or []),
        split_barrier_pairs=set(state.split_barrier_pairs or set()),
        flux_limiter_stats=zero_flux_limiter_stats(),
    )
    update_field_differentials(next_state.leaves, next_state.faces)
    next_state.faces = compute_face_fluxes(next_state.leaves, next_state.faces, config)
    update_readback_from_flux(next_state.leaves, next_state.faces, config)
    update_geometry(next_state.leaves, next_state.faces, config)
    next_state.leaves = _apply_projection_if_requested(next_state.leaves, config, state.target_metric_mass)
    next_state.faces = build_face_table(next_state.leaves, config, split_barrier_pairs=next_state.split_barrier_pairs)
    update_field_differentials(next_state.leaves, next_state.faces)
    next_state.faces = compute_face_fluxes(next_state.leaves, next_state.faces, config)
    apply_refinement_policy(next_state, config)
    apply_split_policy(next_state, config)
    next_state.leaves = _apply_projection_if_requested(next_state.leaves, config, state.target_metric_mass)
    next_state.faces = build_face_table(next_state.leaves, config, split_barrier_pairs=next_state.split_barrier_pairs)
    update_field_differentials(next_state.leaves, next_state.faces)
    next_state.faces = compute_face_fluxes(next_state.leaves, next_state.faces, config)
    return next_state


def _combine_rk2_faces(faces1: list[Face], faces2: list[Face]) -> list[Face]:
    if len(faces1) != len(faces2):
        raise RuntimeError("v7 RK2 face topology changed inside a v22_core transport stage")
    combined: list[Face] = []
    for a, b in zip(faces1, faces2):
        if (
            a.left_leaf_id != b.left_leaf_id
            or a.right_leaf_id != b.right_leaf_id
            or a.axis != b.axis
            or a.boundary_type != b.boundary_type
            or a.topology_state != b.topology_state
        ):
            raise RuntimeError("v7 RK2 face ordering mismatch inside a v22_core transport stage")
        combined.append(
            replace(
                a,
                face_flux=0.5 * (float(a.face_flux) + float(b.face_flux)),
                base_face_flux=0.5 * (float(a.base_face_flux) + float(b.base_face_flux)),
                topology_tension=0.5 * (float(a.topology_tension) + float(b.topology_tension)),
                topology_permeability=0.5 * (float(a.topology_permeability) + float(b.topology_permeability)),
            )
        )
    return combined


def _replace_leaves_from_deltas(
    leaves: dict[int, Leaf],
    deltas: dict[int, float],
    config: VoxelV8Config,
) -> dict[int, Leaf]:
    updated: dict[int, Leaf] = {}
    for leaf_id, leaf in leaves.items():
        q_e = leaf.q_e + config.dt * deltas[leaf_id]
        if q_e < -1.0e-9:
            raise FloatingPointError(
                f"qe_conservative update produced negative Q_E for leaf {leaf_id}: {q_e:.6e}"
            )
        updated[leaf_id] = replace(leaf, q_e=0.0 if q_e < 0.0 else q_e)
    return updated


def _step_state_v22_core_qe_conservative(state: VoxelV8State, config: VoxelV8Config) -> VoxelV8State:
    faces1_raw = compute_face_fluxes(state.leaves, state.faces, config)
    faces1, _stats1 = limit_face_fluxes_for_qe(state.leaves, faces1_raw, config)
    deltas1 = face_flux_deltas(state.leaves, faces1)
    tilde_leaves = _replace_leaves_from_deltas(state.leaves, deltas1, config)
    tilde_faces = build_face_table(tilde_leaves, config, split_barrier_pairs=state.split_barrier_pairs)
    update_field_differentials(tilde_leaves, tilde_faces)
    faces2_raw = compute_face_fluxes(tilde_leaves, tilde_faces, config)
    combined_raw = _combine_rk2_faces(faces1, faces2_raw)
    combined_faces, update_stats = limit_face_fluxes_for_qe(state.leaves, combined_raw, config)
    deltas = face_flux_deltas(state.leaves, combined_faces)
    new_leaves = _replace_leaves_from_deltas(state.leaves, deltas, config)
    next_state = VoxelV8State(
        leaves=new_leaves,
        faces=build_face_table(new_leaves, config, split_barrier_pairs=state.split_barrier_pairs),
        next_leaf_id=state.next_leaf_id,
        step=state.step + 1,
        initial_q_e_total=state.initial_q_e_total,
        target_metric_mass=state.target_metric_mass,
        refinement_events=list(state.refinement_events or []),
        split_events=list(state.split_events or []),
        split_barrier_pairs=set(state.split_barrier_pairs or set()),
        flux_limiter_stats=update_stats,
    )
    update_field_differentials(next_state.leaves, next_state.faces)
    set_state_faces_from_transport(next_state, config)
    update_readback_from_flux(next_state.leaves, next_state.faces, config)
    update_geometry(next_state.leaves, next_state.faces, config)
    set_state_faces_from_transport(next_state, config)
    apply_refinement_policy(next_state, config)
    apply_split_policy(next_state, config)
    next_state.faces = build_face_table(next_state.leaves, config, split_barrier_pairs=next_state.split_barrier_pairs)
    update_field_differentials(next_state.leaves, next_state.faces)
    set_state_faces_from_transport(next_state, config)
    return next_state


def step_state(state: VoxelV8State, config: VoxelV8Config) -> VoxelV8State:
    if config.source_mode != "closed":
        raise ValueError("simulation-voxel-v8 only supports source_mode='closed'")
    if config.transport_mode == "v22_core":
        return _step_state_v22_core(state, config)
    faces = compute_face_fluxes(state.leaves, state.faces, config)
    deltas = {leaf_id: 0.0 for leaf_id in state.leaves}
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        transfer = config.dt * face.face_flux
        deltas[face.left_leaf_id] -= transfer
        deltas[face.right_leaf_id] += transfer

    new_leaves = {
        leaf_id: replace(leaf, q_e=leaf.q_e + deltas[leaf_id])
        for leaf_id, leaf in state.leaves.items()
    }
    min_q = min(leaf.q_e for leaf in new_leaves.values())
    if min_q < -1.0e-10:
        raise FloatingPointError(f"negative Q_E encountered ({min_q:.6e}); reduce dt or diffusivity")
    for leaf_id, leaf in list(new_leaves.items()):
        if leaf.q_e < 0.0:
            new_leaves[leaf_id] = replace(leaf, q_e=0.0)

    next_state = VoxelV8State(
        leaves=new_leaves,
        faces=build_face_table(new_leaves, config, split_barrier_pairs=state.split_barrier_pairs),
        next_leaf_id=state.next_leaf_id,
        step=state.step + 1,
        initial_q_e_total=state.initial_q_e_total,
        target_metric_mass=state.target_metric_mass,
        refinement_events=list(state.refinement_events or []),
        split_events=list(state.split_events or []),
        split_barrier_pairs=set(state.split_barrier_pairs or set()),
        flux_limiter_stats=zero_flux_limiter_stats(),
    )
    update_geometry(next_state.leaves, next_state.faces, config)
    set_state_faces_from_transport(next_state, config)
    update_readback_from_flux(next_state.leaves, next_state.faces, config)
    update_geometry(next_state.leaves, next_state.faces, config)
    set_state_faces_from_transport(next_state, config)
    apply_refinement_policy(next_state, config)
    apply_split_policy(next_state, config)
    return next_state


def active_support_ids(state: VoxelV8State) -> set[int]:
    densities = np.asarray([leaf.c for leaf in state.leaves.values()], dtype=np.float64)
    threshold = max(float(np.quantile(densities, 0.65)), float(np.mean(densities)))
    return {leaf_id for leaf_id, leaf in state.leaves.items() if leaf.c >= threshold}


def connected_components(state: VoxelV8State) -> list[list[int]]:
    active = active_support_ids(state)
    adjacency: dict[int, set[int]] = {leaf_id: set() for leaf_id in active}
    for face in state.faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        if face.left_leaf_id in active and face.right_leaf_id in active:
            adjacency[face.left_leaf_id].add(face.right_leaf_id)
            adjacency[face.right_leaf_id].add(face.left_leaf_id)
    seen: set[int] = set()
    components: list[list[int]] = []
    for leaf_id in sorted(active):
        if leaf_id in seen:
            continue
        stack = [leaf_id]
        comp: list[int] = []
        seen.add(leaf_id)
        while stack:
            cur = stack.pop()
            comp.append(cur)
            for nxt in sorted(adjacency[cur]):
                if nxt not in seen:
                    seen.add(nxt)
                    stack.append(nxt)
        components.append(sorted(comp))
    return components


def summarize_state(state: VoxelV8State, config: VoxelV8Config, initial_mass: float) -> dict[str, Any]:
    q_total = total_q_e(state.leaves)
    c_values = np.asarray([leaf.c for leaf in state.leaves.values()], dtype=np.float64)
    q_values = np.asarray([leaf.q_e for leaf in state.leaves.values()], dtype=np.float64)
    levels = np.asarray([leaf.level for leaf in state.leaves.values()], dtype=np.int64)
    metric_mass_total = metric_mass(state.leaves)
    target_metric_mass = state.target_metric_mass if state.target_metric_mass is not None else metric_mass_total
    q_g_total = metric_mass_total
    limiter_stats = state.flux_limiter_stats or zero_flux_limiter_stats()
    internal_faces = [face for face in state.faces if face.boundary_type == "internal"]
    top_k = max(1, int(math.ceil(0.01 * len(q_values))))
    flux_authority = face_flux_authority_by_leaf(state.leaves, state.faces)
    refined_child_ids = {
        child_id
        for event in (state.refinement_events or [])
        for child_id in event.child_leaf_ids
        if child_id in state.leaves
    }
    refined_child_flux_authority = float(sum(flux_authority.get(child_id, 0.0) for child_id in refined_child_ids))
    components = connected_components(state)
    rb_norms = np.asarray(
        [math.sqrt(leaf.rb_x * leaf.rb_x + leaf.rb_y * leaf.rb_y) for leaf in state.leaves.values()],
        dtype=np.float64,
    )
    hessian_norms = np.asarray(
        [
            math.sqrt(
                leaf.hessian_xx * leaf.hessian_xx
                + 2.0 * leaf.hessian_xy * leaf.hessian_xy
                + leaf.hessian_yy * leaf.hessian_yy
            )
            for leaf in state.leaves.values()
        ],
        dtype=np.float64,
    )
    spark_scores = np.asarray([leaf.spark_score for leaf in state.leaves.values()], dtype=np.float64)
    split_pressures = np.asarray([leaf.split_pressure for leaf in state.leaves.values()], dtype=np.float64)
    det_k_raw_values = np.asarray([leaf.det_k_raw for leaf in state.leaves.values()], dtype=np.float64)
    det_k_values = np.asarray([leaf.operator_det_k for leaf in state.leaves.values()], dtype=np.float64)
    rb_trace_values = np.asarray([leaf.rb_term_xx + leaf.rb_term_yy for leaf in state.leaves.values()], dtype=np.float64)
    topo_tensor_norms = np.asarray(
        [
            math.sqrt(
                leaf.topo_tensor_xx * leaf.topo_tensor_xx
                + 2.0 * leaf.topo_tensor_xy * leaf.topo_tensor_xy
                + leaf.topo_tensor_yy * leaf.topo_tensor_yy
            )
            for leaf in state.leaves.values()
        ],
        dtype=np.float64,
    )
    topo_tensor_trace_values = np.asarray(
        [leaf.topo_tensor_xx + leaf.topo_tensor_yy for leaf in state.leaves.values()],
        dtype=np.float64,
    )
    spark_threshold = float(np.quantile(spark_scores, config.spark_quantile)) if spark_scores.size else 0.0
    split_threshold = float(np.quantile(split_pressures, config.split_pressure_quantile)) if split_pressures.size else 0.0
    spark_candidate_count = int(np.sum(spark_scores >= spark_threshold)) if spark_scores.size and np.max(spark_scores) > EPS else 0
    split_pressure_candidate_count = (
        int(np.sum(split_pressures >= split_threshold)) if split_pressures.size and np.max(split_pressures) > EPS else 0
    )
    split_events = list(state.split_events or [])
    split_barrier_face_count = sum(
        1 for face in state.faces if face.boundary_type == "split_barrier" and face.right_leaf_id is not None
    )
    topology_faces = [
        face
        for face in state.faces
        if face.right_leaf_id is not None and face.topology_state in {"split_boundary", "owner_boundary", "coarse_fine"}
    ]
    topology_split_boundary_faces = [face for face in topology_faces if face.topology_state == "split_boundary"]
    topology_owner_boundary_faces = [face for face in topology_faces if face.topology_state == "owner_boundary"]
    topology_coarse_fine_faces = [face for face in topology_faces if face.topology_state == "coarse_fine"]
    topology_boundary_faces = topology_split_boundary_faces + topology_owner_boundary_faces
    topology_actual_flux_l1 = float(sum(abs(face.face_flux) for face in topology_faces))
    topology_base_flux_l1 = float(sum(abs(face.base_face_flux) for face in topology_faces))
    topology_tension_l1 = float(sum(abs(face.topology_tension) for face in topology_faces))
    topology_boundary_actual_flux_l1 = float(sum(abs(face.face_flux) for face in topology_boundary_faces))
    topology_boundary_base_flux_l1 = float(sum(abs(face.base_face_flux) for face in topology_boundary_faces))
    topology_boundary_tension_l1 = float(sum(abs(face.topology_tension) for face in topology_boundary_faces))
    topology_readback_tension_signal_l1 = (
        abs(float(config.topology_readback_tension_weight)) * topology_boundary_tension_l1
        if topology_readback_enabled(config)
        else 0.0
    )
    topology_permeabilities = np.asarray([face.topology_permeability for face in topology_faces], dtype=np.float64)
    split_owner_boundary_barrier_face_count = 0
    for face in state.faces:
        if face.boundary_type != "split_barrier" or face.right_leaf_id is None:
            continue
        left_owner = state.leaves[face.left_leaf_id].split_owner
        right_owner = state.leaves[int(face.right_leaf_id)].split_owner
        if left_owner != "none" and right_owner != "none" and left_owner != right_owner:
            split_owner_boundary_barrier_face_count += 1
    split_owned_leaf_count = sum(1 for leaf in state.leaves.values() if leaf.split_owner != "none")
    if split_events:
        last_split = split_events[-1]
        split_daughter_q_min = min(last_split.daughter_a_q_e, last_split.daughter_b_q_e)
        split_daughter_q_max = max(last_split.daughter_a_q_e, last_split.daughter_b_q_e)
        split_daughter_q_balance = split_daughter_q_min / max(split_daughter_q_max, EPS)
    else:
        split_daughter_q_balance = 0.0
    level_keys = sorted({int(leaf.level) for leaf in state.leaves.values()})
    leaf_count_by_level = {str(level): 0 for level in level_keys}
    area_by_level = {str(level): 0.0 for level in level_keys}
    q_e_by_level = {str(level): 0.0 for level in level_keys}
    metric_mass_by_level = {str(level): 0.0 for level in level_keys}
    flux_by_level = {str(level): 0.0 for level in level_keys}
    for leaf in state.leaves.values():
        key = str(int(leaf.level))
        leaf_count_by_level[key] += 1
        area_by_level[key] += float(leaf.area)
        q_e_by_level[key] += float(leaf.q_e)
        metric_mass_by_level[key] += float(leaf.c * leaf.area * math.sqrt(_metric_det(leaf)))
        flux_by_level[key] += float(flux_authority.get(leaf.leaf_id, 0.0))
    split_coupling_stats = state.split_coupling_stats or zero_split_coupling_stats()
    return {
        "schema_id": "simulation_voxel_v8_telemetry_row",
        "step": state.step,
        "q_e_total": q_total,
        "q_e_initial": initial_mass,
        "q_e_rel_error": abs(q_total - initial_mass) / max(abs(initial_mass), EPS),
        "metric_mass_total": metric_mass_total,
        "metric_mass_initial": target_metric_mass,
        "metric_mass_rel_error": abs(metric_mass_total - target_metric_mass) / max(abs(target_metric_mass), EPS),
        "q_g_diagnostic_total": q_g_total,
        "leaf_count_by_level": leaf_count_by_level,
        "area_by_level": area_by_level,
        "q_e_by_level": q_e_by_level,
        "metric_mass_by_level": metric_mass_by_level,
        "flux_by_level": flux_by_level,
        "leaf_count": len(state.leaves),
        "face_count": len(state.faces),
        "internal_face_count": len(internal_faces),
        "max_level": int(np.max(levels, initial=0)),
        "c_min": float(np.min(c_values)),
        "c_mean": float(np.mean(c_values)),
        "c_max": float(np.max(c_values)),
        "top_1pct_q_e_fraction": float(np.sum(np.sort(q_values)[-top_k:]) / max(q_total, EPS)),
        "face_flux_l1": float(sum(abs(face.face_flux) for face in internal_faces)),
        "face_flux_max_abs": float(max((abs(face.face_flux) for face in internal_faces), default=0.0)),
        "face_antisymmetry_error": face_antisymmetry_error(state.faces),
        "hessian_norm_mean": float(np.mean(hessian_norms)) if hessian_norms.size else 0.0,
        "hessian_norm_p95": float(np.quantile(hessian_norms, 0.95)) if hessian_norms.size else 0.0,
        "rb_vector_norm_mean": float(np.mean(rb_norms)) if rb_norms.size else 0.0,
        "rb_vector_norm_p95": float(np.quantile(rb_norms, 0.95)) if rb_norms.size else 0.0,
        "rb_term_trace_mean": float(np.mean(rb_trace_values)) if rb_trace_values.size else 0.0,
        "rb_term_trace_p95": float(np.quantile(rb_trace_values, 0.95)) if rb_trace_values.size else 0.0,
        "topology_tensor_norm_mean": float(np.mean(topo_tensor_norms)) if topo_tensor_norms.size else 0.0,
        "topology_tensor_norm_p95": float(np.quantile(topo_tensor_norms, 0.95)) if topo_tensor_norms.size else 0.0,
        "topology_tensor_norm_max": float(np.max(topo_tensor_norms)) if topo_tensor_norms.size else 0.0,
        "topology_tensor_trace_mean": float(np.mean(topo_tensor_trace_values)) if topo_tensor_trace_values.size else 0.0,
        "topology_tensor_trace_p95": float(np.quantile(topo_tensor_trace_values, 0.95)) if topo_tensor_trace_values.size else 0.0,
        "topology_tensor_trace_max": float(np.max(topo_tensor_trace_values)) if topo_tensor_trace_values.size else 0.0,
        "det_k_raw_mean": float(np.mean(det_k_raw_values)) if det_k_raw_values.size else 0.0,
        "det_k_raw_min": float(np.min(det_k_raw_values)) if det_k_raw_values.size else 0.0,
        "det_k_raw_negative_fraction": float(np.mean(det_k_raw_values < 0.0)) if det_k_raw_values.size else 0.0,
        "operator_det_k_mean": float(np.mean(det_k_values)) if det_k_values.size else 0.0,
        "operator_det_k_min": float(np.min(det_k_values)) if det_k_values.size else 0.0,
        "spark_score_mean": float(np.mean(spark_scores)) if spark_scores.size else 0.0,
        "spark_score_max": float(np.max(spark_scores)) if spark_scores.size else 0.0,
        "spark_threshold": spark_threshold,
        "spark_candidate_count": spark_candidate_count,
        "split_pressure_mean": float(np.mean(split_pressures)) if split_pressures.size else 0.0,
        "split_pressure_max": float(np.max(split_pressures)) if split_pressures.size else 0.0,
        "split_pressure_threshold": split_threshold,
        "split_pressure_candidate_count": split_pressure_candidate_count,
        "split_mode": config.split_mode,
        "split_event_count": len(split_events),
        "split_barrier_face_count": split_barrier_face_count,
        "split_owner_boundary_barrier_face_count": split_owner_boundary_barrier_face_count,
        "split_owned_leaf_count": split_owned_leaf_count,
        "split_daughter_q_balance": float(split_daughter_q_balance),
        "split_coupling_mode": config.split_coupling_mode,
        "split_coupling_active": bool(split_coupling_stats.get("active", False)),
        "split_coupling_refined_leaf_count": int(split_coupling_stats.get("refined_leaf_count", 0)),
        "split_coupling_refined_by_owner": split_coupling_stats.get("refined_by_owner", {}),
        "split_coupling_owner_count": int(split_coupling_stats.get("owner_count", 0)),
        "split_coupling_background_refined_count": int(split_coupling_stats.get("background_refined_count", 0)),
        "split_coupling_reason": str(split_coupling_stats.get("reason", "")),
        "topology_coupling_mode": config.topology_coupling_mode,
        "topology_face_count": len(topology_faces),
        "topology_split_boundary_face_count": len(topology_split_boundary_faces),
        "topology_owner_boundary_face_count": len(topology_owner_boundary_faces),
        "topology_coarse_fine_face_count": len(topology_coarse_fine_faces),
        "topology_actual_flux_l1": topology_actual_flux_l1,
        "topology_base_flux_l1": topology_base_flux_l1,
        "topology_tension_l1": topology_tension_l1,
        "topology_boundary_actual_flux_l1": topology_boundary_actual_flux_l1,
        "topology_boundary_base_flux_l1": topology_boundary_base_flux_l1,
        "topology_boundary_tension_l1": topology_boundary_tension_l1,
        "topology_tension_max_abs": float(max((abs(face.topology_tension) for face in topology_faces), default=0.0)),
        "topology_permeability_min": float(np.min(topology_permeabilities)) if topology_permeabilities.size else 1.0,
        "topology_permeability_mean": float(np.mean(topology_permeabilities)) if topology_permeabilities.size else 1.0,
        "topology_readback_mode": config.topology_readback_mode,
        "topology_readback_tension_weight": float(config.topology_readback_tension_weight),
        "topology_readback_tension_signal_l1": topology_readback_tension_signal_l1,
        "topology_metric_mode": config.topology_metric_mode,
        "topology_metric_tensor_weight": float(config.topology_metric_tensor_weight),
        "refinement_mode": config.refinement_mode,
        "refinement_event_count": len(state.refinement_events or []),
        "refinement_q_e_conservation_error_max": float(
            max((event.q_e_conservation_error for event in (state.refinement_events or [])), default=0.0)
        ),
        "refined_child_active_leaf_count": len(refined_child_ids),
        "refined_child_flux_authority_total": refined_child_flux_authority,
        "omega_h_component_count": len(components),
        "omega_h_active_leaf_count": sum(len(comp) for comp in components),
        "source_mode": config.source_mode,
        "metric_lag_mode": config.metric_lag_mode,
        "transport_mode": config.transport_mode,
        "boundary_mode": config.boundary_mode,
        "mass_closure": resolve_mass_closure(config),
        "projection_mode": closure_projection_label(config),
        "max_outflow_fraction": float(limiter_stats["max_outflow_fraction"]),
        "limited_leaf_count": int(limiter_stats["limited_leaf_count"]),
        "limited_face_count": int(limiter_stats["limited_face_count"]),
        "total_flux_before_limiting": float(limiter_stats["total_flux_before_limiting"]),
        "total_flux_after_limiting": float(limiter_stats["total_flux_after_limiting"]),
        "flux_limited_fraction": float(limiter_stats["flux_limited_fraction"]),
        "dt_cfl_suggested": float(limiter_stats["dt_cfl_suggested"]),
    }


def serialize_state(state: VoxelV8State, config: VoxelV8Config, output_dir: Path, telemetry_rows: list[dict[str, Any]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    leaf_rows = []
    for leaf in sorted(state.leaves.values(), key=lambda item: item.leaf_id):
        row = asdict(leaf)
        row["area"] = leaf.area
        row["c"] = leaf.c
        row["center_x"] = leaf.center_x
        row["center_y"] = leaf.center_y
        leaf_rows.append(row)
    face_rows = [asdict(face) for face in state.faces]
    components = connected_components(state)

    with (output_dir / "leaf_table.jsonl").open("w", encoding="utf-8") as handle:
        for row in leaf_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    with (output_dir / "face_table.jsonl").open("w", encoding="utf-8") as handle:
        for row in face_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    with (output_dir / "refinement_events.jsonl").open("w", encoding="utf-8") as handle:
        for event in state.refinement_events or []:
            handle.write(json.dumps(asdict(event), sort_keys=True) + "\n")
    with (output_dir / "split_events.jsonl").open("w", encoding="utf-8") as handle:
        for event in state.split_events or []:
            handle.write(json.dumps(asdict(event), sort_keys=True) + "\n")
    with (output_dir / "telemetry.jsonl").open("w", encoding="utf-8") as handle:
        for row in telemetry_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    (output_dir / "omega_h_components.json").write_text(
        json.dumps({"schema_id": "simulation_voxel_v8_omega_h_components", "components": components}, indent=2)
        + "\n",
        encoding="utf-8",
    )

    leaf_ids = np.asarray([row["leaf_id"] for row in leaf_rows], dtype=np.int64)
    np.savez_compressed(
        output_dir / "state_final.npz",
        leaf_id=leaf_ids,
        parent_id=np.asarray([-1 if row["parent_id"] is None else row["parent_id"] for row in leaf_rows], dtype=np.int64),
        level=np.asarray([row["level"] for row in leaf_rows], dtype=np.int64),
        x0=np.asarray([row["x0"] for row in leaf_rows], dtype=np.float64),
        y0=np.asarray([row["y0"] for row in leaf_rows], dtype=np.float64),
        dx=np.asarray([row["dx"] for row in leaf_rows], dtype=np.float64),
        dy=np.asarray([row["dy"] for row in leaf_rows], dtype=np.float64),
        q_e=np.asarray([row["q_e"] for row in leaf_rows], dtype=np.float64),
        c=np.asarray([row["c"] for row in leaf_rows], dtype=np.float64),
        grad_x=np.asarray([row["grad_x"] for row in leaf_rows], dtype=np.float64),
        grad_y=np.asarray([row["grad_y"] for row in leaf_rows], dtype=np.float64),
        hessian_xx=np.asarray([row["hessian_xx"] for row in leaf_rows], dtype=np.float64),
        hessian_xy=np.asarray([row["hessian_xy"] for row in leaf_rows], dtype=np.float64),
        hessian_yy=np.asarray([row["hessian_yy"] for row in leaf_rows], dtype=np.float64),
        laplacian=np.asarray([row["laplacian"] for row in leaf_rows], dtype=np.float64),
        rb_x=np.asarray([row["rb_x"] for row in leaf_rows], dtype=np.float64),
        rb_y=np.asarray([row["rb_y"] for row in leaf_rows], dtype=np.float64),
        rb_term_xx=np.asarray([row["rb_term_xx"] for row in leaf_rows], dtype=np.float64),
        rb_term_xy=np.asarray([row["rb_term_xy"] for row in leaf_rows], dtype=np.float64),
        rb_term_yy=np.asarray([row["rb_term_yy"] for row in leaf_rows], dtype=np.float64),
        phi=np.asarray([row["phi"] for row in leaf_rows], dtype=np.float64),
        v_x=np.asarray([row["v_x"] for row in leaf_rows], dtype=np.float64),
        v_y=np.asarray([row["v_y"] for row in leaf_rows], dtype=np.float64),
        j_x=np.asarray([row["j_x"] for row in leaf_rows], dtype=np.float64),
        j_y=np.asarray([row["j_y"] for row in leaf_rows], dtype=np.float64),
        k_raw_xx=np.asarray([row["k_raw_xx"] for row in leaf_rows], dtype=np.float64),
        k_raw_xy=np.asarray([row["k_raw_xy"] for row in leaf_rows], dtype=np.float64),
        k_raw_yy=np.asarray([row["k_raw_yy"] for row in leaf_rows], dtype=np.float64),
        topo_tensor_xx=np.asarray([row["topo_tensor_xx"] for row in leaf_rows], dtype=np.float64),
        topo_tensor_xy=np.asarray([row["topo_tensor_xy"] for row in leaf_rows], dtype=np.float64),
        topo_tensor_yy=np.asarray([row["topo_tensor_yy"] for row in leaf_rows], dtype=np.float64),
        g_xx=np.asarray([row["g_xx"] for row in leaf_rows], dtype=np.float64),
        g_xy=np.asarray([row["g_xy"] for row in leaf_rows], dtype=np.float64),
        g_yy=np.asarray([row["g_yy"] for row in leaf_rows], dtype=np.float64),
        spark_score=np.asarray([row["spark_score"] for row in leaf_rows], dtype=np.float64),
        split_pressure=np.asarray([row["split_pressure"] for row in leaf_rows], dtype=np.float64),
        metric_mobility=np.asarray([row["metric_mobility"] for row in leaf_rows], dtype=np.float64),
        metric_volume=np.asarray([row["metric_volume"] for row in leaf_rows], dtype=np.float64),
        split_owner=np.asarray([row["split_owner"] for row in leaf_rows]),
    )

    metadata = {
        "schema_id": SCHEMA_ID,
        "simulator_lineage": "simulation-voxel-v8",
        "claim_boundary": "cpu_reference_active_leaf_quadtree_topology_coupled_transport_probe_not_cuda_not_v22_equivalence",
        "config": asdict(config),
        "config_hash_sha256": _stable_hash(asdict(config)),
        "topology": {
            "kind": "active_leaf_2d_quadtree",
            "face_table_builder": "indexed_edge_interval_sweep_v1",
            "leaf_count": len(state.leaves),
            "face_count": len(state.faces),
            "refinement_event_count": len(state.refinement_events or []),
            "split_event_count": len(state.split_events or []),
            "split_barrier_face_count": sum(
                1 for face in state.faces if face.boundary_type == "split_barrier" and face.right_leaf_id is not None
            ),
            "omega_h_component_count": len(components),
        },
        "theory_alignment_contract": {
            "primitive": "Q_E_mass_per_active_leaf",
            "derived_density": "C = Q_E / leaf_area",
            "curvature": "adaptive_leaf_gradient_hessian_laplacian_diagnostics",
            "operator": (
                "transport_mode=diffusion uses v3 diagnostic curvature K; "
                "transport_mode=v22_core uses K_raw=lam*C*g+xi*grad_outer+zeta*J_outer"
            ),
            "topology_metric": (
                "default_off; tension_tensor_v1 adds a boundary-normal tensor from topology tension into K_raw "
                "through topology_metric_tensor_weight"
            ),
            "metric": "regularized_inverse_of_K_raw_with_metric_blend_in_v22_core_mode",
            "readback": "lagged_face_flux_vector_memory_generates_rb_term",
            "topology_readback": (
                "default_off; tension_v1 adds topology boundary tension as an extra readback signal "
                "without changing Q_E or face update conservation"
            ),
            "events": "spark_score_split_pressure_and_policy_gated_split_execution",
            "transport": (
                "diffusion_or_v22_core_phi_grad_C_weighted_guarded_face_flux_applied_antisymmetrically"
            ),
            "topology_coupling": (
                "default_off_preserves_v7_hard_split_barrier; permeability_v1 stores topology_state separately "
                "from transport boundary type and applies conservative face-local permeability to topology faces"
            ),
            "topology_tension": "base_face_flux_minus_actual_face_flux_on_topology_faces",
            "boundary_mode": config.boundary_mode,
            "mass_closure": resolve_mass_closure(config),
            "projection_mode": closure_projection_label(config),
            "qe_conservative_transport": (
                "face_flux_limited_before_update_to_prevent_any_leaf_exporting_more_Q_E_than_available"
            ),
            "split_execution": "existing_leaf_ownership_partition_plus_cross_daughter_face_barriers",
            "split_mass": "Q_E_not_moved_or_copied; daughter masses are sums over assigned leaves",
            "split_coupling": (
                "default_off_preserves_v6_barrier_only; daughter_local_refinement_v1 makes split-owner "
                "boundaries persistent topology faces and allocates post-split refinement inside daughter contexts"
            ),
            "q_g_status": "diagnostic_only",
            "metric_lag_mode": config.metric_lag_mode,
        },
        "step9a_gate_relevance": {
            "active_leaves_transport": True,
            "coarse_fine_faces_present": any(
                face.boundary_type == "internal"
                and face.right_leaf_id is not None
                and state.leaves[face.left_leaf_id].level != state.leaves[face.right_leaf_id].level
                for face in state.faces
            ),
            "omega_h_serialized": True,
            "hessian_fields_serialized": True,
            "readback_term_serialized": True,
            "operator_tensor_serialized": True,
            "v22_core_transport_mode_available": True,
            "boundary_parity_mode_available": config.boundary_mode in {"closed", "periodic"},
            "metric_mass_diagnostics_serialized": True,
            "qe_flux_limiter_telemetry_serialized": True,
            "level_depth_telemetry_serialized": True,
            "spark_split_pressure_serialized": True,
            "split_execution": config.split_mode == "execute",
            "split_coupling_telemetry_serialized": True,
            "split_owner_boundary_barriers_available": split_coupling_enabled(config),
            "topology_coupling_telemetry_serialized": True,
            "topology_permeability_mode_available": topology_coupling_enabled(config),
            "topology_readback_telemetry_serialized": True,
            "topology_tension_readback_mode_available": topology_readback_enabled(config),
            "topology_metric_telemetry_serialized": True,
            "topology_tension_metric_mode_available": topology_metric_enabled(config),
            "scalable_face_table_builder": True,
            "uniform_512_face_table_intended": True,
        },
        "final_summary": telemetry_rows[-1] if telemetry_rows else None,
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run_simulation(config: VoxelV8Config, output_dir: Path | None = None) -> tuple[VoxelV8State, list[dict[str, Any]]]:
    state = initialize_state(config)
    initial_mass = total_q_e(state.leaves)
    rows = [summarize_state(state, config, initial_mass)]
    for _ in range(config.steps):
        state = step_state(state, config)
        if state.step % max(config.snapshot_interval, 1) == 0 or state.step == config.steps:
            rows.append(summarize_state(state, config, initial_mass))
    if output_dir is not None:
        serialize_state(state, config, output_dir, rows)
    return state, rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nx", type=int, default=32)
    parser.add_argument("--ny", type=int, default=32)
    parser.add_argument("--dx", type=float, default=1.0)
    parser.add_argument("--dy", type=float, default=1.0)
    parser.add_argument("--dt", type=float, default=0.05)
    parser.add_argument("--steps", type=int, default=20)
    parser.add_argument("--transport-mode", choices=("diffusion", "v22_core"), default="diffusion")
    parser.add_argument("--boundary-mode", choices=("closed", "periodic"), default="closed")
    parser.add_argument(
        "--mass-closure",
        choices=("qe_conservative", "metric_mass_projection", "none_diagnostic", "auto"),
        default="qe_conservative",
    )
    parser.add_argument("--projection-mode", choices=("off", "q_e", "metric_mass"), default="off")
    parser.add_argument("--diffusivity", type=float, default=0.05)
    parser.add_argument("--metric-strength", type=float, default=0.25)
    parser.add_argument("--metric-clip", type=float, default=4.0)
    parser.add_argument("--lam-pot", type=float, default=0.10)
    parser.add_argument("--kappa-grad", type=float, default=2.0)
    parser.add_argument("--core-mobility", type=float, default=0.20)
    parser.add_argument("--xi-grad", type=float, default=0.20)
    parser.add_argument("--zeta-flux", type=float, default=0.001)
    parser.add_argument("--metric-blend", type=float, default=0.0225)
    parser.add_argument("--v-guard-ref-quantile", type=float, default=0.95)
    parser.add_argument("--v-guard-ref-multiplier", type=float, default=1.25)
    parser.add_argument("--v-guard-radius-min", type=float, default=1.0e-6)
    parser.add_argument("--j-guard-radius-max", type=float, default=math.sqrt(2.0) * 10.0)
    parser.add_argument("--j-guard-radius-eps", type=float, default=1.0e-12)
    parser.add_argument("--grad-beta", type=float, default=0.40)
    parser.add_argument("--curvature-beta", type=float, default=0.20)
    parser.add_argument("--readback-beta", type=float, default=0.60)
    parser.add_argument("--readback-decay", type=float, default=0.80)
    parser.add_argument("--operator-iso-eps", type=float, default=1.0e-3)
    parser.add_argument("--operator-det-floor", type=float, default=1.0e-9)
    parser.add_argument("--spark-quantile", type=float, default=0.985)
    parser.add_argument("--split-pressure-quantile", type=float, default=0.99)
    parser.add_argument("--background", type=float, default=0.05)
    parser.add_argument("--amplitude", type=float, default=1.0)
    parser.add_argument("--sigma", type=float, default=8.0)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--init-mode", choices=("gaussian", "multi_gaussian", "random", "uniform", "field"), default="gaussian")
    parser.add_argument("--init-field", default=None)
    parser.add_argument("--init-field-key", default="C0")
    parser.add_argument("--source-mode", choices=("closed",), default="closed")
    parser.add_argument("--refinement-mode", choices=("off", "quadtree"), default="off")
    parser.add_argument(
        "--refinement-trigger",
        choices=(
            "density",
            "gradient",
            "density_gradient",
            "density_gradient_flux",
            "spark_pressure",
            "split_pressure",
            "density_gradient_flux_split",
        ),
        default="density_gradient",
    )
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.99)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=4)
    parser.add_argument("--refinement-max-level", type=int, default=1)
    parser.add_argument("--refinement-child-init", choices=("equal",), default="equal")
    parser.add_argument("--split-mode", choices=("off", "execute"), default="off")
    parser.add_argument("--split-start-step", type=int, default=20)
    parser.add_argument("--split-max-events", type=int, default=1)
    parser.add_argument("--split-support-quantile", type=float, default=0.85)
    parser.add_argument("--split-min-leaf-count", type=int, default=8)
    parser.add_argument("--split-freeze-refinement-after-execute", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--split-coupling-mode", choices=sorted(SPLIT_COUPLING_MODES), default="off")
    parser.add_argument("--split-coupling-owner-threshold-quantile", type=float, default=0.75)
    parser.add_argument("--split-coupling-background-events-per-step", type=int, default=0)
    parser.add_argument("--topology-coupling-mode", choices=sorted(TOPOLOGY_COUPLING_MODES), default="off")
    parser.add_argument("--topology-owner-boundary-permeability", type=float, default=0.25)
    parser.add_argument("--topology-split-boundary-permeability", type=float, default=0.25)
    parser.add_argument("--topology-coarse-fine-permeability", type=float, default=1.0)
    parser.add_argument("--topology-readback-mode", choices=sorted(TOPOLOGY_READBACK_MODES), default="off")
    parser.add_argument("--topology-readback-tension-weight", type=float, default=1.0)
    parser.add_argument("--topology-metric-mode", choices=sorted(TOPOLOGY_METRIC_MODES), default="off")
    parser.add_argument("--topology-metric-tensor-weight", type=float, default=1.0)
    parser.add_argument("--snapshot-interval", type=int, default=10)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--no-write", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = VoxelV8Config(
        nx=args.nx,
        ny=args.ny,
        dx=args.dx,
        dy=args.dy,
        dt=args.dt,
        steps=args.steps,
        transport_mode=args.transport_mode,
        boundary_mode=args.boundary_mode,
        mass_closure=args.mass_closure,
        projection_mode=args.projection_mode,
        diffusivity=args.diffusivity,
        metric_strength=args.metric_strength,
        metric_clip=args.metric_clip,
        lam_pot=args.lam_pot,
        kappa_grad=args.kappa_grad,
        core_mobility=args.core_mobility,
        xi_grad=args.xi_grad,
        zeta_flux=args.zeta_flux,
        metric_blend=args.metric_blend,
        v_guard_ref_quantile=args.v_guard_ref_quantile,
        v_guard_ref_multiplier=args.v_guard_ref_multiplier,
        v_guard_radius_min=args.v_guard_radius_min,
        j_guard_radius_max=args.j_guard_radius_max,
        j_guard_radius_eps=args.j_guard_radius_eps,
        grad_beta=args.grad_beta,
        curvature_beta=args.curvature_beta,
        readback_beta=args.readback_beta,
        readback_decay=args.readback_decay,
        operator_iso_eps=args.operator_iso_eps,
        operator_det_floor=args.operator_det_floor,
        spark_quantile=args.spark_quantile,
        split_pressure_quantile=args.split_pressure_quantile,
        background=args.background,
        amplitude=args.amplitude,
        sigma=args.sigma,
        seed=args.seed,
        init_mode=args.init_mode,
        init_field=args.init_field,
        init_field_key=args.init_field_key,
        source_mode=args.source_mode,
        refinement_mode=args.refinement_mode,
        refinement_trigger=args.refinement_trigger,
        refinement_threshold_quantile=args.refinement_threshold_quantile,
        refinement_max_events_per_step=args.refinement_max_events_per_step,
        refinement_max_level=args.refinement_max_level,
        refinement_child_init=args.refinement_child_init,
        split_mode=args.split_mode,
        split_start_step=args.split_start_step,
        split_max_events=args.split_max_events,
        split_support_quantile=args.split_support_quantile,
        split_min_leaf_count=args.split_min_leaf_count,
        split_freeze_refinement_after_execute=args.split_freeze_refinement_after_execute,
        split_coupling_mode=args.split_coupling_mode,
        split_coupling_owner_threshold_quantile=args.split_coupling_owner_threshold_quantile,
        split_coupling_background_events_per_step=args.split_coupling_background_events_per_step,
        topology_coupling_mode=args.topology_coupling_mode,
        topology_owner_boundary_permeability=args.topology_owner_boundary_permeability,
        topology_split_boundary_permeability=args.topology_split_boundary_permeability,
        topology_coarse_fine_permeability=args.topology_coarse_fine_permeability,
        topology_readback_mode=args.topology_readback_mode,
        topology_readback_tension_weight=args.topology_readback_tension_weight,
        topology_metric_mode=args.topology_metric_mode,
        topology_metric_tensor_weight=args.topology_metric_tensor_weight,
        snapshot_interval=args.snapshot_interval,
    )
    output_dir = None if args.no_write else args.output_dir
    _, rows = run_simulation(config, output_dir=output_dir)
    print(json.dumps({"schema_id": SCHEMA_ID, "output_dir": str(output_dir) if output_dir else None, "final": rows[-1]}, indent=2))


if __name__ == "__main__":
    main()
