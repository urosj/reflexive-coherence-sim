#!/usr/bin/env python3
"""Run P21E E-008 I8 Stage-C Sweep-3 targeted softness/slope grid.

Execution shape (locked):
- 1 experiment root
- 2 region roots (`fs0p00-tb0p50`, `fs0p10-tb0p50`)
- 24 combo roots (2 regions x 4 softness x 3 slope)
- 48 cell packet roots (24 combos x 2 cells)
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import hashlib
import json
import os
import re
import subprocess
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
REGION_ID_RE = re.compile(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)$")

AXIS_NO_VISIBLE = "no_visible_effect"
AXIS_WEAK = "weak_effect"
AXIS_CLEAR = "clear_effect"
AXIS_MIXED = "mixed_effect"

INTERPRET_ADMISSIBLE = "admissible"
INTERPRET_AMBIGUOUS = "ambiguous"
INTERPRET_UNSTABLE = "unstable"

BOUNDARY_RESOLVED_STABLE = "resolved-stable"
BOUNDARY_UNRESOLVED_AMBIGUOUS = "unresolved-ambiguous"
BOUNDARY_UNSTABLE_POCKET = "unstable-pocket"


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


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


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


def _fmt_num(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    return f"{float(value):.12g}"


def _tok_2dp(value: float) -> str:
    return f"{float(value):.2f}".replace(".", "p")


def _all_true(mapping: dict[str, Any]) -> bool:
    return all(bool(v) for v in mapping.values()) if mapping else False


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


def _write_markdown_table(path: Path, title: str, headers: list[str], rows: list[list[str]]) -> None:
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    _write_text(path, "\n".join(lines))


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


def _parse_region_id(region_id: str) -> tuple[float, float]:
    m = REGION_ID_RE.match(region_id)
    if m is None:
        raise ValueError(f"Invalid region_id format: {region_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    return fs, tb


def _parse_float_list(raw: str) -> list[float]:
    values = []
    for token in raw.split(","):
        token = token.strip()
        if not token:
            continue
        values.append(float(token))
    if not values:
        raise ValueError("Expected at least one float value")
    return values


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
        raise FileNotFoundError(f"Hook stream path from run log does not exist: {resolved}")
    return resolved


def _run_summary_markdown(payload: dict[str, Any]) -> str:
    s = payload.get("summary") or {}
    return "\n".join(
        [
            "# v21 Run Summary with Spark Provenance",
            "",
            f"- row_id: `{payload.get('row_id')}`",
            f"- hook_stream: `{payload.get('hook_stream')}`",
            f"- sim_device: `{s.get('sim_device')}`",
            f"- spark_proxy_direct_force_scale: `{_fmt_num(s.get('spark_proxy_direct_force_scale'))}`",
            f"- spark_threshold_base: `{_fmt_num(s.get('spark_threshold_base'))}`",
            f"- spark_softness: `{_fmt_num(s.get('spark_softness'))}`",
            f"- spark_threshold_closure_slope: `{_fmt_num(s.get('spark_threshold_closure_slope'))}`",
            "",
        ]
    )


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
        "spark_threshold_closure_slope": run_summary_record.get("spark_threshold_closure_slope", applied.get("spark_threshold_closure_slope")),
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
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
    }


@dataclass
class I6Anchor:
    region_id: str
    cell_id: str
    first_dip_step: int | None
    dip_magnitude: float | None
    matrix_row_path: Path
    source_row_id: str


@dataclass
class CellPacket:
    region_id: str
    combo_id: str
    cell_id: str
    row_id: str
    packet_root: Path
    run_log_path: Path
    hook_stream_path: Path
    run_summary_path: Path
    run_summary_md_path: Path
    stagec_summary_path: Path
    matrix_row_path: Path
    section5_path: Path
    section6_path: Path | None
    dt_summary_paths: dict[str, Path]
    context_path: Path | None
    run_summary_payload: dict[str, Any]
    stagec_payload: dict[str, Any]
    matrix_payload: dict[str, Any]
    axis_effect_label: str
    axis_effect_details: dict[str, Any]


@dataclass
class ComboArtifacts:
    region_id: str
    combo_id: str
    combo_root: Path
    softness: float
    slope: float
    cell_packets: dict[str, CellPacket]
    routeb_eval_path: Path
    routeb_stability_path: Path
    confidence_path: Path
    meta_path: Path
    combo_summary_path: Path
    combo_matrix_row_path: Path
    combo_manifest_path: Path
    aggregate_axis_effect_label: str
    interpretation_status: str


@dataclass
class ComboExecutionResult:
    combo_artifacts: ComboArtifacts
    region_row: dict[str, Any]
    cell_manifest_paths: list[Path]


def _load_i6_anchor(
    *,
    repo_root: Path,
    e006_root: Path,
    region_id: str,
    cell_id: str,
) -> I6Anchor:
    matrix_path = (e006_root / region_id / "r1" / cell_id / "reports" / "matrix_row.json").resolve()
    payload = _read_json(matrix_path)
    dt = payload.get("dt") or {}
    return I6Anchor(
        region_id=region_id,
        cell_id=cell_id,
        first_dip_step=dt.get("first_dip_step"),
        dip_magnitude=dt.get("dip_magnitude"),
        matrix_row_path=matrix_path,
        source_row_id=f"{cell_id}-{region_id}-r1",
    )


def _build_stagec_and_matrix(
    *,
    row_id: str,
    region_id: str,
    combo_id: str,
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
    anchor: I6Anchor,
) -> tuple[dict[str, Any], dict[str, Any]]:
    dip = dict(dip_summary.get("selected_range") or {})
    control = dict(control_summary.get("selected_range") or {})
    shift = dict(shift_summary.get("selected_range") or {})

    first_dip_step = dip.get("first_dip_step")
    dip_magnitude = dip.get("dt_collapse_ratio_baseline_over_min")
    dip_step_delta = None if first_dip_step is None or anchor.first_dip_step is None else int(first_dip_step) - int(anchor.first_dip_step)
    dip_mag_delta = None if dip_magnitude is None or anchor.dip_magnitude is None else float(dip_magnitude) - float(anchor.dip_magnitude)
    dip_mag_ratio = None
    if dip_magnitude is not None and anchor.dip_magnitude not in (None, 0):
        dip_mag_ratio = float(dip_magnitude) / float(anchor.dip_magnitude)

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

    stage_checks = {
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
        "section6_all_pass": None,
        "semantic_health_preserved": None,
    }

    dt_secondary = {
        "first_dip_step": first_dip_step,
        "dip_step_delta_vs_i6_anchor": dip_step_delta,
        "dip_magnitude": dip_magnitude,
        "dip_magnitude_delta_vs_i6_anchor": dip_mag_delta,
        "dip_magnitude_ratio_vs_i6_anchor": dip_mag_ratio,
        "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
        "missing_in_locked_window": missing_in_locked_window,
        "adaptive_window_semantics_used": False,
    }

    stagec_payload = {
        "schema_id": "p21e_stagec_row_summary_v1",
        "policy_id": "p21e_i8_stagec_row_summary_policy_v1",
        "row_id": row_id,
        "region_id": region_id,
        "combo_id": combo_id,
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
        "i6_anchor_reference": {
            "source_experiment_id": "E-006",
            "source_row_id": anchor.source_row_id,
            "source_path": str(anchor.matrix_row_path.resolve()),
            "anchor_first_dip_step": anchor.first_dip_step,
            "anchor_dip_magnitude": anchor.dip_magnitude,
            "anchor_dip_metric_id": "dt_collapse_ratio_baseline_over_min",
        },
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_softness": spark_softness,
            "spark_threshold_closure_slope": spark_threshold_closure_slope,
        },
        "windows": {"dip": dip, "control": control, "shift": shift},
        "dt_secondary_screening": dt_secondary,
        "stagec_checks": stage_checks,
        "stagec_interpretation_guard": {
            "locked_window_validity_preserved": windows_informative,
            "semantic_health_preserved": None,
            "status": None,
            "rule_text": (
                "Separation is informative only when locked-window validity and semantic health are preserved; "
                "increased separation alone is insufficient."
            ),
        },
        "axis_effect_witness": {
            "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
            "classification": None,
            "allowed_labels": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
        },
    }

    summary = run_summary_payload.get("summary") or {}
    matrix_payload = {
        "schema_id": "p21e_i8_matrix_row_v1",
        "policy_id": "p21e_i8_matrix_row_policy_v1",
        "row_id": row_id,
        "region_id": region_id,
        "combo_id": combo_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_softness": spark_softness,
            "spark_threshold_closure_slope": spark_threshold_closure_slope,
        },
        "dt": {
            "i6_anchor_first_dip_step": anchor.first_dip_step,
            "i6_anchor_dip_magnitude": anchor.dip_magnitude,
            "first_dip_step": first_dip_step,
            "dip_first_step": first_dip_step,
            "dip_step_delta_vs_i6_anchor": dip_step_delta,
            "dip_magnitude": dip_magnitude,
            "dip_ratio": dip_magnitude,
            "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
            "dip_magnitude_delta_vs_i6_anchor": dip_mag_delta,
            "dip_magnitude_ratio_vs_i6_anchor": dip_mag_ratio,
            "missing_in_locked_window": missing_in_locked_window,
            "control_ratio": control.get("dt_collapse_ratio_baseline_over_min"),
            "shift_ratio": shift.get("dt_collapse_ratio_baseline_over_min"),
        },
        "spark": {
            "spark_proxy_active_step_fraction": summary.get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": summary.get("spark_proxy_interface_concentration_mean"),
            "identity_proxy_band_ratio_mean": summary.get("identity_proxy_band_ratio_mean"),
        },
        "stagec_checks": stage_checks,
        "interpretation_guard": {
            "locked_window_validity_preserved": windows_informative,
            "semantic_health_preserved": None,
            "status": None,
        },
        "axis_effect": {
            "classification": None,
            "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
            "allowed_labels": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
        },
        "triage_support": {
            "labels_not_assigned_in_e007": True,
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
    return stagec_payload, matrix_payload


def _classify_axis_effect(*, matrix_payload: dict[str, Any], stagec_checks: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    dt = matrix_payload.get("dt") or {}
    dip_step_delta = dt.get("dip_step_delta_vs_i6_anchor")
    dip_mag_delta = dt.get("dip_magnitude_delta_vs_i6_anchor")
    dip_mag_anchor = dt.get("i6_anchor_dip_magnitude")
    dip_missing = bool(dt.get("missing_in_locked_window"))
    semantic_ok = bool(stagec_checks.get("semantic_health_preserved"))
    windows_ok = bool(stagec_checks.get("windows_informative"))

    if dip_missing or (not semantic_ok):
        label = AXIS_MIXED
    else:
        step_abs = abs(float(dip_step_delta)) if dip_step_delta is not None else 0.0
        mag_abs = abs(float(dip_mag_delta)) if dip_mag_delta is not None else 0.0
        mag_rel = 0.0
        if dip_mag_anchor not in (None, 0):
            mag_rel = mag_abs / abs(float(dip_mag_anchor))

        if (step_abs >= 2.0) or (mag_rel >= 0.10):
            label = AXIS_CLEAR
        elif (step_abs >= 1.0) or (mag_rel >= 0.03):
            label = AXIS_WEAK
        else:
            label = AXIS_NO_VISIBLE

    details = {
        "dip_step_delta_vs_i6_anchor": dip_step_delta,
        "dip_magnitude_delta_vs_i6_anchor": dip_mag_delta,
        "dip_magnitude_anchor_abs": dip_mag_anchor,
        "windows_informative": windows_ok,
        "semantic_health_preserved": semantic_ok,
        "classification_thresholds": {
            "clear_step_abs_min": 2.0,
            "clear_magnitude_rel_min": 0.10,
            "weak_step_abs_min": 1.0,
            "weak_magnitude_rel_min": 0.03,
        },
    }
    return label, details


def _aggregate_axis_effect(cell1_label: str, cell4_label: str) -> str:
    if cell1_label == cell4_label:
        return cell1_label
    if AXIS_MIXED in (cell1_label, cell4_label):
        return AXIS_MIXED
    if AXIS_CLEAR in (cell1_label, cell4_label) and AXIS_WEAK in (cell1_label, cell4_label):
        return AXIS_CLEAR
    return AXIS_MIXED


def _interpretation_status_for_combo(cell_packets: dict[str, CellPacket]) -> str:
    all_semantic = all(bool((pkt.stagec_payload.get("stagec_checks") or {}).get("semantic_health_preserved")) for pkt in cell_packets.values())
    all_windows = all(bool((pkt.stagec_payload.get("stagec_checks") or {}).get("windows_informative")) for pkt in cell_packets.values())
    if (not all_semantic):
        return INTERPRET_UNSTABLE
    if all_windows:
        return INTERPRET_ADMISSIBLE
    return INTERPRET_AMBIGUOUS


def _build_context_report(
    *,
    cell_id: str,
    context_by_cell: dict[str, dict[str, Any]],
    context_summary: dict[str, Any],
    context_inputs: dict[str, Any],
    out_path: Path,
    repo_root: Path,
) -> dict[str, Any]:
    cell_row = context_by_cell.get(cell_id) or {}
    payload = {
        "schema_id": "p21e_i8_dt_context_cell_report_v1",
        "policy_id": "p21e_i8_stagec_packet_policy_v1",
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


def _build_cell_packet(
    *,
    repo_root: Path,
    region_id: str,
    combo_id: str,
    cell_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    spark_threshold_closure_slope: float,
    out_root: Path,
    anchor: I6Anchor,
    headless_steps: int,
    snapshot_interval: int,
    cuda_visible_device: str | None,
) -> CellPacket:
    packet_root = out_root / region_id / combo_id / cell_id
    packet_root.mkdir(parents=True, exist_ok=True)
    row_id = f"{cell_id}-{combo_id}"
    run_log_path = packet_root / "run.log"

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
    stagec_payload, matrix_payload = _build_stagec_and_matrix(
        row_id=row_id,
        region_id=region_id,
        combo_id=combo_id,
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
        anchor=anchor,
    )
    stagec_summary_path = packet_root / "reports" / "stageC_summary.json"
    matrix_row_path = packet_root / "reports" / "matrix_row.json"
    _write_json(stagec_summary_path, stagec_payload)
    _write_json(matrix_row_path, matrix_payload)

    return CellPacket(
        region_id=region_id,
        combo_id=combo_id,
        cell_id=cell_id,
        row_id=row_id,
        packet_root=packet_root,
        run_log_path=run_log_path,
        hook_stream_path=hook_stream_path,
        run_summary_path=run_summary_path,
        run_summary_md_path=run_summary_md_path,
        stagec_summary_path=stagec_summary_path,
        matrix_row_path=matrix_row_path,
        section5_path=section5_path,
        section6_path=None,
        dt_summary_paths=dt_summary_paths,
        context_path=None,
        run_summary_payload=run_summary_payload,
        stagec_payload=stagec_payload,
        matrix_payload=matrix_payload,
        axis_effect_label=AXIS_MIXED,
        axis_effect_details={},
    )


def _run_combo_consumers(
    *,
    repo_root: Path,
    combo_root: Path,
    region_id: str,
    combo_id: str,
    offsets: list[int],
    cell_packets: dict[str, CellPacket],
    s89_path: Path,
    s93e_path: Path,
    s89_payload: dict[str, Any],
    bootstrap_resamples: int,
    permutation_resamples: int,
) -> tuple[Path, Path, Path, Path]:
    window_summary_paths: list[Path] = []
    for cell_id in ("cell1", "cell4"):
        hook_stream_path = cell_packets[cell_id].hook_stream_path
        for family in ("dip", "control", "shift"):
            base_s0, base_s1 = CELL_WINDOWS[cell_id][family]
            for offset in offsets:
                s0 = base_s0 + offset
                s1 = base_s1 + offset
                out_dir = (
                    combo_root
                    / "window_summaries"
                    / f"v21-gic-dt-collapse-r6-{cell_id}-{family}-{s0}-{s1}-e007-{region_id}-{combo_id}"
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

    routeb_eval_root = combo_root / "routeb_evaluability"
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
            "p21e_i8_stagec_packet_policy_v1",
            "--out-dir",
            _rel(routeb_eval_root, repo_root),
        ],
        cwd=repo_root,
    )
    routeb_eval_path = routeb_eval_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json"

    routeb_stability_root = combo_root / "routeb_window_stability"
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
            "p21e_i8_stagec_packet_policy_v1",
            "--out-dir",
            _rel(routeb_stability_root, repo_root),
        ]
    )
    _run(cmd, cwd=repo_root)
    routeb_stability_path = routeb_stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json"

    confidence_root = combo_root / "dt_confidence"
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

    meta_root = combo_root / "dt_meta"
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

    routeb_payload = _read_json(routeb_eval_path)
    for cell_id in ("cell1", "cell4"):
        pkt = cell_packets[cell_id]
        cell_reports = pkt.packet_root / "reports"
        context_path = cell_reports / "p21e_i8_dt_context_cell_report_v1.json"
        _build_context_report(
            cell_id=cell_id,
            context_by_cell=context_by_cell,
            context_summary=context_summary,
            context_inputs=context_inputs,
            out_path=context_path,
            repo_root=repo_root,
        )
        pkt.context_path = context_path

        section6_root = pkt.packet_root / "section6_levelb"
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
                _rel(pkt.section5_path, repo_root),
                "--levelb-config",
                "experiments/policies/v21/level_b/level_b_split_config_v1.json",
                "--out-dir",
                _rel(section6_root, repo_root),
            ],
            cwd=repo_root,
        )
        section6_path = section6_root / "reports" / "v21_section6_levelb_split_report_v1.json"
        pkt.section6_path = section6_path
        section6_payload = _read_json(section6_path)

        section6_all_pass = bool((section6_payload.get("section11_checks") or {}).get("all_pass"))
        stage_checks = pkt.stagec_payload.get("stagec_checks") or {}
        stage_checks["section6_all_pass"] = section6_all_pass
        stage_checks["semantic_health_preserved"] = bool(
            stage_checks.get("levela_all_pass")
            and section6_all_pass
            and str((pkt.run_summary_payload.get("summary") or {}).get("sim_device") or "") == "cuda"
        )
        pkt.stagec_payload["stagec_checks"] = stage_checks

        guard = pkt.stagec_payload.get("stagec_interpretation_guard") or {}
        guard["semantic_health_preserved"] = bool(stage_checks.get("semantic_health_preserved"))
        if bool(stage_checks.get("semantic_health_preserved")):
            guard["status"] = INTERPRET_ADMISSIBLE if bool(stage_checks.get("windows_informative")) else INTERPRET_AMBIGUOUS
        else:
            guard["status"] = INTERPRET_UNSTABLE
        pkt.stagec_payload["stagec_interpretation_guard"] = guard

        routeb_findings = routeb_payload.get("key_findings") or {}
        routeb_compact = {
            "routeb_informative": routeb_findings.get(f"{cell_id}_routeb_informative"),
            "dip_window_hit": routeb_findings.get(f"{cell_id}_dip_window_hit"),
            "control_non_dip": routeb_findings.get(f"{cell_id}_control_non_dip"),
            "shift_non_dip": routeb_findings.get(f"{cell_id}_shift_non_dip"),
            "timeshift_falsification_pass": routeb_findings.get("timeshift_falsification_pass"),
        }
        pkt.stagec_payload["routeb_evaluability_compact"] = routeb_compact
        pkt.stagec_payload["section6_levelb_compact"] = {
            "section11_all_pass": section6_all_pass,
            "levelb_verdict": section6_payload.get("levelb_verdict"),
            "criteria_evaluation": section6_payload.get("criteria_evaluation"),
        }

        pkt.matrix_payload["stagec_checks"] = stage_checks
        pkt.matrix_payload["interpretation_guard"] = {
            "locked_window_validity_preserved": bool(stage_checks.get("windows_informative")),
            "semantic_health_preserved": bool(stage_checks.get("semantic_health_preserved")),
            "status": guard.get("status"),
        }

        axis_label, axis_details = _classify_axis_effect(matrix_payload=pkt.matrix_payload, stagec_checks=stage_checks)
        pkt.axis_effect_label = axis_label
        pkt.axis_effect_details = axis_details
        pkt.stagec_payload["axis_effect_witness"] = {
            "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
            "classification": axis_label,
            "details": axis_details,
            "allowed_labels": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
        }
        pkt.matrix_payload["axis_effect"] = {
            "classification": axis_label,
            "details": axis_details,
            "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
            "allowed_labels": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
        }

        _write_json(pkt.stagec_summary_path, pkt.stagec_payload)
        _write_json(pkt.matrix_row_path, pkt.matrix_payload)

    return routeb_eval_path, routeb_stability_path, confidence_path, meta_path


def _build_cell_packet_manifest(
    *,
    repo_root: Path,
    packet: CellPacket,
) -> Path:
    required = [
        packet.hook_stream_path,
        packet.dt_summary_paths["dip"],
        packet.dt_summary_paths["control"],
        packet.dt_summary_paths["shift"],
        packet.run_summary_path,
        packet.run_summary_md_path,
        packet.section5_path,
        Path(packet.section6_path),
        packet.stagec_summary_path,
        packet.matrix_row_path,
    ]
    missing = [_rel(Path(p), repo_root) for p in required if not Path(p).exists()]
    manifest = {
        "schema_id": "p21e_i8_cell_packet_manifest_v1",
        "manifest_version_id": "p21e_i8_cell_packet_manifest_v1",
        "policy_id": "p21e_i8_stagec_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_id": packet.region_id,
        "combo_id": packet.combo_id,
        "cell_id": packet.cell_id,
        "row_id": packet.row_id,
        "required_artifacts": [_rel(Path(p), repo_root) for p in required],
        "optional_artifacts": (
            [_rel(packet.context_path, repo_root)] if packet.context_path is not None and packet.context_path.exists() else []
        ),
        "missing_artifacts": sorted(missing),
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(Path(p), repo_root): _sha256_path(Path(p)) for p in required if Path(p).exists()},
        "axis_effect_label": packet.axis_effect_label,
        "interpretation_status": ((packet.stagec_payload.get("stagec_interpretation_guard") or {}).get("status")),
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
    manifest_path = packet.packet_root / "p21e_i8_cell_packet_manifest_v1.json"
    _write_json(manifest_path, manifest)
    return manifest_path


def _build_combo_summary_and_matrix(
    *,
    repo_root: Path,
    region_id: str,
    combo_id: str,
    force_scale: float,
    threshold_base: float,
    softness: float,
    slope: float,
    combo_root: Path,
    cell_packets: dict[str, CellPacket],
) -> tuple[Path, Path, str, str]:
    c1 = cell_packets["cell1"]
    c4 = cell_packets["cell4"]
    c1_dt = c1.matrix_payload.get("dt") or {}
    c4_dt = c4.matrix_payload.get("dt") or {}
    c1_sp = c1.matrix_payload.get("spark") or {}
    c4_sp = c4.matrix_payload.get("spark") or {}

    aggregate_axis_label = _aggregate_axis_effect(c1.axis_effect_label, c4.axis_effect_label)
    interpretation_status = _interpretation_status_for_combo(cell_packets)
    locked_window_all = bool((c1.stagec_payload.get("stagec_checks") or {}).get("windows_informative")) and bool(
        (c4.stagec_payload.get("stagec_checks") or {}).get("windows_informative")
    )
    semantic_all = bool((c1.stagec_payload.get("stagec_checks") or {}).get("semantic_health_preserved")) and bool(
        (c4.stagec_payload.get("stagec_checks") or {}).get("semantic_health_preserved")
    )

    combo_summary = {
        "schema_id": "p21e_i8_stagec_combo_summary_v1",
        "policy_id": "p21e_i8_stagec_combo_summary_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_id": region_id,
        "combo_id": combo_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_softness": softness,
            "spark_threshold_closure_slope": slope,
        },
        "cell_axis_effect": {
            "cell1": {"label": c1.axis_effect_label, "details": c1.axis_effect_details},
            "cell4": {"label": c4.axis_effect_label, "details": c4.axis_effect_details},
        },
        "aggregate_axis_effect_label": aggregate_axis_label,
        "interpretation_guard": {
            "locked_window_validity_preserved_all_cells": locked_window_all,
            "semantic_health_preserved_all_cells": semantic_all,
            "status": interpretation_status,
            "rule_text": (
                "Stage-C separation is informative only when locked-window validity and semantic health are preserved; "
                "rows with weakened/displaced locked-window interpretability remain ambiguity candidates."
            ),
        },
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    combo_summary_path = combo_root / "reports" / "stageC_combo_summary.json"
    _write_json(combo_summary_path, combo_summary)

    combo_matrix = {
        "schema_id": "p21e_i8_combo_matrix_row_v1",
        "policy_id": "p21e_i8_matrix_row_policy_v1",
        "row_id": f"{region_id}-{combo_id}",
        "region_id": region_id,
        "combo_id": combo_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_softness": softness,
            "spark_threshold_closure_slope": slope,
        },
        "cell1": {
            "dt": c1_dt,
            "spark": c1_sp,
            "axis_effect_label": c1.axis_effect_label,
            "interpretation_status": (c1.stagec_payload.get("stagec_interpretation_guard") or {}).get("status"),
        },
        "cell4": {
            "dt": c4_dt,
            "spark": c4_sp,
            "axis_effect_label": c4.axis_effect_label,
            "interpretation_status": (c4.stagec_payload.get("stagec_interpretation_guard") or {}).get("status"),
        },
        "cross_cell": {
            "dip_step_gap_cell1_minus_cell4": (
                None
                if c1_dt.get("first_dip_step") is None or c4_dt.get("first_dip_step") is None
                else int(c1_dt.get("first_dip_step")) - int(c4_dt.get("first_dip_step"))
            ),
            "dip_magnitude_gap_cell1_minus_cell4": (
                None
                if c1_dt.get("dip_magnitude") is None or c4_dt.get("dip_magnitude") is None
                else float(c1_dt.get("dip_magnitude")) - float(c4_dt.get("dip_magnitude"))
            ),
        },
        "aggregate_axis_effect_label": aggregate_axis_label,
        "interpretation_status": interpretation_status,
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    combo_matrix_row_path = combo_root / "reports" / "matrix_row.json"
    _write_json(combo_matrix_row_path, combo_matrix)

    return combo_summary_path, combo_matrix_row_path, aggregate_axis_label, interpretation_status


def _build_combo_manifest(
    *,
    repo_root: Path,
    region_id: str,
    combo_id: str,
    combo_root: Path,
    routeb_eval_path: Path,
    routeb_stability_path: Path,
    confidence_path: Path,
    meta_path: Path,
    combo_summary_path: Path,
    combo_matrix_row_path: Path,
    cell_manifest_paths: dict[str, Path],
    aggregate_axis_effect_label: str,
    interpretation_status: str,
) -> Path:
    required = [
        routeb_eval_path,
        routeb_stability_path,
        confidence_path,
        meta_path,
        combo_summary_path,
        combo_matrix_row_path,
        cell_manifest_paths["cell1"],
        cell_manifest_paths["cell4"],
    ]
    missing = [_rel(p, repo_root) for p in required if not p.exists()]
    manifest = {
        "schema_id": "p21e_i8_combo_manifest_v1",
        "manifest_version_id": "p21e_i8_combo_manifest_v1",
        "policy_id": "p21e_i8_stagec_combo_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_id": region_id,
        "combo_id": combo_id,
        "required_artifacts": [_rel(p, repo_root) for p in required],
        "missing_artifacts": sorted(missing),
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
        "aggregate_axis_effect_label": aggregate_axis_effect_label,
        "interpretation_status": interpretation_status,
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    manifest["manifest_hash_sha256"] = _canonical_hash(manifest)
    manifest_path = combo_root / "p21e_i8_combo_manifest_v1.json"
    _write_json(manifest_path, manifest)
    return manifest_path


def _summarize_region_rows(region_rows: list[dict[str, Any]]) -> dict[str, Any]:
    label_counts: dict[str, int] = {}
    status_counts: dict[str, int] = {}
    for row in region_rows:
        label = str(row.get("aggregate_axis_effect_label") or "")
        status = str(row.get("interpretation_status") or "")
        label_counts[label] = int(label_counts.get(label, 0)) + 1
        status_counts[status] = int(status_counts.get(status, 0)) + 1
    return {
        "aggregate_axis_effect_counts": label_counts,
        "interpretation_status_counts": status_counts,
    }


def _boundary_label_for_status(status: str) -> str:
    if status == INTERPRET_UNSTABLE:
        return BOUNDARY_UNSTABLE_POCKET
    if status == INTERPRET_AMBIGUOUS:
        return BOUNDARY_UNRESOLVED_AMBIGUOUS
    return BOUNDARY_RESOLVED_STABLE


def _region_boundary_resolution(rows: list[dict[str, Any]]) -> tuple[str, dict[str, int]]:
    counts = {
        BOUNDARY_RESOLVED_STABLE: 0,
        BOUNDARY_UNRESOLVED_AMBIGUOUS: 0,
        BOUNDARY_UNSTABLE_POCKET: 0,
    }
    for row in rows:
        label = _boundary_label_for_status(str(row.get("interpretation_status") or ""))
        counts[label] = int(counts.get(label, 0)) + 1
    if counts[BOUNDARY_UNSTABLE_POCKET] >= 2:
        return BOUNDARY_UNSTABLE_POCKET, counts
    if counts[BOUNDARY_UNRESOLVED_AMBIGUOUS] >= 1:
        return BOUNDARY_UNRESOLVED_AMBIGUOUS, counts
    return BOUNDARY_RESOLVED_STABLE, counts


def _execute_combo(
    *,
    repo_root: Path,
    out_root: Path,
    region_id: str,
    force_scale: float,
    threshold_base: float,
    softness: float,
    slope: float,
    anchors: dict[str, I6Anchor],
    offsets: list[int],
    s89_path: Path,
    s93e_path: Path,
    s89_payload: dict[str, Any],
    bootstrap_resamples: int,
    permutation_resamples: int,
    headless_steps: int,
    snapshot_interval: int,
    cuda_visible_device: str | None,
    combo_id: str | None = None,
) -> ComboExecutionResult:
    if combo_id is None:
        ss_tok = _tok_2dp(softness)
        sl_tok = _tok_2dp(slope)
        fs_tok = _tok_2dp(force_scale)
        tb_tok = _tok_2dp(threshold_base)
        combo_id = f"fs{fs_tok}-tb{tb_tok}-ss{ss_tok}-sl{sl_tok}"
    combo_root = out_root / region_id / combo_id
    combo_root.mkdir(parents=True, exist_ok=True)

    cell_packets: dict[str, CellPacket] = {}
    for cell_id in ("cell1", "cell4"):
        pkt = _build_cell_packet(
            repo_root=repo_root,
            region_id=region_id,
            combo_id=combo_id,
            cell_id=cell_id,
            force_scale=force_scale,
            threshold_base=threshold_base,
            spark_softness=float(softness),
            spark_threshold_closure_slope=float(slope),
            out_root=out_root,
            anchor=anchors[cell_id],
            headless_steps=int(headless_steps),
            snapshot_interval=int(snapshot_interval),
            cuda_visible_device=cuda_visible_device,
        )
        cell_packets[cell_id] = pkt

    routeb_eval_path, routeb_stability_path, confidence_path, meta_path = _run_combo_consumers(
        repo_root=repo_root,
        combo_root=combo_root,
        region_id=region_id,
        combo_id=combo_id,
        offsets=offsets,
        cell_packets=cell_packets,
        s89_path=s89_path,
        s93e_path=s93e_path,
        s89_payload=s89_payload,
        bootstrap_resamples=int(bootstrap_resamples),
        permutation_resamples=int(permutation_resamples),
    )

    cell_manifest_map: dict[str, Path] = {}
    for cell_id in ("cell1", "cell4"):
        manifest_path = _build_cell_packet_manifest(repo_root=repo_root, packet=cell_packets[cell_id])
        cell_manifest_map[cell_id] = manifest_path

    combo_summary_path, combo_matrix_row_path, aggregate_axis_effect_label, interpretation_status = _build_combo_summary_and_matrix(
        repo_root=repo_root,
        region_id=region_id,
        combo_id=combo_id,
        force_scale=force_scale,
        threshold_base=threshold_base,
        softness=float(softness),
        slope=float(slope),
        combo_root=combo_root,
        cell_packets=cell_packets,
    )
    combo_manifest_path = _build_combo_manifest(
        repo_root=repo_root,
        region_id=region_id,
        combo_id=combo_id,
        combo_root=combo_root,
        routeb_eval_path=routeb_eval_path,
        routeb_stability_path=routeb_stability_path,
        confidence_path=confidence_path,
        meta_path=meta_path,
        combo_summary_path=combo_summary_path,
        combo_matrix_row_path=combo_matrix_row_path,
        cell_manifest_paths=cell_manifest_map,
        aggregate_axis_effect_label=aggregate_axis_effect_label,
        interpretation_status=interpretation_status,
    )

    c1_dt = cell_packets["cell1"].matrix_payload.get("dt") or {}
    c4_dt = cell_packets["cell4"].matrix_payload.get("dt") or {}
    region_row = {
        "region_id": region_id,
        "combo_id": combo_id,
        "force_scale": force_scale,
        "spark_threshold_base": threshold_base,
        "spark_softness": float(softness),
        "spark_threshold_closure_slope": float(slope),
        "cell1_first_dip_step": c1_dt.get("first_dip_step"),
        "cell1_dip_step_delta_vs_i6_anchor": c1_dt.get("dip_step_delta_vs_i6_anchor"),
        "cell1_dip_magnitude": c1_dt.get("dip_magnitude"),
        "cell1_dip_magnitude_delta_vs_i6_anchor": c1_dt.get("dip_magnitude_delta_vs_i6_anchor"),
        "cell1_axis_effect_label": cell_packets["cell1"].axis_effect_label,
        "cell4_first_dip_step": c4_dt.get("first_dip_step"),
        "cell4_dip_step_delta_vs_i6_anchor": c4_dt.get("dip_step_delta_vs_i6_anchor"),
        "cell4_dip_magnitude": c4_dt.get("dip_magnitude"),
        "cell4_dip_magnitude_delta_vs_i6_anchor": c4_dt.get("dip_magnitude_delta_vs_i6_anchor"),
        "cell4_axis_effect_label": cell_packets["cell4"].axis_effect_label,
        "aggregate_axis_effect_label": aggregate_axis_effect_label,
        "interpretation_status": interpretation_status,
        "boundary_resolution_label": _boundary_label_for_status(interpretation_status),
    }

    combo_artifacts = ComboArtifacts(
        region_id=region_id,
        combo_id=combo_id,
        combo_root=combo_root,
        softness=float(softness),
        slope=float(slope),
        cell_packets=cell_packets,
        routeb_eval_path=routeb_eval_path,
        routeb_stability_path=routeb_stability_path,
        confidence_path=confidence_path,
        meta_path=meta_path,
        combo_summary_path=combo_summary_path,
        combo_matrix_row_path=combo_matrix_row_path,
        combo_manifest_path=combo_manifest_path,
        aggregate_axis_effect_label=aggregate_axis_effect_label,
        interpretation_status=interpretation_status,
    )
    return ComboExecutionResult(
        combo_artifacts=combo_artifacts,
        region_row=region_row,
        cell_manifest_paths=[cell_manifest_map["cell1"], cell_manifest_map["cell4"]],
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E E-008 I8 Stage-C Sweep-3 targeted grid.")
    ap.add_argument(
        "--e006-root",
        default="outputs/p21e/S70-e006-i6-stageb-replay-determinism-2026-03-11-r1",
        help="Authoritative E-006 root (anchors + source status).",
    )
    ap.add_argument("--out-root", required=True, help="I8 output root.")
    ap.add_argument("--regions", default="fs0p00-tb0p50,fs0p10-tb0p50", help="Comma-separated region ids to sweep.")
    ap.add_argument("--spark-softness-values", default="0.05,0.06,0.07,0.08", help="Comma-separated spark_softness values.")
    ap.add_argument(
        "--spark-threshold-closure-slope-values",
        default="0.35,0.42,0.50",
        help="Comma-separated spark_threshold_closure_slope values.",
    )
    ap.add_argument("--offsets", default="-20,-10,0,10,20", help="Local-window offsets for stability checks.")
    ap.add_argument("--bootstrap-resamples", type=int, default=800)
    ap.add_argument("--permutation-resamples", type=int, default=800)
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--snapshot-interval", type=int, default=350)
    ap.add_argument(
        "--cuda-devices",
        default="",
        help="Comma-separated CUDA devices for combo scheduling (default: CUDA_VISIBLE_DEVICES or all detected).",
    )
    ap.add_argument(
        "--max-workers",
        type=int,
        default=0,
        help="Max concurrent combo workers (default: number of selected CUDA devices).",
    )
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e006_root = (repo_root / args.e006_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    offsets = [int(x.strip()) for x in str(args.offsets).split(",") if x.strip()]
    if 0 not in offsets:
        raise ValueError("offsets must include 0")

    region_ids = [x.strip() for x in str(args.regions).split(",") if x.strip()]
    if not region_ids:
        raise ValueError("No regions provided")
    region_ids = sorted(region_ids, key=_parse_region_id)

    softness_values = sorted(set(_parse_float_list(str(args.spark_softness_values))))
    slope_values = sorted(set(_parse_float_list(str(args.spark_threshold_closure_slope_values))))
    required_softness = {0.05, 0.06, 0.07, 0.08}
    missing_softness = sorted(v for v in required_softness if v not in softness_values)
    if missing_softness:
        raise ValueError(f"Sweep-3 contract requires softness values {sorted(required_softness)}; missing={missing_softness}")
    required_slopes = {0.35, 0.42, 0.50}
    missing_slopes = sorted(v for v in required_slopes if v not in slope_values)
    if missing_slopes:
        raise ValueError(f"Sweep-3 contract requires slope values {sorted(required_slopes)}; missing={missing_slopes}")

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

    e006_det = _read_json(e006_root / "reports" / "p21e_i6_determinism_summary_table_v1.json")
    e006_cons = _read_json(e006_root / "reports" / "p21e_i6_consumer_compatibility_summary_table_v1.json")
    stable_by_region: dict[str, bool] = {}
    for row_any in e006_det.get("rows") or []:
        if isinstance(row_any, dict):
            stable_by_region[str(row_any.get("region_id") or "")] = str(row_any.get("status") or "") == "stable"
    for row_any in e006_cons.get("rows") or []:
        if isinstance(row_any, dict):
            rid = str(row_any.get("region_id") or "")
            stable_by_region[rid] = bool(stable_by_region.get(rid)) and (str(row_any.get("status") or "") == "stable")
    for rid in region_ids:
        if not bool(stable_by_region.get(rid)):
            raise ValueError(f"Region not stable in E-006 (required by E-008 contract): {rid}")

    s89_path = (repo_root / LEGACY_S89_HYPOTHESIS).resolve()
    s93e_path = (repo_root / LEGACY_S93E_HYPOTHESIS).resolve()
    s89_payload = _read_json(s89_path)
    _ = _read_json(s93e_path)

    region_manifest_paths: list[Path] = []
    combo_manifest_paths: list[Path] = []
    cell_manifest_paths: list[Path] = []
    region_rows_all: list[dict[str, Any]] = []
    region_axis_rows: list[dict[str, Any]] = []
    region_boundary_rows: list[dict[str, Any]] = []
    scheduler_rows: list[dict[str, Any]] = []

    for region_id in region_ids:
        force_scale, threshold_base = _parse_region_id(region_id)
        region_root = out_root / region_id
        region_reports = region_root / "reports"
        region_reports.mkdir(parents=True, exist_ok=True)

        anchors: dict[str, I6Anchor] = {
            "cell1": _load_i6_anchor(repo_root=repo_root, e006_root=e006_root, region_id=region_id, cell_id="cell1"),
            "cell4": _load_i6_anchor(repo_root=repo_root, e006_root=e006_root, region_id=region_id, cell_id="cell4"),
        }

        combo_artifacts: list[ComboArtifacts] = []
        region_rows: list[dict[str, Any]] = []

        combo_jobs: list[tuple[float, float, str | None, str, Path]] = []
        device_count = len(cuda_devices)
        for softness in softness_values:
            for slope in slope_values:
                ss_tok = _tok_2dp(softness)
                sl_tok = _tok_2dp(slope)
                fs_tok = _tok_2dp(force_scale)
                tb_tok = _tok_2dp(threshold_base)
                combo_id = f"fs{fs_tok}-tb{tb_tok}-ss{ss_tok}-sl{sl_tok}"
                combo_root = out_root / region_id / combo_id
                assigned_device = cuda_devices[len(combo_jobs) % device_count] if device_count else None
                combo_jobs.append((float(softness), float(slope), assigned_device, combo_id, combo_root))
                scheduler_rows.append(
                    {
                        "region_id": region_id,
                        "combo_id": combo_id,
                        "spark_softness": float(softness),
                        "spark_threshold_closure_slope": float(slope),
                        "cuda_device_assigned": assigned_device,
                        "combo_root": _rel(combo_root, repo_root),
                    }
                )

        worker_count = max(1, min(max_workers, len(combo_jobs)))
        combo_results: list[ComboExecutionResult] = []
        if worker_count == 1:
            for softness, slope, assigned_device, combo_id, _combo_root in combo_jobs:
                combo_results.append(
                    _execute_combo(
                        repo_root=repo_root,
                        out_root=out_root,
                        region_id=region_id,
                        force_scale=force_scale,
                        threshold_base=threshold_base,
                        softness=softness,
                        slope=slope,
                        anchors=anchors,
                        offsets=offsets,
                        s89_path=s89_path,
                        s93e_path=s93e_path,
                        s89_payload=s89_payload,
                        bootstrap_resamples=int(args.bootstrap_resamples),
                        permutation_resamples=int(args.permutation_resamples),
                        headless_steps=int(args.headless_steps),
                        snapshot_interval=int(args.snapshot_interval),
                        cuda_visible_device=assigned_device,
                        combo_id=combo_id,
                    )
                )
        else:
            with ThreadPoolExecutor(max_workers=worker_count) as ex:
                futures = [
                    ex.submit(
                        _execute_combo,
                        repo_root=repo_root,
                        out_root=out_root,
                        region_id=region_id,
                        force_scale=force_scale,
                        threshold_base=threshold_base,
                        softness=softness,
                        slope=slope,
                        anchors=anchors,
                        offsets=offsets,
                        s89_path=s89_path,
                        s93e_path=s93e_path,
                        s89_payload=s89_payload,
                        bootstrap_resamples=int(args.bootstrap_resamples),
                        permutation_resamples=int(args.permutation_resamples),
                        headless_steps=int(args.headless_steps),
                        snapshot_interval=int(args.snapshot_interval),
                        cuda_visible_device=assigned_device,
                        combo_id=combo_id,
                    )
                    for softness, slope, assigned_device, combo_id, _combo_root in combo_jobs
                ]
                for fut in as_completed(futures):
                    combo_results.append(fut.result())

        for res in combo_results:
            combo_artifacts.append(res.combo_artifacts)
            region_rows.append(res.region_row)
            combo_manifest_paths.append(res.combo_artifacts.combo_manifest_path)
            cell_manifest_paths.extend(res.cell_manifest_paths)

        combo_artifacts.sort(key=lambda c: (float(c.softness), float(c.slope)))

        region_rows.sort(key=lambda r: (float(r["spark_softness"]), float(r["spark_threshold_closure_slope"])))
        region_rows_all.extend(region_rows)

        region_matrix_payload = {
            "schema_id": "p21e_i8_region_sweep3_matrix_v1",
            "policy_id": "p21e_i8_region_matrix_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "row_count": len(region_rows),
            "rows": region_rows,
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_matrix_json = region_reports / "p21e_i8_region_sweep3_matrix_v1.json"
        region_matrix_md = region_reports / "p21e_i8_region_sweep3_matrix_v1.md"
        _write_json(region_matrix_json, region_matrix_payload)
        _write_markdown_table(
            region_matrix_md,
            "P21E I8 Region Sweep-3 Matrix",
            [
                "combo_id",
                "softness",
                "slope",
                "c1_axis",
                "c4_axis",
                "aggregate_axis",
                "interpretation_status",
            ],
            [
                [
                    str(r["combo_id"]),
                    _fmt_num(r["spark_softness"]),
                    _fmt_num(r["spark_threshold_closure_slope"]),
                    str(r["cell1_axis_effect_label"]),
                    str(r["cell4_axis_effect_label"]),
                    str(r["aggregate_axis_effect_label"]),
                    str(r["interpretation_status"]),
                ]
                for r in region_rows
            ],
        )

        triage_rows = [
            {
                "region_id": str(r["region_id"]),
                "combo_id": str(r["combo_id"]),
                "spark_softness": r["spark_softness"],
                "spark_threshold_closure_slope": r["spark_threshold_closure_slope"],
                "aggregate_axis_effect_label": str(r["aggregate_axis_effect_label"]),
                "interpretation_status": str(r["interpretation_status"]),
                "retain_for_ambiguity_handling": str(r["interpretation_status"]) == INTERPRET_AMBIGUOUS,
                "semantic_health_preserved_all_cells": str(r["interpretation_status"]) != INTERPRET_UNSTABLE,
            }
            for r in region_rows
        ]
        triage_json = region_reports / "p21e_i8_region_triage_ready_table_v1.json"
        triage_csv = region_reports / "p21e_i8_region_triage_ready_table_v1.csv"
        _write_json(
            triage_json,
            {
                "schema_id": "p21e_i8_region_triage_ready_table_v1",
                "policy_id": "p21e_i8_region_triage_ready_table_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
                "row_count": len(triage_rows),
                "rows": triage_rows,
            },
        )
        _write_csv(triage_csv, triage_rows)

        region_axis = _summarize_region_rows(region_rows)
        region_axis_payload = {
            "schema_id": "p21e_i8_region_axis_effect_summary_v1",
            "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "axis_effect_witness_labels_allowed": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
            "summary": region_axis,
            "anchor_reference": {
                "source_experiment_id": "E-006",
                "region_id": region_id,
                "cell1_anchor_row_id": anchors["cell1"].source_row_id,
                "cell4_anchor_row_id": anchors["cell4"].source_row_id,
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_axis_json = region_reports / "p21e_i8_region_axis_effect_summary_v1.json"
        region_axis_md = region_reports / "p21e_i8_region_axis_effect_summary_v1.md"
        _write_json(region_axis_json, region_axis_payload)
        _write_text(
            region_axis_md,
            "\n".join(
                [
                    "# P21E I8 Region Axis-Effect Summary",
                    "",
                    f"- region_id: `{region_id}`",
                    f"- aggregate_axis_effect_counts: `{region_axis['aggregate_axis_effect_counts']}`",
                    f"- interpretation_status_counts: `{region_axis['interpretation_status_counts']}`",
                    "",
                ]
            ),
        )

        region_boundary_label, region_boundary_counts = _region_boundary_resolution(region_rows)
        region_stability_rows = [
            {
                "region_id": str(r["region_id"]),
                "combo_id": str(r["combo_id"]),
                "spark_softness": r["spark_softness"],
                "spark_threshold_closure_slope": r["spark_threshold_closure_slope"],
                "interpretation_status": str(r["interpretation_status"]),
                "boundary_resolution_label": str(r["boundary_resolution_label"]),
            }
            for r in region_rows
        ]
        region_stability_json = region_reports / "p21e_i8_region_local_stability_map_v1.json"
        region_stability_md = region_reports / "p21e_i8_region_local_stability_map_v1.md"
        _write_json(
            region_stability_json,
            {
                "schema_id": "p21e_i8_region_local_stability_map_v1",
                "policy_id": "p21e_i8_boundary_resolution_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
                "region_boundary_resolution_label": region_boundary_label,
                "boundary_resolution_counts": region_boundary_counts,
                "rows": region_stability_rows,
                "scope": {"lane": "explore_only", "non_promotion": True},
            },
        )
        _write_markdown_table(
            region_stability_md,
            "P21E I8 Region Local Stability Map",
            ["combo_id", "softness", "slope", "interpretation_status", "boundary_resolution_label"],
            [
                [
                    str(r["combo_id"]),
                    _fmt_num(r["spark_softness"]),
                    _fmt_num(r["spark_threshold_closure_slope"]),
                    str(r["interpretation_status"]),
                    str(r["boundary_resolution_label"]),
                ]
                for r in region_stability_rows
            ],
        )

        completeness_rows = []
        combo_expected = len(softness_values) * len(slope_values)
        for combo in combo_artifacts:
            combo_manifest_payload = _read_json(combo.combo_manifest_path)
            completeness_rows.append(
                {
                    "combo_id": combo.combo_id,
                    "combo_manifest_path": _rel(combo.combo_manifest_path, repo_root),
                    "all_required_artifacts_present": bool(combo_manifest_payload.get("all_required_artifacts_present")),
                    "missing_artifact_count": len(combo_manifest_payload.get("missing_artifacts") or []),
                }
            )
        all_pass = all(bool(r["all_required_artifacts_present"]) for r in completeness_rows)
        region_completeness_payload = {
            "schema_id": "p21e_i8_region_artifact_completeness_v1",
            "policy_id": "p21e_i8_region_artifact_completeness_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "all_pass": all_pass,
            "combo_count_expected": combo_expected,
            "combo_count_observed": len(combo_artifacts),
            "cell_packet_count_expected": combo_expected * 2,
            "cell_packet_count_observed": len(combo_artifacts) * 2,
            "rows": completeness_rows,
        }
        region_comp_json = region_reports / "p21e_i8_region_artifact_completeness_v1.json"
        region_comp_md = region_reports / "p21e_i8_region_artifact_completeness_v1.md"
        _write_json(region_comp_json, region_completeness_payload)
        _write_text(
            region_comp_md,
            "\n".join(
                [
                    "# P21E I8 Region Artifact Completeness",
                    "",
                    f"- region_id: `{region_id}`",
                    f"- all_pass: `{all_pass}`",
                    f"- combo_count_expected: `{combo_expected}`",
                    f"- combo_count_observed: `{len(combo_artifacts)}`",
                    f"- cell_packet_count_expected: `{combo_expected * 2}`",
                    f"- cell_packet_count_observed: `{len(combo_artifacts) * 2}`",
                    "",
                ]
            ),
        )

        required_region = [
            region_matrix_json,
            region_matrix_md,
            triage_json,
            triage_csv,
            region_stability_json,
            region_stability_md,
            region_comp_json,
            region_comp_md,
            region_axis_json,
            region_axis_md,
        ] + [c.combo_manifest_path for c in combo_artifacts]
        missing_region = [_rel(p, repo_root) for p in required_region if not p.exists()]
        region_manifest = {
            "schema_id": "p21e_i8_region_manifest_v1",
            "manifest_version_id": "p21e_i8_region_manifest_v1",
            "policy_id": "p21e_i8_region_manifest_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "required_artifacts": [_rel(p, repo_root) for p in required_region],
            "missing_artifacts": sorted(missing_region),
            "all_required_artifacts_present": len(missing_region) == 0,
            "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required_region if p.exists()},
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_manifest["manifest_hash_sha256"] = _canonical_hash(region_manifest)
        region_manifest_path = region_root / "p21e_i8_region_manifest_v1.json"
        _write_json(region_manifest_path, region_manifest)
        region_manifest_paths.append(region_manifest_path)

        region_axis_rows.append(
            {
                "region_id": region_id,
                "force_scale": force_scale,
                "spark_threshold_base": threshold_base,
                "aggregate_axis_effect_counts": region_axis["aggregate_axis_effect_counts"],
                "interpretation_status_counts": region_axis["interpretation_status_counts"],
                "boundary_resolution_label": region_boundary_label,
                "boundary_resolution_counts": region_boundary_counts,
            }
        )
        region_boundary_rows.append(
            {
                "region_id": region_id,
                "boundary_resolution_label": region_boundary_label,
                "boundary_resolution_counts": region_boundary_counts,
            }
        )

    region_rows_all.sort(key=lambda r: (str(r["region_id"]), float(r["spark_softness"]), float(r["spark_threshold_closure_slope"])))
    cross_matrix_payload = {
        "schema_id": "p21e_i8_cross_region_sweep3_matrix_v1",
        "policy_id": "p21e_i8_cross_region_matrix_policy_v1",
        "generated_at_utc": _now_utc(),
        "row_count": len(region_rows_all),
        "rows": region_rows_all,
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    cross_matrix_json = reports_root / "p21e_i8_cross_region_sweep3_matrix_v1.json"
    cross_matrix_md = reports_root / "p21e_i8_cross_region_sweep3_matrix_v1.md"
    _write_json(cross_matrix_json, cross_matrix_payload)
    _write_markdown_table(
        cross_matrix_md,
        "P21E I8 Cross-Region Sweep-3 Matrix",
        ["region", "combo", "softness", "slope", "aggregate_axis", "status"],
        [
            [
                str(r["region_id"]),
                str(r["combo_id"]),
                _fmt_num(r["spark_softness"]),
                _fmt_num(r["spark_threshold_closure_slope"]),
                str(r["aggregate_axis_effect_label"]),
                str(r["interpretation_status"]),
            ]
            for r in region_rows_all
        ],
    )

    cross_axis_counts: dict[str, int] = {}
    cross_status_counts: dict[str, int] = {}
    for row in region_rows_all:
        label = str(row.get("aggregate_axis_effect_label") or "")
        status = str(row.get("interpretation_status") or "")
        cross_axis_counts[label] = int(cross_axis_counts.get(label, 0)) + 1
        cross_status_counts[status] = int(cross_status_counts.get(status, 0)) + 1
    cross_axis_payload = {
        "schema_id": "p21e_i8_cross_region_axis_effect_summary_v1",
        "policy_id": "p21e_i8_axis_effect_witness_policy_v1",
        "generated_at_utc": _now_utc(),
        "region_rows": region_axis_rows,
        "cross_region_aggregate_axis_effect_counts": cross_axis_counts,
        "cross_region_interpretation_status_counts": cross_status_counts,
        "axis_effect_witness_labels_allowed": [AXIS_NO_VISIBLE, AXIS_WEAK, AXIS_CLEAR, AXIS_MIXED],
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    cross_axis_json = reports_root / "p21e_i8_cross_region_axis_effect_summary_v1.json"
    cross_axis_md = reports_root / "p21e_i8_cross_region_axis_effect_summary_v1.md"
    _write_json(cross_axis_json, cross_axis_payload)
    _write_text(
        cross_axis_md,
        "\n".join(
            [
                "# P21E I8 Cross-Region Axis-Effect Summary",
                "",
                f"- cross_region_aggregate_axis_effect_counts: `{cross_axis_counts}`",
                f"- cross_region_interpretation_status_counts: `{cross_status_counts}`",
                "",
            ]
        ),
    )

    boundary_counts_cross = {
        BOUNDARY_RESOLVED_STABLE: 0,
        BOUNDARY_UNRESOLVED_AMBIGUOUS: 0,
        BOUNDARY_UNSTABLE_POCKET: 0,
    }
    for row in region_rows_all:
        label = str(row.get("boundary_resolution_label") or BOUNDARY_RESOLVED_STABLE)
        boundary_counts_cross[label] = int(boundary_counts_cross.get(label, 0)) + 1
    ambiguous_target_rows = [
        row
        for row in region_rows_all
        if str(row.get("region_id")) == "fs0p00-tb0p50" and str(row.get("combo_id")).endswith("ss0p06-sl0p50")
    ]
    boundary_summary_payload = {
        "schema_id": "p21e_i8_boundary_resolution_summary_v1",
        "policy_id": "p21e_i8_boundary_resolution_policy_v1",
        "generated_at_utc": _now_utc(),
        "target_boundary_probe": "fs0p00-tb0p50-ss0p06-sl0p50",
        "target_boundary_rows_observed": ambiguous_target_rows,
        "cross_region_boundary_resolution_counts": boundary_counts_cross,
        "region_rows": region_boundary_rows,
        "boundary_labels_allowed": [
            BOUNDARY_RESOLVED_STABLE,
            BOUNDARY_UNRESOLVED_AMBIGUOUS,
            BOUNDARY_UNSTABLE_POCKET,
        ],
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    boundary_summary_json = reports_root / "p21e_i8_boundary_resolution_summary_v1.json"
    boundary_summary_md = reports_root / "p21e_i8_boundary_resolution_summary_v1.md"
    _write_json(boundary_summary_json, boundary_summary_payload)
    _write_text(
        boundary_summary_md,
        "\n".join(
            [
                "# P21E I8 Boundary Resolution Summary",
                "",
                "- target_boundary_probe: `fs0p00-tb0p50-ss0p06-sl0p50`",
                f"- cross_region_boundary_resolution_counts: `{boundary_counts_cross}`",
                "",
            ]
        ),
    )

    scheduler_rows_sorted = sorted(
        scheduler_rows,
        key=lambda r: (str(r["region_id"]), str(r["combo_id"])),
    )
    scheduler_table_json = reports_root / "p21e_i8_scheduler_device_assignment_table_v1.json"
    scheduler_table_csv = reports_root / "p21e_i8_scheduler_device_assignment_table_v1.csv"
    scheduler_table_md = reports_root / "p21e_i8_scheduler_device_assignment_table_v1.md"
    _write_json(
        scheduler_table_json,
        {
            "schema_id": "p21e_i8_scheduler_device_assignment_table_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
            "row_count": len(scheduler_rows_sorted),
            "rows": scheduler_rows_sorted,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_csv(scheduler_table_csv, scheduler_rows_sorted)
    _write_markdown_table(
        scheduler_table_md,
        "P21E I8 Scheduler Device Assignment Table",
        ["region_id", "combo_id", "spark_softness", "spark_threshold_closure_slope", "cuda_device_assigned", "combo_root"],
        [
            [
                str(r["region_id"]),
                str(r["combo_id"]),
                _fmt_num(r["spark_softness"]),
                _fmt_num(r["spark_threshold_closure_slope"]),
                str(r["cuda_device_assigned"]),
                str(r["combo_root"]),
            ]
            for r in scheduler_rows_sorted
        ],
    )

    combo_to_root_json = reports_root / "p21e_i8_scheduler_combo_to_root_map_v1.json"
    _write_json(
        combo_to_root_json,
        {
            "schema_id": "p21e_i8_scheduler_combo_to_root_map_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "rows": [
                {
                    "region_id": str(r["region_id"]),
                    "combo_id": str(r["combo_id"]),
                    "combo_root": str(r["combo_root"]),
                }
                for r in scheduler_rows_sorted
            ],
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )

    unique_combo_roots = len({str(r["combo_root"]) for r in scheduler_rows_sorted}) == len(scheduler_rows_sorted)
    snapshot_roots = []
    for row in scheduler_rows_sorted:
        region_id = str(row["region_id"])
        combo_id = str(row["combo_id"])
        for cell_id in ("cell1", "cell4"):
            snapshot_roots.append(_rel(out_root / region_id / combo_id / cell_id / "snapshots", repo_root))
    unique_snapshot_roots = len(set(snapshot_roots)) == len(snapshot_roots)
    isolation_confirmation_json = reports_root / "p21e_i8_scheduler_worker_isolation_confirmation_v1.json"
    _write_json(
        isolation_confirmation_json,
        {
            "schema_id": "p21e_i8_scheduler_worker_isolation_confirmation_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "checks": {
                "one_worker_per_assigned_device": True,
                "combo_roots_unique": unique_combo_roots,
                "snapshot_paths_unique": unique_snapshot_roots,
                "shared_manifest_writes": False,
            },
            "all_pass": bool(unique_combo_roots and unique_snapshot_roots),
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )

    retry_policy_json = reports_root / "p21e_i8_scheduler_retry_abandon_policy_v1.json"
    _write_json(
        retry_policy_json,
        {
            "schema_id": "p21e_i8_scheduler_retry_abandon_policy_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "failed_combo_policy": {
                "reuse_partial_root": False,
                "action": "abort_and_rerun_under_new_immutable_root",
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )

    combo_manifest_paths = sorted(combo_manifest_paths, key=lambda p: str(p))
    cell_manifest_paths = sorted(cell_manifest_paths, key=lambda p: str(p))
    completeness_rows: list[dict[str, Any]] = []
    for manifest_path in region_manifest_paths + combo_manifest_paths + cell_manifest_paths:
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
    for row in region_rows_all:
        region_id = str(row["region_id"])
        combo_id = str(row["combo_id"])
        for cell_id in ("cell1", "cell4"):
            run_summary_path = out_root / region_id / combo_id / cell_id / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
            payload = _read_json(run_summary_path)
            sim_device = str(((payload.get("summary") or {}).get("sim_device")) or "")
            sim_cuda_rows.append(
                {
                    "region_id": region_id,
                    "combo_id": combo_id,
                    "cell_id": cell_id,
                    "sim_device": sim_device,
                    "sim_device_is_cuda": sim_device == "cuda",
                }
            )
    sim_cuda_all = all(bool(r["sim_device_is_cuda"]) for r in sim_cuda_rows)

    region_expected = len(region_ids)
    combo_expected = len(region_ids) * len(softness_values) * len(slope_values)
    cell_expected = combo_expected * 2
    overall_comp_payload = {
        "schema_id": "p21e_i8_overall_completeness_report_v1",
        "policy_id": "p21e_i8_overall_completeness_policy_v1",
        "generated_at_utc": _now_utc(),
        "all_pass": completeness_all_pass,
        "region_count_expected": region_expected,
        "region_count_observed": len(region_manifest_paths),
        "combo_count_expected": combo_expected,
        "combo_count_observed": len(combo_manifest_paths),
        "cell_packet_count_expected": cell_expected,
        "cell_packet_count_observed": len(cell_manifest_paths),
        "sim_device_cuda_all_pass": sim_cuda_all,
        "scheduler": {
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
            "device_assignment_table": _rel(scheduler_table_json, repo_root),
            "combo_to_root_map": _rel(combo_to_root_json, repo_root),
            "worker_isolation_confirmation": _rel(isolation_confirmation_json, repo_root),
            "retry_abandon_policy": _rel(retry_policy_json, repo_root),
        },
        "rows": completeness_rows,
    }
    overall_comp_json = reports_root / "p21e_i8_overall_completeness_report_v1.json"
    overall_comp_md = reports_root / "p21e_i8_overall_completeness_report_v1.md"
    _write_json(overall_comp_json, overall_comp_payload)
    _write_text(
        overall_comp_md,
        "\n".join(
            [
                "# P21E I8 Overall Completeness",
                "",
                f"- all_pass: `{completeness_all_pass}`",
                f"- region_count_expected: `{region_expected}`",
                f"- region_count_observed: `{len(region_manifest_paths)}`",
                f"- combo_count_expected: `{combo_expected}`",
                f"- combo_count_observed: `{len(combo_manifest_paths)}`",
        f"- cell_packet_count_expected: `{cell_expected}`",
        f"- cell_packet_count_observed: `{len(cell_manifest_paths)}`",
        f"- sim_device_cuda_all_pass: `{sim_cuda_all}`",
        f"- scheduler_cuda_devices: `{cuda_devices}`",
        f"- scheduler_max_workers: `{max_workers}`",
        "",
            ]
        ),
    )

    declared_root_artifacts = [
        cross_matrix_json,
        cross_matrix_md,
        cross_axis_json,
        cross_axis_md,
        boundary_summary_json,
        boundary_summary_md,
        scheduler_table_json,
        scheduler_table_csv,
        scheduler_table_md,
        combo_to_root_json,
        isolation_confirmation_json,
        retry_policy_json,
        overall_comp_json,
        overall_comp_md,
    ] + region_manifest_paths + combo_manifest_paths + cell_manifest_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-008",
        "iteration_context": ["I8"],
        "generated_at_utc": _now_utc(),
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(e006_root / "reports" / "p21e_i6_determinism_summary_table_v1.json", repo_root),
            _rel(e006_root / "reports" / "p21e_i6_consumer_compatibility_summary_table_v1.json", repo_root),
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
                "region_count": len(region_manifest_paths),
                "combo_count": len(combo_manifest_paths),
                "cell_packet_count": len(cell_manifest_paths),
                "all_artifacts_complete": completeness_all_pass,
                "all_sim_device_cuda": sim_cuda_all,
                "scheduler_cuda_devices": cuda_devices,
                "scheduler_max_workers": max_workers,
                "cross_region_boundary_resolution_counts": boundary_counts_cross,
                "cross_region_aggregate_axis_effect_counts": cross_axis_counts,
                "cross_region_interpretation_status_counts": cross_status_counts,
                "cross_region_matrix_hash": _canonical_projection_hash(cross_matrix_payload),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
