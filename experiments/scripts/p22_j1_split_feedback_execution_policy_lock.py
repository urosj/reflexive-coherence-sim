#!/usr/bin/env python3
"""Appendix J-E J1 split-feedback execution policy lock validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_j1_split_feedback_execution_policy_lock_summary_v1"
LOCK_POLICY_ID = "p22_j1_split_feedback_execution_policy_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S115-e062-i17-appendixje-j1-feedback-policy-lock-2026-03-23-r1"
DEFAULT_FEEDBACK_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json"
)
DEFAULT_BOUNDARY_LOCK_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_geometry_boundary_lock_v1.json"
)
DEFAULT_SPLIT_EXECUTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json"
)
DEFAULT_EVENT_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_event/p22_appendix_c_event_policy_report_only_v1.json"
)
DEFAULT_PREVIEW_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
)
DEFAULT_SEEDABLE_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_seedable_v1.json"
)
DEFAULT_INSTRUMENTATION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_instrumentation/p22_appendix_c_instrumentation_policy_split_era_validation_v1.json"
)
DEFAULT_EXPECTED_SET_PATH = (
    "experiments/policies/v22/appendix_c_event/p22_appendix_e_runtime_expected_set_v3_stable_broadening_fullmatrix.json"
)


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    pins = payload["locked_pins"]
    lines = [
        "# P22 J1 Split-Feedback Execution Policy Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Locked Pins",
        "",
        f"- feedback_policy_id: `{pins['feedback_policy_id']}`",
        f"- split_execution_policy_ids: `{', '.join(pins['required_split_execution_policy_ids'])}`",
        f"- allowed_witness_policy_ids: `{', '.join(pins['allowed_witness_policy_ids'])}`",
        f"- allowed_event_policy_ids: `{', '.join(pins['allowed_event_policy_ids'])}`",
        f"- required_preview_action_policy_ids: `{', '.join(pins['required_preview_action_policy_ids'])}`",
        f"- required_seedable_action_policy_ids: `{', '.join(pins['required_seedable_action_policy_ids'])}`",
        f"- required_instrumentation_policy_ids: `{', '.join(pins['required_instrumentation_policy_ids'])}`",
        f"- authoritative_cadence_set: `{', '.join(str(x) for x in pins['authoritative_cadence_set'])}`",
        f"- comparator_cadence_set: `{', '.join(str(x) for x in pins['comparator_cadence_set'])}`",
        f"- escalation_only_cadence_set: `{', '.join(str(x) for x in pins['escalation_only_cadence_set'])}`",
        f"- selected_feedback_mode: `{pins['selected_feedback_mode']}`",
        f"- feedback_activation_rule: `{pins['feedback_activation_rule']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--feedback-policy-path", default=DEFAULT_FEEDBACK_POLICY_PATH)
    parser.add_argument("--boundary-lock-path", default=DEFAULT_BOUNDARY_LOCK_PATH)
    parser.add_argument("--split-execution-policy-path", default=DEFAULT_SPLIT_EXECUTION_POLICY_PATH)
    parser.add_argument("--event-policy-path", default=DEFAULT_EVENT_POLICY_PATH)
    parser.add_argument("--preview-action-policy-path", default=DEFAULT_PREVIEW_ACTION_POLICY_PATH)
    parser.add_argument("--seedable-action-policy-path", default=DEFAULT_SEEDABLE_ACTION_POLICY_PATH)
    parser.add_argument("--instrumentation-policy-path", default=DEFAULT_INSTRUMENTATION_POLICY_PATH)
    parser.add_argument("--expected-set-path", default=DEFAULT_EXPECTED_SET_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    feedback_policy_path = (ROOT / args.feedback_policy_path).resolve()
    boundary_lock_path = (ROOT / args.boundary_lock_path).resolve()
    split_execution_policy_path = (ROOT / args.split_execution_policy_path).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()
    preview_action_policy_path = (ROOT / args.preview_action_policy_path).resolve()
    seedable_action_policy_path = (ROOT / args.seedable_action_policy_path).resolve()
    instrumentation_policy_path = (ROOT / args.instrumentation_policy_path).resolve()
    expected_set_path = (ROOT / args.expected_set_path).resolve()

    feedback_policy = _read_json(feedback_policy_path)
    boundary_lock = _read_json(boundary_lock_path)
    split_execution_policy = _read_json(split_execution_policy_path)
    event_policy = _read_json(event_policy_path)
    preview_action_policy = _read_json(preview_action_policy_path)
    seedable_action_policy = _read_json(seedable_action_policy_path)
    instrumentation_policy = _read_json(instrumentation_policy_path)
    expected_set = _read_json(expected_set_path)

    scope = feedback_policy.get("scope") or {}
    lineage = feedback_policy.get("lineage") or {}
    schema_validation = feedback_policy.get("policy_schema_validation") or {}
    contract = feedback_policy.get("policy_contract") or {}
    non_override = feedback_policy.get("non_override") or {}
    namespace = feedback_policy.get("namespace") or {}

    split_packet_reducer_contract = contract.get("split_packet_reducer_contract") or {}
    cadence_contract = contract.get("split_sampling_cadence_contract") or {}
    baseline_envelope_contract = contract.get("baseline_21e_envelope_contract") or {}
    baseline_packet_shape_contract = contract.get("baseline_packet_shape_contract") or {}
    i_exec_dependency_contract = contract.get("i_exec_acceptance_dependency_contract") or {}
    execution_tranche = contract.get("execution_tranche") or {}
    prerequisite_contract = contract.get("feedback_prerequisite_contract") or {}
    activation_latency_contract = contract.get("feedback_activation_latency_contract") or {}
    persistence_contract = contract.get("feedback_state_persistence_contract") or {}
    feedback_mode_contract = contract.get("feedback_mode_contract") or {}
    termination_contract = contract.get("feedback_termination_contract") or {}
    mask_contract = contract.get("feedback_mask_construction_contract") or {}
    coefficient_map_contract = contract.get("feedback_coefficient_map_contract") or {}
    core_coupling_contract = contract.get("feedback_core_coupling_contract") or {}
    divergence_threshold_contract = contract.get("divergence_threshold_contract") or {}
    fail_closed_disable_contract = contract.get("feedback_fail_closed_disable_contract") or {}
    post_feedback_observer_contract = contract.get("post_feedback_observer_contract") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    zero_leakage = contract.get("zero_leakage_contract") or {}
    determinism_scope = contract.get("determinism_scope_contract") or {}
    boundedness_contract = contract.get("boundedness_contract") or {}

    allowed_witness_policy_ids = [str(x) for x in (lineage.get("allowed_witness_policy_ids") or [])]
    allowed_event_policy_ids = [str(x) for x in (lineage.get("allowed_event_policy_ids") or [])]
    required_preview_action_policy_ids = [
        str(x) for x in (lineage.get("required_preview_action_policy_ids") or [])
    ]
    required_seedable_action_policy_ids = [
        str(x) for x in (lineage.get("required_seedable_action_policy_ids") or [])
    ]
    required_instrumentation_policy_ids = [
        str(x) for x in (lineage.get("required_instrumentation_policy_ids") or [])
    ]
    required_split_execution_policy_ids = [
        str(x) for x in (lineage.get("required_split_execution_policy_ids") or [])
    ]
    expected_positive_ids = [str(x) for x in (expected_set.get("expected_runtime_positive_packet_ids") or [])]

    expected_required_keys = ["scope", "lineage", "policy_contract", "non_override", "namespace"]
    expected_required_contract_keys = [
        "split_packet_reducer_contract",
        "split_sampling_cadence_contract",
        "baseline_21e_envelope_contract",
        "baseline_packet_shape_contract",
        "i_exec_acceptance_dependency_contract",
        "execution_tranche",
        "feedback_prerequisite_contract",
        "feedback_activation_latency_contract",
        "feedback_state_persistence_contract",
        "feedback_mode_contract",
        "feedback_termination_contract",
        "feedback_mask_construction_contract",
        "feedback_coefficient_map_contract",
        "feedback_core_coupling_contract",
        "divergence_threshold_contract",
        "feedback_fail_closed_disable_contract",
        "post_feedback_observer_contract",
        "failure_uncertainty_admissibility",
        "zero_leakage_contract",
        "determinism_scope_contract",
        "boundedness_contract",
    ]

    checks = {
        "feedback_policy_schema_id_ok": (
            str(feedback_policy.get("schema_id") or "")
            == "p22_appendix_c_split_feedback_execution_policy_v1"
        ),
        "feedback_policy_id_ok": (
            str(feedback_policy.get("policy_id") or "")
            == "p22_appendix_c_split_feedback_execution_policy_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_operator_in_scope_ok": bool(scope.get("runtime_split_operator_in_scope")) is True,
        "scope_split_feedback_in_scope_ok": bool(scope.get("split_feedback_in_scope")) is True,
        "scope_split_feedback_mode_ok": (
            str(scope.get("split_feedback_mode") or "") == "bounded_feedback_coupled_first_wave"
        ),
        "boundary_lock_lineage_ok": (
            str(lineage.get("boundary_lock_policy_id") or "") == str(boundary_lock.get("policy_id") or "")
        ),
        "lineage_split_execution_policy_ok": (
            required_split_execution_policy_ids == [str(split_execution_policy.get("policy_id") or "")]
        ),
        "lineage_witness_ids_ok": (
            allowed_witness_policy_ids == ["p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"]
        ),
        "lineage_event_ids_ok": (
            allowed_event_policy_ids == [str(event_policy.get("policy_id") or "")]
        ),
        "lineage_preview_ids_ok": (
            required_preview_action_policy_ids == [str(preview_action_policy.get("policy_id") or "")]
        ),
        "lineage_seedable_ids_ok": (
            required_seedable_action_policy_ids == [str(seedable_action_policy.get("policy_id") or "")]
        ),
        "lineage_instrumentation_ids_ok": (
            required_instrumentation_policy_ids == [str(instrumentation_policy.get("policy_id") or "")]
        ),
        "lineage_expected_set_ok": (
            str(lineage.get("stable_runtime_lineage_policy_id") or "") == str(expected_set.get("policy_id") or "")
        ),
        "lineage_resolution_policy_only_ok": (
            str((lineage.get("lineage_resolution") or {}).get("source") or "") == "policy_artifacts_only"
            and bool((lineage.get("lineage_resolution") or {}).get("hardcoded_runtime_constants_forbidden"))
            is True
        ),
        "schema_validation_required_keys_ok": (
            [str(x) for x in (schema_validation.get("required_keys") or [])] == expected_required_keys
        ),
        "schema_validation_required_contract_keys_ok": (
            [str(x) for x in (schema_validation.get("required_contract_keys") or [])]
            == expected_required_contract_keys
        ),
        "schema_validation_cadence_reducer_lock_required_ok": bool(
            schema_validation.get("cadence_reducer_lock_required")
        )
        is True,
        "execution_tranche_stable_expected_set_ok": (
            bool(execution_tranche.get("stable_trusted_anchors_only")) is True
            and sorted([str(x) for x in (execution_tranche.get("allowed_packet_ids") or [])])
            == sorted(expected_positive_ids)
        ),
        "execution_tranche_prohibited_ok": (
            [str(x) for x in (execution_tranche.get("prohibited_tranches") or [])]
            == ["interface_replacement", "blocked_partial", "negative_control", "probe"]
        ),
        "reducer_policy_pin_ok": (
            str(split_packet_reducer_contract.get("policy_id") or "")
            == "p22_appendix_c_split_packet_reducer_policy_v1"
            and bool(split_packet_reducer_contract.get("packet_level_feedback_activation_required")) is True
            and bool(split_packet_reducer_contract.get("packet_must_be_in_allowed_packet_ids")) is True
        ),
        "cadence_policy_pin_ok": (
            str(cadence_contract.get("policy_id") or "") == "p22_appendix_c_split_sampling_cadence_policy_v1"
            and [int(x) for x in (cadence_contract.get("authoritative_cadence_set") or [])] == [10]
            and [int(x) for x in (cadence_contract.get("comparator_cadence_set") or [])] == [5]
            and [int(x) for x in (cadence_contract.get("escalation_only_cadence_set") or [])] == [1]
            and bool(cadence_contract.get("escalation_only_non_authoritative_unless_reversioned")) is True
        ),
        "baseline_21e_envelope_contract_ok": (
            str(baseline_envelope_contract.get("policy_id") or "") == "p22_baseline_envelope_lock_policy_v1"
            and str(baseline_envelope_contract.get("source") or "") == "21E.section_0A_locked_envelope"
            and str(baseline_envelope_contract.get("homeostat_mode") or "") == "domain"
            and str(baseline_envelope_contract.get("homeostat_target") or "") == "A_active"
            and str(baseline_envelope_contract.get("homeostat_setpoint_policy") or "") == "VALUE"
            and float(baseline_envelope_contract.get("homeostat_gain", -1.0)) == 0.0005
            and float(baseline_envelope_contract.get("homeostat_cap", -1.0)) == 0.02
            and float(baseline_envelope_contract.get("homeostat_ema_gamma", -1.0)) == 0.02
            and str(baseline_envelope_contract.get("homeostat_source_balance") or "") == "global"
            and str(baseline_envelope_contract.get("homeostat_source_shape") or "") == "mask_high"
            and str(baseline_envelope_contract.get("closure_mode") or "") == "soft"
            and str(baseline_envelope_contract.get("domain_mode") or "") == "adaptive"
            and str(baseline_envelope_contract.get("nonlocal_mode") or "") == "on"
            and int(baseline_envelope_contract.get("domain_adapt_interval", -1)) == 3
            and float(baseline_envelope_contract.get("domain_adapt_strength", -1.0)) == 0.30
            and float(baseline_envelope_contract.get("metric_blend", -1.0)) == 0.05
            and float(baseline_envelope_contract.get("k_iso_eps", -1.0)) == 0.001
            and bool(baseline_envelope_contract.get("locked_envelope_matches_21e_A_required")) is True
            and bool(baseline_envelope_contract.get("run_summary_envelope_fields_required")) is True
        ),
        "baseline_packet_shape_contract_ok": (
            int(baseline_packet_shape_contract.get("nx", -1)) == 512
            and int(baseline_packet_shape_contract.get("ny", -1)) == 512
            and float(baseline_packet_shape_contract.get("dx", -1.0)) == 0.1
            and int(baseline_packet_shape_contract.get("seed", -1)) == 1
            and int(baseline_packet_shape_contract.get("headless_steps", -1)) == 700
            and int(baseline_packet_shape_contract.get("normal_form_witness_every_n_steps", -1)) == 10
            and [str(x) for x in (baseline_packet_shape_contract.get("storage_mode_allowed") or [])]
            == ["memory", "disk"]
        ),
        "i_exec_acceptance_dependency_contract_ok": (
            bool(i_exec_dependency_contract.get("required")) is True
            and str(i_exec_dependency_contract.get("source_appendix_22") or "")
            == "Appendix I-Exec - First Execution Wave"
            and str(i_exec_dependency_contract.get("source_appendix_22a") or "")
            == "Appendix I-A) True Split-Semantics Contract Implementation Checklist"
            and str(i_exec_dependency_contract.get("source_appendix_22a_subsection") or "")
            == "Acceptance criteria"
            and str(i_exec_dependency_contract.get("required_authoritative_root_family") or "") == "S106*"
            and str(i_exec_dependency_contract.get("required_authoritative_root_prefix") or "")
            == "outputs/p22/S106-e057-i16-appendixia-i7-long-horizon-21e-2026-03-21-r"
            and str(i_exec_dependency_contract.get("required_authoritative_root") or "")
            == "outputs/p22/S106-e057-i16-appendixia-i7-long-horizon-21e-2026-03-21-r2"
            and str(i_exec_dependency_contract.get("required_verdict") or "") == "all_pass=true"
            and [str(x) for x in (i_exec_dependency_contract.get("required_i_exec_checks") or [])]
            == [
                "one_bounded_executed_split_on_admissible_stable_rows",
                "zero_probe_prohibited_leakage",
                "hash_gated_commit_enforced",
                "matched_rerun_determinism_pass",
                "post_execution_split_aware_observer_valid",
            ]
        ),
        "feedback_prerequisite_contract_ok": (
            str(prerequisite_contract.get("split_status_required") or "") == "split_executed"
            and str(prerequisite_contract.get("split_runtime_action_required") or "") == "execute_split"
            and bool(prerequisite_contract.get("prepare_hash_match_pass_required")) is True
            and bool(prerequisite_contract.get("execution_eligibility_required")) is True
        ),
        "feedback_activation_latency_contract_ok": (
            str(activation_latency_contract.get("commit_step_symbol") or "") == "t_star"
            and str(activation_latency_contract.get("feedback_activation_step_expression") or "")
            == "t_star_plus_1"
            and bool(activation_latency_contract.get("core_feedback_applies_starting_next_step")) is True
            and bool(activation_latency_contract.get("no_retroactive_modification_to_commit_step")) is True
        ),
        "feedback_persistence_contract_ok": (
            bool(persistence_contract.get("latching_required")) is True
            and bool(persistence_contract.get("persists_until_explicit_termination_policy")) is True
            and bool(persistence_contract.get("cadence_flicker_forbidden")) is True
            and bool(persistence_contract.get("unsampled_step_persistence_required")) is True
        ),
        "feedback_mode_contract_ok": (
            str(feedback_mode_contract.get("selected_mode") or "") == "masked_flux_coefficients_v1"
            and [str(x) for x in (feedback_mode_contract.get("allowed_modes") or [])]
            == ["masked_flux_coefficients_v1"]
            and bool(feedback_mode_contract.get("single_mode_only_first_wave")) is True
        ),
        "feedback_termination_contract_ok": (
            str(termination_contract.get("policy_id") or "")
            == "p22_appendix_c_split_feedback_termination_policy_v1"
            and bool(termination_contract.get("explicit_termination_required")) is True
            and bool(termination_contract.get("auto_termination_forbidden")) is True
            and str(termination_contract.get("termination_trigger_source") or "") == "policy_signaled_only"
            and str(termination_contract.get("selected_termination_mode") or "") == "manual_policy_disable"
            and [str(x) for x in (termination_contract.get("allowed_termination_modes") or [])]
            == ["manual_policy_disable", "run_end", "fail_closed_disable"]
            and bool(termination_contract.get("termination_requires_reason_code")) is True
            and bool(termination_contract.get("termination_emits_step_and_reason")) is True
            and bool(termination_contract.get("termination_applies_to_latched_feedback_only")) is True
        ),
        "feedback_mask_construction_contract_ok": (
            str(mask_contract.get("policy_id") or "")
            == "p22_appendix_c_split_feedback_mask_construction_policy_v1"
            and bool(mask_contract.get("primary_targets_only")) is True
            and bool(mask_contract.get("secondary_targets_diagnostic_only")) is True
            and bool(mask_contract.get("normalization_required")) is True
            and float(mask_contract.get("partition_sum_to_one_tolerance") or -1.0) == 1e-06
        ),
        "feedback_coefficient_map_contract_ok": (
            str(coefficient_map_contract.get("policy_id") or "")
            == "p22_appendix_c_split_feedback_coefficient_map_policy_v1"
            and str(coefficient_map_contract.get("mode") or "") == "masked_flux_coefficients_v1"
            and bool(coefficient_map_contract.get("deterministic_map_required")) is True
            and bool(coefficient_map_contract.get("map_digest_emission_required")) is True
        ),
        "feedback_core_coupling_contract_ok": (
            [str(x) for x in (core_coupling_contract.get("coupling_sites") or [])]
            == ["compute_flux", "rhs_C"]
            and bool(core_coupling_contract.get("semantic_resolver_coupling_forbidden")) is True
            and bool(core_coupling_contract.get("one_field_c_retained")) is True
            and bool(core_coupling_contract.get("multi_field_daughter_pde_forbidden_first_wave")) is True
        ),
        "divergence_threshold_contract_ok": (
            str(divergence_threshold_contract.get("policy_id") or "")
            == "p22_appendix_c_split_feedback_divergence_threshold_policy_v1"
            and [str(x) for x in (divergence_threshold_contract.get("pinned_non_split_field_families") or [])]
            == ["c_field", "dt_telemetry", "flux_telemetry"]
            and dict(divergence_threshold_contract.get("field_family_metric_ids") or {})
            == {
                "c_field": "l2_relative_delta",
                "dt_telemetry": "absolute_delta",
                "flux_telemetry": "l2_relative_delta",
            }
            and dict(divergence_threshold_contract.get("field_family_thresholds") or {})
            == {
                "c_field": {
                    "post_activation_threshold": 1e-06,
                    "pre_activation_tolerance": 0.0,
                },
                "dt_telemetry": {
                    "post_activation_threshold": 1e-09,
                    "pre_activation_tolerance": 0.0,
                },
                "flux_telemetry": {
                    "post_activation_threshold": 1e-09,
                    "pre_activation_tolerance": 0.0,
                },
            }
            and bool(divergence_threshold_contract.get("require_at_least_one_pinned_family_post_activation"))
            is True
            and bool(divergence_threshold_contract.get("requires_post_activation_divergence")) is True
            and bool(divergence_threshold_contract.get("requires_pre_activation_tolerance")) is True
            and str(divergence_threshold_contract.get("divergence_activation_reference") or "")
            == "t_star_plus_1"
            and float(divergence_threshold_contract.get("minimum_post_activation_exceedance_fraction", -1.0))
            == 0.01
            and float(divergence_threshold_contract.get("maximum_pre_activation_exceedance_fraction", -1.0))
            == 0.0
        ),
        "feedback_fail_closed_disable_contract_ok": (
            bool(fail_closed_disable_contract.get("invalid_feedback_prerequisites_disable_coupling_only"))
            is True
            and bool(fail_closed_disable_contract.get("preserve_split_event_history")) is True
            and bool(fail_closed_disable_contract.get("preserve_split_commit_history")) is True
            and bool(fail_closed_disable_contract.get("feedback_active_forced_false_on_fail_closed")) is True
            and bool(fail_closed_disable_contract.get("explicit_fail_closed_reason_required")) is True
        ),
        "post_feedback_observer_contract_ok": (
            bool(post_feedback_observer_contract.get("split_aware_observers_required")) is True
            and bool(post_feedback_observer_contract.get("legacy_observers_baseline_only")) is True
            and bool(post_feedback_observer_contract.get("legacy_only_execution_certification_forbidden")) is True
            and bool(post_feedback_observer_contract.get("divergence_reports_required")) is True
            and bool(post_feedback_observer_contract.get("authoritative_acceptance_excludes_probe_rows"))
            is True
        ),
        "failure_uncertainty_admissibility_ok": (
            [str(x) for x in (failure_uncertainty.get("allowed_codes") or [])]
            == ["none", "prerequisites_missing_not_attempted"]
            and bool(failure_uncertainty.get("disallowed_codes_fail_closed")) is True
        ),
        "zero_leakage_contract_ok": (
            bool(zero_leakage.get("executed_feedback_count_interface_must_be_zero")) is True
            and bool(zero_leakage.get("executed_feedback_count_blocked_must_be_zero")) is True
            and bool(zero_leakage.get("executed_feedback_count_negative_must_be_zero")) is True
            and bool(zero_leakage.get("executed_feedback_count_probe_must_be_zero")) is True
        ),
        "determinism_scope_contract_ok": (
            bool(determinism_scope.get("authoritative_requires_matched_device_mapping")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_cadence_policy")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_reducer_policy")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_feedback_policy")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_mask_construction_policy")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_coefficient_map_policy")) is True
            and bool(determinism_scope.get("classification_determinism_required")) is True
            and bool(determinism_scope.get("semantic_projection_determinism_required")) is True
            and bool(determinism_scope.get("cross_device_geometry_hash_diagnostic_only_unless_promoted"))
            is True
        ),
        "boundedness_contract_ok": (
            bool(boundedness_contract.get("per_step_boundedness_required")) is True
            and bool(boundedness_contract.get("cumulative_support_budget_boundedness_required")) is True
            and bool(boundedness_contract.get("cumulative_daughter_count_boundedness_required")) is True
            and bool(boundedness_contract.get("unbounded_proliferation_forbidden")) is True
            and bool(boundedness_contract.get("no_policy_bypass_feedback_loop")) is True
        ),
        "non_override_contract_ok": (
            bool(non_override.get("witness_layer_override_allowed")) is False
            and bool(non_override.get("event_layer_override_allowed")) is False
            and bool(non_override.get("preview_action_layer_override_allowed")) is False
            and bool(non_override.get("seedable_action_layer_override_allowed")) is False
            and bool(non_override.get("instrumentation_layer_override_allowed")) is False
            and bool(non_override.get("split_execution_layer_override_allowed")) is False
            and bool(non_override.get("lower_layer_truth_fields_immutable_post_feedback")) is True
        ),
        "namespace_lineage_note_ok": (
            str(namespace.get("runtime_policy_namespace") or "") == "appendix_c_*"
            and str(namespace.get("lineage_rationale") or "")
            == "cross_paper_semantic_lineage_from_earlier_appendix_c_spark_family"
        ),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j1_split_feedback_execution_policy_lock",
        },
        "inputs": {
            "feedback_policy_path": _rel(feedback_policy_path),
            "feedback_policy_sha256": _sha256(feedback_policy_path),
            "boundary_lock_path": _rel(boundary_lock_path),
            "boundary_lock_sha256": _sha256(boundary_lock_path),
            "split_execution_policy_path": _rel(split_execution_policy_path),
            "split_execution_policy_sha256": _sha256(split_execution_policy_path),
            "event_policy_path": _rel(event_policy_path),
            "event_policy_sha256": _sha256(event_policy_path),
            "preview_action_policy_path": _rel(preview_action_policy_path),
            "preview_action_policy_sha256": _sha256(preview_action_policy_path),
            "seedable_action_policy_path": _rel(seedable_action_policy_path),
            "seedable_action_policy_sha256": _sha256(seedable_action_policy_path),
            "instrumentation_policy_path": _rel(instrumentation_policy_path),
            "instrumentation_policy_sha256": _sha256(instrumentation_policy_path),
            "expected_set_path": _rel(expected_set_path),
            "expected_set_sha256": _sha256(expected_set_path),
        },
        "locked_pins": {
            "feedback_policy_id": str(feedback_policy.get("policy_id") or ""),
            "required_split_execution_policy_ids": required_split_execution_policy_ids,
            "allowed_witness_policy_ids": allowed_witness_policy_ids,
            "allowed_event_policy_ids": allowed_event_policy_ids,
            "required_preview_action_policy_ids": required_preview_action_policy_ids,
            "required_seedable_action_policy_ids": required_seedable_action_policy_ids,
            "required_instrumentation_policy_ids": required_instrumentation_policy_ids,
            "authoritative_cadence_set": [int(x) for x in (cadence_contract.get("authoritative_cadence_set") or [])],
            "comparator_cadence_set": [int(x) for x in (cadence_contract.get("comparator_cadence_set") or [])],
            "escalation_only_cadence_set": [
                int(x) for x in (cadence_contract.get("escalation_only_cadence_set") or [])
            ],
            "selected_feedback_mode": str(feedback_mode_contract.get("selected_mode") or ""),
            "feedback_activation_rule": str(
                activation_latency_contract.get("feedback_activation_step_expression") or ""
            ),
        },
        "checks": checks,
    }

    summary_json = reports / "p22_j1_split_feedback_execution_policy_lock_summary_v1.json"
    summary_md = reports / "p22_j1_split_feedback_execution_policy_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [
        summary_json,
        summary_md,
        feedback_policy_path,
        boundary_lock_path,
        split_execution_policy_path,
        event_policy_path,
        preview_action_policy_path,
        seedable_action_policy_path,
        instrumentation_policy_path,
        expected_set_path,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j1_split_feedback_execution_policy_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
