#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step2_tensor_telemetry_contract_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28c" / "step2-tensor-telemetry-contract-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28c_step2_tensor_telemetry_contract.md"


def _artifact_ref(path: str) -> str:
    artifact = ROOT / path
    if not artifact.exists():
        raise FileNotFoundError(path)
    return path


def build_contract() -> dict:
    return {
        "schema_id": "p28c_operator_tensor_telemetry_contract_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "purpose": "Define default-off operator tensor telemetry required before P28 L4 analysis can resume.",
        "runtime_surface": {
            "script": "simulations/active/simulation-v22-cuda.py",
            "hook_surface": "simulations/helpers/readback_hooks.py",
            "implementation_status": "contract_only_no_runtime_changes",
        },
        "opt_in_flag": {
            "name": "RC_READBACK_OPERATOR_TENSOR_DUMP",
            "enabled_value": "1",
            "default": "0",
            "default_behavior": "no_new_tensor_fields_emitted",
            "field_dump_dependency": "requires_existing_RC_READBACK_FIELD_DUMP_1_for_npz_persistence",
        },
        "tensor_coordinate_convention": {
            "basis": "grid_xy",
            "component_order": ["xx", "xy", "yy"],
            "symmetry_assumed": True,
            "tensor_form": "[[xx, xy], [xy, yy]]",
            "units_or_scaling": "runtime_native",
            "downsample_policy": "same_as_field_dump",
            "vector_alignment_basis": "same_grid_xy_as_Jx_Jy_and_gradC_dx_gradC_dy",
        },
        "tensor_stage_semantics": {
            "post_K_raw": {
                "meaning": "raw operator tensor before regularization/effective inversion",
                "allowed_l4_use": "raw_operator_direction_alignment",
                "not_equivalent_to": ["post_K_regularized", "post_g_postblend"],
            },
            "post_K_regularized": {
                "meaning": "regularized/effective operator tensor if emitted by a later contract version",
                "allowed_l4_use": "regularized_operator_direction_alignment_only_if_components_are_present",
                "not_equivalent_to": ["post_K_raw", "post_g_postblend"],
                "status": "optional_not_required_v1",
            },
            "post_g_postblend": {
                "meaning": "metric tensor after blend and regularization",
                "allowed_l4_use": "postblend_metric_direction_alignment",
                "not_equivalent_to": ["post_K_raw", "post_K_regularized"],
            },
        },
        "field_sets": {
            "required_for_v1_l4_raw_operator_alignment": [
                "post_K_raw__K_raw_xx_field",
                "post_K_raw__K_raw_xy_field",
                "post_K_raw__K_raw_yy_field",
            ],
            "preferred_component_fields": [
                "post_K_raw__grad_term_xx_field",
                "post_K_raw__grad_term_xy_field",
                "post_K_raw__grad_term_yy_field",
                "post_K_raw__rb_term_xx_field",
                "post_K_raw__rb_term_xy_field",
                "post_K_raw__rb_term_yy_field",
                "post_K_raw__id_term_xx_field",
                "post_K_raw__id_term_xy_field",
                "post_K_raw__id_term_yy_field",
                "post_g_postblend__g_xx_field",
                "post_g_postblend__g_xy_field",
                "post_g_postblend__g_yy_field",
            ],
            "optional_future_fields": [
                "post_K_regularized__K_eff_xx_field",
                "post_K_regularized__K_eff_xy_field",
                "post_K_regularized__K_eff_yy_field",
                "post_core_pre_closure__I_sum_field",
                "post_K_raw__detK_field",
                "post_g_postblend__detg_field",
                "post_K_raw__condK_field",
            ],
            "trace_only_context_fields_not_sufficient_for_l4": [
                "post_K_raw__T_grad_trace_field",
                "post_K_raw__T_rb_trace_field",
                "post_g_postblend__G_frob_field",
                "operator_detK_mean",
                "operator_condK_mean",
                "operator_g_drift_rms",
            ],
        },
        "required_metadata": {
            "contract_id": "p28c_operator_tensor_telemetry_contract_v1",
            "flag_state": "RC_READBACK_OPERATOR_TENSOR_DUMP",
            "runtime_script_hash": "required_in_freeze_or_run_manifest",
            "hook_surface_hash": "required_in_freeze_or_run_manifest",
            "field_downsample": "RC_READBACK_FIELD_DOWNSAMPLE",
            "field_interval": "RC_READBACK_FIELD_INTERVAL",
            "coefficient_names": [
                "lam_pot_scale",
                "xi_grad_scale",
                "zeta_flux_scale",
                "eta_id_scale",
                "alpha_id_scale",
                "metric_blend",
            ],
            "policy_ids": [
                "K_reg_policy_id",
                "K_reg_mode",
                "metric_reg_policy_id",
                "metric_reg_mode",
                "readback_null_policy_id",
            ],
            "readback_null_mode": "required",
            "tensor_coordinate_convention": "required",
            "tensor_stage_semantics": "required",
        },
        "l4_availability_rules": {
            "default_off": "L4_unavailable_no_tensor_fields_expected",
            "trace_only": "L4_unavailable_trace_only_operator_context",
            "required_fields_present": "L4_candidate_provenance_available_not_yet_reportable_until_analyzer_validates",
            "missing_coordinate_convention": "L4_unavailable_missing_tensor_coordinate_convention",
            "missing_stage_semantics": "L4_unavailable_missing_tensor_stage_semantics",
        },
        "blocked_claims": [
            "L4_from_trace_only_fields",
            "operator_direction_from_scalar_G_frob",
            "stage_equivalence_without_mapping",
            "basis_equivalence_without_coordinate_convention",
            "experience_claim_from_tensor_telemetry",
            "semantic_event_claim_from_tensor_telemetry",
        ],
    }


