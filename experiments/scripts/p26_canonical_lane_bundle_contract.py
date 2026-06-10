from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from landscape_schema import validate_spec
from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_authorability_check_contract import validate_p26_authorability_check
from p26_compiled_field_adequacy_report_contract import validate_p26_compiled_field_adequacy_report
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_event_lifecycle_contract import validate_p26_event_lifecycle_summary
from p26_representation_adequacy_contract import validate_p26_representation_adequacy_optin
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package
from p26_source_adequacy_contract import validate_p26_source_adequacy_contract


SCHEMA_ID = "p26_canonical_lane_bundle_v1"
SCHEMA_VERSION = "1.0.0"
CANONICAL_BUNDLE_VERSION = "1.0.0"
CANONICAL_LANE_COUNT = 3
SOURCE_ADEQUACY_SCHEMA_ID = "p26_source_adequacy_contract_v1"
SOURCE_ADEQUACY_SCHEMA_VERSION = "1.0.0"
AUTHORABILITY_SCHEMA_ID = "p26_authorability_check_v1"
AUTHORABILITY_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

BUNDLE_STATUSES = {
    "representation_development",
    "artifact_incomplete",
    "representation_ready_for_claim_audit",
}
CLAIM_CEILINGS = {
    "descriptive",
    "precursor",
    "candidate_continuation_support",
    "bounded_collapse_probe",
}
LANE_ROLES = {"control", "boundary", "holdout"}
LANE_STATUSES = {
    "representation_development",
    "artifact_incomplete",
    "representation_ready_for_claim_audit",
}
TRANSLATION_MODES = {
    "lossless_source_normalization",
    "direct_translation",
    "explicit_enrichment",
}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment", "runtime_only"}
DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")
ARTIFACT_REF_KEYS = {
    "representation_optin_ref",
    "adequacy_certificate_ref",
    "compiled_field_adequacy_report_ref",
    "runtime_geometry_diagnostics_package_ref",
    "event_lifecycle_summary_ref",
    "event_artifact_package_ref",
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


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists() and candidate.suffix.lower() == ".json":
        return candidate
    return None


def _resolve_local_path(ref: str) -> Path | None:
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists():
        return candidate
    return None


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _validate_local_json_ref(
    name: str,
    ref: str,
    errors: list[str],
) -> dict[str, Any] | None:
    if not isinstance(ref, str) or not ref.strip():
        errors.append(f"{name} must be a non-empty string")
        return None
    path = _resolve_local_json_ref(ref)
    if path is None:
        errors.append(f"{name} does not resolve to a readable JSON artifact")
        return None
    try:
        return _load_json(path)
    except Exception as exc:
        errors.append(f"{name} could not be parsed as JSON: {exc}")
        return None


def validate_p26_canonical_lane_bundle(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "canonical_bundle_version",
        "generated_at_utc",
        "bundle_id",
        "bundle_status",
        "intended_claim_ceiling",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "policy_readback_condition_id",
        "diagnostic_pack_version",
        "translation_mode",
        "lowering_lane",
        "semantic_authority",
        "discriminant_question",
        "control_lane_id",
        "positive_lane_id",
        "retained_negative_lane_id",
        "blocked_stronger_inference",
        "source_adequacy_contract_ref",
        "source_adequacy_contract_schema_id",
        "source_adequacy_contract_schema_version",
        "authorability_check_ref",
        "authorability_check_schema_id",
        "authorability_check_schema_version",
        "lanes",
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
    if payload.get("canonical_bundle_version") != CANONICAL_BUNDLE_VERSION:
        errors.append(f"canonical_bundle_version must be {CANONICAL_BUNDLE_VERSION}")
    for key in (
        "generated_at_utc",
        "bundle_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "policy_readback_condition_id",
        "diagnostic_pack_version",
        "discriminant_question",
        "control_lane_id",
        "positive_lane_id",
        "retained_negative_lane_id",
        "blocked_stronger_inference",
        "source_adequacy_contract_ref",
        "authorability_check_ref",
    ):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append(f"{key} must be a non-empty string")
    if payload.get("bundle_status") not in BUNDLE_STATUSES:
        errors.append("bundle_status has invalid value")
    if payload.get("intended_claim_ceiling") not in CLAIM_CEILINGS:
        errors.append("intended_claim_ceiling has invalid value")
    if payload.get("translation_mode") not in TRANSLATION_MODES:
        errors.append("translation_mode has invalid value")
    if payload.get("lowering_lane") not in LOWERING_LANES:
        errors.append("lowering_lane has invalid value")
    if payload.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
        errors.append("semantic_authority has invalid value")
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and diagnostic_pack_version.strip():
        if DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version.strip()) is None:
            errors.append("diagnostic_pack_version must match p26_diag_pack_vN")
    if payload.get("source_adequacy_contract_schema_id") != SOURCE_ADEQUACY_SCHEMA_ID:
        errors.append(f"source_adequacy_contract_schema_id must be {SOURCE_ADEQUACY_SCHEMA_ID}")
    if payload.get("source_adequacy_contract_schema_version") != SOURCE_ADEQUACY_SCHEMA_VERSION:
        errors.append(f"source_adequacy_contract_schema_version must be {SOURCE_ADEQUACY_SCHEMA_VERSION}")
    if payload.get("authorability_check_schema_id") != AUTHORABILITY_SCHEMA_ID:
        errors.append(f"authorability_check_schema_id must be {AUTHORABILITY_SCHEMA_ID}")
    if payload.get("authorability_check_schema_version") != AUTHORABILITY_SCHEMA_VERSION:
        errors.append(f"authorability_check_schema_version must be {AUTHORABILITY_SCHEMA_VERSION}")
    if payload.get("matched_comparator_bundle_id") != payload.get("bundle_id"):
        errors.append("matched_comparator_bundle_id must equal bundle_id for the canonical bundle")

    lanes = payload.get("lanes")
    if not isinstance(lanes, list) or len(lanes) != CANONICAL_LANE_COUNT:
        errors.append(
            "lanes must be an array of exactly 3 lane entries "
            "(Step-9 v1 canonical lock: control, boundary, holdout)"
        )
        return errors

    lane_by_id: dict[str, dict[str, Any]] = {}
    roles_seen: set[str] = set()
    for idx, lane_value in enumerate(lanes):
        name = f"lanes[{idx}]"
        lane = _require_mapping(name, lane_value, errors)
        if lane is None:
            continue
        for key in (
            "lane_id",
            "role",
            "landscape_id",
            "landscape_path",
            "landscape_schema_version",
            "lane_status",
            "policy_readback_condition_id",
            "diagnostic_pack_version",
            "translation_mode",
            "lowering_lane",
            "semantic_authority",
        ):
            if not isinstance(lane.get(key), str) or not lane[key].strip():
                errors.append(f"{name}.{key} must be a non-empty string")
        lane_id = lane.get("lane_id")
        role = lane.get("role")
        if role not in LANE_ROLES:
            errors.append(f"{name}.role has invalid value")
        elif role in roles_seen:
            errors.append(f"duplicate lane role declared: {role}")
        else:
            roles_seen.add(role)
        if lane.get("lane_status") not in LANE_STATUSES:
            errors.append(f"{name}.lane_status has invalid value")
        if lane.get("policy_readback_condition_id") != payload.get("policy_readback_condition_id"):
            errors.append(f"{name}.policy_readback_condition_id must match bundle policy_readback_condition_id")
        if lane.get("diagnostic_pack_version") != payload.get("diagnostic_pack_version"):
            errors.append(f"{name}.diagnostic_pack_version must match bundle diagnostic_pack_version")
        if lane.get("translation_mode") != payload.get("translation_mode"):
            errors.append(f"{name}.translation_mode must match bundle translation_mode")
        if lane.get("lowering_lane") != payload.get("lowering_lane"):
            errors.append(f"{name}.lowering_lane must match bundle lowering_lane")
        if lane.get("semantic_authority") != payload.get("semantic_authority"):
            errors.append(f"{name}.semantic_authority must match bundle semantic_authority")

        comparator_lane_ids = _require_array_of_strings(
            f"{name}.comparator_lane_ids",
            lane.get("comparator_lane_ids"),
            errors,
            min_items=2,
        )
        if isinstance(lane_id, str) and lane_id.strip():
            if lane_id in lane_by_id:
                errors.append(f"duplicate lane_id declared: {lane_id}")
            else:
                lane_by_id[lane_id] = lane
            if lane_id in comparator_lane_ids:
                errors.append(f"{name}.comparator_lane_ids must not include the lane itself")

        notes = lane.get("notes")
        if not isinstance(notes, list) or any(not isinstance(item, str) or not item.strip() for item in notes):
            errors.append(f"{name}.notes must be an array of non-empty strings")

        landscape_path = lane.get("landscape_path")
        if isinstance(landscape_path, str) and landscape_path.strip():
            local_landscape = _resolve_local_path(landscape_path)
            if local_landscape is None:
                errors.append(f"{name}.landscape_path does not resolve to an existing file")
            else:
                try:
                    landscape_payload = _load_json(local_landscape)
                except Exception as exc:
                    errors.append(f"{name}.landscape_path could not be parsed as JSON: {exc}")
                else:
                    spec_errors = validate_spec(landscape_payload)
                    if spec_errors:
                        errors.append(f"{name}.landscape_path fails LandscapeSpec validation: {'; '.join(spec_errors)}")
                    if landscape_payload.get("schema_version") != lane.get("landscape_schema_version"):
                        errors.append(f"{name}.landscape_schema_version does not match the referenced landscape schema_version")

        artifact_refs = _require_mapping(f"{name}.artifact_refs", lane.get("artifact_refs"), errors)
        if artifact_refs is None:
            continue
        unknown_ref_keys = sorted(set(artifact_refs.keys()) - ARTIFACT_REF_KEYS)
        if unknown_ref_keys:
            errors.append(f"{name}.artifact_refs has unknown keys: {', '.join(unknown_ref_keys)}")
        for ref_key, ref_value in artifact_refs.items():
            if not isinstance(ref_value, str) or not ref_value.strip():
                errors.append(f"{name}.artifact_refs.{ref_key} must be a non-empty string")

        if role == "control":
            required_refs = ARTIFACT_REF_KEYS
        else:
            required_refs = {"representation_optin_ref"}
        missing_refs = sorted(ref_key for ref_key in required_refs if ref_key not in artifact_refs)
        if missing_refs:
            errors.append(f"{name}.artifact_refs missing required keys: {', '.join(missing_refs)}")
        if lane.get("lane_status") == "representation_ready_for_claim_audit":
            missing_ready_refs = sorted(ref_key for ref_key in ARTIFACT_REF_KEYS if ref_key not in artifact_refs)
            if missing_ready_refs:
                errors.append(f"{name}.representation_ready_for_claim_audit requires full artifact refs: {', '.join(missing_ready_refs)}")

    expected_roles = {"control", "boundary", "holdout"}
    if roles_seen != expected_roles:
        missing_roles = sorted(expected_roles - roles_seen)
        if missing_roles:
            errors.append(f"lanes missing required roles: {', '.join(missing_roles)}")

    for bundle_key, expected_role in (
        ("control_lane_id", "control"),
        ("positive_lane_id", "boundary"),
        ("retained_negative_lane_id", "holdout"),
    ):
        lane_id = payload.get(bundle_key)
        lane = lane_by_id.get(str(lane_id))
        if lane is None:
            errors.append(f"{bundle_key} must reference one declared lane_id")
        elif lane.get("role") != expected_role:
            errors.append(f"{bundle_key} must reference the {expected_role} lane")

    declared_lane_ids = set(lane_by_id.keys())
    for lane_id, lane in lane_by_id.items():
        comparator_lane_ids = set(_require_array_of_strings(f"lane[{lane_id}].comparator_lane_ids", lane.get("comparator_lane_ids"), errors, min_items=2))
        expected_comparators = declared_lane_ids - {lane_id}
        if comparator_lane_ids != expected_comparators:
            errors.append(f"lane {lane_id} must comparator-link to the other two canonical lanes exactly")

    if payload.get("bundle_status") == "representation_ready_for_claim_audit":
        if any(lane.get("lane_status") != "representation_ready_for_claim_audit" for lane in lane_by_id.values()):
            errors.append("bundle_status=representation_ready_for_claim_audit requires all lanes to be representation_ready_for_claim_audit")
    elif payload.get("bundle_status") == "artifact_incomplete":
        if all(lane.get("lane_status") == "representation_ready_for_claim_audit" for lane in lane_by_id.values()):
            errors.append("bundle_status=artifact_incomplete is incompatible with all lanes already ready for claim audit")

    source_payload = _validate_local_json_ref("source_adequacy_contract_ref", payload.get("source_adequacy_contract_ref"), errors)
    if source_payload is not None:
        source_errors = validate_p26_source_adequacy_contract(source_payload)
        if source_errors:
            errors.append("source_adequacy_contract_ref failed validation: " + "; ".join(source_errors))
        if source_payload.get("source_bundle_id") != payload.get("source_bundle_id"):
            errors.append("source_adequacy_contract_ref source_bundle_id does not match bundle source_bundle_id")
        scope = source_payload.get("scope")
        if isinstance(scope, dict):
            if scope.get("policy_readback_condition_id") != payload.get("policy_readback_condition_id"):
                errors.append("source_adequacy_contract_ref scope.policy_readback_condition_id does not match bundle policy_readback_condition_id")
        source_landscapes = {
            item.get("landscape_id"): item
            for item in source_payload.get("landscapes", [])
            if isinstance(item, dict) and isinstance(item.get("landscape_id"), str)
        }
        for lane in lane_by_id.values():
            source_entry = source_landscapes.get(lane.get("landscape_id"))
            if source_entry is None:
                errors.append(f"source_adequacy_contract_ref does not declare landscape_id={lane.get('landscape_id')}")
            else:
                if source_entry.get("path") != lane.get("landscape_path"):
                    errors.append(f"source_adequacy_contract_ref path mismatch for landscape_id={lane.get('landscape_id')}")

    authorability_payload = _validate_local_json_ref("authorability_check_ref", payload.get("authorability_check_ref"), errors)
    if authorability_payload is not None:
        authorability_errors = validate_p26_authorability_check(authorability_payload)
        if authorability_errors:
            errors.append("authorability_check_ref failed validation: " + "; ".join(authorability_errors))
        if authorability_payload.get("source_bundle_id") != payload.get("source_bundle_id"):
            errors.append("authorability_check_ref source_bundle_id does not match bundle source_bundle_id")
        author_scope = authorability_payload.get("scope")
        if isinstance(author_scope, dict):
            if author_scope.get("policy_readback_condition_id") != payload.get("policy_readback_condition_id"):
                errors.append("authorability_check_ref scope.policy_readback_condition_id does not match bundle policy_readback_condition_id")
        comparison_bundle = authorability_payload.get("comparison_bundle")
        if isinstance(comparison_bundle, dict):
            if comparison_bundle.get("bundle_id") != payload.get("bundle_id"):
                errors.append("authorability_check_ref comparison_bundle.bundle_id does not match bundle_id")
            if comparison_bundle.get("matched_policy_readback_conditions") is not True:
                errors.append("authorability_check_ref requires matched policy/readback conditions")
            positive_lane = comparison_bundle.get("positive_lane")
            if isinstance(positive_lane, dict) and positive_lane.get("lane_id") != payload.get("positive_lane_id"):
                errors.append("authorability_check_ref positive_lane.lane_id does not match positive_lane_id")
            control_lane = comparison_bundle.get("control_or_suppressor_lane")
            if isinstance(control_lane, dict) and control_lane.get("lane_id") != payload.get("control_lane_id"):
                errors.append("authorability_check_ref control_or_suppressor_lane.lane_id does not match control_lane_id")
            retained_lane = comparison_bundle.get("retained_negative_lane")
            if isinstance(retained_lane, dict) and retained_lane.get("lane_id") != payload.get("retained_negative_lane_id"):
                errors.append("authorability_check_ref retained_negative_lane.lane_id does not match retained_negative_lane_id")

    for lane_id, lane in lane_by_id.items():
        artifact_refs = lane.get("artifact_refs")
        if not isinstance(artifact_refs, dict):
            continue

        optin_ref = artifact_refs.get("representation_optin_ref")
        if isinstance(optin_ref, str):
            optin_payload = _validate_local_json_ref(f"lane[{lane_id}].representation_optin_ref", optin_ref, errors)
            if optin_payload is not None:
                optin_errors = validate_p26_representation_adequacy_optin(optin_payload)
                if optin_errors:
                    errors.append(f"lane[{lane_id}] representation_optin_ref failed validation: {'; '.join(optin_errors)}")
                if optin_payload.get("declared_lane_role") != lane.get("role"):
                    errors.append(f"lane[{lane_id}] representation_optin_ref declared_lane_role must match lane role")
                for key in ("matched_comparator_bundle_id", "source_bundle_id", "diagnostic_pack_version", "translation_mode", "lowering_lane", "semantic_authority"):
                    if optin_payload.get(key) != payload.get(key):
                        errors.append(f"lane[{lane_id}] representation_optin_ref {key} must match bundle {key}")
                if optin_payload.get("source_adequacy_contract_ref") != payload.get("source_adequacy_contract_ref"):
                    errors.append(f"lane[{lane_id}] representation_optin_ref source_adequacy_contract_ref must match bundle source_adequacy_contract_ref")

        cert_ref = artifact_refs.get("adequacy_certificate_ref")
        if isinstance(cert_ref, str):
            cert_payload = _validate_local_json_ref(f"lane[{lane_id}].adequacy_certificate_ref", cert_ref, errors)
            if cert_payload is not None:
                cert_errors = validate_p26_landscape_adequacy_certificate(cert_payload)
                if cert_errors:
                    errors.append(f"lane[{lane_id}] adequacy_certificate_ref failed validation: {'; '.join(cert_errors)}")
                if cert_payload.get("lane_id") != lane_id:
                    errors.append(f"lane[{lane_id}] adequacy_certificate_ref lane_id must match lane_id")
                scope = cert_payload.get("scope")
                if isinstance(scope, dict):
                    if scope.get("lane_role") != lane.get("role"):
                        errors.append(f"lane[{lane_id}] adequacy_certificate_ref scope.lane_role must match lane role")
                    if scope.get("policy_readback_condition_id") != payload.get("policy_readback_condition_id"):
                        errors.append(f"lane[{lane_id}] adequacy_certificate_ref scope.policy_readback_condition_id must match bundle policy_readback_condition_id")
                provenance = cert_payload.get("provenance")
                if isinstance(provenance, dict):
                    for src_key, dst_key in (
                        ("matched_comparator_bundle_id", "matched_comparator_bundle_id"),
                        ("diagnostic_pack_version", "diagnostic_pack_version"),
                        ("translation_mode", "translation_mode"),
                        ("lowering_lane", "lowering_lane"),
                        ("semantic_authority", "semantic_authority"),
                    ):
                        if provenance.get(src_key) != payload.get(dst_key):
                            errors.append(f"lane[{lane_id}] adequacy_certificate_ref provenance.{src_key} must match bundle {dst_key}")

        compiled_ref = artifact_refs.get("compiled_field_adequacy_report_ref")
        if isinstance(compiled_ref, str):
            compiled_payload = _validate_local_json_ref(f"lane[{lane_id}].compiled_field_adequacy_report_ref", compiled_ref, errors)
            if compiled_payload is not None:
                compiled_errors = validate_p26_compiled_field_adequacy_report(compiled_payload)
                if compiled_errors:
                    errors.append(f"lane[{lane_id}] compiled_field_adequacy_report_ref failed validation: {'; '.join(compiled_errors)}")
                if compiled_payload.get("spec_path") != lane.get("landscape_path"):
                    errors.append(f"lane[{lane_id}] compiled_field_adequacy_report_ref spec_path must match lane landscape_path")
                if compiled_payload.get("declared_lane_role") != lane.get("role"):
                    errors.append(f"lane[{lane_id}] compiled_field_adequacy_report_ref declared_lane_role must match lane role")
                for key in ("matched_comparator_bundle_id", "source_bundle_id", "diagnostic_pack_version", "translation_mode", "lowering_lane", "semantic_authority"):
                    if compiled_payload.get(key) != payload.get(key):
                        errors.append(f"lane[{lane_id}] compiled_field_adequacy_report_ref {key} must match bundle {key}")
                if compiled_payload.get("source_adequacy_contract_ref") != payload.get("source_adequacy_contract_ref"):
                    errors.append(f"lane[{lane_id}] compiled_field_adequacy_report_ref source_adequacy_contract_ref must match bundle source_adequacy_contract_ref")

        runtime_ref = artifact_refs.get("runtime_geometry_diagnostics_package_ref")
        if isinstance(runtime_ref, str):
            runtime_payload = _validate_local_json_ref(f"lane[{lane_id}].runtime_geometry_diagnostics_package_ref", runtime_ref, errors)
            if runtime_payload is not None:
                runtime_errors = validate_p26_runtime_geometry_diagnostics_package(runtime_payload)
                if runtime_errors:
                    errors.append(f"lane[{lane_id}] runtime_geometry_diagnostics_package_ref failed validation: {'; '.join(runtime_errors)}")
                if runtime_payload.get("lane_id") != lane_id:
                    errors.append(f"lane[{lane_id}] runtime_geometry_diagnostics_package_ref lane_id must match lane_id")
                provenance = runtime_payload.get("provenance")
                if isinstance(provenance, dict):
                    role_value = provenance.get("declared_lane_role")
                    if role_value != lane.get("role"):
                        errors.append(f"lane[{lane_id}] runtime_geometry_diagnostics_package_ref provenance.declared_lane_role must match lane role")
                    for src_key, dst_key in (
                        ("matched_comparator_bundle_id", "matched_comparator_bundle_id"),
                        ("source_bundle_id", "source_bundle_id"),
                        ("translation_mode", "translation_mode"),
                        ("lowering_lane", "lowering_lane"),
                        ("semantic_authority", "semantic_authority"),
                    ):
                        if provenance.get(src_key) != payload.get(dst_key):
                            errors.append(f"lane[{lane_id}] runtime_geometry_diagnostics_package_ref provenance.{src_key} must match bundle {dst_key}")

        lifecycle_ref = artifact_refs.get("event_lifecycle_summary_ref")
        if isinstance(lifecycle_ref, str):
            lifecycle_payload = _validate_local_json_ref(f"lane[{lane_id}].event_lifecycle_summary_ref", lifecycle_ref, errors)
            if lifecycle_payload is not None:
                lifecycle_errors = validate_p26_event_lifecycle_summary(lifecycle_payload)
                if lifecycle_errors:
                    errors.append(f"lane[{lane_id}] event_lifecycle_summary_ref failed validation: {'; '.join(lifecycle_errors)}")
                if lifecycle_payload.get("lane_id") != lane_id:
                    errors.append(f"lane[{lane_id}] event_lifecycle_summary_ref lane_id must match lane_id")
                for key in ("source_bundle_id", "matched_comparator_bundle_id", "diagnostic_pack_version", "translation_mode", "lowering_lane", "semantic_authority"):
                    if lifecycle_payload.get(key) != payload.get(key):
                        errors.append(f"lane[{lane_id}] event_lifecycle_summary_ref {key} must match bundle {key}")

        package_ref = artifact_refs.get("event_artifact_package_ref")
        if isinstance(package_ref, str):
            package_payload = _validate_local_json_ref(f"lane[{lane_id}].event_artifact_package_ref", package_ref, errors)
            if package_payload is not None:
                package_errors = validate_p26_event_artifact_package(package_payload)
                if package_errors:
                    errors.append(f"lane[{lane_id}] event_artifact_package_ref failed validation: {'; '.join(package_errors)}")
                if package_payload.get("lane_id") != lane_id:
                    errors.append(f"lane[{lane_id}] event_artifact_package_ref lane_id must match lane_id")
                for key in ("source_bundle_id", "matched_comparator_bundle_id", "diagnostic_pack_version", "translation_mode", "lowering_lane", "semantic_authority"):
                    if package_payload.get(key) != payload.get(key):
                        errors.append(f"lane[{lane_id}] event_artifact_package_ref {key} must match bundle {key}")

    return errors
