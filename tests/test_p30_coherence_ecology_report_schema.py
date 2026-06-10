from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p30_coherence_ecology_report_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p30_coherence_ecology_report,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p30_coherence_ecology_report_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "fixtures" / "p30_coherence_ecology_report_fixture_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p30_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p30_coherence_ecology_report(fixture) == []


def test_p30_requires_mandatory_blocked_claims() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["blocked_claims"].remove("learning")
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("blocked_claims missing mandatory claims" in err for err in errors)


def test_p30_rejects_promoted_claim_ceiling() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["claim_ceiling"] = "design_protocol_only"
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("claim_ceiling must remain diagnostic_coherence_ecology_only" in err for err in errors)


def test_p30_requires_all_d_rungs_present() -> None:
    fixture = _load_json(FIXTURE_PATH)
    del fixture["diagnostic_ladder_status"]["D7"]
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("diagnostic_ladder_status.D7 is required" in err for err in errors)


def test_p30_emitted_rung_requires_evidence_refs() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_ladder_status"]["D0"]["evidence_refs"] = []
    fixture["D0_whole_field_C_accounting"]["evidence_refs"] = []
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("D0.evidence_refs must be non-empty when emitted" in err for err in errors)
    assert any("D0_whole_field_C_accounting.evidence_refs must be non-empty when emitted" in err for err in errors)


def test_p30_unavailable_rung_requires_reason_or_missing_requirements() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_ladder_status"]["D2"]["reason_codes"] = []
    fixture["diagnostic_ladder_status"]["D2"]["missing_requirements"] = []
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("diagnostic_ladder_status.D2 requires reason_codes or missing_requirements" in err for err in errors)


def test_p30_section_status_must_match_ladder_status() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["D2_support_migration"]["status"] = "emitted"
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("D2_support_migration.status must match diagnostic ladder status unavailable" in err for err in errors)


def test_p30_d5_requires_lane_class_when_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_ladder_status"]["D5"]["status"] = "emitted"
    fixture["diagnostic_ladder_status"]["D5"]["evidence_refs"] = ["dummy"]
    fixture["diagnostic_ladder_status"]["D5"]["reason_codes"] = []
    fixture["diagnostic_ladder_status"]["D5"]["missing_requirements"] = []
    fixture["D5_landscape_survivability"]["status"] = "emitted"
    fixture["D5_landscape_survivability"]["evidence_refs"] = ["dummy"]
    fixture["D5_landscape_survivability"]["reason_codes"] = []
    fixture["lane_class"] = "unavailable"
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("lane_class must be available before D5" in err for err in errors)


def test_p30_d4_requires_resolved_target_null_relation_when_emitted() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_ladder_status"]["D4"]["status"] = "emitted"
    fixture["diagnostic_ladder_status"]["D4"]["evidence_refs"] = ["dummy"]
    fixture["diagnostic_ladder_status"]["D4"]["reason_codes"] = []
    fixture["diagnostic_ladder_status"]["D4"]["missing_requirements"] = []
    fixture["D4_null_comparability"]["status"] = "emitted"
    fixture["D4_null_comparability"]["evidence_refs"] = ["dummy"]
    fixture["D4_null_comparability"]["reason_codes"] = []
    fixture["support_regime_status"]["target_null_relation"] = "support_regime_unresolved"
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("target_null_relation cannot be support_regime_unresolved when D4 is emitted" in err for err in errors)


def test_p30_rejects_missing_operating_regime_inputs() -> None:
    fixture = _load_json(FIXTURE_PATH)
    del fixture["operating_regime_inputs"]["foreground_delta"]
    errors = validate_p30_coherence_ecology_report(fixture)
    assert any("operating_regime_inputs missing required fields" in err for err in errors)
