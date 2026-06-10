#!/usr/bin/env python3
"""Paper-19 guardrail helpers shared by campaign phases.

This module is intentionally small and explicit so validity semantics stay
single-source across 1C, 2A, and 2D.
"""

from __future__ import annotations

import math
import hashlib
import json
from pathlib import Path
from typing import Any, Mapping, Sequence


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path}: expected top-level object")
    return payload


def _sha256_json(payload: Any) -> str:
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n", encoding="utf-8")

ROOT = Path(__file__).resolve().parents[2]
V19_GOLDEN_CALIBRATION_DIR = ROOT / "experiments" / "policies" / "calibration" / "v19" / "golden"
V19_GOLDEN_CALIBRATION_BUNDLE_ID = "v19_claim_calibration_bundle_v1"
V19_GOLDEN_CALIBRATION_SCHEMA_ID = "v19_calibration_bundle_v1"
V19_GUARD_SCHEMA_VERSION = "v19_guard_v1"

V19_REQUIRED_NATIVE_GUARD_METRICS = (
    "guard_schema_version",
    "J_guard_scale_mean",
    "J_guard_scale_p95",
    "J_guard_severity_mean",
    "J_guard_severity_p95",
    "metric_reg_severity_mean",
    "metric_reg_severity_p95",
    "K_reg_severity_mean",
    "K_reg_severity_p95",
    "homeostat_sat_severity_mean",
    "homeostat_sat_severity_p95",
    "domain_scale_cap_severity_mean",
    "I_cap_severity_mean",
    "I_birth_gate_pressure_mean",
    "C_emergency_fallback_frac",
    "C_emergency_fallback_severity_mean",
)

V19_OPTIONAL_VELOCITY_GUARD_METRICS = (
    "v_guard_scale_mean",
    "v_guard_scale_p95",
    "v_guard_severity_mean",
    "v_guard_severity_p95",
)
V19_VELOCITY_GUARD_PROVENANCE_KEYS = (
    "v_guard_aggregation_policy_id",
    "v_guard_quantile_method",
    "v_guard_reference_stat",
    "v_guard_stage",
    "v_guard_step_witness_stage",
    "v_guard_radius_floor",
)
V19_J_GUARD_PROVENANCE_KEYS = (
    "J_guard_aggregation_policy_id",
    "J_guard_step_witness_stage",
)
V19_C_FALLBACK_PROVENANCE_KEYS = (
    "C_emergency_fallback_policy_id",
    "C_emergency_fallback_step_witness_stage",
)
V19_METRIC_REG_PROVENANCE_KEYS = (
    "metric_reg_policy_id",
    "metric_reg_mode",
    "metric_reg_step_witness_stage",
    "metric_detg_ref_method",
    "metric_detg_ref_quantile",
    "metric_detg_floor_frac",
    "metric_detg_cap_mult",
    "metric_eig_floor_frac",
    "metric_eig_shift_max_frac",
)
V19_K_REG_PROVENANCE_KEYS = (
    "K_reg_policy_id",
    "K_reg_mode",
    "K_reg_step_witness_stage",
    "K_rel_eig_floor_frac",
    "K_rel_eig_shift_max_frac",
    "K_rel_det_floor_frac",
)
V19_HOMEOSTAT_SEVERITY_PROVENANCE_KEYS = (
    "homeostat_saturation_step_policy_id",
    "homeostat_sat_severity_policy_id",
    "homeostat_sat_step_witness_stage",
    "domain_scale_cap_severity_policy_id",
    "domain_scale_cap_step_witness_stage",
)
V19_IDENTITY_SEVERITY_PROVENANCE_KEYS = (
    "I_cap_fraction",
    "I_birth_gate_fraction",
    "I_cap_severity_policy_id",
    "I_birth_gate_pressure_policy_id",
    "identity_step_witness_stage",
)
V19_ALLOWED_V_GUARD_QUANTILE_METHODS = frozenset({"nearest_rank_kthvalue"})
V19_GUARD_SCALE_SEVERITY_KEYS = (
    "J_guard_scale_mean",
    "J_guard_scale_p95",
    "J_guard_severity_mean",
    "J_guard_severity_p95",
    "v_guard_scale_mean",
    "v_guard_scale_p95",
    "v_guard_severity_mean",
    "v_guard_severity_p95",
    "C_emergency_fallback_severity_mean",
)
V19_GUARD_NUMERIC_KEYS = (
    "J_guard_scale_mean",
    "J_guard_scale_p95",
    "J_guard_severity_mean",
    "J_guard_severity_p95",
    "C_emergency_fallback_frac",
    "C_emergency_fallback_severity_mean",
    "metric_reg_severity_mean",
    "metric_reg_severity_p95",
    "K_reg_severity_mean",
    "K_reg_severity_p95",
    "homeostat_sat_severity_mean",
    "homeostat_sat_severity_p95",
    "domain_scale_cap_severity_mean",
    "I_cap_severity_mean",
    "I_birth_gate_pressure_mean",
    "v_guard_scale_mean",
    "v_guard_scale_p95",
    "v_guard_severity_mean",
    "v_guard_severity_p95",
)
V19_GUARD_UNIT_INTERVAL_KEYS = (
    "C_emergency_fallback_frac",
    "C_emergency_fallback_severity_mean",
    "metric_reg_severity_mean",
    "metric_reg_severity_p95",
    "metric_reg_fallback_frac",
    "K_reg_severity_mean",
    "K_reg_severity_p95",
    "homeostat_sat_severity_mean",
    "homeostat_sat_severity_p95",
    "domain_scale_cap_severity_mean",
    "I_cap_severity_mean",
    "I_birth_gate_pressure_mean",
)
V19_GUARD_ALIAS_KEYS = {
    "V_guard_scale_mean": "v_guard_scale_mean",
    "V_guard_scale_p95": "v_guard_scale_p95",
    "V_guard_severity_mean": "v_guard_severity_mean",
    "V_guard_severity_p95": "v_guard_severity_p95",
}
V19_GUARD_ALLOWED_J_MODES_BY_SCHEMA = {
    V19_GUARD_SCHEMA_VERSION: frozenset({"hard_radial"}),
}
V19_SCALE_SEVERITY_CONSISTENCY_TOL = 1e-6

