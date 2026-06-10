from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_canonical_lane_bundle_contract import validate_p26_canonical_lane_bundle
from p26_descriptor_event_evidence_bridge_contract import validate_p26_descriptor_event_evidence_bridge
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_representation_failure_audit_contract import validate_p26_representation_failure_audit


SCHEMA_ID = "p26_claim_readiness_audit_v1"
SCHEMA_VERSION = "1.0.0"
AUDIT_VERSION = "1.0.0"
CANONICAL_BUNDLE_SCHEMA_ID = "p26_canonical_lane_bundle_v1"
CANONICAL_BUNDLE_SCHEMA_VERSION = "1.0.0"
FAILURE_AUDIT_SCHEMA_ID = "p26_representation_failure_audit_v1"
FAILURE_AUDIT_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

AUDIT_STATUSES = {
    "descriptive_only",
    "precursor_only",
    "candidate_continuation_support_only",
    "representation_ready_but_claim_unresolved",
    "bounded_claim_ready",
    "downgrade_required",
}
LANE_OUTCOMES = AUDIT_STATUSES
CLAIM_READY_OUTCOMES = {
    "precursor_only",
    "candidate_continuation_support_only",
    "bounded_claim_ready",
}
CLAIM_TIERS = {
    "descriptive",
    "precursor",
    "candidate_continuation_support",
    "bounded_collapse_probe",
}
TOPOLOGICAL_CLAIM_TIER = "descriptor_localized_topological_phenomenology_support"
TOPOLOGICAL_CLAIM_STATUSES = {
    "supported_non_promoting",
    "blocked_missing_descriptor_localization",
    "blocked_missing_runtime_diagnostics",
    "blocked_missing_retained_negative",
    "blocked_descriptor_expectation_not_met",
    "blocked_claim_overread",
}
TOPOLOGICAL_BLOCKED_PHRASES = {
    "semantic transfer succeeded",
    "collapse occurred",
    "commitment occurred",
    "formal spark occurred",
    "basin birth was certified",
    "pygrc-equivalent graph event semantics were achieved",
    "descriptor names prove runtime events",
}
CATALOG_STATUSES = {
    "accepted",
    "strong_candidate",
    "candidate",
    "diagnostic",
    "diagnostic_comparator",
    "superseded",
    "rejected",
    "needs_rerun",
}
CLAIM_SUPPORT_BLOCKED_STATUSES = CATALOG_STATUSES - {"accepted"}
AUTHORABILITY_RESULTS = {
    "not_required",
    "existing_structure_sufficient",
    "source_gap_open",
    "runtime_only_trace",
    "comparison_invalid_multiple_semantic_deltas",
    "not_completed",
}
AUTHORITY_ROLES = {
    "source_declarations_role": "precondition",
    "lowering_manifests_role": "provenance",
    "expected_surfaces_role": "expectation",
    "runtime_artifacts_role": "runtime_evidence",
    "visuals_role": "supporting_review",
    "reviewed_catalogs_role": "review_summary",
}


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists() and candidate.suffix.lower() == ".json":
        return candidate
    return None


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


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


def _load_ref_payload(name: str, ref: str, errors: list[str]) -> dict[str, Any] | None:
    path = _resolve_local_json_ref(ref)
    if path is None:
        errors.append(f"{name} does not resolve to a readable JSON artifact")
        return None
    try:
        return _load_json(path)
    except Exception as exc:
        errors.append(f"{name} could not be parsed as JSON: {exc}")
        return None


def _validate_authority_wording(value: Any, errors: list[str]) -> None:
    wording = _require_mapping("evidence_authority_wording", value, errors)
    if wording is None:
        return
    for key, expected in AUTHORITY_ROLES.items():
        if wording.get(key) != expected:
            errors.append(f"evidence_authority_wording.{key} must be {expected}")


