from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_context as ctx  # noqa: E402


def _meta_payload() -> dict:
    return {
        "schema_id": "v20_dt_collapse_meta_synthesis_v1",
        "meta_findings": {
            "window_policy_dependency_confirmed": True,
            "regime_dependency_confirmed": True,
        },
        "non_promotion_and_scope": {"no_switch_events_regime": "warn"},
        "routeb_branch": {
            "evaluability": {
                "cell1_routeb_informative": True,
                "cell4_routeb_informative": True,
                "timeshift_falsification_pass": True,
            },
            "window_stability": {
                "dip_positive_stable": {"cell1": True, "cell4": True},
                "control_negative_stable": {"cell1": True, "cell4": True},
                "shift_negative_stable": {"cell1": True, "cell4": True},
            },
        },
    }


def _confidence_payload() -> dict:
    return {
        "schema_id": "v20_dt_collapse_confidence_layer_v1",
        "pair_confidence_rows": [
            {"cell": "cell1", "pair_label": "cell1_dip_vs_control", "confidence_label": "strong_descriptive"},
            {"cell": "cell4", "pair_label": "cell4_dip_vs_shift", "confidence_label": "indeterminate"},
        ],
    }


def _hypothesis_payload() -> dict:
    return {
        "schema_id": "v20_dt_collapse_hypothesis_assessment_v1",
        "pair_rows": [
            {
                "packet_a": "cell1_t500",
                "packet_b": "cell1_t600",
                "label": "cell-1 anchor shift 500->600",
                "hypothesis_tag": "H0_generic_stiffness_or_mixed_candidate",
            },
            {
                "packet_a": "cell4_t400",
                "packet_b": "cell4_t500",
                "label": "cell-4 anchor shift 400->500",
                "hypothesis_tag": "H1_collapse_adjacent_coupling_candidate",
            },
        ],
    }


def test_build_context_index_aggregates_meta_confidence_hypothesis() -> None:
    by_cell, summary, inputs = ctx.build_context_index(
        meta_synthesis_payload=_meta_payload(),
        confidence_layer_payload=_confidence_payload(),
        hypothesis_payload=_hypothesis_payload(),
    )
    assert inputs == {}
    assert summary["status"] == "computed"
    assert summary["computed_cell_count"] == 2
    assert summary["window_policy_dependency_confirmed"] is True
    assert summary["regime_dependency_confirmed"] is True
    assert summary["non_promoting"] is True
    assert summary["routeb_informative_cells"] == ["cell1", "cell4"]
    assert summary["cells_with_indeterminate_confidence"] == ["cell4"]
    assert sorted(by_cell.keys()) == ["cell1", "cell4"]

    c1 = by_cell["cell1"]
    assert c1["status"] == "computed"
    assert c1["routeb_informative"] is True
    assert "strong_descriptive" in c1["confidence_labels"]
    assert "H0_generic_stiffness_or_mixed_candidate" in c1["hypothesis_tags"]
    assert c1["context_scope_level"] == "cell_level_shared_across_gics"
    assert c1["missing_assets"] == []


def test_build_context_index_rejects_schema_mismatch() -> None:
    bad = _meta_payload()
    bad["schema_id"] = "wrong_schema"
    try:
        _ = ctx.build_context_index(meta_synthesis_payload=bad)
    except ValueError as exc:
        assert "schema_id mismatch" in str(exc)
    else:
        raise AssertionError("Expected schema mismatch failure")
