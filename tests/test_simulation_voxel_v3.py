from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v3.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v3", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v3"] = module
    spec.loader.exec_module(module)
    return module


def test_uniform_field_keeps_rc_loop_quiet_and_conserves_mass() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV3Config(nx=8, ny=8, init_mode="uniform", steps=4, snapshot_interval=1)
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["q_e_rel_error"] < 1.0e-12
    assert final["face_flux_l1"] == 0.0
    assert final["hessian_norm_p95"] == 0.0
    assert final["rb_term_trace_p95"] == 0.0
    assert final["spark_candidate_count"] == 0
    assert final["split_pressure_candidate_count"] == 0
    assert final["operator_det_k_min"] > 0.0


def test_gaussian_field_activates_hessian_readback_operator_and_event_surfaces() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV3Config(nx=16, ny=16, steps=6, snapshot_interval=2)
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["q_e_rel_error"] < 1.0e-12
    assert final["face_flux_l1"] > 0.0
    assert final["hessian_norm_p95"] > 0.0
    assert final["rb_term_trace_p95"] > 0.0
    assert final["det_k_raw_mean"] > 0.0
    assert final["operator_det_k_min"] > 0.0
    assert final["spark_candidate_count"] > 0
    assert final["split_pressure_candidate_count"] > 0


def test_cli_serializes_v3_rc_loop_surfaces(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v3-run"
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
            "--snapshot-interval",
            "2",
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
    assert payload["schema_id"] == "simulation_voxel_v3"
    assert payload["final"]["q_e_rel_error"] < 1.0e-12
    assert payload["final"]["refined_child_flux_authority_total"] > 0.0

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v3"
    gate = metadata["step8a_gate_relevance"]
    assert gate["hessian_fields_serialized"] is True
    assert gate["readback_term_serialized"] is True
    assert gate["operator_tensor_serialized"] is True
    assert gate["spark_split_pressure_serialized"] is True
    assert gate["split_execution"] is False

    leaf_rows = [
        json.loads(line)
        for line in (out_dir / "leaf_table.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert any(abs(row["rb_x"]) > 0.0 or abs(row["rb_y"]) > 0.0 for row in leaf_rows)
    assert any(row["spark_score"] > 0.0 for row in leaf_rows)
    assert any(row["split_pressure"] > 0.0 for row in leaf_rows)

    with np.load(out_dir / "state_final.npz") as data:
        assert data["leaf_id"].shape == (len(leaf_rows),)
        assert data["hessian_xx"].shape == (len(leaf_rows),)
        assert data["rb_term_xx"].shape == (len(leaf_rows),)
        assert data["k_raw_xx"].shape == (len(leaf_rows),)
        assert data["g_xx"].shape == (len(leaf_rows),)
        assert data["spark_score"].shape == (len(leaf_rows),)


def test_split_execution_partitions_existing_leaves_without_moving_mass(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v3-split-run"
    result = subprocess.run(
        [
            sys.executable,
            str(SIM_PATH),
            "--nx",
            "12",
            "--ny",
            "12",
            "--steps",
            "8",
            "--snapshot-interval",
            "4",
            "--refinement-mode",
            "quadtree",
            "--refinement-trigger",
            "density_gradient_flux_split",
            "--refinement-max-events-per-step",
            "2",
            "--split-mode",
            "execute",
            "--split-start-step",
            "4",
            "--output-dir",
            str(out_dir),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    payload = json.loads(result.stdout)
    final = payload["final"]
    assert final["q_e_rel_error"] < 1.0e-12
    assert final["split_event_count"] == 1
    assert final["split_barrier_face_count"] > 0
    assert final["split_owned_leaf_count"] > 0
    assert final["split_daughter_q_balance"] > 0.0

    split_rows = [
        json.loads(line)
        for line in (out_dir / "split_events.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(split_rows) == 1
    event = split_rows[0]
    assert event["mass_partition_mode"] == "existing_leaf_ownership_no_q_move"
    assert event["topology_mutation"] == "cross_daughter_faces_become_split_barriers"
    assert event["q_e_conservation_error"] < 1.0e-12
    assert event["daughter_a_leaf_count"] > 0
    assert event["daughter_b_leaf_count"] > 0

    face_rows = [
        json.loads(line)
        for line in (out_dir / "face_table.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    barrier_rows = [row for row in face_rows if row["boundary_type"] == "split_barrier"]
    assert barrier_rows
    assert all(row["face_flux"] == 0.0 for row in barrier_rows)

    with np.load(out_dir / "state_final.npz") as data:
        assert "split_owner" in data.files
        assert np.count_nonzero(data["split_owner"] != "none") == final["split_owned_leaf_count"]
