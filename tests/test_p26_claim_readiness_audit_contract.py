from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_claim_readiness_audit_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_claim_readiness_audit,
)


SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_claim_readiness_audit_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_claim_readiness_audit_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_p26_claim_readiness_audit_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_claim_readiness_audit(fixture) == []


def test_p26_claim_readiness_audit_cross_validates_failure_audit_ref(tmp_path: Path) -> None:
    fixture = _load_json(FIXTURE_PATH)
    failure = _load_json(ROOT / "experiments" / "configs" / "p26_representation_failure_audit_minimum_v1.json")
    failure["diagnostic_pack_version"] = "p26_diag_pack_v2"
    failure_path = tmp_path / "failure_drift.json"
    _write_json(failure_path, failure)
    fixture["representation_failure_audit_ref"] = str(failure_path)
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("representation_failure_audit_ref diagnostic_pack_version" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_claim_ready_when_step10_not_pass() -> None:
    fixture = _load_json(FIXTURE_PATH)
    lane = fixture["lane_claim_audits"][1]
    lane["audit_outcome"] = "candidate_continuation_support_only"
    lane["downgrade_reason"] = ""
    lane["artifact_review_status"] = "ready_for_claim_audit"
    lane["adequacy_certificate_status"] = "pass"
    lane["counterexample_retention_status"] = "pass"
    lane["fixed_substrate_caution_status"] = "pass"
    lane["paper25_claim_language_tier_check"] = "pass"
    lane["runtime_evidence_refs"] = {
        "telemetry_refs": ["telemetry.jsonl"],
        "checkpoint_or_field_dump_refs": ["field_dump_manifest.json"],
        "selector_or_diagnostic_report_refs": ["selector_report.json"]
    }
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("Step-10 lane audit status is missing_artifact_remediation_required" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_catalog_overread() -> None:
    fixture = _load_json(FIXTURE_PATH)
    review = fixture["lane_claim_audits"][1]["catalog_status_reviews"][0]
    review["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("catalog_status=strong_candidate" in err and "cannot allow claim support" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_non_authoritative_descriptor_claim_support() -> None:
    fixture = _load_json(FIXTURE_PATH)
    descriptor_audit = fixture["lane_claim_audits"][1]["descriptor_authority_audit"]
    descriptor_audit["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("non-authoritative descriptors cannot allow claim support" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_descriptor_event_bridge_claim_support_before_envelope_pass() -> None:
    fixture = _load_json(FIXTURE_PATH)
    bridge_audit = fixture["lane_claim_audits"][1]["descriptor_event_bridge_claim_audit"]
    bridge_audit["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("claim support requires bridge_status=claim_audit_ready" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_topological_claim_tier_support() -> None:
    fixture = _load_json(FIXTURE_PATH)
    tier_audit = fixture["lane_claim_audits"][1]["topological_phenomenology_claim_tier_audit"]
    tier_audit["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("topological_phenomenology_claim_tier_audit cannot allow claim support" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_topological_blocked_wording() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lane_claim_audits"][1]["final_allowed_claim_wording"] = "collapse occurred"
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("final_allowed_claim_wording contains Step-17 blocked phrase: collapse occurred" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_descriptor_claim_ready_without_paper25_envelope() -> None:
    fixture = _load_json(FIXTURE_PATH)
    lane = fixture["lane_claim_audits"][1]
    lane["audit_outcome"] = "candidate_continuation_support_only"
    lane["downgrade_reason"] = ""
    lane["descriptor_authority_audit"]["source_authority"] = True
    lane["descriptor_authority_audit"]["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("claim support requires paper25_stronger_envelope_status=pass" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_accepted_catalog_without_scope_match() -> None:
    fixture = _load_json(FIXTURE_PATH)
    review = fixture["lane_claim_audits"][0]["catalog_status_reviews"][0]
    review["claim_support_allowed"] = True
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("accepted evidence can support claims only when scope" in err for err in errors)


def test_p26_claim_readiness_audit_rejects_wrong_authority_wording() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["evidence_authority_wording"]["expected_surfaces_role"] = "runtime_evidence"
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("evidence_authority_wording.expected_surfaces_role" in err for err in errors)


def test_p26_claim_readiness_audit_cross_validates_artifact_review_status() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lane_claim_audits"][0]["artifact_review_status"] = "ready_for_claim_audit"
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("artifact_review_status must match event_artifact_package_ref" in err for err in errors)


def test_p26_claim_readiness_audit_requires_all_canonical_lanes() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["lane_claim_audits"] = fixture["lane_claim_audits"][:2]
    errors = validate_p26_claim_readiness_audit(fixture)
    assert any("lane_claim_audits missing canonical lane ids" in err for err in errors)
