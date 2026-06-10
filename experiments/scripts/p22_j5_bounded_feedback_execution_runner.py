#!/usr/bin/env python3
"""Appendix J-E J5 bounded feedback execution runner."""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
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

CELL1_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
CELL4_PACKET = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
NEGATIVE_PACKET = "negative_control::cell1"
CELL1_INIT = ROOT / "outputs" / "landscapes" / "cell-1-nx512" / "init_field.npz"
CELL4_INIT = ROOT / "outputs" / "landscapes" / "cell-4-nx512" / "init_field.npz"

SUMMARY_SCHEMA_ID = "p22_j5_bounded_feedback_execution_runner_summary_v1"
POLICY_ID = "p22_j5_bounded_feedback_execution_runner_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S138-e078-i17-appendixje-j5-bounded-feedback-2026-03-23-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STAGE_NAME = "post_core_pre_closure"


@dataclass(frozen=True)
class CaseDef:
    name: str
    cell: str
    packet_id: str
    init_field: Path
    spark_threshold_closure_slope: float
    split_mode: str
    regime_label: str
    validation_path: str
    cadence: int
    headless_steps: int
    expected_hash: str = ""
    feedback_policy_id: str = FEEDBACK_POLICY_ID
    feedback_policy_path: Path = FEEDBACK_POLICY_PATH
    action_packet_id: str = ""


@dataclass
class CaseResult:
    case: CaseDef
    command: list[str]
    returncode: int
    telemetry_path: str | None
    run_summary: dict[str, Any] | None
    rows: list[dict[str, Any]]
    pass_basic: bool
    stdout_stderr_log: str


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _rel(path: Path) -> str:
    resolved = path.resolve()
    try:
        return str(resolved.relative_to(ROOT).as_posix())
    except ValueError:
        return str(resolved)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object JSON at {path}")
    return payload


def _extract_telemetry_path(stdout: str) -> Path | None:
    m = TELEMETRY_RE.search(stdout)
    if not m:
        return None
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _read_jsonl(path: Path) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    run_summary: dict[str, Any] | None = None
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                row = json.loads(raw)
            except json.JSONDecodeError:
                continue
            stage = str(row.get("stage") or "")
            if stage == "run_summary":
                run_summary = row
            elif stage == STAGE_NAME:
                rows.append(row)
    return run_summary, rows


def _base_args(case: CaseDef) -> list[str]:
    action_packet_id = case.action_packet_id or case.packet_id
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
        str(int(case.headless_steps)),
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
        f"{float(case.spark_threshold_closure_slope):.2f}",
        "--init-mode",
        "field",
        "--init-field",
        str(case.init_field),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        str(int(case.cadence)),
        "--appendix-c-event-enabled",
        "--appendix-c-event-policy-id",
        "p22_appendix_c_event_policy_report_only_v1",
        "--appendix-c-event-regime-label",
        str(case.regime_label),
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        ACTION_POLICY_ID,
        "--appendix-c-action-policy-path",
        str(ACTION_POLICY_PATH),
        "--appendix-c-action-packet-id",
        str(action_packet_id),
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        INSTRUMENTATION_POLICY_ID,
        "--appendix-c-instrumentation-policy-path",
        str(INSTRUMENTATION_POLICY_PATH),
        "--appendix-c-instrumentation-validation-path",
        str(case.validation_path),
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        SPLIT_POLICY_ID,
        "--appendix-c-split-policy-path",
        str(SPLIT_POLICY_PATH),
        "--appendix-c-split-packet-id",
        str(case.packet_id),
        "--appendix-c-split-mode",
        str(case.split_mode),
        "--appendix-c-split-feedback-enabled",
        "--appendix-c-split-feedback-policy-id",
        str(case.feedback_policy_id),
        "--appendix-c-split-feedback-policy-path",
        str(case.feedback_policy_path),
    ]
    if case.expected_hash:
        args.extend(["--appendix-c-split-expected-prepare-hash", str(case.expected_hash)])
    return args