# Authoritative allowlist for claim-fail inputs in v19.
V19_CLAIM_FAIL_METRIC_ALLOWLIST = frozenset(
    {
        "J_guard_severity_mean",
        "J_guard_severity_p95",
        "v_guard_severity_mean",
        "v_guard_severity_p95",
        "C_emergency_fallback_frac",
        "C_emergency_fallback_severity_mean",
        "dt_adv_fallback_fraction",
        "metric_reg_severity_mean",
        "metric_reg_severity_p95",
        "K_reg_severity_mean",
        "K_reg_severity_p95",
        "homeostat_sat_severity_mean",
        "homeostat_sat_severity_p95",
        "I_cap_severity_mean",
        "I_birth_gate_pressure_mean",
    }
)


def _as_finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    out = float(value)
    if not math.isfinite(out):
        return None
    return out


def is_v19_family(*, sim_version: Any = None, sim_script: Any = None) -> bool:
    sim_version_s = str(sim_version or "").strip().lower()
    if sim_version_s.startswith("v19"):
        return True
    script_name = Path(str(sim_script or "")).name.lower()
    return script_name.startswith("simulation-v19")


def resolve_v19_activation(
    *,
    sim_version: Any = None,
    sim_script: Any = None,
    guard_schema_version: Any = None,
) -> dict[str, Any]:
    sim_version_s = str(sim_version or "").strip().lower()
    script_name = Path(str(sim_script or "")).name.lower()
    schema_version_s = str(guard_schema_version or "").strip().lower()
    version_signal = bool(sim_version_s.startswith("v19"))
    script_signal = bool(script_name.startswith("simulation-v19"))
    schema_signal = bool(schema_version_s == V19_GUARD_SCHEMA_VERSION)
    signal_count = int(version_signal) + int(script_signal) + int(schema_signal)

    if signal_count == 0:
        return {
            "active": False,
            "reason_code": "not_v19_family",
            "signals": {
                "sim_version_v19": version_signal,
                "sim_script_v19": script_signal,
                "guard_schema_v19": schema_signal,
                "signal_count": signal_count,
            },
        }
    if signal_count >= 2:
        return {
            "active": True,
            "reason_code": "v19_activation_confirmed",
            "signals": {
                "sim_version_v19": version_signal,
                "sim_script_v19": script_signal,
                "guard_schema_v19": schema_signal,
                "signal_count": signal_count,
            },
        }
    return {
        "active": True,
        "reason_code": "failed_v19_family_signal_mismatch",
        "signals": {
            "sim_version_v19": version_signal,
            "sim_script_v19": script_signal,
            "guard_schema_v19": schema_signal,
            "signal_count": signal_count,
        },
    }


