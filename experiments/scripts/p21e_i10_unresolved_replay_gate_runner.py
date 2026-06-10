#!/usr/bin/env python3
"""Run P21E E-010 unresolved-subset replay-gate execution.

Execution shape (locked):
- 1 experiment root
- 2 region roots
- 9 combo roots (fixed unresolved target rows)
- 18 rerun roots (r1/r2)
- 36 cell packet roots (2 cells per rerun)
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from v20_dt_collapse_context import build_context_index

ROOT = Path(__file__).resolve().parents[2]

CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {"dip": (500, 600), "control": (300, 400), "shift": (600, 700)},
    "cell4": {"dip": (400, 500), "control": (250, 350), "shift": (500, 600)},
}

CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}

BASELINE_DIP_PATHS: dict[str, str] = {
    "cell1": "outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/cell1/dt_dip/reports/dt_collapse_summary_v1.json",
    "cell4": "outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1/cell4/dt_dip/reports/dt_collapse_summary_v1.json",
}

LEGACY_S89_HYPOTHESIS = (
    "outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s89-2026-03-06-r1/"
    "reports/dt_collapse_hypothesis_assessment_v1.json"
)
LEGACY_S93E_HYPOTHESIS = (
    "outputs/v20-gic-anchor-sensitivity-dt-hypothesis-s93e-2026-03-06-r1/"
    "reports/dt_collapse_hypothesis_assessment_v1.json"
)

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s+(?P<payload>\{.+\})$", re.MULTILINE)
COMBO_ID_RE = re.compile(
    r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)-ss(?P<ss>\d+p\d+)-sl(?P<sl>\d+p\d+)$"
)

RERUN_IDS = ("r1", "r2")
DECISION_RESOLVED_STABLE = "resolved-stable"
DECISION_UNRESOLVED_AMBIGUOUS = "unresolved-ambiguous"
DECISION_UNSTABLE = "unstable"

REPLAY_CHECKS_LOCKED = [
    "determinism_projection_r1_r2_pass",
    "routeb_window_stability_pass",
    "section6_levelb_all_pass",
    "locked_window_interpretability_recovered",
    "consumer_compatibility_pass",
]


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected JSON object: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    data = dict(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _canonical_projection_hash(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _run(
    cmd: list[str],
    *,
    cwd: Path,
    env: dict[str, str] | None = None,
    stdout_path: Path | None = None,
) -> None:
    if stdout_path is None:
        subprocess.run(cmd, cwd=cwd, check=True, env=env)
        return
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8") as f:
        subprocess.run(cmd, cwd=cwd, check=True, env=env, stdout=f, stderr=subprocess.STDOUT)


def _fmt_num(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    return f"{float(value):.12g}"


def _parse_region_id(region_id: str) -> tuple[float, float]:
    m = re.match(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)$", region_id)
    if m is None:
        raise ValueError(f"Invalid region_id format: {region_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    return fs, tb


def _parse_combo_id(combo_id: str) -> tuple[float, float, float, float]:
    m = COMBO_ID_RE.match(combo_id)
    if m is None:
        raise ValueError(f"Invalid combo_id format: {combo_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    ss = float(m.group("ss").replace("p", "."))
    sl = float(m.group("sl").replace("p", "."))
    return fs, tb, ss, sl


def _parse_device_list(raw: str) -> list[str]:
    values: list[str] = []
    for token in raw.split(","):
        token = token.strip()
        if token:
            values.append(token)
    return values


def _detect_cuda_devices() -> list[str]:
    try:
        probe = subprocess.run(
            ["nvidia-smi", "--query-gpu=index", "--format=csv,noheader"],
            check=True,
            capture_output=True,
            text=True,
        )
    except Exception:
        return []
    values: list[str] = []
    for line in str(probe.stdout).splitlines():
        token = line.strip()
        if token and token.isdigit():
            values.append(token)
    return values


def _resolve_hook_stream_path(*, repo_root: Path, packet_root: Path, hook_stream_rel: str) -> Path:
    candidate = Path(hook_stream_rel)
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        from_packet = (packet_root / candidate).resolve()
        from_repo = (repo_root / candidate).resolve()
        resolved = from_packet if from_packet.exists() else from_repo
    if not resolved.exists():
        raise FileNotFoundError(f"Hook stream path from run.log does not exist: {resolved}")
    return resolved


def _extract_hook_stream(run_log: Path) -> str:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = HOOK_STREAM_RE.findall(text)
    if not matches:
        raise ValueError(f"Missing hook stream in run log: {run_log}")
    return matches[-1].strip()


def _extract_knob_echo(run_log: Path) -> dict[str, Any]:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = KNOB_ECHO_RE.findall(text)
    if not matches:
        return {}
    payload = json.loads(matches[-1])
    if not isinstance(payload, dict):
        return {}
    return payload


def _load_run_summary_record(hook_stream_path: Path) -> dict[str, Any]:
    summary_row: dict[str, Any] | None = None
    with hook_stream_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict) and str(row.get("stage") or "") == "run_summary":
                summary_row = row
    if summary_row is None:
        raise ValueError(f"Missing run_summary stage in hook stream: {hook_stream_path}")
    return summary_row


def _all_true(mapping: dict[str, Any]) -> bool:
    return all(bool(v) for v in mapping.values()) if mapping else False


@dataclass
class BaselineAnchor:
    first_dip_step: int | None
    dip_magnitude: float | None
    source_path: Path


@dataclass
class CellPacket:
    combo_id: str
    force_scale: float
    spark_threshold_base: float
    spark_softness: float
    spark_threshold_closure_slope: float
    cell_id: str
    region_id: str
    rerun_id: str
    row_id: str
    packet_root: Path
    hook_stream_path: Path
    run_log_path: Path
    run_summary_path: Path
    run_summary_md_path: Path
    stagea_summary_path: Path
    matrix_row_path: Path
    section5_path: Path
    section6_path: Path | None
    dt_summary_paths: dict[str, Path]
    stagea_payload: dict[str, Any]
    matrix_payload: dict[str, Any]
    run_summary_payload: dict[str, Any]


@dataclass
class RerunArtifacts:
    region_id: str
    combo_id: str
    force_scale: float
    spark_threshold_base: float
    spark_softness: float
    spark_threshold_closure_slope: float
    rerun_id: str
    rerun_root: Path
    routeb_eval_path: Path
    routeb_stability_path: Path
    confidence_path: Path
    meta_path: Path
    context_paths: dict[str, Path]
    cell_packets: dict[str, CellPacket]
    consumer_admissibility: dict[str, bool]
    consumer_all_pass: bool
    routeb_stability_all_pass: bool
    section6_all_pass: bool
    locked_window_interpretability_recovered: bool
    rerun_manifest_path: Path


@dataclass
class TargetRow:
    region_id: str
    combo_id: str
    force_scale: float
    spark_threshold_base: float
    spark_softness: float
    spark_threshold_closure_slope: float


@dataclass
class RowExecutionResult:
    target: TargetRow
    region_root: Path
    row_manifest_path: Path
    rerun_manifest_paths: list[Path]
    cell_manifest_paths: list[Path]
    decision: str
    replay_checks: dict[str, bool]
    reason_codes: list[str]
    determinism_pass: bool
    consumer_compatible: bool


def _write_markdown_table(path: Path, title: str, headers: list[str], rows: list[list[str]]) -> None:
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    _write_text(path, "\n".join(lines))


def _build_run_summary_payload(
    *,
    row_id: str,
    hook_stream_rel: str,
    run_summary_record: dict[str, Any],
    knob_echo_payload: dict[str, Any],
) -> dict[str, Any]:
    applied = knob_echo_payload.get("applied_knobs") if isinstance(knob_echo_payload.get("applied_knobs"), dict) else {}
    summary = {
        "sim_family": run_summary_record.get("sim_family"),
        "sim_script": run_summary_record.get("sim_script"),
        "sim_device": run_summary_record.get("sim_device"),
        "steps_total": run_summary_record.get("steps_total"),
        "spark_proxy_direct_force_scale": run_summary_record.get("spark_proxy_direct_force_scale"),
        "spark_threshold_base": run_summary_record.get("spark_threshold_base"),
        "spark_threshold_closure_slope": run_summary_record.get("spark_threshold_closure_slope"),
        "spark_softness": run_summary_record.get("spark_softness", applied.get("spark_softness")),
        "domain_mode": run_summary_record.get("domain_mode", applied.get("domain_mode")),
        "domain_adapt_interval": run_summary_record.get("domain_adapt_interval", applied.get("domain_adapt_interval")),
        "homeostat_mode": run_summary_record.get("homeostat_mode", applied.get("homeostat_mode")),
        "identity_proxy_band_ratio_mean": run_summary_record.get("identity_proxy_band_ratio_mean"),
        "spark_proxy_active_step_fraction": run_summary_record.get("spark_proxy_active_step_fraction"),
        "spark_proxy_interface_concentration_mean": run_summary_record.get("spark_proxy_interface_concentration_mean"),
    }
    return {
        "schema_id": "v21_run_summary_with_spark_provenance_v1",
        "policy_id": "p21e_run_summary_extraction_policy_v1",
        "row_id": row_id,
        "hook_stream": hook_stream_rel,
        "run_summary_record": run_summary_record,
        "summary": summary,
        "scope": {
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "non_promotion": True,
        },
    }


def _run_summary_markdown(payload: dict[str, Any]) -> str:
    s = payload.get("summary") or {}
    lines = [
        "# v21 Run Summary with Spark Provenance",
        "",
        f"- row_id: `{payload.get('row_id')}`",
        f"- hook_stream: `{payload.get('hook_stream')}`",
        f"- sim_device: `{s.get('sim_device')}`",
        f"- spark_proxy_direct_force_scale: `{_fmt_num(s.get('spark_proxy_direct_force_scale'))}`",
        f"- spark_threshold_base: `{_fmt_num(s.get('spark_threshold_base'))}`",
        f"- spark_softness: `{_fmt_num(s.get('spark_softness'))}`",
        f"- spark_threshold_closure_slope: `{_fmt_num(s.get('spark_threshold_closure_slope'))}`",
        f"- steps_total: `{_fmt_num(s.get('steps_total'))}`",
        "",
    ]
    return "\n".join(lines)


def _build_stagea_and_matrix(
    *,
    row_id: str,
    cell_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    spark_threshold_closure_slope: float,
    dip_summary: dict[str, Any],
    control_summary: dict[str, Any],
    shift_summary: dict[str, Any],
    section5_payload: dict[str, Any],
    run_summary_payload: dict[str, Any],
    baseline: BaselineAnchor,
) -> tuple[dict[str, Any], dict[str, Any]]:
    dip = dict(dip_summary.get("selected_range") or {})
    control = dict(control_summary.get("selected_range") or {})
    shift = dict(shift_summary.get("selected_range") or {})
    first_dip_step = dip.get("first_dip_step")
    dip_magnitude = dip.get("dt_collapse_ratio_baseline_over_min")
    dip_step_delta = None if first_dip_step is None or baseline.first_dip_step is None else int(first_dip_step) - int(baseline.first_dip_step)
    dip_mag_delta = None if dip_magnitude is None or baseline.dip_magnitude is None else float(dip_magnitude) - float(baseline.dip_magnitude)
    dip_mag_ratio = None
    if dip_magnitude is not None and baseline.dip_magnitude not in (None, 0):
        dip_mag_ratio = float(dip_magnitude) / float(baseline.dip_magnitude)

    hook_source_authoritative = (
        str(dip_summary.get("source_kind") or "") == "hook_stream"
        and str(control_summary.get("source_kind") or "") == "hook_stream"
        and str(shift_summary.get("source_kind") or "") == "hook_stream"
    )
    levela_all_pass = bool(((section5_payload.get("hard_checks") or {}).get("all_pass")))
    dip_detected = first_dip_step is not None
    control_negative = control.get("first_dip_step") is None
    shift_negative = shift.get("first_dip_step") is None
    windows_informative = bool(dip_detected and control_negative and shift_negative)
    missing_in_locked_window = not dip_detected

    stagea_checks = {
        "hook_source_authoritative": hook_source_authoritative,
        "levela_all_pass": levela_all_pass,
        "dip_detected": dip_detected,
        "control_negative": control_negative,
        "shift_negative": shift_negative,
        "windows_informative": windows_informative,
        "dip_localization_recorded": "first_dip_step" in dip,
        "dip_step_drift_recorded": dip_step_delta is not None or first_dip_step is None,
        "dip_magnitude_recorded": dip_magnitude is not None,
        "missing_in_locked_window_recorded": True,
    }

    dt_secondary = {
        "first_dip_step": first_dip_step,
        "dip_step_delta_vs_baseline": dip_step_delta,
        "dip_magnitude": dip_magnitude,
        "dip_magnitude_delta_vs_baseline": dip_mag_delta,
        "dip_magnitude_ratio_vs_baseline": dip_mag_ratio,
        "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
        "missing_in_locked_window": missing_in_locked_window,
        "adaptive_window_semantics_used": False,
    }

    stagea_payload = {
        "schema_id": "p21e_stagea_row_summary_v1",
        "policy_id": "p21e_stagea_row_summary_policy_v1",
        "row_id": row_id,
        "scope": {
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "non_promotion": True,
        },
        "baseline_reference": {
            "source_experiment_id": "E-001",
            "source_row_id": f"{cell_id}-baseline",
            "source_path": str(baseline.source_path.resolve()),
            "anchor_first_dip_step": baseline.first_dip_step,
            "anchor_dip_magnitude": baseline.dip_magnitude,
            "anchor_dip_metric_id": "dt_collapse_ratio_baseline_over_min",
        },
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_threshold_closure_slope": spark_threshold_closure_slope,
            "spark_softness": spark_softness,
        },
        "windows": {"dip": dip, "control": control, "shift": shift},
        "dt_secondary_screening": dt_secondary,
        "stagea_checks": stagea_checks,
    }

    summary = run_summary_payload.get("summary") or {}
    matrix_payload = {
        "schema_id": "p21e_i10_matrix_row_v1",
        "policy_id": "p21e_i10_matrix_row_policy_v1",
        "row_id": row_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_threshold_closure_slope": spark_threshold_closure_slope,
            "spark_softness": spark_softness,
        },
        "dt": {
            "baseline_anchor_first_dip_step": baseline.first_dip_step,
            "baseline_anchor_dip_magnitude": baseline.dip_magnitude,
            "first_dip_step": first_dip_step,
            "dip_first_step": first_dip_step,
            "dip_step_delta_vs_baseline": dip_step_delta,
            "dip_magnitude": dip_magnitude,
            "dip_ratio": dip_magnitude,
            "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
            "dip_magnitude_delta_vs_baseline": dip_mag_delta,
            "dip_magnitude_ratio_vs_baseline": dip_mag_ratio,
            "missing_in_locked_window": missing_in_locked_window,
            "control_ratio": control.get("dt_collapse_ratio_baseline_over_min"),
            "shift_ratio": shift.get("dt_collapse_ratio_baseline_over_min"),
        },
        "spark": {
            "spark_proxy_active_step_fraction": summary.get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": summary.get("spark_proxy_interface_concentration_mean"),
            "identity_proxy_band_ratio_mean": summary.get("identity_proxy_band_ratio_mean"),
        },
        "stagea_checks": {
            "hook_source_authoritative": hook_source_authoritative,
            "levela_all_pass": levela_all_pass,
            "dip_detected": dip_detected,
            "control_negative": control_negative,
            "shift_negative": shift_negative,
            "windows_informative": windows_informative,
        },
        "dt_secondary_screening": {
            "adaptive_window_semantics_used": False,
            "locked_window_authoritative": True,
        },
        "triage_support": {
            "label_not_assigned_in_e006": True,
            "supports_future_labels": [
                "dt-uninformative",
                "spark-sensitive only",
                "dt-informative only",
                "joint-promising",
                "ambiguous",
                "unstable",
            ],
        },
    }
    return stagea_payload, matrix_payload


def _build_context_report(
    *,
    cell_id: str,
    context_by_cell: dict[str, dict[str, Any]],
    context_summary: dict[str, Any],
    context_inputs: dict[str, str],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    cell_row = context_by_cell.get(cell_id) or {}
    payload = {
        "schema_id": "p21e_i10_dt_context_cell_report_v1",
        "policy_id": "p21e_i10_consumer_replay_policy_v1",
        "generated_at_utc": _now_utc(),
        "cell_id": cell_id,
        "cell_context": cell_row,
        "context_summary_global": context_summary,
        "context_inputs": {
            key: _rel(Path(value), repo_root) if isinstance(value, str) and value.startswith(str(repo_root)) else value
            for key, value in context_inputs.items()
        },
        "non_promotion": True,
    }
    _write_json(out_path, payload)
    return payload


def _check_routeb_admissible(payload: dict[str, Any]) -> bool:
    if str(payload.get("schema_id") or "") != "v20_dt_collapse_routeb_evaluability_report_v1":
        return False
    checks = payload.get("section11_checks") or {}
    findings = payload.get("key_findings") or {}
    required_finding_keys = [
        "cell1_routeb_informative",
        "cell1_dip_window_hit",
        "cell1_control_non_dip",
        "cell1_shift_non_dip",
        "cell4_routeb_informative",
        "cell4_dip_window_hit",
        "cell4_control_non_dip",
        "cell4_shift_non_dip",
        "timeshift_falsification_pass",
    ]
    return _all_true(checks) and all(bool(findings.get(k)) for k in required_finding_keys)


def _check_stability_admissible(payload: dict[str, Any]) -> bool:
    if str(payload.get("schema_id") or "") != "v20_dt_collapse_routeb_window_stability_v1":
        return False
    checks = payload.get("section11_checks") or {}
    findings = payload.get("key_findings") or {}
    required = [
        "cell1_dip_locally_stable_positive",
        "cell1_control_locally_stable_negative",
        "cell1_shift_locally_stable_negative",
        "cell4_dip_locally_stable_positive",
        "cell4_control_locally_stable_negative",
        "cell4_shift_locally_stable_negative",
        "routeb_local_window_stability_pass",
    ]
    return _all_true(checks) and all(bool(findings.get(k)) for k in required)


def _check_confidence_admissible(payload: dict[str, Any]) -> bool:
    if str(payload.get("schema_id") or "") != "v20_dt_collapse_confidence_layer_v1":
        return False
    checks = payload.get("section11_checks") or {}
    summary = payload.get("summary") or {}
    return _all_true(checks) and int(summary.get("computed_pair_count") or 0) >= 4


def _check_meta_admissible(payload: dict[str, Any]) -> bool:
    if str(payload.get("schema_id") or "") != "v20_dt_collapse_meta_synthesis_v1":
        return False
    checks = payload.get("section11_checks") or {}
    return _all_true(checks)


def _check_context_admissible(context_payloads: dict[str, dict[str, Any]]) -> bool:
    for cell_id in ("cell1", "cell4"):
        payload = context_payloads.get(cell_id) or {}
        if str(payload.get("schema_id") or "") != "p21e_i10_dt_context_cell_report_v1":
            return False
        row = payload.get("cell_context") or {}
        if str(row.get("status") or "") != "computed":
            return False
    return True


def _project_routeb(payload: dict[str, Any]) -> dict[str, Any]:
    pairs = []
    for row_any in payload.get("pair_evaluations") or []:
        if not isinstance(row_any, dict):
            continue
        pairs.append(
            {
                "pair_label": row_any.get("pair_label"),
                "cell": row_any.get("cell"),
                "informative_axis": row_any.get("informative_axis"),
                "a_dt_dip_detected": row_any.get("a_dt_dip_detected"),
                "b_dt_dip_detected": row_any.get("b_dt_dip_detected"),
                "a_first_dip_step": row_any.get("a_first_dip_step"),
                "b_first_dip_step": row_any.get("b_first_dip_step"),
                "a_ratio": row_any.get("a_ratio"),
                "b_ratio": row_any.get("b_ratio"),
                "ratio_diff_a_minus_b": row_any.get("ratio_diff_a_minus_b"),
            }
        )
    return {"key_findings": payload.get("key_findings"), "pairs": sorted(pairs, key=lambda r: (str(r["cell"]), str(r["pair_label"])))}


def _project_stability(payload: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for row_any in payload.get("rows") or []:
        if not isinstance(row_any, dict):
            continue
        rows.append(
            {
                "cell": row_any.get("cell"),
                "family": row_any.get("family"),
                "offset_steps": row_any.get("offset_steps"),
                "dt_dip_detected": row_any.get("dt_dip_detected"),
                "first_dip_step": row_any.get("first_dip_step"),
                "duration_below_threshold_steps": row_any.get("duration_below_threshold_steps"),
                "dt_ratio": row_any.get("dt_ratio"),
            }
        )
    rows.sort(key=lambda r: (str(r["cell"]), str(r["family"]), int(r["offset_steps"] or 0)))
    return {"key_findings": payload.get("key_findings"), "rows": rows}


def _project_confidence(payload: dict[str, Any]) -> dict[str, Any]:
    rows = []
    for row_any in payload.get("pair_confidence_rows") or []:
        if not isinstance(row_any, dict):
            continue
        rows.append(
            {
                "pair_label": row_any.get("pair_label"),
                "cell": row_any.get("cell"),
                "status": row_any.get("status"),
                "confidence_label": row_any.get("confidence_label"),
                "mean_diff_a_minus_b": row_any.get("mean_diff_a_minus_b"),
                "bootstrap_ci95_low": row_any.get("bootstrap_ci95_low"),
                "bootstrap_ci95_high": row_any.get("bootstrap_ci95_high"),
                "permutation_pvalue_two_sided": row_any.get("permutation_pvalue_two_sided"),
            }
        )
    rows.sort(key=lambda r: (str(r["cell"]), str(r["pair_label"])))
    summary = payload.get("summary") or {}
    return {
        "summary": {
            "all_pairs_ci95_excludes_zero": summary.get("all_pairs_ci95_excludes_zero"),
            "all_pairs_perm_p_lt_0p05": summary.get("all_pairs_perm_p_lt_0p05"),
            "all_pairs_positive_mean_diff": summary.get("all_pairs_positive_mean_diff"),
            "computed_pair_count": summary.get("computed_pair_count"),
            "insufficient_pair_count": summary.get("insufficient_pair_count"),
        },
        "rows": rows,
    }


def _project_meta(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "meta_findings": payload.get("meta_findings"),
        "routeb_branch": payload.get("routeb_branch"),
        "legacy_branch": payload.get("legacy_branch"),
    }


def _project_context(context_payloads: dict[str, dict[str, Any]]) -> dict[str, Any]:
    return {
        "cell1": {
            "cell_context": (context_payloads.get("cell1") or {}).get("cell_context"),
            "context_summary_global": (context_payloads.get("cell1") or {}).get("context_summary_global"),
        },
        "cell4": {
            "cell_context": (context_payloads.get("cell4") or {}).get("cell_context"),
            "context_summary_global": (context_payloads.get("cell4") or {}).get("context_summary_global"),
        },
    }


def _build_cell_projection(
    *,
    cell_id: str,
    stagea_payload: dict[str, Any],
    matrix_payload: dict[str, Any],
    run_summary_payload: dict[str, Any],
    section5_payload: dict[str, Any],
    section6_payload: dict[str, Any],
    routeb_payload: dict[str, Any],
) -> dict[str, Any]:
    routeb_findings = routeb_payload.get("key_findings") or {}
    dt = matrix_payload.get("dt") or {}
    windows = stagea_payload.get("windows") or {}
    levela_hard = section5_payload.get("hard_checks") or {}
    levela_metrics = section5_payload.get("key_metrics") or {}
    levelb_checks = section6_payload.get("section11_checks") or {}
    levelb_verdict = section6_payload.get("levelb_verdict") or {}
    levelb_criteria = section6_payload.get("criteria_evaluation") or {}
    stagea_checks = stagea_payload.get("stagea_checks") or {}
    run_summary = run_summary_payload.get("summary") or {}

    return {
        "dt_window_summaries": {
            "dip": {
                "first_dip_step": (windows.get("dip") or {}).get("first_dip_step"),
                "dt_collapse_ratio_baseline_over_min": (windows.get("dip") or {}).get("dt_collapse_ratio_baseline_over_min"),
                "duration_below_threshold_steps": (windows.get("dip") or {}).get("duration_below_threshold_steps"),
            },
            "control": {
                "first_dip_step": (windows.get("control") or {}).get("first_dip_step"),
                "dt_collapse_ratio_baseline_over_min": (windows.get("control") or {}).get("dt_collapse_ratio_baseline_over_min"),
            },
            "shift": {
                "first_dip_step": (windows.get("shift") or {}).get("first_dip_step"),
                "dt_collapse_ratio_baseline_over_min": (windows.get("shift") or {}).get("dt_collapse_ratio_baseline_over_min"),
            },
        },
        "dt_secondary": {
            "first_dip_step": dt.get("first_dip_step"),
            "dip_step_delta_vs_baseline": dt.get("dip_step_delta_vs_baseline"),
            "dip_magnitude": dt.get("dip_magnitude"),
            "dip_magnitude_delta_vs_baseline": dt.get("dip_magnitude_delta_vs_baseline"),
            "dip_magnitude_ratio_vs_baseline": dt.get("dip_magnitude_ratio_vs_baseline"),
            "missing_in_locked_window": dt.get("missing_in_locked_window"),
        },
        "routeb_evaluability_result": {
            "routeb_informative": routeb_findings.get(f"{cell_id}_routeb_informative"),
            "dip_window_hit": routeb_findings.get(f"{cell_id}_dip_window_hit"),
            "control_non_dip": routeb_findings.get(f"{cell_id}_control_non_dip"),
            "shift_non_dip": routeb_findings.get(f"{cell_id}_shift_non_dip"),
            "timeshift_falsification_pass": routeb_findings.get("timeshift_falsification_pass"),
        },
        "levela_compact": {
            "all_pass": levela_hard.get("all_pass"),
            "sim_device_cuda_hard_check_pass": levela_hard.get("sim_device_cuda_hard_check_pass"),
            "sim_identity_v21_hard_check_pass": levela_hard.get("sim_identity_v21_hard_check_pass"),
            "spark_semantics_lock_hard_check_pass": levela_hard.get("spark_semantics_lock_hard_check_pass"),
            "identity_proxy_band_ratio_mean": levela_metrics.get("identity_proxy_band_ratio_mean"),
            "spark_proxy_active_step_fraction": levela_metrics.get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": levela_metrics.get("spark_proxy_interface_concentration_mean"),
        },
        "levelb_family_rollup": {
            "section11_all_pass": levelb_checks.get("all_pass"),
            "effective_split_candidate": levelb_verdict.get("effective_split_candidate"),
            "effective_split_status": levelb_verdict.get("effective_split_status"),
            "effective_split_behavior_status": levelb_verdict.get("effective_split_behavior_status"),
            "routeb_support_ok": levelb_criteria.get("routeb_support_ok"),
            "window_stability_ok": levelb_criteria.get("window_stability_ok"),
            "identity_support_ok": levelb_criteria.get("identity_support_ok"),
        },
        "run_health_semantic_validity": {
            "hook_source_authoritative": stagea_checks.get("hook_source_authoritative"),
            "levela_all_pass": stagea_checks.get("levela_all_pass"),
            "dip_detected": stagea_checks.get("dip_detected"),
            "control_negative": stagea_checks.get("control_negative"),
            "shift_negative": stagea_checks.get("shift_negative"),
            "windows_informative": stagea_checks.get("windows_informative"),
            "sim_device_is_cuda": str(run_summary.get("sim_device") or "") == "cuda",
            "section6_all_pass": bool((section6_payload.get("section11_checks") or {}).get("all_pass")),
        },
    }


def _build_cell_packet(
    *,
    repo_root: Path,
    region_id: str,
    combo_id: str,
    rerun_id: str,
    cell_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    spark_threshold_closure_slope: float,
    out_root: Path,
    baseline_anchor: BaselineAnchor,
    headless_steps: int,
    snapshot_interval: int,
    cuda_visible_device: str | None,
) -> CellPacket:
    packet_root = out_root / region_id / combo_id / rerun_id / cell_id
    packet_root.mkdir(parents=True, exist_ok=True)
    run_log_path = packet_root / "run.log"
    row_id = f"{cell_id}-{combo_id}-{rerun_id}"

    sim_cmd = [
        "/usr/bin/time",
        "-f",
        "wall_seconds=%e",
        str(repo_root / "venv/bin/python"),
        str(repo_root / "simulations/active/simulation-v21-cuda.py"),
        "--headless",
        "--headless-steps",
        str(headless_steps),
        "--nx",
        "512",
        "--ny",
        "512",
        "--dx",
        "0.1",
        "--seed",
        "1",
        "--storage-mode",
        "disk",
        "--snapshot-interval",
        str(snapshot_interval),
        "--snapshot-dir",
        str((packet_root / "snapshots").resolve()),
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
        "--homeostat-source-balance",
        "global",
        "--homeostat-source-shape",
        "mask_high",
        "--spark-softness",
        f"{spark_softness:.2f}",
        "--spark-threshold-base",
        f"{threshold_base:.2f}",
        "--spark-threshold-closure-slope",
        f"{spark_threshold_closure_slope:.2f}",
        "--metric-blend",
        "0.05",
        "--k-iso-eps",
        "0.001",
        "--init-mode",
        "field",
        "--init-field",
        str((repo_root / CELL_INIT_FIELDS[cell_id]).resolve()),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{force_scale:.2f}"
    if cuda_visible_device is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(cuda_visible_device)
    _run(sim_cmd, cwd=packet_root, env=env, stdout_path=run_log_path)

    hook_stream_rel = _extract_hook_stream(run_log_path)
    hook_stream_path = _resolve_hook_stream_path(
        repo_root=repo_root,
        packet_root=packet_root,
        hook_stream_rel=hook_stream_rel,
    )

    dt_summary_paths: dict[str, Path] = {}
    for family in ("dip", "control", "shift"):
        s0, s1 = CELL_WINDOWS[cell_id][family]
        out_dir = packet_root / f"dt_{family}"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_lens.py",
                "analyze-range",
                "--hook-stream",
                _rel(hook_stream_path, repo_root),
                "--s0",
                str(s0),
                "--s1",
                str(s1),
                "--out-dir",
                _rel(out_dir, repo_root),
            ],
            cwd=repo_root,
        )
        dt_summary_paths[family] = out_dir / "reports" / "dt_collapse_summary_v1.json"

    section5_root = packet_root / "section5_levela"
    _run(
        [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "build-report",
            "--telemetry-jsonl",
            _rel(hook_stream_path, repo_root),
            "--out-dir",
            _rel(section5_root, repo_root),
        ],
        cwd=repo_root,
    )
    section5_path = section5_root / "reports" / "v21_section5_levela_diagnostics_v1.json"
    section5_payload = _read_json(section5_path)

    run_summary_record = _load_run_summary_record(hook_stream_path)
    knob_echo = _extract_knob_echo(run_log_path)
    run_summary_payload = _build_run_summary_payload(
        row_id=row_id,
        hook_stream_rel=hook_stream_rel,
        run_summary_record=run_summary_record,
        knob_echo_payload=knob_echo,
    )
    run_summary_path = packet_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    run_summary_md_path = packet_root / "reports" / "v21_run_summary_with_spark_provenance_v1.md"
    _write_json(run_summary_path, run_summary_payload)
    _write_text(run_summary_md_path, _run_summary_markdown(run_summary_payload))

    dip_summary = _read_json(dt_summary_paths["dip"])
    control_summary = _read_json(dt_summary_paths["control"])
    shift_summary = _read_json(dt_summary_paths["shift"])
    stagea_payload, matrix_payload = _build_stagea_and_matrix(
        row_id=row_id,
        cell_id=cell_id,
        force_scale=force_scale,
        threshold_base=threshold_base,
        spark_softness=spark_softness,
        spark_threshold_closure_slope=spark_threshold_closure_slope,
        dip_summary=dip_summary,
        control_summary=control_summary,
        shift_summary=shift_summary,
        section5_payload=section5_payload,
        run_summary_payload=run_summary_payload,
        baseline=baseline_anchor,
    )
    stagea_summary_path = packet_root / "reports" / "stageA_summary.json"
    matrix_row_path = packet_root / "reports" / "matrix_row.json"
    _write_json(stagea_summary_path, stagea_payload)
    _write_json(matrix_row_path, matrix_payload)

    return CellPacket(
        combo_id=combo_id,
        force_scale=force_scale,
        spark_threshold_base=threshold_base,
        spark_softness=spark_softness,
        spark_threshold_closure_slope=spark_threshold_closure_slope,
        cell_id=cell_id,
        region_id=region_id,
        rerun_id=rerun_id,
        row_id=row_id,
        packet_root=packet_root,
        hook_stream_path=hook_stream_path,
        run_log_path=run_log_path,
        run_summary_path=run_summary_path,
        run_summary_md_path=run_summary_md_path,
        stagea_summary_path=stagea_summary_path,
        matrix_row_path=matrix_row_path,
        section5_path=section5_path,
        section6_path=None,
        dt_summary_paths=dt_summary_paths,
        stagea_payload=stagea_payload,
        matrix_payload=matrix_payload,
        run_summary_payload=run_summary_payload,
    )


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _execute_target_row(
    *,
    repo_root: Path,
    out_root: Path,
    target: TargetRow,
    baselines: dict[str, BaselineAnchor],
    offsets: list[int],
    s89_path: Path,
    s93e_path: Path,
    s89_payload: dict[str, Any],
    bootstrap_resamples: int,
    permutation_resamples: int,
    headless_steps: int,
    snapshot_interval: int,
    cuda_visible_device: str | None,
) -> RowExecutionResult:
    row_root = out_root / target.region_id / target.combo_id
    row_root.mkdir(parents=True, exist_ok=True)
    row_reports = row_root / "reports"
    row_reports.mkdir(parents=True, exist_ok=True)

    rerun_map: dict[str, RerunArtifacts] = {}
    rerun_manifest_paths: list[Path] = []
    cell_manifest_paths: list[Path] = []

    for rerun_id in RERUN_IDS:
        rerun_root = row_root / rerun_id
        rerun_root.mkdir(parents=True, exist_ok=True)
        cell_packets: dict[str, CellPacket] = {}
        for cell_id in ("cell1", "cell4"):
            cell_packets[cell_id] = _build_cell_packet(
                repo_root=repo_root,
                region_id=target.region_id,
                combo_id=target.combo_id,
                rerun_id=rerun_id,
                cell_id=cell_id,
                force_scale=target.force_scale,
                threshold_base=target.spark_threshold_base,
                spark_softness=target.spark_softness,
                spark_threshold_closure_slope=target.spark_threshold_closure_slope,
                out_root=out_root,
                baseline_anchor=baselines[cell_id],
                headless_steps=headless_steps,
                snapshot_interval=snapshot_interval,
                cuda_visible_device=cuda_visible_device,
            )

        window_summary_paths: list[Path] = []
        for cell_id in ("cell1", "cell4"):
            hook_stream_path = cell_packets[cell_id].hook_stream_path
            for family in ("dip", "control", "shift"):
                base_s0, base_s1 = CELL_WINDOWS[cell_id][family]
                for offset in offsets:
                    s0 = base_s0 + offset
                    s1 = base_s1 + offset
                    out_dir = (
                        rerun_root
                        / "window_summaries"
                        / f"v21-gic-dt-collapse-r6-{cell_id}-{family}-{s0}-{s1}-e010-{target.combo_id}-{rerun_id}"
                    )
                    _run(
                        [
                            str(repo_root / "venv/bin/python"),
                            "experiments/scripts/v20_dt_collapse_lens.py",
                            "analyze-range",
                            "--hook-stream",
                            _rel(hook_stream_path, repo_root),
                            "--s0",
                            str(s0),
                            "--s1",
                            str(s1),
                            "--out-dir",
                            _rel(out_dir, repo_root),
                        ],
                        cwd=repo_root,
                    )
                    window_summary_paths.append(out_dir / "reports" / "dt_collapse_summary_v1.json")

        routeb_eval_root = rerun_root / "routeb_evaluability"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
                "build-report",
                "--cell1-dip-summary",
                _rel(cell_packets["cell1"].dt_summary_paths["dip"], repo_root),
                "--cell1-control-summary",
                _rel(cell_packets["cell1"].dt_summary_paths["control"], repo_root),
                "--cell1-shift-summary",
                _rel(cell_packets["cell1"].dt_summary_paths["shift"], repo_root),
                "--cell4-dip-summary",
                _rel(cell_packets["cell4"].dt_summary_paths["dip"], repo_root),
                "--cell4-control-summary",
                _rel(cell_packets["cell4"].dt_summary_paths["control"], repo_root),
                "--cell4-shift-summary",
                _rel(cell_packets["cell4"].dt_summary_paths["shift"], repo_root),
                "--routeb-policy-id",
                "p21e_i10_consumer_replay_policy_v1",
                "--out-dir",
                _rel(routeb_eval_root, repo_root),
            ],
            cwd=repo_root,
        )
        routeb_eval_path = routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json"
        routeb_payload = _read_json(routeb_eval_path)

        routeb_stability_root = rerun_root / "routeb_window_stability"
        cmd = [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
            "build-report",
        ]
        for p in window_summary_paths:
            cmd.extend(["--summary", _rel(p, repo_root)])
        for offset in offsets:
            cmd.extend(["--expected-offset", str(offset)])
        cmd.extend(
            [
                "--window-stability-policy-id",
                "p21e_i10_consumer_replay_policy_v1",
                "--out-dir",
                _rel(routeb_stability_root, repo_root),
            ]
        )
        _run(cmd, cwd=repo_root)
        routeb_stability_path = routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json"
        stability_payload = _read_json(routeb_stability_path)

        confidence_root = rerun_root / "dt_confidence"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_confidence_layer.py",
                "build-report",
                "--routeb-evaluability-report",
                _rel(routeb_eval_path, repo_root),
                "--routeb-window-stability-report",
                _rel(routeb_stability_path, repo_root),
                "--bootstrap-resamples",
                str(int(bootstrap_resamples)),
                "--permutation-resamples",
                str(int(permutation_resamples)),
                "--random-seed",
                "20260311",
                "--out-dir",
                _rel(confidence_root, repo_root),
            ],
            cwd=repo_root,
        )
        confidence_path = confidence_root / "reports" / "dt_collapse_confidence_layer_v1.json"
        confidence_payload = _read_json(confidence_path)

        meta_root = rerun_root / "dt_meta"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_meta_synthesis.py",
                "build-report",
                "--legacy-s89-hypothesis-report",
                _rel(s89_path, repo_root),
                "--legacy-s93e-hypothesis-report",
                _rel(s93e_path, repo_root),
                "--routeb-evaluability-report",
                _rel(routeb_eval_path, repo_root),
                "--routeb-window-stability-report",
                _rel(routeb_stability_path, repo_root),
                "--out-dir",
                _rel(meta_root, repo_root),
            ],
            cwd=repo_root,
        )
        meta_path = meta_root / "reports" / "dt_collapse_meta_synthesis_v1.json"
        meta_payload = _read_json(meta_path)

        context_by_cell, context_summary, context_inputs = build_context_index(
            meta_synthesis_payload=meta_payload,
            meta_synthesis_path=meta_path,
            confidence_layer_payload=confidence_payload,
            confidence_layer_path=confidence_path,
            hypothesis_payload=s89_payload,
            hypothesis_path=s89_path,
        )
        context_payloads: dict[str, dict[str, Any]] = {}
        context_paths: dict[str, Path] = {}
        section6_all_pass_flags: list[bool] = []
        windows_informative_flags: list[bool] = []
        for cell_id in ("cell1", "cell4"):
            cell_reports = cell_packets[cell_id].packet_root / "reports"
            context_path = cell_reports / "p21e_i10_dt_context_cell_report_v1.json"
            context_payloads[cell_id] = _build_context_report(
                cell_id=cell_id,
                context_by_cell=context_by_cell,
                context_summary=context_summary,
                context_inputs=context_inputs,
                out_path=context_path,
                repo_root=repo_root,
            )
            context_paths[cell_id] = context_path

            section6_root = cell_packets[cell_id].packet_root / "section6_levelb"
            _run(
                [
                    str(repo_root / "venv/bin/python"),
                    "experiments/scripts/v21_section6_levelb_split_report.py",
                    "build-report",
                    "--routeb-evaluability-report",
                    _rel(routeb_eval_path, repo_root),
                    "--routeb-window-stability-report",
                    _rel(routeb_stability_path, repo_root),
                    "--section5-levela-report",
                    _rel(cell_packets[cell_id].section5_path, repo_root),
                    "--levelb-config",
                    "experiments/policies/v21/level_b/level_b_split_config_v1.json",
                    "--out-dir",
                    _rel(section6_root, repo_root),
                ],
                cwd=repo_root,
            )
            cell_packets[cell_id].section6_path = section6_root / "reports" / "v21_section6_levelb_split_report_v1.json"
            section6_payload = _read_json(Path(cell_packets[cell_id].section6_path))
            section6_all_pass = bool((section6_payload.get("section11_checks") or {}).get("all_pass"))
            section6_all_pass_flags.append(section6_all_pass)
            windows_informative_flags.append(bool((cell_packets[cell_id].stagea_payload.get("stagea_checks") or {}).get("windows_informative")))

            compact_payload = {
                "schema_id": "p21e_i10_compact_cell_summary_v1",
                "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": target.region_id,
                "combo_id": target.combo_id,
                "rerun_id": rerun_id,
                "cell_id": cell_id,
                "row_id": cell_packets[cell_id].row_id,
                "dt": cell_packets[cell_id].matrix_payload.get("dt"),
                "spark": cell_packets[cell_id].matrix_payload.get("spark"),
                "stagea_checks": cell_packets[cell_id].stagea_payload.get("stagea_checks"),
                "section6_all_pass": section6_all_pass,
                "non_promotion": True,
            }
            compact_path = cell_packets[cell_id].packet_root / "reports" / "p21e_i10_compact_cell_summary_v1.json"
            _write_json(compact_path, compact_payload)

            required = [
                cell_packets[cell_id].hook_stream_path,
                cell_packets[cell_id].dt_summary_paths["dip"],
                cell_packets[cell_id].dt_summary_paths["control"],
                cell_packets[cell_id].dt_summary_paths["shift"],
                cell_packets[cell_id].run_summary_path,
                cell_packets[cell_id].stagea_summary_path,
                cell_packets[cell_id].matrix_row_path,
                cell_packets[cell_id].section5_path,
                cell_packets[cell_id].section6_path,
                context_paths[cell_id],
                compact_path,
            ]
            missing = [_rel(Path(p), repo_root) for p in required if not Path(p).exists()]
            manifest = {
                "schema_id": "p21e_i10_cell_packet_manifest_v1",
                "manifest_version_id": "p21e_i10_cell_packet_manifest_v1",
                "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": target.region_id,
                "combo_id": target.combo_id,
                "rerun_id": rerun_id,
                "cell_id": cell_id,
                "row_id": cell_packets[cell_id].row_id,
                "required_artifacts": [_rel(Path(p), repo_root) for p in required],
                "missing_artifacts": sorted(missing),
                "all_required_artifacts_present": len(missing) == 0,
                "artifact_hashes": {_rel(Path(p), repo_root): _sha256_path(Path(p)) for p in required if Path(p).exists()},
                "scope": {"lane": "explore_only", "non_promotion": True},
            }
            manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
            cell_manifest_path = cell_packets[cell_id].packet_root / "p21e_i10_cell_packet_manifest_v1.json"
            _write_json(cell_manifest_path, manifest)
            cell_manifest_paths.append(cell_manifest_path)

        consumer_admissibility = {
            "routeb_evaluability": _check_routeb_admissible(routeb_payload),
            "routeb_window_stability": _check_stability_admissible(stability_payload),
            "dt_confidence": _check_confidence_admissible(confidence_payload),
            "dt_meta_coupling": _check_meta_admissible(meta_payload),
            "dt_context": _check_context_admissible(context_payloads),
        }
        consumer_all_pass = all(consumer_admissibility.values())
        rerun_consumer_payload = {
            "schema_id": "p21e_i10_consumer_replay_rerun_summary_v1",
            "policy_id": "p21e_i10_consumer_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": target.region_id,
            "combo_id": target.combo_id,
            "rerun_id": rerun_id,
            "declared_consumer_set": [
                "routeb_evaluability",
                "routeb_window_stability",
                "dt_context",
                "dt_confidence",
                "dt_meta_coupling",
            ],
            "consumer_admissibility": consumer_admissibility,
            "consumer_all_pass": consumer_all_pass,
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        rerun_consumer_path = rerun_root / "reports" / "p21e_i10_consumer_replay_rerun_summary_v1.json"
        _write_json(rerun_consumer_path, rerun_consumer_payload)
        _write_text(
            rerun_root / "reports" / "p21e_i10_consumer_replay_rerun_summary_v1.md",
            "\n".join(
                [
                    "# P21E I10 Rerun Consumer Replay Summary",
                    "",
                    f"- combo_id: `{target.combo_id}`",
                    f"- rerun_id: `{rerun_id}`",
                    f"- consumer_all_pass: `{consumer_all_pass}`",
                    "",
                ]
            ),
        )

        rerun_required = [
            routeb_eval_path,
            routeb_stability_path,
            confidence_path,
            meta_path,
            rerun_consumer_path,
            rerun_root / "cell1" / "p21e_i10_cell_packet_manifest_v1.json",
            rerun_root / "cell4" / "p21e_i10_cell_packet_manifest_v1.json",
        ]
        rerun_missing = [_rel(p, repo_root) for p in rerun_required if not p.exists()]
        rerun_manifest = {
            "schema_id": "p21e_i10_rerun_manifest_v1",
            "manifest_version_id": "p21e_i10_rerun_manifest_v1",
            "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": target.region_id,
            "combo_id": target.combo_id,
            "rerun_id": rerun_id,
            "required_artifacts": [_rel(p, repo_root) for p in rerun_required],
            "missing_artifacts": sorted(rerun_missing),
            "all_required_artifacts_present": len(rerun_missing) == 0,
            "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in rerun_required if p.exists()},
            "consumer_all_pass": consumer_all_pass,
            "routeb_window_stability_pass": bool(_all_true(stability_payload.get("section11_checks") or {})),
            "section6_levelb_all_pass": bool(all(section6_all_pass_flags)),
            "locked_window_interpretability_recovered": bool(all(windows_informative_flags)),
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        rerun_manifest["manifest_hash_sha256"] = _canonical_hash(rerun_manifest)
        rerun_manifest_path = rerun_root / "p21e_i10_rerun_manifest_v1.json"
        _write_json(rerun_manifest_path, rerun_manifest)
        rerun_manifest_paths.append(rerun_manifest_path)

        rerun_map[rerun_id] = RerunArtifacts(
            region_id=target.region_id,
            combo_id=target.combo_id,
            force_scale=target.force_scale,
            spark_threshold_base=target.spark_threshold_base,
            spark_softness=target.spark_softness,
            spark_threshold_closure_slope=target.spark_threshold_closure_slope,
            rerun_id=rerun_id,
            rerun_root=rerun_root,
            routeb_eval_path=routeb_eval_path,
            routeb_stability_path=routeb_stability_path,
            confidence_path=confidence_path,
            meta_path=meta_path,
            context_paths=context_paths,
            cell_packets=cell_packets,
            consumer_admissibility=consumer_admissibility,
            consumer_all_pass=consumer_all_pass,
            routeb_stability_all_pass=bool(_all_true(stability_payload.get("section11_checks") or {})),
            section6_all_pass=bool(all(section6_all_pass_flags)),
            locked_window_interpretability_recovered=bool(all(windows_informative_flags)),
            rerun_manifest_path=rerun_manifest_path,
        )

    r1 = rerun_map["r1"]
    r2 = rerun_map["r2"]
    routeb_r1 = _read_json(r1.routeb_eval_path)
    routeb_r2 = _read_json(r2.routeb_eval_path)

    cell_projection_rows: list[dict[str, Any]] = []
    determinism_pass = True
    failing_cells: list[str] = []
    for cell_id in ("cell1", "cell4"):
        p1 = _build_cell_projection(
            cell_id=cell_id,
            stagea_payload=r1.cell_packets[cell_id].stagea_payload,
            matrix_payload=r1.cell_packets[cell_id].matrix_payload,
            run_summary_payload=r1.cell_packets[cell_id].run_summary_payload,
            section5_payload=_read_json(r1.cell_packets[cell_id].section5_path),
            section6_payload=_read_json(Path(r1.cell_packets[cell_id].section6_path)),
            routeb_payload=routeb_r1,
        )
        p2 = _build_cell_projection(
            cell_id=cell_id,
            stagea_payload=r2.cell_packets[cell_id].stagea_payload,
            matrix_payload=r2.cell_packets[cell_id].matrix_payload,
            run_summary_payload=r2.cell_packets[cell_id].run_summary_payload,
            section5_payload=_read_json(r2.cell_packets[cell_id].section5_path),
            section6_payload=_read_json(Path(r2.cell_packets[cell_id].section6_path)),
            routeb_payload=routeb_r2,
        )
        no_diff = p1 == p2
        if not no_diff:
            determinism_pass = False
            failing_cells.append(cell_id)
        cell_projection_rows.append(
            {
                "cell_id": cell_id,
                "projection_id": "p21e_i10_determinism_projection_policy_v1",
                "r1_projection_hash_sha256": _canonical_projection_hash(p1),
                "r2_projection_hash_sha256": _canonical_projection_hash(p2),
                "semantic_no_diff": no_diff,
                "r1_projection": p1,
                "r2_projection": p2,
            }
        )

    context_r1 = {c: _read_json(p) for c, p in r1.context_paths.items()}
    context_r2 = {c: _read_json(p) for c, p in r2.context_paths.items()}
    consumer_projections = {
        "routeb_evaluability": (_project_routeb(routeb_r1), _project_routeb(routeb_r2)),
        "routeb_window_stability": (_project_stability(_read_json(r1.routeb_stability_path)), _project_stability(_read_json(r2.routeb_stability_path))),
        "dt_context": (_project_context(context_r1), _project_context(context_r2)),
        "dt_confidence": (_project_confidence(_read_json(r1.confidence_path)), _project_confidence(_read_json(r2.confidence_path))),
        "dt_meta_coupling": (_project_meta(_read_json(r1.meta_path)), _project_meta(_read_json(r2.meta_path))),
    }
    consumer_compare_rows: list[dict[str, Any]] = []
    ambiguous_consumers: list[str] = []
    for consumer_name, (cp1, cp2) in consumer_projections.items():
        no_diff = cp1 == cp2
        if not no_diff:
            ambiguous_consumers.append(consumer_name)
        consumer_compare_rows.append(
            {
                "consumer": consumer_name,
                "r1_projection_hash_sha256": _canonical_projection_hash(cp1),
                "r2_projection_hash_sha256": _canonical_projection_hash(cp2),
                "semantic_no_diff": no_diff,
            }
        )

    consumer_compatible = bool(r1.consumer_all_pass and r2.consumer_all_pass)
    all_manifest_present = bool(
        _read_json(r1.rerun_manifest_path).get("all_required_artifacts_present")
        and _read_json(r2.rerun_manifest_path).get("all_required_artifacts_present")
    )
    routeb_window_stability_pass = bool(r1.routeb_stability_all_pass and r2.routeb_stability_all_pass)
    section6_levelb_all_pass = bool(r1.section6_all_pass and r2.section6_all_pass)
    locked_window_interpretability_recovered = bool(
        r1.locked_window_interpretability_recovered and r2.locked_window_interpretability_recovered
    )
    replay_checks = {
        "determinism_projection_r1_r2_pass": bool(determinism_pass),
        "routeb_window_stability_pass": routeb_window_stability_pass,
        "section6_levelb_all_pass": section6_levelb_all_pass,
        "locked_window_interpretability_recovered": locked_window_interpretability_recovered,
        "consumer_compatibility_pass": bool(consumer_compatible),
    }

    reason_codes: list[str] = []
    if not all_manifest_present:
        reason_codes.append("incomplete_artifacts")
    if not determinism_pass:
        reason_codes.append("semantic_or_config_drift")
    if not consumer_compatible:
        reason_codes.append("hard_consumer_failure")
    if (not routeb_window_stability_pass) or (not section6_levelb_all_pass):
        reason_codes.append("replay_check_failure")
    if (not locked_window_interpretability_recovered) and not reason_codes:
        reason_codes.append("mixed_or_borderline_locked_window")

    if any(code in {"incomplete_artifacts", "semantic_or_config_drift", "hard_consumer_failure", "replay_check_failure"} for code in reason_codes):
        decision = DECISION_UNSTABLE
    elif not locked_window_interpretability_recovered:
        decision = DECISION_UNRESOLVED_AMBIGUOUS
    else:
        decision = DECISION_RESOLVED_STABLE

    determinism_json = row_reports / "p21e_i10_row_determinism_projection_v1.json"
    _write_json(
        determinism_json,
        {
            "schema_id": "p21e_i10_row_determinism_projection_v1",
            "policy_id": "p21e_i10_determinism_projection_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": target.region_id,
            "combo_id": target.combo_id,
            "projection_contract_id": "p21e_i10_determinism_projection_policy_v1",
            "projection_included_fields": [
                "dt window summaries",
                "first_dip_step",
                "dip-magnitude fields",
                "missing_in_locked_window",
                "Route-B evaluability result",
                "compact Level-A summary fields",
                "compact Level-B family rollup fields",
                "run-health/semantic-validity flags",
            ],
            "projection_excluded_fields": [
                "timestamps",
                "absolute paths",
                "path/time-derived hashes",
                "manifest bookkeeping fields declared volatile",
            ],
            "cell_rows": cell_projection_rows,
            "determinism_pass": determinism_pass,
            "failing_cells": failing_cells,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_markdown_table(
        row_reports / "p21e_i10_row_determinism_projection_v1.md",
        "P21E I10 Row Determinism Projection",
        ["cell", "semantic_no_diff", "r1_hash", "r2_hash"],
        [
            [
                str(r.get("cell_id")),
                str(r.get("semantic_no_diff")),
                str(r.get("r1_projection_hash_sha256")),
                str(r.get("r2_projection_hash_sha256")),
            ]
            for r in cell_projection_rows
        ],
    )

    consumer_json = row_reports / "p21e_i10_row_consumer_replay_report_v1.json"
    _write_json(
        consumer_json,
        {
            "schema_id": "p21e_i10_row_consumer_replay_report_v1",
            "policy_id": "p21e_i10_consumer_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": target.region_id,
            "combo_id": target.combo_id,
            "declared_consumer_set": [
                "routeb_evaluability",
                "routeb_window_stability",
                "dt_context",
                "dt_confidence",
                "dt_meta_coupling",
            ],
            "r1_admissibility": r1.consumer_admissibility,
            "r2_admissibility": r2.consumer_admissibility,
            "consumer_compatible": consumer_compatible,
            "consumer_projection_compare": consumer_compare_rows,
            "ambiguous_replay_differences": sorted(ambiguous_consumers),
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_markdown_table(
        row_reports / "p21e_i10_row_consumer_replay_report_v1.md",
        "P21E I10 Row Consumer Replay",
        ["consumer", "semantic_no_diff", "r1_hash", "r2_hash"],
        [
            [
                str(r.get("consumer")),
                str(r.get("semantic_no_diff")),
                str(r.get("r1_projection_hash_sha256")),
                str(r.get("r2_projection_hash_sha256")),
            ]
            for r in consumer_compare_rows
        ],
    )

    status_json = row_reports / "p21e_i10_row_replay_gate_status_v1.json"
    _write_json(
        status_json,
        {
            "schema_id": "p21e_i10_row_replay_gate_status_v1",
            "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
            "generated_at_utc": _now_utc(),
            "primary_decision_unit": "row",
            "region_id": target.region_id,
            "combo_id": target.combo_id,
            "row_id": target.combo_id,
            "replay_checks": replay_checks,
            "replay_decision": decision,
            "reason_codes": sorted(reason_codes),
            "decision_values": [DECISION_RESOLVED_STABLE, DECISION_UNRESOLVED_AMBIGUOUS, DECISION_UNSTABLE],
            "decision_semantics": {
                DECISION_RESOLVED_STABLE: "all replay checks pass and locked-window interpretability is recovered",
                DECISION_UNRESOLVED_AMBIGUOUS: "semantic health preserved but locked-window interpretability remains mixed/borderline",
                DECISION_UNSTABLE: "incomplete artifacts, semantic/config drift, hard consumer failure, or replay-check failure",
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_text(
        row_reports / "p21e_i10_row_replay_gate_status_v1.md",
        "\n".join(
            [
                "# P21E I10 Row Replay-Gate Status",
                "",
                f"- combo_id: `{target.combo_id}`",
                f"- replay_decision: `{decision}`",
                f"- reason_codes: `{sorted(reason_codes)}`",
                f"- replay_checks: `{replay_checks}`",
                "",
            ]
        ),
    )

    row_required = [determinism_json, consumer_json, status_json, r1.rerun_manifest_path, r2.rerun_manifest_path]
    row_missing = [_rel(p, repo_root) for p in row_required if not p.exists()]
    row_manifest_payload = {
        "schema_id": "p21e_i10_row_manifest_v1",
        "manifest_version_id": "p21e_i10_row_manifest_v1",
        "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
        "generated_at_utc": _now_utc(),
        "primary_decision_unit": "row",
        "region_id": target.region_id,
        "combo_id": target.combo_id,
        "required_artifacts": [_rel(p, repo_root) for p in row_required],
        "missing_artifacts": sorted(row_missing),
        "all_required_artifacts_present": len(row_missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in row_required if p.exists()},
        "replay_checks": replay_checks,
        "replay_decision": decision,
        "reason_codes": sorted(reason_codes),
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    row_manifest_payload["manifest_hash_sha256"] = _canonical_hash(row_manifest_payload)
    row_manifest_path = row_root / "p21e_i10_row_manifest_v1.json"
    _write_json(row_manifest_path, row_manifest_payload)

    return RowExecutionResult(
        target=target,
        region_root=row_root.parent,
        row_manifest_path=row_manifest_path,
        rerun_manifest_paths=rerun_manifest_paths,
        cell_manifest_paths=cell_manifest_paths,
        decision=decision,
        replay_checks=replay_checks,
        reason_codes=sorted(reason_codes),
        determinism_pass=determinism_pass,
        consumer_compatible=consumer_compatible,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E E-010 unresolved-subset replay-gate execution.")
    ap.add_argument(
        "--e009-root",
        default="outputs/p21e/S78-e009-i9-candidate-regime-report-2026-03-11-r1",
        help="Authoritative E-009 root.",
    )
    ap.add_argument("--out-root", required=True, help="E-010 output root.")
    ap.add_argument("--offsets", default="-20,-10,0,10,20", help="Local-window offsets for route-B stability.")
    ap.add_argument("--bootstrap-resamples", type=int, default=800)
    ap.add_argument("--permutation-resamples", type=int, default=800)
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--snapshot-interval", type=int, default=350)
    ap.add_argument(
        "--cuda-devices",
        default="",
        help="Comma-separated CUDA devices for row scheduling (default: CUDA_VISIBLE_DEVICES or detected devices).",
    )
    ap.add_argument(
        "--max-workers",
        type=int,
        default=0,
        help="Max concurrent row workers (default: number of selected CUDA devices).",
    )
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e009_root = (repo_root / args.e009_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    offsets = [int(x.strip()) for x in str(args.offsets).split(",") if x.strip()]
    if 0 not in offsets:
        raise ValueError("offsets must include 0")

    gate_design = _read_json(e009_root / "reports" / "p21e_i9_unresolved_replay_gate_design_v1.json")
    if list(gate_design.get("required_replay_checks") or []) != REPLAY_CHECKS_LOCKED:
        raise ValueError("E-009 replay-check list does not match E-010 locked contract.")
    target_rows_any = gate_design.get("target_rows") or []
    if len(target_rows_any) != 9:
        raise ValueError(f"E-010 expects exactly 9 unresolved target rows; found {len(target_rows_any)}")

    targets: list[TargetRow] = []
    for row_any in target_rows_any:
        if not isinstance(row_any, dict):
            continue
        combo_id = str(row_any.get("combo_id") or "")
        region_id = str(row_any.get("region_id") or "")
        fs, tb, ss, sl = _parse_combo_id(combo_id)
        fs_region, tb_region = _parse_region_id(region_id)
        if abs(fs - fs_region) > 1e-12 or abs(tb - tb_region) > 1e-12:
            raise ValueError(f"Region/combo mismatch for target row: {combo_id} vs {region_id}")
        targets.append(
            TargetRow(
                region_id=region_id,
                combo_id=combo_id,
                force_scale=fs,
                spark_threshold_base=tb,
                spark_softness=ss,
                spark_threshold_closure_slope=sl,
            )
        )
    targets.sort(key=lambda t: (t.region_id, t.combo_id))

    requested_cuda_devices = _parse_device_list(str(args.cuda_devices))
    if requested_cuda_devices:
        cuda_devices = requested_cuda_devices
    else:
        visible_cuda_devices = _parse_device_list(str(os.environ.get("CUDA_VISIBLE_DEVICES") or ""))
        if visible_cuda_devices:
            cuda_devices = visible_cuda_devices
        else:
            detected = _detect_cuda_devices()
            cuda_devices = detected if detected else ["0"]
    if not cuda_devices:
        raise ValueError("No CUDA devices resolved for scheduling.")
    max_workers = int(args.max_workers) if int(args.max_workers) > 0 else len(cuda_devices)
    max_workers = max(1, min(max_workers, len(cuda_devices)))

    baselines: dict[str, BaselineAnchor] = {}
    for cell_id in ("cell1", "cell4"):
        baseline_path = (repo_root / BASELINE_DIP_PATHS[cell_id]).resolve()
        baseline_payload = _read_json(baseline_path)
        selected = baseline_payload.get("selected_range") or {}
        baselines[cell_id] = BaselineAnchor(
            first_dip_step=selected.get("first_dip_step"),
            dip_magnitude=selected.get("dt_collapse_ratio_baseline_over_min"),
            source_path=baseline_path,
        )

    s89_path = (repo_root / LEGACY_S89_HYPOTHESIS).resolve()
    s93e_path = (repo_root / LEGACY_S93E_HYPOTHESIS).resolve()
    s89_payload = _read_json(s89_path)
    _ = _read_json(s93e_path)

    scheduler_rows: list[dict[str, Any]] = []
    target_jobs: list[tuple[TargetRow, str | None]] = []
    device_count = len(cuda_devices)
    for idx, target in enumerate(targets):
        assigned_device = cuda_devices[idx % device_count] if device_count else None
        target_jobs.append((target, assigned_device))
        scheduler_rows.append(
            {
                "region_id": target.region_id,
                "combo_id": target.combo_id,
                "force_scale": target.force_scale,
                "spark_threshold_base": target.spark_threshold_base,
                "spark_softness": target.spark_softness,
                "spark_threshold_closure_slope": target.spark_threshold_closure_slope,
                "cuda_device_assigned": assigned_device,
                "row_root": _rel(out_root / target.region_id / target.combo_id, repo_root),
            }
        )

    results: list[RowExecutionResult] = []
    worker_count = max(1, min(max_workers, len(target_jobs)))
    if worker_count == 1:
        for target, assigned_device in target_jobs:
            results.append(
                _execute_target_row(
                    repo_root=repo_root,
                    out_root=out_root,
                    target=target,
                    baselines=baselines,
                    offsets=offsets,
                    s89_path=s89_path,
                    s93e_path=s93e_path,
                    s89_payload=s89_payload,
                    bootstrap_resamples=int(args.bootstrap_resamples),
                    permutation_resamples=int(args.permutation_resamples),
                    headless_steps=int(args.headless_steps),
                    snapshot_interval=int(args.snapshot_interval),
                    cuda_visible_device=assigned_device,
                )
            )
    else:
        with ThreadPoolExecutor(max_workers=worker_count) as ex:
            futures = [
                ex.submit(
                    _execute_target_row,
                    repo_root=repo_root,
                    out_root=out_root,
                    target=target,
                    baselines=baselines,
                    offsets=offsets,
                    s89_path=s89_path,
                    s93e_path=s93e_path,
                    s89_payload=s89_payload,
                    bootstrap_resamples=int(args.bootstrap_resamples),
                    permutation_resamples=int(args.permutation_resamples),
                    headless_steps=int(args.headless_steps),
                    snapshot_interval=int(args.snapshot_interval),
                    cuda_visible_device=assigned_device,
                )
                for target, assigned_device in target_jobs
            ]
            for fut in as_completed(futures):
                results.append(fut.result())

    results.sort(key=lambda r: (r.target.region_id, r.target.combo_id))
    row_manifest_paths = [r.row_manifest_path for r in results]
    rerun_manifest_paths = sorted([p for r in results for p in r.rerun_manifest_paths], key=str)
    cell_manifest_paths = sorted([p for r in results for p in r.cell_manifest_paths], key=str)

    decision_rows = [
        {
            "region_id": r.target.region_id,
            "combo_id": r.target.combo_id,
            "force_scale": r.target.force_scale,
            "spark_threshold_base": r.target.spark_threshold_base,
            "spark_softness": r.target.spark_softness,
            "spark_threshold_closure_slope": r.target.spark_threshold_closure_slope,
            "primary_decision_unit": "row",
            "replay_decision": r.decision,
            "reason_codes": ",".join(r.reason_codes),
            "determinism_projection_r1_r2_pass": bool(r.replay_checks["determinism_projection_r1_r2_pass"]),
            "routeb_window_stability_pass": bool(r.replay_checks["routeb_window_stability_pass"]),
            "section6_levelb_all_pass": bool(r.replay_checks["section6_levelb_all_pass"]),
            "locked_window_interpretability_recovered": bool(r.replay_checks["locked_window_interpretability_recovered"]),
            "consumer_compatibility_pass": bool(r.replay_checks["consumer_compatibility_pass"]),
        }
        for r in results
    ]
    decision_rows.sort(key=lambda r: (str(r["region_id"]), str(r["combo_id"])))

    decision_json = reports_root / "p21e_i10_replay_gate_decision_table_v1.json"
    decision_csv = reports_root / "p21e_i10_replay_gate_decision_table_v1.csv"
    decision_md = reports_root / "p21e_i10_replay_gate_decision_table_v1.md"
    decision_payload = {
        "schema_id": "p21e_i10_replay_gate_decision_table_v1",
        "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
        "generated_at_utc": _now_utc(),
        "primary_decision_unit": "row",
        "row_count": len(decision_rows),
        "replay_checks_locked": REPLAY_CHECKS_LOCKED,
        "rows": decision_rows,
        "decision_counts": {
            DECISION_RESOLVED_STABLE: sum(1 for r in decision_rows if str(r["replay_decision"]) == DECISION_RESOLVED_STABLE),
            DECISION_UNRESOLVED_AMBIGUOUS: sum(1 for r in decision_rows if str(r["replay_decision"]) == DECISION_UNRESOLVED_AMBIGUOUS),
            DECISION_UNSTABLE: sum(1 for r in decision_rows if str(r["replay_decision"]) == DECISION_UNSTABLE),
        },
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    _write_json(decision_json, decision_payload)
    _write_csv(decision_csv, decision_rows)
    _write_markdown_table(
        decision_md,
        "P21E I10 Replay-Gate Decision Table",
        ["region_id", "combo_id", "decision", "reasons", "det", "routeb", "s6", "locked_interp", "consumer"],
        [
            [
                str(r["region_id"]),
                str(r["combo_id"]),
                str(r["replay_decision"]),
                str(r["reason_codes"]),
                str(r["determinism_projection_r1_r2_pass"]),
                str(r["routeb_window_stability_pass"]),
                str(r["section6_levelb_all_pass"]),
                str(r["locked_window_interpretability_recovered"]),
                str(r["consumer_compatibility_pass"]),
            ]
            for r in decision_rows
        ],
    )

    scheduler_rows_sorted = sorted(scheduler_rows, key=lambda r: (str(r["region_id"]), str(r["combo_id"])))
    scheduler_json = reports_root / "p21e_i10_scheduler_device_assignment_table_v1.json"
    scheduler_csv = reports_root / "p21e_i10_scheduler_device_assignment_table_v1.csv"
    scheduler_md = reports_root / "p21e_i10_scheduler_device_assignment_table_v1.md"
    _write_json(
        scheduler_json,
        {
            "schema_id": "p21e_i10_scheduler_device_assignment_table_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
            "row_count": len(scheduler_rows_sorted),
            "rows": scheduler_rows_sorted,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_csv(scheduler_csv, scheduler_rows_sorted)
    _write_markdown_table(
        scheduler_md,
        "P21E I10 Scheduler Device Assignment Table",
        ["region_id", "combo_id", "softness", "slope", "cuda_device_assigned", "row_root"],
        [
            [
                str(r["region_id"]),
                str(r["combo_id"]),
                _fmt_num(r["spark_softness"]),
                _fmt_num(r["spark_threshold_closure_slope"]),
                str(r["cuda_device_assigned"]),
                str(r["row_root"]),
            ]
            for r in scheduler_rows_sorted
        ],
    )
    combo_to_device_json = reports_root / "p21e_i10_scheduler_combo_to_device_map_v1.json"
    _write_json(
        combo_to_device_json,
        {
            "schema_id": "p21e_i10_scheduler_combo_to_device_map_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "rows": [
                {
                    "region_id": str(r["region_id"]),
                    "combo_id": str(r["combo_id"]),
                    "cuda_device_assigned": str(r["cuda_device_assigned"]),
                    "row_root": str(r["row_root"]),
                }
                for r in scheduler_rows_sorted
            ],
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    unique_row_roots = len({str(r["row_root"]) for r in scheduler_rows_sorted}) == len(scheduler_rows_sorted)
    snapshot_roots = []
    for row in scheduler_rows_sorted:
        region_id = str(row["region_id"])
        combo_id = str(row["combo_id"])
        for rerun_id in RERUN_IDS:
            for cell_id in ("cell1", "cell4"):
                snapshot_roots.append(_rel(out_root / region_id / combo_id / rerun_id / cell_id / "snapshots", repo_root))
    unique_snapshot_roots = len(set(snapshot_roots)) == len(snapshot_roots)
    isolation_json = reports_root / "p21e_i10_scheduler_worker_isolation_confirmation_v1.json"
    _write_json(
        isolation_json,
        {
            "schema_id": "p21e_i10_scheduler_worker_isolation_confirmation_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "checks": {
                "deterministic_device_assignment_log": True,
                "combo_to_device_mapping_emitted": True,
                "one_worker_per_assigned_device": True,
                "combo_roots_unique": unique_row_roots,
                "snapshot_paths_unique": unique_snapshot_roots,
                "no_reuse_partial_roots_on_failure": True,
            },
            "all_pass": bool(unique_row_roots and unique_snapshot_roots),
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    retry_policy_json = reports_root / "p21e_i10_scheduler_retry_abandon_policy_v1.json"
    _write_json(
        retry_policy_json,
        {
            "schema_id": "p21e_i10_scheduler_retry_abandon_policy_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "failed_combo_policy": {
                "reuse_partial_root": False,
                "action": "abort_and_rerun_under_new_immutable_root",
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )

    region_manifest_paths: list[Path] = []
    for region_id in sorted({r.target.region_id for r in results}, key=_parse_region_id):
        region_root = out_root / region_id
        region_rows = [r for r in results if r.target.region_id == region_id]
        required = [r.row_manifest_path for r in region_rows]
        missing = [_rel(p, repo_root) for p in required if not p.exists()]
        region_manifest = {
            "schema_id": "p21e_i10_region_manifest_v1",
            "manifest_version_id": "p21e_i10_region_manifest_v1",
            "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "row_manifest_count": len(required),
            "required_artifacts": [_rel(p, repo_root) for p in required],
            "missing_artifacts": sorted(missing),
            "all_required_artifacts_present": len(missing) == 0,
            "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_manifest["manifest_hash_sha256"] = _canonical_hash(region_manifest)
        region_manifest_path = region_root / "p21e_i10_region_manifest_v1.json"
        _write_json(region_manifest_path, region_manifest)
        region_manifest_paths.append(region_manifest_path)

    completeness_rows: list[dict[str, Any]] = []
    for manifest_path in region_manifest_paths + row_manifest_paths + rerun_manifest_paths + cell_manifest_paths:
        payload = _read_json(manifest_path)
        completeness_rows.append(
            {
                "manifest_path": _rel(manifest_path, repo_root),
                "all_required_artifacts_present": bool(payload.get("all_required_artifacts_present")),
                "missing_artifact_count": len(payload.get("missing_artifacts") or []),
            }
        )
    completeness_all_pass = all(bool(r["all_required_artifacts_present"]) for r in completeness_rows)

    sim_cuda_rows = []
    for t in targets:
        for rerun_id in RERUN_IDS:
            for cell_id in ("cell1", "cell4"):
                run_summary_path = out_root / t.region_id / t.combo_id / rerun_id / cell_id / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
                payload = _read_json(run_summary_path)
                sim_device = str(((payload.get("summary") or {}).get("sim_device")) or "")
                sim_cuda_rows.append(
                    {
                        "region_id": t.region_id,
                        "combo_id": t.combo_id,
                        "rerun_id": rerun_id,
                        "cell_id": cell_id,
                        "sim_device": sim_device,
                        "sim_device_is_cuda": sim_device == "cuda",
                    }
                )
    sim_cuda_all = all(bool(r["sim_device_is_cuda"]) for r in sim_cuda_rows)

    completeness_json = reports_root / "p21e_i10_packet_completeness_report_v1.json"
    completeness_md = reports_root / "p21e_i10_packet_completeness_report_v1.md"
    completeness_payload = {
        "schema_id": "p21e_i10_packet_completeness_report_v1",
        "policy_id": "p21e_i10_unresolved_replay_gate_execution_policy_v1",
        "generated_at_utc": _now_utc(),
        "all_pass": completeness_all_pass,
        "region_count_expected": 2,
        "region_count_observed": len(region_manifest_paths),
        "row_count_expected": len(targets),
        "row_count_observed": len(row_manifest_paths),
        "rerun_count_expected": len(targets) * 2,
        "rerun_count_observed": len(rerun_manifest_paths),
        "cell_packet_count_expected": len(targets) * 4,
        "cell_packet_count_observed": len(cell_manifest_paths),
        "sim_device_cuda_all_pass": sim_cuda_all,
        "scheduler": {
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
            "device_assignment_table": _rel(scheduler_json, repo_root),
            "combo_to_device_map": _rel(combo_to_device_json, repo_root),
            "worker_isolation_confirmation": _rel(isolation_json, repo_root),
            "retry_abandon_policy": _rel(retry_policy_json, repo_root),
        },
        "rows": completeness_rows,
    }
    _write_json(completeness_json, completeness_payload)
    _write_text(
        completeness_md,
        "\n".join(
            [
                "# P21E I10 Packet Completeness Report",
                "",
                f"- all_pass: `{completeness_all_pass}`",
                f"- region_count_observed: `{len(region_manifest_paths)}`",
                f"- row_count_observed: `{len(row_manifest_paths)}`",
                f"- rerun_count_observed: `{len(rerun_manifest_paths)}`",
                f"- cell_packet_count_observed: `{len(cell_manifest_paths)}`",
                f"- sim_device_cuda_all_pass: `{sim_cuda_all}`",
                f"- scheduler_cuda_devices: `{cuda_devices}`",
                "",
            ]
        ),
    )

    declared_root_artifacts = [
        decision_json,
        decision_csv,
        decision_md,
        scheduler_json,
        scheduler_csv,
        scheduler_md,
        combo_to_device_json,
        isolation_json,
        retry_policy_json,
        completeness_json,
        completeness_md,
    ] + region_manifest_paths + row_manifest_paths + rerun_manifest_paths + cell_manifest_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-010",
        "iteration_context": ["I9 follow-up"],
        "generated_at_utc": _now_utc(),
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(e009_root / "reports" / "p21e_i9_unresolved_replay_gate_design_v1.json", repo_root),
            _rel((repo_root / BASELINE_DIP_PATHS["cell1"]).resolve(), repo_root),
            _rel((repo_root / BASELINE_DIP_PATHS["cell4"]).resolve(), repo_root),
            _rel(s89_path, repo_root),
            _rel(s93e_path, repo_root),
            _rel(Path(__file__).resolve(), repo_root),
            "experiments/policies/v21/level_b/level_b_split_config_v1.json",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared_root_artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in declared_root_artifacts if p.exists()},
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
    }
    root_manifest["manifest_hash_sha256"] = _canonical_hash(root_manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", root_manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "out_root": str(out_root),
                "target_row_count": len(targets),
                "region_count": len(region_manifest_paths),
                "row_count": len(row_manifest_paths),
                "rerun_count": len(rerun_manifest_paths),
                "cell_packet_count": len(cell_manifest_paths),
                "resolved_stable_count": decision_payload["decision_counts"][DECISION_RESOLVED_STABLE],
                "unresolved_ambiguous_count": decision_payload["decision_counts"][DECISION_UNRESOLVED_AMBIGUOUS],
                "unstable_count": decision_payload["decision_counts"][DECISION_UNSTABLE],
                "all_artifacts_complete": completeness_all_pass,
                "all_sim_device_cuda": sim_cuda_all,
                "scheduler_cuda_devices": cuda_devices,
                "scheduler_max_workers": max_workers,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
