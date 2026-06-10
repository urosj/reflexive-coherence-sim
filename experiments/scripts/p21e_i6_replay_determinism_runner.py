#!/usr/bin/env python3
"""Run P21E E-006 I6 replay determinism + consumer compatibility.

Execution shape (locked):
- 1 experiment root
- 6 region roots
- 12 rerun roots (r1/r2)
- 24 cell packet roots (2 cells per rerun)
"""

from __future__ import annotations

import argparse
import concurrent.futures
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

RERUN_IDS = ("r1", "r2")
STATUS_STABLE = "stable"
STATUS_AMBIGUOUS = "ambiguous"
STATUS_UNSTABLE = "unstable"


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


def _parse_cuda_devices(raw: str) -> list[str]:
    values = [x.strip() for x in raw.split(",") if x.strip()]
    return values


def _parse_region_id(region_id: str) -> tuple[float, float]:
    m = re.match(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)$", region_id)
    if m is None:
        raise ValueError(f"Invalid region_id format: {region_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    return fs, tb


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
    rerun_manifest_path: Path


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
            "spark_threshold_closure_slope": 0.35,
            "spark_softness": 0.08,
        },
        "windows": {"dip": dip, "control": control, "shift": shift},
        "dt_secondary_screening": dt_secondary,
        "stagea_checks": stagea_checks,
    }

    summary = run_summary_payload.get("summary") or {}
    matrix_payload = {
        "schema_id": "p21e_i6_matrix_row_v1",
        "policy_id": "p21e_i6_matrix_row_policy_v1",
        "row_id": row_id,
        "knobs": {
            "force_scale": force_scale,
            "spark_threshold_base": threshold_base,
            "spark_threshold_closure_slope": 0.35,
            "spark_softness": 0.08,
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
        "schema_id": "p21e_i6_dt_context_cell_report_v1",
        "policy_id": "p21e_i6_consumer_replay_policy_v1",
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
        if str(payload.get("schema_id") or "") != "p21e_i6_dt_context_cell_report_v1":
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
    rerun_id: str,
    cell_id: str,
    fs: float,
    tb: float,
    out_root: Path,
    baseline_anchor: BaselineAnchor,
    headless_steps: int,
    snapshot_interval: int,
    cuda_device: str | None = None,
) -> CellPacket:
    packet_root = out_root / region_id / rerun_id / cell_id
    packet_root.mkdir(parents=True, exist_ok=True)
    run_log_path = packet_root / "run.log"
    row_id = f"{cell_id}-{region_id}-{rerun_id}"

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
        "0.08",
        "--spark-threshold-base",
        f"{tb:.2f}",
        "--spark-threshold-closure-slope",
        "0.35",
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
    env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{fs:.2f}"
    if cuda_device is not None:
        env["CUDA_VISIBLE_DEVICES"] = cuda_device
    _run(sim_cmd, cwd=packet_root, env=env, stdout_path=run_log_path)

    hook_stream_rel = _extract_hook_stream(run_log_path)
    hook_candidate = Path(hook_stream_rel)
    if hook_candidate.is_absolute():
        hook_stream_path = hook_candidate.resolve()
    else:
        # Simulator can emit hook paths relative to packet cwd or repo root.
        hook_from_packet = (packet_root / hook_candidate).resolve()
        hook_from_repo = (repo_root / hook_candidate).resolve()
        hook_stream_path = hook_from_packet if hook_from_packet.exists() else hook_from_repo
    if not hook_stream_path.exists():
        raise FileNotFoundError(f"Hook stream path from run.log does not exist: {hook_stream_path}")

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
        force_scale=fs,
        threshold_base=tb,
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


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E E-006 I6 replay determinism + consumer compatibility.")
    ap.add_argument(
        "--e005-root",
        default="outputs/p21e/S65-e005-i5-stageb-promoted-dossiers-2026-03-11-r1",
        help="Authoritative E-005 root.",
    )
    ap.add_argument("--out-root", required=True, help="I6 output root.")
    ap.add_argument("--offsets", default="-20,-10,0,10,20", help="Local-window offsets for route-B stability.")
    ap.add_argument("--bootstrap-resamples", type=int, default=800)
    ap.add_argument("--permutation-resamples", type=int, default=800)
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--snapshot-interval", type=int, default=350)
    ap.add_argument(
        "--cuda-devices",
        default="",
        help="Comma-separated CUDA devices for packet assignment (round-robin).",
    )
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    e005_root = (repo_root / args.e005_root).resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    offsets = [int(x.strip()) for x in str(args.offsets).split(",") if x.strip()]
    if 0 not in offsets:
        raise ValueError("offsets must include 0")
    cuda_devices = _parse_cuda_devices(str(args.cuda_devices))

    e005_status = _read_json(e005_root / "reports" / "p21e_i5_stageb_status_table_v1.json")
    promoted_region_ids = []
    for row_any in e005_status.get("rows") or []:
        if not isinstance(row_any, dict):
            continue
        if str(row_any.get("region_status") or "") == STATUS_STABLE:
            promoted_region_ids.append(str(row_any.get("region_id") or ""))
    promoted_region_ids = sorted({r for r in promoted_region_ids if r}, key=lambda r: _parse_region_id(r))
    if not promoted_region_ids:
        raise ValueError("No stable/promoted region ids found in E-005 status table.")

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
    _ = _read_json(s93e_path)  # source audit parity

    region_manifest_paths: list[Path] = []
    rerun_manifest_paths: list[Path] = []
    cell_manifest_paths: list[Path] = []

    determinism_rows: list[dict[str, Any]] = []
    consumer_rows: list[dict[str, Any]] = []
    status_rows: list[dict[str, Any]] = []
    cuda_assignment_rows: list[dict[str, Any]] = []

    region_cell_device_map: dict[str, dict[str, str | None]] = {}
    for region_index, region_id in enumerate(promoted_region_ids):
        fs, tb = _parse_region_id(region_id)
        cell_cuda_devices: dict[str, str | None] = {"cell1": None, "cell4": None}
        if cuda_devices:
            if len(cuda_devices) == 1:
                cell_cuda_devices = {"cell1": cuda_devices[0], "cell4": cuda_devices[0]}
            else:
                base = (2 * region_index) % len(cuda_devices)
                cell_cuda_devices = {
                    "cell1": cuda_devices[base],
                    "cell4": cuda_devices[(base + 1) % len(cuda_devices)],
                }
        region_cell_device_map[region_id] = cell_cuda_devices
        cuda_assignment_rows.append(
            {
                "region_id": region_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "cell1_cuda_device": cell_cuda_devices["cell1"],
                "cell4_cuda_device": cell_cuda_devices["cell4"],
            }
        )

    packet_results: dict[tuple[str, str, str], CellPacket] = {}
    if cuda_devices:
        executor_keys = sorted(set(cuda_devices))
    else:
        executor_keys = ["__default__"]
    executors = {key: concurrent.futures.ThreadPoolExecutor(max_workers=1) for key in executor_keys}
    packet_futures: dict[concurrent.futures.Future[CellPacket], tuple[str, str, str]] = {}
    try:
        for region_id in promoted_region_ids:
            fs, tb = _parse_region_id(region_id)
            cell_cuda_devices = region_cell_device_map[region_id]
            for rerun_id in RERUN_IDS:
                for cell_id in ("cell1", "cell4"):
                    assigned_device = cell_cuda_devices[cell_id]
                    executor_key = assigned_device if assigned_device is not None else "__default__"
                    future = executors[executor_key].submit(
                        _build_cell_packet,
                        repo_root=repo_root,
                        region_id=region_id,
                        rerun_id=rerun_id,
                        cell_id=cell_id,
                        fs=fs,
                        tb=tb,
                        out_root=out_root,
                        baseline_anchor=baselines[cell_id],
                        headless_steps=int(args.headless_steps),
                        snapshot_interval=int(args.snapshot_interval),
                        cuda_device=assigned_device,
                    )
                    packet_futures[future] = (region_id, rerun_id, cell_id)
        for future in concurrent.futures.as_completed(packet_futures):
            region_id, rerun_id, cell_id = packet_futures[future]
            packet_results[(region_id, rerun_id, cell_id)] = future.result()
    finally:
        for executor in executors.values():
            executor.shutdown(wait=True)

    for region_index, region_id in enumerate(promoted_region_ids):
        fs, tb = _parse_region_id(region_id)
        cell_cuda_devices = region_cell_device_map[region_id]
        region_root = out_root / region_id
        region_reports = region_root / "reports"
        region_reports.mkdir(parents=True, exist_ok=True)

        rerun_map: dict[str, RerunArtifacts] = {}
        for rerun_id in RERUN_IDS:
            rerun_root = region_root / rerun_id
            rerun_root.mkdir(parents=True, exist_ok=True)

            cell_packets = {
                cell_id: packet_results[(region_id, rerun_id, cell_id)] for cell_id in ("cell1", "cell4")
            }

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
                            / f"v21-gic-dt-collapse-r6-{cell_id}-{family}-{s0}-{s1}-e006-{region_id}-{rerun_id}"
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
                    "p21e_i6_consumer_replay_policy_v1",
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
                    "p21e_i6_consumer_replay_policy_v1",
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
                    str(int(args.bootstrap_resamples)),
                    "--permutation-resamples",
                    str(int(args.permutation_resamples)),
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
            for cell_id in ("cell1", "cell4"):
                cell_reports = cell_packets[cell_id].packet_root / "reports"
                context_path = cell_reports / "p21e_i6_dt_context_cell_report_v1.json"
                context_payloads[cell_id] = _build_context_report(
                    cell_id=cell_id,
                    context_by_cell=context_by_cell,
                    context_summary=context_summary,
                    context_inputs=context_inputs,
                    out_path=context_path,
                    repo_root=repo_root,
                )
                context_paths[cell_id] = context_path

            for cell_id in ("cell1", "cell4"):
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

                compact_payload = {
                    "schema_id": "p21e_i6_compact_cell_summary_v1",
                    "policy_id": "p21e_i6_region_replay_policy_v1",
                    "generated_at_utc": _now_utc(),
                    "region_id": region_id,
                    "rerun_id": rerun_id,
                    "cell_id": cell_id,
                    "row_id": cell_packets[cell_id].row_id,
                    "dt": cell_packets[cell_id].matrix_payload.get("dt"),
                    "spark": cell_packets[cell_id].matrix_payload.get("spark"),
                    "stagea_checks": cell_packets[cell_id].stagea_payload.get("stagea_checks"),
                    "section6_all_pass": bool((_read_json(cell_packets[cell_id].section6_path).get("section11_checks") or {}).get("all_pass")),
                    "non_promotion": True,
                }
                _write_json(cell_packets[cell_id].packet_root / "reports" / "p21e_i6_compact_cell_summary_v1.json", compact_payload)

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
                    cell_packets[cell_id].packet_root / "reports" / "p21e_i6_compact_cell_summary_v1.json",
                ]
                missing = [_rel(Path(p), repo_root) for p in required if not Path(p).exists()]
                manifest = {
                    "schema_id": "p21e_i6_cell_packet_manifest_v1",
                    "manifest_version_id": "p21e_i6_cell_packet_manifest_v1",
                    "policy_id": "p21e_i6_region_replay_policy_v1",
                    "generated_at_utc": _now_utc(),
                    "region_id": region_id,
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
                cell_manifest_path = cell_packets[cell_id].packet_root / "p21e_i6_cell_packet_manifest_v1.json"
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
                "schema_id": "p21e_i6_consumer_replay_rerun_summary_v1",
                "policy_id": "p21e_i6_consumer_replay_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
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
            rerun_consumer_path = rerun_root / "reports" / "p21e_i6_consumer_replay_rerun_summary_v1.json"
            _write_json(rerun_consumer_path, rerun_consumer_payload)
            _write_text(
                rerun_root / "reports" / "p21e_i6_consumer_replay_rerun_summary_v1.md",
                "\n".join(
                    [
                        "# P21E I6 Rerun Consumer Replay Summary",
                        "",
                        f"- region_id: `{region_id}`",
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
                rerun_root / "cell1" / "p21e_i6_cell_packet_manifest_v1.json",
                rerun_root / "cell4" / "p21e_i6_cell_packet_manifest_v1.json",
            ]
            rerun_missing = [_rel(p, repo_root) for p in rerun_required if not p.exists()]
            rerun_manifest = {
                "schema_id": "p21e_i6_rerun_manifest_v1",
                "manifest_version_id": "p21e_i6_rerun_manifest_v1",
                "policy_id": "p21e_i6_region_replay_policy_v1",
                "generated_at_utc": _now_utc(),
                "region_id": region_id,
                "rerun_id": rerun_id,
                "required_artifacts": [_rel(p, repo_root) for p in rerun_required],
                "missing_artifacts": sorted(rerun_missing),
                "all_required_artifacts_present": len(rerun_missing) == 0,
                "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in rerun_required if p.exists()},
                "consumer_all_pass": consumer_all_pass,
                "scope": {"lane": "explore_only", "non_promotion": True},
            }
            rerun_manifest["manifest_hash_sha256"] = _canonical_hash(rerun_manifest)
            rerun_manifest_path = rerun_root / "p21e_i6_rerun_manifest_v1.json"
            _write_json(rerun_manifest_path, rerun_manifest)
            rerun_manifest_paths.append(rerun_manifest_path)

            rerun_map[rerun_id] = RerunArtifacts(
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
                    "projection_id": "p21e_i6_determinism_projection_policy_v1",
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

        if (not all_manifest_present) or (not determinism_pass) or (not consumer_compatible):
            region_status = STATUS_UNSTABLE
        elif ambiguous_consumers:
            region_status = STATUS_AMBIGUOUS
        else:
            region_status = STATUS_STABLE

        region_determinism_payload = {
            "schema_id": "p21e_i6_region_determinism_projection_v1",
            "policy_id": "p21e_i6_determinism_projection_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "projection_contract_id": "p21e_i6_determinism_projection_policy_v1",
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
        }
        determinism_json = region_reports / "p21e_i6_region_determinism_projection_v1.json"
        _write_json(determinism_json, region_determinism_payload)
        _write_markdown_table(
            region_reports / "p21e_i6_region_determinism_projection_v1.md",
            "P21E I6 Region Determinism Projection",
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

        consumer_payload = {
            "schema_id": "p21e_i6_region_consumer_replay_report_v1",
            "policy_id": "p21e_i6_consumer_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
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
        }
        consumer_json = region_reports / "p21e_i6_region_consumer_replay_report_v1.json"
        _write_json(consumer_json, consumer_payload)
        _write_markdown_table(
            region_reports / "p21e_i6_region_consumer_replay_report_v1.md",
            "P21E I6 Region Consumer Replay",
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

        rerun_comparison_rows = []
        for cell_id in ("cell1", "cell4"):
            c1 = r1.cell_packets[cell_id].matrix_payload.get("dt") or {}
            c2 = r2.cell_packets[cell_id].matrix_payload.get("dt") or {}
            rerun_comparison_rows.append(
                {
                    "cell_id": cell_id,
                    "r1_first_dip_step": c1.get("first_dip_step"),
                    "r2_first_dip_step": c2.get("first_dip_step"),
                    "r1_dip_magnitude": c1.get("dip_magnitude"),
                    "r2_dip_magnitude": c2.get("dip_magnitude"),
                    "first_dip_step_diff_r2_minus_r1": (
                        None
                        if c1.get("first_dip_step") is None or c2.get("first_dip_step") is None
                        else int(c2.get("first_dip_step")) - int(c1.get("first_dip_step"))
                    ),
                    "dip_magnitude_diff_r2_minus_r1": (
                        None
                        if c1.get("dip_magnitude") is None or c2.get("dip_magnitude") is None
                        else float(c2.get("dip_magnitude")) - float(c1.get("dip_magnitude"))
                    ),
                }
            )
        rerun_comparison_payload = {
            "schema_id": "p21e_i6_region_rerun_comparison_v1",
            "policy_id": "p21e_i6_region_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "rows": rerun_comparison_rows,
            "cross_cell_r1": {
                "dip_step_gap_cell1_minus_cell4": (
                    None
                    if (r1.cell_packets["cell1"].matrix_payload.get("dt") or {}).get("first_dip_step") is None
                    or (r1.cell_packets["cell4"].matrix_payload.get("dt") or {}).get("first_dip_step") is None
                    else int((r1.cell_packets["cell1"].matrix_payload.get("dt") or {}).get("first_dip_step"))
                    - int((r1.cell_packets["cell4"].matrix_payload.get("dt") or {}).get("first_dip_step"))
                )
            },
            "cross_cell_r2": {
                "dip_step_gap_cell1_minus_cell4": (
                    None
                    if (r2.cell_packets["cell1"].matrix_payload.get("dt") or {}).get("first_dip_step") is None
                    or (r2.cell_packets["cell4"].matrix_payload.get("dt") or {}).get("first_dip_step") is None
                    else int((r2.cell_packets["cell1"].matrix_payload.get("dt") or {}).get("first_dip_step"))
                    - int((r2.cell_packets["cell4"].matrix_payload.get("dt") or {}).get("first_dip_step"))
                )
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        rerun_comparison_json = region_reports / "p21e_i6_region_rerun_comparison_v1.json"
        _write_json(rerun_comparison_json, rerun_comparison_payload)
        _write_markdown_table(
            region_reports / "p21e_i6_region_rerun_comparison_v1.md",
            "P21E I6 Region Rerun Comparison",
            ["cell", "r1_first_dip_step", "r2_first_dip_step", "r1_dip_mag", "r2_dip_mag"],
            [
                [
                    str(r.get("cell_id")),
                    _fmt_num(r.get("r1_first_dip_step")),
                    _fmt_num(r.get("r2_first_dip_step")),
                    _fmt_num(r.get("r1_dip_magnitude")),
                    _fmt_num(r.get("r2_dip_magnitude")),
                ]
                for r in rerun_comparison_rows
            ],
        )

        region_status_payload = {
            "schema_id": "p21e_i6_region_status_summary_v1",
            "policy_id": "p21e_i6_region_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "determinism_pass": determinism_pass,
            "consumer_compatible": consumer_compatible,
            "ambiguous_replay_differences": sorted(ambiguous_consumers),
            "status": region_status,
            "definitions": {
                "determinism_pass": "semantic no-diff on declared projection",
                "consumer_compatible": "declared replay consumers succeed on fresh outputs",
                "ambiguous": "complete packets with unclassified replay differences",
                "unstable": "incomplete packets, declared semantic drift, or hard consumer failure",
            },
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_status_json = region_reports / "p21e_i6_region_status_summary_v1.json"
        _write_json(region_status_json, region_status_payload)
        _write_text(
            region_reports / "p21e_i6_region_status_summary_v1.md",
            "\n".join(
                [
                    "# P21E I6 Region Status Summary",
                    "",
                    f"- region_id: `{region_id}`",
                    f"- determinism_pass: `{determinism_pass}`",
                    f"- consumer_compatible: `{consumer_compatible}`",
                    f"- status: `{region_status}`",
                    f"- ambiguous_replay_differences: `{sorted(ambiguous_consumers)}`",
                    "",
                ]
            ),
        )

        region_required = [
            determinism_json,
            consumer_json,
            rerun_comparison_json,
            region_status_json,
            r1.rerun_manifest_path,
            r2.rerun_manifest_path,
        ]
        region_missing = [_rel(p, repo_root) for p in region_required if not p.exists()]
        region_manifest = {
            "schema_id": "p21e_i6_region_manifest_v1",
            "manifest_version_id": "p21e_i6_region_manifest_v1",
            "policy_id": "p21e_i6_region_replay_policy_v1",
            "generated_at_utc": _now_utc(),
            "region_id": region_id,
            "required_artifacts": [_rel(p, repo_root) for p in region_required],
            "missing_artifacts": sorted(region_missing),
            "all_required_artifacts_present": len(region_missing) == 0,
            "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in region_required if p.exists()},
            "determinism_pass": determinism_pass,
            "consumer_compatible": consumer_compatible,
            "status": region_status,
            "scope": {"lane": "explore_only", "non_promotion": True},
        }
        region_manifest["manifest_hash_sha256"] = _canonical_hash(region_manifest)
        region_manifest_path = region_root / "p21e_i6_region_manifest_v1.json"
        _write_json(region_manifest_path, region_manifest)
        region_manifest_paths.append(region_manifest_path)

        determinism_rows.append(
            {
                "region_id": region_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "determinism_pass": determinism_pass,
                "failing_cells": ",".join(failing_cells),
                "status": region_status,
            }
        )
        consumer_rows.append(
            {
                "region_id": region_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "consumer_compatible": consumer_compatible,
                "ambiguous_replay_differences": ",".join(sorted(ambiguous_consumers)),
                "status": region_status,
            }
        )
        status_rows.append(
            {
                "region_id": region_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "determinism_pass": determinism_pass,
                "consumer_compatible": consumer_compatible,
                "status": region_status,
            }
        )

    determinism_rows.sort(key=lambda r: (r["force_scale"], r["spark_threshold_base"]))
    consumer_rows.sort(key=lambda r: (r["force_scale"], r["spark_threshold_base"]))
    status_rows.sort(key=lambda r: (r["force_scale"], r["spark_threshold_base"]))

    det_payload = {
        "schema_id": "p21e_i6_determinism_summary_table_v1",
        "policy_id": "p21e_i6_determinism_projection_policy_v1",
        "generated_at_utc": _now_utc(),
        "row_count": len(determinism_rows),
        "rows": determinism_rows,
        "determinism_pass_count": sum(1 for r in determinism_rows if bool(r["determinism_pass"])),
    }
    _write_json(reports_root / "p21e_i6_determinism_summary_table_v1.json", det_payload)
    _write_csv(reports_root / "p21e_i6_determinism_summary_table_v1.csv", determinism_rows)
    _write_markdown_table(
        reports_root / "p21e_i6_determinism_summary_table_v1.md",
        "P21E I6 Determinism Summary Table",
        ["region", "force_scale", "threshold_base", "determinism_pass", "failing_cells", "status"],
        [
            [
                str(r["region_id"]),
                _fmt_num(r["force_scale"]),
                _fmt_num(r["spark_threshold_base"]),
                str(r["determinism_pass"]),
                str(r["failing_cells"]),
                str(r["status"]),
            ]
            for r in determinism_rows
        ],
    )

    consumer_payload = {
        "schema_id": "p21e_i6_consumer_compatibility_summary_table_v1",
        "policy_id": "p21e_i6_consumer_replay_policy_v1",
        "generated_at_utc": _now_utc(),
        "row_count": len(consumer_rows),
        "rows": consumer_rows,
        "consumer_compatible_count": sum(1 for r in consumer_rows if bool(r["consumer_compatible"])),
    }
    _write_json(reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.json", consumer_payload)
    _write_csv(reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.csv", consumer_rows)
    _write_markdown_table(
        reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.md",
        "P21E I6 Consumer Compatibility Summary Table",
        ["region", "force_scale", "threshold_base", "consumer_compatible", "ambiguous_diffs", "status"],
        [
            [
                str(r["region_id"]),
                _fmt_num(r["force_scale"]),
                _fmt_num(r["spark_threshold_base"]),
                str(r["consumer_compatible"]),
                str(r["ambiguous_replay_differences"]),
                str(r["status"]),
            ]
            for r in consumer_rows
        ],
    )

    cuda_assignment_payload = {
        "schema_id": "p21e_i6_cuda_assignment_table_v1",
        "policy_id": "p21e_i6_cuda_assignment_policy_v1",
        "generated_at_utc": _now_utc(),
        "input_cuda_devices": cuda_devices,
        "row_count": len(cuda_assignment_rows),
        "rows": cuda_assignment_rows,
    }
    _write_json(reports_root / "p21e_i6_cuda_assignment_table_v1.json", cuda_assignment_payload)
    _write_csv(reports_root / "p21e_i6_cuda_assignment_table_v1.csv", cuda_assignment_rows)
    _write_markdown_table(
        reports_root / "p21e_i6_cuda_assignment_table_v1.md",
        "P21E I6 CUDA Assignment Table",
        ["region", "force_scale", "threshold_base", "cell1_cuda_device", "cell4_cuda_device"],
        [
            [
                str(r["region_id"]),
                _fmt_num(r["force_scale"]),
                _fmt_num(r["spark_threshold_base"]),
                str(r["cell1_cuda_device"]),
                str(r["cell4_cuda_device"]),
            ]
            for r in cuda_assignment_rows
        ],
    )

    completeness_rows: list[dict[str, Any]] = []
    for manifest_path in region_manifest_paths + rerun_manifest_paths + cell_manifest_paths:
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
    for region_id in promoted_region_ids:
        for rerun_id in RERUN_IDS:
            for cell_id in ("cell1", "cell4"):
                run_summary_path = out_root / region_id / rerun_id / cell_id / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
                payload = _read_json(run_summary_path)
                sim_device = str(((payload.get("summary") or {}).get("sim_device")) or "")
                sim_cuda_rows.append(
                    {
                        "region_id": region_id,
                        "rerun_id": rerun_id,
                        "cell_id": cell_id,
                        "sim_device": sim_device,
                        "sim_device_is_cuda": sim_device == "cuda",
                    }
                )
    sim_cuda_all = all(bool(r["sim_device_is_cuda"]) for r in sim_cuda_rows)

    completeness_payload = {
        "schema_id": "p21e_i6_packet_completeness_report_v1",
        "policy_id": "p21e_i6_region_replay_policy_v1",
        "generated_at_utc": _now_utc(),
        "all_pass": completeness_all_pass,
        "region_count_expected": len(promoted_region_ids),
        "region_count_observed": len(region_manifest_paths),
        "rerun_count_expected": len(promoted_region_ids) * 2,
        "rerun_count_observed": len(rerun_manifest_paths),
        "cell_packet_count_expected": len(promoted_region_ids) * 2 * 2,
        "cell_packet_count_observed": len(cell_manifest_paths),
        "sim_device_cuda_all_pass": sim_cuda_all,
        "cuda_assignment_row_count": len(cuda_assignment_rows),
        "rows": completeness_rows,
    }
    _write_json(reports_root / "p21e_i6_packet_completeness_report_v1.json", completeness_payload)
    _write_text(
        reports_root / "p21e_i6_packet_completeness_report_v1.md",
        "\n".join(
            [
                "# P21E I6 Packet Completeness Report",
                "",
                f"- all_pass: `{completeness_all_pass}`",
                f"- region_count_expected: `{len(promoted_region_ids)}`",
                f"- region_count_observed: `{len(region_manifest_paths)}`",
                f"- rerun_count_expected: `{len(promoted_region_ids) * 2}`",
                f"- rerun_count_observed: `{len(rerun_manifest_paths)}`",
                f"- cell_packet_count_expected: `{len(promoted_region_ids) * 4}`",
                f"- cell_packet_count_observed: `{len(cell_manifest_paths)}`",
                f"- sim_device_cuda_all_pass: `{sim_cuda_all}`",
                "",
            ]
        ),
    )

    declared_root_artifacts = [
        reports_root / "p21e_i6_packet_completeness_report_v1.json",
        reports_root / "p21e_i6_packet_completeness_report_v1.md",
        reports_root / "p21e_i6_determinism_summary_table_v1.json",
        reports_root / "p21e_i6_determinism_summary_table_v1.csv",
        reports_root / "p21e_i6_determinism_summary_table_v1.md",
        reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.json",
        reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.csv",
        reports_root / "p21e_i6_consumer_compatibility_summary_table_v1.md",
        reports_root / "p21e_i6_cuda_assignment_table_v1.json",
        reports_root / "p21e_i6_cuda_assignment_table_v1.csv",
        reports_root / "p21e_i6_cuda_assignment_table_v1.md",
    ] + region_manifest_paths + rerun_manifest_paths + cell_manifest_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-006",
        "iteration_context": ["I6"],
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "claim_surface_change_allowed": False,
            "non_promotion": True,
        },
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(e005_root / "reports" / "p21e_i5_stageb_status_table_v1.json", repo_root),
            _rel(Path(BASELINE_DIP_PATHS["cell1"]).resolve() if Path(BASELINE_DIP_PATHS["cell1"]).is_absolute() else (repo_root / BASELINE_DIP_PATHS["cell1"]).resolve(), repo_root),
            _rel(Path(BASELINE_DIP_PATHS["cell4"]).resolve() if Path(BASELINE_DIP_PATHS["cell4"]).is_absolute() else (repo_root / BASELINE_DIP_PATHS["cell4"]).resolve(), repo_root),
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
                "region_count": len(promoted_region_ids),
                "rerun_count": len(promoted_region_ids) * 2,
                "cell_packet_count": len(promoted_region_ids) * 4,
                "determinism_pass_count": det_payload["determinism_pass_count"],
                "consumer_compatible_count": consumer_payload["consumer_compatible_count"],
                "stable_count": sum(1 for r in status_rows if r["status"] == STATUS_STABLE),
                "ambiguous_count": sum(1 for r in status_rows if r["status"] == STATUS_AMBIGUOUS),
                "unstable_count": sum(1 for r in status_rows if r["status"] == STATUS_UNSTABLE),
                "all_artifacts_complete": completeness_all_pass,
                "all_sim_device_cuda": sim_cuda_all,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
