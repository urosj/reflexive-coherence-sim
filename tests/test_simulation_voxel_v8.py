from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIM_V7_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
SIM_V8_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v8.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _load_v7():
    return _load_module(SIM_V7_PATH, "simulation_voxel_v7_for_v8_tests")


def _load_v8():
    return _load_module(SIM_V8_PATH, "simulation_voxel_v8_for_tests")


def _uniform_leaves(sim, n: int):
    leaves = {}
    leaf_id = 0
    for j in range(n):
        for i in range(n):
            leaves[leaf_id] = sim.Leaf(
                leaf_id=leaf_id,
                parent_id=None,
                level=0,
                x0=float(i),
                y0=float(j),
                dx=1.0,
                dy=1.0,
                q_e=1.0,
            )
            leaf_id += 1
    return leaves


def _face_signature(face):
    right_id = None if face.right_leaf_id is None else int(face.right_leaf_id)
    return (
        int(face.left_leaf_id),
        right_id,
        face.axis,
        round(float(face.face_length), 12),
        round(float(face.center_distance), 12),
        face.boundary_type,
        face.topology_state,
    )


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
    return sim.VoxelV8Config(**values)


def test_v8_face_builder_matches_v7_uniform_periodic_16() -> None:
    v7 = _load_v7()
    v8 = _load_v8()
    v7_config = v7.VoxelV7Config(nx=16, ny=16, boundary_mode="periodic")
    v8_config = v8.VoxelV8Config(nx=16, ny=16, boundary_mode="periodic")
    v7_faces = v7.build_face_table(_uniform_leaves(v7, 16), v7_config)
    v8_faces = v8.build_face_table(_uniform_leaves(v8, 16), v8_config)

    assert len(v8_faces) == len(v7_faces) == 2 * 16 * 16
    assert sorted(_face_signature(face) for face in v8_faces) == sorted(
        _face_signature(face) for face in v7_faces
    )


def test_v8_uniform_periodic_face_builder_scales_to_128() -> None:
    sim = _load_v8()
    n = 128
    config = sim.VoxelV8Config(nx=n, ny=n, boundary_mode="periodic")
    faces = sim.build_face_table(_uniform_leaves(sim, n), config)

    assert len(faces) == 2 * n * n
    assert sum(1 for face in faces if face.axis == "x") == n * n
    assert sum(1 for face in faces if face.axis == "y") == n * n
    assert all(face.right_leaf_id is not None for face in faces)


def test_v8_permeability_mode_preserves_topology_coupling_smoke() -> None:
    sim = _load_v8()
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
    assert final["q_e_rel_error"] < 1.0e-12
