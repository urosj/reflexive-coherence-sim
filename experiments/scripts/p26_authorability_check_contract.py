from __future__ import annotations

from typing import Any


SCHEMA_ID = "p26_authorability_check_v1"
SCHEMA_VERSION = "1.0.0"
SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID = "p26_source_adequacy_contract_v1"
SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION = "1.0.0"

AUTHORABILITY_OUTCOMES = {
    "existing_structure_sufficient",
    "source_gap_open",
    "runtime_only_trace",
    "comparison_invalid_multiple_semantic_deltas",
}

REASON_CODES = {
    "missing_positive_lane",
    "missing_control_or_suppressor_lane",
    "missing_retained_negative",
    "comparison_scope_mismatch",
    "distinction_not_pre_run_geometry_bearing",
    "existing_structure_already_authors_condition",
    "runtime_trace_only_not_source_authorable",
    "no_direct_translation_path",
    "multiple_semantic_deltas_invalid",
    "authoritative_difference_underspecified",
}

ROLE_UNDER_TESTS = {"positive", "control_or_suppressor", "retained_negative"}

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "generated_at_utc",
    "authorability_check_id",
    "source_adequacy_contract_ref",
    "source_adequacy_contract_schema_id",
    "source_adequacy_contract_schema_version",
    "source_bundle_id",
    "scope",
    "proposal_evaluation_scope",
    "proposed_source_fields",
    "comparison_bundle",
    "question_answers",
    "comparison_accounting",
    "authorability_outcome",
    "promotion_decision",
    "pass_predicates_satisfied",
    "fail_predicates_triggered",
    "reason_codes",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _validate_lane_ref(name: str, value: Any, expected_role: str, errors: list[str]) -> dict[str, Any] | None:
    lane = _require_mapping(name, value, errors)
    if lane is None:
        return None
    for key in ("lane_id", "landscape_id", "role_under_test"):
        if not isinstance(lane.get(key), str) or not lane[key].strip():
            errors.append(f"{name}.{key} must be a non-empty string")
    role = lane.get("role_under_test")
    if role not in ROLE_UNDER_TESTS:
        errors.append(f"{name}.role_under_test has invalid value")
    elif role != expected_role:
        errors.append(f"{name}.role_under_test must be {expected_role}")
    return lane


