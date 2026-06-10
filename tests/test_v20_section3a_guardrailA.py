from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v20_section3a_guardrailA as s3a  # noqa: E402


def _threshold_bundle_insufficient() -> dict:
    bundle = {
        "schema_id": "v20_threshold_policy_bundle_v1",
        "threshold_policy_id": "v20_thresholds_v20b_v1",
        "threshold_families": {
            "directionality_materiality": {
                "family_policy_id": "v20_directionality_materiality_thresholds_v1",
                "calibration_status": "insufficient",
                "insufficient_reason": "missing perturb-and-return calibration tranche artifacts",
                "primary_metrics": ["ReturnProb", "SparkRate", "ReturnTime"],
                "effect_rule": "requires perturb-and-return artifacts",
                "verdict_before_calibration": "insufficient",
            }
        },
        "pre_calibration_safe_defaults": {"directionality_confirmed": "insufficient"},
    }
    bundle["threshold_values_hash_sha256"] = "sha256:test"
    return bundle


def _assignments_fixture() -> dict:
    return {
        "schema_id": "gic_assignments_v1",
        "landscapes": [
            {
                "landscape_id": "alpha",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0"},
                    {"cluster_index": 1, "gic_id": "gic_1"},
                ],
            },
            {
                "landscape_id": "beta",
                "assignments": [
                    {"cluster_index": 0, "gic_id": "gic_0"},
                    {"cluster_index": 0, "gic_id": "gic_0"},
                ],
            },
        ],
    }


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_build_directionality_compliance_no_assets_is_insufficient(tmp_path: Path) -> None:
    bundle = _threshold_bundle_insufficient()
    assignments = _assignments_fixture()

    bundle_path = tmp_path / "threshold_bundle.json"
    _write_json(bundle_path, bundle)

    payload = s3a.build_directionality_compliance_artifact(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        assignments_payload=assignments,
    )

    assert payload["schema_id"] == "v20_guardrailA_directionality_compliance_v1"
    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["threshold_policy_id"] == "v20_thresholds_v20b_v1"
    assert payload["directionality_materiality"]["calibration_status"] == "insufficient"
    assert payload["directionality_confirmed_default"] == "insufficient"
    assert payload["verdict"] == "insufficient"
    assert payload["attempted_delta_types"] == []
    assert payload["n_evaluated"] == 0
    assert "missing_delta_type:delta_random" in payload["missing_assets"]
    assert "missing_delta_type:delta_proxy_aligned" in payload["missing_assets"]
    assert payload["basin_card_directionality_contract"]["required_fields"]
    assert "directionality_calibration_status" in payload["basin_card_directionality_contract"]["required_fields"]
    assert payload["basin_card_directionality_contract"]["default_record"]["directionality_calibration_status"] == "insufficient"
    assert payload["basin_card_directionality_contract"]["default_record"]["insufficient_reason"] == (
        "missing perturb-and-return calibration tranche artifacts"
    )
    assert payload["basin_card_directionality_contract"]["record_count"] == 3
    assert payload["section11_checks"]["directionality_fail_closed_hard_check_pass"] is True
    assert payload["section12_watchlist"]["missing_perturb_assets"] == "warn"


def test_directionality_fail_closed_rejects_forced_true(tmp_path: Path) -> None:
    bundle = _threshold_bundle_insufficient()
    bundle_path = tmp_path / "threshold_bundle.json"
    _write_json(bundle_path, bundle)
    try:
        _ = s3a.build_directionality_compliance_artifact(
            threshold_bundle_payload=bundle,
            threshold_bundle_path=bundle_path,
            requested_directionality_confirmed="true",
        )
    except ValueError as exc:
        assert "Fail-closed threshold verdict violation" in str(exc)
    else:
        raise AssertionError("Expected fail-closed directionality guard to reject forced true verdict.")


def test_directionality_schema_and_policy_presence(tmp_path: Path) -> None:
    bundle = _threshold_bundle_insufficient()
    bundle_path = tmp_path / "threshold_bundle.json"
    _write_json(bundle_path, bundle)

    payload = s3a.build_directionality_compliance_artifact(
        threshold_bundle_payload=bundle,
        threshold_bundle_path=bundle_path,
        expected_threshold_policy_id="v20_thresholds_v20b_v1",
    )

    assert payload["explore_only_header"]["schema_id"] == "v20_explore_output_header_v1"
    assert payload["threshold_policy_id"] == "v20_thresholds_v20b_v1"
    assert payload["threshold_bundle_hash_sha256"].startswith("sha256:")
    assert payload["compliance_hash_sha256"].startswith("sha256:")


def test_directionality_fail_closed_rejects_forced_true_even_with_fake_perturb_assets(tmp_path: Path) -> None:
    bundle = _threshold_bundle_insufficient()
    bundle_path = tmp_path / "threshold_bundle.json"
    _write_json(bundle_path, bundle)

    perturb_artifacts: list[tuple[Path, dict]] = []
    p1 = tmp_path / "perturb_anchor_inventory.json"
    a1 = {"schema_id": "perturb_anchor_inventory_v1", "delta_types": ["delta_random", "delta_proxy_aligned"]}
    _write_json(p1, a1)
    perturb_artifacts.append((p1, a1))

    p2 = tmp_path / "perturb_return_metrics.json"
    a2 = {"schema_id": "perturb_return_metrics_v1", "perturb_families": ["delta_random", "delta_proxy_aligned"]}
    _write_json(p2, a2)
    perturb_artifacts.append((p2, a2))

    p3 = tmp_path / "directionality_delta_payload.json"
    a3 = {"schema_id": "directionality_delta_payload_v1", "delta_types": ["delta_random", "delta_proxy_aligned"]}
    _write_json(p3, a3)
    perturb_artifacts.append((p3, a3))

    try:
        _ = s3a.build_directionality_compliance_artifact(
            threshold_bundle_payload=bundle,
            threshold_bundle_path=bundle_path,
            perturb_artifact_payloads=perturb_artifacts,
            requested_directionality_confirmed="true",
        )
    except ValueError as exc:
        assert "Fail-closed threshold verdict violation" in str(exc)
    else:
        raise AssertionError("Expected fail-closed directionality guard failure even with fake perturb assets.")
