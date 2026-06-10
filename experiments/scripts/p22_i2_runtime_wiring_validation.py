#!/usr/bin/env python3
"""Appendix I-A I2 runtime split-field wiring validation."""

from __future__ import annotations

import argparse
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

SUMMARY_SCHEMA_ID = "p22_i2_runtime_wiring_validation_summary_v1"
POLICY_ID = "p22_i2_runtime_wiring_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S099-e050-i16-appendixia-i2-runtime-wiring-2026-03-21-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
NEGATIVE_PACKET = "negative_control::cell1"

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--headless-steps",
    "20",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "10",
    "--no-vispy",
    "--seed",
    "1",
    "--normal-form-witness-enabled",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--normal-form-witness-every-n-steps",
    "10",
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
    "--appendix-c-instrumentation-validation-path",
    "authoritative_acceptance",
]

SPLIT_STEP_KEYS = [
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
    "appendix_c_split_validation_path",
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
    "appendix_c_split_classification_determinism_pass",
    "appendix_c_split_semantic_projection_determinism_pass",
    "appendix_c_split_lower_layer_truth_non_override_pass",
]

SPLIT_RUN_KEYS = [
    "appendix_c_split_enabled",
    "appendix_c_split_policy_id",
    "appendix_c_split_policy_path",
    "appendix_c_split_policy_sha256",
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
    "appendix_c_split_status_counts_json",
    "appendix_c_split_reason_counts_json",
    "appendix_c_split_prepare_hash_nonempty_count",
    "appendix_c_split_event_id_nonempty_count",
    "appendix_c_split_prepare_hash_digest_semantics",
    "appendix_c_split_event_id_digest_semantics",
    "appendix_c_split_prepare_hash_digest",
    "appendix_c_split_event_id_digest",
]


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


def _read_jsonl_rows(path: Path, stage: str) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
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
                rows.append(payload)
    return rows


def _split_status_rank(status: str) -> int:
    order = {
        "none": 0,
        "candidate": 1,
        "preview_only": 2,
        "seedable_only": 3,
        "execution_eligible": 4,
        "split_executed": 5,
    }
    return int(order.get(status, -1))


