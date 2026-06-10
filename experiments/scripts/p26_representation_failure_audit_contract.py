from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from p26_canonical_lane_bundle_contract import validate_p26_canonical_lane_bundle
from p26_descriptor_event_evidence_bridge_contract import validate_p26_descriptor_event_evidence_bridge


SCHEMA_ID = "p26_representation_failure_audit_v1"
SCHEMA_VERSION = "1.0.0"
AUDIT_VERSION = "1.0.0"
CANONICAL_BUNDLE_SCHEMA_ID = "p26_canonical_lane_bundle_v1"
CANONICAL_BUNDLE_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

AUDIT_STATUSES = {
    "pass",
    "representation_development_only",
    "downgrade_required",
    "missing_artifact_remediation_required",
    "source_upgrade_required",
    "diagnostic_upgrade_required",
    "selector_validation_required",
    "telemetry_artifact_replay_required",
    "legacy_evidence_quarantine_required",
    "explicit_runtime_mode_optin_required",
}
LANE_AUDIT_STATUSES = AUDIT_STATUSES
LANE_STATUSES = {
    "representation_development",
    "artifact_incomplete",
    "representation_ready_for_claim_audit",
}
CHECK_STATUSES = {"pass", "fail", "not_applicable", "blocked_pending_artifact"}
SEVERITIES = {"none", "info", "warning", "blocking"}
REMEDIATION_ROUTES = {
    "none",
    "downgrade",
    "missing_artifact_remediation",
    "source_upgrade_required",
    "diagnostic_upgrade_required",
    "selector_validation_required",
    "telemetry_artifact_replay_required",
    "legacy_evidence_quarantine_required",
    "explicit_runtime_mode_optin_required",
}
CHECK_CATEGORIES = {
    "diagnostic_discrimination",
    "dynamic_observability",
    "comparator_control",
    "claim_language_control",
    "source_authority",
    "translation_authority",
    "evidence_authority",
    "runtime_mode_authority",
    "cross_family_transfer",
}
REQUIRED_CHECK_IDS = {
    "concentration_vs_support_contraction",
    "basin_compatibility_mapping",
    "transition_window_observability",
    "curvature_soft_mode_diagnostics",
    "retained_negative_comparator",
    "claim_language_gate",
    "translation_authority_boundary",
    "authorability_before_source_growth",
    "source_result_smuggling",
    "expectation_surface_not_evidence",
    "catalog_status_authority",
    "runtime_mode_optin_boundary",
    "parameter_family_bridge_boundary",
}
DOWNGRADE_OR_BLOCKER_STATUSES = {
    "strong_candidate",
    "candidate",
    "diagnostic",
    "diagnostic_comparator",
    "superseded",
    "rejected",
    "needs_rerun",
}
CATALOG_STATUSES = DOWNGRADE_OR_BLOCKER_STATUSES | {"accepted"}
EXPECTATION_SURFACE_KINDS = {
    "expected_selector",
    "expected_region_cache",
    "lowering_manifest",
    "source_motif_target",
    "selector_report",
    "telemetry_result",
    "reviewed_catalog_entry",
}
EVIDENCE_ROLES = {"expectation", "provenance", "runtime_evidence", "review_summary"}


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


