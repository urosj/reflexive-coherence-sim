#!/usr/bin/env python3
"""Appendix J-E J7 conservation/boundedness/observer closure runner (700-step)."""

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

CELL1_PACKET = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
CELL4_PACKET = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
NEGATIVE_PACKET = "negative_control::cell1"
CELL1_INIT = ROOT / "outputs" / "landscapes" / "cell-1-nx512" / "init_field.npz"
CELL4_INIT = ROOT / "outputs" / "landscapes" / "cell-4-nx512" / "init_field.npz"

SUMMARY_SCHEMA_ID = "p22_j7_conservation_observer_closure_summary_v1"
ROWS_SCHEMA_ID = "p22_j7_conservation_observer_closure_rows_v1"
POLICY_ID = "p22_j7_conservation_observer_closure_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S140-e080-i17-appendixje-j7-conservation-observer-2026-03-23-r1"

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")
FIELD_DUMP_RE = re.compile(r"\[TELEMETRY\]\s+field_dump=(?P<path>\S+)")
STAGE_CORE = "post_core_pre_closure"
STAGE_FLUX = "post_divergence"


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
    action_packet_id: str = ""


@dataclass
class CaseResult:
    case: CaseDef
    command: list[str]
    cuda_device: str
    returncode: int
    telemetry_path: str | None
    field_dump_path: str | None
    run_summary: dict[str, Any] | None
    core_rows: list[dict[str, Any]]
    flux_rows: list[dict[str, Any]]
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


def _extract_telemetry_path(stdout: str) -> Path | None:
    m = TELEMETRY_RE.search(stdout)
    if not m:
        return None
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _extract_field_dump_path(stdout: str) -> Path | None:
    m = FIELD_DUMP_RE.search(stdout)
    if not m:
        return None
    p = Path(m.group("path"))
    if not p.is_absolute():
        p = (ROOT / p).resolve()
    return p


def _read_jsonl(path: Path) -> tuple[dict[str, Any] | None, list[dict[str, Any]], list[dict[str, Any]]]:
    run_summary: dict[str, Any] | None = None
    core_rows: list[dict[str, Any]] = []
    flux_rows: list[dict[str, Any]] = []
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
            elif stage == STAGE_CORE:
                core_rows.append(row)
            elif stage == STAGE_FLUX:
                flux_rows.append(row)
    return run_summary, core_rows, flux_rows


def _base_args(
    case: CaseDef,
    *,
    domain_adapt_interval: int,
    domain_mode: str = "adaptive",
    domain_adapt_strength: float = 0.30,
    homeostat_mode: str = "domain",
) -> list[str]:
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
        str(domain_mode),
        "--domain-adapt-strength",
        f"{float(domain_adapt_strength):.2f}",
        "--domain-adapt-interval",
        str(int(domain_adapt_interval)),
        "--homeostat-mode",
        str(homeostat_mode),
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
        FEEDBACK_POLICY_ID,
        "--appendix-c-split-feedback-policy-path",
        str(FEEDBACK_POLICY_PATH),
    ]
    if case.expected_hash:
        args.extend(["--appendix-c-split-expected-prepare-hash", str(case.expected_hash)])
    return args


