#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from p28_flux_curvature_experience_report_contract import validate_p28_flux_curvature_experience_report


ROOT = Path(__file__).resolve().parents[2]
STEP44_PATH = ROOT / "experiments" / "configs" / "p28_step44_l2_tensor_refinement_summary_v1.json"
MINIMUM_REPORT_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_minimum_v1.json"
EXAMPLE_REPORT_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l2t_example_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step45_l2t_report_layer_decision_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step45-l2t-report-layer-decision-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step45_l2t_report_layer_decision.md"

LAYER_KEY = "L2t_readback_tensor_shape_selected_region"
TENSOR_STAGE = "post_K_raw::rb_term"
CLAIM_SCOPE = "selected_region_tensor_shape_only"
ACTIVE_NULL_POLICY = "west_south_same_component_organelle_active_nulls"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _base_region(template: dict[str, Any], region_id: str, *, source_family: str, envelope: str) -> dict[str, Any]:
    region = copy.deepcopy(template)
    region.update(
        {
            "region_id": f"{source_family}::{envelope}::{region_id}",
            "region_class": "organelle_baffle",
            "source_primitive_refs": [region_id],
            "mask_source": "landscape_primitive_reconstruction",
            "mask_projection_method": "p28_step44_active_organelle_mask_projection",
            "mask_comparability_class": "reconstructed_same_method",
            "mask_area_pixels": 256,
            "min_component_width_pixels": 8,
            "resolution_label": "well_resolved",
            "resolution_claim_ceiling": "component_exploratory",
            "alignment_mean": 0.0,
            "alignment_std": 0.0,
            "tension_fraction": 0.0,
            "persistence_fraction": 0.0,
            "use_integral": 0.0,
            "occupancy_integral": 0.0,
            "null_mask_results": [
                {
                    "null_type": "parent_region_subsample_same_area",
                    "status": "pass",
                    "alignment_mean": 0.0,
                    "tension_fraction": 0.0,
                    "use_integral": 0.0,
                    "occupancy_integral": 0.0,
                    "l1d_tensor_direction_alignment_mean": None,
                    "interpretation": "Step-45 L2t uses active west/south same-component organelle tensor-shape nulls; this L0-compatible entry preserves report schema compatibility.",
                }
            ],
            "interpretation": {
                "evidence_label": "measured_outcome",
                "summary": "Selected-region L2t readback-tensor shape contrast only; semantic curvature names remain blocked.",
                "blocked_claims": [
                    "semantic_L2_basin_ridge_saddle_classes",
                    "global_L2_from_selected_tensor_regions",
                    "experience_or_agency_from_L2_tensor_refinement",
                    "spark_or_collapse_from_L2_tensor_refinement",
                ],
            },
        }
    )
    return region


def _active_mean(real: float, delta: float) -> float:
    return float(real) - float(delta)


