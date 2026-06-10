#!/usr/bin/env python3
"""P31 Step 12F: clean-envelope fixed/adaptive/fine comparison.

Step 12E showed that dt_half exits the limiter-dominated regime while retaining
active refined-leaf transport. Step 12F asks whether that clean envelope carries
an adaptive-support advantage over fixed coarse and fixed-fine controls.
"""

from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM_V5_PATH = ROOT / "simulations" / "active" / "simulation-voxel-v5.py"
HELPER_PATH = ROOT / "experiments" / "scripts" / "p31_run_step12d_bounded_dx_substrate_comparison_v5.py"
OUT = ROOT / "outputs" / "p31" / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1"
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


def load_sim_v5():
    return load_module("simulation_voxel_v5_for_step12f", SIM_V5_PATH)


def load_helpers():
    return load_module("p31_step12d_helpers_for_step12f", HELPER_PATH)


def build_sources(helpers: Any) -> dict[tuple[str, int], Path]:
    SOURCE_DIR.mkdir(parents=True, exist_ok=True)
    source_specs = {
        "controlled_single_gaussian_bg045_ratio010": lambda n, dx: helpers.make_single_gaussian(n, dx, 0.45, 0.10, 8.0),
        "controlled_multi_gaussian_bg045_ratio010": lambda n, dx: helpers.make_multi_gaussian(n, dx, 0.45, 0.10, 8.0),
    }
    paths: dict[tuple[str, int], Path] = {}
    for source_id, maker in source_specs.items():
        for n in (BASE_N, FINE_N):
            dx = DOMAIN_SIZE / float(n)
            path = SOURCE_DIR / f"{source_id}__n{n}.npz"
            helpers.write_field(path, maker(n, dx))
            paths[(source_id, n)] = path
    return paths


def limiter_series(telemetry: list[dict[str, Any]]) -> dict[str, float]:
    tail = telemetry[-3:] if len(telemetry) >= 3 else telemetry
    return {
        "global_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in telemetry),
        "global_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in telemetry),
        "tail_flux_limited_fraction_max": max(float(row["flux_limited_fraction"]) for row in tail),
        "tail_max_outflow_fraction_max": max(float(row["max_outflow_fraction"]) for row in tail),
        "dt_cfl_suggested_min": min(float(row["dt_cfl_suggested"]) for row in telemetry),
    }


def branch_clean(final: dict[str, Any], limiter: dict[str, float]) -> bool:
    return (
        float(final["q_e_rel_error"]) <= 1.0e-12
        and limiter["global_flux_limited_fraction_max"] <= SATURATION_INVALID_FLUX_LIMITED_FRACTION
        and limiter["global_max_outflow_fraction_max"] <= SATURATION_INVALID_MAX_OUTFLOW
    )


def run_row(
    sim: Any,
    helpers: Any,
    source_id: str,
    branch: str,
    field_path: Path,
    n: int,
    dx: float,
    refinement_mode: str,
) -> dict[str, Any]:
    row_id = f"{source_id}__dt_half_qe__{branch}"
    print(f"[step12f] running {row_id}", flush=True)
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
        split_mode="off",
        snapshot_interval=SNAPSHOT_INTERVAL,
    )
    _, telemetry = sim.run_simulation(config, output_dir=output_dir)
    leaf_rows = helpers.load_jsonl(output_dir / "leaf_table.jsonl")
    face_rows = helpers.load_jsonl(output_dir / "face_table.jsonl")
    final = telemetry[-1]
    metrics = helpers.carrier_metrics(leaf_rows, face_rows)
    checks = helpers.response_window_checks(telemetry, "q_e", branch)
    limiter = limiter_series(telemetry)
    checks.update(
        {
            "q_e_conservative_clean": branch_clean(final, limiter),
            "v22_core": final["transport_mode"] == "v22_core",
            "periodic_boundary": final["boundary_mode"] == "periodic",
            "mass_closure_serialized": final["mass_closure"] == "qe_conservative",
            "projection_mode_serialized": final["projection_mode"] == "qe_conservative",
            "face_antisymmetry_ok": float(final["face_antisymmetry_error"]) <= 1.0e-12,
        }
    )
    return {
        "row_id": row_id,
        "source_id": source_id,
        "branch": branch,
        "output_dir": str(output_dir.relative_to(ROOT)),
        "config": asdict(config),
        "telemetry_steps": [int(row["step"]) for row in telemetry],
        "final": final,
        "limiter": limiter,
        "metrics": metrics,
        "checks": checks,
    }


