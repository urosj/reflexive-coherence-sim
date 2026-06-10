from __future__ import annotations

from typing import Any


SCHEMA_ID = "p28_flux_curvature_experience_report_v1"
SCHEMA_VERSION = "1.0.0"
PAPER_ID = "paper_28"

CLAIM_CEILING = "diagnostic"
REPORT_STATUSES = {
    "diagnostic_complete",
    "diagnostic_partial",
    "blocked_missing_flux",
    "blocked_missing_masks",
    "blocked_validation_error",
}
LAYER_STATUSES = {"emitted", "unavailable", "exploratory"}
FLUX_SOURCES = {"stored", "reconstructed_operator", "unavailable"}
HESSIAN_STABILITY_STATUSES = {"not_run", "pass", "exploratory", "failed", "unavailable"}
MASK_SOURCES = {
    "explicit_mask",
    "landscape_primitive_reconstruction",
    "source_field_threshold_regions",
    "whole_field",
}
MASK_COMPARABILITY_CLASSES = {
    "explicit_same_class",
    "reconstructed_same_method",
    "mixed_exploratory",
    "whole_field_only",
}
REGION_CLASSES = {
    "whole_field",
    "carrier_support",
    "nucleus_identity_anchor",
    "membrane_boundary",
    "cytoplasm_support",
    "valley_corridor",
    "reserve_shoulder_buffer",
    "daughter_support",
    "organelle_baffle",
    "routing_hub",
}
RESOLUTION_LABELS = {"well_resolved", "marginal", "under_resolved", "whole_field"}
RESOLUTION_CLAIM_CEILINGS = {
    "broad_region_diagnostic",
    "component_exploratory",
    "resolution_limited",
    "whole_field_only",
}
EVIDENCE_LABELS = {
    "measured_outcome",
    "recorded_design_intent",
    "inferred_mechanism",
    "unsupported_speculation",
}
BLOCKED_CLAIMS = {
    "subjective_experience",
    "agency",
    "semantic_transfer",
    "formal_collapse",
    "formal_spark",
    "pygrc_equivalent_event_semantics",
    "fine_component_mechanism_without_resolution",
    "region_specific_signal_without_null_mask",
    "hessian_principal_curvature_from_l1d",
    "basin_ridge_saddle_classes_from_l1d",
    "global_true_l1_from_selected_region_l1r",
    "persistent_experience_from_l1r_direction_only",
    "general_l3a_from_targeted_l3a",
    "l3b_reinforcement_erosion_no_change_from_l3a",
    "semantic_L2_basin_ridge_saddle_classes",
    "global_L2_from_selected_tensor_regions",
    "experience_or_agency_from_L2_tensor_refinement",
    "spark_or_collapse_from_L2_tensor_refinement",
    "post_g_postblend_L2_promotion",
    "global_L4_from_selected_region_L4rb",
    "final_induced_metric_alignment_from_raw_rb_term",
    "post_g_postblend_alignment_from_L4rb",
    "experience_or_agency_from_L4rb",
    "leakage_detection_from_l0_or_l1d",
    "transit_proof_from_l0_or_l1d",
}
LAYER_KEYS = {
    "L0_flux_gradient": "L0",
    "L1d_structure_tensor_direction_proxy": "L1d",
    "L1r_true_hessian_direction_geometry_qualified_region": "L1r",
    "L2t_readback_tensor_shape_selected_region": "L2t",
    "L3a_targeted_update_correlation_cell4_E1": "L3a",
    "L4rb_readback_term_direction_selected_region": "L4rb",
    "L1_principal_curvature": "L1",
    "L2_curvature_classes": "L2",
    "L3_curvature_update": "L3",
    "L4_induced_geometry": "L4",
}
OPTIONAL_LAYER_KEYS = {
    "L1d_structure_tensor_direction_proxy",
    "L1r_true_hessian_direction_geometry_qualified_region",
    "L2t_readback_tensor_shape_selected_region",
    "L3a_targeted_update_correlation_cell4_E1",
    "L4rb_readback_term_direction_selected_region",
}
L2T_SOURCE_FAMILIES = {"cell_3_stable_withtransit", "cell_4_stable_withtransit"}
L2T_ENVELOPES = {"E1_p21e_dt_drop_adaptive_homeostat_i3", "E2_adaptive_i3_homeostat_off"}
L2T_TENSOR_STAGE = "post_K_raw::rb_term"
L2T_ACTIVE_NULL_POLICY = "west_south_same_component_organelle_active_nulls"
L3A_SOURCE_FAMILY = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
L3A_ENVELOPE = "E1_p21e_dt_drop_adaptive_homeostat_i3"
L3A_ACCEPTED_SCALARS = {"direction_stability", "hessian_frobenius", "max_abs_eigenvalue"}
L3A_UPDATE_WINDOWS = {1, 2, 3}
L4RB_SOURCE_FAMILY = "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit"
L4RB_ENVELOPE = "E1_p21e_dt_drop_adaptive_homeostat_i3"
L4RB_TENSOR_STAGE = "post_K_raw::rb_term"
L4RB_COMPARATORS = {"rotated_flux", "spatial_roll_flux", "step_roll_flux"}


def _require_mapping(name: str, value: Any, errors: list[str]) -> dict[str, Any] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} must be an object")
        return None
    return value