def build_report(step44: dict[str, Any]) -> dict[str, Any]:
    report = _load_json(MINIMUM_REPORT_PATH)
    report["report_id"] = "p28_l2t_selected_region_report_v1"
    report["generated_at_utc"] = _now()
    report["source_run"] = {
        "run_id": "p28_step44_l2t_selected_tensor_panels",
        "campaign_ref": "outputs/p28/step44-l2-tensor-candidate-rerun-v1/campaign_manifest.json",
        "field_dump_ref": "outputs/p28/step44-l2-tensor-candidate-rerun-v1/cell_3_stable_withtransit__E2_adaptive_i3_homeostat_off__seed2701/telemetry/simulation-v22-cuda-seed-2701-1778499868-470990.fields.npz",
        "telemetry_jsonl_ref": "outputs/p28/step44-l2-tensor-candidate-rerun-v1/cell_3_stable_withtransit__E2_adaptive_i3_homeostat_off__seed2701/telemetry/simulation-v22-cuda-seed-2701-1778499868-470990.jsonl",
        "lane_id": "positive",
        "seed": 2701,
        "perturbation": 0.0,
        "steps": 600,
    }
    report["source_landscape"] = {
        "landscape_ref": "configs/landscapes/cell-3-stable-withtransit.json",
        "landscape_schema_version": "2.0.0",
        "mask_policy_ref": "experiments/configs/p28_region_mask_policy_v1.json",
    }
    report["runtime_envelope"] = {
        "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        "runtime_family": "simulation-v22-cuda",
        "telemetry_grid_shape": [128, 128],
        "source_grid_shape": [512, 512],
        "field_downsample": 4,
        "field_interval": 50,
        "operator_tensor_dump_enabled": True,
    }
    report["detector_scope"] = {
        "detector_surface": "Paper-28 L2t selected-region readback-tensor shape diagnostic",
        "claim_gate_status": "diagnostic_only",
        "non_promoting": True,
    }
    report["metric_layers"][LAYER_KEY] = {"status": "emitted", "reason_codes": []}
    report["metric_layers"]["L2_curvature_classes"] = {
        "status": "unavailable",
        "reason_codes": ["semantic_L2_curvature_classes_blocked_by_step45"],
    }
    report["analysis_provenance"].update(
        {
            "analyzer_version": "p28_step45_l2t_report_layer_decision_v1",
            "sampled_step_ids": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
            "stored_step_intersection": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
            "snapshot_cadence": 50,
            "hessian_method": "operator_tensor_shape_from_28c_post_K_raw_rb_term",
            "hessian_stability_status": "pass",
            "raw_alignment_formula": "neutral tensor-shape fractions from eigenvalues of post_K_raw::rb_term",
            "compatible_alignment_formula": "real tensor-shape metrics minus active west/south same-component organelle max",
            "null_mask_policy": "Step-44 active west/south same-component organelle tensor-shape nulls",
        }
    )
    if "L2t" in report["analysis_provenance"]["unavailable_layers"]:
        report["analysis_provenance"]["unavailable_layers"].remove("L2t")
    if "L2" not in report["analysis_provenance"]["unavailable_layers"]:
        report["analysis_provenance"]["unavailable_layers"].append("L2")
    report["blocked_claims"] = sorted(
        set(report["blocked_claims"])
        | {
            "semantic_L2_basin_ridge_saddle_classes",
            "global_L2_from_selected_tensor_regions",
            "experience_or_agency_from_L2_tensor_refinement",
            "spark_or_collapse_from_L2_tensor_refinement",
            "post_g_postblend_L2_promotion",
        }
    )

    template = report["regions"][0]
    emitted_regions: list[dict[str, Any]] = []
    rb = step44["by_stage"][TENSOR_STAGE]
    source_regions = step44["runs"][0]["stages"][TENSOR_STAGE]["regions"].keys()
    for source_family, family_stats in rb["by_alias_id"].items():
        for envelope, envelope_stats in rb["by_envelope_id"].items():
            # Only create rows for the selected alias/envelope pairs that exist in Step 44.
            rows = [
                row
                for run in step44["runs"]
                if run["alias_id"] == source_family and run["envelope_id"] == envelope
                for region_id, row in run["stages"][TENSOR_STAGE]["regions"].items()
            ]
            if not rows:
                continue
            for region_id in source_regions:
                subset = [
                    run["stages"][TENSOR_STAGE]["regions"][region_id]
                    for run in step44["runs"]
                    if run["alias_id"] == source_family and run["envelope_id"] == envelope
                ]
                if not subset:
                    continue
                count = len(subset)
                pass_count = sum(1 for row in subset if row["passes_tensor_l2_refined_gate"])
                real_anis = sum(row["real"]["anisotropy_mean"] for row in subset) / count
                anis_delta = sum(row["deltas_vs_active_max"]["anisotropy"] for row in subset) / count
                real_nonflat = sum(row["real"]["nonflat_fraction"] for row in subset) / count
                nonflat_delta = sum(row["deltas_vs_active_max"]["nonflat_fraction"] for row in subset) / count
                real_strength = sum(row["real"]["strength_mean"] for row in subset) / count
                strength_delta = sum(row["deltas_vs_active_max"]["strength"] for row in subset) / count
                real_indef = sum(row["real"]["indefinite_fraction"] for row in subset) / count
                indef_delta = sum(row["deltas_vs_active_max"]["indefinite_fraction"] for row in subset) / count
                region = _base_region(template, region_id, source_family=source_family, envelope=envelope)
                region.update(
                    {
                        "sampled_steps": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
                        "l2t_emission_status": "emitted",
                        "l2t_reason_codes": [],
                        "l2t_step44_ref": _rel(STEP44_PATH),
                        "l2t_target_source_family": source_family,
                        "l2t_target_envelope": envelope,
                        "l2t_target_region_id": region_id,
                        "l2t_tensor_stage": TENSOR_STAGE,
                        "l2t_active_null_policy": ACTIVE_NULL_POLICY,
                        "l2t_seed_region_count": count,
                        "l2t_seed_region_pass_count": pass_count,
                        "l2t_real_anisotropy_mean": real_anis,
                        "l2t_active_null_anisotropy_mean": _active_mean(real_anis, anis_delta),
                        "l2t_anisotropy_delta": anis_delta,
                        "l2t_real_nonflat_fraction": real_nonflat,
                        "l2t_active_null_nonflat_fraction": _active_mean(real_nonflat, nonflat_delta),
                        "l2t_nonflat_fraction_delta": nonflat_delta,
                        "l2t_real_strength_mean": real_strength,
                        "l2t_active_null_strength_mean": _active_mean(real_strength, strength_delta),
                        "l2t_strength_delta": strength_delta,
                        "l2t_real_indefinite_fraction": real_indef,
                        "l2t_active_null_indefinite_fraction": _active_mean(real_indef, indef_delta),
                        "l2t_indefinite_fraction_delta": indef_delta,
                        "l2t_claim_scope": CLAIM_SCOPE,
                    }
                )
                emitted_regions.append(region)

    unavailable_whole = copy.deepcopy(template)
    unavailable_whole["l2t_emission_status"] = "unavailable"
    unavailable_whole["l2t_reason_codes"] = ["whole_field_outside_selected_region_l2t_scope"]
    report["regions"] = [unavailable_whole, *emitted_regions]

    errors = validate_p28_flux_curvature_experience_report(report)
    if errors:
        raise SystemExit("Generated L2t report failed validation:\n" + "\n".join(errors))
    return report