def classify_source(source_id: str, rows: dict[str, dict[str, Any]]) -> dict[str, Any]:
    coarse = rows["fixed_coarse"]
    adaptive = rows["adaptive_on"]
    fine = rows["fixed_fine_budget"]
    ad_m = adaptive["metrics"]
    coarse_m = coarse["metrics"]
    fine_m = fine["metrics"]
    all_branches_clean = all(row["checks"]["q_e_conservative_clean"] for row in rows.values())
    refined_transport_ok = (
        adaptive["checks"]["adaptive_refined_flux_persistent"]
        and ad_m["refined_child_flux_authority_fraction"] >= 0.10
        and ad_m["coarse_fine_flux_authority_fraction"] > 0.0
    )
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
    passive_ghost_rejected = ad_m["passive_ghost_index"] <= 0.20 and ad_m["nonpeak_top05_flux_authority_fraction"] >= 0.45

    if not all_branches_clean:
        classification = "clean_envelope_comparison_invalid_branch_limiter"
    elif (
        refined_transport_ok
        and carrier_improved_over_coarse
        and carrier_improved_over_fine
        and passive_ghost_rejected
    ):
        classification = "clean_envelope_fixed_dx_material_limiter_candidate"
    elif refined_transport_ok and carrier_improved_over_coarse and not carrier_improved_over_fine:
        classification = "clean_envelope_resolution_only_signal"
    elif refined_transport_ok:
        classification = "clean_envelope_active_refinement_without_fixed_dx_signal"
    else:
        classification = "clean_envelope_no_active_refined_transport"

    return {
        "source_id": source_id,
        "classification": classification,
        "checks": {
            "all_branches_clean": all_branches_clean,
            "refined_transport_ok": refined_transport_ok,
            "carrier_improved_over_coarse": carrier_improved_over_coarse,
            "carrier_improved_over_fine": carrier_improved_over_fine,
            "passive_ghost_rejected": passive_ghost_rejected,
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
                "flux_limited_fraction_global_max": row["limiter"]["global_flux_limited_fraction_max"],
                "max_outflow_fraction_global_max": row["limiter"]["global_max_outflow_fraction_max"],
                "leaf_count": row["final"]["leaf_count"],
                "face_flux_l1": row["final"]["face_flux_l1"],
            }
            for branch, row in rows.items()
        },
    }


