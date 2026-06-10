#!/usr/bin/env python3
"""P31 Step 14: v6 split-coupling panel.

Step 13 showed that split-preparing geometry can create adaptive-local split
pressure, but barrier-only split execution did not become material post-split
consequence. Step 14 tests the first opt-in v6 coupling layer:
daughter-local post-split refinement with persistent split-owner barriers.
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
OUT = ROOT / "outputs" / "p31" / "step14-v6-split-coupling-panel-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
N = 32
DX = DOMAIN_SIZE / N
STEPS = 34
SNAPSHOT_INTERVAL = 5
DT_CLEAN = 0.025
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
    step13 = load_module(f"p31_step13_sources_step14_{os.getpid()}", STEP13_PATH)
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


def split_owner_metrics(row_dir: Path) -> dict[str, Any]:
    leaf_rows = load_jsonl(row_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(row_dir / "face_table.jsonl")
    split_events = load_jsonl(row_dir / "split_events.jsonl")
    owners = sorted({row.get("split_owner", "none") for row in leaf_rows if row.get("split_owner", "none") != "none"})
    leaf_owner = {int(row["leaf_id"]): row.get("split_owner", "none") for row in leaf_rows}
    owner_leaf_count = {owner: 0 for owner in owners}
    owner_q = {owner: 0.0 for owner in owners}
    for row in leaf_rows:
        owner = row.get("split_owner", "none")
        if owner != "none":
            owner_leaf_count[owner] += 1
            owner_q[owner] += float(row["q_e"])
    barrier_faces = [
        face for face in face_rows
        if face.get("boundary_type") == "split_barrier" and face.get("right_leaf_id") is not None
    ]
    owner_boundary_barriers = 0
    for face in barrier_faces:
        left_owner = leaf_owner.get(int(face["left_leaf_id"]), "none")
        right_owner = leaf_owner.get(int(face["right_leaf_id"]), "none")
        if left_owner != "none" and right_owner != "none" and left_owner != right_owner:
            owner_boundary_barriers += 1
    q_values = list(owner_q.values())
    return {
        "split_event_count": len(split_events),
        "owners": owners,
        "owner_leaf_count": owner_leaf_count,
        "owner_q": owner_q,
        "daughter_q_balance": min(q_values) / max(max(q_values), 1.0e-12) if q_values else 0.0,
        "split_barrier_face_count": len(barrier_faces),
        "split_owner_boundary_barrier_face_count": owner_boundary_barriers,
        "split_events": split_events,
    }


def run_row(row_spec: dict[str, Any]) -> dict[str, Any]:
    sim = load_module(f"simulation_voxel_v6_step14_{os.getpid()}", SIM_V6_PATH)
    helpers = load_module(f"p31_step12d_helpers_step14_{os.getpid()}", HELPER_PATH)
    source_id = row_spec["source_id"]
    branch = row_spec["branch"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{source_id}__{branch}"
    output_dir = RUN_DIR / row_id
    split_mode = "execute" if branch != "no_split_adaptive" else "off"
    coupling_mode = "daughter_local_refinement_v1" if branch == "daughter_local_split" else "off"
    config = sim.VoxelV6Config(
        nx=N,
        ny=N,
        dx=DX,
        dy=DX,
        dt=DT_CLEAN,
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
        refinement_child_init="equal",
        split_mode=split_mode,
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        split_coupling_mode=coupling_mode,
        split_coupling_owner_threshold_quantile=0.0,
        split_coupling_background_events_per_step=0,
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    print(f"[step14] running {row_id}", flush=True)
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = helpers.load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = helpers.load_jsonl(output_dir / "face_table.jsonl")
    return {
        "row_id": row_id,
        "source_id": source_id,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": telemetry[-1],
        "limiter": limiter_series(telemetry),
        "carrier_metrics": helpers.carrier_metrics(leaf_rows, face_rows),
        "split_owner_metrics": split_owner_metrics(output_dir),
        "coupling_rows": [
            {
                "step": int(row["step"]),
                "active": bool(row["split_coupling_active"]),
                "refined_leaf_count": int(row["split_coupling_refined_leaf_count"]),
                "refined_by_owner": row["split_coupling_refined_by_owner"],
                "reason": row["split_coupling_reason"],
            }
            for row in telemetry
            if row["split_coupling_active"] or row["split_event_count"] > 0
        ],
    }


def branch_clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and row["limiter"]["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def classify_source(source_id: str, rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    no_split = rows["no_split_adaptive"]
    barrier = rows["barrier_only_split"]
    daughter = rows["daughter_local_split"]
    clean_all = all(branch_clean(row) for row in rows.values())
    daughter_coupled = (
        branch_clean(daughter)
        and int(daughter["final"]["split_event_count"]) > 0
        and any(
            item["active"]
            and item["refined_by_owner"].get("split0_daughter_a", 0) > 0
            and item["refined_by_owner"].get("split0_daughter_b", 0) > 0
            for item in daughter["coupling_rows"]
        )
    )
    daughter_owner_retention = (
        daughter_coupled
        and int(daughter["final"]["split_owned_leaf_count"]) > int(barrier["final"]["split_owned_leaf_count"])
        and int(daughter["final"]["split_owner_boundary_barrier_face_count"])
        >= int(barrier["final"]["split_owner_boundary_barrier_face_count"])
    )
    daughter_flux_delta_vs_no_split = rel_delta(
        float(daughter["final"]["face_flux_l1"]),
        float(no_split["final"]["face_flux_l1"]),
    )
    barrier_flux_delta_vs_no_split = rel_delta(
        float(barrier["final"]["face_flux_l1"]),
        float(no_split["final"]["face_flux_l1"]),
    )
    daughter_flux_delta_vs_barrier = rel_delta(
        float(daughter["final"]["face_flux_l1"]),
        float(barrier["final"]["face_flux_l1"]),
    )
    material_consequence = daughter_owner_retention and abs(daughter_flux_delta_vs_barrier) >= 0.10
    if not clean_all:
        classification = "v6_split_coupling_limiter_or_conservation_invalid"
    elif material_consequence:
        classification = "v6_daughter_local_coupling_material_consequence_candidate"
    elif daughter_owner_retention:
        classification = "v6_daughter_local_topology_retention_without_material_flux_consequence"
    elif daughter_coupled:
        classification = "v6_daughter_local_refinement_executed_without_owner_retention_gain"
    else:
        classification = "v6_daughter_local_coupling_not_expressed"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "clean_all": clean_all,
            "daughter_coupled": daughter_coupled,
            "daughter_owner_retention": daughter_owner_retention,
            "material_consequence": material_consequence,
        },
        "comparisons": {
            "barrier_face_flux_l1_rel_delta_vs_no_split": barrier_flux_delta_vs_no_split,
            "daughter_face_flux_l1_rel_delta_vs_no_split": daughter_flux_delta_vs_no_split,
            "daughter_face_flux_l1_rel_delta_vs_barrier": daughter_flux_delta_vs_barrier,
            "barrier_split_owned_leaf_count": int(barrier["final"]["split_owned_leaf_count"]),
            "daughter_split_owned_leaf_count": int(daughter["final"]["split_owned_leaf_count"]),
            "barrier_owner_boundary_face_count": int(barrier["final"]["split_owner_boundary_barrier_face_count"]),
            "daughter_owner_boundary_face_count": int(daughter["final"]["split_owner_boundary_barrier_face_count"]),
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


def classify_overall(source_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in source_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("v6_daughter_local_coupling_material_consequence_candidate", 0):
        return "step14_v6_daughter_local_coupling_material_consequence_candidate", counts
    if counts.get("v6_daughter_local_topology_retention_without_material_flux_consequence", 0):
        return "step14_v6_daughter_local_topology_retention_without_material_flux_consequence", counts
    if counts.get("v6_split_coupling_limiter_or_conservation_invalid", 0):
        return "step14_v6_split_coupling_limiter_or_conservation_boundary", counts
    return "step14_v6_split_coupling_not_expressed", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 14 - V6 Split-Coupling Panel",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Method:",
        "",
        "```text",
        "Test the first native post-split coupling object in simulation-voxel-v6.",
        "No Q_E is moved or copied by the split-coupling layer.",
        "split_freeze_refinement_after_execute=false.",
        "The new layer only adds daughter-local refinement allocation and persistent owner-boundary barriers.",
        "max_workers used: " + str(summary["execution"]["max_workers"]),
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for key, value in sorted(summary["class_counts"].items()):
        lines.append(f"{key}: {value}")
    lines.extend(["```", "", "Source classifications:", ""])
    for item in summary["source_classes"]:
        c = item["comparisons"]
        lines.extend(
            [
                f"## {item['source_id']}",
                "",
                "```text",
                item["classification"],
                f"clean_all: {item['checks']['clean_all']}",
                f"daughter_coupled: {item['checks']['daughter_coupled']}",
                f"daughter_owner_retention: {item['checks']['daughter_owner_retention']}",
                f"material_consequence: {item['checks']['material_consequence']}",
                f"barrier_face_flux_l1_rel_delta_vs_no_split: {c['barrier_face_flux_l1_rel_delta_vs_no_split']:.6e}",
                f"daughter_face_flux_l1_rel_delta_vs_no_split: {c['daughter_face_flux_l1_rel_delta_vs_no_split']:.6e}",
                f"daughter_face_flux_l1_rel_delta_vs_barrier: {c['daughter_face_flux_l1_rel_delta_vs_barrier']:.6e}",
                f"barrier_split_owned_leaf_count: {c['barrier_split_owned_leaf_count']}",
                f"daughter_split_owned_leaf_count: {c['daughter_split_owned_leaf_count']}",
                f"barrier_owner_boundary_face_count: {c['barrier_owner_boundary_face_count']}",
                f"daughter_owner_boundary_face_count: {c['daughter_owner_boundary_face_count']}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Interpretation:",
            "",
            "```text",
            summary["interpretation"],
            "```",
            "",
            "Next step:",
            "",
            "```text",
            summary["next_step"],
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-workers", type=int, default=8)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    source_ids = ["p30_northcap30_like", "p30_balanced_two_pole_neck"]
    branches = ["no_split_adaptive", "barrier_only_split", "daughter_local_split"]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = write_sources(source_ids)
    row_specs = [
        {"source_id": source_id, "branch": branch, "field_path": str(field_paths[source_id])}
        for source_id in source_ids
        for branch in branches
    ]
    max_workers = max(8, int(args.max_workers))
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(run_row, spec) for spec in row_specs]
        for future in as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: row["row_id"])
    row_map: dict[str, dict[str, dict[str, Any]]] = {source_id: {} for source_id in source_ids}
    for row in rows:
        row_map[row["source_id"]][row["branch"]] = row
    source_classes = [classify_source(source_id, row_map[source_id]) for source_id in source_ids]
    classification, class_counts = classify_overall(source_classes)
    if classification == "step14_v6_daughter_local_coupling_material_consequence_candidate":
        interpretation = (
            "The first v6 split-coupling layer generated daughter-local topology and a material post-split flux "
            "difference relative to barrier-only execution. This is a candidate coupling mechanism, not yet a full "
            "reproduction or polarity-multiplication result."
        )
        next_step = "Replicate the material consequence candidate with smaller source/seed variation."
    elif classification == "step14_v6_daughter_local_topology_retention_without_material_flux_consequence":
        interpretation = (
            "The v6 layer does what it was designed to do at the topology/cadence level: post-split daughter ownership "
            "survives refinement and owner-boundary barriers persist. But this does not yet produce a material flux "
            "consequence. The missing object is stronger coupling between daughter-local substrate topology and the "
            "RC transport/readback state."
        )
        next_step = "Classify whether the remaining gap is transport/readback decoupling or insufficient daughter-local support capacity."
    else:
        interpretation = (
            "The first v6 layer did not produce a clean coupling expression under the imported Step 13 source classes."
        )
        next_step = "Audit v6 coupling activation before changing source geometry."
    summary = {
        "schema_id": "p31_step14_v6_split_coupling_panel_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "sources": source_ids,
            "branches": branches,
        },
        "design_contract": {
            "simulator": "simulation-voxel-v6",
            "split_coupling_mode_under_test": "daughter_local_refinement_v1",
            "no_q_e_redistribution_or_copy": True,
            "split_freeze_refinement_after_execute": False,
            "comparison_branches": branches,
        },
        "source_classes": source_classes,
        "rows": rows,
        "interpretation": interpretation,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