def _validate_top_refs(payload: dict[str, Any], errors: list[str]) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    bundle = _load_ref_payload("canonical_lane_bundle_ref", str(payload.get("canonical_lane_bundle_ref", "")), errors)
    if bundle is not None:
        bundle_errors = validate_p26_canonical_lane_bundle(bundle)
        if bundle_errors:
            errors.append("canonical_lane_bundle_ref failed validation: " + "; ".join(bundle_errors))
        for key in ("bundle_id", "source_bundle_id", "matched_comparator_bundle_id", "diagnostic_pack_version"):
            if bundle.get(key) != payload.get(key):
                errors.append(f"canonical_lane_bundle_ref {key} does not match audit {key}")

    failure_audit = _load_ref_payload("representation_failure_audit_ref", str(payload.get("representation_failure_audit_ref", "")), errors)
    if failure_audit is not None:
        failure_errors = validate_p26_representation_failure_audit(failure_audit)
        if failure_errors:
            errors.append("representation_failure_audit_ref failed validation: " + "; ".join(failure_errors))
        for key in ("bundle_id", "source_bundle_id", "matched_comparator_bundle_id", "diagnostic_pack_version"):
            if failure_audit.get(key) != payload.get(key):
                errors.append(f"representation_failure_audit_ref {key} does not match audit {key}")
    return bundle, failure_audit


