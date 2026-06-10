#!/usr/bin/env python3
"""Appendix G-A G0 action-policy lock artifact builder."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
SUMMARY_SCHEMA_ID = "p22_g0_appendix_c_action_policy_lock_summary_v1"
LOCK_POLICY_ID = "p22_g0_appendix_c_action_policy_lock_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S064-e029-i14-appendixga-g0-action-policy-lock-2026-03-20-r1"
DEFAULT_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_seedable_v1.json"
)
DEFAULT_EVENT_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_event/p22_appendix_c_event_policy_report_only_v1.json"
)
DEFAULT_BOUNDARY_LOCK_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_seedable_semantic_layering_lock_v1.json"
)
DEFAULT_PREVIEW_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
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
        "# P22 G0 Action Policy Lock",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Locked Pins",
        "",
        f"- action_policy_id: `{pins['action_policy_id']}`",
        f"- allowed_witness_policy_ids: `{', '.join(pins['allowed_witness_policy_ids'])}`",
        f"- allowed_event_policy_ids: `{', '.join(pins['allowed_event_policy_ids'])}`",
        f"- allowed_preview_action_policy_ids: `{', '.join(pins['allowed_preview_action_policy_ids'])}`",
        f"- requires_preview_admissibility_under_preview_lineage: `{pins['requires_preview_admissibility_under_preview_lineage']}`",
        f"- allowed_packet_ids_count: `{pins['allowed_packet_ids_count']}`",
        f"- max_runtime_action: `{pins['max_runtime_action']}`",
        f"- prohibited_runtime_actions: `{', '.join(pins['prohibited_runtime_actions'])}`",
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
    parser.add_argument("--action-policy-path", default=DEFAULT_ACTION_POLICY_PATH)
    parser.add_argument("--event-policy-path", default=DEFAULT_EVENT_POLICY_PATH)
    parser.add_argument("--boundary-lock-path", default=DEFAULT_BOUNDARY_LOCK_PATH)
    parser.add_argument("--preview-action-policy-path", default=DEFAULT_PREVIEW_ACTION_POLICY_PATH)
    parser.add_argument("--expected-set-path", default=DEFAULT_EXPECTED_SET_PATH)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    action_policy_path = (ROOT / args.action_policy_path).resolve()
    event_policy_path = (ROOT / args.event_policy_path).resolve()
    boundary_lock_path = (ROOT / args.boundary_lock_path).resolve()
    preview_action_policy_path = (ROOT / args.preview_action_policy_path).resolve()
    expected_set_path = (ROOT / args.expected_set_path).resolve()

    action_policy = _read_json(action_policy_path)
    event_policy = _read_json(event_policy_path)
    boundary_lock = _read_json(boundary_lock_path)
    preview_action_policy = _read_json(preview_action_policy_path)
    expected_set = _read_json(expected_set_path)

    scope = action_policy.get("scope") or {}
    lineage = action_policy.get("lineage") or {}
    contract = action_policy.get("policy_contract") or {}
    event_action_separation = action_policy.get("event_action_separation") or {}
    boundedness = action_policy.get("boundedness_contract") or {}
    namespace = action_policy.get("namespace") or {}
    non_override = action_policy.get("non_override") or {}

    allowed_witness_policy_ids = [str(x) for x in (contract.get("allowed_witness_policy_ids") or [])]
    allowed_event_policy_ids = [str(x) for x in (contract.get("allowed_event_policy_ids") or [])]
    allowed_preview_action_policy_ids = [
        str(x) for x in (contract.get("allowed_preview_action_policy_ids") or [])
    ]
    prohibited_tranches = [str(x) for x in (contract.get("prohibited_tranches") or [])]
    prohibited_runtime_actions = [str(x) for x in (contract.get("prohibited_runtime_actions") or [])]
    failure_uncertainty_admissibility = contract.get("failure_uncertainty_admissibility") or {}
    packet_level_action_admissibility = contract.get("packet_level_action_admissibility") or {}
    support_seed_budget_contract = contract.get("support_seed_budget_contract") or {}
    admissibility_resolution_contract = contract.get("admissibility_resolution_contract") or {}
    debug_sentinel_contract = contract.get("debug_sentinel_contract") or {}
    baseline_comparison_contract = contract.get("baseline_comparison_contract") or {}
    current_stage_expectation = contract.get("current_stage_expectation") or {}
    allowed_packet_ids = [
        str(x) for x in ((contract.get("admissible_tranche") or {}).get("allowed_packet_ids") or [])
    ]
    expected_positive_ids = [str(x) for x in (expected_set.get("expected_runtime_positive_packet_ids") or [])]

    checks = {
        "action_policy_schema_id_ok": str(action_policy.get("schema_id") or "") == "p22_appendix_c_action_policy_v1",
        "action_policy_id_ok": (
            str(action_policy.get("policy_id") or "") == "p22_appendix_c_action_policy_bifurcation_seedable_v1"
        ),
        "scope_explore_only_ok": bool(scope.get("explore_only")) is True,
        "scope_non_promotion_ok": bool(scope.get("non_promotion")) is True,
        "scope_runtime_split_disabled_ok": bool(scope.get("runtime_split_operator_in_scope")) is False,
        "scope_action_layer_kind_ok": (
            str(scope.get("action_layer_kind") or "") == "bounded_seedable_support_affecting"
        ),
        "allowed_witness_policy_ids_ok": (
            "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1" in allowed_witness_policy_ids
        ),
        "allowed_event_policy_ids_ok": (
            str(event_policy.get("policy_id") or "") in allowed_event_policy_ids
            and allowed_event_policy_ids == ["p22_appendix_c_event_policy_report_only_v1"]
        ),
        "allowed_preview_action_policy_ids_ok": (
            str(preview_action_policy.get("policy_id") or "") in allowed_preview_action_policy_ids
            and allowed_preview_action_policy_ids == ["p22_appendix_c_action_policy_bifurcation_preview_v1"]
        ),
        "requires_preview_admissibility_ok": (
            bool(contract.get("requires_preview_admissibility_under_preview_lineage")) is True
        ),
        "admissibility_resolution_contract_ok": (
            bool(admissibility_resolution_contract.get("preview_gate_precedes_seedable_gate")) is True
            and bool(admissibility_resolution_contract.get("seedable_gate_self_referential_forbidden")) is True
            and bool(admissibility_resolution_contract.get("seedable_gate_requires_preview_admissible")) is True
        ),
        "admissible_tranche_stable_only_ok": bool(
            (contract.get("admissible_tranche") or {}).get("stable_trusted_anchors_only")
        )
        is True,
        "stable_runtime_lineage_expected_set_match_ok": sorted(allowed_packet_ids) == sorted(expected_positive_ids),
        "prohibited_tranches_ok": prohibited_tranches
        == ["interface_replacement", "blocked_partial", "negative_control"],
        "negative_control_hard_fail_ok": bool(contract.get("negative_control_hard_fail")) is True,
        "action_status_ladder_ok": [str(x) for x in (contract.get("action_status_ladder") or [])]
        == ["none", "candidate", "bifurcation_preview_only", "bifurcation_seedable_only"],
        "max_runtime_action_ok": str(contract.get("max_runtime_action") or "") == "bifurcation_seedable_only",
        "prohibited_runtime_actions_ok": prohibited_runtime_actions
        == [
            "seed_daughters_unbounded",
            "mutate_support_unbounded",
            "execute_split",
            "autonomous_daughter_state_transition",
        ],
        "failure_uncertainty_admissibility_ok": (
            [str(x) for x in (failure_uncertainty_admissibility.get("allowed_codes") or [])] == ["none"]
            and bool(failure_uncertainty_admissibility.get("disallowed_codes_fail_closed")) is True
        ),
        "debug_sentinel_contract_ok": (
            bool(debug_sentinel_contract.get("sentinel_runs_out_of_band_non_authoritative")) is True
            and bool(debug_sentinel_contract.get("failure_code_allowed_set_strict_for_authoritative")) is True
        ),
        "packet_level_action_admissibility_ok": (
            str(packet_level_action_admissibility.get("packet_reducer_policy") or "")
            == "p22_appendix_c_action_packet_reducer_policy_v1"
            and bool(packet_level_action_admissibility.get("packet_must_be_in_allowed_packet_ids")) is True
            and bool(packet_level_action_admissibility.get("packet_level_preview_required")) is True
            and bool(packet_level_action_admissibility.get("packet_level_seedable_required")) is True
        ),
        "support_seed_budget_contract_ok": (
            str(support_seed_budget_contract.get("budget_policy_id") or "")
            == "p22_appendix_c_action_support_seed_budget_policy_v1"
            and bool(support_seed_budget_contract.get("cumulative_bounded")) is True
            and bool(support_seed_budget_contract.get("require_nonleaking")) is True
        ),
        "baseline_comparison_contract_ok": (
            bool(baseline_comparison_contract.get("matched_non_seedable_baseline_required")) is True
            and bool(baseline_comparison_contract.get("baseline_diff_must_be_additive_action_fields_only"))
            is True
        ),
        "current_stage_expectation_ok": (
            str(current_stage_expectation.get("positive_action_runtime_value") or "")
            == "bifurcation_seedable_only"
            and bool(current_stage_expectation.get("preview_only_fallback_allowed")) is True
            and bool(current_stage_expectation.get("preview_only_fallback_preserves_appendix_f_semantics"))
            is True
            and "bifurcation_preview_only" in [str(x) for x in (contract.get("allowed_runtime_actions") or [])]
        ),
        "lineage_boundary_policy_ok": (
            str(lineage.get("semantic_boundary_lock_policy_id") or "")
            == str(boundary_lock.get("policy_id") or "")
        ),
        "lineage_event_policy_ok": (
            str(event_policy.get("policy_id") or "")
            in [str(x) for x in (lineage.get("event_policy_id_lineage") or [])]
        ),
        "lineage_preview_action_policy_ok": (
            str(preview_action_policy.get("policy_id") or "")
            in [str(x) for x in (lineage.get("preview_action_policy_id_lineage") or [])]
        ),
        "lineage_stable_runtime_expected_set_ok": (
            str(lineage.get("stable_runtime_lineage_policy_id") or "")
            == str(expected_set.get("policy_id") or "")
        ),
        "event_action_separation_ok": (
            bool(event_action_separation.get("event_status_mutated_by_action_layer")) is False
            and bool(event_action_separation.get("action_layer_may_depend_on_event_layer")) is True
            and bool(event_action_separation.get("action_layer_may_redefine_event_layer")) is False
        ),
        "boundedness_contract_ok": (
            bool(boundedness.get("support_affecting_action_allowed")) is True
            and bool(boundedness.get("cumulative_support_affecting_action_policy_bounded")) is True
            and bool(boundedness.get("split_transition_mutation_allowed")) is False
            and bool(boundedness.get("support_severance_allowed")) is False
            and bool(boundedness.get("lineage_state_transition_allowed")) is False
            and bool(boundedness.get("autonomous_daughter_state_allowed")) is False
            and bool(boundedness.get("action_fields_additive_only")) is True
            and str(boundedness.get("mechanical_neutrality_fields_semantics") or "")
            == "split_transition_neutrality_only"
        ),
        "namespace_lineage_note_ok": (
            str(namespace.get("runtime_policy_namespace") or "") == "appendix_c_*"
            and str(namespace.get("lineage_rationale") or "")
            == "cross_paper_semantic_lineage_from_earlier_appendix_c_spark_family"
        ),
        "non_override_ok": (
            bool(non_override.get("event_layer_override_allowed")) is False
            and bool(non_override.get("shadow_partition_override_allowed")) is False
            and bool(non_override.get("split_block_taxonomy_override_allowed")) is False
            and bool(non_override.get("claim_lane_override_allowed")) is False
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
            "phase": "appendix_ga_g0_action_policy_lock",
        },
        "inputs": {
            "action_policy_path": _rel(action_policy_path),
            "action_policy_sha256": _sha256(action_policy_path),
            "event_policy_path": _rel(event_policy_path),
            "event_policy_sha256": _sha256(event_policy_path),
            "boundary_lock_path": _rel(boundary_lock_path),
            "boundary_lock_sha256": _sha256(boundary_lock_path),
            "preview_action_policy_path": _rel(preview_action_policy_path),
            "preview_action_policy_sha256": _sha256(preview_action_policy_path),
            "expected_set_path": _rel(expected_set_path),
            "expected_set_sha256": _sha256(expected_set_path),
        },
        "locked_pins": {
            "action_policy_id": str(action_policy.get("policy_id") or ""),
            "allowed_witness_policy_ids": allowed_witness_policy_ids,
            "allowed_event_policy_ids": allowed_event_policy_ids,
            "allowed_preview_action_policy_ids": allowed_preview_action_policy_ids,
            "requires_preview_admissibility_under_preview_lineage": bool(
                contract.get("requires_preview_admissibility_under_preview_lineage")
            ),
            "allowed_packet_ids_count": len(allowed_packet_ids),
            "max_runtime_action": str(contract.get("max_runtime_action") or ""),
            "positive_action_runtime_value": str(current_stage_expectation.get("positive_action_runtime_value") or ""),
            "prohibited_runtime_actions": prohibited_runtime_actions,
        },
        "checks": checks,
    }

    summary_json = reports / "p22_g0_appendix_c_action_policy_lock_summary_v1.json"
    summary_md = reports / "p22_g0_appendix_c_action_policy_lock_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [
        summary_json,
        summary_md,
        action_policy_path,
        event_policy_path,
        boundary_lock_path,
        preview_action_policy_path,
        expected_set_path,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": LOCK_POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ga_g0_action_policy_lock",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
