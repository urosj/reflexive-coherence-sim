from __future__ import annotations

from typing import Any


SCHEMA_ID = "p30_coherence_ecology_report_v1"
SCHEMA_VERSION = "1.0.0"
PAPER_ID = "paper_30"

STATUS_VALUES = {"emitted", "unavailable", "blocked", "failed", "diagnostic_only"}
CLAIM_CEILINGS = {"diagnostic_coherence_ecology_only", "design_protocol_only", "unavailable"}
REPORT_STATUSES = {
    "contract_defined_not_executed",
    "diagnostic_partial",
    "diagnostic_complete",
    "blocked_missing_artifacts",
    "blocked_validation_error",
}
D_KEYS = ("D0", "D1", "D2", "D3", "D4", "D5", "D6", "D7")
D_SECTION_BY_KEY = {
    "D0": "D0_whole_field_C_accounting",
    "D1": "D1_regional_retention",
    "D2": "D2_support_migration",
    "D3": "D3_basin_bottom_concentration",
    "D4": "D4_null_comparability",
    "D5": "D5_landscape_survivability",
    "D6": "D6_envelope_sensitivity",
    "D7": "D7_design_rule_inputs",
}
LANE_CLASSES = {
    "viable_target_lane",
    "spill_or_background_lane_competition",
    "suppression_or_contrast_reversal",
    "target_depletion",
    "basin_bottom_concentration",
    "weak_positive_or_transition",
    "pocket_candidate_requires_separate_tracking",
    "unavailable",
}
STABILITY_CLASSES = {
    "stable_candidate_core",
    "transition_candidate",
    "suppression_candidate",
    "pocket_candidate_requires_separate_tracking",
    "incomparable_candidate",
    "unavailable",
}
SUPPORT_REGIMES = {
    "retained_scaffold_support",
    "basin_bottom_concentration",
    "evaporated_or_depleted_scaffold",
    "migrated_support",
    "diffuse_background",
    "foreground_island_support",
    "matched_background_support",
    "background_dominated_support",
    "support_regime_unresolved",
}
TARGET_NULL_RELATIONS = {
    "same_support_regime",
    "different_support_regime",
    "support_regime_unresolved",
    "local_null_same_regime",
    "local_null_different_regime",
    "active_null_comparable",
    "active_null_not_comparable",
}
BLOCKED_CLAIMS = {
    "learning",
    "memory",
    "candidate_geometric_learning",
    "agency",
    "spark_or_collapse",
    "subjective_experience",
    "global_landscape_quality_ranking",
}
OPERATING_REGIME_FIELDS = {
    "per_cell_background",
    "foreground_delta",
    "local_foreground_background_ratio",
    "total_background_mass",
    "foreground_added_mass",
    "mask_support_size",
    "runtime_envelope",
    "window_length",
}


def _is_mapping(value: Any) -> bool:
    return isinstance(value, dict)


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_string_array(value: Any) -> bool:
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not _is_mapping(value):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_string(name: str, value: Any, errors: list[str]) -> None:
    if not _is_non_empty_string(value):
        errors.append(f"{name} must be a non-empty string")


def _require_enum(name: str, value: Any, allowed: set[str], errors: list[str]) -> None:
    if value not in allowed:
        errors.append(f"{name} has invalid value")


def _require_string_array(name: str, value: Any, errors: list[str]) -> list[str]:
    if not _is_string_array(value):
        errors.append(f"{name} must be an array of strings")
        return []
    return list(value)


