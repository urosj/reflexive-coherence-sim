from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p28_flux_curvature_experience_report_contract import (  # noqa: E402
    validate_p28_flux_curvature_experience_report,
)


EXAMPLE_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l1r_example_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step26_l1r_example_report_summary_v1.json"
STEP27_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step27_l1r_closeout_summary_v1.json"
STEP28_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step28_l1r_generalization_probe_summary_v1.json"
STEP29_L2_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step29_l2_neutral_class_feasibility_summary_v1.json"
STEP30_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step30_indefinite_class_refinement_summary_v1.json"
STEP31_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
STEP32_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step32_l3_curvature_update_feasibility_summary_v1.json"
STEP33_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step33_l3a_update_correlation_replication_summary_v1.json"
STEP34_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json"
STEP35_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step35_l3a_report_layer_decision_v1.json"
STEP36_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step36_l4_operator_provenance_inventory_v1.json"
STEP37_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step37_l4_tensor_telemetry_reopen_summary_v1.json"
STEP38_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step38_l4_analyzer_prototype_summary_v1.json"
STEP39_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step39_l4_prototype_validation_summary_v1.json"
STEP40_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step40_l4_l3a_target_rerun_summary_v1.json"
STEP41_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step41_l4_comparator_policy_summary_v1.json"
STEP42_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step42_l4rb_report_layer_decision_v1.json"
STEP43_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step43_current_ladder_closeout_with_l4rb_v1.json"
STEP44_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step44_l2_tensor_refinement_summary_v1.json"
STEP45_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step45_l2t_report_layer_decision_v1.json"
STEP46_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step46_final_flux_curvature_ladder_closeout_v1.json"
L4RB_EXAMPLE_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l4rb_example_v1.json"
L2T_EXAMPLE_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_l2t_example_v1.json"
P28C_STEP1_FREEZE_PATH = ROOT / "experiments" / "configs" / "p28c_step1_v22_freeze_record_v1.json"
P28C_OPERATOR_TENSOR_CONTRACT_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_telemetry_contract_v1.json"
P28C_STEP2_CONTRACT_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step2_tensor_telemetry_contract_summary_v1.json"
P28C_STEPS1_2_AUDIT_PATH = ROOT / "experiments" / "configs" / "p28c_steps1_2_audit_readiness_v1.json"
P28C_STEP3_FLAG_PLUMBING_PATH = ROOT / "experiments" / "configs" / "p28c_step3_default_off_flag_plumbing_summary_v1.json"
P28C_STEP4_TENSOR_PAYLOAD_PATH = ROOT / "experiments" / "configs" / "p28c_step4_read_only_tensor_payload_summary_v1.json"
P28C_STEP4_AUDIT_PATH = ROOT / "experiments" / "configs" / "p28c_step4_tensor_payload_audit_readiness_v1.json"
P28C_STEP5_FIELD_DUMP_BEHAVIOR_PATH = ROOT / "experiments" / "configs" / "p28c_step5_field_dump_behavior_regression_v1.json"
P28C_STEP6_CONTRACT_TEST_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_step6_contract_test_summary_v1.json"
P28C_STEP7_DEFAULT_OFF_REGRESSION_PATH = ROOT / "experiments" / "configs" / "p28c_default_off_regression_v1.json"
P28C_STEP8_OPERATOR_TENSOR_SMOKE_PATH = ROOT / "experiments" / "configs" / "p28c_operator_tensor_dump_smoke_v1.json"
P28C_STEP9_L4_REOPEN_CRITERIA_PATH = ROOT / "experiments" / "configs" / "p28c_l4_reopen_criteria_v1.json"
P28C_STEP10_CLOSURE_SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28c_closure_summary_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p28_l1r_example_report_validates() -> None:
    report = _load_json(EXAMPLE_PATH)
    assert validate_p28_flux_curvature_experience_report(report) == []


def test_p28_l1r_example_emits_only_selected_region_layer() -> None:
    report = _load_json(EXAMPLE_PATH)
    layers = report["metric_layers"]
    assert layers["L0_flux_gradient"]["status"] == "emitted"
    assert layers["L1r_true_hessian_direction_geometry_qualified_region"]["status"] == "emitted"
    assert layers["L1_principal_curvature"]["status"] == "unavailable"
    assert layers["L2_curvature_classes"]["status"] == "unavailable"

    emitted = [
        region
        for region in report["regions"]
        if region.get("l1r_emission_status") == "emitted"
    ]
    assert len(emitted) == 1
    region = emitted[0]
    assert region["region_id"] == "east_organelle_pressure_baffle"
    assert region["l1r_target_region_id"] == "east_organelle_pressure_baffle"
    assert region["l1r_claim_scope"] == "selected_region_direction_only"
    assert region["l1r_geometry_qualification_ref"].endswith(
        "p28_step21_hessian_stable_geometry_search_summary_v1.json"
    )
    assert region["l1r_active_null_replication_ref"].endswith(
        "p28_step24_active_null_replication_summary_v1.json"
    )
    assert region["l1r_flux_hessian_delta"] > 0.0


def test_p28_l1r_example_preserves_claim_blocks() -> None:
    report = _load_json(EXAMPLE_PATH)
    blocked = set(report["blocked_claims"])
    assert "global_true_l1_from_selected_region_l1r" in blocked
    assert "persistent_experience_from_l1r_direction_only" in blocked
    assert "formal_spark" in blocked
    assert "formal_collapse" in blocked


def test_p28_l1r_step26_summary_matches_example_report() -> None:
    report = _load_json(EXAMPLE_PATH)
    summary = _load_json(SUMMARY_PATH)
    emitted_region = next(
        region for region in report["regions"] if region.get("l1r_emission_status") == "emitted"
    )
    assert summary["verdict"] == "l1r_example_report_emitted_and_validated"
    assert summary["target_region_id"] == emitted_region["region_id"]
    assert summary["flux_hessian_delta"] == emitted_region["l1r_flux_hessian_delta"]
    assert summary["strict_margin_wins"] == emitted_region["l1r_strict_margin_wins"]


