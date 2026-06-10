from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section9a_synthesis as s9a  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _threshold_bundle(*, policy_id: str = "v20_thresholds_v20b_v1") -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": policy_id,
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "primary_metrics": ["ReturnProb", "SparkRate", "ReturnTime"],
            },
            "model_generalization_thresholds": {
                "calibration_status": "insufficient",
                "family_policy_id": "v20_model_generalization_thresholds_v1",
                "insufficient_reason": "missing predictive calibration tranche artifacts in Section-2B packet",
            },
        },
    }


def _assignments() -> dict:
    cell_1 = [
        {"row_id": f"cell1_r{i}", "gic_id": "gic_0", "cluster_index": 0, "typology_tags": ["RB-dominant", "high-activity"]}
        for i in range(1, 3)
    ] + [
        {"row_id": f"cell1_r{i}", "gic_id": "gic_1", "cluster_index": 1, "typology_tags": ["RB-weak", "geometry-drifting"]}
        for i in range(3, 7)
    ]
    cell_4 = [
        {"row_id": f"cell4_r{i}", "gic_id": "gic_0", "cluster_index": 0, "typology_tags": ["RB-weak", "geometry-drifting"]}
        for i in range(1, 5)
    ] + [
        {"row_id": f"cell4_r{i}", "gic_id": "gic_1", "cluster_index": 1, "typology_tags": ["RB-dominant", "low-activity"]}
        for i in range(5, 7)
    ]
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-1",
                "n_rows": 6,
                "quantile_guardrail": {"quantile_degenerate": True, "degenerate_features": ["D_activity_proxy"]},
                "assignments": cell_1,
            },
            {
                "landscape_id": "cell-4",
                "n_rows": 6,
                "quantile_guardrail": {"quantile_degenerate": False},
                "assignments": cell_4,
            },
        ],
    }


def _basin_cards() -> dict:
    cards = [
        {
            "landscape_id": "cell-1",
            "gic_id": "gic_0",
            "cluster_index": 0,
            "n_runs_in_gic": 2,
            "typology_tags": ["RB-dominant", "high-activity"],
            "quantile_degenerate": True,
            "low_support_cluster": True,
            "guardrail_status": {"guardrailA_verdict": "insufficient", "guardrailB_defaults_applied": True, "guardrailC_force_insufficient": True},
            "directionality_confirmed": "insufficient",
            "history_stratification_status": "insufficient_data",
            "redistribution_above_noise": "insufficient",
            "leakage_classification": "insufficient",
            "model_generalization_ok": "insufficient",
            "perturb_and_return": {"status": "insufficient", "missing_assets": ["missing_artifact:perturb_results_v1"]},
            "SCI": {"status": "insufficient", "value": None, "missing_assets": ["missing_calibrated_budget_cost_artifact"]},
        },
        {
            "landscape_id": "cell-1",
            "gic_id": "gic_1",
            "cluster_index": 1,
            "n_runs_in_gic": 4,
            "typology_tags": ["RB-weak", "geometry-drifting"],
            "quantile_degenerate": True,
            "low_support_cluster": False,
            "guardrail_status": {"guardrailA_verdict": "insufficient", "guardrailB_defaults_applied": True, "guardrailC_force_insufficient": True},
            "directionality_confirmed": "insufficient",
            "history_stratification_status": "insufficient_data",
            "redistribution_above_noise": "insufficient",
            "leakage_classification": "insufficient",
            "model_generalization_ok": "insufficient",
            "perturb_and_return": {"status": "insufficient", "missing_assets": ["missing_artifact:perturb_results_v1"]},
            "SCI": {"status": "insufficient", "value": None, "missing_assets": ["missing_calibrated_budget_cost_artifact"]},
        },
        {
            "landscape_id": "cell-4",
            "gic_id": "gic_0",
            "cluster_index": 0,
            "n_runs_in_gic": 4,
            "typology_tags": ["RB-weak", "geometry-drifting"],
            "quantile_degenerate": False,
            "low_support_cluster": False,
            "guardrail_status": {"guardrailA_verdict": "insufficient", "guardrailB_defaults_applied": True, "guardrailC_force_insufficient": True},
            "directionality_confirmed": "insufficient",
            "history_stratification_status": "insufficient_data",
            "redistribution_above_noise": "insufficient",
            "leakage_classification": "insufficient",
            "model_generalization_ok": "insufficient",
            "perturb_and_return": {"status": "insufficient", "missing_assets": ["missing_artifact:perturb_results_v1"]},
            "SCI": {"status": "insufficient", "value": None, "missing_assets": ["missing_calibrated_budget_cost_artifact"]},
        },
        {
            "landscape_id": "cell-4",
            "gic_id": "gic_1",
            "cluster_index": 1,
            "n_runs_in_gic": 2,
            "typology_tags": ["RB-dominant", "low-activity"],
            "quantile_degenerate": False,
            "low_support_cluster": True,
            "guardrail_status": {"guardrailA_verdict": "insufficient", "guardrailB_defaults_applied": True, "guardrailC_force_insufficient": True},
            "directionality_confirmed": "insufficient",
            "history_stratification_status": "insufficient_data",
            "redistribution_above_noise": "insufficient",
            "leakage_classification": "insufficient",
            "model_generalization_ok": "insufficient",
            "perturb_and_return": {"status": "insufficient", "missing_assets": ["missing_artifact:perturb_results_v1"]},
            "SCI": {"status": "insufficient", "value": None, "missing_assets": ["missing_calibrated_budget_cost_artifact"]},
        },
    ]
    return {"schema_id": "v20_basin_cards_v0", "cards": cards}


