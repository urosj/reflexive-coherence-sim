#!/usr/bin/env python3
"""Run P21E Stage-A 3x3 grid (E-002/E-003) for a single cell under locked envelope."""

from __future__ import annotations

import argparse
import concurrent.futures
import csv
import hashlib
import json
import os
import re
import subprocess
from copy import deepcopy
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {"dip": (500, 600), "control": (300, 400), "shift": (600, 700)},
    "cell4": {"dip": (400, 500), "control": (250, 350), "shift": (500, 600)},
}
CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s+(?P<payload>\{.+\})$", re.MULTILINE)


@dataclass
class BaselineAnchor:
    first_dip_step: int | None
    dip_magnitude: float | None
    source_path: Path


@dataclass
class RowPacket:
    row_id: str
    row_root: Path
    run_log_path: Path
    hook_stream_path: Path
    run_summary_path: Path
    run_summary_md_path: Path
    section5_json_path: Path
    section5_md_path: Path
    stagea_summary_path: Path
    matrix_row_path: Path
    dt_summary_paths: dict[str, Path]
    stagea_payload: dict[str, Any]
    matrix_payload: dict[str, Any]
    row_manifest_path: Path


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
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    body = deepcopy(payload)
    body.pop("manifest_hash_sha256", None)
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _rel(path: Path, repo_root: Path) -> str:
    return str(path.resolve().relative_to(repo_root).as_posix())


def _git_rev(repo_root: Path) -> str | None:
    try:
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_root, text=True).strip()
    except Exception:
        return None


def _git_dirty(repo_root: Path) -> bool | None:
    try:
        return bool(subprocess.check_output(["git", "status", "--porcelain"], cwd=repo_root, text=True).strip())
    except Exception:
        return None


def _fmt(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    return f"{float(value):.12g}"


def _run(cmd: list[str], *, cwd: Path, env: dict[str, str] | None = None, stdout_path: Path | None = None) -> None:
    if stdout_path is None:
        subprocess.run(cmd, cwd=cwd, env=env, check=True)
        return
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8") as f:
        subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=f, stderr=subprocess.STDOUT)


def _extract_hook_stream(run_log: Path) -> str:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = HOOK_STREAM_RE.findall(text)
    if not matches:
        raise ValueError(f"Missing hook stream in run log: {run_log}")
    return matches[-1].strip()


def _resolve_hook_stream_path(*, repo_root: Path, packet_root: Path, hook_stream_rel: str) -> Path:
    candidate = Path(hook_stream_rel)
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        from_packet = (packet_root / candidate).resolve()
        from_repo = (repo_root / candidate).resolve()
        resolved = from_packet if from_packet.exists() else from_repo
    if not resolved.exists():
        raise FileNotFoundError(f"Hook stream path does not exist: {resolved}")
    return resolved


def _extract_knob_echo(run_log: Path) -> dict[str, Any]:
    text = run_log.read_text(encoding="utf-8", errors="replace")
    matches = KNOB_ECHO_RE.findall(text)
    if not matches:
        return {}
    payload = json.loads(matches[-1])
    return payload if isinstance(payload, dict) else {}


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
        "spark_threshold_closure_slope": run_summary_record.get(
            "spark_threshold_closure_slope", applied.get("spark_threshold_closure_slope")
        ),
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


def _run_summary_markdown(payload: dict[str, Any]) -> str:
    s = payload.get("summary") or {}
    return "\n".join(
        [
            "# v21 Run Summary with Spark Provenance",
            "",
            f"- row_id: `{payload.get('row_id')}`",
            f"- hook_stream: `{payload.get('hook_stream')}`",
            f"- sim_device: `{s.get('sim_device')}`",
            f"- spark_proxy_direct_force_scale: `{_fmt(s.get('spark_proxy_direct_force_scale'))}`",
            f"- spark_threshold_base: `{_fmt(s.get('spark_threshold_base'))}`",
            f"- spark_softness: `{_fmt(s.get('spark_softness'))}`",
            f"- spark_threshold_closure_slope: `{_fmt(s.get('spark_threshold_closure_slope'))}`",
            "",
        ]
    )


def _parse_float_list(raw: str) -> list[float]:
    vals: list[float] = []
    for tok in raw.split(","):
        tok = tok.strip()
        if tok:
            vals.append(float(tok))
    if not vals:
        raise ValueError("Expected at least one float in list")
    return vals


