from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_nightly_smoke  # noqa: E402


def _base_digest(*, sim_family: str) -> dict[str, object]:
    return {
        "schema_id": "p18_nightly_digest_v1",
        "normalization_policy_id": "p18_report_normalization_v1",
        "sim_family": sim_family,
        "run_mode": "claim",
        "campaign_id": "campaign-v1",
        "manifest_hash": "manifest-v1",
        "envelope_hash": "envelope-v1",
        "analysis_bundle_lineage_id": "lineage-v1",
        "row_plan_hash": "row-plan-v1",
        "baseline_health_policy_id": "p18_baseline_health_claim_v1",
        "claim_eligible": True,
        "bundle_hashes": {
            "policy_bundle": "policy-hash-v1",
            "threshold_bundle": "threshold-hash-v1",
        },
        "bundle_ids": {
            "policy_bundle": "p18_policy_ids_v1",
            "threshold_bundle": "p18_thresholds_v1",
        },
        "promotion_report_hash_normalized": "promo-v1",
        "campaign_verdict_hash_normalized": "verdict-v1",
        "campaign_digest_hash_normalized_wo_crosspaper": "digest-v1",
        "baseline_health_status": "pass",
        "crosspaper": {"present": False, "status": "not_run"},
        "stage2_selected_row_ids_set": ["row-1"],
        "top1_row_id": "row-1",
    }


def test_compare_blocks_cross_family_by_default() -> None:
    golden = _base_digest(sim_family="v18")
    observed = _base_digest(sim_family="v19")
    mismatches = run_p18_nightly_smoke._compare_digests(
        observed=observed,
        golden=golden,
        comparison_mode="synthetic_strict_hash",
        comparison_mode_resolved="synthetic_strict_hash",
        compare_crosspaper_mode="off",
        simulator_require_top1_match=True,
        allow_cross_sim_family_compare=False,
    )
    assert len(mismatches) == 1
    assert mismatches[0]["category"] == "cross_family"
    assert mismatches[0]["key_path"] == "sim_family"
    assert run_p18_nightly_smoke._failure_code_from_mismatches(mismatches) == "failed_cross_family_compare_blocked"


def test_compare_allows_cross_family_with_opt_in() -> None:
    golden = _base_digest(sim_family="v18")
    observed = _base_digest(sim_family="v19")
    mismatches = run_p18_nightly_smoke._compare_digests(
        observed=observed,
        golden=golden,
        comparison_mode="synthetic_strict_hash",
        comparison_mode_resolved="synthetic_strict_hash",
        compare_crosspaper_mode="off",
        simulator_require_top1_match=True,
        allow_cross_sim_family_compare=True,
    )
    assert mismatches == []
