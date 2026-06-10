from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26f_p20_p24_attachment_inventory_v1"
SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

REQUIRED_FAMILIES = {
    "p20_perturb_return",
    "p21_spark_proxy_sensitivity",
    "p22_normal_form_witness",
    "p23_basin_split_validation",
    "p24_comparator_control",
}
SOURCE_PAPERS = {"paper_20", "paper_21", "paper_22", "paper_23", "paper_24"}
CLASSIFICATIONS = {
    "attachable_without_rerun",
    "requires_adapter_record",
    "requires_new_minimal_run",
    "scope_mismatch",
    "not_available",
}
P25_EVIDENCE_CLASSIFICATIONS = {
    "accepted",
    "strong_candidate",
    "candidate",
    "diagnostic",
    "superseded",
    "rejected",
    "needs_rerun",
    "not_available",
    "scope_mismatch",
}
P25_CLAIM_CEILINGS = {
    "not_available",
    "diagnostic_only",
    "descriptive_only",
    "candidate_event_only",
    "candidate_continuation_support_only",
    "bounded_claim_ready",
}
SCOPE_CHECK_KEYS = {
    "lane_id_match",
    "runtime_code_surface_match",
    "diagnostic_pack_match",
    "comparator_bundle_match",
    "descriptor_scope_match",
    "retained_negative_scope_match",
    "seed_replicate_scope_match",
}
REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "inventory_id",
    "generated_at_utc",
    "lane_id",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "runtime_code_surface",
    "diagnostic_pack_version",
    "rich_region_descriptor_ref",
    "p25_authority_refs",
    "p25_attachment_policy",
    "step19_2_input_refs",
    "output_roots_inspected",
    "config_patterns_inspected",
    "family_records",
    "inventory_status",
    "claim_support_allowed",
    "non_claims",
}


