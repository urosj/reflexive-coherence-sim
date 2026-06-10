from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_hypothesis_robustness as robust  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_robustness_report_stable_labels(tmp_path: Path) -> None:
    coupling_payload = {
        "schema_id": "anchor_sensitivity_dt_coupling_report_v1",
        "anchor_pair_summaries": [
            {
                "label": "cell-1 anchor shift 500->600",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.99,
                "dt_ratio_diff_summary": {"median": 2.4},
                "directionality_delta_diff_summary": {"median": 0.001},
            },
            {
                "label": "cell-4 anchor shift 400->500",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.99,
                "dt_ratio_diff_summary": {"median": 1.1},
                "directionality_delta_diff_summary": {"median": 0.12},
            },
        ],
        "section12_watchlist": {"no_switch_events_regime": "warn"},
        "non_promotion_contract": {"branch_scope": "explore_only"},
    }
    path = _write_json(tmp_path / "coupling.json", coupling_payload)
    out = robust.build_robustness_report(
        coupling_payload=coupling_payload,
        coupling_path=path,
        min_computed_epsilon_count_values=[2, 3],
        min_abs_spearman_diff_values=[0.6, 0.7],
        min_abs_dt_ratio_diff_median_values=[0.4, 0.5],
        min_abs_directionality_diff_median_values=[0.01, 0.02, 0.03],
    )
    assert out["schema_id"] == "v20_dt_collapse_hypothesis_threshold_robustness_v1"
    assert out["sweep_counts"]["total_combinations"] == 24
    assert out["sweep_counts"]["cell1_h1_count"] == 0
    assert out["sweep_counts"]["cell4_h1_count"] == 24
    assert out["robustness_summary"]["cell1_label_stable_as_h0_or_mixed"] is True
    assert out["robustness_summary"]["cell4_label_stable_as_h1"] is True
    assert out["robustness_summary"]["all_pair_labels_stable"] is True
    pair_summary = {row["label"]: row for row in out["pair_label_summary"]}
    assert pair_summary["cell-1 anchor shift 500->600"]["stable_as_h0_or_mixed"] is True
    assert pair_summary["cell-1 anchor shift 500->600"]["label_flip_detected"] is False
    assert pair_summary["cell-4 anchor shift 400->500"]["stable_as_h1"] is True
    assert pair_summary["cell-4 anchor shift 400->500"]["label_flip_detected"] is False
    first_row = out["all_rows"][0]
    assert "pair_tags" in first_row
    assert "cell-1 anchor shift 500->600" in first_row["pair_tags"]
    assert out["section12_watchlist"]["label_flip_detected"] == "ok"
    md = robust._build_markdown(out)
    assert "## Sweep Counts" in md
    assert "## Pair Label Stability" in md
    assert "## Non-Promotion Ceiling" in md


def test_build_robustness_report_detects_flips(tmp_path: Path) -> None:
    coupling_payload = {
        "schema_id": "anchor_sensitivity_dt_coupling_report_v1",
        "anchor_pair_summaries": [
            {
                "label": "cell-1 anchor shift 500->600",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.8,
                "dt_ratio_diff_summary": {"median": 0.6},
                "directionality_delta_diff_summary": {"median": 0.02},
            },
            {
                "label": "cell-4 anchor shift 400->500",
                "computed_epsilon_count": 3,
                "coupling_spearman_over_eps_diffs": 0.9,
                "dt_ratio_diff_summary": {"median": 0.7},
                "directionality_delta_diff_summary": {"median": 0.05},
            },
        ],
        "section12_watchlist": {"no_switch_events_regime": "warn"},
        "non_promotion_contract": {"branch_scope": "explore_only"},
    }
    path = _write_json(tmp_path / "coupling_flips.json", coupling_payload)
    out = robust.build_robustness_report(
        coupling_payload=coupling_payload,
        coupling_path=path,
        min_computed_epsilon_count_values=[3],
        min_abs_spearman_diff_values=[0.7],
        min_abs_dt_ratio_diff_median_values=[0.5],
        min_abs_directionality_diff_median_values=[0.02, 0.03],
    )
    assert out["sweep_counts"]["total_combinations"] == 2
    assert out["sweep_counts"]["cell1_h1_count"] == 1
    assert out["sweep_counts"]["cell1_h0_or_mixed_count"] == 1
    assert out["robustness_summary"]["all_pair_labels_stable"] is False
    pair_summary = {row["label"]: row for row in out["pair_label_summary"]}
    assert pair_summary["cell-1 anchor shift 500->600"]["label_flip_detected"] is True
    assert out["section12_watchlist"]["label_flip_detected"] == "warn"
