#!/usr/bin/env python3
"""Appendix J-E J3 core hook insertion and coupling validation."""

from __future__ import annotations

import argparse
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

SUMMARY_SCHEMA_ID = "p22_j3_core_coupling_validation_summary_v1"
POLICY_ID = "p22_j3_core_coupling_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S117-e064-i17-appendixje-j3-core-coupling-2026-03-23-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STAGE_NAME = "post_core_pre_closure"
STABLE_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
HEADLESS_STEPS = 700
CADENCE = 10


@dataclass
class CaseResult:
    name: str
    cmd: list[str]
    returncode: int
    pass_basic: bool
    telemetry_path: str | None
    run_summary: dict[str, Any] | None
    rows: list[dict[str, Any]]
    stdout_stderr: str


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
    out: dict[str, Any] | None = None
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(row.get("stage") or "") == stage:
                out = row
    return out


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
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if str(row.get("stage") or "") == stage:
                rows.append(row)
    return rows


def _base_args(*, split_mode: str, expected_hash: str = "") -> list[str]:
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
        # 21E + I-A aligned envelope (same decisive execution lane family).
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
        "0.35",
        "--headless-steps",
        str(HEADLESS_STEPS),
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        str(CADENCE),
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
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        SPLIT_POLICY_ID,
        "--appendix-c-split-policy-path",
        str(SPLIT_POLICY_PATH),
        "--appendix-c-split-packet-id",
        STABLE_PACKET,
        "--appendix-c-split-mode",
        split_mode,
        "--appendix-c-split-feedback-enabled",
        "--appendix-c-split-feedback-policy-id",
        FEEDBACK_POLICY_ID,
        "--appendix-c-split-feedback-policy-path",
        str(FEEDBACK_POLICY_PATH),
    ]
    if expected_hash:
        args.extend(["--appendix-c-split-expected-prepare-hash", expected_hash])
    return args


def _run_case(name: str, cmd: list[str], *, cuda_device: str) -> CaseResult:
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    env.setdefault("MPLCONFIGDIR", f"/tmp/mpl-p22-j3-{name}")
    # keep same decisive packet-family force scale from I7 cell1 runs
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = "0.00"
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    out = proc.stdout + proc.stderr
    telemetry = _extract_telemetry_path(out)
    rows = _read_jsonl_rows(telemetry, STAGE_NAME) if telemetry else []
    run_summary = _read_jsonl_last(telemetry, "run_summary") if telemetry else None
    return CaseResult(
        name=name,
        cmd=cmd,
        returncode=int(proc.returncode),
        pass_basic=bool(proc.returncode == 0),
        telemetry_path=(str(telemetry) if telemetry else None),
        run_summary=run_summary,
        rows=rows,
        stdout_stderr=out,
    )


