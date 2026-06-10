from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_representation_adequacy_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_representation_adequacy_optin,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_representation_adequacy_optin_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_minimum_v1.json"
RICH_FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_representation_adequacy_optin_rich_descriptor_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_representation_adequacy_optin_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert errors == []


def test_p26_representation_adequacy_optin_requires_fail_closed_true() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["fail_closed"] = False
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert "fail_closed must be true for adequacy opt-in" in errors


def test_p26_representation_adequacy_optin_rejects_unknown_requested_artifact() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["requested_artifacts"] = ["bogus_report"]
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert any("requested_artifacts has invalid values" in err for err in errors)


def test_p26_representation_adequacy_optin_rejects_bad_diagnostic_pack_version() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["diagnostic_pack_version"] = "diagpack-one"
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert "diagnostic_pack_version must match p26_diag_pack_vN" in errors


def test_p26_representation_adequacy_optin_rejects_duplicate_requested_artifacts() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["requested_artifacts"] = [
        "geometry_summary_report",
        "geometry_summary_report"
    ]
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert "requested_artifacts must not contain duplicates" in errors


def test_p26_representation_adequacy_optin_rejects_direct_translation_with_enrichment_authority() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["translation_mode"] = "direct_translation"
    fixture["semantic_authority"] = "explicit_enrichment"
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert any("direct_translation" in err for err in errors)


def test_p26_representation_adequacy_optin_allows_rich_descriptor_report_when_declared() -> None:
    fixture = _load_json(RICH_FIXTURE_PATH)
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert errors == []


def test_p26_representation_adequacy_optin_requires_descriptor_ref_for_rich_report() -> None:
    fixture = _load_json(RICH_FIXTURE_PATH)
    del fixture["rich_region_descriptor_ref"]
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert any("rich_region_descriptor_ref is required" in err for err in errors)


def test_p26_representation_adequacy_optin_requires_extension_mode_for_rich_report() -> None:
    fixture = _load_json(RICH_FIXTURE_PATH)
    fixture["source_semantics_mode"] = "compact_kernel"
    errors = validate_p26_representation_adequacy_optin(fixture)
    assert any("kernel_plus_pde_extension" in err for err in errors)