def _require_string(name: str, value: Any, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be a non-empty string")
        return ""
    return value


def _require_bool(name: str, value: Any, errors: list[str]) -> bool:
    if not isinstance(value, bool):
        errors.append(f"{name} must be a boolean")
        return False
    return value


def _require_string_array(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _validate_existing_ref(name: str, ref: str, errors: list[str]) -> None:
    path = Path(ref)
    if not path.is_absolute():
        path = REPO_ROOT / path
    if not path.exists():
        errors.append(f"{name} does not exist: {ref}")


def _validate_p25_policy(payload: dict[str, Any], errors: list[str]) -> None:
    refs = _require_string_array("p25_authority_refs", payload.get("p25_authority_refs"), errors, min_items=3)
    for idx, ref in enumerate(refs):
        _validate_existing_ref(f"p25_authority_refs[{idx}]", ref, errors)

    policy = payload.get("p25_attachment_policy")
    if not isinstance(policy, dict):
        errors.append("p25_attachment_policy must be an object")
        return
    for key in (
        "authority_order_applied",
        "claim_language_control_applied",
        "evidence_class_control_applied",
        "fixed_substrate_caution_required",
        "same_scope_retained_negative_required_for_candidate_wording",
    ):
        if policy.get(key) is not True:
            errors.append(f"p25_attachment_policy.{key} must be true")
    if policy.get("claim_promotion_allowed_by_inventory") is not False:
        errors.append("p25_attachment_policy.claim_promotion_allowed_by_inventory must be false")
    if policy.get("p25_generates_evidence_families") is not False:
        errors.append("p25_attachment_policy.p25_generates_evidence_families must be false")
    if policy.get("p25_role") != "classification_authority_and_claim_governance_only":
        errors.append("p25_attachment_policy.p25_role must be classification_authority_and_claim_governance_only")


def _validate_step19_inputs(value: Any, errors: list[str]) -> None:
    if not isinstance(value, dict):
        errors.append("step19_2_input_refs must be an object")
        return
    required = {
        "campaign_summary",
        "seed_review",
        "positive_bridge",
        "holdout_bridge",
        "positive_runtime_geometry_diagnostics",
        "positive_event_artifact_package",
    }
    missing = required - set(value)
    for key in sorted(missing):
        errors.append(f"step19_2_input_refs missing {key}")
    for key, ref in value.items():
        if isinstance(ref, str):
            _validate_existing_ref(f"step19_2_input_refs.{key}", ref, errors)
        else:
            errors.append(f"step19_2_input_refs.{key} must be a string")


def _validate_scope_checks(name: str, value: Any, errors: list[str]) -> dict[str, bool]:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return {}
    missing = SCOPE_CHECK_KEYS - set(value)
    extra = set(value) - SCOPE_CHECK_KEYS
    for key in sorted(missing):
        errors.append(f"{name} missing {key}")
    for key in sorted(extra):
        errors.append(f"{name} has unknown key {key}")
    out: dict[str, bool] = {}
    for key in sorted(SCOPE_CHECK_KEYS & set(value)):
        out[key] = _require_bool(f"{name}.{key}", value.get(key), errors)
    return out


def _validate_family_record(idx: int, value: Any, errors: list[str]) -> str | None:
    name = f"family_records[{idx}]"
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None

    family = _require_string(f"{name}.family", value.get("family"), errors)
    source_paper = _require_string(f"{name}.source_paper", value.get("source_paper"), errors)
    classification = _require_string(f"{name}.classification", value.get("classification"), errors)
    candidate_refs = _require_string_array(f"{name}.candidate_artifact_refs", value.get("candidate_artifact_refs"), errors)
    source_refs = _require_string_array(f"{name}.source_data_refs", value.get("source_data_refs"), errors)
    scope_checks = _validate_scope_checks(f"{name}.scope_checks", value.get("scope_checks"), errors)
    reason_codes = _require_string_array(f"{name}.reason_codes", value.get("reason_codes"), errors, min_items=1)

    p25_classification = _require_string(
        f"{name}.p25_evidence_classification", value.get("p25_evidence_classification"), errors
    )
    p25_claim_ceiling = _require_string(f"{name}.p25_claim_ceiling", value.get("p25_claim_ceiling"), errors)
    holdout_classification = _require_string(
        f"{name}.holdout_evidence_classification", value.get("holdout_evidence_classification"), errors
    )
    _require_string(f"{name}.p25_evidence_class_basis", value.get("p25_evidence_class_basis"), errors)
    _require_string(f"{name}.p25_claim_boundary", value.get("p25_claim_boundary"), errors)
    _require_bool(f"{name}.fixed_substrate_caution", value.get("fixed_substrate_caution"), errors)
    counterexample_ref = _require_string(f"{name}.counterexample_ref", value.get("counterexample_ref"), errors)
    _require_string(f"{name}.next_action", value.get("next_action"), errors)

    if family and family not in REQUIRED_FAMILIES:
        errors.append(f"{name}.family has invalid value {family}")
    if source_paper and source_paper not in SOURCE_PAPERS:
        errors.append(f"{name}.source_paper has invalid value {source_paper}")
    if classification and classification not in CLASSIFICATIONS:
        errors.append(f"{name}.classification has invalid value {classification}")
    if p25_classification and p25_classification not in P25_EVIDENCE_CLASSIFICATIONS:
        errors.append(f"{name}.p25_evidence_classification has invalid value {p25_classification}")
    if holdout_classification and holdout_classification not in P25_EVIDENCE_CLASSIFICATIONS:
        errors.append(f"{name}.holdout_evidence_classification has invalid value {holdout_classification}")
    if p25_claim_ceiling and p25_claim_ceiling not in P25_CLAIM_CEILINGS:
        errors.append(f"{name}.p25_claim_ceiling has invalid value {p25_claim_ceiling}")
    if counterexample_ref:
        _validate_existing_ref(f"{name}.counterexample_ref", counterexample_ref, errors)

    for ref_idx, ref in enumerate(candidate_refs):
        _validate_existing_ref(f"{name}.candidate_artifact_refs[{ref_idx}]", ref, errors)
    for ref_idx, ref in enumerate(source_refs):
        _validate_existing_ref(f"{name}.source_data_refs[{ref_idx}]", ref, errors)

    all_scope_checks_pass = bool(scope_checks) and all(scope_checks.values())
    if classification == "attachable_without_rerun":
        if not candidate_refs:
            errors.append(f"{name} attachable_without_rerun requires at least one candidate_artifact_ref")
        if not all_scope_checks_pass:
            errors.append(f"{name} attachable_without_rerun requires all scope checks to pass")
    elif classification == "requires_adapter_record":
        if not source_refs:
            errors.append(f"{name} requires_adapter_record requires source_data_refs")
        if not all_scope_checks_pass:
            errors.append(f"{name} requires_adapter_record requires all scope checks to pass")
        if "native_family_shape_missing" not in reason_codes:
            errors.append(f"{name} requires_adapter_record requires native_family_shape_missing reason code")
    elif classification == "requires_new_minimal_run":
        if "new_minimal_run_required" not in reason_codes:
            errors.append(f"{name} requires_new_minimal_run requires new_minimal_run_required reason code")
        if p25_classification != "needs_rerun":
            errors.append(f"{name} requires_new_minimal_run requires p25_evidence_classification=needs_rerun")
        if p25_claim_ceiling != "not_available":
            errors.append(f"{name} requires_new_minimal_run requires p25_claim_ceiling=not_available")
    elif classification == "scope_mismatch":
        if all_scope_checks_pass:
            errors.append(f"{name} scope_mismatch requires at least one failed scope check")
    elif classification == "not_available":
        if not any(code in reason_codes for code in ("missing_machinery", "out_of_scope_family", "deferred_campaign_cost")):
            errors.append(f"{name} not_available requires a missing/out-of-scope/deferred reason code")

    if p25_claim_ceiling != "not_available" and not value.get("fixed_substrate_caution"):
        errors.append(f"{name} non-empty P25 claim ceiling requires fixed_substrate_caution=true")

    return family or None


def validate_p26f_attachment_inventory(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    missing = REQUIRED_TOP_LEVEL_KEYS - set(payload)
    for key in sorted(missing):
        errors.append(f"missing required top-level key: {key}")

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != "paper_26":
        errors.append("paper_id must be paper_26")
    if payload.get("claim_support_allowed") is not False:
        errors.append("claim_support_allowed must be false for Step-22 inventory")
    if payload.get("inventory_status") != "complete_non_promoting":
        errors.append("inventory_status must be complete_non_promoting")

    for key in (
        "inventory_id",
        "generated_at_utc",
        "lane_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "runtime_code_surface",
        "diagnostic_pack_version",
        "rich_region_descriptor_ref",
    ):
        _require_string(key, payload.get(key), errors)

    descriptor_ref = payload.get("rich_region_descriptor_ref")
    if isinstance(descriptor_ref, str):
        _validate_existing_ref("rich_region_descriptor_ref", descriptor_ref, errors)

    _validate_p25_policy(payload, errors)
    _validate_step19_inputs(payload.get("step19_2_input_refs"), errors)
    _require_string_array("config_patterns_inspected", payload.get("config_patterns_inspected"), errors, min_items=1)
    _require_string_array("non_claims", payload.get("non_claims"), errors, min_items=1)

    output_roots = payload.get("output_roots_inspected")
    if not isinstance(output_roots, list) or not output_roots:
        errors.append("output_roots_inspected must be a non-empty array")
    else:
        for idx, item in enumerate(output_roots):
            name = f"output_roots_inspected[{idx}]"
            if not isinstance(item, dict):
                errors.append(f"{name} must be an object")
                continue
            _require_string(f"{name}.path", item.get("path"), errors)
            _require_bool(f"{name}.exists", item.get("exists"), errors)
            _require_string(f"{name}.finding", item.get("finding"), errors)

    records = payload.get("family_records")
    if not isinstance(records, list):
        errors.append("family_records must be an array")
        return errors

    seen: set[str] = set()
    for idx, record in enumerate(records):
        family = _validate_family_record(idx, record, errors)
        if not family:
            continue
        if family in seen:
            errors.append(f"family_records duplicates {family}")
        seen.add(family)

    missing_families = REQUIRED_FAMILIES - seen
    extra_families = seen - REQUIRED_FAMILIES
    for family in sorted(missing_families):
        errors.append(f"family_records missing required family {family}")
    for family in sorted(extra_families):
        errors.append(f"family_records has unexpected family {family}")

    return errors


def main(argv: list[str]) -> int:
    path = Path(argv[1]) if len(argv) > 1 else REPO_ROOT / "experiments/configs/p26f_p20_p24_attachment_inventory_v1.json"
    payload = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_p26f_attachment_inventory(payload)
    if errors:
        for error in errors:
            print(error)
        return 1
    print(f"{path}: ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
