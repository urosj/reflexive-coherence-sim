#!/usr/bin/env python3
"""P31 Step 16C: v7 topology-tension readback bridge smoke.

Step 16A/B showed that topology can act as conservative face-local
permeability. Step 16C asks whether the resulting topology boundary tension can
enter readback memory without changing Q_E or adding a source term.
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
OUT = ROOT / "outputs" / "p31" / "step16c-v7-topology-tension-readback-bridge-v1"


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


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def classify(rows: list[dict[str, Any]]) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    base = by_id["permeability_only"]["final"]
    low = by_id["readback_tension_w1"]["final"]
    high = by_id["readback_tension_w100"]["final"]
    low_deltas = {
        field: rel_delta(float(low[field]), float(base[field]))
        for field in ["rb_vector_norm_p95", "rb_term_trace_p95", "det_k_raw_mean", "face_flux_l1"]
    }
    high_deltas = {
        field: rel_delta(float(high[field]), float(base[field]))
        for field in ["rb_vector_norm_p95", "rb_term_trace_p95", "det_k_raw_mean", "face_flux_l1"]
    }
    checks = {
        "all_clean": all(clean(row["final"]) for row in rows),
        "topology_tension_present": float(base["topology_boundary_tension_l1"]) > 0.0,
        "unit_gain_signal_present": float(low["topology_readback_tension_signal_l1"]) > 0.0,
        "high_gain_signal_present": float(high["topology_readback_tension_signal_l1"]) > 0.0,
        "unit_gain_submaterial": abs(low_deltas["rb_vector_norm_p95"]) < 0.05
        and abs(low_deltas["rb_term_trace_p95"]) < 0.05,
        "high_gain_readback_material": abs(high_deltas["rb_vector_norm_p95"]) >= 0.10
        or abs(high_deltas["rb_term_trace_p95"]) >= 0.10,
        "future_transport_differs": abs(high_deltas["face_flux_l1"]) > 0.01,
    }
    if all(checks.values()):
        return (
            "step16c_v7_topology_tension_readback_bridge_gain_calibrated_pass",
            "Topology boundary tension can enter v7 readback memory without Q_E loss. "
            "At unit gain the effect is submaterial in this fixture; with explicit high gain it changes "
            "readback and later transport. This supports a readback channel, not a native/self-calibrated coupling yet.",
            {"checks": checks, "low_deltas_vs_permeability": low_deltas, "high_deltas_vs_permeability": high_deltas},
        )
    return (
        "step16c_v7_topology_tension_readback_bridge_incomplete",
        "The Step 16C smoke did not satisfy the gain-calibrated readback bridge gates.",
        {"checks": checks, "low_deltas_vs_permeability": low_deltas, "high_deltas_vs_permeability": high_deltas},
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
        topology_coupling_mode="permeability_v1",
        topology_split_boundary_permeability=0.25,
        topology_owner_boundary_permeability=0.25,
        snapshot_interval=1,
    )
    variants = [
        ("topology_off", replace(base, topology_coupling_mode="off")),
        ("permeability_only", replace(base, topology_readback_mode="off")),
        ("readback_tension_w1", replace(base, topology_readback_mode="tension_v1", topology_readback_tension_weight=1.0)),
        (
            "readback_tension_w100",
            replace(base, topology_readback_mode="tension_v1", topology_readback_tension_weight=100.0),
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

    classification, interpretation, diagnostics = classify(rows)
    summary = {
        "schema_id": "p31_step16c_v7_topology_tension_readback_bridge_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference topology-tension readback bridge smoke only",
        "classification": classification,
        "rows": rows,
        "diagnostics": diagnostics,
        "interpretation": interpretation,
        "next_step": {
            "id": "Step 16D",
            "title": "Topology tensor into K/g",
            "rationale": (
                "Step 16C shows the readback channel exists but is gain-sensitive. "
                "Step 16D can now test a separate explicit topology tensor into K/g, "
                "while retaining controls against permeability-only and readback-only modes."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P31 Step 16C - v7 Topology-Tension Readback Bridge",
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
        "Diagnostics:",
        "",
        "```json",
        json.dumps(diagnostics, indent=2, sort_keys=True),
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
                f"topology_boundary_tension_l1: {final['topology_boundary_tension_l1']}",
                f"topology_readback_tension_signal_l1: {final['topology_readback_tension_signal_l1']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"rb_term_trace_p95: {final['rb_term_trace_p95']}",
                f"det_k_raw_mean: {final['det_k_raw_mean']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
