#!/usr/bin/env python3
"""P31 Step 24A: v8 scalable face-index readiness.

V7 validated relation-specific topology coupling, but its face table builder
still used an all-pairs adjacency search. That is acceptable for small
fixtures and unsuitable for 128/256/512 support-ecology comparison. Step 24A
validates the v8 indexed edge-interval face builder before any scientific
fixed-dx-vs-voxel comparison is attempted.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V7_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
SIM_V8_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v8.py"
OUT = ROOT / "outputs" / "p31" / "step24a-v8-scalable-face-index-readiness-v1"


def load_module(path: Path, name: str) -> Any:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def uniform_leaves(sim: Any, n: int) -> dict[int, Any]:
    leaves: dict[int, Any] = {}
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


def face_signature(face: Any) -> tuple[Any, ...]:
    return (
        int(face.left_leaf_id),
        None if face.right_leaf_id is None else int(face.right_leaf_id),
        str(face.axis),
        round(float(face.face_length), 12),
        round(float(face.center_distance), 12),
        str(face.boundary_type),
        str(face.topology_state),
    )


def expected_face_count(n: int, boundary_mode: str) -> int:
    if boundary_mode == "periodic":
        return 2 * n * n
    if boundary_mode == "closed":
        return (2 * n * (n - 1)) + (4 * n)
    raise ValueError(f"unsupported boundary_mode={boundary_mode!r}")


def run_parity(v7: Any, v8: Any, n: int, boundary_mode: str) -> dict[str, Any]:
    v7_config = v7.VoxelV7Config(nx=n, ny=n, boundary_mode=boundary_mode)
    v8_config = v8.VoxelV8Config(nx=n, ny=n, boundary_mode=boundary_mode)
    v7_start = time.perf_counter()
    v7_faces = v7.build_face_table(uniform_leaves(v7, n), v7_config)
    v7_elapsed = time.perf_counter() - v7_start
    v8_start = time.perf_counter()
    v8_faces = v8.build_face_table(uniform_leaves(v8, n), v8_config)
    v8_elapsed = time.perf_counter() - v8_start
    signatures_match = sorted(face_signature(face) for face in v7_faces) == sorted(
        face_signature(face) for face in v8_faces
    )
    return {
        "n": n,
        "boundary_mode": boundary_mode,
        "v7_face_count": len(v7_faces),
        "v8_face_count": len(v8_faces),
        "expected_face_count": expected_face_count(n, boundary_mode),
        "signatures_match": signatures_match,
        "v7_elapsed_seconds": v7_elapsed,
        "v8_elapsed_seconds": v8_elapsed,
        "speedup_factor": (v7_elapsed / v8_elapsed) if v8_elapsed > 0.0 else None,
        "passed": signatures_match
        and len(v7_faces) == len(v8_faces) == expected_face_count(n, boundary_mode),
    }


def run_v8_size(v8: Any, n: int, boundary_mode: str) -> dict[str, Any]:
    config = v8.VoxelV8Config(nx=n, ny=n, boundary_mode=boundary_mode)
    leaves = uniform_leaves(v8, n)
    start = time.perf_counter()
    faces = v8.build_face_table(leaves, config)
    elapsed = time.perf_counter() - start
    axis_counts = {
        "x": sum(1 for face in faces if face.axis == "x"),
        "y": sum(1 for face in faces if face.axis == "y"),
    }
    right_none_count = sum(1 for face in faces if face.right_leaf_id is None)
    boundary_counts: dict[str, int] = {}
    topology_counts: dict[str, int] = {}
    for face in faces:
        boundary_counts[face.boundary_type] = boundary_counts.get(face.boundary_type, 0) + 1
        topology_counts[face.topology_state] = topology_counts.get(face.topology_state, 0) + 1
    expected = expected_face_count(n, boundary_mode)
    periodic_right_ids_ok = boundary_mode != "periodic" or right_none_count == 0
    return {
        "n": n,
        "leaf_count": len(leaves),
        "face_count": len(faces),
        "expected_face_count": expected,
        "axis_counts": axis_counts,
        "right_leaf_id_none_count": right_none_count,
        "boundary_type_counts": boundary_counts,
        "topology_state_counts": topology_counts,
        "elapsed_seconds": elapsed,
        "faces_per_second": (len(faces) / elapsed) if elapsed > 0.0 else None,
        "passed": len(faces) == expected
        and axis_counts["x"] == expected // 2
        and axis_counts["y"] == expected // 2
        and periodic_right_ids_ok,
    }


def build_summary(args: argparse.Namespace) -> dict[str, Any]:
    v7 = load_module(SIM_V7_PATH, "simulation_voxel_v7_step24a")
    v8 = load_module(SIM_V8_PATH, "simulation_voxel_v8_step24a")
    parity = run_parity(v7, v8, int(args.parity_size), args.boundary_mode)
    rows = [run_v8_size(v8, int(n), args.boundary_mode) for n in args.sizes]
    all_passed = parity["passed"] and all(row["passed"] for row in rows)
    max_size = max(int(row["n"]) for row in rows)
    classification = (
        "step24a_v8_scalable_face_index_ready_for_512_support_ecology"
        if all_passed and max_size >= 512
        else "step24a_v8_scalable_face_index_readiness_incomplete"
    )
    return {
        "schema_id": "p31_step24a_v8_scalable_face_index_readiness_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "boundary_mode": args.boundary_mode,
        "parity_check": parity,
        "size_rows": rows,
        "checks": {
            "v7_v8_small_uniform_parity_passed": parity["passed"],
            "all_v8_size_rows_passed": all(row["passed"] for row in rows),
            "includes_128": any(int(row["n"]) == 128 for row in rows),
            "includes_256": any(int(row["n"]) == 256 for row in rows),
            "includes_512": any(int(row["n"]) == 512 for row in rows),
            "max_size": max_size,
        },
        "interpretation": (
            "v8 preserves v7 uniform face semantics in the bounded parity check and builds "
            "128/256/512 uniform periodic face graphs with expected counts. This removes "
            "the v7 all-pairs face-construction bottleneck for high-resolution support-ecology audits."
            if all_passed
            else "v8 face-index readiness is incomplete; do not use it for high-resolution comparison yet."
        ),
        "claim_ceiling": (
            "Implementation readiness only. Step 24A does not compare fixed dx and voxels, does not "
            "support a material-limiter claim, and does not add new topology/readback mechanics."
        ),
        "next_step": (
            "Step 24B should run the actual high-resolution support-ecology comparison: fixed-grid and "
            "voxel support-area masks, active-null masks, peak/body/ghost partitions, and relation-specific "
            "topology support under matched declared regimes."
        ),
    }


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24A - v8 Scalable Face-Index Readiness",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Parity check:",
        "",
        "```json",
        json.dumps(summary["parity_check"], indent=2, sort_keys=True),
        "```",
        "",
        "Size rows:",
        "",
        "```json",
        json.dumps(summary["size_rows"], indent=2, sort_keys=True),
        "```",
        "",
        "Claim ceiling:",
        "",
        "```text",
        summary["claim_ceiling"],
        "```",
        "",
        "Next step:",
        "",
        "```text",
        summary["next_step"],
        "```",
        "",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", type=int, nargs="+", default=[128, 256, 512])
    parser.add_argument("--parity-size", type=int, default=32)
    parser.add_argument("--boundary-mode", choices=["periodic", "closed"], default="periodic")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = build_summary(args)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": summary["classification"]}, indent=2))


if __name__ == "__main__":
    main()
