from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section7b_populated as s7b  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _feature_manifest() -> dict:
    rows = []
    for idx in range(1, 13):
        rows.append(
            {
                "row_id": f"cell-1__seed{idx:02d}__env",
                "pairing_key": {"landscape_id": "cell-1-nx512", "seed": idx, "envelope_hash": "env"},
                "features": {"D_activity_proxy": float(idx) / 10.0},
                "history_depth": {
                    "history_metric_degenerate_local": False,
                    "basin_geom_accum_tail200_norm_rb_off": 1.0 + float(idx) / 1000.0,
                },
            }
        )
    rows.append(
        {
            "row_id": "cell-1__seed90__env",
            "pairing_key": {"landscape_id": "cell-1-nx512", "seed": 90, "envelope_hash": "env"},
            "features": {"D_activity_proxy": 0.0},
            "history_depth": {
                "history_metric_degenerate_local": False,
                "basin_geom_accum_tail200_norm_rb_off": 0.9,
            },
        }
    )
    rows.append(
        {
            "row_id": "cell-1__seed91__env",
            "pairing_key": {"landscape_id": "cell-1-nx512", "seed": 91, "envelope_hash": "env"},
            "features": {"D_activity_proxy": 0.05},
            "history_depth": {
                "history_metric_degenerate_local": False,
                "basin_geom_accum_tail200_norm_rb_off": 0.91,
            },
        }
    )
    return {
        "schema_id": "gic_feature_manifest_v1",
        "feature_rows": rows,
        "history_metric_validity": {"history_metric_degenerate": False},
        "window_policy": {"window_policy_id": "v20_window_policy_tail200_early200_v1"},
        "basin_geom_accum_policy_id": "v20_geom_accum_detg_log10_absdiffsum_tail200_v1",
    }


def _assignments() -> dict:
    gic1_rows = [{"row_id": f"cell-1__seed{idx:02d}__env", "cluster_index": 1, "gic_id": "gic_1"} for idx in range(1, 13)]
    gic0_rows = [
        {"row_id": "cell-1__seed90__env", "cluster_index": 0, "gic_id": "gic_0"},
        {"row_id": "cell-1__seed91__env", "cluster_index": 0, "gic_id": "gic_0"},
    ]
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [{"landscape_id": "cell-1-nx512", "quantile_guardrail": {"quantile_degenerate": False}, "assignments": gic0_rows + gic1_rows}],
    }


def _threshold_bundle_v2() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v2",
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "boundary_sensitive": "insufficient",
            "model_generalization_ok": "insufficient",
        },
        "threshold_families": {
            "history_stratification_validity": {
                "calibration_status": "calibrated",
                "n_min_stratification": 10,
                "min_per_bin": 2,
                "history_metric_validity_eps": 1e-12,
            },
            "activity_bucket_policy": {
                "calibration_status": "calibrated",
                "family_policy_id": "v20_activity_bucket_quantile_thresholds_v1",
                "q_low": 1 / 3,
                "q_high": 2 / 3,
                "degenerate_eps": 1e-12,
            },
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
                "insufficient_reason": "missing perturb-and-return calibration tranche artifacts",
            },
            "tension_buildup_detection": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
                "insufficient_reason": "missing pre-switch tension calibration tranche artifacts",
            },
            "boundary_sensitivity": {"calibration_status": "calibrated"},
        },
    }


def _threshold_bundle_v3_directionality_calibrated() -> dict:
    payload = _threshold_bundle_v2()
    payload["threshold_policy_id"] = "v20_thresholds_v20b_v3"
    payload["threshold_families"]["directionality_materiality"] = {
        "calibration_status": "calibrated",
        "required_delta_types": ["delta_random", "delta_proxy_aligned"],
        "effect_size_threshold_abs": 0.01,
        "min_samples_per_lane_per_epsilon_per_delta": 2,
    }
    return payload


def _guardrail_a() -> dict:
    return {
        "schema_id": "v20_guardrailA_directionality_compliance_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "attempted_delta_types": [],
        "inputs": {"required_delta_types": ["delta_random", "delta_proxy_aligned"]},
    }


def _anchors() -> dict:
    return {
        "schema_id": "anchors_v1",
        "anchors": [
            {
                "anchor_id": "anchor-cell1-gic1",
                "landscape_id": "cell-1-nx512",
                "gic_id": "gic_1",
                "source_row_id": "cell-1__seed01__env",
            }
        ],
    }


