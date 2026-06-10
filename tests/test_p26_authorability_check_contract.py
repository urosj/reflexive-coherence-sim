from __future__ import annotations

import json
from pathlib import Path

from experiments.scripts.p26_authorability_check_contract import (
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26_authorability_check,
)


ROOT = Path(__file__).resolve().parents[1]
SCHEMA_PATH = ROOT / "experiments" / "schemas" / "p26" / "p26_authorability_check_schema_v1.json"
FIXTURE_PATH = ROOT / "experiments" / "configs" / "p26_authorability_check_minimum_v1.json"


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def test_p26_authorability_minimum_fixture_validates() -> None:
    schema = _load_json(SCHEMA_PATH)
    fixture = _load_json(FIXTURE_PATH)
    assert schema["schema_id"] == SCHEMA_ID
    assert schema["schema_version"] == SCHEMA_VERSION
    errors = validate_p26_authorability_check(fixture)
    assert errors == []


def test_p26_authorability_requires_retained_negative_when_declared() -> None:
    fixture = _load_json(FIXTURE_PATH)
    del fixture["comparison_bundle"]["retained_negative_lane"]
    errors = validate_p26_authorability_check(fixture)
    assert any("retained_negative" in err for err in errors)


def test_p26_authorability_allows_optional_retained_negative_path() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["comparison_bundle"]["retained_negative_required"] = False
    del fixture["comparison_bundle"]["retained_negative_lane"]
    errors = validate_p26_authorability_check(fixture)
    assert errors == []


def test_p26_authorability_source_gap_open_requires_promotion_allowed() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "source_gap_open"
    fixture["question_answers"]["existing_structure_already_authors_distinction"] = False
    fixture["reason_codes"] = []
    errors = validate_p26_authorability_check(fixture)
    assert any("promotion_allowed=true" in err for err in errors)


def test_p26_authorability_source_gap_open_requires_exactly_one_authoritative_family() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "source_gap_open"
    fixture["question_answers"]["existing_structure_already_authors_distinction"] = False
    fixture["promotion_decision"]["promotion_allowed"] = True
    fixture["reason_codes"] = []
    fixture["comparison_accounting"]["semantically_authoritative_difference_families"] = [
        "basin_ridge_valley_geometry",
        "policy_semantics"
    ]
    errors = validate_p26_authorability_check(fixture)
    assert any("exactly one semantically authoritative difference family" in err for err in errors)


def test_p26_authorability_source_gap_open_requires_pre_run_geometry_bearing() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "source_gap_open"
    fixture["question_answers"]["existing_structure_already_authors_distinction"] = False
    fixture["question_answers"]["distinction_pre_run_geometry_bearing"] = False
    fixture["promotion_decision"]["promotion_allowed"] = True
    fixture["reason_codes"] = []
    errors = validate_p26_authorability_check(fixture)
    assert any("distinction_pre_run_geometry_bearing=true" in err for err in errors)


def test_p26_authorability_source_gap_open_requires_direct_translation_path() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "source_gap_open"
    fixture["question_answers"]["existing_structure_already_authors_distinction"] = False
    fixture["question_answers"]["direct_translation_path_available"] = False
    fixture["promotion_decision"]["promotion_allowed"] = True
    fixture["reason_codes"] = []
    errors = validate_p26_authorability_check(fixture)
    assert any("direct_translation_path_available=true" in err for err in errors)


def test_p26_authorability_multi_field_bundle_is_explicitly_collective() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["proposed_source_fields"].append(
        {
            "field_name": "corridor_permission_bias",
            "distinction_summary": "Second field in the same shared geometric distinction bundle."
        }
    )
    errors = validate_p26_authorability_check(fixture)
    assert errors == []


def test_p26_authorability_runtime_only_trace_requires_runtime_reason_code() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "runtime_only_trace"
    fixture["question_answers"]["runtime_trace_only_classification"] = True
    fixture["reason_codes"] = []
    errors = validate_p26_authorability_check(fixture)
    assert any("runtime_trace_only_not_source_authorable" in err for err in errors)


def test_p26_authorability_invalid_multiple_deltas_requires_matching_reason_code() -> None:
    fixture = _load_json(FIXTURE_PATH)
    fixture["authorability_outcome"] = "comparison_invalid_multiple_semantic_deltas"
    fixture["comparison_accounting"]["invalidating_multiple_semantic_deltas"] = True
    fixture["reason_codes"] = []
    errors = validate_p26_authorability_check(fixture)
    assert any("multiple_semantic_deltas_invalid" in err for err in errors)
