#!/usr/bin/env python3
"""Appendix I-A I7 authoritative long-horizon execution validation (700-step lane)."""

from __future__ import annotations

import argparse
import concurrent.futures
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

SUMMARY_SCHEMA_ID = "p22_i7_authoritative_execution_long_horizon_summary_v1"
POLICY_ID = "p22_i7_authoritative_execution_long_horizon_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S104-e055-i16-appendixia-i7-long-horizon-2026-03-21-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
STAGE_NAME = "post_core_pre_closure"
STABLE_PACKETS = [
    "fs0p00-tb0p50-ss0p08-sl0p35::cell1",
    "fs0p10-tb0p50-ss0p08-sl0p50::cell4",
]
NEGATIVE_PACKET = "negative_control::cell1"
HEADLESS_STEPS_LONG = 700
CADENCE = 10
PROBE_STEPS = 1

COMBO_DEFAULT = {
    "spark_softness": "0.08",
    "spark_threshold_base": "0.50",
    "spark_threshold_closure_slope": "0.35",
    "force_scale": "0.05",
}
COMBO_PARAMS = {
    "fs0p00-tb0p50-ss0p08-sl0p35": {
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.35",
        "force_scale": "0.00",
    },
    "fs0p10-tb0p50-ss0p08-sl0p50": {
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.50",
        "force_scale": "0.10",
    },
}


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


def _packet_combo_params(packet_id: str) -> dict[str, str]:
    combo_id = str(packet_id or "").split("::", 1)[0].strip()
    return dict(COMBO_PARAMS.get(combo_id, COMBO_DEFAULT))


def _flag_value(cmd: list[str], flag: str) -> str | None:
    try:
        idx = cmd.index(flag)
    except ValueError:
        return None
    if idx + 1 >= len(cmd):
        return None
    return str(cmd[idx + 1])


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
    combo_packet_id = str(split_packet_id or action_packet_id or "")
    combo = _packet_combo_params(combo_packet_id)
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
        # 21E locked dt-drop envelope (authoritative runtime envelope for spark semantics).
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
        str(combo["spark_softness"]),
        "--spark-threshold-base",
        str(combo["spark_threshold_base"]),
        "--spark-threshold-closure-slope",
        str(combo["spark_threshold_closure_slope"]),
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


def _run_case(name: str, cmd: list[str], mpl_dir: str, gpu_id: int | None = None) -> CaseResult:
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", mpl_dir)
    packet_id = (
        _flag_value(cmd, "--appendix-c-split-packet-id")
        or _flag_value(cmd, "--appendix-c-action-packet-id")
        or ""
    )
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = _packet_combo_params(packet_id)["force_scale"]
    if gpu_id is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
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


def _run_round(
    specs: list[tuple[str, list[str], int]],
    *,
    mpl_index_start: int,
) -> tuple[list[CaseResult], int]:
    if not specs:
        return [], mpl_index_start
    max_workers = max(1, min(4, len(specs)))
    future_to_name: dict[concurrent.futures.Future[CaseResult], str] = {}
    ordered_names = [name for name, _, _ in specs]
    by_name: dict[str, CaseResult] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as pool:
        for idx, (name, cmd, gpu_id) in enumerate(specs):
            mpl_dir = f"/tmp/mpl-p22-i7-{mpl_index_start + idx}"
            print(f"[I7] start {name} gpu={gpu_id}", flush=True)
            fut = pool.submit(_run_case, name, cmd, mpl_dir, gpu_id)
            future_to_name[fut] = name
        for fut in concurrent.futures.as_completed(future_to_name):
            res = fut.result()
            by_name[res.name] = res
            print(f"[I7] done {res.name} rc={res.returncode}", flush=True)
    ordered = [by_name[name] for name in ordered_names]
    return ordered, mpl_index_start + len(specs)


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


def _cell_key(packet_id: str) -> str:
    return packet_id.split("::")[-1]


