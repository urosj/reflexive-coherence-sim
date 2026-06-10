from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_guardrails as guardrails  # noqa: E402
import v20_section2b_thresholds as s2b  # noqa: E402


def _fixture_feature_manifest() -> dict:
    rows = []
    for i in range(1, 5):
        rows.append(
            {
                "row_id": f"alpha__seed{i:08d}__h",
                "pairing_key": {"landscape_id": "alpha", "seed": i, "envelope_hash": "h"},
                "features": {"D_activity_proxy": 0.0 if i <= 2 else 0.1},
                "history_depth": {"basin_geom_accum_tail200_norm_rb_off": 1e-3 + i * 1e-5},
                "sources": {"summary_json": f"/tmp/alpha_{i}.json"},
            }
        )
    for i in range(1, 5):
        rows.append(
            {
                "row_id": f"beta__seed{i:08d}__h",
                "pairing_key": {"landscape_id": "beta", "seed": i, "envelope_hash": "h"},
                "features": {"D_activity_proxy": float(i)},
                "history_depth": {"basin_geom_accum_tail200_norm_rb_off": 2e-3 + i * 2e-5},
                "sources": {"summary_json": f"/tmp/beta_{i}.json"},
            }
        )
    return {"schema_id": "gic_feature_manifest_v1", "feature_rows": rows}


def _fixture_assignments() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "min_cluster_support": 3,
        "landscapes": [
            {
                "landscape_id": "alpha",
                "assignments": [
                    {"cluster_index": 0},
                    {"cluster_index": 0},
                    {"cluster_index": 0},
                    {"cluster_index": 1},
                ],
            },
            {
                "landscape_id": "beta",
                "assignments": [
                    {"cluster_index": 0},
                    {"cluster_index": 0},
                    {"cluster_index": 1},
                    {"cluster_index": 1},
                ],
            },
        ],
    }


def _fixture_stability() -> dict:
    return {"schema_id": "gic_stability_summary_v1", "min_cluster_support": 3, "landscapes": []}


def _fixture_perturb_results() -> dict:
    return {
        "schema_id": "perturb_results_v1",
        "run_count": 8,
        "records": [{"run_id": f"r{i}"} for i in range(8)],
    }


def _fixture_perturb_return_metrics() -> dict:
    rows = []
    for eps, on_vals, off_vals in (
        ("eps_small", [0.12, 0.11, 0.10, 0.13], [0.08, 0.09, 0.07, 0.08]),
        ("eps_mid", [0.16, 0.15, 0.17, 0.14], [0.10, 0.11, 0.09, 0.10]),
    ):
        for idx, value in enumerate(on_vals):
            rows.append(
                {
                    "run_id": f"{eps}__RB_on__{idx}",
                    "lane": "RB_on",
                    "delta_type": "delta_random",
                    "epsilon_label": eps,
                    "return_distance_l1": float(value),
                }
            )
        for idx, value in enumerate(off_vals):
            rows.append(
                {
                    "run_id": f"{eps}__RB_off__{idx}",
                    "lane": "RB_off",
                    "delta_type": "delta_random",
                    "epsilon_label": eps,
                    "return_distance_l1": float(value),
                }
            )
    return {"schema_id": "perturb_return_metrics_v1", "record_count": len(rows), "records": rows}


def _fixture_dual_delta_perturb_results() -> dict:
    rows = []
    for delta_type in ("delta_random", "delta_proxy_aligned"):
        for eps in ("eps_small", "eps_mid"):
            for lane in ("RB_on", "RB_off"):
                for seed in (11, 17, 23, 29):
                    run_id = f"{eps}__{delta_type}__{lane}__{seed}"
                    row = {
                        "run_id": run_id,
                        "delta_type": delta_type,
                        "epsilon_label": eps,
                        "lane": lane,
                    }
                    if delta_type == "delta_proxy_aligned":
                        row["delta_proxy_alignment_basis"] = "unit(centered_C0); no_gradient_surface"
                        row["proxy_vector_norm"] = 6.0 + (seed / 100.0)
                        row["proxy_vector_hash_sha256"] = f"sha256:proxy{seed:02d}"
                        row["proxy_alignment_score"] = 1.0
                        row["proxy_alignment_note"] = "Proxy aligned; not gradient aligned."
                    rows.append(row)
    return {"schema_id": "perturb_results_v1", "run_count": len(rows), "records": rows}


