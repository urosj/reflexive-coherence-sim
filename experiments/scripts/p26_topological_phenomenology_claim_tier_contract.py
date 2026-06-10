from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from p26_descriptor_event_evidence_bridge_contract import validate_p26_descriptor_event_evidence_bridge
from p26_e2e_pipeline_verification_contract import validate_p26_e2e_pipeline_verification
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_rich_region_descriptor_contract import validate_p26_rich_region_descriptor
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package


SCHEMA_ID = "p26_topological_phenomenology_claim_tier_v1"
SCHEMA_VERSION = "1.0.0"
CLAIM_TIER = "descriptor_localized_topological_phenomenology_support"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

CLAIM_STATUSES = {
    "supported_non_promoting",
    "blocked_missing_descriptor_localization",
    "blocked_missing_runtime_diagnostics",
    "blocked_missing_retained_negative",
    "blocked_descriptor_expectation_not_met",
    "blocked_claim_overread",
}
LANE_ROLES = {"positive", "holdout"}
PREDICATE_STATUSES = {"pass", "fail", "missing", "not_required"}
PREDICATE_KEYS = {
    "descriptor_region_support_measurable",
    "corridor_flux_or_readback_bounded",
    "clamp_guard_ridge_support_measurable",
    "transition_window_present",
    "positive_holdout_contrast_present",
    "no_source_result_smuggling",
    "no_hidden_descriptor_expectation_failure",
}
PAPER25_ENVELOPE_STATUSES = {"missing", "partial", "pass", "failed"}
FINAL_BLOCKERS = {
    "paper25_envelope_missing",
    "missing_same_seed_control_positive_holdout_panel",
    "missing_seed_replicate_panel",
    "missing_closure_functional_or_ambiguity_to_selection_proxy",
    "placeholder_p20_p24_evidence_families",
    "missing_artifact",
    "validation_error",
    "provenance_mismatch",
    "claim_overread",
}
BLOCKED_WORDING_TERMS = {
    "semantic transfer",
    "collapse",
    "commitment",
    "formal spark",
    "basin birth",
    "pygrc",
    "descriptor names prove runtime events",
}
FORBIDDEN_ALLOWED_PHRASES = {
    "semantic transfer succeeded",
    "collapse occurred",
    "commitment occurred",
    "formal spark occurred",
    "basin birth was certified",
    "pygrc-equivalent graph event semantics were achieved",
    "descriptor names prove runtime events",
}
REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "claim_tier_id",
    "generated_at_utc",
    "bundle_id",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "runtime_code_surface",
    "diagnostic_pack_version",
    "claim_tier",
    "claim_status",
    "allowed_claim_wording",
    "blocked_claim_wording",
    "lane_evidence",
    "topology_bearing_predicates",
    "retained_negative_ref",
    "paper25_boundary",
    "final_blocker_summary",
    "interpretation_boundary",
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


def _load_json_ref(name: str, ref: str, errors: list[str]) -> dict[str, Any] | None:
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


def _diagnostics_has_rich_descriptor_proxies(payload: dict[str, Any]) -> bool:
    diagnostics = payload.get("diagnostics")
    if not isinstance(diagnostics, dict):
        return False
    proxies = diagnostics.get("rich_region_descriptor_proxies")
    if not isinstance(proxies, dict):
        return False
    summary = proxies.get("summary")
    if isinstance(summary, dict) and int(summary.get("descriptor_proxy_count", 0)) > 0:
        return True
    if isinstance(summary, dict):
        summary_region_proxies = summary.get("region_proxies")
        if isinstance(summary_region_proxies, list) and summary_region_proxies:
            return True
    region_proxies = proxies.get("region_proxies")
    return isinstance(region_proxies, list) and bool(region_proxies)


def _validate_wording(payload: dict[str, Any], errors: list[str]) -> None:
    allowed = _require_array_of_strings("allowed_claim_wording", payload.get("allowed_claim_wording"), errors, min_items=1)
    blocked = _require_array_of_strings("blocked_claim_wording", payload.get("blocked_claim_wording"), errors, min_items=1)
    allowed_lower = " | ".join(allowed).lower()
    blocked_lower = " | ".join(blocked).lower()
    for phrase in FORBIDDEN_ALLOWED_PHRASES:
        if phrase in allowed_lower:
            errors.append(f"allowed_claim_wording contains blocked phrase: {phrase}")
    for term in BLOCKED_WORDING_TERMS:
        if term not in blocked_lower:
            errors.append(f"blocked_claim_wording must include {term}")


