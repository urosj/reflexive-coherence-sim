#!/usr/bin/env python3
"""Appendix I-A I6 post-execution observer validation."""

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

SUMMARY_SCHEMA_ID = "p22_i6_post_execution_observer_validation_summary_v1"
POLICY_ID = "p22_i6_post_execution_observer_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S103-e054-i16-appendixia-i6-post-exec-observer-2026-03-21-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STAGE_NAME = "post_core_pre_closure"
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
NEGATIVE_PACKET = "negative_control::cell1"
HEADLESS_STEPS_LONG = 120
CADENCE = 10


@dataclass
class CaseResult:
    name: str
    command: list[str]
    returncode: int
    pass_basic: bool
    telemetry_path: str | None
    run_summary: dict[str, Any] | None
    stage_rows: list[dict[str, Any]]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object payload: {path}")
    return payload


def _extract_telemetry_path(stdout: str) -> Path | None:
    match = TELEMETRY_RE.search(stdout)
    if not match:
        return None
    path = Path(match.group("path"))
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    return path


def _focus_step(step: dict[str, Any]) -> dict[str, Any]:
    keep = [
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
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_acceptance_eligible",
        "appendix_c_instrumentation_legacy_observer_emitted",
        "appendix_c_instrumentation_split_aware_observer_emitted",
        "appendix_c_instrumentation_observer_agreement_class",
        "appendix_c_instrumentation_observer_divergence_report_id",
        "appendix_c_instrumentation_route_semantics_status",
        "appendix_c_instrumentation_window_semantics_status",
        "appendix_c_instrumentation_topology_semantics_status",
        "appendix_c_instrumentation_blocked_semantics_status",
        "appendix_c_split_status",
        "appendix_c_split_reason",
        "appendix_c_split_runtime_action",
        "appendix_c_split_mode_requested",
        "appendix_c_split_execution_eligible",
        "appendix_c_split_prepare_hash",
        "appendix_c_split_event_id",
        "appendix_c_split_fail_closed",
        "appendix_c_split_fail_closed_reason",
        "appendix_c_split_post_execution_observer_validated",
        "appendix_c_split_lower_layer_truth_non_override_pass",
        "appendix_c_split_committed_support_budget_used",
        "appendix_c_split_committed_daughter_count",
        "appendix_c_split_cumulative_support_budget_used",
        "appendix_c_split_cumulative_daughter_count",
    ]
    return {k: step.get(k) for k in keep}


def _read_jsonl(telemetry_path: Path) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    run_summary: dict[str, Any] | None = None
    stage_rows: list[dict[str, Any]] = []
    with telemetry_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                payload = json.loads(line)
            except json.JSONDecodeError:
                continue
            stage = str(payload.get("stage") or "")
            if stage == "run_summary":
                run_summary = payload
            elif stage == STAGE_NAME:
                stage_rows.append(_focus_step(payload))
    return run_summary, stage_rows


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = [
        "steps_total",
        "normal_form_witness_sampled_steps",
        "appendix_c_instrumentation_policy_id",
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_legacy_only_forbidden",
        "appendix_c_instrumentation_probe_excluded_by_rule",
        "appendix_c_instrumentation_status_counts",
        "appendix_c_instrumentation_reason_counts",
        "appendix_c_instrumentation_agreement_class_counts",
        "appendix_c_instrumentation_divergence_report_id_hash",
        "appendix_c_split_mode",
        "appendix_c_split_status_counts",
        "appendix_c_split_reason_counts",
        "appendix_c_split_execute_action_fraction",
        "appendix_c_split_cumulative_support_budget_used_max",
        "appendix_c_split_cumulative_support_budget_used_final",
        "appendix_c_split_cumulative_daughter_count_max",
        "appendix_c_split_cumulative_daughter_count_final",
        "appendix_c_split_committed_support_budget_used_max",
        "appendix_c_split_committed_daughter_count_max",
    ]
    return {k: run.get(k) for k in keep}


def _base_args(
    *,
    split_enabled: bool,
    split_mode: str,
    validation_path: str,
    regime_label: str,
    action_packet_id: str,
    split_packet_id: str,
    expected_prepare_hash: str = "",
    cadence: int = CADENCE,
    steps: int = HEADLESS_STEPS_LONG,
) -> list[str]:
    args = [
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
        "--headless-steps",
        str(steps),
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        str(cadence),
        "--appendix-c-event-enabled",
        "--appendix-c-event-policy-id",
        "p22_appendix_c_event_policy_report_only_v1",
        "--appendix-c-event-regime-label",
        regime_label,
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        ACTION_POLICY_ID,
        "--appendix-c-action-policy-path",
        str(ACTION_POLICY_PATH),
        "--appendix-c-action-packet-id",
        action_packet_id,
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        INSTRUMENTATION_POLICY_ID,
        "--appendix-c-instrumentation-policy-path",
        str(INSTRUMENTATION_POLICY_PATH),
        "--appendix-c-instrumentation-validation-path",
        validation_path,
    ]
    if split_enabled:
        args.extend(
            [
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                SPLIT_POLICY_ID,
                "--appendix-c-split-policy-path",
                str(SPLIT_POLICY_PATH),
                "--appendix-c-split-mode",
                split_mode,
                "--appendix-c-split-packet-id",
                split_packet_id,
            ]
        )
        if expected_prepare_hash:
            args.extend(["--appendix-c-split-expected-prepare-hash", expected_prepare_hash])
    return args