def _fixture_dual_delta_perturb_return_metrics() -> dict:
    rows = []
    # lane-level delta effects by epsilon:
    # eps_small: on=0.03, off=0.00 -> ddelta=0.03
    # eps_mid:   on=0.04, off=0.01 -> ddelta=0.03
    base_by_lane = {
        "RB_on": {"eps_small": 0.100, "eps_mid": 0.120},
        "RB_off": {"eps_small": 0.080, "eps_mid": 0.090},
    }
    delta_offsets = {
        "delta_random": {"RB_on": 0.000, "RB_off": 0.000},
        "delta_proxy_aligned": {"RB_on": 0.030, "RB_off": 0.010},
    }
    for delta_type in ("delta_random", "delta_proxy_aligned"):
        for eps in ("eps_small", "eps_mid"):
            for lane in ("RB_on", "RB_off"):
                for idx, seed in enumerate((11, 17, 23, 29)):
                    jitter = (idx - 1.5) * 0.001
                    value = base_by_lane[lane][eps] + delta_offsets[delta_type][lane] + jitter
                    rows.append(
                        {
                            "run_id": f"{eps}__{delta_type}__{lane}__{seed}",
                            "lane": lane,
                            "delta_type": delta_type,
                            "epsilon_label": eps,
                            "return_distance_l1": float(value),
                        }
                    )
    return {"schema_id": "perturb_return_metrics_v1", "record_count": len(rows), "records": rows}


def _fixture_budget_proxy_discovery_status() -> dict:
    return {
        "schema_id": "budget_proxy_discovery_status_v1",
        "selected_budget_proxy_status": "selected",
        "selected_budget_proxy": {
            "proxy_name": "post_core_pre_closure.C_mass",
            "source_surface": "telemetry_jsonl",
            "stage": "post_core_pre_closure",
            "key": "C_mass",
            "usable_full_coverage": True,
        },
        "provisional_budget_proxy_diagnostics_rb_off": {
            "status": "ok",
            "rb_off_run_count": 8,
            "evaluated_run_count": 8,
            "median_tail_drift_per_run": 1.2,
            "median_tail_abs_drift_per_run": 1.2,
            "p95_tail_volatility_per_run": 0.2,
            "rb_off_landscape_diagnostics": [
                {
                    "landscape_id": "alpha",
                    "evaluated_run_count": 4,
                    "p95_tail_volatility_per_run": 0.18,
                },
                {
                    "landscape_id": "beta",
                    "evaluated_run_count": 4,
                    "p95_tail_volatility_per_run": 0.24,
                },
            ],
        },
    }


