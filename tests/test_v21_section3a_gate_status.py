from __future__ import annotations

import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import v21_section3a_gate_status as s3gate  # noqa: E402


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, sort_keys=True) + "\n", encoding="utf-8")
    return path


def test_build_report_passes_when_canonical_and_legacy_are_aligned(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    canonical_path = _write_json(
        repo / "canonical.json",
        {
            "schema_id": "v21_section3a_parameter_effect_witness_dt_v1",
            "policy_id": "v21_section3a_parameter_effect_witness_dt_gate_v1",
            "hard_checks": {"all_pass": True},
        },
    )
    legacy_path = _write_json(
        repo / "legacy.json",
        {
            "schema_id": "v21_section3a_parameter_effect_witness_v1",
            "deprecation": {
                "status": "deprecated_noncanonical",
                "superseded_by_schema_id": "v21_section3a_parameter_effect_witness_dt_v1",
            },
        },
    )
    payload = s3gate.build_report(
        canonical_report_path=canonical_path,
        canonical_report=json.loads(canonical_path.read_text(encoding="utf-8")),
        legacy_report_path=legacy_path,
        legacy_report=json.loads(legacy_path.read_text(encoding="utf-8")),
    )
    assert payload["hard_checks"]["all_pass"] is True
    assert payload["summary"]["status"] == "canonicalized"


def test_build_report_fails_when_legacy_deprecation_missing(tmp_path: Path) -> None:
    repo = tmp_path / "repo"
    canonical_path = _write_json(
        repo / "canonical.json",
        {
            "schema_id": "v21_section3a_parameter_effect_witness_dt_v1",
            "policy_id": "v21_section3a_parameter_effect_witness_dt_gate_v1",
            "hard_checks": {"all_pass": True},
        },
    )
    legacy_path = _write_json(
        repo / "legacy.json",
        {
            "schema_id": "v21_section3a_parameter_effect_witness_v1",
            "deprecation": {},
        },
    )
    payload = s3gate.build_report(
        canonical_report_path=canonical_path,
        canonical_report=json.loads(canonical_path.read_text(encoding="utf-8")),
        legacy_report_path=legacy_path,
        legacy_report=json.loads(legacy_path.read_text(encoding="utf-8")),
    )
    assert payload["hard_checks"]["legacy_deprecation_present_hard_check_pass"] is False
    assert payload["hard_checks"]["all_pass"] is False