def _failure_lanes_by_id(failure_audit: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if failure_audit is None:
        return {}
    return {
        lane.get("lane_id"): lane
        for lane in failure_audit.get("lane_audits", [])
        if isinstance(lane, dict) and isinstance(lane.get("lane_id"), str)
    }


def _bundle_lanes_by_id(bundle: dict[str, Any] | None) -> dict[str, dict[str, Any]]:
    if bundle is None:
        return {}
    return {
        lane.get("lane_id"): lane
        for lane in bundle.get("lanes", [])
        if isinstance(lane, dict) and isinstance(lane.get("lane_id"), str)
    }


def _validate_runtime_evidence_refs(name: str, value: Any, errors: list[str], *, outcome: str) -> None:
    refs = _require_mapping(f"{name}.runtime_evidence_refs", value, errors)
    if refs is None:
        return
    telemetry_refs = _require_array_of_strings(f"{name}.runtime_evidence_refs.telemetry_refs", refs.get("telemetry_refs"), errors)
    checkpoint_refs = _require_array_of_strings(
        f"{name}.runtime_evidence_refs.checkpoint_or_field_dump_refs",
        refs.get("checkpoint_or_field_dump_refs"),
        errors,
    )
    selector_refs = _require_array_of_strings(
        f"{name}.runtime_evidence_refs.selector_or_diagnostic_report_refs",
        refs.get("selector_or_diagnostic_report_refs"),
        errors,
    )
    if outcome in CLAIM_READY_OUTCOMES:
        if not telemetry_refs:
            errors.append(f"{name} claim-ready outcome requires telemetry refs")
        if not checkpoint_refs:
            errors.append(f"{name} claim-ready outcome requires checkpoint or field-dump refs")
        if not selector_refs:
            errors.append(f"{name} claim-ready outcome requires selector or diagnostic report refs")


def _validate_paper25_controls(name: str, value: Any, errors: list[str], *, outcome: str) -> None:
    controls = _require_mapping(f"{name}.paper25_controls", value, errors)
    if controls is None:
        return
    for key in (
        "fixed_substrate_caution_attached",
        "counterexample_retention_checked",
        "claim_language_tier_checked",
        "stronger_claim_prohibited_when_audit_fails",
    ):
        if not isinstance(controls.get(key), bool):
            errors.append(f"{name}.paper25_controls.{key} must be a boolean")
    if outcome in CLAIM_READY_OUTCOMES:
        for key, value in controls.items():
            if key in {
                "fixed_substrate_caution_attached",
                "counterexample_retention_checked",
                "claim_language_tier_checked",
                "stronger_claim_prohibited_when_audit_fails",
            } and value is not True:
                errors.append(f"{name}.paper25_controls.{key} must be true for a claim-ready outcome")


def _validate_descriptor_authority_audit(name: str, value: Any, errors: list[str], *, outcome: str) -> None:
    audit = _require_mapping(f"{name}.descriptor_authority_audit", value, errors)
    if audit is None:
        return

    descriptor_refs = _require_array_of_strings(
        f"{name}.descriptor_authority_audit.descriptor_refs",
        audit.get("descriptor_refs"),
        errors,
    )
    for key in ("source_authority", "claim_support_allowed", "paper25_stronger_envelope_required"):
        if not isinstance(audit.get(key), bool):
            errors.append(f"{name}.descriptor_authority_audit.{key} must be a boolean")

    envelope_status = audit.get("paper25_stronger_envelope_status")
    if envelope_status not in {
        "not_required",
        "missing",
        "present_and_aligned_runtime_evidence_negative",
        "present_and_aligned_candidate_evidence_audit_pending",
        "pass",
    }:
        errors.append(f"{name}.descriptor_authority_audit.paper25_stronger_envelope_status has invalid value")
    _require_string(
        f"{name}.descriptor_authority_audit.interpretation_boundary",
        audit.get("interpretation_boundary"),
        errors,
    )

    source_authority = audit.get("source_authority")
    claim_support_allowed = audit.get("claim_support_allowed")
    envelope_required = audit.get("paper25_stronger_envelope_required")
    if source_authority is False and claim_support_allowed is True:
        errors.append(f"{name}.descriptor_authority_audit non-authoritative descriptors cannot allow claim support")
    if claim_support_allowed is True:
        if source_authority is not True:
            errors.append(f"{name}.descriptor_authority_audit claim support requires source_authority=true")
        if envelope_status != "pass":
            errors.append(f"{name}.descriptor_authority_audit claim support requires paper25_stronger_envelope_status=pass")
    if envelope_required is True and envelope_status == "not_required":
        errors.append(f"{name}.descriptor_authority_audit required Paper-25 envelope cannot be marked not_required")
    if not descriptor_refs and claim_support_allowed is True:
        errors.append(f"{name}.descriptor_authority_audit claim support requires descriptor refs")
    if descriptor_refs and outcome in CLAIM_READY_OUTCOMES:
        if source_authority is not True:
            errors.append(f"{name} descriptor-backed claim-ready outcome requires source_authority=true")
        if envelope_status != "pass":
            errors.append(f"{name} descriptor-backed claim-ready outcome requires paper25_stronger_envelope_status=pass")


def _validate_descriptor_event_bridge_claim_audit(name: str, value: Any, errors: list[str], *, outcome: str, lane_id: str) -> None:
    if value is None:
        return
    audit = _require_mapping(f"{name}.descriptor_event_bridge_claim_audit", value, errors)
    if audit is None:
        return
    bridge_ref = _require_string(f"{name}.descriptor_event_bridge_claim_audit.bridge_ref", audit.get("bridge_ref"), errors)
    bridge_payload: dict[str, Any] | None = None
    if bridge_ref:
        bridge_payload = _load_ref_payload(f"{name}.descriptor_event_bridge_claim_audit.bridge_ref", bridge_ref, errors)
        if bridge_payload is not None:
            bridge_errors = validate_p26_descriptor_event_evidence_bridge(bridge_payload)
            if bridge_errors:
                errors.append(f"{name}.descriptor_event_bridge_claim_audit.bridge_ref failed validation: {'; '.join(bridge_errors)}")
    _require_string(f"{name}.descriptor_event_bridge_claim_audit.bridge_status", audit.get("bridge_status"), errors)
    envelope_status = audit.get("paper25_envelope_status")
    if envelope_status not in {
        "not_required_for_descriptive_record",
        "missing",
        "partial",
        "present_and_aligned_runtime_evidence_negative",
        "present_and_aligned_candidate_evidence_audit_pending",
        "pass",
        "failed",
    }:
        errors.append(f"{name}.descriptor_event_bridge_claim_audit.paper25_envelope_status has invalid value")
    if audit.get("claim_support_allowed") is not False and audit.get("claim_support_allowed") is not True:
        errors.append(f"{name}.descriptor_event_bridge_claim_audit.claim_support_allowed must be a boolean")
    if audit.get("claim_ceiling") not in {
        "descriptive_only",
        "localized_observation_only",
        "candidate_event_only",
        "candidate_continuation_support",
        "bounded_claim_ready",
    }:
        errors.append(f"{name}.descriptor_event_bridge_claim_audit.claim_ceiling has invalid value")
    _require_string(f"{name}.descriptor_event_bridge_claim_audit.interpretation_boundary", audit.get("interpretation_boundary"), errors)

    if bridge_payload is not None:
        if bridge_payload.get("lane_id") != lane_id:
            errors.append(f"{name}.descriptor_event_bridge_claim_audit.bridge_ref lane_id must match lane_id")
        if audit.get("bridge_status") != bridge_payload.get("bridge_status"):
            errors.append(f"{name}.descriptor_event_bridge_claim_audit.bridge_status must match bridge_ref bridge_status")
        bridge_boundary = bridge_payload.get("paper25_claim_boundary")
        if isinstance(bridge_boundary, dict) and audit.get("paper25_envelope_status") != bridge_boundary.get("paper25_envelope_status"):
            errors.append(f"{name}.descriptor_event_bridge_claim_audit.paper25_envelope_status must match bridge_ref")
    if audit.get("claim_support_allowed") is True:
        if audit.get("bridge_status") != "claim_audit_ready":
            errors.append(f"{name}.descriptor_event_bridge_claim_audit claim support requires bridge_status=claim_audit_ready")
        if envelope_status != "pass":
            errors.append(f"{name}.descriptor_event_bridge_claim_audit claim support requires paper25_envelope_status=pass")
    if outcome in CLAIM_READY_OUTCOMES and audit.get("bridge_status") != "claim_audit_ready":
        errors.append(f"{name} claim-ready outcome requires descriptor event bridge status claim_audit_ready when bridge audit is present")


def _validate_topological_phenomenology_claim_tier_audit(name: str, value: Any, errors: list[str], *, final_wording: str) -> None:
    if value is None:
        return
    audit = _require_mapping(f"{name}.topological_phenomenology_claim_tier_audit", value, errors)
    if audit is None:
        return
    claim_tier_ref = _require_string(
        f"{name}.topological_phenomenology_claim_tier_audit.claim_tier_ref",
        audit.get("claim_tier_ref"),
        errors,
    )
    if audit.get("claim_tier") != TOPOLOGICAL_CLAIM_TIER:
        errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_tier has invalid value")
    if audit.get("claim_status") not in TOPOLOGICAL_CLAIM_STATUSES:
        errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_status has invalid value")
    for key in ("non_promoting_allowed", "claim_support_allowed"):
        if not isinstance(audit.get(key), bool):
            errors.append(f"{name}.topological_phenomenology_claim_tier_audit.{key} must be a boolean")
    _require_string(
        f"{name}.topological_phenomenology_claim_tier_audit.interpretation_boundary",
        audit.get("interpretation_boundary"),
        errors,
    )
    if audit.get("claim_support_allowed") is True:
        errors.append(f"{name}.topological_phenomenology_claim_tier_audit cannot allow claim support")
    if audit.get("claim_status") == "supported_non_promoting" and audit.get("non_promoting_allowed") is not True:
        errors.append(f"{name}.topological_phenomenology_claim_tier_audit supported_non_promoting requires non_promoting_allowed=true")

    wording_lower = final_wording.lower()
    for phrase in TOPOLOGICAL_BLOCKED_PHRASES:
        if phrase in wording_lower:
            errors.append(f"{name}.final_allowed_claim_wording contains Step-17 blocked phrase: {phrase}")

    if claim_tier_ref:
        claim_tier_payload = _load_ref_payload(
            f"{name}.topological_phenomenology_claim_tier_audit.claim_tier_ref",
            claim_tier_ref,
            errors,
        )
        if claim_tier_payload is not None:
            if claim_tier_payload.get("schema_id") != "p26_topological_phenomenology_claim_tier_v1":
                errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_tier_ref schema_id has invalid value")
            if claim_tier_payload.get("claim_tier") != audit.get("claim_tier"):
                errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_tier must match claim_tier_ref")
            if claim_tier_payload.get("claim_status") != audit.get("claim_status"):
                errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_status must match claim_tier_ref")
            boundary = claim_tier_payload.get("paper25_boundary")
            if isinstance(boundary, dict):
                if boundary.get("claim_readiness_allowed") is True:
                    errors.append(f"{name}.topological_phenomenology_claim_tier_audit.claim_tier_ref cannot allow claim readiness")


def _validate_catalog_status_reviews(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append(f"{name}.catalog_status_reviews must be an array")
        return
    for idx, review_value in enumerate(value):
        review_name = f"{name}.catalog_status_reviews[{idx}]"
        review = _require_mapping(review_name, review_value, errors)
        if review is None:
            continue
        _require_string(f"{review_name}.evidence_id", review.get("evidence_id"), errors)
        status = review.get("catalog_status")
        if status not in CATALOG_STATUSES:
            errors.append(f"{review_name}.catalog_status has invalid value")
        claim_support_allowed = review.get("claim_support_allowed")
        if not isinstance(claim_support_allowed, bool):
            errors.append(f"{review_name}.claim_support_allowed must be a boolean")
        for key in ("scope_match", "runtime_code_surface_match", "diagnostic_pack_match"):
            if not isinstance(review.get(key), bool):
                errors.append(f"{review_name}.{key} must be a boolean")
        if status in CLAIM_SUPPORT_BLOCKED_STATUSES and claim_support_allowed is True:
            errors.append(f"{review_name} catalog_status={status} cannot allow claim support")
        if status == "accepted" and claim_support_allowed is True:
            if not (review.get("scope_match") and review.get("runtime_code_surface_match") and review.get("diagnostic_pack_match")):
                errors.append(f"{review_name} accepted evidence can support claims only when scope, runtime code surface, and diagnostic pack match")


def _validate_lane_refs(name: str, lane: dict[str, Any], errors: list[str]) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    certificate_payload: dict[str, Any] | None = None
    artifact_payload: dict[str, Any] | None = None

    certificate_ref = _require_optional_string(f"{name}.adequacy_certificate_ref", lane.get("adequacy_certificate_ref"), errors)
    if certificate_ref is not None:
        certificate_payload = _load_ref_payload(f"{name}.adequacy_certificate_ref", certificate_ref, errors)
        if certificate_payload is not None:
            cert_errors = validate_p26_landscape_adequacy_certificate(certificate_payload)
            if cert_errors:
                errors.append(f"{name}.adequacy_certificate_ref failed validation: {'; '.join(cert_errors)}")
            if certificate_payload.get("lane_id") != lane.get("lane_id"):
                errors.append(f"{name}.adequacy_certificate_ref lane_id must match lane_id")

    artifact_ref = _require_optional_string(f"{name}.event_artifact_package_ref", lane.get("event_artifact_package_ref"), errors)
    if artifact_ref is not None:
        artifact_payload = _load_ref_payload(f"{name}.event_artifact_package_ref", artifact_ref, errors)
        if artifact_payload is not None:
            artifact_errors = validate_p26_event_artifact_package(artifact_payload)
            if artifact_errors:
                errors.append(f"{name}.event_artifact_package_ref failed validation: {'; '.join(artifact_errors)}")
            if artifact_payload.get("lane_id") != lane.get("lane_id"):
                errors.append(f"{name}.event_artifact_package_ref lane_id must match lane_id")
    return certificate_payload, artifact_payload


def validate_p26_claim_readiness_audit(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "audit_version",
        "generated_at_utc",
        "audit_id",
        "audit_status",
        "canonical_lane_bundle_ref",
        "canonical_lane_bundle_schema_id",
        "canonical_lane_bundle_schema_version",
        "representation_failure_audit_ref",
        "representation_failure_audit_schema_id",
        "representation_failure_audit_schema_version",
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
        "runtime_code_surface",
        "requested_claim_tier",
        "declared_scope_wording",
        "evidence_authority_wording",
        "lane_claim_audits",
    }
    missing_top = sorted(required_top - payload.keys())
    if missing_top:
        errors.append(f"missing top-level keys: {', '.join(missing_top)}")
        return errors

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != "paper_26":
        errors.append("paper_id must be paper_26")
    if payload.get("audit_version") != AUDIT_VERSION:
        errors.append(f"audit_version must be {AUDIT_VERSION}")
    if payload.get("audit_status") not in AUDIT_STATUSES:
        errors.append("audit_status has invalid value")
    if payload.get("canonical_lane_bundle_schema_id") != CANONICAL_BUNDLE_SCHEMA_ID:
        errors.append(f"canonical_lane_bundle_schema_id must be {CANONICAL_BUNDLE_SCHEMA_ID}")
    if payload.get("canonical_lane_bundle_schema_version") != CANONICAL_BUNDLE_SCHEMA_VERSION:
        errors.append(f"canonical_lane_bundle_schema_version must be {CANONICAL_BUNDLE_SCHEMA_VERSION}")
    if payload.get("representation_failure_audit_schema_id") != FAILURE_AUDIT_SCHEMA_ID:
        errors.append(f"representation_failure_audit_schema_id must be {FAILURE_AUDIT_SCHEMA_ID}")
    if payload.get("representation_failure_audit_schema_version") != FAILURE_AUDIT_SCHEMA_VERSION:
        errors.append(f"representation_failure_audit_schema_version must be {FAILURE_AUDIT_SCHEMA_VERSION}")
    for key in (
        "generated_at_utc",
        "audit_id",
        "canonical_lane_bundle_ref",
        "representation_failure_audit_ref",
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
        "runtime_code_surface",
        "declared_scope_wording",
    ):
        _require_string(key, payload.get(key), errors)
    if payload.get("requested_claim_tier") not in CLAIM_TIERS:
        errors.append("requested_claim_tier has invalid value")
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and diagnostic_pack_version.strip():
        if DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version.strip()) is None:
            errors.append("diagnostic_pack_version must match p26_diag_pack_vN")

    _validate_authority_wording(payload.get("evidence_authority_wording"), errors)
    bundle, failure_audit = _validate_top_refs(payload, errors)
    bundle_lanes = _bundle_lanes_by_id(bundle)
    failure_lanes = _failure_lanes_by_id(failure_audit)

    lane_claim_audits = payload.get("lane_claim_audits")
    if not isinstance(lane_claim_audits, list) or not lane_claim_audits:
        errors.append("lane_claim_audits must be a non-empty array")
        return errors

    lane_ids_seen: set[str] = set()
    all_lanes_claim_ready = True
    any_lane_downgrade = False
    for idx, lane_value in enumerate(lane_claim_audits):
        name = f"lane_claim_audits[{idx}]"
        lane = _require_mapping(name, lane_value, errors)
        if lane is None:
            continue
        lane_id = _require_string(f"{name}.lane_id", lane.get("lane_id"), errors)
        if lane_id:
            if lane_id in lane_ids_seen:
                errors.append(f"{name}.lane_id duplicates {lane_id}")
            lane_ids_seen.add(lane_id)
        requested_claim_tier = lane.get("requested_claim_tier")
        if requested_claim_tier not in CLAIM_TIERS:
            errors.append(f"{name}.requested_claim_tier has invalid value")
        outcome = lane.get("audit_outcome")
        if outcome not in LANE_OUTCOMES:
            errors.append(f"{name}.audit_outcome has invalid value")
            outcome = ""
        if outcome not in CLAIM_READY_OUTCOMES:
            all_lanes_claim_ready = False
        if outcome == "downgrade_required":
            any_lane_downgrade = True
        for key in ("declared_scope_wording", "final_allowed_claim_wording"):
            _require_string(f"{name}.{key}", lane.get(key), errors)
        downgrade_reason = lane.get("downgrade_reason")
        if not isinstance(downgrade_reason, str):
            errors.append(f"{name}.downgrade_reason must be a string")
        elif outcome not in CLAIM_READY_OUTCOMES and not downgrade_reason.strip():
            errors.append(f"{name}.downgrade_reason must be non-empty for non-claim-ready outcomes")
        elif outcome in CLAIM_READY_OUTCOMES and downgrade_reason.strip():
            errors.append(f"{name}.downgrade_reason must be empty for claim-ready outcomes")
        for key in (
            "adequacy_certificate_status",
            "representation_failure_audit_status",
            "artifact_review_status",
            "counterexample_retention_status",
            "fixed_substrate_caution_status",
            "paper25_claim_language_tier_check",
        ):
            _require_string(f"{name}.{key}", lane.get(key), errors)
        authorability_result = lane.get("authorability_result_if_required")
        if authorability_result not in AUTHORABILITY_RESULTS:
            errors.append(f"{name}.authorability_result_if_required has invalid value")

        _validate_runtime_evidence_refs(name, lane.get("runtime_evidence_refs"), errors, outcome=str(outcome))
        _validate_paper25_controls(name, lane.get("paper25_controls"), errors, outcome=str(outcome))
        _validate_descriptor_authority_audit(name, lane.get("descriptor_authority_audit"), errors, outcome=str(outcome))
        _validate_descriptor_event_bridge_claim_audit(
            name,
            lane.get("descriptor_event_bridge_claim_audit"),
            errors,
            outcome=str(outcome),
            lane_id=lane_id,
        )
        _validate_topological_phenomenology_claim_tier_audit(
            name,
            lane.get("topological_phenomenology_claim_tier_audit"),
            errors,
            final_wording=str(lane.get("final_allowed_claim_wording", "")),
        )
        _validate_catalog_status_reviews(name, lane.get("catalog_status_reviews"), errors)
        certificate_payload, artifact_payload = _validate_lane_refs(name, lane, errors)

        bundle_lane = bundle_lanes.get(lane_id)
        if bundle_lane is not None:
            if lane.get("requested_claim_tier") != payload.get("requested_claim_tier"):
                errors.append(f"{name}.requested_claim_tier must match audit requested_claim_tier")
        elif bundle_lanes:
            errors.append(f"{name}.lane_id is not declared by canonical_lane_bundle_ref")

        failure_lane = failure_lanes.get(lane_id)
        if failure_lane is not None:
            expected_failure_status = failure_lane.get("overall_lane_audit_status")
            if lane.get("representation_failure_audit_status") != expected_failure_status:
                errors.append(f"{name}.representation_failure_audit_status must match Step-10 lane audit status")
            if expected_failure_status != "pass" and outcome in CLAIM_READY_OUTCOMES:
                errors.append(f"{name} cannot use claim-ready outcome while Step-10 lane audit status is {expected_failure_status}")
        elif failure_lanes:
            errors.append(f"{name}.lane_id is not declared by representation_failure_audit_ref")

        if certificate_payload is not None:
            if lane.get("adequacy_certificate_status") != certificate_payload.get("certificate_status"):
                errors.append(f"{name}.adequacy_certificate_status must match adequacy_certificate_ref certificate_status")
        if artifact_payload is not None:
            if lane.get("artifact_review_status") != artifact_payload.get("artifact_review_status"):
                errors.append(f"{name}.artifact_review_status must match event_artifact_package_ref artifact_review_status")
            runtime_code = artifact_payload.get("runtime_code")
            if isinstance(runtime_code, dict) and runtime_code.get("sim_script") != payload.get("runtime_code_surface"):
                errors.append(f"{name}.event_artifact_package_ref runtime_code.sim_script must match audit runtime_code_surface")

        if outcome in CLAIM_READY_OUTCOMES:
            if lane.get("adequacy_certificate_status") != "pass":
                errors.append(f"{name} claim-ready outcome requires adequacy_certificate_status=pass")
            if lane.get("representation_failure_audit_status") != "pass":
                errors.append(f"{name} claim-ready outcome requires representation_failure_audit_status=pass")
            if lane.get("artifact_review_status") != "ready_for_claim_audit":
                errors.append(f"{name} claim-ready outcome requires artifact_review_status=ready_for_claim_audit")
            if lane.get("counterexample_retention_status") != "pass":
                errors.append(f"{name} claim-ready outcome requires counterexample_retention_status=pass")
            if lane.get("fixed_substrate_caution_status") != "pass":
                errors.append(f"{name} claim-ready outcome requires fixed_substrate_caution_status=pass")
            if lane.get("paper25_claim_language_tier_check") != "pass":
                errors.append(f"{name} claim-ready outcome requires paper25_claim_language_tier_check=pass")
            if authorability_result in {"runtime_only_trace", "comparison_invalid_multiple_semantic_deltas", "not_completed"}:
                errors.append(f"{name} claim-ready outcome requires resolved authorability when richer source semantics are involved")

    if bundle_lanes:
        missing_lane_audits = sorted(set(bundle_lanes) - lane_ids_seen)
        extra_lane_audits = sorted(lane_ids_seen - set(bundle_lanes))
        if missing_lane_audits:
            errors.append(f"lane_claim_audits missing canonical lane ids: {', '.join(missing_lane_audits)}")
        if extra_lane_audits:
            errors.append(f"lane_claim_audits contains non-canonical lane ids: {', '.join(extra_lane_audits)}")

    if payload.get("audit_status") in CLAIM_READY_OUTCOMES and not all_lanes_claim_ready:
        errors.append("claim-ready audit_status requires every lane outcome to be claim-ready")
    if payload.get("audit_status") == "downgrade_required" and not any_lane_downgrade:
        errors.append("audit_status=downgrade_required requires at least one lane audit outcome to be downgrade_required")

    return errors