def _fixture_directionality_tables_populated() -> dict:
    return {
        "schema_id": "directionality_tables_v1",
        "record_count": 2,
        "records": [
            {
                "landscape_id": "cell-1-nx512",
                "gic_id": "gic_0",
                "cluster_index": 0,
                "directionality_computable": False,
                "delta_type_tables": {},
            },
            {
                "landscape_id": "cell-1-nx512",
                "gic_id": "gic_1",
                "cluster_index": 1,
                "directionality_computable": True,
                "delta_type_tables": {
                    "delta_random": [
                        {
                            "epsilon_label": "eps_small",
                            "rb_on_mean_return_distance_l1": 0.11,
                            "rb_off_mean_return_distance_l1": 0.10,
                            "sample_count_rb_on": 4,
                            "sample_count_rb_off": 4,
                        },
                        {
                            "epsilon_label": "eps_mid",
                            "rb_on_mean_return_distance_l1": 0.13,
                            "rb_off_mean_return_distance_l1": 0.11,
                            "sample_count_rb_on": 4,
                            "sample_count_rb_off": 4,
                        },
                    ],
                    "delta_proxy_aligned": [
                        {
                            "epsilon_label": "eps_small",
                            "rb_on_mean_return_distance_l1": 0.12,
                            "rb_off_mean_return_distance_l1": 0.10,
                            "sample_count_rb_on": 4,
                            "sample_count_rb_off": 4,
                        },
                        {
                            "epsilon_label": "eps_mid",
                            "rb_on_mean_return_distance_l1": 0.16,
                            "rb_off_mean_return_distance_l1": 0.13,
                            "sample_count_rb_on": 4,
                            "sample_count_rb_off": 4,
                        },
                    ],
                },
            },
        ],
    }


def test_build_threshold_artifacts_smoke(tmp_path: Path) -> None:
    feature_manifest = _fixture_feature_manifest()
    assignments = _fixture_assignments()
    stability = _fixture_stability()

    feature_manifest_path = tmp_path / "feature_manifest.json"
    assignments_path = tmp_path / "assignments.json"
    stability_path = tmp_path / "stability.json"
    feature_manifest_path.write_text(json.dumps(feature_manifest, indent=2, sort_keys=True), encoding="utf-8")
    assignments_path.write_text(json.dumps(assignments, indent=2, sort_keys=True), encoding="utf-8")
    stability_path.write_text(json.dumps(stability, indent=2, sort_keys=True), encoding="utf-8")

    tranche, report, bundle = s2b.build_threshold_artifacts(
        feature_manifest_payload=feature_manifest,
        assignments_payload=assignments,
        stability_payload=stability,
        feature_manifest_path=feature_manifest_path,
        assignments_path=assignments_path,
        stability_path=stability_path,
        threshold_policy_id="v20_thresholds_v20b_test_v1",
        tranche_policy_id="v20_threshold_calibration_tranche_test_v1",
    )

    assert tranche["schema_id"] == "v20_threshold_calibration_tranche_v1"
    assert report["schema_id"] == "v20_threshold_calibration_report_v1"
    assert bundle["schema_id"] == "v20_threshold_policy_bundle_v1"
    assert bundle["threshold_policy_id"] == "v20_thresholds_v20b_test_v1"
    assert bundle["threshold_policy_frozen"] is True
    assert bundle["threshold_values_hash_sha256"].startswith("sha256:")

    history_family = bundle["threshold_families"]["history_stratification_validity"]
    assert history_family["n_min_stratification"] == 10
    assert history_family["min_per_bin"] == 2
    assert "condition x activity_bucket x history_quantile" in history_family["min_per_bin_enforcement_scope"]
    assert history_family["history_metric_domain"].startswith("basin_geom_accum_tail200_norm")
    assert history_family["calibration_status"] == "calibrated"

    activity_family = bundle["threshold_families"]["activity_bucket_policy"]
    assert activity_family["activity_metric_domain"] == "D_activity_proxy"
    assert activity_family["degenerate_eps"] == s2b.ACTIVITY_DEGENERATE_EPS

    low_support = bundle["threshold_families"]["low_support_cluster_handling"]
    assert low_support["min_cluster_support"] == 3

    directionality = bundle["threshold_families"]["directionality_materiality"]
    assert directionality["calibration_status"] == "insufficient"
    assert directionality["verdict_before_calibration"] == "insufficient"

    tension = bundle["threshold_families"]["tension_buildup_detection"]
    assert tension["calibration_status"] == "insufficient"
    assert tension["verdict_before_calibration"] == "insufficient"

    assert report["insufficient_families"]
    assert any(item["family"] == "directionality_materiality" for item in report["insufficient_families"])
    for ls in report["empirical_observations"]["history_stats_by_landscape"]:
        for key in ("p05", "p10", "p50", "p90", "p95"):
            assert key in ls
    for ls in report["empirical_observations"]["activity_stats_by_landscape"]:
        for key in ("p05", "p10", "p50", "p90", "p95"):
            assert key in ls