def _basin_cards_with_enabled_perturb_and_sci() -> dict:
    payload = _basin_cards()
    cards = payload["cards"]
    for card in cards:
        if card["landscape_id"] == "cell-1" and card["gic_id"] == "gic_1":
            card["directionality_confirmed"] = "true"
            card["redistribution_above_noise"] = False
            card["leakage_classification"] = "drift"
            card["SCI"] = {
                "status": "computed",
                "value": -2.214650818321904,
                "sci_low_confidence_reason": "cost_below_noise",
                "missing_assets": [],
            }
            card["perturb_and_return"] = {
                "status": "computed",
                "missing_assets": [],
                "cells": [
                    {
                        "delta_type": "delta_random",
                        "epsilon_label": "eps_small",
                        "lane": "RB_on",
                        "mean_return_distance_l1": 17.715711019568168,
                        "sample_count": 4,
                    },
                    {
                        "delta_type": "delta_random",
                        "epsilon_label": "eps_small",
                        "lane": "RB_off",
                        "mean_return_distance_l1": 17.714979035106914,
                        "sample_count": 4,
                    },
                    {
                        "delta_type": "delta_proxy_aligned",
                        "epsilon_label": "eps_small",
                        "lane": "RB_on",
                        "mean_return_distance_l1": 17.71283323105364,
                        "sample_count": 4,
                    },
                    {
                        "delta_type": "delta_proxy_aligned",
                        "epsilon_label": "eps_small",
                        "lane": "RB_off",
                        "mean_return_distance_l1": 17.71058665082806,
                        "sample_count": 4,
                    },
                ],
            }
            break
    return payload


def _redistribution_ledger() -> dict:
    return {
        "schema_id": "redistribution_ledger_v0",
        "noise_floor_calibration_status": "insufficient",
        "missing_assets": ["missing_threshold_family:noise_floor_classification"],
        "records": [
            {
                "landscape_id": "cell-1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "lane_labels_available": False,
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            },
            {
                "landscape_id": "cell-1",
                "gic_id": "gic_1",
                "cluster_index": 1,
                "lane_labels_available": False,
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            },
            {
                "landscape_id": "cell-4",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "lane_labels_available": False,
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            },
            {
                "landscape_id": "cell-4",
                "gic_id": "gic_1",
                "cluster_index": 1,
                "lane_labels_available": False,
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            },
        ],
    }


def _section7a_summary() -> dict:
    return {
        "schema_id": "section7a_skeleton_summary_v0",
        "artifact_status": {"directionality_verdict": "insufficient"},
        "track_b_blockers": [
            "missing_artifact:directionality_delta_payload_v1",
            "missing_artifact:perturb_results_v1",
            "missing_artifact:switch_event_payload_v1",
        ],
        "section12_watchlist": {
            "forward_replay_determinism_insufficient": "warn",
            "quantile_degenerate": "warn",
            "narrative_overreach": "ok",
        },
    }


