from __future__ import annotations

from experiments.scripts.p30_build_step9_null_comparability_audit import build_summary


def test_step9_emits_required_relation_for_every_row() -> None:
    summary = build_summary()

    allowed = {"same_support_regime", "different_support_regime", "support_regime_unresolved"}
    assert summary["rows"]
    assert all(row["support_regime_relation"] in allowed for row in summary["rows"])


def test_step9_blocks_local_specificity_when_local_nulls_compete() -> None:
    summary = build_summary()

    assert summary["decision"]["local_specificity_claim"] == "blocked_for_current_pressure_branch"
    assert summary["aggregate"]["local_null_stronger_than_target_count"] > 0
    assert summary["claim_boundary"]["local_specificity_blocked_when_local_null_stronger"] is True


def test_step9_preserves_active_null_context_without_promotion() -> None:
    summary = build_summary()

    assert summary["aggregate"]["active_null_comparable_count"] > 0
    assert summary["claim_boundary"]["no_p29_readiness_claim"] is True
    assert "insufficient" in summary["decision"]["active_null_claim"]
