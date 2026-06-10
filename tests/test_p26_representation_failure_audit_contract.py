from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_representation_failure_audit_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_representation_failure_audit,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_representation_failure_audit_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_representation_failure_audit_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_p26_representation_failure_audit_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_representation_failure_audit(fixture) == []


def test_p26_representation_failure_audit_cross_validates_bundle_ref(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    bundle = _load_json(ROOT / "experiments" / "configs" / "p26_canonical_lane_bundle_minimum_v1.json")
    bundle["diagnostic_pack_version"] = "p26_diag_pack_v2"
    bundle_path = tmp_path / "bundle_drift.json"
    _write_json(bundle_path, bundle)
    fixture["canonical_lane_bundle_ref"] = str(bundle_path)
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("canonical_lane_bundle_ref diagnostic_pack_version" in err for err in errors)


def test_p26_representation_failure_audit_rejects_missing_required_check() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lane_audits"][0]["failure_checks"] = [
        check
        for check in fixture["lane_audits"][0]["failure_checks"]
        if check["check_id"] != "source_result_smuggling"
    ]
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("missing required check ids" in err and "source_result_smuggling" in err for err in errors)


def test_p26_representation_failure_audit_rejects_expected_surface_claim_support() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["expectation_surface_audits"][0]["claim_support_allowed"] = True
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("expectation/provenance surface" in err and "claim support" in err for err in errors)


def test_p26_representation_failure_audit_rejects_catalog_overread() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["imported_or_analogue_evidence"][1]["claim_support_allowed"] = True
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("catalog_status=strong_candidate" in err and "cannot allow claim support" in err for err in errors)


def test_p26_representation_failure_audit_rejects_rich_descriptor_claim_support() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["rich_descriptor_surface_audits"][0]["claim_support_allowed"] = True
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("claim_support_allowed must be false" in err for err in errors)


def test_p26_representation_failure_audit_rejects_descriptor_event_bridge_claim_support() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["descriptor_event_bridge_audits"][0]["claim_support_allowed"] = True
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("claim_support_allowed must be false unless Step-11 bridge claim audit passes" in err for err in errors)


def test_p26_representation_failure_audit_cross_validates_descriptor_event_bridge_status() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["descriptor_event_bridge_audits"][0]["bridge_status"] = "claim_audit_ready"
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("bridge_status must match bridge_ref bridge_status" in err for err in errors)


def test_p26_representation_failure_audit_rejects_source_result_smuggling() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["source_payload_audit"]["forbidden_runtime_result_keys_present"] = ["event_counts_by_kind"]
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("forbidden runtime-result imports must fail" in err for err in errors)


def test_p26_representation_failure_audit_rejects_runtime_mode_without_optin() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["runtime_mode_audit"][1]["opt_in_ref"] = None
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("requires an explicit opt-in ref" in err for err in errors)


def test_p26_representation_failure_audit_rejects_numeric_parameter_transfer() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["parameter_family_bridge_audit"]["transfer_mode"] = "numeric_coefficient_transfer"
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("must not be numeric_coefficient_transfer" in err for err in errors)


def test_p26_representation_failure_audit_rejects_premature_lane_pass() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lane_audits"][1]["overall_lane_audit_status"] = "pass"
    for check in fixture["lane_audits"][1]["failure_checks"]:
        check["status"] = "pass"
        check["severity"] = "none"
        check["reason_codes"] = []
        check["remediation_route"] = "none"
    errors = validate_p26_representation_failure_audit(fixture)
    assert any("cannot pass before lane is representation_ready_for_claim_audit" in err for err in errors)
