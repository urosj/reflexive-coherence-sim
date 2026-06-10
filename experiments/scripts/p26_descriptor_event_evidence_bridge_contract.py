from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26_descriptor_event_evidence_bridge_v1"
SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

BRIDGE_STATUSES = {
    "descriptor_localization_only",
    "candidate_event_evidence",
    "descriptor_expectation_mismatch_present",
    "retained_negative_incomplete",
    "paper25_envelope_missing",
    "claim_audit_ready",
    "downgrade_required",
}
SOURCE_PAPERS = {"paper_20", "paper_21", "paper_22", "paper_23", "paper_24"}
EVIDENCE_FAMILIES = {
    "p20_dt_collapse",
    "p20_perturb_return",
    "p20_spark_adjacent",
    "p21_spark_proxy_sensitivity",
    "p22_normal_form_witness",
    "p22_daughter_prediction",
    "p23_basin_split_validation",
    "p24_governed_campaign_verdict",
    "p24_comparator_control",
    "p24_insufficient_evidence_gate",
}
AVAILABILITY_STATUSES = {
    "available",
    "placeholder_not_yet_available",
    "out_of_scope",
    "blocked_scope_mismatch",
    "blocked_runtime_surface_mismatch",
    "blocked_artifact_missing",
}
AVAILABILITY_REASON_CODES = {
    "current_spindle_step7_8_only",
    "paper20_artifact_not_attached",
    "paper21_artifact_not_attached",
    "paper22_witness_not_attached",
    "paper23_split_validation_not_attached",
    "paper24_campaign_not_attached",
    "runtime_surface_mismatch",
    "comparator_scope_mismatch",
    "artifact_path_missing",
    "not_required_for_current_bridge_status",
}
CANDIDATE_EVENT_TYPES = {
    "candidate_spark",
    "candidate_collapse_adjacent",
    "candidate_commitment",
    "candidate_transfer_window",
    "candidate_blocked_transfer",
    "candidate_basin_split",
    "candidate_continuation_support",
}
RECORD_STATUSES = {
    "localized_observation",
    "candidate_event",
    "blocked_missing_descriptor_localization",
    "blocked_descriptor_expectation_not_met",
    "blocked_missing_retained_negative",
    "blocked_missing_paper25_envelope",
    "blocked_conflicting_evidence",
    "claim_audit_ready",
}
PREDICATE_STATUSES = {"pass", "fail", "missing", "not_required"}
EXPECTATION_REASON_CODES = {
    "expected_channel_missing",
    "expected_artifact_missing",
    "descriptor_region_not_activated",
    "support_below_threshold",
    "runtime_window_absent",
    "diagnostic_placeholder_only",
    "descriptor_runtime_scope_mismatch",
}
PAPER25_ENVELOPE_STATUSES = {
    "not_required_for_descriptive_record",
    "missing",
    "partial",
    "present_and_aligned_runtime_evidence_negative",
    "present_and_aligned_candidate_evidence_audit_pending",
    "pass",
    "failed",
}
CLAIM_CEILINGS = {
    "descriptive_only",
    "localized_observation_only",
    "candidate_event_only",
    "candidate_continuation_support",
    "bounded_claim_ready",
}
REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "bridge_id",
    "generated_at_utc",
    "lane_id",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "runtime_code_surface",
    "diagnostic_pack_version",
    "rich_region_descriptor_ref",
    "compiled_field_adequacy_report_ref",
    "runtime_geometry_diagnostics_package_ref",
    "event_artifact_package_ref",
    "paper20_24_evidence_links",
    "descriptor_event_evidence_records",
    "retained_negative_scope",
    "paper25_claim_boundary",
    "bridge_status",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_string(name: str, value: Any, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be a non-empty string")
        return ""
    return value


def _require_optional_string(name: str, value: Any, errors: list[str]) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be null or a non-empty string")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _resolve_local_json_ref(ref: str) -> tuple[Path | None, str | None]:
    path_part, _, pointer = ref.partition("#")
    candidate = Path(path_part)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if not candidate.exists() or candidate.suffix.lower() != ".json":
        return None, None
    return candidate, pointer or None


def _json_pointer_exists(payload: Any, pointer: str | None) -> bool:
    if pointer is None:
        return True
    if not pointer.startswith("/"):
        return False
    current = payload
    for raw_part in pointer.lstrip("/").split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and part in current:
            current = current[part]
        elif isinstance(current, list) and part.isdigit() and int(part) < len(current):
            current = current[int(part)]
        else:
            return False
    return True


def _validate_json_ref(name: str, ref: str, errors: list[str]) -> dict[str, Any] | None:
    path, pointer = _resolve_local_json_ref(ref)
    if path is None:
        errors.append(f"{name} does not resolve to a readable JSON artifact")
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{name} could not be parsed as JSON: {exc}")
        return None
    if not _json_pointer_exists(payload, pointer):
        errors.append(f"{name} JSON pointer does not resolve")
    return payload if isinstance(payload, dict) else None


def _validate_evidence_links(value: Any, errors: list[str]) -> dict[str, dict[str, Any]]:
    if not isinstance(value, list):
        errors.append("paper20_24_evidence_links must be an array")
        return {}
    out: dict[str, dict[str, Any]] = {}
    for idx, item_value in enumerate(value):
        name = f"paper20_24_evidence_links[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        link_id = _require_string(f"{name}.link_id", item.get("link_id"), errors)
        if link_id:
            if link_id in out:
                errors.append(f"{name}.link_id duplicates {link_id}")
            out[link_id] = item
        if item.get("source_paper") not in SOURCE_PAPERS:
            errors.append(f"{name}.source_paper has invalid value")
        artifact_ref = _require_optional_string(f"{name}.artifact_ref", item.get("artifact_ref"), errors)
        _require_string(f"{name}.artifact_schema_or_contract", item.get("artifact_schema_or_contract"), errors)
        if item.get("evidence_family") not in EVIDENCE_FAMILIES:
            errors.append(f"{name}.evidence_family has invalid value")
        availability_status = item.get("availability_status")
        if availability_status not in AVAILABILITY_STATUSES:
            errors.append(f"{name}.availability_status has invalid value")
        if item.get("availability_reason_code") not in AVAILABILITY_REASON_CODES:
            errors.append(f"{name}.availability_reason_code has invalid value")
        _require_string(f"{name}.runtime_code_surface", item.get("runtime_code_surface"), errors)
        for key in ("scope_match", "descriptor_localization_available", "comparator_scope_match", "claim_support_allowed"):
            if not isinstance(item.get(key), bool):
                errors.append(f"{name}.{key} must be a boolean")
        _require_array_of_strings(f"{name}.non_claims", item.get("non_claims"), errors, min_items=1)

        if availability_status == "available":
            if artifact_ref is None:
                errors.append(f"{name}.artifact_ref is required when availability_status=available")
            else:
                _validate_json_ref(f"{name}.artifact_ref", artifact_ref, errors)
            for key in ("scope_match", "descriptor_localization_available", "comparator_scope_match"):
                if item.get(key) is not True:
                    errors.append(f"{name}.{key} must be true when availability_status=available")
        elif item.get("claim_support_allowed") is True:
            errors.append(f"{name}.claim_support_allowed must be false unless availability_status=available")
    return out


def _validate_predicates(name: str, value: Any, errors: list[str]) -> tuple[bool, bool]:
    predicates = _require_mapping(name, value, errors)
    if predicates is None:
        return False, False
    any_failed_or_missing = False
    all_pass_or_not_required = True
    for key in (
        "pre_event_ambiguity_or_instability",
        "descriptor_region_activation",
        "transition_window_detected",
        "post_event_persistence_or_relaxation",
        "matched_holdout_contrast",
        "same_seed_or_replicate_scope",
        "paper25_boundary_pass",
    ):
        status = predicates.get(key)
        if status not in PREDICATE_STATUSES:
            errors.append(f"{name}.{key} has invalid value")
            all_pass_or_not_required = False
        if status in {"fail", "missing"}:
            any_failed_or_missing = True
            all_pass_or_not_required = False
    return any_failed_or_missing, all_pass_or_not_required


def _validate_descriptor_event_records(
    value: Any,
    errors: list[str],
    *,
    link_ids: set[str],
    paper25_envelope_status: str,
) -> list[dict[str, Any]]:
    if not isinstance(value, list) or not value:
        errors.append("descriptor_event_evidence_records must be a non-empty array")
        return []
    records: list[dict[str, Any]] = []
    ids_seen: set[str] = set()
    for idx, item_value in enumerate(value):
        name = f"descriptor_event_evidence_records[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        records.append(item)
        record_id = _require_string(f"{name}.record_id", item.get("record_id"), errors)
        if record_id:
            if record_id in ids_seen:
                errors.append(f"{name}.record_id duplicates {record_id}")
            ids_seen.add(record_id)
        if item.get("candidate_event_type") not in CANDIDATE_EVENT_TYPES:
            errors.append(f"{name}.candidate_event_type has invalid value")
        _require_array_of_strings(f"{name}.descriptor_ids", item.get("descriptor_ids"), errors, min_items=1)
        _require_array_of_strings(f"{name}.descriptor_roles", item.get("descriptor_roles"), errors, min_items=1)
        event_window_ref = _require_optional_string(f"{name}.event_window_ref", item.get("event_window_ref"), errors)
        if event_window_ref:
            _validate_json_ref(f"{name}.event_window_ref", event_window_ref, errors)
        for key in ("field_dump_refs", "telemetry_refs"):
            for ref_idx, ref in enumerate(_require_array_of_strings(f"{name}.{key}", item.get(key), errors)):
                _validate_json_ref(f"{name}.{key}[{ref_idx}]", ref, errors)
        supporting_links = _require_array_of_strings(
            f"{name}.supporting_evidence_links",
            item.get("supporting_evidence_links"),
            errors,
        )
        for link_id in supporting_links:
            if link_id not in link_ids:
                errors.append(f"{name}.supporting_evidence_links references unknown link_id {link_id}")
        failed_or_missing = _require_array_of_strings(
            f"{name}.failed_or_missing_predicates",
            item.get("failed_or_missing_predicates"),
            errors,
        )
        retained_negative_ref = _require_optional_string(f"{name}.retained_negative_ref", item.get("retained_negative_ref"), errors)
        if retained_negative_ref:
            _validate_json_ref(f"{name}.retained_negative_ref", retained_negative_ref, errors)
        if item.get("claim_ceiling") not in CLAIM_CEILINGS:
            errors.append(f"{name}.claim_ceiling has invalid value")
        record_status = item.get("record_status")
        if record_status not in RECORD_STATUSES:
            errors.append(f"{name}.record_status has invalid value")
        _require_string(f"{name}.interpretation_boundary", item.get("interpretation_boundary"), errors)
        has_failed_predicates, all_predicates_pass = _validate_predicates(
            f"{name}.required_predicates",
            item.get("required_predicates"),
            errors,
        )
        expectation_reason_codes = _require_array_of_strings(
            f"{name}.descriptor_expectation_reason_codes",
            item.get("descriptor_expectation_reason_codes"),
            errors,
        )
        for reason_code in expectation_reason_codes:
            if reason_code not in EXPECTATION_REASON_CODES:
                errors.append(f"{name}.descriptor_expectation_reason_codes has invalid value {reason_code}")

        if record_status == "blocked_descriptor_expectation_not_met" and not expectation_reason_codes:
            errors.append(f"{name}.descriptor_expectation_reason_codes are required when record_status=blocked_descriptor_expectation_not_met")
        if expectation_reason_codes and record_status != "blocked_descriptor_expectation_not_met":
            errors.append(f"{name}.descriptor expectation reason codes require record_status=blocked_descriptor_expectation_not_met")
        if has_failed_predicates and not failed_or_missing:
            errors.append(f"{name}.failed_or_missing_predicates must name failed or missing predicates")
        if record_status == "claim_audit_ready":
            if not all_predicates_pass:
                errors.append(f"{name}.record_status=claim_audit_ready requires all required predicates to pass or be not_required")
            if paper25_envelope_status != "pass":
                errors.append(f"{name}.record_status=claim_audit_ready requires paper25_envelope_status=pass")
            if item.get("claim_ceiling") not in {"candidate_continuation_support", "bounded_claim_ready"}:
                errors.append(f"{name}.record_status=claim_audit_ready requires a claim-supporting claim_ceiling")
    return records


def _validate_retained_negative_scope(value: Any, errors: list[str]) -> None:
    scope = _require_mapping("retained_negative_scope", value, errors)
    if scope is None:
        return
    retained_negative_ref = _require_optional_string("retained_negative_scope.retained_negative_ref", scope.get("retained_negative_ref"), errors)
    if retained_negative_ref:
        _validate_json_ref("retained_negative_scope.retained_negative_ref", retained_negative_ref, errors)
    for key in ("same_claim_scope", "matched_comparator_bundle", "required_for_claim_support"):
        if not isinstance(scope.get(key), bool):
            errors.append(f"retained_negative_scope.{key} must be a boolean")
    _require_string("retained_negative_scope.status", scope.get("status"), errors)
    _require_string("retained_negative_scope.interpretation_boundary", scope.get("interpretation_boundary"), errors)
    if scope.get("required_for_claim_support") is True and scope.get("same_claim_scope") is not True:
        errors.append("retained_negative_scope.same_claim_scope must be true when retained negative is required for claim support")


def _validate_paper25_claim_boundary(value: Any, errors: list[str]) -> str:
    boundary = _require_mapping("paper25_claim_boundary", value, errors)
    if boundary is None:
        return ""
    status = boundary.get("paper25_envelope_status")
    if status not in PAPER25_ENVELOPE_STATUSES:
        errors.append("paper25_claim_boundary.paper25_envelope_status has invalid value")
        status = ""
    for key in ("claim_support_allowed", "stronger_event_language_allowed"):
        if not isinstance(boundary.get(key), bool):
            errors.append(f"paper25_claim_boundary.{key} must be a boolean")
    for key in ("paper25_envelope_ref", "paper25_requirement_ref"):
        ref = _require_optional_string(f"paper25_claim_boundary.{key}", boundary.get(key), errors)
        if ref:
            _validate_json_ref(f"paper25_claim_boundary.{key}", ref, errors)
    _require_array_of_strings("paper25_claim_boundary.allowed_current_uses", boundary.get("allowed_current_uses"), errors, min_items=1)
    _require_array_of_strings("paper25_claim_boundary.blocked_current_uses", boundary.get("blocked_current_uses"), errors, min_items=1)
    _require_string("paper25_claim_boundary.upgrade_policy", boundary.get("upgrade_policy"), errors)
    if status in {"missing", "partial"}:
        if boundary.get("claim_support_allowed") is not False:
            errors.append("paper25_claim_boundary.claim_support_allowed must be false while Paper-25 envelope is missing or partial")
        if boundary.get("stronger_event_language_allowed") is not False:
            errors.append("paper25_claim_boundary.stronger_event_language_allowed must be false while Paper-25 envelope is missing or partial")
    return str(status)


def validate_p26_descriptor_event_evidence_bridge(payload: dict[str, Any]) -> list[str]:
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
        "bridge_id",
        "generated_at_utc",
        "lane_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "runtime_code_surface",
        "diagnostic_pack_version",
    ):
        _require_string(key, payload.get(key), errors)
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version) is None:
        errors.append("diagnostic_pack_version must match p26_diag_pack_vN")
    if payload.get("bridge_status") not in BRIDGE_STATUSES:
        errors.append("bridge_status has invalid value")

    for key in (
        "rich_region_descriptor_ref",
        "compiled_field_adequacy_report_ref",
        "runtime_geometry_diagnostics_package_ref",
        "event_artifact_package_ref",
    ):
        ref = _require_string(key, payload.get(key), errors)
        if ref:
            _validate_json_ref(key, ref, errors)

    link_map = _validate_evidence_links(payload.get("paper20_24_evidence_links"), errors)
    paper25_envelope_status = _validate_paper25_claim_boundary(payload.get("paper25_claim_boundary"), errors)
    _validate_retained_negative_scope(payload.get("retained_negative_scope"), errors)
    records = _validate_descriptor_event_records(
        payload.get("descriptor_event_evidence_records"),
        errors,
        link_ids=set(link_map),
        paper25_envelope_status=paper25_envelope_status,
    )

    if payload.get("bridge_status") == "claim_audit_ready":
        if paper25_envelope_status != "pass":
            errors.append("bridge_status=claim_audit_ready requires paper25_envelope_status=pass")
        if not records or any(record.get("record_status") != "claim_audit_ready" for record in records):
            errors.append("bridge_status=claim_audit_ready requires all record_status values to be claim_audit_ready")
    if payload.get("bridge_status") == "descriptor_expectation_mismatch_present":
        if not any(record.get("record_status") == "blocked_descriptor_expectation_not_met" for record in records):
            errors.append("bridge_status=descriptor_expectation_mismatch_present requires a blocked_descriptor_expectation_not_met record")
    if paper25_envelope_status in {"missing", "partial"}:
        if any(record.get("record_status") == "claim_audit_ready" for record in records):
            errors.append("paper25_envelope_status missing or partial blocks claim_audit_ready records")

    return errors