def _require_array_of_strings(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _load_canonical_bundle(ref: str, errors: list[str]) -> dict[str, Any] | None:
    path = _resolve_local_json_ref(ref)
    if path is None:
        errors.append("canonical_lane_bundle_ref does not resolve to a readable JSON artifact")
        return None
    try:
        bundle = _load_json(path)
    except Exception as exc:
        errors.append(f"canonical_lane_bundle_ref could not be parsed as JSON: {exc}")
        return None
    bundle_errors = validate_p26_canonical_lane_bundle(bundle)
    if bundle_errors:
        errors.append("canonical_lane_bundle_ref failed validation: " + "; ".join(bundle_errors))
    return bundle


def _validate_evidence_authority_policy(policy: Any, errors: list[str]) -> None:
    policy_obj = _require_mapping("evidence_authority_policy", policy, errors)
    if policy_obj is None:
        return
    if policy_obj.get("expected_surfaces_are_evidence") is not False:
        errors.append("evidence_authority_policy.expected_surfaces_are_evidence must be false")
    if policy_obj.get("visuals_are_primary_evidence") is not False:
        errors.append("evidence_authority_policy.visuals_are_primary_evidence must be false")
    if policy_obj.get("numeric_coefficient_transfer_allowed") is not False:
        errors.append("evidence_authority_policy.numeric_coefficient_transfer_allowed must be false")
    if policy_obj.get("runtime_modes_default_off") is not True:
        errors.append("evidence_authority_policy.runtime_modes_default_off must be true")

    accepted = _require_array_of_strings(
        "evidence_authority_policy.accepted_statuses_allowed_for_claim_support",
        policy_obj.get("accepted_statuses_allowed_for_claim_support"),
        errors,
        min_items=1,
    )
    if set(accepted) != {"accepted"}:
        errors.append("evidence_authority_policy.accepted_statuses_allowed_for_claim_support must be exactly ['accepted']")

    downgrade_statuses = set(
        _require_array_of_strings(
            "evidence_authority_policy.downgrade_or_blocker_statuses",
            policy_obj.get("downgrade_or_blocker_statuses"),
            errors,
            min_items=len(DOWNGRADE_OR_BLOCKER_STATUSES),
        )
    )
    if downgrade_statuses != DOWNGRADE_OR_BLOCKER_STATUSES:
        errors.append("evidence_authority_policy.downgrade_or_blocker_statuses must match the Step-10 downgrade/blocker status set")


def _validate_source_payload_audit(value: Any, errors: list[str]) -> None:
    audit = _require_mapping("source_payload_audit", value, errors)
    if audit is None:
        return
    forbidden = _require_array_of_strings(
        "source_payload_audit.forbidden_runtime_result_keys_present",
        audit.get("forbidden_runtime_result_keys_present"),
        errors,
    )
    hidden_blobs = audit.get("hidden_lowering_private_blobs_present")
    if not isinstance(hidden_blobs, bool):
        errors.append("source_payload_audit.hidden_lowering_private_blobs_present must be a boolean")
    status = audit.get("status")
    if status not in {"pass", "fail"}:
        errors.append("source_payload_audit.status has invalid value")
    if (forbidden or hidden_blobs is True) and status != "fail":
        errors.append("source_payload_audit with forbidden runtime-result imports must fail")
    if not forbidden and hidden_blobs is False and status != "pass":
        errors.append("source_payload_audit without forbidden runtime-result imports must pass")


def _validate_expectation_surface_audits(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("expectation_surface_audits must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"expectation_surface_audits[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        for key in ("surface_id", "source_ref"):
            _require_string(f"{name}.{key}", item.get(key), errors)
        surface_kind = item.get("surface_kind")
        if surface_kind not in EXPECTATION_SURFACE_KINDS:
            errors.append(f"{name}.surface_kind has invalid value")
        evidence_role = item.get("evidence_role")
        if evidence_role not in EVIDENCE_ROLES:
            errors.append(f"{name}.evidence_role has invalid value")
        claim_support_allowed = item.get("claim_support_allowed")
        if not isinstance(claim_support_allowed, bool):
            errors.append(f"{name}.claim_support_allowed must be a boolean")
        expectation_like = surface_kind in {
            "expected_selector",
            "expected_region_cache",
            "lowering_manifest",
            "source_motif_target",
        }
        if expectation_like and claim_support_allowed is True:
            errors.append(f"{name} is an expectation/provenance surface and cannot allow claim support")
        if expectation_like and evidence_role == "runtime_evidence":
            errors.append(f"{name} is an expectation/provenance surface and cannot be runtime_evidence")


def _validate_imported_or_analogue_evidence(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("imported_or_analogue_evidence must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"imported_or_analogue_evidence[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        for key in ("evidence_id", "source_project", "usage_role"):
            _require_string(f"{name}.{key}", item.get(key), errors)
        status = item.get("catalog_status")
        if status not in CATALOG_STATUSES:
            errors.append(f"{name}.catalog_status has invalid value")
        claim_support_allowed = item.get("claim_support_allowed")
        if not isinstance(claim_support_allowed, bool):
            errors.append(f"{name}.claim_support_allowed must be a boolean")
        if status != "accepted" and claim_support_allowed is True:
            errors.append(f"{name} catalog_status={status} cannot allow claim support")
        for key in ("scope_match", "runtime_code_surface_match", "diagnostic_pack_match"):
            if not isinstance(item.get(key), bool):
                errors.append(f"{name}.{key} must be a boolean")
        if status == "accepted" and claim_support_allowed is True:
            if not (item.get("scope_match") and item.get("runtime_code_surface_match") and item.get("diagnostic_pack_match")):
                errors.append(f"{name} accepted evidence can support claims only when scope, runtime code surface, and diagnostic pack match")


def _validate_runtime_mode_audit(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("runtime_mode_audit must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"runtime_mode_audit[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        _require_string(f"{name}.mode_id", item.get("mode_id"), errors)
        for key in ("activates_runtime_behavior", "opt_in_required", "default_off"):
            if not isinstance(item.get(key), bool):
                errors.append(f"{name}.{key} must be a boolean")
        opt_in_ref = item.get("opt_in_ref")
        if opt_in_ref is not None and (not isinstance(opt_in_ref, str) or not opt_in_ref.strip()):
            errors.append(f"{name}.opt_in_ref must be null or a non-empty string")
        if item.get("activates_runtime_behavior") and item.get("opt_in_required") and not opt_in_ref:
            errors.append(f"{name} activates runtime behavior and requires an explicit opt-in ref")
        if item.get("activates_runtime_behavior") and item.get("default_off") is not True:
            errors.append(f"{name} activates runtime behavior and must be default_off=true")


def _validate_parameter_family_bridge_audit(value: Any, errors: list[str]) -> None:
    audit = _require_mapping("parameter_family_bridge_audit", value, errors)
    if audit is None:
        return
    transfer_mode = audit.get("transfer_mode")
    if transfer_mode not in {"regime_family", "motif_target", "numeric_coefficient_transfer"}:
        errors.append("parameter_family_bridge_audit.transfer_mode has invalid value")
    if audit.get("numeric_coefficient_transfer_allowed") is not False:
        errors.append("parameter_family_bridge_audit.numeric_coefficient_transfer_allowed must be false")
    if transfer_mode == "numeric_coefficient_transfer":
        errors.append("parameter_family_bridge_audit.transfer_mode must not be numeric_coefficient_transfer")
    _require_array_of_strings("parameter_family_bridge_audit.referenced_axes", audit.get("referenced_axes"), errors)
    _require_string("parameter_family_bridge_audit.boundary_note", audit.get("boundary_note"), errors)


def _validate_rich_descriptor_surface_audits(value: Any, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, list):
        errors.append("rich_descriptor_surface_audits must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"rich_descriptor_surface_audits[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        for key in ("descriptor_ref", "compiled_report_ref", "runtime_diagnostic_ref", "descriptor_status"):
            _require_string(f"{name}.{key}", item.get(key), errors)
        if not isinstance(item.get("source_authority"), bool):
            errors.append(f"{name}.source_authority must be a boolean")
        if item.get("evidence_role") != "precondition":
            errors.append(f"{name}.evidence_role must be precondition")
        if item.get("claim_support_allowed") is not False:
            errors.append(f"{name}.claim_support_allowed must be false unless later Step-11 claim audit passes")
        if item.get("source_authority") is not True and item.get("descriptor_status") == "source_authoritative":
            errors.append(f"{name}.descriptor_status=source_authoritative requires source_authority=true")
        _require_string(f"{name}.interpretation_boundary", item.get("interpretation_boundary"), errors)


def _validate_descriptor_event_bridge_audits(value: Any, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, list):
        errors.append("descriptor_event_bridge_audits must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"descriptor_event_bridge_audits[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        bridge_ref = _require_string(f"{name}.bridge_ref", item.get("bridge_ref"), errors)
        bridge_payload: dict[str, Any] | None = None
        if bridge_ref:
            path = _resolve_local_json_ref(bridge_ref)
            if path is None:
                errors.append(f"{name}.bridge_ref does not resolve to a readable JSON artifact")
            else:
                try:
                    bridge_payload = _load_json(path)
                except Exception as exc:
                    errors.append(f"{name}.bridge_ref could not be parsed as JSON: {exc}")
                if bridge_payload is not None:
                    bridge_errors = validate_p26_descriptor_event_evidence_bridge(bridge_payload)
                    if bridge_errors:
                        errors.append(f"{name}.bridge_ref failed validation: {'; '.join(bridge_errors)}")
        _require_string(f"{name}.lane_id", item.get("lane_id"), errors)
        _require_string(f"{name}.bridge_status", item.get("bridge_status"), errors)
        if item.get("evidence_role") != "adapter_audit":
            errors.append(f"{name}.evidence_role must be adapter_audit")
        if item.get("claim_support_allowed") is not False:
            errors.append(f"{name}.claim_support_allowed must be false unless Step-11 bridge claim audit passes")
        _require_array_of_strings(f"{name}.audit_checks", item.get("audit_checks"), errors, min_items=1)
        _require_string(f"{name}.interpretation_boundary", item.get("interpretation_boundary"), errors)
        if bridge_payload is not None:
            if item.get("lane_id") != bridge_payload.get("lane_id"):
                errors.append(f"{name}.lane_id must match bridge_ref lane_id")
            if item.get("bridge_status") != bridge_payload.get("bridge_status"):
                errors.append(f"{name}.bridge_status must match bridge_ref bridge_status")


def _validate_failure_checks(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append(f"{name}.failure_checks must be an array")
        return
    check_ids: set[str] = set()
    for idx, check_value in enumerate(value):
        check_name = f"{name}.failure_checks[{idx}]"
        check = _require_mapping(check_name, check_value, errors)
        if check is None:
            continue
        check_id = _require_string(f"{check_name}.check_id", check.get("check_id"), errors)
        if check_id:
            if check_id in check_ids:
                errors.append(f"{check_name}.check_id duplicates {check_id}")
            check_ids.add(check_id)
        if check.get("category") not in CHECK_CATEGORIES:
            errors.append(f"{check_name}.category has invalid value")
        status = check.get("status")
        if status not in CHECK_STATUSES:
            errors.append(f"{check_name}.status has invalid value")
        severity = check.get("severity")
        if severity not in SEVERITIES:
            errors.append(f"{check_name}.severity has invalid value")
        remediation_route = check.get("remediation_route")
        if remediation_route not in REMEDIATION_ROUTES:
            errors.append(f"{check_name}.remediation_route has invalid value")
        reason_codes = _require_array_of_strings(f"{check_name}.reason_codes", check.get("reason_codes"), errors)
        _require_array_of_strings(f"{check_name}.evidence_refs", check.get("evidence_refs"), errors)
        _require_string(f"{check_name}.notes", check.get("notes"), errors)
        if status in {"fail", "blocked_pending_artifact"} and not reason_codes:
            errors.append(f"{check_name} with status={status} requires at least one reason code")
        if status in {"fail", "blocked_pending_artifact"} and remediation_route == "none":
            errors.append(f"{check_name} with status={status} requires a remediation route")
        if status == "pass" and severity == "blocking":
            errors.append(f"{check_name} with status=pass cannot have severity=blocking")
    missing = sorted(REQUIRED_CHECK_IDS - check_ids)
    if missing:
        errors.append(f"{name}.failure_checks missing required check ids: {', '.join(missing)}")


def validate_p26_representation_failure_audit(payload: dict[str, Any]) -> list[str]:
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
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
        "runtime_code_surface",
        "runtime_code_surface_match_required",
        "evidence_authority_policy",
        "source_payload_audit",
        "expectation_surface_audits",
        "imported_or_analogue_evidence",
        "runtime_mode_audit",
        "parameter_family_bridge_audit",
        "lane_audits",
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
    for key in (
        "generated_at_utc",
        "audit_id",
        "canonical_lane_bundle_ref",
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "diagnostic_pack_version",
        "runtime_code_surface",
    ):
        _require_string(key, payload.get(key), errors)
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and diagnostic_pack_version.strip():
        if DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version.strip()) is None:
            errors.append("diagnostic_pack_version must match p26_diag_pack_vN")
    if payload.get("runtime_code_surface_match_required") is not True:
        errors.append("runtime_code_surface_match_required must be true")

    _validate_evidence_authority_policy(payload.get("evidence_authority_policy"), errors)
    _validate_source_payload_audit(payload.get("source_payload_audit"), errors)
    _validate_expectation_surface_audits(payload.get("expectation_surface_audits"), errors)
    _validate_imported_or_analogue_evidence(payload.get("imported_or_analogue_evidence"), errors)
    _validate_runtime_mode_audit(payload.get("runtime_mode_audit"), errors)
    _validate_parameter_family_bridge_audit(payload.get("parameter_family_bridge_audit"), errors)
    _validate_rich_descriptor_surface_audits(payload.get("rich_descriptor_surface_audits"), errors)
    _validate_descriptor_event_bridge_audits(payload.get("descriptor_event_bridge_audits"), errors)

    bundle = _load_canonical_bundle(str(payload.get("canonical_lane_bundle_ref", "")), errors)
    bundle_lanes_by_id: dict[str, dict[str, Any]] = {}
    if bundle is not None:
        for key in ("bundle_id", "source_bundle_id", "matched_comparator_bundle_id", "diagnostic_pack_version"):
            if bundle.get(key) != payload.get(key):
                errors.append(f"canonical_lane_bundle_ref {key} does not match audit {key}")
        bundle_lanes_by_id = {
            lane.get("lane_id"): lane
            for lane in bundle.get("lanes", [])
            if isinstance(lane, dict) and isinstance(lane.get("lane_id"), str)
        }

    lane_audits = payload.get("lane_audits")
    if not isinstance(lane_audits, list) or not lane_audits:
        errors.append("lane_audits must be a non-empty array")
        return errors

    lane_audit_ids: set[str] = set()
    all_lanes_pass = True
    for idx, lane_value in enumerate(lane_audits):
        name = f"lane_audits[{idx}]"
        lane = _require_mapping(name, lane_value, errors)
        if lane is None:
            continue
        lane_id = _require_string(f"{name}.lane_id", lane.get("lane_id"), errors)
        if lane_id:
            if lane_id in lane_audit_ids:
                errors.append(f"{name}.lane_id duplicates {lane_id}")
            lane_audit_ids.add(lane_id)
        lane_status = lane.get("lane_status_at_audit")
        if lane_status not in LANE_STATUSES:
            errors.append(f"{name}.lane_status_at_audit has invalid value")
        lane_audit_status = lane.get("overall_lane_audit_status")
        if lane_audit_status not in LANE_AUDIT_STATUSES:
            errors.append(f"{name}.overall_lane_audit_status has invalid value")
        if lane_audit_status != "pass":
            all_lanes_pass = False
        if lane_status != "representation_ready_for_claim_audit" and lane_audit_status == "pass":
            errors.append(f"{name}.overall_lane_audit_status cannot pass before lane is representation_ready_for_claim_audit")
        _require_array_of_strings(f"{name}.remediation_routes", lane.get("remediation_routes"), errors)
        _require_string(f"{name}.summary", lane.get("summary"), errors)
        _validate_failure_checks(name, lane.get("failure_checks"), errors)

        bundle_lane = bundle_lanes_by_id.get(lane_id)
        if bundle_lane is not None:
            if lane_status != bundle_lane.get("lane_status"):
                errors.append(f"{name}.lane_status_at_audit does not match canonical bundle lane_status")
        elif bundle_lanes_by_id:
            errors.append(f"{name}.lane_id is not declared by canonical_lane_bundle_ref")

    if bundle_lanes_by_id:
        missing_lane_audits = sorted(set(bundle_lanes_by_id) - lane_audit_ids)
        extra_lane_audits = sorted(lane_audit_ids - set(bundle_lanes_by_id))
        if missing_lane_audits:
            errors.append(f"lane_audits missing canonical lane ids: {', '.join(missing_lane_audits)}")
        if extra_lane_audits:
            errors.append(f"lane_audits contains non-canonical lane ids: {', '.join(extra_lane_audits)}")

    if payload.get("audit_status") == "pass" and not all_lanes_pass:
        errors.append("audit_status=pass requires every lane audit to pass")
    if payload.get("audit_status") != "pass" and all_lanes_pass:
        errors.append("non-pass audit_status is incompatible with every lane audit passing")

    return errors
