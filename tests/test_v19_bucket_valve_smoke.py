from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments" / "scripts" / "p19_guardrails.py"


def _load_guardrails_module():
    spec = importlib.util.spec_from_file_location("p19_guardrails", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _base_metrics() -> dict[str, float | str]:
    return {
        "guard_schema_version": "v19_guard_v1",
        "J_guard_scale_mean": 0.94,
        "J_guard_scale_p95": 0.85,
        "J_guard_severity_mean": 0.06,
        "J_guard_severity_p95": 0.15,
        "J_guard_aggregation_policy_id": "v19_j_guard_agg_v1_step_mean_and_step_p95",
        "J_guard_step_witness_stage": "post_J_guard",
        "metric_reg_severity_mean": 0.01,
        "metric_reg_severity_p95": 0.02,
        "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
        "metric_reg_mode": "relative_spd",
        "metric_reg_step_witness_stage": "post_closure",
        "metric_detg_ref_method": "nearest_rank_quantile_finite_fill0",
        "metric_detg_ref_quantile": 0.5,
        "metric_detg_floor_frac": 1e-3,
        "metric_detg_cap_mult": 1e3,
        "metric_eig_floor_frac": 1e-3,
        "metric_eig_shift_max_frac": 2.0,
        "K_reg_severity_mean": 0.01,
        "K_reg_severity_p95": 0.02,
        "K_reg_policy_id": "v19_k_reg_relative_spd_v1",
        "K_reg_mode": "relative_spd",
        "K_reg_step_witness_stage": "post_closure",
        "K_rel_eig_floor_frac": 1e-3,
        "K_rel_eig_shift_max_frac": 2.0,
        "K_rel_det_floor_frac": 1e-6,
        "homeostat_sat_severity_mean": 0.0,
        "homeostat_sat_severity_p95": 0.0,
        "domain_scale_cap_severity_mean": 0.0,
        "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
        "homeostat_sat_severity_policy_id": "v19_homeostat_sat_severity_v1_step_saturation_fraction",
        "homeostat_sat_step_witness_stage": "post_closure",
        "domain_scale_cap_severity_policy_id": "v19_domain_scale_cap_severity_v1_step_cap_hit",
        "domain_scale_cap_step_witness_stage": "post_closure",
        "I_cap_severity_mean": 0.0,
        "I_birth_gate_pressure_mean": 0.1,
        "I_cap_fraction": 0.25,
        "I_birth_gate_fraction": 0.9,
        "I_cap_severity_policy_id": "v19_identity_cap_severity_v1_scale_complement",
        "I_birth_gate_pressure_policy_id": "v19_identity_birth_gate_pressure_v1_mass_factor_complement",
        "identity_step_witness_stage": "post_closure",
        "C_emergency_fallback_frac": 0.0,
        "C_emergency_fallback_severity_mean": 0.0,
        "C_emergency_fallback_policy_id": "v19_c_emergency_fallback_v1_nonfinite_nan_to_num",
        "C_emergency_fallback_step_witness_stage": "post_closure",
    }


def test_v19_bucket_valve_smoke_three_case_contract() -> None:
    guard = _load_guardrails_module()

    # 1) missing native telemetry -> invalid + hard stop
    missing_metrics = _base_metrics()
    missing_metrics.pop("J_guard_severity_p95")
    case_invalid = guard.evaluate_v19_bucket_valve(
        metrics=missing_metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_invalid["validity_level"] == "invalid"
    assert case_invalid["claim_eligible"] is False
    assert case_invalid["stop_pipeline"] is True
    assert "failed_missing_guard_telemetry" in case_invalid["bucket_a_codes"]

    # 2) fallback nonzero but below threshold -> warning + continue + claim_eligible=false
    warning_metrics = _base_metrics()
    warning_metrics["C_emergency_fallback_frac"] = 0.02
    warning_metrics["C_emergency_fallback_severity_mean"] = 0.02
    case_warning = guard.evaluate_v19_bucket_valve(
        metrics=warning_metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_warning["validity_level"] == "warning"
    assert case_warning["claim_eligible"] is False
    assert case_warning["stop_pipeline"] is False
    assert case_warning["fallback_triggered"] is True
    assert "fallback_nonzero" in case_warning["bucket_b_codes"]

    metric_warning = _base_metrics()
    metric_warning["metric_reg_fallback_frac"] = 0.01
    case_metric_warning = guard.evaluate_v19_bucket_valve(
        metrics=metric_warning,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_metric_warning["validity_level"] == "warning"
    assert case_metric_warning["claim_eligible"] is False
    assert case_metric_warning["stop_pipeline"] is False
    assert case_metric_warning["metric_fallback_triggered"] is True
    assert "metric_fallback_nonzero" in case_metric_warning["bucket_b_codes"]

    # 3) clean case -> valid + claim_eligible=true
    clean_metrics = _base_metrics()
    case_valid = guard.evaluate_v19_bucket_valve(
        metrics=clean_metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_valid["validity_level"] == "valid"
    assert case_valid["claim_eligible"] is True
    assert case_valid["stop_pipeline"] is False
    assert case_valid["fallback_triggered"] is False
