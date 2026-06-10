from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any


SCHEMA_ID = "p26_rich_region_descriptor_v1"
SCHEMA_VERSION = "1.0.0"
AUTHORABILITY_SCHEMA_ID = "p26_authorability_check_v1"
AUTHORABILITY_SCHEMA_VERSION = "1.0.0"

DESCRIPTOR_STATUSES = {
    "defined_not_authoritative",
    "authorability_pending",
    "source_authoritative",
}
AUTHORABILITY_OUTCOMES = {
    "existing_structure_sufficient",
    "source_gap_open",
    "runtime_only_trace",
    "comparison_invalid_multiple_semantic_deltas",
}
SOURCE_SEMANTICS_MODES = {"kernel_plus_pde_extension"}
TRANSLATION_MODES = {"direct_translation", "explicit_enrichment"}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment"}

BASIN_ROLES = {
    "control_reference",
    "reservoir",
    "routing_core",
    "support_shell",
    "guarded_sink",
    "candidate_target",
    "retained_negative_target",
    "branch_candidate",
    "boundary_context",
}
CLAIM_RELEVANCES = {
    "none",
    "descriptive",
    "precursor",
    "candidate_continuation_support",
    "bounded_collapse_probe",
}
CURVATURE_CLASSES = {
    "stable_interior",
    "near_degenerate",
    "boundary_barrier",
    "channel_axis",
    "neutral",
}
REGION_KINDS = {
    "basin_sector",
    "ridge_sector",
    "valley_corridor",
    "interface_band",
    "support_shell",
    "saddle_bridge",
    "separatrix_band",
}
REGION_ROLES = {
    "inlet",
    "outlet",
    "upper_clamp",
    "lower_clamp",
    "guarded_corridor",
    "weak_bridge",
    "separatrix",
    "pressure_boundary",
    "readback_anchor",
    "retained_negative_boundary",
    "control_boundary",
}
COMPATIBILITY_RELATIONS = {
    "adjacent_only",
    "corridor_connected",
    "guarded_connection",
    "separatrix_separated",
    "retained_negative_block",
    "unknown_pending_diagnostics",
}
FORBIDDEN_SOURCE_PAYLOAD_KEYS = {
    "solved_gradients",
    "solved_hessians",
    "solved_fluxes",
    "runtime_event_counts",
    "evolved_basin_assignments",
    "event_success_labels",
}

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "generated_at_utc",
    "descriptor_bundle_id",
    "landscape_ref",
    "source_bundle_id",
    "matched_comparator_bundle_id",
    "authorability_gate",
    "descriptor_status",
    "translation_contract",
    "forbidden_source_payloads",
    "bundle_non_claims",
    "basin_descriptors",
    "region_roles",
    "transport_corridor_descriptors",
    "compatibility_descriptors",
}


def _sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(
    name: str,
    value: Any,
    errors: list[str],
    *,
    min_items: int = 1,
) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _require_string(name: str, value: Any, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be a non-empty string")
        return ""
    return value


def _validate_confinement_intent(name: str, value: Any, errors: list[str]) -> None:
    intent = _require_mapping(name, value, errors)
    if intent is None:
        return
    for key in ("axis_roles", "open_axes", "constrained_axes"):
        _require_array_of_strings(f"{name}.{key}", intent.get(key), errors)
    for key in ("support_bias", "barrier_bias", "qualitative_strength"):
        _require_string(f"{name}.{key}", intent.get(key), errors)
    if intent.get("qualitative_strength") not in {"none", "weak", "moderate", "strong"}:
        errors.append(f"{name}.qualitative_strength has invalid value")


def _validate_curvature_intent(name: str, value: Any, errors: list[str]) -> None:
    intent = _require_mapping(name, value, errors)
    if intent is None:
        return
    if intent.get("class") not in CURVATURE_CLASSES:
        errors.append(f"{name}.class has invalid value")
    _require_string(f"{name}.weak_axis_role", intent.get("weak_axis_role"), errors)
    _require_array_of_strings(f"{name}.stable_axis_roles", intent.get("stable_axis_roles"), errors)
    _require_string(f"{name}.ordering", intent.get("ordering"), errors)


def _load_landscape_primitives(landscape_path: str, errors: list[str]) -> dict[str, str]:
    path = Path(landscape_path)
    if not path.exists():
        errors.append(f"landscape_ref.landscape_path does not exist: {landscape_path}")
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"landscape_ref.landscape_path could not be read as JSON: {exc}")
        return {}
    primitives = payload.get("primitives")
    if not isinstance(primitives, list):
        errors.append("referenced landscape must contain primitives array")
        return {}
    out: dict[str, str] = {}
    for idx, prim in enumerate(primitives):
        if not isinstance(prim, dict):
            errors.append(f"referenced landscape primitives[{idx}] must be an object")
            continue
        name = prim.get("name")
        prim_type = prim.get("type")
        if isinstance(name, str) and name.strip() and isinstance(prim_type, str) and prim_type.strip():
            out[name] = prim_type
    return out


