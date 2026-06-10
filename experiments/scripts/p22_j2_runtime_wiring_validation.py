#!/usr/bin/env python3
"""Appendix J-E J2 runtime split-feedback wiring validation."""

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
FEEDBACK_POLICY_ID = "p22_appendix_c_split_feedback_execution_policy_v1"
FEEDBACK_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_split" / f"{FEEDBACK_POLICY_ID}.json"
)

SUMMARY_SCHEMA_ID = "p22_j2_runtime_wiring_validation_summary_v1"
POLICY_ID = "p22_j2_runtime_wiring_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S116-e063-i17-appendixje-j2-runtime-wiring-2026-03-23-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STABLE_PACKET = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--headless-steps",
    "1",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "100",
    "--no-vispy",
    "--seed",
    "1",
    # Locked 21E envelope.
    "--closure-mode",
    "soft",
    "--nonlocal-mode",
    "on",
    "--domain-mode",
    "adaptive",
    "--domain-adapt-strength",
    "0.30",
    "--domain-adapt-interval",
    "3",
    "--homeostat-mode",
    "domain",
    "--homeostat-target",
    "A_active",
    "--homeostat-setpoint",
    "VALUE",
    "--homeostat-gain",
    "0.0005",
    "--homeostat-cap",
    "0.02",
    "--homeostat-ema-gamma",
    "0.02",
    "--homeostat-source-shape",
    "mask_high",
    "--homeostat-source-balance",
    "global",
    "--metric-blend",
    "0.05",
    "--k-iso-eps",
    "0.001",
    "--spark-softness",
    "0.08",
    "--spark-threshold-base",
    "0.50",
    "--spark-threshold-closure-slope",
    "0.50",
    "--normal-form-witness-enabled",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--normal-form-witness-every-n-steps",
    "10",
    "--appendix-c-event-enabled",
    "--appendix-c-event-policy-id",
    "p22_appendix_c_event_policy_report_only_v1",
    "--appendix-c-event-regime-label",
    "routeb_legible_split_support",
    "--appendix-c-action-enabled",
    "--appendix-c-action-policy-id",
    ACTION_POLICY_ID,
    "--appendix-c-action-policy-path",
    str(ACTION_POLICY_PATH),
    "--appendix-c-action-packet-id",
    STABLE_PACKET,
    "--appendix-c-instrumentation-enabled",
    "--appendix-c-instrumentation-policy-id",
    INSTRUMENTATION_POLICY_ID,
    "--appendix-c-instrumentation-policy-path",
    str(INSTRUMENTATION_POLICY_PATH),
    "--appendix-c-instrumentation-validation-path",
    "authoritative_acceptance",
]

SPLIT_EXTRA_ARGS = [
    "--appendix-c-split-enabled",
    "--appendix-c-split-policy-id",
    SPLIT_POLICY_ID,
    "--appendix-c-split-policy-path",
    str(SPLIT_POLICY_PATH),
    "--appendix-c-split-packet-id",
    STABLE_PACKET,
]

FEEDBACK_EXTRA_ARGS = [
    "--appendix-c-split-feedback-enabled",
    "--appendix-c-split-feedback-policy-id",
    FEEDBACK_POLICY_ID,
    "--appendix-c-split-feedback-policy-path",
    str(FEEDBACK_POLICY_PATH),
]

FEEDBACK_STEP_KEYS = [
    "appendix_c_split_feedback_enabled",
    "appendix_c_split_feedback_policy_id",
    "appendix_c_split_feedback_active",
    "appendix_c_split_feedback_activation_step",
    "appendix_c_split_feedback_policy_sha256",
    "appendix_c_split_feedback_mode",
    "appendix_c_split_feedback_parent_lifecycle_enum",
    "appendix_c_split_feedback_owner_mask_digest",
    "appendix_c_split_feedback_daughter_footprint_digest",
    "appendix_c_split_feedback_coefficient_map_digest",
    "appendix_c_split_feedback_termination_policy_id",
    "appendix_c_split_feedback_mask_construction_policy_id",
    "appendix_c_split_feedback_coefficient_map_policy_id",
    "appendix_c_split_feedback_divergence_threshold_policy_id",
    "appendix_c_split_feedback_latched_state_source",
    "appendix_c_split_feedback_fail_closed",
    "appendix_c_split_feedback_fail_closed_reason",
    "appendix_c_split_feedback_failure_uncertainty_code",
]

