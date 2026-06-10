#!/usr/bin/env python3
from __future__ import annotations

import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from p28_flux_curvature_experience_report_contract import validate_p28_flux_curvature_experience_report


ROOT = Path(__file__).resolve().parents[2]
STEP40_PATH = ROOT / "experiments" / "configs" / "p28_step40_l4_l3a_target_rerun_summary_v1.json"
STEP41_PATH = ROOT / "experiments" / "configs" / "p28_step41_l4_comparator_policy_summary_v1.json"
MINIMUM_REPORT_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_minimum_v1.json"
EXAMPLE_REPORT_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l4rb_example_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step42_l4rb_report_layer_decision_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step42-l4rb-report-layer-decision-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step42_l4rb_report_layer_decision.md"

TARGET_STAGE = "post_K_raw::rb_term"
TARGET_STAGE_AGGREGATE_KEY = "post_K_raw__rb_term"
SUPPORT_STAGE = "post_K_raw"
BLOCKED_STAGE = "post_g_postblend"
CLAIM_SCOPE = "selected_region_readback_term_direction_only"
COMPARATORS = ["rotated_flux", "spatial_roll_flux", "step_roll_flux"]


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _max_null_mean(region_stats: dict[str, Any]) -> float:
    return float(region_stats["real_alignment_mean"]["mean"]) - float(region_stats["real_minus_max_null_delta"]["mean"])


def _base_region(template: dict[str, Any], region_id: str) -> dict[str, Any]:
    region = copy.deepcopy(template)
    region.update(
        {
            "region_id": region_id,
            "region_class": "organelle_baffle",
            "source_primitive_refs": [region_id],
            "mask_source": "landscape_primitive_reconstruction",
            "mask_projection_method": "p28_step40_authored_region_mask_projection",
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
                    "null_type": "shifted_mask_same_area",
                    "status": "pass",
                    "alignment_mean": 0.0,
                    "tension_fraction": 0.0,
                    "use_integral": 0.0,
                    "occupancy_integral": 0.0,
                    "l1d_tensor_direction_alignment_mean": None,
                    "interpretation": "Step-42 report-layer fixture uses Step-40 max-null operator comparators for L4rb; this L0 null entry is retained for schema compatibility.",
                }
            ],
            "interpretation": {
                "evidence_label": "measured_outcome",
                "summary": "Selected-region L4rb readback-term direction contrast only; broad L4 and postblend metric claims are blocked.",
                "blocked_claims": [
                    "global_L4_from_selected_region_L4rb",
                    "final_induced_metric_alignment_from_raw_rb_term",
                    "post_g_postblend_alignment_from_L4rb",
                    "experience_or_agency_from_L4rb",
                ],
            },
        }
    )
    return region