def test_threshold_policy_guards() -> None:
    try:
        guardrails.assert_threshold_policy_present({})
    except ValueError as exc:
        assert "threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected missing threshold_policy_id guard failure.")

    previous = {
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_families": {"history_stratification_validity": {"n_min_stratification": 10}},
    }
    previous["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous)}"

    candidate_changed = {
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_families": {"history_stratification_validity": {"n_min_stratification": 12}},
    }
    candidate_changed["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(candidate_changed)}"
    try:
        guardrails.assert_threshold_bundle_mutation_requires_bump(previous, candidate_changed)
    except ValueError as exc:
        assert "without threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected mutation-without-bump guard failure.")

    candidate_bumped = dict(candidate_changed)
    candidate_bumped["threshold_policy_id"] = "v20_thresholds_v20b_v2"
    guardrails.assert_threshold_bundle_mutation_requires_bump(previous, candidate_bumped)

    previous_sem = {
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_families": {"activity_bucket_policy": {"quantile_method": "nearest_rank"}},
    }
    previous_sem["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous_sem)}"
    candidate_sem = {
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_families": {"activity_bucket_policy": {"quantile_method": "linear"}},
    }
    candidate_sem["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(candidate_sem)}"
    try:
        guardrails.assert_threshold_bundle_mutation_requires_bump(previous_sem, candidate_sem)
    except ValueError as exc:
        assert "without threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected semantic mutation-without-bump guard failure.")


def test_fail_closed_verdict_guard() -> None:
    bundle = {
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
            }
        }
    }
    guardrails.assert_threshold_family_fail_closed_verdict(
        bundle,
        family_key="directionality_materiality",
        verdict_key="directionality_confirmed",
        verdict_value="insufficient",
    )
    try:
        guardrails.assert_threshold_family_fail_closed_verdict(
            bundle,
            family_key="directionality_materiality",
            verdict_key="directionality_confirmed",
            verdict_value="true",
        )
    except ValueError as exc:
        assert "Fail-closed threshold verdict violation" in str(exc)
    else:
        raise AssertionError("Expected fail-closed verdict guard failure.")


def test_verdict_is_promoting_handles_insufficient_and_calibration_gate() -> None:
    assert guardrails.verdict_is_promoting("insufficient") is False
    assert guardrails.verdict_is_promoting("true") is True
    assert guardrails.verdict_is_promoting(True) is True
    assert guardrails.verdict_is_promoting("true", calibration_status="insufficient", require_calibrated=True) is False
    assert guardrails.verdict_is_promoting("true", calibration_status="calibrated", require_calibrated=True) is True


def test_basin_card_guardrail_required_fields_contract() -> None:
    card = {
        "directionality_confirmed": "insufficient",
        "directionality_basis": "insufficient: no perturb assets",
        "directionality_threshold_policy_id": "v20_thresholds_v20b_v1",
        "directionality_effect_size": {},
        "basin_type": "geometric_identity_cluster",
        "spatial_basin_evidence": "none",
        "budget_proxy_name": "insufficient_missing_noise_floor",
        "rb_off_noise_band": {"lower": None, "upper": None},
        "redistribution_above_noise": "insufficient",
        "leakage_classification": "insufficient",
        "spark_cooccurs": False,
        "geometry_destabilization_cooccurs": False,
        "frozen_regime_cooccurs": False,
    }
    guardrails.assert_basin_card_guardrail_fields(card)
    bad = dict(card)
    bad.pop("leakage_classification")
    try:
        guardrails.assert_basin_card_guardrail_fields(bad)
    except ValueError as exc:
        assert "Basin card missing required guardrail fields" in str(exc)
    else:
        raise AssertionError("Expected basin card guardrail contract failure on missing field.")


