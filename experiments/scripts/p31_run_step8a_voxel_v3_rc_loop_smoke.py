#!/usr/bin/env python3
"""P31 Step 8A: voxel-v3 RC-loop structure smoke.

Step 8 showed that voxel-v2 could only support a metric-only active-carrier
claim. Step 8A validates simulation-voxel-v3 as the next substrate rung:
adaptive Hessian/curvature diagnostics, readback tensor term, raw operator
tensor, inverse-metric face flux, spark pressure, and split-pressure diagnostics
exist in the active-leaf voxel loop before Step 9 attempts split topology.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V3_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v3.py"
STEP7_SOURCE_DIR = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1" / "source_fields"
OUT = ROOT / "outputs" / "p31" / "step8a-voxel-v3-rc-loop-smoke-v1"
RUN_DIR = OUT / "runs"


def load_sim_v3():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v3_for_step8a", SIM_V3_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V3_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v3_for_step8a"] = module
    spec.loader.exec_module(module)
    return module


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def run_row(sim, source_id: str, field_path: Path) -> dict[str, Any]:
    output_dir = RUN_DIR / f"{source_id}__voxel_v3_rc_loop"
    config = sim.VoxelV3Config(
        nx=32,
        ny=32,
        dx=1.0,
        dy=1.0,
        dt=0.05,
        steps=30,
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.10,
        grad_beta=0.40,
        curvature_beta=0.20,
        readback_beta=0.60,
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        snapshot_interval=10,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    final = telemetry[-1]
    checks = {
        "mass_conserved": final["q_e_rel_error"] <= 1.0e-12,
        "hessian_active": final["hessian_norm_p95"] > 0.0,
        "readback_term_active": final["rb_term_trace_p95"] > 0.0,
        "operator_regularized": final["operator_det_k_min"] > 0.0,
        "spark_candidates_present": final["spark_candidate_count"] > 0,
        "split_pressure_candidates_present": final["split_pressure_candidate_count"] > 0,
        "refined_children_active": final["refined_child_active_leaf_count"] > 0,
        "refined_children_carry_flux": final["refined_child_flux_authority_total"] > 0.0,
    }
    if all(checks.values()):
        classification = "voxel_v3_rc_loop_ready_for_split_pressure_topology_tests_cpu_reference"
    elif checks["mass_conserved"] and checks["hessian_active"] and checks["readback_term_active"]:
        classification = "voxel_v3_rc_loop_structural_surfaces_present_but_gate_incomplete"
    else:
        classification = "voxel_v3_rc_loop_smoke_failed"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": checks,
        "config": asdict(config),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "telemetry_steps": [row["step"] for row in telemetry],
        "final": final,
    }


def main() -> None:
    sim = load_sim_v3()
    sources = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
        "legacy_blob_config_deterministic_seed2701",
    ]
    rows = []
    for source_id in sources:
        field_path = STEP7_SOURCE_DIR / f"{source_id}.npz"
        if not field_path.exists():
            raise FileNotFoundError(f"missing Step 7 source field: {field_path}")
        rows.append(run_row(sim, source_id, field_path))

    class_counts: dict[str, int] = {}
    for row in rows:
        class_counts[row["classification"]] = class_counts.get(row["classification"], 0) + 1
    all_ready = all(
        row["classification"] == "voxel_v3_rc_loop_ready_for_split_pressure_topology_tests_cpu_reference"
        for row in rows
    )
    if all_ready:
        overall = "step8a_voxel_v3_rc_loop_ready_for_step9_cpu_reference"
    else:
        overall = "step8a_voxel_v3_rc_loop_incomplete"

    summary = {
        "schema_id": "p31_step8a_voxel_v3_rc_loop_smoke_v1",
        "status": "completed_cpu_reference_v3_rc_loop_smoke",
        "classification": overall,
        "claim_boundary": (
            "Step 8A validates simulation-voxel-v3 loop structure only. It does "
            "not prove abundance, recurrent multiplication, CUDA readiness, or "
            "v22/v23 equivalence, and it does not execute splits."
        ),
        "source_count": len(rows),
        "class_counts": class_counts,
        "rows": rows,
        "next_step": {
            "step": "9",
            "title": "Split Without Manual Redistribution",
            "condition": (
                "Use simulation-voxel-v3, because Hessian/readback/operator/"
                "spark/split-pressure surfaces are now present."
            ),
        },
    }

    report_lines = [
        "# P31 Step 8A - Voxel-v3 RC Loop Smoke",
        "",
        "Classification:",
        "",
        "```text",
        overall,
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for cls, count in sorted(class_counts.items()):
        report_lines.append(f"{cls}: {count}")
    report_lines.extend(["```", "", "Row diagnostics:", ""])
    for row in rows:
        final = row["final"]
        report_lines.extend(
            [
                f"## {row['source_id']}",
                "",
                "```text",
                row["classification"],
                f"q_e_rel_error: {final['q_e_rel_error']:.6e}",
                f"hessian_norm_p95: {final['hessian_norm_p95']:.6e}",
                f"rb_term_trace_p95: {final['rb_term_trace_p95']:.6e}",
                f"operator_det_k_min: {final['operator_det_k_min']:.6e}",
                f"spark_candidate_count: {final['spark_candidate_count']}",
                f"split_pressure_candidate_count: {final['split_pressure_candidate_count']}",
                f"refinement_event_count: {final['refinement_event_count']}",
                f"refined_child_flux_authority_total: {final['refined_child_flux_authority_total']:.6e}",
                "```",
                "",
            ]
        )
    report_lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference v3 loop-structure validation only.",
            "No split execution, abundance, recurrent multiplication, CUDA readiness, or v22/v23 equivalence claim.",
            "```",
            "",
        ]
    )

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": overall, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
