#!/usr/bin/env python3
"""P31 Step 14C: clean v6 split-coupling controls.

Step 14B found clean envelopes where daughter-local split coupling activates
both owners. Step 14C compares those winning envelopes against matched
barrier-only and no-split controls.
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
OUT = ROOT / "outputs" / "p31" / "step14c-v6-clean-coupling-controls-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
N = 32
DX = DOMAIN_SIZE / N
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
    step13 = load_module(f"p31_step13_sources_step14c_{os.getpid()}", STEP13_PATH)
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
    sim = load_module(f"simulation_voxel_v6_step14c_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14c_{os.getpid()}", HELPER_PATH)
    source_id = row_spec["source_id"]
    envelope_id = row_spec["envelope_id"]
    branch = row_spec["branch"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{source_id}__{envelope_id}__{branch}"
    output_dir = RUN_DIR / row_id
    split_mode = "off" if branch == "no_split" else "execute"
    coupling_mode = "daughter_local_refinement_v1" if branch == "daughter_local" else "off"
    config = sim.VoxelV6Config(
        nx=N,
        ny=N,
        dx=DX,
        dy=DX,
        dt=float(row_spec["dt"]),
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
        split_mode=split_mode,
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode=coupling_mode,
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=1,
    )
    print(f"[step14C] running {row_id}", flush=True)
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
        "envelope_id": envelope_id,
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


def classify_envelope(key: tuple[str, str], rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    no_split = rows["no_split"]
    barrier = rows["barrier_only"]
    daughter = rows["daughter_local"]
    clean_all = all(row_clean(row) for row in rows.values())
    split_controls_valid = int(barrier["final"]["split_event_count"]) > 0 and int(daughter["final"]["split_event_count"]) > 0
    daughter_coupled = daughter["coupling"]["both_owner_active_row_count"] > 0
    daughter_vs_barrier_flux_delta = rel_delta(float(daughter["final"]["face_flux_l1"]), float(barrier["final"]["face_flux_l1"]))
    daughter_vs_no_split_flux_delta = rel_delta(float(daughter["final"]["face_flux_l1"]), float(no_split["final"]["face_flux_l1"]))
    barrier_vs_no_split_flux_delta = rel_delta(float(barrier["final"]["face_flux_l1"]), float(no_split["final"]["face_flux_l1"]))
    owner_retention_gain = int(daughter["final"]["split_owned_leaf_count"]) - int(barrier["final"]["split_owned_leaf_count"])
    owner_barrier_gain = int(daughter["final"]["split_owner_boundary_barrier_face_count"]) - int(barrier["final"]["split_owner_boundary_barrier_face_count"])
    material_flux_consequence = daughter_coupled and abs(daughter_vs_barrier_flux_delta) >= 0.10
    topology_consequence = daughter_coupled and owner_retention_gain >= 50
    if not clean_all:
        classification = "v6_clean_controls_limiter_or_conservation_invalid"
    elif not split_controls_valid:
        classification = "v6_clean_controls_split_not_matched"
    elif material_flux_consequence:
        classification = "v6_clean_daughter_local_material_flux_consequence_candidate"
    elif topology_consequence:
        classification = "v6_clean_daughter_local_topology_consequence_without_material_flux"
    elif daughter_coupled:
        classification = "v6_clean_daughter_local_coupling_without_consequence"
    else:
        classification = "v6_clean_controls_no_daughter_coupling"
    return {
        "source_id": key[0],
        "envelope_id": key[1],
        "classification": classification,
        "checks": {
            "clean_all": clean_all,
            "split_controls_valid": split_controls_valid,
            "daughter_coupled": daughter_coupled,
            "material_flux_consequence": material_flux_consequence,
            "topology_consequence": topology_consequence,
        },
        "comparisons": {
            "daughter_vs_barrier_face_flux_l1_rel_delta": daughter_vs_barrier_flux_delta,
            "daughter_vs_no_split_face_flux_l1_rel_delta": daughter_vs_no_split_flux_delta,
            "barrier_vs_no_split_face_flux_l1_rel_delta": barrier_vs_no_split_flux_delta,
            "owner_retention_gain": owner_retention_gain,
            "owner_barrier_gain": owner_barrier_gain,
            "daughter_total_coupling_refinements": daughter["coupling"]["total_coupling_refinements"],
            "daughter_both_owner_active_row_count": daughter["coupling"]["both_owner_active_row_count"],
        },
        "branch_finals": {
            branch: {
                "split_event_count": row["final"]["split_event_count"],
                "leaf_count": row["final"]["leaf_count"],
                "face_flux_l1": row["final"]["face_flux_l1"],
                "split_owned_leaf_count": row["final"]["split_owned_leaf_count"],
                "split_owner_boundary_barrier_face_count": row["final"]["split_owner_boundary_barrier_face_count"],
                "q_e_rel_error": row["final"]["q_e_rel_error"],
                "flux_limited_fraction_global_max": row["limiter"]["global_flux_limited_fraction_max"],
                "max_outflow_fraction_global_max": row["limiter"]["global_max_outflow_fraction_max"],
            }
            for branch, row in rows.items()
        },
    }


def classify_overall(envelope_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in envelope_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("v6_clean_daughter_local_material_flux_consequence_candidate", 0):
        return "step14c_clean_daughter_local_material_flux_consequence_candidate", counts
    if counts.get("v6_clean_daughter_local_topology_consequence_without_material_flux", 0):
        return "step14c_clean_daughter_local_topology_consequence_without_material_flux", counts
    if counts.get("v6_clean_daughter_local_coupling_without_consequence", 0):
        return "step14c_clean_daughter_local_coupling_without_consequence", counts
    return "step14c_no_clean_daughter_local_consequence", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14C - V6 Clean Coupling Controls",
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
    lines.extend(["```", "", "Envelope classifications:", ""])
    for item in summary["envelope_classes"]:
        c = item["comparisons"]
        lines.extend(
            [
                f"## {item['source_id']} / {item['envelope_id']}",
                "",
                "```text",
                item["classification"],
                f"clean_all: {item['checks']['clean_all']}",
                f"split_controls_valid: {item['checks']['split_controls_valid']}",
                f"daughter_coupled: {item['checks']['daughter_coupled']}",
                f"material_flux_consequence: {item['checks']['material_flux_consequence']}",
                f"topology_consequence: {item['checks']['topology_consequence']}",
                f"daughter_vs_barrier_face_flux_l1_rel_delta: {c['daughter_vs_barrier_face_flux_l1_rel_delta']:.6e}",
                f"daughter_vs_no_split_face_flux_l1_rel_delta: {c['daughter_vs_no_split_face_flux_l1_rel_delta']:.6e}",
                f"barrier_vs_no_split_face_flux_l1_rel_delta: {c['barrier_vs_no_split_face_flux_l1_rel_delta']:.6e}",
                f"owner_retention_gain: {c['owner_retention_gain']}",
                f"owner_barrier_gain: {c['owner_barrier_gain']}",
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
    winners = [
        {"source_id": "p30_balanced_two_pole_neck", "envelope_id": "level3_dt000078125", "dt": 0.00078125},
        {"source_id": "p30_balanced_two_pole_neck", "envelope_id": "level3_dt00015625", "dt": 0.0015625},
        {"source_id": "p30_northcap30_like", "envelope_id": "level3_dt000078125", "dt": 0.00078125},
    ]
    branches = ["no_split", "barrier_only", "daughter_local"]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    source_ids = sorted({winner["source_id"] for winner in winners})
    field_paths = write_sources(source_ids)
    row_specs = [
        {**winner, "branch": branch, "field_path": str(field_paths[winner["source_id"]])}
        for winner in winners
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
        grouped.setdefault((row["source_id"], row["envelope_id"]), {})[row["branch"]] = row
    envelope_classes = [classify_envelope(key, grouped[key]) for key in sorted(grouped)]
    classification, class_counts = classify_overall(envelope_classes)
    if classification == "step14c_clean_daughter_local_material_flux_consequence_candidate":
        interpretation = (
            "Inside at least one clean envelope, v6 daughter-local split coupling changes material flux beyond barrier-only execution. "
            "This is a candidate post-split coupling consequence."
        )
    elif classification == "step14c_clean_daughter_local_topology_consequence_without_material_flux":
        interpretation = (
            "Inside clean envelopes, v6 daughter-local coupling creates a topology consequence: daughter ownership and owner-boundary barriers "
            "persist far beyond barrier-only execution. It still does not create a large material face-flux consequence. "
            "The split ladder has advanced from barrier event to native daughter-local topology, but not to transport/readback consequence."
        )
    else:
        interpretation = (
            "Matched clean controls did not show a meaningful daughter-local consequence beyond barrier-only execution."
        )
    summary = {
        "schema_id": "p31_step14c_v6_clean_coupling_controls_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "winners_from_step14b": winners,
            "branches": branches,
        },
        "envelope_classes": envelope_classes,
        "rows": rows,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
