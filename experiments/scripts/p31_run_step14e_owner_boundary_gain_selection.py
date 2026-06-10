#!/usr/bin/env python3
"""P31 Step 14E: owner-boundary gain selection under clean v6 coupling.

Step 14D showed that v6 ownership retention becomes transport-relevant only
when it creates additional owner-boundary barrier faces. Step 14E varies the
split support quantile under the clean dt=0.00078125 envelope to test whether
that owner-boundary gain is selectable without changing source geometry.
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
OUT = ROOT / "outputs" / "p31" / "step14e-owner-boundary-gain-selection-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
N = 32
DX = DOMAIN_SIZE / N
DT = 0.00078125
STEPS = 30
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


def write_sources(source_ids: list[str]) -> dict[str, Path]:
    step13 = load_module(f"p31_step13_sources_step14e_{os.getpid()}", STEP13_PATH)
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for source_id in source_ids:
        field = step13.build_source_field(source_id, N)
        path = SOURCE_DIR / f"{source_id}__n{N}.npz"
        np.savez_compressed(path, C0=field)
        paths[source_id] = path
    return paths


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
    }


def run_row(row_spec: dict[str, Any]) -> dict[str, Any]:
    sim = load_module(f"simulation_voxel_v6_step14e_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14e_{os.getpid()}", HELPER_PATH)
    source_id = row_spec["source_id"]
    quantile_id = row_spec["quantile_id"]
    branch = row_spec["branch"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{source_id}__{quantile_id}__{branch}"
    output_dir = RUN_DIR / row_id
    coupling_mode = "daughter_local_refinement_v1" if branch == "daughter_local" else "off"
    config = sim.VoxelV6Config(
        nx=N,
        ny=N,
        dx=DX,
        dy=DX,
        dt=DT,
        steps=STEPS,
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
        refinement_max_events_per_step=8,
        refinement_max_level=3,
        split_mode="execute",
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=float(row_spec["split_support_quantile"]),
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode=coupling_mode,
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=1,
    )
    print(f"[step14E] running {row_id}", flush=True)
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
        "source_id": source_id,
        "quantile_id": quantile_id,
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


def classify_pair(key: tuple[str, str], rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    barrier = rows["barrier_only"]
    daughter = rows["daughter_local"]
    clean_pair = row_clean(barrier) and row_clean(daughter)
    split_pair = int(barrier["final"]["split_event_count"]) > 0 and int(daughter["final"]["split_event_count"]) > 0
    daughter_coupled = daughter["coupling"]["both_owner_active_row_count"] > 0
    owner_retention_gain = int(daughter["final"]["split_owned_leaf_count"]) - int(barrier["final"]["split_owned_leaf_count"])
    owner_barrier_gain = int(daughter["final"]["split_owner_boundary_barrier_face_count"]) - int(barrier["final"]["split_owner_boundary_barrier_face_count"])
    flux_delta = rel_delta(float(daughter["final"]["face_flux_l1"]), float(barrier["final"]["face_flux_l1"]))
    if not clean_pair:
        classification = "owner_boundary_gain_selection_limiter_or_conservation_invalid"
    elif not split_pair:
        classification = "owner_boundary_gain_selection_split_not_matched"
    elif daughter_coupled and owner_barrier_gain > 0 and abs(flux_delta) >= 0.10:
        classification = "owner_boundary_gain_selection_material_transport_consequence"
    elif daughter_coupled and owner_barrier_gain > 0:
        classification = "owner_boundary_gain_selection_submaterial_transport_consequence"
    elif daughter_coupled and owner_retention_gain > 0:
        classification = "owner_boundary_gain_selection_label_topology_only"
    else:
        classification = "owner_boundary_gain_selection_no_coupling"
    return {
        "source_id": key[0],
        "quantile_id": key[1],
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


def classify_overall(pair_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in pair_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("owner_boundary_gain_selection_material_transport_consequence", 0):
        return "step14e_owner_boundary_gain_material_transport_consequence_candidate", counts
    if counts.get("owner_boundary_gain_selection_submaterial_transport_consequence", 0):
        return "step14e_owner_boundary_gain_selectable_but_submaterial", counts
    if counts.get("owner_boundary_gain_selection_label_topology_only", 0):
        return "step14e_owner_retention_remains_label_topology_only", counts
    return "step14e_owner_boundary_gain_not_selected", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14E - Owner-Boundary Gain Selection",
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
    lines.extend(["```", "", "Pairs:", ""])
    for item in summary["pair_classes"]:
        c = item["comparisons"]
        lines.extend(
            [
                f"## {item['source_id']} / {item['quantile_id']}",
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
    source_ids = ["p30_balanced_two_pole_neck", "p30_northcap30_like"]
    quantiles = [
        {"quantile_id": "q075", "split_support_quantile": 0.75},
        {"quantile_id": "q085", "split_support_quantile": 0.85},
        {"quantile_id": "q095", "split_support_quantile": 0.95},
    ]
    branches = ["barrier_only", "daughter_local"]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = write_sources(source_ids)
    row_specs = [
        {**quantile, "source_id": source_id, "branch": branch, "field_path": str(field_paths[source_id])}
        for source_id in source_ids
        for quantile in quantiles
        for branch in branches
    ]
    max_workers = max(8, int(args.max_workers))
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(run_row, spec) for spec in row_specs]
        for future in as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: row["row_id"])
    grouped: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault((row["source_id"], row["quantile_id"]), {})[row["branch"]] = row
    pair_classes = [classify_pair(key, grouped[key]) for key in sorted(grouped)]
    classification, class_counts = classify_overall(pair_classes)
    if classification == "step14e_owner_boundary_gain_selectable_but_submaterial":
        interpretation = (
            "Owner-boundary gain is selectable under at least one split-support quantile, but remains below the material "
            "transport threshold. V6 can create native daughter-local topology and some transport-relevant boundary changes, "
            "but not a strong transport/readback consequence yet."
        )
    elif classification == "step14e_owner_boundary_gain_material_transport_consequence_candidate":
        interpretation = (
            "At least one split-support setting turned owner-boundary gain into a material transport consequence."
        )
    else:
        interpretation = (
            "Changing split-support quantile did not select a stronger owner-boundary consequence under the clean v6 envelope."
        )
    summary = {
        "schema_id": "p31_step14e_owner_boundary_gain_selection_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "sources": source_ids,
            "quantiles": quantiles,
            "branches": branches,
        },
        "pair_classes": pair_classes,
        "rows": rows,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
