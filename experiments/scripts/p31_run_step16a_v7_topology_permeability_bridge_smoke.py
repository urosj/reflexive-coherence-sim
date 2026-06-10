#!/usr/bin/env python3
"""P31 Step 16A/B: v7 topology permeability bridge smoke.

This is a small CPU/reference validation for the first topology-to-dynamics
bridge. It does not run v22/v23. It checks whether v7 can keep Q_E conserved
while turning daughter/owner topology into a conservative face-transport
surface with base/actual/tension telemetry.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v7.py"
OUT = ROOT / "outputs" / "p31" / "step16a-v7-topology-permeability-bridge-smoke-v1"


def load_sim_module():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v7", SIM_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v7"] = module
    spec.loader.exec_module(module)
    return module


def clean(final: dict[str, Any]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["flux_limited_fraction"]) <= 0.10
        and float(final["max_outflow_fraction"]) <= 1.25
    )


def classify(rows: list[dict[str, Any]]) -> tuple[str, str]:
    by_id = {row["row_id"]: row for row in rows}
    off = by_id["topology_off"]["final"]
    p25 = by_id["permeability_p25"]["final"]
    checks = {
        "clean_control": clean(off),
        "clean_permeability": clean(p25),
        "q_e_conserved": float(p25["q_e_rel_error"]) <= 1.0e-12,
        "owner_topology_faces_present": int(p25["topology_owner_boundary_face_count"]) > 0,
        "hard_barrier_removed": int(p25["split_barrier_face_count"]) == 0,
        "base_flux_attempt_present": float(p25["topology_boundary_base_flux_l1"]) > 0.0,
        "actual_flux_reduced": float(p25["topology_boundary_actual_flux_l1"]) < float(p25["topology_boundary_base_flux_l1"]),
        "topology_tension_present": float(p25["topology_boundary_tension_l1"]) > 0.0,
        "future_transport_differs": abs(float(p25["face_flux_l1"]) - float(off["face_flux_l1"])) > 1.0e-9,
    }
    if all(checks.values()):
        return (
            "step16a_v7_topology_permeability_bridge_smoke_pass",
            "v7 topology can act as a conservative face-local permeability surface. "
            "This supports the first topology-to-transport bridge only; it does not yet show "
            "topology readback or metric/operator coupling.",
        )
    return (
        "step16a_v7_topology_permeability_bridge_smoke_incomplete",
        "The v7 permeability bridge did not satisfy every clean smoke gate. Inspect checks before using it for Step 16C.",
    )


def main() -> None:
    sim = load_sim_module()
    OUT.mkdir(parents=True, exist_ok=True)
    base = sim.VoxelV7Config(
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
    variants = [
        (
            "topology_off",
            replace(base, topology_coupling_mode="off"),
        ),
        (
            "permeability_p25",
            replace(
                base,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.25,
                topology_owner_boundary_permeability=0.25,
            ),
        ),
        (
            "permeability_p50",
            replace(
                base,
                topology_coupling_mode="permeability_v1",
                topology_split_boundary_permeability=0.50,
                topology_owner_boundary_permeability=0.50,
            ),
        ),
    ]
    rows: list[dict[str, Any]] = []
    for row_id, config in variants:
        run_dir = OUT / "runs" / row_id
        _state, telemetry = sim.run_simulation(config, output_dir=run_dir)
        rows.append(
            {
                "row_id": row_id,
                "output_dir": str(run_dir.relative_to(ROOT)),
                "config": asdict(config),
                "final": telemetry[-1],
                "telemetry_steps": [int(row["step"]) for row in telemetry],
                "clean": clean(telemetry[-1]),
            }
        )

    classification, interpretation = classify(rows)
    summary = {
        "schema_id": "p31_step16a_v7_topology_permeability_bridge_smoke_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference topology-to-transport bridge smoke only",
        "classification": classification,
        "rows": rows,
        "interpretation": interpretation,
        "next_step": {
            "id": "Step 16B/C",
            "title": "Readback/tension bridge design after permeability smoke",
            "rationale": (
                "If conservative permeability produces topology tension and future transport differences, "
                "the next question is whether topology tension can enter readback without manual mass redistribution."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P31 Step 16A/B - v7 Topology Permeability Bridge Smoke",
        "",
        "Classification:",
        "",
        "```text",
        classification,
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        interpretation,
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        final = row["final"]
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                f"clean: {row['clean']}",
                f"q_e_rel_error: {final['q_e_rel_error']}",
                f"split_event_count: {final['split_event_count']}",
                f"split_barrier_face_count: {final['split_barrier_face_count']}",
                f"topology_owner_boundary_face_count: {final['topology_owner_boundary_face_count']}",
                f"topology_base_flux_l1: {final['topology_base_flux_l1']}",
                f"topology_actual_flux_l1: {final['topology_actual_flux_l1']}",
                f"topology_tension_l1: {final['topology_tension_l1']}",
                f"topology_boundary_base_flux_l1: {final['topology_boundary_base_flux_l1']}",
                f"topology_boundary_actual_flux_l1: {final['topology_boundary_actual_flux_l1']}",
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
