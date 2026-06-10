from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_descriptor_event_evidence_bridge_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_descriptor_event_evidence_bridge,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_descriptor_event_evidence_bridge_schema_v1.json"
MINIMUM_PATH = ROOT / "experiments" / "configs" / "p26_descriptor_event_evidence_bridge_minimum_v1.json"
POSITIVE_PATH = ROOT / "experiments" / "configs" / "p26_descriptor_event_evidence_bridge_canonical_positive_v1.json"
HOLDOUT_PATH = ROOT / "experiments" / "configs" / "p26_descriptor_event_evidence_bridge_canonical_holdout_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_descriptor_event_bridge_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(MINIMUM_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_descriptor_event_evidence_bridge(fixture) == []


def test_p26_descriptor_event_bridge_canonical_fixtures_validate() -> None:
    for path in (POSITIVE_PATH, HOLDOUT_PATH):
        assert validate_p26_descriptor_event_evidence_bridge(_load_json(path)) == []


def test_p26_descriptor_event_bridge_rejects_placeholder_claim_support() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["paper20_24_evidence_links"][0]["claim_support_allowed"] = True
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert any("claim_support_allowed must be false unless availability_status=available" in err for err in errors)


def test_p26_descriptor_event_bridge_rejects_claim_ready_with_missing_paper25_envelope() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["descriptor_event_evidence_records"][0]["record_status"] = "claim_audit_ready"
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert any("requires paper25_envelope_status=pass" in err for err in errors)


def test_p26_descriptor_event_bridge_requires_reason_codes_for_descriptor_expectation_mismatch() -> None:
    fixture = _load_json(POSITIVE_PATH)
    record = fixture["descriptor_event_evidence_records"][0]
    record["record_status"] = "blocked_descriptor_expectation_not_met"
    record["descriptor_expectation_reason_codes"] = []
    fixture["bridge_status"] = "descriptor_expectation_mismatch_present"
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert any("descriptor_expectation_reason_codes are required" in err for err in errors)


def test_p26_descriptor_event_bridge_accepts_descriptor_expectation_mismatch_record() -> None:
    fixture = _load_json(POSITIVE_PATH)
    record = fixture["descriptor_event_evidence_records"][0]
    record["record_status"] = "blocked_descriptor_expectation_not_met"
    record["descriptor_expectation_reason_codes"] = ["support_below_threshold"]
    record["failed_or_missing_predicates"] = ["descriptor_region_activation"]
    record["required_predicates"]["descriptor_region_activation"] = "fail"
    fixture["bridge_status"] = "descriptor_expectation_mismatch_present"
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert errors == []


def test_p26_descriptor_event_bridge_rejects_available_link_without_artifact() -> None:
    fixture = _load_json(POSITIVE_PATH)
    link = fixture["paper20_24_evidence_links"][0]
    link["availability_status"] = "available"
    link["scope_match"] = True
    link["descriptor_localization_available"] = True
    link["comparator_scope_match"] = True
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert any("artifact_ref is required when availability_status=available" in err for err in errors)


def test_p26_descriptor_event_bridge_rejects_unknown_supporting_evidence_link() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["descriptor_event_evidence_records"][0]["supporting_evidence_links"] = ["missing_link"]
    errors = validate_p26_descriptor_event_evidence_bridge(fixture)
    assert any("references unknown link_id missing_link" in err for err in errors)
