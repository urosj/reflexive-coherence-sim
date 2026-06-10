#!/usr/bin/env python3
"""Appendix I-A I1 split-execution policy lock validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_i1_split_execution_policy_lock_summary_v1"
LOCK_POLICY_ID = "p22_i1_split_execution_policy_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S098-e049-i16-appendixia-i1-split-policy-lock-2026-03-21-r1"
DEFAULT_SPLIT_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json"
)
DEFAULT_BOUNDARY_LOCK_PATH = (
    "experiments/policies/v22/appendix_c_split/p22_appendix_c_true_split_boundary_lock_v1.json"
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
        "# P22 I1 Split Execution Policy Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Locked Pins",
        "",
        f"- split_policy_id: `{pins['split_policy_id']}`",
        f"- allowed_witness_policy_ids: `{', '.join(pins['allowed_witness_policy_ids'])}`",
        f"- allowed_event_policy_ids: `{', '.join(pins['allowed_event_policy_ids'])}`",
        f"- required_preview_action_policy_ids: `{', '.join(pins['required_preview_action_policy_ids'])}`",
        f"- required_seedable_action_policy_ids: `{', '.join(pins['required_seedable_action_policy_ids'])}`",
        f"- required_instrumentation_policy_ids: `{', '.join(pins['required_instrumentation_policy_ids'])}`",
        f"- authoritative_cadence_set: `{', '.join(str(x) for x in pins['authoritative_cadence_set'])}`",
        f"- comparator_cadence_set: `{', '.join(str(x) for x in pins['comparator_cadence_set'])}`",
        f"- escalation_only_cadence_set: `{', '.join(str(x) for x in pins['escalation_only_cadence_set'])}`",
        f"- fixed_daughter_count: `{pins['fixed_daughter_count']}`",
        f"- selected_reversibility: `{pins['selected_reversibility']}`",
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
    parser.add_argument("--split-policy-path", default=DEFAULT_SPLIT_POLICY_PATH)
    parser.add_argument("--boundary-lock-path", default=DEFAULT_BOUNDARY_LOCK_PATH)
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

    split_policy_path = (ROOT / args.split_policy_path).resolve()
    boundary_lock_path = (ROOT / args.boundary_lock_path).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()
    preview_action_policy_path = (ROOT / args.preview_action_policy_path).resolve()
    seedable_action_policy_path = (ROOT / args.seedable_action_policy_path).resolve()
    instrumentation_policy_path = (ROOT / args.instrumentation_policy_path).resolve()
    expected_set_path = (ROOT / args.expected_set_path).resolve()

    split_policy = _read_json(split_policy_path)
    boundary_lock = _read_json(boundary_lock_path)
    event_policy = _read_json(event_policy_path)
    preview_action_policy = _read_json(preview_action_policy_path)
    seedable_action_policy = _read_json(seedable_action_policy_path)
    instrumentation_policy = _read_json(instrumentation_policy_path)
    expected_set = _read_json(expected_set_path)

    scope = split_policy.get("scope") or {}
    lineage = split_policy.get("lineage") or {}
    schema_validation = split_policy.get("policy_schema_validation") or {}
    contract = split_policy.get("policy_contract") or {}
    non_override = split_policy.get("non_override") or {}
    namespace = split_policy.get("namespace") or {}

    split_packet_reducer_contract = contract.get("split_packet_reducer_contract") or {}
    cadence_contract = contract.get("split_sampling_cadence_contract") or {}
    execution_tranche = contract.get("execution_tranche") or {}
    two_phase_commit_contract = contract.get("two_phase_commit_contract") or {}
    daughter_count_contract = contract.get("daughter_count_contract") or {}
    support_partition_contract = contract.get("support_partition_contract") or {}
    parent_lifecycle_contract = contract.get("parent_post_split_lifecycle_contract") or {}
    reversibility_contract = contract.get("reversibility_contract") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    zero_leakage = contract.get("zero_leakage_contract") or {}
    post_execution_observer = contract.get("post_execution_observer_contract") or {}
    determinism_scope = contract.get("determinism_scope_contract") or {}
    boundedness_contract = contract.get("boundedness_contract") or {}
    golden_fixture = contract.get("golden_fixture_contract") or {}
    probe_contract = contract.get("non_authoritative_probe_contract") or {}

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
    expected_positive_ids = [str(x) for x in (expected_set.get("expected_runtime_positive_packet_ids") or [])]

    expected_required_keys = ["scope", "lineage", "policy_contract", "non_override", "namespace"]
    expected_required_contract_keys = [
        "split_packet_reducer_contract",
        "split_sampling_cadence_contract",
        "execution_tranche",
        "split_status_ladder",
        "split_runtime_ladder",
        "two_phase_commit_contract",
        "daughter_count_contract",
        "support_partition_contract",
        "parent_post_split_lifecycle_contract",
        "reversibility_contract",
        "failure_uncertainty_admissibility",
        "zero_leakage_contract",
        "post_execution_observer_contract",
        "determinism_scope_contract",
        "golden_fixture_contract",
    ]
    expected_split_status_ladder = [
        "none",
        "candidate",
        "preview_only",
        "seedable_only",
        "execution_eligible",
        "split_executed",
    ]
    expected_split_runtime_ladder = [
        "none",
        "emit_only",
        "bifurcation_preview_only",
        "bifurcation_seedable_only",
        "split_execution_prepare_only",
        "execute_split",
    ]
    expected_parent_lifecycle_values = [
        "parent_supervisory_shell",
        "parent_depleted_shell",
        "parent_partitioned",
        "parent_replaced",
    ]
    expected_reversibility_values = [
        "irreversible",
        "reversible_with_merge_contract",
        "diagnostic_only_reversible_not_enabled",
    ]

    checks = {
        "split_policy_schema_id_ok": (
            str(split_policy.get("schema_id") or "") == "p22_appendix_c_split_execution_policy_v1"
        ),
        "split_policy_id_ok": (
            str(split_policy.get("policy_id") or "") == "p22_appendix_c_split_execution_policy_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_in_scope_ok": bool(scope.get("runtime_split_operator_in_scope")) is True,
        "scope_split_execution_mode_ok": (
            str(scope.get("split_execution_mode") or "") == "bounded_true_split_first_wave"
        ),
        "boundary_lock_lineage_ok": (
            str(lineage.get("boundary_lock_policy_id") or "") == str(boundary_lock.get("policy_id") or "")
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
            and bool(split_packet_reducer_contract.get("packet_level_execution_eligibility_required")) is True
            and bool(split_packet_reducer_contract.get("packet_must_be_in_allowed_packet_ids")) is True
        ),
        "cadence_policy_pin_ok": (
            str(cadence_contract.get("policy_id") or "") == "p22_appendix_c_split_sampling_cadence_policy_v1"
            and [int(x) for x in (cadence_contract.get("authoritative_cadence_set") or [])] == [10]
            and [int(x) for x in (cadence_contract.get("comparator_cadence_set") or [])] == [5]
            and [int(x) for x in (cadence_contract.get("escalation_only_cadence_set") or [])] == [1]
            and bool(cadence_contract.get("escalation_only_non_authoritative_unless_reversioned")) is True
        ),
        "status_ladders_ok": (
            [str(x) for x in (contract.get("split_status_ladder") or [])] == expected_split_status_ladder
            and [str(x) for x in (contract.get("split_runtime_ladder") or [])] == expected_split_runtime_ladder
        ),
        "two_phase_commit_contract_ok": (
            bool(two_phase_commit_contract.get("prepare_mode_required")) is True
            and bool(two_phase_commit_contract.get("execute_requires_prepare_hash_match")) is True
            and str(two_phase_commit_contract.get("prepare_hash_field") or "")
            == "appendix_c_split_prepare_hash"
            and str(two_phase_commit_contract.get("prepare_hash_rounding_contract_id_field") or "")
            == "appendix_c_split_prepare_hash_rounding_contract_id"
            and str(two_phase_commit_contract.get("prepare_hash_rounding_contract_id") or "")
            == "p22_appendix_c_split_prepare_hash_rounding_contract_v1"
            and bool(two_phase_commit_contract.get("canonical_key_order_required")) is True
            and bool(two_phase_commit_contract.get("forbid_clock_random_device_order_inputs")) is True
            and bool(two_phase_commit_contract.get("execute_block_if_policy_ids_differ_from_prepare")) is True
        ),
        "two_phase_hash_input_keys_ok": (
            all(
                k in [str(x) for x in (two_phase_commit_contract.get("prepare_hash_input_keys") or [])]
                for k in [
                    "run_id",
                    "packet_id",
                    "step",
                    "parent_identity_id",
                    "witness_policy_id",
                    "event_policy_id",
                    "preview_action_policy_id",
                    "seedable_action_policy_id",
                    "instrumentation_policy_id",
                    "split_policy_id",
                    "split_packet_reducer_policy_id",
                    "split_sampling_cadence_policy_id",
                ]
            )
        ),
        "daughter_count_contract_ok": (
            bool(daughter_count_contract.get("fixed_daughter_count_required")) is True
            and int(daughter_count_contract.get("fixed_daughter_count") or -1) == 2
        ),
        "support_partition_contract_ok": (
            str(support_partition_contract.get("selected_mode") or "")
            in [
                "partition_parent_support_into_two_daughters",
                "instantiate_two_daughters_from_parent_shell_retained",
                "instantiate_two_daughters_with_parent_shell_depleted",
            ]
            and bool(support_partition_contract.get("boundedness_accounting_required")) is True
        ),
        "parent_lifecycle_enum_ok": (
            str(parent_lifecycle_contract.get("selected_value") or "") == "parent_partitioned"
            and [str(x) for x in (parent_lifecycle_contract.get("allowed_values") or [])]
            == expected_parent_lifecycle_values
            and bool(parent_lifecycle_contract.get("enum_required")) is True
        ),
        "reversibility_contract_ok": (
            str(reversibility_contract.get("selected_value") or "") == "irreversible"
            and [str(x) for x in (reversibility_contract.get("allowed_values") or [])]
            == expected_reversibility_values
        ),
        "failure_uncertainty_admissibility_ok": (
            [str(x) for x in (failure_uncertainty.get("allowed_codes") or [])]
            == ["none", "prerequisites_missing_not_attempted"]
            and bool(failure_uncertainty.get("disallowed_codes_fail_closed")) is True
        ),
        "zero_leakage_contract_ok": (
            bool(zero_leakage.get("executed_split_count_interface_must_be_zero")) is True
            and bool(zero_leakage.get("executed_split_count_blocked_must_be_zero")) is True
            and bool(zero_leakage.get("executed_split_count_negative_must_be_zero")) is True
            and bool(zero_leakage.get("executed_split_count_probe_must_be_zero")) is True
        ),
        "post_execution_observer_contract_ok": (
            bool(post_execution_observer.get("split_aware_observers_required")) is True
            and bool(post_execution_observer.get("legacy_observers_baseline_only")) is True
            and bool(post_execution_observer.get("legacy_only_execution_certification_forbidden")) is True
        ),
        "determinism_scope_contract_ok": (
            bool(determinism_scope.get("authoritative_requires_matched_device_mapping")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_cadence_policy")) is True
            and bool(determinism_scope.get("authoritative_requires_matched_reducer_policy")) is True
            and bool(determinism_scope.get("classification_determinism_required")) is True
            and bool(determinism_scope.get("semantic_projection_determinism_required")) is True
            and bool(determinism_scope.get("cross_device_geometry_hash_diagnostic_only_unless_promoted"))
            is True
        ),
        "boundedness_and_fixture_contracts_ok": (
            bool(boundedness_contract.get("per_step_boundedness_required")) is True
            and bool(boundedness_contract.get("cumulative_support_budget_boundedness_required")) is True
            and bool(boundedness_contract.get("cumulative_daughter_count_boundedness_required")) is True
            and bool(boundedness_contract.get("unbounded_proliferation_forbidden")) is True
            and bool(golden_fixture.get("required")) is True
            and [str(x) for x in (golden_fixture.get("required_fixtures") or [])]
            == [
                "execution_eligible_prepare_only_positive",
                "split_executed",
                "downgraded_seedable_only",
                "prohibited_tranche_hard_fail",
            ]
        ),
        "probe_exclusion_contract_ok": (
            bool(probe_contract.get("probe_cases_explicitly_tagged")) is True
            and bool(probe_contract.get("excluded_from_authoritative_execution_acceptance_by_rule")) is True
        ),
        "non_override_contract_ok": (
            bool(non_override.get("witness_layer_override_allowed")) is False
            and bool(non_override.get("event_layer_override_allowed")) is False
            and bool(non_override.get("preview_action_layer_override_allowed")) is False
            and bool(non_override.get("seedable_action_layer_override_allowed")) is False
            and bool(non_override.get("instrumentation_layer_override_allowed")) is False
            and bool(non_override.get("lower_layer_truth_fields_immutable_post_execution")) is True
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
            "phase": "appendix_ia_i1_split_execution_policy_lock",
        },
        "inputs": {
            "split_policy_path": _rel(split_policy_path),
            "split_policy_sha256": _sha256(split_policy_path),
            "boundary_lock_path": _rel(boundary_lock_path),
            "boundary_lock_sha256": _sha256(boundary_lock_path),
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
            "split_policy_id": str(split_policy.get("policy_id") or ""),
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
            "fixed_daughter_count": int(daughter_count_contract.get("fixed_daughter_count") or -1),
            "selected_reversibility": str(reversibility_contract.get("selected_value") or ""),
        },
        "checks": checks,
    }

    summary_json = reports / "p22_i1_split_execution_policy_lock_summary_v1.json"
    summary_md = reports / "p22_i1_split_execution_policy_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [
        summary_json,
        summary_md,
        split_policy_path,
        boundary_lock_path,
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
            "phase": "appendix_ia_i1_split_execution_policy_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
