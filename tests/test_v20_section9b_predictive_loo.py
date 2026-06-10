from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section9b_predictive_loo as s9b  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def _threshold_bundle(*, policy_id: str = "v20_thresholds_v20b_v5", calibration_status: str = "insufficient") -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": policy_id,
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {
            "model_generalization_thresholds": {
                "calibration_status": calibration_status,
                "family_policy_id": "v20_model_generalization_thresholds_v1",
                "insufficient_reason": "missing predictive calibration tranche artifacts in Section-2B packet",
            }
        },
    }


def _assignments() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "cell-1-nx512",
                "n_rows": 10,
                "assignments": [
                    {"row_id": f"cell1_r{i}", "gic_id": "gic_1", "cluster_index": 1}
                    for i in range(1, 8)
                ]
                + [{"row_id": f"cell1_r{i}", "gic_id": "gic_0", "cluster_index": 0} for i in range(8, 11)],
            }
        ],
    }


def _perturb_return_metrics() -> dict:
    records = []
    idx = 0
    for delta_type, base in (("delta_random", 18.0), ("delta_proxy_aligned", 16.0)):
        for lane, lane_shift in (("RB_off", 0.4), ("RB_on", -0.3)):
            for epsilon_label, eps_shift in (("eps_mid", 0.2), ("eps_large", 0.6)):
                idx += 1
                records.append(
                    {
                        "run_id": f"run_{idx}",
                        "landscape_id": "cell-1-nx512",
                        "gic_id": "gic_1",
                        "delta_type": delta_type,
                        "lane": lane,
                        "epsilon_label": epsilon_label,
                        "return_distance_l1": base + lane_shift + eps_shift,
                    }
                )
    return {
        "schema_id": "perturb_return_metrics_v1",
        "records": records,
    }


def test_section9b_emits_predictive_and_loo_artifacts(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle()
    assignments_payload = _assignments()
    perturb_payload = _perturb_return_metrics()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    perturb_path = _write_json(tmp_path / "perturb_return.json", perturb_payload)

    predictive, loo, summary = s9b.build_section9b_model_artifacts(
        threshold_bundle_payload=threshold_payload,
        threshold_bundle_path=threshold_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        perturb_return_payloads=[perturb_payload],
        perturb_return_paths=[perturb_path],
        expected_threshold_policy_id="v20_thresholds_v20b_v5",
        min_samples_per_gic=8,
    )

    assert predictive["schema_id"] == "predictive_model_metrics_v1"
    assert loo["schema_id"] == "loo_model_metrics_v1"
    assert summary["schema_id"] == "section9b_model_diagnostics_summary_v1"
    assert predictive["ordering_policy_id"] == "v20_predictive_row_sort_delta_lane_epsilon_runid_v1"
    assert predictive["randomness_policy_id"] == "v20_predictive_no_rng_v1"
    assert loo["loo_split_policy_id"] == "v20_loo_leave_one_run_out_per_gic_v1"
    assert loo["ordering_policy_id"] == "v20_predictive_row_sort_delta_lane_epsilon_runid_v1"
    assert loo["randomness_policy_id"] == "v20_predictive_no_rng_v1"
    assert summary["n_predictive_rows_computed"] == 1
    assert summary["n_loo_rows_computed"] == 1
    assert "uncalibrated_threshold_family:model_generalization_thresholds" in summary["track_b_blockers"]

    gic1 = next(rec for rec in predictive["records"] if rec["gic_id"] == "gic_1")
    gic0 = next(rec for rec in predictive["records"] if rec["gic_id"] == "gic_0")
    assert gic1["predictive_model"]["fit_status"] == "computed"
    assert gic0["predictive_model"]["fit_status"] == "insufficient"
    assert gic0["insufficient_reason"] == "no_perturb_return_samples_for_gic"


def test_section9b_rejects_threshold_policy_mismatch(tmp_path: Path) -> None:
    threshold_payload = _threshold_bundle(policy_id="v20_thresholds_other_v1")
    assignments_payload = _assignments()
    perturb_payload = _perturb_return_metrics()

    threshold_path = _write_json(tmp_path / "thresholds.json", threshold_payload)
    assignments_path = _write_json(tmp_path / "assignments.json", assignments_payload)
    perturb_path = _write_json(tmp_path / "perturb_return.json", perturb_payload)

    try:
        _ = s9b.build_section9b_model_artifacts(
            threshold_bundle_payload=threshold_payload,
            threshold_bundle_path=threshold_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            perturb_return_payloads=[perturb_payload],
            perturb_return_paths=[perturb_path],
            expected_threshold_policy_id="v20_thresholds_v20b_v5",
            min_samples_per_gic=8,
        )
    except ValueError as exc:
        assert "Unexpected threshold_policy_id" in str(exc)
    else:
        raise AssertionError("Expected threshold policy mismatch to raise ValueError")