def build_report(step40: dict[str, Any], step41: dict[str, Any]) -> dict[str, Any]:
    report = _load_json(MINIMUM_REPORT_PATH)
    report["report_id"] = "p28_l4rb_selected_region_report_v1"
    report["generated_at_utc"] = _now()
    report["source_run"] = {
        "run_id": "p28_step40_cell4_E1_three_seed_target_panel",
        "campaign_ref": "outputs/p28/step40-l4-l3a-target-rerun-v1/campaign_manifest.json",
        "field_dump_ref": "outputs/p28/step40-l4-l3a-target-rerun-v1/cell_4_stable_withtransit__E1_p21e_dt_drop_adaptive_homeostat_i3__seed2701/telemetry/simulation-v22-cuda-seed-2701-1778497726-457974.fields.npz",
        "telemetry_jsonl_ref": "outputs/p28/step40-l4-l3a-target-rerun-v1/cell_4_stable_withtransit__E1_p21e_dt_drop_adaptive_homeostat_i3__seed2701/telemetry/simulation-v22-cuda-seed-2701-1778497726-457974.jsonl",
        "lane_id": "positive",
        "seed": 2701,
        "perturbation": 0.0,
        "steps": 600,
    }
    report["source_landscape"] = {
        "landscape_ref": "configs/landscapes/cell-4-stable-withtransit.json",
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
        "domain_mode": "adaptive",
        "domain_adapt_interval": 3,
        "homeostat_mode": "domain",
        "operator_tensor_dump_enabled": True,
    }
    report["detector_scope"] = {
        "detector_surface": "Paper-28 L4rb selected-region readback-term direction diagnostic",
        "claim_gate_status": "diagnostic_only",
        "non_promoting": True,
    }
    report["metric_layers"]["L4rb_readback_term_direction_selected_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    report["metric_layers"]["L4_induced_geometry"] = {
        "status": "unavailable",
        "reason_codes": [
            "broad_L4_induced_geometry_not_promoted",
            "post_g_postblend_null_competitive_in_step40",
        ],
    }
    report["analysis_provenance"].update(
        {
            "analyzer_version": "p28_step42_l4rb_report_layer_decision_v1",
            "sampled_step_ids": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
            "stored_step_intersection": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
            "snapshot_cadence": 50,
            "hessian_method": "operator_tensor_from_28c_readback_payload",
            "hessian_stability_status": "pass",
            "raw_alignment_formula": "J^T T J / (||J||^2 ||T||_F + eps)",
            "compatible_alignment_formula": "real_alignment_mean - max(rotated_flux, spatial_roll_flux, step_roll_flux)",
            "null_mask_policy": "Step-41 L4 max-null comparator policy",
        }
    )
    if "L4rb" in report["analysis_provenance"]["unavailable_layers"]:
        report["analysis_provenance"]["unavailable_layers"].remove("L4rb")
    report["blocked_claims"] = sorted(
        set(report["blocked_claims"])
        | {
            "global_L4_from_selected_region_L4rb",
            "final_induced_metric_alignment_from_raw_rb_term",
            "post_g_postblend_alignment_from_L4rb",
            "experience_or_agency_from_L4rb",
        }
    )

    template = report["regions"][0]
    target_regions: list[dict[str, Any]] = []
    for region_id in step40["target_scope"]["regions"]:
        stats = step40["aggregate"][TARGET_STAGE_AGGREGATE_KEY][region_id]
        region = _base_region(template, region_id)
        region.update(
            {
                "sampled_steps": [50, 100, 150, 200, 250, 300, 350, 400, 450, 500, 550, 600],
                "l4rb_emission_status": "emitted",
                "l4rb_reason_codes": [],
                "l4rb_step40_rerun_ref": _rel(STEP40_PATH),
                "l4rb_step41_policy_ref": _rel(STEP41_PATH),
                "l4rb_target_source_family": step40["target_scope"]["source_family"],
                "l4rb_target_envelope": step40["target_scope"]["envelope"],
                "l4rb_target_region_id": region_id,
                "l4rb_tensor_stage": TARGET_STAGE,
                "l4rb_comparators": COMPARATORS,
                "l4rb_seed_count": int(stats["seed_count"]),
                "l4rb_seed_pass_count": int(stats["pass_count"]),
                "l4rb_real_alignment_mean": float(stats["real_alignment_mean"]["mean"]),
                "l4rb_max_null_alignment_mean": _max_null_mean(stats),
                "l4rb_real_minus_max_null_delta": float(stats["real_minus_max_null_delta"]["mean"]),
                "l4rb_delta_floor": float(stats["real_minus_max_null_delta"]["min"]),
                "l4rb_claim_scope": CLAIM_SCOPE,
            }
        )
        target_regions.append(region)

    unavailable_whole = copy.deepcopy(template)
    unavailable_whole["l4rb_emission_status"] = "unavailable"
    unavailable_whole["l4rb_reason_codes"] = ["whole_field_outside_selected_region_l4rb_scope"]
    report["regions"] = [unavailable_whole, *target_regions]

    errors = validate_p28_flux_curvature_experience_report(report)
    if errors:
        raise SystemExit("Generated L4rb report failed validation:\n" + "\n".join(errors))
    return report


