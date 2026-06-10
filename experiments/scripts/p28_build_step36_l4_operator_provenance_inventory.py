#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step36_l4_operator_provenance_inventory_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step36-l4-operator-provenance-inventory-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step36_l4_operator_provenance_inventory.md"


def _artifact_ref(path: str) -> str:
    artifact = ROOT / path
    if not artifact.exists():
        raise FileNotFoundError(path)
    return path


def build_summary() -> dict:
    return {
        "schema_id": "p28_step36_l4_operator_provenance_inventory_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_36",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": (
            "Determine whether existing P28/P26G/P26H artifacts expose enough operator or induced-geometry "
            "provenance to emit an honest L4 flux-induced-geometry alignment layer."
        ),
        "source_refs": {
            "artifact_inventory": _artifact_ref("experiments/configs/p28_flux_curvature_artifact_inventory_v1.json"),
            "step31_ladder_closeout": _artifact_ref(
                "experiments/configs/p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
            ),
            "step35_l3a_report_layer": _artifact_ref(
                "experiments/configs/p28_step35_l3a_report_layer_decision_v1.json"
            ),
            "runtime_code_surface": _artifact_ref("simulations/active/simulation-v22-cuda.py"),
            "readback_hook_surface": _artifact_ref("simulations/helpers/readback_hooks.py"),
            "p28_analyzer": _artifact_ref("experiments/scripts/p28_compute_flux_curvature_experience.py"),
        },
        "deferred_followups": [
            {
                "step": "Higher-cadence L3a/L3b telemetry check",
                "status": "deferred",
                "reason": (
                    "Step 35 already formalized the narrow L3a cell-4/E1 layer. Higher-cadence telemetry is an "
                    "evidence-quality upgrade, while L4 first needs a provenance feasibility decision."
                ),
            },
            {
                "step": "L2 refinement return",
                "status": "deferred",
                "reason": (
                    "L2 remains the weakest rung and should be revisited after the current L4 provenance boundary "
                    "is recorded."
                ),
            },
        ],
        "l4_requirements": {
            "required_for_reportable_L4": [
                "operator_or_induced_geometry_tensor_components",
                "component_level_coefficients_and_policy_ids",
                "same_step_alignment_with_stored_flux",
                "field_level_tensor_orientation_or_quadratic_form",
                "provenance_safe_runtime_code_surface",
                "null_or_comparator_policy_for_operator_alignment",
            ],
            "not_sufficient": [
                "scalar_K_trace_proxies_only",
                "scalar_G_frobenius_only",
                "operator_detK_or_condK_aggregate_only",
                "Hessian_reconstruction_alone",
                "guessed_K_proxy_coefficients",
            ],
        },
        "runtime_source_findings": {
            "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
            "operator_equation_present": True,
            "operator_equation_summary": (
                "v22 constructs K from lam_pot*C*g, xi gradient tensor, eta identity-gradient tensor, and zeta "
                "readback flux tensor, then regularizes/inverts it into the metric update."
            ),
            "operator_coefficients_in_metadata": [
                "metric_blend",
                "xi_grad_scale",
                "zeta_flux_scale",
                "eta_id_scale",
                "alpha_id_scale",
                "lam_pot_scale",
                "K_reg_policy_id",
                "K_reg_mode",
                "metric_reg_policy_id",
            ],
            "operator_scalar_diagnostics_present": [
                "operator_detK_mean",
                "operator_detK_min",
                "operator_condK_mean",
                "operator_condK_max",
                "operator_detg_mean",
                "operator_detg_min",
                "operator_g_drift_rms",
                "operator_degeneracy_detK_frac",
                "operator_degeneracy_condK_frac",
            ],
            "field_dump_stages_present": [
                "post_gradC",
                "post_J_postclamp",
                "post_K_raw",
                "post_g_postblend",
                "post_core_pre_closure",
            ],
        },
        "existing_field_dump_findings": {
            "stored_fields_sufficient_for": [
                "L0_flux_gradient",
                "L1d_structure_tensor_direction_proxy",
                "Hessian_based_L1r_after_geometry_qualification",
                "targeted_L3a_update_correlation",
            ],
            "stored_operator_proxy_fields": [
                "post_K_raw__T_grad_trace_field",
                "post_K_raw__T_rb_trace_field",
                "post_g_postblend__G_frob_field",
            ],
            "stored_tensor_component_fields_missing": [
                "K_xx_field",
                "K_xy_field",
                "K_yy_field",
                "g_xx_field",
                "g_xy_field",
                "g_yy_field",
                "g_inv_xx_field",
                "g_inv_xy_field",
                "g_inv_yy_field",
                "I_sum_field",
                "id_term_xx_field",
                "id_term_xy_field",
                "id_term_yy_field",
                "rb_term_xx_field",
                "rb_term_xy_field",
                "rb_term_yy_field",
            ],
            "why_trace_fields_are_insufficient": (
                "Trace and Frobenius fields can indicate operator magnitude, but they do not preserve tensor "
                "orientation or off-diagonal structure. They cannot support J^T K J alignment without guessing "
                "the missing tensor components."
            ),
        },
        "feasibility_assessment": {
            "current_artifacts_L4_status": "blocked_by_missing_operator_tensor_fields",
            "runtime_code_L4_potential": "instrumentable_with_additional_tensor_field_persistence",
            "allowed_current_use": "operator_magnitude_context_only",
            "forbidden_current_use": [
                "reportable_L4_alignment",
                "flux_induced_geometry_alignment_from_trace_only",
                "operator_direction_claim_from_G_frob_only",
                "experience_claim_from_L4_proxy",
            ],
        },
        "verdict": {
            "status": "L4_blocked_current_artifacts_operator_tensor_provenance_missing",
            "summary": (
                "Existing v22 artifacts expose flux, gradient, C snapshots, scalar K/readback traces, and scalar "
                "operator diagnostics, but not the tensor components required for reportable L4 flux-induced-geometry "
                "alignment. L4 is therefore blocked for current artifacts, not empirically negative."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Step 37 - L4 Telemetry Contract or L4 Blocked Closeout",
            "options": [
                {
                    "option": "define_l4_tensor_telemetry_contract",
                    "when": "if P28 should continue toward L4",
                    "requires": [
                        "persist K_xx/K_xy/K_yy or final induced-geometry tensor fields",
                        "persist g_xx/g_xy/g_yy or inverse metric components if used in L4",
                        "persist I_sum or explicitly declare identity term unavailable",
                        "record coefficient/policy provenance in report rows",
                        "define active/null comparator for operator-alignment claims",
                    ],
                },
                {
                    "option": "close_l4_as_blocked_by_current_artifacts",
                    "when": "if no new telemetry contract should be added before finishing P28",
                    "requires": [
                        "record L4 unavailable in the report contract",
                        "preserve L0/L1d/L1r/L3a as the current P28 ladder",
                        "keep L2 and L3 higher-cadence followups deferred",
                    ],
                },
            ],
        },
    }


def render_markdown(summary: dict) -> str:
    findings = summary["existing_field_dump_findings"]
    lines = [
        "# P28 Step 36 - L4 Operator-Provenance Inventory",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Deferred Followups",
        "",
    ]
    for item in summary["deferred_followups"]:
        lines.append(f"- `{item['step']}`: `{item['status']}` - {item['reason']}")
    lines.extend(
        [
            "",
            "## Existing Artifact Boundary",
            "",
            "Stored operator proxy fields:",
            "",
        ]
    )
    lines.extend(f"- `{item}`" for item in findings["stored_operator_proxy_fields"])
    lines.extend(["", "Missing tensor component fields:", ""])
    lines.extend(f"- `{item}`" for item in findings["stored_tensor_component_fields_missing"])
    lines.extend(
        [
            "",
            "Why this blocks L4:",
            "",
            findings["why_trace_fields_are_insufficient"],
            "",
            "## Next Step",
            "",
            f"Recommended: `{summary['next_step_decision']['recommended_step']}`",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
