from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v2.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v2", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v2"] = module
    spec.loader.exec_module(module)
    return module


def test_uniform_active_leaf_grid_conserves_mass_and_has_zero_flux() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV2Config(nx=8, ny=6, init_mode="uniform", steps=5, snapshot_interval=1)
    state, rows = sim.run_simulation(config)

    assert rows[-1]["q_e_rel_error"] < 1.0e-12
    assert rows[-1]["face_flux_l1"] == 0.0
    assert rows[-1]["leaf_count"] == config.nx * config.ny
    assert rows[-1]["face_antisymmetry_error"] == 0.0
    assert sim.total_q_e(state.leaves) == rows[-1]["q_e_total"]


def test_refine_leaf_replaces_parent_with_four_active_children() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV2Config(nx=6, ny=6, init_mode="gaussian")
    state = sim.initialize_state(config)
    initial_mass = sim.total_q_e(state.leaves)
    parent_id = 3 * config.nx + 3
    parent_q = state.leaves[parent_id].q_e

    event = sim.refine_leaf(state, parent_id, config, trigger_score=1.25)
    state.faces = sim.build_face_table(state.leaves, config)
    sim.update_geometry(state.leaves, state.faces, config)
    state.faces = sim.compute_face_fluxes(state.leaves, state.faces, config)

    assert parent_id not in state.leaves
    assert len(event.child_leaf_ids) == 4
    assert all(child_id in state.leaves for child_id in event.child_leaf_ids)
    assert abs(sum(state.leaves[child_id].q_e for child_id in event.child_leaf_ids) - parent_q) < 1.0e-14
    assert abs(sim.total_q_e(state.leaves) - initial_mass) < 1.0e-14
    assert any(
        face.boundary_type == "internal"
        and face.right_leaf_id is not None
        and state.leaves[face.left_leaf_id].level != state.leaves[face.right_leaf_id].level
        for face in state.faces
    )


def test_coarse_fine_face_update_conserves_global_mass() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV2Config(nx=5, ny=5, init_mode="gaussian", steps=1, dt=0.03, diffusivity=0.04)
    state = sim.initialize_state(config)
    sim.refine_leaf(state, 2 * config.nx + 2, config, trigger_score=2.0)
    state.faces = sim.build_face_table(state.leaves, config)
    sim.update_geometry(state.leaves, state.faces, config)
    state.faces = sim.compute_face_fluxes(state.leaves, state.faces, config)
    initial_mass = sim.total_q_e(state.leaves)

    next_state = sim.step_state(state, config)

    assert abs(sim.total_q_e(next_state.leaves) - initial_mass) / initial_mass < 1.0e-12
    assert any(
        face.boundary_type == "internal"
        and face.right_leaf_id is not None
        and next_state.leaves[face.left_leaf_id].level != next_state.leaves[face.right_leaf_id].level
        for face in next_state.faces
    )


def test_auto_refinement_children_carry_flux_authority() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV2Config(
        nx=16,
        ny=16,
        steps=6,
        snapshot_interval=2,
        refinement_mode="quadtree",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=2,
        refinement_max_level=1,
    )
    _, rows = sim.run_simulation(config)

    assert rows[-1]["refinement_event_count"] > 0
    assert rows[-1]["leaf_count"] > config.nx * config.ny
    assert rows[-1]["refined_child_active_leaf_count"] > 0
    assert rows[-1]["refined_child_flux_authority_total"] > 0.0
    assert rows[-1]["q_e_rel_error"] < 1.0e-12


def test_cli_serializes_active_leaf_topology(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v2-run"
    result = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "12",
            "--ny",
            "12",
            "--steps",
            "5",
            "--snapshot-interval",
            "5",
            "--refinement-mode",
            "quadtree",
            "--refinement-threshold-quantile",
            "0.99",
            "--refinement-max-events-per-step",
            "2",
            "--output-dir",
            str(out_dir),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    payload = json.loads(result.stdout)
    assert payload["schema_id"] == "simulation_voxel_v2"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v2"
    assert metadata["topology"]["kind"] == "active_leaf_2d_quadtree"
    assert metadata["step7_gate_relevance"]["active_leaves_transport"] is True
    assert metadata["step7_gate_relevance"]["coarse_fine_faces_present"] is True
    assert metadata["step7_gate_relevance"]["omega_h_serialized"] is True

    leaf_rows = [
        json.loads(line)
        for line in (out_dir / "leaf_table.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    face_rows = [
        json.loads(line)
        for line in (out_dir / "face_table.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    event_rows = [
        json.loads(line)
        for line in (out_dir / "refinement_events.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    omega = json.loads((out_dir / "omega_h_components.json").read_text(encoding="utf-8"))

    assert len(leaf_rows) == metadata["topology"]["leaf_count"]
    assert len(face_rows) == metadata["topology"]["face_count"]
    assert len(event_rows) == metadata["topology"]["refinement_event_count"]
    assert omega["schema_id"] == "simulation_voxel_v2_omega_h_components"

    with np.load(out_dir / "state_final.npz") as data:
        assert data["leaf_id"].shape == (len(leaf_rows),)
        assert data["q_e"].shape == (len(leaf_rows),)
