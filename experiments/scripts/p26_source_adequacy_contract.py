from __future__ import annotations

from typing import Any


SCHEMA_ID = "p26_source_adequacy_contract_v1"
SCHEMA_VERSION = "1.0.0"

CLAIM_CEILINGS = {
    "descriptive",
    "precursor",
    "candidate_continuation_support",
    "bounded_collapse_probe",
}
SOURCE_ADEQUACY_STATUSES = {"pass", "fail", "incomplete", "downgrade_required"}
LANE_ROLES = {"control", "boundary", "holdout"}
SOURCE_SEMANTICS_MODES = {"compact_kernel", "kernel_plus_pde_extension"}
REASON_CODES = {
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
}
FORBIDDEN_IMPORTS = {
    "solved_gradient",
    "solved_hessian",
    "solved_flux",
    "event_conclusion",
    "runtime_state_cache",
    "hidden_lowering_private_blob",
}

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "generated_at_utc",
    "source_bundle_id",
    "intended_claim_ceiling",
    "source_adequacy_status",
    "scope",
    "claim_requirements",
    "landscapes",
    "comparator_set",
    "source_semantics_boundary",
    "richer_field_proposals",
    "forbidden_source_imports_present",
    "pass_predicates_satisfied",
    "fail_predicates_triggered",
    "reason_codes",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
        errors.append(f"{name} must be an array of strings")


