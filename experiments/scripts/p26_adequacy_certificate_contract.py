from __future__ import annotations

import json
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26_landscape_adequacy_certificate_v1"
SCHEMA_VERSION = "1.0.0"
SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID = "p26_source_adequacy_contract_v1"
SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

CLAIM_CEILINGS = {
    "descriptive",
    "precursor",
    "candidate_continuation_support",
    "bounded_collapse_probe",
}

CERTIFICATE_STATUSES = {
    "pass",
    "representation_insufficient",
    "incomplete_artifacts",
    "claim_downgrade_required",
}

AUTHORABILITY_STATUSES = {
    "not_tested",
    "existing_structure_sufficient",
    "source_gap_open",
    "runtime_trace_only_not_source_authorable",
}

LANE_ROLES = {"control", "boundary", "holdout"}
SOURCE_SEMANTICS_MODES = {"compact_kernel", "kernel_plus_pde_extension"}
TRANSLATION_MODES = {
    "lossless_source_normalization",
    "direct_translation",
    "explicit_enrichment",
}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment", "runtime_only"}
SURFACE_STATUSES = {"pass", "fail", "incomplete", "downgrade_required"}

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "generated_at_utc",
    "lane_id",
    "scope",
    "intended_claim_ceiling",
    "certificate_status",
    "authorability_status",
    "certificate_reason_codes",
    "provenance",
    "surfaces",
}

REQUIRED_SCOPE_KEYS = {
    "family",
    "anchor",
    "policy_readback_condition_id",
    "lane_role",
}

REQUIRED_PROVENANCE_KEYS = {
    "adequacy_schema_version",
    "diagnostic_pack_version",
    "declared_lane_role",
    "matched_comparator_bundle_id",
    "source_semantics_mode",
    "translation_mode",
    "lowering_lane",
    "semantic_authority",
}

REQUIRED_SURFACES = {
    "source_adequacy",
    "compiled_field_adequacy",
    "geometry_bearing_diagnostics",
    "dynamic_observability",
    "representation_boundary_annotation",
    "claim_control_compatibility",
}

REQUIRED_SURFACE_COMMON_KEYS = {
    "surface_status",
    "pass_predicates_satisfied",
    "fail_predicates_triggered",
    "reason_codes",
}

REQUIRED_SURFACE_FIELDS = {
    "source_adequacy": {
        "declared_family_present",
        "declared_anchor_present",
        "declared_comparator_set_present",
        "declared_policy_conditions_present",
        "declared_landscape_roles_present",
        "source_structure_sufficient_for_claim",
        "source_semantics_authority_tagged",
        "source_adequacy_contract_ref",
        "source_adequacy_contract_schema_id",
        "source_adequacy_contract_schema_version",
        "source_adequacy_contract_bundle_id",
        "source_adequacy_contract_status",
        "authorability_check_required",
        "authorability_check_completed",
    },
    "compiled_field_adequacy": {
        "c0_generated_reproducibly",
        "compiler_provenance_recorded",
        "translation_mode_recorded",
        "lowering_lane_recorded",
        "semantic_authority_recorded",
        "required_diagnostic_channels_emitted",
    },
    "geometry_bearing_diagnostics": {
        "effective_measure_present",
        "basin_assignment_or_compatibility_present",
        "curvature_or_soft_mode_present",
        "readback_or_flux_present",
        "counterexample_lane_linkage_present",
        "matched_comparator_linkage_present",
    },
    "dynamic_observability": {
        "time_resolved_field_dumps_present",
        "transition_windows_present",
        "selected_nonselected_trajectories_present",
        "matched_diagnostic_envelope_present",
    },
    "representation_boundary_annotation": {
        "fixed_substrate_caution_attached",
        "amplitude_not_silently_overread",
        "explicit_enrichment_not_silently_treated_as_direct_source",
    },
    "claim_control_compatibility": {
        "paper25_language_ladder_applied",
        "counterexamples_retained",
        "claim_downgraded_if_observability_failed",
    },
}

