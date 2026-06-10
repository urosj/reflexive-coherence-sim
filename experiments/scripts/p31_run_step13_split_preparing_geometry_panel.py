#!/usr/bin/env python3
"""P31 Step 13: split-preparing geometry panel for voxel v5.

Step 12 used blob-like substrate probes. Step 13 imports the P30 Step 49+
lesson at the class level: use geometries that are intended to prepare split
tension, then ask whether adaptive voxel support changes split locality or
post-split consequence relative to fixed-dx controls.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
import importlib.util
import json
import math
import os
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_V5_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"
HELPER_PATH = ROOT / "experiments" / "scripts" / "p31_run_step12d_bounded_dx_substrate_comparison_v5.py"
OUT = ROOT / "outputs" / "p31" / "step13-split-preparing-geometry-panel-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
BASE_N = 32
FINE_N = 38
STEPS = 30
SNAPSHOT_INTERVAL = 5
DT_CLEAN = 0.025
CORE_MOBILITY_CLEAN = 0.20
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


def centers(n: int, dx: float) -> tuple[np.ndarray, np.ndarray]:
    x = (np.arange(n, dtype=np.float64) + 0.5) * dx
    y = (np.arange(n, dtype=np.float64) + 0.5) * dx
    return np.meshgrid(x, y)


def gaussian2d(xx: np.ndarray, yy: np.ndarray, cx: float, cy: float, sx: float, sy: float, amp: float) -> np.ndarray:
    return amp * np.exp(-0.5 * (((xx - cx) / max(sx, 1.0e-12)) ** 2 + ((yy - cy) / max(sy, 1.0e-12)) ** 2))


def build_source_field(source_id: str, n: int) -> np.ndarray:
    dx = DOMAIN_SIZE / float(n)
    xx, yy = centers(n, dx)
    cx = 0.5 * DOMAIN_SIZE
    cy = 0.5 * DOMAIN_SIZE
    bg = 0.45
    field = np.full((n, n), bg, dtype=np.float64)

    if source_id == "p30_balanced_two_pole_neck":
        field += gaussian2d(xx, yy, cx - 4.7, cy, 2.2, 2.4, 0.115)
        field += gaussian2d(xx, yy, cx + 4.7, cy, 2.2, 2.4, 0.115)
        field += gaussian2d(xx, yy, cx, cy, 7.0, 1.45, 0.050)
        field -= gaussian2d(xx, yy, cx, cy, 1.2, 2.1, 0.022)
    elif source_id == "p30_wide_two_pole_thin_neck":
        field += gaussian2d(xx, yy, cx - 6.0, cy, 2.0, 2.2, 0.125)
        field += gaussian2d(xx, yy, cx + 6.0, cy, 2.0, 2.2, 0.125)
        field += gaussian2d(xx, yy, cx, cy, 8.5, 1.05, 0.040)
        field -= gaussian2d(xx, yy, cx, cy, 1.0, 2.6, 0.030)
    elif source_id == "p30_northcap30_like":
        field += gaussian2d(xx, yy, cx, cy + 2.8, 7.2, 5.2, 0.055)
        field += gaussian2d(xx, yy, cx - 3.6, cy - 4.6, 1.9, 1.9, 0.105)
        field += gaussian2d(xx, yy, cx + 3.6, cy - 4.6, 1.9, 1.9, 0.105)
        field += gaussian2d(xx, yy, cx, cy - 3.7, 5.5, 1.1, 0.036)
        field -= gaussian2d(xx, yy, cx, cy - 4.0, 1.1, 2.2, 0.026)
    elif source_id == "p30_single_bipolar_scar_control":
        field += gaussian2d(xx, yy, cx - 3.5, cy, 3.2, 2.4, 0.135)
        field += gaussian2d(xx, yy, cx + 4.5, cy + 0.4, 5.5, 1.5, 0.048)
        field -= gaussian2d(xx, yy, cx + 1.0, cy, 1.3, 2.2, 0.018)
    else:
        raise ValueError(f"unknown source_id {source_id!r}")

    return np.maximum(field, 1.0e-6)


def write_sources(source_ids: list[str]) -> dict[tuple[str, int], Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[tuple[str, int], Path] = {}
    for source_id in source_ids:
        for n in (BASE_N, FINE_N):
            field = build_source_field(source_id, n)
            path = SOURCE_DIR / f"{source_id}__n{n}.npz"
            np.savez_compressed(path, C0=field)
            paths[(source_id, n)] = path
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
    owner_q = {owner: 0.0 for owner in owners}
    owner_flux = {owner: 0.0 for owner in owners}
    leaf_owner = {int(row["leaf_id"]): row.get("split_owner", "none") for row in leaf_rows}
    leaf_parent = {int(row["leaf_id"]): row.get("parent_id") for row in leaf_rows}
    for row in leaf_rows:
        owner = row.get("split_owner", "none")
        if owner != "none":
            owner_q[owner] += float(row["q_e"])
    for face in face_rows:
        if face.get("boundary_type") != "internal" or face.get("right_leaf_id") is None:
            continue
        amount = abs(float(face["face_flux"]))
        for leaf_id in (int(face["left_leaf_id"]), int(face["right_leaf_id"])):
            owner = leaf_owner.get(leaf_id, "none")
            if owner != "none":
                owner_flux[owner] += amount
    barriers = [
        face for face in face_rows
        if face.get("boundary_type") == "split_barrier" and face.get("right_leaf_id") is not None
    ]
    q_values = list(owner_q.values())
    flux_values = list(owner_flux.values())
    split_parent_ids = set(split_events[0].get("parent_leaf_ids", [])) if split_events else set()
    refined_parent_fraction = (
        sum(1 for leaf_id in split_parent_ids if leaf_parent.get(int(leaf_id)) is not None)
        / max(len(split_parent_ids), 1)
    )
    return {
        "split_event_count": len(split_events),
        "owners": owners,
        "daughter_q_balance": min(q_values) / max(max(q_values), 1.0e-12) if q_values else 0.0,
        "daughter_flux_balance": min(flux_values) / max(max(flux_values), 1.0e-12) if flux_values else 0.0,
        "split_barrier_face_count": len(barriers),
        "split_barrier_flux_l1": sum(abs(float(face["face_flux"])) for face in barriers),
        "split_parent_refined_leaf_fraction": refined_parent_fraction,
        "split_events": split_events,
    }


def run_row(row_spec: dict[str, Any]) -> dict[str, Any]:
    sim = load_module(f"simulation_voxel_v5_step13_{os.getpid()}", SIM_V5_PATH)
    helpers = load_module(f"p31_step12d_helpers_step13_{os.getpid()}", HELPER_PATH)
    source_id = row_spec["source_id"]
    branch = row_spec["branch"]
    split_mode = row_spec["split_mode"]
    n = int(row_spec["n"])
    dx = float(row_spec["dx"])
    refinement_mode = row_spec["refinement_mode"]
    field_path = Path(row_spec["field_path"])
    row_id = f"{source_id}__{branch}__split_{split_mode}"
    output_dir = RUN_DIR / row_id
    config = sim.VoxelV5Config(
        nx=n,
        ny=n,
        dx=dx,
        dy=dx,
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
        core_mobility=CORE_MOBILITY_CLEAN,
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode=refinement_mode,
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="execute" if split_mode == "execute" else "off",
        split_start_step=20,
        split_max_events=1,
        split_support_quantile=0.85,
        split_min_leaf_count=8,
        split_freeze_refinement_after_execute=False,
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    print(f"[step13] running {row_id}", flush=True)
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = helpers.load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = helpers.load_jsonl(output_dir / "face_table.jsonl")
    return {
        "row_id": row_id,
        "source_id": source_id,
        "branch": branch,
        "split_mode": split_mode,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": telemetry[-1],
        "limiter": limiter_series(telemetry),
        "metrics": helpers.carrier_metrics(leaf_rows, face_rows),
        "split_owner_metrics": split_owner_metrics(output_dir),
    }


def branch_clean(row: dict[str, Any]) -> bool:
    return (
        float(row["final"]["q_e_rel_error"]) <= 1.0e-12
        and row["limiter"]["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and row["limiter"]["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def rel_delta(value: float, base: float) -> float:
    return (value - base) / max(abs(base), 1.0e-12)


def split_success(row: dict[str, Any]) -> bool:
    split = row["split_owner_metrics"]
    event = split["split_events"][0] if split["split_events"] else {}
    return (
        branch_clean(row)
        and int(row["final"]["split_event_count"]) > 0
        and split["split_barrier_face_count"] > 0
        and split["split_barrier_flux_l1"] == 0.0
        and len(split["owners"]) == 2
        and split["daughter_q_balance"] >= 0.10
        and float(event.get("q_e_conservation_error", 1.0)) <= 1.0e-12
    )


def classify_source(source_id: str, source_rows: dict[tuple[str, str], dict[str, Any]]) -> dict[str, Any]:
    branches = ("fixed_coarse", "adaptive_on", "fixed_fine_budget")
    no_rows = {branch: source_rows[(branch, "off")] for branch in branches}
    split_rows = {branch: source_rows[(branch, "execute")] for branch in branches}
    clean_all = all(branch_clean(row) for row in list(no_rows.values()) + list(split_rows.values()))
    split_successes = {branch: split_success(row) for branch, row in split_rows.items()}
    adaptive = split_rows["adaptive_on"]
    no_adaptive = no_rows["adaptive_on"]
    fixed_pressure_max = max(
        float(split_rows["fixed_coarse"]["final"]["split_pressure_max"]),
        float(split_rows["fixed_fine_budget"]["final"]["split_pressure_max"]),
    )
    adaptive_pressure_ratio = float(adaptive["final"]["split_pressure_max"]) / max(fixed_pressure_max, 1.0e-12)
    adaptive_refined_parent_fraction = adaptive["split_owner_metrics"]["split_parent_refined_leaf_fraction"]
    adaptive_flux_delta = rel_delta(float(adaptive["final"]["face_flux_l1"]), float(no_adaptive["final"]["face_flux_l1"]))
    fixed_flux_delta_max = max(
        abs(rel_delta(float(split_rows["fixed_coarse"]["final"]["face_flux_l1"]), float(no_rows["fixed_coarse"]["final"]["face_flux_l1"]))),
        abs(rel_delta(float(split_rows["fixed_fine_budget"]["final"]["face_flux_l1"]), float(no_rows["fixed_fine_budget"]["final"]["face_flux_l1"]))),
    )
    adaptive_locality = (
        split_successes["adaptive_on"]
        and adaptive_refined_parent_fraction >= 0.90
        and adaptive_pressure_ratio >= 10.0
    )
    adaptive_consequence = (
        adaptive_locality
        and abs(adaptive_flux_delta) >= 0.10
        and fixed_flux_delta_max <= 0.10
    )
    fixed_success_count = int(split_successes["fixed_coarse"]) + int(split_successes["fixed_fine_budget"])
    if not clean_all:
        classification = "split_preparing_geometry_limiter_or_conservation_invalid"
    elif adaptive_consequence:
        classification = "split_preparing_geometry_adaptive_barrier_consequence_candidate"
    elif adaptive_locality:
        classification = "split_preparing_geometry_adaptive_locality_without_barrier_consequence"
    elif split_successes["adaptive_on"] and fixed_success_count < 2:
        classification = "split_preparing_geometry_adaptive_execution_advantage_only"
    elif any(split_successes.values()):
        classification = "split_preparing_geometry_broad_split_execution_no_adaptive_specificity"
    else:
        classification = "split_preparing_geometry_no_split_execution"
    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "clean_all": clean_all,
            "adaptive_split_success": split_successes["adaptive_on"],
            "fixed_coarse_split_success": split_successes["fixed_coarse"],
            "fixed_fine_split_success": split_successes["fixed_fine_budget"],
            "adaptive_locality": adaptive_locality,
            "adaptive_consequence": adaptive_consequence,
            "fixed_flux_stable": fixed_flux_delta_max <= 0.10,
        },
        "comparisons": {
            "adaptive_split_pressure_ratio_vs_fixed_max": adaptive_pressure_ratio,
            "adaptive_split_parent_refined_leaf_fraction": adaptive_refined_parent_fraction,
            "adaptive_face_flux_l1_rel_delta_vs_no_split": adaptive_flux_delta,
            "fixed_max_abs_face_flux_l1_rel_delta": fixed_flux_delta_max,
            "adaptive_split_barrier_face_count": adaptive["split_owner_metrics"]["split_barrier_face_count"],
            "fixed_success_count": fixed_success_count,
        },
        "branch_metrics": {
            branch: {
                "no_split_face_flux_l1": no_rows[branch]["final"]["face_flux_l1"],
                "split_face_flux_l1": split_rows[branch]["final"]["face_flux_l1"],
                "split_event_count": split_rows[branch]["final"]["split_event_count"],
                "split_pressure_max": split_rows[branch]["final"]["split_pressure_max"],
                "split_barrier_face_count": split_rows[branch]["split_owner_metrics"]["split_barrier_face_count"],
                "split_parent_refined_leaf_fraction": split_rows[branch]["split_owner_metrics"]["split_parent_refined_leaf_fraction"],
                "q_e_rel_error_split": split_rows[branch]["final"]["q_e_rel_error"],
                "flux_limited_fraction_global_max_split": split_rows[branch]["limiter"]["global_flux_limited_fraction_max"],
                "max_outflow_fraction_global_max_split": split_rows[branch]["limiter"]["global_max_outflow_fraction_max"],
            }
            for branch in branches
        },
    }


def classify_overall(source_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts: dict[str, int] = {}
    for item in source_classes:
        counts[item["classification"]] = counts.get(item["classification"], 0) + 1
    if counts.get("split_preparing_geometry_adaptive_barrier_consequence_candidate", 0):
        return "step13_split_preparing_geometry_adaptive_barrier_consequence_candidate", counts
    if counts.get("split_preparing_geometry_adaptive_locality_without_barrier_consequence", 0):
        return "step13_split_preparing_geometry_adaptive_locality_without_barrier_consequence", counts
    if counts.get("split_preparing_geometry_adaptive_execution_advantage_only", 0):
        return "step13_split_preparing_geometry_adaptive_execution_advantage_only", counts
    if counts.get("split_preparing_geometry_limiter_or_conservation_invalid", 0):
        return "step13_split_preparing_geometry_limiter_or_conservation_boundary", counts
    return "step13_split_preparing_geometry_no_adaptive_split_consequence", counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 13 - Split-Preparing Geometry Panel",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Scope:",
        "",
        "```text",
        "P30 Step 49+ class import, not exact P30 field replay.",
        "No probe-only support is used as proof.",
        "split_freeze_refinement_after_execute=false.",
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
                f"adaptive_split_success: {item['checks']['adaptive_split_success']}",
                f"fixed_coarse_split_success: {item['checks']['fixed_coarse_split_success']}",
                f"fixed_fine_split_success: {item['checks']['fixed_fine_split_success']}",
                f"adaptive_locality: {item['checks']['adaptive_locality']}",
                f"adaptive_consequence: {item['checks']['adaptive_consequence']}",
                f"adaptive_split_pressure_ratio_vs_fixed_max: {c['adaptive_split_pressure_ratio_vs_fixed_max']:.6e}",
                f"adaptive_split_parent_refined_leaf_fraction: {c['adaptive_split_parent_refined_leaf_fraction']:.6e}",
                f"adaptive_face_flux_l1_rel_delta_vs_no_split: {c['adaptive_face_flux_l1_rel_delta_vs_no_split']:.6e}",
                f"fixed_max_abs_face_flux_l1_rel_delta: {c['fixed_max_abs_face_flux_l1_rel_delta']:.6e}",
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
            summary["next_step"]["title"],
            summary["next_step"]["rationale"],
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
    source_ids = [
        "p30_balanced_two_pole_neck",
        "p30_wide_two_pole_thin_neck",
        "p30_northcap30_like",
        "p30_single_bipolar_scar_control",
    ]
    if OUT.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{OUT} already exists; pass --allow-overwrite to rerun")
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = write_sources(source_ids)
    branches = {
        "fixed_coarse": (BASE_N, DOMAIN_SIZE / BASE_N, "off"),
        "adaptive_on": (BASE_N, DOMAIN_SIZE / BASE_N, "quadtree"),
        "fixed_fine_budget": (FINE_N, DOMAIN_SIZE / FINE_N, "off"),
    }
    row_specs: list[dict[str, Any]] = []
    for source_id in source_ids:
        for branch, (n, dx, refinement_mode) in branches.items():
            for split_mode in ("off", "execute"):
                row_specs.append(
                    {
                        "source_id": source_id,
                        "branch": branch,
                        "split_mode": split_mode,
                        "n": n,
                        "dx": dx,
                        "refinement_mode": refinement_mode,
                        "field_path": str(field_paths[(source_id, n)]),
                    }
                )
    max_workers = max(8, int(args.max_workers))
    rows: list[dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(run_row, spec) for spec in row_specs]
        for future in as_completed(futures):
            rows.append(future.result())
    rows.sort(key=lambda row: row["row_id"])
    row_map: dict[str, dict[tuple[str, str], dict[str, Any]]] = {source_id: {} for source_id in source_ids}
    for row in rows:
        row_map[row["source_id"]][(row["branch"], row["split_mode"])] = row
    source_classes = [classify_source(source_id, row_map[source_id]) for source_id in source_ids]
    classification, class_counts = classify_overall(source_classes)
    if classification == "step13_split_preparing_geometry_adaptive_barrier_consequence_candidate":
        interpretation = (
            "At least one split-preparing geometry produced a clean adaptive barrier-only post-split consequence without refinement freeze. "
            "This is the first proper split-geometry candidate in the voxel line, but it remains CPU/reference and source-class bounded."
        )
        next_step = {
            "id": "Step 13B",
            "title": "Replicate adaptive barrier consequence candidate",
            "rationale": "A source-class candidate must survive nearby geometry/seeds before any stronger split claim.",
        }
    elif classification == "step13_split_preparing_geometry_adaptive_locality_without_barrier_consequence":
        interpretation = (
            "Split-preparing geometries create adaptive split locality, but no barrier-only post-split consequence yet. "
            "This matches the Step 12 boundary and says the missing object is post-split coupling, not split pressure."
        )
        next_step = {
            "id": "Step 13B",
            "title": "Post-split coupling design review",
            "rationale": "Do not keep changing source geometry until the missing consequence mechanism is specified.",
        }
    else:
        interpretation = (
            "The first split-preparing panel did not improve over the Step 12 blob-boundary classification."
        )
        next_step = {
            "id": "Step 13B",
            "title": "Reclassify split-preparing source import",
            "rationale": "Determine whether the imported source class was too weak, too broad, or mismatched to voxel v5.",
        }
    summary = {
        "schema_id": "p31_step13_split_preparing_geometry_panel_summary",
        "status": "completed_cpu_reference_parallel_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "execution": {
            "max_workers": max_workers,
            "row_count": len(rows),
            "source_count": len(source_ids),
            "branches": sorted(branches),
            "split_modes": ["off", "execute"],
        },
        "design_contract": {
            "step13_scope": "split-preparing geometry import from P30 Step 49+ classes",
            "not_exact_p30_replay": True,
            "no_probe_support_as_proof": True,
            "mass_closure": "qe_conservative",
            "dt": DT_CLEAN,
            "split_freeze_refinement_after_execute": False,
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