def test_boundary_sensitivity_bump_artifacts_smoke(tmp_path: Path) -> None:
    previous_bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_policy_scope": "paper20_explore_only_sections3_to_7",
        "threshold_families": {"history_stratification_validity": {"n_min_stratification": 10}},
        "pre_calibration_safe_defaults": {"boundary_sensitive": "insufficient"},
        "post_freeze_mutation_rule": {"require_threshold_policy_id_bump_on_threshold_change": True},
    }
    previous_bundle["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous_bundle)}"
    perturb_results = _fixture_perturb_results()
    perturb_return = _fixture_perturb_return_metrics()

    prev_path = tmp_path / "prev_bundle.json"
    results_path = tmp_path / "perturb_results.json"
    return_path = tmp_path / "perturb_return.json"
    prev_path.write_text(json.dumps(previous_bundle, indent=2, sort_keys=True), encoding="utf-8")
    results_path.write_text(json.dumps(perturb_results, indent=2, sort_keys=True), encoding="utf-8")
    return_path.write_text(json.dumps(perturb_return, indent=2, sort_keys=True), encoding="utf-8")

    tranche, report, bundle = s2b.build_boundary_sensitivity_bump_artifacts(
        previous_bundle_payload=previous_bundle,
        perturb_results_payload=perturb_results,
        perturb_return_payload=perturb_return,
        perturb_results_path=results_path,
        perturb_return_path=return_path,
        previous_bundle_path=prev_path,
        threshold_policy_id="v20_thresholds_v20b_v2",
        tranche_policy_id="v20_threshold_calibration_tranche_s40_boundary_v1",
    )

    assert tranche["schema_id"] == "v20_boundary_sensitivity_calibration_tranche_v1"
    assert report["schema_id"] == "v20_boundary_sensitivity_calibration_report_v1"
    assert bundle["threshold_policy_id"] == "v20_thresholds_v20b_v2"
    assert bundle["threshold_values_hash_sha256"].startswith("sha256:")
    assert bundle["threshold_families"]["boundary_sensitivity"]["calibration_status"] == "calibrated"
    assert bundle["threshold_families"]["boundary_sensitivity"]["min_samples_per_lane_per_epsilon"] == 4
    assert report["section11_checks"]["threshold_policy_bump_required_hard_check_pass"] is True

    try:
        _ = s2b.build_boundary_sensitivity_bump_artifacts(
            previous_bundle_payload=previous_bundle,
            perturb_results_payload=perturb_results,
            perturb_return_payload=perturb_return,
            perturb_results_path=results_path,
            perturb_return_path=return_path,
            previous_bundle_path=prev_path,
            threshold_policy_id="v20_thresholds_v20b_v1",
            tranche_policy_id="v20_threshold_calibration_tranche_s40_boundary_v1",
        )
    except ValueError as exc:
        assert "requires threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected boundary bump to fail without threshold policy id bump.")


