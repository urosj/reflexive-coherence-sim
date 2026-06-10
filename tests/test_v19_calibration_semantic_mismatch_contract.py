from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_campaign  # noqa: E402


def _threshold_payload() -> dict[str, object]:
    return {
        "baseline_health_policies": {
            "p19_baseline_health_claim_calibrated_v1": {
                "mode": "validity_clean_runtime",
                "require_homeostat_validity": True,
                "validity_value": "valid",
                "saturation_threshold_when_homeostat_off": 0.0,
                "saturation_threshold_when_homeostat_on": 0.1,
                "domain_cap_hit_max": 0.0,
            }
        },
        "v19_bucket_valve": {"fallback_invalid_threshold": 0.1},
        "v19_calibration_bundle": {
            "bundle_id": "v19_claim_calibration_bundle_v1",
            "policy_id": "p19_claim_calibration_policy_v1",
        },
        "v19_calibration_policies": {
            "p19_claim_calibration_policy_v1": {
                "bundle_id": "v19_claim_calibration_bundle_v1",
                "bucket_valve": {
                    "fallback_invalid_threshold": 0.1,
                    "claim_fail_inputs": [
                        {"metric_key": "J_guard_severity_mean", "source": "native", "warn_only": False},
                        {"metric_key": "J_guard_severity_p95", "source": "native", "warn_only": False},
                        {"metric_key": "dt_adv_fallback_fraction", "source": "native", "warn_only": False},
                        {"metric_key": "C_emergency_fallback_frac", "source": "native", "warn_only": False},
                    ],
                },
                "required_runtime_provenance": {
                    "guard_schema_version": "v19_guard_v1",
                    "v_guard_quantile_method": "nearest_rank_kthvalue",
                    "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
                    "J_guard_step_witness_stage": "post_J_guard",
                    "v_guard_step_witness_stage": "post_v_guard",
                    "metric_reg_step_witness_stage": "post_closure",
                    "K_reg_step_witness_stage": "post_closure",
                },
            }
        },
    }


def _runtime_provenance() -> dict[str, object]:
    return {
        "sim_version": "v19",
        "sim_script": "simulations/active/simulation-v19-cuda.py",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "abc123",
        "sim_family": "v19",
        "guard_schema_version": "v19_guard_v1",
    }


def _metrics(*, metric_reg_policy_id: str) -> dict[str, object]:
    return {
        "guard_schema_version": "v19_guard_v1",
        "J_guard_mode": "hard_radial",
        "J_guard_scale_mean": 0.95,
        "J_guard_scale_p95": 0.90,
        "J_guard_severity_mean": 0.05,
        "J_guard_severity_p95": 0.10,
        "J_guard_aggregation_policy_id": "v19_j_guard_agg_v1_step_mean_and_step_p95",
        "J_guard_step_witness_stage": "post_J_guard",
        "v_guard_active": True,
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
        "metric_reg_severity_mean": 0.01,
        "metric_reg_severity_p95": 0.02,
        "metric_reg_policy_id": metric_reg_policy_id,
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
        "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
        "homeostat_sat_severity_policy_id": "v19_homeostat_sat_severity_v1_step_saturation_fraction",
        "homeostat_sat_step_witness_stage": "post_closure",
        "domain_scale_cap_severity_mean": 0.0,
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


def test_v19_claim_lane_invalidates_on_semantic_pin_mismatch() -> None:
    payload = _threshold_payload()
    runtime_policy_ids = {"v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v1"}

    valid = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_metrics(metric_reg_policy_id="v19_metric_reg_relative_spd_v1"),
        runtime_provenance=_runtime_provenance(),
        threshold_payload=payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids=runtime_policy_ids,
    )
    assert valid["validity_level"] == "valid"

    mismatched = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_metrics(metric_reg_policy_id="v19_metric_reg_relative_spd_v2"),
        runtime_provenance=_runtime_provenance(),
        threshold_payload=payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids=runtime_policy_ids,
    )
    assert mismatched["validity_level"] == "invalid"
    assert mismatched["reason_code"] == "failed_v19_calibration_semantic_mismatch"
    assert "failed_v19_calibration_semantic_mismatch" in mismatched["bucket_a_codes"]
    assert mismatched["calibration_policy_id"] == "p19_claim_calibration_policy_v1"
    assert mismatched["calibration_bundle_id"] == "v19_claim_calibration_bundle_v1"
    semantic_mismatches = mismatched.get("semantic_mismatches") or []
    assert isinstance(semantic_mismatches, list)
    assert semantic_mismatches
    metric_pin = [item for item in semantic_mismatches if item.get("key") == "metric_reg_policy_id"]
    assert metric_pin
    assert metric_pin[0]["expected"] == "v19_metric_reg_relative_spd_v1"
    assert metric_pin[0]["observed"] == "v19_metric_reg_relative_spd_v2"


def test_v19_semantic_mismatch_fails_at_baseline_health_gate_stage() -> None:
    baseline_stage_row = {
        "row_id": "baseline-row-1",
        "manifest_hash": "h1",
        "envelope_hash": "e1",
        "analysis_bundle_lineage_id": "a1",
        "runtime_provenance": _runtime_provenance(),
        "metrics": _metrics(metric_reg_policy_id="v19_metric_reg_relative_spd_v2"),
    }
    out = run_p18_campaign._evaluate_baseline_health(
        lock_payload={"envelope": {"sim_script": "simulations/active/simulation-v19-cuda.py"}, "sim_family": "v19"},
        baseline_stage_row=baseline_stage_row,
        manifest_hash="h1",
        envelope_hash="e1",
        analysis_bundle_lineage_id="a1",
        baseline_health_policy_id="p19_baseline_health_claim_calibrated_v1",
        threshold_payload=_threshold_payload(),
        runtime_policy_ids={"v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v1"},
    )
    assert out["status"] == "fail"
    assert out["validity_reason_code"] == "failed_v19_calibration_semantic_mismatch"
    valve = out["v19_bucket_valve"]
    assert valve["reason_code"] == "failed_v19_calibration_semantic_mismatch"
    assert valve["calibration_policy_id"] == "p19_claim_calibration_policy_v1"
    assert valve["calibration_bundle_id"] == "v19_claim_calibration_bundle_v1"