def _run_case(
    case: CaseDef,
    *,
    cuda_device: str,
    log_path: Path,
    domain_adapt_interval: int,
    domain_mode: str = "adaptive",
    domain_adapt_strength: float = 0.30,
    homeostat_mode: str = "domain",
    telemetry_base_dir: str,
    readback_field_dump: bool,
    readback_field_interval: int,
    readback_field_downsample: int,
    emit_video: bool,
) -> CaseResult:
    video_path = log_path.with_suffix(".mp4")
    video_path.parent.mkdir(parents=True, exist_ok=True)
    # Use per-case working dirs to avoid concurrent animation temp-file collisions
    # (simulation_output.tmp.gif/mp4) across parallel workers.
    case_cwd = log_path.parent / "_workdirs" / case.name
    case_cwd.mkdir(parents=True, exist_ok=True)
    for stale_name in (
        "simulation_output.tmp.mp4",
        "simulation_output.mp4",
        "simulation_output.tmp.gif",
        "simulation_output.gif",
    ):
        stale_path = case_cwd / stale_name
        try:
            if stale_path.exists():
                stale_path.unlink()
        except OSError:
            pass
    cmd = _base_args(
        case,
        domain_adapt_interval=int(domain_adapt_interval),
        domain_mode=str(domain_mode),
        domain_adapt_strength=float(domain_adapt_strength),
        homeostat_mode=str(homeostat_mode),
    )
    if bool(emit_video):
        cmd.extend(
            [
                "--video-out",
                str(video_path),
            ]
        )
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_base_dir)
    env["RC_READBACK_FIELD_DUMP"] = "1" if bool(readback_field_dump) else "0"
    env["RC_READBACK_FIELD_INTERVAL"] = str(int(readback_field_interval))
    env["RC_READBACK_FIELD_DOWNSAMPLE"] = str(int(readback_field_downsample))
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = "0.00"
    env.setdefault("MPLCONFIGDIR", f"/tmp/mpl-p22-j7-{case.name}")
    proc = subprocess.run(
        cmd,
        cwd=str(case_cwd),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    _write_text(log_path, combined)
    tpath = _extract_telemetry_path(combined)
    fpath = _extract_field_dump_path(combined)
    run_summary, core_rows, flux_rows = (None, [], [])
    if tpath is not None and tpath.exists():
        run_summary, core_rows, flux_rows = _read_jsonl(tpath)
    pass_basic = bool(
        proc.returncode == 0 and tpath is not None and run_summary is not None and len(core_rows) > 0
    )
    return CaseResult(
        case=case,
        command=cmd,
        cuda_device=str(cuda_device),
        returncode=int(proc.returncode),
        telemetry_path=(str(tpath) if tpath is not None else None),
        field_dump_path=(str(fpath) if fpath is not None else None),
        run_summary=run_summary,
        core_rows=core_rows,
        flux_rows=flux_rows,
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
    for r in result.core_rows:
        if str(r.get("appendix_c_split_status") or "") != "execution_eligible":
            continue
        step = int(r.get("normal_form_step") or 0)
        h = str(r.get("appendix_c_split_prepare_hash") or "")
        if h:
            eligible.append((step, h))
    if eligible:
        eligible.sort(key=lambda x: x[0])
        return str(eligible[0][1])
    hashes = [str(r.get("appendix_c_split_prepare_hash") or "") for r in result.core_rows]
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


def _index_flux_mean_by_step(rows: list[dict[str, Any]]) -> dict[int, float]:
    by: dict[int, list[float]] = {}
    for r in rows:
        step = int(r.get("normal_form_step", r.get("step") or 0))
        value = r.get("dCdt_flux_rms")
        if value is None:
            continue
        by.setdefault(step, []).append(float(value))
    return {s: float(sum(v) / max(1, len(v))) for s, v in by.items()}


def _negative_dark_against_prepare(prep: CaseResult, neg: CaseResult) -> tuple[bool, dict[str, float]]:
    prep_by_step = {int(r.get("normal_form_step") or 0): r for r in prep.core_rows}
    neg_by_step = {int(r.get("normal_form_step") or 0): r for r in neg.core_rows}
    common = sorted(set(prep_by_step.keys()) & set(neg_by_step.keys()))
    if not common:
        return False, {"c_field_max_delta": float("nan"), "dt_max_delta": float("nan"), "flux_max_delta": float("nan")}

    c_deltas: list[float] = []
    dt_deltas: list[float] = []
    for step in common:
        p = prep_by_step[step]
        n = neg_by_step[step]
        c_delta = max(
            abs(float(n.get("p2r_C") or 0.0) - float(p.get("p2r_C") or 0.0)),
            abs(float(n.get("Rg_C") or 0.0) - float(p.get("Rg_C") or 0.0)),
            abs(float(n.get("C_rms") or 0.0) - float(p.get("C_rms") or 0.0)),
            abs(float(n.get("C_max") or 0.0) - float(p.get("C_max") or 0.0)),
        )
        c_deltas.append(float(c_delta))
        dt_deltas.append(abs(float(n.get("dt") or 0.0) - float(p.get("dt") or 0.0)))

    prep_flux = _index_flux_mean_by_step(prep.flux_rows)
    neg_flux = _index_flux_mean_by_step(neg.flux_rows)
    common_flux = sorted(set(prep_flux.keys()) & set(neg_flux.keys()))
    flux_deltas = [abs(float(neg_flux[s]) - float(prep_flux[s])) for s in common_flux] if common_flux else [0.0]

    stats = {
        "c_field_max_delta": max(c_deltas) if c_deltas else 0.0,
        "dt_max_delta": max(dt_deltas) if dt_deltas else 0.0,
        "flux_max_delta": max(flux_deltas) if flux_deltas else 0.0,
    }
    # require effectively dark; keep tiny numeric tolerance.
    ok = bool(stats["c_field_max_delta"] <= 1e-12 and stats["dt_max_delta"] <= 1e-12 and stats["flux_max_delta"] <= 1e-12)
    return ok, stats


def _pair_determinism(a: CaseResult, b: CaseResult) -> bool:
    keys = [
        "appendix_c_split_status_counts_json",
        "appendix_c_split_reason_counts_json",
        "appendix_c_split_event_id_digest",
        "appendix_c_split_prepare_hash_digest",
        "appendix_c_split_execute_action_fraction",
        "appendix_c_split_feedback_active_fraction",
        "appendix_c_split_feedback_core_coupling_applied_fraction",
        "appendix_c_split_cumulative_support_budget_used_max",
        "appendix_c_split_cumulative_daughter_count_max",
        "appendix_c_split_committed_support_budget_used_max",
        "appendix_c_split_committed_daughter_count_max",
        "appendix_c_instrumentation_divergence_report_id_hash",
        "dt_hash",
    ]
    ra = a.run_summary or {}
    rb = b.run_summary or {}
    return all(ra.get(k) == rb.get(k) for k in keys)


def _build_checks(cases: dict[str, CaseResult]) -> tuple[dict[str, bool], dict[str, Any]]:
    prep1 = cases["prepare_cell1_700"]
    prep4 = cases["prepare_cell4_700"]
    prep_neg = cases["prepare_negative_control_700"]
    c1r1 = cases["execute_cell1_r1_700"]
    c1r2 = cases["execute_cell1_r2_700"]
    c4r1 = cases["execute_cell4_r1_700"]
    c4r2 = cases["execute_cell4_r2_700"]
    neg = cases["execute_negative_control_long_700"]

    checks: dict[str, bool] = {}
    checks["all_cases_basic_pass"] = all(c.pass_basic for c in cases.values())

    def _stable_execute_ok(res: CaseResult) -> bool:
        rs = res.run_summary or {}
        split_row = _first_row(res.core_rows, lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed")
        first, last, n_active, transitions, contiguous = _active_suffix_stats(res.core_rows)
        return bool(
            _status_count(rs, "split_executed") == 1
            and split_row is not None
            and first == int(split_row.get("normal_form_step") or -2) + 1
            and last == int(len(res.core_rows))
            and n_active > 0
            and transitions <= 1
            and contiguous
            and _float_get(rs, "appendix_c_split_feedback_core_coupling_applied_fraction") > 0.0
            and _float_get(rs, "appendix_c_split_feedback_active_fraction") > 0.0
            and _float_get(rs, "appendix_c_split_cumulative_support_budget_used_max") <= 2.0
            and _float_get(rs, "appendix_c_split_cumulative_daughter_count_max") <= 2.0
            and _float_get(rs, "appendix_c_split_committed_support_budget_used_max") <= 2.0
            and _float_get(rs, "appendix_c_split_committed_daughter_count_max") <= 2.0
            and all(bool(r.get("appendix_c_split_lower_layer_truth_non_override_pass")) for r in res.core_rows)
            and all(
                (not bool(r.get("appendix_c_split_feedback_active")))
                or (
                    bool(r.get("appendix_c_instrumentation_split_aware_observer_emitted"))
                    and bool(r.get("appendix_c_instrumentation_legacy_only_forbidden"))
                    and str(r.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance"
                )
                for r in res.core_rows
            )
        )

    checks["stable_execute_bounded_suffix_pass"] = all(
        _stable_execute_ok(r) for r in (c1r1, c1r2, c4r1, c4r2)
    )

    checks["matched_rerun_determinism_pass"] = bool(_pair_determinism(c1r1, c1r2) and _pair_determinism(c4r1, c4r2))

    rs_neg = neg.run_summary or {}
    checks["negative_control_long_dark_pass"] = bool(
        _status_count(prep_neg.run_summary, "split_executed") == 0
        and _float_get(prep_neg.run_summary, "appendix_c_split_execute_action_fraction") == 0.0
        and _float_get(prep_neg.run_summary, "appendix_c_split_feedback_active_fraction") == 0.0
        and _float_get(prep_neg.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction") == 0.0
        and
        _status_count(rs_neg, "split_executed") == 0
        and _float_get(rs_neg, "appendix_c_split_execute_action_fraction") == 0.0
        and _float_get(rs_neg, "appendix_c_split_feedback_active_fraction") == 0.0
        and _float_get(rs_neg, "appendix_c_split_feedback_core_coupling_applied_fraction") == 0.0
    )
    dark_ok, dark_stats = _negative_dark_against_prepare(prep_neg, neg)
    checks["negative_control_comparator_dark_pass"] = dark_ok

    checks["authoritative_probe_exclusion_flag_pass"] = all(
        bool((r.run_summary or {}).get("appendix_c_instrumentation_probe_excluded_by_rule") is True)
        for r in (c1r1, c1r2, c4r1, c4r2, neg)
    )

    checks["all_pass"] = all(checks.values())
    extras = {
        "cell1_split_step_r1": int(
            (_first_row(c1r1.core_rows, lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed") or {}).get(
                "normal_form_step"
            )
            or 0
        ),
        "cell4_split_step_r1": int(
            (_first_row(c4r1.core_rows, lambda r: str(r.get("appendix_c_split_status") or "") == "split_executed") or {}).get(
                "normal_form_step"
            )
            or 0
        ),
        "cell1_feedback_active_fraction_r1": _float_get(c1r1.run_summary, "appendix_c_split_feedback_active_fraction"),
        "cell4_feedback_active_fraction_r1": _float_get(c4r1.run_summary, "appendix_c_split_feedback_active_fraction"),
        "negative_dark_stats_vs_prepare_negative_control": dark_stats,
    }
    return checks, extras


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 J7 Conservation/Observer Closure Runner",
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


def _run_jobs(
    jobs: list[tuple[CaseDef, str, Path]],
    *,
    domain_adapt_interval: int,
    domain_mode: str = "adaptive",
    domain_adapt_strength: float = 0.30,
    homeostat_mode: str = "domain",
    telemetry_base_dir: str,
    readback_field_dump: bool,
    readback_field_interval: int,
    readback_field_downsample: int,
    emit_video: bool,
) -> list[CaseResult]:
    if not jobs:
        return []

    # Safety scheduling contract:
    # at most one active task per CUDA device at any time.
    # Jobs are executed in per-device FIFO order.
    jobs_by_device: dict[str, list[tuple[int, CaseDef, Path]]] = {}
    for idx, (case, device, log_path) in enumerate(jobs):
        jobs_by_device.setdefault(str(device), []).append((idx, case, log_path))

    def _run_device_queue(device: str, queue: list[tuple[int, CaseDef, Path]]) -> list[tuple[int, CaseResult]]:
        local: list[tuple[int, CaseResult]] = []
        for idx, case, log_path in queue:
            res = _run_case(
                case,
                cuda_device=device,
                log_path=log_path,
                domain_adapt_interval=int(domain_adapt_interval),
                domain_mode=str(domain_mode),
                domain_adapt_strength=float(domain_adapt_strength),
                homeostat_mode=str(homeostat_mode),
                telemetry_base_dir=str(telemetry_base_dir),
                readback_field_dump=bool(readback_field_dump),
                readback_field_interval=int(readback_field_interval),
                readback_field_downsample=int(readback_field_downsample),
                emit_video=bool(emit_video),
            )
            local.append((idx, res))
        return local

    out_by_idx: dict[int, CaseResult] = {}
    with ThreadPoolExecutor(max_workers=max(1, len(jobs_by_device))) as ex:
        futs = [
            ex.submit(_run_device_queue, device, queue)
            for device, queue in jobs_by_device.items()
        ]
        for fut in futs:
            for idx, res in fut.result():
                out_by_idx[int(idx)] = res

    return [out_by_idx[i] for i in range(len(jobs))]


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    p.add_argument("--allow-overwrite", action="store_true")
    p.add_argument("--cuda-devices", default="0,1,2,3")
    p.add_argument("--headless-steps", type=int, default=700)
    p.add_argument("--domain-adapt-interval", type=int, default=3)
    p.add_argument("--domain-mode", choices=("fixed", "adaptive"), default="adaptive")
    p.add_argument("--domain-adapt-strength", type=float, default=0.30)
    p.add_argument("--homeostat-mode", choices=("domain", "off"), default="domain")
    p.add_argument("--readback-field-dump", action="store_true")
    p.add_argument("--readback-field-interval", type=int, default=1)
    p.add_argument("--readback-field-downsample", type=int, default=4)
    p.add_argument("--no-video", action="store_true")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if int(args.headless_steps) <= 0:
        raise ValueError("--headless-steps must be > 0")
    if int(args.domain_adapt_interval) <= 0:
        raise ValueError("--domain-adapt-interval must be > 0")
    if float(args.domain_adapt_strength) < 0.0:
        raise ValueError("--domain-adapt-strength must be >= 0")
    if int(args.readback_field_interval) <= 0:
        raise ValueError("--readback-field-interval must be > 0")
    if int(args.readback_field_downsample) <= 0:
        raise ValueError("--readback-field-downsample must be > 0")
    out_root = (ROOT / args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not bool(args.allow_overwrite):
        raise ValueError(
            f"Output root exists and is non-empty: {out_root}. Use immutable root or pass --allow-overwrite."
        )
    out_root.mkdir(parents=True, exist_ok=True)
    reports = out_root / "reports"
    logs_dir = out_root / "logs"
    telemetry_dir = out_root / "telemetry"
    reports.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)
    telemetry_dir.mkdir(parents=True, exist_ok=True)

    devices = _parse_devices(args.cuda_devices)
    gpu0 = devices[0]
    gpu1 = devices[1] if len(devices) > 1 else devices[0]
    gpu2 = devices[2] if len(devices) > 2 else devices[0]

    # Phase A: prepare hash acquisition on strict 21E envelope.
    prep_jobs = [
        (
            CaseDef(
                name="prepare_cell1_700",
                cell="cell1",
                packet_id=CELL1_PACKET,
                init_field=CELL1_INIT,
                spark_threshold_closure_slope=0.35,
                split_mode="split_execution_prepare_only",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
            ),
            gpu0,
            logs_dir / "phaseA-prepare_cell1_700.log",
        ),
        (
            CaseDef(
                name="prepare_negative_control_700",
                cell="cell1",
                packet_id=CELL1_PACKET,
                init_field=CELL1_INIT,
                spark_threshold_closure_slope=0.35,
                split_mode="split_execution_prepare_only",
                regime_label="negative_control",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                action_packet_id=NEGATIVE_PACKET,
            ),
            gpu2,
            logs_dir / "phaseA-prepare_negative_control_700.log",
        ),
        (
            CaseDef(
                name="prepare_cell4_700",
                cell="cell4",
                packet_id=CELL4_PACKET,
                init_field=CELL4_INIT,
                spark_threshold_closure_slope=0.50,
                split_mode="split_execution_prepare_only",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
            ),
            gpu1,
            logs_dir / "phaseA-prepare_cell4_700.log",
        ),
    ]
    prep_results = _run_jobs(
        prep_jobs,
        domain_adapt_interval=int(args.domain_adapt_interval),
        domain_mode=str(args.domain_mode),
        domain_adapt_strength=float(args.domain_adapt_strength),
        homeostat_mode=str(args.homeostat_mode),
        telemetry_base_dir=str(telemetry_dir),
        readback_field_dump=bool(args.readback_field_dump),
        readback_field_interval=int(args.readback_field_interval),
        readback_field_downsample=int(args.readback_field_downsample),
        emit_video=(not bool(args.no_video)),
    )
    by_name: dict[str, CaseResult] = {r.case.name: r for r in prep_results}
    hash_cell1 = _extract_prepare_hash(by_name["prepare_cell1_700"])
    hash_cell4 = _extract_prepare_hash(by_name["prepare_cell4_700"])
    if not hash_cell1 or not hash_cell4:
        raise RuntimeError("Failed to derive non-empty prepare hash for one or more stable cells.")

    # Phase B: authoritative execute reruns + one long negative-control lane.
    exec_jobs_wave1 = [
        (
            CaseDef(
                name="execute_cell1_r1_700",
                cell="cell1",
                packet_id=CELL1_PACKET,
                init_field=CELL1_INIT,
                spark_threshold_closure_slope=0.35,
                split_mode="execute_split",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                expected_hash=hash_cell1,
            ),
            gpu0,
            logs_dir / "phaseB-execute_cell1_r1_700.log",
        ),
        (
            CaseDef(
                name="execute_cell4_r1_700",
                cell="cell4",
                packet_id=CELL4_PACKET,
                init_field=CELL4_INIT,
                spark_threshold_closure_slope=0.50,
                split_mode="execute_split",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                expected_hash=hash_cell4,
            ),
            gpu1,
            logs_dir / "phaseB-execute_cell4_r1_700.log",
        ),
        (
            CaseDef(
                name="execute_negative_control_long_700",
                cell="cell1",
                packet_id=CELL1_PACKET,
                init_field=CELL1_INIT,
                spark_threshold_closure_slope=0.35,
                split_mode="execute_split",
                regime_label="negative_control",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                expected_hash=hash_cell1,
                action_packet_id=NEGATIVE_PACKET,
            ),
            gpu2,
            logs_dir / "phaseB-execute_negative_control_long_700.log",
        ),
    ]
    exec_results = _run_jobs(
        exec_jobs_wave1,
        domain_adapt_interval=int(args.domain_adapt_interval),
        domain_mode=str(args.domain_mode),
        domain_adapt_strength=float(args.domain_adapt_strength),
        homeostat_mode=str(args.homeostat_mode),
        telemetry_base_dir=str(telemetry_dir),
        readback_field_dump=bool(args.readback_field_dump),
        readback_field_interval=int(args.readback_field_interval),
        readback_field_downsample=int(args.readback_field_downsample),
        emit_video=(not bool(args.no_video)),
    )

    exec_jobs_wave2 = [
        (
            CaseDef(
                name="execute_cell1_r2_700",
                cell="cell1",
                packet_id=CELL1_PACKET,
                init_field=CELL1_INIT,
                spark_threshold_closure_slope=0.35,
                split_mode="execute_split",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                expected_hash=hash_cell1,
            ),
            gpu0,
            logs_dir / "phaseB-execute_cell1_r2_700.log",
        ),
        (
            CaseDef(
                name="execute_cell4_r2_700",
                cell="cell4",
                packet_id=CELL4_PACKET,
                init_field=CELL4_INIT,
                spark_threshold_closure_slope=0.50,
                split_mode="execute_split",
                regime_label="routeb_legible_split_support",
                validation_path="authoritative_acceptance",
                cadence=10,
                headless_steps=int(args.headless_steps),
                expected_hash=hash_cell4,
            ),
            gpu1,
            logs_dir / "phaseB-execute_cell4_r2_700.log",
        ),
    ]
    exec_results += _run_jobs(
        exec_jobs_wave2,
        domain_adapt_interval=int(args.domain_adapt_interval),
        domain_mode=str(args.domain_mode),
        domain_adapt_strength=float(args.domain_adapt_strength),
        homeostat_mode=str(args.homeostat_mode),
        telemetry_base_dir=str(telemetry_dir),
        readback_field_dump=bool(args.readback_field_dump),
        readback_field_interval=int(args.readback_field_interval),
        readback_field_downsample=int(args.readback_field_downsample),
        emit_video=(not bool(args.no_video)),
    )
    for r in exec_results:
        by_name[r.case.name] = r

    checks, extras = _build_checks(by_name)

    ordered_names = [
        "prepare_cell1_700",
        "prepare_cell4_700",
        "prepare_negative_control_700",
        "execute_cell1_r1_700",
        "execute_cell1_r2_700",
        "execute_cell4_r1_700",
        "execute_cell4_r2_700",
        "execute_negative_control_long_700",
    ]
    cases_list = [by_name[name] for name in ordered_names]

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_conservation_observer_closure_runner",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "split_policy_path": _rel(SPLIT_POLICY_PATH),
            "split_policy_sha256": _sha256(SPLIT_POLICY_PATH),
            "feedback_policy_path": _rel(FEEDBACK_POLICY_PATH),
            "feedback_policy_sha256": _sha256(FEEDBACK_POLICY_PATH),
            "cuda_devices": list(devices),
            "headless_steps": int(args.headless_steps),
            "domain_adapt_interval": int(args.domain_adapt_interval),
            "domain_mode": str(args.domain_mode),
            "domain_adapt_strength": float(args.domain_adapt_strength),
            "homeostat_mode": str(args.homeostat_mode),
            "readback_field_dump": bool(args.readback_field_dump),
            "readback_field_interval": int(args.readback_field_interval),
            "readback_field_downsample": int(args.readback_field_downsample),
            "emit_video": bool(not args.no_video),
            "telemetry_base_dir": _rel(telemetry_dir),
            "expected_hashes": {"cell1": hash_cell1, "cell4": hash_cell4},
        },
        "checks": checks,
        "extras": extras,
        "cases": [
            {
                "name": res.case.name,
                "cuda_device": res.cuda_device,
                "command": res.command,
                "returncode": res.returncode,
                "pass_basic": res.pass_basic,
                "telemetry_path": res.telemetry_path,
                "field_dump_path": res.field_dump_path,
                "stdout_stderr_log": res.stdout_stderr_log,
                "run_summary_focus": {
                    "dt_policy": (res.run_summary or {}).get("dt_policy"),
                    "steps_total": (res.run_summary or {}).get("steps_total"),
                    "appendix_c_split_status_counts": (res.run_summary or {}).get("appendix_c_split_status_counts"),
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
                    "appendix_c_instrumentation_probe_excluded_by_rule": (
                        (res.run_summary or {}).get("appendix_c_instrumentation_probe_excluded_by_rule")
                    ),
                },
            }
            for res in cases_list
        ],
    }

    rows_doc = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": summary["generated_at_utc"],
        "rows": [
            {
                "name": res.case.name,
                "cell": res.case.cell,
                "split_executed_count": _status_count(res.run_summary, "split_executed"),
                "feedback_active_fraction": _float_get(res.run_summary, "appendix_c_split_feedback_active_fraction"),
                "feedback_core_coupling_applied_fraction": _float_get(
                    res.run_summary, "appendix_c_split_feedback_core_coupling_applied_fraction"
                ),
                "cumulative_support_budget_used_max": _float_get(
                    res.run_summary, "appendix_c_split_cumulative_support_budget_used_max"
                ),
                "cumulative_daughter_count_max": _float_get(
                    res.run_summary, "appendix_c_split_cumulative_daughter_count_max"
                ),
                "dt_hash": (res.run_summary or {}).get("dt_hash"),
                "divergence_report_id_hash": (res.run_summary or {}).get(
                    "appendix_c_instrumentation_divergence_report_id_hash"
                ),
            }
            for res in cases_list
        ],
    }

    summary_json = reports / f"{SUMMARY_SCHEMA_ID}.json"
    summary_md = reports / f"{SUMMARY_SCHEMA_ID}.md"
    rows_json = reports / f"{ROWS_SCHEMA_ID}.json"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))
    _write_json(rows_json, rows_doc)

    artifacts = [summary_json, summary_md, rows_json]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_je_j7_conservation_observer_closure_runner",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