def _validate_topology_predicates(value: Any, errors: list[str]) -> dict[str, str]:
    predicates = _require_mapping("topology_bearing_predicates", value, errors)
    if predicates is None:
        return {}
    missing = sorted(PREDICATE_KEYS - predicates.keys())
    extra = sorted(set(predicates) - PREDICATE_KEYS)
    if missing:
        errors.append(f"topology_bearing_predicates missing keys: {', '.join(missing)}")
    if extra:
        errors.append(f"topology_bearing_predicates contains unknown keys: {', '.join(extra)}")
    out: dict[str, str] = {}
    for key in sorted(PREDICATE_KEYS):
        status = predicates.get(key)
        if status not in PREDICATE_STATUSES:
            errors.append(f"topology_bearing_predicates.{key} has invalid value")
        elif isinstance(status, str):
            out[key] = status
    return out


def _validate_paper25_boundary(value: Any, errors: list[str]) -> str:
    boundary = _require_mapping("paper25_boundary", value, errors)
    if boundary is None:
        return ""
    status = boundary.get("paper25_envelope_status")
    if status not in PAPER25_ENVELOPE_STATUSES:
        errors.append("paper25_boundary.paper25_envelope_status has invalid value")
        status = ""
    for key in ("stronger_claims_blocked", "claim_readiness_allowed"):
        if not isinstance(boundary.get(key), bool):
            errors.append(f"paper25_boundary.{key} must be a boolean")
    _require_array_of_strings("paper25_boundary.allowed_current_uses", boundary.get("allowed_current_uses"), errors, min_items=1)
    _require_array_of_strings("paper25_boundary.blocked_current_uses", boundary.get("blocked_current_uses"), errors, min_items=1)
    if status in {"missing", "partial", "failed"}:
        if boundary.get("stronger_claims_blocked") is not True:
            errors.append("paper25_boundary.stronger_claims_blocked must be true when envelope is missing, partial, or failed")
        if boundary.get("claim_readiness_allowed") is not False:
            errors.append("paper25_boundary.claim_readiness_allowed must be false when envelope is missing, partial, or failed")
    return str(status)


