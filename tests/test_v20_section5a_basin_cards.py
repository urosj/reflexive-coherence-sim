from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_guardrails as guardrails  # noqa: E402
import v20_section5a_basin_cards as s5a  # noqa: E402


def _feature_row(*, row_id: str, seed: int, degenerate_local: bool = False) -> dict:
    base = float(seed)
    return {
        "row_id": row_id,
        "pairing_key": {"landscape_id": "cell1", "seed": seed, "envelope_hash": "env-a"},
        "features": {
            "A_rb_injection_witness": 0.1 + 0.01 * base,
            "B_rb_alignment_axis": -0.2 - 0.01 * base,
            "C_geometry_proxy": 0.3 + 0.02 * base,
            "D_activity_proxy": 0.4 + 0.03 * base,
            "E_volatility_proxy": 0.5 + 0.04 * base,
        },
        "scaled_features": {
            "A_rb_injection_witness": 0.01 + 0.001 * base,
            "B_rb_alignment_axis": -0.02 - 0.001 * base,
            "C_geometry_proxy": 0.03 + 0.002 * base,
            "D_activity_proxy": 0.04 + 0.003 * base,
            "E_volatility_proxy": 0.05 + 0.004 * base,
        },
        "history_depth": {
            "basin_geom_accum_tail200_norm_rb_on": 0.001 + 0.0001 * base,
            "basin_geom_accum_tail200_norm_rb_off": 0.0009 + 0.0001 * base,
            "basin_geom_accum_tail200_norm_delta_on_minus_off": 0.0001,
            "rb_injection_accum_tail200_norm_delta_on_minus_off": 1.0e-10 + 1.0e-12 * base,
            "history_metric_degenerate_local": bool(degenerate_local),
        },
    }


def _feature_manifest(rows: list[dict], *, history_metric_degenerate: bool = False) -> dict:
    return {
        "schema_id": "gic_feature_manifest_v1",
        "feature_rows": rows,
        "feature_vector_version_id": "gic_feature_vec_v0",
        "feature_contract_version_id": "v20_gic_feature_vector_contract_v1",
        "feature_vector_columns": [
            "A_rb_injection_witness",
            "B_rb_alignment_axis",
            "C_geometry_proxy",
            "D_activity_proxy",
            "E_volatility_proxy",
        ],
        "window_policy": {"window_policy_id": "v20_window_policy_tail200_early200_v1"},
        "basin_geom_accum_policy_id": "v20_geom_accum_detg_log10_absdiffsum_tail200_v1",
        "rb_injection_accum_policy_id": "v20_rb_injection_sum_tail200_v1",
        "history_metric_validity": {"history_metric_degenerate": bool(history_metric_degenerate)},
    }


def _assignments(row_ids: list[str], *, quantile_degenerate: bool = True) -> dict:
    rows = []
    for idx, row_id in enumerate(row_ids):
        rows.append(
            {
                "row_id": row_id,
                "gic_id": "gic_0",
                "cluster_index": 0,
                "typology_tags": ["geometry-stable", "RB-weak"],
                "fallback_bucket": "fallback_low" if idx % 2 == 0 else "fallback_mid",
                "pairing_key": {"landscape_id": "cell1", "seed": idx + 1, "envelope_hash": "env-a"},
            }
        )
    return {
        "schema_id": "gic_assignments_v1",
        "clustering_algo_id": "deterministic_kmeans_farthest_point_v1",
        "section2_cluster_policy_id": "v20_section2_clustering_policy_v1",
        "cluster_support_policy_id": "v20_cluster_support_watch_min_size_v1",
        "typology_tag_policy_id": "v20_typology_tag_rules_landscape_median_thresholds_v1",
        "feature_vector_columns": [
            "A_rb_injection_witness",
            "B_rb_alignment_axis",
            "C_geometry_proxy",
            "D_activity_proxy",
            "E_volatility_proxy",
        ],
        "min_cluster_support": 3,
        "landscapes": [
            {
                "landscape_id": "cell1",
                "selected_k": 1,
                "quantile_guardrail": {"quantile_degenerate": bool(quantile_degenerate)},
                "assignments": rows,
            }
        ],
    }