def _section7b_summary_non_perturb_blockers_only() -> dict:
    return {
        "schema_id": "section7b_populated_summary_v1",
        "artifact_status": {
            "directionality_tables_status": "populated_fail_closed",
            "spark_flow_status": "complete_no_switch_events",
        },
        "track_b_blockers_remaining": [
            "insufficient_bin_support_for_condition_epsilon_history_interaction",
            "uncalibrated_threshold_family:tension_buildup_detection",
        ],
        "section12_watchlist": {
            "missing_delta_types": "ok",
            "insufficient_bin_support": "warn",
            "forward_replay_determinism_insufficient": "warn",
            "narrative_overreach": "ok",
        },
    }


def _sci_summary() -> dict:
    return {
        "schema_id": "sci_cross_landscape_summary_v0",
        "track_b_blockers": [
            "missing_calibrated_stability_gain_artifact",
            "missing_calibrated_budget_cost_artifact",
        ],
        "landscapes": [
            {
                "landscape_id": "cell-1",
                "records": [
                    {
                        "landscape_id": "cell-1",
                        "gic_id": "gic_0",
                        "cluster_index": 0,
                        "sci_status": "insufficient",
                        "missing_assets": ["missing_calibrated_budget_cost_artifact"],
                    },
                    {
                        "landscape_id": "cell-1",
                        "gic_id": "gic_1",
                        "cluster_index": 1,
                        "sci_status": "insufficient",
                        "missing_assets": ["missing_calibrated_budget_cost_artifact"],
                    },
                ],
            },
            {
                "landscape_id": "cell-4",
                "records": [
                    {
                        "landscape_id": "cell-4",
                        "gic_id": "gic_0",
                        "cluster_index": 0,
                        "sci_status": "insufficient",
                        "missing_assets": ["missing_calibrated_budget_cost_artifact"],
                    },
                    {
                        "landscape_id": "cell-4",
                        "gic_id": "gic_1",
                        "cluster_index": 1,
                        "sci_status": "insufficient",
                        "missing_assets": ["missing_calibrated_budget_cost_artifact"],
                    },
                ],
            },
        ],
    }


def _sci_summary_with_computed_row() -> dict:
    payload = _sci_summary()
    payload["track_b_blockers"] = []
    payload["landscapes"][0]["records"][0]["sci_status"] = "complete"
    payload["landscapes"][0]["records"][0]["sci_value"] = 1.25
    payload["landscapes"][0]["records"][0]["sci_low_confidence_reason"] = "cost_below_noise"
    payload["landscapes"][0]["records"][0]["missing_assets"] = []
    return payload


def _predictive_model_metrics(*, policy_id: str = "v20_thresholds_v20b_v4") -> dict:
    return {
        "schema_id": "predictive_model_metrics_v1",
        "threshold_policy_id": policy_id,
        "records": [
            {
                "landscape_id": "cell-1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "predictive_model": {"fit_status": "computed", "model_id": "v20_group_mean_return_distance_l1_v1"},
                "model_metrics": {"sample_count": 12, "mae": 1.1, "rmse": 1.4, "r2": 0.2},
                "model_generalization_ok": "insufficient",
            }
        ],
    }


def _loo_model_metrics(*, policy_id: str = "v20_thresholds_v20b_v4") -> dict:
    return {
        "schema_id": "loo_model_metrics_v1",
        "threshold_policy_id": policy_id,
        "records": [
            {
                "landscape_id": "cell-1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "status": "computed",
                "loo_metrics": {"sample_count": 12, "n_folds": 12, "mae": 1.3, "rmse": 1.6, "r2": 0.1},
                "model_generalization_ok": "insufficient",
            }
        ],
    }


def _dt_meta_synthesis() -> dict:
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
            },
            "window_stability": {
                "dip_positive_stable": {"cell1": True, "cell4": True},
                "control_negative_stable": {"cell1": True, "cell4": True},
                "shift_negative_stable": {"cell1": True, "cell4": True},
            },
        },
    }


def _dt_confidence_layer() -> dict:
    return {
        "schema_id": "v20_dt_collapse_confidence_layer_v1",
        "pair_confidence_rows": [
            {"cell": "cell1", "pair_label": "cell1_dip_vs_control", "confidence_label": "strong_descriptive"},
            {"cell": "cell4", "pair_label": "cell4_dip_vs_shift", "confidence_label": "strong_descriptive"},
        ],
    }


