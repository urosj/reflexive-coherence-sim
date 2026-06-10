from __future__ import annotations

from experiments.scripts.p30_build_step6_background_coherence_baseline import build_summary


def test_step6_classifies_background_regime_sensitivity() -> None:
    summary = build_summary()

    assert summary["baseline_rows"]
    classification = summary["baseline_classification"]["classification"]
    assert "background_regime_sensitive" in classification
    assert summary["baseline_classification"]["avoid_empty_grid_starts"] is True


def test_step6_keeps_high_background_envelope_conditioned() -> None:
    summary = build_summary()

    correction = summary["step1h_correction"]["suppression_bg0p45_ratio0p10"]
    assert "envelope-conditioned" in correction
    assert "universal suppression" in correction
    assert summary["claim_boundary"]["no_survivability_claim"] is True
    assert summary["claim_boundary"]["no_learning_claim"] is True


def test_step6_includes_step1h_good_middle_and_comparator() -> None:
    summary = build_summary()

    settings = summary["step1h_setting_summary"]
    assert "good_middle_bg0p25_ratio0p10" in settings
    assert "suppression_bg0p45_ratio0p10" in settings
    assert settings["good_middle_bg0p25_ratio0p10"]["n"] == 15
    assert settings["suppression_bg0p45_ratio0p10"]["n"] == 15
