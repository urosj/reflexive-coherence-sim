from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p28_flux_curvature_experience_report_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p28_flux_curvature_experience_report,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p28" / "p28_flux_curvature_experience_report_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p28_flux_curvature_experience_report_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p28_flux_curvature_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_claim_promotion() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["claim_ceiling"] = "candidate"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("claim_ceiling must be diagnostic" in err for err in errors)


def test_p28_flux_curvature_requires_non_promoting_detector_scope() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["detector_scope"]["non_promoting"] = False
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("detector_scope.non_promoting must be true" in err for err in errors)


def test_p28_flux_curvature_rejects_invalid_flux_source() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["analysis_provenance"]["flux_source"] = "visual_displacement"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("analysis_provenance.flux_source has invalid value" in err for err in errors)


def test_p28_flux_curvature_rejects_raw_tension_fraction_out_of_range() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["tension_fraction"] = 1.5
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("regions[0].tension_fraction must satisfy 0 <= value <= 1" in err for err in errors)


def test_p28_flux_curvature_rejects_persistence_fraction_out_of_range() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["persistence_fraction"] = -0.1
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("regions[0].persistence_fraction must satisfy 0 <= value <= 1" in err for err in errors)


def test_p28_flux_curvature_requires_l0_metrics_when_l0_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["alignment_mean"] = None
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("regions[0].alignment_mean must be numeric when L0 is emitted" in err for err in errors)


def test_p28_flux_curvature_requires_null_mask_result() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["null_mask_results"] = []
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("regions[0].null_mask_results must contain at least 1 item" in err for err in errors)


def test_p28_flux_curvature_rejects_higher_layer_value_when_layer_unavailable() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["principal_curvature_alignment_mean"] = 0.25
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("principal_curvature_alignment_mean must be null when L1 is not emitted" in err for err in errors)


def test_p28_flux_curvature_requires_unavailable_layer_sync() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["analysis_provenance"]["unavailable_layers"].remove("L1")
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("L1 unavailable status must be listed" in err for err in errors)


def test_p28_flux_curvature_rejects_under_resolved_without_resolution_limit() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["resolution_label"] = "under_resolved"
    fixture["regions"][0]["resolution_claim_ceiling"] = "component_exploratory"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("under_resolved regions require resolution_claim_ceiling=resolution_limited" in err for err in errors)


def test_p28_flux_curvature_requires_mandatory_blocked_claims() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["blocked_claims"].remove("formal_spark")
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("blocked_claims must include formal_spark" in err for err in errors)


def test_p28_flux_curvature_accepts_emitted_l1d_layer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L1d_structure_tensor_direction_proxy"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L1d")
    region = fixture["regions"][0]
    region["l1d_tensor_direction_alignment_mean"] = 0.82
    region["l1d_adjacent_scale_stability_mean"] = 0.91
    region["l1d_long_scale_stability_mean"] = 0.88
    region["l1d_anisotropy_confidence_mean"] = 0.44
    region["l1d_real_null_delta"] = None
    region["l1d_added_value_over_l0"] = False
    region["l1d_emission_status"] = "emitted"
    region["l1d_reason_codes"] = []
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_l1d_value_when_layer_unavailable() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["l1d_tensor_direction_alignment_mean"] = 0.5
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l1d_tensor_direction_alignment_mean must be null when L1d is not emitted" in err for err in errors)


def test_p28_flux_curvature_requires_l1d_region_status_when_layer_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L1d_structure_tensor_direction_proxy"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L1d")
    fixture["regions"][0].pop("l1d_emission_status")
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l1d_emission_status is required when L1d is emitted" in err for err in errors)


def test_p28_flux_curvature_accepts_emitted_l1r_selected_region_layer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L1r_true_hessian_direction_geometry_qualified_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L1r")
    region = fixture["regions"][0]
    region["l1r_emission_status"] = "emitted"
    region["l1r_reason_codes"] = []
    region["l1r_geometry_qualification_ref"] = "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
    region["l1r_active_null_replication_ref"] = "experiments/configs/p28_step24_active_null_replication_summary_v1.json"
    region["l1r_target_region_id"] = "east_organelle_pressure_baffle"
    region["l1r_source_stratum"] = "p26h_stage_b_envelope_replicate::cell_3_stable_withtransit"
    region["l1r_envelope"] = "E0_p26g_fixed_baseline"
    region["l1r_real_flux_hessian_alignment"] = 0.81
    region["l1r_active_null_flux_hessian_alignment"] = 0.64
    region["l1r_flux_hessian_delta"] = 0.17
    region["l1r_strict_margin_wins"] = {
        "0.05": 11 / 12,
        "0.10": 8 / 12,
        "0.15": 7 / 12,
        "0.20": 7 / 12,
    }
    region["l1r_claim_scope"] = "selected_region_direction_only"
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_l1r_without_active_null_ref() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L1r_true_hessian_direction_geometry_qualified_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L1r")
    region = fixture["regions"][0]
    region["l1r_emission_status"] = "emitted"
    region["l1r_reason_codes"] = []
    region["l1r_geometry_qualification_ref"] = "experiments/configs/p28_step21_hessian_stable_geometry_search_summary_v1.json"
    region["l1r_active_null_replication_ref"] = None
    region["l1r_target_region_id"] = "east_organelle_pressure_baffle"
    region["l1r_source_stratum"] = "p26h_stage_b_envelope_replicate::cell_3_stable_withtransit"
    region["l1r_envelope"] = "E0_p26g_fixed_baseline"
    region["l1r_real_flux_hessian_alignment"] = 0.81
    region["l1r_active_null_flux_hessian_alignment"] = 0.64
    region["l1r_flux_hessian_delta"] = 0.17
    region["l1r_strict_margin_wins"] = {"0.05": 1.0, "0.10": 1.0, "0.15": 1.0, "0.20": 1.0}
    region["l1r_claim_scope"] = "selected_region_direction_only"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l1r_active_null_replication_ref must be set when region L1r is emitted" in err for err in errors)