def _dt_hypothesis_assessment() -> dict:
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


def test_section9a_skeleton_outputs_are_conditional_and_non_promoting(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle()
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    cards_payload = _basin_cards()
    section7_payload = _section7a_summary()
    sci_payload = _sci_summary()
    dt_meta_payload = _dt_meta_synthesis()
    dt_conf_payload = _dt_confidence_layer()
    dt_hyp_payload = _dt_hypothesis_assessment()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)
    dt_meta_path = _write_json(tmp_path / "dt_meta.json", dt_meta_payload)
    dt_conf_path = _write_json(tmp_path / "dt_conf.json", dt_conf_payload)
    dt_hyp_path = _write_json(tmp_path / "dt_hyp.json", dt_hyp_payload)

    landscape, typology, conditional, model, summary = s9a.build_section9a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        section7a_summary_payload=section7_payload,
        section7a_summary_path=section7_path,
        sci_summary_payload=sci_payload,
        sci_summary_path=sci_path,
        dt_meta_synthesis_payload=dt_meta_payload,
        dt_meta_synthesis_path=dt_meta_path,
        dt_confidence_payload=dt_conf_payload,
        dt_confidence_path=dt_conf_path,
        dt_hypothesis_payload=dt_hyp_payload,
        dt_hypothesis_path=dt_hyp_path,
    )

    assert landscape["schema_id"] == "section9a_landscape_summary_package_v0"
    assert landscape["gic_record_count"] == 4
    assert landscape["landscape_count"] == 2
    first_row = landscape["landscapes"][0]["records"][0]
    assert first_row["occupancy_share_all_runs"] is not None
    assert first_row["directionality_confirmed"] == "insufficient"
    assert first_row["dt_collapse_context_status"] == "computed"
    assert first_row["dt_collapse_context"]["non_promoting"] is True
    assert first_row["dt_collapse_context"]["context_scope_level"] == "cell_level_shared_across_gics"

    assert typology["schema_id"] == "section9a_typology_recurrence_package_v0"
    assert typology["typology_tag_count"] >= 2
    assert any(item["typology_tag"] == "RB-dominant" for item in typology["recurrence"])
    rb_dom = next(item for item in typology["recurrence"] if item["typology_tag"] == "RB-dominant")
    comparisons = rb_dom["perturb_noisefloor_comparisons"]
    assert set(comparisons["directionality_counts"].keys()) == {"true", "false", "insufficient"}
    assert set(comparisons["redistribution_above_noise_counts"].keys()) == {"true", "false", "insufficient"}
    assert set(comparisons["leakage_classification_counts"].keys()) == {"drift", "structural_leakage", "insufficient"}
    assert set(comparisons["sci_status_counts"].keys()) == {"computed", "insufficient", "pending", "partial_computed"}
    assert isinstance(comparisons["landscape_comparisons"], list)
    assert typology["section11_checks"]["perturb_noisefloor_comparison_fields_present_hard_check_pass"] is True

    assert conditional["schema_id"] == "section9a_conditional_rb_effect_table_v0"
    assert conditional["verdict"] == "insufficient"
    assert conditional["record_count"] == 12
    assert conditional["section11_checks"]["conditional_rb_fail_closed_hard_check_pass"] is True
    assert all(item["delta_rb_on_minus_rb_off"] is None for item in conditional["records"])
    assert all("dt_collapse_context_status" in item for item in conditional["records"])

    assert model["schema_id"] == "section9a_model_diagnostics_status_v0"
    assert model["status"] == "insufficient"
    assert "missing_artifact:loo_model_metrics_v1" in model["missing_assets"]
    assert model["predictive_artifacts_present"] is False
    assert model["loo_artifacts_present"] is False
    assert model["diagnostics_artifact_completeness"] == "insufficient"
    assert model["policy_completeness"] == "insufficient"

    assert summary["schema_id"] == "section9a_synthesis_summary_v0"
    assert summary["global_monotone_rb_claim_suppressed"] is True
    assert summary["artifact_status"]["conditional_rb_effect_table_status"] == "insufficient"
    assert summary["artifact_status"]["dt_collapse_context_status"] == "computed"
    assert summary["section11_checks"]["global_monotone_rb_claim_suppressed_hard_check_pass"] is True
    assert summary["section12_watchlist"]["narrative_overreach"] == "ok"