def validate_p26_rich_region_descriptor(payload: dict[str, Any]) -> list[str]:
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
    for key in ("generated_at_utc", "descriptor_bundle_id", "source_bundle_id", "matched_comparator_bundle_id"):
        _require_string(key, payload.get(key), errors)

    primitive_types: dict[str, str] = {}
    landscape_ref = _require_mapping("landscape_ref", payload.get("landscape_ref"), errors)
    if landscape_ref is not None:
        for key in ("landscape_id", "landscape_path", "landscape_sha256"):
            _require_string(f"landscape_ref.{key}", landscape_ref.get(key), errors)
        landscape_path = landscape_ref.get("landscape_path")
        if isinstance(landscape_path, str) and landscape_path.strip():
            primitive_types = _load_landscape_primitives(landscape_path, errors)
            path = Path(landscape_path)
            if path.exists():
                actual_sha = _sha256_file(path)
                if landscape_ref.get("landscape_sha256") != actual_sha:
                    errors.append("landscape_ref.landscape_sha256 does not match referenced landscape")

    authorability = _require_mapping("authorability_gate", payload.get("authorability_gate"), errors)
    source_authority = False
    if authorability is not None:
        _require_string("authorability_gate.authorability_check_ref", authorability.get("authorability_check_ref"), errors)
        if authorability.get("authorability_check_schema_id") != AUTHORABILITY_SCHEMA_ID:
            errors.append(f"authorability_gate.authorability_check_schema_id must be {AUTHORABILITY_SCHEMA_ID}")
        if authorability.get("authorability_check_schema_version") != AUTHORABILITY_SCHEMA_VERSION:
            errors.append(
                f"authorability_gate.authorability_check_schema_version must be {AUTHORABILITY_SCHEMA_VERSION}"
            )
        if authorability.get("authorability_outcome") not in AUTHORABILITY_OUTCOMES:
            errors.append("authorability_gate.authorability_outcome has invalid value")
        if not isinstance(authorability.get("promotion_allowed"), bool):
            errors.append("authorability_gate.promotion_allowed must be boolean")
        if not isinstance(authorability.get("source_authority"), bool):
            errors.append("authorability_gate.source_authority must be boolean")
        else:
            source_authority = bool(authorability["source_authority"])

    descriptor_status = payload.get("descriptor_status")
    if descriptor_status not in DESCRIPTOR_STATUSES:
        errors.append("descriptor_status has invalid value")

    if descriptor_status == "source_authoritative":
        if not source_authority:
            errors.append("descriptor_status=source_authoritative requires authorability_gate.source_authority=true")
        if authorability is not None and authorability.get("authorability_outcome") != "source_gap_open":
            errors.append("source-authoritative descriptors require authorability_outcome=source_gap_open")
        if authorability is not None and authorability.get("promotion_allowed") is not True:
            errors.append("source-authoritative descriptors require promotion_allowed=true")
    if descriptor_status == "defined_not_authoritative" and source_authority:
        errors.append("defined_not_authoritative descriptors cannot set source_authority=true")

    translation = _require_mapping("translation_contract", payload.get("translation_contract"), errors)
    if translation is not None:
        if translation.get("source_semantics_mode") not in SOURCE_SEMANTICS_MODES:
            errors.append("translation_contract.source_semantics_mode has invalid value")
        if translation.get("translation_mode") not in TRANSLATION_MODES:
            errors.append("translation_contract.translation_mode has invalid value")
        if translation.get("lowering_lane") not in LOWERING_LANES:
            errors.append("translation_contract.lowering_lane has invalid value")
        if translation.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
            errors.append("translation_contract.semantic_authority has invalid value")
        if not isinstance(translation.get("descriptor_lowering_required"), bool):
            errors.append("translation_contract.descriptor_lowering_required must be boolean")
        if not isinstance(translation.get("fail_closed"), bool):
            errors.append("translation_contract.fail_closed must be boolean")
        if translation.get("descriptor_lowering_required") is True and translation.get("fail_closed") is not True:
            errors.append("descriptor_lowering_required=true requires fail_closed=true")
        if translation.get("translation_mode") == "direct_translation" and translation.get("semantic_authority") != "direct_source":
            errors.append("direct descriptor translation requires semantic_authority=direct_source")
        if descriptor_status != "source_authoritative" and translation.get("semantic_authority") == "direct_source":
            errors.append("non-authoritative descriptor bundles cannot claim semantic_authority=direct_source")

    forbidden = _require_mapping("forbidden_source_payloads", payload.get("forbidden_source_payloads"), errors)
    if forbidden is not None:
        missing_forbidden = sorted(FORBIDDEN_SOURCE_PAYLOAD_KEYS - forbidden.keys())
        if missing_forbidden:
            errors.append(f"forbidden_source_payloads missing keys: {', '.join(missing_forbidden)}")
        for key in sorted(FORBIDDEN_SOURCE_PAYLOAD_KEYS):
            if forbidden.get(key) is not False:
                errors.append(f"forbidden_source_payloads.{key} must be false")

    _require_array_of_strings("bundle_non_claims", payload.get("bundle_non_claims"), errors)

    basin_descriptors = payload.get("basin_descriptors")
    if not isinstance(basin_descriptors, list) or not basin_descriptors:
        errors.append("basin_descriptors must be a non-empty array")
        basin_descriptors = []
    region_roles = payload.get("region_roles")
    if not isinstance(region_roles, list):
        errors.append("region_roles must be an array")
        region_roles = []
    corridors = payload.get("transport_corridor_descriptors")
    if not isinstance(corridors, list):
        errors.append("transport_corridor_descriptors must be an array")
        corridors = []
    compatibility = payload.get("compatibility_descriptors")
    if not isinstance(compatibility, list):
        errors.append("compatibility_descriptors must be an array")
        compatibility = []

    descriptor_ids: set[str] = set()
    region_ids: set[str] = set()
    corridor_ids: set[str] = set()
    compatibility_ids: set[str] = set()

    for idx, entry in enumerate(basin_descriptors):
        item = _require_mapping(f"basin_descriptors[{idx}]", entry, errors)
        if item is None:
            continue
        descriptor_id = _require_string(f"basin_descriptors[{idx}].descriptor_id", item.get("descriptor_id"), errors)
        if descriptor_id in descriptor_ids:
            errors.append(f"duplicate basin descriptor_id: {descriptor_id}")
        descriptor_ids.add(descriptor_id)
        prim_ref = _require_string(
            f"basin_descriptors[{idx}].landscape_primitive_ref",
            item.get("landscape_primitive_ref"),
            errors,
        )
        if primitive_types and primitive_types.get(prim_ref) != "basin":
            errors.append(f"basin_descriptors[{idx}].landscape_primitive_ref must reference a basin primitive")
        if item.get("basin_role") not in BASIN_ROLES:
            errors.append(f"basin_descriptors[{idx}].basin_role has invalid value")
        if item.get("claim_relevance") not in CLAIM_RELEVANCES:
            errors.append(f"basin_descriptors[{idx}].claim_relevance has invalid value")
        _require_string(f"basin_descriptors[{idx}].compatibility_class", item.get("compatibility_class"), errors)
        _validate_confinement_intent(f"basin_descriptors[{idx}].confinement_intent", item.get("confinement_intent"), errors)
        _validate_curvature_intent(f"basin_descriptors[{idx}].curvature_intent", item.get("curvature_intent"), errors)
        _require_array_of_strings(
            f"basin_descriptors[{idx}].transport_affordances",
            item.get("transport_affordances"),
            errors,
        )
        _require_array_of_strings(f"basin_descriptors[{idx}].expected_diagnostics", item.get("expected_diagnostics"), errors)
        _require_array_of_strings(f"basin_descriptors[{idx}].non_claims", item.get("non_claims"), errors)

    for idx, entry in enumerate(region_roles):
        item = _require_mapping(f"region_roles[{idx}]", entry, errors)
        if item is None:
            continue
        role_id = _require_string(f"region_roles[{idx}].role_id", item.get("role_id"), errors)
        if role_id in region_ids:
            errors.append(f"duplicate region role_id: {role_id}")
        region_ids.add(role_id)
        prim_ref = _require_string(f"region_roles[{idx}].landscape_primitive_ref", item.get("landscape_primitive_ref"), errors)
        if primitive_types and prim_ref not in primitive_types:
            errors.append(f"region_roles[{idx}].landscape_primitive_ref references unknown primitive")
        if item.get("region_kind") not in REGION_KINDS:
            errors.append(f"region_roles[{idx}].region_kind has invalid value")
        if item.get("region_role") not in REGION_ROLES:
            errors.append(f"region_roles[{idx}].region_role has invalid value")
        _require_array_of_strings(f"region_roles[{idx}].attachment_refs", item.get("attachment_refs"), errors)
        _require_string(f"region_roles[{idx}].transport_role", item.get("transport_role"), errors)
        _require_string(f"region_roles[{idx}].interface_role", item.get("interface_role"), errors)
        _require_array_of_strings(f"region_roles[{idx}].expected_diagnostics", item.get("expected_diagnostics"), errors)
        _require_array_of_strings(f"region_roles[{idx}].non_claims", item.get("non_claims"), errors)

    for idx, entry in enumerate(corridors):
        item = _require_mapping(f"transport_corridor_descriptors[{idx}]", entry, errors)
        if item is None:
            continue
        corridor_id = _require_string(
            f"transport_corridor_descriptors[{idx}].corridor_id",
            item.get("corridor_id"),
            errors,
        )
        if corridor_id in corridor_ids:
            errors.append(f"duplicate corridor_id: {corridor_id}")
        corridor_ids.add(corridor_id)
        for key in ("source_region_ref", "target_region_ref"):
            ref = _require_string(f"transport_corridor_descriptors[{idx}].{key}", item.get(key), errors)
            if ref and ref not in region_ids and ref not in descriptor_ids:
                errors.append(f"transport_corridor_descriptors[{idx}].{key} references unknown descriptor or region")
        for key in ("corridor_role", "allowed_directionality", "attachment_mode"):
            _require_string(f"transport_corridor_descriptors[{idx}].{key}", item.get(key), errors)
        _require_array_of_strings(
            f"transport_corridor_descriptors[{idx}].permissive_axes",
            item.get("permissive_axes"),
            errors,
        )
        _require_array_of_strings(
            f"transport_corridor_descriptors[{idx}].constrained_axes",
            item.get("constrained_axes"),
            errors,
        )
        _require_array_of_strings(
            f"transport_corridor_descriptors[{idx}].expected_flux_diagnostics",
            item.get("expected_flux_diagnostics"),
            errors,
        )
        _require_array_of_strings(f"transport_corridor_descriptors[{idx}].non_claims", item.get("non_claims"), errors)

    for idx, entry in enumerate(compatibility):
        item = _require_mapping(f"compatibility_descriptors[{idx}]", entry, errors)
        if item is None:
            continue
        compatibility_id = _require_string(
            f"compatibility_descriptors[{idx}].compatibility_id",
            item.get("compatibility_id"),
            errors,
        )
        if compatibility_id in compatibility_ids:
            errors.append(f"duplicate compatibility_id: {compatibility_id}")
        compatibility_ids.add(compatibility_id)
        for key in ("source_basin_ref", "target_basin_ref"):
            ref = _require_string(f"compatibility_descriptors[{idx}].{key}", item.get(key), errors)
            if ref and ref not in descriptor_ids:
                errors.append(f"compatibility_descriptors[{idx}].{key} references unknown basin descriptor")
        if item.get("compatibility_relation") not in COMPATIBILITY_RELATIONS:
            errors.append(f"compatibility_descriptors[{idx}].compatibility_relation has invalid value")
        for key in ("separating_region_refs", "expected_diagnostic_refs"):
            refs = _require_array_of_strings(f"compatibility_descriptors[{idx}].{key}", item.get(key), errors)
            if key == "separating_region_refs":
                for ref in refs:
                    if ref not in region_ids and ref not in descriptor_ids:
                        errors.append(f"compatibility_descriptors[{idx}].{key} references unknown descriptor or region")
        _require_string(f"compatibility_descriptors[{idx}].blocked_inference", item.get("blocked_inference"), errors)

    return errors
