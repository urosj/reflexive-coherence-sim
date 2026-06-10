from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "experiments" / "scripts" / "p19_guardrails.py"


def _load_guardrails_module():
    spec = importlib.util.spec_from_file_location("p19_guardrails", MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module from {MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _valid_metrics() -> dict[str, float | str]:
    return {
        "guard_schema_version": "v19_guard_v1",
        "J_guard_scale_mean": 0.92,
        "J_guard_scale_p95": 0.80,
        "J_guard_severity_mean": 0.08,
        "J_guard_severity_p95": 0.20,
        "J_guard_aggregation_policy_id": "v19_j_guard_agg_v1_step_mean_and_step_p95",
        "J_guard_step_witness_stage": "post_J_guard",
        "metric_reg_severity_mean": 0.02,
        "metric_reg_severity_p95": 0.05,
        "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
        "metric_reg_mode": "relative_spd",
        "metric_reg_step_witness_stage": "post_closure",
        "metric_detg_ref_method": "nearest_rank_quantile_finite_fill0",
        "metric_detg_ref_quantile": 0.5,
        "metric_detg_floor_frac": 1e-3,
        "metric_detg_cap_mult": 1e3,
        "metric_eig_floor_frac": 1e-3,
        "metric_eig_shift_max_frac": 2.0,
        "K_reg_severity_mean": 0.03,
        "K_reg_severity_p95": 0.07,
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


def _valid_velocity_metrics() -> dict[str, float | str]:
    out = _valid_metrics()
    out.update(
        {
            "v_guard_scale_mean": 0.90,
            "v_guard_scale_p95": 0.80,
            "v_guard_severity_mean": 0.10,
            "v_guard_severity_p95": 0.20,
            "v_guard_quantile_method": "nearest_rank_kthvalue",
            "v_guard_reference_stat": "p95(|v|)",
            "v_guard_stage": "post_phi_gradient_pre_J_transport",
            "v_guard_step_witness_stage": "post_v_guard",
            "v_guard_radius_floor": 1e-6,
            "v_guard_aggregation_policy_id": "v19_v_guard_agg_v1_step_mean_and_step_p95",
        }
    )
    return out


def test_v19_guard_schema_smoke_ranges_and_witness_semantics() -> None:
    guard = _load_guardrails_module()
    metrics = _valid_metrics()
    evaluated = guard.evaluate_v19_bucket_valve(
        metrics=metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert evaluated["validity_level"] == "valid"
    assert evaluated["claim_eligible"] is True
    assert evaluated["fallback_triggered"] is False
    assert evaluated["range_errors"] == []

    metrics_with_fallback = dict(metrics)
    metrics_with_fallback["C_emergency_fallback_frac"] = 0.02
    evaluated_fallback = guard.evaluate_v19_bucket_valve(
        metrics=metrics_with_fallback,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert evaluated_fallback["fallback_triggered"] is True
    assert evaluated_fallback["fallback_fraction"] == pytest.approx(0.02)


def test_v19_guard_schema_smoke_invalid_native_range_is_rejected() -> None:
    guard = _load_guardrails_module()
    metrics = _valid_metrics()
    metrics["J_guard_scale_mean"] = 0.0
    evaluated = guard.evaluate_v19_bucket_valve(
        metrics=metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert evaluated["validity_level"] == "invalid"
    assert "guard_schema_range_violation" in evaluated["bucket_a_codes"]


def test_v19_guard_schema_smoke_velocity_provenance_contract() -> None:
    guard = _load_guardrails_module()
    metrics = _valid_velocity_metrics()
    evaluated = guard.evaluate_v19_bucket_valve(
        metrics=metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=True,
        fallback_invalid_threshold=0.1,
    )
    assert evaluated["validity_level"] == "valid"

    missing_prov = _valid_velocity_metrics()
    missing_prov.pop("v_guard_quantile_method")
    case_missing = guard.evaluate_v19_bucket_valve(
        metrics=missing_prov,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=True,
        fallback_invalid_threshold=0.1,
    )
    assert case_missing["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_missing["bucket_a_codes"]


def test_v19_guard_schema_smoke_metric_k_provenance_contract() -> None:
    guard = _load_guardrails_module()
    metrics = _valid_metrics()
    ok = guard.evaluate_v19_bucket_valve(
        metrics=metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert ok["validity_level"] == "valid"

    broken = dict(metrics)
    broken.pop("metric_detg_ref_method")
    case_broken = guard.evaluate_v19_bucket_valve(
        metrics=broken,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_broken["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_broken["bucket_a_codes"]

    missing_homeostat = dict(metrics)
    missing_homeostat.pop("homeostat_sat_severity_policy_id")
    case_homeostat = guard.evaluate_v19_bucket_valve(
        metrics=missing_homeostat,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_homeostat["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_homeostat["bucket_a_codes"]

    missing_identity = dict(metrics)
    missing_identity.pop("I_cap_severity_policy_id")
    case_identity = guard.evaluate_v19_bucket_valve(
        metrics=missing_identity,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_identity["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_identity["bucket_a_codes"]


def test_v19_guard_schema_smoke_rejects_nan_and_scale_severity_inconsistency() -> None:
    guard = _load_guardrails_module()
    nan_metrics = _valid_metrics()
    nan_metrics["J_guard_severity_p95"] = math.nan
    case_nan = guard.evaluate_v19_bucket_valve(
        metrics=nan_metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_nan["validity_level"] == "invalid"
    assert "guard_schema_range_violation" in case_nan["bucket_a_codes"]

    inconsistent_metrics = _valid_metrics()
    inconsistent_metrics["J_guard_severity_mean"] = 0.20
    case_inconsistent = guard.evaluate_v19_bucket_valve(
        metrics=inconsistent_metrics,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_inconsistent["validity_level"] == "invalid"
    assert "guard_schema_consistency_violation" in case_inconsistent["bucket_a_codes"]


def test_v19_guard_schema_smoke_rejects_renamed_keys_and_unbumped_rational_mode() -> None:
    guard = _load_guardrails_module()
    renamed = _valid_metrics()
    renamed["V_guard_severity_mean"] = 0.1
    case_renamed = guard.evaluate_v19_bucket_valve(
        metrics=renamed,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_renamed["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_renamed["bucket_a_codes"]

    rational = _valid_metrics()
    rational["J_guard_mode"] = "rational_saturation_p2"
    case_rational = guard.evaluate_v19_bucket_valve(
        metrics=rational,
        claim_fail_inputs=guard.default_v19_claim_fail_inputs(),
        velocity_guard_active=False,
        fallback_invalid_threshold=0.1,
    )
    assert case_rational["validity_level"] == "invalid"
    assert "guard_schema_contract_violation" in case_rational["bucket_a_codes"]


def test_v19_guard_schema_smoke_allowlist_violation_hard_errors() -> None:
    guard = _load_guardrails_module()
    with pytest.raises(ValueError):
        guard.assert_v19_claim_fail_allowlist(
            claim_fail_inputs=[
                {
                    "metric_key": "J_guard_severity_mean",
                    "source": "inferred_proxy",
                    "warn_only": False,
                }
            ]
        )
    with pytest.raises(ValueError):
        guard.assert_v19_claim_fail_allowlist(
            claim_fail_inputs=[
                {
                    "metric_key": "p2r_tail_over_init",
                    "source": "native",
                    "warn_only": False,
                }
            ]
        )


def test_v19_guard_schema_smoke_calibration_bundle_contract() -> None:
    guard = _load_guardrails_module()
    bundle = guard.load_v19_calibration_bundle()
    errors = guard.validate_v19_calibration_bundle(bundle)
    assert errors == []
    assert bundle["schema_id"] == "v19_calibration_bundle_v1"
    assert bundle["sim_family"] == "v19"
    assert bundle["calibration_envelope_set"]
    assert bundle["calibration_seeds"]
