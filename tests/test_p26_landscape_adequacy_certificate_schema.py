from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_adequacy_certificate_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_landscape_adequacy_certificate,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_landscape_adequacy_certificate_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_certificate_minimum_fixture_validates_against_schema() -> None:
    fixture = _load_json(FIXTURE_PATH)
    schema = _load_json(SCHEMA_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert errors == []


def test_p26_certificate_requires_all_six_surfaces() -> None:
    fixture = _load_json(FIXTURE_PATH)
    del fixture["surfaces"]["dynamic_observability"]
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("dynamic_observability" in err for err in errors)


def test_p26_certificate_rejects_unknown_status_value() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["certificate_status"] = "green"
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert "certificate_status has invalid value" in errors


def test_p26_certificate_pass_requires_all_surface_statuses_pass() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["surfaces"]["dynamic_observability"]["surface_status"] = "incomplete"
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert "certificate_status=pass requires all surface_status values to be pass" in errors


def test_p26_source_gap_requires_completed_authorability_check() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_status"] = "source_gap_open"
    fixture["surfaces"]["source_adequacy"]["authorability_check_required"] = True
    fixture["surfaces"]["source_adequacy"]["authorability_check_completed"] = False
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("source_gap_open" in err for err in errors)


def test_p26_surface_reason_codes_are_surface_scoped() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["surfaces"]["source_adequacy"]["reason_codes"] = ["effective_measure_missing"]
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("invalid reason codes" in err for err in errors)


def test_p26_certificate_source_surface_pass_requires_step4_pass() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["surfaces"]["source_adequacy"]["source_adequacy_contract_status"] = "incomplete"
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("source_adequacy_contract_status=pass" in err for err in errors)


def test_p26_certificate_source_surface_pass_requires_step4_linkage_metadata() -> None:
    fixture = _load_json(FIXTURE_PATH)
    del fixture["surfaces"]["source_adequacy"]["source_adequacy_contract_bundle_id"]
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("source_adequacy_contract_bundle_id" in err for err in errors)


def test_p26_certificate_source_surface_cross_validates_step4_bundle_id() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["surfaces"]["source_adequacy"]["source_adequacy_contract_bundle_id"] = "wrong_bundle"
    errors = validate_p26_landscape_adequacy_certificate(fixture)
    assert any("source_bundle_id does not match" in err for err in errors)
