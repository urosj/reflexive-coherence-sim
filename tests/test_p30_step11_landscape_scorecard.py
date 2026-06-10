from __future__ import annotations

from experiments.scripts.p30_build_step11_landscape_survivability_scorecard import build_summary


def test_step11_emits_no_global_score() -> None:
    summary = build_summary()

    assert summary["verdict"] == "landscape_survivability_scorecard_emitted_no_global_rank"
    assert summary["scorecard_policy"]["global_landscape_quality_score_emitted"] is False
    assert summary["claim_boundary"]["no_global_landscape_quality_scalar"] is True


def test_step11_scores_required_dimensions_for_every_candidate() -> None:
    summary = build_summary()

    required = set(summary["scorecard_policy"]["required_dimension_keys"])
    assert summary["candidates"]
    for candidate in summary["candidates"]:
        assert set(candidate["dimensions"]) == required
        assert candidate["candidate_status"] in summary["scorecard_policy"]["candidate_status_values"]


def test_step11_preserves_p29_blockers_and_design_priors() -> None:
    summary = build_summary()
    candidates = {candidate["candidate_id"]: candidate for candidate in summary["candidates"]}

    assert candidates["selected_baffle_bg0p25_ratio0p10"]["candidate_status"] == "suitable"
    assert "P29 aftereffect" in candidates["selected_baffle_bg0p25_ratio0p10"]["not_suitable_scope"][0]
    assert candidates["current_p29_pressure_branch"]["candidate_status"] == "unsuitable"
    assert summary["decision"]["current_pressure_branch"] == "not_p29_ready_local_specificity_blocked"
    assert candidates["reservoir_buffered_basin"]["candidate_status"] == "requires_new_landscape_design"