def test_p28_flux_curvature_rejects_l1r_value_when_layer_not_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["l1r_flux_hessian_delta"] = 0.17
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l1r metric fields must be null when L1r is not emitted" in err for err in errors)


def test_p28_flux_curvature_accepts_emitted_l2t_selected_region_layer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L2t_readback_tensor_shape_selected_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    region = fixture["regions"][0]
    region["l2t_emission_status"] = "emitted"
    region["l2t_reason_codes"] = []
    region["l2t_step44_ref"] = "experiments/configs/p28_step44_l2_tensor_refinement_summary_v1.json"
    region["l2t_target_source_family"] = "cell_4_stable_withtransit"
    region["l2t_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l2t_target_region_id"] = "east_organelle_pressure_baffle"
    region["l2t_tensor_stage"] = "post_K_raw::rb_term"
    region["l2t_active_null_policy"] = "west_south_same_component_organelle_active_nulls"
    region["l2t_seed_region_count"] = 3
    region["l2t_seed_region_pass_count"] = 3
    region["l2t_real_anisotropy_mean"] = 0.19
    region["l2t_active_null_anisotropy_mean"] = 0.16
    region["l2t_anisotropy_delta"] = 0.03
    region["l2t_real_nonflat_fraction"] = 0.18
    region["l2t_active_null_nonflat_fraction"] = 0.15
    region["l2t_nonflat_fraction_delta"] = 0.03
    region["l2t_real_strength_mean"] = 0.036
    region["l2t_active_null_strength_mean"] = 0.030
    region["l2t_strength_delta"] = 0.006
    region["l2t_real_indefinite_fraction"] = 0.09
    region["l2t_active_null_indefinite_fraction"] = 0.08
    region["l2t_indefinite_fraction_delta"] = 0.01
    region["l2t_claim_scope"] = "selected_region_tensor_shape_only"
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_l2t_wrong_tensor_stage() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L2t_readback_tensor_shape_selected_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    region = fixture["regions"][0]
    region["l2t_emission_status"] = "emitted"
    region["l2t_reason_codes"] = []
    region["l2t_step44_ref"] = "experiments/configs/p28_step44_l2_tensor_refinement_summary_v1.json"
    region["l2t_target_source_family"] = "cell_4_stable_withtransit"
    region["l2t_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l2t_target_region_id"] = "east_organelle_pressure_baffle"
    region["l2t_tensor_stage"] = "post_g_postblend"
    region["l2t_active_null_policy"] = "west_south_same_component_organelle_active_nulls"
    region["l2t_seed_region_count"] = 3
    region["l2t_seed_region_pass_count"] = 3
    region["l2t_real_anisotropy_mean"] = 0.19
    region["l2t_active_null_anisotropy_mean"] = 0.16
    region["l2t_anisotropy_delta"] = 0.03
    region["l2t_real_nonflat_fraction"] = 0.18
    region["l2t_active_null_nonflat_fraction"] = 0.15
    region["l2t_nonflat_fraction_delta"] = 0.03
    region["l2t_real_strength_mean"] = 0.036
    region["l2t_active_null_strength_mean"] = 0.030
    region["l2t_strength_delta"] = 0.006
    region["l2t_claim_scope"] = "selected_region_tensor_shape_only"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l2t_tensor_stage must be post_K_raw::rb_term" in err for err in errors)


def test_p28_flux_curvature_rejects_l2t_value_when_layer_not_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["l2t_anisotropy_delta"] = 0.03
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l2t metric fields must be null when L2t is not emitted" in err for err in errors)


