from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section3c_guardrailC as s3c  # noqa: E402


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _threshold_bundle() -> dict:
    return {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_values_hash_sha256": "sha256:test",
        "threshold_families": {
            "directionality_materiality": {
                "calibration_status": "insufficient",
                "verdict_before_calibration": "insufficient",
            }
        },
    }


def _assignments() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "alpha",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0"},
                    {"cluster_index": 1, "gic_id": "gic_1"},
                ],
            }
        ],
    }


def test_noisefloor_compliance_defaults_no_payload(tmp_path: Path) -> None:
    bundle = _threshold_bundle()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    payload = s3c.build_noisefloor_leakage_compliance_artifact(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
    )

    assert payload["schema_id"] == "v20_guardrailC_noisefloor_leakage_compliance_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["threshold_policy_id"] == "v20_thresholds_v20b_v1"
    assert payload["n_evaluated"] == 0
    assert payload["missing_assets"] == [
        "no_noise_floor_payload_supplied",
        "missing_threshold_family:noise_floor_classification",
    ]
    assert payload["noise_floor_threshold_family_present"] is False
    assert payload["noise_floor_threshold_family_calibration_status"] == "absent"
    assert payload["force_insufficient_due_missing_noise_floor_assets"] is True
    assert payload["section11_checks"]["missing_noise_floor_forces_insufficient_hard_check_pass"] is True
    assert payload["section11_checks"]["noise_floor_fields_present_hard_check_pass"] is True
    assert payload["device_class_policy_id"] == "v20_device_class_from_sim_device_v1"
    for row in payload["per_gic_defaults"]:
        assert row["redistribution_above_noise"] == "insufficient"
        assert row["leakage_classification"] == "insufficient"
        assert row["sim_device_class"] == "insufficient"


def test_structural_leakage_without_markers_is_downgraded(tmp_path: Path) -> None:
    bundle = _threshold_bundle()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    red_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "budget_proxy_name": "detg_budget_proxy",
                "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
                "redistribution_above_noise": True,
                "leakage_classification": "structural_leakage",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "sim_device": "cuda:0",
            }
        ]
    }
    red_path = tmp_path / "redistribution.json"
    _write_json(red_path, red_payload)

    payload = s3c.build_noisefloor_leakage_compliance_artifact(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        redistribution_payloads=[(red_path, red_payload)],
    )
    assert payload["n_evaluated"] == 1
    assert payload["leakage_downgrade_count"] == 1
    rec = payload["evaluated_redistribution_records"][0]
    assert rec["leakage_classification"] == "drift"
    assert rec["leakage_downgraded"] is True
    assert rec["sim_device_class"] == "cuda"
    assert payload["section11_checks"]["structural_leakage_gate_hard_check_pass"] is True


def test_mixed_device_payload_rejected_by_default(tmp_path: Path) -> None:
    bundle = _threshold_bundle()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    red_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "budget_proxy_name": "detg_budget_proxy",
                "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
                "redistribution_above_noise": False,
                "leakage_classification": "drift",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "sim_device": "cuda:0",
                "sim_device_class": "cuda",
            },
            {
                "landscape_id": "alpha",
                "gic_id": "gic_1",
                "budget_proxy_name": "detg_budget_proxy",
                "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
                "redistribution_above_noise": False,
                "leakage_classification": "drift",
                "spark_cooccurs": False,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "sim_device": "cpu",
                "sim_device_class": "cpu",
            },
        ]
    }
    red_path = tmp_path / "redistribution.json"
    _write_json(red_path, red_payload)
    try:
        _ = s3c.build_noisefloor_leakage_compliance_artifact(
            threshold_bundle_payload=bundle,
            threshold_bundle_path=bundle_path,
            assignments_payload=assignments,
            assignments_path=assignments_path,
            redistribution_payloads=[(red_path, red_payload)],
        )
    except ValueError as exc:
        assert "Mixed-device aggregation rejected by default" in str(exc)
    else:
        raise AssertionError("Expected mixed-device records to fail by default.")


def test_structural_leakage_kept_when_markers_and_above_noise_present(tmp_path: Path) -> None:
    bundle = _threshold_bundle()
    assignments = _assignments()
    bundle_path = tmp_path / "bundle.json"
    assignments_path = tmp_path / "assignments.json"
    _write_json(bundle_path, bundle)
    _write_json(assignments_path, assignments)

    red_payload = {
        "records": [
            {
                "landscape_id": "alpha",
                "gic_id": "gic_0",
                "budget_proxy_name": "detg_budget_proxy",
                "rb_off_noise_band": {"lower": -0.1, "upper": 0.1},
                "redistribution_above_noise": True,
                "leakage_classification": "structural_leakage",
                "spark_cooccurs": True,
                "geometry_destabilization_cooccurs": False,
                "frozen_regime_cooccurs": False,
                "sim_device": "cuda:0",
                "sim_device_class": "cuda",
            }
        ]
    }
    red_path = tmp_path / "redistribution.json"
    _write_json(red_path, red_payload)

    payload = s3c.build_noisefloor_leakage_compliance_artifact(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
        assignments_path=assignments_path,
        redistribution_payloads=[(red_path, red_payload)],
    )
    rec = payload["evaluated_redistribution_records"][0]
    assert rec["leakage_classification"] == "structural_leakage"
    assert rec["leakage_downgraded"] is False
