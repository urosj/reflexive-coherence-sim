#!/usr/bin/env python3
"""P31 Step 9A: voxel-v4 v22-core parity readiness smoke.

Step 9A does not compare fixed-dx v22 against voxels yet. It validates that the
voxel line has the minimum parity surfaces needed before that comparison:
v22-core-like phi/J/RK2/projection transport, periodic boundary option,
metric-mass diagnostics, and explicit level/depth telemetry.
"""

from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V4_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v4.py"
STEP7_SOURCE_DIR = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1" / "source_fields"
OUT = ROOT / "outputs" / "p31" / "step9a-voxel-v4-v22-core-parity-readiness-v1"
RUN_DIR = OUT / "runs"


def load_sim_v4():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v4_for_step9a", SIM_V4_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V4_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v4_for_step9a"] = module
    spec.loader.exec_module(module)
    return module


def run_row(sim, source_id: str, field_path: Path) -> dict[str, Any]:
    output_dir = RUN_DIR / f"{source_id}__v22_core_periodic_metric_projection"
    config = sim.VoxelV4Config(
        nx=32,
        ny=32,
        dx=1.0,
        dy=1.0,
        dt=0.05,
        steps=30,
        transport_mode="v22_core",
        boundary_mode="periodic",
        projection_mode="metric_mass",
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=0.20,
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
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
        split_mode="off",
        snapshot_interval=10,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    final = telemetry[-1]
    checks = {
        "transport_mode_v22_core": final["transport_mode"] == "v22_core",
        "periodic_boundary": final["boundary_mode"] == "periodic",
        "metric_projection": final["projection_mode"] == "metric_mass",
        "metric_mass_projected": final["metric_mass_rel_error"] <= 1.0e-9,
        "metric_and_qe_reported": "q_e_total" in final and "metric_mass_total" in final,
        "phi_j_flux_active": final["face_flux_l1"] > 0.0,
        "adaptive_depth_reported": bool(final["leaf_count_by_level"]) and bool(final["q_e_by_level"]),
        "refinement_depth_present": final["max_level"] >= 1 and "1" in final["leaf_count_by_level"],
        "level_flux_reported": "1" in final["flux_by_level"] and final["flux_by_level"]["1"] > 0.0,
        "event_surfaces_present": final["spark_candidate_count"] > 0 and final["split_pressure_candidate_count"] > 0,
    }
    if all(checks.values()):
        classification = "voxel_v4_v22_core_parity_ready_cpu_reference"
    elif checks["transport_mode_v22_core"] and checks["metric_mass_projected"] and checks["phi_j_flux_active"]:
        classification = "voxel_v4_v22_core_partial_parity_needs_depth_or_event_check"
    else:
        classification = "voxel_v4_v22_core_parity_not_ready"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": checks,
        "config": asdict(config),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "telemetry_steps": [row["step"] for row in telemetry],
        "final": final,
    }


def write_report(rows: list[dict[str, Any]], summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 9A - Voxel-v4 v22-Core Parity Readiness",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    lines.extend(f"{key}: {value}" for key, value in summary["class_counts"].items())
    lines.extend(["```", "", "Row diagnostics:"])
    for row in rows:
        final = row["final"]
        lines.extend(
            [
                "",
                f"## {row['source_id']}",
                "",
                "```text",
                row["classification"],
                f"metric_mass_rel_error: {final['metric_mass_rel_error']:.6e}",
                f"q_e_rel_error: {final['q_e_rel_error']:.6e}",
                f"face_flux_l1: {final['face_flux_l1']:.6e}",
                f"max_level: {final['max_level']}",
                f"leaf_count_by_level: {json.dumps(final['leaf_count_by_level'], sort_keys=True)}",
                f"q_e_by_level: {json.dumps(final['q_e_by_level'], sort_keys=True)}",
                f"metric_mass_by_level: {json.dumps(final['metric_mass_by_level'], sort_keys=True)}",
                f"flux_by_level: {json.dumps(final['flux_by_level'], sort_keys=True)}",
                f"spark_candidate_count: {final['spark_candidate_count']}",
                f"split_pressure_candidate_count: {final['split_pressure_candidate_count']}",
                "```",
            ]
        )
    lines.extend(
        [
            "",
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference parity-readiness only.",
            "No fixed-dx substrate conclusion, no CUDA readiness, no abundance, and no v22/v23 equivalence claim.",
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    sim = load_sim_v4()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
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
    if all(row["classification"] == "voxel_v4_v22_core_parity_ready_cpu_reference" for row in rows):
        classification = "step9a_voxel_v4_ready_for_bounded_dx_substrate_comparison_cpu_reference"
    elif any(row["classification"] == "voxel_v4_v22_core_parity_ready_cpu_reference" for row in rows):
        classification = "step9a_voxel_v4_mixed_parity_readiness_cpu_reference"
    else:
        classification = "step9a_voxel_v4_not_ready_for_dx_substrate_comparison"

    summary = {
        "schema_id": "p31_step9a_voxel_v4_parity_readiness_summary",
        "classification": classification,
        "class_counts": class_counts,
        "claim_boundary": (
            "Step 9A validates voxel-v4 parity-readiness surfaces only. It does not compare "
            "against v22 fixed-dx results and does not prove that fixed dx is or is not a good RC substrate."
        ),
        "rows": rows,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(rows, summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