def _validate_lane_evidence(
    value: Any,
    errors: list[str],
    *,
    source_bundle_id: str,
    matched_comparator_bundle_id: str,
    runtime_code_surface: str,
    diagnostic_pack_version: str,
) -> list[dict[str, Any]]:
    if not isinstance(value, list) or len(value) < 2:
        errors.append("lane_evidence must be an array with at least positive and holdout lanes")
        return []

    lanes: list[dict[str, Any]] = []
    roles_seen: set[str] = set()
    lane_ids_seen: set[str] = set()
    for idx, item_value in enumerate(value):
        name = f"lane_evidence[{idx}]"
        lane = _require_mapping(name, item_value, errors)
        if lane is None:
            continue
        lanes.append(lane)

        lane_id = _require_string(f"{name}.lane_id", lane.get("lane_id"), errors)
        if lane_id:
            if lane_id in lane_ids_seen:
                errors.append(f"{name}.lane_id duplicates {lane_id}")
            lane_ids_seen.add(lane_id)
        role = lane.get("lane_role")
        if role not in LANE_ROLES:
            errors.append(f"{name}.lane_role has invalid value")
        elif isinstance(role, str):
            if role in roles_seen:
                errors.append(f"{name}.lane_role duplicates {role}")
            roles_seen.add(role)

        for key in ("descriptor_localization_pass", "runtime_diagnostics_present", "event_artifacts_present"):
            if not isinstance(lane.get(key), bool):
                errors.append(f"{name}.{key} must be a boolean")
        for key in ("bridge_status", "e2e_verification_status", "paper25_envelope_status"):
            _require_string(f"{name}.{key}", lane.get(key), errors)

        descriptor_ref = _require_string(f"{name}.rich_region_descriptor_ref", lane.get("rich_region_descriptor_ref"), errors)
        runtime_ref = _require_string(
            f"{name}.runtime_geometry_diagnostics_package_ref",
            lane.get("runtime_geometry_diagnostics_package_ref"),
            errors,
        )
        event_ref = _require_string(f"{name}.event_artifact_package_ref", lane.get("event_artifact_package_ref"), errors)
        bridge_ref = _require_string(f"{name}.descriptor_event_bridge_ref", lane.get("descriptor_event_bridge_ref"), errors)
        e2e_ref = _require_string(f"{name}.e2e_pipeline_verification_ref", lane.get("e2e_pipeline_verification_ref"), errors)

        descriptor_payload = _load_json_ref(f"{name}.rich_region_descriptor_ref", descriptor_ref, errors) if descriptor_ref else None
        if descriptor_payload is not None:
            descriptor_errors = validate_p26_rich_region_descriptor(descriptor_payload)
            if descriptor_errors:
                errors.append(f"{name}.rich_region_descriptor_ref failed validation: {'; '.join(descriptor_errors)}")

        runtime_payload = _load_json_ref(f"{name}.runtime_geometry_diagnostics_package_ref", runtime_ref, errors) if runtime_ref else None
        if runtime_payload is not None:
            runtime_errors = validate_p26_runtime_geometry_diagnostics_package(runtime_payload)
            if runtime_errors:
                errors.append(f"{name}.runtime_geometry_diagnostics_package_ref failed validation: {'; '.join(runtime_errors)}")
            if runtime_payload.get("lane_id") != lane_id:
                errors.append(f"{name}.runtime_geometry_diagnostics_package_ref lane_id must match lane_id")
            if runtime_payload.get("diagnostic_pack_version") != diagnostic_pack_version:
                errors.append(f"{name}.runtime_geometry_diagnostics_package_ref diagnostic_pack_version must match")
            if not _diagnostics_has_rich_descriptor_proxies(runtime_payload):
                errors.append(f"{name}.runtime_geometry_diagnostics_package_ref must include rich_region_descriptor_proxies")

        event_payload = _load_json_ref(f"{name}.event_artifact_package_ref", event_ref, errors) if event_ref else None
        if event_payload is not None:
            event_errors = validate_p26_event_artifact_package(event_payload)
            if event_errors:
                errors.append(f"{name}.event_artifact_package_ref failed validation: {'; '.join(event_errors)}")
            if event_payload.get("lane_id") != lane_id:
                errors.append(f"{name}.event_artifact_package_ref lane_id must match lane_id")
            if event_payload.get("source_bundle_id") != source_bundle_id:
                errors.append(f"{name}.event_artifact_package_ref source_bundle_id must match")
            if event_payload.get("matched_comparator_bundle_id") != matched_comparator_bundle_id:
                errors.append(f"{name}.event_artifact_package_ref matched_comparator_bundle_id must match")

        bridge_payload = _load_json_ref(f"{name}.descriptor_event_bridge_ref", bridge_ref, errors) if bridge_ref else None
        if bridge_payload is not None:
            bridge_errors = validate_p26_descriptor_event_evidence_bridge(bridge_payload)
            if bridge_errors:
                errors.append(f"{name}.descriptor_event_bridge_ref failed validation: {'; '.join(bridge_errors)}")
            if bridge_payload.get("lane_id") != lane_id:
                errors.append(f"{name}.descriptor_event_bridge_ref lane_id must match lane_id")
            if bridge_payload.get("bridge_status") != lane.get("bridge_status"):
                errors.append(f"{name}.bridge_status must match descriptor_event_bridge_ref")
            if bridge_payload.get("runtime_code_surface") != runtime_code_surface:
                errors.append(f"{name}.descriptor_event_bridge_ref runtime_code_surface must match")
            if bridge_payload.get("diagnostic_pack_version") != diagnostic_pack_version:
                errors.append(f"{name}.descriptor_event_bridge_ref diagnostic_pack_version must match")
            boundary = bridge_payload.get("paper25_claim_boundary")
            if isinstance(boundary, dict) and boundary.get("paper25_envelope_status") != lane.get("paper25_envelope_status"):
                errors.append(f"{name}.paper25_envelope_status must match descriptor_event_bridge_ref")

        e2e_payload = _load_json_ref(f"{name}.e2e_pipeline_verification_ref", e2e_ref, errors) if e2e_ref else None
        if e2e_payload is not None:
            e2e_errors = validate_p26_e2e_pipeline_verification(e2e_payload)
            if e2e_errors:
                errors.append(f"{name}.e2e_pipeline_verification_ref failed validation: {'; '.join(e2e_errors)}")
            if e2e_payload.get("lane_id") != lane_id:
                errors.append(f"{name}.e2e_pipeline_verification_ref lane_id must match lane_id")
            if e2e_payload.get("source_bundle_id") != source_bundle_id:
                errors.append(f"{name}.e2e_pipeline_verification_ref source_bundle_id must match")
            if e2e_payload.get("matched_comparator_bundle_id") != matched_comparator_bundle_id:
                errors.append(f"{name}.e2e_pipeline_verification_ref matched_comparator_bundle_id must match")
            if e2e_payload.get("runtime_code_surface") != runtime_code_surface:
                errors.append(f"{name}.e2e_pipeline_verification_ref runtime_code_surface must match")
            if e2e_payload.get("diagnostic_pack_version") != diagnostic_pack_version:
                errors.append(f"{name}.e2e_pipeline_verification_ref diagnostic_pack_version must match")
            if e2e_payload.get("verification_status") != lane.get("e2e_verification_status"):
                errors.append(f"{name}.e2e_verification_status must match e2e_pipeline_verification_ref")
            if e2e_payload.get("descriptor_localization_pass") != lane.get("descriptor_localization_pass"):
                errors.append(f"{name}.descriptor_localization_pass must match e2e_pipeline_verification_ref")

        if lane.get("e2e_verification_status") != "pass_non_promoting":
            errors.append(f"{name}.e2e_verification_status must be pass_non_promoting for Step-17 support")
        if lane.get("bridge_status") != "paper25_envelope_missing":
            errors.append(f"{name}.bridge_status must be paper25_envelope_missing for current Step-17 support")
        if lane.get("paper25_envelope_status") != "missing":
            errors.append(f"{name}.paper25_envelope_status must be missing for current Step-17 support")

    missing_roles = sorted(LANE_ROLES - roles_seen)
    if missing_roles:
        errors.append(f"lane_evidence missing lane_role values: {', '.join(missing_roles)}")
    return lanes