def test_directionality_materiality_bump_artifacts_smoke(tmp_path: Path) -> None:
    previous_bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v2",
        "threshold_policy_scope": "paper20_explore_only_sections3_to_7",
        "threshold_families": {
            "directionality_materiality": {
                "family_policy_id": "v20_directionality_materiality_thresholds_v1",
                "calibration_status": "insufficient",
                "required_delta_types": ["delta_random", "delta_proxy_aligned"],
                "verdict_before_calibration": "insufficient",
            }
        },
        "pre_calibration_safe_defaults": {"directionality_confirmed": "insufficient"},
        "post_freeze_mutation_rule": {"require_threshold_policy_id_bump_on_threshold_change": True},
    }
    previous_bundle["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous_bundle)}"
    perturb_results = _fixture_dual_delta_perturb_results()
    perturb_return = _fixture_dual_delta_perturb_return_metrics()

    prev_path = tmp_path / "prev_bundle.json"
    results_path = tmp_path / "perturb_results.json"
    return_path = tmp_path / "perturb_return.json"
    prev_path.write_text(json.dumps(previous_bundle, indent=2, sort_keys=True), encoding="utf-8")
    results_path.write_text(json.dumps(perturb_results, indent=2, sort_keys=True), encoding="utf-8")
    return_path.write_text(json.dumps(perturb_return, indent=2, sort_keys=True), encoding="utf-8")

    tranche, report, bundle = s2b.build_directionality_materiality_bump_artifacts(
        previous_bundle_payload=previous_bundle,
        perturb_results_payload=perturb_results,
        perturb_return_payload=perturb_return,
        perturb_results_path=results_path,
        perturb_return_path=return_path,
        previous_bundle_path=prev_path,
        threshold_policy_id="v20_thresholds_v20b_v3",
        tranche_policy_id="v20_threshold_calibration_tranche_s44_directionality_v1",
    )

    assert tranche["schema_id"] == "v20_directionality_materiality_calibration_tranche_v1"
    assert report["schema_id"] == "v20_directionality_materiality_calibration_report_v1"
    assert bundle["threshold_policy_id"] == "v20_thresholds_v20b_v3"
    family = bundle["threshold_families"]["directionality_materiality"]
    assert family["calibration_status"] == "calibrated"
    assert family["required_delta_types"] == ["delta_proxy_aligned", "delta_random"]
    assert family["effect_size_threshold_abs"] > 0.0
    assert family["min_samples_per_lane_per_epsilon_per_delta"] == 4
    assert report["section11_checks"]["dual_delta_presence_hard_check_pass"] is True
    assert report["section11_checks"]["proxy_integrity_payload_hard_check_pass"] is True

    try:
        _ = s2b.build_directionality_materiality_bump_artifacts(
            previous_bundle_payload=previous_bundle,
            perturb_results_payload=perturb_results,
            perturb_return_payload=perturb_return,
            perturb_results_path=results_path,
            perturb_return_path=return_path,
            previous_bundle_path=prev_path,
            threshold_policy_id="v20_thresholds_v20b_v2",
            tranche_policy_id="v20_threshold_calibration_tranche_s44_directionality_v1",
        )
    except ValueError as exc:
        assert "requires threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected directionality bump to fail without threshold policy id bump.")


def test_noise_floor_classification_bump_artifacts_smoke(tmp_path: Path) -> None:
    previous_bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v3",
        "threshold_policy_scope": "paper20_explore_only_sections3_to_7",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "calibrated",
            }
        },
        "pre_calibration_safe_defaults": {"directionality_confirmed": "insufficient"},
        "post_freeze_mutation_rule": {"require_threshold_policy_id_bump_on_threshold_change": True},
    }
    previous_bundle["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous_bundle)}"
    discovery = _fixture_budget_proxy_discovery_status()

    prev_path = tmp_path / "prev_bundle.json"
    discovery_path = tmp_path / "budget_proxy_discovery_status_v1.json"
    prev_path.write_text(json.dumps(previous_bundle, indent=2, sort_keys=True), encoding="utf-8")
    discovery_path.write_text(json.dumps(discovery, indent=2, sort_keys=True), encoding="utf-8")

    tranche, report, bundle = s2b.build_noise_floor_classification_bump_artifacts(
        previous_bundle_payload=previous_bundle,
        discovery_payload=discovery,
        previous_bundle_path=prev_path,
        discovery_path=discovery_path,
        threshold_policy_id="v20_thresholds_v20b_v4",
        tranche_policy_id="v20_threshold_calibration_tranche_s46_noise_floor_v1",
    )

    assert tranche["schema_id"] == "v20_noise_floor_classification_calibration_tranche_v1"
    assert report["schema_id"] == "v20_noise_floor_classification_calibration_report_v1"
    assert bundle["threshold_policy_id"] == "v20_thresholds_v20b_v4"
    assert bundle["threshold_values_hash_sha256"].startswith("sha256:")
    family = bundle["threshold_families"]["noise_floor_classification"]
    assert family["calibration_status"] == "calibrated"
    assert family["budget_proxy_name"] == "post_core_pre_closure.C_mass"
    assert family["rb_off_noise_band"]["upper"] == 0.2
    assert report["section11_checks"]["noise_floor_family_calibrated_hard_check_pass"] is True

    try:
        _ = s2b.build_noise_floor_classification_bump_artifacts(
            previous_bundle_payload=previous_bundle,
            discovery_payload=discovery,
            previous_bundle_path=prev_path,
            discovery_path=discovery_path,
            threshold_policy_id="v20_thresholds_v20b_v3",
            tranche_policy_id="v20_threshold_calibration_tranche_s46_noise_floor_v1",
        )
    except ValueError as exc:
        assert "requires threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected noise-floor bump to fail without threshold policy id bump.")


