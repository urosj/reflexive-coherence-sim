from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_meta_synthesis as meta  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_meta_synthesis_detects_legacy_pressure_and_routeb_positive(tmp_path: Path) -> None:
    legacy_s89 = {
        "schema_id": "v20_dt_collapse_hypothesis_assessment_v1",
        "summary_counts": {
            "total_pairs": 3,
            "computed_pairs": 1,
            "h0_or_mixed_pairs": 1,
            "h1_candidate_pairs": 0,
            "insufficient_pairs": 2,
        },
        "pair_rows": [
            {"label": "PF-E1", "status": "insufficient", "hypothesis_tag": "insufficient"},
            {"label": "PF-E2", "status": "computed", "hypothesis_tag": "H0_generic_stiffness_or_mixed_candidate"},
            {"label": "PF-C1", "status": "insufficient", "hypothesis_tag": "insufficient"},
        ],
        "no_switch_events_regime": "warn",
    }
    legacy_s93e = {
        "schema_id": "v20_dt_collapse_hypothesis_assessment_v1",
        "summary_counts": {
            "total_pairs": 2,
            "computed_pairs": 0,
            "h0_or_mixed_pairs": 0,
            "h1_candidate_pairs": 0,
            "insufficient_pairs": 2,
        },
        "pair_rows": [
            {"label": "PF-E1", "status": "insufficient", "hypothesis_tag": "insufficient"},
            {"label": "PF-C1", "status": "insufficient", "hypothesis_tag": "insufficient"},
        ],
        "no_switch_events_regime": "warn",
    }
    routeb = {
        "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
        "key_findings": {
            "cell1_routeb_informative": True,
            "cell4_routeb_informative": True,
            "timeshift_falsification_pass": True,
            "cell1_dip_window_hit": True,
            "cell4_dip_window_hit": True,
        },
        "pair_evaluations": [
            {"pair_label": "cell1_dip_vs_control", "informative_axis": True},
            {"pair_label": "cell4_dip_vs_control", "informative_axis": True},
        ],
        "section12_watchlist": {"metric_spike_overlap_detected_any_window": "warn"},
        "non_promotion_contract": {"branch_scope": "explore_only"},
    }
    stability = {
        "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
        "key_findings": {
            "routeb_local_window_stability_pass": True,
            "cell1_dip_locally_stable_positive": True,
            "cell4_dip_locally_stable_positive": True,
            "cell1_control_locally_stable_negative": True,
            "cell4_control_locally_stable_negative": True,
            "cell1_shift_locally_stable_negative": True,
            "cell4_shift_locally_stable_negative": True,
        },
        "family_stability": {"cell1_dip": {"count": 5}},
        "section12_watchlist": {"any_control_window_dip_positive": "ok"},
    }

    s89_path = _write_json(tmp_path / "s89.json", legacy_s89)
    s93e_path = _write_json(tmp_path / "s93e.json", legacy_s93e)
    routeb_path = _write_json(tmp_path / "routeb.json", routeb)
    stability_path = _write_json(tmp_path / "stability.json", stability)

    out = meta.build_meta_synthesis(
        legacy_s89_payload=legacy_s89,
        legacy_s89_path=s89_path,
        legacy_s93e_payload=legacy_s93e,
        legacy_s93e_path=s93e_path,
        routeb_payload=routeb,
        routeb_path=routeb_path,
        stability_payload=stability,
        stability_path=stability_path,
    )

    assert out["schema_id"] == "v20_dt_collapse_meta_synthesis_v1"
    assert out["meta_findings"]["legacy_branch_negative_pressure_present"] is True
    assert out["meta_findings"]["routeb_branch_positive_informativeness_present"] is True
    assert out["meta_findings"]["branch_transition_state"] == "science_complete_packaging_next"
    assert out["section11_checks"]["cross_branch_transition_hard_check_pass"] is True
    assert out["section12_watchlist"]["legacy_non_evaluable_pairs_present"] == "warn"
    assert out["section12_watchlist"]["legacy_h0_or_mixed_pressure_present"] == "warn"
    md = meta._build_markdown(out)
    assert "## Legacy branch (S90/S93e)" in md
    assert "## Route-B branch (S100/S101)" in md


def test_build_meta_synthesis_rejects_wrong_schema(tmp_path: Path) -> None:
    path = _write_json(tmp_path / "bad.json", {"schema_id": "bad"})
    try:
        meta.build_meta_synthesis(
            legacy_s89_payload={"schema_id": "bad"},
            legacy_s89_path=path,
            legacy_s93e_payload={"schema_id": "v20_dt_collapse_hypothesis_assessment_v1", "summary_counts": {}, "pair_rows": []},
            legacy_s93e_path=path,
            routeb_payload={"schema_id": "v20_dt_collapse_routeb_evaluability_report_v1", "key_findings": {}, "pair_evaluations": []},
            routeb_path=path,
            stability_payload={"schema_id": "v20_dt_collapse_routeb_window_stability_v1", "key_findings": {}, "family_stability": {}},
            stability_path=path,
        )
        assert False, "expected ValueError for bad schema"
    except ValueError as exc:
        assert "Unexpected schema for legacy_s89" in str(exc)