def _parse_device_list(raw: str) -> list[str]:
    vals: list[str] = []
    for tok in str(raw).split(","):
        v = tok.strip()
        if v:
            vals.append(v)
    seen: set[str] = set()
    out: list[str] = []
    for v in vals:
        if v not in seen:
            seen.add(v)
            out.append(v)
    return out


def _fmt_id(value: float) -> str:
    return f"{value:.2f}".replace(".", "p")


def _load_baseline_anchor(*, baseline_root: Path, cell: str) -> BaselineAnchor:
    path = baseline_root / cell / "dt_dip" / "reports" / "dt_collapse_summary_v1.json"
    payload = _read_json(path)
    sel = dict(payload.get("selected_range") or {})
    return BaselineAnchor(
        first_dip_step=sel.get("first_dip_step") if isinstance(sel.get("first_dip_step"), int) else None,
        dip_magnitude=float(sel.get("dt_collapse_ratio_baseline_over_min"))
        if isinstance(sel.get("dt_collapse_ratio_baseline_over_min"), (int, float))
        else None,
        source_path=path,
    )


def _build_stagea_and_matrix(
    *,
    experiment_index: int,
    row_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    slope: float,
    dip_summary: dict[str, Any],
    control_summary: dict[str, Any],
    shift_summary: dict[str, Any],
    section5_payload: dict[str, Any],
    run_summary_payload: dict[str, Any],
    anchor: BaselineAnchor,
    summary_path: Path,
    manifest_path: Path,
) -> tuple[dict[str, Any], dict[str, Any]]:
    dip = dict(dip_summary.get("selected_range") or {})
    control = dict(control_summary.get("selected_range") or {})
    shift = dict(shift_summary.get("selected_range") or {})

    first_dip_step = dip.get("first_dip_step") if isinstance(dip.get("first_dip_step"), int) else None
    dip_magnitude = (
        float(dip.get("dt_collapse_ratio_baseline_over_min"))
        if isinstance(dip.get("dt_collapse_ratio_baseline_over_min"), (int, float))
        else None
    )

    dip_step_delta = None
    if first_dip_step is not None and anchor.first_dip_step is not None:
        dip_step_delta = int(first_dip_step) - int(anchor.first_dip_step)

    dip_mag_delta = None
    if dip_magnitude is not None and anchor.dip_magnitude is not None:
        dip_mag_delta = float(dip_magnitude) - float(anchor.dip_magnitude)

    dip_mag_ratio = None
    if dip_magnitude is not None and anchor.dip_magnitude not in (None, 0):
        dip_mag_ratio = float(dip_magnitude) / float(anchor.dip_magnitude)

    hook_ok = (
        str(dip_summary.get("source_kind") or "") == "hook_stream"
        and str(control_summary.get("source_kind") or "") == "hook_stream"
        and str(shift_summary.get("source_kind") or "") == "hook_stream"
    )
    levela_ok = bool(((section5_payload.get("hard_checks") or {}).get("all_pass")))
    dip_detected = first_dip_step is not None
    control_negative = control.get("first_dip_step") is None
    shift_negative = shift.get("first_dip_step") is None
    windows_informative = bool(dip_detected and control_negative and shift_negative)
    missing_locked = not dip_detected

    stage_checks = {
        "hook_source_authoritative": hook_ok,
        "levela_all_pass": levela_ok,
        "dip_detected": dip_detected,
        "control_negative": control_negative,
        "shift_negative": shift_negative,
        "windows_informative": windows_informative,
        "dip_localization_recorded": "first_dip_step" in dip,
        "dip_step_drift_recorded": dip_step_delta is not None or first_dip_step is None,
        "dip_magnitude_recorded": dip_magnitude is not None,
        "missing_in_locked_window_recorded": True,
    }

    stagea = {
        "schema_id": "p21e_stagea_row_summary_v1",
        "policy_id": "p21e_stagea_row_summary_policy_v1",
        "row_id": row_id,
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
        "baseline_reference": {
            "source_experiment_id": "E-001",
            "source_row_id": row_id.split("-")[0] + "-baseline",
            "source_path": str(anchor.source_path.resolve()),
            "anchor_first_dip_step": anchor.first_dip_step,
            "anchor_dip_magnitude": anchor.dip_magnitude,
            "anchor_dip_metric_id": "dt_collapse_ratio_baseline_over_min",
        },
        "knobs": {
            "force_scale": force_scale,
            "spark_softness": spark_softness,
            "spark_threshold_base": threshold_base,
            "spark_threshold_closure_slope": slope,
        },
        "windows": {"dip": dip, "control": control, "shift": shift},
        "dt_secondary_screening": {
            "first_dip_step": first_dip_step,
            "dip_step_delta_vs_baseline": dip_step_delta,
            "dip_magnitude": dip_magnitude,
            "dip_magnitude_delta_vs_baseline": dip_mag_delta,
            "dip_magnitude_ratio_vs_baseline": dip_mag_ratio,
            "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
            "missing_in_locked_window": missing_locked,
            "adaptive_window_semantics_used": False,
        },
        "stagea_checks": stage_checks,
    }

    summary = run_summary_payload.get("summary") or {}
    matrix = {
        "schema_id": f"p21e_i{experiment_index}_matrix_row_v1",
        "policy_id": f"p21e_i{experiment_index}_matrix_row_policy_v1",
        "row_id": row_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_threshold_closure_slope": slope,
            "spark_softness": spark_softness,
        },
        "dt": {
            "baseline_anchor_first_dip_step": anchor.first_dip_step,
            "baseline_anchor_dip_magnitude": anchor.dip_magnitude,
            "first_dip_step": first_dip_step,
            "dip_first_step": first_dip_step,
            "dip_step_delta_vs_baseline": dip_step_delta,
            "dip_magnitude": dip_magnitude,
            "dip_ratio": dip_magnitude,
            "dip_magnitude_metric_id": "dt_collapse_ratio_baseline_over_min",
            "dip_magnitude_delta_vs_baseline": dip_mag_delta,
            "dip_magnitude_ratio_vs_baseline": dip_mag_ratio,
            "missing_in_locked_window": missing_locked,
            "control_ratio": control.get("dt_collapse_ratio_baseline_over_min"),
            "shift_ratio": shift.get("dt_collapse_ratio_baseline_over_min"),
        },
        "dt_secondary_screening": {
            "locked_window_authoritative": True,
            "adaptive_window_semantics_used": False,
        },
        "spark": {
            "spark_proxy_active_step_fraction": summary.get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": summary.get("spark_proxy_interface_concentration_mean"),
            "identity_proxy_band_ratio_mean": summary.get("identity_proxy_band_ratio_mean"),
        },
        "stagea_checks": {
            "hook_source_authoritative": hook_ok,
            "levela_all_pass": levela_ok,
            "dip_detected": dip_detected,
            "control_negative": control_negative,
            "shift_negative": shift_negative,
            "windows_informative": windows_informative,
        },
        "triage_support": {
            "label_not_assigned_in_e002": experiment_index == 2,
            "label_not_assigned_in_e003": experiment_index == 3,
            "supports_future_labels": [
                "dt-uninformative",
                "spark-sensitive only",
                "dt-informative only",
                "joint-promising",
                "ambiguous",
                "unstable",
            ],
        },
        "stagea_summary_path": str(summary_path.resolve()),
        "row_manifest_path": str(manifest_path.resolve()),
    }
    return stagea, matrix


