from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_event_lifecycle_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_event_lifecycle_summary,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_event_lifecycle_summary_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_minimum_v1.json"
POSITIVE_FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_event_lifecycle_summary_canonical_positive_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_p26_event_lifecycle_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_event_lifecycle_summary(fixture) == []


def test_p26_event_lifecycle_descriptor_artifact_links_validate() -> None:
    fixture = _load_json(POSITIVE_FIXTURE_PATH)
    assert validate_p26_event_lifecycle_summary(fixture) == []
    assert fixture["descriptor_artifact_links"][0]["evidence_role"] == "source_precondition_link"


def test_p26_event_lifecycle_rejects_descriptor_artifact_claim_role() -> None:
    fixture = _load_json(POSITIVE_FIXTURE_PATH)
    fixture["descriptor_artifact_links"][0]["evidence_role"] = "runtime_evidence"
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("evidence_role must be source_precondition_link" in err for err in errors)


def test_p26_event_lifecycle_rejects_available_pre_event_without_matched_alternatives() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["pre_event_ambiguity"]["matched_alternative_ids"] = []
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("matched_alternative_ids" in err for err in errors)


def test_p26_event_lifecycle_rejects_missing_required_retained_negative_without_blocker() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["claim_readiness_blockers"] = [
        "transition window remains placeholder until event-window artifactization is attached",
        "post-event persistence remains placeholder until persistence-window artifactization is attached"
    ]
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("retained negative" in err.lower() for err in errors)


def test_p26_event_lifecycle_cross_validates_runtime_package_provenance() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["translation_mode"] = "direct_translation"
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("translation_mode" in err for err in errors)


def test_p26_event_lifecycle_cross_validates_certificate_provenance(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    certificate = _load_json(ROOT / "experiments" / "configs" / "p26_landscape_adequacy_certificate_minimum_v1.json")
    certificate["provenance"]["semantic_authority"] = "runtime_only"
    cert_path = tmp_path / "certificate.json"
    _write_json(cert_path, certificate)
    fixture["certificate_ref"] = str(cert_path)
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("certificate_ref provenance.semantic_authority" in err for err in errors)


def test_p26_event_lifecycle_rejects_unknown_caution_type() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["concentration_cautions"][0]["caution_type"] = "made_up_caution"
    errors = validate_p26_event_lifecycle_summary(fixture)
    assert any("caution_type" in err for err in errors)