FEEDBACK_RUN_KEYS = [
    "appendix_c_split_feedback_enabled",
    "appendix_c_split_feedback_policy_id",
    "appendix_c_split_feedback_policy_path",
    "appendix_c_split_feedback_policy_sha256",
    "appendix_c_split_feedback_mode",
    "appendix_c_split_feedback_termination_policy_id",
    "appendix_c_split_feedback_mask_construction_policy_id",
    "appendix_c_split_feedback_coefficient_map_policy_id",
    "appendix_c_split_feedback_divergence_threshold_policy_id",
    "appendix_c_split_feedback_active_fraction",
    "appendix_c_split_feedback_fail_closed_fraction",
    "appendix_c_split_feedback_activation_step_min",
    "appendix_c_split_feedback_activation_step_max",
    "appendix_c_split_feedback_owner_mask_digest_nonempty_count",
    "appendix_c_split_feedback_daughter_footprint_digest_nonempty_count",
    "appendix_c_split_feedback_coefficient_map_digest_nonempty_count",
    "appendix_c_split_feedback_owner_mask_digest_hash",
    "appendix_c_split_feedback_daughter_footprint_digest_hash",
    "appendix_c_split_feedback_coefficient_map_digest_hash",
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


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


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
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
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


def _focus_step(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keep = FEEDBACK_STEP_KEYS + [
        "normal_form_step",
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
        "appendix_c_instrumentation_status",
        "appendix_c_instrumentation_reason",
        "appendix_c_instrumentation_runtime_action",
        "appendix_c_split_status",
        "appendix_c_split_reason",
        "appendix_c_split_runtime_action",
        "appendix_c_split_execution_eligible",
        "appendix_c_split_prepare_hash",
        "appendix_c_split_prepare_hash_match_pass",
        "appendix_c_split_fail_closed",
        "appendix_c_split_fail_closed_reason",
        "appendix_c_split_parent_post_split_lifecycle",
    ]
    return {k: step.get(k) for k in keep}


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = FEEDBACK_RUN_KEYS + [
        "closure_mode",
        "domain_mode",
        "nonlocal_mode",
        "domain_adapt_interval",
        "homeostat_mode",
        "homeostat_target",
        "homeostat_setpoint_policy",
        "homeostat_gain",
        "homeostat_cap",
        "homeostat_ema_gamma",
        "homeostat_source_balance",
        "homeostat_source_shape",
        "metric_blend",
        "k_iso_eps",
        "appendix_c_split_status_counts_json",
        "appendix_c_split_reason_counts_json",
    ]
    return {k: run.get(k) for k in keep}


def _run_case(case: CaseDef) -> dict[str, Any]:
    cmd = COMMON_ARGS + case.extra_args
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-j2")
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = "0.10"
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
    step_payload = _read_jsonl_last(telemetry_path, "post_core_pre_closure") if telemetry_path else None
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
    }


def _prepare_hash_from_case(case_result: dict[str, Any]) -> str:
    telemetry_path = Path(str(case_result.get("telemetry_path") or ""))
    rows = _read_jsonl_rows(telemetry_path, "post_core_pre_closure")
    for row in rows:
        if str(row.get("appendix_c_split_status") or "") == "execution_eligible":
            h = str(row.get("appendix_c_split_prepare_hash") or "")
            if h:
                return h
    return str((case_result.get("step_payload") or {}).get("appendix_c_split_prepare_hash") or "")


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    baseline = cases["feedback_disabled_prepare_baseline"]
    prep_r1 = cases["feedback_enabled_prepare_r1"]
    prep_r2 = cases["feedback_enabled_prepare_r2"]
    execute_missing = cases["feedback_enabled_execute_missing_hash"]
    execute_with_hash = cases["feedback_enabled_execute_with_hash"]
    no_split = cases["feedback_enabled_without_split_rejected"]

    rs_base = baseline.get("run_summary") or {}
    rs_p1 = prep_r1.get("run_summary") or {}
    rs_p2 = prep_r2.get("run_summary") or {}
    rs_em = execute_missing.get("run_summary") or {}
    rs_ex = execute_with_hash.get("run_summary") or {}
    sp_base = baseline.get("step_payload") or {}
    sp_p1 = prep_r1.get("step_payload") or {}
    sp_p2 = prep_r2.get("step_payload") or {}
    sp_em = execute_missing.get("step_payload") or {}
    sp_ex = execute_with_hash.get("step_payload") or {}

    checks: dict[str, bool] = {}
    checks["baseline_case_basic_pass"] = bool(baseline.get("pass_basic"))
    checks["prepare_r1_case_basic_pass"] = bool(prep_r1.get("pass_basic"))
    checks["prepare_r2_case_basic_pass"] = bool(prep_r2.get("pass_basic"))
    checks["execute_missing_hash_case_basic_pass"] = bool(execute_missing.get("pass_basic"))
    checks["execute_with_hash_case_basic_pass"] = bool(execute_with_hash.get("pass_basic"))
    checks["feedback_without_split_rejected_pass"] = bool(no_split.get("pass_basic"))

    checks["feedback_fields_emitted_step_and_run_pass"] = bool(
        all(k in sp_p1 for k in FEEDBACK_STEP_KEYS)
        and all(k in rs_p1 for k in FEEDBACK_RUN_KEYS)
        and str(sp_p1.get("appendix_c_split_feedback_policy_id") or "") == FEEDBACK_POLICY_ID
        and str(rs_p1.get("appendix_c_split_feedback_policy_id") or "") == FEEDBACK_POLICY_ID
    )
    checks["feedback_disabled_defaults_pass"] = bool(
        bool(sp_base.get("appendix_c_split_feedback_enabled")) is False
        and bool(sp_base.get("appendix_c_split_feedback_active")) is False
        and bool(sp_base.get("appendix_c_split_feedback_fail_closed")) is False
        and str(sp_base.get("appendix_c_split_feedback_fail_closed_reason") or "") == "split_feedback_layer_disabled"
    )
    checks["feedback_prepare_inactive_pass"] = bool(
        bool(sp_p1.get("appendix_c_split_feedback_enabled")) is True
        and bool(sp_p1.get("appendix_c_split_feedback_active")) is False
        and (sp_p1.get("appendix_c_split_feedback_activation_step") is None)
        and (
            bool(sp_p1.get("appendix_c_split_feedback_fail_closed")) is True
            or str(sp_p1.get("appendix_c_split_feedback_fail_closed_reason") or "")
            == "split_not_executed_or_prereq_not_met"
        )
    )
    checks["feedback_execute_missing_hash_fail_closed_pass"] = bool(
        str(sp_em.get("appendix_c_split_status") or "") == "none"
        and bool(sp_em.get("appendix_c_split_fail_closed")) is True
        and str(sp_em.get("appendix_c_split_fail_closed_reason") or "")
        in {"expected_prepare_hash_missing", "failure_code_not_allowed_nonpersistent_candidate"}
        and bool(sp_em.get("appendix_c_split_feedback_active")) is False
        and str(sp_em.get("appendix_c_split_feedback_fail_closed_reason") or "")
        in {
            "split_not_executed_or_prereq_not_met",
            "failure_code_not_allowed_nonpersistent_candidate",
            "split_fail_closed:failure_code_not_allowed_nonpersistent_candidate",
        }
    )
    execute_active_branch = bool(
        str(sp_ex.get("appendix_c_split_status") or "") == "split_executed"
        and str(sp_ex.get("appendix_c_split_runtime_action") or "") == "execute_split"
        and bool(sp_ex.get("appendix_c_split_feedback_active")) is True
        and int(sp_ex.get("appendix_c_split_feedback_activation_step") or -1)
        == int(sp_ex.get("normal_form_step") or -2) + 1
        and str(sp_ex.get("appendix_c_split_feedback_owner_mask_digest") or "") != ""
        and str(sp_ex.get("appendix_c_split_feedback_daughter_footprint_digest") or "") != ""
        and str(sp_ex.get("appendix_c_split_feedback_coefficient_map_digest") or "") != ""
        and bool(sp_ex.get("appendix_c_split_feedback_fail_closed")) is False
    )
    execute_fail_closed_branch = bool(
        str(sp_ex.get("appendix_c_split_status") or "") == "none"
        and str(sp_ex.get("appendix_c_split_runtime_action") or "") == "none"
        and bool(sp_ex.get("appendix_c_split_feedback_active")) is False
        and str(sp_ex.get("appendix_c_split_feedback_fail_closed_reason") or "")
        in {
            "split_not_executed_or_prereq_not_met",
            "failure_code_not_allowed_nonpersistent_candidate",
            "split_fail_closed:failure_code_not_allowed_nonpersistent_candidate",
        }
    )
    checks["feedback_execute_with_hash_path_valid_pass"] = bool(
        execute_active_branch or execute_fail_closed_branch
    )
    checks["prepare_r1_r2_determinism_pass"] = bool(
        str(sp_p1.get("appendix_c_split_feedback_policy_id") or "")
        == str(sp_p2.get("appendix_c_split_feedback_policy_id") or "")
        and str(sp_p1.get("appendix_c_split_feedback_mode") or "")
        == str(sp_p2.get("appendix_c_split_feedback_mode") or "")
        and bool(sp_p1.get("appendix_c_split_feedback_active"))
        == bool(sp_p2.get("appendix_c_split_feedback_active"))
        and str(sp_p1.get("appendix_c_split_feedback_fail_closed_reason") or "")
        == str(sp_p2.get("appendix_c_split_feedback_fail_closed_reason") or "")
    )
    checks["feedback_additive_non_override_pass"] = bool(
        str(sp_base.get("appendix_c_event_status") or "") == str(sp_p1.get("appendix_c_event_status") or "")
        and str(sp_base.get("appendix_c_event_reason") or "") == str(sp_p1.get("appendix_c_event_reason") or "")
        and str(sp_base.get("appendix_c_event_runtime_action") or "")
        == str(sp_p1.get("appendix_c_event_runtime_action") or "")
        and str(sp_base.get("appendix_c_action_status") or "") == str(sp_p1.get("appendix_c_action_status") or "")
        and str(sp_base.get("appendix_c_action_reason") or "") == str(sp_p1.get("appendix_c_action_reason") or "")
        and str(sp_base.get("appendix_c_action_runtime_action") or "")
        == str(sp_p1.get("appendix_c_action_runtime_action") or "")
        and str(sp_base.get("appendix_c_instrumentation_status") or "")
        == str(sp_p1.get("appendix_c_instrumentation_status") or "")
        and str(sp_base.get("appendix_c_split_status") or "") == str(sp_p1.get("appendix_c_split_status") or "")
        and str(sp_base.get("appendix_c_split_reason") or "") == str(sp_p1.get("appendix_c_split_reason") or "")
        and str(sp_base.get("appendix_c_split_runtime_action") or "")
        == str(sp_p1.get("appendix_c_split_runtime_action") or "")
    )
    checks["run_summary_feedback_fields_present_pass"] = bool(
        all(k in rs_p1 for k in FEEDBACK_RUN_KEYS)
        and str(rs_p1.get("appendix_c_split_feedback_policy_id") or "") == FEEDBACK_POLICY_ID
        and str(rs_ex.get("appendix_c_split_feedback_policy_id") or "") == FEEDBACK_POLICY_ID
    )
    def _digest_consistent(summary: dict[str, Any], count_key: str, hash_key: str) -> bool:
        count = int(summary.get(count_key) or 0)
        digest = str(summary.get(hash_key) or "")
        if count > 0:
            return digest != ""
        return digest == ""

    checks["run_summary_feedback_hash_metrics_pass"] = bool(
        _digest_consistent(
            rs_p1,
            "appendix_c_split_feedback_owner_mask_digest_nonempty_count",
            "appendix_c_split_feedback_owner_mask_digest_hash",
        )
        and _digest_consistent(
            rs_p1,
            "appendix_c_split_feedback_daughter_footprint_digest_nonempty_count",
            "appendix_c_split_feedback_daughter_footprint_digest_hash",
        )
        and _digest_consistent(
            rs_p1,
            "appendix_c_split_feedback_coefficient_map_digest_nonempty_count",
            "appendix_c_split_feedback_coefficient_map_digest_hash",
        )
        and _digest_consistent(
            rs_ex,
            "appendix_c_split_feedback_owner_mask_digest_nonempty_count",
            "appendix_c_split_feedback_owner_mask_digest_hash",
        )
        and _digest_consistent(
            rs_ex,
            "appendix_c_split_feedback_daughter_footprint_digest_nonempty_count",
            "appendix_c_split_feedback_daughter_footprint_digest_hash",
        )
        and _digest_consistent(
            rs_ex,
            "appendix_c_split_feedback_coefficient_map_digest_nonempty_count",
            "appendix_c_split_feedback_coefficient_map_digest_hash",
        )
    )
    checks["envelope_21e_fields_pass"] = bool(
        str(rs_p1.get("closure_mode") or "") == "soft"
        and str(rs_p1.get("domain_mode") or "") == "adaptive"
        and str(rs_p1.get("nonlocal_mode") or "") == "on"
        and int(rs_p1.get("domain_adapt_interval") or -1) == 3
        and str(rs_p1.get("homeostat_mode") or "") == "domain"
        and str(rs_p1.get("homeostat_target") or "") == "A_active"
        and str(rs_p1.get("homeostat_setpoint_policy") or "") == "VALUE"
        and float(rs_p1.get("homeostat_gain") or -1.0) == 0.0005
        and float(rs_p1.get("homeostat_cap") or -1.0) == 0.02
        and float(rs_p1.get("homeostat_ema_gamma") or -1.0) == 0.02
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J2 Runtime Wiring Validation",
        "",
        f"- schema_id: `{summary['schema_id']}`",
        f"- policy_id: `{summary['policy_id']}`",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- all_pass: `{summary['checks']['all_pass']}`",
        f"- j2_scope_assertion: `{summary.get('derived', {}).get('j2_scope_assertion', '')}`",
        f"- execute_with_hash_feedback_active_exercised: `{summary.get('derived', {}).get('execute_with_hash_feedback_active_exercised', False)}`",
        f"- execute_with_hash_split_status: `{summary.get('derived', {}).get('execute_with_hash_split_status', '')}`",
        f"- execute_with_hash_split_reason: `{summary.get('derived', {}).get('execute_with_hash_split_reason', '')}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in summary["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. "
            "Use immutable root or pass --allow-overwrite."
        )

    base_prepare_args = SPLIT_EXTRA_ARGS + [
        "--appendix-c-split-mode",
        "split_execution_prepare_only",
    ]
    cases: list[CaseDef] = [
        CaseDef(
            name="feedback_disabled_prepare_baseline",
            extra_args=list(base_prepare_args),
            expect_success=True,
        ),
        CaseDef(
            name="feedback_enabled_prepare_r1",
            extra_args=list(base_prepare_args) + FEEDBACK_EXTRA_ARGS,
            expect_success=True,
        ),
        CaseDef(
            name="feedback_enabled_prepare_r2",
            extra_args=list(base_prepare_args) + FEEDBACK_EXTRA_ARGS,
            expect_success=True,
        ),
        CaseDef(
            name="feedback_enabled_execute_missing_hash",
            extra_args=SPLIT_EXTRA_ARGS
            + ["--appendix-c-split-mode", "execute_split"]
            + FEEDBACK_EXTRA_ARGS,
            expect_success=True,
        ),
        CaseDef(
            name="feedback_enabled_without_split_rejected",
            extra_args=list(FEEDBACK_EXTRA_ARGS),
            expect_success=False,
            expect_error_substring="--appendix-c-split-feedback-enabled requires --appendix-c-split-enabled",
        ),
    ]

    results: dict[str, dict[str, Any]] = {}
    for case in cases:
        results[case.name] = _run_case(case)

    prepare_hash = _prepare_hash_from_case(results["feedback_enabled_prepare_r1"])
    execute_with_hash_case = CaseDef(
        name="feedback_enabled_execute_with_hash",
        extra_args=SPLIT_EXTRA_ARGS
        + [
            "--appendix-c-split-mode",
            "execute_split",
            "--appendix-c-split-expected-prepare-hash",
            prepare_hash,
        ]
        + FEEDBACK_EXTRA_ARGS,
        expect_success=True,
    )
    results[execute_with_hash_case.name] = _run_case(execute_with_hash_case)

    checks = _build_checks(results)
    execute_with_hash_step = (results.get("feedback_enabled_execute_with_hash") or {}).get(
        "step_payload"
    ) or {}
    execute_with_hash_active_exercised = bool(
        execute_with_hash_step.get("appendix_c_split_feedback_active")
    )
    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j2_runtime_wiring_validation",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "split_policy_path": _rel(SPLIT_POLICY_PATH),
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "feedback_policy_path": _rel(FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": _sha256(FEEDBACK_POLICY_PATH),
        },
        "derived": {
            "stable_packet_id": STABLE_PACKET,
            "execute_expected_prepare_hash_from_prepare_r1": prepare_hash,
            "execute_with_hash_feedback_active_exercised": execute_with_hash_active_exercised,
            "execute_with_hash_split_status": str(
                execute_with_hash_step.get("appendix_c_split_status") or ""
            ),
            "execute_with_hash_split_reason": str(
                execute_with_hash_step.get("appendix_c_split_reason") or ""
            ),
            "j2_scope_assertion": "wiring_fail_closed_surfaces_only",
        },
        "checks": checks,
        "cases": results,
    }

    summary_json = reports / "p22_j2_runtime_wiring_validation_summary_v1.json"
    summary_md = reports / "p22_j2_runtime_wiring_validation_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, SIM, SPLIT_POLICY_PATH, FEEDBACK_POLICY_PATH]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j2_runtime_wiring_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
