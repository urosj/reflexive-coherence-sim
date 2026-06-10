from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section8a_sci_skeleton as s8a  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "primary_metrics": ["ReturnProb", "SparkRate", "ReturnTime"],
            }
        },
    }


def _threshold_bundle_with_stability_gain() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "calibrated",
                "primary_metrics": ["return_distance_l1"],
            },
            "stability_gain_policy": {
                "family_policy_id": "v20_stability_gain_policy_v1",
                "calibration_status": "calibrated",
                "metric_id": "return_distance_l1",
                "sci_cost_below_noise_behavior": "compute_with_flag",
            },
        },
    }


def _basin_cards(*, bad_numeric_sci: bool = False) -> dict:
    sci_value = 0.25 if bad_numeric_sci else "insufficient"
    cards = []
    for idx, (landscape_id, gic_id) in enumerate((("cell-a", "gic_0"), ("cell-a", "gic_1")), start=1):
        cards.append(
            {
                "landscape_id": landscape_id,
                "gic_id": gic_id,
                "cluster_index": idx - 1,
                "SCI": {
                    "value": sci_value,
                    "status": "insufficient",
                    "missing_assets": [
                        "missing_stability_gain_artifact",
                        "missing_budget_cost_artifact",
                        "missing_noise_floor_calibration",
                    ],
                    "non_optimization_note": "SCI is descriptive coupling, not an optimization objective.",
                },
            }
        )
    return {"schema_id": "v20_basin_cards_v0", "cards": cards}


def _budget_discovery() -> dict:
    return {
        "schema_id": "budget_proxy_discovery_status_v1",
        "selected_budget_proxy_status": "selected",
        "selected_budget_proxy": {
            "proxy_name": "post_core_pre_closure.C_mass",
        },
    }


def _noise_floor_status() -> dict:
    return {
        "schema_id": "budget_noise_floor_status_v1",
        "noise_floor_calibration_status": "insufficient",
        "missing_assets": ["missing_threshold_family:noise_floor_classification"],
        "budget_proxy_name": "post_core_pre_closure.C_mass",
    }


def _section7a_summary() -> dict:
    return {
        "schema_id": "section7a_skeleton_summary_v0",
        "artifact_status": {"directionality_verdict": "insufficient"},
        "track_b_blockers": ["missing_artifact:perturb_results_v1"],
        "section12_watchlist": {
            "forward_replay_determinism_insufficient": "warn",
            "low_support_clusters": "warn",
        },
    }


def _stability_gain_summary(*, policy_id: str = "v20_thresholds_v20b_v5") -> dict:
    return {
        "schema_id": "v20_stability_gain_calibration_report_v1",
        "threshold_policy_id": policy_id,
        "stability_gain_records": [
            {
                "landscape_id": "cell-a",
                "gic_id": "gic_0",
                "status": "computed",
                "stability_gain_over_eps_median": 0.015,
            },
            {
                "landscape_id": "cell-a",
                "gic_id": "gic_1",
                "status": "insufficient",
                "stability_gain_over_eps_median": None,
            },
        ],
    }


def _redistribution_ledger() -> dict:
    return {
        "schema_id": "redistribution_ledger_v1",
        "records": [
            {
                "landscape_id": "cell-a",
                "gic_id": "gic_0",
                "budget_shift_proxy_delta_rb_on_minus_rb_off": 0.30,
                "redistribution_above_noise": True,
            },
            {
                "landscape_id": "cell-a",
                "gic_id": "gic_1",
                "budget_shift_proxy_delta_rb_on_minus_rb_off": 0.10,
                "redistribution_above_noise": False,
            },
        ],
    }


