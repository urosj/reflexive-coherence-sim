from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v4.py"


def _load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v4", SIM_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v4"] = module
    spec.loader.exec_module(module)
    return module


def test_v22_core_uniform_field_is_flux_quiet_and_metric_projected() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV4Config(
        nx=8,
        ny=8,
        init_mode="uniform",
        steps=3,
        transport_mode="v22_core",
        boundary_mode="periodic",
        projection_mode="metric_mass",
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["transport_mode"] == "v22_core"
    assert final["boundary_mode"] == "periodic"
    assert final["projection_mode"] == "metric_mass"
    assert final["face_flux_l1"] == 0.0
    assert final["metric_mass_rel_error"] < 1.0e-12
    assert final["spark_candidate_count"] == 0
    assert final["split_pressure_candidate_count"] == 0
    assert final["leaf_count_by_level"] == {"0": 64}


def test_v22_core_gaussian_activates_phi_flux_and_depth_telemetry() -> None:
    sim = _load_sim_module()
    config = sim.VoxelV4Config(
        nx=12,
        ny=12,
        steps=5,
        transport_mode="v22_core",
        boundary_mode="periodic",
        projection_mode="metric_mass",
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_max_events_per_step=2,
        refinement_max_level=1,
        snapshot_interval=1,
    )
    _, rows = sim.run_simulation(config)
    final = rows[-1]

    assert final["metric_mass_rel_error"] < 1.0e-9
    assert final["face_flux_l1"] > 0.0
    assert final["refinement_event_count"] > 0
    assert "1" in final["leaf_count_by_level"]
    assert final["area_by_level"]["1"] > 0.0
    assert final["q_e_by_level"]["1"] > 0.0
    assert final["metric_mass_by_level"]["1"] > 0.0
    assert final["flux_by_level"]["1"] > 0.0


def test_cli_serializes_v4_parity_surfaces(tmp_path: Path) -> None:
    out_dir = tmp_path / "voxel-v4-run"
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
            "--projection-mode",
            "metric_mass",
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
    assert payload["schema_id"] == "simulation_voxel_v4"
    assert payload["final"]["metric_mass_rel_error"] < 1.0e-9

    metadata = json.loads((out_dir / "metadata.json").read_text(encoding="utf-8"))
    assert metadata["simulator_lineage"] == "simulation-voxel-v4"
    gate = metadata["step9a_gate_relevance"]
    assert gate["v22_core_transport_mode_available"] is True
    assert gate["metric_mass_diagnostics_serialized"] is True
    assert gate["level_depth_telemetry_serialized"] is True

    leaf_rows = [
        json.loads(line)
        for line in (out_dir / "leaf_table.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert any(abs(row["phi"]) > 0.0 for row in leaf_rows)
    assert any(abs(row["j_x"]) > 0.0 or abs(row["j_y"]) > 0.0 for row in leaf_rows)

    with np.load(out_dir / "state_final.npz") as data:
        assert data["leaf_id"].shape == (len(leaf_rows),)
        assert data["phi"].shape == (len(leaf_rows),)
        assert data["j_x"].shape == (len(leaf_rows),)
        assert data["j_y"].shape == (len(leaf_rows),)
