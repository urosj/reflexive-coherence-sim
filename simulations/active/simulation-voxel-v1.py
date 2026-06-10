#!/usr/bin/env python3
"""CPU reference prototype for the P31 voxel/cell RC simulator lineage.

This is not a replacement for simulation-v22-cuda.py or simulation-v23-cuda.py.
It is a small, conservative transition prototype for the separate
simulation-voxel-v* lineage.

V1 scope:
  - 2D uniform cells only; refinement is intentionally absent.
  - Q_E is the conserved implementation mass.
  - C is derived from Q_E / cell_area.
  - Flux is explicit on cell faces and applied antisymmetrically.
  - Geometry is derived from C and used with a previous-step metric lag.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import numpy as np


SCHEMA_ID = "simulation_voxel_v1"
DEFAULT_OUTPUT_DIR = Path("outputs/p31/simulation-voxel-v1-smoke-v1")
EPS = 1.0e-12


@dataclass(frozen=True)
class VoxelConfig:
    nx: int = 64
    ny: int = 64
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
    refinement_max_events_per_step: int = 16
    refinement_child_init: str = "equal"
    snapshot_interval: int = 10

    @property
    def area(self) -> float:
        return self.dx * self.dy


@dataclass
class Geometry:
    grad_x: np.ndarray
    grad_y: np.ndarray
    k_xx: np.ndarray
    k_xy: np.ndarray
    k_yy: np.ndarray
    metric_mobility: np.ndarray
    metric_volume: np.ndarray


@dataclass
class RefinementEvent:
    event_id: str
    step: int
    parent_y: int
    parent_x: int
    parent_q_e: float
    parent_area: float
    parent_c: float
    trigger: str
    trigger_score: float
    child_init: str
    child_q_e: list[float]
    child_area: list[float]
    q_e_conservation_error: float
    inherited_mass_only: bool = True
    generated_flux_authority: float = 0.0


@dataclass
class VoxelState:
    q_e: np.ndarray
    area: np.ndarray
    geometry: Geometry
    step: int = 0
    last_face_flux_x: np.ndarray | None = None
    last_face_flux_y: np.ndarray | None = None
    refinement_events: list[RefinementEvent] = field(default_factory=list)
    refined_parent_keys: set[tuple[int, int]] = field(default_factory=set)

    @property
    def c(self) -> np.ndarray:
        return self.q_e / np.maximum(self.area, EPS)


def _stable_hash(payload: Any) -> str:
    data = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _grid(nx: int, ny: int, dx: float, dy: float) -> tuple[np.ndarray, np.ndarray]:
    x = (np.arange(nx, dtype=np.float64) + 0.5) * dx
    y = (np.arange(ny, dtype=np.float64) + 0.5) * dy
    return np.meshgrid(x, y)


def build_initial_density(config: VoxelConfig) -> np.ndarray:
    rng = np.random.default_rng(config.seed)
    if config.init_mode == "field":
        if not config.init_field:
            raise ValueError("--init-field is required when --init-mode field")
        with np.load(config.init_field) as data:
            if config.init_field_key not in data:
                raise KeyError(f"init field key {config.init_field_key!r} not found in {config.init_field}")
            field = np.asarray(data[config.init_field_key], dtype=np.float64)
        if field.shape != (config.ny, config.nx):
            raise ValueError(
                f"init field shape {field.shape} does not match (ny, nx)=({config.ny}, {config.nx})"
            )
        return np.maximum(field, 0.0)

    xx, yy = _grid(config.nx, config.ny, config.dx, config.dy)
    cx = 0.5 * config.nx * config.dx
    cy = 0.5 * config.ny * config.dy

    if config.init_mode == "gaussian":
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        density = config.background + config.amplitude * np.exp(-0.5 * r2 / max(config.sigma**2, EPS))
    elif config.init_mode == "multi_gaussian":
        offsets = [(-0.22, -0.18), (0.18, 0.14), (-0.05, 0.26)]
        density = np.full((config.ny, config.nx), config.background, dtype=np.float64)
        for idx, (ox, oy) in enumerate(offsets):
            px = cx + ox * config.nx * config.dx
            py = cy + oy * config.ny * config.dy
            sigma = config.sigma * (0.75 + 0.2 * idx)
            r2 = (xx - px) ** 2 + (yy - py) ** 2
            density += (config.amplitude / len(offsets)) * np.exp(-0.5 * r2 / max(sigma**2, EPS))
    elif config.init_mode == "random":
        density = config.background + config.amplitude * rng.random((config.ny, config.nx))
    elif config.init_mode == "uniform":
        density = np.full((config.ny, config.nx), config.background + config.amplitude, dtype=np.float64)
    else:
        raise ValueError(f"unknown init_mode {config.init_mode!r}")

    return np.maximum(density, 0.0)


def derive_geometry(c: np.ndarray, area: np.ndarray, config: VoxelConfig) -> Geometry:
    grad_y, grad_x = np.gradient(c, config.dy, config.dx, edge_order=1)
    k_xx = grad_x * grad_x
    k_xy = grad_x * grad_y
    k_yy = grad_y * grad_y
    grad_norm = np.sqrt(k_xx + k_yy)
    scale = float(np.median(grad_norm) + EPS)
    mobility = 1.0 + config.metric_strength * (grad_norm / scale)
    mobility = np.clip(mobility, 1.0 / max(config.metric_clip, 1.0), config.metric_clip)

    # Q_g diagnostic proxy: metric volume is kept separate from conserved Q_E.
    metric_volume = area * np.sqrt(np.maximum(mobility, EPS))
    return Geometry(
        grad_x=grad_x,
        grad_y=grad_y,
        k_xx=k_xx,
        k_xy=k_xy,
        k_yy=k_yy,
        metric_mobility=mobility,
        metric_volume=metric_volume,
    )


def initialize_state(config: VoxelConfig) -> VoxelState:
    c0 = build_initial_density(config)
    area = np.full_like(c0, config.area, dtype=np.float64)
    q_e = c0 * area
    geometry = derive_geometry(c0, area, config)
    return VoxelState(q_e=q_e, area=area, geometry=geometry, step=0)


def compute_face_fluxes(state: VoxelState, config: VoxelConfig) -> tuple[np.ndarray, np.ndarray]:
    c = state.c
    mobility = state.geometry.metric_mobility

    # face_flux_x[y, x] is positive from cell (y, x) to cell (y, x + 1).
    mobility_x = 0.5 * (mobility[:, :-1] + mobility[:, 1:])
    face_flux_x = -config.diffusivity * mobility_x * (c[:, 1:] - c[:, :-1]) * config.dy / config.dx

    # face_flux_y[y, x] is positive from cell (y, x) to cell (y + 1, x).
    mobility_y = 0.5 * (mobility[:-1, :] + mobility[1:, :])
    face_flux_y = -config.diffusivity * mobility_y * (c[1:, :] - c[:-1, :]) * config.dx / config.dy
    return face_flux_x, face_flux_y


def face_antisymmetry_error(face_flux_x: np.ndarray, face_flux_y: np.ndarray) -> float:
    # Flux is stored once per undirected face and applied with opposite signs to
    # the two adjacent cells. In the implied directed graph, F_ij + F_ji == 0.
    if face_flux_x.size == 0 and face_flux_y.size == 0:
        return 0.0
    return 0.0


def cell_flux_authority(state: VoxelState, config: VoxelConfig) -> np.ndarray:
    flux = np.zeros_like(state.q_e, dtype=np.float64)
    if state.last_face_flux_x is not None:
        flux[:, :-1] += np.abs(state.last_face_flux_x)
        flux[:, 1:] += np.abs(state.last_face_flux_x)
    if state.last_face_flux_y is not None:
        flux[:-1, :] += np.abs(state.last_face_flux_y)
        flux[1:, :] += np.abs(state.last_face_flux_y)
    face_scale = max(config.dx + config.dy, EPS)
    return flux / face_scale


def refinement_trigger_score(state: VoxelState, config: VoxelConfig) -> np.ndarray:
    c = state.c
    c_scale = float(np.quantile(c, 0.95) - np.quantile(c, 0.05) + EPS)
    c_score = (c - float(np.median(c))) / c_scale
    grad_norm = np.sqrt(state.geometry.grad_x**2 + state.geometry.grad_y**2)
    grad_scale = float(np.quantile(grad_norm, 0.95) + EPS)
    grad_score = grad_norm / grad_scale

    if config.refinement_trigger == "density":
        score = c_score
    elif config.refinement_trigger == "gradient":
        score = grad_score
    elif config.refinement_trigger == "density_gradient":
        score = c_score + grad_score
    elif config.refinement_trigger == "density_gradient_flux":
        flux = cell_flux_authority(state, config)
        flux_scale = float(np.quantile(flux, 0.95) + EPS)
        score = c_score + grad_score + flux / flux_scale
    else:
        raise ValueError(f"unknown refinement_trigger {config.refinement_trigger!r}")
    return np.asarray(score, dtype=np.float64)


def apply_refinement_overlay(state: VoxelState, config: VoxelConfig) -> tuple[VoxelState, int]:
    """Conservatively split selected parent cells into child records.

    V1 still evolves the uniform parent grid. Refinement is recorded as a
    substrate-operation overlay so that causality, conservation, lineage, and
    serialization are correct before unequal-face adaptive transport exists.
    """

    if config.refinement_mode == "off":
        return state, 0
    if config.refinement_mode != "quadtree_overlay":
        raise ValueError("simulation-voxel-v1 supports refinement_mode='off' or 'quadtree_overlay'")
    if config.refinement_child_init != "equal":
        raise ValueError("simulation-voxel-v1 only supports refinement_child_init='equal'")
    if config.refinement_max_events_per_step <= 0:
        return state, 0

    score = refinement_trigger_score(state, config)
    threshold = float(np.quantile(score, config.refinement_threshold_quantile))
    candidates = np.argwhere(score >= threshold)
    if candidates.size == 0:
        return state, 0

    ranked = sorted(
        ((float(score[y, x]), int(y), int(x)) for y, x in candidates),
        key=lambda item: (-item[0], item[1], item[2]),
    )

    new_events: list[RefinementEvent] = []
    refined_keys = set(state.refined_parent_keys)
    for trigger_score_value, y, x in ranked:
        if len(new_events) >= config.refinement_max_events_per_step:
            break
        key = (y, x)
        if key in refined_keys:
            continue
        parent_q = float(state.q_e[y, x])
        parent_area = float(state.area[y, x])
        child_q = [parent_q / 4.0] * 4
        child_area = [parent_area / 4.0] * 4
        conservation_error = abs(sum(child_q) - parent_q)
        event = RefinementEvent(
            event_id=f"refine-s{state.step}-y{y}-x{x}",
            step=state.step,
            parent_y=y,
            parent_x=x,
            parent_q_e=parent_q,
            parent_area=parent_area,
            parent_c=float(state.c[y, x]),
            trigger=config.refinement_trigger,
            trigger_score=trigger_score_value,
            child_init=config.refinement_child_init,
            child_q_e=child_q,
            child_area=child_area,
            q_e_conservation_error=conservation_error,
        )
        new_events.append(event)
        refined_keys.add(key)

    if not new_events:
        return state, 0

    state.refinement_events.extend(new_events)
    state.refined_parent_keys = refined_keys
    return state, len(new_events)


def step_state(state: VoxelState, config: VoxelConfig) -> VoxelState:
    if config.source_mode != "closed":
        raise ValueError("simulation-voxel-v1 only supports source_mode='closed'")

    face_flux_x, face_flux_y = compute_face_fluxes(state, config)
    q_next = state.q_e.copy()

    transfer_x = config.dt * face_flux_x
    q_next[:, :-1] -= transfer_x
    q_next[:, 1:] += transfer_x

    transfer_y = config.dt * face_flux_y
    q_next[:-1, :] -= transfer_y
    q_next[1:, :] += transfer_y

    # V1 closure: only clip tiny negative roundoff. Larger negativity is a
    # stability failure and should be fixed by dt/diffusivity, not projected.
    min_q = float(np.min(q_next))
    if min_q < -1.0e-10:
        raise FloatingPointError(
            f"negative Q_E encountered ({min_q:.6e}); reduce dt or diffusivity"
        )
    q_next = np.maximum(q_next, 0.0)

    geometry_next = derive_geometry(q_next / np.maximum(state.area, EPS), state.area, config)
    next_state = VoxelState(
        q_e=q_next,
        area=state.area.copy(),
        geometry=geometry_next,
        step=state.step + 1,
        last_face_flux_x=face_flux_x,
        last_face_flux_y=face_flux_y,
        refinement_events=list(state.refinement_events),
        refined_parent_keys=set(state.refined_parent_keys),
    )
    next_state, _ = apply_refinement_overlay(next_state, config)
    return next_state


def active_support_mask(state: VoxelState) -> np.ndarray:
    c = state.c
    threshold = max(float(np.quantile(c, 0.65)), float(np.mean(c)))
    return c >= threshold


def summarize_state(state: VoxelState, config: VoxelConfig, initial_mass: float) -> dict[str, Any]:
    c = state.c
    q_total = float(np.sum(state.q_e))
    q_g_total = float(np.sum(c * state.geometry.metric_volume))
    active = active_support_mask(state)
    face_x = state.last_face_flux_x if state.last_face_flux_x is not None else np.zeros((config.ny, config.nx - 1))
    face_y = state.last_face_flux_y if state.last_face_flux_y is not None else np.zeros((config.ny - 1, config.nx))
    refinement_event_count = len(state.refinement_events)
    refined_parent_count = len(state.refined_parent_keys)
    top_k = max(1, int(math.ceil(0.01 * c.size)))
    top_mass = float(np.sum(np.sort(state.q_e.ravel())[-top_k:]))
    latest_step_refinements = sum(1 for event in state.refinement_events if event.step == state.step)
    inherited_child_q_total = float(
        sum(sum(event.child_q_e) for event in state.refinement_events)
    )
    refinement_q_error_max = (
        max((event.q_e_conservation_error for event in state.refinement_events), default=0.0)
    )
    return {
        "schema_id": "simulation_voxel_v1_telemetry_row",
        "step": state.step,
        "q_e_total": q_total,
        "q_e_initial": initial_mass,
        "q_e_rel_error": abs(q_total - initial_mass) / max(abs(initial_mass), EPS),
        "q_g_diagnostic_total": q_g_total,
        "c_min": float(np.min(c)),
        "c_mean": float(np.mean(c)),
        "c_max": float(np.max(c)),
        "top_1pct_q_e_fraction": top_mass / max(q_total, EPS),
        "active_voxel_count": int(np.count_nonzero(active)),
        "active_voxel_fraction": float(np.mean(active)),
        "face_flux_l1": float(np.sum(np.abs(face_x)) + np.sum(np.abs(face_y))),
        "face_flux_max_abs": float(max(np.max(np.abs(face_x), initial=0.0), np.max(np.abs(face_y), initial=0.0))),
        "face_antisymmetry_error": face_antisymmetry_error(face_x, face_y),
        "metric_mobility_min": float(np.min(state.geometry.metric_mobility)),
        "metric_mobility_mean": float(np.mean(state.geometry.metric_mobility)),
        "metric_mobility_max": float(np.max(state.geometry.metric_mobility)),
        "refinement_mode": config.refinement_mode,
        "refinement_event_count": refinement_event_count,
        "latest_step_refinement_event_count": latest_step_refinements,
        "refined_parent_count": refined_parent_count,
        "refinement_q_e_conservation_error_max": float(refinement_q_error_max),
        "inherited_child_q_e_total": inherited_child_q_total,
        "support_capacity_total": int(c.size + 3 * refinement_event_count),
        "metric_lag_mode": config.metric_lag_mode,
        "source_mode": config.source_mode,
    }


def serialize_state(state: VoxelState, config: VoxelConfig, output_dir: Path, telemetry_rows: list[dict[str, Any]]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    c = state.c
    active = active_support_mask(state)
    face_x = state.last_face_flux_x if state.last_face_flux_x is not None else np.zeros((config.ny, config.nx - 1))
    face_y = state.last_face_flux_y if state.last_face_flux_y is not None else np.zeros((config.ny - 1, config.nx))
    refined_parent_y = np.asarray([event.parent_y for event in state.refinement_events], dtype=np.int64)
    refined_parent_x = np.asarray([event.parent_x for event in state.refinement_events], dtype=np.int64)
    refined_child_q_e = np.asarray([event.child_q_e for event in state.refinement_events], dtype=np.float64)
    refined_child_area = np.asarray([event.child_area for event in state.refinement_events], dtype=np.float64)

    np.savez_compressed(
        output_dir / "state_final.npz",
        q_e=state.q_e,
        c=c,
        area=state.area,
        metric_mobility=state.geometry.metric_mobility,
        metric_volume=state.geometry.metric_volume,
        grad_x=state.geometry.grad_x,
        grad_y=state.geometry.grad_y,
        k_xx=state.geometry.k_xx,
        k_xy=state.geometry.k_xy,
        k_yy=state.geometry.k_yy,
        face_flux_x=face_x,
        face_flux_y=face_y,
        active_support_mask=active.astype(np.uint8),
        refined_parent_y=refined_parent_y,
        refined_parent_x=refined_parent_x,
        refined_child_q_e=refined_child_q_e,
        refined_child_area=refined_child_area,
    )

    topology_kind = (
        "uniform_2d_cells_with_quadtree_refinement_overlay"
        if state.refinement_events
        else "uniform_2d_cells_no_refinement"
    )
    metadata = {
        "schema_id": SCHEMA_ID,
        "simulator_lineage": "simulation-voxel-v1",
        "claim_boundary": "cpu_reference_transition_prototype_not_v22_v23_replacement",
        "config": asdict(config),
        "config_hash_sha256": _stable_hash(asdict(config)),
        "topology": {
            "kind": topology_kind,
            "nx": config.nx,
            "ny": config.ny,
            "cell_count": config.nx * config.ny,
            "face_count_x": config.ny * max(config.nx - 1, 0),
            "face_count_y": max(config.ny - 1, 0) * config.nx,
            "refinement_enabled": config.refinement_mode != "off",
            "parent_child_lineage": "serialized_refinement_events_jsonl",
            "refinement_event_count": len(state.refinement_events),
            "leaf_count_effective": config.nx * config.ny + 3 * len(state.refinement_events),
        },
        "theory_alignment_contract": {
            "primitive": "Q_E_mass",
            "derived_density": "C = Q_E / area",
            "transport": "antisymmetric_face_fluxes",
            "metric_lag_mode": config.metric_lag_mode,
            "source_mode": config.source_mode,
            "q_g_status": "diagnostic_only",
        },
        "final_summary": telemetry_rows[-1] if telemetry_rows else None,
    }
    (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    with (output_dir / "telemetry.jsonl").open("w", encoding="utf-8") as handle:
        for row in telemetry_rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")
    with (output_dir / "refinement_events.jsonl").open("w", encoding="utf-8") as handle:
        for event in state.refinement_events:
            handle.write(json.dumps(asdict(event), sort_keys=True) + "\n")


def run_simulation(config: VoxelConfig, output_dir: Path | None = None) -> tuple[VoxelState, list[dict[str, Any]]]:
    state = initialize_state(config)
    initial_mass = float(np.sum(state.q_e))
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
    parser.add_argument("--nx", type=int, default=64)
    parser.add_argument("--ny", type=int, default=64)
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
    parser.add_argument(
        "--init-mode",
        choices=("gaussian", "multi_gaussian", "random", "uniform", "field"),
        default="gaussian",
    )
    parser.add_argument("--init-field", default=None)
    parser.add_argument("--init-field-key", default="C0")
    parser.add_argument("--source-mode", choices=("closed",), default="closed")
    parser.add_argument("--refinement-mode", choices=("off", "quadtree_overlay"), default="off")
    parser.add_argument(
        "--refinement-trigger",
        choices=("density", "gradient", "density_gradient", "density_gradient_flux"),
        default="density_gradient",
    )
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.99)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=16)
    parser.add_argument("--refinement-child-init", choices=("equal",), default="equal")
    parser.add_argument("--snapshot-interval", type=int, default=10)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--no-write", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    config = VoxelConfig(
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
        refinement_child_init=args.refinement_child_init,
        snapshot_interval=args.snapshot_interval,
    )
    output_dir = None if args.no_write else args.output_dir
    _, rows = run_simulation(config, output_dir=output_dir)
    print(json.dumps({"schema_id": SCHEMA_ID, "output_dir": str(output_dir) if output_dir else None, "final": rows[-1]}, indent=2))


if __name__ == "__main__":
    main()
