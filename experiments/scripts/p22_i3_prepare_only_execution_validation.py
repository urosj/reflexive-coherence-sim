#!/usr/bin/env python3
"""Appendix I-A I3 prepare-only execution validation."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"

ACTION_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
ACTION_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_action" / f"{ACTION_POLICY_ID}.json"
)
INSTRUMENTATION_POLICY_ID = "p22_appendix_c_instrumentation_policy_split_era_validation_v1"
INSTRUMENTATION_POLICY_PATH = (
    ROOT
    / "experiments"
    / "policies"
    / "v22"
    / "appendix_c_instrumentation"
    / f"{INSTRUMENTATION_POLICY_ID}.json"
)
SPLIT_POLICY_ID = "p22_appendix_c_split_execution_policy_v1"
SPLIT_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_split" / f"{SPLIT_POLICY_ID}.json"
)

SUMMARY_SCHEMA_ID = "p22_i3_prepare_only_execution_validation_summary_v1"
POLICY_ID = "p22_i3_prepare_only_execution_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S100-e051-i16-appendixia-i3-prepare-only-validation-2026-03-21-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
NEGATIVE_PACKET = "negative_control::cell1"

CANON_FLOAT_SIG_DIGITS = 12
CANON_FLOAT_ZERO_EPS = 1e-15


@dataclass
class CaseDef:
    name: str
    extra_args: list[str]
    expect_success: bool
    expect_error_substring: str | None = None


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _read_jsonl_last(path: Path, stage: str) -> dict[str, Any] | None:
    if not path.exists():
        return None
    last: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(payload.get("stage") or "") == stage:
                last = payload
    return last


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _canonicalize_jsonish_for_hash(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            str(k): _canonicalize_jsonish_for_hash(v)
            for k, v in sorted(value.items(), key=lambda kv: str(kv[0]))
        }
    if isinstance(value, list):
        return [_canonicalize_jsonish_for_hash(v) for v in value]
    if isinstance(value, tuple):
        return [_canonicalize_jsonish_for_hash(v) for v in value]
    if isinstance(value, float):
        if not (value == value) or value in (float("inf"), float("-inf")):
            return None
        out = float(f"{float(value):.{CANON_FLOAT_SIG_DIGITS}g}")
        if abs(out) < CANON_FLOAT_ZERO_EPS:
            out = 0.0
        return out
    if isinstance(value, (int, str, bool)) or value is None:
        return value
    return str(value)


def _recompute_prepare_hash(
    *,
    step_payload: dict[str, Any],
    run_summary: dict[str, Any],
    split_policy: dict[str, Any],
) -> str:
    contract = (split_policy.get("policy_contract") or {}).get("two_phase_commit_contract") or {}
    prepare_keys = [str(x) for x in (contract.get("prepare_hash_input_keys") or [])]
    required_preview_ids = [
        str(x) for x in ((split_policy.get("lineage") or {}).get("required_preview_action_policy_ids") or [])
    ]
    preview_policy_id = required_preview_ids[0] if required_preview_ids else ""
    key_values: dict[str, Any] = {
        "run_id": str(step_payload.get("appendix_c_split_run_id") or run_summary.get("appendix_c_split_run_id") or ""),
        "packet_id": str(step_payload.get("appendix_c_split_packet_id") or ""),
        "step": int(step_payload.get("normal_form_step") or 0),
        "parent_identity_id": str(step_payload.get("appendix_c_split_parent_identity_id") or ""),
        "witness_policy_id": str(step_payload.get("normal_form_witness_policy_id") or ""),
        "event_policy_id": str(step_payload.get("appendix_c_event_policy_id") or ""),
        "preview_action_policy_id": preview_policy_id,
        "seedable_action_policy_id": str(step_payload.get("appendix_c_action_policy_id") or ""),
        "instrumentation_policy_id": str(step_payload.get("appendix_c_instrumentation_policy_id") or ""),
        "split_policy_id": str(step_payload.get("appendix_c_split_policy_id") or ""),
        "split_packet_reducer_policy_id": str(step_payload.get("appendix_c_split_packet_reducer_policy_id") or ""),
        "split_sampling_cadence_policy_id": str(step_payload.get("appendix_c_split_sampling_cadence_policy_id") or ""),
        "primary_daughter_targets": step_payload.get("appendix_c_action_primary_daughter_centroids") or [],
        "support_partition_mode": str(step_payload.get("appendix_c_split_support_partition_mode") or ""),
        "parent_post_split_lifecycle": str(step_payload.get("appendix_c_split_parent_post_split_lifecycle") or ""),
        "reversibility_mode": str(step_payload.get("appendix_c_split_reversibility_mode") or ""),
    }
    ordered: dict[str, Any] = {}
    for key in prepare_keys:
        ordered[str(key)] = key_values.get(str(key))
    canonical = _canonicalize_jsonish_for_hash(ordered)
    text = json.dumps(canonical, sort_keys=False, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _focus_step(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keep = [
        "normal_form_step",
        "normal_form_witness_policy_id",
        "appendix_c_event_policy_id",
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_action_policy_id",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
        "appendix_c_action_primary_daughter_centroids",
        "appendix_c_instrumentation_policy_id",
        "appendix_c_instrumentation_status",
        "appendix_c_instrumentation_reason",
        "appendix_c_instrumentation_runtime_action",
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_acceptance_eligible",
        "appendix_c_split_enabled",
        "appendix_c_split_policy_id",
        "appendix_c_split_status",
        "appendix_c_split_reason",
        "appendix_c_split_runtime_action",
        "appendix_c_split_mode_requested",
        "appendix_c_split_execution_eligible",
        "appendix_c_split_run_id",
        "appendix_c_split_packet_id",
        "appendix_c_split_packet_reducer_policy_id",
        "appendix_c_split_sampling_cadence_policy_id",
        "appendix_c_split_sampling_cadence",
        "appendix_c_split_prepare_hash",
        "appendix_c_split_prepare_hash_rounding_contract_id",
        "appendix_c_split_prepare_hash_match_required",
        "appendix_c_split_prepare_hash_match_pass",
        "appendix_c_split_event_id",
        "appendix_c_split_parent_identity_id",
        "appendix_c_split_daughter_identity_ids",
        "appendix_c_split_daughter_count",
        "appendix_c_split_support_partition_mode",
        "appendix_c_split_support_partition_budget",
        "appendix_c_split_support_partition_budget_prepared",
        "appendix_c_split_support_partition_nonleaking",
        "appendix_c_split_reversibility_mode",
        "appendix_c_split_parent_post_split_lifecycle",
        "appendix_c_split_prepared_observer_contract_validated",
        "appendix_c_split_post_execution_observer_validated",
        "appendix_c_split_budget_projection_only",
        "appendix_c_split_prepared_support_budget_used",
        "appendix_c_split_prepared_daughter_count",
        "appendix_c_split_committed_support_budget_used",
        "appendix_c_split_committed_daughter_count",
        "appendix_c_split_fail_closed",
        "appendix_c_split_fail_closed_reason",
        "appendix_c_split_failure_uncertainty_code",
        "appendix_c_split_cumulative_support_budget_used",
        "appendix_c_split_cumulative_support_budget_cap",
        "appendix_c_split_cumulative_daughter_count",
        "appendix_c_split_cumulative_daughter_count_cap",
    ]
    return {k: step.get(k) for k in keep}


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = [
        "steps_total",
        "normal_form_witness_sampled_steps",
        "appendix_c_split_policy_id",
        "appendix_c_split_mode",
        "appendix_c_split_packet_id",
        "appendix_c_split_run_id",
        "appendix_c_split_packet_reducer_policy_id",
        "appendix_c_split_sampling_cadence_policy_id",
        "appendix_c_split_authoritative_cadence_set",
        "appendix_c_split_comparator_cadence_set",
        "appendix_c_split_escalation_only_cadence_set",
        "appendix_c_split_prepare_hash_field",
        "appendix_c_split_prepare_hash_rounding_contract_id_field",
        "appendix_c_split_prepare_hash_rounding_contract_id",
        "appendix_c_split_prepare_hash_input_keys",
        "appendix_c_split_prepare_hash_input_key_source",
        "appendix_c_split_prepare_hash_nonempty_count",
        "appendix_c_split_event_id_nonempty_count",
        "appendix_c_split_prepare_hash_digest_semantics",
        "appendix_c_split_event_id_digest_semantics",
        "appendix_c_split_prepare_hash_digest",
        "appendix_c_split_event_id_digest",
        "appendix_c_split_status_counts",
        "appendix_c_split_reason_counts",
        "appendix_c_split_status_counts_json",
        "appendix_c_split_reason_counts_json",
        "appendix_c_split_prepare_action_fraction",
        "appendix_c_split_execution_eligible_fraction",
        "appendix_c_split_execute_action_fraction",
    ]
    return {k: run.get(k) for k in keep}


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--storage-mode",
        "memory",
        "--snapshot-interval",
        "50",
        "--no-vispy",
        "--seed",
        "1",
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--appendix-c-event-enabled",
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        ACTION_POLICY_ID,
        "--appendix-c-action-policy-path",
        str(ACTION_POLICY_PATH),
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        INSTRUMENTATION_POLICY_ID,
        "--appendix-c-instrumentation-policy-path",
        str(INSTRUMENTATION_POLICY_PATH),
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        SPLIT_POLICY_ID,
        "--appendix-c-split-policy-path",
        str(SPLIT_POLICY_PATH),
    ] + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-i3")
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout + proc.stderr
    telemetry_path = _extract_telemetry_path(out)
    run_summary_raw = _read_jsonl_last(telemetry_path, "run_summary") if telemetry_path else None
    step_payload_raw = _read_jsonl_last(telemetry_path, "post_core_pre_closure") if telemetry_path else None
    error_contains = (
        case.expect_error_substring in out if case.expect_error_substring is not None else True
    )
    pass_basic = (proc.returncode == 0) if case.expect_success else (proc.returncode != 0)
    return {
        "name": case.name,
        "command": cmd,
        "returncode": int(proc.returncode),
        "expect_success": bool(case.expect_success),
        "expect_error_substring": case.expect_error_substring,
        "error_contains_expected_substring": bool(error_contains),
        "pass_basic": bool(pass_basic and error_contains),
        "telemetry_path": str(telemetry_path) if telemetry_path is not None else None,
        "run_summary": _focus_run(run_summary_raw),
        "step_payload": _focus_step(step_payload_raw),
    }


def _build_checks(cases: dict[str, dict[str, Any]]) -> tuple[dict[str, bool], dict[str, Any]]:
    split_policy = _read_json(SPLIT_POLICY_PATH)
    contract = split_policy.get("policy_contract") or {}
    two_phase = contract.get("two_phase_commit_contract") or {}
    golden = contract.get("golden_fixture_contract") or {}
    expected_prepare_hash_keys = [str(x) for x in (two_phase.get("prepare_hash_input_keys") or [])]
    required_fixture_ids = [str(x) for x in (golden.get("required_fixtures") or [])]

    prep1 = cases["prepare_authoritative_r1"]
    prep2 = cases["prepare_authoritative_r2"]
    blocked_exec = cases["execute_mode_blocked"]
    prohibited = cases["prohibited_tranche_hard_fail"]
    probe = cases["probe_non_authoritative"]
    longrun = cases["prepare_authoritative_20step"]

    rs_p1 = prep1.get("run_summary") or {}
    rs_p2 = prep2.get("run_summary") or {}
    rs_block = blocked_exec.get("run_summary") or {}
    rs_probe = probe.get("run_summary") or {}
    rs_long = longrun.get("run_summary") or {}
    sp_p1 = prep1.get("step_payload") or {}
    sp_p2 = prep2.get("step_payload") or {}
    sp_block = blocked_exec.get("step_payload") or {}
    sp_prohibited = prohibited.get("step_payload") or {}
    sp_probe = probe.get("step_payload") or {}

    checks: dict[str, bool] = {}
    checks["prepare_authoritative_r1_basic_pass"] = bool(prep1.get("pass_basic"))
    checks["prepare_authoritative_r2_basic_pass"] = bool(prep2.get("pass_basic"))
    checks["execute_mode_blocked_basic_pass"] = bool(blocked_exec.get("pass_basic"))
    checks["prohibited_tranche_hard_fail_basic_pass"] = bool(prohibited.get("pass_basic"))
    checks["probe_non_authoritative_basic_pass"] = bool(probe.get("pass_basic"))
    checks["prepare_authoritative_20step_basic_pass"] = bool(longrun.get("pass_basic"))

    checks["prepare_execution_eligible_non_mutating_pass"] = bool(
        str(sp_p1.get("appendix_c_split_status") or "") == "execution_eligible"
        and str(sp_p1.get("appendix_c_split_runtime_action") or "") == "split_execution_prepare_only"
        and bool(sp_p1.get("appendix_c_split_execution_eligible")) is True
        and bool(sp_p1.get("appendix_c_split_budget_projection_only")) is True
        and int(sp_p1.get("appendix_c_split_committed_support_budget_used") or 0) == 0
        and int(sp_p1.get("appendix_c_split_committed_daughter_count") or 0) == 0
        and int(sp_p1.get("appendix_c_split_cumulative_support_budget_used") or 0) == 0
        and int(sp_p1.get("appendix_c_split_cumulative_daughter_count") or 0) == 0
        and bool(sp_p1.get("appendix_c_split_post_execution_observer_validated")) is False
    )
    checks["continuity_records_computable_pass"] = bool(
        str(sp_p1.get("appendix_c_split_event_id") or "") != ""
        and str(sp_p1.get("appendix_c_split_parent_identity_id") or "") != ""
        and isinstance(sp_p1.get("appendix_c_split_daughter_identity_ids"), list)
        and len(sp_p1.get("appendix_c_split_daughter_identity_ids") or []) == 2
        and int(sp_p1.get("appendix_c_split_daughter_count") or 0) == 2
    )
    checks["support_partition_records_computable_pass"] = bool(
        str(sp_p1.get("appendix_c_split_support_partition_mode") or "") != ""
        and isinstance(sp_p1.get("appendix_c_split_support_partition_budget"), dict)
        and isinstance(sp_p1.get("appendix_c_split_support_partition_budget_prepared"), dict)
        and int((sp_p1.get("appendix_c_split_support_partition_budget") or {}).get("used") or 0) == 0
        and int((sp_p1.get("appendix_c_split_support_partition_budget") or {}).get("cap") or 0) == 2
        and int((sp_p1.get("appendix_c_split_support_partition_budget_prepared") or {}).get("used") or 0) == 2
        and int((sp_p1.get("appendix_c_split_support_partition_budget_prepared") or {}).get("cap") or 0) == 2
        and bool(sp_p1.get("appendix_c_split_support_partition_nonleaking")) is True
    )
    checks["prepare_hash_deterministic_pass"] = bool(
        str(sp_p1.get("appendix_c_split_prepare_hash") or "")
        == str(sp_p2.get("appendix_c_split_prepare_hash") or "")
        and str(sp_p1.get("appendix_c_split_event_id") or "")
        == str(sp_p2.get("appendix_c_split_event_id") or "")
        and str(rs_p1.get("appendix_c_split_prepare_hash_digest") or "")
        == str(rs_p2.get("appendix_c_split_prepare_hash_digest") or "")
        and str(rs_p1.get("appendix_c_split_event_id_digest") or "")
        == str(rs_p2.get("appendix_c_split_event_id_digest") or "")
    )
    checks["prepare_hash_contract_policy_pinned_pass"] = bool(
        rs_p1.get("appendix_c_split_prepare_hash_input_keys") == expected_prepare_hash_keys
        and str(rs_p1.get("appendix_c_split_prepare_hash_rounding_contract_id") or "")
        == str(two_phase.get("prepare_hash_rounding_contract_id") or "")
        and str(rs_p1.get("appendix_c_split_prepare_hash_input_key_source") or "")
        == "policy_contract.two_phase_commit_contract.prepare_hash_input_keys"
    )

    recomputed_p1 = _recompute_prepare_hash(
        step_payload=sp_p1,
        run_summary=rs_p1,
        split_policy=split_policy,
    )
    recomputed_p2 = _recompute_prepare_hash(
        step_payload=sp_p2,
        run_summary=rs_p2,
        split_policy=split_policy,
    )
    checks["canonical_hash_contract_parity_pass"] = bool(
        str(sp_p1.get("appendix_c_split_prepare_hash") or "") == recomputed_p1
        and str(sp_p2.get("appendix_c_split_prepare_hash") or "") == recomputed_p2
        and bool(two_phase.get("canonical_key_order_required")) is True
        and bool(two_phase.get("forbid_clock_random_device_order_inputs")) is True
    )
    checks["execute_split_blocked_unless_prepare_hash_match_pass"] = bool(
        str(sp_block.get("appendix_c_split_status") or "none") == "none"
        and str(sp_block.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(sp_block.get("appendix_c_split_fail_closed")) is True
        and str(sp_block.get("appendix_c_split_fail_closed_reason") or "")
        in {"prepare_mode_required", "expected_prepare_hash_missing"}
        and bool(sp_block.get("appendix_c_split_prepare_hash_match_required")) is True
        and bool(sp_block.get("appendix_c_split_prepare_hash_match_pass")) is False
    )
    checks["execute_policy_id_mismatch_block_contract_pinned_pass"] = bool(
        bool(two_phase.get("execute_block_if_policy_ids_differ_from_prepare")) is True
    )
    checks["fail_closed_downgrade_to_seedable_or_preview_pass"] = bool(
        str(sp_block.get("appendix_c_split_status") or "none") == "none"
        and str(sp_block.get("appendix_c_action_status") or "none")
        in {"bifurcation_seedable_only", "bifurcation_preview_only"}
        and str(sp_block.get("appendix_c_action_runtime_action") or "none")
        in {"bifurcation_seedable_only", "bifurcation_preview_only"}
    )
    checks["legacy_probe_non_authoritative_execution_eligibility_pass"] = bool(
        str(sp_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
        and bool(sp_probe.get("appendix_c_instrumentation_acceptance_eligible")) is False
        and str(sp_probe.get("appendix_c_split_status") or "none") == "none"
        and bool(sp_probe.get("appendix_c_split_execution_eligible")) is False
    )
    checks["empty_digest_semantics_for_no_prepare_artifacts_pass"] = bool(
        str(rs_block.get("appendix_c_split_prepare_hash_digest") or "") == ""
        and str(rs_block.get("appendix_c_split_event_id_digest") or "") == ""
        and int(rs_block.get("appendix_c_split_prepare_hash_nonempty_count") or 0) == 0
        and int(rs_block.get("appendix_c_split_event_id_nonempty_count") or 0) == 0
        and str((prohibited.get("run_summary") or {}).get("appendix_c_split_prepare_hash_digest") or "") == ""
        and str((prohibited.get("run_summary") or {}).get("appendix_c_split_event_id_digest") or "") == ""
    )
    checks["prepare_only_multistep_sampled_consistency_pass"] = bool(
        int(rs_long.get("steps_total") or 0) == 20
        and int(rs_long.get("normal_form_witness_sampled_steps") or 0) == 3
        and int((rs_long.get("appendix_c_split_status_counts") or {}).get("execution_eligible") or 0) == 1
        and int((rs_long.get("appendix_c_split_status_counts") or {}).get("none") or 0) == 19
        and float(rs_long.get("appendix_c_split_prepare_action_fraction") or 0.0) == 0.05
    )

    expected_required_fixtures = [
        "execution_eligible_prepare_only_positive",
        "split_executed",
        "downgraded_seedable_only",
        "prohibited_tranche_hard_fail",
    ]
    fixture_coverage = {
        "execution_eligible_prepare_only_positive": bool(
            str(sp_p1.get("appendix_c_split_status") or "") == "execution_eligible"
        ),
        "split_executed": "synthetic_fixture_placeholder_for_i4_execution_path",
        "downgraded_seedable_only": bool(
            str(sp_block.get("appendix_c_split_status") or "none") == "none"
            and str(sp_block.get("appendix_c_action_status") or "none")
            in {"bifurcation_seedable_only", "bifurcation_preview_only"}
        ),
        "prohibited_tranche_hard_fail": bool(
            str(sp_prohibited.get("appendix_c_split_status") or "none") == "none"
            and bool(sp_prohibited.get("appendix_c_split_fail_closed")) is True
        ),
    }
    checks["golden_transition_fixture_contract_pass"] = bool(
        bool(golden.get("required")) is True
        and required_fixture_ids == expected_required_fixtures
        and bool(fixture_coverage["execution_eligible_prepare_only_positive"]) is True
        and bool(fixture_coverage["downgraded_seedable_only"]) is True
        and bool(fixture_coverage["prohibited_tranche_hard_fail"]) is True
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    extras = {
        "prepare_hash_recomputed_r1": recomputed_p1,
        "prepare_hash_recomputed_r2": recomputed_p2,
        "golden_fixture_coverage": fixture_coverage,
    }
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 I3 Prepare-Only Execution Validation",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- all_pass: `{summary['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(["", "## Cases", ""])
    for case in summary["cases"]:
        lines.append(
            f"- `{case['name']}`: rc={case['returncode']} pass_basic={case['pass_basic']} "
            f"telemetry={case['telemetry_path'] or 'none'}"
        )
    lines.extend(["", "## Golden Fixture Coverage", ""])
    for key, value in (summary.get("extras", {}).get("golden_fixture_coverage") or {}).items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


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


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    case_defs = [
        CaseDef(
            name="prepare_authoritative_r1",
            extra_args=[
                "--headless-steps",
                "20",
                "--normal-form-witness-every-n-steps",
                "10",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
                "--appendix-c-split-mode",
                "split_execution_prepare_only",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="prepare_authoritative_r2",
            extra_args=[
                "--headless-steps",
                "20",
                "--normal-form-witness-every-n-steps",
                "10",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
                "--appendix-c-split-mode",
                "split_execution_prepare_only",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="execute_mode_blocked",
            extra_args=[
                "--headless-steps",
                "20",
                "--normal-form-witness-every-n-steps",
                "10",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
                "--appendix-c-split-mode",
                "execute_split",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="prohibited_tranche_hard_fail",
            extra_args=[
                "--headless-steps",
                "1",
                "--normal-form-witness-every-n-steps",
                "10",
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-packet-id",
                NEGATIVE_PACKET,
                "--appendix-c-split-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
                "--appendix-c-split-mode",
                "split_execution_prepare_only",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="probe_non_authoritative",
            extra_args=[
                "--headless-steps",
                "1",
                "--normal-form-witness-every-n-steps",
                "5",
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-packet-id",
                NEGATIVE_PACKET,
                "--appendix-c-split-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "comparator_probe",
                "--appendix-c-split-mode",
                "split_execution_prepare_only",
            ],
            expect_success=True,
        ),
        CaseDef(
            name="prepare_authoritative_20step",
            extra_args=[
                "--headless-steps",
                "20",
                "--normal-form-witness-every-n-steps",
                "10",
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-instrumentation-validation-path",
                "authoritative_acceptance",
                "--appendix-c-split-mode",
                "split_execution_prepare_only",
            ],
            expect_success=True,
        ),
    ]

    case_results = [_run_case(case) for case in case_defs]
    case_map = {row["name"]: row for row in case_results}
    checks, extras = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i3_prepare_only_execution_validation",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "split_policy_path": _rel(SPLIT_POLICY_PATH),
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "seedable_action_policy_path": _rel(ACTION_POLICY_PATH),
            "seedable_action_policy_sha256": _sha256(ACTION_POLICY_PATH),
            "instrumentation_policy_path": _rel(INSTRUMENTATION_POLICY_PATH),
            "instrumentation_policy_sha256": _sha256(INSTRUMENTATION_POLICY_PATH),
        },
        "checks": checks,
        "extras": extras,
        "cases": case_results,
    }

    summary_json = reports / "p22_i3_prepare_only_execution_validation_summary_v1.json"
    summary_md = reports / "p22_i3_prepare_only_execution_validation_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i3_prepare_only_execution_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