def classify_overall(source_classes: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    class_counts: dict[str, int] = {}
    for item in source_classes:
        class_counts[item["classification"]] = class_counts.get(item["classification"], 0) + 1
    if class_counts.get("clean_envelope_comparison_invalid_branch_limiter", 0):
        return "step12f_invalid_branch_limiter_in_clean_envelope_comparison", class_counts
    if class_counts.get("clean_envelope_fixed_dx_material_limiter_candidate", 0) == len(source_classes):
        return "step12f_paired_clean_envelope_fixed_dx_material_limiter_candidate", class_counts
    if class_counts.get("clean_envelope_fixed_dx_material_limiter_candidate", 0):
        return "step12f_single_source_clean_envelope_fixed_dx_material_limiter_candidate", class_counts
    if class_counts.get("clean_envelope_resolution_only_signal", 0):
        return "step12f_clean_envelope_resolution_only_signal_non_promoting", class_counts
    if class_counts.get("clean_envelope_active_refinement_without_fixed_dx_signal", 0):
        return "step12f_clean_envelope_active_refinement_without_fixed_dx_signal", class_counts
    return "step12f_clean_envelope_no_active_refined_transport", class_counts


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 12F - Clean-Envelope Fixed/Adaptive/Fine Comparison",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Envelope:",
        "",
        "```text",
        f"dt: {DT_CLEAN}",
        f"core_mobility: {CORE_MOBILITY_CLEAN}",
        "mass_closure: qe_conservative",
        "transport_mode: v22_core",
        "refinement_trigger: density_gradient_flux_split",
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
        comparisons = item["comparisons"]
        lines.extend(
            [
                f"## {item['source_id']}",
                "",
                "```text",
                item["classification"],
                f"all_branches_clean: {item['checks']['all_branches_clean']}",
                f"refined_transport_ok: {item['checks']['refined_transport_ok']}",
                f"carrier_improved_over_coarse: {item['checks']['carrier_improved_over_coarse']}",
                f"carrier_improved_over_fine: {item['checks']['carrier_improved_over_fine']}",
                f"passive_ghost_rejected: {item['checks']['passive_ghost_rejected']}",
                f"adaptive_vs_coarse_score_delta: {comparisons['adaptive_vs_coarse_score_delta']:.6e}",
                f"adaptive_vs_fine_score_delta: {comparisons['adaptive_vs_fine_score_delta']:.6e}",
                f"adaptive_vs_coarse_flux_eff_delta: {comparisons['adaptive_vs_coarse_flux_eff_delta']:.6e}",
                f"adaptive_vs_fine_flux_eff_delta: {comparisons['adaptive_vs_fine_flux_eff_delta']:.6e}",
                f"adaptive_refined_child_flux_fraction: {comparisons['adaptive_refined_child_flux_fraction']:.6e}",
                f"adaptive_coarse_fine_flux_fraction: {comparisons['adaptive_coarse_fine_flux_fraction']:.6e}",
                "```",
                "",
                "Branch metrics:",
                "",
                "```text",
            ]
        )
        for branch, metrics in item["branch_metrics"].items():
            lines.extend(
                [
                    f"{branch}:",
                    f"  active_carrier_score: {metrics['active_carrier_score']:.6e}",
                    f"  flux_effective_area_fraction: {metrics['flux_effective_area_fraction']:.6e}",
                    f"  nonpeak_top05_flux_authority_fraction: {metrics['nonpeak_top05_flux_authority_fraction']:.6e}",
                    f"  q_e_rel_error: {metrics['q_e_rel_error']:.6e}",
                    f"  flux_limited_fraction_global_max: {metrics['flux_limited_fraction_global_max']:.6e}",
                    f"  max_outflow_fraction_global_max: {metrics['max_outflow_fraction_global_max']:.6e}",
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
    helpers = load_helpers()
    OUT.mkdir(parents=True, exist_ok=True)
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    field_paths = build_sources(helpers)
    source_ids = [
        "controlled_single_gaussian_bg045_ratio010",
        "controlled_multi_gaussian_bg045_ratio010",
    ]
    rows: list[dict[str, Any]] = []
    source_classes: list[dict[str, Any]] = []
    for source_id in source_ids:
        row_map = {
            "fixed_coarse": run_row(
                sim,
                helpers,
                source_id,
                "fixed_coarse",
                field_paths[(source_id, BASE_N)],
                BASE_N,
                DOMAIN_SIZE / BASE_N,
                "off",
            ),
            "adaptive_on": run_row(
                sim,
                helpers,
                source_id,
                "adaptive_on",
                field_paths[(source_id, BASE_N)],
                BASE_N,
                DOMAIN_SIZE / BASE_N,
                "quadtree",
            ),
            "fixed_fine_budget": run_row(
                sim,
                helpers,
                source_id,
                "fixed_fine_budget",
                field_paths[(source_id, FINE_N)],
                FINE_N,
                DOMAIN_SIZE / FINE_N,
                "off",
            ),
        }
        rows.extend(row_map.values())
        source_classes.append(classify_source(source_id, row_map))
    classification, class_counts = classify_overall(source_classes)
    if classification.endswith("fixed_dx_material_limiter_candidate"):
        interpretation = (
            "Under the clean dt_half envelope, adaptive support improves active carrier authority over both fixed controls. "
            "This remains CPU/reference evidence only but would justify a stronger substrate audit."
        )
        next_step = {
            "id": "Step 12G",
            "title": "Replicate clean-envelope candidate across seeds/source family",
            "rationale": "A fixed-dx material-limiter candidate must survive source and seed replication before any broader claim.",
        }
    elif classification == "step12f_clean_envelope_resolution_only_signal_non_promoting":
        interpretation = (
            "The clean envelope is valid, but any adaptive gain is explained by fixed-fine resolution equivalence. "
            "This is not a fixed-dx material-limiter candidate."
        )
        next_step = {
            "id": "Step 12G",
            "title": "Classify clean-envelope resolution equivalence",
            "rationale": "Before adding geometry, determine whether adaptive leaves simply match fixed-fine capacity under the same CFL envelope.",
        }
    elif classification == "step12f_clean_envelope_active_refinement_without_fixed_dx_signal":
        interpretation = (
            "The clean envelope works: Q_E is conserved without limiter dominance and refined leaves carry flux. "
            "But adaptive support still does not beat fixed coarse/fine controls on active carrier authority."
        )
        next_step = {
            "id": "Step 12G",
            "title": "Reclassify voxel benefit as clean active refinement without carrier-authority gain",
            "rationale": (
                "The next question is whether the benefit of voxels is event/locality representation rather than fixed-dx carrier authority."
            ),
        }
    else:
        interpretation = (
            "The clean envelope did not stay clean across fixed/adaptive/fine branches. "
            "The Step 12E candidate cannot yet be used for substrate comparison."
        )
        next_step = {
            "id": "Step 12G",
            "title": "Repair branch-cleanliness before comparison",
            "rationale": "All compared branches must share the same non-limiter-dominated validity class.",
        }
    summary = {
        "schema_id": "p31_step12f_clean_envelope_fixed_adaptive_fine_comparison_summary",
        "status": "completed_cpu_reference_clean_envelope_comparison",
        "classification": classification,
        "class_counts": class_counts,
        "claim_ceiling": "P31 CPU/reference diagnostic only",
        "design_contract": {
            "question": "Under the clean Step 12E dt_half envelope, does adaptive support beat fixed coarse and fixed-fine controls?",
            "source_ids": source_ids,
            "branches": ["fixed_coarse", "adaptive_on", "fixed_fine_budget"],
            "row_count": len(rows),
            "dt": DT_CLEAN,
            "core_mobility": CORE_MOBILITY_CLEAN,
            "mass_closure": "qe_conservative",
        },
        "interpretation": interpretation,
        "source_classes": source_classes,
        "rows": rows,
        "next_step": next_step,
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification, "class_counts": class_counts}, indent=2))


if __name__ == "__main__":
    main()