def _perturb_results(*, include_proxy: bool = False) -> dict:
    records = []
    delta_types = ["delta_random"] + (["delta_proxy_aligned"] if include_proxy else [])
    for delta_type in delta_types:
        for eps in ("eps_small", "eps_mid"):
            for lane in ("RB_on", "RB_off"):
                for seed in (11, 17):
                    run_id = f"cell-1-nx512__gic_1__{delta_type}__{lane}__{eps}__v{seed}"
                    records.append(
                        {
                            "run_id": run_id,
                            "landscape_id": "cell-1-nx512",
                            "gic_id": "gic_1",
                            "delta_type": delta_type,
                            "epsilon_label": eps,
                            "lane": lane,
                            "source_anchor_id": "anchor-cell1-gic1",
                        }
                    )
    return {
        "schema_id": "perturb_results_v1",
        "delta_types_present": delta_types,
        "run_count": len(records),
        "records": records,
    }


def _perturb_return(*, include_proxy: bool = False) -> dict:
    records = []
    delta_offsets = {"delta_random": {"RB_on": 0.0, "RB_off": 0.0}}
    if include_proxy:
        delta_offsets["delta_proxy_aligned"] = {"RB_on": 0.03, "RB_off": 0.01}
    for delta_type, lane_offsets in delta_offsets.items():
        for eps, on_vals, off_vals in (
            ("eps_small", [0.8, 0.82], [0.75, 0.76]),
            ("eps_mid", [0.9, 0.91], [0.84, 0.83]),
        ):
            for idx, value in enumerate(on_vals):
                seed = 11 if idx == 0 else 17
                records.append(
                    {
                        "run_id": f"cell-1-nx512__gic_1__{delta_type}__RB_on__{eps}__v{seed}",
                        "landscape_id": "cell-1-nx512",
                        "gic_id": "gic_1",
                        "delta_type": delta_type,
                        "lane": "RB_on",
                        "epsilon_label": eps,
                        "return_distance_l1": value + lane_offsets["RB_on"],
                    }
                )
            for idx, value in enumerate(off_vals):
                seed = 11 if idx == 0 else 17
                records.append(
                    {
                        "run_id": f"cell-1-nx512__gic_1__{delta_type}__RB_off__{eps}__v{seed}",
                        "landscape_id": "cell-1-nx512",
                        "gic_id": "gic_1",
                        "delta_type": delta_type,
                        "lane": "RB_off",
                        "epsilon_label": eps,
                        "return_distance_l1": value + lane_offsets["RB_off"],
                    }
                )
    return {"schema_id": "perturb_return_metrics_v1", "record_count": len(records), "records": records}


def _switch_payload(*, include_proxy: bool = False) -> dict:
    records = []
    delta_types = ["delta_random"] + (["delta_proxy_aligned"] if include_proxy else [])
    for delta_type in delta_types:
        for eps in ("eps_small", "eps_mid"):
            for lane in ("RB_on", "RB_off"):
                for seed in (11, 17):
                    records.append(
                        {
                            "run_id": f"cell-1-nx512__gic_1__{delta_type}__{lane}__{eps}__v{seed}",
                            "landscape_id": "cell-1-nx512",
                            "gic_id": "gic_1",
                            "lane": lane,
                            "epsilon_label": eps,
                            "switch_events": [],
                            "switch_event_count": 0,
                        }
                    )
    return {"schema_id": "switch_event_payload_v1", "record_count": len(records), "records": records}


def _replay_evidence() -> dict:
    return {
        "schema_id": "replay_runner_evidence_v1",
        "replay_state_binding_evidence_present": True,
        "forward_replay_determinism_evidence_present": False,
        "evidence_scope": "state_binding_only",
    }


