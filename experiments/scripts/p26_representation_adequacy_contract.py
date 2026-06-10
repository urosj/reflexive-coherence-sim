from __future__ import annotations

import re
from typing import Any


SCHEMA_ID = "p26_representation_adequacy_optin_v1"
SCHEMA_VERSION = "1.0.0"
REPRESENTATION_ADEQUACY_VERSION = "1.0.0"

LANE_ROLES = {"control", "boundary", "holdout"}
SOURCE_SEMANTICS_MODES = {"compact_kernel", "kernel_plus_pde_extension"}
TRANSLATION_MODES = {
    "lossless_source_normalization",
    "direct_translation",
    "explicit_enrichment",
}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment", "runtime_only"}
REQUESTED_ARTIFACTS = {
    "basin_assignment_seed_report",
    "compatibility_hints_report",
    "effective_measure_proxy_report",
    "geometry_summary_report",
    "rich_region_descriptor_report",
}
DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "representation_adequacy_version",
    "diagnostic_pack_version",
    "declared_lane_role",
    "matched_comparator_bundle_id",
    "source_bundle_id",
    "source_adequacy_contract_ref",
    "source_semantics_mode",
    "translation_mode",
    "lowering_lane",
    "semantic_authority",
    "requested_artifacts",
    "proxy_settings",
    "fail_closed",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def validate_p26_representation_adequacy_optin(payload: dict[str, Any]) -> list[str]:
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
    if payload.get("representation_adequacy_version") != REPRESENTATION_ADEQUACY_VERSION:
        errors.append(
            "representation_adequacy_version must be "
            f"{REPRESENTATION_ADEQUACY_VERSION}"
        )

    for key in (
        "diagnostic_pack_version",
        "matched_comparator_bundle_id",
        "source_bundle_id",
        "source_adequacy_contract_ref",
    ):
        value = payload.get(key)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"{key} must be a non-empty string")
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and diagnostic_pack_version.strip():
        if DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version.strip()) is None:
            errors.append("diagnostic_pack_version must match p26_diag_pack_vN")

    if payload.get("declared_lane_role") not in LANE_ROLES:
        errors.append("declared_lane_role has invalid value")
    if payload.get("source_semantics_mode") not in SOURCE_SEMANTICS_MODES:
        errors.append("source_semantics_mode has invalid value")
    if payload.get("translation_mode") not in TRANSLATION_MODES:
        errors.append("translation_mode has invalid value")
    if payload.get("lowering_lane") not in LOWERING_LANES:
        errors.append("lowering_lane has invalid value")
    if payload.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
        errors.append("semantic_authority has invalid value")

    requested_artifacts = payload.get("requested_artifacts")
    if not isinstance(requested_artifacts, list) or not requested_artifacts:
        errors.append("requested_artifacts must be a non-empty array")
    elif any(not isinstance(item, str) for item in requested_artifacts):
        errors.append("requested_artifacts must be an array of strings")
    else:
        invalid = sorted(item for item in requested_artifacts if item not in REQUESTED_ARTIFACTS)
        if invalid:
            errors.append(f"requested_artifacts has invalid values: {', '.join(invalid)}")
        if len(set(requested_artifacts)) != len(requested_artifacts):
            errors.append("requested_artifacts must not contain duplicates")

    proxy_settings = _require_mapping("proxy_settings", payload.get("proxy_settings"), errors)
    if proxy_settings is not None:
        threshold = proxy_settings.get("effective_support_threshold")
        if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
            errors.append("proxy_settings.effective_support_threshold must be numeric")
        else:
            threshold_f = float(threshold)
            if threshold_f <= 0.0 or threshold_f > 1.0:
                errors.append("proxy_settings.effective_support_threshold must satisfy 0 < value <= 1")

    fail_closed = payload.get("fail_closed")
    if not isinstance(fail_closed, bool):
        errors.append("fail_closed must be boolean")
    elif fail_closed is not True:
        errors.append("fail_closed must be true for adequacy opt-in")

    if isinstance(requested_artifacts, list) and "rich_region_descriptor_report" in requested_artifacts:
        for key in (
            "rich_region_descriptor_ref",
            "rich_region_descriptor_schema_id",
            "rich_region_descriptor_schema_version",
        ):
            if not isinstance(payload.get(key), str) or not payload[key].strip():
                errors.append(f"{key} is required when rich_region_descriptor_report is requested")
        if payload.get("rich_region_descriptor_schema_id") not in (None, "p26_rich_region_descriptor_v1"):
            errors.append("rich_region_descriptor_schema_id must be p26_rich_region_descriptor_v1")
        if payload.get("rich_region_descriptor_schema_version") not in (None, "1.0.0"):
            errors.append("rich_region_descriptor_schema_version must be 1.0.0")
        if payload.get("source_semantics_mode") != "kernel_plus_pde_extension":
            errors.append(
                "rich_region_descriptor_report requires source_semantics_mode=kernel_plus_pde_extension"
            )

    if (
        payload.get("translation_mode") == "direct_translation"
        and payload.get("semantic_authority") == "explicit_enrichment"
    ):
        errors.append(
            "translation_mode=direct_translation is incompatible with semantic_authority=explicit_enrichment"
        )

    if payload.get("translation_mode") == "explicit_enrichment" and payload.get("semantic_authority") != "explicit_enrichment":
        errors.append(
            "translation_mode=explicit_enrichment requires semantic_authority=explicit_enrichment"
        )

    return errors
