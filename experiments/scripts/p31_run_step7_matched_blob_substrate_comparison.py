#!/usr/bin/env python3
"""P31 Step 7: matched blob substrate comparison.

Runs CPU/reference pairs over Step 60E-style source families:
  - controlled single Gaussian bg=0.45 ratio/amplitude=0.10
  - controlled multi Gaussian bg=0.45 ratio/amplitude=0.10
  - deterministic legacy-blob-style field from configs/blobs.json

Each source is run with simulation-voxel-v2 using:
  - no refinement reference
  - active-leaf quadtree refinement

The classifier asks whether active refinement changes the carrier relation or
only produces a better-resolved peak/ghost class. This is not abundance proof.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_V2_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v2.py"
OUT = ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"


def load_sim_v2():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v2_for_step7", SIM_V2_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V2_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v2_for_step7"] = module
    spec.loader.exec_module(module)
    return module


def make_single_gaussian(nx: int, ny: int, bg: float, amp: float, sigma: float) -> np.ndarray:
    x = (np.arange(nx, dtype=np.float64) + 0.5)
    y = (np.arange(ny, dtype=np.float64) + 0.5)
    xx, yy = np.meshgrid(x, y)
    cx = 0.5 * nx
    cy = 0.5 * ny
    r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    return bg + amp * np.exp(-0.5 * r2 / max(sigma * sigma, 1.0e-12))


def make_multi_gaussian(nx: int, ny: int, bg: float, amp: float, sigma: float) -> np.ndarray:
    x = (np.arange(nx, dtype=np.float64) + 0.5)
    y = (np.arange(ny, dtype=np.float64) + 0.5)
    xx, yy = np.meshgrid(x, y)
    cx = 0.5 * nx
    cy = 0.5 * ny
    density = np.full((ny, nx), bg, dtype=np.float64)
    offsets = [(-0.22, -0.18), (0.18, 0.14), (-0.05, 0.26)]
    for idx, (ox, oy) in enumerate(offsets):
        px = cx + ox * nx
        py = cy + oy * ny
        s = sigma * (0.75 + 0.2 * idx)
        r2 = (xx - px) ** 2 + (yy - py) ** 2
        density += (amp / len(offsets)) * np.exp(-0.5 * r2 / max(s * s, 1.0e-12))
    return density


def make_legacy_blob_field(nx: int, ny: int, seed: int) -> np.ndarray:
    blob_config = json.loads((ROOT / "configs" / "blobs.json").read_text(encoding="utf-8"))
    x = (np.arange(nx, dtype=np.float64) + 0.5)
    y = (np.arange(ny, dtype=np.float64) + 0.5)
    xx, yy = np.meshgrid(x, y)
    domain_x_max = max(nx - 1, 1)
    domain_y_max = max(ny - 1, 1)
    field = np.zeros((ny, nx), dtype=np.float64)
    for blob in blob_config["blobs"]:
        cx = float(blob["x"]) * domain_x_max
        cy = float(blob["y"]) * domain_y_max
        sigma = float(blob["sigma"])
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        field += np.exp(-0.5 * r2 / max(sigma * sigma, 1.0e-12))
    rng = np.random.default_rng(seed)
    field += 0.05 * rng.standard_normal((ny, nx))
    return np.maximum(field, 1.0e-6)


def write_field(path: Path, field: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=field)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def physical_top_area_metrics(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]], top_area_fraction: float = 0.01) -> dict[str, float]:
    total_area = sum(float(row["area"]) for row in leaf_rows)
    total_q = sum(float(row["q_e"]) for row in leaf_rows)
    sorted_leaves = sorted(leaf_rows, key=lambda row: float(row["c"]), reverse=True)
    target_area = total_area * top_area_fraction
    top_ids: set[int] = set()
    top_area = 0.0
    top_q = 0.0
    for row in sorted_leaves:
        if top_area >= target_area and top_ids:
            break
        leaf_id = int(row["leaf_id"])
        top_ids.add(leaf_id)
        top_area += float(row["area"])
        top_q += float(row["q_e"])

    flux_authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        amount = abs(float(face["face_flux"]))
        flux_authority[int(face["left_leaf_id"])] += amount
        flux_authority[int(face["right_leaf_id"])] += amount
    total_flux = sum(flux_authority.values())
    top_flux = sum(flux_authority.get(leaf_id, 0.0) for leaf_id in top_ids)
    return {
        "top_physical_area_fraction": top_area / max(total_area, 1.0e-12),
        "top_physical_area_q_fraction": top_q / max(total_q, 1.0e-12),
        "nonpeak_q_fraction_by_physical_area": 1.0 - top_q / max(total_q, 1.0e-12),
        "top_physical_area_flux_authority_fraction": top_flux / max(total_flux, 1.0e-12),
        "nonpeak_flux_authority_fraction_by_physical_area": 1.0 - top_flux / max(total_flux, 1.0e-12),
        "total_flux_authority": total_flux,
    }


def refined_child_metrics(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[str, float]:
    child_ids = {int(row["leaf_id"]) for row in leaf_rows if row["parent_id"] is not None}
    flux_authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        amount = abs(float(face["face_flux"]))
        flux_authority[int(face["left_leaf_id"])] += amount
        flux_authority[int(face["right_leaf_id"])] += amount
    total_flux = sum(flux_authority.values())
    child_flux = sum(flux_authority.get(leaf_id, 0.0) for leaf_id in child_ids)
    child_q = sum(float(row["q_e"]) for row in leaf_rows if int(row["leaf_id"]) in child_ids)
    total_q = sum(float(row["q_e"]) for row in leaf_rows)
    return {
        "refined_child_leaf_count": len(child_ids),
        "refined_child_q_fraction": child_q / max(total_q, 1.0e-12),
        "refined_child_flux_authority_fraction": child_flux / max(total_flux, 1.0e-12),
    }


def run_row(sim, row_id: str, field_path: Path, refinement_mode: str, steps: int, snapshot_interval: int) -> dict[str, Any]:
    print(f"[step7] running {row_id} refinement_mode={refinement_mode} steps={steps}", flush=True)
    output_dir = RUN_DIR / row_id
    config = sim.VoxelV2Config(
        nx=32,
        ny=32,
        dx=1.0,
        dy=1.0,
        dt=0.05,
        steps=steps,
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode=refinement_mode,
        refinement_trigger="density_gradient",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        snapshot_interval=snapshot_interval,
    )
    _, rows = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(output_dir / "face_table.jsonl")
    final = rows[-1]
    metrics = {
        **physical_top_area_metrics(leaf_rows, face_rows),
        **refined_child_metrics(leaf_rows, face_rows),
    }
    return {
        "row_id": row_id,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "final": final,
        "metrics": metrics,
    }


def classify_pair(source_id: str, reference: dict[str, Any], adaptive: dict[str, Any]) -> dict[str, Any]:
    ref_final = reference["final"]
    ad_final = adaptive["final"]
    ad_metrics = adaptive["metrics"]
    ref_metrics = reference["metrics"]

    checks = {
        "adaptive_mass_conserved": ad_final["q_e_rel_error"] <= 1.0e-12,
        "adaptive_refined": ad_final["refinement_event_count"] > 0,
        "refined_children_active": ad_final["refined_child_active_leaf_count"] > 0,
        "refined_children_flux_authority": ad_final["refined_child_flux_authority_total"] > 0.0,
        "nonpeak_flux_authority_survives": ad_metrics["nonpeak_flux_authority_fraction_by_physical_area"] >= 0.50,
        "refined_child_flux_share_material": ad_metrics["refined_child_flux_authority_fraction"] >= 0.10,
        "omega_h_nonempty": ad_final["omega_h_active_leaf_count"] > 0,
        "reference_not_adaptive": ref_final["refinement_event_count"] == 0,
    }

    if not checks["adaptive_mass_conserved"]:
        cls = "adaptive_mass_conservation_failure"
    elif not checks["adaptive_refined"]:
        cls = "fixed_grid_equivalence_only"
    elif all(checks.values()):
        cls = "adaptive_refined_active_carrier_candidate_cpu_reference"
    elif checks["refined_children_flux_authority"] and checks["omega_h_nonempty"]:
        cls = "adaptive_refined_flux_active_but_carrier_contract_incomplete"
    else:
        cls = "adaptive_peak_with_passive_ghost_or_inactive_refinement"

    return {
        "source_id": source_id,
        "classification": cls,
        "checks": checks,
        "reference_final": ref_final,
        "adaptive_final": ad_final,
        "reference_metrics": ref_metrics,
        "adaptive_metrics": ad_metrics,
        "comparison": {
            "leaf_count_delta": ad_final["leaf_count"] - ref_final["leaf_count"],
            "top_physical_area_q_fraction_delta": (
                ad_metrics["top_physical_area_q_fraction"] - ref_metrics["top_physical_area_q_fraction"]
            ),
            "nonpeak_flux_authority_fraction_delta": (
                ad_metrics["nonpeak_flux_authority_fraction_by_physical_area"]
                - ref_metrics["nonpeak_flux_authority_fraction_by_physical_area"]
            ),
            "face_flux_l1_delta": ad_final["face_flux_l1"] - ref_final["face_flux_l1"],
        },
    }


def main() -> None:
    sim = load_sim_v2()
    OUT.mkdir(parents=True, exist_ok=True)
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)

    sources = {
        "controlled_single_gaussian_bg045_ratio010": make_single_gaussian(32, 32, 0.45, 0.10, 8.0),
        "controlled_multi_gaussian_bg045_ratio010": make_multi_gaussian(32, 32, 0.45, 0.10, 8.0),
        "legacy_blob_config_deterministic_seed2701": make_legacy_blob_field(32, 32, 2701),
    }
    field_paths: dict[str, Path] = {}
    for source_id, field in sources.items():
        path = SOURCE_DIR / f"{source_id}.npz"
        write_field(path, field)
        field_paths[source_id] = path

    rows: list[dict[str, Any]] = []
    pairs: list[dict[str, Any]] = []
    for source_id, field_path in field_paths.items():
        reference = run_row(
            sim,
            row_id=f"{source_id}__reference_no_refinement",
            field_path=field_path,
            refinement_mode="off",
            steps=30,
            snapshot_interval=10,
        )
        adaptive = run_row(
            sim,
            row_id=f"{source_id}__adaptive_quadtree",
            field_path=field_path,
            refinement_mode="quadtree",
            steps=30,
            snapshot_interval=10,
        )
        rows.extend([reference, adaptive])
        pairs.append(classify_pair(source_id, reference, adaptive))

    class_counts: dict[str, int] = {}
    for pair in pairs:
        class_counts[pair["classification"]] = class_counts.get(pair["classification"], 0) + 1

    all_candidate = all(
        pair["classification"] == "adaptive_refined_active_carrier_candidate_cpu_reference"
        for pair in pairs
    )
    any_candidate = any(
        pair["classification"] == "adaptive_refined_active_carrier_candidate_cpu_reference"
        for pair in pairs
    )
    if all_candidate:
        overall_class = "step7_all_sources_adaptive_refined_active_carrier_candidates_cpu_reference"
    elif any_candidate:
        overall_class = "step7_mixed_adaptive_refined_active_carrier_candidate_cpu_reference"
    else:
        overall_class = "step7_no_adaptive_refined_active_carrier_candidate"

    summary = {
        "schema_id": "p31_step7_matched_blob_substrate_comparison_v1",
        "status": "completed_cpu_reference_matched_substrate_comparison",
        "classification": overall_class,
        "claim_boundary": (
            "Step 7 is CPU/reference substrate evidence only. Candidate classes "
            "do not prove abundance, recurrent basin multiplication, or CUDA "
            "readiness."
        ),
        "source_count": len(sources),
        "row_count": len(rows),
        "class_counts": class_counts,
        "pairs": pairs,
        "rows": rows,
        "next_step": {
            "step": "7A",
            "title": "Response-window and ghost-control classifier",
            "reason": (
                "Step 7 can identify active refined carrier candidates, but "
                "needs a response-window audit and passive-ghost controls "
                "before any stronger P31 claim."
            ),
        },
    }

    report_lines = [
        "# P31 Step 7 - Matched Blob Substrate Comparison",
        "",
        "Classification:",
        "",
        "```text",
        overall_class,
        "```",
        "",
        "Class counts:",
        "",
        "```text",
    ]
    for cls, count in sorted(class_counts.items()):
        report_lines.append(f"{cls}: {count}")
    report_lines.extend(["```", "", "Pair results:", ""])
    for pair in pairs:
        report_lines.extend(
            [
                f"## {pair['source_id']}",
                "",
                "```text",
                pair["classification"],
                f"leaf_count_delta: {pair['comparison']['leaf_count_delta']}",
                f"refined_child_flux_fraction: {pair['adaptive_metrics']['refined_child_flux_authority_fraction']:.6f}",
                f"nonpeak_flux_fraction: {pair['adaptive_metrics']['nonpeak_flux_authority_fraction_by_physical_area']:.6f}",
                f"top_area_q_fraction_delta: {pair['comparison']['top_physical_area_q_fraction_delta']:.6f}",
                "```",
                "",
            ]
        )
    report_lines.extend(
        [
            "Claim boundary:",
            "",
            "```text",
            "CPU/reference matched comparison only.",
            "No abundance, recurrent basin multiplication, or CUDA readiness claim.",
            "```",
            "",
        ]
    )

    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text("\n".join(report_lines), encoding="utf-8")
    print(json.dumps({"output": str(OUT), "classification": overall_class, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
