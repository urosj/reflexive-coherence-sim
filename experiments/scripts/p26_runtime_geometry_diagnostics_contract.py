from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any


SCHEMA_ID = "p26_runtime_geometry_diagnostics_package_v1"
SCHEMA_VERSION = "1.0.0"
DIAGNOSTIC_PACKAGE_VERSION = "1.0.0"
COMPILED_FIELD_ADEQUACY_SCHEMA_ID = "p26_compiled_field_adequacy_report_v1"
COMPILED_FIELD_ADEQUACY_SCHEMA_VERSION = "1.0.0"
REPO_ROOT = Path(__file__).resolve().parents[2]

LANE_ROLES = {"control", "boundary", "holdout"}
SOURCE_SEMANTICS_MODES = {"compact_kernel", "kernel_plus_pde_extension"}
TRANSLATION_MODES = {
    "lossless_source_normalization",
    "direct_translation",
    "explicit_enrichment",
}
LOWERING_LANES = {"pde_native", "compatibility", "mixed"}
SEMANTIC_AUTHORITIES = {"direct_source", "explicit_enrichment", "runtime_only"}
PACKAGE_STATUSES = {"pass", "incomplete", "downgrade_required"}
DIAGNOSTIC_TYPES = {"direct_measurement", "bounded_proxy", "open_target_placeholder"}
EVIDENCE_CLASSES = {
    "direct_runtime_measurement",
    "compile_attached_proxy",
    "offline_proxy",
    "open_target_placeholder",
}
DIAGNOSTIC_STATUSES = {"available", "placeholder"}
REQUIRED_DIAGNOSTICS = {
    "effective_measure",
    "basin_compatibility",
    "curvature_soft_mode",
    "readback_flux",
    "transition_window_summary",
}
DIAGNOSTIC_PACK_VERSION_RE = re.compile(r"^p26_diag_pack_v[0-9]+$")
PLACEHOLDER_BLOCKER_TOKENS = {
    "readback_flux": "readback/flux",
    "transition_window_summary": "transition-window",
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


def _resolve_local_json_ref(ref: str) -> Path | None:
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    if candidate.exists():
        return candidate
    return None


def _candidate_local_ref_path(ref: str) -> Path | None:
    if "/" not in ref and not ref.endswith(".json"):
        return None
    candidate = Path(ref)
    if not candidate.is_absolute():
        candidate = REPO_ROOT / candidate
    return candidate


def _split_artifact_ref(ref: str) -> tuple[str, str | None]:
    base, sep, fragment = ref.partition("#")
    if not sep:
        return ref, None
    return base, fragment


def _resolve_json_pointer(payload: Any, pointer: str) -> Any:
    current = payload
    for token in pointer.split("/")[1:]:
        key = token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict):
            if key not in current:
                raise KeyError(key)
            current = current[key]
        elif isinstance(current, list):
            idx = int(key)
            current = current[idx]
        else:
            raise KeyError(key)
    return current


