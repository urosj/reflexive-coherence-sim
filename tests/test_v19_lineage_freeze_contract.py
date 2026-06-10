from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
V18_PATH = ROOT / "simulations" / "active" / "simulation-v18-cuda.py"
V19_PATH = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"
LINEAGE_FREEZE_V4_PATH = ROOT / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v4.json"
LINEAGE_FREEZE_V5_PATH = ROOT / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v5.json"
LINEAGE_FREEZE_V6_PATH = ROOT / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v6.json"
LINEAGE_FREEZE_V7_PATH = ROOT / "experiments" / "policies" / "lineage" / "v19" / "v19_lineage_freeze_v7.json"


def _sha256_file(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            chunk = handle.read(1024 * 1024)
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()


def test_v19_script_declares_lineage_and_guard_contract_constants() -> None:
    text = V19_PATH.read_text(encoding="utf-8")
    for snippet in (
        'SIM_FAMILY = "v19"',
        'SIM_VERSION = "v19"',
        'GUARD_SCHEMA_VERSION = "v19_guard_v1"',
        'PARENT_SIM_FAMILY = "v18"',
        'PARENT_SIM_PATH = Path(__file__).with_name("simulation-v18-cuda.py")',
        'RC_V19_J_GUARD_MODE',
        'V_GUARD_MODE = "adaptive_radial_p95"',
        'V_GUARD_QUANTILE_METHOD = "nearest_rank_kthvalue"',
        'V_GUARD_REFERENCE_STAT = f"p{int(round(V_GUARD_REF_QUANTILE * 100.0))}(|v|)"',
        'V_GUARD_STAGE = "post_phi_gradient_pre_J_transport"',
        'V_GUARD_CLAIM_GATE_ENABLED = False',
        'V_GUARD_AGGREGATION_POLICY_ID = "v19_v_guard_agg_v1_step_mean_and_step_p95"',
        'J_GUARD_AGGREGATION_POLICY_ID = "v19_j_guard_agg_v1_step_mean_and_step_p95"',
        'C_EMERGENCY_FALLBACK_POLICY_ID = "v19_c_emergency_fallback_v1_nonfinite_nan_to_num"',
        'METRIC_REG_POLICY_ID = "v19_metric_reg_relative_spd_v1"',
        'K_REG_POLICY_ID = "v19_k_reg_relative_spd_v1"',
        '"schema_id": "v19_lineage_declaration_v2"',
    ):
        assert snippet in text


def test_v19_lineage_freeze_v7_remains_historical_snapshot() -> None:
    payload = json.loads(LINEAGE_FREEZE_V7_PATH.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v19_lineage_freeze_v7"
    assert payload["sim_family"] == "v19"
    assert payload["parent"]["sim_script_sha256"] == _sha256_file(V18_PATH)
    assert payload["child_runtime"]["sim_script_sha256"] != _sha256_file(V19_PATH)
    assert payload["child_runtime"]["guard_schema_version"] == "v19_guard_v1"
    assert payload["child_runtime"]["j_guard_mode_default"] == "hard_radial"
    assert payload["child_runtime"]["v_guard_mode"] == "adaptive_radial_p95"
    assert payload["child_runtime"]["v_guard_quantile_method"] == "nearest_rank_kthvalue"
    assert payload["child_runtime"]["v_guard_claim_gate_enabled"] is False
    assert payload["child_runtime"]["metric_reg_policy_id"] == "v19_metric_reg_relative_spd_v1"
    assert payload["child_runtime"]["k_reg_policy_id"] == "v19_k_reg_relative_spd_v1"


def test_v19_lineage_freeze_v4_remains_historical_snapshot() -> None:
    payload = json.loads(LINEAGE_FREEZE_V4_PATH.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v19_lineage_freeze_v4"
    assert payload["sim_family"] == "v19"
    assert payload["parent"]["sim_script_sha256"] == _sha256_file(V18_PATH)
    assert payload["child_runtime"]["sim_script_sha256"] != _sha256_file(V19_PATH)


def test_v19_lineage_freeze_v5_remains_historical_snapshot() -> None:
    payload = json.loads(LINEAGE_FREEZE_V5_PATH.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v19_lineage_freeze_v5"
    assert payload["sim_family"] == "v19"
    assert payload["parent"]["sim_script_sha256"] == _sha256_file(V18_PATH)
    assert payload["child_runtime"]["sim_script_sha256"] != _sha256_file(V19_PATH)


def test_v19_lineage_freeze_v6_remains_historical_snapshot() -> None:
    payload = json.loads(LINEAGE_FREEZE_V6_PATH.read_text(encoding="utf-8"))
    assert payload["schema_id"] == "v19_lineage_freeze_v6"
    assert payload["sim_family"] == "v19"
    assert payload["parent"]["sim_script_sha256"] == _sha256_file(V18_PATH)
    assert payload["child_runtime"]["sim_script_sha256"] != _sha256_file(V19_PATH)
