from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_hypothesis_assessment as assess  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_assessment_marks_h1_and_h0_rows(tmp_path: Path) -> None:
    coupling_payload = {
        "schema_id": "anchor_sensitivity_dt_coupling_report_v1",
        "anchor_pair_summaries": [
            {
                "label": "cell4_t400_to_t500",
                "packet_a": "cell4_t400",
                "packet_b": "cell4_t500",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.99,
                "dt_ratio_diff_summary": {"median": 1.1},
                "directionality_delta_diff_summary": {"median": 0.12},
            },
            {
                "label": "cell1_t500_to_t600",
                "packet_a": "cell1_t500",
                "packet_b": "cell1_t600",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.8,
                "dt_ratio_diff_summary": {"median": 0.6},
                "directionality_delta_diff_summary": {"median": 0.001},
            },
        ],
        "section12_watchlist": {"no_switch_events_regime": "warn"},
        "non_promotion_contract": {
            "branch_scope": "explore_only",
            "spark_or_tension_claim_requires_switch_edge_evidence": True,
        },
    }
    coupling_path = _write_json(tmp_path / "coupling.json", coupling_payload)

    out = assess.build_assessment(
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
        min_computed_epsilon_count=3,
        min_abs_spearman_diff=0.7,
        min_abs_dt_ratio_diff_median=0.5,
        min_abs_directionality_diff_median=0.02,
    )

    assert out["schema_id"] == "v20_dt_collapse_hypothesis_assessment_v1"
    rows = out["pair_rows"]
    assert rows[0]["hypothesis_tag"] == "H1_collapse_adjacent_coupling_candidate"
    assert rows[1]["hypothesis_tag"] == "H0_generic_stiffness_or_mixed_candidate"
    assert out["summary_counts"]["h1_candidate_pairs"] == 1
    assert out["summary_counts"]["h0_or_mixed_pairs"] == 1
    assert out["section11_checks"]["pair_rows_status_hard_check_pass"] is True
    md = assess._build_markdown(out)
    assert "## Non-Promotion Ceiling" in md


def test_build_assessment_is_fail_closed_for_missing_values(tmp_path: Path) -> None:
    coupling_payload = {
        "schema_id": "anchor_sensitivity_dt_coupling_report_v1",
        "anchor_pair_summaries": [
            {
                "label": "pair_missing",
                "packet_a": "a",
                "packet_b": "b",
                "computed_epsilon_count": 1,
                "dt_ratio_diff_summary": {},
                "directionality_delta_diff_summary": {},
            }
        ],
        "section12_watchlist": {"no_switch_events_regime": "warn"},
        "non_promotion_contract": {"branch_scope": "explore_only"},
    }
    coupling_path = _write_json(tmp_path / "coupling_missing.json", coupling_payload)
    out = assess.build_assessment(
        coupling_payload=coupling_payload,
        coupling_path=coupling_path,
        min_computed_epsilon_count=3,
        min_abs_spearman_diff=0.7,
        min_abs_dt_ratio_diff_median=0.5,
        min_abs_directionality_diff_median=0.02,
    )
    row = out["pair_rows"][0]
    assert row["status"] == "insufficient"
    assert row["hypothesis_tag"] == "insufficient"
    assert "insufficient_computed_epsilon_support" in row["missing_fields"]
    assert "missing_spearman_diff" in row["missing_fields"]
    assert out["summary_counts"]["insufficient_pairs"] == 1