SURFACE_REASON_CODES = {
    "source_adequacy": {
        "no_multi_basin_context",
        "no_declared_holdout",
        "no_declared_comparator",
        "claim_scope_underspecified",
        "geometry_semantics_too_thin",
        "no_precursor_observable_anchor",
        "runtime_trace_only_not_source_authorable",
        "existing_structure_already_authors_condition",
        "unsupported_extension_reinterpreted",
        "no_direct_translation_path",
    },
    "compiled_field_adequacy": {
        "c0_missing",
        "compiler_provenance_missing",
        "translation_mode_missing",
        "lowering_lane_missing",
        "semantic_authority_missing",
        "diagnostic_channel_missing",
        "artifact_emission_failed",
    },
    "geometry_bearing_diagnostics": {
        "effective_measure_missing",
        "basin_compatibility_missing",
        "curvature_soft_mode_missing",
        "readback_flux_missing",
        "counterexample_linkage_missing",
        "matched_comparator_linkage_missing",
    },
    "dynamic_observability": {
        "time_resolved_fields_missing",
        "transition_window_missing",
        "selected_nonselected_trajectory_missing",
        "matched_diagnostic_envelope_missing",
    },
    "representation_boundary_annotation": {
        "fixed_substrate_caution_missing",
        "amplitude_overread_risk",
        "explicit_enrichment_overread_risk",
    },
    "claim_control_compatibility": {
        "paper25_language_ladder_missing",
        "counterexamples_not_retained",
        "claim_not_downgraded_when_required",
    },
}

