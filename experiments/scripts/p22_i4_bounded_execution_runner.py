#!/usr/bin/env python3
"""Appendix I-A I4 bounded execution runner."""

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

SUMMARY_SCHEMA_ID = "p22_i4_bounded_execution_runner_summary_v1"
POLICY_ID = "p22_i4_bounded_execution_runner_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S101-e052-i16-appendixia-i4-bounded-execution-2026-03-21-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
NEGATIVE_PACKET = "negative_control::cell1"


@dataclass
class CaseResult:
    name: str
    command: list[str]
    returncode: int
    pass_basic: bool
    telemetry_path: str | None
    run_summary: dict[str, Any] | None
    step_payload: dict[str, Any] | None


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
        "appendix_c_split_policy_id",
        "appendix_c_split_status",
        "appendix_c_split_reason",
        "appendix_c_split_runtime_action",
        "appendix_c_split_mode_requested",
        "appendix_c_split_execution_eligible",
        "appendix_c_split_prepare_hash",
        "appendix_c_split_expected_prepare_hash",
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
        "appendix_c_split_cumulative_support_budget_used",
        "appendix_c_split_cumulative_support_budget_cap",
        "appendix_c_split_cumulative_daughter_count",
        "appendix_c_split_cumulative_daughter_count_cap",
        "appendix_c_split_fail_closed",
        "appendix_c_split_fail_closed_reason",
        "appendix_c_split_failure_uncertainty_code",
        "appendix_c_split_lower_layer_truth_non_override_pass",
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
        "appendix_c_split_expected_prepare_hash",
        "appendix_c_split_expected_prepare_hash_present",
        "appendix_c_split_packet_reducer_policy_id",
        "appendix_c_split_sampling_cadence_policy_id",
        "appendix_c_split_authoritative_cadence_set",
        "appendix_c_split_comparator_cadence_set",
        "appendix_c_split_escalation_only_cadence_set",
        "appendix_c_split_status_counts",
        "appendix_c_split_reason_counts",
        "appendix_c_split_prepare_action_fraction",
        "appendix_c_split_execute_action_fraction",
        "appendix_c_split_execution_eligible_fraction",
        "appendix_c_split_fail_closed_fraction",
        "appendix_c_split_prepare_hash_nonempty_count",
        "appendix_c_split_event_id_nonempty_count",
        "appendix_c_split_prepare_hash_digest",
        "appendix_c_split_event_id_digest",
    ]
    return {k: run.get(k) for k in keep}