def test_stability_gain_bump_artifacts_smoke(tmp_path: Path) -> None:
    previous_bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v4",
        "threshold_policy_scope": "paper20_explore_only_sections3_to_7",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "calibrated",
                "required_delta_types": ["delta_random", "delta_proxy_aligned"],
                "min_samples_per_lane_per_epsilon_per_delta": 4,
            }
        },
        "pre_calibration_safe_defaults": {"directionality_confirmed": "insufficient"},
        "post_freeze_mutation_rule": {"require_threshold_policy_id_bump_on_threshold_change": True},
    }
    previous_bundle["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(previous_bundle)}"
    directionality = _fixture_directionality_tables_populated()

    prev_path = tmp_path / "prev_bundle.json"
    directionality_path = tmp_path / "directionality_tables_v1.json"
    prev_path.write_text(json.dumps(previous_bundle, indent=2, sort_keys=True), encoding="utf-8")
    directionality_path.write_text(json.dumps(directionality, indent=2, sort_keys=True), encoding="utf-8")

    tranche, report, bundle = s2b.build_stability_gain_bump_artifacts(
        previous_bundle_payload=previous_bundle,
        directionality_tables_payload=directionality,
        previous_bundle_path=prev_path,
        directionality_tables_path=directionality_path,
        threshold_policy_id="v20_thresholds_v20b_v5",
        tranche_policy_id="v20_threshold_calibration_tranche_s49_stability_gain_v1",
    )

    assert tranche["schema_id"] == "v20_stability_gain_calibration_tranche_v1"
    assert report["schema_id"] == "v20_stability_gain_calibration_report_v1"
    assert bundle["threshold_policy_id"] == "v20_thresholds_v20b_v5"
    family = bundle["threshold_families"]["stability_gain_policy"]
    assert family["calibration_status"] == "calibrated"
    assert family["metric_id"] == "return_distance_l1"
    assert family["aggregation_over_epsilon"] == "median"
    assert family["sci_cost_below_noise_behavior"] == "compute_with_flag"
    assert report["computed_record_count"] >= 1
    assert report["section11_checks"]["stability_gain_family_calibrated_hard_check_pass"] is True

    try:
        _ = s2b.build_stability_gain_bump_artifacts(
            previous_bundle_payload=previous_bundle,
            directionality_tables_payload=directionality,
            previous_bundle_path=prev_path,
            directionality_tables_path=directionality_path,
            threshold_policy_id="v20_thresholds_v20b_v4",
            tranche_policy_id="v20_threshold_calibration_tranche_s49_stability_gain_v1",
        )
    except ValueError as exc:
        assert "requires threshold_policy_id bump" in str(exc)
    else:
        raise AssertionError("Expected stability-gain bump to fail without threshold policy id bump.")
