from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26f_evidence_attachment_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26f_evidence_attachment,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26f_evidence_attachment_schema_v1.json"
ATTACHMENT_PATHS = [
    ROOT / "experiments" / "configs" / "p26f_p20_perturb_return_attachment_step19_2_positive_v1.json",
    ROOT / "experiments" / "configs" / "p26f_p21_spark_proxy_attachment_step19_2_positive_v1.json",
    ROOT / "experiments" / "configs" / "p26f_p22_witness_attachment_step19_2_positive_v1.json",
    ROOT / "experiments" / "configs" / "p26f_p23_split_validation_attachment_step19_2_positive_v1.json",
    ROOT / "experiments" / "configs" / "p26f_p24_governed_campaign_attachment_step19_2_positive_v1.json",
]


def _load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26f_evidence_attachment_schema_identity() -> None:
    schema = _load(SCHEMA_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION


def test_p26f_evidence_attachment_fixtures_validate() -> None:
    for path in ATTACHMENT_PATHS:
        assert validate_p26f_evidence_attachment(_load(path)) == []


def test_p26f_evidence_attachment_rejects_claim_support() -> None:
    fixture = _load(ATTACHMENT_PATHS[0])
    fixture["claim_boundary"]["claim_support_allowed"] = True
    errors = validate_p26f_evidence_attachment(fixture)
    assert any("claim_support_allowed must be false" in error for error in errors)


def test_p26f_evidence_attachment_rejects_scope_mismatch_as_claim_supporting() -> None:
    fixture = _load(ATTACHMENT_PATHS[0])
    fixture["attachment_mode"] = "scope_mismatch_record"
    fixture["evidence_summary"]["status"] = "candidate_support"
    errors = validate_p26f_evidence_attachment(fixture)
    assert any("scope_mismatch_record requires evidence_summary.status=scope_mismatch" in error for error in errors)


def test_p26f_evidence_attachment_rejects_missing_blocked_stronger_terms() -> None:
    fixture = _load(ATTACHMENT_PATHS[0])
    fixture["claim_boundary"]["blocked_stronger_terms"] = ["collapse"]
    errors = validate_p26f_evidence_attachment(fixture)
    assert any("blocked_stronger_terms must include semantic_transfer" in error for error in errors)


def test_p26f_evidence_attachment_rejects_claim_ceiling_drift() -> None:
    fixture = _load(ATTACHMENT_PATHS[2])
    fixture["claim_boundary"]["allowed_claim_ceiling"] = "diagnostic_only"
    errors = validate_p26f_evidence_attachment(fixture)
    assert any("allowed_claim_ceiling must match evidence_summary.p25_claim_ceiling" in error for error in errors)


def test_p26f_evidence_attachment_rejects_bad_source_paper_mapping() -> None:
    fixture = _load(ATTACHMENT_PATHS[2])
    fixture["source_paper"] = "paper_24"
    errors = validate_p26f_evidence_attachment(fixture)
    assert any("source_paper must be paper_22" in error for error in errors)