def test_section9a_rejects_threshold_policy_mismatch(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_other_v1")
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    cards_payload = _basin_cards()
    section7_payload = _section7a_summary()
    sci_payload = _sci_summary()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)

    try:
        _ = s9a.build_section9a_artifacts(
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            redistribution_payload=ledger_payload,
            redistribution_path=ledger_path,
            basin_cards_payload=cards_payload,
            basin_cards_path=cards_path,
            section7a_summary_payload=section7_payload,
            section7a_summary_path=section7_path,
            sci_summary_payload=sci_payload,
            sci_summary_path=sci_path,
        )
    except ValueError as exc:
        assert "Unexpected threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected threshold_policy_id mismatch failure.")


def test_section9a_consumes_section7b_remaining_blockers_without_stale_perturb_missing(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_v20b_v4")
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    ledger_payload["noise_floor_calibration_status"] = "calibrated"
    ledger_payload["missing_assets"] = []
    cards_payload = _basin_cards()
    section7_payload = _section7b_summary_non_perturb_blockers_only()
    sci_payload = _sci_summary()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7b.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)

    _landscape, typology, conditional, _model, summary = s9a.build_section9a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        section7a_summary_payload=section7_payload,
        section7a_summary_path=section7_path,
        sci_summary_payload=sci_payload,
        sci_summary_path=sci_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v4",
    )

    assert "missing_artifact:perturb_results_v1" not in conditional["missing_assets"]
    assert "missing_artifact:directionality_delta_payload_v1" not in conditional["missing_assets"]
    assert summary["section12_watchlist"]["missing_perturb_assets"] == "ok"
    assert "uncalibrated_threshold_family:tension_buildup_detection" in summary["track_b_blockers"]


def test_section9a_prefers_sci_summary_status_when_card_is_insufficient(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_v20b_v4")
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    ledger_payload["noise_floor_calibration_status"] = "calibrated"
    ledger_payload["missing_assets"] = []
    for rec in ledger_payload["records"]:
        rec["lane_labels_available"] = True
        rec["insufficient_reason"] = ""
    cards_payload = _basin_cards()
    section7_payload = _section7b_summary_non_perturb_blockers_only()
    sci_payload = _sci_summary_with_computed_row()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7b.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)

    landscape, _typology, _conditional, _model, _summary = s9a.build_section9a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        section7a_summary_payload=section7_payload,
        section7a_summary_path=section7_path,
        sci_summary_payload=sci_payload,
        sci_summary_path=sci_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v4",
    )

    row = next(
        rec
        for ls in landscape["landscapes"]
        for rec in ls["records"]
        if rec["landscape_id"] == "cell-1" and rec["gic_id"] == "gic_0"
    )
    assert row["sci_status"] == "computed"
    assert row["sci_value"] == 1.25
    assert row["sci_low_confidence_reason"] == "cost_below_noise"
    assert "missing_calibrated_budget_cost_artifact" not in row["missing_assets"]
    assert "missing_artifact:perturb_results_v1" not in row["missing_assets"]