def test_section7b_populated_from_s40_style_assets(tmp_path: Path) -> None:
    feature = _feature_manifest()
    assignments = _assignments()
    threshold = _threshold_bundle_v2()
    guardrail_a = _guardrail_a()
    anchors = _anchors()
    perturb_results = _perturb_results()
    perturb_return = _perturb_return()
    switch_payload = _switch_payload()
    replay = _replay_evidence()

    feature_path = _write_json(tmp_path / "feature.json", feature)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments)
    threshold_path = _write_json(tmp_path / "threshold.json", threshold)
    guardrail_a_path = _write_json(tmp_path / "guardrail_a.json", guardrail_a)
    anchors_path = _write_json(tmp_path / "anchors.json", anchors)
    perturb_results_path = _write_json(tmp_path / "perturb_results.json", perturb_results)
    perturb_return_path = _write_json(tmp_path / "perturb_return.json", perturb_return)
    switch_path = _write_json(tmp_path / "switch.json", switch_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay)

    directionality, spark, tension, history, summary = s7b._populate_section7b_artifacts(  # noqa: SLF001
        feature_manifest_payload=feature,
        feature_manifest_path=feature_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold,
        threshold_bundle_path=threshold_path,
        guardrail_a_payload=guardrail_a,
        guardrail_a_path=guardrail_a_path,
        anchors_payload=anchors,
        anchors_path=anchors_path,
        perturb_results_payload=perturb_results,
        perturb_results_path=perturb_results_path,
        perturb_return_payload=perturb_return,
        perturb_return_path=perturb_return_path,
        switch_payload=switch_payload,
        switch_path=switch_path,
        replay_evidence_payload=replay,
        replay_evidence_path=replay_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v2",
    )

    assert directionality["schema_id"] == "directionality_tables_v1"
    assert directionality["record_count"] == 2
    assert directionality["attempted_delta_types"] == ["delta_random"]
    assert directionality["missing_delta_types"] == ["delta_proxy_aligned"]
    assert directionality["verdict"] == "insufficient"
    assert directionality["section11_checks"]["directionality_fail_closed_hard_check_pass"] is True

    assert spark["schema_id"] == "spark_flow_v1"
    assert spark["edge_count"] == 0
    assert spark["spark_flow_status"] == "complete_no_switch_events"
    assert spark["no_switch_reason"] == "no_switch_events_observed"

    assert tension["schema_id"] == "pre_switch_tension_v1"
    assert tension["verdict"] == "insufficient"
    assert tension["section11_checks"]["tension_fail_closed_hard_check_pass"] is True

    assert history["schema_id"] == "gic_history_stratification_report_v1"
    assert history["cell_count"] > 0
    assert history["evaluated_cell_count"] > 0
    assert history["status_counts"]["insufficient_data"] >= 1
    assert history["section11_checks"]["history_tables_populated_hard_check_pass"] is True

    assert summary["schema_id"] == "section7b_populated_summary_v1"
    assert "missing_delta_type:delta_proxy_aligned" in summary["track_b_blockers_remaining"]
    assert summary["artifact_status"]["directionality_tables_status"] == "blocked"
    assert summary["artifact_status"]["spark_flow_status"] == "complete_no_switch_events"
    assert summary["artifact_status"]["pre_switch_tension_status"] == "blocked"
    assert summary["artifact_status"]["history_interaction_status"] == "blocked"
    assert summary["block_status_reasons"]["directionality"] == "directionality_materiality_uncalibrated"
    assert summary["block_status_reasons"]["spark_flow"] == "no_switch_events_observed"
    assert summary["block_status_reasons"]["pre_switch_tension"] == "blocked_by_no_switch_events"
    assert summary["block_status_reasons"]["history_interaction"] == "insufficient_bin_support_for_condition_epsilon_history_interaction"


def test_section7b_expected_threshold_policy_id_guard(tmp_path: Path) -> None:
    feature = _feature_manifest()
    assignments = _assignments()
    threshold = _threshold_bundle_v2()
    guardrail_a = _guardrail_a()
    anchors = _anchors()
    perturb_results = _perturb_results()
    perturb_return = _perturb_return()
    switch_payload = _switch_payload()
    replay = _replay_evidence()

    path = lambda name, payload: _write_json(tmp_path / f"{name}.json", payload)  # noqa: E731

    try:
        _ = s7b._populate_section7b_artifacts(  # noqa: SLF001
            feature_manifest_payload=feature,
            feature_manifest_path=path("feature", feature),
            assignments_payload=assignments,
            assignments_path=path("assignments", assignments),
            threshold_bundle_payload=threshold,
            threshold_bundle_path=path("threshold", threshold),
            guardrail_a_payload=guardrail_a,
            guardrail_a_path=path("guardrail_a", guardrail_a),
            anchors_payload=anchors,
            anchors_path=path("anchors", anchors),
            perturb_results_payload=perturb_results,
            perturb_results_path=path("perturb_results", perturb_results),
            perturb_return_payload=perturb_return,
            perturb_return_path=path("perturb_return", perturb_return),
            switch_payload=switch_payload,
            switch_path=path("switch", switch_payload),
            replay_evidence_payload=replay,
            replay_evidence_path=path("replay", replay),
            expected_threshold_policy_id="v20_thresholds_v20b_v999",
        )
    except ValueError as exc:
        assert "Unexpected threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected threshold policy id mismatch to raise ValueError.")