def validate_p26_source_adequacy_contract(payload: dict[str, Any]) -> list[str]:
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
    if payload.get("source_adequacy_status") not in SOURCE_ADEQUACY_STATUSES:
        errors.append("source_adequacy_status has invalid value")

    _require_array_of_strings("pass_predicates_satisfied", payload.get("pass_predicates_satisfied"), errors)
    _require_array_of_strings("fail_predicates_triggered", payload.get("fail_predicates_triggered"), errors)

    reason_codes = payload.get("reason_codes")
    if not isinstance(reason_codes, list) or any(not isinstance(item, str) for item in reason_codes):
        errors.append("reason_codes must be an array of strings")
    else:
        invalid_reasons = sorted(item for item in reason_codes if item not in REASON_CODES)
        if invalid_reasons:
            errors.append(f"reason_codes has invalid values: {', '.join(invalid_reasons)}")

    scope = _require_mapping("scope", payload.get("scope"), errors)
    if scope is not None:
        for key in ("family", "anchor", "policy_readback_condition_id"):
            if not isinstance(scope.get(key), str) or not scope[key].strip():
                errors.append(f"scope.{key} must be a non-empty string")

    claim_requirements = _require_mapping("claim_requirements", payload.get("claim_requirements"), errors)
    if claim_requirements is not None:
        for key in (
            "requires_multi_basin_context",
            "requires_declared_comparator",
            "requires_declared_holdout",
        ):
            if not isinstance(claim_requirements.get(key), bool):
                errors.append(f"claim_requirements.{key} must be boolean")

    landscapes = payload.get("landscapes")
    if not isinstance(landscapes, list) or not landscapes:
        errors.append("landscapes must be a non-empty array")
        return errors

    seen_ids: set[str] = set()
    roles_present: set[str] = set()
    landscape_ids: set[str] = set()
    non_holdout_basin_counts: list[int] = []
    for idx, landscape in enumerate(landscapes):
        path = f"landscapes[{idx}]"
        entry = _require_mapping(path, landscape, errors)
        if entry is None:
            continue
        for key in (
            "landscape_id",
            "path",
            "role",
            "declared_scope_attached",
            "source_semantics_mode",
            "pde_extension_field_names",
            "primitive_counts",
        ):
            if key not in entry:
                errors.append(f"{path}.{key} missing required key")
        lid = entry.get("landscape_id")
        if not isinstance(lid, str) or not lid.strip():
            errors.append(f"{path}.landscape_id must be a non-empty string")
        else:
            if lid in seen_ids:
                errors.append(f"{path}.landscape_id duplicate value {lid!r}")
            seen_ids.add(lid)
            landscape_ids.add(lid)
        if not isinstance(entry.get("path"), str) or not entry["path"].strip():
            errors.append(f"{path}.path must be a non-empty string")
        role = entry.get("role")
        if role not in LANE_ROLES:
            errors.append(f"{path}.role has invalid value")
        else:
            roles_present.add(role)
        if not isinstance(entry.get("declared_scope_attached"), bool):
            errors.append(f"{path}.declared_scope_attached must be boolean")
        mode = entry.get("source_semantics_mode")
        if mode not in SOURCE_SEMANTICS_MODES:
            errors.append(f"{path}.source_semantics_mode has invalid value")
        extension_fields = entry.get("pde_extension_field_names")
        if not isinstance(extension_fields, list) or any(not isinstance(item, str) for item in extension_fields):
            errors.append(f"{path}.pde_extension_field_names must be an array of strings")
        elif mode == "compact_kernel" and extension_fields:
            errors.append(f"{path}.compact_kernel entries may not declare pde_extension_field_names")
        primitive_counts = _require_mapping(f"{path}.primitive_counts", entry.get("primitive_counts"), errors)
        if primitive_counts is None:
            continue
        for pkey in ("basin", "ridge", "valley"):
            value = primitive_counts.get(pkey)
            if not isinstance(value, int) or value < 0:
                errors.append(f"{path}.primitive_counts.{pkey} must be a non-negative integer")
        if role in {"control", "boundary"} and isinstance(primitive_counts.get("basin"), int):
            non_holdout_basin_counts.append(int(primitive_counts["basin"]))

    comparator_set = _require_mapping("comparator_set", payload.get("comparator_set"), errors)
    comparator_ids: list[str] = []
    if comparator_set is not None:
        ids = comparator_set.get("landscape_ids")
        if not isinstance(ids, list) or any(not isinstance(item, str) for item in ids):
            errors.append("comparator_set.landscape_ids must be an array of strings")
        else:
            comparator_ids = list(ids)
            unknown = sorted(item for item in ids if item not in landscape_ids)
            if unknown:
                errors.append(f"comparator_set.landscape_ids references unknown landscapes: {', '.join(unknown)}")
        if not isinstance(comparator_set.get("matched_policy_readback_conditions"), bool):
            errors.append("comparator_set.matched_policy_readback_conditions must be boolean")

    semantics_boundary = _require_mapping(
        "source_semantics_boundary",
        payload.get("source_semantics_boundary"),
        errors,
    )
    if semantics_boundary is not None:
        for key in (
            "portable_kernel_meaning_explicit",
            "pde_extension_meaning_explicit",
            "runtime_only_diagnostics_excluded_from_source_truth",
            "existing_basin_ridge_valley_sufficient",
            "richer_source_semantics_required",
        ):
            if not isinstance(semantics_boundary.get(key), bool):
                errors.append(f"source_semantics_boundary.{key} must be boolean")

    proposals = payload.get("richer_field_proposals")
    if not isinstance(proposals, list):
        errors.append("richer_field_proposals must be an array")
        proposals = []
    for idx, proposal in enumerate(proposals):
        path = f"richer_field_proposals[{idx}]"
        item = _require_mapping(path, proposal, errors)
        if item is None:
            continue
        for key in (
            "field_name",
            "distinction_summary",
            "pre_run_geometry_bearing",
            "existing_structure_cannot_author",
            "direct_translation_path_defined",
        ):
            if key not in item:
                errors.append(f"{path}.{key} missing required key")
        for skey in ("field_name", "distinction_summary"):
            if not isinstance(item.get(skey), str) or not item[skey].strip():
                errors.append(f"{path}.{skey} must be a non-empty string")
        for bkey in (
            "pre_run_geometry_bearing",
            "existing_structure_cannot_author",
            "direct_translation_path_defined",
        ):
            if not isinstance(item.get(bkey), bool):
                errors.append(f"{path}.{bkey} must be boolean")

    forbidden_imports = payload.get("forbidden_source_imports_present")
    if not isinstance(forbidden_imports, list) or any(not isinstance(item, str) for item in forbidden_imports):
        errors.append("forbidden_source_imports_present must be an array of strings")
    else:
        invalid_imports = sorted(item for item in forbidden_imports if item not in FORBIDDEN_IMPORTS)
        if invalid_imports:
            errors.append(
                "forbidden_source_imports_present has invalid values: "
                + ", ".join(invalid_imports)
            )

    if "control" not in roles_present:
        errors.append("source bundles must declare at least one control landscape")

    if claim_requirements is not None:
        if payload.get("intended_claim_ceiling") in {
            "candidate_continuation_support",
            "bounded_collapse_probe",
        }:
            if claim_requirements.get("requires_multi_basin_context") is not True:
                errors.append(
                    "candidate_continuation_support and bounded_collapse_probe require requires_multi_basin_context=true"
                )
            if claim_requirements.get("requires_declared_comparator") is not True:
                errors.append(
                    "candidate_continuation_support and bounded_collapse_probe require requires_declared_comparator=true"
                )
            if claim_requirements.get("requires_declared_holdout") is not True:
                errors.append(
                    "candidate_continuation_support and bounded_collapse_probe require requires_declared_holdout=true"
                )

        if claim_requirements.get("requires_declared_holdout") and "holdout" not in roles_present:
            errors.append("claim requirements require a holdout landscape")
        if claim_requirements.get("requires_declared_comparator"):
            ids = comparator_set.get("landscape_ids") if comparator_set else []
            if not isinstance(ids, list) or len(ids) == 0:
                errors.append("claim requirements require a declared comparator set")
            else:
                role_by_id = {}
                for landscape in landscapes:
                    if isinstance(landscape, dict):
                        lid = landscape.get("landscape_id")
                        role = landscape.get("role")
                        if isinstance(lid, str) and isinstance(role, str):
                            role_by_id[lid] = role
                comparator_roles = {role_by_id.get(item) for item in ids}
                if comparator_roles == {"control"}:
                    errors.append("comparator_set.landscape_ids may not contain only control landscapes")
                if (
                    claim_requirements.get("requires_declared_holdout")
                    and "holdout" not in comparator_roles
                ):
                    errors.append("claim requirements require comparator_set to include a holdout landscape")
        if claim_requirements.get("requires_multi_basin_context"):
            if not non_holdout_basin_counts or max(non_holdout_basin_counts) < 2:
                errors.append("claim requirements require at least one non-holdout landscape with >=2 basins")

    if comparator_ids:
        role_by_id = {}
        for landscape in landscapes:
            if isinstance(landscape, dict):
                lid = landscape.get("landscape_id")
                role = landscape.get("role")
                if isinstance(lid, str) and isinstance(role, str):
                    role_by_id[lid] = role
        comparator_roles = {role_by_id.get(item) for item in comparator_ids}
        if comparator_roles == {"control"}:
            errors.append("comparator_set.landscape_ids must include at least one non-control comparator landscape")
        if payload.get("intended_claim_ceiling") in {
            "candidate_continuation_support",
            "bounded_collapse_probe",
        } and not comparator_roles.intersection({"boundary", "holdout"}):
            errors.append(
                "candidate_continuation_support and bounded_collapse_probe require comparator_set to include a boundary or holdout landscape"
            )

    if any(
        isinstance(entry, dict) and entry.get("declared_scope_attached") is False
        for entry in landscapes
        if isinstance(entry, dict)
    ):
        errors.append("all landscapes must carry declared scope attachment")

    if semantics_boundary is not None:
        if not semantics_boundary.get("portable_kernel_meaning_explicit", False):
            errors.append("portable kernel meaning must be explicit")
        if not semantics_boundary.get("runtime_only_diagnostics_excluded_from_source_truth", False):
            errors.append("runtime-only diagnostics must be excluded from source truth")
        if semantics_boundary.get("existing_basin_ridge_valley_sufficient") and semantics_boundary.get(
            "richer_source_semantics_required"
        ):
            errors.append(
                "source semantics boundary cannot mark both existing basin/ridge/valley sufficient and richer source semantics required"
            )
        if semantics_boundary.get("richer_source_semantics_required"):
            if not proposals:
                errors.append("richer_source_semantics_required=true requires richer_field_proposals")
            for idx, proposal in enumerate(proposals):
                if not isinstance(proposal, dict):
                    continue
                if proposal.get("pre_run_geometry_bearing") is not True:
                    errors.append(
                        f"richer_field_proposals[{idx}] must be pre-run and geometry-bearing"
                    )
                if proposal.get("existing_structure_cannot_author") is not True:
                    errors.append(
                        f"richer_field_proposals[{idx}] must show existing structure cannot author the distinction"
                    )
                if proposal.get("direct_translation_path_defined") is not True:
                    errors.append(
                        f"richer_field_proposals[{idx}] must define a direct translation path"
                    )
        else:
            if proposals:
                errors.append(
                    "richer_field_proposals must be empty when richer_source_semantics_required=false"
                )

    if forbidden_imports:
        errors.append("forbidden_source_imports_present must be empty for a valid source contract")

    if payload.get("source_adequacy_status") == "pass":
        if errors:
            pass
        if payload.get("reason_codes"):
            errors.append("source_adequacy_status=pass requires empty reason_codes")
        fail_preds = payload.get("fail_predicates_triggered")
        if isinstance(fail_preds, list) and fail_preds:
            errors.append("source_adequacy_status=pass requires empty fail_predicates_triggered")

    return errors
