from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from p26_e2e_pipeline_verification_contract import (  # noqa: E402
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_e2e_pipeline_verification,
)


VENV_PYTHON = ROOT / "venv" / "bin" / "python"
PYTHON_BIN = str(VENV_PYTHON) if VENV_PYTHON.exists() else sys.executable
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_e2e_pipeline_verification_schema_v1.json"
POSITIVE_PATH = ROOT / "experiments" / "configs" / "p26_e2e_pipeline_canonical_positive_v1.json"
HOLDOUT_PATH = ROOT / "experiments" / "configs" / "p26_e2e_pipeline_canonical_holdout_v1.json"
POSITIVE_AFTER_STEP18_PATH = ROOT / "experiments" / "configs" / "p26_e2e_pipeline_canonical_positive_after_step18_v1.json"
HOLDOUT_AFTER_STEP18_PATH = ROOT / "experiments" / "configs" / "p26_e2e_pipeline_canonical_holdout_after_step18_v1.json"
POSITIVE_AFTER_STEP19_2_UNBLOCKED_PATH = (
    ROOT / "experiments" / "configs" / "p26_e2e_pipeline_canonical_positive_after_step19_2_positive_unblocked_v1.json"
)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_e2e_pipeline_verification_canonical_fixtures_validate() -> None:
    schema = _load_json(SCHEMA_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    for path in (
        POSITIVE_PATH,
        HOLDOUT_PATH,
        POSITIVE_AFTER_STEP18_PATH,
        HOLDOUT_AFTER_STEP18_PATH,
        POSITIVE_AFTER_STEP19_2_UNBLOCKED_PATH,
    ):
        assert validate_p26_e2e_pipeline_verification(_load_json(path)) == []


def test_p26_e2e_pipeline_verification_accepts_candidate_evidence_non_promoting_pass() -> None:
    fixture = _load_json(POSITIVE_AFTER_STEP19_2_UNBLOCKED_PATH)
    assert fixture["verification_status"] == "pass_non_promoting"
    assert fixture["paper25_envelope_status"] == "present_and_aligned_candidate_evidence_audit_pending"
    assert "candidate_event_evidence_non_promoting" in fixture["final_blocker_summary"]
    assert validate_p26_e2e_pipeline_verification(fixture) == []


def test_p26_e2e_pipeline_verification_rejects_invalid_status() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["verification_status"] = "partial_pass"
    errors = validate_p26_e2e_pipeline_verification(fixture)
    assert any("verification_status has invalid value" in err for err in errors)


def test_p26_e2e_pipeline_verification_rejects_missing_artifact_ref() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["step_chain_refs"]["step_7_runtime_diagnostics_ref"] = "experiments/configs/missing_step7.json"
    errors = validate_p26_e2e_pipeline_verification(fixture)
    assert any("step_chain_refs.step_7_runtime_diagnostics_ref does not resolve" in err for err in errors)


def test_p26_e2e_pipeline_verification_rejects_pass_with_provenance_mismatch() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["provenance_match"] = False
    fixture["provenance_mismatch_reason_codes"] = ["runtime_code_surface"]
    errors = validate_p26_e2e_pipeline_verification(fixture)
    assert any("pass_non_promoting requires provenance_match=true" in err for err in errors)


def test_p26_e2e_pipeline_verification_requires_blocker_for_non_promoting_pass() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["final_blocker_summary"] = ["placeholder_p20_p24_evidence_families"]
    errors = validate_p26_e2e_pipeline_verification(fixture)
    assert any("pass_non_promoting requires either paper25_envelope_missing" in err for err in errors)


def test_p26_e2e_pipeline_verifier_generates_valid_positive_report(tmp_path: Path) -> None:
    out = tmp_path / "positive_e2e.json"
    cmd = [
        PYTHON_BIN,
        str(ROOT / "experiments" / "scripts" / "p26_verify_end_to_end_pipeline.py"),
        "--lane",
        "positive",
        "--out",
        str(out),
    ]
    subprocess.run(cmd, check=True, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    payload = _load_json(out)
    assert payload["verification_status"] == "pass_non_promoting"
    assert payload["paper25_envelope_status"] == "missing"
    assert validate_p26_e2e_pipeline_verification(payload) == []