def _stability(*, low_support: bool = True) -> dict:
    return {
        "schema_id": "gic_stability_summary_v1",
        "stability_hash_sha256": "sha256:test",
        "landscapes": [
            {
                "landscape_id": "cell1",
                "low_support_clusters": ([{"gic_id": "gic_0", "cluster_index": 0, "cluster_size": 2}] if low_support else []),
            }
        ],
    }


def _threshold_bundle(*, n_min: int = 10) -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "model_generalization_ok": "insufficient",
            "boundary_sensitive": "insufficient",
        },
        "threshold_families": {
            "history_stratification_validity": {"n_min_stratification": int(n_min)},
            "tension_buildup_detection": {
                "calibration_status": "insufficient",
                "insufficient_reason": "missing tension calibration assets",
            },
        },
    }


def _threshold_bundle_enabled() -> dict:
    payload = _threshold_bundle(n_min=10)
    payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    payload["threshold_values_hash_sha256"] = "sha256:enabled"
    payload["threshold_families"]["directionality_materiality"] = {
        "calibration_status": "calibrated",
        "family_policy_id": "v20_directionality_materiality_policy_v1",
    }
    payload["threshold_families"]["noise_floor_classification"] = {
        "calibration_status": "calibrated",
        "family_policy_id": "v20_noise_floor_classification_policy_v1",
    }
    payload["threshold_families"]["stability_gain_policy"] = {
        "calibration_status": "calibrated",
        "family_policy_id": "v20_stability_gain_policy_v1",
    }
    payload["threshold_families"]["model_generalization_thresholds"] = {
        "calibration_status": "insufficient",
        "family_policy_id": "v20_model_generalization_policy_v1",
    }
    return payload


def _guardrail_a() -> dict:
    rec = {
        "landscape_id": "cell1",
        "gic_id": "gic_0",
        "cluster_index": 0,
        "row_count": 2,
        "directionality_confirmed": "insufficient",
        "directionality_basis": "insufficient: missing perturb-and-return calibration tranche artifacts",
        "directionality_calibration_status": "insufficient",
        "directionality_threshold_policy_id": "v20_thresholds_v20b_v1",
        "directionality_effect_size": {},
        "insufficient_reason": "missing perturb-and-return calibration tranche artifacts",
    }
    return {
        "schema_id": "v20_guardrailA_directionality_compliance_v1",
        "verdict": "insufficient",
        "missing_assets": ["missing_artifact:perturb_return_metrics_v1"],
        "basin_card_directionality_contract": {
            "default_record": dict(rec),
            "records": [dict(rec)],
        },
    }


def _guardrail_b() -> dict:
    return {
        "schema_id": "v20_guardrailB_terminology_compliance_v1",
        "defaults": {"basin_type": "geometric_identity_cluster", "spatial_basin_evidence": "none"},
        "per_gic_defaults": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "basin_type": "geometric_identity_cluster",
                "spatial_basin_evidence": "none",
            }
        ],
    }


def _guardrail_c() -> dict:
    return {
        "schema_id": "v20_guardrailC_noisefloor_leakage_compliance_v1",
        "force_insufficient_due_missing_noise_floor_assets": True,
        "per_gic_defaults": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "budget_proxy_name": "insufficient_missing_noise_floor",
                "rb_off_noise_band": {"lower": None, "upper": None},
                "redistribution_above_noise": "insufficient",
                "leakage_classification": "insufficient",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
            }
        ],
    }


def _ledger() -> dict:
    return {
        "schema_id": "redistribution_ledger_v0",
        "noise_floor_calibration_status": "insufficient",
        "occupancy_shift_status": "insufficient",
        "records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "budget_proxy_name": "post_core_pre_closure.C_mass",
                "insufficient_reason": "section4a_skeleton_no_noise_floor_band",
            }
        ],
    }


