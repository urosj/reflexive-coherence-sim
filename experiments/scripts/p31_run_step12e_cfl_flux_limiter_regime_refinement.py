#!/usr/bin/env python3
"""P31 Step 12E: CFL/flux-limiter regime refinement for voxel v5.

This is not a geometry search. It asks whether the Q_E-conservative v5 lane can
operate in a non-limiter-dominated transport envelope while retaining active
refined-leaf transport.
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
OUT = ROOT / "outputs" / "p31" / "step12e-cfl-flux-limiter-regime-refinement-v1"
SOURCE_DIR = OUT / "source_fields"
RUN_DIR = OUT / "runs"

DOMAIN_SIZE = 32.0
BASE_N = 32
STEPS = 30
SNAPSHOT_INTERVAL = 5

SATURATION_INVALID_FLUX_LIMITED_FRACTION = 0.10
SATURATION_INVALID_MAX_OUTFLOW = 1.25
WARNING_FLUX_LIMITED_FRACTION = 0.25
WARNING_MAX_OUTFLOW = 2.0
MIN_REFINED_CHILD_FLUX_FRACTION = 0.05


def load_sim_v5():
    spec = importlib.util.spec_from_file_location("simulation_voxel_v5_for_step12e", SIM_V5_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load {SIM_V5_PATH}")
    module = importlib.util.module_from_spec(spec)
    sys.modules["simulation_voxel_v5_for_step12e"] = module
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


def write_field(path: Path, field: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, C0=field)


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_sources() -> dict[str, Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    dx = DOMAIN_SIZE / float(BASE_N)
    sources = {
        "controlled_single_gaussian_bg045_ratio010": make_single_gaussian(BASE_N, dx, 0.45, 0.10, 8.0),
        "controlled_multi_gaussian_bg045_ratio010": make_multi_gaussian(BASE_N, dx, 0.45, 0.10, 8.0),
    }
    paths: dict[str, Path] = {}
    for source_id, field in sources.items():
        path = SOURCE_DIR / f"{source_id}__n{BASE_N}.npz"
        write_field(path, field)
        paths[source_id] = path
    return paths


def _flux_authority(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[int, float]:
    authority = {int(row["leaf_id"]): 0.0 for row in leaf_rows}
    for face in face_rows:
        if face["boundary_type"] != "internal" or face["right_leaf_id"] is None:
            continue
        amount = abs(float(face["face_flux"]))
        authority[int(face["left_leaf_id"])] += amount
        authority[int(face["right_leaf_id"])] += amount
    return authority


def active_transport_metrics(leaf_rows: list[dict[str, Any]], face_rows: list[dict[str, Any]]) -> dict[str, float]:
    flux_authority = _flux_authority(leaf_rows, face_rows)
    total_flux = sum(flux_authority.values())
    child_ids = {int(row["leaf_id"]) for row in leaf_rows if row["parent_id"] is not None}
    child_flux = sum(flux_authority.get(leaf_id, 0.0) for leaf_id in child_ids)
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
    return {
        "total_flux_authority": float(total_flux),
        "refined_child_leaf_count": float(len(child_ids)),
        "refined_child_flux_authority_fraction": child_flux / max(total_flux, 1.0e-12),
        "coarse_fine_face_count": float(coarse_fine_face_count),
        "coarse_fine_flux_authority_fraction": coarse_fine_flux / max(total_flux, 1.0e-12),
    }


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    if not telemetry:
        return {
            "global_flux_limited_fraction_max": 0.0,
            "global_max_outflow_fraction_max": 0.0,
            "tail_flux_limited_fraction_max": 0.0,
            "tail_max_outflow_fraction_max": 0.0,
            "tail_face_flux_l1_min": 0.0,
            "tail_refined_child_flux_min": 0.0,
            "tail_level1_flux_min": 0.0,
            "dt_cfl_suggested_min": 0.0,
        }
    tail = telemetry[-3:] if len(telemetry) >= 3 else telemetry
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
        "tail_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in tail),
        "tail_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in tail),
        "tail_face_flux_l1_min": min(float(row["face_flux_l1"]) for row in tail),
        "tail_refined_child_flux_min": min(float(row["refined_child_flux_authority_total"]) for row in tail),
        "tail_level1_flux_min": min(float(row["flux_by_level"].get("1", 0.0)) for row in tail),
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
    }


def classify_row(final: dict[str, Any], limiter: dict[str, float], active: dict[str, float]) -> tuple[str, dict[str, bool]]:
    qe_ok = float(final["q_e_rel_error"]) <= 1.0e-12
    active_refined_transport = (
        float(active["refined_child_leaf_count"]) > 0.0
        and float(active["refined_child_flux_authority_fraction"]) >= MIN_REFINED_CHILD_FLUX_FRACTION
        and float(active["coarse_fine_face_count"]) > 0.0
        and limiter["tail_refined_child_flux_min"] > 0.0
        and limiter["tail_level1_flux_min"] > 0.0
        and limiter["tail_face_flux_l1_min"] > 0.0
    )
    globally_non_limiter = (
        limiter["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and limiter["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )
    tail_non_limiter = (
        limiter["tail_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and limiter["tail_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )
    warning_bounded = (
        limiter["global_flux_limited_fraction_max"] <= WARNING_FLUX_LIMITED_FRACTION
        and limiter["global_max_outflow_fraction_max"] <= WARNING_MAX_OUTFLOW
    )
    checks = {
        "qe_ok": qe_ok,
        "active_refined_transport": active_refined_transport,
        "globally_non_limiter": globally_non_limiter,
        "tail_non_limiter": tail_non_limiter,
        "warning_bounded": warning_bounded,
    }
    if not qe_ok:
        return "qe_conservation_failure", checks
    if globally_non_limiter and active_refined_transport:
        return "non_limiter_dominated_qe_transport_candidate", checks
    if tail_non_limiter and active_refined_transport:
        return "tail_clean_transient_limiter_boundary", checks
    if warning_bounded and active_refined_transport:
        return "flux_limiter_warning_active_transport", checks
    if globally_non_limiter and not active_refined_transport:
        return "clean_limiter_but_transport_suppressed", checks
    return "flux_limiter_saturation_invalid", checks


def candidate_configs() -> list[dict[str, Any]]:
    base = {
        "dt": 0.05,
        "core_mobility": 0.20,
        "v_guard_ref_multiplier": 1.25,
        "j_guard_radius_max": math.sqrt(2.0) * 10.0,
        "refinement_threshold_quantile": 0.99,
        "refinement_max_events_per_step": 4,
    }
    variants = [
        ("baseline_step12d", {}),
        ("dt_half", {"dt": 0.025}),
        ("dt_quarter", {"dt": 0.0125}),
        ("dt_tenth", {"dt": 0.005}),
        ("mobility_half", {"core_mobility": 0.10}),
        ("mobility_quarter", {"core_mobility": 0.05}),
        ("dt_half_mobility_half", {"dt": 0.025, "core_mobility": 0.10}),
        ("dt_quarter_mobility_half", {"dt": 0.0125, "core_mobility": 0.10}),
        ("tighter_v_guard", {"v_guard_ref_multiplier": 0.75}),
        ("tighter_j_guard", {"j_guard_radius_max": 5.0}),
        ("refine_sparser", {"refinement_threshold_quantile": 0.995, "refinement_max_events_per_step": 2}),
        (
            "dt_quarter_mobility_half_refine_sparser",
            {
                "dt": 0.0125,
                "core_mobility": 0.10,
                "refinement_threshold_quantile": 0.995,
                "refinement_max_events_per_step": 2,
            },
        ),
    ]
    rows = []
    for variant_id, overrides in variants:
        cfg = dict(base)
        cfg.update(overrides)
        cfg["variant_id"] = variant_id
        rows.append(cfg)
    return rows


def run_row(sim: Any, source_id: str, field_path: Path, variant: dict[str, Any]) -> dict[str, Any]:
    variant_id = str(variant["variant_id"])
    row_id = f"{source_id}__{variant_id}"
    print(f"[step12e] running {row_id}", flush=True)
    output_dir = RUN_DIR / row_id
    config = sim.VoxelV5Config(
        nx=BASE_N,
        ny=BASE_N,
        dx=DOMAIN_SIZE / BASE_N,
        dy=DOMAIN_SIZE / BASE_N,
        dt=float(variant["dt"]),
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
        core_mobility=float(variant["core_mobility"]),
        xi_grad=0.20,
        zeta_flux=0.001,
        metric_blend=0.0225,
        v_guard_ref_multiplier=float(variant["v_guard_ref_multiplier"]),
        j_guard_radius_max=float(variant["j_guard_radius_max"]),
        readback_decay=0.80,
        seed=2701,
        init_mode="field",
        init_field=str(field_path),
        init_field_key="C0",
        source_mode="closed",
        refinement_mode="quadtree",
        refinement_trigger="density_gradient_flux_split",
        refinement_threshold_quantile=float(variant["refinement_threshold_quantile"]),
        refinement_max_events_per_step=int(variant["refinement_max_events_per_step"]),
        refinement_max_level=1,
        refinement_child_init="equal",
        split_mode="off",
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = load_jsonl(output_dir / "face_table.jsonl")
    final = telemetry[-1]
    limiter = limiter_series(telemetry)
    active = active_transport_metrics(leaf_rows, face_rows)
    classification, checks = classify_row(final, limiter, active)
    return {
        "row_id": row_id,
        "source_id": source_id,
        "variant_id": variant_id,
        "classification": classification,
        "checks": checks,
        "config": asdict(config),
        "output_dir": str(output_dir.relative_to(ROOT)),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": final,
        "limiter": limiter,
        "active_transport": active,
    }


def classify_overall(rows: list[dict[str, Any]]) -> tuple[str, dict[str, int], list[dict[str, Any]]]:
    class_counts: dict[str, int] = {}
    for row in rows:
        class_counts[row["classification"]] = class_counts.get(row["classification"], 0) + 1
    candidates = [row for row in rows if row["classification"] == "non_limiter_dominated_qe_transport_candidate"]
    by_variant: dict[str, list[dict[str, Any]]] = {}
    for row in candidates:
        by_variant.setdefault(row["variant_id"], []).append(row)
    paired_candidates = [items for items in by_variant.values() if len(items) >= 2]
    if paired_candidates:
        return "step12e_paired_non_limiter_dominated_qe_transport_candidate", class_counts, candidates
    if candidates:
        return "step12e_single_source_non_limiter_dominated_qe_transport_candidate", class_counts, candidates
    if class_counts.get("tail_clean_transient_limiter_boundary", 0):
        return "step12e_tail_clean_but_transient_limiter_boundary", class_counts, []
    if class_counts.get("flux_limiter_warning_active_transport", 0):
        return "step12e_bounded_warning_active_transport_no_clean_candidate", class_counts, []
    if class_counts.get("clean_limiter_but_transport_suppressed", 0):
        return "step12e_clean_limiter_only_by_suppressing_transport", class_counts, []
    return "step12e_no_non_limiter_dominated_qe_transport_envelope_found", class_counts, []


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12E - CFL/Flux-Limiter Regime Refinement",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Historical rule:",
        "",
        "```text",
        "Do not cultivate the limiter.",
        "Cultivate a regime where the limiter becomes mostly unnecessary.",
        "```",
        "",
        "Validity thresholds:",
        "",
        "```text",
        f"non_limiter flux_limited_fraction <= {SATURATION_INVALID_FLUX_LIMITED_FRACTION}",
        f"non_limiter max_outflow_fraction <= {SATURATION_INVALID_MAX_OUTFLOW}",
        f"warning flux_limited_fraction <= {WARNING_FLUX_LIMITED_FRACTION}",
        f"warning max_outflow_fraction <= {WARNING_MAX_OUTFLOW}",
        f"min refined child flux authority fraction >= {MIN_REFINED_CHILD_FLUX_FRACTION}",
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
        limiter = row["limiter"]
        active = row["active_transport"]
        final = row["final"]
        lines.extend(
            [
                f"## {row['row_id']}",
                "",
                "```text",
                row["classification"],
                f"q_e_rel_error: {float(final['q_e_rel_error']):.6e}",
                f"global_flux_limited_fraction_max: {limiter['global_flux_limited_fraction_max']:.6e}",
                f"global_max_outflow_fraction_max: {limiter['global_max_outflow_fraction_max']:.6e}",
                f"tail_flux_limited_fraction_max: {limiter['tail_flux_limited_fraction_max']:.6e}",
                f"tail_max_outflow_fraction_max: {limiter['tail_max_outflow_fraction_max']:.6e}",
                f"dt_cfl_suggested_min: {limiter['dt_cfl_suggested_min']:.6e}",
                f"refined_child_flux_authority_fraction: {active['refined_child_flux_authority_fraction']:.6e}",
                f"coarse_fine_flux_authority_fraction: {active['coarse_fine_flux_authority_fraction']:.6e}",
                f"total_flux_authority: {active['total_flux_authority']:.6e}",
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


def main() -> None:
    sim = load_sim_v5()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    sources = build_sources()
    variants = candidate_configs()
    rows = [
        run_row(sim, source_id, field_path, variant)
        for source_id, field_path in sources.items()
        for variant in variants
    ]
    classification, class_counts, candidates = classify_overall(rows)
    if candidates:
        candidate_ids = ", ".join(row["row_id"] for row in candidates)
        interpretation = (
            "A non-limiter-dominated Q_E transport envelope exists in this bounded slice. "
            "This reopens fixed/adaptive/fine comparison for the candidate variant(s), not new geometry. "
            f"Candidate rows: {candidate_ids}."
        )
        next_step = {
            "id": "Step 12F",
            "title": "Rerun bounded fixed/adaptive/fine comparison only for the clean Step 12E envelope",
            "rationale": (
                "The old clamp lesson is satisfied for at least one source; now test whether the clean envelope "
                "still carries any adaptive-support advantage over fixed controls."
            ),
        }
    elif classification == "step12e_tail_clean_but_transient_limiter_boundary":
        interpretation = (
            "Some rows clean up by the tail but still require early severe limiter intervention. "
            "This is not claim-grade yet; it points to initialization/refinement timing as the remaining clamp boundary."
        )
        next_step = {
            "id": "Step 12F",
            "title": "Separate early refinement transient from sustained transport",
            "rationale": (
                "Use delayed refinement or lower initial dt only if it reduces early limiter saturation without suppressing active refined transport."
            ),
        }
    elif classification == "step12e_bounded_warning_active_transport_no_clean_candidate":
        interpretation = (
            "The panel found active refined transport with bounded warning-level limiter activity, but not a clean candidate. "
            "This suggests the stability envelope is near the historical clamp boundary and needs a smaller discriminant, not geometry."
        )
        next_step = {
            "id": "Step 12F",
            "title": "Narrow around the warning envelope with CFL-derived dt",
            "rationale": (
                "Use dt_cfl_suggested from the warning rows to choose one or two smaller dt values instead of a broad parameter search."
            ),
        }
    elif classification == "step12e_clean_limiter_only_by_suppressing_transport":
        interpretation = (
            "Limiter activity can be reduced, but only by suppressing active refined transport. "
            "That is the old clamping failure in another form: clean numerics without RC transport expression."
        )
        next_step = {
            "id": "Step 12F",
            "title": "Reclassify transport suppression before further tuning",
            "rationale": (
                "Do not continue reducing knobs until the run is inert; identify which guard removes active refined transport."
            ),
        }
    else:
        interpretation = (
            "The bounded stability panel did not find a non-limiter-dominated active Q_E transport envelope. "
            "The current v22-core voxel parameters remain limiter/saturation-bound and cannot support fixed-dx substrate claims."
        )
        next_step = {
            "id": "Step 12F",
            "title": "Historical clamp remedy review for v5 operator scaling",
            "rationale": (
                "If dt/mobility/refinement cadence cannot exit limiter dominance, the next object is operator scaling "
                "or rational face-flux saturation, not new geometry."
            ),
        }
    summary = {
        "schema_id": "p31_step12e_cfl_flux_limiter_regime_refinement_summary",
        "status": "completed_cpu_reference_stability_panel",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference stability-envelope diagnostic only",
        "thresholds": {
            "saturation_invalid_flux_limited_fraction": SATURATION_INVALID_FLUX_LIMITED_FRACTION,
            "saturation_invalid_max_outflow": SATURATION_INVALID_MAX_OUTFLOW,
            "warning_flux_limited_fraction": WARNING_FLUX_LIMITED_FRACTION,
            "warning_max_outflow": WARNING_MAX_OUTFLOW,
            "min_refined_child_flux_fraction": MIN_REFINED_CHILD_FLUX_FRACTION,
        },
        "design_contract": {
            "question": "Can v5 Q_E-conservative v22_core transport become non-limiter-dominated while retaining active refined-leaf transport?",
            "not_a_geometry_search": True,
            "source_ids": list(sources),
            "variant_count": len(variants),
            "row_count": len(rows),
            "transport_mode": "v22_core",
            "mass_closure": "qe_conservative",
            "boundary_mode": "periodic",
        },
        "interpretation": interpretation,
        "candidate_rows": candidates,
        "rows": rows,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
