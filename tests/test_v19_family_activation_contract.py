from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_campaign  # noqa: E402


GUARD_MODULE_PATH = ROOT / "experiments" / "scripts" / "p19_guardrails.py"
POLICY_IDS_PATH = ROOT / "experiments" / "scripts" / "manifests" / "p18_policy_ids_v1.json"
THRESHOLDS_PATH = ROOT / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json"


def _load_guardrails_module():
    spec = importlib.util.spec_from_file_location("p19_guardrails", GUARD_MODULE_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module from {GUARD_MODULE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _valid_metrics() -> dict[str, float | str]:
    return {
        "guard_schema_version": "v19_guard_v1",
        "J_guard_scale_mean": 0.95,
        "J_guard_scale_p95": 0.85,
        "J_guard_severity_mean": 0.05,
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


def _threshold_payload() -> dict[str, object]:
    return {
        "v19_bucket_valve": {
            "fallback_invalid_threshold": 0.1,
        },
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
                    "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
                    "J_guard_step_witness_stage": "post_J_guard",
                    "metric_reg_step_witness_stage": "post_closure",
                    "K_reg_step_witness_stage": "post_closure",
                    "v_guard_quantile_method": "nearest_rank_kthvalue",
                    "v_guard_step_witness_stage": "post_v_guard",
                },
            }
        },
    }


def test_resolve_v19_activation_requires_two_signals() -> None:
    guard = _load_guardrails_module()

    inactive = guard.resolve_v19_activation(
        sim_version="v18",
        sim_script="simulations/active/simulation-v18-cuda.py",
        guard_schema_version="",
    )
    assert inactive["active"] is False
    assert inactive["reason_code"] == "not_v19_family"
    assert inactive["signals"]["signal_count"] == 0

    activated = guard.resolve_v19_activation(
        sim_version="",
        sim_script="simulations/active/simulation-v19-cuda.py",
        guard_schema_version=guard.V19_GUARD_SCHEMA_VERSION,
    )
    assert activated["active"] is True
    assert activated["reason_code"] == "v19_activation_confirmed"
    assert activated["signals"]["signal_count"] >= 2

    mismatched = guard.resolve_v19_activation(
        sim_version="v19",
        sim_script="simulations/active/simulation-v18-cuda.py",
        guard_schema_version="",
    )
    assert mismatched["active"] is True
    assert mismatched["reason_code"] == "failed_v19_family_signal_mismatch"
    assert mismatched["signals"]["signal_count"] == 1


def test_campaign_v19_row_validity_marks_single_signal_family_as_invalid() -> None:
    metrics = _valid_metrics()
    metrics.pop("guard_schema_version")
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v18-cuda.py",
        },
        threshold_payload={},
        sim_script_fallback="simulations/active/simulation-v18-cuda.py",
    )
    assert evaluated["active"] is True
    assert evaluated["validity_level"] == "invalid"
    assert evaluated["stop_pipeline"] is True
    assert "failed_v19_family_signal_mismatch" in evaluated["bucket_a_codes"]
    assert evaluated["activation_signals"]["signal_count"] == 1


def test_campaign_v19_row_validity_allows_two_signal_activation() -> None:
    metrics = _valid_metrics()
    metrics["guard_schema_version"] = "v19_guard_v1"
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "abc123",
            "sim_family": "v19",
            "guard_schema_version": "v19_guard_v1",
        },
        threshold_payload=_threshold_payload(),
        sim_script_fallback="simulations/active/simulation-v18-cuda.py",
    )
    assert evaluated["active"] is True
    assert evaluated["validity_level"] == "valid"
    assert evaluated["claim_eligible"] is True
    assert evaluated["activation_signals"]["signal_count"] >= 2


def test_campaign_v19_row_validity_rejects_missing_v19_threshold_contract() -> None:
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_valid_metrics(),
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "abc123",
            "sim_family": "v19",
            "guard_schema_version": "v19_guard_v1",
        },
        threshold_payload={},
        sim_script_fallback="simulations/active/simulation-v18-cuda.py",
    )
    assert evaluated["validity_level"] == "invalid"
    assert evaluated["reason_code"] == "failed_v19_threshold_contract"
    assert evaluated["stop_pipeline"] is True


def test_campaign_v19_row_validity_rejects_missing_calibration_bundle_file() -> None:
    threshold_payload = _threshold_payload()
    threshold_payload["v19_calibration_bundle"] = {
        "bundle_id": "v19_claim_calibration_bundle_missing_for_test",
        "policy_id": "p19_claim_calibration_policy_v1",
    }
    threshold_payload["v19_calibration_policies"] = {
        "p19_claim_calibration_policy_v1": {
            "bundle_id": "v19_claim_calibration_bundle_missing_for_test",
            "bucket_valve": {"fallback_invalid_threshold": 0.1},
            "required_runtime_provenance": {"guard_schema_version": "v19_guard_v1"},
        }
    }
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_valid_metrics(),
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "abc123",
            "sim_family": "v19",
            "guard_schema_version": "v19_guard_v1",
        },
        threshold_payload=threshold_payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids={"v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v1"},
    )
    assert evaluated["validity_level"] == "invalid"
    assert evaluated["reason_code"] == "failed_v19_threshold_contract"