def _build_row_manifest(*, repo_root: Path, row_id: str, row_root: Path, packet: RowPacket) -> Path:
    required = [
        packet.hook_stream_path,
        packet.dt_summary_paths["dip"],
        packet.dt_summary_paths["control"],
        packet.dt_summary_paths["shift"],
        packet.run_summary_path,
        packet.run_summary_md_path,
        packet.section5_json_path,
        packet.section5_md_path,
        packet.stagea_summary_path,
        packet.matrix_row_path,
    ]
    missing = [str(p.resolve()) for p in required if not p.exists()]
    payload = {
        "schema_id": "p21e_row_manifest_v1",
        "manifest_version_id": "p21e_row_manifest_v1",
        "policy_id": "p21e_row_manifest_policy_v1",
        "row_id": row_id,
        "row_root": str(row_root.resolve()),
        "required_artifacts": [str(p.resolve()) for p in required],
        "artifact_count": len(required),
        "all_required_artifacts_present": len(missing) == 0,
        "secondary_screening_fields": [
            "first_dip_step",
            "dip_step_delta_vs_baseline",
            "dip_magnitude",
            "dip_magnitude_delta_vs_baseline",
            "dip_magnitude_ratio_vs_baseline",
            "missing_in_locked_window",
        ],
        "artifact_hashes": {str(p.resolve()): _sha256(p) for p in required if p.exists()},
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    payload["manifest_hash_sha256"] = _canonical_hash(payload)
    out = row_root / "p21e_row_manifest_v1.json"
    _write_json(out, payload)
    return out


def _md_grid(cell: str, payload: dict[str, Any]) -> str:
    lines = [
        f"# P21E I{'2' if cell == 'cell1' else '3'} {cell} Stage-A Grid Matrix",
        "",
        f"- row_count: `{payload.get('row_count')}`",
        f"- policy_id: `{payload.get('policy_id')}`",
        "",
        "| row_id | fs | tb | first_dip_step | dip_step_delta | dip_mag | windows_informative |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in payload.get("rows") or []:
        if not isinstance(row, dict):
            continue
        dt = row.get("dt") or {}
        knobs = row.get("knobs") or {}
        checks = row.get("stagea_checks") or {}
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row.get("row_id")),
                    _fmt(knobs.get("force_scale")),
                    _fmt(knobs.get("spark_threshold_base")),
                    _fmt(dt.get("first_dip_step")),
                    _fmt(dt.get("dip_step_delta_vs_baseline")),
                    _fmt(dt.get("dip_magnitude")),
                    _fmt(checks.get("windows_informative")),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _md_completeness(payload: dict[str, Any]) -> str:
    lines = [
        "# P21E Stage-A Artifact Completeness",
        "",
        f"- all_pass: `{payload.get('all_pass')}`",
        f"- row_count_expected: `{payload.get('row_count_expected')}`",
        f"- row_count_observed: `{payload.get('row_count_observed')}`",
        "",
        "| row_id | all_required_present | missing_required_count |",
        "| --- | --- | --- |",
    ]
    for row in payload.get("rows") or []:
        if not isinstance(row, dict):
            continue
        lines.append(
            f"| {row.get('row_id')} | {row.get('all_required_present')} | {len(row.get('missing_required') or [])} |"
        )
    lines.append("")
    return "\n".join(lines)


def _md_scheduler(payload: dict[str, Any]) -> str:
    rows = payload.get("rows") or []
    lines = [
        "# P21E Stage-A CUDA Scheduler",
        "",
        f"- policy_id: `{payload.get('policy_id')}`",
        f"- cuda_devices: `{payload.get('cuda_devices')}`",
        f"- max_workers: `{payload.get('max_workers')}`",
        f"- row_count: `{payload.get('row_count')}`",
        "",
        "| row_id | force_scale | threshold_base | cuda_device | row_root |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in rows:
        if not isinstance(row, dict):
            continue
        lines.append(
            "| "
            + " | ".join(
                [
                    str(row.get("row_id")),
                    _fmt(row.get("force_scale")),
                    _fmt(row.get("spark_threshold_base")),
                    _fmt(row.get("cuda_device")),
                    str(row.get("row_root")),
                ]
            )
            + " |"
        )
    lines.append("")
    return "\n".join(lines)


def _build_row_packet(
    *,
    repo_root: Path,
    out_root: Path,
    cell: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    slope: float,
    headless_steps: int,
    snapshot_interval: int,
    cuda_device: str | None,
    anchor: BaselineAnchor,
    experiment_index: int,
) -> RowPacket:
    row_id = f"{cell}-fs{_fmt_id(force_scale)}-tb{_fmt_id(threshold_base)}"
    row_root = out_root / row_id
    row_root.mkdir(parents=True, exist_ok=True)

    run_log = row_root / "run.log"
    env = dict(os.environ)
    env["RC_READBACK_HOOKS"] = "1"
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{force_scale:.2f}"
    if cuda_device is not None:
        env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)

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
        str((row_root / "snapshots").resolve()),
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
        f"{slope:.2f}",
        "--metric-blend",
        "0.05",
        "--k-iso-eps",
        "0.001",
        "--init-mode",
        "field",
        "--init-field",
        str((repo_root / CELL_INIT_FIELDS[cell]).resolve()),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _run(sim_cmd, cwd=row_root, env=env, stdout_path=run_log)

    hook_stream_rel = _extract_hook_stream(run_log)
    hook_stream = _resolve_hook_stream_path(repo_root=repo_root, packet_root=row_root, hook_stream_rel=hook_stream_rel)

    dt_summary_paths: dict[str, Path] = {}
    for family in ("dip", "control", "shift"):
        s0, s1 = CELL_WINDOWS[cell][family]
        out_dir = row_root / f"dt_{family}"
        _run(
            [
                str(repo_root / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_lens.py",
                "analyze-range",
                "--hook-stream",
                _rel(hook_stream, repo_root),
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

    section5_root = row_root / "section5_levela"
    _run(
        [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "build-report",
            "--telemetry-jsonl",
            _rel(hook_stream, repo_root),
            "--out-dir",
            _rel(section5_root, repo_root),
        ],
        cwd=repo_root,
    )
    section5_json = section5_root / "reports" / "v21_section5_levela_diagnostics_v1.json"
    section5_md = section5_root / "reports" / "v21_section5_levela_diagnostics_v1.md"
    section5_payload = _read_json(section5_json)

    run_summary_record = _load_run_summary_record(hook_stream)
    knob_echo = _extract_knob_echo(run_log)
    run_summary_payload = _build_run_summary_payload(
        row_id=row_id,
        hook_stream_rel=hook_stream_rel,
        run_summary_record=run_summary_record,
        knob_echo_payload=knob_echo,
    )
    run_summary_json = row_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    run_summary_md = row_root / "reports" / "v21_run_summary_with_spark_provenance_v1.md"
    _write_json(run_summary_json, run_summary_payload)
    _write_text(run_summary_md, _run_summary_markdown(run_summary_payload))

    dip_payload = _read_json(dt_summary_paths["dip"])
    control_payload = _read_json(dt_summary_paths["control"])
    shift_payload = _read_json(dt_summary_paths["shift"])

    stagea_summary_path = row_root / "reports" / "stageA_summary.json"
    row_manifest_path = row_root / "p21e_row_manifest_v1.json"
    stagea_payload, matrix_payload = _build_stagea_and_matrix(
        experiment_index=experiment_index,
        row_id=row_id,
        force_scale=force_scale,
        threshold_base=threshold_base,
        spark_softness=spark_softness,
        slope=slope,
        dip_summary=dip_payload,
        control_summary=control_payload,
        shift_summary=shift_payload,
        section5_payload=section5_payload,
        run_summary_payload=run_summary_payload,
        anchor=anchor,
        summary_path=stagea_summary_path,
        manifest_path=row_manifest_path,
    )
    matrix_row_path = row_root / "reports" / "matrix_row.json"
    _write_json(stagea_summary_path, stagea_payload)
    _write_json(matrix_row_path, matrix_payload)

    packet = RowPacket(
        row_id=row_id,
        row_root=row_root,
        run_log_path=run_log,
        hook_stream_path=hook_stream,
        run_summary_path=run_summary_json,
        run_summary_md_path=run_summary_md,
        section5_json_path=section5_json,
        section5_md_path=section5_md,
        stagea_summary_path=stagea_summary_path,
        matrix_row_path=matrix_row_path,
        dt_summary_paths=dt_summary_paths,
        stagea_payload=stagea_payload,
        matrix_payload=matrix_payload,
        row_manifest_path=row_manifest_path,
    )

    manifest_path = _build_row_manifest(repo_root=repo_root, row_id=row_id, row_root=row_root, packet=packet)
    packet.row_manifest_path = manifest_path
    packet.matrix_payload["row_manifest_path"] = str(manifest_path.resolve())
    _write_json(packet.matrix_row_path, packet.matrix_payload)
    return packet


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E Stage-A 3x3 grid for one cell (E-002/E-003).")
    ap.add_argument("--cell", choices=["cell1", "cell4"], required=True)
    ap.add_argument("--out-root", required=True)
    ap.add_argument("--baseline-root", default="outputs/p21e/S52-e001-i1-baseline-envelope-2026-03-11-r1")
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--snapshot-interval", type=int, default=100)
    ap.add_argument("--cuda-device", default=None)
    ap.add_argument("--cuda-devices", default="")
    ap.add_argument("--max-workers", type=int, default=0)
    ap.add_argument("--force-scale-values", default="0.00,0.05,0.10")
    ap.add_argument("--threshold-base-values", default="0.45,0.50,0.55")
    ap.add_argument("--spark-softness", type=float, default=0.08)
    ap.add_argument("--spark-threshold-closure-slope", type=float, default=0.35)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    out_root = (repo_root / args.out_root).resolve()
    baseline_root = (repo_root / args.baseline_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {out_root}")
    out_root.mkdir(parents=True, exist_ok=True)

    experiment_index = 2 if args.cell == "cell1" else 3
    experiment_id = "E-002" if args.cell == "cell1" else "E-003"
    iter_id = "I2" if args.cell == "cell1" else "I3"

    force_values = _parse_float_list(args.force_scale_values)
    threshold_values = _parse_float_list(args.threshold_base_values)
    if len(force_values) != 3 or len(threshold_values) != 3:
        raise ValueError("Stage-A runner expects 3 force-scale and 3 threshold-base values")

    anchor = _load_baseline_anchor(baseline_root=baseline_root, cell=args.cell)

    requested_devices = _parse_device_list(str(args.cuda_devices))
    if requested_devices:
        cuda_devices = requested_devices
    elif args.cuda_device is not None:
        cuda_devices = [str(args.cuda_device)]
    else:
        visible = _parse_device_list(str(os.environ.get("CUDA_VISIBLE_DEVICES") or ""))
        cuda_devices = visible if visible else []
    default_workers = len(cuda_devices) if cuda_devices else 1
    max_workers = int(args.max_workers) if int(args.max_workers) > 0 else default_workers
    max_workers = max(1, min(max_workers, len(cuda_devices) if cuda_devices else 1))
    effective_cuda_devices = cuda_devices[:max_workers] if cuda_devices else []

    row_jobs: list[tuple[float, float, str | None]] = []
    device_count = len(effective_cuda_devices)
    for idx_force, force in enumerate(force_values):
        for idx_threshold, threshold in enumerate(threshold_values):
            combo_index = idx_force * len(threshold_values) + idx_threshold
            assigned_device = effective_cuda_devices[combo_index % device_count] if device_count else None
            row_jobs.append((float(force), float(threshold), assigned_device))

    scheduler_rows: list[dict[str, Any]] = []
    for force, threshold, assigned_device in row_jobs:
        row_id = f"{args.cell}-fs{_fmt_id(force)}-tb{_fmt_id(threshold)}"
        scheduler_rows.append(
            {
                "row_id": row_id,
                "force_scale": force,
                "spark_threshold_base": threshold,
                "cuda_device": assigned_device,
                "row_root": str((out_root / row_id).resolve()),
            }
        )

    packets: list[RowPacket] = []
    if effective_cuda_devices and max_workers > 1:
        executor_keys = sorted(set(effective_cuda_devices))
        executors = {key: concurrent.futures.ThreadPoolExecutor(max_workers=1) for key in executor_keys}
        futures: dict[concurrent.futures.Future[RowPacket], tuple[float, float, str | None]] = {}
        try:
            for force, threshold, assigned_device in row_jobs:
                key = str(assigned_device)
                fut = executors[key].submit(
                    _build_row_packet,
                    repo_root=repo_root,
                    out_root=out_root,
                    cell=args.cell,
                    force_scale=float(force),
                    threshold_base=float(threshold),
                    spark_softness=float(args.spark_softness),
                    slope=float(args.spark_threshold_closure_slope),
                    headless_steps=int(args.headless_steps),
                    snapshot_interval=int(args.snapshot_interval),
                    cuda_device=assigned_device,
                    anchor=anchor,
                    experiment_index=experiment_index,
                )
                futures[fut] = (force, threshold, assigned_device)
            for fut in concurrent.futures.as_completed(futures):
                packets.append(fut.result())
        finally:
            for ex in executors.values():
                ex.shutdown(wait=True)
    else:
        fallback_device = effective_cuda_devices[0] if effective_cuda_devices else args.cuda_device
        for force, threshold, assigned_device in row_jobs:
            pkt = _build_row_packet(
                repo_root=repo_root,
                out_root=out_root,
                cell=args.cell,
                force_scale=float(force),
                threshold_base=float(threshold),
                spark_softness=float(args.spark_softness),
                slope=float(args.spark_threshold_closure_slope),
                headless_steps=int(args.headless_steps),
                snapshot_interval=int(args.snapshot_interval),
                cuda_device=assigned_device if assigned_device is not None else fallback_device,
                anchor=anchor,
                experiment_index=experiment_index,
            )
            packets.append(pkt)

    packets.sort(key=lambda p: p.row_id)
    matrix_rows = [p.matrix_payload for p in packets]
    triage_rows = [
        {
            "row_id": r.get("row_id"),
            "force_scale": (r.get("knobs") or {}).get("force_scale"),
            "spark_threshold_base": (r.get("knobs") or {}).get("spark_threshold_base"),
            "first_dip_step": (r.get("dt") or {}).get("first_dip_step"),
            "dip_step_delta_vs_baseline": (r.get("dt") or {}).get("dip_step_delta_vs_baseline"),
            "dip_magnitude": (r.get("dt") or {}).get("dip_magnitude"),
            "dip_magnitude_delta_vs_baseline": (r.get("dt") or {}).get("dip_magnitude_delta_vs_baseline"),
            "dip_magnitude_ratio_vs_baseline": (r.get("dt") or {}).get("dip_magnitude_ratio_vs_baseline"),
            "missing_in_locked_window": (r.get("dt") or {}).get("missing_in_locked_window"),
            "dip_detected": (r.get("stagea_checks") or {}).get("dip_detected"),
            "control_negative": (r.get("stagea_checks") or {}).get("control_negative"),
            "shift_negative": (r.get("stagea_checks") or {}).get("shift_negative"),
            "windows_informative": (r.get("stagea_checks") or {}).get("windows_informative"),
            "spark_proxy_active_step_fraction": (r.get("spark") or {}).get("spark_proxy_active_step_fraction"),
            "spark_proxy_interface_concentration_mean": (r.get("spark") or {}).get("spark_proxy_interface_concentration_mean"),
            "identity_proxy_band_ratio_mean": (r.get("spark") or {}).get("identity_proxy_band_ratio_mean"),
        }
        for r in matrix_rows
    ]

    completeness_rows: list[dict[str, Any]] = []
    all_rows_complete = True
    for p in packets:
        row_manifest = _read_json(p.row_manifest_path)
        stage_checks = (p.stagea_payload.get("stagea_checks") or {})
        row_missing = [] if bool(row_manifest.get("all_required_artifacts_present")) else list(
            row_manifest.get("required_artifacts") or []
        )
        row_ok = bool(row_manifest.get("all_required_artifacts_present"))
        completeness_rows.append(
            {
                "row_id": p.row_id,
                "all_required_present": row_ok,
                "missing_required": row_missing,
                "dip_localization_recorded": bool(stage_checks.get("dip_localization_recorded")),
                "dip_step_drift_recorded": bool(stage_checks.get("dip_step_drift_recorded")),
                "dip_magnitude_recorded": bool(stage_checks.get("dip_magnitude_recorded")),
                "missing_in_locked_window_recorded": bool(stage_checks.get("missing_in_locked_window_recorded")),
            }
        )
        all_rows_complete = all_rows_complete and row_ok

    reports = out_root / "reports"
    reports.mkdir(parents=True, exist_ok=True)

    grid_policy = f"p21e_i{experiment_index}_{args.cell}_grid_matrix_policy_v1"
    triage_policy = f"p21e_i{experiment_index}_{args.cell}_triage_ready_table_policy_v1"
    complete_policy = f"p21e_i{experiment_index}_{args.cell}_artifact_completeness_policy_v1"

    grid_json = reports / f"p21e_i{experiment_index}_{args.cell}_grid_matrix_v1.json"
    grid_md = reports / f"p21e_i{experiment_index}_{args.cell}_grid_matrix_v1.md"
    triage_json = reports / f"p21e_i{experiment_index}_{args.cell}_triage_ready_table_v1.json"
    triage_csv = reports / f"p21e_i{experiment_index}_{args.cell}_triage_ready_table_v1.csv"
    complete_json = reports / f"p21e_i{experiment_index}_{args.cell}_artifact_completeness_v1.json"
    complete_md = reports / f"p21e_i{experiment_index}_{args.cell}_artifact_completeness_v1.md"
    scheduler_json = reports / f"p21e_i{experiment_index}_{args.cell}_scheduler_device_assignment_table_v1.json"
    scheduler_csv = reports / f"p21e_i{experiment_index}_{args.cell}_scheduler_device_assignment_table_v1.csv"
    scheduler_md = reports / f"p21e_i{experiment_index}_{args.cell}_scheduler_device_assignment_table_v1.md"

    grid_payload = {
        "schema_id": f"p21e_i{experiment_index}_{args.cell}_grid_matrix_v1",
        "policy_id": grid_policy,
        "experiment_id": experiment_id,
        "generated_at_utc": _now_utc(),
        "row_count": len(matrix_rows),
        "baseline_reference": {
            "anchor_first_dip_step": anchor.first_dip_step,
            "anchor_dip_magnitude": anchor.dip_magnitude,
            "anchor_dip_metric_id": "dt_collapse_ratio_baseline_over_min",
            "source_path": str(anchor.source_path.resolve()),
        },
        "rows": matrix_rows,
    }
    _write_json(grid_json, grid_payload)
    _write_text(grid_md, _md_grid(args.cell, grid_payload))

    triage_payload = {
        "schema_id": f"p21e_i{experiment_index}_{args.cell}_triage_ready_table_v1",
        "policy_id": triage_policy,
        "row_count": len(triage_rows),
        "baseline_reference": {
            "anchor_first_dip_step": anchor.first_dip_step,
            "anchor_dip_magnitude": anchor.dip_magnitude,
            "anchor_dip_metric_id": "dt_collapse_ratio_baseline_over_min",
        },
        "labels_supported_not_assigned": [
            "dt-uninformative",
            "spark-sensitive only",
            "dt-informative only",
            "joint-promising",
            "ambiguous",
            "unstable",
        ],
        "rows": triage_rows,
    }
    _write_json(triage_json, triage_payload)
    _write_csv(triage_csv, triage_rows)

    complete_payload = {
        "schema_id": f"p21e_i{experiment_index}_{args.cell}_artifact_completeness_v1",
        "policy_id": complete_policy,
        "row_count_expected": len(force_values) * len(threshold_values),
        "row_count_observed": len(packets),
        "all_rows_present": len(packets) == len(force_values) * len(threshold_values),
        "all_rows_complete": all_rows_complete,
        "dip_localization_recorded_for_all_rows": all(bool(r["dip_localization_recorded"]) for r in completeness_rows),
        "dip_step_drift_recorded_for_all_rows": all(bool(r["dip_step_drift_recorded"]) for r in completeness_rows),
        "dip_magnitude_recorded_for_all_rows": all(bool(r["dip_magnitude_recorded"]) for r in completeness_rows),
        "missing_in_locked_window_recorded_for_all_rows": all(
            bool(r["missing_in_locked_window_recorded"]) for r in completeness_rows
        ),
        "rows": completeness_rows,
    }
    complete_payload["all_pass"] = bool(
        complete_payload["all_rows_present"]
        and complete_payload["all_rows_complete"]
        and complete_payload["dip_localization_recorded_for_all_rows"]
        and complete_payload["dip_step_drift_recorded_for_all_rows"]
        and complete_payload["dip_magnitude_recorded_for_all_rows"]
        and complete_payload["missing_in_locked_window_recorded_for_all_rows"]
    )
    _write_json(complete_json, complete_payload)
    _write_text(complete_md, _md_completeness(complete_payload))

    scheduler_payload = {
        "schema_id": f"p21e_i{experiment_index}_{args.cell}_scheduler_device_assignment_table_v1",
        "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
        "row_count": len(scheduler_rows),
        "cuda_devices": effective_cuda_devices,
        "max_workers": max_workers,
        "rows": sorted(scheduler_rows, key=lambda r: str(r["row_id"])),
    }
    _write_json(scheduler_json, scheduler_payload)
    _write_csv(scheduler_csv, scheduler_payload["rows"])
    _write_text(scheduler_md, _md_scheduler(scheduler_payload))

    declared_artifacts = [
        grid_json,
        grid_md,
        triage_json,
        triage_csv,
        complete_json,
        complete_md,
        scheduler_json,
        scheduler_csv,
        scheduler_md,
        *[p.row_manifest_path for p in packets],
    ]

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "generated_at_utc": _now_utc(),
        "experiment_id": experiment_id,
        "iteration_context": [iter_id],
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            "simulations/active/simulation-v21-cuda.py",
            "experiments/scripts/v20_dt_collapse_lens.py",
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "experiments/papers/21E-PehnomenonolgyExperiments.md",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared_artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in declared_artifacts if p.exists()},
        "row_ids": [p.row_id for p in packets],
        "row_manifest_count": len(packets),
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
        "repo_git_rev": _git_rev(repo_root),
        "repo_dirty": _git_dirty(repo_root),
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    root_manifest["manifest_hash_sha256"] = _canonical_hash(root_manifest)
    _write_json(out_root / "p21e_root_manifest_v1.json", root_manifest)

    print(
        json.dumps(
            {
                "status": "ok",
                "cell": args.cell,
                "row_count": len(packets),
                "all_pass": complete_payload["all_pass"],
                "out_root": str(out_root),
                "manifest": str(out_root / "p21e_root_manifest_v1.json"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
