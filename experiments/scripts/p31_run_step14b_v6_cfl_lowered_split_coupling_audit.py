#!/usr/bin/env python3
"""P31 Step 14B: CFL-lowered v6 split-coupling audit.

Step 14A showed that level-3/dt=0.00625 expresses repeated both-daughter
coupling, but remains slightly limiter-bound. Step 14B lowers dt around that
near-miss while preserving the same source geometry and v6 coupling mechanism.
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
OUT = ROOT / "outputs" / "p31" / "step14b-v6-cfl-lowered-split-coupling-audit-v1"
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
    step13 = load_module(f"p31_step13_sources_step14b_{os.getpid()}", STEP13_PATH)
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
        "max_limiter_step": int(max(telemetry, key=lambda row: row["flux_limited_fraction"])["step"]),
        "max_outflow_step": int(max(telemetry, key=lambda row: row["max_outflow_fraction"])["step"]),
    }


def run_row(row_spec: dict[str, Any]) -> dict[str, Any]:
    sim = load_module(f"simulation_voxel_v6_step14b_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14b_{os.getpid()}", HELPER_PATH)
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
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode="daughter_local_refinement_v1",
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=1,
    )
    print(f"[step14B] running {row_id}", flush=True)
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
        return "v6_cfl_lowered_limiter_or_conservation_invalid"
    if int(row["final"]["split_event_count"]) <= 0:
        return "v6_cfl_lowered_clean_no_split"
    if row["coupling"]["both_owner_active_row_count"] > 0:
        return "v6_cfl_lowered_clean_both_owner_split_coupling"
    if row["coupling"]["active_row_count"] > 0:
        return "v6_cfl_lowered_clean_one_sided_split_coupling"
    return "v6_cfl_lowered_clean_split_without_coupling"


def classify_overall(rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["classification"]] = counts.get(row["classification"], 0) + 1
    if counts.get("v6_cfl_lowered_clean_both_owner_split_coupling", 0):
        return "step14b_clean_both_owner_split_coupling_envelope_found", counts
    if counts.get("v6_cfl_lowered_clean_one_sided_split_coupling", 0):
        return "step14b_clean_one_sided_split_coupling_envelope_found", counts
    if counts.get("v6_cfl_lowered_clean_split_without_coupling", 0):
        return "step14b_clean_split_without_coupling", counts
    return "step14b_no_clean_cfl_lowered_split_coupling_envelope", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14B - V6 CFL-Lowered Split-Coupling Audit",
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
    lines.extend(["```", "", "Rows:", ""])
    for row in summary["rows"]:
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                row["classification"],
                f"dt: {row['config']['dt']}",
                f"q_e_rel_error: {row['final']['q_e_rel_error']:.6e}",
                f"global_flux_limited_fraction_max: {row['limiter']['global_flux_limited_fraction_max']:.6e}",
                f"global_max_outflow_fraction_max: {row['limiter']['global_max_outflow_fraction_max']:.6e}",
                f"split_event_count: {row['final']['split_event_count']}",
                f"active_row_count: {row['coupling']['active_row_count']}",
                f"both_owner_active_row_count: {row['coupling']['both_owner_active_row_count']}",
                f"total_coupling_refinements: {row['coupling']['total_coupling_refinements']}",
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
        {"envelope_id": "level3_dt0003125", "dt": 0.003125},
        {"envelope_id": "level3_dt00015625", "dt": 0.0015625},
        {"envelope_id": "level3_dt000078125", "dt": 0.00078125},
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
    if classification == "step14b_clean_both_owner_split_coupling_envelope_found":
        interpretation = (
            "Lowering dt found at least one clean envelope where v6 daughter-local split coupling activates both owners. "
            "The next step can compare daughter-local coupling against barrier-only/no-split controls inside the winning envelope."
        )
    elif any(row_clean(row) for row in rows):
        interpretation = (
            "A clean envelope exists, but it does not yet express both-owner daughter-local coupling. "
            "The next step should inspect whether lower dt under-evolves split support or whether owner support is too narrow."
        )
    else:
        interpretation = (
            "Even the CFL-lowered rows remain outside the strict clean gate. "
            "The next step should revise the limiter validity diagnostic or reduce refinement pressure, because split coupling itself is being observed but cannot yet be interpreted cleanly."
        )
    summary = {
        "schema_id": "p31_step14b_v6_cfl_lowered_split_coupling_audit_summary",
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