def _run_case(case: CaseDef, *, cuda_device: str, log_path: Path) -> CaseResult:
    video_path = log_path.with_suffix(".mp4")
    video_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = _base_args(case) + ["--video-out", str(video_path)]
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = "0.00"
    env.setdefault("MPLCONFIGDIR", f"/tmp/mpl-p22-j5-{case.name}")
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    _write_text(log_path, combined)
    tpath = _extract_telemetry_path(combined)
    run_summary, rows = (None, [])
    if tpath is not None and tpath.exists():
        run_summary, rows = _read_jsonl(tpath)
    pass_basic = bool(proc.returncode == 0 and tpath is not None and run_summary is not None and len(rows) > 0)
    return CaseResult(
        case=case,
        command=cmd,
        returncode=int(proc.returncode),
        telemetry_path=(str(tpath) if tpath is not None else None),
        run_summary=run_summary,
        rows=rows,
        pass_basic=pass_basic,
        stdout_stderr_log=_rel(log_path),
    )


def _status_count(run_summary: dict[str, Any] | None, status: str) -> int:
    if not isinstance(run_summary, dict):
        return 0
    counts = run_summary.get("appendix_c_split_status_counts")
    if isinstance(counts, dict):
        return int(counts.get(status) or 0)
    counts_j = run_summary.get("appendix_c_split_status_counts_json")
    if isinstance(counts_j, str) and counts_j:
        try:
            obj = json.loads(counts_j)
            if isinstance(obj, dict):
                return int(obj.get(status) or 0)
        except json.JSONDecodeError:
            pass
    return 0


def _float_get(d: dict[str, Any] | None, key: str, default: float = 0.0) -> float:
    if not isinstance(d, dict):
        return default
    v = d.get(key)
    try:
        return float(v)
    except Exception:
        return default


def _extract_prepare_hash(result: CaseResult) -> str:
    eligible: list[tuple[int, str]] = []
    for r in result.rows:
        if str(r.get("appendix_c_split_status") or "") != "execution_eligible":
            continue
        step = int(r.get("normal_form_step") or 0)
        h = str(r.get("appendix_c_split_prepare_hash") or "")
        if h:
            eligible.append((step, h))
    if eligible:
        eligible.sort(key=lambda x: x[0])
        return str(eligible[0][1])
    # fallback: any non-empty hash on sampled rows
    hashes: list[str] = [str(r.get("appendix_c_split_prepare_hash") or "") for r in result.rows]
    hashes = [h for h in hashes if h]
    return hashes[0] if hashes else ""


def _first_row(rows: list[dict[str, Any]], predicate) -> dict[str, Any] | None:
    for r in rows:
        if predicate(r):
            return r
    return None


def _active_suffix_stats(rows: list[dict[str, Any]]) -> tuple[int | None, int | None, int, int, bool]:
    active_steps = [int(r.get("normal_form_step") or 0) for r in rows if bool(r.get("appendix_c_split_feedback_active"))]
    if not active_steps:
        return (None, None, 0, 0, False)
    first = active_steps[0]
    last = active_steps[-1]
    transitions = 0
    prev: bool | None = None
    for r in rows:
        cur = bool(r.get("appendix_c_split_feedback_active"))
        if prev is not None and cur != prev:
            transitions += 1
        prev = cur
    contiguous = active_steps == list(range(first, last + 1))
    return (first, last, len(active_steps), transitions, contiguous)


