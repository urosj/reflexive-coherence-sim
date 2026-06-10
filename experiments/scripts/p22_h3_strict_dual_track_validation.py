#!/usr/bin/env python3
"""Appendix H-A H3 strict dual-track validation gate."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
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
SEEDABLE_POLICY_ID = "p22_appendix_c_action_policy_bifurcation_seedable_v1"
SEEDABLE_POLICY_PATH = (
    ROOT / "experiments" / "policies" / "v22" / "appendix_c_action" / f"{SEEDABLE_POLICY_ID}.json"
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

SUMMARY_SCHEMA_ID = "p22_h3_strict_dual_track_validation_summary_v1"
POLICY_ID = "p22_h3_strict_dual_track_validation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
DEFAULT_OUT_ROOT = "outputs/p22/S077-e038-i15-appendixha-h3-strict-dual-track-2026-03-20-r1"
AUTHORITATIVE_CADENCE_ALLOWLIST = (5, 10)

TELEMETRY_RE = re.compile(r"\[TELEMETRY\]\s+hook_stream=(?P<path>\S+)")

PACKET_STABLE_CELL1 = "fs0p00-tb0p50-ss0p08-sl0p35::cell1"
PACKET_STABLE_CELL4 = "fs0p10-tb0p50-ss0p08-sl0p50::cell4"
PACKET_CONTROL = "negative_control::cell1"

COMMON_ARGS = [
    str(PYTHON),
    str(SIM),
    "--headless",
    "--nx",
    "512",
    "--ny",
    "512",
    "--dx",
    "0.1",
    "--storage-mode",
    "memory",
    "--snapshot-interval",
    "200",
    "--no-vispy",
    "--seed",
    "1",
    "--closure-mode",
    "soft",
    "--nonlocal-mode",
    "on",
    "--operator-diagnostics",
    "--operator-diagnostics-interval",
    "10",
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
    "--normal-form-witness-enabled",
    "--normal-form-authoritative-fitting-surface",
    "smoothed_C",
    "--normal-form-comparison-surface",
    "phi",
    "--normal-form-witness-smoothing-sigma",
    "1.1",
    "--normal-form-witness-policy-id",
    "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
    "--appendix-c-event-enabled",
    "--appendix-c-event-policy-id",
    "p22_appendix_c_event_policy_report_only_v1",
    "--appendix-c-event-runtime-action-cap",
    "emit_only",
    "--appendix-c-event-primary-daughter-target-kind",
    "later_daughter_support_centroids",
    "--appendix-c-action-enabled",
    "--appendix-c-action-policy-id",
    SEEDABLE_POLICY_ID,
    "--appendix-c-action-policy-path",
    str(SEEDABLE_POLICY_PATH),
    "--appendix-c-instrumentation-enabled",
    "--appendix-c-instrumentation-policy-id",
    INSTRUMENTATION_POLICY_ID,
    "--appendix-c-instrumentation-policy-path",
    str(INSTRUMENTATION_POLICY_PATH),
]

CELL_INIT_FIELDS = {
    "cell1": str((ROOT / "outputs/landscapes/cell-1-nx512/init_field.npz").resolve()),
    "cell4": str((ROOT / "outputs/landscapes/cell-4-nx512/init_field.npz").resolve()),
}

COMBO_PARAMS = {
    "fs0p00-tb0p50-ss0p08-sl0p35": {
        "force_scale": "0.00",
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.35",
    },
    "fs0p10-tb0p50-ss0p08-sl0p50": {
        "force_scale": "0.10",
        "spark_softness": "0.08",
        "spark_threshold_base": "0.50",
        "spark_threshold_closure_slope": "0.50",
    },
}


@dataclass
class CaseDef:
    name: str
    regime_label: str
    packet_id: str
    validation_path: str
    expect_success: bool = True
    expect_error_substring: str | None = None


@dataclass(frozen=True)
class RunCfg:
    headless_steps: int
    normal_form_witness_every_n_steps: int
    telemetry_base_dir: Path
    authoritative_cadence_set: tuple[int, ...]
    allow_non_authoritative_cadence: bool


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [tok.strip() for tok in str(text).split(",") if tok.strip()]
    if not devices:
        raise ValueError("--cuda-devices must provide at least one id")
    return devices


def _parse_positive_int_set(text: str, *, arg_name: str) -> tuple[int, ...]:
    values: list[int] = []
    for tok in str(text).split(","):
        tok = tok.strip()
        if not tok:
            continue
        try:
            val = int(tok)
        except ValueError as exc:
            raise ValueError(f"{arg_name} must contain comma-separated integers, got: {tok!r}") from exc
        if val < 1:
            raise ValueError(f"{arg_name} values must be >= 1, got: {val}")
        values.append(val)
    if not values:
        raise ValueError(f"{arg_name} must provide at least one cadence value")
    return tuple(sorted(set(values)))


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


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


def _parse_packet(packet_id: str) -> tuple[str | None, str | None]:
    parts = str(packet_id).split("::", 1)
    if len(parts) != 2:
        return None, None
    combo_id = parts[0].strip()
    cell_id = parts[1].strip()
    return (combo_id if combo_id else None), (cell_id if cell_id else None)


def _focus_step(step: dict[str, Any] | None) -> dict[str, Any] | None:
    if step is None:
        return None
    keys = [
        "appendix_c_event_status",
        "appendix_c_event_reason",
        "appendix_c_event_runtime_action",
        "appendix_c_action_status",
        "appendix_c_action_reason",
        "appendix_c_action_runtime_action",
        "appendix_c_action_packet_admissible",
        "appendix_c_action_packet_admissibility_reason",
        "appendix_c_instrumentation_status",
        "appendix_c_instrumentation_reason",
        "appendix_c_instrumentation_runtime_action",
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_authoritative_case",
        "appendix_c_instrumentation_non_authoritative_probe_case",
        "appendix_c_instrumentation_legacy_observer_emitted",
        "appendix_c_instrumentation_split_aware_observer_emitted",
        "appendix_c_instrumentation_acceptance_eligible",
        "appendix_c_instrumentation_observer_agreement_class",
        "appendix_c_instrumentation_route_semantics_status",
        "appendix_c_instrumentation_window_semantics_status",
        "appendix_c_instrumentation_topology_semantics_status",
        "appendix_c_instrumentation_blocked_semantics_status",
        "appendix_c_instrumentation_cell_parity_pass",
    ]
    return {k: step.get(k) for k in keys}


def _focus_run(run: dict[str, Any] | None) -> dict[str, Any] | None:
    if run is None:
        return None
    keys = [
        "appendix_c_instrumentation_policy_id",
        "appendix_c_instrumentation_policy_sha256",
        "appendix_c_instrumentation_mode",
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_validation_path_acceptance_map",
        "appendix_c_instrumentation_allowed_witness_policy_ids",
        "appendix_c_instrumentation_allowed_event_policy_ids",
        "appendix_c_instrumentation_required_preview_action_policy_ids",
        "appendix_c_instrumentation_required_seedable_action_policy_ids",
        "appendix_c_instrumentation_divergence_classes",
        "appendix_c_instrumentation_legacy_only_forbidden",
        "appendix_c_instrumentation_probe_excluded_by_rule",
        "appendix_c_instrumentation_cross_cell_parity_required",
        "appendix_c_instrumentation_cross_cell_required_cells",
        "appendix_c_instrumentation_validation_path",
        "appendix_c_instrumentation_authoritative_case_fraction",
        "appendix_c_instrumentation_probe_case_fraction",
        "appendix_c_instrumentation_dual_track_fraction",
        "appendix_c_instrumentation_acceptance_eligible_fraction",
        "appendix_c_instrumentation_status_counts",
        "appendix_c_instrumentation_reason_counts",
        "appendix_c_instrumentation_validation_path_counts",
        "appendix_c_instrumentation_route_status_counts",
        "appendix_c_instrumentation_window_status_counts",
        "appendix_c_instrumentation_topology_status_counts",
        "appendix_c_instrumentation_blocked_status_counts",
        "appendix_c_action_packet_admissible_fraction",
        "appendix_c_instrumentation_sample_denominator_kind",
        "appendix_c_instrumentation_status_counts_json",
        "appendix_c_instrumentation_reason_counts_json",
        "appendix_c_instrumentation_validation_path_counts_json",
        "appendix_c_instrumentation_route_status_counts_json",
        "appendix_c_instrumentation_window_status_counts_json",
        "appendix_c_instrumentation_topology_status_counts_json",
        "appendix_c_instrumentation_blocked_status_counts_json",
    ]
    return {k: run.get(k) for k in keys}


def _run_case(case: CaseDef, cfg: RunCfg, cuda_device: str) -> dict[str, Any]:
    combo_id, cell_id = _parse_packet(case.packet_id)
    if cell_id not in CELL_INIT_FIELDS:
        cell_id = "cell1"
    combo_key = combo_id if combo_id in COMBO_PARAMS else "fs0p00-tb0p50-ss0p08-sl0p35"
    combo = COMBO_PARAMS[combo_key]
    cmd = COMMON_ARGS + [
        "--headless-steps",
        str(int(cfg.headless_steps)),
        "--normal-form-witness-every-n-steps",
        str(int(cfg.normal_form_witness_every_n_steps)),
        "--spark-softness",
        str(combo["spark_softness"]),
        "--spark-threshold-base",
        str(combo["spark_threshold_base"]),
        "--spark-threshold-closure-slope",
        str(combo["spark_threshold_closure_slope"]),
        "--init-mode",
        "field",
        "--init-field",
        str(CELL_INIT_FIELDS[str(cell_id)]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--appendix-c-event-regime-label",
        case.regime_label,
        "--appendix-c-action-packet-id",
        case.packet_id,
        "--appendix-c-instrumentation-validation-path",
        case.validation_path,
    ]
    env = os.environ.copy()
    env.setdefault("MPLCONFIGDIR", "/tmp/mpl-p22-h3")
    env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)
    telemetry_dir = (cfg.telemetry_base_dir / case.name).resolve()
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = str(combo["force_scale"])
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
        "cuda_device": str(cuda_device),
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


def _build_checks(cases: dict[str, dict[str, Any]]) -> dict[str, bool]:
    def _as_float(value: Any) -> float:
        if isinstance(value, (int, float)):
            return float(value)
        return 0.0

    def _as_dict(value: Any) -> dict[str, Any]:
        if isinstance(value, dict):
            return value
        if isinstance(value, str):
            try:
                parsed = json.loads(value)
            except json.JSONDecodeError:
                return {}
            return parsed if isinstance(parsed, dict) else {}
        return {}

    def _count_from(rs: dict[str, Any], dict_key: str, json_key: str, label: str) -> int:
        d = _as_dict(rs.get(dict_key))
        if not d and json_key:
            d = _as_dict(rs.get(json_key))
        try:
            return int(d.get(label, 0))
        except Exception:
            return 0

    auth_c1 = cases["authoritative_cell1_valid"]
    auth_c4 = cases["authoritative_cell4_valid"]
    probe_stable = cases["probe_stable_non_authoritative"]
    auth_tranche_fail = cases["authoritative_control_packet_fail_closed"]
    auth_adm_fail = cases["authoritative_admissibility_fail_closed"]

    rs_auth_c1 = auth_c1.get("run_summary") or {}
    rs_auth_c4 = auth_c4.get("run_summary") or {}
    rs_probe = probe_stable.get("run_summary") or {}
    rs_auth_tranche_fail = auth_tranche_fail.get("run_summary") or {}
    rs_auth_adm_fail = auth_adm_fail.get("run_summary") or {}
    sp_auth_c1 = auth_c1.get("step_payload") or {}
    sp_auth_c4 = auth_c4.get("step_payload") or {}
    sp_probe = probe_stable.get("step_payload") or {}
    sp_auth_tranche_fail = auth_tranche_fail.get("step_payload") or {}
    sp_auth_adm_fail = auth_adm_fail.get("step_payload") or {}
    authoritative_acceptance_count = (
        int(_as_float(rs_auth_c1.get("appendix_c_instrumentation_acceptance_eligible_fraction")) > 0.0)
        + int(_as_float(rs_auth_c4.get("appendix_c_instrumentation_acceptance_eligible_fraction")) > 0.0)
        + int(
            _as_float(rs_auth_tranche_fail.get("appendix_c_instrumentation_acceptance_eligible_fraction"))
            > 0.0
        )
        + int(
            _as_float(rs_auth_adm_fail.get("appendix_c_instrumentation_acceptance_eligible_fraction"))
            > 0.0
        )
    )
    including_probe_acceptance_count = authoritative_acceptance_count + int(
        _as_float(rs_probe.get("appendix_c_instrumentation_acceptance_eligible_fraction")) > 0.0
    )

    checks: dict[str, bool] = {}
    checks["all_cases_basic_pass"] = all(
        bool(cases[name].get("pass_basic"))
        for name in (
            "authoritative_cell1_valid",
            "authoritative_cell4_valid",
            "probe_stable_non_authoritative",
            "authoritative_control_packet_fail_closed",
            "authoritative_admissibility_fail_closed",
        )
    )
    checks["path_split_and_labels_pass"] = bool(
        str(rs_auth_c1.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance"
        and str(rs_auth_c4.get("appendix_c_instrumentation_validation_path") or "") == "authoritative_acceptance"
        and str(rs_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
        and _as_float(rs_auth_c1.get("appendix_c_instrumentation_authoritative_case_fraction")) == 1.0
        and _as_float(rs_auth_c4.get("appendix_c_instrumentation_authoritative_case_fraction")) == 1.0
        and _as_float(rs_probe.get("appendix_c_instrumentation_probe_case_fraction")) == 1.0
        and _as_float(rs_probe.get("appendix_c_instrumentation_authoritative_case_fraction")) == 0.0
        # keep row-level labels as a secondary sanity check.
        and bool(sp_auth_c1.get("appendix_c_instrumentation_authoritative_case")) is True
        and bool(sp_auth_c1.get("appendix_c_instrumentation_non_authoritative_probe_case")) is False
        and str(sp_probe.get("appendix_c_instrumentation_validation_path") or "") == "comparator_probe"
        and bool(sp_probe.get("appendix_c_instrumentation_authoritative_case")) is False
        and bool(sp_probe.get("appendix_c_instrumentation_non_authoritative_probe_case")) is True
    )
    checks["baseline_and_splitaware_stacks_present_pass"] = bool(
        _as_float(rs_auth_c1.get("appendix_c_instrumentation_dual_track_fraction")) > 0.0
        and _as_float(rs_auth_c4.get("appendix_c_instrumentation_dual_track_fraction")) > 0.0
    )
    checks["lineage_and_provenance_complete_pass"] = bool(
        str(rs_auth_c1.get("appendix_c_instrumentation_policy_id") or "") == INSTRUMENTATION_POLICY_ID
        and isinstance(rs_auth_c1.get("appendix_c_instrumentation_policy_sha256"), str)
        and len(str(rs_auth_c1.get("appendix_c_instrumentation_policy_sha256") or "")) > 0
        and isinstance(rs_auth_c1.get("appendix_c_instrumentation_allowed_witness_policy_ids"), list)
        and isinstance(rs_auth_c1.get("appendix_c_instrumentation_allowed_event_policy_ids"), list)
        and isinstance(rs_auth_c1.get("appendix_c_instrumentation_required_preview_action_policy_ids"), list)
        and isinstance(rs_auth_c1.get("appendix_c_instrumentation_required_seedable_action_policy_ids"), list)
    )
    checks["divergence_policy_present_pass"] = bool(
        isinstance(rs_auth_c1.get("appendix_c_instrumentation_divergence_classes"), list)
        and len(rs_auth_c1.get("appendix_c_instrumentation_divergence_classes") or []) > 0
    )
    checks["probe_non_authoritative_by_rule_pass"] = bool(
        _as_float(rs_probe.get("appendix_c_instrumentation_probe_case_fraction")) == 1.0
        and _as_float(rs_probe.get("appendix_c_instrumentation_acceptance_eligible_fraction")) == 0.0
        and bool(rs_probe.get("appendix_c_instrumentation_probe_excluded_by_rule")) is True
    )
    checks["acceptance_accounting_excludes_probe_pass"] = bool(
        authoritative_acceptance_count == 2 and including_probe_acceptance_count == authoritative_acceptance_count
    )
    checks["legacy_only_acceptance_forbidden_pass"] = bool(
        bool(rs_auth_c1.get("appendix_c_instrumentation_legacy_only_forbidden")) is True
    )
    checks["packet_validation_admissibility_required_pass"] = bool(
        _as_float(rs_auth_c1.get("appendix_c_action_packet_admissible_fraction")) > 0.0
        and _as_float(rs_auth_c4.get("appendix_c_action_packet_admissible_fraction")) > 0.0
        and _as_float(rs_auth_adm_fail.get("appendix_c_action_packet_admissible_fraction")) == 0.0
        and _count_from(
            rs_auth_adm_fail,
            "appendix_c_instrumentation_status_counts",
            "appendix_c_instrumentation_status_counts_json",
            "split_era_validated",
        )
        == 0
        and _as_float(rs_auth_adm_fail.get("appendix_c_instrumentation_acceptance_eligible_fraction")) == 0.0
    )
    checks["cross_cell_parity_authoritative_pass"] = bool(
        bool(rs_auth_c1.get("appendix_c_instrumentation_cross_cell_parity_required")) is True
        and bool(rs_auth_c4.get("appendix_c_instrumentation_cross_cell_parity_required")) is True
        and _as_float(rs_auth_c1.get("appendix_c_instrumentation_acceptance_eligible_fraction")) > 0.0
        and _as_float(rs_auth_c4.get("appendix_c_instrumentation_acceptance_eligible_fraction")) > 0.0
        and bool(sp_auth_c1.get("appendix_c_instrumentation_cell_parity_pass")) is True
        and bool(sp_auth_c4.get("appendix_c_instrumentation_cell_parity_pass")) is True
    )
    checks["fail_closed_enforcement_pass"] = bool(
        _as_float(rs_auth_tranche_fail.get("appendix_c_instrumentation_acceptance_eligible_fraction")) == 0.0
        and _as_float(rs_auth_adm_fail.get("appendix_c_instrumentation_acceptance_eligible_fraction")) == 0.0
        and _count_from(
            rs_auth_tranche_fail,
            "appendix_c_instrumentation_status_counts",
            "appendix_c_instrumentation_status_counts_json",
            "split_era_validated",
        )
        == 0
        and _count_from(
            rs_auth_adm_fail,
            "appendix_c_instrumentation_status_counts",
            "appendix_c_instrumentation_status_counts_json",
            "split_era_validated",
        )
        == 0
        and (
            _count_from(
                rs_auth_tranche_fail,
                "appendix_c_instrumentation_reason_counts",
                "appendix_c_instrumentation_reason_counts_json",
                "authoritative_packet_not_allowed",
            )
            > 0
        )
        and (
            _count_from(
                rs_auth_adm_fail,
                "appendix_c_instrumentation_reason_counts",
                "appendix_c_instrumentation_reason_counts_json",
                "failure_code_not_allowed_nonpersistent_candidate",
            )
            > 0
            or _count_from(
                rs_auth_adm_fail,
                "appendix_c_instrumentation_reason_counts",
                "appendix_c_instrumentation_reason_counts_json",
                "failure_code_not_allowed_unsampled_step",
            )
            > 0
        )
    )
    checks["all_pass"] = all(bool(v) for v in checks.values())
    return checks


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P22 H3 Strict Dual-Track Validation",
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
    parser.add_argument("--headless-steps", type=int, default=700)
    parser.add_argument(
        "--normal-form-witness-every-n-steps",
        type=int,
        default=10,
        help="Sampling cadence for this run. Authoritative Appendix H default is 10; 5 is also allowed.",
    )
    parser.add_argument(
        "--authoritative-cadence-set",
        type=str,
        default="10",
        help=(
            "Authoritative cadence set used by this run (default single-cadence `10`). "
            "For this wave, authoritative values must stay within {5,10}."
        ),
    )
    parser.add_argument(
        "--allow-non-authoritative-cadence",
        action="store_true",
        help=(
            "Allow running cadence outside --authoritative-cadence-set "
            "(non-authoritative/escalation-only debugging)."
        ),
    )
    parser.add_argument("--cuda-devices", type=str, default="0")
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
    if int(args.headless_steps) < 1:
        raise ValueError("--headless-steps must be >= 1")
    if int(args.normal_form_witness_every_n_steps) < 1:
        raise ValueError("--normal-form-witness-every-n-steps must be >= 1")
    authoritative_cadence_set = _parse_positive_int_set(
        str(args.authoritative_cadence_set), arg_name="--authoritative-cadence-set"
    )
    requested_cadence = int(args.normal_form_witness_every_n_steps)
    allow_non_authoritative_cadence = bool(args.allow_non_authoritative_cadence)
    authoritative_allowlist = tuple(int(v) for v in AUTHORITATIVE_CADENCE_ALLOWLIST)
    if not allow_non_authoritative_cadence:
        disallowed = [c for c in authoritative_cadence_set if c not in authoritative_allowlist]
        if disallowed:
            raise ValueError(
                "Authoritative cadence set contains values outside allowed Appendix H set {5,10}: "
                f"{disallowed}. Use --allow-non-authoritative-cadence only for escalation/debug."
            )
    if (requested_cadence not in authoritative_cadence_set) and (not allow_non_authoritative_cadence):
        allowed_text = ",".join(str(v) for v in authoritative_cadence_set)
        raise ValueError(
            "Requested cadence is outside authoritative Appendix H set. "
            f"requested={requested_cadence}, authoritative_set={{{allowed_text}}}. "
            "Pass --allow-non-authoritative-cadence for escalation/debug runs."
        )
    cuda_devices = _parse_cuda_devices(str(args.cuda_devices))
    cfg = RunCfg(
        headless_steps=int(args.headless_steps),
        normal_form_witness_every_n_steps=requested_cadence,
        telemetry_base_dir=((ROOT / args.out_root).resolve() / "telemetry"),
        authoritative_cadence_set=authoritative_cadence_set,
        allow_non_authoritative_cadence=allow_non_authoritative_cadence,
    )
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    case_defs = [
        CaseDef(
            name="authoritative_cell1_valid",
            regime_label="routeb_legible_split_support",
            packet_id=PACKET_STABLE_CELL1,
            validation_path="authoritative_acceptance",
        ),
        CaseDef(
            name="authoritative_cell4_valid",
            regime_label="routeb_legible_split_support",
            packet_id=PACKET_STABLE_CELL4,
            validation_path="authoritative_acceptance",
        ),
        CaseDef(
            name="probe_stable_non_authoritative",
            regime_label="routeb_legible_split_support",
            packet_id=PACKET_STABLE_CELL1,
            validation_path="comparator_probe",
        ),
        CaseDef(
            name="authoritative_control_packet_fail_closed",
            regime_label="routeb_legible_split_support",
            packet_id=PACKET_CONTROL,
            validation_path="authoritative_acceptance",
        ),
        CaseDef(
            name="authoritative_admissibility_fail_closed",
            regime_label="negative_control",
            packet_id=PACKET_STABLE_CELL1,
            validation_path="authoritative_acceptance",
        ),
    ]

    futures = []
    case_results: list[dict[str, Any]] = []
    case_order = {case.name: idx for idx, case in enumerate(case_defs)}
    max_workers = min(len(case_defs), len(cuda_devices))
    with ThreadPoolExecutor(max_workers=max_workers) as pool:
        for idx, case in enumerate(case_defs):
            device = cuda_devices[idx % len(cuda_devices)]
            futures.append(pool.submit(_run_case, case, cfg, device))
        for fut in as_completed(futures):
            case_results.append(fut.result())
    case_results.sort(key=lambda row: case_order.get(str(row.get("name") or ""), 10_000))
    case_map = {row["name"]: row for row in case_results}
    checks = _build_checks(case_map)

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_ha_h3_strict_dual_track_validation",
        },
        "inputs": {
            "sim_path": _rel(SIM),
            "headless_steps": int(cfg.headless_steps),
            "normal_form_witness_every_n_steps": int(cfg.normal_form_witness_every_n_steps),
            "authoritative_cadence_allowlist": [int(v) for v in AUTHORITATIVE_CADENCE_ALLOWLIST],
            "authoritative_cadence_set": [int(v) for v in cfg.authoritative_cadence_set],
            "allow_non_authoritative_cadence": bool(cfg.allow_non_authoritative_cadence),
            "cuda_devices": list(cuda_devices),
            "seedable_policy_path": _rel(SEEDABLE_POLICY_PATH),
            "seedable_policy_sha256": _sha256(SEEDABLE_POLICY_PATH),
            "instrumentation_policy_path": _rel(INSTRUMENTATION_POLICY_PATH),
            "instrumentation_policy_sha256": _sha256(INSTRUMENTATION_POLICY_PATH),
        },
        "checks": checks,
        "cases": case_results,
    }

    summary_json = reports / "p22_h3_strict_dual_track_validation_summary_v1.json"
    summary_md = reports / "p22_h3_strict_dual_track_validation_summary_v1.md"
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
            "phase": "appendix_ha_h3_strict_dual_track_validation",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
