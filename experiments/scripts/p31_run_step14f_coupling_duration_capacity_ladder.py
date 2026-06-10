#!/usr/bin/env python3
"""P31 Step 14F: v6 coupling duration/capacity ladder.

Step 14E showed that the balanced two-pole source expresses a selectable but
submaterial owner-boundary transport consequence. Step 14F tests whether that
effect accumulates under a longer clean post-split window or higher
daughter-local refinement budget.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import importlib.util
import json
import os
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_V6_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v6.py"
STEP13_PATH = ROOT / "experiments" / "scripts" / "p31_run_step13_split_preparing_geometry_panel.py"
HELPER_PATH = ROOT / "experiments" / "scripts" / "p31_run_step12d_bounded_dx_substrate_comparison_v5.py"
OUT = ROOT / "outputs" / "p31" / "step14f-coupling-duration-capacity-ladder-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

SOURCE_ID = "p30_balanced_two_pole_neck"
DOMAIN_SIZE = 32.0
N = 32
DX = DOMAIN_SIZE / N
DT = 0.00078125
SPLIT_SUPPORT_QUANTILE = 0.85
SATURATION_INVALID_FLUX_LIMITED_FRACTION = 0.10
SATURATION_INVALID_MAX_OUTFLOW = 1.25


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_source() -> Path:
    step13 = load_module(f"p31_step13_sources_step14f_{os.getpid()}", STEP13_PATH)
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    path = SOURCE_DIR / f"{SOURCE_ID}__n{N}.npz"
    np.savez_compressed(path, C0=step13.build_source_field(SOURCE_ID, N))
    return path


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
    }


def run_row(row_spec: dict[str, Any]) -> dict[str, Any]:
    sim = load_module(f"simulation_voxel_v6_step14f_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14f_{os.getpid()}", HELPER_PATH)
    variant_id = row_spec["variant_id"]
    branch = row_spec["branch"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{SOURCE_ID}__{variant_id}__{branch}"
    output_dir = RUN_DIR / row_id
    coupling_mode = "daughter_local_refinement_v1" if branch == "daughter_local" else "off"
    config = sim.VoxelV6Config(
        nx=N,
        ny=N,
        dx=DX,
        dy=DX,
        dt=DT,
        steps=int(row_spec["steps"]),
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        projection_mode="off",
        lam_pot=0.50,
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
        refinement_max_events_per_step=int(row_spec["refinement_max_events_per_step"]),
        refinement_max_level=3,
        split_mode="execute",
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=SPLIT_SUPPORT_QUANTILE,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode=coupling_mode,
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=1,
    )
    print(f"[step14F] running {row_id}", flush=True)
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = helpers.load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = helpers.load_jsonl(output_dir / "face_table.jsonl")
    coupling_active_rows = [row for row in telemetry if row["split_coupling_active"]]
    both_owner_rows = [
        row for row in coupling_active_rows
        if row["split_coupling_refined_by_owner"].get("split0_daughter_a", 0) > 0
        and row["split_coupling_refined_by_owner"].get("split0_daughter_b", 0) > 0
    ]
    return {
        "row_id": row_id,
        "variant_id": variant_id,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "final": telemetry[-1],
        "limiter": limiter_series(telemetry),
        "carrier_metrics": helpers.carrier_metrics(leaf_rows, face_rows),
        "coupling": {
            "active_row_count": len(coupling_active_rows),
            "both_owner_active_row_count": len(both_owner_rows),
            "total_coupling_refinements": sum(int(row["split_coupling_refined_leaf_count"]) for row in coupling_active_rows),
            "max_owner_boundary_barriers": max(int(row["split_owner_boundary_barrier_face_count"]) for row in telemetry),
            "max_owned_leaf_count": max(int(row["split_owned_leaf_count"]) for row in telemetry),
        },
    }


def row_clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and row["limiter"]["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def classify_variant(variant_id: str, rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    barrier = rows["barrier_only"]
    daughter = rows["daughter_local"]
    clean_pair = row_clean(barrier) and row_clean(daughter)
    split_pair = int(barrier["final"]["split_event_count"]) > 0 and int(daughter["final"]["split_event_count"]) > 0
    daughter_coupled = daughter["coupling"]["both_owner_active_row_count"] > 0
    owner_retention_gain = int(daughter["final"]["split_owned_leaf_count"]) - int(barrier["final"]["split_owned_leaf_count"])
    owner_barrier_gain = int(daughter["final"]["split_owner_boundary_barrier_face_count"]) - int(barrier["final"]["split_owner_boundary_barrier_face_count"])
    flux_delta = rel_delta(float(daughter["final"]["face_flux_l1"]), float(barrier["final"]["face_flux_l1"]))
    if not clean_pair:
        classification = "coupling_duration_capacity_limiter_or_conservation_invalid"
    elif not split_pair:
        classification = "coupling_duration_capacity_split_not_matched"
    elif daughter_coupled and abs(flux_delta) >= 0.10:
        classification = "coupling_duration_capacity_material_transport_consequence"
    elif daughter_coupled and owner_barrier_gain > 0:
        classification = "coupling_duration_capacity_submaterial_boundary_consequence"
    elif daughter_coupled:
        classification = "coupling_duration_capacity_label_topology_only"
    else:
        classification = "coupling_duration_capacity_no_coupling"
    return {
        "variant_id": variant_id,
        "classification": classification,
        "checks": {
            "clean_pair": clean_pair,
            "split_pair": split_pair,
            "daughter_coupled": daughter_coupled,
        },
        "comparisons": {
            "owner_retention_gain": owner_retention_gain,
            "owner_barrier_gain": owner_barrier_gain,
            "daughter_vs_barrier_face_flux_l1_rel_delta": flux_delta,
            "daughter_total_coupling_refinements": daughter["coupling"]["total_coupling_refinements"],
            "daughter_both_owner_active_row_count": daughter["coupling"]["both_owner_active_row_count"],
            "barrier_split_owned_leaf_count": int(barrier["final"]["split_owned_leaf_count"]),
            "daughter_split_owned_leaf_count": int(daughter["final"]["split_owned_leaf_count"]),
            "barrier_owner_boundary_face_count": int(barrier["final"]["split_owner_boundary_barrier_face_count"]),
            "daughter_owner_boundary_face_count": int(daughter["final"]["split_owner_boundary_barrier_face_count"]),
        },
    }


def classify_overall(variant_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in variant_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("coupling_duration_capacity_material_transport_consequence", 0):
        return "step14f_duration_capacity_material_transport_consequence_candidate", counts
    if counts.get("coupling_duration_capacity_submaterial_boundary_consequence", 0):
        return "step14f_duration_capacity_remains_submaterial_boundary_consequence", counts
    return "step14f_duration_capacity_no_boundary_consequence_gain", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14F - Coupling Duration/Capacity Ladder",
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
    for key, value in sorted(summary["class_counts"].items()):
        lines.append(f"{key}: {value}")
    lines.extend(["```", "", "Variants:", ""])
    for item in summary["variant_classes"]:
        c = item["comparisons"]
        lines.extend(
            [
                f"## {item['variant_id']}",
                "",
                "```text",
                item["classification"],
                f"clean_pair: {item['checks']['clean_pair']}",
                f"split_pair: {item['checks']['split_pair']}",
                f"daughter_coupled: {item['checks']['daughter_coupled']}",
                f"owner_retention_gain: {c['owner_retention_gain']}",
                f"owner_barrier_gain: {c['owner_barrier_gain']}",
                f"daughter_vs_barrier_face_flux_l1_rel_delta: {c['daughter_vs_barrier_face_flux_l1_rel_delta']:.6e}",
                f"daughter_total_coupling_refinements: {c['daughter_total_coupling_refinements']}",
                "```",
                "",
            ]
        )
    lines.extend(["Interpretation:", "", "```text", summary["interpretation"], "```", ""])
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-workers", type=int, default=8)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    variants = [
        {"variant_id": "post10_events8", "steps": 30, "refinement_max_events_per_step": 8},
        {"variant_id": "post20_events8", "steps": 40, "refinement_max_events_per_step": 8},
        {"variant_id": "post20_events12", "steps": 40, "refinement_max_events_per_step": 12},
        {"variant_id": "post30_events8", "steps": 50, "refinement_max_events_per_step": 8},
    ]
    branches = ["barrier_only", "daughter_local"]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_path = write_source()
    row_specs = [
        {**variant, "branch": branch, "field_path": str(field_path)}
        for variant in variants
        for branch in branches
    ]
    max_workers = max(8, int(args.max_workers))
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(run_row, spec) for spec in row_specs]
        for future in as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: row["row_id"])
    grouped: dict[str, dict[str, dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(row["variant_id"], {})[row["branch"]] = row
    variant_classes = [classify_variant(variant["variant_id"], grouped[variant["variant_id"]]) for variant in variants]
    classification, class_counts = classify_overall(variant_classes)
    if classification == "step14f_duration_capacity_material_transport_consequence_candidate":
        interpretation = "Longer or higher-capacity clean coupling created a material transport consequence candidate."
    elif classification == "step14f_duration_capacity_remains_submaterial_boundary_consequence":
        interpretation = (
            "More post-split duration/capacity did not lift the v6 owner-boundary consequence into material transport. "
            "The v6 mechanism appears to naturalize daughter-local topology, not transport/readback consequence."
        )
    else:
        interpretation = "Duration/capacity did not preserve the Step 14E owner-boundary consequence."
    summary = {
        "schema_id": "p31_step14f_coupling_duration_capacity_ladder_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "source_id": SOURCE_ID,
            "dt": DT,
            "variants": variants,
            "branches": branches,
        },
        "variant_classes": variant_classes,
        "rows": rows,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