def _ledger_enabled() -> dict:
    payload = _ledger()
    payload["schema_id"] = "redistribution_ledger_v1"
    payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    payload["threshold_values_hash_sha256"] = "sha256:enabled"
    payload["noise_floor_calibration_status"] = "calibrated"
    payload["occupancy_shift_status"] = "computed"
    payload["missing_assets"] = []
    payload["records"] = [
        {
            "landscape_id": "cell1",
            "gic_id": "gic_0",
            "cluster_index": 0,
            "budget_proxy_name": "post_core_pre_closure.C_mass",
            "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
            "redistribution_above_noise": False,
            "leakage_classification": "drift",
            "spark_cooccurs": False,
            "geometry_destabilization_cooccurs": False,
            "frozen_regime_cooccurs": False,
            "insufficient_reason": "",
            "sim_device_class": "cuda",
            "threshold_policy_id": "v20_thresholds_v20b_v5",
        }
    ]
    return payload


def _directionality_tables() -> dict:
    return {
        "schema_id": "directionality_tables_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "n_runs_in_gic": 12,
                "directionality_verdict": "true",
                "directionality_basis": "calibrated: synthetic test basis",
                "directionality_calibration_status": "calibrated",
                "directionality_computable": True,
                "directionality_effect_summary": {
                    "metric_id": "return_distance_l1",
                    "effect_size_threshold_abs": 0.01,
                },
                "delta_type_tables": {},
                "attempted_delta_types": ["delta_random", "delta_proxy_aligned"],
                "missing_assets": [],
            }
        ],
    }


def _spark_flow() -> dict:
    return {
        "schema_id": "spark_flow_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "spark_flow_status": "complete_no_switch_events",
        "landscapes": [{"landscape_id": "cell1", "status": "complete_no_switch_events", "edges": [], "nodes": []}],
    }


def _pre_switch_tension() -> dict:
    return {
        "schema_id": "pre_switch_tension_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "tension_build_up_detected": "insufficient",
                "tension_calibration_status": "insufficient",
                "pre_switch_tension_profile": [],
                "insufficient_reason": "uncalibrated tension family",
                "missing_assets": ["uncalibrated_threshold_family:tension_buildup_detection"],
            }
        ],
    }


def _history_stratification() -> dict:
    return {
        "schema_id": "gic_history_stratification_report_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "n_runs_in_gic": 12,
                "history_stratification_status": "complete",
                "status_reason": "eligible and populated",
                "history_metric_degenerate": False,
                "condition_epsilon_history_cells": [],
                "delta_delta_interaction": 0.0,
                "interaction_verdict": "pending_calibrated_directionality",
                "missing_assets": [],
            }
        ],
    }


def _perturb_return_metrics(*, mixed_device: bool = False) -> dict:
    device_b = "cpu" if mixed_device else "cuda"
    return {
        "schema_id": "perturb_return_metrics_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "records": [
            {
                "run_id": "run-a",
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "delta_type": "delta_random",
                "epsilon_label": "eps_mid",
                "lane": "RB_on",
                "return_distance_l1": 1.0,
                "device_class": "cuda",
            },
            {
                "run_id": "run-b",
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "delta_type": "delta_random",
                "epsilon_label": "eps_mid",
                "lane": "RB_off",
                "return_distance_l1": 1.2,
                "device_class": device_b,
            },
            {
                "run_id": "run-c",
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "delta_type": "delta_proxy_aligned",
                "epsilon_label": "eps_mid",
                "lane": "RB_on",
                "return_distance_l1": 0.9,
                "device_class": "cuda",
            },
            {
                "run_id": "run-d",
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "delta_type": "delta_proxy_aligned",
                "epsilon_label": "eps_mid",
                "lane": "RB_off",
                "return_distance_l1": 1.1,
                "device_class": device_b,
            },
        ],
    }


def _sci_v1() -> dict:
    return {
        "schema_id": "sci_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "sci_status": "computed",
                "sci_value": -1.5,
                "missing_assets": [],
                "sci_non_optimization_note": "SCI is descriptive coupling, not an optimization objective.",
                "sci_definition_id": "v20_sci_definition_v1",
                "sci_formula": "SCI = StabilityGain / (abs(Cost)+epsilon)",
                "epsilon_policy_id": "v20_sci_epsilon_policy_v1",
                "epsilon_value": 1.0e-9,
                "stability_gain_source_ref": "stability.json#row",
                "cost_source_ref": "ledger.json#row",
                "stability_gain_source_hash_sha256": "sha256:stability",
                "cost_source_hash_sha256": "sha256:ledger",
                "cost_noise_qualification": "below_noise",
                "sci_low_confidence_reason": "cost_below_noise",
            }
        ],
    }


