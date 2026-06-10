from __future__ import annotations

import copy
import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_dt_collapse_coupling as coupling  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _comparison_payload(*, source_kind: str = "hook_stream_from_run_log") -> dict:
    return {
        "schema_id": "v20_anchor_sensitivity_dt_context_comparison_v1",
        "packet_comparisons": {
            "cell4_t500": {
                "packet_root": "outputs/v20-perturb-cell4-h1spark-t500-2026-03-05-r1",
                "threshold_policy_id": "v20_thresholds_v20b_v5",
                "t_star_policy_id": "v20_anchor_policy_window_informed_p18_equal10_crossover_v1",
                "run_count": 48,
                "switch_events_total": 0,
                "dt_source_kind_counts": {source_kind: 48},
                "dt_by_epsilon": {
                    "eps_small": {
                        "directionality": {"delta_delta_on_minus_off": 0.12},
                        "dt_collapse_ratio": {"median": 4.1},
                        "anchor_locality": {
                            "status": "computed",
                            "overlap_fraction_summary": {"median": 0.25},
                            "band_center_distance_steps_summary": {"median": 6.0},
                        },
                        "boundary_sensitive_by_delta": {
                            "delta_random": {"boundary_sensitive": True, "rb_contrast_abs": 0.20, "micro_variance": 0.02},
                            "delta_proxy_aligned": {"boundary_sensitive": True, "rb_contrast_abs": 0.24, "micro_variance": 0.03},
                        },
                        "run_count": 48,
                    },
                    "eps_mid": {
                        "directionality": {"delta_delta_on_minus_off": 0.16},
                        "dt_collapse_ratio": {"median": 4.3},
                        "anchor_locality": {
                            "status": "computed",
                            "overlap_fraction_summary": {"median": 0.30},
                            "band_center_distance_steps_summary": {"median": 5.5},
                        },
                        "boundary_sensitive_by_delta": {
                            "delta_random": {"boundary_sensitive": True, "rb_contrast_abs": 0.25, "micro_variance": 0.025},
                            "delta_proxy_aligned": {"boundary_sensitive": True, "rb_contrast_abs": 0.28, "micro_variance": 0.035},
                        },
                        "run_count": 48,
                    },
                },
                "dt_by_delta_epsilon_lane": {
                    "delta_random|eps_small|RB_on": {
                        "spark_adjacent_run_fraction": 0.2,
                        "strong_run_fraction": 0.1,
                    },
                    "delta_proxy_aligned|eps_small|RB_on": {
                        "spark_adjacent_run_fraction": 0.1,
                        "strong_run_fraction": 0.0,
                    },
                    "delta_random|eps_mid|RB_on": {
                        "spark_adjacent_run_fraction": 0.0,
                        "strong_run_fraction": 0.0,
                    },
                },
            }
        },
        "anchor_policy_sensitivity_pairs": [
            {
                "label": "cell4_t400_to_t500",
                "packet_a": "cell4_t400",
                "packet_b": "cell4_t500",
                "per_epsilon": {
                    "eps_small": {
                        "directionality_delta_delta_diff_b_minus_a": 0.04,
                        "dt_collapse_ratio_median_diff_b_minus_a": 1.10,
                    },
                    "eps_mid": {
                        "directionality_delta_delta_diff_b_minus_a": 0.08,
                        "dt_collapse_ratio_median_diff_b_minus_a": 1.20,
                    },
                },
            }
        ],
    }


def test_build_coupling_report_records_dt_source_authority_fields(tmp_path: Path) -> None:
    payload = _comparison_payload(source_kind="hook_stream_from_run_log")
    comparison_path = _write_json(tmp_path / "comparison.json", payload)

    report = coupling.build_coupling_report(
        comparison_payload=payload,
        comparison_path=comparison_path,
        anchor_window_half_width_steps=100,
    )

    rows = report["packet_rows"]
    assert rows
    assert all(row["dt_source_kind"] == "hook_stream_from_run_log" for row in rows)
    assert all(row["dt_source_authoritative"] is True for row in rows)
    assert all("degraded_dt_source_fallback" not in row["missing_fields"] for row in rows)
    assert all("missing_anchor_locality_band_intervals" not in row["missing_fields"] for row in rows)
    assert all(row["boundary_magnitude_missing"] is False for row in rows)
    assert all((row["boundary_magnitude"] or 0.0) > 0.0 for row in rows)
    assert all(row["anchor_locality_status"] == "computed" for row in rows)
    assert report["section11_checks"]["dt_source_authority_fields_present_hard_check_pass"] is True
    assert report["section12_watchlist"]["dt_source_fallback_used"] == "ok"


def test_build_coupling_report_marks_degraded_when_dt_source_fallback_used(tmp_path: Path) -> None:
    payload = _comparison_payload(source_kind="telemetry_jsonl_fallback")
    comparison_path = _write_json(tmp_path / "comparison_fallback.json", payload)

    report = coupling.build_coupling_report(
        comparison_payload=payload,
        comparison_path=comparison_path,
        anchor_window_half_width_steps=100,
    )

    row = report["packet_rows"][0]
    assert row["dt_source_authoritative"] is False
    assert row["degraded_fallback_semantics_active"] is True
    assert "degraded_dt_source_fallback" in row["missing_fields"]
    assert report["section12_watchlist"]["dt_source_fallback_used"] == "warn"


def test_build_coupling_report_is_fail_closed_for_missing_required_values(tmp_path: Path) -> None:
    payload = _comparison_payload()
    payload_missing = copy.deepcopy(payload)
    payload_missing["packet_comparisons"]["cell4_t500"]["dt_by_epsilon"]["eps_small"]["directionality"] = {}
    payload_missing["packet_comparisons"]["cell4_t500"]["dt_by_epsilon"]["eps_small"]["dt_collapse_ratio"] = {}
    comparison_path = _write_json(tmp_path / "comparison_missing.json", payload_missing)

    report_a = coupling.build_coupling_report(
        comparison_payload=payload_missing,
        comparison_path=comparison_path,
        anchor_window_half_width_steps=100,
    )
    report_b = coupling.build_coupling_report(
        comparison_payload=payload_missing,
        comparison_path=comparison_path,
        anchor_window_half_width_steps=100,
    )

    row = next(r for r in report_a["packet_rows"] if r["epsilon_label"] == "eps_small")
    assert row["row_status"] == "insufficient"
    assert row["directionality_delta_delta"] is None
    assert row["dt_collapse_ratio_median"] is None
    assert "missing_directionality_delta_delta" in row["missing_fields"]
    assert "missing_dt_collapse_ratio_median" in row["missing_fields"]
    assert report_a["section11_checks"]["three_level_spark_semantics_lock_present_hard_check_pass"] is True
    assert report_a["deterministic_payload_hash_sha256"] == report_b["deterministic_payload_hash_sha256"]
