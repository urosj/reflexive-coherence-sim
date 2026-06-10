from __future__ import annotations

import importlib.util
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TIERB_PATH = ROOT / "experiments" / "scripts" / "run_readback_tierB.py"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Failed to load module {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _homeostat_payload(cap: float) -> dict[str, object]:
    return {
        "homeostat_mode": "domain",
        "homeostat_source": "domain_remap_policy",
        "model_class": "homeostat_domain_v1",
        "resolved": {
            "dt_policy": "fixed",
            "dt": 0.005,
            "dt_hash": "abc",
            "homeostat_target": "A_active",
            "homeostat_setpoint_policy": "VALUE",
            "homeostat_setpoint_value": 0.1234567890123,
            "homeostat_gain": 0.002,
            "homeostat_cap": cap,
            "homeostat_ema_gamma": 0.02,
        },
        "thresholds": {
            "saturation_eps": 1e-12,
            "saturation_invalid_threshold": 0.1,
            "domain_cap_hit_invalid_threshold": 0.1,
            "validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
        },
        "semantics_manifest": {
            "homeostat_saturation_invalid_threshold": 0.1,
            "domain_cap_hit_invalid_threshold": 0.1,
            "homeostat_saturation_step_policy_id": "clamp_delta_action_eps1e-12_v1",
            "homeostat_validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
            "low_bandwidth_policy_id": "domain_remap_interval_gate_v1",
            "A_active_policy_id": "A0_postRK2_preRemap_thr0p5_nomorph",
            "homeostat_threshold_manifest": {
                "saturation_eps": 1e-12,
                "saturation_invalid_threshold": 0.1,
                "domain_cap_hit_invalid_threshold": 0.1,
                "validity_precedence_policy_id": "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10",
            },
        },
    }


def test_homeostat_hash_canonicalization_tolerates_tiny_float_jitter() -> None:
    mod = _load_module(TIERB_PATH, "tierb_homeostat_hash_jitter")
    payload_a = _homeostat_payload(cap=0.0500000000000000)
    payload_b = _homeostat_payload(cap=0.0500000000000001)
    assert mod._hash_jsonish(payload_a) == mod._hash_jsonish(payload_b)


def test_homeostat_hash_canonicalization_detects_meaningful_change() -> None:
    mod = _load_module(TIERB_PATH, "tierb_homeostat_hash_delta")
    payload_a = _homeostat_payload(cap=0.05)
    payload_b = _homeostat_payload(cap=0.08)
    assert mod._hash_jsonish(payload_a) != mod._hash_jsonish(payload_b)


def test_homeostat_hash_canonicalization_detects_policy_id_change() -> None:
    mod = _load_module(TIERB_PATH, "tierb_homeostat_hash_policy_change")
    payload_a = _homeostat_payload(cap=0.05)
    payload_b = _homeostat_payload(cap=0.05)
    payload_b["semantics_manifest"]["homeostat_validity_precedence_policy_id"] = (
        "homeostat_validity_precedence_v2_domain_cap_then_saturation_then_h2_pending_sat0p20"
    )
    payload_b["semantics_manifest"]["homeostat_threshold_manifest"]["validity_precedence_policy_id"] = (
        "homeostat_validity_precedence_v2_domain_cap_then_saturation_then_h2_pending_sat0p20"
    )
    assert mod._hash_jsonish(payload_a) != mod._hash_jsonish(payload_b)


def test_homeostat_hash_canonicalization_normalizes_signed_zero() -> None:
    mod = _load_module(TIERB_PATH, "tierb_homeostat_hash_zero")
    payload_pos = {"resolved": {"homeostat_setpoint_value": 0.0}}
    payload_neg = {"resolved": {"homeostat_setpoint_value": -0.0}}
    assert mod._hash_jsonish(payload_pos) == mod._hash_jsonish(payload_neg)