def test_section7b_populated_with_two_delta_types_populates_two_tables(tmp_path: Path) -> None:
    feature = _feature_manifest()
    assignments = _assignments()
    threshold = _threshold_bundle_v2()
    guardrail_a = _guardrail_a()
    anchors = _anchors()
    perturb_results = _perturb_results(include_proxy=True)
    perturb_return = _perturb_return(include_proxy=True)
    switch_payload = _switch_payload(include_proxy=True)
    replay = _replay_evidence()

    path = lambda name, payload: _write_json(tmp_path / f"{name}.json", payload)  # noqa: E731
    directionality, _, _, _, summary = s7b._populate_section7b_artifacts(  # noqa: SLF001
        feature_manifest_payload=feature,
        feature_manifest_path=path("feature", feature),
        assignments_payload=assignments,
        assignments_path=path("assignments", assignments),
        threshold_bundle_payload=threshold,
        threshold_bundle_path=path("threshold", threshold),
        guardrail_a_payload=guardrail_a,
        guardrail_a_path=path("guardrail_a", guardrail_a),
        anchors_payload=anchors,
        anchors_path=path("anchors", anchors),
        perturb_results_payload=perturb_results,
        perturb_results_path=path("perturb_results", perturb_results),
        perturb_return_payload=perturb_return,
        perturb_return_path=path("perturb_return", perturb_return),
        switch_payload=switch_payload,
        switch_path=path("switch", switch_payload),
        replay_evidence_payload=replay,
        replay_evidence_path=path("replay", replay),
        expected_threshold_policy_id="v20_thresholds_v20b_v2",
    )

    gic1 = next(item for item in directionality["records"] if item["gic_id"] == "gic_1")
    assert sorted(gic1["delta_type_tables"].keys()) == ["delta_proxy_aligned", "delta_random"]
    assert gic1["directionality_computable"] is False
    assert "missing_delta_type:delta_proxy_aligned" not in summary["track_b_blockers_remaining"]


def test_section7b_directionality_calibrated_emits_boolean_verdict(tmp_path: Path) -> None:
    feature = _feature_manifest()
    assignments = _assignments()
    threshold = _threshold_bundle_v3_directionality_calibrated()
    guardrail_a = _guardrail_a()
    anchors = _anchors()
    perturb_results = _perturb_results(include_proxy=True)
    perturb_return = _perturb_return(include_proxy=True)
    switch_payload = _switch_payload(include_proxy=True)
    replay = _replay_evidence()

    path = lambda name, payload: _write_json(tmp_path / f"{name}.json", payload)  # noqa: E731
    directionality, _, _, _, summary = s7b._populate_section7b_artifacts(  # noqa: SLF001
        feature_manifest_payload=feature,
        feature_manifest_path=path("feature", feature),
        assignments_payload=assignments,
        assignments_path=path("assignments", assignments),
        threshold_bundle_payload=threshold,
        threshold_bundle_path=path("threshold", threshold),
        guardrail_a_payload=guardrail_a,
        guardrail_a_path=path("guardrail_a", guardrail_a),
        anchors_payload=anchors,
        anchors_path=path("anchors", anchors),
        perturb_results_payload=perturb_results,
        perturb_results_path=path("perturb_results", perturb_results),
        perturb_return_payload=perturb_return,
        perturb_return_path=path("perturb_return", perturb_return),
        switch_payload=switch_payload,
        switch_path=path("switch", switch_payload),
        replay_evidence_payload=replay,
        replay_evidence_path=path("replay", replay),
        expected_threshold_policy_id="v20_thresholds_v20b_v3",
    )

    gic1 = next(item for item in directionality["records"] if item["gic_id"] == "gic_1")
    assert gic1["directionality_computable"] is True
    assert gic1["directionality_verdict"] in {"true", "false"}
    assert str(gic1["directionality_basis"]).startswith("calibrated:")
    assert directionality["verdict"] == "computed"
    assert summary["artifact_status"]["directionality_tables_status"] == "computed"
    assert summary["block_status_reasons"]["directionality"] == "calibrated_dual_delta_directionality_evaluated"
    assert "directionality_materiality_uncalibrated" not in summary["track_b_blockers_remaining"]
