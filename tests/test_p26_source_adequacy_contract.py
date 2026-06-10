from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_source_adequacy_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_source_adequacy_contract,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_source_adequacy_contract_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_source_adequacy_contract_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_source_adequacy_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    errors = validate_p26_source_adequacy_contract(fixture)
    assert errors == []


def test_p26_source_adequacy_requires_holdout_when_claim_requires_it() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["landscapes"] = [entry for entry in fixture["landscapes"] if entry["role"] != "holdout"]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("holdout" in err for err in errors)


def test_p26_source_adequacy_comparator_set_may_not_be_control_only() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["comparator_set"]["landscape_ids"] = ["cell_1_control"]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("non-control comparator landscape" in err or "only control landscapes" in err for err in errors)


def test_p26_source_adequacy_candidate_claim_requires_boundary_or_holdout_comparator() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["comparator_set"]["landscape_ids"] = ["cell_1_control"]
    fixture["claim_requirements"]["requires_declared_holdout"] = False
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("boundary or holdout" in err for err in errors)


def test_p26_source_adequacy_rejects_compact_kernel_with_extension_fields() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["landscapes"][0]["pde_extension_field_names"] = ["center_coupling_bias"]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("compact_kernel" in err for err in errors)


def test_p26_source_adequacy_requires_stronger_field_proposals_to_be_directly_authorable() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["source_semantics_boundary"]["existing_basin_ridge_valley_sufficient"] = False
    fixture["source_semantics_boundary"]["richer_source_semantics_required"] = True
    fixture["richer_field_proposals"] = [
        {
            "field_name": "center_coupling_bias",
            "distinction_summary": "Distinguish blocked and permissive center mediation at the source layer.",
            "pre_run_geometry_bearing": True,
            "existing_structure_cannot_author": True,
            "direct_translation_path_defined": False
        }
    ]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("direct translation path" in err for err in errors)


def test_p26_source_adequacy_rejects_forbidden_source_imports() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["forbidden_source_imports_present"] = ["solved_hessian"]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert any("forbidden_source_imports_present" in err for err in errors)


def test_p26_source_adequacy_pass_requires_empty_reason_codes() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["reason_codes"] = ["geometry_semantics_too_thin"]
    errors = validate_p26_source_adequacy_contract(fixture)
    assert "source_adequacy_status=pass requires empty reason_codes" in errors