def test_p28_flux_curvature_accepts_emitted_targeted_l3a_layer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L3a_targeted_update_correlation_cell4_E1"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L3a")
    region = fixture["regions"][0]
    region["l3a_emission_status"] = "emitted"
    region["l3a_reason_codes"] = []
    region["l3a_step34_confirmation_ref"] = "experiments/configs/p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json"
    region["l3a_target_source_family"] = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    region["l3a_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l3a_target_region_id"] = "east_organelle_pressure_baffle"
    region["l3a_accepted_scalars"] = [
        "direction_stability",
        "hessian_frobenius",
        "max_abs_eigenvalue",
    ]
    region["l3a_update_windows"] = [1, 2, 3]
    region["l3a_correlation_count"] = 27
    region["l3a_correlation_win_count"] = 27
    region["l3a_mean_corr_delta"] = 0.732
    region["l3a_real_corr_mean"] = 0.492
    region["l3a_active_null_corr_mean"] = -0.240
    region["l3a_claim_scope"] = "targeted_update_correlation_cell4_E1_only"
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_targeted_l3a_outside_cell4_e1_scope() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L3a_targeted_update_correlation_cell4_E1"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    fixture["analysis_provenance"]["unavailable_layers"].remove("L3a")
    region = fixture["regions"][0]
    region["l3a_emission_status"] = "emitted"
    region["l3a_reason_codes"] = []
    region["l3a_step34_confirmation_ref"] = "experiments/configs/p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json"
    region["l3a_target_source_family"] = "p26h_stage_b_envelope_replicate::cell_3_stable_withtransit"
    region["l3a_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l3a_target_region_id"] = "east_organelle_pressure_baffle"
    region["l3a_accepted_scalars"] = ["direction_stability", "hessian_frobenius", "max_abs_eigenvalue"]
    region["l3a_update_windows"] = [1, 2, 3]
    region["l3a_correlation_count"] = 27
    region["l3a_correlation_win_count"] = 27
    region["l3a_mean_corr_delta"] = 0.732
    region["l3a_real_corr_mean"] = 0.492
    region["l3a_active_null_corr_mean"] = -0.240
    region["l3a_claim_scope"] = "targeted_update_correlation_cell4_E1_only"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l3a_target_source_family must be" in err for err in errors)


def test_p28_flux_curvature_rejects_l3a_value_when_layer_not_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["l3a_mean_corr_delta"] = 0.7
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l3a metric fields must be null when L3a is not emitted" in err for err in errors)


def test_p28_flux_curvature_accepts_emitted_targeted_l4rb_layer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L4rb_readback_term_direction_selected_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    region = fixture["regions"][0]
    region["l4rb_emission_status"] = "emitted"
    region["l4rb_reason_codes"] = []
    region["l4rb_step40_rerun_ref"] = "experiments/configs/p28_step40_l4_l3a_target_rerun_summary_v1.json"
    region["l4rb_step41_policy_ref"] = "experiments/configs/p28_step41_l4_comparator_policy_summary_v1.json"
    region["l4rb_target_source_family"] = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    region["l4rb_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l4rb_target_region_id"] = "east_organelle_pressure_baffle"
    region["l4rb_tensor_stage"] = "post_K_raw::rb_term"
    region["l4rb_comparators"] = ["rotated_flux", "spatial_roll_flux", "step_roll_flux"]
    region["l4rb_seed_count"] = 3
    region["l4rb_seed_pass_count"] = 3
    region["l4rb_real_alignment_mean"] = 0.99
    region["l4rb_max_null_alignment_mean"] = 0.29
    region["l4rb_real_minus_max_null_delta"] = 0.70
    region["l4rb_delta_floor"] = 0.64
    region["l4rb_claim_scope"] = "selected_region_readback_term_direction_only"
    assert validate_p28_flux_curvature_experience_report(fixture) == []


def test_p28_flux_curvature_rejects_l4rb_wrong_tensor_stage() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["metric_layers"]["L4rb_readback_term_direction_selected_region"] = {
        "status": "emitted",
        "reason_codes": [],
    }
    region = fixture["regions"][0]
    region["l4rb_emission_status"] = "emitted"
    region["l4rb_reason_codes"] = []
    region["l4rb_step40_rerun_ref"] = "experiments/configs/p28_step40_l4_l3a_target_rerun_summary_v1.json"
    region["l4rb_step41_policy_ref"] = "experiments/configs/p28_step41_l4_comparator_policy_summary_v1.json"
    region["l4rb_target_source_family"] = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
    region["l4rb_target_envelope"] = "E1_p21e_dt_drop_adaptive_homeostat_i3"
    region["l4rb_target_region_id"] = "east_organelle_pressure_baffle"
    region["l4rb_tensor_stage"] = "post_g_postblend"
    region["l4rb_comparators"] = ["rotated_flux", "spatial_roll_flux", "step_roll_flux"]
    region["l4rb_seed_count"] = 3
    region["l4rb_seed_pass_count"] = 3
    region["l4rb_real_alignment_mean"] = 0.99
    region["l4rb_max_null_alignment_mean"] = 0.29
    region["l4rb_real_minus_max_null_delta"] = 0.70
    region["l4rb_delta_floor"] = 0.64
    region["l4rb_claim_scope"] = "selected_region_readback_term_direction_only"
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l4rb_tensor_stage must be post_K_raw::rb_term" in err for err in errors)


def test_p28_flux_curvature_rejects_l4rb_value_when_layer_not_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["regions"][0]["l4rb_real_minus_max_null_delta"] = 0.70
    errors = validate_p28_flux_curvature_experience_report(fixture)
    assert any("l4rb metric fields must be null when L4rb is not emitted" in err for err in errors)