def test_p28_step27_l1r_closeout_locks_scope_before_l2() -> None:
    summary = _load_json(STEP27_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L1r_selected_region_true_hessian_direction_closed"
    assert summary["closed_layer"]["layer_key"] == "L1r_true_hessian_direction_geometry_qualified_region"
    assert "selected-region" in summary["closed_layer"]["is_scope"]
    assert "global true L1" in summary["closed_layer"]["not_scope"]
    assert "L2 curvature classing" in summary["closed_layer"]["not_scope"]
    assert "global true L1 is established" in summary["blocked_language"]
    assert summary["next_step"]["recommended_step"].startswith("Step 29")
    assert "positive_definite" in summary["next_step"]["neutral_l2_labels"]


def test_p28_step28_keeps_global_l1_blocked() -> None:
    summary = _load_json(STEP28_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L1r_selected_region_only_global_L1_still_blocked"
    assert summary["active_null_summary"]["region_id_count"] == 2
    assert summary["active_null_summary"]["source_family_count"] == 2
    assert summary["active_null_summary"]["seed_count"] == 3
    assert summary["local_null_summary"]["wins_015"] == 28
    assert not any(
        item["eligible_for_L1c_region_class"]
        for item in summary["region_class_candidates"].values()
    )
    for candidate in summary["region_class_candidates"].values():
        assert "requires_multiple_region_ids_per_class" in candidate["blocking_reasons"]


def test_p28_step29_l2_remains_neutral_and_exploratory() -> None:
    summary = _load_json(STEP29_L2_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "neutral_L2_exploratory_in_L1r_regions"
    assert summary["neutral_class_policy"]["semantic_labels_blocked"] == [
        "basin_like",
        "ridge_like",
        "saddle_like",
    ]
    assert summary["real_neutral_class_counts"] == {"indefinite": 24}
    assert summary["overall"]["real_stable_count"] == 24
    assert summary["overall"]["real_beats_active_null_count"] == 4
    assert summary["overall"]["same_neutral_class_as_active_null_count"] == 22


def test_p28_step30_indefinite_refinement_partial_signal_only() -> None:
    summary = _load_json(STEP30_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "indefinite_refinement_exploratory_partial_signal"
    assert summary["refinement_policy"]["class_scope"] == "indefinite only"
    assert summary["refinement_policy"]["semantic_labels_blocked"] == [
        "basin_like",
        "ridge_like",
        "saddle_like",
    ]
    assert summary["overall"]["real_stable_count"] == 24
    assert summary["overall"]["real_beats_active_null_count"] == 10
    assert summary["by_region_id"]["east_organelle_pressure_baffle"]["real_beats_active_null_count"] == 6
    assert summary["by_region_id"]["east_organelle_moderate_membrane"]["real_beats_active_null_count"] == 4


def test_p28_step31_closes_flux_curvature_classification_ladder() -> None:
    summary = _load_json(STEP31_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "flux_curvature_classification_ladder_closed_current_state"
    layers = {item["layer"]: item for item in summary["classification_ladder"]}
    assert layers["L0"]["status"] == "reportable"
    assert layers["L1d"]["status"] == "reportable"
    assert layers["L1r"]["status"] == "optional_reportable_selected_region"
    assert layers["L2-neutral"]["status"] == "exploratory_stable_but_non_discriminating"
    assert layers["L2-indefinite-refined"]["status"] == "exploratory_partial_signal"
    assert layers["L2-semantic"]["status"] == "blocked"
    assert "The ladder does not classify subjective experience directly." in summary["frozen_findings"]
    assert "experience_classification_from_flux_curvature_ladder" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 32")


def test_p28_step32_l3_mixed_positive_correlation_no_class_promotion() -> None:
    summary = _load_json(STEP32_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L3_mixed_update_positive_correlation_signal_no_class_promotion"
    assert summary["l3_policy"]["classification_scope"] == "temporal curvature update only"
    assert summary["row_count"] == 24
    assert summary["failure_count"] == 0
    assert summary["overall"]["real_update_class_counts"] == {"mixed": 24}
    assert summary["overall"]["active_null_update_class_counts"] == {"mixed": 24}
    assert summary["overall"]["real_reportable_count"] == 0
    assert summary["overall"]["real_beats_active_null_count"] == 0
    assert summary["overall"]["real_update_corr"]["mean"] > summary["overall"]["active_null_update_corr"]["mean"]
    assert summary["by_region_id"]["east_organelle_pressure_baffle"]["real_update_corr"]["mean"] > 0.4


def test_p28_step33_l3a_partial_replication_only() -> None:
    summary = _load_json(STEP33_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L3a_update_correlation_exploratory_partial_replication"
    assert summary["l3a_policy"]["classification_scope"] == "update-correlation advantage only"
    assert summary["row_count"] == 24
    assert summary["failure_count"] == 0
    assert summary["overall"]["row_replicated_count"] == 11
    assert summary["overall"]["correlation_count"] == 288
    assert summary["overall"]["correlation_win_count"] == 139
    assert summary["by_source_family"]["p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"]["row_replicated_count"] == 8
    assert summary["by_envelope"]["E1_p21e_dt_drop_adaptive_homeostat_i3"]["row_replicated_count"] == 7
    assert summary["by_scalar_window"]["hessian_anisotropy__dt1"]["corr_delta"]["mean"] < 0
    assert "reinforcement" in summary["l3a_policy"]["l3b_classes_blocked"]


def test_p28_step34_targeted_l3a_cell4_e1_confirmed() -> None:
    summary = _load_json(STEP34_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L3a_targeted_update_correlation_cell4_E1_confirmed"
    assert summary["target_policy"]["source_family"] == "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    assert summary["target_policy"]["envelope"] == "E1_p21e_dt_drop_adaptive_homeostat_i3"
    assert summary["target_policy"]["excluded_scalars"] == ["hessian_anisotropy"]
    assert summary["row_count"] == 6
    assert summary["overall"]["pass_count"] == 6
    assert summary["overall"]["correlation_win_count"] == 54
    assert summary["overall"]["corr_delta"]["mean"] > 0.6
    assert summary["by_region_id"]["east_organelle_pressure_baffle"]["pass_count"] == 3
    assert summary["by_region_id"]["east_organelle_moderate_membrane"]["pass_count"] == 3


def test_p28_step35_formalizes_targeted_l3a_only() -> None:
    summary = _load_json(STEP35_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L3a_targeted_update_correlation_report_layer_formalized"
    layer = summary["formalized_layer"]
    assert layer["layer_key"] == "L3a_targeted_update_correlation_cell4_E1"
    assert layer["source_family"] == "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    assert layer["envelope"] == "E1_p21e_dt_drop_adaptive_homeostat_i3"
    assert layer["claim_scope"] == "targeted_update_correlation_cell4_E1_only"
    assert set(layer["accepted_scalars"]) == {"direction_stability", "hessian_frobenius", "max_abs_eigenvalue"}
    assert "general_l3a_from_targeted_l3a" in summary["blocked_claims"]
    assert "l3b_reinforcement_erosion_no_change_from_l3a" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 36")


def test_p28_step36_blocks_l4_for_current_artifacts_and_defers_l3_cadence() -> None:
    summary = _load_json(STEP36_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_blocked_current_artifacts_operator_tensor_provenance_missing"
    assert summary["feasibility_assessment"]["current_artifacts_L4_status"] == "blocked_by_missing_operator_tensor_fields"
    assert summary["feasibility_assessment"]["runtime_code_L4_potential"] == "instrumentable_with_additional_tensor_field_persistence"
    assert summary["feasibility_assessment"]["allowed_current_use"] == "operator_magnitude_context_only"
    missing = set(summary["existing_field_dump_findings"]["stored_tensor_component_fields_missing"])
    assert {"K_xx_field", "K_xy_field", "K_yy_field", "g_xx_field", "g_xy_field", "g_yy_field"} <= missing
    stored = set(summary["existing_field_dump_findings"]["stored_operator_proxy_fields"])
    assert "post_K_raw__T_grad_trace_field" in stored
    assert "post_K_raw__T_rb_trace_field" in stored
    assert "post_g_postblend__G_frob_field" in stored
    deferred = {item["step"]: item["status"] for item in summary["deferred_followups"]}
    assert deferred["Higher-cadence L3a/L3b telemetry check"] == "deferred"
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 37")


def test_p28_step37_reopens_l4_only_for_non_promoting_analyzer_prototype() -> None:
    summary = _load_json(STEP37_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_reopened_for_non_promoting_analyzer_prototype"
    assert summary["verdict"]["step37_pass"] is True
    assert all(summary["checks"].values())
    assert summary["step36_result_preserved"]["status"] == "L4_blocked_current_artifacts_operator_tensor_provenance_missing"
    assert summary["new_28c_evidence"]["required_raw_K_fields"] == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert summary["new_28c_evidence"]["tensor_field_count"] == 15
    assert summary["new_28c_evidence"]["tensor_form"] == "[[xx, xy], [xy, yy]]"
    decision = summary["updated_l4_decision"]
    assert decision["historical_artifacts_status"] == "L4_unavailable_trace_only_operator_context"
    assert decision["new_tensor_telemetry_status"] == "L4_analyzer_prototype_provenance_ready"
    assert decision["report_layer_status"] == "L4_unavailable_until_analyzer_validation"
    assert "emit_L4_report_metric_from_telemetry_presence_alone" in decision["not_allowed"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 38")


def test_p28_step38_computes_l4_prototype_without_report_promotion() -> None:
    summary = _load_json(STEP38_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_operator_alignment_prototype_computed_non_promoting"
    assert summary["verdict"]["step38_pass"] is True
    assert all(summary["checks"].values())
    assert summary["tensor_coordinate_convention"] == {
        "basis": "grid_xy",
        "component_order": ["xx", "xy", "yy"],
        "symmetry_assumed": True,
        "tensor_form": "[[xx, xy], [xy, yy]]",
    }
    stages = summary["stage_metrics"]
    assert set(stages) == {"post_K_raw", "post_g_postblend"}
    assert stages["post_K_raw"]["tensor_field_keys"] == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert stages["post_g_postblend"]["tensor_field_keys"] == [
        "post_g_postblend__g_xx_field",
        "post_g_postblend__g_xy_field",
        "post_g_postblend__g_yy_field",
    ]
    assert stages["post_K_raw"]["real_minus_rotated_null_delta"] > 0.0
    assert abs(stages["post_g_postblend"]["real_minus_rotated_null_delta"]) < 0.02
    assert stages["post_K_raw"]["claim_scope"] == "whole_field_stage_level_non_promoting_prototype"
    assert set(summary["raw_K_term_metrics"]) == {"grad_term", "rb_term", "id_term"}
    assert summary["raw_K_term_metrics"]["rb_term"]["real_minus_rotated_null_delta"] > 0.5
    blocked = set(summary["prototype_interpretation"]["not_allowed"])
    assert "L4 report-layer emission" in blocked
    assert "experience or agency claim" in blocked
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 39")


def test_p28_step39_validates_l4_prototype_but_keeps_it_unpromoted() -> None:
    summary = _load_json(STEP39_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_stage_specific_signal_survives_first_controls_prototype_only"
    assert summary["verdict"]["step39_pass"] is True
    assert all(summary["checks"].values())
    assert summary["validation_policy"]["replication_status"] == "blocked_single_28c_smoke_dump_only"
    assert summary["validation_policy"]["pass_rule"] == "real alignment must exceed the maximum null alignment by > 0.02"
    findings = summary["validated_findings"]
    assert findings["post_K_raw"]["status"] == "stage_specific_first_controls_positive"
    assert findings["post_K_raw"]["passing_region_count"] == 1
    assert findings["post_K_raw"]["whole_field_delta_vs_max_null"] < 0.02
    assert findings["post_K_raw__rb_term"]["status"] == "candidate_directional_contribution_survives_first_controls"
    assert findings["post_K_raw__rb_term"]["passing_region_count"] == 8
    assert findings["post_K_raw__rb_term"]["whole_field_delta_vs_max_null"] > 0.09
    assert findings["post_g_postblend"]["status"] == "not_promoted_metric_stage_weak_or_null_competitive"
    assert findings["post_g_postblend"]["passing_region_count"] == 0
    assert summary["stage_validation"]["post_K_raw"]["regions"]["whole_field"]["finite_fraction"] == 1.0
    assert summary["stage_validation"]["post_K_raw"]["regions"]["high_tensor_anisotropy_q75"]["passes_first_controls"] is True
    assert summary["stage_validation"]["post_g_postblend"]["regions"]["whole_field"]["passes_first_controls"] is False
    blocked = set(summary["prototype_interpretation"]["not_allowed"])
    assert "formal_L4_report_layer" in blocked
    assert "replicated_L4_from_single_dump" in blocked
    assert "regional_L4_claim_for_authored_L1r_regions" in blocked
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 40")


def test_p28_step40_reruns_l4_on_strongest_l3a_target_non_promoting() -> None:
    summary = _load_json(STEP40_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_targeted_tensor_rerun_authored_region_signal_partial_non_promoting"
    assert summary["verdict"]["step40_pass"] is True
    assert all(summary["checks"].values())
    assert summary["target_scope"]["source_family"] == "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    assert summary["target_scope"]["envelope"] == "E1_p21e_dt_drop_adaptive_homeostat_i3"
    assert summary["target_scope"]["seeds"] == [2701, 2702, 2703]
    assert summary["target_scope"]["regions"] == [
        "east_organelle_pressure_baffle",
        "east_organelle_moderate_membrane",
    ]
    aggregate = summary["aggregate"]
    assert aggregate["post_K_raw"]["east_organelle_pressure_baffle"]["pass_count"] == 3
    assert aggregate["post_K_raw"]["east_organelle_moderate_membrane"]["pass_count"] == 3
    assert aggregate["post_K_raw"]["east_organelle_pressure_baffle"]["real_minus_max_null_delta"]["mean"] > 0.15
    assert aggregate["post_K_raw"]["east_organelle_moderate_membrane"]["real_minus_max_null_delta"]["mean"] > 0.20
    assert aggregate["post_K_raw__rb_term"]["east_organelle_pressure_baffle"]["pass_count"] == 3
    assert aggregate["post_K_raw__rb_term"]["east_organelle_moderate_membrane"]["pass_count"] == 3
    assert aggregate["post_K_raw__rb_term"]["east_organelle_pressure_baffle"]["real_minus_max_null_delta"]["mean"] > 0.65
    assert aggregate["post_K_raw__rb_term"]["east_organelle_moderate_membrane"]["real_minus_max_null_delta"]["mean"] > 0.60
    assert aggregate["post_g_postblend"]["east_organelle_pressure_baffle"]["pass_count"] == 0
    assert aggregate["post_g_postblend"]["east_organelle_moderate_membrane"]["pass_count"] == 0
    assert aggregate["post_g_postblend"]["east_organelle_pressure_baffle"]["real_minus_max_null_delta"]["mean"] < 0.0
    assert "formal_L4_report_layer" in summary["blocked_claims"]
    assert "global_L4_from_targeted_rerun" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 41")


def test_p28_step41_locks_l4_comparator_policy_before_optional_layer_decision() -> None:
    summary = _load_json(STEP41_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4_comparator_policy_ready_for_narrow_optional_layer_decision"
    assert summary["verdict"]["step41_pass"] is True
    assert all(summary["readiness_checks"].values())
    assert summary["target_scope"]["scope_label"] == "selected_authored_region_only"
    candidate_stages = {item["stage"]: item["status"] for item in summary["stage_policy"]["candidate_stages"]}
    assert candidate_stages == {
        "post_K_raw": "candidate_targeted_L4r_stage",
        "post_K_raw::rb_term": "candidate_targeted_L4rb_stage",
    }
    blocked_stages = {item["stage"]: item["status"] for item in summary["stage_policy"]["blocked_stages"]}
    assert blocked_stages == {"post_g_postblend": "blocked_null_competitive_in_step40"}
    policy = summary["comparator_policy"]
    assert policy["required_current_comparators"] == [
        "rotated_flux",
        "spatial_roll_flux",
        "step_roll_flux",
    ]
    assert "Use max-null authority" in policy["null_selection_rule"]
    assert summary["readiness_summary"]["post_K_raw_delta_floor"] > 0.16
    assert summary["readiness_summary"]["rb_term_delta_floor"] > 0.64
    assert summary["readiness_summary"]["ready_for_step42_optional_layer_decision"] is True
    assert "final induced metric aligns with flux" in summary["blocked_language"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 42")


def test_p28_step42_formalizes_l4rb_selected_region_layer_only() -> None:
    summary = _load_json(STEP42_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L4rb_readback_term_direction_selected_region_formalized"
    assert summary["verdict"]["step42_pass"] is True
    assert all(summary["checks"].values())
    layer = summary["formalized_layer"]
    assert layer["layer_key"] == "L4rb_readback_term_direction_selected_region"
    assert layer["tensor_stage"] == "post_K_raw::rb_term"
    assert layer["claim_scope"] == "selected_region_readback_term_direction_only"
    assert summary["not_formalized"]["L4_induced_geometry"] == "kept_unavailable_broad_layer"
    assert summary["not_formalized"]["post_g_postblend"] == "blocked_null_competitive_in_step40"
    emitted = {item["region_id"]: item for item in summary["emitted_regions"]}
    assert set(emitted) == {"east_organelle_pressure_baffle", "east_organelle_moderate_membrane"}
    assert emitted["east_organelle_pressure_baffle"]["seed_pass_count"] == 3
    assert emitted["east_organelle_moderate_membrane"]["seed_pass_count"] == 3
    assert emitted["east_organelle_pressure_baffle"]["real_minus_max_null_delta_floor"] > 0.64
    assert emitted["east_organelle_moderate_membrane"]["real_minus_max_null_delta_floor"] > 0.64
    assert "global_L4_from_selected_region_L4rb" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 43")


def test_p28_l4rb_example_report_validates_and_keeps_broad_l4_unavailable() -> None:
    report = _load_json(L4RB_EXAMPLE_PATH)
    assert validate_p28_flux_curvature_experience_report(report) == []
    assert report["metric_layers"]["L4rb_readback_term_direction_selected_region"]["status"] == "emitted"
    assert report["metric_layers"]["L4_induced_geometry"]["status"] == "unavailable"
    emitted = [
        region
        for region in report["regions"]
        if region.get("l4rb_emission_status") == "emitted"
    ]
    assert len(emitted) == 2
    assert all(region["l4rb_tensor_stage"] == "post_K_raw::rb_term" for region in emitted)
    assert all(region["l4rb_seed_pass_count"] == region["l4rb_seed_count"] == 3 for region in emitted)
    assert all(region["l4rb_real_minus_max_null_delta"] > 0.6 for region in emitted)
    assert all(region["induced_geometry_alignment_mean"] is None for region in report["regions"])
    assert "final_induced_metric_alignment_from_raw_rb_term" in report["blocked_claims"]


def test_p28_step43_closes_current_ladder_with_l4rb_and_defers_expansion() -> None:
    summary = _load_json(STEP43_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "P28_current_flux_curvature_diagnostic_ladder_closed_with_L4rb"
    assert summary["verdict"]["step43_pass"] is True
    assert all(summary["checks"].values())
    working = {item["layer"]: item["status"] for item in summary["working_diagnostic_layers"]}
    assert working == {
        "L0": "reportable",
        "L1d": "reportable",
        "L1r": "optional_reportable_selected_region",
        "L3a": "optional_reportable_targeted_region",
        "L4rb": "optional_reportable_selected_region",
    }
    blocked = {item["layer"]: item["status"] for item in summary["exploratory_or_blocked_layers"]}
    assert blocked["L2-neutral"] == "exploratory_stable_but_non_discriminating"
    assert blocked["L2-indefinite-refined"] == "exploratory_partial_signal"
    assert blocked["L2-semantic"] == "blocked"
    assert blocked["L3b"] == "blocked"
    assert blocked["broad_L4_induced_geometry"] == "blocked"
    assert blocked["post_g_postblend_alignment"] == "blocked"
    assert "broad L2 semantic curvature classes and full induced-geometry L4 remain blocked" in summary["current_ladder_sentence"]
    deferred = {item["followup"]: item["status"] for item in summary["deferred_followups"]}
    assert deferred["L2 narrowing pass"] == "deferred"
    assert deferred["higher-cadence L3a/L3b telemetry"] == "deferred"
    assert deferred["broader L4 validation"] == "deferred"


def test_p28_step44_reopens_l2_as_tensor_refined_candidate_only() -> None:
    summary = _load_json(STEP44_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L2_tensor_refined_selected_region_candidate"
    assert summary["verdict"]["step44_pass"] is True
    assert all(summary["checks"].values())
    assert summary["tensor_l2_refined_gate"]["stage_primary"] == "post_K_raw::rb_term"
    assert summary["tensor_l2_refined_gate"]["neutral_semantics"] == "tensor-shape fractions only; no basin/ridge/saddle names"
    rb = summary["by_stage"]["post_K_raw::rb_term"]
    assert rb["overall"]["pass_count"] == 12
    assert rb["overall"]["n"] == 12
    assert rb["overall"]["anisotropy_delta"]["min"] > 0.02
    assert rb["overall"]["nonflat_fraction_delta"]["min"] > 0.02
    assert rb["overall"]["strength_delta"]["min"] > 0.003
    assert rb["by_alias_id"]["cell_3_stable_withtransit"]["pass_count"] == 6
    assert rb["by_alias_id"]["cell_4_stable_withtransit"]["pass_count"] == 6
    assert rb["by_region_id"]["east_organelle_pressure_baffle"]["pass_count"] == 6
    assert rb["by_region_id"]["east_organelle_moderate_membrane"]["pass_count"] == 6
    assert summary["by_stage"]["post_K_raw"]["overall"]["pass_count"] == 0
    assert summary["by_stage"]["post_g_postblend"]["overall"]["pass_count"] == 0
    assert "semantic_L2_basin_ridge_saddle_classes" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 45")


def test_p28_step45_formalizes_l2t_but_keeps_semantic_l2_blocked() -> None:
    summary = _load_json(STEP45_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "L2t_readback_tensor_shape_selected_region_formalized"
    assert summary["verdict"]["step45_pass"] is True
    assert all(summary["checks"].values())
    layer = summary["formalized_layer"]
    assert layer["layer_key"] == "L2t_readback_tensor_shape_selected_region"
    assert layer["tensor_stage"] == "post_K_raw::rb_term"
    assert layer["claim_scope"] == "selected_region_tensor_shape_only"
    assert summary["not_formalized"]["L2_curvature_classes"] == "kept_unavailable_semantic_classes_blocked"
    assert summary["not_formalized"]["post_g_postblend_L2"] == "blocked_non_promoting"
    assert len(summary["emitted_regions"]) == 4
    assert all(row["seed_region_pass_count"] == row["seed_region_count"] == 3 for row in summary["emitted_regions"])
    assert all(row["anisotropy_delta"] > 0.0 for row in summary["emitted_regions"])
    assert all(row["nonflat_fraction_delta"] > 0.0 for row in summary["emitted_regions"])
    assert all(row["strength_delta"] > 0.0 for row in summary["emitted_regions"])
    assert "semantic_L2_basin_ridge_saddle_classes" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Step 46")


def test_p28_l2t_example_report_validates_and_keeps_l2_unavailable() -> None:
    report = _load_json(L2T_EXAMPLE_PATH)
    assert validate_p28_flux_curvature_experience_report(report) == []
    assert report["metric_layers"]["L2t_readback_tensor_shape_selected_region"]["status"] == "emitted"
    assert report["metric_layers"]["L2_curvature_classes"]["status"] == "unavailable"
    emitted = [
        region
        for region in report["regions"]
        if region.get("l2t_emission_status") == "emitted"
    ]
    assert len(emitted) == 4
    assert all(region["l2t_tensor_stage"] == "post_K_raw::rb_term" for region in emitted)
    assert all(region["l2t_claim_scope"] == "selected_region_tensor_shape_only" for region in emitted)
    assert all(region["l2t_seed_region_pass_count"] == region["l2t_seed_region_count"] == 3 for region in emitted)
    assert all(region["l2t_anisotropy_delta"] > 0.0 for region in emitted)
    assert all(region["l2t_nonflat_fraction_delta"] > 0.0 for region in emitted)
    assert "global_L2_from_selected_tensor_regions" in report["blocked_claims"]


def test_p28_step46_final_closeout_freezes_flux_curvature_ladder() -> None:
    summary = _load_json(STEP46_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "P28_flux_curvature_diagnostic_ladder_final_closeout"
    assert summary["verdict"]["step46_pass"] is True
    assert all(summary["checks"].values())
    working = {item["layer"]: item["status"] for item in summary["working_diagnostic_layers"]}
    assert working == {
        "L0": "reportable",
        "L1d": "reportable",
        "L1r": "optional_reportable_selected_region",
        "L2t": "optional_reportable_selected_region",
        "L3a": "optional_reportable_targeted_region",
        "L4rb": "optional_reportable_selected_region",
    }
    blocked = {item["item"]: item["status"] for item in summary["blocked_or_deferred"]}
    assert blocked["semantic_L2"] == "blocked"
    assert blocked["L3b"] == "blocked"
    assert blocked["broad_L4_induced_geometry"] == "blocked"
    assert blocked["post_g_postblend_alignment"] == "blocked"
    assert "measurable flux-curvature phenomena" in summary["central_result"]
    assert "does not prove subjective experience" in summary["safe_paper_claim"]
    assert "semantic_L2_basin_ridge_saddle_classes" in summary["blocked_claims"]
    assert summary["next_step_decision"]["recommended_step"].startswith("Update Paper 28 narrative")


def test_p28c_step1_freezes_v22_default_off_before_tensor_telemetry() -> None:
    summary = _load_json(P28C_STEP1_FREEZE_PATH)
    assert summary["freeze_verdict"]["status"] == "v22_default_off_freeze_recorded"
    assert summary["freeze_verdict"]["default_off_field_keys_valid"] is True
    assert summary["environment_contract"]["RC_READBACK_OPERATOR_TENSOR_DUMP"] == "absent_or_unset"
    assert summary["pre_edit_tests"]["status"] == "passed"
    assert summary["pre_edit_tests"]["passed_count"] == 41
    assert summary["default_off_smoke"]["status"] == "passed"
    assert summary["field_key_inventory"]["expected_default_off_fields_missing"] == []
    assert summary["field_key_inventory"]["unexpected_operator_tensor_fields_present"] == []
    assert "post_K_raw__T_grad_trace_field" in summary["field_key_inventory"]["field_keys"]
    assert "post_K_raw__K_raw_xx_field" not in summary["field_key_inventory"]["field_keys"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 2")


def test_p28c_step2_tensor_telemetry_contract_locks_l4_provenance() -> None:
    contract = _load_json(P28C_OPERATOR_TENSOR_CONTRACT_PATH)
    summary = _load_json(P28C_STEP2_CONTRACT_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "operator_tensor_telemetry_contract_defined"
    assert summary["contract_status"] == "defined_no_runtime_changes"
    assert contract["opt_in_flag"]["name"] == "RC_READBACK_OPERATOR_TENSOR_DUMP"
    assert contract["opt_in_flag"]["default"] == "0"
    assert contract["tensor_coordinate_convention"] == {
        "basis": "grid_xy",
        "component_order": ["xx", "xy", "yy"],
        "symmetry_assumed": True,
        "tensor_form": "[[xx, xy], [xy, yy]]",
        "units_or_scaling": "runtime_native",
        "downsample_policy": "same_as_field_dump",
        "vector_alignment_basis": "same_grid_xy_as_Jx_Jy_and_gradC_dx_gradC_dy",
    }
    required = contract["field_sets"]["required_for_v1_l4_raw_operator_alignment"]
    assert required == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert contract["tensor_stage_semantics"]["post_K_raw"]["not_equivalent_to"] == [
        "post_K_regularized",
        "post_g_postblend",
    ]
    assert "post_K_raw__T_grad_trace_field" in contract["field_sets"]["trace_only_context_fields_not_sufficient_for_l4"]
    assert contract["l4_availability_rules"]["trace_only"] == "L4_unavailable_trace_only_operator_context"
    assert "L4_from_trace_only_fields" in contract["blocked_claims"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 3")


def test_p28c_steps1_2_audit_allows_step3_only_after_reconstructable_freeze_and_contract() -> None:
    audit = _load_json(P28C_STEPS1_2_AUDIT_PATH)
    assert audit["verdict"]["status"] == "steps1_2_audit_complete_step3_allowed"
    assert audit["verdict"]["all_required_checks_pass"] is True
    assert all(audit["audit_checks"].values())
    assert audit["gate_answers"]["future_reviewer_can_compare_pre_post_default_off_field_dumps"] is True
    assert audit["gate_answers"]["future_l4_analyzer_knows_required_optional_trace_invalidity"] is True
    assert all(row["matches"] for row in audit["runtime_hash_status"].values())
    assert audit["next_step"]["allowed_scope"] == "flag plumbing and metadata only; no tensor payloads yet"


def test_p28c_step3_plumbs_flag_as_metadata_only_without_tensor_payloads() -> None:
    summary = _load_json(P28C_STEP3_FLAG_PLUMBING_PATH)
    assert summary["verdict"]["status"] == "default_off_flag_plumbing_complete_metadata_only"
    assert summary["verdict"]["step3_pass"] is True
    assert summary["default_off_run"]["operator_tensor_dump_enabled"] is False
    assert summary["default_on_run"]["operator_tensor_dump_enabled"] is True
    assert summary["default_off_run"]["operator_tensor_telemetry_contract_id"] == "p28c_operator_tensor_telemetry_contract_v1"
    assert summary["default_on_run"]["operator_tensor_telemetry_contract_id"] == "p28c_operator_tensor_telemetry_contract_v1"
    assert summary["default_off_run"]["operator_tensor_telemetry_contract_version"] == "1.0.0"
    assert summary["default_on_run"]["operator_tensor_telemetry_contract_version"] == "1.0.0"
    assert summary["default_off_run"]["operator_tensor_runtime_script_hash"] == summary["default_off_run"]["sim_script_hash"]
    assert summary["default_on_run"]["operator_tensor_runtime_script_hash"] == summary["default_on_run"]["sim_script_hash"]
    assert summary["comparisons"]["field_keys_unchanged_from_step1"] is True
    assert summary["comparisons"]["no_tensor_payloads_emitted"] is True
    assert summary["default_off_run"]["tensor_field_keys"] == []
    assert summary["default_on_run"]["tensor_field_keys"] == []
    assert summary["next_step"]["recommended_step"].startswith("28C Step 4")


def test_p28c_step4_emits_read_only_tensor_payloads_only_under_flag() -> None:
    summary = _load_json(P28C_STEP4_TENSOR_PAYLOAD_PATH)
    assert summary["verdict"]["status"] == "read_only_tensor_payloads_flag_gated"
    assert summary["verdict"]["step4_pass"] is True
    assert summary["default_off_run"]["operator_tensor_dump_enabled"] is False
    assert summary["default_on_run"]["operator_tensor_dump_enabled"] is True
    assert summary["default_off_run"]["operator_tensor_field_keys"] == []
    assert summary["comparisons"]["default_off_field_keys_match_step1_freeze"] is True
    assert summary["comparisons"]["default_off_emits_no_operator_tensor_fields"] is True
    assert summary["comparisons"]["default_on_required_tensor_fields_present"] is True
    assert summary["comparisons"]["default_on_preferred_tensor_fields_present"] is True
    assert summary["comparisons"]["default_on_missing_preferred_tensor_fields_empty"] is True
    assert summary["comparisons"]["default_on_existing_field_keys_preserved"] is True
    assert summary["comparisons"]["default_on_tensor_spatial_shapes_match_existing_field_dump_shape"] is True
    assert summary["comparisons"]["default_on_post_K_raw_tensor_steps_match_stage"] is True
    assert summary["comparisons"]["default_on_post_g_postblend_tensor_steps_match_stage"] is True
    assert summary["comparisons"]["default_on_tensor_values_finite_dominate"] is True
    assert summary["comparisons"]["default_on_tensor_values_not_all_zero"] is True
    assert summary["comparisons"]["operator_tensor_flag_does_not_create_field_dump_when_field_dump_disabled"] is True
    assert summary["default_on_run"]["required_tensor_fields_present"] == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert "post_g_postblend__g_xx_field" in summary["default_on_run"]["preferred_tensor_fields_present"]
    assert "post_K_raw__rb_term_xy_field" in summary["default_on_run"]["preferred_tensor_fields_present"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 5")


def test_p28c_step4_audit_allows_step5_after_no_payload_leakage() -> None:
    audit = _load_json(P28C_STEP4_AUDIT_PATH)
    assert audit["verdict"]["status"] == "step4_read_only_tensor_payloads_step5_allowed"
    assert audit["verdict"]["all_required_checks_pass"] is True
    assert all(audit["audit_checks"].values())
    assert audit["default_off_operator_tensor_keys"] == []
    assert sorted(audit["default_on_operator_tensor_keys"]) == sorted(audit["expected_tensor_keys"])
    assert audit["gate_answers"]["default_off_field_keys_match_freeze_exactly"] is True
    assert audit["gate_answers"]["default_on_adds_only_expected_tensor_fields"] is True
    assert audit["gate_answers"]["payloads_are_read_only_existing_values"] is True
    assert audit["gate_answers"]["existing_dump_controls_are_preserved"] is True
    assert audit["next_step"]["recommended_step"].startswith("28C Step 5")


def test_p28c_step5_preserves_existing_field_dump_behavior() -> None:
    summary = _load_json(P28C_STEP5_FIELD_DUMP_BEHAVIOR_PATH)
    assert summary["verdict"]["status"] == "field_dump_behavior_preserved"
    assert summary["verdict"]["step5_pass"] is True
    assert all(summary["step5_checks"].values())
    assert summary["default_off_run"]["operator_tensor_field_keys"] == []
    assert summary["default_off_run"]["field_shapes"]["post_gradC__gradC_dx_field"][-2:] == [8, 8]
    assert sorted(set(summary["default_off_run"]["field_steps"]["post_gradC__gradC_dx_field"])) == [2, 4]
    assert summary["default_on_run"]["existing_field_keys"] == summary["default_off_run"]["field_keys"]
    assert sorted(summary["default_on_run"]["operator_tensor_field_keys"]) == sorted(summary["expected_tensor_keys"])
    assert summary["default_on_run"]["field_shapes"]["post_K_raw__K_raw_xx_field"][-2:] == [8, 8]
    assert summary["default_on_run"]["field_steps"]["post_K_raw__K_raw_xx_field"] == [2, 4]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 6")


def test_p28c_step6_locks_contract_tests_and_default_off_scalar_behavior() -> None:
    summary = _load_json(P28C_STEP6_CONTRACT_TEST_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "contract_tests_locked"
    assert summary["verdict"]["step6_pass"] is True
    assert all(summary["checks"].values())
    assert "test_p28c_step4_emits_read_only_tensor_payloads_only_under_flag" in summary["p28c_contract_tests"]
    assert "test_p28c_step5_preserves_existing_field_dump_behavior" in summary["p28c_contract_tests"]
    assert summary["default_off_scalar_before_step4"] == summary["default_off_scalar_after_step4"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 7")


def test_p28c_step7_default_off_regression_passes_after_contract_tests() -> None:
    summary = _load_json(P28C_STEP7_DEFAULT_OFF_REGRESSION_PATH)
    assert summary["verdict"]["status"] == "default_off_regression_passed"
    assert summary["verdict"]["step7_pass"] is True
    assert all(summary["checks"].values())
    assert summary["focused_test_suite"]["status"] == "passed"
    assert summary["focused_test_suite"]["passed_count"] == 49
    assert summary["default_off_smoke"]["operator_tensor_dump_enabled"] is False
    assert summary["default_off_smoke"]["tensor_field_keys"] == []
    assert summary["default_off_smoke"]["operator_tensor_l4_availability_hint"] == "L4_unavailable_operator_tensor_dump_disabled"
    assert summary["scalar_baseline_step3_default_off"] == summary["scalar_current_step7_default_off"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 8")


def test_p28c_step8_default_on_tensor_smoke_is_l4_provenance_ready() -> None:
    summary = _load_json(P28C_STEP8_OPERATOR_TENSOR_SMOKE_PATH)
    assert summary["verdict"]["status"] == "operator_tensor_telemetry_present_for_l4_provenance"
    assert summary["verdict"]["step8_pass"] is True
    assert all(summary["checks"].values())
    smoke = summary["default_on_smoke"]
    assert smoke["operator_tensor_dump_enabled"] is True
    assert smoke["tensor_field_count"] == 15
    assert smoke["required_tensor_fields_present"] == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert smoke["spatial_shape_refs"]["post_K_raw__K_raw_xx_field"] == [16, 16]
    assert smoke["tensor_step_refs"]["post_K_raw__K_raw_xx_field"] == [1, 2, 3, 4]
    assert smoke["tensor_field_stats"]["post_K_raw__K_raw_xx_field"]["finite_fraction"] == 1.0
    assert smoke["tensor_field_stats"]["post_K_raw__K_raw_xx_field"]["nonfinite_count"] == 0
    assert smoke["tensor_field_stats"]["post_K_raw__K_raw_xx_field"]["min"] is not None
    assert smoke["tensor_field_stats"]["post_K_raw__K_raw_xx_field"]["max"] is not None
    assert smoke["tensor_field_stats"]["post_K_raw__K_raw_xx_field"]["mean"] is not None
    assert smoke["operator_tensor_l4_availability_hint"] == "tensor_payloads_present_l4_analyzer_not_yet_enabled"
    assert summary["next_step"]["recommended_step"].startswith("28C Step 9")


def test_p28c_step9_defines_l4_reopen_criteria_without_metric_promotion() -> None:
    summary = _load_json(P28C_STEP9_L4_REOPEN_CRITERIA_PATH)
    assert summary["verdict"]["status"] == "l4_reopen_criteria_defined"
    assert summary["verdict"]["step9_pass"] is True
    assert all(summary["criteria"].values())
    decision = summary["reopen_decision"]
    assert decision["status"] == "p28_l4_reopen_ready_for_analyzer_prototype"
    assert decision["ready_for_28a_l4_analyzer_work"] is True
    assert "emit_L4_metric_without_analyzer_validation" in decision["not_allowed"]
    assert "treat_post_K_raw_as_equivalent_to_post_g_postblend" in decision["not_allowed"]
    assert summary["next_step"]["recommended_step"].startswith("28C Step 10")


def test_p28c_step10_closes_infrastructure_ready_not_l4_promoted() -> None:
    summary = _load_json(P28C_STEP10_CLOSURE_SUMMARY_PATH)
    assert summary["verdict"]["status"] == "operator_tensor_telemetry_ready_for_L4_analysis"
    assert summary["verdict"]["step10_pass"] is True
    assert all(summary["checks"].values())
    assert summary["closure_status"]["status"] == "operator_tensor_telemetry_ready_for_L4_analysis"
    assert summary["final_validation"]["status"] == "passed"
    assert summary["final_validation"]["passed_count"] == 53
    assert "tests/test_v22_normal_form_runtime_wiring.py" in summary["final_validation"]["command"]
    assert "L4 report emission remains unavailable until analyzer validation passes" in summary["closure_status"]["claim_boundary"]
    assert "No experience, agency, spark, collapse, transfer, or semantic event claim is promoted by 28C" in summary["closure_status"]["claim_boundary"]
    telemetry = summary["validated_tensor_telemetry"]
    assert telemetry["required_raw_K_fields"] == [
        "post_K_raw__K_raw_xx_field",
        "post_K_raw__K_raw_xy_field",
        "post_K_raw__K_raw_yy_field",
    ]
    assert telemetry["tensor_field_count"] == 15
    assert telemetry["tensor_form"] == "[[xx, xy], [xy, yy]]"
    assert telemetry["basis"] == "grid_xy"
    assert summary["next_p28_actions"][0] == "build_non_promoting_l4_analyzer_prototype_from_step8_tensor_dump"
