from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_rich_region_descriptor_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_rich_region_descriptor,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_rich_region_descriptor_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_rich_region_descriptor_minimum_v1.json"
POSITIVE_PATH = ROOT / "experiments" / "configs" / "p26_rich_region_descriptor_canonical_positive_v1.json"
HOLDOUT_PATH = ROOT / "experiments" / "configs" / "p26_rich_region_descriptor_canonical_holdout_v1.json"
CONTROL_PATH = ROOT / "experiments" / "configs" / "p26_rich_region_descriptor_canonical_control_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_rich_region_descriptor_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    assert validate_p26_rich_region_descriptor(fixture) == []


def test_p26_rich_region_descriptor_canonical_fixtures_validate() -> None:
    for path in (POSITIVE_PATH, HOLDOUT_PATH, CONTROL_PATH):
        assert validate_p26_rich_region_descriptor(_load_json(path)) == []


def test_p26_rich_region_descriptor_rejects_solved_payload_flags() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["forbidden_source_payloads"]["solved_fluxes"] = True
    errors = validate_p26_rich_region_descriptor(fixture)
    assert "forbidden_source_payloads.solved_fluxes must be false" in errors


def test_p26_rich_region_descriptor_rejects_non_basin_basin_descriptor_ref() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["basin_descriptors"][0]["landscape_primitive_ref"] = "plasma_membrane"
    errors = validate_p26_rich_region_descriptor(fixture)
    assert any("must reference a basin primitive" in err for err in errors)


def test_p26_rich_region_descriptor_rejects_source_authority_without_source_gap_open() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["descriptor_status"] = "source_authoritative"
    fixture["authorability_gate"]["source_authority"] = True
    errors = validate_p26_rich_region_descriptor(fixture)
    assert any("source_gap_open" in err for err in errors)


def test_p26_rich_region_descriptor_rejects_unknown_corridor_ref() -> None:
    fixture = _load_json(POSITIVE_PATH)
    fixture["transport_corridor_descriptors"][0]["source_region_ref"] = "missing_region"
    errors = validate_p26_rich_region_descriptor(fixture)
    assert any("references unknown descriptor or region" in err for err in errors)


def test_p26_rich_region_descriptor_rejects_landscape_hash_drift() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["landscape_ref"]["landscape_sha256"] = "0" * 64
    errors = validate_p26_rich_region_descriptor(fixture)
    assert "landscape_ref.landscape_sha256 does not match referenced landscape" in errors
