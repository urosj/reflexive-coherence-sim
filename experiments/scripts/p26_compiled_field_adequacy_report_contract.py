from __future__ import annotations

import re
from typing import Any


SCHEMA_ID = "p26_compiled_field_adequacy_report_v1"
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
INTERPRETATION_CAUTIONS = {
    "explicit_enrichment_not_direct_source",
    "runtime_only_not_direct_source",
}
DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")

REQUIRED_TOP_LEVEL_KEYS = {
    "schema_id",
    "schema_version",
    "paper_id",
    "representation_adequacy_version",
    "compile_timestamp_utc",
    "compiler_version",
    "spec_path",
    "spec_sha256",
    "init_field_path",
    "init_field_sha256",
    "nx",
    "ny",
    "dx",
    "compile_seconds",
    "declared_lane_role",
    "matched_comparator_bundle_id",
    "source_bundle_id",
    "source_adequacy_contract_ref",
    "source_semantics_mode",
    "translation_mode",
    "lowering_lane",
    "semantic_authority",
    "diagnostic_pack_version",
    "requested_artifacts",
    "emitted_artifacts",
    "required_diagnostic_channels_emitted",
    "interpretation_cautions",
    "reports",
}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array_of_strings(name: str, value: Any, errors: list[str]) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item.strip() for item in value):
        errors.append(f"{name} must be an array of non-empty strings")
        return []
    return value


def _require_string_int_map(name: str, value: Any, errors: list[str]) -> None:
    mapping = _require_mapping(name, value, errors)
    if mapping is None:
        return
    for key, item in mapping.items():
        if not isinstance(key, str) or not key.strip():
            errors.append(f"{name} keys must be non-empty strings")
        if not isinstance(item, int) or item < 0:
            errors.append(f"{name}[{key!r}] must be a non-negative integer")


