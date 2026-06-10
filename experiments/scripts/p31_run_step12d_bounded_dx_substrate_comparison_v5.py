#!/usr/bin/env python3
"""P31 Step 12D: bounded fixed-dx substrate comparison.

This is the first executable slice of the Step 12D contract. It does not ask
"do voxels work?" It asks whether adaptive local support changes active carrier
authority under the closest available v22-core parity slice, while keeping
metric mass and Q_E substrate mass separate.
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
SIM_V5_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"
OUT = ROOT / "outputs" / "p31" / "step12d-bounded-dx-substrate-comparison-v5-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
BASE_N = 32
FINE_N = 38
STEPS = 30
SNAPSHOT_INTERVAL = 5


def load_sim_v5():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v5_for_step12d", SIM_V5_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V5_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v5_for_step12d"] = module
    spec.loader.exec_module(module)
    return module


def _centers(n: int, dx: float) -> np.ndarray:
    return (np.arange(n, dtype=np.float64) + 0.5) * dx


def make_single_gaussian(n: int, dx: float, bg: float, amp: float, sigma: float) -> np.ndarray:
    x = _centers(n, dx)
    y = _centers(n, dx)
    xx, yy = np.meshgrid(x, y)
    cx = 0.5 * DOMAIN_SIZE
    cy = 0.5 * DOMAIN_SIZE
    r2 = (xx - cx) ** 2 + (yy - cy) ** 2
    return bg + amp * np.exp(-0.5 * r2 / max(sigma * sigma, 1.0e-12))


def make_multi_gaussian(n: int, dx: float, bg: float, amp: float, sigma: float) -> np.ndarray:
    x = _centers(n, dx)
    y = _centers(n, dx)
    xx, yy = np.meshgrid(x, y)
    cx = 0.5 * DOMAIN_SIZE
    cy = 0.5 * DOMAIN_SIZE
    density = np.full((n, n), bg, dtype=np.float64)
    offsets = [(-0.22, -0.18), (0.18, 0.14), (-0.05, 0.26)]
    for idx, (ox, oy) in enumerate(offsets):
        px = cx + ox * DOMAIN_SIZE
        py = cy + oy * DOMAIN_SIZE
        s = sigma * (0.75 + 0.2 * idx)
        r2 = (xx - px) ** 2 + (yy - py) ** 2
        density += (amp / len(offsets)) * np.exp(-0.5 * r2 / max(s * s, 1.0e-12))
    return density


def make_legacy_blob_field(n: int, dx: float, seed: int) -> np.ndarray:
    blob_config = json.loads((ROOT / "configs" / "blobs.json").read_text(encoding="utf-8"))
    x = _centers(n, dx)
    y = _centers(n, dx)
    xx, yy = np.meshgrid(x, y)
    domain_max = DOMAIN_SIZE - dx
    field = np.zeros((n, n), dtype=np.float64)
    for blob in blob_config["blobs"]:
        cx = float(blob["x"]) * domain_max
        cy = float(blob["y"]) * domain_max
        sigma = float(blob["sigma"])
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        field += np.exp(-0.5 * r2 / max(sigma * sigma, 1.0e-12))
    rng = np.random.default_rng(seed)
    field += 0.05 * rng.standard_normal((n, n))
    return np.maximum(field, 1.0e-6)


def write_field(path: Path, field: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=field)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _flux_authority(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[int, float]:
    authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        amount = abs(float(face["face_flux"]))
        authority[int(face["left_leaf_id"])] += amount
        authority[int(face["right_leaf_id"])] += amount
    return authority


def _top_area_metrics(
    leaf_rows: list[dict[str, Any]],
    flux_authority: dict[int, float],
    top_area_fraction: float,
) -> dict[str, float]:
    total_area = sum(float(row["area"]) for row in leaf_rows)
    total_q = sum(float(row["q_e"]) for row in leaf_rows)
    total_metric_mass = sum(
        float(row["c"]) * float(row["area"]) * math.sqrt(max(float(row["g_xx"]) * float(row["g_yy"]) - float(row["g_xy"]) ** 2, 1.0e-12))
        for row in leaf_rows
    )
    total_flux = sum(flux_authority.values())
    sorted_leaves = sorted(leaf_rows, key=lambda row: float(row["c"]), reverse=True)
    target_area = total_area * top_area_fraction
    top_ids: set[int] = set()
    top_area = 0.0
    top_q = 0.0
    top_metric_mass = 0.0
    for row in sorted_leaves:
        if top_area >= target_area and top_ids:
            break
        leaf_id = int(row["leaf_id"])
        top_ids.add(leaf_id)
        area = float(row["area"])
        det_g = max(float(row["g_xx"]) * float(row["g_yy"]) - float(row["g_xy"]) ** 2, 1.0e-12)
        top_area += area
        top_q += float(row["q_e"])
        top_metric_mass += float(row["c"]) * area * math.sqrt(det_g)
    top_flux = sum(flux_authority.get(leaf_id, 0.0) for leaf_id in top_ids)
    label = f"top{int(round(top_area_fraction * 100)):02d}"
    return {
        f"{label}_physical_area_fraction": top_area / max(total_area, 1.0e-12),
        f"{label}_q_e_fraction": top_q / max(total_q, 1.0e-12),
        f"{label}_metric_mass_fraction": top_metric_mass / max(total_metric_mass, 1.0e-12),
        f"{label}_flux_authority_fraction": top_flux / max(total_flux, 1.0e-12),
        f"nonpeak_{label}_q_e_fraction": 1.0 - top_q / max(total_q, 1.0e-12),
        f"nonpeak_{label}_metric_mass_fraction": 1.0 - top_metric_mass / max(total_metric_mass, 1.0e-12),
        f"nonpeak_{label}_flux_authority_fraction": 1.0 - top_flux / max(total_flux, 1.0e-12),
    }


def _effective_area_fraction(
    leaf_rows: list[dict[str, Any]],
    weights: dict[int, float],
) -> float:
    total_area = sum(float(row["area"]) for row in leaf_rows)
    total_weight = sum(max(float(value), 0.0) for value in weights.values())
    denom = 0.0
    for row in leaf_rows:
        area = max(float(row["area"]), 1.0e-12)
        weight = max(float(weights.get(int(row["leaf_id"]), 0.0)), 0.0)
        denom += (weight * weight) / area
    if total_weight <= 1.0e-12 or denom <= 1.0e-12:
        return 0.0
    effective_area = (total_weight * total_weight) / denom
    return effective_area / max(total_area, 1.0e-12)


def carrier_metrics(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[str, float]:
    flux_authority = _flux_authority(leaf_rows, face_rows)
    q_weights = {int(row["leaf_id"]): float(row["q_e"]) for row in leaf_rows}
    metric_weights = {
        int(row["leaf_id"]): float(row["c"]) * float(row["area"]) * math.sqrt(
            max(float(row["g_xx"]) * float(row["g_yy"]) - float(row["g_xy"]) ** 2, 1.0e-12)
        )
        for row in leaf_rows
    }
    child_ids = {int(row["leaf_id"]) for row in leaf_rows if row["parent_id"] is not None}
    child_flux = sum(flux_authority.get(leaf_id, 0.0) for leaf_id in child_ids)
    total_flux = sum(flux_authority.values())
    child_q = sum(float(row["q_e"]) for row in leaf_rows if int(row["leaf_id"]) in child_ids)
    total_q = sum(float(row["q_e"]) for row in leaf_rows)
    coarse_fine_flux = 0.0
    coarse_fine_face_count = 0
    leaf_by_id = {int(row["leaf_id"]): row for row in leaf_rows}
    for face in face_rows:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        left = leaf_by_id[int(face["left_leaf_id"])]
        right = leaf_by_id[int(face["right_leaf_id"])]
        if int(left["level"]) != int(right["level"]):
            coarse_fine_face_count += 1
            coarse_fine_flux += abs(float(face["face_flux"]))

    metrics: dict[str, float] = {
        "q_e_effective_area_fraction": _effective_area_fraction(leaf_rows, q_weights),
        "metric_mass_effective_area_fraction": _effective_area_fraction(leaf_rows, metric_weights),
        "flux_effective_area_fraction": _effective_area_fraction(leaf_rows, flux_authority),
        "refined_child_leaf_count": float(len(child_ids)),
        "refined_child_q_e_fraction": child_q / max(total_q, 1.0e-12),
        "refined_child_flux_authority_fraction": child_flux / max(total_flux, 1.0e-12),
        "coarse_fine_face_count": float(coarse_fine_face_count),
        "coarse_fine_flux_authority_fraction": coarse_fine_flux / max(total_flux, 1.0e-12),
        "total_flux_authority": total_flux,
    }
    for fraction in (0.01, 0.05, 0.10):
        metrics.update(_top_area_metrics(leaf_rows, flux_authority, fraction))
    metrics["active_carrier_score"] = (
        0.45 * metrics["nonpeak_top05_flux_authority_fraction"]
        + 0.25 * metrics["flux_effective_area_fraction"]
        + 0.20 * metrics["nonpeak_top05_q_e_fraction"]
        + 0.10 * metrics["nonpeak_top05_metric_mass_fraction"]
    )
    metrics["passive_ghost_index"] = max(
        0.0,
        metrics["nonpeak_top05_metric_mass_fraction"] - metrics["nonpeak_top05_flux_authority_fraction"],
    )
    return metrics


def response_window_checks(telemetry: list[dict[str, Any]], projection_mode: str, branch: str) -> dict[str, Any]:
    window = telemetry[-3:] if len(telemetry) >= 3 else telemetry
    q_errors = [float(row["q_e_rel_error"]) for row in window]
    metric_errors = [float(row["metric_mass_rel_error"]) for row in window]
    level1_flux_values = [float(row["flux_by_level"].get("1", 0.0)) for row in window]
    refined_flux_values = [float(row["refined_child_flux_authority_total"]) for row in window]
    face_flux_values = [float(row["face_flux_l1"]) for row in window]
    return {
        "window_steps": [int(row["step"]) for row in window],
        "q_e_error_max": max(q_errors) if q_errors else 0.0,
        "metric_mass_error_max": max(metric_errors) if metric_errors else 0.0,
        "face_flux_l1_min": min(face_flux_values) if face_flux_values else 0.0,
        "level1_flux_min": min(level1_flux_values) if level1_flux_values else 0.0,
        "refined_child_flux_min": min(refined_flux_values) if refined_flux_values else 0.0,
        "metric_invariant_ok": all(value <= 1.0e-9 for value in metric_errors) if projection_mode == "metric_mass" else True,
        "q_e_invariant_ok": all(value <= 1.0e-12 for value in q_errors) if projection_mode == "q_e" else True,
        "adaptive_refined_flux_persistent": (
            branch == "adaptive_on" and all(value > 0.0 for value in level1_flux_values) and all(value > 0.0 for value in refined_flux_values)
        ),
    }


def run_row(
    sim,
    source_id: str,
    projection_mode: str,
    branch: str,
    field_path: Path,
    n: int,
    dx: float,
    refinement_mode: str,
) -> dict[str, Any]:
    row_id = f"{source_id}__{projection_mode}__{branch}"
    print(f"[step12d] running {row_id}", flush=True)
    output_dir = RUN_DIR / row_id
    mass_closure = "metric_mass_projection" if projection_mode == "metric_mass" else "qe_conservative"
    expected_projection_label = "metric_mass" if projection_mode == "metric_mass" else "qe_conservative"
    config = sim.VoxelV5Config(
        nx=n,
        ny=n,
        dx=dx,
        dy=dx,
        dt=0.05,
        steps=STEPS,
        transport_mode="v22_core",
        boundary_mode="periodic",
        mass_closure=mass_closure,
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
        refinement_mode=refinement_mode,
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=0.99,
        refinement_max_events_per_step=4,
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="off",
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(output_dir / "face_table.jsonl")
    final = telemetry[-1]
    metrics = carrier_metrics(leaf_rows, face_rows)
    checks = response_window_checks(telemetry, projection_mode, branch)
    checks.update(
        {
            "v22_core": final["transport_mode"] == "v22_core",
            "periodic_boundary": final["boundary_mode"] == "periodic",
            "mass_closure_serialized": final["mass_closure"] == mass_closure,
            "projection_mode_serialized": final["projection_mode"] == expected_projection_label,
            "face_antisymmetry_ok": float(final["face_antisymmetry_error"]) <= 1.0e-12,
        }
    )
    return {
        "row_id": row_id,
        "source_id": source_id,
        "projection_mode": projection_mode,
        "mass_closure": mass_closure,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": final,
        "metrics": metrics,
        "checks": checks,
    }


def classify_source_projection(source_id: str, projection_mode: str, rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    coarse = rows["fixed_coarse"]
    adaptive = rows["adaptive_on"]
    fine = rows["fixed_fine_budget"]
    ad_m = adaptive["metrics"]
    coarse_m = coarse["metrics"]
    fine_m = fine["metrics"]
    ad_final = adaptive["final"]

    adaptive_vs_coarse_score_delta = ad_m["active_carrier_score"] - coarse_m["active_carrier_score"]
    adaptive_vs_fine_score_delta = ad_m["active_carrier_score"] - fine_m["active_carrier_score"]
    adaptive_vs_coarse_flux_eff_delta = ad_m["flux_effective_area_fraction"] - coarse_m["flux_effective_area_fraction"]
    adaptive_vs_fine_flux_eff_delta = ad_m["flux_effective_area_fraction"] - fine_m["flux_effective_area_fraction"]
    adaptive_vs_coarse_nonpeak_flux_delta = (
        ad_m["nonpeak_top05_flux_authority_fraction"] - coarse_m["nonpeak_top05_flux_authority_fraction"]
    )
    adaptive_vs_fine_nonpeak_flux_delta = (
        ad_m["nonpeak_top05_flux_authority_fraction"] - fine_m["nonpeak_top05_flux_authority_fraction"]
    )

    mass_ok = (
        ad_final["metric_mass_rel_error"] <= 1.0e-9
        if projection_mode == "metric_mass"
        else ad_final["q_e_rel_error"] <= 1.0e-12
    )
    limiter_not_dominant = (
        projection_mode == "metric_mass"
        or (
            float(ad_final["flux_limited_fraction"]) < 0.50
            and float(ad_final["max_outflow_fraction"]) < 5.0
        )
    )
    refined_transport_ok = (
        adaptive["checks"]["adaptive_refined_flux_persistent"]
        and ad_m["refined_child_flux_authority_fraction"] >= 0.10
        and ad_m["coarse_fine_flux_authority_fraction"] > 0.0
    )
    carrier_improved_over_coarse = (
        adaptive_vs_coarse_score_delta >= 0.02
        or adaptive_vs_coarse_flux_eff_delta >= 0.02
        or adaptive_vs_coarse_nonpeak_flux_delta >= 0.05
    )
    carrier_improved_over_fine = (
        adaptive_vs_fine_score_delta >= 0.02
        or adaptive_vs_fine_flux_eff_delta >= 0.02
        or adaptive_vs_fine_nonpeak_flux_delta >= 0.05
    )
    fixed_fine_matches_or_beats = not carrier_improved_over_fine
    passive_ghost_rejected = ad_m["passive_ghost_index"] <= 0.20 and ad_m["nonpeak_top05_flux_authority_fraction"] >= 0.45

    if not mass_ok:
        classification = "invalid_mass_or_parity_failure"
    elif projection_mode == "q_e" and not limiter_not_dominant:
        classification = "q_e_conserved_but_flux_limited_instability_boundary"
    elif carrier_improved_over_coarse and fixed_fine_matches_or_beats:
        classification = "resolution_only_signal"
    elif (
        carrier_improved_over_coarse
        and carrier_improved_over_fine
        and refined_transport_ok
        and passive_ghost_rejected
        and limiter_not_dominant
    ):
        classification = (
            "adaptive_support_capacity_signal_with_QE_retention"
            if projection_mode == "q_e"
            else "adaptive_support_capacity_signal_candidate"
        )
    elif refined_transport_ok:
        classification = "adaptive_refinement_active_but_no_fixed_dx_limiter_signal"
    else:
        classification = "adaptive_resolution_only_no_active_leaf_transport"

    return {
        "source_id": source_id,
        "projection_mode": projection_mode,
        "classification": classification,
        "checks": {
            "mass_ok": mass_ok,
            "refined_transport_ok": refined_transport_ok,
            "carrier_improved_over_coarse": carrier_improved_over_coarse,
            "carrier_improved_over_fine": carrier_improved_over_fine,
            "fixed_fine_matches_or_beats": fixed_fine_matches_or_beats,
            "passive_ghost_rejected": passive_ghost_rejected,
            "limiter_not_dominant": limiter_not_dominant,
        },
        "comparisons": {
            "adaptive_vs_coarse_score_delta": adaptive_vs_coarse_score_delta,
            "adaptive_vs_fine_score_delta": adaptive_vs_fine_score_delta,
            "adaptive_vs_coarse_flux_eff_delta": adaptive_vs_coarse_flux_eff_delta,
            "adaptive_vs_fine_flux_eff_delta": adaptive_vs_fine_flux_eff_delta,
            "adaptive_vs_coarse_nonpeak_flux_delta": adaptive_vs_coarse_nonpeak_flux_delta,
            "adaptive_vs_fine_nonpeak_flux_delta": adaptive_vs_fine_nonpeak_flux_delta,
            "adaptive_refined_child_flux_fraction": ad_m["refined_child_flux_authority_fraction"],
            "adaptive_coarse_fine_flux_fraction": ad_m["coarse_fine_flux_authority_fraction"],
            "adaptive_passive_ghost_index": ad_m["passive_ghost_index"],
            "adaptive_flux_limited_fraction": float(ad_final["flux_limited_fraction"]),
            "adaptive_max_outflow_fraction": float(ad_final["max_outflow_fraction"]),
        },
        "branch_metrics": {
            branch: {
                "active_carrier_score": row["metrics"]["active_carrier_score"],
                "flux_effective_area_fraction": row["metrics"]["flux_effective_area_fraction"],
                "nonpeak_top05_flux_authority_fraction": row["metrics"]["nonpeak_top05_flux_authority_fraction"],
                "nonpeak_top05_q_e_fraction": row["metrics"]["nonpeak_top05_q_e_fraction"],
                "nonpeak_top05_metric_mass_fraction": row["metrics"]["nonpeak_top05_metric_mass_fraction"],
                "passive_ghost_index": row["metrics"]["passive_ghost_index"],
                "q_e_rel_error": row["final"]["q_e_rel_error"],
                "metric_mass_rel_error": row["final"]["metric_mass_rel_error"],
                "leaf_count": row["final"]["leaf_count"],
                "face_flux_l1": row["final"]["face_flux_l1"],
                "flux_limited_fraction": row["final"]["flux_limited_fraction"],
                "max_outflow_fraction": row["final"]["max_outflow_fraction"],
                "limited_leaf_count": row["final"]["limited_leaf_count"],
            }
            for branch, row in rows.items()
        },
    }


def classify_overall(pair_classes: list[dict[str, Any]]) -> tuple[str, str]:
    class_counts: dict[str, int] = {}
    for item in pair_classes:
        cls = item["classification"]
        class_counts[cls] = class_counts.get(cls, 0) + 1
    metric_candidates = [
        item
        for item in pair_classes
        if item["projection_mode"] == "metric_mass"
        and item["classification"] == "adaptive_support_capacity_signal_candidate"
    ]
    qe_candidates = [
        item
        for item in pair_classes
        if item["projection_mode"] == "q_e"
        and item["classification"] == "adaptive_support_capacity_signal_with_QE_retention"
    ]
    resolution_only = any(item["classification"] == "resolution_only_signal" for item in pair_classes)
    limiter_boundary = any(
        item["classification"] == "q_e_conserved_but_flux_limited_instability_boundary"
        for item in pair_classes
    )
    active_no_limiter = any(
        item["classification"] == "adaptive_refinement_active_but_no_fixed_dx_limiter_signal"
        for item in pair_classes
    )
    invalid = any(item["classification"] == "invalid_mass_or_parity_failure" for item in pair_classes)

    if invalid:
        return "step12d_invalid_mass_or_parity_failure", json.dumps(class_counts, sort_keys=True)
    if limiter_boundary:
        return "step12d_qe_conserved_but_flux_limited_instability_boundary_non_promoting", json.dumps(class_counts, sort_keys=True)
    if qe_candidates and metric_candidates:
        return "step12d_fixed_dx_material_limiter_candidate_cpu_reference", json.dumps(class_counts, sort_keys=True)
    if qe_candidates:
        return "step12d_adaptive_support_capacity_signal_with_qe_retention_cpu_reference", json.dumps(class_counts, sort_keys=True)
    if metric_candidates and not qe_candidates:
        return "step12d_metric_only_fixed_dx_signal_non_promoting", json.dumps(class_counts, sort_keys=True)
    if resolution_only:
        return "step12d_resolution_only_signal_non_promoting", json.dumps(class_counts, sort_keys=True)
    if active_no_limiter:
        return "step12d_active_refinement_without_fixed_dx_limiter_signal", json.dumps(class_counts, sort_keys=True)
    return "step12d_no_adaptive_support_capacity_signal_in_bounded_slice", json.dumps(class_counts, sort_keys=True)


def build_sources() -> dict[tuple[str, int], Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    source_specs = {
        "controlled_single_gaussian_bg045_ratio010": lambda n, dx: make_single_gaussian(n, dx, 0.45, 0.10, 8.0),
        "controlled_multi_gaussian_bg045_ratio010": lambda n, dx: make_multi_gaussian(n, dx, 0.45, 0.10, 8.0),
        "legacy_blob_config_deterministic_seed2701": lambda n, dx: make_legacy_blob_field(n, dx, 2701),
    }
    paths: dict[tuple[str, int], Path] = {}
    for source_id, maker in source_specs.items():
        for n in (BASE_N, FINE_N):
            dx = DOMAIN_SIZE / float(n)
            field = maker(n, dx)
            path = SOURCE_DIR / f"{source_id}__n{n}.npz"
            write_field(path, field)
            paths[(source_id, n)] = path
    return paths


def write_report(summary: dict[str, Any], pair_classes: list[dict[str, Any]]) -> None:
    lines = [
        "# P31 Step 12D - Bounded Fixed-dx Substrate Comparison",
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
    lines.extend(
        [
            "```",
            "",
            "Design boundary:",
            "",
            "```text",
            "CPU/reference v5 parity slice only.",
            "No CUDA claim, no direct v22/v23 equivalence, no RC abundance proof.",
            "Metric mass and Q_E are kept separate; leaf-count distribution is not used as promotion evidence.",
            "```",
            "",
            "Pair classifications:",
            "",
        ]
    )
    for item in pair_classes:
        comparisons = item["comparisons"]
        branch_metrics = item["branch_metrics"]
        lines.extend(
            [
                f"## {item['source_id']} / {item['projection_mode']}",
                "",
                "```text",
                item["classification"],
                f"mass_ok: {item['checks']['mass_ok']}",
                f"refined_transport_ok: {item['checks']['refined_transport_ok']}",
                f"carrier_improved_over_coarse: {item['checks']['carrier_improved_over_coarse']}",
                f"carrier_improved_over_fine: {item['checks']['carrier_improved_over_fine']}",
                f"fixed_fine_matches_or_beats: {item['checks']['fixed_fine_matches_or_beats']}",
                f"passive_ghost_rejected: {item['checks']['passive_ghost_rejected']}",
                f"limiter_not_dominant: {item['checks']['limiter_not_dominant']}",
                f"adaptive_vs_coarse_score_delta: {comparisons['adaptive_vs_coarse_score_delta']:.6e}",
                f"adaptive_vs_fine_score_delta: {comparisons['adaptive_vs_fine_score_delta']:.6e}",
                f"adaptive_refined_child_flux_fraction: {comparisons['adaptive_refined_child_flux_fraction']:.6e}",
                f"adaptive_coarse_fine_flux_fraction: {comparisons['adaptive_coarse_fine_flux_fraction']:.6e}",
                f"adaptive_passive_ghost_index: {comparisons['adaptive_passive_ghost_index']:.6e}",
                f"adaptive_flux_limited_fraction: {comparisons['adaptive_flux_limited_fraction']:.6e}",
                f"adaptive_max_outflow_fraction: {comparisons['adaptive_max_outflow_fraction']:.6e}",
                "```",
                "",
                "Branch metrics:",
                "",
                "```text",
            ]
        )
        for branch, metrics in branch_metrics.items():
            lines.extend(
                [
                    f"{branch}:",
                    f"  active_carrier_score: {metrics['active_carrier_score']:.6e}",
                    f"  flux_effective_area_fraction: {metrics['flux_effective_area_fraction']:.6e}",
                    f"  nonpeak_top05_flux_authority_fraction: {metrics['nonpeak_top05_flux_authority_fraction']:.6e}",
                    f"  nonpeak_top05_q_e_fraction: {metrics['nonpeak_top05_q_e_fraction']:.6e}",
                    f"  nonpeak_top05_metric_mass_fraction: {metrics['nonpeak_top05_metric_mass_fraction']:.6e}",
                    f"  q_e_rel_error: {metrics['q_e_rel_error']:.6e}",
                    f"  metric_mass_rel_error: {metrics['metric_mass_rel_error']:.6e}",
                    f"  flux_limited_fraction: {metrics['flux_limited_fraction']:.6e}",
                    f"  max_outflow_fraction: {metrics['max_outflow_fraction']:.6e}",
                    f"  limited_leaf_count: {metrics['limited_leaf_count']}",
                    f"  leaf_count: {metrics['leaf_count']}",
                    f"  face_flux_l1: {metrics['face_flux_l1']:.6e}",
                ]
            )
        lines.extend(["```", ""])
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


def main() -> None:
    sim = load_sim_v5()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = build_sources()

    source_ids = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
        "legacy_blob_config_deterministic_seed2701",
    ]
    projection_modes = ["metric_mass", "q_e"]
    rows: list[dict[str, Any]] = []
    pair_classes: list[dict[str, Any]] = []

    for source_id in source_ids:
        for projection_mode in projection_modes:
            row_map = {
                "fixed_coarse": run_row(
                    sim,
                    source_id,
                    projection_mode,
                    "fixed_coarse",
                    field_paths[(source_id, BASE_N)],
                    BASE_N,
                    DOMAIN_SIZE / BASE_N,
                    "off",
                ),
                "adaptive_on": run_row(
                    sim,
                    source_id,
                    projection_mode,
                    "adaptive_on",
                    field_paths[(source_id, BASE_N)],
                    BASE_N,
                    DOMAIN_SIZE / BASE_N,
                    "quadtree",
                ),
                "fixed_fine_budget": run_row(
                    sim,
                    source_id,
                    projection_mode,
                    "fixed_fine_budget",
                    field_paths[(source_id, FINE_N)],
                    FINE_N,
                    DOMAIN_SIZE / FINE_N,
                    "off",
                ),
            }
            rows.extend(row_map.values())
            pair_classes.append(classify_source_projection(source_id, projection_mode, row_map))

    classification, class_count_json = classify_overall(pair_classes)
    class_counts = json.loads(class_count_json)
    if classification == "step12d_metric_only_fixed_dx_signal_non_promoting":
        interpretation = (
            "Adaptive support produced candidate carrier improvement only in the metric-mass lane. "
            "Because Q_E retention did not carry the same class, the result is a metric-semantics signal, not a fixed-dx claim."
        )
    elif classification == "step12d_fixed_dx_material_limiter_candidate_cpu_reference":
        interpretation = (
            "Adaptive support beat fixed coarse and fixed fine controls with metric/Q_E separation. "
            "This is still CPU/reference evidence only, but it would justify a stronger fixed-dx material-limiter audit."
        )
    elif classification == "step12d_adaptive_support_capacity_signal_with_qe_retention_cpu_reference":
        interpretation = (
            "A Q_E-retained adaptive-support candidate exists, but the metric lane did not yet provide enough paired support "
            "for a fixed-dx material-limiter claim."
        )
    elif classification == "step12d_resolution_only_signal_non_promoting":
        interpretation = (
            "Adaptive refinement improved over fixed coarse but not over the fixed-fine budget control. "
            "This is a resolution-capacity signal, not an adaptive-support-capacity signal."
        )
    elif classification == "step12d_qe_conserved_but_flux_limited_instability_boundary_non_promoting":
        interpretation = (
            "The Q_E lane is now conservative, but at least one Q_E row depends on severe flux limiting. "
            "This is an integrator-stability boundary, not a fixed-dx material-limiter result."
        )
    elif classification == "step12d_active_refinement_without_fixed_dx_limiter_signal":
        interpretation = (
            "Refined leaves carried transport, but adaptive support did not improve active carrier metrics over the fixed controls. "
            "The bounded slice finds active refinement without a fixed-dx limiter signal."
        )
    else:
        interpretation = (
            "The bounded slice did not isolate adaptive support as a fixed-dx material limiter. "
            "The result is useful as a parity/mass-semantics boundary, not as promotion evidence."
        )

    summary = {
        "schema_id": "p31_step12d_bounded_dx_substrate_comparison_summary",
        "status": "completed_cpu_reference_bounded_slice",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "design_contract": {
            "question": (
                "Under closest v22-core parity mode, does fixed dx suppress active carrier structure relative to "
                "adaptive local support capacity, or are differences explained by metric projection, mass semantics, "
                "or resolution budget?"
            ),
            "transport_mode": "v22_core",
            "boundary_mode": "periodic",
            "mass_closure_lanes": {
                "metric_mass": "metric_mass_projection",
                "q_e": "qe_conservative",
            },
            "branches": ["fixed_coarse", "adaptive_on", "fixed_fine_budget"],
            "source_count": len(source_ids),
            "row_count": len(rows),
            "fixed_fine_budget": {
                "n": FINE_N,
                "dx": DOMAIN_SIZE / FINE_N,
                "reason": "cell-count budget control near the adaptive level-1 final leaf count without making v5 CPU O(N^2) runs excessive",
            },
        },
        "interpretation": interpretation,
        "pair_classes": pair_classes,
        "rows": rows,
        "next_step": {
            "id": "Step 12",
            "title": "Step 12 - Step 12D Boundary Reclassification",
            "rationale": (
                "Classify whether the limiting factor is projection semantics, fixed-fine resolution equivalence, "
                "refinement trigger placement, or missing Q_E-retained active carrier formation before adding more substrate machinery."
            ),
        },
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary, pair_classes)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
