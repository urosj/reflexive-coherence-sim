from experiments.scripts.p30_build_step24_envelope_regime_reclassification import build_summary


def test_step24_defines_three_distinct_envelope_regimes() -> None:
    summary = build_summary()

    assert summary["verdict"] == "envelope_regime_reclassification_required_and_applied"
    assert summary["envelope_to_regime"]["e4"] == "adaptive_slow_design"
    assert summary["envelope_to_regime"]["e1"] == "adaptive_fast_stress"
    assert summary["envelope_to_regime"]["e2"] == "adaptive_fast_stress"
    assert summary["envelope_to_regime"]["e0"] == "fixed_control"
    assert summary["envelope_to_regime"]["e3"] == "fixed_control"


def test_step24_reclassifies_high_background_as_regime_dependent() -> None:
    summary = build_summary()

    high_bg = summary["step10_regime_reclassification"]["suppression_bg0p45_ratio0p10"]
    assert "depleted" in high_bg["regime_summaries"]["adaptive_fast_stress"]["survivability_status_counts"]
    assert "survivable" in high_bg["regime_summaries"]["adaptive_slow_design"]["survivability_status_counts"]
    assert "survivable" in high_bg["regime_summaries"]["fixed_control"]["survivability_status_counts"]


def test_step24_marks_carrier_results_as_fast_stress_not_design_ready() -> None:
    summary = build_summary()

    carrier = summary["carrier_compatible_evidence"]
    assert carrier["regime"] == "adaptive_fast_stress"
    assert carrier["step22"]["status"] == "complete"
    assert carrier["step23"]["status"] == "partial_seed2702_only"
    assert summary["classification_rules"]["e1_only_results_are_stress_regime_results"] is True
    assert summary["claim_boundary"]["no_p29_readiness_claim"] is True