def _stability_gain_summary() -> dict:
    return {
        "schema_id": "v20_stability_gain_calibration_report_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v5",
        "threshold_values_hash_sha256": "sha256:enabled",
        "stability_gain_records": [
            {
                "landscape_id": "cell1",
                "gic_id": "gic_0",
                "status": "computed",
                "stability_gain_over_eps_median": 0.25,
                "stability_gain_over_eps_mean": 0.24,
                "n_eligible_cells": 2,
                "insufficient_reason": "",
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
            "evaluability": {"cell1_routeb_informative": True},
            "window_stability": {
                "dip_positive_stable": {"cell1": True},
                "control_negative_stable": {"cell1": True},
                "shift_negative_stable": {"cell1": True},
            },
        },
    }


def _dt_confidence_layer() -> dict:
    return {
        "schema_id": "v20_dt_collapse_confidence_layer_v1",
        "pair_confidence_rows": [
            {
                "cell": "cell1",
                "pair_label": "cell1_dip_vs_control",
                "confidence_label": "strong_descriptive",
            }
        ],
    }


def _dt_hypothesis_assessment() -> dict:
    return {
        "schema_id": "v20_dt_collapse_hypothesis_assessment_v1",
        "pair_rows": [
            {
                "packet_a": "cell1_t500",
                "packet_b": "cell1_t600",
                "label": "cell1 anchor shift",
                "hypothesis_tag": "H1_collapse_adjacent_coupling_candidate",
            }
        ],
    }


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_section5a_card_is_fail_closed_and_has_required_fields(tmp_path: Path) -> None:
    row_ids = ["cell1__seed1__env", "cell1__seed2__env"]
    feature_rows = [_feature_row(row_id=row_ids[0], seed=1), _feature_row(row_id=row_ids[1], seed=2)]
    feature_payload = _feature_manifest(feature_rows)
    assignments_payload = _assignments(row_ids, quantile_degenerate=True)
    stability_payload = _stability(low_support=True)
    bundle_payload = _threshold_bundle(n_min=10)
    g3a_payload = _guardrail_a()
    g3b_payload = _guardrail_b()
    g3c_payload = _guardrail_c()
    ledger_payload = _ledger()

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)
    bundle_path = _write_json(tmp_path / "bundle.json", bundle_payload)
    g3a_path = _write_json(tmp_path / "g3a.json", g3a_payload)
    g3b_path = _write_json(tmp_path / "g3b.json", g3b_payload)
    g3c_path = _write_json(tmp_path / "g3c.json", g3c_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)

    cards, summary = s5a.build_basin_card_artifacts(
        feature_manifest_payload=feature_payload,
        feature_manifest_path=feature_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        threshold_bundle_payload=bundle_payload,
        threshold_bundle_path=bundle_path,
        guardrail_a_payload=g3a_payload,
        guardrail_a_path=g3a_path,
        guardrail_b_payload=g3b_payload,
        guardrail_b_path=g3b_path,
        guardrail_c_payload=g3c_payload,
        guardrail_c_path=g3c_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
    )
    assert len(cards) == 1
    card = cards[0]
    guardrails.assert_basin_card_guardrail_fields(card)
    assert card["history_stratification_status"] == "insufficient_data"
    assert card["model_generalization_ok"] == "insufficient"
    assert card["directionality_confirmed"] == "insufficient"
    assert card["budget_proxy_name"] == "post_core_pre_closure.C_mass"
    assert card["quantile_degenerate"] is True
    assert card["low_support_cluster"] is True
    assert summary["section11_checks"]["history_support_rule_hard_check_pass"] is True
    assert summary["section11_checks"]["directionality_fail_closed_hard_check_pass"] is True