def collect_missing_v19_guard_metrics(
    *,
    metrics: Mapping[str, Any],
    velocity_guard_active: bool,
) -> list[str]:
    required = list(V19_REQUIRED_NATIVE_GUARD_METRICS)
    if velocity_guard_active:
        required.extend(V19_OPTIONAL_VELOCITY_GUARD_METRICS)
    return [key for key in required if key not in metrics]


def _active_scale_severity_keys(*, velocity_guard_active: bool) -> tuple[str, ...]:
    keys = [
        "J_guard_scale_mean",
        "J_guard_scale_p95",
        "J_guard_severity_mean",
        "J_guard_severity_p95",
    ]
    if velocity_guard_active:
        keys.extend(
            [
                "v_guard_scale_mean",
                "v_guard_scale_p95",
                "v_guard_severity_mean",
                "v_guard_severity_p95",
            ]
        )
    return tuple(keys)


def guard_schema_required_keys(*, velocity_guard_active: bool) -> tuple[str, ...]:
    required = list(V19_REQUIRED_NATIVE_GUARD_METRICS)
    if velocity_guard_active:
        required.extend(V19_OPTIONAL_VELOCITY_GUARD_METRICS)
    return tuple(required)


def validate_v19_guard_schema_contract(
    *,
    metrics: Mapping[str, Any],
    velocity_guard_active: bool,
) -> list[str]:
    errors: list[str] = []
    schema_version = str(metrics.get("guard_schema_version") or "")
    if schema_version != V19_GUARD_SCHEMA_VERSION:
        errors.append(
            f"guard_schema_version must be {V19_GUARD_SCHEMA_VERSION!r}, observed={schema_version!r}"
        )
    for alias_key, canonical_key in V19_GUARD_ALIAS_KEYS.items():
        if alias_key in metrics:
            errors.append(
                f"{alias_key} is not canonical for v19 guard schema; use {canonical_key}"
            )

    missing = collect_missing_v19_guard_metrics(
        metrics=metrics,
        velocity_guard_active=velocity_guard_active,
    )
    for key in missing:
        errors.append(f"missing required guard metric: {key}")

    if velocity_guard_active:
        for key in V19_VELOCITY_GUARD_PROVENANCE_KEYS:
            if key not in metrics:
                errors.append(f"missing velocity guard provenance field: {key}")
        method = str(metrics.get("v_guard_quantile_method") or "")
        if method and method not in V19_ALLOWED_V_GUARD_QUANTILE_METHODS:
            errors.append(
                f"v_guard_quantile_method={method!r} is not allowed; allowed={sorted(V19_ALLOWED_V_GUARD_QUANTILE_METHODS)}"
            )

    for key in V19_GUARD_NUMERIC_KEYS:
        if key not in metrics:
            continue
        if _as_finite_float(metrics.get(key)) is None:
            errors.append(f"{key}: expected finite numeric value")
    if "v_guard_radius_floor" in metrics and _as_finite_float(metrics.get("v_guard_radius_floor")) is None:
        errors.append("v_guard_radius_floor: expected finite numeric value")
    for key in V19_J_GUARD_PROVENANCE_KEYS:
        if key not in metrics:
            errors.append(f"missing J guard provenance field: {key}")
    for key in V19_C_FALLBACK_PROVENANCE_KEYS:
        if key not in metrics:
            errors.append(f"missing C fallback provenance field: {key}")
    if "metric_reg_severity_mean" in metrics:
        for key in V19_METRIC_REG_PROVENANCE_KEYS:
            if key not in metrics:
                errors.append(f"missing metric regularizer provenance field: {key}")
    if "K_reg_severity_mean" in metrics:
        for key in V19_K_REG_PROVENANCE_KEYS:
            if key not in metrics:
                errors.append(f"missing K regularizer provenance field: {key}")
    if "homeostat_sat_severity_mean" in metrics:
        for key in V19_HOMEOSTAT_SEVERITY_PROVENANCE_KEYS:
            if key not in metrics:
                errors.append(f"missing homeostat severity provenance field: {key}")
    if ("I_cap_severity_mean" in metrics) or ("I_birth_gate_pressure_mean" in metrics):
        for key in V19_IDENTITY_SEVERITY_PROVENANCE_KEYS:
            if key not in metrics:
                errors.append(f"missing identity severity provenance field: {key}")

    j_guard_mode = str(metrics.get("J_guard_mode") or "").strip().lower()
    if j_guard_mode:
        allowed_modes = V19_GUARD_ALLOWED_J_MODES_BY_SCHEMA.get(schema_version, frozenset())
        if j_guard_mode not in allowed_modes:
            errors.append(
                (
                    f"J_guard_mode={j_guard_mode!r} is incompatible with guard_schema_version={schema_version!r}; "
                    f"allowed={sorted(allowed_modes)}"
                )
            )
    return errors


