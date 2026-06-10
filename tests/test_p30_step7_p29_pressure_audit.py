from __future__ import annotations

from experiments.scripts.p30_build_step7_p29_pressure_ecology_audit import build_summary


def test_step7_identifies_active_positive_local_null_blocked_boundary() -> None:
    summary = build_summary()

    assert summary["verdict"] == "p29_pressure_branch_support_ecology_audit_active_positive_local_null_blocked"
    assert summary["structured_candidate_rerun"]["active_null_positive_all_rows"] is True
    assert summary["structured_candidate_rerun"]["local_null_blocked_all_rows"] is True
    assert summary["structured_candidate_rerun"]["target_minus_active_min"] > 0.0
    assert summary["structured_candidate_rerun"]["target_minus_shifted_min"] < 0.0


def test_step7_keeps_p30_claim_boundary_non_promoting() -> None:
    summary = build_summary()

    assert summary["p30_step7_decision"]["D5_survivability_status"] == "unavailable"
    assert summary["same_area_and_active_pocket_control"]["same_area_control_G4_emitted_count"] > 0
    assert summary["claim_boundary"]["no_learning_claim"] is True
    assert summary["claim_boundary"]["no_unique_evolved_pocket_superiority"] is True
    assert "valid_blocker" in summary["p30_step7_decision"]["local_null_blocker_status"]
