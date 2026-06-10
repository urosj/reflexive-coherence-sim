from __future__ import annotations

from experiments.scripts.p30_build_step10_envelope_ecology_comparison import build_summary


def test_step10_confirms_envelope_conditioned_support_ecology() -> None:
    summary = build_summary()

    assert summary["verdict"] == "envelope_conditioned_support_ecology_confirmed"
    selected = summary["setting_summaries"]["good_middle_bg0p25_ratio0p10"]
    high_bg = summary["setting_summaries"]["suppression_bg0p45_ratio0p10"]
    assert selected["verdict"]["envelope_sensitive"] is True
    assert high_bg["verdict"]["envelope_sensitive"] is True


def test_step10_high_background_is_not_universal_suppression() -> None:
    summary = build_summary()

    high_bg = summary["setting_summaries"]["suppression_bg0p45_ratio0p10"]
    assert "high_background_suppression_is_adaptive_i3_specific" in high_bg["verdict"]["reason_codes"]
    assert "depleted" in high_bg["by_envelope"]["e1"]["survivability_status_counts"]
    assert "depleted" in high_bg["by_envelope"]["e2"]["survivability_status_counts"]
    fixed_or_slow_statuses = set()
    for env in ("e0", "e3", "e4"):
        fixed_or_slow_statuses.update(high_bg["by_envelope"][env]["survivability_status_counts"])
    assert {"survivable", "migrating"} & fixed_or_slow_statuses


def test_step10_preserves_claim_boundary() -> None:
    summary = build_summary()

    assert summary["claim_boundary"]["no_learning_claim"] is True
    assert summary["claim_boundary"]["no_aftereffect_claim"] is True
    assert summary["claim_boundary"]["no_global_background_rule"] is True
    assert summary["claim_boundary"]["no_cross_landscape_prediction"] is True