def _run_case(name: str, cmd: list[str]) -> CaseResult:
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-i6")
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
    run_summary, stage_rows = (
        _read_jsonl(telemetry_path) if telemetry_path is not None else (None, [])
    )
    pass_basic = bool(proc.returncode == 0 and telemetry_path is not None and run_summary is not None)
    return CaseResult(
        name=name,
        command=cmd,
        returncode=int(proc.returncode),
        pass_basic=pass_basic,
        telemetry_path=str(telemetry_path) if telemetry_path is not None else None,
        run_summary=_focus_run(run_summary),
        stage_rows=stage_rows,
    )


def _first_row_by_status(rows: list[dict[str, Any]], status: str) -> dict[str, Any] | None:
    for row in rows:
        if str(row.get("appendix_c_split_status") or "") == status:
            return row
    return None


def _first_row_by_fail_reason(rows: list[dict[str, Any]], reason: str) -> dict[str, Any] | None:
    for row in rows:
        if str(row.get("appendix_c_split_fail_closed_reason") or "") == reason:
            return row
    return None


def _row_by_step(rows: list[dict[str, Any]], step: int) -> dict[str, Any] | None:
    for row in rows:
        if int(row.get("normal_form_step") or 0) == int(step):
            return row
    return None


def _status_count(run_summary: dict[str, Any] | None, status: str) -> int:
    counts = (run_summary or {}).get("appendix_c_split_status_counts") or {}
    return int(counts.get(status) or 0)