def _build_checks(cases: dict[str, CaseResult], split_policy: dict[str, Any]) -> tuple[dict[str, bool], dict[str, Any]]:
    checks: dict[str, bool] = {}

    # Basic process-level checks.
    for name, case in cases.items():
        checks[f"{name}_basic_pass"] = bool(case.pass_basic)

    det_contract = ((split_policy.get("policy_contract") or {}).get("determinism_scope_contract") or {})

    executed_counts_by_cell: dict[str, dict[str, int]] = {}
    executed_steps: dict[str, int] = {}

    for packet in STABLE_PACKETS:
        cell = _cell_key(packet)
        prep = cases[f"prepare_{cell}"]
        exe1 = cases[f"execute_{cell}_r1"]
        exe2 = cases[f"execute_{cell}_r2"]

        prep_row = _first_row_by_status(prep.stage_rows, "execution_eligible")
        exe1_row = _first_row_by_status(exe1.stage_rows, "split_executed")
        exe2_row = _first_row_by_status(exe2.stage_rows, "split_executed")
        step = int((exe1_row or {}).get("normal_form_step") or 0)
        executed_steps[cell] = step

        rs1 = exe1.run_summary or {}
        rs2 = exe2.run_summary or {}

        c1 = int(_status_count(rs1, "split_executed"))
        c2 = int(_status_count(rs2, "split_executed"))
        executed_counts_by_cell[cell] = {"r1": c1, "r2": c2}

        checks[f"{cell}_prepare_seed_hash_present_pass"] = bool(
            prep_row is not None and str(prep_row.get("appendix_c_split_prepare_hash") or "") != ""
        )
        checks[f"{cell}_long_horizon_executed_positive_pass"] = bool(c1 > 0 and c2 > 0)
        checks[f"{cell}_post_execution_splitaware_authoritative_pass"] = bool(
            exe1_row is not None
            and bool(exe1_row.get("appendix_c_instrumentation_split_aware_observer_emitted")) is True
            and bool(exe1_row.get("appendix_c_instrumentation_legacy_observer_emitted")) is True
            and bool(exe1_row.get("appendix_c_split_post_execution_observer_validated")) is True
        )
        checks[f"{cell}_legacy_only_execution_certification_forbidden_pass"] = bool(
            exe1_row is not None
            and not (
                str(exe1_row.get("appendix_c_instrumentation_status") or "") == "baseline_only"
                and str(exe1_row.get("appendix_c_split_status") or "") == "split_executed"
            )
            and bool(rs1.get("appendix_c_instrumentation_legacy_only_forbidden")) is True
        )
        checks[f"{cell}_h_style_observer_truth_post_execution_pass"] = bool(
            exe1_row is not None
            and str(exe1_row.get("appendix_c_instrumentation_route_semantics_status") or "") == "preserved"
            and str(exe1_row.get("appendix_c_instrumentation_window_semantics_status") or "") == "preserved"
            and str(exe1_row.get("appendix_c_instrumentation_topology_semantics_status") or "") == "preserved"
            and str(exe1_row.get("appendix_c_instrumentation_blocked_semantics_status") or "") == "preserved"
        )
        checks[f"{cell}_lower_layer_non_override_post_execution_pass"] = bool(
            exe1_row is not None
            and exe2_row is not None
            and bool(exe1_row.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
            and bool(exe2_row.get("appendix_c_split_lower_layer_truth_non_override_pass")) is True
            and str(exe1_row.get("appendix_c_event_status") or "")
            == str(exe2_row.get("appendix_c_event_status") or "")
            and str(exe1_row.get("appendix_c_action_status") or "")
            == str(exe2_row.get("appendix_c_action_status") or "")
            and str(exe1_row.get("appendix_c_instrumentation_status") or "")
            == str(exe2_row.get("appendix_c_instrumentation_status") or "")
        )
        checks[f"{cell}_run_scope_accumulators_source_of_truth_pass"] = bool(
            "appendix_c_split_cumulative_support_budget_used_max" in rs1
            and "appendix_c_split_cumulative_daughter_count_max" in rs1
            and "appendix_c_split_committed_support_budget_used_max" in rs1
            and "appendix_c_split_committed_daughter_count_max" in rs1
            and float(rs1.get("appendix_c_split_committed_support_budget_used_max") or 0.0) > 0.0
            and float(rs1.get("appendix_c_split_committed_daughter_count_max") or 0.0) > 0.0
        )
        checks[f"{cell}_matched_device_determinism_pass"] = bool(
            str((rs1.get("appendix_c_split_status_counts") or {}))
            == str((rs2.get("appendix_c_split_status_counts") or {}))
            and str((rs1.get("appendix_c_instrumentation_divergence_report_id_hash") or ""))
            == str((rs2.get("appendix_c_instrumentation_divergence_report_id_hash") or ""))
        )

    mismatch = cases["execute_mismatch_hash_cell1"]
    missing = cases["execute_missing_hash_cell1"]
    probe = cases["execute_probe_control"]

    mismatch_row = _first_row_by_fail_reason(mismatch.stage_rows, "prepare_hash_mismatch_execute")
    missing_row = _first_row_by_fail_reason(missing.stage_rows, "expected_prepare_hash_missing")
    if missing_row is None:
        missing_row = _first_row_by_fail_reason(missing.stage_rows, "prepare_mode_required")

    checks["mismatch_hash_fail_closed_zero_commit_pass"] = bool(
        mismatch_row is not None
        and str(mismatch_row.get("appendix_c_split_prepare_hash") or "") != ""
        and str(mismatch_row.get("appendix_c_split_event_id") or "") != ""
        and str(mismatch_row.get("appendix_c_split_status") or "none") == "none"
        and str(mismatch_row.get("appendix_c_split_runtime_action") or "none") == "none"
        and int(mismatch_row.get("appendix_c_split_committed_daughter_count") or 0) == 0
        and int(mismatch_row.get("appendix_c_split_committed_support_budget_used") or 0) == 0
        and _status_count(mismatch.run_summary, "split_executed") == 0
    )
    checks["missing_hash_fail_closed_zero_commit_pass"] = bool(
        missing_row is not None
        and str(missing_row.get("appendix_c_split_status") or "none") == "none"
        and str(missing_row.get("appendix_c_split_runtime_action") or "none") == "none"
        and bool(missing_row.get("appendix_c_split_fail_closed")) is True
        and _status_count(missing.run_summary, "split_executed") == 0
    )
    checks["compatibility_allowance_validator_only_not_gate_relaxation_pass"] = bool(
        checks["missing_hash_fail_closed_zero_commit_pass"]
    )
    checks["probe_rows_excluded_and_zero_execution_pass"] = bool(
        bool((probe.run_summary or {}).get("appendix_c_instrumentation_probe_excluded_by_rule")) is True
        and _status_count(probe.run_summary, "split_executed") == 0
    )
    checks["cross_device_geometry_hash_diagnostic_only_contract_locked_pass"] = bool(
        bool(det_contract.get("cross_device_geometry_hash_diagnostic_only_unless_promoted"))
    )

    checks["all_pass"] = all(bool(v) for v in checks.values())

    extras: dict[str, Any] = {
        "headless_steps": HEADLESS_STEPS_LONG,
        "cadence": CADENCE,
        "executed_counts_by_cell": executed_counts_by_cell,
        "executed_steps_by_cell": executed_steps,
        "executed_split_count_mismatch_hash_case": int(_status_count(mismatch.run_summary, "split_executed")),
        "executed_split_count_missing_hash_case": int(_status_count(missing.run_summary, "split_executed")),
        "executed_split_count_probe": int(_status_count(probe.run_summary, "split_executed")),
    }

    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 I7 Authoritative Long-Horizon Execution Validation",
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
    parser.add_argument(
        "--gpu-ids",
        default="0,1,2,3",
        help="Comma-separated GPU ids used for parallel case rounds (default: 0,1,2,3).",
    )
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
    gpu_ids = [int(x.strip()) for x in str(args.gpu_ids).split(",") if x.strip() != ""]
    if len(gpu_ids) < 4:
        raise ValueError("I7 long-horizon runner requires 4 gpu ids (e.g. --gpu-ids 0,1,2,3).")

    cell1_packet = STABLE_PACKETS[0]
    cell4_packet = STABLE_PACKETS[1]

    cases: list[CaseResult] = []
    mpl_index = 0

    # Round 1: prepare + baseline on all 4 GPUs.
    round1_specs = [
        (
            "prepare_cell1",
            _base_args(
                split_enabled=True,
                split_mode="split_execution_prepare_only",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[0],
        ),
        (
            "prepare_cell4",
            _base_args(
                split_enabled=True,
                split_mode="split_execution_prepare_only",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell4_packet,
                split_packet_id=cell4_packet,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[1],
        ),
        (
            "baseline_cell1",
            _base_args(
                split_enabled=False,
                split_mode="split_execution_prepare_only",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[2],
        ),
        (
            "baseline_cell4",
            _base_args(
                split_enabled=False,
                split_mode="split_execution_prepare_only",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell4_packet,
                split_packet_id=cell4_packet,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[3],
        ),
    ]
    round1_results, mpl_index = _run_round(round1_specs, mpl_index_start=mpl_index)
    cases.extend(round1_results)
    case_map = {c.name: c for c in cases}

    prep1 = _first_row_by_status(case_map["prepare_cell1"].stage_rows, "execution_eligible")
    prep4 = _first_row_by_status(case_map["prepare_cell4"].stage_rows, "execution_eligible")
    hash1 = str((prep1 or {}).get("appendix_c_split_prepare_hash") or "")
    hash4 = str((prep4 or {}).get("appendix_c_split_prepare_hash") or "")

    # Round 2a: execute r1 on matched-device lanes + fail-closed controls.
    round2a_specs = [
        (
            "execute_cell1_r1",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                expected_prepare_hash=hash1,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[0],
        ),
        (
            "execute_cell4_r1",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell4_packet,
                split_packet_id=cell4_packet,
                expected_prepare_hash=hash4,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[1],
        ),
        (
            "execute_mismatch_hash_cell1",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                expected_prepare_hash=("bad" + hash1[3:]) if len(hash1) > 8 else "mismatch",
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[2],
        ),
        (
            "execute_missing_hash_cell1",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                expected_prepare_hash="",
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[3],
        ),
    ]
    round2a_results, mpl_index = _run_round(round2a_specs, mpl_index_start=mpl_index)
    cases.extend(round2a_results)

    # Round 2b: execute r2 on matched-device lanes + probe control.
    round2b_specs = [
        (
            "execute_cell1_r2",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell1_packet,
                split_packet_id=cell1_packet,
                expected_prepare_hash=hash1,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[0],
        ),
        (
            "execute_cell4_r2",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="authoritative_acceptance",
                regime_label="routeb_legible_split_support",
                action_packet_id=cell4_packet,
                split_packet_id=cell4_packet,
                expected_prepare_hash=hash4,
                steps=HEADLESS_STEPS_LONG,
                cadence=CADENCE,
            ),
            gpu_ids[1],
        ),
        (
            "execute_probe_control",
            _base_args(
                split_enabled=True,
                split_mode="execute_split",
                validation_path="comparator_probe",
                regime_label="negative_control",
                action_packet_id=NEGATIVE_PACKET,
                split_packet_id=cell1_packet,
                expected_prepare_hash=hash1,
                steps=PROBE_STEPS,
                cadence=5,
            ),
            gpu_ids[2],
        ),
    ]
    round2b_results, mpl_index = _run_round(round2b_specs, mpl_index_start=mpl_index)
    cases.extend(round2b_results)

    case_map = {case.name: case for case in cases}
    checks, extras = _build_checks(case_map, split_policy=split_policy)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ia_i7_authoritative_execution_long_horizon",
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
            for c in cases
        ],
    }

    summary_json = reports / "p22_i7_authoritative_execution_long_horizon_summary_v1.json"
    summary_md = reports / "p22_i7_authoritative_execution_long_horizon_summary_v1.md"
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
            "phase": "appendix_ia_i7_authoritative_execution_long_horizon",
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
