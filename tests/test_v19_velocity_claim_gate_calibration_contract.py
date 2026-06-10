from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_campaign  # noqa: E402


def _summary_pack() -> dict[str, object]:
    return {
        "morphology_summary": {
            "ratios": {
                "p2r_tail_over_init": 1.0,
                "R_tail_over_init": 1.0,
            }
        }
    }


def _telemetry_rows() -> list[dict[str, object]]:
    return [
        {"stage": "post_core_pre_closure", "step": 1, "dt": 0.01, "p2r_C": 1.0},
        {"stage": "post_core_pre_closure", "step": 2, "dt": 0.01, "p2r_C": 1.0},
    ]


def _run_summary(*, v_guard_claim_gate_enabled: bool) -> dict[str, object]:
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
        "v_guard_mode": "adaptive_radial_p95",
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
        "v_guard_claim_gate_enabled": bool(v_guard_claim_gate_enabled),
        "metric_reg_policy_id": "v19_metric_reg_relative_spd_v1",
        "metric_reg_mode": "relative_spd",
        "metric_reg_step_witness_stage": "post_closure",
        "metric_detg_ref_method": "nearest_rank_quantile_finite_fill0",
        "metric_detg_ref_quantile": 0.5,
        "metric_detg_floor_frac": 1e-3,
        "metric_detg_cap_mult": 1e3,
        "metric_eig_floor_frac": 1e-3,
        "metric_eig_shift_max_frac": 2.0,
        "metric_reg_severity_mean": 0.01,
        "metric_reg_severity_p95": 0.02,
        "K_reg_policy_id": "v19_k_reg_relative_spd_v1",
        "K_reg_mode": "relative_spd",
        "K_reg_step_witness_stage": "post_closure",
        "K_rel_eig_floor_frac": 1e-3,
        "K_rel_eig_shift_max_frac": 2.0,
        "K_rel_det_floor_frac": 1e-6,
        "K_reg_severity_mean": 0.01,
        "K_reg_severity_p95": 0.02,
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
        "fallback_triggered": False,
    }


def test_v19_velocity_guard_is_not_claim_failing_until_enabled() -> None:
    metrics = run_p18_campaign._compute_simulator_metrics(
        row={},
        horizon_steps=100,
        telemetry_rows=_telemetry_rows(),
        summary_pack=_summary_pack(),
        run_summary=_run_summary(v_guard_claim_gate_enabled=False),
    )
    assert metrics["v_guard_active"] is True
    assert metrics["v_guard_claim_gate_enabled"] is False
    assert metrics["v_guard_claim_gate_active"] is False
    assert metrics["readback_guard_pass"] is True
    assert metrics["operator_shift_flag"] is False


def test_v19_velocity_guard_can_become_claim_failing_after_enable() -> None:
    metrics = run_p18_campaign._compute_simulator_metrics(
        row={},
        horizon_steps=100,
        telemetry_rows=_telemetry_rows(),
        summary_pack=_summary_pack(),
        run_summary=_run_summary(v_guard_claim_gate_enabled=True),
    )
    assert metrics["v_guard_active"] is True
    assert metrics["v_guard_claim_gate_enabled"] is True
    assert metrics["v_guard_claim_gate_active"] is True
    assert metrics["readback_guard_pass"] is False
    assert metrics["operator_shift_flag"] is True


def test_v19_threshold_manifest_keeps_velocity_guard_out_of_claim_fail_inputs() -> None:
    payload = json.loads(
        (ROOT / "experiments" / "scripts" / "manifests" / "p18_thresholds_v1.json").read_text(encoding="utf-8")
    )
    cfg = payload.get("v19_bucket_valve") or {}
    claim_fail_inputs = cfg.get("claim_fail_inputs") or []
    disallowed = []
    for item in claim_fail_inputs:
        metric_key = str((item or {}).get("metric_key") or "")
        warn_only = bool((item or {}).get("warn_only", False))
        if metric_key.startswith("v_guard_") and not warn_only:
            disallowed.append(metric_key)
    assert disallowed == []


def test_v19_compute_metrics_forwards_native_gating_provenance_verbatim() -> None:
    summary = _run_summary(v_guard_claim_gate_enabled=False)
    metrics = run_p18_campaign._compute_simulator_metrics(
        row={},
        horizon_steps=100,
        telemetry_rows=_telemetry_rows(),
        summary_pack=_summary_pack(),
        run_summary=summary,
    )
    for key in (
        "J_guard_aggregation_policy_id",
        "J_guard_step_witness_stage",
        "v_guard_aggregation_policy_id",
        "v_guard_quantile_method",
        "v_guard_reference_stat",
        "v_guard_stage",
        "v_guard_step_witness_stage",
        "C_emergency_fallback_policy_id",
        "C_emergency_fallback_step_witness_stage",
        "metric_reg_policy_id",
        "metric_reg_mode",
        "metric_reg_step_witness_stage",
        "K_reg_policy_id",
        "K_reg_mode",
        "K_reg_step_witness_stage",
        "homeostat_sat_severity_policy_id",
        "homeostat_sat_step_witness_stage",
        "domain_scale_cap_severity_policy_id",
        "domain_scale_cap_step_witness_stage",
        "I_cap_severity_policy_id",
        "I_birth_gate_pressure_policy_id",
        "identity_step_witness_stage",
    ):
        assert metrics.get(key) == summary.get(key)