def test_section5a_history_status_pending_when_support_sufficient(tmp_path: Path) -> None:
    row_ids = [f"cell1__seed{i}__env" for i in range(1, 11)]
    feature_rows = [_feature_row(row_id=row_id, seed=i) for i, row_id in enumerate(row_ids, start=1)]
    feature_payload = _feature_manifest(feature_rows, history_metric_degenerate=False)
    assignments_payload = _assignments(row_ids, quantile_degenerate=False)
    stability_payload = _stability(low_support=False)
    bundle_payload = _threshold_bundle(n_min=10)
    g3a_payload = _guardrail_a()
    g3b_payload = _guardrail_b()
    g3c_payload = _guardrail_c()
    ledger_payload = _ledger()

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)
    bundle_path = _write_json(tmp_path / "bundle.json", bundle_payload)
    g3a_path = _write_json(tmp_path / "g3a.json", g3a_payload)
    g3b_path = _write_json(tmp_path / "g3b.json", g3b_payload)
    g3c_path = _write_json(tmp_path / "g3c.json", g3c_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)

    cards, _ = s5a.build_basin_card_artifacts(
        feature_manifest_payload=feature_payload,
        feature_manifest_path=feature_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        threshold_bundle_payload=bundle_payload,
        threshold_bundle_path=bundle_path,
        guardrail_a_payload=g3a_payload,
        guardrail_a_path=g3a_path,
        guardrail_b_payload=g3b_payload,
        guardrail_b_path=g3b_path,
        guardrail_c_payload=g3c_payload,
        guardrail_c_path=g3c_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
    )
    assert len(cards) == 1
    assert cards[0]["n_runs_in_gic"] == 10
    assert cards[0]["history_metric_degenerate"] is False
    assert cards[0]["history_stratification_status"] == "pending"


def test_section5a_prefers_guardrail_c_evaluated_records_when_available(tmp_path: Path) -> None:
    row_ids = ["cell1__seed1__env", "cell1__seed2__env"]
    feature_rows = [_feature_row(row_id=row_ids[0], seed=1), _feature_row(row_id=row_ids[1], seed=2)]
    feature_payload = _feature_manifest(feature_rows)
    assignments_payload = _assignments(row_ids, quantile_degenerate=True)
    stability_payload = _stability(low_support=True)
    bundle_payload = _threshold_bundle(n_min=10)
    g3a_payload = _guardrail_a()
    g3b_payload = _guardrail_b()
    g3c_payload = _guardrail_c()
    g3c_payload["evaluated_redistribution_records"] = [
        {
            "landscape_id": "cell1",
            "gic_id": "gic_0",
            "budget_proxy_name": "post_core_pre_closure.C_mass",
            "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
            "redistribution_above_noise": True,
            "leakage_classification": "drift",
            "spark_cooccurs": False,
            "geometry_destabilization_cooccurs": False,
            "frozen_regime_cooccurs": False,
        }
    ]
    ledger_payload = _ledger()
    ledger_payload["noise_floor_calibration_status"] = "calibrated"

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)
    bundle_path = _write_json(tmp_path / "bundle.json", bundle_payload)
    g3a_path = _write_json(tmp_path / "g3a.json", g3a_payload)
    g3b_path = _write_json(tmp_path / "g3b.json", g3b_payload)
    g3c_path = _write_json(tmp_path / "g3c.json", g3c_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)

    cards, _ = s5a.build_basin_card_artifacts(
        feature_manifest_payload=feature_payload,
        feature_manifest_path=feature_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        threshold_bundle_payload=bundle_payload,
        threshold_bundle_path=bundle_path,
        guardrail_a_payload=g3a_payload,
        guardrail_a_path=g3a_path,
        guardrail_b_payload=g3b_payload,
        guardrail_b_path=g3b_path,
        guardrail_c_payload=g3c_payload,
        guardrail_c_path=g3c_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
    )
    assert len(cards) == 1
    assert cards[0]["redistribution_above_noise"] is True
    assert cards[0]["leakage_classification"] == "drift"