def build_summary(contract: dict) -> dict:
    return {
        "schema_id": "p28c_step2_tensor_telemetry_contract_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28c",
        "step_id": "step_2",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Record the tensor telemetry contract before any runtime implementation.",
        "source_refs": {
            "paper_28b": _artifact_ref("experiments/papers/28B-OperatorTensorTelemetryGapAndPlanForP28L4.md"),
            "paper_28c": _artifact_ref("experiments/papers/28C-OperatorTensorTelemetryImplementationChecklistForP28L4.md"),
            "step1_freeze": _artifact_ref("experiments/configs/p28c_step1_v22_freeze_record_v1.json"),
            "contract": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
        },
        "contract_status": "defined_no_runtime_changes",
        "contract_ref": "experiments/configs/p28c_operator_tensor_telemetry_contract_v1.json",
        "opt_in_flag": contract["opt_in_flag"],
        "tensor_coordinate_convention": contract["tensor_coordinate_convention"],
        "tensor_stage_semantics": contract["tensor_stage_semantics"],
        "required_field_count": len(contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]),
        "preferred_field_count": len(contract["field_sets"]["preferred_component_fields"]),
        "availability_rules": contract["l4_availability_rules"],
        "blocked_claims": contract["blocked_claims"],
        "verdict": {
            "status": "operator_tensor_telemetry_contract_defined",
            "summary": (
                "The v1 tensor telemetry contract defines default-off opt-in behavior, required raw K tensor fields, "
                "coordinate convention, stage semantics, provenance metadata, and L4 availability rules. No runtime "
                "code has been changed."
            ),
        },
        "next_step": {
            "recommended_step": "28C Step 3 - Add Default-Off Flag Plumbing",
            "guard": "Runtime edits may now begin, but only to add default-off flag plumbing and metadata.",
        },
    }


def render_markdown(summary: dict, contract: dict) -> str:
    lines = [
        "# P28C Step 2 - Tensor Telemetry Contract",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Opt-In Flag",
        "",
        f"- Name: `{contract['opt_in_flag']['name']}`",
        f"- Enabled value: `{contract['opt_in_flag']['enabled_value']}`",
        f"- Default: `{contract['opt_in_flag']['default']}`",
        "",
        "## Required L4 Fields",
        "",
    ]
    lines.extend(f"- `{item}`" for item in contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"])
    lines.extend(["", "## Tensor Coordinate Convention", ""])
    for key, value in contract["tensor_coordinate_convention"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Stage Semantics", ""])
    for stage, payload in contract["tensor_stage_semantics"].items():
        lines.append(f"- `{stage}`: {payload['meaning']}")
    lines.extend(["", "## Blocked Claims", ""])
    lines.extend(f"- `{item}`" for item in contract["blocked_claims"])
    lines.extend(["", "## Next Step", "", summary["next_step"]["recommended_step"], ""])
    return "\n".join(lines)


def main() -> None:
    contract = build_contract()
    summary = build_summary(contract)
    CONTRACT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    CONTRACT_PATH.write_text(json.dumps(contract, indent=2) + "\n", encoding="utf-8")
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary, contract), encoding="utf-8")
    print(CONTRACT_PATH)
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