CERTIFICATE_REASON_CODES = {
    "source_adequacy_failed",
    "compiled_field_adequacy_failed",
    "geometry_bearing_diagnostics_failed",
    "dynamic_observability_failed",
    "representation_boundary_annotation_failed",
    "claim_control_compatibility_failed",
    "incomplete_required_artifacts",
    "claim_downgrade_required",
    "authorability_not_resolved",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        errors.append(f"{name} must be an array of strings")


def _require_reason_codes(
    name: str,
    value: Any,
    allowed: set[str],
    errors: list[str],
) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        errors.append(f"{name} must be an array of strings")
        return
    invalid = sorted(item for item in value if item not in allowed)
    if invalid:
        errors.append(f"{name} has invalid reason codes: {', '.join(invalid)}")


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists():
        return candidate
    if str(ref).strip().endswith(".json"):
        return candidate
    return None


def validate_p26_landscape_adequacy_certificate(payload: dict[str, Any]) -> list[str]:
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
    if payload.get("intended_claim_ceiling") not in CLAIM_CEILINGS:
        errors.append("intended_claim_ceiling has invalid value")
    if payload.get("certificate_status") not in CERTIFICATE_STATUSES:
        errors.append("certificate_status has invalid value")
    if payload.get("authorability_status") not in AUTHORABILITY_STATUSES:
        errors.append("authorability_status has invalid value")
    _require_reason_codes(
        "certificate_reason_codes",
        payload.get("certificate_reason_codes"),
        CERTIFICATE_REASON_CODES,
        errors,
    )

    scope = _require_mapping("scope", payload.get("scope"), errors)
    if scope is not None:
        missing_scope = sorted(REQUIRED_SCOPE_KEYS - scope.keys())
        if missing_scope:
            errors.append(f"scope missing keys: {', '.join(missing_scope)}")
        if scope.get("lane_role") not in LANE_ROLES:
            errors.append("scope.lane_role has invalid value")

    provenance = _require_mapping("provenance", payload.get("provenance"), errors)
    if provenance is not None:
        missing_provenance = sorted(REQUIRED_PROVENANCE_KEYS - provenance.keys())
        if missing_provenance:
            errors.append(f"provenance missing keys: {', '.join(missing_provenance)}")
        if provenance.get("adequacy_schema_version") != SCHEMA_ID:
            errors.append("provenance.adequacy_schema_version must match schema id")
        if provenance.get("declared_lane_role") not in LANE_ROLES:
            errors.append("provenance.declared_lane_role has invalid value")
        if provenance.get("source_semantics_mode") not in SOURCE_SEMANTICS_MODES:
            errors.append("provenance.source_semantics_mode has invalid value")
        if provenance.get("translation_mode") not in TRANSLATION_MODES:
            errors.append("provenance.translation_mode has invalid value")
        if provenance.get("lowering_lane") not in LOWERING_LANES:
            errors.append("provenance.lowering_lane has invalid value")
        if provenance.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
            errors.append("provenance.semantic_authority has invalid value")

    surfaces = _require_mapping("surfaces", payload.get("surfaces"), errors)
    if surfaces is None:
        return errors

    missing_surfaces = sorted(REQUIRED_SURFACES - surfaces.keys())
    if missing_surfaces:
        errors.append(f"surfaces missing keys: {', '.join(missing_surfaces)}")
        return errors

    for surface_name, required_fields in REQUIRED_SURFACE_FIELDS.items():
        surface = _require_mapping(f"surfaces.{surface_name}", surfaces.get(surface_name), errors)
        if surface is None:
            continue
        missing_surface_common = sorted(REQUIRED_SURFACE_COMMON_KEYS - surface.keys())
        if missing_surface_common:
            errors.append(
                f"surfaces.{surface_name} missing common keys: {', '.join(missing_surface_common)}"
            )
        missing_surface_fields = sorted(required_fields - surface.keys())
        if missing_surface_fields:
            errors.append(
                f"surfaces.{surface_name} missing keys: {', '.join(missing_surface_fields)}"
            )
        if surface.get("surface_status") not in SURFACE_STATUSES:
            errors.append(f"surfaces.{surface_name}.surface_status has invalid value")
        _require_array_of_strings(
            f"surfaces.{surface_name}.pass_predicates_satisfied",
            surface.get("pass_predicates_satisfied"),
            errors,
        )
        _require_array_of_strings(
            f"surfaces.{surface_name}.fail_predicates_triggered",
            surface.get("fail_predicates_triggered"),
            errors,
        )
        _require_reason_codes(
            f"surfaces.{surface_name}.reason_codes",
            surface.get("reason_codes"),
            SURFACE_REASON_CODES[surface_name],
            errors,
        )
        for field in required_fields:
            if field in {
                "source_adequacy_contract_ref",
                "source_adequacy_contract_schema_id",
                "source_adequacy_contract_schema_version",
                "source_adequacy_contract_bundle_id",
                "source_adequacy_contract_status",
            }:
                continue
            if field in surface and not isinstance(surface[field], bool):
                errors.append(f"surfaces.{surface_name}.{field} must be boolean")

        if surface_name == "source_adequacy":
            contract_ref = surface.get("source_adequacy_contract_ref")
            if not isinstance(contract_ref, str) or not contract_ref.strip():
                errors.append("surfaces.source_adequacy.source_adequacy_contract_ref must be a non-empty string")
            contract_schema_id = surface.get("source_adequacy_contract_schema_id")
            if contract_schema_id != SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID:
                errors.append(
                    "surfaces.source_adequacy.source_adequacy_contract_schema_id must be "
                    f"{SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID}"
                )
            contract_schema_version = surface.get("source_adequacy_contract_schema_version")
            if contract_schema_version != SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION:
                errors.append(
                    "surfaces.source_adequacy.source_adequacy_contract_schema_version must be "
                    f"{SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION}"
                )
            contract_bundle_id = surface.get("source_adequacy_contract_bundle_id")
            if not isinstance(contract_bundle_id, str) or not contract_bundle_id.strip():
                errors.append(
                    "surfaces.source_adequacy.source_adequacy_contract_bundle_id must be a non-empty string"
                )
            contract_status = surface.get("source_adequacy_contract_status")
            if contract_status not in {"pass", "fail", "incomplete", "downgrade_required"}:
                errors.append("surfaces.source_adequacy.source_adequacy_contract_status has invalid value")

    source_surface = surfaces.get("source_adequacy")
    if isinstance(source_surface, dict):
        authorability_required = source_surface.get("authorability_check_required")
        authorability_completed = source_surface.get("authorability_check_completed")
        if authorability_required and not authorability_completed and payload.get("certificate_status") == "pass":
            errors.append(
                "certificate_status=pass requires completed authorability check when source_adequacy.authorability_check_required=true"
            )
        if source_surface.get("surface_status") == "pass" and source_surface.get("source_adequacy_contract_status") != "pass":
            errors.append(
                "surfaces.source_adequacy.surface_status=pass requires source_adequacy_contract_status=pass"
            )
        if source_surface.get("surface_status") == "pass":
            if source_surface.get("source_adequacy_contract_schema_id") != SOURCE_ADEQUACY_CONTRACT_SCHEMA_ID:
                errors.append(
                    "surfaces.source_adequacy.surface_status=pass requires source_adequacy_contract_schema_id to match Step 4"
                )
            if source_surface.get("source_adequacy_contract_schema_version") != SOURCE_ADEQUACY_CONTRACT_SCHEMA_VERSION:
                errors.append(
                    "surfaces.source_adequacy.surface_status=pass requires source_adequacy_contract_schema_version to match Step 4"
                )
            bundle_id = source_surface.get("source_adequacy_contract_bundle_id")
            if not isinstance(bundle_id, str) or not bundle_id.strip():
                errors.append(
                    "surfaces.source_adequacy.surface_status=pass requires source_adequacy_contract_bundle_id"
                )
        contract_ref = source_surface.get("source_adequacy_contract_ref")
        if isinstance(contract_ref, str) and contract_ref.strip():
            contract_path = _resolve_local_json_ref(contract_ref)
            if contract_path is not None:
                if not contract_path.exists():
                    errors.append(
                        "surfaces.source_adequacy.source_adequacy_contract_ref does not resolve to a readable JSON artifact"
                    )
                else:
                    try:
                        contract_payload = json.loads(contract_path.read_text(encoding="utf-8"))
                    except Exception as exc:
                        errors.append(
                            "surfaces.source_adequacy.source_adequacy_contract_ref could not be parsed as JSON: "
                            + str(exc)
                        )
                    else:
                        if contract_payload.get("schema_id") != source_surface.get("source_adequacy_contract_schema_id"):
                            errors.append(
                                "surfaces.source_adequacy.source_adequacy_contract_ref schema_id does not match source_adequacy_contract_schema_id"
                            )
                        if contract_payload.get("schema_version") != source_surface.get("source_adequacy_contract_schema_version"):
                            errors.append(
                                "surfaces.source_adequacy.source_adequacy_contract_ref schema_version does not match source_adequacy_contract_schema_version"
                            )
                        if contract_payload.get("source_bundle_id") != source_surface.get("source_adequacy_contract_bundle_id"):
                            errors.append(
                                "surfaces.source_adequacy.source_adequacy_contract_ref source_bundle_id does not match source_adequacy_contract_bundle_id"
                            )
                        if contract_payload.get("source_adequacy_status") != source_surface.get("source_adequacy_contract_status"):
                            errors.append(
                                "surfaces.source_adequacy.source_adequacy_contract_ref source_adequacy_status does not match source_adequacy_contract_status"
                            )
        if payload.get("authorability_status") == "source_gap_open":
            if not authorability_required:
                errors.append(
                    "authorability_status=source_gap_open requires source_adequacy.authorability_check_required=true"
                )
            if not authorability_completed:
                errors.append(
                    "authorability_status=source_gap_open requires source_adequacy.authorability_check_completed=true"
                )

    surface_statuses = []
    for surface_name in REQUIRED_SURFACES:
        surface = surfaces.get(surface_name)
        if isinstance(surface, dict):
            surface_statuses.append(surface.get("surface_status"))
    if payload.get("certificate_status") == "pass":
        non_pass = [status for status in surface_statuses if status != "pass"]
        if non_pass:
            errors.append("certificate_status=pass requires all surface_status values to be pass")

    provenance = payload.get("provenance")
    if isinstance(provenance, dict):
        if provenance.get("translation_mode") == "direct_translation":
            if provenance.get("semantic_authority") == "explicit_enrichment":
                errors.append(
                    "provenance.translation_mode=direct_translation is incompatible with provenance.semantic_authority=explicit_enrichment"
                )

    return errors