def build_summary(step44: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
    rb = step44["by_stage"][TENSOR_STAGE]["overall"]
    post_k = step44["by_stage"]["post_K_raw"]["overall"]
    post_g = step44["by_stage"]["post_g_postblend"]["overall"]
    emitted_regions = [
        {
            "region_id": region["l2t_target_region_id"],
            "source_family": region["l2t_target_source_family"],
            "envelope": region["l2t_target_envelope"],
            "seed_region_pass_count": region["l2t_seed_region_pass_count"],
            "seed_region_count": region["l2t_seed_region_count"],
            "anisotropy_delta": region["l2t_anisotropy_delta"],
            "nonflat_fraction_delta": region["l2t_nonflat_fraction_delta"],
            "strength_delta": region["l2t_strength_delta"],
            "indefinite_fraction_delta": region["l2t_indefinite_fraction_delta"],
        }
        for region in report["regions"]
        if region.get("l2t_emission_status") == "emitted"
    ]
    checks = {
        "step44_candidate_passed": step44["verdict"]["status"] == "L2_tensor_refined_selected_region_candidate",
        "rb_term_all_rows_pass": rb["pass_count"] == rb["n"],
        "all_report_regions_pass": all(row["seed_region_pass_count"] == row["seed_region_count"] for row in emitted_regions),
        "post_K_raw_not_promoted": post_k["pass_count"] == 0,
        "post_g_postblend_not_promoted": post_g["pass_count"] == 0,
        "semantic_L2_kept_unavailable": report["metric_layers"]["L2_curvature_classes"]["status"] == "unavailable",
        "example_report_validates": validate_p28_flux_curvature_experience_report(report) == [],
    }
    step45_pass = all(checks.values())
    return {
        "schema_id": "p28_step45_l2t_report_layer_decision_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_45",
        "generated_at_utc": _now(),
        "purpose": "Decide whether the Step-44 tensor-refined neutral L2 candidate becomes a narrow optional report layer.",
        "source_refs": {
            "step44_l2_tensor_refinement": _rel(STEP44_PATH),
            "l2t_example_report": _rel(EXAMPLE_REPORT_PATH),
        },
        "formalized_layer": {
            "layer_key": LAYER_KEY,
            "layer_status": "optional_reportable_selected_region",
            "tensor_stage": TENSOR_STAGE,
            "claim_scope": CLAIM_SCOPE,
            "active_null_policy": ACTIVE_NULL_POLICY,
            "features": ["anisotropy", "nonflat_fraction", "tensor_strength", "indefinite_fraction_context"],
            "pass_rule": step44["tensor_l2_refined_gate"]["pass_rule"],
        },
        "not_formalized": {
            "L2_curvature_classes": "kept_unavailable_semantic_classes_blocked",
            "post_K_raw_L2": "kept_supporting_context_only",
            "post_g_postblend_L2": "blocked_non_promoting",
        },
        "emitted_regions": emitted_regions,
        "overall_step44_rb_term": rb,
        "checks": checks,
        "blocked_claims": [
            "semantic_L2_basin_ridge_saddle_classes",
            "global_L2_from_selected_tensor_regions",
            "experience_or_agency_from_L2_tensor_refinement",
            "spark_or_collapse_from_L2_tensor_refinement",
            "post_g_postblend_L2_promotion",
        ],
        "verdict": {
            "status": "L2t_readback_tensor_shape_selected_region_formalized"
            if step45_pass
            else "L2t_report_layer_decision_blocked",
            "step45_pass": step45_pass,
            "summary": (
                "Step 45 formalizes a narrow optional L2t selected-region layer over post_K_raw::rb_term tensor-shape features. "
                "Semantic L2 curvature classes, global L2, broad post_K_raw L2, and post_g_postblend L2 remain blocked."
                if step45_pass
                else "Step 45 blocks L2t formalization; inspect checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 46 - P28 Ladder Refresh With L2t",
            "guard": "Refresh the P28 ladder before reopening any semantic L2 or broad L4 work.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 45 - L2t Report Layer Decision",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Formalized Layer",
        "",
        f"- `layer_key`: `{summary['formalized_layer']['layer_key']}`",
        f"- `tensor_stage`: `{summary['formalized_layer']['tensor_stage']}`",
        f"- `claim_scope`: `{summary['formalized_layer']['claim_scope']}`",
        "",
        "## Emitted Regions",
        "",
    ]
    for row in summary["emitted_regions"]:
        lines.append(
            f"- `{row['source_family']}/{row['envelope']}/{row['region_id']}`: "
            f"pass `{row['seed_region_pass_count']}/{row['seed_region_count']}`, "
            f"anisotropy delta `{row['anisotropy_delta']:.6f}`, "
            f"nonflat delta `{row['nonflat_fraction_delta']:.6f}`"
        )
    lines.extend(["", "## Blocked Claims", ""])
    lines.extend(f"- `{item}`" for item in summary["blocked_claims"])
    return "\n".join(lines) + "\n"


def main() -> None:
    step44 = _load_json(STEP44_PATH)
    report = build_report(step44)
    summary = build_summary(step44, report)
    EXAMPLE_REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(EXAMPLE_REPORT_PATH)
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