def validate_p26_authorability_check(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    missing_top = sorted(REQUIRED_TOP_LEVEL_KEYS - payload.keys())
    if missing_top:
        errors.append(f"missing top-level keys: {', '.join(missing_top)}")
        return errors

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != "paper_26":
        errors.append("paper_id must be paper_26")
    for key in (
        "generated_at_utc",
        "authorability_check_id",
        "source_adequacy_contract_ref",
        "source_bundle_id",
    ):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append(f"{key} must be a non-empty string")
    if payload.get("source_adequacy_contract_schema_id") != SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID:
        errors.append(
            f"source_adequacy_contract_schema_id must be {SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID}"
        )
    if payload.get("source_adequacy_contract_schema_version") != SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION:
        errors.append(
            f"source_adequacy_contract_schema_version must be {SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION}"
        )

    scope = _require_mapping("scope", payload.get("scope"), errors)
    if scope is not None:
        for key in ("family", "anchor", "policy_readback_condition_id"):
            if not isinstance(scope.get(key), str) or not scope[key].strip():
                errors.append(f"scope.{key} must be a non-empty string")

    if payload.get("proposal_evaluation_scope") != "shared_distinction_bundle":
        errors.append("proposal_evaluation_scope must be shared_distinction_bundle")

    proposed_fields = payload.get("proposed_source_fields")
    if not isinstance(proposed_fields, list) or not proposed_fields:
        errors.append("proposed_source_fields must be a non-empty array")
        proposed_fields = []
    for idx, proposal in enumerate(proposed_fields):
        item = _require_mapping(f"proposed_source_fields[{idx}]", proposal, errors)
        if item is None:
            continue
        for key in ("field_name", "distinction_summary"):
            if not isinstance(item.get(key), str) or not item[key].strip():
                errors.append(f"proposed_source_fields[{idx}].{key} must be a non-empty string")

    comparison_bundle = _require_mapping("comparison_bundle", payload.get("comparison_bundle"), errors)
    positive_lane = None
    control_lane = None
    retained_negative_lane = None
    if comparison_bundle is not None:
        if not isinstance(comparison_bundle.get("bundle_id"), str) or not comparison_bundle["bundle_id"].strip():
            errors.append("comparison_bundle.bundle_id must be a non-empty string")
        resolution_mode = comparison_bundle.get("reference_resolution_mode")
        if resolution_mode not in {"conceptual_fixture", "concrete_lane_reference"}:
            errors.append(
                "comparison_bundle.reference_resolution_mode must be conceptual_fixture or concrete_lane_reference"
            )
        positive_lane = _validate_lane_ref(
            "comparison_bundle.positive_lane",
            comparison_bundle.get("positive_lane"),
            "positive",
            errors,
        )
        control_lane = _validate_lane_ref(
            "comparison_bundle.control_or_suppressor_lane",
            comparison_bundle.get("control_or_suppressor_lane"),
            "control_or_suppressor",
            errors,
        )
        retained_required = comparison_bundle.get("retained_negative_required")
        if not isinstance(retained_required, bool):
            errors.append("comparison_bundle.retained_negative_required must be boolean")
            retained_required = False
        if not isinstance(comparison_bundle.get("matched_policy_readback_conditions"), bool):
            errors.append("comparison_bundle.matched_policy_readback_conditions must be boolean")
        elif comparison_bundle.get("matched_policy_readback_conditions") is not True:
            errors.append("authorability checks require matched policy/readback conditions")
        if retained_required:
            retained_negative_lane = _validate_lane_ref(
                "comparison_bundle.retained_negative_lane",
                comparison_bundle.get("retained_negative_lane"),
                "retained_negative",
                errors,
            )
            if comparison_bundle.get("retained_negative_lane") is None:
                errors.append("comparison_bundle.retained_negative_required=true requires retained_negative_lane")
        elif comparison_bundle.get("retained_negative_lane") is not None:
            retained_negative_lane = _validate_lane_ref(
                "comparison_bundle.retained_negative_lane",
                comparison_bundle.get("retained_negative_lane"),
                "retained_negative",
                errors,
            )

    lane_ids: list[str] = []
    for lane in (positive_lane, control_lane, retained_negative_lane):
        if isinstance(lane, dict):
            lane_id = lane.get("lane_id")
            if isinstance(lane_id, str) and lane_id.strip():
                lane_ids.append(lane_id)
    if len(lane_ids) != len(set(lane_ids)):
        errors.append("comparison bundle lane_id values must be distinct")

    questions = _require_mapping("question_answers", payload.get("question_answers"), errors)
    if questions is not None:
        for key in (
            "distinction_pre_run_geometry_bearing",
            "existing_structure_already_authors_distinction",
            "runtime_trace_only_classification",
            "direct_translation_path_available",
        ):
            if not isinstance(questions.get(key), bool):
                errors.append(f"question_answers.{key} must be boolean")

    comparison_accounting = _require_mapping("comparison_accounting", payload.get("comparison_accounting"), errors)
    under_test: list[str] = []
    held_fixed: list[str] = []
    authoritative: list[str] = []
    invalid_multiple = False
    if comparison_accounting is not None:
        under_test = _require_array_of_strings(
            "comparison_accounting.semantic_differences_under_test",
            comparison_accounting.get("semantic_differences_under_test"),
            errors,
            min_items=1,
        )
        held_fixed = _require_array_of_strings(
            "comparison_accounting.semantic_differences_held_fixed",
            comparison_accounting.get("semantic_differences_held_fixed"),
            errors,
            min_items=1,
        )
        authoritative = _require_array_of_strings(
            "comparison_accounting.semantically_authoritative_difference_families",
            comparison_accounting.get("semantically_authoritative_difference_families"),
            errors,
            min_items=1,
        )
        if not isinstance(comparison_accounting.get("invalidating_multiple_semantic_deltas"), bool):
            errors.append("comparison_accounting.invalidating_multiple_semantic_deltas must be boolean")
        else:
            invalid_multiple = comparison_accounting["invalidating_multiple_semantic_deltas"]

    outcome = payload.get("authorability_outcome")
    if outcome not in AUTHORABILITY_OUTCOMES:
        errors.append("authorability_outcome has invalid value")

    promotion_decision = _require_mapping("promotion_decision", payload.get("promotion_decision"), errors)
    promotion_allowed = False
    if promotion_decision is not None:
        if not isinstance(promotion_decision.get("promotion_allowed"), bool):
            errors.append("promotion_decision.promotion_allowed must be boolean")
        else:
            promotion_allowed = promotion_decision["promotion_allowed"]
        if not isinstance(promotion_decision.get("decision_summary"), str) or not promotion_decision["decision_summary"].strip():
            errors.append("promotion_decision.decision_summary must be a non-empty string")

    _require_array_of_strings("pass_predicates_satisfied", payload.get("pass_predicates_satisfied"), errors)
    _require_array_of_strings("fail_predicates_triggered", payload.get("fail_predicates_triggered"), errors)
    reason_codes = _require_array_of_strings("reason_codes", payload.get("reason_codes"), errors)
    invalid_reasons = sorted(item for item in reason_codes if item not in REASON_CODES)
    if invalid_reasons:
        errors.append(f"reason_codes has invalid values: {', '.join(invalid_reasons)}")

    if outcome == "source_gap_open":
        if questions is not None:
            if questions.get("distinction_pre_run_geometry_bearing") is not True:
                errors.append("source_gap_open requires distinction_pre_run_geometry_bearing=true")
            if questions.get("existing_structure_already_authors_distinction") is not False:
                errors.append("source_gap_open requires existing_structure_already_authors_distinction=false")
            if questions.get("runtime_trace_only_classification") is not False:
                errors.append("source_gap_open requires runtime_trace_only_classification=false")
            if questions.get("direct_translation_path_available") is not True:
                errors.append("source_gap_open requires direct_translation_path_available=true")
        if invalid_multiple:
            errors.append("source_gap_open is incompatible with invalidating_multiple_semantic_deltas=true")
        if len(authoritative) != 1:
            errors.append("source_gap_open requires exactly one semantically authoritative difference family")
        if not promotion_allowed:
            errors.append("source_gap_open requires promotion_decision.promotion_allowed=true")
        if reason_codes:
            errors.append("source_gap_open requires empty reason_codes")
        if len(proposed_fields) > 1 and payload.get("proposal_evaluation_scope") != "shared_distinction_bundle":
            errors.append(
                "multi-field source_gap_open proposals must declare proposal_evaluation_scope=shared_distinction_bundle"
            )
    else:
        if promotion_allowed:
            errors.append("promotion_decision.promotion_allowed=true is only valid when authorability_outcome=source_gap_open")

    if outcome == "existing_structure_sufficient":
        if questions is not None and questions.get("existing_structure_already_authors_distinction") is not True:
            errors.append(
                "existing_structure_sufficient requires existing_structure_already_authors_distinction=true"
            )
        if "existing_structure_already_authors_condition" not in reason_codes:
            errors.append(
                "existing_structure_sufficient requires reason_codes to include existing_structure_already_authors_condition"
            )

    if outcome == "runtime_only_trace":
        if questions is not None and questions.get("runtime_trace_only_classification") is not True:
            errors.append("runtime_only_trace requires runtime_trace_only_classification=true")
        if "runtime_trace_only_not_source_authorable" not in reason_codes:
            errors.append(
                "runtime_only_trace requires reason_codes to include runtime_trace_only_not_source_authorable"
            )

    if outcome == "comparison_invalid_multiple_semantic_deltas":
        if not invalid_multiple and len(authoritative) <= 1:
            errors.append(
                "comparison_invalid_multiple_semantic_deltas requires invalidating_multiple_semantic_deltas=true or multiple authoritative difference families"
            )
        if "multiple_semantic_deltas_invalid" not in reason_codes:
            errors.append(
                "comparison_invalid_multiple_semantic_deltas requires reason_codes to include multiple_semantic_deltas_invalid"
            )

    return errors