def _build_checks(cases: dict[str, CaseResult], split_policy: dict[str, Any]) -> tuple[dict[str, bool], dict[str, Any]]:
    prep = cases["prepare_authoritative_seed_hash"]
    exe1 = cases["execute_authoritative_r1"]
    exe2 = cases["execute_authoritative_r2"]
    mismatch = cases["execute_authoritative_mismatch_hash"]
    missing_hash = cases["execute_missing_expected_hash"]
    probe = cases["execute_probe_control"]
    baseline = cases["split_disabled_baseline"]

    prep_eligible = _first_row_by_status(prep.stage_rows, "execution_eligible")
    exe1_row = _first_row_by_status(exe1.stage_rows, "split_executed")
    exe2_row = _first_row_by_status(exe2.stage_rows, "split_executed")
    mismatch_row = _first_row_by_fail_reason(mismatch.stage_rows, "prepare_hash_mismatch_execute")
    missing_hash_row = _first_row_by_fail_reason(missing_hash.stage_rows, "expected_prepare_hash_missing")
    exec_step = int((exe1_row or {}).get("normal_form_step") or 0)
    baseline_same_step = _row_by_step(baseline.stage_rows, exec_step) if exec_step > 0 else None

    rs_e1 = exe1.run_summary or {}
    rs_e2 = exe2.run_summary or {}
    rs_probe = probe.run_summary or {}
    rs_missing = missing_hash.run_summary or {}

    det_contract = ((split_policy.get("policy_contract") or {}).get("determinism_scope_contract") or {})

    checks: dict[str, bool] = {}
    checks["prepare_authoritative_seed_hash_basic_pass"] = prep.pass_basic
    checks["execute_authoritative_r1_basic_pass"] = exe1.pass_basic
    checks["execute_authoritative_r2_basic_pass"] = exe2.pass_basic
    checks["execute_authoritative_mismatch_hash_basic_pass"] = mismatch.pass_basic
    checks["execute_missing_expected_hash_basic_pass"] = missing_hash.pass_basic
    checks["execute_probe_control_basic_pass"] = probe.pass_basic
    checks["split_disabled_baseline_basic_pass"] = baseline.pass_basic

    checks["emit_split_aware_observer_stack_post_execution_pass"] = bool(
        exe1_row is not None
        and bool(exe1_row.get("appendix_c_instrumentation_split_aware_observer_emitted")) is True
        and bool(exe1_row.get("appendix_c_instrumentation_legacy_observer_emitted")) is True
        and bool(exe1_row.get("appendix_c_split_post_execution_observer_validated")) is True
    )
    checks["carry_legacy_observer_as_baseline_only_pass"] = bool(
        bool(rs_e1.get("appendix_c_instrumentation_legacy_only_forbidden")) is True
        and exe1_row is not None
        and not (
            bool(exe1_row.get("appendix_c_instrumentation_legacy_observer_emitted"))
            and not bool(exe1_row.get("appendix_c_instrumentation_split_aware_observer_emitted"))
        )
    )
    checks["split_aware_authoritative_no_legacy_downgrade_pass"] = bool(
        exe1_row is not None
        and str(exe1_row.get("appendix_c_instrumentation_status") or "") == "split_era_validated"
        and bool(exe1_row.get("appendix_c_instrumentation_acceptance_eligible")) is True
        and str(exe1_row.get("appendix_c_instrumentation_runtime_action") or "")
        == "split_era_validation_only"
    )
    checks["forbid_legacy_only_execution_certification_pass"] = bool(
        exe1_row is not None
        and not (
            str(exe1_row.get("appendix_c_instrumentation_status") or "") == "baseline_only"
            and str(exe1_row.get("appendix_c_split_status") or "") == "split_executed"
        )
    )
    checks["post_execution_divergence_report_emitted_pass"] = bool(
        exe1_row is not None
        and str(exe1_row.get("appendix_c_instrumentation_observer_divergence_report_id") or "") != ""
        and str(exe1_row.get("appendix_c_instrumentation_observer_agreement_class") or "")
        in {"agreement", "bounded_divergence", "drift", "replacement_required"}
    )
    checks["h_style_observer_truth_after_execution_pass"] = bool(
        exe1_row is not None
        and str(exe1_row.get("appendix_c_instrumentation_route_semantics_status") or "") == "preserved"
        and str(exe1_row.get("appendix_c_instrumentation_window_semantics_status") or "") == "preserved"
        and str(exe1_row.get("appendix_c_instrumentation_topology_semantics_status") or "") == "preserved"
        and str(exe1_row.get("appendix_c_instrumentation_blocked_semantics_status") or "") == "preserved"
    )
    checks["lower_layer_truth_non_override_post_execution_pass"] = bool(
        exe1_row is not None
        and baseline_same_step is not None
        and str(exe1_row.get("appendix_c_event_status") or "")
        == str(baseline_same_step.get("appendix_c_event_status") or "")
        and str(exe1_row.get("appendix_c_event_reason") or "")
        == str(baseline_same_step.get("appendix_c_event_reason") or "")
        and str(exe1_row.get("appendix_c_action_status") or "")
        == str(baseline_same_step.get("appendix_c_action_status") or "")
        and str(exe1_row.get("appendix_c_action_reason") or "")
        == str(baseline_same_step.get("appendix_c_action_reason") or "")
        and str(exe1_row.get("appendix_c_instrumentation_status") or "")
        == str(baseline_same_step.get("appendix_c_instrumentation_status") or "")
        and bool(exe1_row.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
    )
    checks["candidate_artifacts_not_reclassified_as_committed_split_truth_pass"] = bool(
        mismatch_row is not None
        and str(mismatch_row.get("appendix_c_split_prepare_hash") or "") != ""
        and str(mismatch_row.get("appendix_c_split_event_id") or "") != ""
        and str(mismatch_row.get("appendix_c_split_status") or "none") == "none"
        and str(mismatch_row.get("appendix_c_split_runtime_action") or "none") == "none"
        and int(mismatch_row.get("appendix_c_split_committed_daughter_count") or 0) == 0
        and int(mismatch_row.get("appendix_c_split_committed_support_budget_used") or 0) == 0
        and _status_count(mismatch.run_summary, "split_executed") == 0
    )
    checks["compatibility_reason_allowance_is_validator_only_not_gate_relaxation_pass"] = bool(
        missing_hash_row is not None
        and str(missing_hash_row.get("appendix_c_split_status") or "none") == "none"
        and str(missing_hash_row.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(missing_hash_row.get("appendix_c_split_fail_closed")) is True
        and _status_count(rs_missing, "split_executed") == 0
        and (
            _first_row_by_fail_reason(missing_hash.stage_rows, "prepare_mode_required") is None
            or _status_count(rs_missing, "split_executed") == 0
        )
    )
    checks["observer_reports_use_run_scope_split_accumulators_pass"] = bool(
        "appendix_c_split_cumulative_support_budget_used_max" in rs_e1
        and "appendix_c_split_cumulative_daughter_count_max" in rs_e1
        and "appendix_c_split_committed_support_budget_used_max" in rs_e1
        and "appendix_c_split_committed_daughter_count_max" in rs_e1
        and float(rs_e1.get("appendix_c_split_committed_support_budget_used_max") or 0.0) > 0.0
        and float(rs_e1.get("appendix_c_split_committed_daughter_count_max") or 0.0) > 0.0
    )
    checks["probe_rows_excluded_from_authoritative_execution_accounting_pass"] = bool(
        bool(rs_probe.get("appendix_c_instrumentation_probe_excluded_by_rule")) is True
        and _status_count(rs_probe, "split_executed") == 0
    )
    checks["matched_device_determinism_post_execution_pass"] = bool(
        str((rs_e1.get("appendix_c_instrumentation_divergence_report_id_hash") or ""))
        == str((rs_e2.get("appendix_c_instrumentation_divergence_report_id_hash") or ""))
        and str((rs_e1.get("appendix_c_split_status_counts") or {}))
        == str((rs_e2.get("appendix_c_split_status_counts") or {}))
    )
    checks["cross_device_geometry_hash_diagnostic_only_contract_locked_pass"] = bool(
        bool(det_contract.get("cross_device_geometry_hash_diagnostic_only_unless_promoted"))
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    extras = {
        "prepare_hash_seed": str((prep_eligible or {}).get("appendix_c_split_prepare_hash") or ""),
        "execute_step": int(exec_step),
        "executed_split_count_authoritative_r1": int(_status_count(rs_e1, "split_executed")),
        "executed_split_count_authoritative_r2": int(_status_count(rs_e2, "split_executed")),
        "executed_split_count_mismatch_case": int(_status_count(mismatch.run_summary, "split_executed")),
        "executed_split_count_missing_hash_case": int(_status_count(rs_missing, "split_executed")),
        "executed_split_count_probe": int(_status_count(rs_probe, "split_executed")),
    }
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 I6 Post-Execution Observer Validation",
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
    lines.extend(["", "## Extras", ""])
    for key, value in summary.get("extras", {}).items():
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

    split_policy = _read_json(SPLIT_POLICY_PATH)

    prepare = _run_case(
        "prepare_authoritative_seed_hash",
        _base_args(
            split_enabled=True,
            split_mode="split_execution_prepare_only",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )
    prep_eligible = _first_row_by_status(prepare.stage_rows, "execution_eligible")
    expected_hash = str((prep_eligible or {}).get("appendix_c_split_prepare_hash") or "")

    execute_r1 = _run_case(
        "execute_authoritative_r1",
        _base_args(
            split_enabled=True,
            split_mode="execute_split",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )
    execute_r2 = _run_case(
        "execute_authoritative_r2",
        _base_args(
            split_enabled=True,
            split_mode="execute_split",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )
    execute_mismatch = _run_case(
        "execute_authoritative_mismatch_hash",
        _base_args(
            split_enabled=True,
            split_mode="execute_split",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=("bad" + expected_hash[3:]) if len(expected_hash) > 8 else "mismatch",
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )
    execute_missing_hash = _run_case(
        "execute_missing_expected_hash",
        _base_args(
            split_enabled=True,
            split_mode="execute_split",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash="",
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )
    execute_probe = _run_case(
        "execute_probe_control",
        _base_args(
            split_enabled=True,
            split_mode="execute_split",
            validation_path="comparator_probe",
            regime_label="negative_control",
            action_packet_id=NEGATIVE_PACKET,
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
            steps=1,
            cadence=5,
        ),
    )
    baseline = _run_case(
        "split_disabled_baseline",
        _base_args(
            split_enabled=False,
            split_mode="split_execution_prepare_only",
            validation_path="authoritative_acceptance",
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_packet_id=STABLE_PACKET,
            steps=HEADLESS_STEPS_LONG,
            cadence=CADENCE,
        ),
    )

    case_results = [
        prepare,
        execute_r1,
        execute_r2,
        execute_mismatch,
        execute_missing_hash,
        execute_probe,
        baseline,
    ]
    case_map = {row.name: row for row in case_results}
    checks, extras = _build_checks(case_map, split_policy=split_policy)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i6_post_execution_observer_validation",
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
        "cases": [
            {
                "name": c.name,
                "command": c.command,
                "returncode": c.returncode,
                "pass_basic": c.pass_basic,
                "telemetry_path": c.telemetry_path,
                "run_summary": c.run_summary,
                "stage_row_count": len(c.stage_rows),
            }
            for c in case_results
        ],
    }

    summary_json = reports / "p22_i6_post_execution_observer_validation_summary_v1.json"
    summary_md = reports / "p22_i6_post_execution_observer_validation_summary_v1.md"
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
            "phase": "appendix_ia_i6_post_execution_observer_validation",
        },
        "artifacts": [
            {
                "path": _rel(path),
                "sha256": _sha256(path),
            }
            for path in artifacts
        ],
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(str(summary_json))


if __name__ == "__main__":
    main()

