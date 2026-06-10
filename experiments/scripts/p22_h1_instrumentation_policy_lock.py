#!/usr/bin/env python3
"""Appendix H-A H1 instrumentation-policy lock validator."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_h1_instrumentation_policy_lock_summary_v1"
LOCK_POLICY_ID = "p22_h1_instrumentation_policy_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S075-e036-i15-appendixha-h1-instrumentation-policy-lock-2026-03-20-r1"
DEFAULT_INSTRUMENTATION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_instrumentation/"
    "p22_appendix_c_instrumentation_policy_split_era_validation_v1.json"
)
DEFAULT_BOUNDARY_LOCK_PATH = (
    "experiments/policies/v22/appendix_c_instrumentation/"
    "p22_appendix_c_split_era_instrumentation_boundary_lock_v1.json"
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
        "# P22 H1 Instrumentation Policy Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Locked Pins",
        "",
        f"- instrumentation_policy_id: `{pins['instrumentation_policy_id']}`",
        f"- allowed_witness_policy_ids: `{', '.join(pins['allowed_witness_policy_ids'])}`",
        f"- allowed_event_policy_ids: `{', '.join(pins['allowed_event_policy_ids'])}`",
        f"- required_preview_action_policy_ids: `{', '.join(pins['required_preview_action_policy_ids'])}`",
        f"- required_seedable_action_policy_ids: `{', '.join(pins['required_seedable_action_policy_ids'])}`",
        f"- validation_paths: `{', '.join(pins['validation_paths'])}`",
        f"- sampled_step_denominator_kind: `{pins['sampled_step_denominator_kind']}`",
        f"- reinterpretation_status_enum: `{', '.join(pins['reinterpretation_status_enum'])}`",
        f"- cross_cell_required: `{pins['cross_cell_required']}`",
        f"- cross_cell_required_cells: `{', '.join(pins['cross_cell_required_cells'])}`",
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
    parser.add_argument("--instrumentation-policy-path", default=DEFAULT_INSTRUMENTATION_POLICY_PATH)
    parser.add_argument("--boundary-lock-path", default=DEFAULT_BOUNDARY_LOCK_PATH)
    parser.add_argument("--event-policy-path", default=DEFAULT_EVENT_POLICY_PATH)
    parser.add_argument("--preview-action-policy-path", default=DEFAULT_PREVIEW_ACTION_POLICY_PATH)
    parser.add_argument("--seedable-action-policy-path", default=DEFAULT_SEEDABLE_ACTION_POLICY_PATH)
    parser.add_argument("--expected-set-path", default=DEFAULT_EXPECTED_SET_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    instrumentation_policy_path = (ROOT / args.instrumentation_policy_path).resolve()
    boundary_lock_path = (ROOT / args.boundary_lock_path).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()
    preview_action_policy_path = (ROOT / args.preview_action_policy_path).resolve()
    seedable_action_policy_path = (ROOT / args.seedable_action_policy_path).resolve()
    expected_set_path = (ROOT / args.expected_set_path).resolve()

    instrumentation_policy = _read_json(instrumentation_policy_path)
    boundary_lock = _read_json(boundary_lock_path)
    event_policy = _read_json(event_policy_path)
    preview_action_policy = _read_json(preview_action_policy_path)
    seedable_action_policy = _read_json(seedable_action_policy_path)
    expected_set = _read_json(expected_set_path)

    scope = instrumentation_policy.get("scope") or {}
    lineage = instrumentation_policy.get("lineage") or {}
    contract = instrumentation_policy.get("policy_contract") or {}
    non_override = instrumentation_policy.get("non_override") or {}

    allowed_witness_policy_ids = [str(x) for x in (lineage.get("allowed_witness_policy_ids") or [])]
    allowed_event_policy_ids = [str(x) for x in (lineage.get("allowed_event_policy_ids") or [])]
    required_preview_action_policy_ids = [
        str(x) for x in (lineage.get("required_preview_action_policy_ids") or [])
    ]
    required_seedable_action_policy_ids = [
        str(x) for x in (lineage.get("required_seedable_action_policy_ids") or [])
    ]
    lineage_resolution = lineage.get("lineage_resolution") or {}

    validation_paths = contract.get("validation_paths") or {}
    denominator_contract = contract.get("sampled_step_denominator_contract") or {}
    reinterpretation_status_enum = [
        str(x) for x in (contract.get("reinterpretation_status_enum_lock") or [])
    ]
    cross_cell_parity = contract.get("cross_cell_parity") or {}
    validation_tranche = contract.get("validation_tranche") or {}
    required_observer_families = contract.get("required_observer_families") or {}
    divergence_classification_policy = contract.get("divergence_classification_policy") or {}
    replacement_advisory_policy = contract.get("replacement_advisory_policy") or {}
    semantic_status_fields = contract.get("semantic_status_fields") or {}
    failure_uncertainty = contract.get("failure_uncertainty_admissibility") or {}
    non_authoritative_probe_contract = contract.get("non_authoritative_probe_contract") or {}
    expected_positive_ids = [str(x) for x in (expected_set.get("expected_runtime_positive_packet_ids") or [])]

    expected_status_enum = ["preserved", "drifted", "replaced", "transitional"]
    semantic_fields = [
        "route_semantics_status",
        "window_semantics_status",
        "topology_semantics_status",
        "blocked_semantics_status",
    ]

    checks = {
        "instrumentation_policy_schema_id_ok": (
            str(instrumentation_policy.get("schema_id") or "") == "p22_appendix_c_instrumentation_policy_v1"
        ),
        "instrumentation_policy_id_ok": (
            str(instrumentation_policy.get("policy_id") or "")
            == "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_disabled_ok": bool(scope.get("runtime_split_operator_in_scope")) is False,
        "scope_mode_ok": (
            str(scope.get("instrumentation_mode") or "") == "split_era_instrumentation_validation"
        ),
        "boundary_lock_lineage_ok": (
            str(lineage.get("boundary_lock_policy_id") or "") == str(boundary_lock.get("policy_id") or "")
        ),
        "lineage_allowed_witness_ids_ok": (
            "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1" in allowed_witness_policy_ids
        ),
        "lineage_allowed_event_ids_ok": (
            allowed_event_policy_ids == [str(event_policy.get("policy_id") or "")]
        ),
        "lineage_required_preview_ids_ok": (
            required_preview_action_policy_ids == [str(preview_action_policy.get("policy_id") or "")]
        ),
        "lineage_required_seedable_ids_ok": (
            required_seedable_action_policy_ids == [str(seedable_action_policy.get("policy_id") or "")]
        ),
        "lineage_resolution_policy_only_ok": (
            str(lineage_resolution.get("source") or "") == "policy_artifacts_only"
            and bool(lineage_resolution.get("hardcoded_runtime_constants_forbidden")) is True
        ),
        "validation_paths_split_ok": (
            bool((validation_paths.get("authoritative_acceptance") or {}).get("enabled")) is True
            and bool((validation_paths.get("authoritative_acceptance") or {}).get("acceptance_eligible"))
            is True
            and bool((validation_paths.get("comparator_probe") or {}).get("enabled")) is True
            and bool((validation_paths.get("comparator_probe") or {}).get("acceptance_eligible")) is False
        ),
        "sampled_step_denominator_contract_ok": (
            str(denominator_contract.get("denominator_kind") or "") == "sampled_witness_steps_only"
            and bool(denominator_contract.get("divergence_rate_requires_denominator_emitted")) is True
        ),
        "reinterpretation_status_enum_lock_ok": reinterpretation_status_enum == expected_status_enum,
        "cross_cell_parity_lock_ok": (
            bool(cross_cell_parity.get("required")) is True
            and [str(x) for x in (cross_cell_parity.get("required_cells") or [])] == ["cell1", "cell4"]
        ),
        "validation_tranche_authoritative_ids_ok": sorted(
            [str(x) for x in (validation_tranche.get("authoritative_stable_anchor_packet_ids") or [])]
        )
        == sorted(expected_positive_ids),
        "validation_tranche_comparator_controls_present_ok": len(
            [str(x) for x in (validation_tranche.get("comparator_control_packet_ids") or [])]
        )
        > 0,
        "required_observer_families_ok": (
            bool((required_observer_families.get("legacy_no_split") or {}).get("required")) is True
            and bool((required_observer_families.get("legacy_no_split") or {}).get("frozen_baseline"))
            is True
            and bool((required_observer_families.get("split_aware_support_aware") or {}).get("required"))
            is True
        ),
        "divergence_and_replacement_policy_pins_ok": (
            str(divergence_classification_policy.get("policy_id") or "")
            == "p22_appendix_c_instrumentation_divergence_classification_v1"
            and [str(x) for x in (divergence_classification_policy.get("classes") or [])]
            == ["agreement", "bounded_divergence", "drift", "replacement_required"]
            and str(replacement_advisory_policy.get("policy_id") or "")
            == "p22_appendix_c_instrumentation_replacement_advisory_v1"
            and bool(replacement_advisory_policy.get("advisory_only_without_explicit_promotion")) is True
        ),
        "semantic_status_fields_enum_locked_ok": all(
            [str(x) for x in ((semantic_status_fields.get(k) or {}).get("allowed_values") or [])]
            == expected_status_enum
            and bool((semantic_status_fields.get(k) or {}).get("enum_locked")) is True
            for k in semantic_fields
        ),
        "failure_uncertainty_admissibility_ok": (
            [str(x) for x in (failure_uncertainty.get("allowed_codes") or [])] == ["none"]
            and bool(failure_uncertainty.get("disallowed_codes_fail_closed")) is True
        ),
        "legacy_only_acceptance_forbidden_ok": bool(contract.get("legacy_only_acceptance_forbidden")) is True,
        "non_authoritative_probe_exclusion_contract_ok": (
            bool(non_authoritative_probe_contract.get("probe_cases_explicitly_tagged")) is True
            and bool(non_authoritative_probe_contract.get("excluded_from_authoritative_acceptance_by_rule"))
            is True
        ),
        "non_override_contract_ok": (
            bool(non_override.get("instrumentation_layer_may_relate_but_not_redefine")) is True
            and bool(non_override.get("witness_layer_override_allowed")) is False
            and bool(non_override.get("event_layer_override_allowed")) is False
            and bool(non_override.get("preview_action_layer_override_allowed")) is False
            and bool(non_override.get("seedable_action_layer_override_allowed")) is False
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
            "phase": "appendix_ha_h1_instrumentation_policy_lock",
        },
        "inputs": {
            "instrumentation_policy_path": _rel(instrumentation_policy_path),
            "instrumentation_policy_sha256": _sha256(instrumentation_policy_path),
            "boundary_lock_path": _rel(boundary_lock_path),
            "boundary_lock_sha256": _sha256(boundary_lock_path),
            "event_policy_path": _rel(event_policy_path),
            "event_policy_sha256": _sha256(event_policy_path),
            "preview_action_policy_path": _rel(preview_action_policy_path),
            "preview_action_policy_sha256": _sha256(preview_action_policy_path),
            "seedable_action_policy_path": _rel(seedable_action_policy_path),
            "seedable_action_policy_sha256": _sha256(seedable_action_policy_path),
            "expected_set_path": _rel(expected_set_path),
            "expected_set_sha256": _sha256(expected_set_path),
        },
        "locked_pins": {
            "instrumentation_policy_id": str(instrumentation_policy.get("policy_id") or ""),
            "allowed_witness_policy_ids": allowed_witness_policy_ids,
            "allowed_event_policy_ids": allowed_event_policy_ids,
            "required_preview_action_policy_ids": required_preview_action_policy_ids,
            "required_seedable_action_policy_ids": required_seedable_action_policy_ids,
            "validation_paths": list(validation_paths.keys()),
            "sampled_step_denominator_kind": str(denominator_contract.get("denominator_kind") or ""),
            "reinterpretation_status_enum": reinterpretation_status_enum,
            "cross_cell_required": bool(cross_cell_parity.get("required")),
            "cross_cell_required_cells": [str(x) for x in (cross_cell_parity.get("required_cells") or [])],
        },
        "checks": checks,
    }

    summary_json = reports / "p22_h1_instrumentation_policy_lock_summary_v1.json"
    summary_md = reports / "p22_h1_instrumentation_policy_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h1_instrumentation_policy_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)

    print(_rel(summary_json))


if __name__ == "__main__":
    main()
