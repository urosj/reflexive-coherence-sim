from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section7a_skeleton as s7a  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _feature_manifest() -> dict:
    rows = []
    for seed in range(1, 13):
        gic = "gic_0" if seed <= 2 else "gic_1"
        rows.append(
            {
                "row_id": f"cell-a__seed{seed}__env",
                "pairing_key": {"landscape_id": "cell-a", "seed": seed, "envelope_hash": "env"},
                "history_depth": {
                    "history_metric_degenerate_local": False,
                    "basin_geom_accum_tail200_norm_rb_on": 0.01,
                    "basin_geom_accum_tail200_norm_rb_off": 0.009,
                    "basin_geom_accum_tail200_norm_delta_on_minus_off": 0.001,
                },
                "group_hint": gic,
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
    items = []
    for seed in range(1, 13):
        items.append(
            {
                "row_id": f"cell-a__seed{seed}__env",
                "gic_id": "gic_0" if seed <= 2 else "gic_1",
                "cluster_index": 0 if seed <= 2 else 1,
            }
        )
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-a",
                "quantile_guardrail": {"quantile_degenerate": True},
                "assignments": items,
            }
        ],
    }


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "boundary_sensitive": "insufficient",
            "model_generalization_ok": "insufficient",
        },
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
                "insufficient_reason": "missing perturb tranche",
            },
            "tension_buildup_detection": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
                "insufficient_reason": "missing tension tranche",
            },
            "history_stratification_validity": {
                "n_min_stratification": 10,
            },
        },
    }


def _guardrail_a(*, promoting: bool = False) -> dict:
    v = "true" if promoting else "insufficient"
    rec0 = {
        "landscape_id": "cell-a",
        "gic_id": "gic_0",
        "cluster_index": 0,
        "row_count": 2,
        "directionality_confirmed": v,
        "directionality_basis": "insufficient: missing perturb assets",
        "directionality_calibration_status": "insufficient",
        "directionality_threshold_policy_id": "v20_thresholds_v20b_v1",
        "directionality_effect_size": {},
        "insufficient_reason": "missing perturb assets",
    }
    rec1 = dict(rec0)
    rec1["gic_id"] = "gic_1"
    rec1["cluster_index"] = 1
    rec1["row_count"] = 10
    return {
        "schema_id": "v20_guardrailA_directionality_compliance_v1",
        "directionality_materiality": {"calibration_status": "insufficient"},
        "missing_assets": [
            "missing_artifact:directionality_delta_payload_v1",
            "missing_delta_type:delta_grad_aligned",
            "missing_delta_type:delta_random",
        ],
        "basin_card_directionality_contract": {
            "default_record": dict(rec0),
            "records": [rec0, rec1],
        },
    }


def _perturb_plan() -> dict:
    return {
        "schema_id": "perturb_plan_v1",
        "perturb_families_requested": ["delta_random", "delta_proxy_aligned", "delta_orthogonal"],
        "launch_gates": {"track_b_execution_ready": False},
    }


def _replay_evidence() -> dict:
    return {
        "schema_id": "replay_runner_evidence_v1",
        "replay_state_binding_evidence_present": True,
        "forward_replay_determinism_evidence_present": False,
        "evidence_scope": "state_binding_only",
    }


def test_section7a_skeleton_is_fail_closed_and_schema_complete(tmp_path: Path) -> None:
    feature_payload = _feature_manifest()
    assignments_payload = _assignments()
    threshold_payload = _threshold_bundle()
    guardrail_a_payload = _guardrail_a(promoting=False)
    plan_payload = _perturb_plan()
    replay_payload = _replay_evidence()

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    guardrail_a_path = _write_json(tmp_path / "guardrail_a.json", guardrail_a_payload)
    plan_path = _write_json(tmp_path / "plan.json", plan_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    directionality, spark, tension, history, summary = s7a.build_section7a_artifacts(
        feature_manifest_payload=feature_payload,
        feature_manifest_path=feature_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        guardrail_a_payload=guardrail_a_payload,
        guardrail_a_path=guardrail_a_path,
        perturb_plan_payload=plan_payload,
        perturb_plan_path=plan_path,
        replay_evidence_payload=replay_payload,
        replay_evidence_path=replay_path,
    )

    assert directionality["schema_id"] == "directionality_tables_v0"
    assert directionality["verdict"] == "insufficient"
    assert directionality["record_count"] == 2
    assert directionality["replay_state_binding_evidence_present"] is True
    assert directionality["forward_replay_determinism_evidence_present"] is False
    assert directionality["replay_evidence_scope"] == "state_binding_only"
    assert "missing_delta_type:delta_proxy_aligned" in directionality["missing_assets"]
    assert "missing_delta_type:delta_grad_aligned" not in directionality["missing_assets"]
    assert directionality["section11_checks"]["directionality_fail_closed_hard_check_pass"] is True

    assert spark["schema_id"] == "spark_flow_v0"
    assert spark["edge_count"] == 0
    assert spark["section11_checks"]["no_synthetic_edges_hard_check_pass"] is True

    assert tension["schema_id"] == "pre_switch_tension_v0"
    assert tension["verdict"] == "insufficient"
    assert tension["section11_checks"]["tension_fail_closed_hard_check_pass"] is True

    assert history["schema_id"] == "gic_history_stratification_report_v1"
    assert history["status_counts"]["insufficient_data"] == 1
    assert history["status_counts"]["pending"] == 1
    assert history["evaluated_cell_count"] == 0

    assert summary["schema_id"] == "section7a_skeleton_summary_v0"
    assert summary["replay_evidence_gate"]["replay_state_binding_evidence_present"] is True
    assert summary["replay_evidence_gate"]["forward_replay_determinism_evidence_present"] is False
    assert summary["section12_watchlist"]["forward_replay_determinism_insufficient"] == "warn"


def test_section7a_rejects_promoting_directionality_under_uncalibrated_family(tmp_path: Path) -> None:
    feature_payload = _feature_manifest()
    assignments_payload = _assignments()
    threshold_payload = _threshold_bundle()
    guardrail_a_payload = _guardrail_a(promoting=True)
    plan_payload = _perturb_plan()
    replay_payload = _replay_evidence()

    feature_path = _write_json(tmp_path / "feature.json", feature_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    guardrail_a_path = _write_json(tmp_path / "guardrail_a.json", guardrail_a_payload)
    plan_path = _write_json(tmp_path / "plan.json", plan_payload)
    replay_path = _write_json(tmp_path / "replay.json", replay_payload)

    try:
        _ = s7a.build_section7a_artifacts(
            feature_manifest_payload=feature_payload,
            feature_manifest_path=feature_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            guardrail_a_payload=guardrail_a_payload,
            guardrail_a_path=guardrail_a_path,
            perturb_plan_payload=plan_payload,
            perturb_plan_path=plan_path,
            replay_evidence_payload=replay_payload,
            replay_evidence_path=replay_path,
        )
    except ValueError as exc:
        assert "Fail-closed threshold verdict violation" in str(exc)
    else:
        raise AssertionError("Expected fail-closed threshold verdict violation for promoting directionality.")