def _require_number_or_null(name: str, value: Any, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{name} must be numeric or null")


def _validate_operating_regime(report: dict[str, Any], errors: list[str]) -> None:
    op = _require_mapping("operating_regime_inputs", report.get("operating_regime_inputs"), errors)
    if op is None:
        return
    missing = sorted(OPERATING_REGIME_FIELDS - set(op))
    if missing:
        errors.append(f"operating_regime_inputs missing required fields: {missing}")
    for field in (
        "per_cell_background",
        "foreground_delta",
        "local_foreground_background_ratio",
        "total_background_mass",
        "foreground_added_mass",
    ):
        _require_number_or_null(f"operating_regime_inputs.{field}", op.get(field), errors)
    if not isinstance(op.get("mask_support_size"), int) and op.get("mask_support_size") is not None:
        errors.append("operating_regime_inputs.mask_support_size must be integer or null")
    if not isinstance(op.get("window_length"), int) or isinstance(op.get("window_length"), bool):
        errors.append("operating_regime_inputs.window_length must be an integer")
    _require_string("operating_regime_inputs.runtime_envelope", op.get("runtime_envelope"), errors)


def _validate_d_status(name: str, value: Any, errors: list[str]) -> None:
    status = _require_mapping(f"diagnostic_ladder_status.{name}", value, errors)
    if status is None:
        return
    _require_enum(f"diagnostic_ladder_status.{name}.status", status.get("status"), STATUS_VALUES, errors)
    evidence_refs = _require_string_array(f"diagnostic_ladder_status.{name}.evidence_refs", status.get("evidence_refs"), errors)
    reason_codes = _require_string_array(f"diagnostic_ladder_status.{name}.reason_codes", status.get("reason_codes"), errors)
    missing = _require_string_array(
        f"diagnostic_ladder_status.{name}.missing_requirements",
        status.get("missing_requirements"),
        errors,
    )
    if status.get("status") == "emitted" and not evidence_refs:
        errors.append(f"diagnostic_ladder_status.{name}.evidence_refs must be non-empty when emitted")
    if status.get("status") in {"unavailable", "blocked", "failed"} and not reason_codes and not missing:
        errors.append(f"diagnostic_ladder_status.{name} requires reason_codes or missing_requirements when not emitted")


def _validate_d_section(section_name: str, section: Any, ladder_status: str | None, errors: list[str]) -> None:
    obj = _require_mapping(section_name, section, errors)
    if obj is None:
        return
    _require_enum(f"{section_name}.status", obj.get("status"), STATUS_VALUES, errors)
    if ladder_status is not None and obj.get("status") != ladder_status:
        errors.append(f"{section_name}.status must match diagnostic ladder status {ladder_status}")
    if not isinstance(obj.get("metrics"), dict):
        errors.append(f"{section_name}.metrics must be an object")
    evidence_refs = _require_string_array(f"{section_name}.evidence_refs", obj.get("evidence_refs"), errors)
    reason_codes = _require_string_array(f"{section_name}.reason_codes", obj.get("reason_codes"), errors)
    if obj.get("status") == "emitted" and not evidence_refs:
        errors.append(f"{section_name}.evidence_refs must be non-empty when emitted")
    if obj.get("status") in {"unavailable", "blocked", "failed"} and not reason_codes:
        errors.append(f"{section_name}.reason_codes must be non-empty when not emitted")


def validate_p30_coherence_ecology_report(report: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    for key in (
        "schema_id",
        "schema_version",
        "paper_id",
        "report_id",
        "generated_at_utc",
        "artifact_inventory_ref",
        "taxonomy_ref",
        "source_family",
        "envelope",
    ):
        _require_string(key, report.get(key), errors)

    if report.get("schema_id") != SCHEMA_ID:
        errors.append("schema_id has invalid value")
    if report.get("schema_version") != SCHEMA_VERSION:
        errors.append("schema_version has invalid value")
    if report.get("paper_id") != PAPER_ID:
        errors.append("paper_id has invalid value")
    if not isinstance(report.get("seed"), int) or isinstance(report.get("seed"), bool):
        errors.append("seed must be an integer")
    if not isinstance(report.get("resolution"), int) or isinstance(report.get("resolution"), bool):
        errors.append("resolution must be an integer")

    cadence = _require_mapping("cadence", report.get("cadence"), errors)
    if cadence is not None:
        for key in ("field_interval", "field_downsample", "window_length"):
            if not isinstance(cadence.get(key), int) or isinstance(cadence.get(key), bool) or cadence.get(key) < 1:
                errors.append(f"cadence.{key} must be an integer >= 1")

    _validate_operating_regime(report, errors)
    _require_enum("lane_class", report.get("lane_class"), LANE_CLASSES, errors)
    _require_enum("stability_search_class", report.get("stability_search_class"), STABILITY_CLASSES, errors)

    support = _require_mapping("support_regime_status", report.get("support_regime_status"), errors)
    if support is not None:
        _require_enum("support_regime_status.support_regime", support.get("support_regime"), SUPPORT_REGIMES, errors)
        _require_enum(
            "support_regime_status.target_null_relation",
            support.get("target_null_relation"),
            TARGET_NULL_RELATIONS,
            errors,
        )
        _require_string_array("support_regime_status.reason_codes", support.get("reason_codes"), errors)

    ladder = _require_mapping("diagnostic_ladder_status", report.get("diagnostic_ladder_status"), errors)
    ladder_statuses: dict[str, str] = {}
    if ladder is not None:
        for d_key in D_KEYS:
            if d_key not in ladder:
                errors.append(f"diagnostic_ladder_status.{d_key} is required")
                continue
            _validate_d_status(d_key, ladder.get(d_key), errors)
            if isinstance(ladder.get(d_key), dict):
                ladder_statuses[d_key] = ladder[d_key].get("status")

    for d_key, section_name in D_SECTION_BY_KEY.items():
        _validate_d_section(section_name, report.get(section_name), ladder_statuses.get(d_key), errors)

    _require_enum("claim_ceiling", report.get("claim_ceiling"), CLAIM_CEILINGS, errors)
    if report.get("claim_ceiling") != "diagnostic_coherence_ecology_only":
        errors.append("claim_ceiling must remain diagnostic_coherence_ecology_only for P30 reports")

    blocked_claims = set(_require_string_array("blocked_claims", report.get("blocked_claims"), errors))
    missing_blocked = sorted(BLOCKED_CLAIMS - blocked_claims)
    if missing_blocked:
        errors.append(f"blocked_claims missing mandatory claims: {missing_blocked}")

    provenance = _require_mapping("analysis_provenance", report.get("analysis_provenance"), errors)
    if provenance is not None:
        for key in ("analyzer", "analyzer_version"):
            _require_string(f"analysis_provenance.{key}", provenance.get(key), errors)
        for key in ("input_artifact_refs", "field_dump_refs", "mask_refs", "limitations"):
            _require_string_array(f"analysis_provenance.{key}", provenance.get(key), errors)

    _require_enum("report_status", report.get("report_status"), REPORT_STATUSES, errors)

    d5 = ladder_statuses.get("D5")
    if d5 == "emitted":
        if report.get("lane_class") == "unavailable":
            errors.append("lane_class must be available before D5 landscape survivability can emit")
        if report.get("stability_search_class") == "unavailable":
            errors.append("stability_search_class must be available before D5 landscape survivability can emit")
        op = report.get("operating_regime_inputs")
        if not isinstance(op, dict) or any(field not in op for field in OPERATING_REGIME_FIELDS):
            errors.append("operating_regime_inputs must be complete before D5 landscape survivability can emit")

    d4 = ladder_statuses.get("D4")
    if d4 == "emitted" and support and support.get("target_null_relation") == "support_regime_unresolved":
        errors.append("target_null_relation cannot be support_regime_unresolved when D4 is emitted")

    return errors
