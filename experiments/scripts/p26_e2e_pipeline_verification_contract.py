from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable

from p26_adequacy_certificate_contract import validate_p26_landscape_adequacy_certificate
from p26_canonical_lane_bundle_contract import validate_p26_canonical_lane_bundle
from p26_claim_readiness_audit_contract import validate_p26_claim_readiness_audit
from p26_compiled_field_adequacy_report_contract import validate_p26_compiled_field_adequacy_report
from p26_descriptor_event_evidence_bridge_contract import validate_p26_descriptor_event_evidence_bridge
from p26_event_artifact_package_contract import validate_p26_event_artifact_package
from p26_event_lifecycle_contract import validate_p26_event_lifecycle_summary
from p26_representation_failure_audit_contract import validate_p26_representation_failure_audit
from p26_rich_region_descriptor_contract import validate_p26_rich_region_descriptor
from p26_runtime_geometry_diagnostics_contract import validate_p26_runtime_geometry_diagnostics_package


SCHEMA_ID = "p26_e2e_pipeline_verification_v1"
SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

VERIFICATION_STATUSES = {
    "pass_non_promoting",
    "blocked_missing_artifact",
    "blocked_validation_error",
    "blocked_provenance_mismatch",
    "blocked_paper25_envelope_missing",
    "blocked_claim_overread",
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
FINAL_BLOCKER_REASON_CODES = {
    "paper25_envelope_missing",
    "missing_same_seed_control_positive_holdout_panel",
    "missing_seed_replicate_panel",
    "missing_closure_functional_or_ambiguity_to_selection_proxy",
    "appendix_c_witness_not_positive_on_sampled_steps",
    "appendix_c_action_fail_closed",
    "appendix_c_split_nonpersistent_candidate_not_allowed",
    "retained_negative_discrimination_review_pending",
    "step10_step11_claim_readiness_not_rerun",
    "placeholder_p20_p24_evidence_families",
    "candidate_event_evidence_non_promoting",
    "missing_artifact",
    "validation_error",
    "provenance_mismatch",
    "claim_overread",
}
STEP_CHAIN_KEYS = {
    "step_3_adequacy_certificate_ref",
    "step_6_compiled_field_report_ref",
    "step_7_runtime_diagnostics_ref",
    "step_8_event_lifecycle_ref",
    "step_8_event_artifact_package_ref",
    "step_9_canonical_lane_bundle_ref",
    "step_10_representation_failure_audit_ref",
    "step_11_claim_readiness_audit_ref",
    "step_14_rich_region_descriptor_ref",
    "step_15_descriptor_event_bridge_ref",
}
REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "verification_id",
    "generated_at_utc",
    "lane_id",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "runtime_code_surface",
    "diagnostic_pack_version",
    "step_chain_refs",
    "artifact_validation_results",
    "cross_check_results",
    "provenance_match",
    "provenance_mismatch_reason_codes",
    "descriptor_localization_pass",
    "paper25_envelope_status",
    "final_blocker_summary",
    "verification_status",
    "replay_command",
}

Validator = Callable[[dict[str, Any]], list[str]]

