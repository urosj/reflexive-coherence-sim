from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v1.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v1", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v1"] = module
    spec.loader.exec_module(module)
    return module


def test_closed_face_flux_update_conserves_q_e_mass() -> None:
    sim = _load_sim_module()
    config = sim.VoxelConfig(nx=24, ny=20, steps=30, dt=0.04, diffusivity=0.03, snapshot_interval=5)
    state0 = sim.initialize_state(config)
    initial_mass = float(np.sum(state0.q_e))

    state, rows = sim.run_simulation(config)

    final_mass = float(np.sum(state.q_e))
    assert abs(final_mass - initial_mass) / initial_mass < 1.0e-12
    assert rows[-1]["q_e_rel_error"] < 1.0e-12
    assert rows[-1]["source_mode"] == "closed"
    assert rows[-1]["refinement_event_count"] == 0


def test_uniform_field_has_zero_face_flux_and_no_density_drift() -> None:
    sim = _load_sim_module()
    config = sim.VoxelConfig(
        nx=16,
        ny=12,
        steps=8,
        init_mode="uniform",
        background=0.2,
        amplitude=0.4,
        diffusivity=0.08,
    )
    state0 = sim.initialize_state(config)
    state, rows = sim.run_simulation(config)

    np.testing.assert_allclose(state.c, state0.c, rtol=0.0, atol=1.0e-14)
    assert rows[-1]["face_flux_l1"] == 0.0
    assert rows[-1]["face_antisymmetry_error"] == 0.0


def test_face_flux_is_stored_once_and_applied_antisymmetrically() -> None:
    sim = _load_sim_module()
    config = sim.VoxelConfig(nx=7, ny=5, steps=1, init_mode="random", seed=123, dt=0.01)
    state0 = sim.initialize_state(config)
    face_x, face_y = sim.compute_face_fluxes(state0, config)
    state1 = sim.step_state(state0, config)

    expected = state0.q_e.copy()
    expected[:, :-1] -= config.dt * face_x
    expected[:, 1:] += config.dt * face_x
    expected[:-1, :] -= config.dt * face_y
    expected[1:, :] += config.dt * face_y

    np.testing.assert_allclose(state1.q_e, expected, rtol=0.0, atol=1.0e-14)
    assert sim.face_antisymmetry_error(face_x, face_y) == 0.0


def test_cli_serializes_state_metadata_and_telemetry(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-run"
    result = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "12",
            "--ny",
            "10",
            "--steps",
            "6",
            "--snapshot-interval",
            "3",
            "--output-dir",
            str(out_dir),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    payload = json.loads(result.stdout)
    assert payload["schema_id"] == "simulation_voxel_v1"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v1"
    assert metadata["topology"]["kind"] == "uniform_2d_cells_no_refinement"
    assert metadata["theory_alignment_contract"]["primitive"] == "Q_E_mass"
    assert metadata["theory_alignment_contract"]["transport"] == "antisymmetric_face_fluxes"

    rows = [
        json.loads(line)
        for line in (out_dir / "telemetry.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert [row["step"] for row in rows] == [0, 3, 6]

    with np.load(out_dir / "state_final.npz") as data:
        assert data["q_e"].shape == (10, 12)
        assert data["c"].shape == (10, 12)
        assert data["face_flux_x"].shape == (10, 11)
        assert data["face_flux_y"].shape == (9, 12)
        assert data["active_support_mask"].dtype == np.uint8


def test_refinement_overlay_conserves_parent_mass_and_tracks_lineage() -> None:
    sim = _load_sim_module()
    config = sim.VoxelConfig(
        nx=18,
        ny=16,
        steps=3,
        snapshot_interval=1,
        refinement_mode="quadtree_overlay",
        refinement_threshold_quantile=0.985,
        refinement_max_events_per_step=2,
    )

    state, rows = sim.run_simulation(config)

    assert len(state.refinement_events) > 0
    assert rows[-1]["refinement_event_count"] == len(state.refinement_events)
    assert rows[-1]["support_capacity_total"] == config.nx * config.ny + 3 * len(state.refinement_events)
    for event in state.refinement_events:
        assert event.inherited_mass_only is True
        assert event.generated_flux_authority == 0.0
        assert abs(sum(event.child_q_e) - event.parent_q_e) < 1.0e-14
        assert abs(sum(event.child_area) - event.parent_area) < 1.0e-14
        assert event.q_e_conservation_error < 1.0e-14


def test_refinement_overlay_does_not_repeat_parent_keys() -> None:
    sim = _load_sim_module()
    config = sim.VoxelConfig(
        nx=14,
        ny=14,
        steps=8,
        snapshot_interval=2,
        refinement_mode="quadtree_overlay",
        refinement_threshold_quantile=0.98,
        refinement_max_events_per_step=3,
    )

    state, _ = sim.run_simulation(config)

    parent_keys = [(event.parent_y, event.parent_x) for event in state.refinement_events]
    assert len(parent_keys) == len(set(parent_keys))


def test_cli_serializes_refinement_events_when_enabled(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-refinement-run"
    subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "16",
            "--ny",
            "16",
            "--steps",
            "4",
            "--snapshot-interval",
            "2",
            "--refinement-mode",
            "quadtree_overlay",
            "--refinement-threshold-quantile",
            "0.985",
            "--refinement-max-events-per-step",
            "2",
            "--output-dir",
            str(out_dir),
        ],
        check=True,
        text=True,
        capture_output=True,
    )

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["topology"]["refinement_enabled"] is True
    assert metadata["topology"]["kind"] == "uniform_2d_cells_with_quadtree_refinement_overlay"
    assert metadata["topology"]["refinement_event_count"] > 0

    event_rows = [
        json.loads(line)
        for line in (out_dir / "refinement_events.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(event_rows) == metadata["topology"]["refinement_event_count"]
    assert {row["child_init"] for row in event_rows} == {"equal"}
    assert max(row["q_e_conservation_error"] for row in event_rows) < 1.0e-14

    with np.load(out_dir / "state_final.npz") as data:
        assert data["refined_parent_y"].shape == (len(event_rows),)
        assert data["refined_child_q_e"].shape == (len(event_rows), 4)