def _validate_nonnegative_number(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{name} must be numeric")
    elif float(value) < 0.0:
        errors.append(f"{name} must be >= 0")


def _validate_fraction(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{name} must be numeric")
    elif not (0.0 <= float(value) <= 1.0):
        errors.append(f"{name} must satisfy 0 <= value <= 1")


def _validate_artifact_ref(name: str, ref: str, errors: list[str]) -> None:
    base_ref, fragment = _split_artifact_ref(ref)
    if fragment is not None and fragment and not fragment.startswith("/"):
        errors.append(f"{name} JSON pointer fragments must start with '/'")
        return

    candidate = _candidate_local_ref_path(base_ref)
    if candidate is None:
        return
    if not candidate.exists():
        errors.append(f"{name} base artifact does not resolve to an existing file")
        return
    if fragment is None or candidate.suffix.lower() != ".json":
        return

    try:
        payload = json.loads(candidate.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"{name} base artifact could not be parsed as JSON: {exc}")
        return

    if fragment:
        try:
            _resolve_json_pointer(payload, fragment)
        except Exception:
            errors.append(f"{name} JSON pointer does not resolve within {candidate}")


def _validate_anchor_metadata(name: str, value: Any, errors: list[str]) -> None:
    anchor = _require_mapping(name, value, errors)
    if anchor is None:
        return
    for key in ("anchor_kind", "anchor_id", "realization_method"):
        if not isinstance(anchor.get(key), str) or not anchor[key].strip():
            errors.append(f"{name}.{key} must be a non-empty string")


def _validate_common_diagnostic(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    diag = _require_mapping(name, value, errors)
    if diag is None:
        return None
    if diag.get("diagnostic_type") not in DIAGNOSTIC_TYPES:
        errors.append(f"{name}.diagnostic_type has invalid value")
    if diag.get("evidence_class") not in EVIDENCE_CLASSES:
        errors.append(f"{name}.evidence_class has invalid value")
    if not isinstance(diag.get("interpretation_boundary"), str) or not diag["interpretation_boundary"].strip():
        errors.append(f"{name}.interpretation_boundary must be a non-empty string")
    if not isinstance(diag.get("artifact_ref"), str) or not diag["artifact_ref"].strip():
        errors.append(f"{name}.artifact_ref must be a non-empty string")
    else:
        _validate_artifact_ref(f"{name}.artifact_ref", diag["artifact_ref"], errors)
    for key in ("scope_linked", "comparator_linked"):
        if not isinstance(diag.get(key), bool):
            errors.append(f"{name}.{key} must be boolean")
    if diag.get("status") not in DIAGNOSTIC_STATUSES:
        errors.append(f"{name}.status has invalid value")
    _validate_anchor_metadata(f"{name}.anchor_metadata", diag.get("anchor_metadata"), errors)

    diagnostic_type = diag.get("diagnostic_type")
    evidence_class = diag.get("evidence_class")
    status = diag.get("status")
    if diagnostic_type == "open_target_placeholder":
        if evidence_class != "open_target_placeholder":
            errors.append(f"{name}.open_target_placeholder entries must use evidence_class=open_target_placeholder")
        if status != "placeholder":
            errors.append(f"{name}.open_target_placeholder entries must use status=placeholder")
    elif status != "available":
        errors.append(f"{name}.non-placeholder diagnostics must use status=available")
    return diag


def validate_p26_runtime_geometry_diagnostics_package(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "diagnostic_package_version",
        "generated_at_utc",
        "lane_id",
        "compiled_field_adequacy_report_ref",
        "compiled_field_adequacy_report_schema_id",
        "compiled_field_adequacy_report_schema_version",
        "diagnostic_pack_version",
        "provenance",
        "package_status",
        "claim_readiness_blockers",
        "diagnostics",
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
    if payload.get("diagnostic_package_version") != DIAGNOSTIC_PACKAGE_VERSION:
        errors.append(f"diagnostic_package_version must be {DIAGNOSTIC_PACKAGE_VERSION}")
    for key in ("generated_at_utc", "lane_id", "compiled_field_adequacy_report_ref", "diagnostic_pack_version"):
        if not isinstance(payload.get(key), str) or not payload[key].strip():
            errors.append(f"{key} must be a non-empty string")
    diagnostic_pack_version = payload.get("diagnostic_pack_version")
    if isinstance(diagnostic_pack_version, str) and diagnostic_pack_version.strip():
        if DIAGNOSTIC_PACK_VERSION_RE.fullmatch(diagnostic_pack_version.strip()) is None:
            errors.append("diagnostic_pack_version must match p26_diag_pack_vN")
    if payload.get("compiled_field_adequacy_report_schema_id") != COMPILED_FIELD_ADEQUACY_SCHEMA_ID:
        errors.append(
            f"compiled_field_adequacy_report_schema_id must be {COMPILED_FIELD_ADEQUACY_SCHEMA_ID}"
        )
    if payload.get("compiled_field_adequacy_report_schema_version") != COMPILED_FIELD_ADEQUACY_SCHEMA_VERSION:
        errors.append(
            f"compiled_field_adequacy_report_schema_version must be {COMPILED_FIELD_ADEQUACY_SCHEMA_VERSION}"
        )
    if payload.get("package_status") not in PACKAGE_STATUSES:
        errors.append("package_status has invalid value")
    claim_readiness_blockers = _require_array_of_strings(
        "claim_readiness_blockers",
        payload.get("claim_readiness_blockers"),
        errors,
    )

    provenance = _require_mapping("provenance", payload.get("provenance"), errors)
    if provenance is not None:
        if provenance.get("declared_lane_role") not in LANE_ROLES:
            errors.append("provenance.declared_lane_role has invalid value")
        for key in ("matched_comparator_bundle_id", "source_bundle_id"):
            if not isinstance(provenance.get(key), str) or not provenance[key].strip():
                errors.append(f"provenance.{key} must be a non-empty string")
        if provenance.get("source_semantics_mode") not in SOURCE_SEMANTICS_MODES:
            errors.append("provenance.source_semantics_mode has invalid value")
        if provenance.get("translation_mode") not in TRANSLATION_MODES:
            errors.append("provenance.translation_mode has invalid value")
        if provenance.get("lowering_lane") not in LOWERING_LANES:
            errors.append("provenance.lowering_lane has invalid value")
        if provenance.get("semantic_authority") not in SEMANTIC_AUTHORITIES:
            errors.append("provenance.semantic_authority has invalid value")

    diagnostics = _require_mapping("diagnostics", payload.get("diagnostics"), errors)
    if diagnostics is None:
        return errors
    missing_diags = sorted(REQUIRED_DIAGNOSTICS - diagnostics.keys())
    if missing_diags:
        errors.append(f"diagnostics missing keys: {', '.join(missing_diags)}")
        return errors

    effective = _validate_common_diagnostic("diagnostics.effective_measure", diagnostics.get("effective_measure"), errors)
    if effective is not None:
        summary = _require_mapping("diagnostics.effective_measure.summary", effective.get("summary"), errors)
        if summary is not None:
            threshold = summary.get("threshold")
            if not isinstance(threshold, (int, float)) or isinstance(threshold, bool):
                errors.append("diagnostics.effective_measure.summary.threshold must be numeric")
            elif not (0.0 < float(threshold) <= 1.0):
                errors.append("diagnostics.effective_measure.summary.threshold must satisfy 0 < value <= 1")
            _validate_fraction("diagnostics.effective_measure.summary.area_fraction", summary.get("area_fraction"), errors)
            _validate_nonnegative_number("diagnostics.effective_measure.summary.c0_max", summary.get("c0_max"), errors)
            _validate_nonnegative_number("diagnostics.effective_measure.summary.c0_mean", summary.get("c0_mean"), errors)
            c0_max = summary.get("c0_max")
            c0_mean = summary.get("c0_mean")
            if (
                isinstance(c0_max, (int, float))
                and not isinstance(c0_max, bool)
                and isinstance(c0_mean, (int, float))
                and not isinstance(c0_mean, bool)
                and float(c0_mean) > float(c0_max)
            ):
                errors.append("diagnostics.effective_measure.summary.c0_mean must be <= c0_max")

    basin = _validate_common_diagnostic("diagnostics.basin_compatibility", diagnostics.get("basin_compatibility"), errors)
    if basin is not None:
        summary = _require_mapping("diagnostics.basin_compatibility.summary", basin.get("summary"), errors)
        if summary is not None:
            for key in ("declared_corridors_count", "isolated_basins_count"):
                value = summary.get(key)
                if not isinstance(value, int) or value < 0:
                    errors.append(f"diagnostics.basin_compatibility.summary.{key} must be a non-negative integer")

    curvature = _validate_common_diagnostic("diagnostics.curvature_soft_mode", diagnostics.get("curvature_soft_mode"), errors)
    if curvature is not None:
        summary = _require_mapping("diagnostics.curvature_soft_mode.summary", curvature.get("summary"), errors)
        if summary is not None:
            if not isinstance(summary.get("proxy_source"), str) or not summary["proxy_source"].strip():
                errors.append("diagnostics.curvature_soft_mode.summary.proxy_source must be a non-empty string")
            _validate_nonnegative_number("diagnostics.curvature_soft_mode.summary.rms", summary.get("rms"), errors)
            hotspot_threshold = summary.get("hotspot_threshold")
            if hotspot_threshold is not None:
                _validate_nonnegative_number("diagnostics.curvature_soft_mode.summary.hotspot_threshold", hotspot_threshold, errors)
            ridge_overlap = summary.get("ridge_overlap")
            if ridge_overlap is not None:
                _validate_fraction("diagnostics.curvature_soft_mode.summary.ridge_overlap", ridge_overlap, errors)

    readback = _validate_common_diagnostic("diagnostics.readback_flux", diagnostics.get("readback_flux"), errors)
    if readback is not None:
        summary = _require_mapping("diagnostics.readback_flux.summary", readback.get("summary"), errors)
        if summary is not None:
            if not isinstance(summary.get("proxy_source"), str) or not summary["proxy_source"].strip():
                errors.append("diagnostics.readback_flux.summary.proxy_source must be a non-empty string")
            if summary.get("available") is not None and not isinstance(summary.get("available"), bool):
                errors.append("diagnostics.readback_flux.summary.available must be boolean or null")
            if summary.get("rms") is not None:
                _validate_nonnegative_number("diagnostics.readback_flux.summary.rms", summary.get("rms"), errors)
            if summary.get("placeholder_reason") is not None and (
                not isinstance(summary.get("placeholder_reason"), str) or not summary["placeholder_reason"].strip()
            ):
                errors.append("diagnostics.readback_flux.summary.placeholder_reason must be a non-empty string or null")

    transition = _validate_common_diagnostic(
        "diagnostics.transition_window_summary",
        diagnostics.get("transition_window_summary"),
        errors,
    )
    if transition is not None:
        summary = _require_mapping("diagnostics.transition_window_summary.summary", transition.get("summary"), errors)
        if summary is not None:
            if not isinstance(summary.get("measurement_source"), str) or not summary["measurement_source"].strip():
                errors.append("diagnostics.transition_window_summary.summary.measurement_source must be a non-empty string")
            if summary.get("window_count") is not None and (
                not isinstance(summary.get("window_count"), int) or summary["window_count"] < 0
            ):
                errors.append("diagnostics.transition_window_summary.summary.window_count must be a non-negative integer or null")
            if summary.get("placeholder_reason") is not None and (
                not isinstance(summary.get("placeholder_reason"), str) or not summary["placeholder_reason"].strip()
            ):
                errors.append("diagnostics.transition_window_summary.summary.placeholder_reason must be a non-empty string or null")

    rich_descriptor = diagnostics.get("rich_region_descriptor_proxies")
    if rich_descriptor is not None:
        rich = _validate_common_diagnostic(
            "diagnostics.rich_region_descriptor_proxies",
            rich_descriptor,
            errors,
        )
        if rich is not None:
            summary = _require_mapping("diagnostics.rich_region_descriptor_proxies.summary", rich.get("summary"), errors)
            if summary is not None:
                for key in ("descriptor_bundle_id", "descriptor_status", "lowering_status"):
                    if not isinstance(summary.get(key), str) or not summary[key].strip():
                        errors.append(f"diagnostics.rich_region_descriptor_proxies.summary.{key} must be a non-empty string")
                if not isinstance(summary.get("source_authority"), bool):
                    errors.append("diagnostics.rich_region_descriptor_proxies.summary.source_authority must be boolean")
                for key in ("descriptor_count", "region_proxy_count", "expected_diagnostics_count", "non_claims_count"):
                    value = summary.get(key)
                    if not isinstance(value, int) or value < 0:
                        errors.append(f"diagnostics.rich_region_descriptor_proxies.summary.{key} must be a non-negative integer")
                proxies = summary.get("region_proxies")
                if not isinstance(proxies, list):
                    errors.append("diagnostics.rich_region_descriptor_proxies.summary.region_proxies must be an array")
                else:
                    for idx, proxy_value in enumerate(proxies):
                        proxy = _require_mapping(
                            f"diagnostics.rich_region_descriptor_proxies.summary.region_proxies[{idx}]",
                            proxy_value,
                            errors,
                        )
                        if proxy is None:
                            continue
                        for key in ("descriptor_id", "descriptor_kind", "landscape_primitive_ref", "role", "proxy_status"):
                            if not isinstance(proxy.get(key), str) or not proxy[key].strip():
                                errors.append(
                                    f"diagnostics.rich_region_descriptor_proxies.summary.region_proxies[{idx}].{key} must be a non-empty string"
                                )
                        support_fraction = proxy.get("support_fraction")
                        if not isinstance(support_fraction, (int, float)) or isinstance(support_fraction, bool) or not (0.0 <= float(support_fraction) <= 1.0):
                            errors.append(
                                f"diagnostics.rich_region_descriptor_proxies.summary.region_proxies[{idx}].support_fraction must satisfy 0 <= value <= 1"
                            )
                if summary.get("source_authority") is not True:
                    blockers = " ".join(claim_readiness_blockers).lower()
                    if "descriptor" not in blockers and "source-author" not in blockers:
                        errors.append(
                            "claim_readiness_blockers must note non-authoritative descriptors when rich_region_descriptor_proxies.source_authority=false"
                        )

    if payload.get("package_status") == "pass":
        missing_scope = [
            name for name in REQUIRED_DIAGNOSTICS
            if isinstance(diagnostics.get(name), dict) and diagnostics[name].get("scope_linked") is not True
        ]
        if missing_scope:
            errors.append("package_status=pass requires all diagnostics to be scope_linked=true")

    placeholder_diags = [
        name
        for name in REQUIRED_DIAGNOSTICS
        if isinstance(diagnostics.get(name), dict) and diagnostics[name].get("status") == "placeholder"
    ]
    for diag_name in placeholder_diags:
        token = PLACEHOLDER_BLOCKER_TOKENS.get(diag_name)
        if token is not None and not any(token in blocker.lower() for blocker in claim_readiness_blockers):
            errors.append(f"claim_readiness_blockers must include a {token} blocker when {diag_name} is placeholder")
    if payload.get("package_status") == "pass" and placeholder_diags and not claim_readiness_blockers:
        errors.append("package_status=pass with placeholder diagnostics requires non-empty claim_readiness_blockers")

    compiled_ref = payload.get("compiled_field_adequacy_report_ref")
    if isinstance(compiled_ref, str) and compiled_ref.strip():
        compiled_candidate = _candidate_local_ref_path(compiled_ref)
        if compiled_candidate is not None and not compiled_candidate.exists():
            errors.append("compiled_field_adequacy_report_ref does not resolve to a readable JSON artifact")
        compiled_path = _resolve_local_json_ref(compiled_ref)
        if compiled_path is not None:
            try:
                compiled_payload = json.loads(compiled_path.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append("compiled_field_adequacy_report_ref could not be parsed as JSON: " + str(exc))
            else:
                if compiled_payload.get("schema_id") != payload.get("compiled_field_adequacy_report_schema_id"):
                    errors.append("compiled_field_adequacy_report_ref schema_id does not match compiled_field_adequacy_report_schema_id")
                if compiled_payload.get("schema_version") != payload.get("compiled_field_adequacy_report_schema_version"):
                    errors.append("compiled_field_adequacy_report_ref schema_version does not match compiled_field_adequacy_report_schema_version")
                if compiled_payload.get("diagnostic_pack_version") != payload.get("diagnostic_pack_version"):
                    errors.append("compiled_field_adequacy_report_ref diagnostic_pack_version does not match package diagnostic_pack_version")
                if compiled_payload.get("required_diagnostic_channels_emitted") is not True:
                    errors.append("compiled_field_adequacy_report_ref must have required_diagnostic_channels_emitted=true")
                reports = compiled_payload.get("reports")
                if not isinstance(reports, dict):
                    errors.append("compiled_field_adequacy_report_ref reports must be an object")
                else:
                    for key in ("effective_measure_proxy_report", "compatibility_hints_report"):
                        if key not in reports:
                            errors.append(f"compiled_field_adequacy_report_ref reports must include {key}")
                    if "rich_region_descriptor_proxies" in diagnostics and "rich_region_descriptor_report" not in reports:
                        errors.append(
                            "diagnostics.rich_region_descriptor_proxies requires compiled_field_adequacy_report_ref reports.rich_region_descriptor_report"
                        )
                if provenance is not None:
                    for src_key, prov_key in (
                        ("declared_lane_role", "declared_lane_role"),
                        ("matched_comparator_bundle_id", "matched_comparator_bundle_id"),
                        ("source_bundle_id", "source_bundle_id"),
                        ("source_semantics_mode", "source_semantics_mode"),
                        ("translation_mode", "translation_mode"),
                        ("lowering_lane", "lowering_lane"),
                        ("semantic_authority", "semantic_authority"),
                    ):
                        if compiled_payload.get(src_key) != provenance.get(prov_key):
                            errors.append(
                                f"compiled_field_adequacy_report_ref {src_key} does not match provenance.{prov_key}"
                            )

    return errors