def validate_v19_scale_severity_ranges(
    *,
    metrics: Mapping[str, Any],
    velocity_guard_active: bool,
) -> list[str]:
    errors: list[str] = []
    for key in _active_scale_severity_keys(velocity_guard_active=velocity_guard_active):
        if key not in metrics:
            continue
        raw = metrics.get(key)
        value = _as_finite_float(raw)
        if "_scale_" in key:
            if value is None or not (0.0 < value <= 1.0):
                errors.append(f"{key}: expected range (0,1], observed={raw!r}")
        if "_severity_" in key:
            if value is None or not (0.0 <= value < 1.0):
                errors.append(f"{key}: expected range [0,1), observed={raw!r}")
    for key in V19_GUARD_UNIT_INTERVAL_KEYS:
        if key not in metrics:
            continue
        raw = metrics.get(key)
        value = _as_finite_float(raw)
        if value is None or not (0.0 <= value <= 1.0):
            errors.append(f"{key}: expected range [0,1], observed={raw!r}")
    return errors


def validate_v19_scale_severity_consistency(
    *,
    metrics: Mapping[str, Any],
    velocity_guard_active: bool,
) -> list[str]:
    errors: list[str] = []
    for key in _active_scale_severity_keys(velocity_guard_active=velocity_guard_active):
        if "_scale_" not in key or key not in metrics:
            continue
        raw_scale = metrics.get(key)
        severity_key = key.replace("_scale_", "_severity_")
        if severity_key not in metrics:
            continue
        scale_value = _as_finite_float(raw_scale)
        severity_value = _as_finite_float(metrics.get(severity_key))
        if scale_value is None or severity_value is None:
            continue
        expected_severity = 1.0 - scale_value
        if abs(expected_severity - severity_value) > V19_SCALE_SEVERITY_CONSISTENCY_TOL:
            errors.append(
                (
                    f"{severity_key}: expected ~= (1-{key}) within tol={V19_SCALE_SEVERITY_CONSISTENCY_TOL:g}, "
                    f"observed={severity_value!r}, expected={expected_severity!r}"
                )
            )
    return errors


def validate_v19_claim_fail_allowlist(
    *,
    claim_fail_inputs: Sequence[Mapping[str, Any]],
) -> list[str]:
    errors: list[str] = []
    for idx, raw_spec in enumerate(claim_fail_inputs):
        metric_key = str(raw_spec.get("metric_key") or "").strip()
        source = str(raw_spec.get("source") or "native").strip().lower()
        warn_only = bool(raw_spec.get("warn_only", False))
        if not metric_key:
            errors.append(f"claim_fail_inputs[{idx}]: metric_key must be non-empty")
            continue
        if source == "inferred_proxy":
            errors.append(
                f"claim_fail_inputs[{idx}] metric={metric_key}: source=inferred_proxy is disallowed"
            )
            continue
        if metric_key.startswith("p2r_") and not warn_only:
            errors.append(
                f"claim_fail_inputs[{idx}] metric={metric_key}: p2r_* cannot fail claims unless warn_only=true"
            )
            continue
        if metric_key not in V19_CLAIM_FAIL_METRIC_ALLOWLIST and not warn_only:
            errors.append(
                f"claim_fail_inputs[{idx}] metric={metric_key}: metric is not in v19 claim-fail allowlist"
            )
    return errors