def build_summary(step40: dict[str, Any], step41: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
    target_regions = step40["target_scope"]["regions"]
    rb_regions = step40["aggregate"][TARGET_STAGE_AGGREGATE_KEY]
    support_regions = step40["aggregate"][SUPPORT_STAGE]
    blocked_regions = step40["aggregate"][BLOCKED_STAGE]

    rb_all_pass = all(rb_regions[region]["pass_count"] == 3 for region in target_regions)
    post_g_blocked = all(blocked_regions[region]["pass_count"] == 0 for region in target_regions)
    delta_floor = min(float(rb_regions[region]["real_minus_max_null_delta"]["min"]) for region in target_regions)
    emitted_regions = [
        {
            "region_id": region,
            "seed_count": rb_regions[region]["seed_count"],
            "seed_pass_count": rb_regions[region]["pass_count"],
            "real_alignment_mean": rb_regions[region]["real_alignment_mean"]["mean"],
            "max_null_alignment_mean": _max_null_mean(rb_regions[region]),
            "real_minus_max_null_delta_mean": rb_regions[region]["real_minus_max_null_delta"]["mean"],
            "real_minus_max_null_delta_floor": rb_regions[region]["real_minus_max_null_delta"]["min"],
            "supporting_post_K_raw_delta_mean": support_regions[region]["real_minus_max_null_delta"]["mean"],
            "blocked_post_g_postblend_delta_mean": blocked_regions[region]["real_minus_max_null_delta"]["mean"],
        }
        for region in target_regions
    ]

    checks = {
        "step41_ready_for_optional_layer_decision": step41["readiness_summary"]["ready_for_step42_optional_layer_decision"],
        "rb_term_passes_all_seed_region_corners": rb_all_pass,
        "rb_term_delta_floor_above_strong_minimum": delta_floor > 0.50,
        "post_g_postblend_remains_blocked": post_g_blocked,
        "broad_L4_induced_geometry_kept_unavailable": report["metric_layers"]["L4_induced_geometry"]["status"] == "unavailable",
        "example_report_validates": validate_p28_flux_curvature_experience_report(report) == [],
    }
    step42_pass = all(checks.values())
    return {
        "schema_id": "p28_step42_l4rb_report_layer_decision_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_42",
        "generated_at_utc": _now(),
        "purpose": "Decide whether the Step-40/41 targeted rb_term L4 prototype should become a narrow optional report layer.",
        "source_refs": {
            "step40_l4_l3a_target_rerun": _rel(STEP40_PATH),
            "step41_l4_comparator_policy": _rel(STEP41_PATH),
            "l4rb_example_report": _rel(EXAMPLE_REPORT_PATH),
        },
        "formalized_layer": {
            "layer_key": "L4rb_readback_term_direction_selected_region",
            "layer_status": "optional_reportable_selected_region",
            "tensor_stage": TARGET_STAGE,
            "source_family": step40["target_scope"]["source_family"],
            "envelope": step40["target_scope"]["envelope"],
            "claim_scope": CLAIM_SCOPE,
            "comparators": COMPARATORS,
            "required_seed_count": 3,
            "pass_rule": "real alignment must beat max(rotated_flux, spatial_roll_flux, step_roll_flux) by > 0.02 for every selected seed-region corner",
        },
        "not_formalized": {
            "L4r_post_K_raw_operator_direction_selected_region": "kept_as_supporting_context_because_rb_term_is_stronger_and_narrower",
            "L4_induced_geometry": "kept_unavailable_broad_layer",
            "post_g_postblend": "blocked_null_competitive_in_step40",
        },
        "emitted_regions": emitted_regions,
        "checks": checks,
        "blocked_claims": [
            "global_L4_from_selected_region_L4rb",
            "final_induced_metric_alignment_from_raw_rb_term",
            "post_g_postblend_alignment_from_L4rb",
            "experience_or_agency_from_L4rb",
            "semantic_transfer",
            "pygrc_equivalent_event_semantics",
        ],
        "allowed_language": [
            "selected-region readback-term operator-direction contrast",
            "stage-specific L4rb diagnostic layer",
            "non-semantic rb_term alignment under Step-41 max-null policy",
        ],
        "blocked_language": [
            "global L4",
            "final induced metric aligns with flux",
            "post_g_postblend alignment",
            "experience or agency claim",
            "semantic event claim",
        ],
        "verdict": {
            "status": "L4rb_readback_term_direction_selected_region_formalized"
            if step42_pass
            else "L4rb_report_layer_decision_blocked",
            "step42_pass": step42_pass,
            "summary": (
                "Step 42 formalizes a narrow optional L4rb selected-region layer for post_K_raw::rb_term. "
                "Broad L4 induced-geometry emission, post_g_postblend alignment, and semantic/experience claims remain blocked."
                if step42_pass
                else "Step 42 blocks L4rb formalization; inspect checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 43 - P28 Current Ladder Closeout With L4rb",
            "guard": "Close the current P28 diagnostic ladder before reopening deferred L2 or higher-cadence L3 telemetry.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 42 - L4rb Report Layer Decision",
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
    for region in summary["emitted_regions"]:
        lines.append(
            f"- `{region['region_id']}`: pass `{region['seed_pass_count']}/{region['seed_count']}`, "
            f"delta mean `{region['real_minus_max_null_delta_mean']:.6f}`, "
            f"delta floor `{region['real_minus_max_null_delta_floor']:.6f}`"
        )
    lines.extend(["", "## Blocked Language", ""])
    lines.extend(f"- {item}" for item in summary["blocked_language"])
    return "\n".join(lines) + "\n"


def main() -> None:
    step40 = _load_json(STEP40_PATH)
    step41 = _load_json(STEP41_PATH)
    report = build_report(step40, step41)
    summary = build_summary(step40, step41, report)

    EXAMPLE_REPORT_PATH.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(EXAMPLE_REPORT_PATH)
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
