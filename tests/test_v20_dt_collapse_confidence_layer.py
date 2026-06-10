from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_confidence_layer as s103  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_confidence_report_computes_pairs_and_summary(tmp_path: Path) -> None:
    routeb_payload = {
        "schema_id": "v20_dt_collapse_routeb_evaluability_report_v1",
        "key_findings": {
            "cell1_routeb_informative": True,
            "cell4_routeb_informative": True,
            "timeshift_falsification_pass": True,
        },
        "pair_evaluations": [
            {"pair_label": "cell1_dip_vs_control", "informative_axis": True},
            {"pair_label": "cell4_dip_vs_control", "informative_axis": True},
        ],
        "section12_watchlist": {"metric_spike_overlap_detected_any_window": "warn"},
        "non_promotion_contract": {"branch_scope": "explore_only"},
    }
    stability_rows = []
    for off, dip in zip([-20, -10, 0, 10, 20], [5.0, 6.0, 7.0, 8.0, 9.0]):
        stability_rows.append({"cell": "cell1", "family": "dip", "offset_steps": off, "dt_ratio": dip, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
        stability_rows.append({"cell": "cell1", "family": "control", "offset_steps": off, "dt_ratio": 1.0, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
        stability_rows.append({"cell": "cell1", "family": "shift", "offset_steps": off, "dt_ratio": 3.0, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
        stability_rows.append({"cell": "cell4", "family": "dip", "offset_steps": off, "dt_ratio": 8.0, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
        stability_rows.append({"cell": "cell4", "family": "control", "offset_steps": off, "dt_ratio": 1.0, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
        stability_rows.append({"cell": "cell4", "family": "shift", "offset_steps": off, "dt_ratio": 5.0, "source_kind": "hook_stream_from_run_log", "rows_nonempty_hard_check_pass": True, "dt_source_present_hard_check_pass": True, "dt_policy_fail_closed_hard_check_pass": True})
    stability_payload = {
        "schema_id": "v20_dt_collapse_routeb_window_stability_v1",
        "rows": stability_rows,
    }

    routeb_path = _write_json(tmp_path / "routeb.json", routeb_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)

    out = s103.build_confidence_report(
        routeb_payload=routeb_payload,
        routeb_path=routeb_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        bootstrap_resamples=300,
        permutation_resamples=300,
        random_seed=7,
    )

    assert out["schema_id"] == "v20_dt_collapse_confidence_layer_v1"
    assert out["summary"]["computed_pair_count"] == 4
    assert out["summary"]["all_pairs_positive_mean_diff"] is True
    assert out["section11_checks"]["computed_or_insufficient_rows_only_hard_check_pass"] is True
    rows = out["pair_confidence_rows"]
    assert len(rows) == 4
    for row in rows:
        assert row["status"] == "computed"
        assert row["mean_diff_a_minus_b"] > 0.0
        assert row["bootstrap_ci95_low"] > 0.0
        assert row["permutation_pvalue_two_sided"] <= 0.1
    md = s103._build_markdown(out)
    assert "## Pair confidence rows" in md


def test_build_confidence_report_rejects_schema_mismatch(tmp_path: Path) -> None:
    bad = _write_json(tmp_path / "bad.json", {"schema_id": "bad"})
    try:
        s103.build_confidence_report(
            routeb_payload={"schema_id": "bad"},
            routeb_path=bad,
            stability_payload={"schema_id": "v20_dt_collapse_routeb_window_stability_v1", "rows": []},
            stability_path=bad,
            bootstrap_resamples=10,
            permutation_resamples=10,
            random_seed=1,
        )
        assert False, "expected schema mismatch"
    except ValueError as exc:
        assert "Unexpected schema for routeb" in str(exc)
