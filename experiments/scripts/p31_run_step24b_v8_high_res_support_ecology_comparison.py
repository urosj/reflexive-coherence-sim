#!/usr/bin/env python3
"""P31 Step 24B: v8 high-resolution support-ecology comparison.

Step 24A made 128/256/512 face construction practical. Step 24B uses that
readiness for the first bounded support-ecology comparison: fixed uniform
support, adaptive support, and fixed-fine support under the same v8 RC loop.

The classifier asks what support masks actually appear. It does not promote a
fixed-dx material-limiter claim.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SIM_V8_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v8.py"
OUT = ROOT / "outputs" / "p31" / "step24b-v8-high-res-support-ecology-comparison-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"
MASK_DIR = OUT / "support_masks"

DOMAIN_SIZE = 32.0
EPS = 1.0e-12


REGION_SPECS = {
    "target_west": {"center": (11.0, 16.0), "radius": 3.25, "role": "declared_target"},
    "active_null_east": {"center": (21.0, 16.0), "radius": 3.25, "role": "active_shifted_comparator"},
    "active_null_north": {"center": (16.0, 22.0), "radius": 3.25, "role": "active_shifted_comparator"},
}


def load_sim_v8() -> Any:
    spec = importlib.util.spec_from_file_location("simulation_voxel_v8_for_step24b", SIM_V8_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V8_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v8_for_step24b"] = module
    spec.loader.exec_module(module)
    return module


def centers(n: int, dx: float) -> np.ndarray:
    return (np.arange(n, dtype=np.float64) + 0.5) * dx


def gaussian(xx: np.ndarray, yy: np.ndarray, center: tuple[float, float], sigma: float, amp: float) -> np.ndarray:
    r2 = (xx - center[0]) ** 2 + (yy - center[1]) ** 2
    return amp * np.exp(-0.5 * r2 / max(sigma * sigma, EPS))


def make_support_ecology_field(n: int, dx: float) -> np.ndarray:
    x = centers(n, dx)
    y = centers(n, dx)
    xx, yy = np.meshgrid(x, y)
    field = np.full((n, n), 0.45, dtype=np.float64)

    # Broad body makes shifted comparators active rather than empty null zones.
    field += gaussian(xx, yy, (16.0, 16.0), 7.25, 0.020)
    field += gaussian(xx, yy, (16.0, 18.5), 5.0, 0.010)

    # Declared target plus active shifted comparators.
    field += gaussian(xx, yy, REGION_SPECS["target_west"]["center"], 2.25, 0.100)
    field += gaussian(xx, yy, REGION_SPECS["active_null_east"]["center"], 2.25, 0.080)
    field += gaussian(xx, yy, REGION_SPECS["active_null_north"]["center"], 2.25, 0.065)

    # Weak bridge pressure to avoid isolated-empty comparison objects.
    field += gaussian(xx, yy, (16.0, 16.0), 2.75, 0.016)
    return field


def write_field(path: Path, field: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=field)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def flux_authority_by_leaf(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[int, float]:
    authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face.get("boundary_type") != "internal" or face.get("right_leaf_id") is None:
            continue
        amount = abs(float(face["face_flux"]))
        authority[int(face["left_leaf_id"])] += amount
        authority[int(face["right_leaf_id"])] += amount
    return authority


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    if not telemetry:
        return {
            "global_flux_limited_fraction_max": 1.0,
            "global_max_outflow_fraction_max": float("inf"),
            "dt_cfl_suggested_min": 0.0,
        }
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
    }


def top_fraction_mask(values: np.ndarray, fraction: float) -> np.ndarray:
    flat = values.reshape(-1)
    count = max(1, int(math.ceil(float(fraction) * flat.size)))
    threshold = float(np.partition(flat, flat.size - count)[flat.size - count])
    return values >= threshold


def low_fraction_mask(values: np.ndarray, fraction: float) -> np.ndarray:
    flat = values.reshape(-1)
    count = max(1, int(math.ceil(float(fraction) * flat.size)))
    threshold = float(np.partition(flat, count - 1)[count - 1])
    return values <= threshold


def region_masks(eval_n: int) -> dict[str, np.ndarray]:
    dx = DOMAIN_SIZE / float(eval_n)
    x = centers(eval_n, dx)
    y = centers(eval_n, dx)
    xx, yy = np.meshgrid(x, y)
    masks = {}
    for region_id, spec in REGION_SPECS.items():
        cx, cy = spec["center"]
        radius = float(spec["radius"])
        masks[region_id] = ((xx - cx) ** 2 + (yy - cy) ** 2) <= radius * radius
    return masks


def rasterize_row(
    leaf_rows: list[dict[str, Any]],
    flux_authority: dict[int, float],
    eval_n: int,
) -> dict[str, np.ndarray]:
    dx_eval = DOMAIN_SIZE / float(eval_n)
    c = np.zeros((eval_n, eval_n), dtype=np.float64)
    q_density = np.zeros_like(c)
    flux_density = np.zeros_like(c)
    metric_density = np.ones_like(c)
    rb_density = np.zeros_like(c)
    level = np.zeros((eval_n, eval_n), dtype=np.int16)
    leaf_id_grid = np.full((eval_n, eval_n), -1, dtype=np.int64)
    for row in leaf_rows:
        leaf_id = int(row["leaf_id"])
        x0 = float(row["x0"])
        y0 = float(row["y0"])
        x1 = x0 + float(row["dx"])
        y1 = y0 + float(row["dy"])
        i0 = max(0, int(math.floor((x0 + EPS) / dx_eval)))
        i1 = min(eval_n, int(math.ceil((x1 - EPS) / dx_eval)))
        j0 = max(0, int(math.floor((y0 + EPS) / dx_eval)))
        j1 = min(eval_n, int(math.ceil((y1 - EPS) / dx_eval)))
        if i1 <= i0 or j1 <= j0:
            continue
        area = max(float(row["area"]), EPS)
        c_value = float(row["c"])
        c[j0:j1, i0:i1] = c_value
        q_density[j0:j1, i0:i1] = float(row["q_e"]) / area
        flux_density[j0:j1, i0:i1] = float(flux_authority.get(leaf_id, 0.0)) / area
        metric_density[j0:j1, i0:i1] = float(row.get("metric_volume", area)) / area
        rb_density[j0:j1, i0:i1] = math.sqrt(float(row["rb_x"]) ** 2 + float(row["rb_y"]) ** 2)
        level[j0:j1, i0:i1] = int(row["level"])
        leaf_id_grid[j0:j1, i0:i1] = leaf_id
    return {
        "c": c,
        "q_density": q_density,
        "flux_density": flux_density,
        "metric_density": metric_density,
        "rb_density": rb_density,
        "level": level,
        "leaf_id": leaf_id_grid,
    }


def fraction(total: float, denom: float) -> float:
    return float(total / max(denom, EPS))


def mask_summary(mask: np.ndarray, arrays: dict[str, np.ndarray], active_mask: np.ndarray) -> dict[str, float]:
    cell_area = (DOMAIN_SIZE / float(mask.shape[0])) ** 2
    total_q = float(np.sum(arrays["q_density"]) * cell_area)
    total_flux = float(np.sum(arrays["flux_density"]) * cell_area)
    total_metric_excess = float(np.sum(np.maximum(arrays["metric_density"] - 1.0, 0.0)) * cell_area)
    region_area = float(np.sum(mask) * cell_area)
    q = float(np.sum(arrays["q_density"][mask]) * cell_area)
    flux = float(np.sum(arrays["flux_density"][mask]) * cell_area)
    metric_excess = float(np.sum(np.maximum(arrays["metric_density"][mask] - 1.0, 0.0)) * cell_area)
    active_area = float(np.sum(mask & active_mask) * cell_area)
    refined_area = float(np.sum(mask & (arrays["level"] > 0)) * cell_area)
    return {
        "area": region_area,
        "area_fraction": fraction(region_area, DOMAIN_SIZE * DOMAIN_SIZE),
        "q_fraction": fraction(q, total_q),
        "flux_fraction": fraction(flux, total_flux),
        "metric_excess_fraction": fraction(metric_excess, total_metric_excess),
        "active_area_coverage": fraction(active_area, region_area),
        "refined_area_coverage": fraction(refined_area, region_area),
        "mean_c": float(np.mean(arrays["c"][mask])) if np.any(mask) else 0.0,
        "mean_flux_density": float(np.mean(arrays["flux_density"][mask])) if np.any(mask) else 0.0,
        "mean_level": float(np.mean(arrays["level"][mask])) if np.any(mask) else 0.0,
    }


def jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    if union == 0:
        return 1.0
    return float(np.sum(a & b) / union)


def row_support_ecology(row_dir: Path, row_id: str, eval_n: int) -> dict[str, Any]:
    leaf_rows = load_jsonl(row_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(row_dir / "face_table.jsonl")
    telemetry = load_jsonl(row_dir / "telemetry.jsonl")
    metadata = load_json(row_dir / "metadata.json")
    final = telemetry[-1] if telemetry else metadata.get("final_summary", {})
    authority = flux_authority_by_leaf(leaf_rows, face_rows)
    arrays = rasterize_row(leaf_rows, authority, eval_n)

    active_threshold = max(float(np.mean(arrays["c"])), float(np.quantile(arrays["c"], 0.65)))
    active_mask = arrays["c"] >= active_threshold
    peak_mask = top_fraction_mask(arrays["c"], 0.01)
    top10_mask = top_fraction_mask(arrays["c"], 0.10)
    body_mask = top10_mask & ~peak_mask
    low_c_mask = low_fraction_mask(arrays["c"], 0.50)
    ghost_mask = low_c_mask & (arrays["metric_density"] > np.quantile(arrays["metric_density"], 0.65))
    refined_mask = arrays["level"] > 0
    masks = region_masks(eval_n)

    global_parts = {
        "active_support": mask_summary(active_mask, arrays, active_mask),
        "peak_top01": mask_summary(peak_mask, arrays, active_mask),
        "body_top10_minus_peak": mask_summary(body_mask, arrays, active_mask),
        "low_c_metric_ghost": mask_summary(ghost_mask, arrays, active_mask),
        "refined_support": mask_summary(refined_mask, arrays, active_mask),
    }
    region_parts = {
        region_id: {
            **mask_summary(mask, arrays, active_mask),
            "peak_coverage": fraction(float(np.sum(mask & peak_mask)), float(np.sum(mask))),
            "body_coverage": fraction(float(np.sum(mask & body_mask)), float(np.sum(mask))),
            "ghost_coverage": fraction(float(np.sum(mask & ghost_mask)), float(np.sum(mask))),
        }
        for region_id, mask in masks.items()
    }
    target = region_parts["target_west"]
    nulls = {key: value for key, value in region_parts.items() if key.startswith("active_null")}
    max_null_flux = max(value["flux_fraction"] for value in nulls.values())
    max_null_q = max(value["q_fraction"] for value in nulls.values())
    max_null_active = max(value["active_area_coverage"] for value in nulls.values())
    max_null_refined = max(value["refined_area_coverage"] for value in nulls.values())
    target_margins = {
        "target_minus_max_active_null_flux_fraction": float(target["flux_fraction"] - max_null_flux),
        "target_minus_max_active_null_q_fraction": float(target["q_fraction"] - max_null_q),
        "target_minus_max_active_null_active_coverage": float(target["active_area_coverage"] - max_null_active),
        "target_minus_max_active_null_refined_coverage": float(target["refined_area_coverage"] - max_null_refined),
    }

    MASK_DIR.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        MASK_DIR / f"{row_id}__masks_eval{eval_n}.npz",
        c=arrays["c"],
        q_density=arrays["q_density"],
        flux_density=arrays["flux_density"],
        metric_density=arrays["metric_density"],
        level=arrays["level"],
        active_mask=active_mask,
        peak_mask=peak_mask,
        body_mask=body_mask,
        ghost_mask=ghost_mask,
        refined_mask=refined_mask,
        **{f"{region_id}_mask": mask for region_id, mask in masks.items()},
    )

    return {
        "row_id": row_id,
        "row_dir": str(row_dir.relative_to(ROOT)),
        "eval_n": eval_n,
        "final": final,
        "limiter": limiter_series(telemetry),
        "global_parts": global_parts,
        "regions": region_parts,
        "target_margins": target_margins,
        "mask_counts": {
            "active": int(np.sum(active_mask)),
            "peak": int(np.sum(peak_mask)),
            "body": int(np.sum(body_mask)),
            "ghost": int(np.sum(ghost_mask)),
            "refined": int(np.sum(refined_mask)),
        },
        "mask_path": str((MASK_DIR / f"{row_id}__masks_eval{eval_n}.npz").relative_to(ROOT)),
    }


def build_source_fields(base_n: int, fine_n: int) -> dict[int, Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    paths: dict[int, Path] = {}
    for n in sorted({base_n, fine_n}):
        dx = DOMAIN_SIZE / float(n)
        field = make_support_ecology_field(n, dx)
        path = SOURCE_DIR / f"support_ecology_target_active_null__n{n}.npz"
        write_field(path, field)
        paths[n] = path
    return paths


def run_row(
    sim: Any,
    row_id: str,
    n: int,
    field_path: Path,
    refinement_mode: str,
    args: argparse.Namespace,
) -> dict[str, Any]:
    output_dir = RUN_DIR / row_id
    print(f"[step24b] running {row_id}", flush=True)
    config = sim.VoxelV8Config(
        nx=n,
        ny=n,
        dx=DOMAIN_SIZE / float(n),
        dy=DOMAIN_SIZE / float(n),
        dt=float(args.dt),
        steps=int(args.steps),
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure="qe_conservative",
        projection_mode="off",
        diffusivity=0.05,
        metric_strength=0.25,
        metric_clip=4.0,
        lam_pot=0.50,
        kappa_grad=2.0,
        core_mobility=float(args.core_mobility),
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
        refinement_threshold_quantile=float(args.refinement_threshold_quantile),
        refinement_max_events_per_step=int(args.refinement_max_events_per_step),
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="off",
        snapshot_interval=max(1, int(args.snapshot_interval)),
    )
    start = time.perf_counter()
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    elapsed = time.perf_counter() - start
    support = row_support_ecology(output_dir, row_id, int(args.eval_n))
    return {
        "row_id": row_id,
        "branch": row_id,
        "n": n,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "elapsed_seconds": elapsed,
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "support": support,
    }


def run_row_task(task: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    sim = load_sim_v8()
    args = argparse.Namespace(**task["args"])
    key = str(task["key"])
    row = run_row(
        sim,
        str(task["row_id"]),
        int(task["n"]),
        Path(task["field_path"]),
        str(task["refinement_mode"]),
        args,
    )
    return key, row


def compare_masks(row_a: dict[str, Any], row_b: dict[str, Any]) -> dict[str, float]:
    data_a = np.load(ROOT / row_a["support"]["mask_path"])
    data_b = np.load(ROOT / row_b["support"]["mask_path"])
    return {
        "active_jaccard": jaccard(data_a["active_mask"].astype(bool), data_b["active_mask"].astype(bool)),
        "peak_jaccard": jaccard(data_a["peak_mask"].astype(bool), data_b["peak_mask"].astype(bool)),
        "body_jaccard": jaccard(data_a["body_mask"].astype(bool), data_b["body_mask"].astype(bool)),
        "ghost_jaccard": jaccard(data_a["ghost_mask"].astype(bool), data_b["ghost_mask"].astype(bool)),
        "refined_jaccard": jaccard(data_a["refined_mask"].astype(bool), data_b["refined_mask"].astype(bool)),
        "c_l1_mean": float(np.mean(np.abs(data_a["c"] - data_b["c"]))),
        "flux_density_l1_mean": float(np.mean(np.abs(data_a["flux_density"] - data_b["flux_density"]))),
        "metric_density_l1_mean": float(np.mean(np.abs(data_a["metric_density"] - data_b["metric_density"]))),
    }


def branch_clean(row: dict[str, Any]) -> bool:
    final = row["support"]["final"]
    limiter = row["support"]["limiter"]
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and float(final["face_antisymmetry_error"]) <= 1.0e-12
        and float(limiter["global_flux_limited_fraction_max"]) <= 0.20
        and float(limiter["global_max_outflow_fraction_max"]) <= 1.50
    )


def classify(rows: dict[str, dict[str, Any]], comparisons: dict[str, dict[str, float]]) -> tuple[str, dict[str, Any], str]:
    adaptive = rows["adaptive_128_l1"]
    fixed128 = rows["fixed_128"]
    fixed256 = rows["fixed_256"]
    all_clean = all(branch_clean(row) for row in rows.values())
    adaptive_final = adaptive["support"]["final"]
    adaptive_refined = (
        int(adaptive_final["refinement_event_count"]) > 0
        and int(adaptive_final["leaf_count"]) > int(fixed128["support"]["final"]["leaf_count"])
        and adaptive["support"]["global_parts"]["refined_support"]["flux_fraction"] > 0.0
    )
    coarse_mask_diff = (
        comparisons["adaptive_vs_fixed128"]["active_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed128"]["body_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed128"]["flux_density_l1_mean"] > 1.0e-4
    )
    fine_mask_diff = (
        comparisons["adaptive_vs_fixed256"]["active_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed256"]["body_jaccard"] < 0.98
        or comparisons["adaptive_vs_fixed256"]["flux_density_l1_mean"] > 1.0e-4
    )
    adaptive_margin = adaptive["support"]["target_margins"]
    fixed128_margin = fixed128["support"]["target_margins"]
    specificity_shift = any(
        abs(float(adaptive_margin[key]) - float(fixed128_margin[key])) >= 0.01
        for key in (
            "target_minus_max_active_null_flux_fraction",
            "target_minus_max_active_null_q_fraction",
            "target_minus_max_active_null_active_coverage",
            "target_minus_max_active_null_refined_coverage",
        )
    )
    target_specific = (
        adaptive_margin["target_minus_max_active_null_flux_fraction"] > 0.01
        and adaptive_margin["target_minus_max_active_null_active_coverage"] > 0.0
    )
    if not all_clean:
        classification = "step24b_high_res_support_ecology_invalid_limiter_or_mass"
        interpretation = (
            "At least one branch failed the clean mass/limiter gate. The support masks are diagnostic only."
        )
    elif adaptive_refined and coarse_mask_diff and fine_mask_diff and target_specific:
        classification = "step24b_adaptive_support_ecology_target_specific_difference_candidate"
        interpretation = (
            "Adaptive support refined active regions and produced support masks that differ from both fixed controls, "
            "with a positive target-vs-active-null margin. This is a support-ecology difference candidate, not a "
            "fixed-dx material-limiter proof."
        )
    elif adaptive_refined and coarse_mask_diff and fine_mask_diff:
        classification = "step24b_adaptive_support_ecology_difference_fixed_dx_unresolved"
        interpretation = (
            "Adaptive support refined active regions and produced support masks that differ from fixed coarse and "
            "fixed-fine controls, but the difference is not yet target-specific against active nulls."
        )
    elif adaptive_refined and coarse_mask_diff:
        classification = "step24b_adaptive_support_differs_from_fixed128_but_not_fixed256"
        interpretation = (
            "Adaptive support differs from fixed 128, but fixed 256 absorbs the difference. This is a resolution/control "
            "equivalence boundary, not a fixed-dx material-limiter result."
        )
    elif adaptive_refined:
        classification = "step24b_refinement_present_without_material_support_mask_difference"
        interpretation = (
            "Adaptive refinement occurred, but the high-resolution support masks do not materially differ from fixed "
            "controls under this classifier."
        )
    else:
        classification = "step24b_no_adaptive_support_ecology_difference"
        interpretation = "Adaptive refinement did not produce a support-ecology difference in this bounded slice."

    checks = {
        "all_branches_clean": all_clean,
        "adaptive_refined": adaptive_refined,
        "coarse_mask_diff": coarse_mask_diff,
        "fine_mask_diff": fine_mask_diff,
        "specificity_shift_vs_fixed128": specificity_shift,
        "adaptive_target_specific_margin_positive": target_specific,
    }
    return classification, checks, interpretation


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 24B - v8 High-Resolution Support Ecology Comparison",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Mask comparisons:",
        "",
        "```json",
        json.dumps(summary["comparisons"], indent=2, sort_keys=True),
        "```",
        "",
        "Branch summaries:",
        "",
    ]
    for branch, row in summary["rows"].items():
        final = row["support"]["final"]
        margins = row["support"]["target_margins"]
        parts = row["support"]["global_parts"]
        lines.extend(
            [
                f"## {branch}",
                "",
                "```text",
                f"leaf_count: {final['leaf_count']}",
                f"face_count: {final['face_count']}",
                f"q_e_rel_error: {final['q_e_rel_error']}",
                f"flux_limited_fraction_global_max: {row['support']['limiter']['global_flux_limited_fraction_max']}",
                f"refinement_event_count: {final['refinement_event_count']}",
                f"active_area_fraction: {parts['active_support']['area_fraction']}",
                f"active_flux_fraction: {parts['active_support']['flux_fraction']}",
                f"peak_q_fraction: {parts['peak_top01']['q_fraction']}",
                f"body_flux_fraction: {parts['body_top10_minus_peak']['flux_fraction']}",
                f"refined_area_fraction: {parts['refined_support']['area_fraction']}",
                f"refined_flux_fraction: {parts['refined_support']['flux_fraction']}",
                f"target_minus_max_null_flux: {margins['target_minus_max_active_null_flux_fraction']}",
                f"target_minus_max_null_active: {margins['target_minus_max_active_null_active_coverage']}",
                f"target_minus_max_null_refined: {margins['target_minus_max_active_null_refined_coverage']}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Claim ceiling:",
            "",
            "```text",
            summary["claim_ceiling"],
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
    parser.add_argument("--base-n", type=int, default=128)
    parser.add_argument("--fine-n", type=int, default=256)
    parser.add_argument("--eval-n", type=int, default=256)
    parser.add_argument("--steps", type=int, default=16)
    parser.add_argument("--dt", type=float, default=0.0015)
    parser.add_argument("--core-mobility", type=float, default=0.20)
    parser.add_argument("--refinement-threshold-quantile", type=float, default=0.995)
    parser.add_argument("--refinement-max-events-per-step", type=int, default=64)
    parser.add_argument("--snapshot-interval", type=int, default=4)
    parser.add_argument("--max-workers", type=int, default=8)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    sim = load_sim_v8()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    MASK_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = build_source_fields(int(args.base_n), int(args.fine_n))
    arg_payload = vars(args).copy()
    tasks = [
        {
            "key": "fixed_128",
            "row_id": "fixed_128",
            "n": int(args.base_n),
            "field_path": str(field_paths[int(args.base_n)]),
            "refinement_mode": "off",
            "args": arg_payload,
        },
        {
            "key": "adaptive_128_l1",
            "row_id": "adaptive_128_l1",
            "n": int(args.base_n),
            "field_path": str(field_paths[int(args.base_n)]),
            "refinement_mode": "quadtree",
            "args": arg_payload,
        },
        {
            "key": "fixed_256",
            "row_id": "fixed_256",
            "n": int(args.fine_n),
            "field_path": str(field_paths[int(args.fine_n)]),
            "refinement_mode": "off",
            "args": arg_payload,
        },
    ]
    worker_count = max(1, min(int(args.max_workers), len(tasks)))
    rows: dict[str, dict[str, Any]] = {}
    if worker_count == 1:
        for task in tasks:
            key, row = run_row_task(task)
            rows[key] = row
    else:
        with ProcessPoolExecutor(max_workers=worker_count) as executor:
            futures = [executor.submit(run_row_task, task) for task in tasks]
            for future in as_completed(futures):
                key, row = future.result()
                rows[key] = row
    comparisons = {
        "adaptive_vs_fixed128": compare_masks(rows["adaptive_128_l1"], rows["fixed_128"]),
        "adaptive_vs_fixed256": compare_masks(rows["adaptive_128_l1"], rows["fixed_256"]),
        "fixed256_vs_fixed128": compare_masks(rows["fixed_256"], rows["fixed_128"]),
    }
    classification, checks, interpretation = classify(rows, comparisons)
    summary = {
        "schema_id": "p31_step24b_v8_high_res_support_ecology_comparison_v1",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24b_v8_high_res_support_ecology_comparison.py",
        "simulator": "simulations/active/simulation-voxel-v8.py",
        "design_contract": {
            "question": (
                "Do fixed uniform support and adaptive voxel support express different support-area masks, "
                "active-null relations, and peak/body/ghost partitions under a matched v8 regime?"
            ),
            "base_n": int(args.base_n),
            "fine_n": int(args.fine_n),
            "eval_n": int(args.eval_n),
            "steps": int(args.steps),
            "dt": float(args.dt),
            "max_workers": int(args.max_workers),
            "execution_model": "row_parallel_process_pool_for_independent_branches",
            "branches": list(rows),
            "region_specs": REGION_SPECS,
        },
        "checks": checks,
        "comparisons": comparisons,
        "rows": rows,
        "interpretation": interpretation,
        "claim_ceiling": (
            "CPU/reference v8 support-ecology comparison only. Supports mask/support classification at high "
            "resolution. Does not prove fixed dx is the material limiter, does not compare against v22/v23 CUDA, "
            "and does not support abundance, reproduction, identity, or native topology memory."
        ),
        "next_step": (
            "If support differences are present, Step 24C should classify whether they are useful support "
            "capacity, resolution-equivalent detail, or active-null-generic refinement before any new geometry "
            "or 512-scale dynamics are attempted."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
