from __future__ import annotations

from experiments.scripts.p30_build_step8_unperturbed_survivability import build_summary


def test_step8_scores_selected_baffle_survivability_anchor() -> None:
    summary = build_summary()

    selected = summary["selected_baffle_robustness_candidate"]
    assert selected["n"] >= 1
    assert "survivable" in selected["survivability_status_counts"]
    assert summary["decision"]["future_p29_default_substrate"] == "avoid_empty_grid_starts"


def test_step8_keeps_pygrc_motifs_unresolved_until_pde_runs() -> None:
    summary = build_summary()

    motifs = summary["pygrc_motif_survivability"]
    assert motifs
    assert all(motif["survivability_status"] == "unresolved_requires_pde_run" for motif in motifs)


def test_step8_boundary_blocks_p29_readiness_without_null_comparability() -> None:
    summary = build_summary()

    assert summary["claim_boundary"]["no_aftereffect_claim"] is True
    assert summary["claim_boundary"]["no_learning_claim"] is True
    assert summary["claim_boundary"]["no_p29_readiness_without_step9_null_comparability"] is True
