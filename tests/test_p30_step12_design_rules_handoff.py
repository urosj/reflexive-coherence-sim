from __future__ import annotations

from experiments.scripts.p30_build_step12_design_rules_handoff import build_summary


def test_step12_keeps_p30_open_and_blocks_p29_readiness() -> None:
    summary = build_summary()

    assert summary["verdict"] == "current_boundary_handoff_continue_P30_design_loop"
    assert summary["current_boundary"]["existing_artifacts_sufficient_for_interim_design_rules"] is True
    assert summary["current_boundary"]["existing_artifacts_sufficient_for_p29_readiness"] is False
    assert summary["current_boundary"]["p30_complete"] is False
    assert summary["claim_boundary"]["no_p30_closeout"] is True


def test_step12_records_no_same_mask_positive_reinforcement() -> None:
    summary = build_summary()

    assert summary["current_boundary"]["same_mask_positive_reinforcement_found"] is False
    selected = summary["candidate_disposition"]["selected_baffle_bg0p25_ratio0p10"]
    assert selected["allowed_use"] == "calibration_anchor_only"
    assert selected["blocked_use"] == "same_mask_positive_reinforcement_or_p29_readiness"


def test_step12_hands_off_to_reservoir_design_loop() -> None:
    summary = build_summary()

    assert summary["next_design_loop"]["outcome"] == "continue_P30_design_loop"
    assert summary["next_design_loop"]["next_primary_target"] == "reservoir_buffered_basin_pde_translation"
    assert summary["candidate_disposition"]["reservoir_buffered_basin"]["allowed_use"] == "leading_next_design_prior"
