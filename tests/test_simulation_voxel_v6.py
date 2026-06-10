from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v6.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v6", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v6"] = module
    spec.loader.exec_module(module)
    return module


def test_qe_conservative_v22_core_closed_boundary_conserves_qe() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV6Config(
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
    config = sim.VoxelV6Config(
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
    config = sim.VoxelV6Config(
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
    config = sim.VoxelV6Config(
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
    config = sim.VoxelV6Config(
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


def test_daughter_local_split_coupling_refines_each_owner_without_qe_loss() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV6Config(
        nx=16,
        ny=16,
        steps=6,
        dt=0.025,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        init_mode="multi_gaussian",
        background=0.45,
        amplitude=0.10,
        sigma=3.0,
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=8,
        refinement_max_level=3,
        split_mode="execute",
        split_start_step=2,
        split_max_events=1,
        split_support_quantile=0.65,
        split_min_leaf_count=4,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=0.0,
        snapshot_interval=1,
    )
    state, rows = sim.run_simulation(config)
    post_split_rows = [row for row in rows if row["split_coupling_active"]]

    assert rows[-1]["q_e_rel_error"] < 1.0e-12
    assert rows[-1]["split_event_count"] == 1
    assert rows[-1]["split_owner_boundary_barrier_face_count"] > 0
    assert post_split_rows
    assert any(
        row["split_coupling_refined_by_owner"].get("split0_daughter_a", 0) > 0
        and row["split_coupling_refined_by_owner"].get("split0_daughter_b", 0) > 0
        for row in post_split_rows
    )
    assert any(leaf.split_owner == "split0_daughter_a" and leaf.parent_id is not None for leaf in state.leaves.values())
    assert any(leaf.split_owner == "split0_daughter_b" and leaf.parent_id is not None for leaf in state.leaves.values())


def test_default_split_coupling_off_preserves_v5_barrier_only_default() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV6Config(
        nx=12,
        ny=12,
        steps=4,
        dt=0.025,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        init_mode="multi_gaussian",
        background=0.45,
        amplitude=0.10,
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=4,
        refinement_max_level=2,
        split_mode="execute",
        split_start_step=2,
        split_max_events=1,
        split_freeze_refinement_after_execute=False,
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["split_coupling_mode"] == "off"
    assert final["split_coupling_active"] is False
    assert final["split_coupling_refined_leaf_count"] == 0
    assert final["q_e_rel_error"] < 1.0e-12


def test_cli_serializes_v6_qe_limiter_surfaces(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v6-run"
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
    assert payload["schema_id"] == "simulation_voxel_v6"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12
    assert payload["final"]["mass_closure"] == "qe_conservative"

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v6"
    contract = metadata["theory_alignment_contract"]
    assert contract["mass_closure"] == "qe_conservative"
    assert "face_flux_limited_before_update" in contract["qe_conservative_transport"]
    assert metadata["step9a_gate_relevance"]["qe_flux_limiter_telemetry_serialized"] is True

    with np.load(out_dir / "state_final.npz") as data:
        assert data["q_e"].shape[0] > 0