def test_section8a_emits_fail_closed_sci_skeleton(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle()
    cards_payload = _basin_cards(bad_numeric_sci=False)
    budget_payload = _budget_discovery()
    noise_payload = _noise_floor_status()
    s7_payload = _section7a_summary()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    budget_path = _write_json(tmp_path / "budget_discovery.json", budget_payload)
    noise_path = _write_json(tmp_path / "noise_status.json", noise_payload)
    s7_path = _write_json(tmp_path / "section7a.json", s7_payload)

    sci, summary = s8a.build_section8a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        budget_discovery_payload=budget_payload,
        budget_discovery_path=budget_path,
        noise_floor_status_payload=noise_payload,
        noise_floor_status_path=noise_path,
        section7a_summary_payload=s7_payload,
        section7a_summary_path=s7_path,
    )

    assert sci["schema_id"] == "sci_skeleton_v0"
    assert sci["sci_status"] == "insufficient"
    assert sci["record_count"] == 2
    assert sci["sci_definition_id"] == "v20_sci_definition_v1"
    assert sci["epsilon_policy_id"] == "v20_sci_epsilon_policy_v1"
    assert sci["section11_checks"]["sci_non_promoting_hard_check_pass"] is True
    assert sci["section12_watchlist"]["missing_noise_floor_calibration"] == "warn"
    assert sci["section12_watchlist"]["narrative_overreach"] == "ok"
    row = sci["records"][0]
    assert row["sci_status"] == "insufficient"
    assert row["sci_value"] is None
    assert row["source_card_sci_value"] is None
    assert "missing_calibrated_budget_cost_artifact" in row["missing_assets"]

    assert summary["schema_id"] == "sci_cross_landscape_summary_v0"
    assert summary["global_sci_status_counts"]["insufficient"] == 2
    assert summary["section11_checks"]["sci_non_promoting_hard_check_pass"] is True