def test_section5b_build_enabled_populates_computed_blocks(tmp_path: Path) -> None:
    row_ids = [f"cell1__seed{i}__env" for i in range(1, 13)]
    feature_rows = [_feature_row(row_id=row_id, seed=i) for i, row_id in enumerate(row_ids, start=1)]
    feature_payload = _feature_manifest(feature_rows, history_metric_degenerate=False)
    assignments_payload = _assignments(row_ids, quantile_degenerate=False)
    stability_payload = _stability(low_support=False)
    bundle_payload = _threshold_bundle_enabled()
    g3a_payload = _guardrail_a()
    g3a_payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    g3b_payload = _guardrail_b()
    g3c_payload = _guardrail_c()
    g3c_payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    ledger_payload = _ledger_enabled()

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)
    bundle_path = _write_json(tmp_path / "bundle.json", bundle_payload)
    g3a_path = _write_json(tmp_path / "g3a.json", g3a_payload)
    g3b_path = _write_json(tmp_path / "g3b.json", g3b_payload)
    g3c_path = _write_json(tmp_path / "g3c.json", g3c_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    directionality_payload = _directionality_tables()
    directionality_path = _write_json(tmp_path / "directionality.json", directionality_payload)
    spark_payload = _spark_flow()
    spark_path = _write_json(tmp_path / "spark.json", spark_payload)
    tension_payload = _pre_switch_tension()
    tension_path = _write_json(tmp_path / "tension.json", tension_payload)
    history_payload = _history_stratification()
    history_path = _write_json(tmp_path / "history.json", history_payload)
    perturb_payload = _perturb_return_metrics(mixed_device=False)
    perturb_path = _write_json(tmp_path / "perturb.json", perturb_payload)
    sci_payload = _sci_v1()
    sci_path = _write_json(tmp_path / "sci.json", sci_payload)
    stability_gain_payload = _stability_gain_summary()
    stability_gain_path = _write_json(tmp_path / "stability_gain.json", stability_gain_payload)
    dt_meta_payload = _dt_meta_synthesis()
    dt_meta_path = _write_json(tmp_path / "dt_meta.json", dt_meta_payload)
    dt_conf_payload = _dt_confidence_layer()
    dt_conf_path = _write_json(tmp_path / "dt_conf.json", dt_conf_payload)
    dt_hyp_payload = _dt_hypothesis_assessment()
    dt_hyp_path = _write_json(tmp_path / "dt_hyp.json", dt_hyp_payload)

    cards, summary = s5a.build_basin_card_enabled_artifacts(
        feature_manifest_payload=feature_payload,
        feature_manifest_path=feature_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        threshold_bundle_payload=bundle_payload,
        threshold_bundle_path=bundle_path,
        guardrail_a_payload=g3a_payload,
        guardrail_a_path=g3a_path,
        guardrail_b_payload=g3b_payload,
        guardrail_b_path=g3b_path,
        guardrail_c_payload=g3c_payload,
        guardrail_c_path=g3c_path,
        redistribution_payload=ledger_payload,
        redistribution_path=ledger_path,
        directionality_payload=directionality_payload,
        directionality_path=directionality_path,
        spark_payload=spark_payload,
        spark_path=spark_path,
        pre_switch_tension_payload=tension_payload,
        pre_switch_tension_path=tension_path,
        history_strat_payload=history_payload,
        history_strat_path=history_path,
        perturb_return_payload=perturb_payload,
        perturb_return_path=perturb_path,
        sci_payload=sci_payload,
        sci_path=sci_path,
        stability_gain_payload=stability_gain_payload,
        stability_gain_path=stability_gain_path,
        dt_meta_synthesis_payload=dt_meta_payload,
        dt_meta_synthesis_path=dt_meta_path,
        dt_confidence_payload=dt_conf_payload,
        dt_confidence_path=dt_conf_path,
        dt_hypothesis_payload=dt_hyp_payload,
        dt_hypothesis_path=dt_hyp_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v5",
    )

    assert len(cards) == 1
    card = cards[0]
    guardrails.assert_basin_card_guardrail_fields(card)
    assert card["schema_id"] == "v20_basin_card_v1"
    assert card["directionality_confirmed"] == "true"
    assert card["directionality"]["status"] == "computed"
    assert card["redistribution_noise_floor"]["status"] == "computed"
    assert card["history_stratification"]["status"] == "computed"
    assert card["perturb_and_return"]["status"] == "computed"
    assert card["SCI"]["status"] == "computed"
    assert card["SCI"]["value"] == -1.5
    assert card["pre_switch_tension"]["status"] == "insufficient"
    assert card["dt_collapse_context"]["status"] == "computed"
    assert card["dt_collapse_context"]["routeb_informative"] is True
    assert card["dt_collapse_context"]["context_scope_level"] == "cell_level_shared_across_gics"
    assert "strong_descriptive" in card["dt_collapse_context"]["confidence_labels"]
    assert summary["schema_id"] == "v20_basin_cards_summary_v1"
    assert summary["section11_checks"]["no_promote_without_calibrated_family_hard_check_pass"] is True
    assert summary["section11_checks"]["no_silent_skip_hard_check_pass"] is True
    assert summary["dt_collapse_context_status_counts"]["computed"] == 1


def test_section5b_fails_on_threshold_policy_mismatch(tmp_path: Path) -> None:
    row_ids = ["cell1__seed1__env", "cell1__seed2__env"]
    feature_rows = [_feature_row(row_id=row_ids[0], seed=1), _feature_row(row_id=row_ids[1], seed=2)]
    feature_payload = _feature_manifest(feature_rows)
    assignments_payload = _assignments(row_ids, quantile_degenerate=False)
    stability_payload = _stability(low_support=False)
    bundle_payload = _threshold_bundle_enabled()
    g3a_payload = _guardrail_a()
    g3a_payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    g3b_payload = _guardrail_b()
    g3c_payload = _guardrail_c()
    g3c_payload["threshold_policy_id"] = "v20_thresholds_v20b_v5"
    ledger_payload = _ledger_enabled()
    bad_directionality = _directionality_tables()
    bad_directionality["threshold_policy_id"] = "v20_thresholds_v20b_v4"

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    stability_path = _write_json(tmp_path / "stability.json", stability_payload)
    bundle_path = _write_json(tmp_path / "bundle.json", bundle_payload)
    g3a_path = _write_json(tmp_path / "g3a.json", g3a_payload)
    g3b_path = _write_json(tmp_path / "g3b.json", g3b_payload)
    g3c_path = _write_json(tmp_path / "g3c.json", g3c_payload)
    ledger_path = _write_json(tmp_path / "ledger.json", ledger_payload)
    directionality_path = _write_json(tmp_path / "directionality.json", bad_directionality)
    spark_path = _write_json(tmp_path / "spark.json", _spark_flow())
    tension_path = _write_json(tmp_path / "tension.json", _pre_switch_tension())
    history_path = _write_json(tmp_path / "history.json", _history_stratification())
    perturb_path = _write_json(tmp_path / "perturb.json", _perturb_return_metrics())
    sci_path = _write_json(tmp_path / "sci.json", _sci_v1())
    stability_gain_path = _write_json(tmp_path / "stability_gain.json", _stability_gain_summary())

    try:
        _ = s5a.build_basin_card_enabled_artifacts(
            feature_manifest_payload=feature_payload,
            feature_manifest_path=feature_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            stability_payload=stability_payload,
            stability_path=stability_path,
            threshold_bundle_payload=bundle_payload,
            threshold_bundle_path=bundle_path,
            guardrail_a_payload=g3a_payload,
            guardrail_a_path=g3a_path,
            guardrail_b_payload=g3b_payload,
            guardrail_b_path=g3b_path,
            guardrail_c_payload=g3c_payload,
            guardrail_c_path=g3c_path,
            redistribution_payload=ledger_payload,
            redistribution_path=ledger_path,
            directionality_payload=bad_directionality,
            directionality_path=directionality_path,
            spark_payload=_spark_flow(),
            spark_path=spark_path,
            pre_switch_tension_payload=_pre_switch_tension(),
            pre_switch_tension_path=tension_path,
            history_strat_payload=_history_stratification(),
            history_strat_path=history_path,
            perturb_return_payload=_perturb_return_metrics(),
            perturb_return_path=perturb_path,
            sci_payload=_sci_v1(),
            sci_path=sci_path,
            stability_gain_payload=_stability_gain_summary(),
            stability_gain_path=stability_gain_path,
            expected_threshold_policy_id="v20_thresholds_v20b_v5",
        )
    except ValueError as exc:
        assert "threshold_policy_id mismatch" in str(exc)
    else:
        raise AssertionError("Expected threshold policy mismatch failure")