def _base_args(
    *,
    headless_steps: int,
    cadence: int,
    regime_label: str,
    action_packet_id: str,
    split_mode: str,
    split_enabled: bool,
    validation_path: str,
    split_packet_id: str,
    expected_prepare_hash: str = "",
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
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        str(headless_steps if cadence < 1 else cadence),
        "--headless-steps",
        str(headless_steps),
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
    # overwrite cadence after fixed setup for readability
    args[args.index("--normal-form-witness-every-n-steps") + 1] = str(cadence)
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
            args.extend(
                [
                    "--appendix-c-split-expected-prepare-hash",
                    expected_prepare_hash,
                ]
            )
    return args


def _run_case(name: str, cmd: list[str]) -> CaseResult:
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-i4")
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
    pass_basic = bool(proc.returncode == 0 and telemetry_path is not None and run_summary is not None and step_payload is not None)
    return CaseResult(
        name=name,
        command=cmd,
        returncode=int(proc.returncode),
        pass_basic=pass_basic,
        telemetry_path=str(telemetry_path) if telemetry_path is not None else None,
        run_summary=_focus_run(run_summary),
        step_payload=_focus_step(step_payload),
    )


def _status_count(run_summary: dict[str, Any] | None, status: str) -> int:
    counts = (run_summary or {}).get("appendix_c_split_status_counts") or {}
    return int(counts.get(status) or 0)


def _build_checks(cases: dict[str, CaseResult]) -> tuple[dict[str, bool], dict[str, Any]]:
    prep = cases["prepare_authoritative_seed_hash"]
    exec1 = cases["execute_authoritative_match_r1"]
    exec2 = cases["execute_authoritative_match_r2"]
    exec_bad = cases["execute_authoritative_mismatch_hash"]
    iface = cases["execute_interface_prohibited"]
    blocked = cases["execute_blocked_prohibited"]
    negative = cases["execute_negative_prohibited"]
    probe = cases["execute_probe_prohibited"]
    baseline = cases["split_disabled_baseline_authoritative"]

    sp_p = prep.step_payload or {}
    sp_e1 = exec1.step_payload or {}
    sp_e2 = exec2.step_payload or {}
    sp_eb = exec_bad.step_payload or {}
    sp_i = iface.step_payload or {}
    sp_b = blocked.step_payload or {}
    sp_n = negative.step_payload or {}
    sp_pr = probe.step_payload or {}
    sp_base = baseline.step_payload or {}

    rs_e1 = exec1.run_summary or {}
    rs_i = iface.run_summary or {}
    rs_b = blocked.run_summary or {}
    rs_n = negative.run_summary or {}
    rs_pr = probe.run_summary or {}

    checks: dict[str, bool] = {}
    checks["prepare_authoritative_seed_hash_basic_pass"] = prep.pass_basic
    checks["execute_authoritative_match_r1_basic_pass"] = exec1.pass_basic
    checks["execute_authoritative_match_r2_basic_pass"] = exec2.pass_basic
    checks["execute_authoritative_mismatch_hash_basic_pass"] = exec_bad.pass_basic
    checks["execute_interface_prohibited_basic_pass"] = iface.pass_basic
    checks["execute_blocked_prohibited_basic_pass"] = blocked.pass_basic
    checks["execute_negative_prohibited_basic_pass"] = negative.pass_basic
    checks["execute_probe_prohibited_basic_pass"] = probe.pass_basic
    checks["split_disabled_baseline_authoritative_basic_pass"] = baseline.pass_basic

    checks["execute_split_only_on_admissible_tranche_pass"] = bool(
        str(sp_e1.get("appendix_c_split_status") or "") == "split_executed"
        and str(sp_e1.get("appendix_c_split_runtime_action") or "") == "execute_split"
        and bool(sp_e1.get("appendix_c_split_execution_eligible")) is True
        and str(sp_i.get("appendix_c_split_status") or "none") == "none"
        and str(sp_b.get("appendix_c_split_status") or "none") == "none"
        and str(sp_n.get("appendix_c_split_status") or "none") == "none"
        and str(sp_pr.get("appendix_c_split_status") or "none") == "none"
    )
    checks["instantiate_exactly_two_daughters_pass"] = bool(
        int(sp_e1.get("appendix_c_split_daughter_count") or 0) == 2
        and int(sp_e1.get("appendix_c_split_committed_daughter_count") or 0) == 2
        and isinstance(sp_e1.get("appendix_c_split_daughter_identity_ids"), list)
        and len(sp_e1.get("appendix_c_split_daughter_identity_ids") or []) == 2
    )
    checks["deterministic_parent_daughter_ids_pass"] = bool(
        str(sp_e1.get("appendix_c_split_event_id") or "") != ""
        and str(sp_e1.get("appendix_c_split_event_id") or "") == str(sp_e2.get("appendix_c_split_event_id") or "")
        and str(sp_e1.get("appendix_c_split_parent_identity_id") or "")
        == str(sp_e2.get("appendix_c_split_parent_identity_id") or "")
        and (sp_e1.get("appendix_c_split_daughter_identity_ids") or [])
        == (sp_e2.get("appendix_c_split_daughter_identity_ids") or [])
    )
    checks["support_partition_mode_and_budget_emitted_pass"] = bool(
        str(sp_e1.get("appendix_c_split_support_partition_mode") or "") != ""
        and isinstance(sp_e1.get("appendix_c_split_support_partition_budget"), dict)
        and isinstance(sp_e1.get("appendix_c_split_support_partition_budget_prepared"), dict)
        and int((sp_e1.get("appendix_c_split_support_partition_budget") or {}).get("used") or 0) == 2
        and int((sp_e1.get("appendix_c_split_support_partition_budget") or {}).get("cap") or 0) == 2
        and int((sp_e1.get("appendix_c_split_support_partition_budget_prepared") or {}).get("used") or 0) == 2
        and int((sp_e1.get("appendix_c_split_support_partition_budget_prepared") or {}).get("cap") or 0) == 2
        and int(sp_e1.get("appendix_c_split_committed_support_budget_used") or 0) == 2
        and bool(sp_e1.get("appendix_c_split_support_partition_nonleaking")) is True
    )
    checks["post_execution_observer_payload_emitted_pass"] = bool(
        bool(sp_e1.get("appendix_c_split_post_execution_observer_validated")) is True
        and str(sp_e1.get("appendix_c_instrumentation_status") or "") == "split_era_validated"
    )
    checks["execute_mode_hash_match_required_and_passes_on_executed_rows_pass"] = bool(
        bool(sp_e1.get("appendix_c_split_prepare_hash_match_required")) is True
        and bool(sp_e1.get("appendix_c_split_prepare_hash_match_pass")) is True
        and str(sp_e1.get("appendix_c_split_expected_prepare_hash") or "")
        == str(sp_p.get("appendix_c_split_prepare_hash") or "")
    )
    checks["execute_mode_hash_mismatch_fail_closed_pass"] = bool(
        str(sp_eb.get("appendix_c_split_status") or "none") == "none"
        and str(sp_eb.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(sp_eb.get("appendix_c_split_fail_closed")) is True
        and str(sp_eb.get("appendix_c_split_fail_closed_reason") or "") == "prepare_hash_mismatch_execute"
        and bool(sp_eb.get("appendix_c_split_prepare_hash_match_pass")) is False
    )
    checks["zero_executed_splits_on_prohibited_tranches_pass"] = bool(
        _status_count(rs_i, "split_executed") == 0
        and _status_count(rs_b, "split_executed") == 0
        and _status_count(rs_n, "split_executed") == 0
        and _status_count(rs_pr, "split_executed") == 0
    )
    checks["execution_blocked_on_prohibited_rows_pass"] = bool(
        bool(sp_i.get("appendix_c_split_fail_closed")) is True
        and bool(sp_b.get("appendix_c_split_fail_closed")) is True
        and bool(sp_n.get("appendix_c_split_fail_closed")) is True
        and bool(sp_pr.get("appendix_c_split_fail_closed")) is True
    )
    checks["lower_layer_truth_non_override_after_execution_pass"] = bool(
        str(sp_e1.get("appendix_c_event_status") or "") == str(sp_base.get("appendix_c_event_status") or "")
        and str(sp_e1.get("appendix_c_event_reason") or "") == str(sp_base.get("appendix_c_event_reason") or "")
        and str(sp_e1.get("appendix_c_event_runtime_action") or "")
        == str(sp_base.get("appendix_c_event_runtime_action") or "")
        and str(sp_e1.get("appendix_c_action_status") or "") == str(sp_base.get("appendix_c_action_status") or "")
        and str(sp_e1.get("appendix_c_action_reason") or "") == str(sp_base.get("appendix_c_action_reason") or "")
        and str(sp_e1.get("appendix_c_action_runtime_action") or "")
        == str(sp_base.get("appendix_c_action_runtime_action") or "")
        and str(sp_e1.get("appendix_c_instrumentation_status") or "")
        == str(sp_base.get("appendix_c_instrumentation_status") or "")
        and bool(sp_e1.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())
    extras = {
        "executed_split_count_interface": int(_status_count(rs_i, "split_executed")),
        "executed_split_count_blocked": int(_status_count(rs_b, "split_executed")),
        "executed_split_count_negative": int(_status_count(rs_n, "split_executed")),
        "executed_split_count_probe": int(_status_count(rs_pr, "split_executed")),
        "prepare_hash_for_execute": str(sp_p.get("appendix_c_split_prepare_hash") or ""),
        "executed_event_id_r1": str(sp_e1.get("appendix_c_split_event_id") or ""),
        "executed_event_id_r2": str(sp_e2.get("appendix_c_split_event_id") or ""),
    }
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 I4 Bounded Execution Runner",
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

    # Prepare phase to acquire expected prepare hash for execute mode.
    prepare_case = _run_case(
        "prepare_authoritative_seed_hash",
        _base_args(
            headless_steps=20,
            cadence=10,
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_mode="split_execution_prepare_only",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
        ),
    )
    prepare_step = prepare_case.step_payload or {}
    expected_hash = str(prepare_step.get("appendix_c_split_prepare_hash") or "")

    execute_r1 = _run_case(
        "execute_authoritative_match_r1",
        _base_args(
            headless_steps=20,
            cadence=10,
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    execute_r2 = _run_case(
        "execute_authoritative_match_r2",
        _base_args(
            headless_steps=20,
            cadence=10,
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    execute_bad = _run_case(
        "execute_authoritative_mismatch_hash",
        _base_args(
            headless_steps=20,
            cadence=10,
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=("bad" + expected_hash[3:]) if len(expected_hash) > 8 else "mismatch",
        ),
    )
    execute_interface = _run_case(
        "execute_interface_prohibited",
        _base_args(
            headless_steps=1,
            cadence=10,
            regime_label="interface_replacement_split_adjacent",
            action_packet_id=STABLE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    execute_blocked = _run_case(
        "execute_blocked_prohibited",
        _base_args(
            headless_steps=1,
            cadence=10,
            regime_label="blocked_split_adjacent",
            action_packet_id=STABLE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    execute_negative = _run_case(
        "execute_negative_prohibited",
        _base_args(
            headless_steps=1,
            cadence=10,
            regime_label="negative_control",
            action_packet_id=NEGATIVE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    execute_probe = _run_case(
        "execute_probe_prohibited",
        _base_args(
            headless_steps=1,
            cadence=5,
            regime_label="negative_control",
            action_packet_id=NEGATIVE_PACKET,
            split_mode="execute_split",
            split_enabled=True,
            validation_path="comparator_probe",
            split_packet_id=STABLE_PACKET,
            expected_prepare_hash=expected_hash,
        ),
    )
    baseline = _run_case(
        "split_disabled_baseline_authoritative",
        _base_args(
            headless_steps=20,
            cadence=10,
            regime_label="routeb_legible_split_support",
            action_packet_id=STABLE_PACKET,
            split_mode="split_execution_prepare_only",
            split_enabled=False,
            validation_path="authoritative_acceptance",
            split_packet_id=STABLE_PACKET,
        ),
    )

    case_results = [
        prepare_case,
        execute_r1,
        execute_r2,
        execute_bad,
        execute_interface,
        execute_blocked,
        execute_negative,
        execute_probe,
        baseline,
    ]
    case_map = {row.name: row for row in case_results}
    checks, extras = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i4_bounded_execution_runner",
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
                "step_payload": c.step_payload,
            }
            for c in case_results
        ],
    }

    summary_json = reports / "p22_i4_bounded_execution_runner_summary_v1.json"
    summary_md = reports / "p22_i4_bounded_execution_runner_summary_v1.md"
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
            "phase": "appendix_ia_i4_bounded_execution_runner",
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

