#!/usr/bin/env python3
"""P31 Step 16D: v7 topology tensor into K/g smoke.

Step 16B showed topology can act on conservative face transport. Step 16C
showed topology tension can enter readback when explicitly amplified. Step 16D
tests the separate operator bridge: topology boundary tension aggregated along
face normals enters K_raw as an explicit tensor contribution.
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
OUT = ROOT / "outputs" / "p31" / "step16d-v7-topology-tensor-metric-bridge-v1"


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
        and float(final["det_k_raw_negative_fraction"]) == 0.0
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


FIELDS = [
    "topology_tensor_norm_max",
    "topology_tensor_trace_max",
    "det_k_raw_mean",
    "operator_det_k_mean",
    "operator_det_k_min",
    "split_pressure_max",
    "face_flux_l1",
    "rb_vector_norm_p95",
    "rb_term_trace_p95",
]


def classify(rows: list[dict[str, Any]]) -> tuple[str, str, dict[str, Any]]:
    by_id = {row["row_id"]: row for row in rows}
    base = by_id["permeability_only"]["final"]
    metric_w1 = by_id["metric_tensor_w1"]["final"]
    metric_w100 = by_id["metric_tensor_w100"]["final"]
    combined = by_id["combined_readback_w100_metric_w100"]["final"]
    deltas = {
        row_id: {field: rel_delta(float(row["final"][field]), float(base[field])) for field in FIELDS}
        for row_id, row in by_id.items()
        if row_id != "permeability_only"
    }
    checks = {
        "all_clean": all(clean(row["final"]) for row in rows),
        "topology_tension_present": float(base["topology_boundary_tension_l1"]) > 0.0,
        "unit_metric_tensor_present": float(metric_w1["topology_tensor_norm_max"]) > 0.0,
        "unit_metric_submaterial": abs(deltas["metric_tensor_w1"]["operator_det_k_mean"]) < 0.05,
        "high_metric_tensor_present": float(metric_w100["topology_tensor_norm_max"]) > 0.0,
        "high_metric_operator_material": abs(deltas["metric_tensor_w100"]["operator_det_k_mean"]) >= 0.10,
        "high_metric_future_transport_changed": abs(deltas["metric_tensor_w100"]["face_flux_l1"]) > 0.001,
        "combined_operator_material": abs(deltas["combined_readback_w100_metric_w100"]["operator_det_k_mean"]) >= 0.10,
        "combined_readback_material": abs(deltas["combined_readback_w100_metric_w100"]["rb_vector_norm_p95"]) >= 0.10,
    }
    if all(checks.values()):
        return (
            "step16d_v7_topology_tensor_metric_bridge_gain_calibrated_pass",
            "Topology boundary tension can enter K_raw/g through an explicit tensor without Q_E loss. "
            "Unit-gain tensor coupling is submaterial in this fixture; high gain creates a material operator change "
            "and a smaller later transport change. This supports an operator bridge, not native/self-calibrated topology geometry.",
            {"checks": checks, "deltas_vs_permeability": deltas},
        )
    return (
        "step16d_v7_topology_tensor_metric_bridge_incomplete",
        "The Step 16D smoke did not satisfy the gain-calibrated operator bridge gates.",
        {"checks": checks, "deltas_vs_permeability": deltas},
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
        ("permeability_only", base),
        ("readback_tension_w100", replace(base, topology_readback_mode="tension_v1", topology_readback_tension_weight=100.0)),
        ("metric_tensor_w1", replace(base, topology_metric_mode="tension_tensor_v1", topology_metric_tensor_weight=1.0)),
        ("metric_tensor_w100", replace(base, topology_metric_mode="tension_tensor_v1", topology_metric_tensor_weight=100.0)),
        (
            "combined_readback_w100_metric_w100",
            replace(
                base,
                topology_readback_mode="tension_v1",
                topology_readback_tension_weight=100.0,
                topology_metric_mode="tension_tensor_v1",
                topology_metric_tensor_weight=100.0,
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

    classification, interpretation, diagnostics = classify(rows)
    summary = {
        "schema_id": "p31_step16d_v7_topology_tensor_metric_bridge_summary",
        "status": "completed",
        "claim_ceiling": "P31 CPU/reference topology tensor into K/g bridge smoke only",
        "classification": classification,
        "rows": rows,
        "diagnostics": diagnostics,
        "interpretation": interpretation,
        "next_step": {
            "id": "Step 16E or Step 17",
            "title": "Close v7 bridge ladder or test reusable regime",
            "rationale": (
                "Step 16B-D now establish explicit topology-to-transport, topology-to-readback, and "
                "topology-to-K/g channels. The next methodological choice is whether to close the bridge ladder "
                "with a combined classifier or start searching for lower-gain/native regimes."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P31 Step 16D - v7 Topology Tensor Metric Bridge",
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
                f"topology_tensor_norm_max: {final['topology_tensor_norm_max']}",
                f"topology_tensor_trace_max: {final['topology_tensor_trace_max']}",
                f"det_k_raw_mean: {final['det_k_raw_mean']}",
                f"operator_det_k_mean: {final['operator_det_k_mean']}",
                f"operator_det_k_min: {final['operator_det_k_min']}",
                f"split_pressure_max: {final['split_pressure_max']}",
                f"rb_vector_norm_p95: {final['rb_vector_norm_p95']}",
                f"rb_term_trace_p95: {final['rb_term_trace_p95']}",
                f"face_flux_l1: {final['face_flux_l1']}",
                "```",
                "",
            ]
        )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