def validate_p26_topological_phenomenology_claim_tier(payload: dict[str, Any]) -> list[str]:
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
        "claim_tier_id",
        "generated_at_utc",
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "runtime_code_surface",
        "diagnostic_pack_version",
        "interpretation_boundary",
    ):
        _require_string(key, payload.get(key), errors)
    if payload.get("claim_tier") != CLAIM_TIER:
        errors.append(f"claim_tier must be {CLAIM_TIER}")
    if payload.get("claim_status") not in CLAIM_STATUSES:
        errors.append("claim_status has invalid value")
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version) is None:
        errors.append("diagnostic_pack_version must match p26_diag_pack_vN")

    _validate_wording(payload, errors)
    predicates = _validate_topology_predicates(payload.get("topology_bearing_predicates"), errors)
    paper25_status = _validate_paper25_boundary(payload.get("paper25_boundary"), errors)
    final_blockers = _require_array_of_strings("final_blocker_summary", payload.get("final_blocker_summary"), errors, min_items=1)
    for blocker in final_blockers:
        if blocker not in FINAL_BLOCKERS:
            errors.append(f"final_blocker_summary has invalid value {blocker}")

    retained_negative_ref = _require_string("retained_negative_ref", payload.get("retained_negative_ref"), errors)
    if retained_negative_ref:
        _load_json_ref("retained_negative_ref", retained_negative_ref, errors)

    _validate_lane_evidence(
        payload.get("lane_evidence"),
        errors,
        source_bundle_id=str(payload.get("source_bundle_id", "")),
        matched_comparator_bundle_id=str(payload.get("matched_comparator_bundle_id", "")),
        runtime_code_surface=str(payload.get("runtime_code_surface", "")),
        diagnostic_pack_version=str(payload.get("diagnostic_pack_version", "")),
    )

    if payload.get("claim_status") == "supported_non_promoting":
        for key, status in predicates.items():
            if status != "pass":
                errors.append(f"supported_non_promoting requires topology_bearing_predicates.{key}=pass")
        if paper25_status != "missing":
            errors.append("supported_non_promoting currently requires paper25_boundary.paper25_envelope_status=missing")
        boundary = payload.get("paper25_boundary")
        if isinstance(boundary, dict):
            if boundary.get("stronger_claims_blocked") is not True:
                errors.append("supported_non_promoting requires paper25_boundary.stronger_claims_blocked=true")
            if boundary.get("claim_readiness_allowed") is not False:
                errors.append("supported_non_promoting requires paper25_boundary.claim_readiness_allowed=false")
        if "paper25_envelope_missing" not in final_blockers:
            errors.append("supported_non_promoting requires final_blocker_summary to include paper25_envelope_missing")
    if payload.get("claim_status") == "blocked_descriptor_expectation_not_met":
        if predicates.get("no_hidden_descriptor_expectation_failure") != "fail":
            errors.append("blocked_descriptor_expectation_not_met requires no_hidden_descriptor_expectation_failure=fail")
    if payload.get("claim_status") == "blocked_claim_overread":
        if "claim_overread" not in final_blockers:
            errors.append("blocked_claim_overread requires final_blocker_summary to include claim_overread")

    return errors
