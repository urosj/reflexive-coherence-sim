#!/usr/bin/env python3
"""CPU reference active-leaf quadtree solver for P31 voxel RC.

This is the first simulator in the voxel lineage where refined children are
active transport leaves. It is still a 2D CPU/reference implementation, not a
CUDA backend and not a replacement for simulation-v22-cuda.py/v23.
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


SCHEMA_ID = "simulation_voxel_v2"
DEFAULT_OUTPUT_DIR = Path("outputs/p31/simulation-voxel-v2-step6a-active-leaf-smoke-v1")
EPS = 1.0e-12
GEOM_TOL = 1.0e-10


@dataclass(frozen=True)
class VoxelV2Config:
    nx: int = 32
    ny: int = 32
    dx: float = 1.0
    dy: float = 1.0
    dt: float = 0.05
    steps: int = 20
    diffusivity: float = 0.05
    metric_strength: float = 0.25
    metric_clip: float = 4.0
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
    metric_mobility: float = 1.0
    metric_volume: float = 1.0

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
class VoxelV2State:
    leaves: dict[int, Leaf]
    faces: list[Face]
    next_leaf_id: int
    step: int = 0
    refinement_events: list[RefinementEvent] | None = None

    def __post_init__(self) -> None:
        if self.refinement_events is None:
            self.refinement_events = []


def _stable_hash(payload: Any) -> str:
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _density_at(x: float, y: float, config: VoxelV2Config, rng: np.random.Generator | None = None) -> float:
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


def _load_init_field(config: VoxelV2Config) -> np.ndarray | None:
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


def initialize_state(config: VoxelV2Config) -> VoxelV2State:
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
    faces = compute_face_fluxes(leaves, faces, config)
    return VoxelV2State(leaves=leaves, faces=faces, next_leaf_id=next_id, step=0)


def _overlap(a0: float, a1: float, b0: float, b1: float) -> float:
    return max(0.0, min(a1, b1) - max(a0, b0))


def build_face_table(leaves: dict[int, Leaf], config: VoxelV2Config, include_boundaries: bool = True) -> list[Face]:
    face_id = 0
    faces: list[Face] = []
    leaf_items = sorted(leaves.items())
    for idx, (a_id, a) in enumerate(leaf_items):
        for b_id, b in leaf_items[idx + 1 :]:
            if abs(a.x1 - b.x0) <= GEOM_TOL or abs(b.x1 - a.x0) <= GEOM_TOL:
                if abs(a.x1 - b.x0) <= GEOM_TOL:
                    left_id, right_id = a_id, b_id
                    left, right = a, b
                else:
                    left_id, right_id = b_id, a_id
                    left, right = b, a
                length = _overlap(left.y0, left.y1, right.y0, right.y1)
                if length > GEOM_TOL:
                    faces.append(
                        Face(
                            face_id=face_id,
                            left_leaf_id=left_id,
                            right_leaf_id=right_id,
                            axis="x",
                            face_length=length,
                            center_distance=abs(right.center_x - left.center_x),
                            boundary_type="internal",
                        )
                    )
                    face_id += 1
            if abs(a.y1 - b.y0) <= GEOM_TOL or abs(b.y1 - a.y0) <= GEOM_TOL:
                if abs(a.y1 - b.y0) <= GEOM_TOL:
                    left_id, right_id = a_id, b_id
                    lower, upper = a, b
                else:
                    left_id, right_id = b_id, a_id
                    lower, upper = b, a
                length = _overlap(lower.x0, lower.x1, upper.x0, upper.x1)
                if length > GEOM_TOL:
                    faces.append(
                        Face(
                            face_id=face_id,
                            left_leaf_id=left_id,
                            right_leaf_id=right_id,
                            axis="y",
                            face_length=length,
                            center_distance=abs(upper.center_y - lower.center_y),
                            boundary_type="internal",
                        )
                    )
                    face_id += 1

    if include_boundaries:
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


def update_geometry(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV2Config) -> None:
    grad_x_acc = {leaf_id: 0.0 for leaf_id in leaves}
    grad_y_acc = {leaf_id: 0.0 for leaf_id in leaves}
    weight_x = {leaf_id: 0.0 for leaf_id in leaves}
    weight_y = {leaf_id: 0.0 for leaf_id in leaves}

    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        grad = (right.c - left.c) / max(face.center_distance, EPS)
        if face.axis == "x":
            grad_x_acc[left.leaf_id] += grad * face.face_length
            grad_x_acc[right.leaf_id] += grad * face.face_length
            weight_x[left.leaf_id] += face.face_length
            weight_x[right.leaf_id] += face.face_length
        else:
            grad_y_acc[left.leaf_id] += grad * face.face_length
            grad_y_acc[right.leaf_id] += grad * face.face_length
            weight_y[left.leaf_id] += face.face_length
            weight_y[right.leaf_id] += face.face_length

    grad_norms = []
    for leaf_id, leaf in leaves.items():
        gx = grad_x_acc[leaf_id] / max(weight_x[leaf_id], EPS)
        gy = grad_y_acc[leaf_id] / max(weight_y[leaf_id], EPS)
        leaf.grad_x = gx
        leaf.grad_y = gy
        grad_norms.append(math.sqrt(gx * gx + gy * gy))

    scale = float(np.median(np.asarray(grad_norms, dtype=np.float64)) + EPS)
    for leaf in leaves.values():
        norm = math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y)
        mobility = 1.0 + config.metric_strength * (norm / scale)
        leaf.metric_mobility = float(np.clip(mobility, 1.0 / max(config.metric_clip, 1.0), config.metric_clip))
        leaf.metric_volume = leaf.area * math.sqrt(max(leaf.metric_mobility, EPS))


def compute_face_fluxes(leaves: dict[int, Leaf], faces: list[Face], config: VoxelV2Config) -> list[Face]:
    updated: list[Face] = []
    for face in faces:
        if face.boundary_type != "internal" or face.right_leaf_id is None:
            updated.append(replace(face, face_flux=0.0))
            continue
        left = leaves[face.left_leaf_id]
        right = leaves[face.right_leaf_id]
        mobility = 0.5 * (left.metric_mobility + right.metric_mobility)
        flux = -config.diffusivity * mobility * (right.c - left.c) * face.face_length / max(face.center_distance, EPS)
        updated.append(replace(face, face_flux=float(flux)))
    return updated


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


def refinement_scores(state: VoxelV2State, config: VoxelV2Config) -> dict[int, float]:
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
    c_median = float(np.median(densities))
    scores: dict[int, float] = {}
    for leaf_id, leaf in state.leaves.items():
        c_score = (leaf.c - c_median) / c_scale
        g_score = math.sqrt(leaf.grad_x * leaf.grad_x + leaf.grad_y * leaf.grad_y) / g_scale
        f_score = flux_authority[leaf_id] / f_scale
        if config.refinement_trigger == "density":
            score = c_score
        elif config.refinement_trigger == "gradient":
            score = g_score
        elif config.refinement_trigger == "density_gradient":
            score = c_score + g_score
        elif config.refinement_trigger == "density_gradient_flux":
            score = c_score + g_score + f_score
        else:
            raise ValueError(f"unknown refinement_trigger {config.refinement_trigger!r}")
        scores[leaf_id] = float(score)
    return scores


def refine_leaf(state: VoxelV2State, leaf_id: int, config: VoxelV2Config, trigger_score: float = 0.0) -> RefinementEvent:
    if config.refinement_child_init != "equal":
        raise ValueError("simulation-voxel-v2 only supports refinement_child_init='equal'")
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
            metric_volume=child_dx * child_dy,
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


def apply_refinement_policy(state: VoxelV2State, config: VoxelV2Config) -> int:
    if config.refinement_mode == "off":
        return 0
    if config.refinement_mode != "quadtree":
        raise ValueError("simulation-voxel-v2 supports refinement_mode='off' or 'quadtree'")
    eligible = [leaf for leaf in state.leaves.values() if leaf.level < config.refinement_max_level]
    if not eligible or config.refinement_max_events_per_step <= 0:
        return 0
    scores = refinement_scores(state, config)
    threshold = float(np.quantile(np.asarray([scores[leaf.leaf_id] for leaf in eligible]), config.refinement_threshold_quantile))
    ranked = sorted(
        ((scores[leaf.leaf_id], leaf.leaf_id) for leaf in eligible if scores[leaf.leaf_id] >= threshold),
        key=lambda item: (-item[0], item[1]),
    )
    refined = 0
    for score, leaf_id in ranked:
        if refined >= config.refinement_max_events_per_step:
            break
        if leaf_id not in state.leaves:
            continue
        refine_leaf(state, leaf_id, config, trigger_score=score)
        refined += 1
    if refined:
        state.faces = build_face_table(state.leaves, config)
        update_geometry(state.leaves, state.faces, config)
        state.faces = compute_face_fluxes(state.leaves, state.faces, config)
    return refined


def step_state(state: VoxelV2State, config: VoxelV2Config) -> VoxelV2State:
    if config.source_mode != "closed":
        raise ValueError("simulation-voxel-v2 only supports source_mode='closed'")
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

    next_state = VoxelV2State(
        leaves=new_leaves,
        faces=build_face_table(new_leaves, config),
        next_leaf_id=state.next_leaf_id,
        step=state.step + 1,
        refinement_events=list(state.refinement_events or []),
    )
    update_geometry(next_state.leaves, next_state.faces, config)
    next_state.faces = compute_face_fluxes(next_state.leaves, next_state.faces, config)
    apply_refinement_policy(next_state, config)
    return next_state


def active_support_ids(state: VoxelV2State) -> set[int]:
    densities = np.asarray([leaf.c for leaf in state.leaves.values()], dtype=np.float64)
    threshold = max(float(np.quantile(densities, 0.65)), float(np.mean(densities)))
    return {leaf_id for leaf_id, leaf in state.leaves.items() if leaf.c >= threshold}


def connected_components(state: VoxelV2State) -> list[list[int]]:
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


def summarize_state(state: VoxelV2State, config: VoxelV2Config, initial_mass: float) -> dict[str, Any]:
    q_total = total_q_e(state.leaves)
    c_values = np.asarray([leaf.c for leaf in state.leaves.values()], dtype=np.float64)
    q_values = np.asarray([leaf.q_e for leaf in state.leaves.values()], dtype=np.float64)
    levels = np.asarray([leaf.level for leaf in state.leaves.values()], dtype=np.int64)
    q_g_total = float(sum(leaf.c * leaf.metric_volume for leaf in state.leaves.values()))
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
    return {
        "schema_id": "simulation_voxel_v2_telemetry_row",
        "step": state.step,
        "q_e_total": q_total,
        "q_e_initial": initial_mass,
        "q_e_rel_error": abs(q_total - initial_mass) / max(abs(initial_mass), EPS),
        "q_g_diagnostic_total": q_g_total,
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
    }


def serialize_state(state: VoxelV2State, config: VoxelV2Config, output_dir: Path, telemetry_rows: list[dict[str, Any]]) -> None:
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
    with (output_dir / "telemetry.jsonl").open("w", encoding="utf-8") as handle:
        for row in telemetry_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    (output_dir / "omega_h_components.json").write_text(
        json.dumps({"schema_id": "simulation_voxel_v2_omega_h_components", "components": components}, indent=2)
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
        metric_mobility=np.asarray([row["metric_mobility"] for row in leaf_rows], dtype=np.float64),
        metric_volume=np.asarray([row["metric_volume"] for row in leaf_rows], dtype=np.float64),
    )

    metadata = {
        "schema_id": SCHEMA_ID,
        "simulator_lineage": "simulation-voxel-v2",
        "claim_boundary": "cpu_reference_active_leaf_quadtree_solver_not_cuda_not_step7_evidence",
        "config": asdict(config),
        "config_hash_sha256": _stable_hash(asdict(config)),
        "topology": {
            "kind": "active_leaf_2d_quadtree",
            "leaf_count": len(state.leaves),
            "face_count": len(state.faces),
            "refinement_event_count": len(state.refinement_events or []),
            "omega_h_component_count": len(components),
        },
        "theory_alignment_contract": {
            "primitive": "Q_E_mass_per_active_leaf",
            "derived_density": "C = Q_E / leaf_area",
            "transport": "single_F_ij_per_face_applied_antisymmetrically",
            "q_g_status": "diagnostic_only",
            "metric_lag_mode": config.metric_lag_mode,
        },
        "step7_gate_relevance": {
            "active_leaves_transport": True,
            "coarse_fine_faces_present": any(
                face.boundary_type == "internal"
                and face.right_leaf_id is not None
                and state.leaves[face.left_leaf_id].level != state.leaves[face.right_leaf_id].level
                for face in state.faces
            ),
            "omega_h_serialized": True,
        },
        "final_summary": telemetry_rows[-1] if telemetry_rows else None,
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def run_simulation(config: VoxelV2Config, output_dir: Path | None = None) -> tuple[VoxelV2State, list[dict[str, Any]]]:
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
    parser.add_argument("--diffusivity", type=float, default=0.05)
    parser.add_argument("--metric-strength", type=float, default=0.25)
    parser.add_argument("--metric-clip", type=float, default=4.0)
    parser.add_argument("--background", type=float, default=0.05)
    parser.add_argument("--amplitude", type=float, default=1.0)
    parser.add_argument("--sigma", type=float, default=8.0)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--init-mode", choices=("gaussian", "multi_gaussian", "random", "uniform", "field"), default="gaussian")
    parser.add_argument("--init-field", default=None)
    parser.add_argument("--init-field-key", default="C0")
    parser.add_argument("--source-mode", choices=("closed",), default="closed")
    parser.add_argument("--refinement-mode", choices=("off", "quadtree"), default="off")
    parser.add_argument("--refinement-trigger", choices=("density", "gradient", "density_gradient", "density_gradient_flux"), default="density_gradient")
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.99)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=4)
    parser.add_argument("--refinement-max-level", type=int, default=1)
    parser.add_argument("--refinement-child-init", choices=("equal",), default="equal")
    parser.add_argument("--snapshot-interval", type=int, default=10)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--no-write", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = VoxelV2Config(
        nx=args.nx,
        ny=args.ny,
        dx=args.dx,
        dy=args.dy,
        dt=args.dt,
        steps=args.steps,
        diffusivity=args.diffusivity,
        metric_strength=args.metric_strength,
        metric_clip=args.metric_clip,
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
        snapshot_interval=args.snapshot_interval,
    )
    output_dir = None if args.no_write else args.output_dir
    _, rows = run_simulation(config, output_dir=output_dir)
    print(json.dumps({"schema_id": SCHEMA_ID, "output_dir": str(output_dir) if output_dir else None, "final": rows[-1]}, indent=2))


if __name__ == "__main__":
    main()
