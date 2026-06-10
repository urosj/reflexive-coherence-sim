from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v7", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v7"] = module
    spec.loader.exec_module(module)
    return module


def _split_config(sim, **overrides):
    values = dict(
        nx=16,
        ny=16,
        steps=7,
        dt=0.001,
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
        refinement_max_level=2,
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
    values.update(overrides)
    return sim.VoxelV7Config(**values)


def test_default_topology_coupling_off_keeps_hard_split_barrier() -> None:
    sim = _load_sim_module()
    _, rows = sim.run_simulation(_split_config(sim, topology_coupling_mode="off"))
    final = rows[-1]

    assert final["topology_coupling_mode"] == "off"
    assert final["split_event_count"] == 1
    assert final["split_barrier_face_count"] > 0
    assert final["topology_tension_l1"] == 0.0
    assert final["q_e_rel_error"] < 1.0e-12


def test_permeability_mode_turns_split_topology_into_conservative_transport_surface() -> None:
    sim = _load_sim_module()
    _, rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
        )
    )
    final = rows[-1]

    assert final["topology_coupling_mode"] == "permeability_v1"
    assert final["split_event_count"] == 1
    assert final["split_barrier_face_count"] == 0
    assert final["topology_owner_boundary_face_count"] > 0
    assert final["topology_boundary_base_flux_l1"] > 0.0
    assert final["topology_boundary_actual_flux_l1"] < final["topology_boundary_base_flux_l1"]
    assert final["topology_boundary_tension_l1"] > 0.0
    assert final["topology_permeability_min"] == 0.25
    assert final["q_e_rel_error"] < 1.0e-12


def test_permeability_mode_changes_future_transport_relative_to_topology_disabled_control() -> None:
    sim = _load_sim_module()
    _, off_rows = sim.run_simulation(_split_config(sim, topology_coupling_mode="off"))
    _, on_rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
        )
    )

    assert on_rows[-1]["q_e_rel_error"] < 1.0e-12
    assert off_rows[-1]["q_e_rel_error"] < 1.0e-12
    assert abs(on_rows[-1]["face_flux_l1"] - off_rows[-1]["face_flux_l1"]) > 1.0e-9


def test_topology_tension_readback_changes_readback_without_qe_loss() -> None:
    sim = _load_sim_module()
    _, permeability_rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
        )
    )
    _, readback_rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
            topology_readback_mode="tension_v1",
            topology_readback_tension_weight=100.0,
        )
    )
    permeability = permeability_rows[-1]
    readback = readback_rows[-1]

    assert readback["q_e_rel_error"] < 1.0e-12
    assert readback["topology_boundary_tension_l1"] > 0.0
    assert readback["topology_readback_tension_signal_l1"] > 0.0
    assert abs(readback["rb_vector_norm_p95"] - permeability["rb_vector_norm_p95"]) > 1.0e-9
    assert abs(readback["rb_term_trace_p95"] - permeability["rb_term_trace_p95"]) > 1.0e-12


def test_topology_tension_metric_tensor_changes_operator_without_qe_loss() -> None:
    sim = _load_sim_module()
    _, permeability_rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
        )
    )
    _, metric_rows = sim.run_simulation(
        _split_config(
            sim,
            topology_coupling_mode="permeability_v1",
            topology_split_boundary_permeability=0.25,
            topology_owner_boundary_permeability=0.25,
            topology_metric_mode="tension_tensor_v1",
            topology_metric_tensor_weight=100.0,
        )
    )
    permeability = permeability_rows[-1]
    metric = metric_rows[-1]

    assert metric["q_e_rel_error"] < 1.0e-12
    assert metric["topology_boundary_tension_l1"] > 0.0
    assert metric["topology_tensor_norm_max"] > 0.0
    assert metric["topology_tensor_trace_max"] > 0.0
    assert abs(metric["operator_det_k_mean"] - permeability["operator_det_k_mean"]) > 1.0e-4
    assert abs(metric["face_flux_l1"] - permeability["face_flux_l1"]) > 1.0e-3


def test_cli_serializes_v7_topology_coupling_surfaces(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v7-run"
    result = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "12",
            "--ny",
            "12",
            "--steps",
            "4",
            "--dt",
            "0.001",
            "--transport-mode",
            "v22_core",
            "--boundary-mode",
            "periodic",
            "--mass-closure",
            "qe_conservative",
            "--init-mode",
            "multi_gaussian",
            "--background",
            "0.45",
            "--amplitude",
            "0.10",
            "--refinement-mode",
            "quadtree",
            "--refinement-trigger",
            "density_gradient_flux_split",
            "--refinement-max-events-per-step",
            "4",
            "--refinement-max-level",
            "2",
            "--split-mode",
            "execute",
            "--split-start-step",
            "2",
            "--split-min-leaf-count",
            "4",
            "--no-split-freeze-refinement-after-execute",
            "--split-coupling-mode",
            "daughter_local_refinement_v1",
            "--topology-coupling-mode",
            "permeability_v1",
            "--topology-split-boundary-permeability",
            "0.25",
            "--topology-owner-boundary-permeability",
            "0.25",
            "--topology-readback-mode",
            "tension_v1",
            "--topology-metric-mode",
            "tension_tensor_v1",
            "--topology-metric-tensor-weight",
            "100",
            "--output-dir",
            str(out_dir),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    payload = json.loads(result.stdout)
    assert payload["schema_id"] == "simulation_voxel_v7"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12
    assert payload["final"]["topology_coupling_mode"] == "permeability_v1"

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v7"
    assert metadata["step9a_gate_relevance"]["topology_coupling_telemetry_serialized"] is True
    assert metadata["step9a_gate_relevance"]["topology_readback_telemetry_serialized"] is True
    assert metadata["step9a_gate_relevance"]["topology_metric_telemetry_serialized"] is True
    with (out_dir / "face_table.jsonl").open("r", encoding="utf-8") as handle:
        first_face = json.loads(next(handle))
    assert "topology_state" in first_face
    assert "base_face_flux" in first_face
    with np.load(out_dir / "state_final.npz") as data:
        assert "topo_tensor_xx" in data.files