def _find_first_split_executed(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    for row in rows:
        if (
            str(row.get("appendix_c_split_status") or "") == "split_executed"
            and str(row.get("appendix_c_split_runtime_action") or "") == "execute_split"
        ):
            return row
    return None


def _row_by_step(rows: list[dict[str, Any]], step: int) -> dict[str, Any] | None:
    for row in rows:
        if int(row.get("normal_form_step") or -1) == int(step):
            return row
    return None


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keep = [
        "steps_total",
        "appendix_c_split_status_counts_json",
        "appendix_c_split_reason_counts_json",
        "appendix_c_split_execute_action_fraction",
        "appendix_c_split_feedback_active_fraction",
        "appendix_c_split_feedback_core_coupling_applied_fraction",
        "appendix_c_split_feedback_core_coefficient_mean",
        "appendix_c_split_feedback_activation_step_min",
        "appendix_c_split_feedback_activation_step_max",
        "appendix_c_split_feedback_mode",
        "appendix_c_split_feedback_coupling_beta",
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
    ]
    return {k: run.get(k) for k in keep}


def _focus_row(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    keep = [
        "normal_form_step",
        "appendix_c_split_status",
        "appendix_c_split_reason",
        "appendix_c_split_runtime_action",
        "appendix_c_split_prepare_hash",
        "appendix_c_split_prepare_hash_match_pass",
        "appendix_c_split_feedback_active",
        "appendix_c_split_feedback_activation_step",
        "appendix_c_split_feedback_owner_mask_digest",
        "appendix_c_split_feedback_daughter_footprint_digest",
        "appendix_c_split_feedback_coefficient_map_digest",
        "appendix_c_split_feedback_fail_closed",
        "appendix_c_split_feedback_fail_closed_reason",
        "appendix_c_split_feedback_core_coupling_applied",
        "appendix_c_split_feedback_core_coefficient_mean",
        "appendix_c_split_feedback_core_coefficient_min",
        "appendix_c_split_feedback_core_coefficient_max",
        "appendix_c_split_feedback_core_activation_step",
    ]
    return {k: row.get(k) for k in keep}


def _build_checks(prepare: CaseResult, execute_r1: CaseResult, execute_r2: CaseResult) -> tuple[dict[str, bool], dict[str, Any]]:
    checks: dict[str, bool] = {}
    extras: dict[str, Any] = {}

    checks["prepare_case_basic_pass"] = bool(prepare.pass_basic)
    checks["execute_r1_case_basic_pass"] = bool(execute_r1.pass_basic)
    checks["execute_r2_case_basic_pass"] = bool(execute_r2.pass_basic)

    prepare_hash = ""
    for row in prepare.rows:
        if str(row.get("appendix_c_split_status") or "") == "execution_eligible":
            prepare_hash = str(row.get("appendix_c_split_prepare_hash") or "")
            if prepare_hash:
                break
    checks["prepare_hash_nonempty_pass"] = bool(prepare_hash != "")
    extras["prepare_hash"] = prepare_hash

    ex1 = _find_first_split_executed(execute_r1.rows)
    ex2 = _find_first_split_executed(execute_r2.rows)
    checks["split_executed_observed_r1_pass"] = bool(ex1 is not None)
    checks["split_executed_observed_r2_pass"] = bool(ex2 is not None)

    t1 = int(ex1.get("normal_form_step") or -1) if ex1 else -1
    t2 = int(ex2.get("normal_form_step") or -1) if ex2 else -1
    a1 = _row_by_step(execute_r1.rows, t1 + 1) if ex1 else None
    a2 = _row_by_step(execute_r2.rows, t2 + 1) if ex2 else None
    extras["execute_r1_split_step"] = t1
    extras["execute_r2_split_step"] = t2
    extras["execute_r1_split_row"] = _focus_row(ex1)
    extras["execute_r2_split_row"] = _focus_row(ex2)
    extras["execute_r1_activation_row"] = _focus_row(a1)
    extras["execute_r2_activation_row"] = _focus_row(a2)

    checks["non_retroactive_commit_step_pass"] = bool(
        ex1 is not None
        and bool(ex1.get("appendix_c_split_feedback_active")) is False
        and bool(ex1.get("appendix_c_split_feedback_core_coupling_applied")) is False
        and int(ex1.get("appendix_c_split_feedback_activation_step") or -1) == t1 + 1
    )
    checks["activation_tplus1_core_coupling_pass"] = bool(
        a1 is not None
        and bool(a1.get("appendix_c_split_feedback_active")) is True
        and bool(a1.get("appendix_c_split_feedback_core_coupling_applied")) is True
        and float(a1.get("appendix_c_split_feedback_core_coefficient_mean") or 1.0) < 1.0
        and str(a1.get("appendix_c_split_feedback_owner_mask_digest") or "") != ""
        and str(a1.get("appendix_c_split_feedback_coefficient_map_digest") or "") != ""
    )

    def _persistence_ok(rows: list[dict[str, Any]], start_step: int) -> bool:
        after = [r for r in rows if int(r.get("normal_form_step") or -1) >= int(start_step)]
        if not after:
            return False
        return all(
            bool(r.get("appendix_c_split_feedback_active")) and bool(
                r.get("appendix_c_split_feedback_core_coupling_applied")
            )
            for r in after
        )

    checks["latched_persistence_r1_pass"] = bool(ex1 is not None and _persistence_ok(execute_r1.rows, t1 + 1))
    checks["latched_persistence_r2_pass"] = bool(ex2 is not None and _persistence_ok(execute_r2.rows, t2 + 1))

    rs_p = prepare.run_summary or {}
    rs_1 = execute_r1.run_summary or {}
    rs_2 = execute_r2.run_summary or {}
    checks["prepare_no_core_coupling_pass"] = bool(
        float(rs_p.get("appendix_c_split_feedback_core_coupling_applied_fraction") or 0.0) == 0.0
    )
    checks["execute_core_coupling_present_pass"] = bool(
        float(rs_1.get("appendix_c_split_feedback_core_coupling_applied_fraction") or 0.0) > 0.0
        and float(rs_1.get("appendix_c_split_feedback_core_coefficient_mean") or 1.0) < 1.0
    )
    checks["determinism_matched_r1_r2_pass"] = bool(
        ex1 is not None
        and ex2 is not None
        and t1 == t2
        and int((a1 or {}).get("appendix_c_split_feedback_activation_step") or -1)
        == int((a2 or {}).get("appendix_c_split_feedback_activation_step") or -2)
        and str((a1 or {}).get("appendix_c_split_feedback_coefficient_map_digest") or "")
        == str((a2 or {}).get("appendix_c_split_feedback_coefficient_map_digest") or "")
    )
    checks["envelope_21e_fields_pass"] = bool(
        str(rs_1.get("closure_mode") or "") == "soft"
        and str(rs_1.get("domain_mode") or "") == "adaptive"
        and str(rs_1.get("nonlocal_mode") or "") == "on"
        and int(rs_1.get("domain_adapt_interval") or -1) == 3
        and str(rs_1.get("homeostat_mode") or "") == "domain"
        and str(rs_1.get("homeostat_target") or "") == "A_active"
        and str(rs_1.get("homeostat_setpoint_policy") or "") == "VALUE"
        and float(rs_1.get("homeostat_gain") or -1.0) == 0.0005
        and float(rs_1.get("homeostat_cap") or -1.0) == 0.02
        and float(rs_1.get("homeostat_ema_gamma") or -1.0) == 0.02
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())

    extras["prepare_run_summary_focus"] = _focus_run(rs_p)
    extras["execute_r1_run_summary_focus"] = _focus_run(rs_1)
    extras["execute_r2_run_summary_focus"] = _focus_run(rs_2)
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J3 Core Coupling Validation",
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
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. "
            "Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"

    prepare = _run_case(
        "prepare_cell1_r1",
        _base_args(split_mode="split_execution_prepare_only"),
        cuda_device="0",
    )
    prepare_hash = ""
    for row in prepare.rows:
        if str(row.get("appendix_c_split_status") or "") == "execution_eligible":
            prepare_hash = str(row.get("appendix_c_split_prepare_hash") or "")
            if prepare_hash:
                break

    ex1_cmd = _base_args(split_mode="execute_split", expected_hash=prepare_hash)
    ex2_cmd = _base_args(split_mode="execute_split", expected_hash=prepare_hash)
    with ThreadPoolExecutor(max_workers=2) as pool:
        fut1 = pool.submit(_run_case, "execute_cell1_r1", ex1_cmd, cuda_device="0")
        fut2 = pool.submit(_run_case, "execute_cell1_r2", ex2_cmd, cuda_device="1")
        execute_r1 = fut1.result()
        execute_r2 = fut2.result()

    checks, extras = _build_checks(prepare, execute_r1, execute_r2)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j3_core_hook_coupling_validation",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "split_policy_path": _rel(SPLIT_POLICY_PATH),
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "feedback_policy_path": _rel(FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": _sha256(FEEDBACK_POLICY_PATH),
        },
        "checks": checks,
        "extras": extras,
        "cases": {
            "prepare_cell1_r1": {
                "returncode": prepare.returncode,
                "pass_basic": prepare.pass_basic,
                "telemetry_path": prepare.telemetry_path,
                "run_summary": _focus_run(prepare.run_summary),
            },
            "execute_cell1_r1": {
                "returncode": execute_r1.returncode,
                "pass_basic": execute_r1.pass_basic,
                "telemetry_path": execute_r1.telemetry_path,
                "run_summary": _focus_run(execute_r1.run_summary),
            },
            "execute_cell1_r2": {
                "returncode": execute_r2.returncode,
                "pass_basic": execute_r2.pass_basic,
                "telemetry_path": execute_r2.telemetry_path,
                "run_summary": _focus_run(execute_r2.run_summary),
            },
        },
    }

    summary_json = reports / "p22_j3_core_coupling_validation_summary_v1.json"
    summary_md = reports / "p22_j3_core_coupling_validation_summary_v1.md"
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
            "phase": "appendix_je_j3_core_hook_coupling_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()