def assert_v19_claim_fail_allowlist(*, claim_fail_inputs: Sequence[Mapping[str, Any]]) -> None:
    errors = validate_v19_claim_fail_allowlist(claim_fail_inputs=claim_fail_inputs)
    if errors:
        raise ValueError("; ".join(errors))


def map_v19_validity_level(
    *,
    bucket_a_codes: Sequence[str],
    bucket_b_codes: Sequence[str],
) -> dict[str, Any]:
    if bucket_a_codes:
        return {
            "validity_level": "invalid",
            "reason_code": str(bucket_a_codes[0]),
            "claim_eligible": False,
            "stop_pipeline": True,
        }
    if bucket_b_codes:
        return {
            "validity_level": "warning",
            "reason_code": str(bucket_b_codes[0]),
            "claim_eligible": False,
            "stop_pipeline": False,
        }
    return {
        "validity_level": "valid",
        "reason_code": "pass",
        "claim_eligible": True,
        "stop_pipeline": False,
    }


def evaluate_v19_bucket_valve(
    *,
    metrics: Mapping[str, Any],
    claim_fail_inputs: Sequence[Mapping[str, Any]],
    velocity_guard_active: bool,
    fallback_invalid_threshold: float,
) -> dict[str, Any]:
    bucket_a: list[str] = []
    bucket_b: list[str] = []

    schema_contract_errors = validate_v19_guard_schema_contract(
        metrics=metrics,
        velocity_guard_active=velocity_guard_active,
    )
    if schema_contract_errors:
        bucket_a.append("guard_schema_contract_violation")

    allowlist_errors = validate_v19_claim_fail_allowlist(claim_fail_inputs=claim_fail_inputs)
    if allowlist_errors:
        bucket_a.append("claim_fail_allowlist_violation")

    missing_metrics = collect_missing_v19_guard_metrics(
        metrics=metrics,
        velocity_guard_active=velocity_guard_active,
    )
    if missing_metrics:
        bucket_a.append("failed_missing_guard_telemetry")

    range_errors = validate_v19_scale_severity_ranges(
        metrics=metrics,
        velocity_guard_active=velocity_guard_active,
    )
    if range_errors:
        bucket_a.append("guard_schema_range_violation")
    consistency_errors = validate_v19_scale_severity_consistency(
        metrics=metrics,
        velocity_guard_active=velocity_guard_active,
    )
    if consistency_errors:
        bucket_a.append("guard_schema_consistency_violation")

    fallback_frac = _as_finite_float(metrics.get("C_emergency_fallback_frac"))
    fallback_frac = 0.0 if fallback_frac is None else fallback_frac
    metric_fallback_frac = _as_finite_float(metrics.get("metric_reg_fallback_frac"))
    metric_fallback_frac = 0.0 if metric_fallback_frac is None else metric_fallback_frac
    metric_fallback_triggered = metric_fallback_frac > 0.0
    fallback_triggered = (fallback_frac > 0.0) or metric_fallback_triggered
    if fallback_triggered:
        if fallback_frac > max(0.0, float(fallback_invalid_threshold)):
            bucket_a.append("fallback_over_invalid_threshold")
        elif fallback_frac > 0.0:
            bucket_b.append("fallback_nonzero")
    if metric_fallback_triggered:
        bucket_b.append("metric_fallback_nonzero")

    mapped = map_v19_validity_level(bucket_a_codes=bucket_a, bucket_b_codes=bucket_b)
    return {
        **mapped,
        "bucket_a_codes": bucket_a,
        "bucket_b_codes": bucket_b,
        "missing_metrics": missing_metrics,
        "schema_contract_errors": schema_contract_errors,
        "range_errors": range_errors,
        "consistency_errors": consistency_errors,
        "allowlist_errors": allowlist_errors,
        "fallback_triggered": fallback_triggered,
        "fallback_fraction": fallback_frac,
        "metric_fallback_triggered": metric_fallback_triggered,
        "metric_fallback_fraction": metric_fallback_frac,
        "fallback_invalid_threshold": float(fallback_invalid_threshold),
        "guard_schema_version": str(metrics.get("guard_schema_version") or ""),
        "guard_required_keys": list(guard_schema_required_keys(velocity_guard_active=velocity_guard_active)),
    }