def validate_p26_compiled_field_adequacy_report(payload: dict[str, Any]) -> list[str]:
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
        "compile_timestamp_utc",
        "compiler_version",
        "spec_path",
        "spec_sha256",
        "init_field_path",
        "init_field_sha256",
        "matched_comparator_bundle_id",
        "source_bundle_id",
        "source_adequacy_contract_ref",
        "diagnostic_pack_version",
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

    for key in ("nx", "ny"):
        value = payload.get(key)
        if not isinstance(value, int) or value <= 0:
            errors.append(f"{key} must be a positive integer")
    for key in ("dx", "compile_seconds"):
        value = payload.get(key)
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            errors.append(f"{key} must be numeric")
        elif key == "dx" and float(value) <= 0.0:
            errors.append("dx must be > 0")
        elif key == "compile_seconds" and float(value) < 0.0:
            errors.append("compile_seconds must be >= 0")

    requested = _require_array_of_strings("requested_artifacts", payload.get("requested_artifacts"), errors)
    emitted = _require_array_of_strings("emitted_artifacts", payload.get("emitted_artifacts"), errors)
    for name, values in (("requested_artifacts", requested), ("emitted_artifacts", emitted)):
        invalid = sorted(item for item in values if item not in REQUESTED_ARTIFACTS)
        if invalid:
            errors.append(f"{name} has invalid values: {', '.join(invalid)}")
        if len(set(values)) != len(values):
            errors.append(f"{name} must not contain duplicates")

    cautions = _require_array_of_strings("interpretation_cautions", payload.get("interpretation_cautions"), errors)
    invalid_cautions = sorted(item for item in cautions if item not in INTERPRETATION_CAUTIONS)
    if invalid_cautions:
        errors.append(f"interpretation_cautions has invalid values: {', '.join(invalid_cautions)}")

    reports = _require_mapping("reports", payload.get("reports"), errors)
    if reports is not None:
        report_keys = set(reports.keys())
        unknown = sorted(report_keys - REQUESTED_ARTIFACTS)
        if unknown:
            errors.append(f"reports has unknown keys: {', '.join(unknown)}")
        missing_reports = sorted(set(emitted) - report_keys)
        if missing_reports:
            errors.append(f"reports missing emitted artifacts: {', '.join(missing_reports)}")

        basin_report = reports.get("basin_assignment_seed_report")
        if basin_report is not None:
            basin_mapping = _require_mapping("reports.basin_assignment_seed_report", basin_report, errors)
            if basin_mapping is not None:
                _require_string_int_map(
                    "reports.basin_assignment_seed_report.basin_label_by_name",
                    basin_mapping.get("basin_label_by_name"),
                    errors,
                )
                _require_string_int_map(
                    "reports.basin_assignment_seed_report.basin_pixel_counts",
                    basin_mapping.get("basin_pixel_counts"),
                    errors,
                )
                nonzero_label_count = basin_mapping.get("nonzero_label_count")
                if not isinstance(nonzero_label_count, int) or nonzero_label_count < 0:
                    errors.append("reports.basin_assignment_seed_report.nonzero_label_count must be a non-negative integer")

        compatibility_report = reports.get("compatibility_hints_report")
        if compatibility_report is not None:
            compatibility = _require_mapping("reports.compatibility_hints_report", compatibility_report, errors)
            if compatibility is not None:
                corridors = compatibility.get("declared_corridors")
                if not isinstance(corridors, list):
                    errors.append("reports.compatibility_hints_report.declared_corridors must be an array")
                else:
                    for idx, entry in enumerate(corridors):
                        item = _require_mapping(
                            f"reports.compatibility_hints_report.declared_corridors[{idx}]",
                            entry,
                            errors,
                        )
                        if item is None:
                            continue
                        for key in ("name", "from", "to", "status"):
                            if not isinstance(item.get(key), str) or not item[key].strip():
                                errors.append(
                                    f"reports.compatibility_hints_report.declared_corridors[{idx}].{key} must be a non-empty string"
                                )
                        if item.get("status") != "corridor_linked":
                            errors.append(
                                f"reports.compatibility_hints_report.declared_corridors[{idx}].status must be corridor_linked"
                            )
                _require_array_of_strings(
                    "reports.compatibility_hints_report.isolated_basins",
                    compatibility.get("isolated_basins"),
                    errors,
                )

        measure_report = reports.get("effective_measure_proxy_report")
        if measure_report is not None:
            measure = _require_mapping("reports.effective_measure_proxy_report", measure_report, errors)
            if measure is not None:
                threshold = measure.get("threshold")
                if not isinstance(threshold, (int, float)) or isinstance(threshold, bool) or not (0.0 < float(threshold) <= 1.0):
                    errors.append("reports.effective_measure_proxy_report.threshold must satisfy 0 < value <= 1")
                area_pixels = measure.get("area_pixels")
                if not isinstance(area_pixels, int) or area_pixels < 0:
                    errors.append("reports.effective_measure_proxy_report.area_pixels must be a non-negative integer")
                area_fraction = measure.get("area_fraction")
                if not isinstance(area_fraction, (int, float)) or isinstance(area_fraction, bool) or not (0.0 <= float(area_fraction) <= 1.0):
                    errors.append("reports.effective_measure_proxy_report.area_fraction must satisfy 0 <= value <= 1")
                for key in ("c0_max", "c0_mean"):
                    value = measure.get(key)
                    if not isinstance(value, (int, float)) or isinstance(value, bool):
                        errors.append(f"reports.effective_measure_proxy_report.{key} must be numeric")

        geometry_report = reports.get("geometry_summary_report")
        if geometry_report is not None:
            geometry = _require_mapping("reports.geometry_summary_report", geometry_report, errors)
            if geometry is not None:
                _require_string_int_map(
                    "reports.geometry_summary_report.primitive_type_counts",
                    geometry.get("primitive_type_counts"),
                    errors,
                )
                _require_string_int_map(
                    "reports.geometry_summary_report.primitive_pixel_counts",
                    geometry.get("primitive_pixel_counts"),
                    errors,
                )
                for key in ("composition_mode", "distance_mode"):
                    if not isinstance(geometry.get(key), str) or not geometry[key].strip():
                        errors.append(f"reports.geometry_summary_report.{key} must be a non-empty string")
                _require_array_of_strings(
                    "reports.geometry_summary_report.ridge_asymmetry_primitive_names",
                    geometry.get("ridge_asymmetry_primitive_names"),
                    errors,
                )

        descriptor_report = reports.get("rich_region_descriptor_report")
        if descriptor_report is not None:
            descriptor = _require_mapping("reports.rich_region_descriptor_report", descriptor_report, errors)
            if descriptor is not None:
                for key in (
                    "descriptor_ref",
                    "descriptor_bundle_id",
                    "descriptor_status",
                    "authorability_outcome",
                    "lowering_status",
                ):
                    if not isinstance(descriptor.get(key), str) or not descriptor[key].strip():
                        errors.append(f"reports.rich_region_descriptor_report.{key} must be a non-empty string")
                if not isinstance(descriptor.get("source_authority"), bool):
                    errors.append("reports.rich_region_descriptor_report.source_authority must be boolean")
                for key in (
                    "basin_descriptor_count",
                    "region_role_count",
                    "transport_corridor_descriptor_count",
                    "compatibility_descriptor_count",
                ):
                    value = descriptor.get(key)
                    if not isinstance(value, int) or value < 0:
                        errors.append(f"reports.rich_region_descriptor_report.{key} must be a non-negative integer")
                for key in ("descriptor_ids", "expected_diagnostics", "non_claims"):
                    _require_array_of_strings(
                        f"reports.rich_region_descriptor_report.{key}",
                        descriptor.get(key),
                        errors,
                    )
                proxies = descriptor.get("descriptor_region_proxies")
                if not isinstance(proxies, list):
                    errors.append("reports.rich_region_descriptor_report.descriptor_region_proxies must be an array")
                else:
                    for idx, proxy_value in enumerate(proxies):
                        proxy = _require_mapping(
                            f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}]",
                            proxy_value,
                            errors,
                        )
                        if proxy is None:
                            continue
                        for key in (
                            "descriptor_id",
                            "descriptor_kind",
                            "landscape_primitive_ref",
                            "landscape_primitive_type",
                            "role",
                            "proxy_status",
                        ):
                            if not isinstance(proxy.get(key), str) or not proxy[key].strip():
                                errors.append(
                                    f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}].{key} must be a non-empty string"
                                )
                        support_pixels = proxy.get("support_pixels")
                        if not isinstance(support_pixels, int) or support_pixels < 0:
                            errors.append(
                                f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}].support_pixels must be a non-negative integer"
                            )
                        support_fraction = proxy.get("support_fraction")
                        if not isinstance(support_fraction, (int, float)) or isinstance(support_fraction, bool) or not (0.0 <= float(support_fraction) <= 1.0):
                            errors.append(
                                f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}].support_fraction must satisfy 0 <= value <= 1"
                            )
                        _require_array_of_strings(
                            f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}].expected_diagnostics",
                            proxy.get("expected_diagnostics"),
                            errors,
                        )
                        _require_array_of_strings(
                            f"reports.rich_region_descriptor_report.descriptor_region_proxies[{idx}].non_claims",
                            proxy.get("non_claims"),
                            errors,
                        )

    required_emitted = payload.get("required_diagnostic_channels_emitted")
    if not isinstance(required_emitted, bool):
        errors.append("required_diagnostic_channels_emitted must be boolean")
    elif bool(required_emitted) != (sorted(requested) == sorted(emitted)):
        errors.append(
            "required_diagnostic_channels_emitted must match requested_artifacts vs emitted_artifacts equality"
        )

    if payload.get("translation_mode") == "direct_translation" and payload.get("semantic_authority") == "explicit_enrichment":
        errors.append(
            "translation_mode=direct_translation is incompatible with semantic_authority=explicit_enrichment"
        )
    if payload.get("translation_mode") == "explicit_enrichment":
        if payload.get("semantic_authority") != "explicit_enrichment":
            errors.append(
                "translation_mode=explicit_enrichment requires semantic_authority=explicit_enrichment"
            )
        if "explicit_enrichment_not_direct_source" not in cautions:
            errors.append(
                "translation_mode=explicit_enrichment requires interpretation_cautions to include explicit_enrichment_not_direct_source"
            )

    return errors