def _build_checks(cases: dict[str, CaseResult]) -> tuple[dict[str, bool], dict[str, Any]]:
    c1_exec = cases["execute_cell1_authoritative_120"]
    c4_exec = cases["execute_cell4_authoritative_120"]
    iface = cases["execute_interface_prohibited_1"]
    blocked = cases["execute_blocked_prohibited_1"]
    negative = cases["execute_negative_prohibited_1"]
    probe = cases["execute_probe_prohibited_1"]
    fb_fail = cases["execute_cell1_feedback_failclosed_120"]

    checks: dict[str, bool] = {}
    checks["all_cases_basic_pass"] = all(c.pass_basic for c in cases.values())

    # Stable admissible executes: exactly one committed split each and feedback-coupled suffix.
    c1_split_row = _first_row(c1_exec.rows, lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed")
    c4_split_row = _first_row(c4_exec.rows, lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed")
    c1_first, c1_last, c1_n_active, c1_transitions, c1_contig = _active_suffix_stats(c1_exec.rows)
    c4_first, c4_last, c4_n_active, c4_transitions, c4_contig = _active_suffix_stats(c4_exec.rows)

    checks["stable_execute_only_on_admissible_tranche_pass"] = bool(
        _status_count(c1_exec.run_summary, "split_executed") == 1
        and _status_count(c4_exec.run_summary, "split_executed") == 1
        and _status_count(iface.run_summary, "split_executed") == 0
        and _status_count(blocked.run_summary, "split_executed") == 0
        and _status_count(negative.run_summary, "split_executed") == 0
        and _status_count(probe.run_summary, "split_executed") == 0
    )
    checks["stable_execute_feedback_suffix_pass"] = bool(
        c1_split_row is not None
        and c4_split_row is not None
        and c1_first == int(c1_split_row.get("normal_form_step") or -2) + 1
        and c4_first == int(c4_split_row.get("normal_form_step") or -2) + 1
        and c1_last == int(len(c1_exec.rows))
        and c4_last == int(len(c4_exec.rows))
        and c1_n_active > 0
        and c4_n_active > 0
        and c1_contig
        and c4_contig
        and c1_transitions <= 1
        and c4_transitions <= 1
    )
    checks["stable_execute_feedback_core_coupling_positive_pass"] = bool(
        _float_get(c1_exec.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction") > 0.0
        and _float_get(c4_exec.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction") > 0.0
    )

    # Partition/boundedness constraints.
    def _partition_bounded_ok(split_row: dict[str, Any] | None, run_summary: dict[str, Any] | None) -> bool:
        if not isinstance(split_row, dict) or not isinstance(run_summary, dict):
            return False
        budget = split_row.get("appendix_c_split_support_partition_budget") or {}
        cap = int(budget.get("cap") or 0)
        used = int(budget.get("used") or 0)
        committed_count = int(split_row.get("appendix_c_split_committed_daughter_count") or 0)
        committed_budget = int(split_row.get("appendix_c_split_committed_support_budget_used") or 0)
        cumulative_budget_max = _float_get(run_summary, "appendix_c_split_cumulative_support_budget_used_max")
        cumulative_count_max = _float_get(run_summary, "appendix_c_split_cumulative_daughter_count_max")
        committed_budget_max = _float_get(run_summary, "appendix_c_split_committed_support_budget_used_max")
        committed_count_max = _float_get(run_summary, "appendix_c_split_committed_daughter_count_max")
        return bool(
            cap == 2
            and used == 2
            and committed_count == 2
            and committed_budget == 2
            and bool(split_row.get("appendix_c_split_support_partition_nonleaking")) is True
            and cumulative_budget_max <= 2.0
            and cumulative_count_max <= 2.0
            and committed_budget_max <= 2.0
            and committed_count_max <= 2.0
        )

    checks["partition_and_budget_boundedness_pass"] = bool(
        _partition_bounded_ok(c1_split_row, c1_exec.run_summary)
        and _partition_bounded_ok(c4_split_row, c4_exec.run_summary)
    )

    # Mask / map emission and coefficient bounds.
    def _feedback_digest_present(run_summary: dict[str, Any] | None) -> bool:
        if not isinstance(run_summary, dict):
            return False
        return bool(
            int(run_summary.get("appendix_c_split_feedback_owner_mask_digest_nonempty_count") or 0) > 0
            and int(run_summary.get("appendix_c_split_feedback_daughter_footprint_digest_nonempty_count") or 0) > 0
            and int(run_summary.get("appendix_c_split_feedback_coefficient_map_digest_nonempty_count") or 0) > 0
            and str(run_summary.get("appendix_c_split_feedback_owner_mask_digest_hash") or "") != ""
            and str(run_summary.get("appendix_c_split_feedback_daughter_footprint_digest_hash") or "") != ""
            and str(run_summary.get("appendix_c_split_feedback_coefficient_map_digest_hash") or "") != ""
        )

    def _coeff_bounds_ok(rows: list[dict[str, Any]], run_summary: dict[str, Any] | None) -> bool:
        beta = _float_get(run_summary, "appendix_c_split_feedback_coupling_beta", default=0.15)
        lo = max(1e-6, 1.0 - beta) - 1e-6
        hi = 1.0 + 1e-6
        active_rows = [r for r in rows if bool(r.get("appendix_c_split_feedback_core_coupling_applied"))]
        if not active_rows:
            return False
        for r in active_rows:
            cmin = _float_get(r, "appendix_c_split_feedback_core_coefficient_min", default=1.0)
            cmax = _float_get(r, "appendix_c_split_feedback_core_coefficient_max", default=1.0)
            cmean = _float_get(r, "appendix_c_split_feedback_core_coefficient_mean", default=1.0)
            if not (lo <= cmin <= cmean <= cmax <= hi):
                return False
        return True

    checks["feedback_mask_and_coeff_contract_pass"] = bool(
        _feedback_digest_present(c1_exec.run_summary)
        and _feedback_digest_present(c4_exec.run_summary)
        and _coeff_bounds_ok(c1_exec.rows, c1_exec.run_summary)
        and _coeff_bounds_ok(c4_exec.rows, c4_exec.run_summary)
    )

    # Prohibited/control hard-zero.
    def _hard_zero(case: CaseResult) -> bool:
        rs = case.run_summary or {}
        return bool(
            _status_count(rs, "split_executed") == 0
            and _float_get(rs, "appendix_c_split_execute_action_fraction") == 0.0
            and _float_get(rs, "appendix_c_split_feedback_active_fraction") == 0.0
            and _float_get(rs, "appendix_c_split_feedback_core_coupling_applied_fraction") == 0.0
        )

    checks["prohibited_control_hard_zero_pass"] = bool(
        _hard_zero(iface) and _hard_zero(blocked) and _hard_zero(negative) and _hard_zero(probe)
    )

    # Feedback fail-closed disable-only fallback while preserving split history/commit.
    fb_row = _first_row(
        fb_fail.rows,
        lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed",
    )
    checks["feedback_fail_closed_disable_only_preserve_commit_pass"] = bool(
        fb_row is not None
        and str(fb_row.get("appendix_c_split_runtime_action") or "") == "execute_split"
        and str(fb_row.get("appendix_c_split_event_id") or "") != ""
        and isinstance(fb_row.get("appendix_c_split_daughter_identity_ids"), list)
        and len(fb_row.get("appendix_c_split_daughter_identity_ids") or []) == 2
        and bool(fb_row.get("appendix_c_split_feedback_fail_closed")) is True
        and str(fb_row.get("appendix_c_split_feedback_fail_closed_reason") or "").startswith(
            "failure_code_not_allowed_"
        )
        and bool(fb_row.get("appendix_c_split_feedback_active")) is False
        and _status_count(fb_fail.run_summary, "split_executed") == 1
        and _float_get(fb_fail.run_summary, "appendix_c_split_execute_action_fraction") > 0.0
        and _float_get(fb_fail.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction") == 0.0
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())

    extras = {
        "execute_cell1_split_step": int(c1_split_row.get("normal_form_step") or 0) if c1_split_row else None,
        "execute_cell4_split_step": int(c4_split_row.get("normal_form_step") or 0) if c4_split_row else None,
        "execute_cell1_feedback_active_fraction": _float_get(
            c1_exec.run_summary, "appendix_c_split_feedback_active_fraction"
        ),
        "execute_cell4_feedback_active_fraction": _float_get(
            c4_exec.run_summary, "appendix_c_split_feedback_active_fraction"
        ),
        "prohibited_executed_counts": {
            "interface": _status_count(iface.run_summary, "split_executed"),
            "blocked": _status_count(blocked.run_summary, "split_executed"),
            "negative": _status_count(negative.run_summary, "split_executed"),
            "probe": _status_count(probe.run_summary, "split_executed"),
        },
        "fallback_feedback_fail_closed_reason": str(
            (fb_row or {}).get("appendix_c_split_feedback_fail_closed_reason") or ""
        ),
    }
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J5 Bounded Feedback Execution Runner",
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
            f"gpu={case['cuda_device']} telemetry={case['telemetry_path'] or 'none'}"
        )
    return "\n".join(lines) + "\n"


def _parse_devices(text: str) -> list[str]:
    vals = [x.strip() for x in str(text).split(",") if x.strip()]
    if not vals:
        raise ValueError("--cuda-devices must not be empty")
    return vals


def _run_phase(
    phase_name: str,
    defs: list[CaseDef],
    *,
    devices: list[str],
    logs_dir: Path,
) -> dict[str, tuple[CaseResult, str]]:
    out: dict[str, tuple[CaseResult, str]] = {}
    if not defs:
        return out
    with ThreadPoolExecutor(max_workers=min(len(defs), len(devices))) as ex:
        futs = []
        for idx, case in enumerate(defs):
            dev = devices[idx % len(devices)]
            log_path = logs_dir / f"{phase_name}-{case.name}.log"
            futs.append((case.name, dev, ex.submit(_run_case, case, cuda_device=dev, log_path=log_path)))
        for name, dev, fut in futs:
            res = fut.result()
            out[name] = (res, dev)
    return out


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    p.add_argument("--allow-overwrite", action="store_true")
    p.add_argument("--cuda-devices", default="0,1,2,3")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not bool(args.allow_overwrite):
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. "
            "Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    logs_dir = out_root / "logs"
    reports.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)

    devices = _parse_devices(args.cuda_devices)

    # Create a strict fail-closed feedback policy variant for disable-only fallback validation.
    fallback_policy_path = out_root / "policies" / "p22_appendix_c_split_feedback_execution_policy_disallow_none_v1.json"
    fallback_policy = copy.deepcopy(_read_json(FEEDBACK_POLICY_PATH))
    fallback_policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_disallow_none_v1"
    contract = fallback_policy.get("policy_contract") or {}
    failure_adm = contract.get("failure_uncertainty_admissibility") or {}
    failure_adm["allowed_codes"] = ["prerequisites_missing_not_attempted"]
    failure_adm["disallowed_codes_fail_closed"] = True
    contract["failure_uncertainty_admissibility"] = failure_adm
    fallback_policy["policy_contract"] = contract
    _write_json(fallback_policy_path, fallback_policy)

    # Phase A: prepare-hash acquisition (cell1/cell4).
    prepare_defs = [
        CaseDef(
            name="prepare_cell1_seed_hash_120",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="split_execution_prepare_only",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=120,
        ),
        CaseDef(
            name="prepare_cell4_seed_hash_120",
            cell="cell4",
            packet_id=CELL4_PACKET,
            init_field=CELL4_INIT,
            spark_threshold_closure_slope=0.50,
            split_mode="split_execution_prepare_only",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=120,
        ),
    ]
    prep_results = _run_phase("phaseA", prepare_defs, devices=devices, logs_dir=logs_dir)
    prep_cell1 = prep_results["prepare_cell1_seed_hash_120"][0]
    prep_cell4 = prep_results["prepare_cell4_seed_hash_120"][0]
    hash_cell1 = _extract_prepare_hash(prep_cell1)
    hash_cell4 = _extract_prepare_hash(prep_cell4)
    if not hash_cell1 or not hash_cell4:
        raise RuntimeError("Failed to derive non-empty prepare hash for one or more stable cells.")

    # Phase B: stable execute on authoritative tranche.
    execute_defs = [
        CaseDef(
            name="execute_cell1_authoritative_120",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=120,
            expected_hash=hash_cell1,
        ),
        CaseDef(
            name="execute_cell4_authoritative_120",
            cell="cell4",
            packet_id=CELL4_PACKET,
            init_field=CELL4_INIT,
            spark_threshold_closure_slope=0.50,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=120,
            expected_hash=hash_cell4,
        ),
    ]
    exec_results = _run_phase("phaseB", execute_defs, devices=devices, logs_dir=logs_dir)

    # Phase C: prohibited/control hard-zero + disable-only fallback.
    controls_defs = [
        CaseDef(
            name="execute_interface_prohibited_1",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="interface_replacement_split_adjacent",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=1,
            expected_hash=hash_cell1,
        ),
        CaseDef(
            name="execute_blocked_prohibited_1",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="blocked_split_adjacent",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=1,
            expected_hash=hash_cell1,
        ),
        CaseDef(
            name="execute_negative_prohibited_1",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="negative_control",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=1,
            expected_hash=hash_cell1,
            action_packet_id=NEGATIVE_PACKET,
        ),
        CaseDef(
            name="execute_probe_prohibited_1",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="negative_control",
            validation_path="comparator_probe",
            cadence=5,
            headless_steps=1,
            expected_hash=hash_cell1,
            action_packet_id=NEGATIVE_PACKET,
        ),
        CaseDef(
            name="execute_cell1_feedback_failclosed_120",
            cell="cell1",
            packet_id=CELL1_PACKET,
            init_field=CELL1_INIT,
            spark_threshold_closure_slope=0.35,
            split_mode="execute_split",
            regime_label="routeb_legible_split_support",
            validation_path="authoritative_acceptance",
            cadence=10,
            headless_steps=120,
            expected_hash=hash_cell1,
            feedback_policy_id="p22_appendix_c_split_feedback_execution_policy_disallow_none_v1",
            feedback_policy_path=fallback_policy_path,
        ),
    ]
    ctrl_results = _run_phase("phaseC", controls_defs, devices=devices, logs_dir=logs_dir)

    # Merge all results in deterministic order.
    all_results: list[tuple[CaseResult, str]] = []
    for name in ("prepare_cell1_seed_hash_120", "prepare_cell4_seed_hash_120"):
        all_results.append(prep_results[name])
    for name in ("execute_cell1_authoritative_120", "execute_cell4_authoritative_120"):
        all_results.append(exec_results[name])
    for name in (
        "execute_interface_prohibited_1",
        "execute_blocked_prohibited_1",
        "execute_negative_prohibited_1",
        "execute_probe_prohibited_1",
        "execute_cell1_feedback_failclosed_120",
    ):
        all_results.append(ctrl_results[name])

    case_map = {res.case.name: res for res, _ in all_results}
    checks, extras = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j5_bounded_feedback_execution_runner",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "split_policy_path": _rel(SPLIT_POLICY_PATH),
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "feedback_policy_path": _rel(FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": _sha256(FEEDBACK_POLICY_PATH),
            "feedback_policy_fallback_path": _rel(fallback_policy_path),
            "feedback_policy_fallback_sha256": _sha256(fallback_policy_path),
            "cuda_devices": list(devices),
            "hash_seed_prepare_cases": {
                "cell1": hash_cell1,
                "cell4": hash_cell4,
            },
        },
        "checks": checks,
        "extras": extras,
        "cases": [
            {
                "name": res.case.name,
                "cuda_device": dev,
                "command": res.command,
                "returncode": res.returncode,
                "pass_basic": res.pass_basic,
                "telemetry_path": res.telemetry_path,
                "stdout_stderr_log": res.stdout_stderr_log,
                "run_summary_focus": {
                    "steps_total": (res.run_summary or {}).get("steps_total"),
                    "appendix_c_split_status_counts": (res.run_summary or {}).get(
                        "appendix_c_split_status_counts"
                    ),
                    "appendix_c_split_execute_action_fraction": (res.run_summary or {}).get(
                        "appendix_c_split_execute_action_fraction"
                    ),
                    "appendix_c_split_feedback_active_fraction": (res.run_summary or {}).get(
                        "appendix_c_split_feedback_active_fraction"
                    ),
                    "appendix_c_split_feedback_core_coupling_applied_fraction": (
                        (res.run_summary or {}).get("appendix_c_split_feedback_core_coupling_applied_fraction")
                    ),
                    "appendix_c_split_cumulative_support_budget_used_max": (
                        (res.run_summary or {}).get("appendix_c_split_cumulative_support_budget_used_max")
                    ),
                    "appendix_c_split_cumulative_daughter_count_max": (
                        (res.run_summary or {}).get("appendix_c_split_cumulative_daughter_count_max")
                    ),
                },
            }
            for res, dev in all_results
        ],
    }

    summary_json = reports / "p22_j5_bounded_feedback_execution_runner_summary_v1.json"
    summary_md = reports / "p22_j5_bounded_feedback_execution_runner_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [summary_json, summary_md, fallback_policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j5_bounded_feedback_execution_runner",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