def test_campaign_v19_row_validity_rejects_policy_and_bundle_policy_id_mismatch() -> None:
    threshold_payload = _threshold_payload()
    threshold_payload["v19_calibration_bundle"]["policy_id"] = "p19_claim_calibration_policy_mismatch_v1"
    threshold_payload["v19_calibration_policies"] = {
        "p19_claim_calibration_policy_mismatch_v1": {
            "bundle_id": "v19_claim_calibration_bundle_v1",
            "bucket_valve": {"fallback_invalid_threshold": 0.1},
            "required_runtime_provenance": {"guard_schema_version": "v19_guard_v1"},
        }
    }
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_valid_metrics(),
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "abc123",
            "sim_family": "v19",
            "guard_schema_version": "v19_guard_v1",
        },
        threshold_payload=threshold_payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids={
            "v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_mismatch_v1"
        },
    )
    assert evaluated["validity_level"] == "invalid"
    assert evaluated["reason_code"] == "failed_v19_threshold_contract"


def test_campaign_v19_row_validity_rejects_missing_runtime_identity() -> None:
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=_valid_metrics(),
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
        },
        threshold_payload=_threshold_payload(),
        sim_script_fallback="simulations/active/simulation-v18-cuda.py",
    )
    assert evaluated["validity_level"] == "invalid"
    assert evaluated["reason_code"] == "failed_v19_identity_incomplete"
    assert evaluated["stop_pipeline"] is True


def test_campaign_v19_row_validity_does_not_fail_on_velocity_severity_when_gate_disabled() -> None:
    metrics = _valid_metrics()
    metrics.update(
        {
            "v_guard_active": True,
            "v_guard_scale_mean": 0.10,
            "v_guard_scale_p95": 0.05,
            "v_guard_severity_mean": 0.90,
            "v_guard_severity_p95": 0.95,
            "v_guard_quantile_method": "nearest_rank_kthvalue",
            "v_guard_reference_stat": "p95(|v|)",
            "v_guard_stage": "post_phi_gradient_pre_J_transport",
            "v_guard_step_witness_stage": "post_v_guard",
            "v_guard_radius_floor": 1e-6,
            "v_guard_aggregation_policy_id": "v19_v_guard_agg_v1_step_mean_and_step_p95",
            "v_guard_claim_gate_enabled": False,
        }
    )
    evaluated = run_p18_campaign._evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance={
            "sim_version": "v19",
            "sim_script": "simulations/active/simulation-v19-cuda.py",
            "sim_script_name": "simulation-v19-cuda.py",
            "sim_script_hash": "abc123",
            "sim_family": "v19",
            "guard_schema_version": "v19_guard_v1",
        },
        threshold_payload=_threshold_payload(),
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
    )
    assert evaluated["validity_level"] == "valid"
    assert evaluated["claim_eligible"] is True


def test_claim_lane_resolves_default_policy_v3_bundle_v5_and_enforces_cuda_semantic_pin() -> None:
    runtime_policy_ids = json.loads(POLICY_IDS_PATH.read_text(encoding="utf-8")).get("runtime_policy_ids") or {}
    threshold_payload = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))

    policy_id, bundle_id, policy_entry = run_p18_campaign._resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    assert policy_id == "p19_claim_calibration_policy_v3"
    assert bundle_id == "v19_claim_calibration_bundle_v5"
    assert isinstance(policy_entry, dict) and policy_entry
    assert run_p18_campaign._validate_v19_threshold_contract(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    ) == []

    bundle = run_p18_campaign.load_v19_calibration_bundle(bundle_id=bundle_id)
    assert bundle["policy_id"] == policy_id
    assert bundle["device_class"] == "cuda"
    assert set(bundle.get("calibration_axes") or []) == {"fixed_dx_vary_L", "fixed_L_vary_dx"}
    assert bundle.get("calibration_confidence") == "high"
    assert (bundle.get("schema_versions") or {}).get("guard_schema_version") == "v19_guard_v1"
    assert (bundle.get("schema_versions") or {}).get("v_guard_quantile_method") == "nearest_rank_kthvalue"

    metrics = _valid_metrics()
    metrics.update(
        {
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
            "v_guard_claim_gate_enabled": False,
        }
    )
    runtime_ok = {
        "sim_version": "v19",
        "sim_script": "simulations/active/simulation-v19-cuda.py",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "abc123",
        "sim_family": "v19",
        "guard_schema_version": "v19_guard_v1",
        "sim_device": "cuda",
    }
    evaluated_ok = run_p18_campaign._evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance=runtime_ok,
        threshold_payload=threshold_payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids=runtime_policy_ids,
    )
    assert evaluated_ok["validity_level"] == "valid"
    assert evaluated_ok["calibration_policy_id"] == "p19_claim_calibration_policy_v3"
    assert evaluated_ok["calibration_bundle_id"] == "v19_claim_calibration_bundle_v5"

    runtime_bad = dict(runtime_ok)
    runtime_bad["sim_device"] = "cpu"
    evaluated_bad = run_p18_campaign._evaluate_v19_row_validity(
        metrics=metrics,
        runtime_provenance=runtime_bad,
        threshold_payload=threshold_payload,
        sim_script_fallback="simulations/active/simulation-v19-cuda.py",
        runtime_policy_ids=runtime_policy_ids,
    )
    assert evaluated_bad["validity_level"] == "invalid"
    assert evaluated_bad["reason_code"] == "failed_v19_calibration_semantic_mismatch"


def test_historical_policy_v2_still_resolves_bundle_v3() -> None:
    threshold_payload = json.loads(THRESHOLDS_PATH.read_text(encoding="utf-8"))
    runtime_policy_ids = {"v19_claim_calibration_policy_id_default": "p19_claim_calibration_policy_v2"}
    policy_id, bundle_id, _ = run_p18_campaign._resolve_v19_calibration_policy_entry(
        threshold_payload=threshold_payload,
        runtime_policy_ids=runtime_policy_ids,
    )
    assert policy_id == "p19_claim_calibration_policy_v2"
    assert bundle_id == "v19_claim_calibration_bundle_v3"