def test_section9a_emits_partial_computed_conditional_rows_when_perturb_cells_exist(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_v20b_v4")
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    ledger_payload["noise_floor_calibration_status"] = "calibrated"
    ledger_payload["missing_assets"] = []
    for rec in ledger_payload["records"]:
        rec["lane_labels_available"] = True
        rec["insufficient_reason"] = ""
        rec["redistribution_above_noise"] = False
        rec["leakage_classification"] = "drift"
    cards_payload = _basin_cards_with_enabled_perturb_and_sci()
    section7_payload = _section7b_summary_non_perturb_blockers_only()
    sci_payload = _sci_summary_with_computed_row()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7b.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)

    _landscape, typology, conditional, _model, summary = s9a.build_section9a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        section7a_summary_payload=section7_payload,
        section7a_summary_path=section7_path,
        sci_summary_payload=sci_payload,
        sci_summary_path=sci_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v4",
    )

    assert conditional["verdict"] == "partial_computed"
    assert conditional["n_computed_records"] >= 1
    computed = [
        row
        for row in conditional["records"]
        if row["landscape_id"] == "cell-1"
        and row["gic_id"] == "gic_1"
        and row["metric_id"] == "return_distance_l1"
        and row["rb_effect_status"] == "computed"
    ]
    assert len(computed) == 2
    first = computed[0]
    assert first["delta_rb_on_minus_rb_off"] is not None
    assert first["stability_gain_rb_off_minus_rb_on"] == -first["delta_rb_on_minus_rb_off"]
    assert first["directionality_confirmed"] == "true"
    assert first["redistribution_above_noise"] is False
    assert first["sci_status"] in {"computed", "complete"}
    assert summary["artifact_status"]["conditional_rb_effect_table_status"] == "partial_computed"
    assert conditional["section11_checks"]["conditional_rb_fail_closed_hard_check_pass"] is True
    assert summary["section11_checks"]["conditional_rb_consistency_hard_check_pass"] is True
    assert conditional["section11_checks"]["computed_rows_unique_key_hard_check_pass"] is True
    assert conditional["section11_checks"]["computed_rows_match_paired_cells_hard_check_pass"] is True
    assert conditional["section11_checks"]["no_mixed_device_source_hard_check_pass"] is True
    for row in conditional["records"]:
        if row["rb_effect_status"] == "insufficient":
            assert row["rb_on_metric_value"] is None
            assert row["rb_off_metric_value"] is None
            assert row["delta_rb_on_minus_rb_off"] is None
            assert row["stability_gain_rb_off_minus_rb_on"] is None
            assert str(row["insufficient_reason"]).strip()
    rb_weak = next(item for item in typology["recurrence"] if item["typology_tag"] == "RB-weak")
    rb_weak_comp = rb_weak["perturb_noisefloor_comparisons"]
    assert rb_weak_comp["directionality_counts"]["true"] == 1
    assert rb_weak_comp["directionality_counts"]["insufficient"] == 1
    assert rb_weak_comp["redistribution_above_noise_counts"]["false"] == 1
    assert rb_weak_comp["redistribution_above_noise_counts"]["insufficient"] == 1
    assert rb_weak_comp["sci_status_counts"]["computed"] == 1


def test_section9a_consumes_predictive_and_loo_artifacts_non_promoting_when_uncalibrated(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_v20b_v4")
    assignments_payload = _assignments()
    ledger_payload = _redistribution_ledger()
    cards_payload = _basin_cards()
    section7_payload = _section7b_summary_non_perturb_blockers_only()
    sci_payload = _sci_summary_with_computed_row()
    predictive_payload = _predictive_model_metrics(policy_id="v20_thresholds_v20b_v4")
    loo_payload = _loo_model_metrics(policy_id="v20_thresholds_v20b_v4")

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    cards_path = _write_json(tmp_path / "cards.json", cards_payload)
    section7_path = _write_json(tmp_path / "section7b.json", section7_payload)
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)
    predictive_path = _write_json(tmp_path / "predictive.json", predictive_payload)
    loo_path = _write_json(tmp_path / "loo.json", loo_payload)

    _landscape, _typology, _conditional, model, summary = s9a.build_section9a_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        basin_cards_payload=cards_payload,
        basin_cards_path=cards_path,
        section7a_summary_payload=section7_payload,
        section7a_summary_path=section7_path,
        sci_summary_payload=sci_payload,
        sci_summary_path=sci_path,
        predictive_model_payload=predictive_payload,
        predictive_model_path=predictive_path,
        loo_model_payload=loo_payload,
        loo_model_path=loo_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v4",
    )

    assert model["status"] == "complete"
    assert model["n_predictive_rows_computed"] == 1
    assert model["n_loo_rows_computed"] == 1
    assert model["model_generalization_ok"] == "insufficient"
    assert model["predictive_artifacts_present"] is True
    assert model["loo_artifacts_present"] is True
    assert model["diagnostics_artifact_completeness"] == "complete"
    assert model["policy_completeness"] == "insufficient"
    assert "missing_artifact:predictive_model_metrics_v1" not in model["missing_assets"]
    assert "missing_artifact:loo_model_metrics_v1" not in model["missing_assets"]
    assert "uncalibrated_threshold_family:model_generalization_thresholds" in model["missing_assets"]
    assert summary["artifact_status"]["model_diagnostics_status"] == "complete"
    assert summary["artifact_status"]["model_diagnostics_artifact_completeness"] == "complete"
    assert summary["artifact_status"]["model_diagnostics_policy_completeness"] == "insufficient"
    assert "uncalibrated_threshold_family:model_generalization_thresholds" in summary["track_b_blockers"]
