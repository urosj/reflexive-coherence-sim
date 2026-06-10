from __future__ import annotations

import copy
import json
from pathlib import Path

from experiments.scripts.p26f_attachment_inventory_contract import (
    REQUIRED_FAMILIES,
    SCHEMA_ID,
    SCHEMA_VERSION,
    validate_p26f_attachment_inventory,
)


ROOT = Path(__file__).resolve().parents[1]
INVENTORY_PATH = ROOT / "experiments" / "configs" / "p26f_p20_p24_attachment_inventory_v1.json"


def _load_inventory() -> dict:
    return json.loads(INVENTORY_PATH.read_text(encoding="utf-8"))


def test_p26f_attachment_inventory_fixture_validates() -> None:
    inventory = _load_inventory()
    assert inventory["schema_id"] == SCHEMA_ID
    assert inventory["schema_version"] == SCHEMA_VERSION
    assert validate_p26f_attachment_inventory(inventory) == []


def test_p26f_attachment_inventory_requires_all_families() -> None:
    inventory = _load_inventory()
    inventory["family_records"] = inventory["family_records"][:-1]
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("missing required family p24_comparator_control" in error for error in errors)
    assert len({record["family"] for record in _load_inventory()["family_records"]}) == len(REQUIRED_FAMILIES)


def test_p26f_attachment_inventory_rejects_attachable_without_artifact_refs() -> None:
    inventory = _load_inventory()
    record = copy.deepcopy(inventory["family_records"][2])
    record["family"] = "p22_normal_form_witness"
    record["classification"] = "attachable_without_rerun"
    record["candidate_artifact_refs"] = []
    inventory["family_records"][2] = record
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("attachable_without_rerun requires at least one candidate_artifact_ref" in error for error in errors)


def test_p26f_attachment_inventory_rejects_adapter_without_native_shape_reason() -> None:
    inventory = _load_inventory()
    inventory["family_records"][2]["reason_codes"] = ["p26_summary_requires_p22_adapter"]
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("requires_adapter_record requires native_family_shape_missing reason code" in error for error in errors)


def test_p26f_attachment_inventory_rejects_new_run_without_new_run_reason() -> None:
    inventory = _load_inventory()
    inventory["family_records"][0]["reason_codes"] = ["paper20_artifact_not_attached"]
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("requires_new_minimal_run requires new_minimal_run_required reason code" in error for error in errors)


def test_p26f_attachment_inventory_rejects_p25_claim_promotion() -> None:
    inventory = _load_inventory()
    inventory["p25_attachment_policy"]["claim_promotion_allowed_by_inventory"] = True
    inventory["claim_support_allowed"] = True
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("claim_promotion_allowed_by_inventory must be false" in error for error in errors)
    assert any("claim_support_allowed must be false" in error for error in errors)


def test_p26f_attachment_inventory_rejects_p25_as_evidence_generator() -> None:
    inventory = _load_inventory()
    inventory["p25_attachment_policy"]["p25_generates_evidence_families"] = True
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("p25_generates_evidence_families must be false" in error for error in errors)


def test_p26f_attachment_inventory_rejects_invalid_p25_classification() -> None:
    inventory = _load_inventory()
    inventory["family_records"][2]["p25_evidence_classification"] = "made_up_class"
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("p25_evidence_classification has invalid value made_up_class" in error for error in errors)


def test_p26f_attachment_inventory_rejects_missing_counterexample_ref() -> None:
    inventory = _load_inventory()
    inventory["family_records"][2]["counterexample_ref"] = "experiments/configs/does_not_exist.json"
    errors = validate_p26f_attachment_inventory(inventory)
    assert any("counterexample_ref does not exist" in error for error in errors)
