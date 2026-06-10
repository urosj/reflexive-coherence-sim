from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v5", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v5"] = module
    spec.loader.exec_module(module)
    return module


def test_qe_conservative_v22_core_closed_boundary_conserves_qe() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV5Config(
        nx=10,
        ny=10,
        init_mode="random",
        seed=123,
        steps=4,
        transport_mode="v22_core",
        boundary_mode="closed",
        mass_closure="qe_conservative",
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["mass_closure"] == "qe_conservative"
    assert final["projection_mode"] == "qe_conservative"
    assert final["q_e_rel_error"] < 1.0e-12
    assert final["c_min"] >= 0.0
    assert "max_outflow_fraction" in final
    assert "flux_limited_fraction" in final


def test_qe_conservative_v22_core_periodic_boundary_conserves_qe() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV5Config(
        nx=10,
        ny=10,
        init_mode="random",
        seed=456,
        steps=4,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["boundary_mode"] == "periodic"
    assert final["q_e_rel_error"] < 1.0e-12
    assert final["face_flux_l1"] > 0.0


def test_qe_conservative_coarse_fine_interface_conserves_qe() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV5Config(
        nx=12,
        ny=12,
        steps=5,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=2,
        refinement_max_level=1,
        snapshot_interval=1,
    )
    state, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["q_e_rel_error"] < 1.0e-12
    assert final["refinement_event_count"] > 0
    assert final["refined_child_flux_authority_total"] > 0.0
    assert any(
        face.boundary_type == "internal"
        and face.right_leaf_id is not None
        and state.leaves[face.left_leaf_id].level != state.leaves[int(face.right_leaf_id)].level
        for face in state.faces
    )


def test_overshoot_limiter_preserves_qe_without_negative_leaves() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV5Config(
        nx=12,
        ny=12,
        steps=3,
        dt=0.20,
        core_mobility=0.60,
        init_mode="random",
        seed=789,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        snapshot_interval=1,
    )
    state, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["q_e_rel_error"] < 1.0e-12
    assert min(leaf.q_e for leaf in state.leaves.values()) >= 0.0
    assert final["limited_leaf_count"] > 0
    assert final["limited_face_count"] > 0
    assert final["flux_limited_fraction"] > 0.0


def test_metric_mass_projection_remains_separate_from_qe_closure() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV5Config(
        nx=10,
        ny=10,
        steps=3,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="metric_mass_projection",
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["mass_closure"] == "metric_mass_projection"
    assert final["projection_mode"] == "metric_mass"
    assert final["metric_mass_rel_error"] < 1.0e-9
    assert final["q_e_rel_error"] > 1.0e-3


def test_cli_serializes_v5_qe_limiter_surfaces(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v5-run"
    result = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "10",
            "--ny",
            "10",
            "--steps",
            "4",
            "--transport-mode",
            "v22_core",
            "--boundary-mode",
            "periodic",
            "--mass-closure",
            "qe_conservative",
            "--refinement-mode",
            "quadtree",
            "--refinement-trigger",
            "density_gradient_flux_split",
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
    assert payload["schema_id"] == "simulation_voxel_v5"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12
    assert payload["final"]["mass_closure"] == "qe_conservative"

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v5"
    contract = metadata["theory_alignment_contract"]
    assert contract["mass_closure"] == "qe_conservative"
    assert "face_flux_limited_before_update" in contract["qe_conservative_transport"]
    assert metadata["step9a_gate_relevance"]["qe_flux_limiter_telemetry_serialized"] is True

    with np.load(out_dir / "state_final.npz") as data:
        assert data["q_e"].shape[0] > 0