def test_section8a_rejects_numeric_sci_when_status_not_computed(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle()
    cards_payload = _basin_cards(bad_numeric_sci=True)
    budget_payload = _budget_discovery()
    noise_payload = _noise_floor_status()
    s7_payload = _section7a_summary()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    budget_path = _write_json(tmp_path / "budget_discovery.json", budget_payload)
    noise_path = _write_json(tmp_path / "noise_status.json", noise_payload)
    s7_path = _write_json(tmp_path / "section7a.json", s7_payload)

    try:
        _ = s8a.build_section8a_artifacts(
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            basin_cards_payload=cards_payload,
            basin_cards_path=cards_path,
            budget_discovery_payload=budget_payload,
            budget_discovery_path=budget_path,
            noise_floor_status_payload=noise_payload,
            noise_floor_status_path=noise_path,
            section7a_summary_payload=s7_payload,
            section7a_summary_path=s7_path,
        )
    except ValueError as exc:
        assert "SCI fail-closed violation" in str(exc)
    else:
        raise AssertionError("Expected fail-closed SCI value violation.")


def test_section8a_uses_stability_gain_summary_and_computes_sci_where_eligible(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle_with_stability_gain()
    cards_payload = _basin_cards(bad_numeric_sci=False)
    budget_payload = _budget_discovery()
    noise_payload = _noise_floor_status()
    noise_payload["noise_floor_calibration_status"] = "calibrated"
    noise_payload["missing_assets"] = []
    s7_payload = _section7a_summary()
    stability_payload = _stability_gain_summary(policy_id="v20_thresholds_v20b_v5")
    ledger_payload = _redistribution_ledger()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    budget_path = _write_json(tmp_path / "budget_discovery.json", budget_payload)
    noise_path = _write_json(tmp_path / "noise_status.json", noise_payload)
    s7_path = _write_json(tmp_path / "section7a.json", s7_payload)
    stability_path = _write_json(tmp_path / "stability_gain.json", stability_payload)
    ledger_path = _write_json(tmp_path / "redistribution.json", ledger_payload)

    sci, summary = s8a.build_section8a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        budget_discovery_payload=budget_payload,
        budget_discovery_path=budget_path,
        noise_floor_status_payload=noise_payload,
        noise_floor_status_path=noise_path,
        section7a_summary_payload=s7_payload,
        section7a_summary_path=s7_path,
        stability_gain_summary_payload=stability_payload,
        stability_gain_summary_path=stability_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v5",
    )

    row0 = [row for row in sci["records"] if row["gic_id"] == "gic_0"][0]
    assert row0["sci_status"] == "complete"
    assert isinstance(row0["sci_value"], float)
    assert row0["sci_low_confidence_reason"] == ""
    assert isinstance(row0["stability_gain_source_hash_sha256"], str)
    assert isinstance(row0["cost_source_hash_sha256"], str)
    assert row0["stability_gain_status"] == "computed"
    assert isinstance(row0["stability_gain_source_ref"], str)
    assert row0["stability_gain_source_ref"].endswith("#stability_gain_records[cell-a/gic_0]")
    assert isinstance(row0["cost_source_ref"], str)
    assert row0["cost_source_ref"].endswith("#records[cell-a/gic_0]")
    assert row0["sci_definition_id"] == "v20_sci_definition_v1"
    assert "missing_calibrated_stability_gain_artifact" not in sci["missing_assets"]
    assert "missing_calibrated_stability_gain_artifact" not in summary["track_b_blockers"]


def test_section8b_enabled_emits_v1_artifacts_and_enriched_basin_cards(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle_with_stability_gain()
    cards_payload = _basin_cards(bad_numeric_sci=False)
    budget_payload = _budget_discovery()
    noise_payload = _noise_floor_status()
    noise_payload["noise_floor_calibration_status"] = "calibrated"
    noise_payload["missing_assets"] = []
    s7_payload = _section7a_summary()
    stability_payload = _stability_gain_summary(policy_id="v20_thresholds_v20b_v5")
    ledger_payload = _redistribution_ledger()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    budget_path = _write_json(tmp_path / "budget_discovery.json", budget_payload)
    noise_path = _write_json(tmp_path / "noise_status.json", noise_payload)
    s7_path = _write_json(tmp_path / "section7a.json", s7_payload)
    stability_path = _write_json(tmp_path / "stability_gain.json", stability_payload)
    ledger_path = _write_json(tmp_path / "redistribution.json", ledger_payload)

    sci_v1, summary_v1, cards_v1 = s8a.build_section8b_enabled_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        budget_discovery_payload=budget_payload,
        budget_discovery_path=budget_path,
        noise_floor_status_payload=noise_payload,
        noise_floor_status_path=noise_path,
        section7a_summary_payload=s7_payload,
        section7a_summary_path=s7_path,
        stability_gain_summary_payload=stability_payload,
        stability_gain_summary_path=stability_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v5",
    )

    assert sci_v1["schema_id"] == "sci_v1"
    assert summary_v1["schema_id"] == "sci_cross_landscape_summary_v1"
    assert cards_v1["schema_id"] == "v20_basin_cards_with_sci_v1"
    assert sci_v1["computed_row_count"] == 1
    assert summary_v1["computed_row_count"] == 1
    assert sci_v1["status_semantics"]["row_level"]["computed"] == "SCI value computed"
    assert sci_v1["section11_checks"]["computed_rows_have_numeric_sci_hard_check_pass"] is True

    card0 = [c for c in cards_v1["cards"] if c["gic_id"] == "gic_0"][0]
    card1 = [c for c in cards_v1["cards"] if c["gic_id"] == "gic_1"][0]
    assert card0["SCI"]["status"] == "computed"
    assert isinstance(card0["SCI"]["value"], float)
    assert card0["SCI"]["sci_low_confidence_reason"] == ""
    assert isinstance(card0["SCI"]["stability_gain_source_hash_sha256"], str)
    assert isinstance(card0["SCI"]["cost_source_hash_sha256"], str)
    assert card0["SCI"]["sci_status_source"] == "sci_v1"
    assert card0["SCI"]["non_optimization_note"] == "SCI is descriptive coupling, not an optimization objective."
    assert card1["SCI"]["status"] == "insufficient"
    assert card1["SCI"]["value"] is None