STEP_VALIDATORS: dict[str, Validator] = {
    "step_3_adequacy_certificate_ref": validate_p26_landscape_adequacy_certificate,
    "step_6_compiled_field_report_ref": validate_p26_compiled_field_adequacy_report,
    "step_7_runtime_diagnostics_ref": validate_p26_runtime_geometry_diagnostics_package,
    "step_8_event_lifecycle_ref": validate_p26_event_lifecycle_summary,
    "step_8_event_artifact_package_ref": validate_p26_event_artifact_package,
    "step_9_canonical_lane_bundle_ref": validate_p26_canonical_lane_bundle,
    "step_10_representation_failure_audit_ref": validate_p26_representation_failure_audit,
    "step_11_claim_readiness_audit_ref": validate_p26_claim_readiness_audit,
    "step_14_rich_region_descriptor_ref": validate_p26_rich_region_descriptor,
    "step_15_descriptor_event_bridge_ref": validate_p26_descriptor_event_evidence_bridge,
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


def _resolve_local_json_ref(ref: str) -> Path | None:
    path_part = ref.split("#", 1)[0]
    candidate = Path(path_part)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists() and candidate.suffix.lower() == ".json":
        return candidate
    return None


def _load_json_ref(ref: str) -> dict[str, Any] | None:
    path = _resolve_local_json_ref(ref)
    if path is None:
        return None
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return payload if isinstance(payload, dict) else None


def _validate_step_chain_refs(value: Any, errors: list[str]) -> dict[str, str]:
    refs = _require_mapping("step_chain_refs", value, errors)
    if refs is None:
        return {}
    missing = sorted(STEP_CHAIN_KEYS - refs.keys())
    extra = sorted(set(refs) - STEP_CHAIN_KEYS)
    if missing:
        errors.append(f"step_chain_refs missing keys: {', '.join(missing)}")
    if extra:
        errors.append(f"step_chain_refs contains unknown keys: {', '.join(extra)}")
    out: dict[str, str] = {}
    for key in sorted(STEP_CHAIN_KEYS):
        ref = _require_string(f"step_chain_refs.{key}", refs.get(key), errors)
        if ref:
            out[key] = ref
            if _resolve_local_json_ref(ref) is None:
                errors.append(f"step_chain_refs.{key} does not resolve to a readable JSON artifact")
    return out


def _validate_artifact_validation_results(value: Any, errors: list[str], refs: dict[str, str]) -> None:
    if not isinstance(value, list):
        errors.append("artifact_validation_results must be an array")
        return
    seen: set[str] = set()
    for idx, item_value in enumerate(value):
        name = f"artifact_validation_results[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        step_key = _require_string(f"{name}.step_key", item.get("step_key"), errors)
        if step_key:
            seen.add(step_key)
            if step_key not in STEP_CHAIN_KEYS:
                errors.append(f"{name}.step_key has invalid value")
        artifact_ref = _require_string(f"{name}.artifact_ref", item.get("artifact_ref"), errors)
        if step_key in refs and artifact_ref and artifact_ref != refs[step_key]:
            errors.append(f"{name}.artifact_ref must match step_chain_refs.{step_key}")
        status = item.get("status")
        if status not in {"pass", "fail"}:
            errors.append(f"{name}.status has invalid value")
        if not isinstance(item.get("error_count"), int) or item.get("error_count") < 0:
            errors.append(f"{name}.error_count must be a non-negative integer")
        if not isinstance(item.get("errors"), list) or any(not isinstance(err, str) for err in item.get("errors", [])):
            errors.append(f"{name}.errors must be an array of strings")
        if status == "pass" and item.get("error_count") != 0:
            errors.append(f"{name}.status=pass requires error_count=0")
    missing_results = sorted(STEP_CHAIN_KEYS - seen)
    if missing_results:
        errors.append(f"artifact_validation_results missing step keys: {', '.join(missing_results)}")


def _validate_cross_check_results(value: Any, errors: list[str]) -> None:
    if not isinstance(value, list):
        errors.append("cross_check_results must be an array")
        return
    for idx, item_value in enumerate(value):
        name = f"cross_check_results[{idx}]"
        item = _require_mapping(name, item_value, errors)
        if item is None:
            continue
        _require_string(f"{name}.check_id", item.get("check_id"), errors)
        status = item.get("status")
        if status not in {"pass", "fail"}:
            errors.append(f"{name}.status has invalid value")
        _require_string(f"{name}.details", item.get("details"), errors)


def _descriptor_ids(descriptor_payload: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for item in descriptor_payload.get("basin_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("descriptor_id"), str):
            ids.add(item["descriptor_id"])
    for item in descriptor_payload.get("region_roles", []):
        if isinstance(item, dict) and isinstance(item.get("role_id"), str):
            ids.add(item["role_id"])
    for item in descriptor_payload.get("transport_corridor_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("corridor_id"), str):
            ids.add(item["corridor_id"])
    for item in descriptor_payload.get("compatibility_descriptors", []):
        if isinstance(item, dict) and isinstance(item.get("compatibility_id"), str):
            ids.add(item["compatibility_id"])
    return ids


def _bridge_descriptor_ids(bridge_payload: dict[str, Any]) -> set[str]:
    ids: set[str] = set()
    for record in bridge_payload.get("descriptor_event_evidence_records", []):
        if isinstance(record, dict):
            for descriptor_id in record.get("descriptor_ids", []):
                if isinstance(descriptor_id, str):
                    ids.add(descriptor_id)
    return ids


def _lane_claim(claim_audit: dict[str, Any], lane_id: str) -> dict[str, Any] | None:
    for lane in claim_audit.get("lane_claim_audits", []):
        if isinstance(lane, dict) and lane.get("lane_id") == lane_id:
            return lane
    return None


def _lane_failure(failure_audit: dict[str, Any], lane_id: str) -> dict[str, Any] | None:
    for lane in failure_audit.get("lane_audits", []):
        if isinstance(lane, dict) and lane.get("lane_id") == lane_id:
            return lane
    return None


def validate_p26_e2e_pipeline_verification(payload: dict[str, Any]) -> list[str]:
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
        "verification_id",
        "generated_at_utc",
        "lane_id",
        "source_bundle_id",
        "matched_comparator_bundle_id",
        "runtime_code_surface",
        "diagnostic_pack_version",
        "replay_command",
    ):
        _require_string(key, payload.get(key), errors)
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version) is None:
        errors.append("diagnostic_pack_version must match p26_diag_pack_vN")
    if payload.get("verification_status") not in VERIFICATION_STATUSES:
        errors.append("verification_status has invalid value")
    if payload.get("paper25_envelope_status") not in PAPER25_ENVELOPE_STATUSES:
        errors.append("paper25_envelope_status has invalid value")
    if not isinstance(payload.get("provenance_match"), bool):
        errors.append("provenance_match must be a boolean")
    if not isinstance(payload.get("descriptor_localization_pass"), bool):
        errors.append("descriptor_localization_pass must be a boolean")
    mismatch_codes = _require_array_of_strings(
        "provenance_mismatch_reason_codes",
        payload.get("provenance_mismatch_reason_codes"),
        errors,
    )
    if payload.get("provenance_match") is True and mismatch_codes:
        errors.append("provenance_match=true requires empty provenance_mismatch_reason_codes")
    final_blockers = _require_array_of_strings("final_blocker_summary", payload.get("final_blocker_summary"), errors, min_items=1)
    for blocker in final_blockers:
        if blocker not in FINAL_BLOCKER_REASON_CODES:
            errors.append(f"final_blocker_summary has invalid value {blocker}")

    refs = _validate_step_chain_refs(payload.get("step_chain_refs"), errors)
    _validate_artifact_validation_results(payload.get("artifact_validation_results"), errors, refs)
    _validate_cross_check_results(payload.get("cross_check_results"), errors)

    loaded: dict[str, dict[str, Any]] = {}
    for step_key, ref in refs.items():
        artifact_payload = _load_json_ref(ref)
        if artifact_payload is None:
            continue
        loaded[step_key] = artifact_payload
        validator = STEP_VALIDATORS[step_key]
        validation_errors = validator(artifact_payload)
        if validation_errors and payload.get("verification_status") == "pass_non_promoting":
            errors.append(f"{step_key} failed validation but verification_status=pass_non_promoting")

    descriptor = loaded.get("step_14_rich_region_descriptor_ref")
    bridge = loaded.get("step_15_descriptor_event_bridge_ref")
    if descriptor is not None and bridge is not None:
        missing_descriptor_ids = sorted(_bridge_descriptor_ids(bridge) - _descriptor_ids(descriptor))
        if missing_descriptor_ids:
            errors.append(f"Step-15 descriptor ids missing from Step-14 descriptor sidecar: {', '.join(missing_descriptor_ids)}")
        if payload.get("descriptor_localization_pass") is True and missing_descriptor_ids:
            errors.append("descriptor_localization_pass=true conflicts with missing Step-15 descriptor ids")

    claim_audit = loaded.get("step_11_claim_readiness_audit_ref")
    failure_audit = loaded.get("step_10_representation_failure_audit_ref")
    lane_id = payload.get("lane_id")
    if isinstance(lane_id, str) and claim_audit is not None:
        lane_claim = _lane_claim(claim_audit, lane_id)
        if lane_claim is None:
            errors.append("Step-11 claim audit does not contain lane_id")
        else:
            outcome = lane_claim.get("audit_outcome")
            if outcome in {"downgrade_required", "representation_ready_but_claim_unresolved"}:
                if not any(
                    blocker in final_blockers
                    for blocker in {
                        "paper25_envelope_missing",
                        "missing_same_seed_control_positive_holdout_panel",
                        "missing_seed_replicate_panel",
                        "missing_closure_functional_or_ambiguity_to_selection_proxy",
                        "appendix_c_witness_not_positive_on_sampled_steps",
                        "appendix_c_action_fail_closed",
                        "appendix_c_split_nonpersistent_candidate_not_allowed",
                        "candidate_event_evidence_non_promoting",
                    }
                ):
                    errors.append("non-claim-ready Step-11 outcome requires a matching final_blocker_summary reason")
    if isinstance(lane_id, str) and failure_audit is not None:
        lane_failure = _lane_failure(failure_audit, lane_id)
        if lane_failure is None:
            errors.append("Step-10 failure audit does not contain lane_id")
        else:
            for check in lane_failure.get("failure_checks", []):
                if not isinstance(check, dict):
                    continue
                if check.get("check_id") in {"source_result_smuggling", "translation_authority_boundary"} and check.get("status") == "fail":
                    if "claim_overread" not in final_blockers and "provenance_mismatch" not in final_blockers:
                        errors.append(f"Step-10 {check.get('check_id')} failure must be reflected in final_blocker_summary")

    if payload.get("verification_status") == "pass_non_promoting":
        envelope_status = payload.get("paper25_envelope_status")
        missing_envelope_pass = envelope_status == "missing" and "paper25_envelope_missing" in final_blockers
        negative_envelope_pass = envelope_status == "present_and_aligned_runtime_evidence_negative" and any(
            blocker in final_blockers
            for blocker in {
                "appendix_c_witness_not_positive_on_sampled_steps",
                "appendix_c_action_fail_closed",
                "appendix_c_split_nonpersistent_candidate_not_allowed",
            }
        )
        candidate_evidence_pass = (
            envelope_status == "present_and_aligned_candidate_evidence_audit_pending"
            and "candidate_event_evidence_non_promoting" in final_blockers
        )
        if not (missing_envelope_pass or negative_envelope_pass or candidate_evidence_pass):
            errors.append(
                "pass_non_promoting requires either paper25_envelope_missing, a present negative Appendix-C evidence blocker, or candidate_event_evidence_non_promoting"
            )
        if payload.get("provenance_match") is not True:
            errors.append("pass_non_promoting requires provenance_match=true")
        if payload.get("descriptor_localization_pass") is not True:
            errors.append("pass_non_promoting requires descriptor_localization_pass=true")
        artifact_results = payload.get("artifact_validation_results")
        if isinstance(artifact_results, list):
            if any(isinstance(item, dict) and item.get("status") != "pass" for item in artifact_results):
                errors.append("pass_non_promoting requires all artifact_validation_results to pass")
        cross_checks = payload.get("cross_check_results")
        if isinstance(cross_checks, list):
            if any(isinstance(item, dict) and item.get("status") != "pass" for item in cross_checks):
                errors.append("pass_non_promoting requires all cross_check_results to pass")
    if payload.get("paper25_envelope_status") in {"missing", "partial", "failed"}:
        if payload.get("verification_status") == "blocked_claim_overread":
            return errors
        bridge_payload = loaded.get("step_15_descriptor_event_bridge_ref")
        if bridge_payload is not None:
            boundary = bridge_payload.get("paper25_claim_boundary")
            if isinstance(boundary, dict) and boundary.get("claim_support_allowed") is True:
                errors.append("bridge claim support is not allowed while Paper-25 envelope is missing, partial, or failed")

    return errors
