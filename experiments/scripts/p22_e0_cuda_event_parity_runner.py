#!/usr/bin/env python3
"""Run Appendix-E Section-E0 runtime semantic-event CUDA parity/survival tranche."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shlex
import subprocess
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_e0_cuda_event_parity_runner_policy_v1"
SUMMARY_SCHEMA_ID = "p22_e0_cuda_event_parity_summary_v1"
ROWS_SCHEMA_ID = "p22_e0_cuda_event_parity_rows_v1"
DETERMINISM_SCHEMA_ID = "p22_e0_cuda_event_parity_determinism_v1"
ASSIGNMENT_SCHEMA_ID = "p22_e0_cuda_event_parity_device_assignment_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S033-e012-i11-sectione0-cuda-event-parity-2026-03-13-r1"
DEFAULT_I18_ROOT = "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1"
DEFAULT_EXPECTED_ROOT = "outputs/p22/S044-e019-i11-sectione0-runtime-expected-set-2026-03-19-r1"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)

CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}

COMBOS: list[dict[str, Any]] = [
    {
        "combo_id": "fs0p00-tb0p50-ss0p08-sl0p35",
        "force_scale": 0.00,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.35,
        "regime": "stable",
    },
    {
        "combo_id": "fs0p10-tb0p50-ss0p08-sl0p50",
        "force_scale": 0.10,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.50,
        "regime": "stable",
    },
    {
        "combo_id": "fs0p00-tb0p50-ss0p05-sl0p50",
        "force_scale": 0.00,
        "spark_softness": 0.05,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.50,
        "regime": "unstable",
    },
    {
        "combo_id": "fs0p10-tb0p50-ss0p05-sl0p35",
        "force_scale": 0.10,
        "spark_softness": 0.05,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.35,
        "regime": "unstable",
    },
]


@dataclass(frozen=True)
class Job:
    rerun: int
    combo_id: str
    cell_id: str
    force_scale: float
    spark_softness: float
    spark_threshold_base: float
    spark_threshold_closure_slope: float
    regime: str
    shadow_label: str
    cuda_device: str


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


def _safe_float(x: Any, default: float = 0.0) -> float:
    try:
        if x is None:
            return float(default)
        return float(x)
    except Exception:  # noqa: BLE001
        return float(default)


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [tok.strip() for tok in str(text).split(",") if tok.strip()]
    if not devices:
        raise ValueError("--cuda-devices must provide at least one id")
    return devices


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _run(cmd: list[str], *, cwd: Path, env: dict[str, str], stdout_path: Path) -> None:
    stdout_path.parent.mkdir(parents=True, exist_ok=True)
    with stdout_path.open("w", encoding="utf-8") as handle:
        proc = subprocess.run(cmd, cwd=cwd, env=env, stdout=handle, stderr=subprocess.STDOUT, check=False)
    if proc.returncode != 0:
        text = stdout_path.read_text(encoding="utf-8", errors="replace")
        raise RuntimeError(
            "Command failed with non-zero exit code.\n"
            f"cmd={shlex.join(cmd)}\n"
            f"stdout_log={stdout_path}\n"
            f"--- begin stdout ---\n{text}\n--- end stdout ---"
        )


def _extract_hook_stream(run_log_path: Path) -> Path:
    text = run_log_path.read_text(encoding="utf-8", errors="replace")
    matches = list(HOOK_STREAM_RE.finditer(text))
    if not matches:
        raise ValueError(f"No hook_stream marker found in run log: {run_log_path}")
    hook_text = str(matches[-1].group("path")).strip()
    path = Path(hook_text)
    if path.is_absolute():
        return path
    candidate_repo = (ROOT / path).resolve()
    if candidate_repo.exists():
        return candidate_repo
    return (run_log_path.parent / path).resolve()


def _load_hook_records(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if isinstance(row, dict) and row.get("record_type") != "hook_stream_metadata":
                rows.append(row)
    return rows


def _parse_counts(payload: dict[str, Any], key: str) -> dict[str, int]:
    value = payload.get(key)
    if isinstance(value, dict):
        return {str(k): int(v) for k, v in value.items()}
    if isinstance(value, str) and value.strip():
        try:
            decoded = json.loads(value)
            if isinstance(decoded, dict):
                return {str(k): int(v) for k, v in decoded.items()}
        except Exception:  # noqa: BLE001
            return {}
    return {}


def _classify_packet(status_counts: dict[str, int]) -> str:
    if int(status_counts.get("semantic_event_report_only", 0)) > 0:
        return "semantic_event_report_only"
    if int(status_counts.get("candidate", 0)) > 0:
        return "candidate"
    return "none"


def _matches_locked_envelope(row: dict[str, Any], job: Job) -> bool:
    expected_exact = {
        "homeostat_mode": "domain",
        "homeostat_target": "A_active",
        "homeostat_setpoint_policy": "VALUE",
        "closure_mode": "soft",
        "domain_mode": "adaptive",
        "nonlocal_mode": "on",
        "domain_adapt_interval": 3,
    }
    for key, expected in expected_exact.items():
        if row.get(key) != expected:
            return False
    expected_float = {
        "homeostat_gain": 0.0005,
        "homeostat_cap": 0.02,
        "homeostat_ema_gamma": 0.02,
        "spark_proxy_direct_force_scale": job.force_scale,
        "spark_softness": job.spark_softness,
        "spark_threshold_base": job.spark_threshold_base,
        "spark_threshold_closure_slope": job.spark_threshold_closure_slope,
    }
    for key, expected in expected_float.items():
        observed = row.get(key)
        if not isinstance(observed, (int, float)):
            return False
        if abs(float(observed) - float(expected)) > 1e-9:
            return False
    return True


def _canonical_event_payload_hash(row: dict[str, Any]) -> str:
    payload = {
        "packet_id": row["packet_id"],
        "event_policy_id": row["appendix_c_event_policy_id"],
        "event_runtime_action_cap": row["appendix_c_event_runtime_action_cap"],
        "event_primary_daughter_target_kind": row["appendix_c_event_primary_daughter_target_kind"],
        "event_regime_label": row["appendix_c_event_regime_label"],
        "classification": row["packet_event_classification"],
        "status_counts": row["appendix_c_event_status_counts"],
        "reason_counts": row["appendix_c_event_reason_counts"],
        "sampled_steps": row["appendix_c_event_sampled_steps"],
        "candidate_fraction": row["appendix_c_event_candidate_fraction"],
        "positive_fraction": row["appendix_c_event_positive_fraction"],
        "emit_only_fraction": row["appendix_c_event_emit_only_fraction"],
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


def _load_shadow_labels(i18_root: Path) -> dict[tuple[str, str], str]:
    table_path = i18_root / "reports" / "p21e_i18_shadow_adjudication_table_v1.json"
    payload = _read_json(table_path)
    rows = payload.get("rows")
    if not isinstance(rows, list):
        raise ValueError(f"Invalid i18 rows payload: {table_path}")
    mapping: dict[tuple[str, str], str] = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        if str(row.get("source_surface") or "") != "e017_anchor_full":
            continue
        combo = str(row.get("combo_id") or "")
        cell = str(row.get("cell_id") or "")
        label = str(row.get("shadow_label") or "")
        if combo and cell and label:
            mapping[(combo, cell)] = label
    return mapping


def _load_expected(expected_root: Path) -> tuple[dict[str, int], set[str]]:
    summary_path = expected_root / "reports" / "p22_appendix_e_event_pilot_summary_v1.json"
    rows_path = expected_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json"
    summary = _read_json(summary_path)
    rows_payload = _read_json(rows_path)
    expected_status_counts = {
        str(k): int(v) for k, v in dict((summary.get("counts") or {}).get("status_counts") or {}).items()
    }
    rows = rows_payload.get("rows") or []
    expected_positive_ids = {
        str(r.get("packet_id") or "")
        for r in rows
        if isinstance(r, dict) and str(r.get("appendix_c_event_status") or "") == "semantic_event_report_only"
    }
    return expected_status_counts, expected_positive_ids


def _build_jobs(*, reruns: int, cuda_devices: list[str], shadow_labels: dict[tuple[str, str], str]) -> list[list[Job]]:
    jobs_by_rerun: list[list[Job]] = []
    cells = ("cell1", "cell4")
    for rerun in range(1, reruns + 1):
        jobs: list[Job] = []
        idx = 0
        for combo in COMBOS:
            for cell_id in cells:
                combo_id = str(combo["combo_id"])
                key = (combo_id, cell_id)
                if key not in shadow_labels:
                    raise ValueError(f"Missing shadow label for {combo_id}::{cell_id}")
                jobs.append(
                    Job(
                        rerun=rerun,
                        combo_id=combo_id,
                        cell_id=cell_id,
                        force_scale=float(combo["force_scale"]),
                        spark_softness=float(combo["spark_softness"]),
                        spark_threshold_base=float(combo["spark_threshold_base"]),
                        spark_threshold_closure_slope=float(combo["spark_threshold_closure_slope"]),
                        regime=str(combo["regime"]),
                        shadow_label=str(shadow_labels[key]),
                        cuda_device=str(cuda_devices[idx % len(cuda_devices)]),
                    )
                )
                idx += 1
        jobs_by_rerun.append(jobs)
    return jobs_by_rerun


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix-E CUDA Event Parity/Survival",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key in sorted(checks.keys()):
        lines.append(f"- `{key}`: `{checks[key]}`")
    lines.extend(
        [
            "",
            "## Expected",
            "",
            f"- status_counts: `{payload['expected']['status_counts']}`",
            f"- positive_packet_ids: `{payload['expected']['positive_packet_ids']}`",
            "",
            "## Per-Rerun Counts",
            "",
        ]
    )
    for rerun_row in payload["counts"]["per_rerun"]:
        lines.append(
            f"- `r{rerun_row['rerun']}`: row_count={rerun_row['row_count']}, "
            f"status_counts={rerun_row['status_counts']}, "
            f"positive_stable={rerun_row['event_positive_stable_count']}, "
            f"positive_interface={rerun_row['event_positive_interface_count']}, "
            f"positive_blocked={rerun_row['event_positive_blocked_count']}, "
            f"positive_negative={rerun_row['event_positive_negative_count']}"
        )
    lines.append("")
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--i18-root", default=DEFAULT_I18_ROOT)
    parser.add_argument("--expected-root", default=DEFAULT_EXPECTED_ROOT)
    parser.add_argument("--cuda-devices", type=str, default="0,1,2,3")
    parser.add_argument("--reruns", type=int, default=2)
    parser.add_argument("--headless-steps", type=int, default=700)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--normal-form-witness-every-n-steps", type=int, default=10)
    parser.add_argument("--normal-form-witness-smoothing-sigma", type=float, default=1.1)
    parser.add_argument(
        "--sim-script",
        default="simulations/active/simulation-v22-cuda.py",
        help="Simulator entry script for producer runs.",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    if int(args.reruns) < 1:
        raise ValueError("--reruns must be >= 1")
    cuda_devices = _parse_cuda_devices(args.cuda_devices)

    i18_root = (ROOT / args.i18_root).resolve()
    expected_root = (ROOT / args.expected_root).resolve()
    shadow_labels = _load_shadow_labels(i18_root)
    expected_status_counts, expected_positive_ids = _load_expected(expected_root)
    jobs_by_rerun = _build_jobs(reruns=int(args.reruns), cuda_devices=cuda_devices, shadow_labels=shadow_labels)

    assignment_rows: list[dict[str, Any]] = []
    for jobs in jobs_by_rerun:
        for job in jobs:
            assignment_rows.append(
                {
                    "schema_id": ASSIGNMENT_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "rerun": job.rerun,
                    "combo_id": job.combo_id,
                    "cell_id": job.cell_id,
                    "packet_id": f"{job.combo_id}::{job.cell_id}",
                    "regime": job.regime,
                    "shadow_label": job.shadow_label,
                    "cuda_device_assigned": job.cuda_device,
                }
            )

    rows: list[dict[str, Any]] = []
    rows_lock = threading.Lock()

    def _run_job(job: Job) -> dict[str, Any]:
        packet_id = f"{job.combo_id}::{job.cell_id}"
        packet_root = out_root / f"r{job.rerun}" / job.combo_id / job.cell_id
        run_log = packet_root / "run.log"
        telemetry_dir = out_root / f"r{job.rerun}" / "telemetry" / job.combo_id / job.cell_id

        cmd = [
            str(ROOT / "venv/bin/python"),
            str((ROOT / args.sim_script).resolve()),
            "--headless",
            "--headless-steps",
            str(int(args.headless_steps)),
            "--nx",
            str(int(args.nx)),
            "--ny",
            str(int(args.ny)),
            "--dx",
            "0.1",
            "--seed",
            str(int(args.seed)),
            "--storage-mode",
            "disk",
            "--snapshot-interval",
            str(int(args.snapshot_interval)),
            "--snapshot-dir",
            str((packet_root / "snapshots").resolve()),
            "--video-out",
            str((packet_root / "simulation_output.mp4").resolve()),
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
            "--spark-softness",
            f"{job.spark_softness:.2f}",
            "--spark-threshold-base",
            f"{job.spark_threshold_base:.2f}",
            "--spark-threshold-closure-slope",
            f"{job.spark_threshold_closure_slope:.2f}",
            "--metric-blend",
            "0.05",
            "--k-iso-eps",
            "0.001",
            "--init-mode",
            "field",
            "--init-field",
            str((ROOT / CELL_INIT_FIELDS[job.cell_id]).resolve()),
            "--init-field-key",
            "C0",
            "--init-flux-hints",
            "off",
            "--normal-form-witness-enabled",
            "--normal-form-authoritative-fitting-surface",
            "smoothed_C",
            "--normal-form-comparison-surface",
            "phi",
            "--normal-form-witness-smoothing-sigma",
            str(float(args.normal_form_witness_smoothing_sigma)),
            "--normal-form-witness-every-n-steps",
            str(int(args.normal_form_witness_every_n_steps)),
            "--normal-form-witness-policy-id",
            "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "--appendix-c-event-enabled",
            "--appendix-c-event-policy-id",
            "p22_appendix_c_event_policy_report_only_v1",
            "--appendix-c-event-runtime-action-cap",
            "emit_only",
            "--appendix-c-event-primary-daughter-target-kind",
            "later_daughter_support_centroids",
            "--appendix-c-event-regime-label",
            str(job.shadow_label),
        ]

        env = dict(os.environ)
        env["CUDA_VISIBLE_DEVICES"] = str(job.cuda_device)
        env["RC_READBACK_HOOKS"] = "1"
        env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
        env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{job.force_scale:.2f}"
        _run(cmd, cwd=ROOT, env=env, stdout_path=run_log)

        hook_stream = _extract_hook_stream(run_log)
        hook_records = _load_hook_records(hook_stream)
        run_summary_rows = [r for r in hook_records if str(r.get("stage") or "") == "run_summary"]
        if not run_summary_rows:
            raise ValueError(f"Missing run_summary row for {packet_id}")
        run_summary = run_summary_rows[-1]
        post_core_rows = [r for r in hook_records if str(r.get("stage") or "") == "post_core_pre_closure"]
        if not post_core_rows:
            raise ValueError(f"Missing post_core_pre_closure rows for {packet_id}")

        status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts")
        if not status_counts:
            status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts_json")
        reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts")
        if not reason_counts:
            reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts_json")
        classification = _classify_packet(status_counts)
        event_positive = classification == "semantic_event_report_only"

        observed_actions = sorted(
            {
                str(r.get("appendix_c_event_runtime_action"))
                for r in post_core_rows
                if "appendix_c_event_runtime_action" in r
            }
        )
        seedable_any = any(bool(r.get("appendix_c_event_seedable")) for r in post_core_rows)
        envelope_pass = _matches_locked_envelope(run_summary, job=job)
        event_policy_pass = (
            bool(run_summary.get("appendix_c_event_enabled"))
            and str(run_summary.get("appendix_c_event_policy_id") or "") == "p22_appendix_c_event_policy_report_only_v1"
            and str(run_summary.get("appendix_c_event_runtime_action_cap") or "") == "emit_only"
            and str(run_summary.get("appendix_c_event_primary_daughter_target_kind") or "")
            == "later_daughter_support_centroids"
            and str(run_summary.get("normal_form_witness_policy_id") or "")
            == "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
            and str(run_summary.get("normal_form_authoritative_fitting_surface") or "") == "smoothed_C"
            and str(run_summary.get("normal_form_comparison_surface") or "") == "phi"
            and str(run_summary.get("appendix_c_event_regime_label") or "") == str(job.shadow_label)
        )

        row = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "packet_id": packet_id,
            "rerun": job.rerun,
            "combo_id": job.combo_id,
            "cell_id": job.cell_id,
            "regime": job.regime,
            "shadow_label": job.shadow_label,
            "cuda_device": job.cuda_device,
            "run_log": _rel(run_log),
            "hook_stream": _rel(hook_stream),
            "locked_envelope_pass": bool(envelope_pass),
            "event_policy_pins_pass": bool(event_policy_pass),
            "appendix_c_event_status_counts": status_counts,
            "appendix_c_event_reason_counts": reason_counts,
            "packet_event_classification": classification,
            "event_positive": bool(event_positive),
            "appendix_c_event_sampled_steps": int(run_summary.get("appendix_c_event_sampled_steps") or 0),
            "appendix_c_event_candidate_fraction": _safe_float(run_summary.get("appendix_c_event_candidate_fraction")),
            "appendix_c_event_positive_fraction": _safe_float(run_summary.get("appendix_c_event_positive_fraction")),
            "appendix_c_event_emit_only_fraction": _safe_float(run_summary.get("appendix_c_event_emit_only_fraction")),
            "appendix_c_event_policy_id": str(run_summary.get("appendix_c_event_policy_id") or ""),
            "appendix_c_event_runtime_action_cap": str(run_summary.get("appendix_c_event_runtime_action_cap") or ""),
            "appendix_c_event_primary_daughter_target_kind": str(
                run_summary.get("appendix_c_event_primary_daughter_target_kind") or ""
            ),
            "appendix_c_event_regime_label": str(run_summary.get("appendix_c_event_regime_label") or ""),
            "observed_runtime_actions": observed_actions,
            "appendix_c_event_seedable_any_true": bool(seedable_any),
        }
        row["event_payload_hash"] = _canonical_event_payload_hash(row)
        return row

    for jobs in jobs_by_rerun:
        queues: dict[str, list[Job]] = {device: [] for device in cuda_devices}
        for idx, job in enumerate(jobs):
            device = cuda_devices[idx % len(cuda_devices)]
            queues[device].append(Job(**{**job.__dict__, "cuda_device": device}))
        with ThreadPoolExecutor(max_workers=len(cuda_devices)) as executor:
            futures = []
            for device, queue in queues.items():
                if not queue:
                    continue

                def _worker(device_id: str, device_jobs: list[Job]) -> None:
                    local_rows: list[dict[str, Any]] = []
                    for job in device_jobs:
                        local_rows.append(_run_job(job))
                    with rows_lock:
                        rows.extend(local_rows)

                futures.append(executor.submit(_worker, device, queue))
            for future in as_completed(futures):
                future.result()

    rows.sort(key=lambda r: (int(r["rerun"]), str(r["combo_id"]), str(r["cell_id"])))

    per_rerun_counts: list[dict[str, Any]] = []
    per_rerun_positive_ids: dict[int, set[str]] = {}
    for rerun in range(1, int(args.reruns) + 1):
        rr = [r for r in rows if int(r["rerun"]) == rerun]
        status_counts: dict[str, int] = {}
        positives = [r for r in rr if bool(r["event_positive"])]
        for row in rr:
            cls = str(row.get("packet_event_classification") or "none")
            status_counts[cls] = int(status_counts.get(cls, 0) + 1)
        pos_ids = {str(r["packet_id"]) for r in positives}
        per_rerun_positive_ids[rerun] = pos_ids
        per_rerun_counts.append(
            {
                "rerun": rerun,
                "row_count": len(rr),
                "status_counts": status_counts,
                "event_positive_stable_count": int(
                    sum(1 for r in positives if str(r.get("shadow_label")) == "routeb_legible_split_support")
                ),
                "event_positive_interface_count": int(
                    sum(1 for r in positives if str(r.get("shadow_label")) == "interface_replacement_split_adjacent")
                ),
                "event_positive_blocked_count": int(
                    sum(1 for r in positives if str(r.get("shadow_label")) == "blocked_split_adjacent")
                ),
                "event_positive_negative_count": int(
                    sum(1 for r in positives if str(r.get("shadow_label")) == "negative_control")
                ),
                "event_positive_packet_ids": sorted(pos_ids),
            }
        )

    expected_counts_for_class = {
        "none": int(expected_status_counts.get("none", 0)),
        "semantic_event_report_only": int(expected_status_counts.get("semantic_event_report_only", 0)),
    }
    row_count_per_rerun_pass = all(int(r["row_count"]) == 8 for r in per_rerun_counts)
    expected_distribution_pass = all(
        int(r["status_counts"].get("none", 0)) == expected_counts_for_class["none"]
        and int(r["status_counts"].get("semantic_event_report_only", 0))
        == expected_counts_for_class["semantic_event_report_only"]
        and int(r["status_counts"].get("candidate", 0)) == 0
        for r in per_rerun_counts
    )
    expected_positive_packet_ids_pass = all(
        per_rerun_positive_ids[rerun] == expected_positive_ids for rerun in per_rerun_positive_ids
    )
    interface_blocked_negative_positive_zero_pass = all(
        int(r["event_positive_interface_count"]) == 0
        and int(r["event_positive_blocked_count"]) == 0
        and int(r["event_positive_negative_count"]) == 0
        for r in per_rerun_counts
    )
    policy_pins_pass = all(bool(r["event_policy_pins_pass"]) for r in rows)
    envelope_pass = all(bool(r["locked_envelope_pass"]) for r in rows)
    runtime_action_cap_pass = all(
        str(r.get("appendix_c_event_runtime_action_cap") or "") == "emit_only"
        and all(action in ("none", "emit_only") for action in list(r.get("observed_runtime_actions") or []))
        for r in rows
    )
    seedable_false_pass = all(not bool(r.get("appendix_c_event_seedable_any_true")) for r in rows)

    classification_determinism_pass = True
    payload_determinism_pass = True
    determinism_rows: list[dict[str, Any]] = []
    if int(args.reruns) >= 2:
        grouped: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            grouped.setdefault(str(row["packet_id"]), []).append(row)
        for packet_id, packet_rows in sorted(grouped.items()):
            packet_rows.sort(key=lambda r: int(r["rerun"]))
            class_values = [str(r.get("packet_event_classification") or "") for r in packet_rows]
            payload_hashes = [str(r.get("event_payload_hash") or "") for r in packet_rows]
            class_ok = len(set(class_values)) == 1
            payload_ok = len(set(payload_hashes)) == 1
            if not class_ok:
                classification_determinism_pass = False
            if not payload_ok:
                payload_determinism_pass = False
            determinism_rows.append(
                {
                    "packet_id": packet_id,
                    "reruns_observed": [int(r["rerun"]) for r in packet_rows],
                    "classification_values": class_values,
                    "payload_hashes": payload_hashes,
                    "classification_deterministic": bool(class_ok),
                    "payload_deterministic": bool(payload_ok),
                }
            )

    checks = {
        "row_count_per_rerun_pass": bool(row_count_per_rerun_pass),
        "expected_distribution_pass": bool(expected_distribution_pass),
        "expected_positive_packet_ids_pass": bool(expected_positive_packet_ids_pass),
        "interface_blocked_negative_positive_zero_pass": bool(interface_blocked_negative_positive_zero_pass),
        "policy_pins_pass": bool(policy_pins_pass),
        "locked_envelope_pass": bool(envelope_pass),
        "runtime_action_cap_pass": bool(runtime_action_cap_pass),
        "seedable_false_pass": bool(seedable_false_pass),
        "classification_determinism_pass": bool(classification_determinism_pass),
        "payload_determinism_pass": bool(payload_determinism_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_json = out_root / "reports" / "p22_e0_cuda_event_parity_rows_v1.json"
    rows_csv = out_root / "reports" / "p22_e0_cuda_event_parity_rows_v1.csv"
    assignment_json = out_root / "reports" / "p22_e0_cuda_event_parity_device_assignment_v1.json"
    determinism_json = out_root / "reports" / "p22_e0_cuda_event_parity_determinism_v1.json"
    summary_json = out_root / "reports" / "p22_e0_cuda_event_parity_summary_v1.json"
    summary_md = out_root / "reports" / "p22_e0_cuda_event_parity_summary_v1.md"

    _write_json(
        rows_json,
        {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(rows),
            "rows": rows,
        },
    )
    _write_csv(rows_csv, rows)
    _write_json(
        assignment_json,
        {
            "schema_id": ASSIGNMENT_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(assignment_rows),
            "rows": assignment_rows,
        },
    )
    _write_json(
        determinism_json,
        {
            "schema_id": DETERMINISM_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "reruns": int(args.reruns),
            "classification_determinism_pass": bool(classification_determinism_pass),
            "payload_determinism_pass": bool(payload_determinism_pass),
            "rows": determinism_rows,
        },
    )

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_cuda_runtime_parity_survival",
        },
        "pins": {
            "event_policy_id": "p22_appendix_c_event_policy_report_only_v1",
            "witness_policy_id": "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
            "event_runtime_action_cap": "emit_only",
            "event_primary_daughter_target_kind": "later_daughter_support_centroids",
            "authoritative_fitting_surface": "smoothed_C",
            "comparison_surface": "phi",
            "normal_form_witness_smoothing_sigma": float(args.normal_form_witness_smoothing_sigma),
            "normal_form_witness_every_n_steps": int(args.normal_form_witness_every_n_steps),
            "cuda_devices": list(cuda_devices),
        },
        "inputs": {
            "i18_root": _rel(i18_root),
            "expected_root": _rel(expected_root),
            "i18_table_sha256": _sha256(i18_root / "reports" / "p21e_i18_shadow_adjudication_table_v1.json"),
            "expected_summary_sha256": _sha256(
                expected_root / "reports" / "p22_appendix_e_event_pilot_summary_v1.json"
            ),
            "expected_rows_sha256": _sha256(expected_root / "reports" / "p22_appendix_e_event_pilot_rows_v1.json"),
        },
        "expected": {
            "status_counts": expected_counts_for_class,
            "positive_packet_ids": sorted(expected_positive_ids),
        },
        "counts": {
            "row_count_total": len(rows),
            "per_rerun": per_rerun_counts,
        },
        "checks": checks,
    }
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [
        rows_json,
        rows_csv,
        assignment_json,
        determinism_json,
        summary_json,
        summary_md,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "section_e0_cuda_runtime_parity_survival",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {_rel(p): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
