#!/usr/bin/env python3
"""P31 Step 12B/C: Q_E conservation and limiter-boundary audit for voxel v5."""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V5_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"
OUT = ROOT / "outputs" / "p31" / "step12b-qe-conservation-contract-v1"
RUN_DIR = OUT / "runs"


def load_sim_v5():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v5_for_step12b", SIM_V5_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V5_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v5_for_step12b"] = module
    spec.loader.exec_module(module)
    return module


def coarse_fine_face_count(state: Any) -> int:
    return sum(
        1
        for face in state.faces
        if face.boundary_type == "internal"
        and face.right_leaf_id is not None
        and state.leaves[face.left_leaf_id].level != state.leaves[int(face.right_leaf_id)].level
    )


def run_case(sim: Any, case_id: str, config: Any) -> dict[str, Any]:
    print(f"[step12b] running {case_id}", flush=True)
    output_dir = RUN_DIR / case_id
    state, telemetry = sim.run_simulation(config, output_dir=output_dir)
    final = telemetry[-1]
    checks = {
        "qe_conserved": final["q_e_rel_error"] <= 1.0e-12,
        "nonnegative": final["c_min"] >= 0.0 and min(leaf.q_e for leaf in state.leaves.values()) >= 0.0,
        "limiter_telemetry_present": all(
            key in final
            for key in (
                "max_outflow_fraction",
                "limited_leaf_count",
                "limited_face_count",
                "total_flux_before_limiting",
                "total_flux_after_limiting",
                "flux_limited_fraction",
                "dt_cfl_suggested",
            )
        ),
        "coarse_fine_faces_present_if_refined": (
            config.refinement_mode == "off" or coarse_fine_face_count(state) > 0
        ),
    }
    if not checks["qe_conserved"]:
        classification = "qe_conservation_contract_failure"
    elif final["flux_limited_fraction"] >= 0.50 or final["max_outflow_fraction"] >= 5.0:
        classification = "q_e_conserved_but_flux_limited_instability_boundary"
    elif final["limited_leaf_count"] > 0:
        classification = "q_e_conserved_with_bounded_limiter_activity"
    else:
        classification = "q_e_conserved_without_limiter_activity"
    return {
        "case_id": case_id,
        "classification": classification,
        "checks": checks,
        "config": asdict(config),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "telemetry_steps": [row["step"] for row in telemetry],
        "final": final,
        "coarse_fine_face_count": coarse_fine_face_count(state),
    }


def main() -> None:
    sim = load_sim_v5()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)

    cases = [
        (
            "closed_random_qe_conservative",
            sim.VoxelV5Config(
                nx=10,
                ny=10,
                init_mode="random",
                seed=123,
                steps=4,
                transport_mode="v22_core",
                boundary_mode="closed",
                mass_closure="qe_conservative",
                snapshot_interval=1,
            ),
        ),
        (
            "periodic_random_qe_conservative",
            sim.VoxelV5Config(
                nx=10,
                ny=10,
                init_mode="random",
                seed=456,
                steps=4,
                transport_mode="v22_core",
                boundary_mode="periodic",
                mass_closure="qe_conservative",
                snapshot_interval=1,
            ),
        ),
        (
            "coarse_fine_qe_conservative",
            sim.VoxelV5Config(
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
            ),
        ),
        (
            "overshoot_limiter_qe_conservative",
            sim.VoxelV5Config(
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
            ),
        ),
    ]

    rows = [run_case(sim, case_id, config) for case_id, config in cases]
    class_counts: dict[str, int] = {}
    for row in rows:
        class_counts[row["classification"]] = class_counts.get(row["classification"], 0) + 1

    all_qe_conserved = all(row["checks"]["qe_conserved"] and row["checks"]["nonnegative"] for row in rows)
    severe_boundary_count = class_counts.get("q_e_conserved_but_flux_limited_instability_boundary", 0)
    if all_qe_conserved and severe_boundary_count == 0:
        classification = "step12b_qe_conservation_contract_passes_with_bounded_limiter_activity"
    elif all_qe_conserved:
        classification = "step12b_qe_conservation_passes_but_instability_boundary_present"
    else:
        classification = "step12b_qe_conservation_contract_failure"

    summary = {
        "schema_id": "p31_step12b_qe_conservation_contract_summary",
        "status": "completed_cpu_reference_contract_audit",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "v5 integrator contract only; no fixed-dx substrate claim",
        "rows": rows,
        "next_step": {
            "id": "Step 12D",
            "title": "Rerun bounded Step 11 with v5",
            "rationale": (
                "The Q_E lane is now a valid conservation instrument if the rerun also tracks limiter severity."
            ),
        },
    }

    lines = [
        "# P31 Step 12B/C - Q_E Conservation Contract",
        "",
        "Classification:",
        "",
        "```text",
        classification,
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    lines.extend(f"{key}: {value}" for key, value in sorted(class_counts.items()))
    lines.extend(["```", "", "Rows:", ""])
    for row in rows:
        final = row["final"]
        lines.extend(
            [
                f"## {row['case_id']}",
                "",
                "```text",
                row["classification"],
                f"q_e_rel_error: {final['q_e_rel_error']:.6e}",
                f"c_min: {final['c_min']:.6e}",
                f"max_outflow_fraction: {final['max_outflow_fraction']:.6e}",
                f"limited_leaf_count: {final['limited_leaf_count']}",
                f"limited_face_count: {final['limited_face_count']}",
                f"flux_limited_fraction: {final['flux_limited_fraction']:.6e}",
                f"dt_cfl_suggested: {final['dt_cfl_suggested']:.6e}",
                f"coarse_fine_face_count: {row['coarse_fine_face_count']}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "This validates the v5 Q_E-conservative instrument. It does not promote a fixed-dx substrate claim.",
            "Rows with severe limiter dependence remain instability-boundary evidence.",
            "```",
            "",
        ]
    )

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
