from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = (
    ROOT
    / "experiments"
    / "scripts"
    / "manifests"
    / "homeostat_candidate_set_iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1.json"
)
RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_v18_homeostat_nightly_smoke.py"
WRAPPER_PATH = ROOT / "experiments" / "scripts" / "run_v18_homeostat_nightly_smoke.sh"


def test_v18_homeostat_candidate_manifest_contract() -> None:
    payload = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assert payload.get("candidate_set_policy_id") == "iter2_cell4_claim_candidates_top5_plus_bestperfrac_v1"

    policy_ids = payload.get("policy_ids")
    assert isinstance(policy_ids, dict)
    assert policy_ids.get("homeostat_validity_precedence_policy_id") == (
        "homeostat_validity_precedence_v1_domain_cap_then_saturation_then_h2_pending_sat0p10"
    )
    assert policy_ids.get("homeostat_saturation_step_policy_id") == "clamp_delta_action_eps1e-12_v1"
    assert policy_ids.get("low_bandwidth_policy_id") == "domain_remap_interval_gate_v1"
    assert policy_ids.get("A_active_policy_id") == "A0_postRK2_preRemap_thr0p5_nomorph"

    thresholds = payload.get("threshold_manifest")
    assert isinstance(thresholds, dict)
    assert thresholds.get("saturation_eps") == 1e-12
    assert thresholds.get("saturation_invalid_threshold") == 0.1
    assert thresholds.get("domain_cap_hit_invalid_threshold") == 0.1

    candidates = payload.get("candidate_set")
    assert isinstance(candidates, list)
    assert len(candidates) == 8
    case_ids = [row.get("case_id") for row in candidates]
    assert len(set(case_ids)) == len(case_ids)
    assert "f0p90_cap0p080_g0p002" in case_ids
    assert "f1p00_cap0p050_g0p020" in case_ids

    default_subset = payload.get("smoke_subset_default_case_ids")
    assert isinstance(default_subset, list)
    assert default_subset
    assert set(default_subset).issubset(set(case_ids))


def test_v18_homeostat_nightly_runner_wiring_contract() -> None:
    text = RUNNER_PATH.read_text(encoding="utf-8")
    assert "run_readback_tierB.py" in text
    assert "run_readback_tierC.py" in text
    assert "verify_readback_audit_packet.py" in text
    assert "homeostat_semantics_manifest_by_branch" in text
    assert "homeostat_semantics_missing_by_branch" in text


def test_v18_homeostat_nightly_wrapper_contract() -> None:
    text = WRAPPER_PATH.read_text(encoding="utf-8")
    assert "run_v18_homeostat_nightly_smoke.py" in text
    assert "MANIFEST_JSON" in text
    assert "RUN_TIERC" in text