def _select_decisive_split_step(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not rows:
        return None
    return max(
        rows,
        key=lambda row: (
            _split_status_rank(str(row.get("appendix_c_split_status") or "none")),
            int(bool(row.get("appendix_c_split_fail_closed"))),
            int(row.get("normal_form_step") or row.get("step") or 0),
        ),
    )


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _focus_step(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keep = list(SPLIT_STEP_KEYS) + [
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
        "appendix_c_instrumentation_status",
        "appendix_c_instrumentation_reason",
        "appendix_c_instrumentation_runtime_action",
    ]
    return {k: step.get(k) for k in keep}


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = list(SPLIT_RUN_KEYS) + [
        "shadow_partition_policy_id",
        "shadow_split_semantics",
        "appendix_c_event_status_counts_json",
        "appendix_c_event_reason_counts_json",
        "appendix_c_action_status_counts_json",
        "appendix_c_action_reason_counts_json",
        "appendix_c_instrumentation_status_counts_json",
        "appendix_c_instrumentation_reason_counts_json",
    ]
    return {k: run.get(k) for k in keep}


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = COMMON_ARGS + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-i2")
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
    run_summary = _read_jsonl_last(telemetry_path, "run_summary") if telemetry_path else None
    sampled_rows = _read_jsonl_rows(telemetry_path, "post_core_pre_closure") if telemetry_path else []
    step_payload = _select_decisive_split_step(sampled_rows)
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
        "run_summary": _focus_run(run_summary),
        "step_payload": _focus_step(step_payload),
        "sampled_row_count": int(len(sampled_rows)),
    }


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    split_policy = _read_json(SPLIT_POLICY_PATH)
    two_phase_contract = (split_policy.get("policy_contract") or {}).get("two_phase_commit_contract") or {}
    expected_prepare_hash_keys = [
        str(x) for x in (two_phase_contract.get("prepare_hash_input_keys") or [])
    ]

    baseline = cases["split_disabled_baseline"]
    auth1 = cases["split_enabled_authoritative_r1"]
    auth2 = cases["split_enabled_authoritative_r2"]
    negative = cases["split_enabled_negative_control"]
    execute_mode = cases["split_enabled_execute_mode_blocked"]

    rs_base = baseline.get("run_summary") or {}
    rs_auth1 = auth1.get("run_summary") or {}
    rs_auth2 = auth2.get("run_summary") or {}
    rs_negative = negative.get("run_summary") or {}
    rs_execute = execute_mode.get("run_summary") or {}
    sp_base = baseline.get("step_payload") or {}
    sp_auth1 = auth1.get("step_payload") or {}
    sp_auth2 = auth2.get("step_payload") or {}
    sp_negative = negative.get("step_payload") or {}
    sp_execute = execute_mode.get("step_payload") or {}

    checks: dict[str, bool] = {}
    checks["baseline_case_basic_pass"] = bool(baseline.get("pass_basic"))
    checks["authoritative_r1_case_basic_pass"] = bool(auth1.get("pass_basic"))
    checks["authoritative_r2_case_basic_pass"] = bool(auth2.get("pass_basic"))
    checks["negative_control_case_basic_pass"] = bool(negative.get("pass_basic"))
    checks["execute_mode_blocked_case_pass"] = bool(
        execute_mode.get("pass_basic")
        and str(sp_execute.get("appendix_c_split_status") or "none") == "none"
        and str(sp_execute.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(sp_execute.get("appendix_c_split_fail_closed")) is True
        and str(sp_execute.get("appendix_c_split_fail_closed_reason") or "")
        in {"prepare_mode_required", "expected_prepare_hash_missing"}
    )

    checks["split_fields_emitted_pass"] = bool(
        all(k in sp_auth1 for k in SPLIT_STEP_KEYS)
        and all(k in rs_auth1 for k in SPLIT_RUN_KEYS)
        and str(sp_auth1.get("appendix_c_split_policy_id") or "") == SPLIT_POLICY_ID
        and str(rs_auth1.get("appendix_c_split_policy_id") or "") == SPLIT_POLICY_ID
    )
    checks["prepare_only_status_and_action_pass"] = bool(
        str(sp_auth1.get("appendix_c_split_status") or "") == "execution_eligible"
        and str(sp_auth1.get("appendix_c_split_runtime_action") or "") == "split_execution_prepare_only"
        and bool(sp_auth1.get("appendix_c_split_execution_eligible")) is True
        and bool(sp_auth1.get("appendix_c_split_prepare_hash_match_required")) is True
        and bool(sp_auth1.get("appendix_c_split_prepare_hash_match_pass")) is True
        and str(sp_auth1.get("appendix_c_split_prepare_hash") or "") != ""
        and str(sp_auth1.get("appendix_c_split_event_id") or "") != ""
        and int(sp_auth1.get("appendix_c_split_daughter_count") or 0) == 2
    )
    checks["prepare_budget_projection_vs_commit_pass"] = bool(
        bool(sp_auth1.get("appendix_c_split_budget_projection_only")) is True
        and int(sp_auth1.get("appendix_c_split_prepared_support_budget_used") or 0) == 2
        and int(sp_auth1.get("appendix_c_split_prepared_daughter_count") or 0) == 2
        and int(sp_auth1.get("appendix_c_split_committed_support_budget_used") or 0) == 0
        and int(sp_auth1.get("appendix_c_split_committed_daughter_count") or 0) == 0
        and int(sp_auth1.get("appendix_c_split_cumulative_support_budget_used") or 0) == 0
        and int(sp_auth1.get("appendix_c_split_cumulative_daughter_count") or 0) == 0
    )
    checks["prepare_vs_post_execution_observer_naming_pass"] = bool(
        bool(sp_auth1.get("appendix_c_split_prepared_observer_contract_validated")) is True
        and bool(sp_auth1.get("appendix_c_split_post_execution_observer_validated")) is False
    )
    checks["prepare_hash_and_event_id_determinism_pass"] = bool(
        str(sp_auth1.get("appendix_c_split_prepare_hash") or "")
        == str(sp_auth2.get("appendix_c_split_prepare_hash") or "")
        and str(sp_auth1.get("appendix_c_split_event_id") or "")
        == str(sp_auth2.get("appendix_c_split_event_id") or "")
        and str(rs_auth1.get("appendix_c_split_prepare_hash_digest") or "")
        == str(rs_auth2.get("appendix_c_split_prepare_hash_digest") or "")
        and str(rs_auth1.get("appendix_c_split_event_id_digest") or "")
        == str(rs_auth2.get("appendix_c_split_event_id_digest") or "")
    )
    checks["split_layer_additive_non_override_pass"] = bool(
        str(sp_base.get("appendix_c_event_status") or "") == str(sp_auth1.get("appendix_c_event_status") or "")
        and str(sp_base.get("appendix_c_event_reason") or "") == str(sp_auth1.get("appendix_c_event_reason") or "")
        and str(sp_base.get("appendix_c_event_runtime_action") or "")
        == str(sp_auth1.get("appendix_c_event_runtime_action") or "")
        and str(sp_base.get("appendix_c_action_status") or "") == str(sp_auth1.get("appendix_c_action_status") or "")
        and str(sp_base.get("appendix_c_action_reason") or "") == str(sp_auth1.get("appendix_c_action_reason") or "")
        and str(sp_base.get("appendix_c_action_runtime_action") or "")
        == str(sp_auth1.get("appendix_c_action_runtime_action") or "")
        and str(sp_base.get("appendix_c_instrumentation_status") or "")
        == str(sp_auth1.get("appendix_c_instrumentation_status") or "")
        and str(rs_base.get("shadow_partition_policy_id") or "")
        == str(rs_auth1.get("shadow_partition_policy_id") or "")
        and str(rs_base.get("shadow_split_semantics") or "") == str(rs_auth1.get("shadow_split_semantics") or "")
    )
    checks["negative_control_fail_closed_pass"] = bool(
        str(sp_negative.get("appendix_c_split_status") or "none") == "none"
        and str(sp_negative.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(sp_negative.get("appendix_c_split_fail_closed")) is True
    )
    checks["empty_digest_semantics_for_no_prepare_artifacts_pass"] = bool(
        str(rs_base.get("appendix_c_split_prepare_hash_digest") or "") == ""
        and str(rs_base.get("appendix_c_split_event_id_digest") or "") == ""
        and int(rs_base.get("appendix_c_split_prepare_hash_nonempty_count") or 0) == 0
        and int(rs_base.get("appendix_c_split_event_id_nonempty_count") or 0) == 0
        and str(rs_execute.get("appendix_c_split_prepare_hash_digest") or "") == ""
        and str(rs_execute.get("appendix_c_split_event_id_digest") or "") == ""
        and int(rs_execute.get("appendix_c_split_prepare_hash_nonempty_count") or 0) == 0
        and int(rs_execute.get("appendix_c_split_event_id_nonempty_count") or 0) == 0
    )
    checks["prepare_hash_input_keys_single_source_pass"] = bool(
        rs_auth1.get("appendix_c_split_prepare_hash_input_keys") == expected_prepare_hash_keys
        and rs_auth2.get("appendix_c_split_prepare_hash_input_keys") == expected_prepare_hash_keys
        and str(rs_auth1.get("appendix_c_split_prepare_hash_input_key_source") or "")
        == "policy_contract.two_phase_commit_contract.prepare_hash_input_keys"
    )
    checks["policy_pins_and_cadence_role_pass"] = bool(
        str(rs_auth1.get("appendix_c_split_packet_reducer_policy_id") or "")
        == "p22_appendix_c_split_packet_reducer_policy_v1"
        and str(rs_auth1.get("appendix_c_split_sampling_cadence_policy_id") or "")
        == "p22_appendix_c_split_sampling_cadence_policy_v1"
        and rs_auth1.get("appendix_c_split_authoritative_cadence_set") == [10]
        and rs_auth1.get("appendix_c_split_comparator_cadence_set") == [5]
        and rs_auth1.get("appendix_c_split_escalation_only_cadence_set") == [1]
        and int(sp_auth1.get("appendix_c_split_sampling_cadence") or 0) == 10
    )
    checks["non_override_and_determinism_flags_pass"] = bool(
        bool(sp_auth1.get("appendix_c_split_classification_determinism_pass")) is True
        and bool(sp_auth1.get("appendix_c_split_semantic_projection_determinism_pass")) is True
        and bool(sp_auth1.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
        and bool(sp_auth2.get("appendix_c_split_classification_determinism_pass")) is True
        and bool(sp_auth2.get("appendix_c_split_semantic_projection_determinism_pass")) is True
        and bool(sp_auth2.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 I2 Runtime Wiring Validation",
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
    return __import__("hashlib").sha256(path.read_bytes()).hexdigest()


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
            name="split_disabled_baseline",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
            ],
            expect_success=True,
        ),
        CaseDef(
            name="split_enabled_authoritative_r1",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                SPLIT_POLICY_ID,
                "--appendix-c-split-policy-path",
                str(SPLIT_POLICY_PATH),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="split_enabled_authoritative_r2",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                SPLIT_POLICY_ID,
                "--appendix-c-split-policy-path",
                str(SPLIT_POLICY_PATH),
            ],
            expect_success=True,
        ),
        CaseDef(
            name="split_enabled_negative_control",
            extra_args=[
                "--appendix-c-event-regime-label",
                "negative_control",
                "--appendix-c-action-packet-id",
                NEGATIVE_PACKET,
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                SPLIT_POLICY_ID,
                "--appendix-c-split-policy-path",
                str(SPLIT_POLICY_PATH),
                "--appendix-c-split-packet-id",
                STABLE_PACKET,
            ],
            expect_success=True,
        ),
        CaseDef(
            name="split_enabled_execute_mode_blocked",
            extra_args=[
                "--appendix-c-event-regime-label",
                "routeb_legible_split_support",
                "--appendix-c-action-packet-id",
                STABLE_PACKET,
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                SPLIT_POLICY_ID,
                "--appendix-c-split-policy-path",
                str(SPLIT_POLICY_PATH),
                "--appendix-c-split-mode",
                "execute_split",
            ],
            expect_success=True,
        ),
    ]

    case_results = [_run_case(case) for case in case_defs]
    case_map = {row["name"]: row for row in case_results}
    checks = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i2_runtime_wiring_validation",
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
        "cases": case_results,
    }

    summary_json = reports / "p22_i2_runtime_wiring_validation_summary_v1.json"
    summary_md = reports / "p22_i2_runtime_wiring_validation_summary_v1.md"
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
            "phase": "appendix_ia_i2_runtime_wiring_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