def default_v19_claim_fail_inputs() -> list[dict[str, Any]]:
    return [
        {"metric_key": "J_guard_severity_mean", "source": "native", "warn_only": False},
        {"metric_key": "J_guard_severity_p95", "source": "native", "warn_only": False},
        {"metric_key": "dt_adv_fallback_fraction", "source": "native", "warn_only": False},
        {"metric_key": "C_emergency_fallback_frac", "source": "native", "warn_only": False},
    ]


def _canonical_v19_calibration_path(bundle_id: str = V19_GOLDEN_CALIBRATION_BUNDLE_ID) -> Path:
    return V19_GOLDEN_CALIBRATION_DIR / f"{bundle_id}.json"


def build_v19_calibration_bundle(
    *,
    policy_id: str,
    envelope_set: Sequence[Mapping[str, Any]],
    calibration_seeds: Sequence[int],
    robust_stat_method: Mapping[str, Any],
    resolved_thresholds: Mapping[str, Any],
    source_hashes: Mapping[str, Any],
    generated_at: str,
    bundle_id: str = V19_GOLDEN_CALIBRATION_BUNDLE_ID,
) -> dict[str, Any]:
    return {
        "schema_id": V19_GOLDEN_CALIBRATION_SCHEMA_ID,
        "sim_family": "v19",
        "bundle_id": str(bundle_id),
        "policy_id": str(policy_id),
        "generated_at": str(generated_at),
        "calibration_envelope_set": list(envelope_set),
        "calibration_seeds": [int(seed) for seed in calibration_seeds],
        "robust_stat_method": dict(robust_stat_method),
        "resolved_thresholds": dict(resolved_thresholds),
        "source_hashes": dict(source_hashes),
        "policy_ids": {
            "claim_policy_id": str(policy_id),
        },
    }


def validate_v19_calibration_bundle(bundle: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if str(bundle.get("schema_id") or "") != V19_GOLDEN_CALIBRATION_SCHEMA_ID:
        errors.append("schema_id mismatch")
    if str(bundle.get("sim_family") or "") != "v19":
        errors.append("sim_family must be v19")
    if not str(bundle.get("bundle_id") or ""):
        errors.append("bundle_id missing")
    if not str(bundle.get("policy_id") or ""):
        errors.append("policy_id missing")
    if not str(bundle.get("generated_at") or ""):
        errors.append("generated_at missing")
    if not isinstance(bundle.get("calibration_envelope_set"), list) or not bundle.get("calibration_envelope_set"):
        errors.append("calibration_envelope_set must be a non-empty list")
    if not isinstance(bundle.get("calibration_seeds"), list) or not bundle.get("calibration_seeds"):
        errors.append("calibration_seeds must be a non-empty list")
    if not isinstance(bundle.get("robust_stat_method"), dict) or not bundle.get("robust_stat_method"):
        errors.append("robust_stat_method must be a non-empty object")
    if not isinstance(bundle.get("resolved_thresholds"), dict) or not bundle.get("resolved_thresholds"):
        errors.append("resolved_thresholds must be a non-empty object")
    if not isinstance(bundle.get("source_hashes"), dict) or not bundle.get("source_hashes"):
        errors.append("source_hashes must be a non-empty object")
    if not isinstance(bundle.get("policy_ids"), dict) or not bundle.get("policy_ids"):
        errors.append("policy_ids must be a non-empty object")
    return errors


def write_v19_calibration_bundle(*, bundle: Mapping[str, Any], bundle_id: str = V19_GOLDEN_CALIBRATION_BUNDLE_ID) -> Path:
    errors = validate_v19_calibration_bundle(bundle)
    if errors:
        raise ValueError("Invalid v19 calibration bundle: " + "; ".join(errors))
    out_path = _canonical_v19_calibration_path(bundle_id=bundle_id)
    _write_json(out_path, dict(bundle))
    return out_path


def load_v19_calibration_bundle(bundle_id: str = V19_GOLDEN_CALIBRATION_BUNDLE_ID) -> dict[str, Any]:
    path = _canonical_v19_calibration_path(bundle_id=bundle_id)
    payload = _load_json(path)
    errors = validate_v19_calibration_bundle(payload)
    if errors:
        raise ValueError("Invalid v19 calibration bundle on disk: " + "; ".join(errors))
    return payload


def calibration_bundle_hash(bundle: Mapping[str, Any]) -> str:
    return _sha256_json(bundle)
