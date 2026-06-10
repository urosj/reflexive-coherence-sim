#!/usr/bin/env python3
"""P31 Step 14A: clean-envelope and activation audit for v6 split coupling.

Step 14 proved that v6 can retain daughter-local topology, but the tested
max-level-3 envelope entered a limiter-dominated regime and snapshot_interval=5
made coupling activation hard to observe. Step 14A keeps the same imported
split-preparing sources and asks which transport envelope keeps the v6
daughter-local split-coupling layer clean and observable.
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
OUT = ROOT / "outputs" / "p31" / "step14a-v6-clean-envelope-activation-audit-v1"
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
    step13 = load_module(f"p31_step13_sources_step14a_{os.getpid()}", STEP13_PATH)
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
    sim = load_module(f"simulation_voxel_v6_step14a_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14a_{os.getpid()}", HELPER_PATH)
    source_id = row_spec["source_id"]
    envelope_id = row_spec["envelope_id"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{source_id}__{envelope_id}__daughter_local_split"
    output_dir = RUN_DIR / row_id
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
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=float(row_spec["core_mobility"]),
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
        refinement_max_level=int(row_spec["refinement_max_level"]),
        refinement_child_init="equal",
        split_mode="execute",
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=1,
    )
    print(f"[step14A] running {row_id}", flush=True)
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
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "final": telemetry[-1],
        "limiter": limiter_series(telemetry),
        "carrier_metrics": helpers.carrier_metrics(leaf_rows, face_rows),
        "coupling": {
            "active_row_count": len(coupling_active_rows),
            "both_owner_active_row_count": len(both_owner_rows),
            "total_coupling_refinements": sum(int(row["split_coupling_refined_leaf_count"]) for row in coupling_active_rows),
            "last_active_step": int(coupling_active_rows[-1]["step"]) if coupling_active_rows else None,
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


def classify_row(row: dict[str, Any]) -> str:
    if not row_clean(row):
        return "v6_daughter_local_envelope_limiter_or_conservation_invalid"
    if int(row["final"]["split_event_count"]) <= 0:
        return "v6_daughter_local_envelope_clean_no_split"
    if row["coupling"]["both_owner_active_row_count"] > 0:
        return "v6_daughter_local_envelope_clean_observable_both_owner_coupling"
    if row["coupling"]["active_row_count"] > 0:
        return "v6_daughter_local_envelope_clean_one_sided_coupling"
    return "v6_daughter_local_envelope_clean_split_no_coupling_activation"


def classify_overall(rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["classification"]] = counts.get(row["classification"], 0) + 1
    if counts.get("v6_daughter_local_envelope_clean_observable_both_owner_coupling", 0):
        return "step14a_clean_observable_both_owner_coupling_envelope_found", counts
    if counts.get("v6_daughter_local_envelope_clean_one_sided_coupling", 0):
        return "step14a_clean_one_sided_coupling_envelope_found", counts
    if counts.get("v6_daughter_local_envelope_clean_split_no_coupling_activation", 0):
        return "step14a_clean_split_without_coupling_activation", counts
    return "step14a_no_clean_v6_split_coupling_envelope", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14A - V6 Clean Envelope Activation Audit",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Purpose:",
        "",
        "```text",
        "Step 14 retained daughter-local topology but entered a limiter boundary.",
        "Step 14A does not change split geometry; it only audits clean transport envelopes",
        "for observable v6 daughter-local split-coupling activation.",
        "snapshot_interval=1.",
        "max_workers used: " + str(summary["execution"]["max_workers"]),
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for key, value in sorted(summary["class_counts"].items()):
        lines.append(f"{key}: {value}")
    lines.extend(["```", "", "Rows:", ""])
    for row in summary["rows"]:
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                row["classification"],
                f"q_e_rel_error: {row['final']['q_e_rel_error']:.6e}",
                f"global_flux_limited_fraction_max: {row['limiter']['global_flux_limited_fraction_max']:.6e}",
                f"global_max_outflow_fraction_max: {row['limiter']['global_max_outflow_fraction_max']:.6e}",
                f"split_event_count: {row['final']['split_event_count']}",
                f"active_row_count: {row['coupling']['active_row_count']}",
                f"both_owner_active_row_count: {row['coupling']['both_owner_active_row_count']}",
                f"max_owned_leaf_count: {row['coupling']['max_owned_leaf_count']}",
                f"max_owner_boundary_barriers: {row['coupling']['max_owner_boundary_barriers']}",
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
    source_ids = ["p30_northcap30_like", "p30_balanced_two_pole_neck"]
    envelopes = [
        {"envelope_id": "level2_dt0025", "dt": 0.025, "core_mobility": 0.20, "refinement_max_level": 2, "refinement_max_events_per_step": 8},
        {"envelope_id": "level3_dt00125", "dt": 0.0125, "core_mobility": 0.20, "refinement_max_level": 3, "refinement_max_events_per_step": 8},
        {"envelope_id": "level3_dt000625", "dt": 0.00625, "core_mobility": 0.20, "refinement_max_level": 3, "refinement_max_events_per_step": 8},
        {"envelope_id": "level3_dt00125_mob010", "dt": 0.0125, "core_mobility": 0.10, "refinement_max_level": 3, "refinement_max_events_per_step": 8},
    ]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = write_sources(source_ids)
    row_specs = [
        {**envelope, "source_id": source_id, "field_path": str(field_paths[source_id])}
        for source_id in source_ids
        for envelope in envelopes
    ]
    max_workers = max(8, int(args.max_workers))
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(run_row, spec) for spec in row_specs]
        for future in as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: row["row_id"])
    for row in rows:
        row["classification"] = classify_row(row)
    classification, class_counts = classify_overall(rows)
    clean_rows = [row for row in rows if row_clean(row)]
    if classification == "step14a_clean_observable_both_owner_coupling_envelope_found":
        interpretation = (
            "A clean v6 split-coupling envelope exists for the imported split-preparing sources. "
            "The next Step 14* question can compare barrier-only versus daughter-local coupling inside this clean envelope."
        )
    elif clean_rows:
        interpretation = (
            "At least one clean split envelope exists, but daughter-local coupling did not activate both owners under the audited conditions. "
            "The next step should inspect owner eligibility and support capacity rather than changing geometry."
        )
    else:
        interpretation = (
            "The tested v6 daughter-local coupling envelopes remain limiter-dominated. "
            "The next step should reduce post-refinement transport pressure before interpreting split-coupling consequences."
        )
    summary = {
        "schema_id": "p31_step14a_v6_clean_envelope_activation_audit_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "sources": source_ids,
            "envelopes": envelopes,
        },
        "rows": rows,
        "interpretation": interpretation,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