def _require_array(name: str, value: Any, errors: list[str], *, min_items: int = 0) -> list[Any]:
    if not isinstance(value, list):
        errors.append(f"{name} must be an array")
        return []
    if len(value) < min_items:
        errors.append(f"{name} must contain at least {min_items} item(s)")
    return value


def _require_string(name: str, value: Any, errors: list[str]) -> str:
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{name} must be a non-empty string")
        return ""
    return value


def _require_enum(name: str, value: Any, allowed: set[str], errors: list[str]) -> str:
    if value not in allowed:
        errors.append(f"{name} has invalid value")
        return ""
    return str(value)


def _require_bool(name: str, value: Any, errors: list[str]) -> None:
    if not isinstance(value, bool):
        errors.append(f"{name} must be boolean")


def _require_int(name: str, value: Any, errors: list[str], *, minimum: int | None = None) -> int | None:
    if not isinstance(value, int) or isinstance(value, bool):
        errors.append(f"{name} must be an integer")
        return None
    if minimum is not None and value < minimum:
        errors.append(f"{name} must be >= {minimum}")
    return int(value)


def _require_number_or_null(name: str, value: Any, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{name} must be numeric or null")


def _require_fraction_or_null(name: str, value: Any, errors: list[str]) -> None:
    if value is None:
        return
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        errors.append(f"{name} must be numeric or null")
    elif not (0.0 <= float(value) <= 1.0):
        errors.append(f"{name} must satisfy 0 <= value <= 1")


def _validate_grid_shape(name: str, value: Any, errors: list[str]) -> tuple[int, int] | None:
    if not isinstance(value, list) or len(value) != 2:
        errors.append(f"{name} must be [ny, nx]")
        return None
    y = _require_int(f"{name}[0]", value[0], errors, minimum=1)
    x = _require_int(f"{name}[1]", value[1], errors, minimum=1)
    if y is None or x is None:
        return None
    return (y, x)


def _validate_source_run(value: Any, errors: list[str]) -> None:
    src = _require_mapping("source_run", value, errors)
    if src is None:
        return
    for key in ("run_id", "campaign_ref", "field_dump_ref", "telemetry_jsonl_ref", "lane_id"):
        _require_string(f"source_run.{key}", src.get(key), errors)
    _require_int("source_run.seed", src.get("seed"), errors)
    if src.get("perturbation") is not None:
        _require_number_or_null("source_run.perturbation", src.get("perturbation"), errors)
    _require_int("source_run.steps", src.get("steps"), errors, minimum=1)


def _validate_source_landscape(value: Any, errors: list[str]) -> None:
    src = _require_mapping("source_landscape", value, errors)
    if src is None:
        return
    for key in ("landscape_ref", "landscape_schema_version", "mask_policy_ref"):
        _require_string(f"source_landscape.{key}", src.get(key), errors)


def _validate_runtime_envelope(value: Any, errors: list[str]) -> tuple[int, int] | None:
    env = _require_mapping("runtime_envelope", value, errors)
    if env is None:
        return None
    for key in ("runtime_code_surface", "runtime_family"):
        _require_string(f"runtime_envelope.{key}", env.get(key), errors)
    telemetry_shape = _validate_grid_shape("runtime_envelope.telemetry_grid_shape", env.get("telemetry_grid_shape"), errors)
    _validate_grid_shape("runtime_envelope.source_grid_shape", env.get("source_grid_shape"), errors)
    _require_int("runtime_envelope.field_downsample", env.get("field_downsample"), errors, minimum=1)
    _require_int("runtime_envelope.field_interval", env.get("field_interval"), errors, minimum=1)
    return telemetry_shape


def _validate_detector_scope(value: Any, errors: list[str]) -> None:
    scope = _require_mapping("detector_scope", value, errors)
    if scope is None:
        return
    _require_string("detector_scope.detector_surface", scope.get("detector_surface"), errors)
    _require_enum(
        "detector_scope.claim_gate_status",
        scope.get("claim_gate_status"),
        {"not_applicable", "non_promoting", "blocked", "diagnostic_only"},
        errors,
    )
    _require_bool("detector_scope.non_promoting", scope.get("non_promoting"), errors)
    if scope.get("non_promoting") is not True:
        errors.append("detector_scope.non_promoting must be true for P28 reports")


def _validate_metric_layers(value: Any, errors: list[str]) -> set[str]:
    layers = _require_mapping("metric_layers", value, errors)
    emitted: set[str] = set()
    if layers is None:
        return emitted
    required_layer_keys = set(LAYER_KEYS) - OPTIONAL_LAYER_KEYS
    missing = sorted(required_layer_keys - set(layers))
    if missing:
        errors.append(f"metric_layers missing keys: {', '.join(missing)}")
        return emitted
    for key, short in LAYER_KEYS.items():
        if key not in layers and key in OPTIONAL_LAYER_KEYS:
            continue
        layer = _require_mapping(f"metric_layers.{key}", layers.get(key), errors)
        if layer is None:
            continue
        status = _require_enum(f"metric_layers.{key}.status", layer.get("status"), LAYER_STATUSES, errors)
        reason_codes = _require_array(f"metric_layers.{key}.reason_codes", layer.get("reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in reason_codes):
            errors.append(f"metric_layers.{key}.reason_codes must contain non-empty strings")
        if status == "emitted":
            emitted.add(short)
        elif not reason_codes:
            errors.append(f"metric_layers.{key}.reason_codes must explain unavailable/exploratory status")
    return emitted


def _validate_analysis_provenance(value: Any, errors: list[str]) -> set[str]:
    provenance = _require_mapping("analysis_provenance", value, errors)
    unavailable_layers: set[str] = set()
    if provenance is None:
        return unavailable_layers
    for key in (
        "analyzer_version",
        "gradient_method",
        "hessian_method",
        "C_field_key",
        "sign_calibration_ref",
        "raw_alignment_formula",
        "compatible_alignment_formula",
        "duplicate_J_step_policy",
        "boundary_condition",
        "null_mask_policy",
    ):
        _require_string(f"analysis_provenance.{key}", provenance.get(key), errors)
    hashes = _require_mapping("analysis_provenance.input_artifact_hashes", provenance.get("input_artifact_hashes"), errors)
    if hashes is not None:
        for key, value_hash in hashes.items():
            if not isinstance(key, str) or not key.strip():
                errors.append("analysis_provenance.input_artifact_hashes keys must be non-empty strings")
            if not isinstance(value_hash, str) or not value_hash.startswith("sha256:") or len(value_hash) != 71:
                errors.append(f"analysis_provenance.input_artifact_hashes[{key!r}] must be sha256:<64 hex>")
    _require_int("analysis_provenance.snapshot_cadence", provenance.get("snapshot_cadence"), errors, minimum=1)
    sampled = _require_array("analysis_provenance.sampled_step_ids", provenance.get("sampled_step_ids"), errors, min_items=1)
    if any(not isinstance(item, int) or isinstance(item, bool) or item < 0 for item in sampled):
        errors.append("analysis_provenance.sampled_step_ids must contain non-negative integers")
    stored_intersection = _require_array(
        "analysis_provenance.stored_step_intersection",
        provenance.get("stored_step_intersection"),
        errors,
        min_items=1,
    )
    if any(not isinstance(item, int) or isinstance(item, bool) or item < 0 for item in stored_intersection):
        errors.append("analysis_provenance.stored_step_intersection must contain non-negative integers")
    _require_enum(
        "analysis_provenance.hessian_stability_status",
        provenance.get("hessian_stability_status"),
        HESSIAN_STABILITY_STATUSES,
        errors,
    )
    _require_enum("analysis_provenance.flux_source", provenance.get("flux_source"), FLUX_SOURCES, errors)
    for key in ("flux_field_keys", "gradient_field_keys"):
        arr = _require_array(f"analysis_provenance.{key}", provenance.get(key), errors)
        if any(not isinstance(item, str) or not item.strip() for item in arr):
            errors.append(f"analysis_provenance.{key} must contain non-empty strings")
    if provenance.get("compatible_alignment_sign") not in {-1, 1}:
        errors.append("analysis_provenance.compatible_alignment_sign must be -1 or 1")
    for key in ("curvature_thresholds", "thresholds"):
        _require_mapping(f"analysis_provenance.{key}", provenance.get(key), errors)
    unavailable = _require_array("analysis_provenance.unavailable_layers", provenance.get("unavailable_layers"), errors)
    for item in unavailable:
        if item not in {"L0", "L1d", "L1r", "L2t", "L3a", "L4rb", "L1", "L2", "L3", "L4"}:
            errors.append("analysis_provenance.unavailable_layers has invalid value")
        else:
            unavailable_layers.add(str(item))
    eps = provenance.get("eps")
    if not isinstance(eps, (int, float)) or isinstance(eps, bool) or float(eps) <= 0.0:
        errors.append("analysis_provenance.eps must be > 0")
    return unavailable_layers


def _validate_region(value: Any, idx: int, errors: list[str], *, telemetry_shape: tuple[int, int] | None, emitted_layers: set[str]) -> None:
    name = f"regions[{idx}]"
    region = _require_mapping(name, value, errors)
    if region is None:
        return
    _require_string(f"{name}.region_id", region.get("region_id"), errors)
    _require_enum(f"{name}.region_class", region.get("region_class"), REGION_CLASSES, errors)
    refs = _require_array(f"{name}.source_primitive_refs", region.get("source_primitive_refs"), errors)
    if any(not isinstance(item, str) or not item.strip() for item in refs):
        errors.append(f"{name}.source_primitive_refs must contain non-empty strings")
    _require_enum(f"{name}.mask_source", region.get("mask_source"), MASK_SOURCES, errors)
    _require_string(f"{name}.mask_projection_method", region.get("mask_projection_method"), errors)
    comparability = _require_enum(
        f"{name}.mask_comparability_class",
        region.get("mask_comparability_class"),
        MASK_COMPARABILITY_CLASSES,
        errors,
    )
    shape = _validate_grid_shape(f"{name}.telemetry_grid_shape", region.get("telemetry_grid_shape"), errors)
    if telemetry_shape is not None and shape is not None and shape != telemetry_shape:
        errors.append(f"{name}.telemetry_grid_shape must match runtime_envelope.telemetry_grid_shape")
    area = region.get("mask_area_pixels")
    if not isinstance(area, (int, float)) or isinstance(area, bool) or float(area) < 0:
        errors.append(f"{name}.mask_area_pixels must be >= 0")
    width = region.get("min_component_width_pixels")
    if width is not None and (not isinstance(width, (int, float)) or isinstance(width, bool) or float(width) < 0):
        errors.append(f"{name}.min_component_width_pixels must be >= 0 or null")
    resolution_label = _require_enum(f"{name}.resolution_label", region.get("resolution_label"), RESOLUTION_LABELS, errors)
    claim_ceiling = _require_enum(
        f"{name}.resolution_claim_ceiling",
        region.get("resolution_claim_ceiling"),
        RESOLUTION_CLAIM_CEILINGS,
        errors,
    )
    if comparability == "whole_field_only" and claim_ceiling != "whole_field_only":
        errors.append(f"{name}.whole_field_only masks require resolution_claim_ceiling=whole_field_only")
    if resolution_label == "under_resolved" and claim_ceiling != "resolution_limited":
        errors.append(f"{name}.under_resolved regions require resolution_claim_ceiling=resolution_limited")

    for key in (
        "alignment_mean",
        "alignment_std",
        "use_integral",
        "occupancy_integral",
        "principal_curvature_alignment_mean",
        "l1d_tensor_direction_alignment_mean",
        "l1d_adjacent_scale_stability_mean",
        "l1d_long_scale_stability_mean",
        "l1d_anisotropy_confidence_mean",
        "l1d_real_null_delta",
        "curvature_update_correlation",
        "induced_geometry_alignment_mean",
    ):
        _require_number_or_null(f"{name}.{key}", region.get(key), errors)
    _require_fraction_or_null(f"{name}.l1d_adjacent_scale_stability_mean", region.get("l1d_adjacent_scale_stability_mean"), errors)
    _require_fraction_or_null(f"{name}.l1d_long_scale_stability_mean", region.get("l1d_long_scale_stability_mean"), errors)
    _require_fraction_or_null(f"{name}.l1d_anisotropy_confidence_mean", region.get("l1d_anisotropy_confidence_mean"), errors)
    if region.get("l1d_added_value_over_l0") is not None:
        _require_bool(f"{name}.l1d_added_value_over_l0", region.get("l1d_added_value_over_l0"), errors)
    l1d_status = region.get("l1d_emission_status")
    if l1d_status is not None:
        _require_enum(f"{name}.l1d_emission_status", l1d_status, {"emitted", "unavailable"}, errors)
    if "l1d_reason_codes" in region:
        codes = _require_array(f"{name}.l1d_reason_codes", region.get("l1d_reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in codes):
            errors.append(f"{name}.l1d_reason_codes must contain non-empty strings")
    l1r_status = region.get("l1r_emission_status")
    if l1r_status is not None:
        _require_enum(f"{name}.l1r_emission_status", l1r_status, {"emitted", "unavailable", "exploratory"}, errors)
    if "l1r_reason_codes" in region:
        codes = _require_array(f"{name}.l1r_reason_codes", region.get("l1r_reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in codes):
            errors.append(f"{name}.l1r_reason_codes must contain non-empty strings")
    for key in (
        "l1r_geometry_qualification_ref",
        "l1r_active_null_replication_ref",
        "l1r_target_region_id",
        "l1r_source_stratum",
        "l1r_envelope",
    ):
        if key in region and region.get(key) is not None:
            _require_string(f"{name}.{key}", region.get(key), errors)
    for key in (
        "l1r_real_flux_hessian_alignment",
        "l1r_active_null_flux_hessian_alignment",
        "l1r_flux_hessian_delta",
    ):
        if key in region:
            _require_number_or_null(f"{name}.{key}", region.get(key), errors)
    if "l1r_strict_margin_wins" in region and region.get("l1r_strict_margin_wins") is not None:
        wins = _require_mapping(f"{name}.l1r_strict_margin_wins", region.get("l1r_strict_margin_wins"), errors)
        if wins is not None:
            for margin in ("0.05", "0.10", "0.15", "0.20"):
                _require_fraction_or_null(f"{name}.l1r_strict_margin_wins[{margin}]", wins.get(margin), errors)
    if "l1r_claim_scope" in region and region.get("l1r_claim_scope") not in {None, "selected_region_direction_only"}:
        errors.append(f"{name}.l1r_claim_scope has invalid value")
    l2t_status = region.get("l2t_emission_status")
    if l2t_status is not None:
        _require_enum(f"{name}.l2t_emission_status", l2t_status, {"emitted", "unavailable", "exploratory"}, errors)
    if "l2t_reason_codes" in region:
        codes = _require_array(f"{name}.l2t_reason_codes", region.get("l2t_reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in codes):
            errors.append(f"{name}.l2t_reason_codes must contain non-empty strings")
    for key in (
        "l2t_step44_ref",
        "l2t_target_source_family",
        "l2t_target_envelope",
        "l2t_target_region_id",
        "l2t_tensor_stage",
        "l2t_active_null_policy",
    ):
        if key in region and region.get(key) is not None:
            _require_string(f"{name}.{key}", region.get(key), errors)
    for key in (
        "l2t_real_anisotropy_mean",
        "l2t_active_null_anisotropy_mean",
        "l2t_anisotropy_delta",
        "l2t_real_nonflat_fraction",
        "l2t_active_null_nonflat_fraction",
        "l2t_nonflat_fraction_delta",
        "l2t_real_strength_mean",
        "l2t_active_null_strength_mean",
        "l2t_strength_delta",
        "l2t_real_indefinite_fraction",
        "l2t_active_null_indefinite_fraction",
        "l2t_indefinite_fraction_delta",
    ):
        if key in region:
            _require_number_or_null(f"{name}.{key}", region.get(key), errors)
    for key in ("l2t_seed_region_count", "l2t_seed_region_pass_count"):
        if key in region and region.get(key) is not None:
            _require_int(f"{name}.{key}", region.get(key), errors, minimum=0)
    if "l2t_claim_scope" in region and region.get("l2t_claim_scope") not in {None, "selected_region_tensor_shape_only"}:
        errors.append(f"{name}.l2t_claim_scope has invalid value")
    l3a_status = region.get("l3a_emission_status")
    if l3a_status is not None:
        _require_enum(f"{name}.l3a_emission_status", l3a_status, {"emitted", "unavailable", "exploratory"}, errors)
    if "l3a_reason_codes" in region:
        codes = _require_array(f"{name}.l3a_reason_codes", region.get("l3a_reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in codes):
            errors.append(f"{name}.l3a_reason_codes must contain non-empty strings")
    for key in (
        "l3a_step34_confirmation_ref",
        "l3a_target_source_family",
        "l3a_target_envelope",
        "l3a_target_region_id",
    ):
        if key in region and region.get(key) is not None:
            _require_string(f"{name}.{key}", region.get(key), errors)
    for key in ("l3a_mean_corr_delta", "l3a_real_corr_mean", "l3a_active_null_corr_mean"):
        if key in region:
            _require_number_or_null(f"{name}.{key}", region.get(key), errors)
    for key in ("l3a_correlation_count", "l3a_correlation_win_count"):
        if key in region and region.get(key) is not None:
            _require_int(f"{name}.{key}", region.get(key), errors, minimum=0)
    if "l3a_accepted_scalars" in region and region.get("l3a_accepted_scalars") is not None:
        scalars = _require_array(f"{name}.l3a_accepted_scalars", region.get("l3a_accepted_scalars"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in scalars):
            errors.append(f"{name}.l3a_accepted_scalars must contain non-empty strings")
    if "l3a_update_windows" in region and region.get("l3a_update_windows") is not None:
        windows = _require_array(f"{name}.l3a_update_windows", region.get("l3a_update_windows"), errors)
        if any(not isinstance(item, int) or isinstance(item, bool) or item < 1 for item in windows):
            errors.append(f"{name}.l3a_update_windows must contain positive integers")
    if "l3a_claim_scope" in region and region.get("l3a_claim_scope") not in {None, "targeted_update_correlation_cell4_E1_only"}:
        errors.append(f"{name}.l3a_claim_scope has invalid value")
    l4rb_status = region.get("l4rb_emission_status")
    if l4rb_status is not None:
        _require_enum(f"{name}.l4rb_emission_status", l4rb_status, {"emitted", "unavailable", "exploratory"}, errors)
    if "l4rb_reason_codes" in region:
        codes = _require_array(f"{name}.l4rb_reason_codes", region.get("l4rb_reason_codes"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in codes):
            errors.append(f"{name}.l4rb_reason_codes must contain non-empty strings")
    for key in (
        "l4rb_step40_rerun_ref",
        "l4rb_step41_policy_ref",
        "l4rb_target_source_family",
        "l4rb_target_envelope",
        "l4rb_target_region_id",
        "l4rb_tensor_stage",
    ):
        if key in region and region.get(key) is not None:
            _require_string(f"{name}.{key}", region.get(key), errors)
    for key in (
        "l4rb_real_alignment_mean",
        "l4rb_max_null_alignment_mean",
        "l4rb_real_minus_max_null_delta",
        "l4rb_delta_floor",
    ):
        if key in region:
            _require_number_or_null(f"{name}.{key}", region.get(key), errors)
    for key in ("l4rb_seed_count", "l4rb_seed_pass_count"):
        if key in region and region.get(key) is not None:
            _require_int(f"{name}.{key}", region.get(key), errors, minimum=0)
    if "l4rb_comparators" in region and region.get("l4rb_comparators") is not None:
        comparators = _require_array(f"{name}.l4rb_comparators", region.get("l4rb_comparators"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in comparators):
            errors.append(f"{name}.l4rb_comparators must contain non-empty strings")
    if "l4rb_claim_scope" in region and region.get("l4rb_claim_scope") not in {None, "selected_region_readback_term_direction_only"}:
        errors.append(f"{name}.l4rb_claim_scope has invalid value")
    _require_fraction_or_null(f"{name}.tension_fraction", region.get("tension_fraction"), errors)
    _require_fraction_or_null(f"{name}.persistence_fraction", region.get("persistence_fraction"), errors)
    for key in ("curvature_class_use", "hessian_shape_class_use", "interpreted_geometry_class_use"):
        _require_mapping(f"{name}.{key}", region.get(key), errors)
    sampled_steps = _require_array(f"{name}.sampled_steps", region.get("sampled_steps"), errors, min_items=1)
    if any(not isinstance(item, int) or isinstance(item, bool) or item < 0 for item in sampled_steps):
        errors.append(f"{name}.sampled_steps must contain non-negative integers")

    nulls = _require_array(f"{name}.null_mask_results", region.get("null_mask_results"), errors, min_items=1)
    for null_idx, null in enumerate(nulls):
        _validate_null_mask_result(null, f"{name}.null_mask_results[{null_idx}]", errors)

    interpretation = _require_mapping(f"{name}.interpretation", region.get("interpretation"), errors)
    if interpretation is not None:
        _require_enum(f"{name}.interpretation.evidence_label", interpretation.get("evidence_label"), EVIDENCE_LABELS, errors)
        _require_string(f"{name}.interpretation.summary", interpretation.get("summary"), errors)
        blocked = _require_array(f"{name}.interpretation.blocked_claims", interpretation.get("blocked_claims"), errors)
        if any(not isinstance(item, str) or not item.strip() for item in blocked):
            errors.append(f"{name}.interpretation.blocked_claims must contain non-empty strings")

    if "L0" in emitted_layers:
        for key in ("alignment_mean", "alignment_std", "tension_fraction", "persistence_fraction", "use_integral", "occupancy_integral"):
            if region.get(key) is None:
                errors.append(f"{name}.{key} must be numeric when L0 is emitted")
    if "L1" not in emitted_layers and region.get("principal_curvature_alignment_mean") is not None:
        errors.append(f"{name}.principal_curvature_alignment_mean must be null when L1 is not emitted")
    if "L1d" in emitted_layers:
        if l1d_status is None:
            errors.append(f"{name}.l1d_emission_status is required when L1d is emitted")
        if l1d_status == "emitted":
            for key in (
                "l1d_tensor_direction_alignment_mean",
                "l1d_adjacent_scale_stability_mean",
                "l1d_anisotropy_confidence_mean",
                "l1d_added_value_over_l0",
            ):
                if region.get(key) is None:
                    errors.append(f"{name}.{key} must be set when region L1d is emitted")
        if l1d_status == "unavailable" and not region.get("l1d_reason_codes"):
            errors.append(f"{name}.l1d_reason_codes must explain unavailable L1d status")
    elif region.get("l1d_tensor_direction_alignment_mean") is not None:
        errors.append(f"{name}.l1d_tensor_direction_alignment_mean must be null when L1d is not emitted")
    if "L1r" in emitted_layers:
        if l1r_status is None:
            errors.append(f"{name}.l1r_emission_status is required when L1r is emitted")
        if l1r_status == "emitted":
            for key in (
                "l1r_geometry_qualification_ref",
                "l1r_active_null_replication_ref",
                "l1r_target_region_id",
                "l1r_source_stratum",
                "l1r_envelope",
                "l1r_real_flux_hessian_alignment",
                "l1r_active_null_flux_hessian_alignment",
                "l1r_flux_hessian_delta",
                "l1r_strict_margin_wins",
                "l1r_claim_scope",
            ):
                if region.get(key) is None:
                    errors.append(f"{name}.{key} must be set when region L1r is emitted")
            if region.get("l1r_claim_scope") != "selected_region_direction_only":
                errors.append(f"{name}.l1r_claim_scope must be selected_region_direction_only when L1r is emitted")
        if l1r_status in {"unavailable", "exploratory"} and not region.get("l1r_reason_codes"):
            errors.append(f"{name}.l1r_reason_codes must explain unavailable/exploratory L1r status")
    elif any(region.get(key) is not None for key in (
        "l1r_real_flux_hessian_alignment",
        "l1r_active_null_flux_hessian_alignment",
        "l1r_flux_hessian_delta",
    )):
        errors.append(f"{name}.l1r metric fields must be null when L1r is not emitted")
    if "L2t" in emitted_layers:
        if l2t_status is None:
            errors.append(f"{name}.l2t_emission_status is required when L2t is emitted")
        if l2t_status == "emitted":
            for key in (
                "l2t_step44_ref",
                "l2t_target_source_family",
                "l2t_target_envelope",
                "l2t_target_region_id",
                "l2t_tensor_stage",
                "l2t_active_null_policy",
                "l2t_seed_region_count",
                "l2t_seed_region_pass_count",
                "l2t_real_anisotropy_mean",
                "l2t_active_null_anisotropy_mean",
                "l2t_anisotropy_delta",
                "l2t_real_nonflat_fraction",
                "l2t_active_null_nonflat_fraction",
                "l2t_nonflat_fraction_delta",
                "l2t_real_strength_mean",
                "l2t_active_null_strength_mean",
                "l2t_strength_delta",
                "l2t_claim_scope",
            ):
                if region.get(key) is None:
                    errors.append(f"{name}.{key} must be set when region L2t is emitted")
            if region.get("l2t_target_source_family") not in L2T_SOURCE_FAMILIES:
                errors.append(f"{name}.l2t_target_source_family must be a Step-44 selected source family")
            if region.get("l2t_target_envelope") not in L2T_ENVELOPES:
                errors.append(f"{name}.l2t_target_envelope must be a Step-44 selected envelope")
            if region.get("l2t_tensor_stage") != L2T_TENSOR_STAGE:
                errors.append(f"{name}.l2t_tensor_stage must be {L2T_TENSOR_STAGE}")
            if region.get("l2t_active_null_policy") != L2T_ACTIVE_NULL_POLICY:
                errors.append(f"{name}.l2t_active_null_policy must be {L2T_ACTIVE_NULL_POLICY}")
            if region.get("l2t_seed_region_count") != region.get("l2t_seed_region_pass_count"):
                errors.append(f"{name}.l2t_seed_region_pass_count must equal l2t_seed_region_count when L2t is emitted")
            if region.get("l2t_claim_scope") != "selected_region_tensor_shape_only":
                errors.append(f"{name}.l2t_claim_scope must be selected_region_tensor_shape_only when L2t is emitted")
            for key in ("l2t_anisotropy_delta", "l2t_nonflat_fraction_delta", "l2t_strength_delta"):
                value = region.get(key)
                if isinstance(value, (int, float)) and not isinstance(value, bool) and float(value) <= 0.0:
                    errors.append(f"{name}.{key} must be > 0 when L2t is emitted")
        if l2t_status in {"unavailable", "exploratory"} and not region.get("l2t_reason_codes"):
            errors.append(f"{name}.l2t_reason_codes must explain unavailable/exploratory L2t status")
    elif any(region.get(key) is not None for key in (
        "l2t_anisotropy_delta",
        "l2t_nonflat_fraction_delta",
        "l2t_strength_delta",
    )):
        errors.append(f"{name}.l2t metric fields must be null when L2t is not emitted")
    if "L3a" in emitted_layers:
        if l3a_status is None:
            errors.append(f"{name}.l3a_emission_status is required when L3a is emitted")
        if l3a_status == "emitted":
            for key in (
                "l3a_step34_confirmation_ref",
                "l3a_target_source_family",
                "l3a_target_envelope",
                "l3a_target_region_id",
                "l3a_accepted_scalars",
                "l3a_update_windows",
                "l3a_correlation_count",
                "l3a_correlation_win_count",
                "l3a_mean_corr_delta",
                "l3a_real_corr_mean",
                "l3a_active_null_corr_mean",
                "l3a_claim_scope",
            ):
                if region.get(key) is None:
                    errors.append(f"{name}.{key} must be set when region L3a is emitted")
            if region.get("l3a_target_source_family") != L3A_SOURCE_FAMILY:
                errors.append(f"{name}.l3a_target_source_family must be {L3A_SOURCE_FAMILY}")
            if region.get("l3a_target_envelope") != L3A_ENVELOPE:
                errors.append(f"{name}.l3a_target_envelope must be {L3A_ENVELOPE}")
            if set(region.get("l3a_accepted_scalars") or []) != L3A_ACCEPTED_SCALARS:
                errors.append(f"{name}.l3a_accepted_scalars must match the Step-34 accepted scalar set")
            if set(region.get("l3a_update_windows") or []) != L3A_UPDATE_WINDOWS:
                errors.append(f"{name}.l3a_update_windows must match the Step-34 update windows")
            if region.get("l3a_claim_scope") != "targeted_update_correlation_cell4_E1_only":
                errors.append(f"{name}.l3a_claim_scope must be targeted_update_correlation_cell4_E1_only when L3a is emitted")
        if l3a_status in {"unavailable", "exploratory"} and not region.get("l3a_reason_codes"):
            errors.append(f"{name}.l3a_reason_codes must explain unavailable/exploratory L3a status")
    elif any(region.get(key) is not None for key in (
        "l3a_mean_corr_delta",
        "l3a_real_corr_mean",
        "l3a_active_null_corr_mean",
    )):
        errors.append(f"{name}.l3a metric fields must be null when L3a is not emitted")
    if "L4rb" in emitted_layers:
        if l4rb_status is None:
            errors.append(f"{name}.l4rb_emission_status is required when L4rb is emitted")
        if l4rb_status == "emitted":
            for key in (
                "l4rb_step40_rerun_ref",
                "l4rb_step41_policy_ref",
                "l4rb_target_source_family",
                "l4rb_target_envelope",
                "l4rb_target_region_id",
                "l4rb_tensor_stage",
                "l4rb_comparators",
                "l4rb_seed_count",
                "l4rb_seed_pass_count",
                "l4rb_real_alignment_mean",
                "l4rb_max_null_alignment_mean",
                "l4rb_real_minus_max_null_delta",
                "l4rb_delta_floor",
                "l4rb_claim_scope",
            ):
                if region.get(key) is None:
                    errors.append(f"{name}.{key} must be set when region L4rb is emitted")
            if region.get("l4rb_target_source_family") != L4RB_SOURCE_FAMILY:
                errors.append(f"{name}.l4rb_target_source_family must be {L4RB_SOURCE_FAMILY}")
            if region.get("l4rb_target_envelope") != L4RB_ENVELOPE:
                errors.append(f"{name}.l4rb_target_envelope must be {L4RB_ENVELOPE}")
            if region.get("l4rb_tensor_stage") != L4RB_TENSOR_STAGE:
                errors.append(f"{name}.l4rb_tensor_stage must be {L4RB_TENSOR_STAGE}")
            if set(region.get("l4rb_comparators") or []) != L4RB_COMPARATORS:
                errors.append(f"{name}.l4rb_comparators must match the Step-41 comparator set")
            if region.get("l4rb_claim_scope") != "selected_region_readback_term_direction_only":
                errors.append(f"{name}.l4rb_claim_scope must be selected_region_readback_term_direction_only when L4rb is emitted")
            if region.get("l4rb_seed_count") != 3:
                errors.append(f"{name}.l4rb_seed_count must be 3 when L4rb is emitted")
            if region.get("l4rb_seed_pass_count") != region.get("l4rb_seed_count"):
                errors.append(f"{name}.l4rb_seed_pass_count must equal l4rb_seed_count when L4rb is emitted")
            delta = region.get("l4rb_real_minus_max_null_delta")
            if isinstance(delta, (int, float)) and not isinstance(delta, bool) and float(delta) <= 0.0:
                errors.append(f"{name}.l4rb_real_minus_max_null_delta must be > 0 when L4rb is emitted")
        if l4rb_status in {"unavailable", "exploratory"} and not region.get("l4rb_reason_codes"):
            errors.append(f"{name}.l4rb_reason_codes must explain unavailable/exploratory L4rb status")
    elif any(region.get(key) is not None for key in (
        "l4rb_real_alignment_mean",
        "l4rb_max_null_alignment_mean",
        "l4rb_real_minus_max_null_delta",
        "l4rb_delta_floor",
    )):
        errors.append(f"{name}.l4rb metric fields must be null when L4rb is not emitted")
    if "L3" not in emitted_layers and region.get("curvature_update_correlation") is not None:
        errors.append(f"{name}.curvature_update_correlation must be null when L3 is not emitted")
    if "L4" not in emitted_layers and region.get("induced_geometry_alignment_mean") is not None:
        errors.append(f"{name}.induced_geometry_alignment_mean must be null when L4 is not emitted")


def _validate_null_mask_result(value: Any, name: str, errors: list[str]) -> None:
    result = _require_mapping(name, value, errors)
    if result is None:
        return
    null_type = _require_enum(
        f"{name}.null_type",
        result.get("null_type"),
        {
            "shifted_mask_same_area",
            "rotated_mask_same_center",
            "shuffled_region_labels",
            "parent_region_subsample_same_area",
            "not_applicable",
        },
        errors,
    )
    status = _require_enum(f"{name}.status", result.get("status"), {"pass", "not_applicable", "unavailable"}, errors)
    for key in ("alignment_mean", "use_integral", "occupancy_integral"):
        _require_number_or_null(f"{name}.{key}", result.get(key), errors)
    _require_number_or_null(f"{name}.l1d_tensor_direction_alignment_mean", result.get("l1d_tensor_direction_alignment_mean"), errors)
    _require_fraction_or_null(f"{name}.tension_fraction", result.get("tension_fraction"), errors)
    _require_string(f"{name}.interpretation", result.get("interpretation"), errors)
    if status == "pass":
        for key in ("alignment_mean", "tension_fraction", "use_integral", "occupancy_integral"):
            if result.get(key) is None:
                errors.append(f"{name}.{key} must be numeric when null mask status=pass")
    if null_type == "not_applicable" and status != "not_applicable":
        errors.append(f"{name}.not_applicable null_type requires status=not_applicable")


def validate_p28_flux_curvature_experience_report(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    required_top = {
        "schema_id",
        "schema_version",
        "paper_id",
        "report_id",
        "generated_at_utc",
        "source_run",
        "source_landscape",
        "runtime_envelope",
        "detector_scope",
        "metric_layers",
        "analysis_provenance",
        "regions",
        "claim_ceiling",
        "blocked_claims",
        "report_status",
    }
    missing = sorted(required_top - payload.keys())
    if missing:
        errors.append(f"missing top-level keys: {', '.join(missing)}")
        return errors

    if payload.get("schema_id") != SCHEMA_ID:
        errors.append(f"schema_id must be {SCHEMA_ID}")
    if payload.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION}")
    if payload.get("paper_id") != PAPER_ID:
        errors.append(f"paper_id must be {PAPER_ID}")
    _require_string("report_id", payload.get("report_id"), errors)
    _require_string("generated_at_utc", payload.get("generated_at_utc"), errors)
    if payload.get("claim_ceiling") != CLAIM_CEILING:
        errors.append("claim_ceiling must be diagnostic")
    _require_enum("report_status", payload.get("report_status"), REPORT_STATUSES, errors)

    _validate_source_run(payload.get("source_run"), errors)
    _validate_source_landscape(payload.get("source_landscape"), errors)
    telemetry_shape = _validate_runtime_envelope(payload.get("runtime_envelope"), errors)
    _validate_detector_scope(payload.get("detector_scope"), errors)
    emitted_layers = _validate_metric_layers(payload.get("metric_layers"), errors)
    unavailable_layers = _validate_analysis_provenance(payload.get("analysis_provenance"), errors)

    blocked_claims = _require_array("blocked_claims", payload.get("blocked_claims"), errors, min_items=1)
    for claim in blocked_claims:
        if claim not in BLOCKED_CLAIMS:
            errors.append("blocked_claims has invalid value")
    for mandatory in ("subjective_experience", "agency", "semantic_transfer", "formal_collapse", "formal_spark"):
        if mandatory not in blocked_claims:
            errors.append(f"blocked_claims must include {mandatory}")

    for layer_key, short in LAYER_KEYS.items():
        if layer_key not in payload.get("metric_layers", {}) and layer_key in OPTIONAL_LAYER_KEYS:
            continue
        layer = payload.get("metric_layers", {}).get(layer_key, {})
        status = layer.get("status") if isinstance(layer, dict) else None
        if status == "emitted" and short in unavailable_layers:
            errors.append(f"{short} cannot be both emitted and unavailable")
        if status == "unavailable" and short not in unavailable_layers:
            errors.append(f"{short} unavailable status must be listed in analysis_provenance.unavailable_layers")

    regions = _require_array("regions", payload.get("regions"), errors, min_items=1)
    for idx, region in enumerate(regions):
        _validate_region(region, idx, errors, telemetry_shape=telemetry_shape, emitted_layers=emitted_layers)

    if "L0" not in emitted_layers and payload.get("report_status") == "diagnostic_complete":
        errors.append("diagnostic_complete requires L0 emitted")
    return errors
