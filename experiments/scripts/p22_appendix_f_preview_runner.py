#!/usr/bin/env python3
"""Appendix F-A W2 bounded preview runner (acceptance tranche + optional debug sentinels)."""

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
POLICY_ID = "p22_appendix_f_preview_runner_policy_v1"
SUMMARY_SCHEMA_ID = "p22_appendix_f_preview_summary_v1"
ROWS_SCHEMA_ID = "p22_appendix_f_preview_rows_v1"
ASSIGNMENT_SCHEMA_ID = "p22_appendix_f_preview_device_assignment_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S056-e025-i13-appendixfa-w2-preview-runner-2026-03-20-r1"
DEFAULT_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
)
DEFAULT_EVENT_POLICY_ID = "p22_appendix_c_event_policy_report_only_v1"
DEFAULT_WITNESS_POLICY_ID = "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)

CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}

COMBO_PARAMS: dict[str, dict[str, Any]] = {
    "fs0p00-tb0p50-ss0p08-sl0p35": {
        "force_scale": 0.00,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.35,
    },
    "fs0p10-tb0p50-ss0p08-sl0p50": {
        "force_scale": 0.10,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.50,
        "spark_threshold_closure_slope": 0.50,
    },
}


@dataclass(frozen=True)
class Job:
    rerun: int
    packet_id: str
    combo_id: str
    cell_id: str
    force_scale: float
    spark_softness: float
    spark_threshold_base: float
    spark_threshold_closure_slope: float
    regime_label: str
    tranche: str
    tranche_source: str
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


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [tok.strip() for tok in str(text).split(",") if tok.strip()]
    if not devices:
        raise ValueError("--cuda-devices must provide at least one id")
    return devices


def _safe_float(x: Any, default: float = 0.0) -> float:
    try:
        if x is None:
            return float(default)
        return float(x)
    except Exception:  # noqa: BLE001
        return float(default)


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


def _classify_action_packet(status_counts: dict[str, int]) -> str:
    if int(status_counts.get("bifurcation_preview_only", 0)) > 0:
        return "bifurcation_preview_only"
    if int(status_counts.get("candidate", 0)) > 0:
        return "candidate"
    return "none"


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


def _load_action_policy(path: Path) -> dict[str, Any]:
    payload = _read_json(path)
    if str(payload.get("policy_id") or "") != "p22_appendix_c_action_policy_bifurcation_preview_v1":
        raise ValueError("Unexpected action policy id for W2 runner")
    return payload


def _build_jobs(
    *,
    reruns: int,
    cuda_devices: list[str],
    action_policy: dict[str, Any],
    include_debug_sentinels: bool,
) -> list[list[Job]]:
    policy_contract = action_policy.get("policy_contract") or {}
    allowed_packet_ids = policy_contract.get("admissible_tranche", {}).get("allowed_packet_ids") or []
    jobs_by_rerun: list[list[Job]] = []
    for rerun in range(1, reruns + 1):
        jobs: list[Job] = []
        for packet_id in allowed_packet_ids:
            packet_id = str(packet_id)
            if "::" not in packet_id:
                continue
            combo_id, cell_id = packet_id.split("::", 1)
            if combo_id not in COMBO_PARAMS:
                raise ValueError(f"Missing combo parameters for packet id: {packet_id}")
            params = COMBO_PARAMS[combo_id]
            jobs.append(
                Job(
                    rerun=rerun,
                    packet_id=packet_id,
                    combo_id=combo_id,
                    cell_id=cell_id,
                    force_scale=float(params["force_scale"]),
                    spark_softness=float(params["spark_softness"]),
                    spark_threshold_base=float(params["spark_threshold_base"]),
                    spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                    regime_label="routeb_legible_split_support",
                    tranche="stable_trusted_anchor",
                    tranche_source="acceptance",
                    cuda_device="",
                )
            )
            jobs.append(
                Job(
                    rerun=rerun,
                    packet_id=packet_id,
                    combo_id=combo_id,
                    cell_id=cell_id,
                    force_scale=float(params["force_scale"]),
                    spark_softness=float(params["spark_softness"]),
                    spark_threshold_base=float(params["spark_threshold_base"]),
                    spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                    regime_label="negative_control",
                    tranche="negative_control",
                    tranche_source="acceptance",
                    cuda_device="",
                )
            )
            if include_debug_sentinels:
                jobs.append(
                    Job(
                        rerun=rerun,
                        packet_id=packet_id,
                        combo_id=combo_id,
                        cell_id=cell_id,
                        force_scale=float(params["force_scale"]),
                        spark_softness=float(params["spark_softness"]),
                        spark_threshold_base=float(params["spark_threshold_base"]),
                        spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                        regime_label="interface_replacement_split_adjacent",
                        tranche="interface_replacement",
                        tranche_source="debug",
                        cuda_device="",
                    )
                )
                jobs.append(
                    Job(
                        rerun=rerun,
                        packet_id=packet_id,
                        combo_id=combo_id,
                        cell_id=cell_id,
                        force_scale=float(params["force_scale"]),
                        spark_softness=float(params["spark_softness"]),
                        spark_threshold_base=float(params["spark_threshold_base"]),
                        spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                        regime_label="blocked_split_adjacent",
                        tranche="blocked_partial",
                        tranche_source="debug",
                        cuda_device="",
                    )
                )
        # deterministic assignment order per rerun
        assigned: list[Job] = []
        for idx, job in enumerate(jobs):
            assigned.append(Job(**{**job.__dict__, "cuda_device": cuda_devices[idx % len(cuda_devices)]}))
        jobs_by_rerun.append(assigned)
    return jobs_by_rerun


def _select_representative_step(post_rows: list[dict[str, Any]]) -> dict[str, Any]:
    if not post_rows:
        return {}
    positives = [r for r in post_rows if str(r.get("appendix_c_action_status") or "") == "bifurcation_preview_only"]
    if positives:
        return positives[-1]
    candidates = [r for r in post_rows if str(r.get("appendix_c_action_status") or "") == "candidate"]
    if candidates:
        return candidates[-1]
    return post_rows[-1]


def _canonical_action_payload_hash(row: dict[str, Any]) -> str:
    payload = {
        "packet_id": row["packet_id"],
        "tranche": row["tranche"],
        "action_policy_id": row["appendix_c_action_policy_id"],
        "event_policy_id": row["appendix_c_event_policy_id"],
        "witness_policy_id": row["witness_policy_id"],
        "action_classification": row["packet_action_classification"],
        "action_reason_counts": row["appendix_c_action_reason_counts"],
        "action_status_counts": row["appendix_c_action_status_counts"],
        "action_runtime_values": row["observed_action_runtime_actions"],
        "preview_count": row["appendix_c_action_primary_daughter_count"],
        "preview_centroids": row["appendix_c_action_primary_daughter_centroids"],
        "preview_strengths": row["appendix_c_action_primary_daughter_strengths"],
        "preview_bbox": row["appendix_c_action_preview_support_bbox"],
        "preview_nonleaking": row["appendix_c_action_preview_nonleaking"],
    }
    text = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix F-A W2 Preview Runner",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    lines.extend(
        [
            "",
            "## Counts",
            "",
            f"- `row_count`: `{payload['counts']['row_count']}`",
            f"- `preview_positive_stable_count`: `{payload['counts']['preview_positive_stable_count']}`",
            f"- `preview_positive_non_stable_count`: `{payload['counts']['preview_positive_non_stable_count']}`",
            f"- `preview_positive_negative_control_count`: `{payload['counts']['preview_positive_negative_control_count']}`",
            f"- `action_status_counts_by_tranche`: `{payload['counts']['action_status_counts_by_tranche']}`",
            f"- `action_runtime_counts_by_tranche`: `{payload['counts']['action_runtime_counts_by_tranche']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--sim-script", default="simulations/active/simulation-v22-cuda.py")
    parser.add_argument("--cuda-devices", type=str, default="0,1,2,3")
    parser.add_argument("--reruns", type=int, default=1)
    parser.add_argument("--headless-steps", type=int, default=20)
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--normal-form-witness-every-n-steps", type=int, default=1)
    parser.add_argument("--normal-form-witness-smoothing-sigma", type=float, default=1.1)
    parser.add_argument("--normal-form-witness-policy-id", default=DEFAULT_WITNESS_POLICY_ID)
    parser.add_argument("--appendix-c-event-policy-id", default=DEFAULT_EVENT_POLICY_ID)
    parser.add_argument("--appendix-c-action-policy-path", default=DEFAULT_ACTION_POLICY_PATH)
    parser.add_argument("--include-debug-sentinels", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    if int(args.reruns) < 1:
        raise ValueError("--reruns must be >= 1")

    cuda_devices = _parse_cuda_devices(args.cuda_devices)
    action_policy_path = (ROOT / args.appendix_c_action_policy_path).resolve()
    action_policy = _load_action_policy(action_policy_path)

    jobs_by_rerun = _build_jobs(
        reruns=int(args.reruns),
        cuda_devices=cuda_devices,
        action_policy=action_policy,
        include_debug_sentinels=bool(args.include_debug_sentinels),
    )

    assignment_rows: list[dict[str, Any]] = []
    for jobs in jobs_by_rerun:
        for job in jobs:
            assignment_rows.append(
                {
                    "schema_id": ASSIGNMENT_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "rerun": job.rerun,
                    "packet_id": job.packet_id,
                    "combo_id": job.combo_id,
                    "cell_id": job.cell_id,
                    "regime_label": job.regime_label,
                    "tranche": job.tranche,
                    "tranche_source": job.tranche_source,
                    "cuda_device_assigned": job.cuda_device,
                }
            )

    rows: list[dict[str, Any]] = []
    rows_lock = threading.Lock()

    def _run_job(job: Job) -> dict[str, Any]:
        packet_root = out_root / f"r{job.rerun}" / job.tranche / job.combo_id / job.cell_id
        run_log = packet_root / "run.log"
        telemetry_dir = out_root / f"r{job.rerun}" / "telemetry" / job.tranche / job.combo_id / job.cell_id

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
            "memory",
            "--snapshot-interval",
            str(int(args.snapshot_interval)),
            "--no-vispy",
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
            str(args.normal_form_witness_policy_id),
            "--appendix-c-event-enabled",
            "--appendix-c-event-policy-id",
            str(args.appendix_c_event_policy_id),
            "--appendix-c-event-runtime-action-cap",
            "emit_only",
            "--appendix-c-event-primary-daughter-target-kind",
            "later_daughter_support_centroids",
            "--appendix-c-event-regime-label",
            str(job.regime_label),
            "--appendix-c-action-enabled",
            "--appendix-c-action-policy-path",
            str(action_policy_path),
            "--appendix-c-action-policy-id",
            str(action_policy.get("policy_id") or ""),
            "--appendix-c-action-packet-id",
            str(job.packet_id),
        ]

        env = dict(os.environ)
        env["MPLCONFIGDIR"] = "/tmp/mpl-p22-w2"
        env["CUDA_VISIBLE_DEVICES"] = str(job.cuda_device)
        env["RC_READBACK_HOOKS"] = "1"
        env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
        env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{job.force_scale:.2f}"
        _run(cmd, cwd=ROOT, env=env, stdout_path=run_log)

        hook_stream = _extract_hook_stream(run_log)
        hook_rows = _load_hook_records(hook_stream)
        run_summaries = [r for r in hook_rows if str(r.get("stage") or "") == "run_summary"]
        if not run_summaries:
            raise ValueError(f"Missing run_summary row for {job.packet_id}")
        run_summary = run_summaries[-1]
        post_rows = [r for r in hook_rows if str(r.get("stage") or "") == "post_core_pre_closure"]
        if not post_rows:
            raise ValueError(f"Missing post_core_pre_closure rows for {job.packet_id}")

        rep = _select_representative_step(post_rows)

        action_status_counts = _parse_counts(run_summary, "appendix_c_action_status_counts")
        if not action_status_counts:
            action_status_counts = _parse_counts(run_summary, "appendix_c_action_status_counts_json")
        action_reason_counts = _parse_counts(run_summary, "appendix_c_action_reason_counts")
        if not action_reason_counts:
            action_reason_counts = _parse_counts(run_summary, "appendix_c_action_reason_counts_json")

        event_status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts")
        if not event_status_counts:
            event_status_counts = _parse_counts(run_summary, "appendix_c_event_status_counts_json")
        event_reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts")
        if not event_reason_counts:
            event_reason_counts = _parse_counts(run_summary, "appendix_c_event_reason_counts_json")

        action_classification = _classify_action_packet(action_status_counts)
        action_positive = action_classification == "bifurcation_preview_only"
        observed_action_runtime_actions = sorted(
            {
                str(r.get("appendix_c_action_runtime_action"))
                for r in post_rows
                if "appendix_c_action_runtime_action" in r
            }
        )

        row = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "packet_id": job.packet_id,
            "rerun": int(job.rerun),
            "combo_id": job.combo_id,
            "cell_id": job.cell_id,
            "regime_label": job.regime_label,
            "tranche": job.tranche,
            "tranche_source": job.tranche_source,
            "cuda_device": job.cuda_device,
            "run_log": _rel(run_log),
            "hook_stream": _rel(hook_stream),
            "witness_policy_id": str(run_summary.get("normal_form_witness_policy_id") or ""),
            "appendix_c_event_policy_id": str(run_summary.get("appendix_c_event_policy_id") or ""),
            "appendix_c_action_policy_id": str(run_summary.get("appendix_c_action_policy_id") or ""),
            "appendix_c_action_matched_baseline_id": str(run_summary.get("appendix_c_action_matched_baseline_id") or ""),
            "appendix_c_event_regime_label": str(run_summary.get("appendix_c_event_regime_label") or ""),
            "appendix_c_event_sampled_steps": int(run_summary.get("appendix_c_event_sampled_steps") or 0),
            "appendix_c_event_status_counts": event_status_counts,
            "appendix_c_event_reason_counts": event_reason_counts,
            "appendix_c_action_status_counts": action_status_counts,
            "appendix_c_action_reason_counts": action_reason_counts,
            "packet_action_classification": action_classification,
            "action_positive": bool(action_positive),
            "observed_action_runtime_actions": observed_action_runtime_actions,
            "appendix_c_action_runtime_action_cap": str(run_summary.get("appendix_c_action_max_runtime_action") or ""),
            "appendix_c_action_packet_admissible_fraction": _safe_float(
                run_summary.get("appendix_c_action_packet_admissible_fraction")
            ),
            "event_witness_positive": bool(rep.get("appendix_c_event_witness_positive")),
            "event_status": str(rep.get("appendix_c_event_status") or "none"),
            "event_reason": str(rep.get("appendix_c_event_reason") or ""),
            "event_routeb_support_present": bool(rep.get("appendix_c_event_routeb_support_present")),
            "event_window_stability_present": bool(rep.get("appendix_c_event_window_stability_present")),
            "event_topology_compatible": bool(rep.get("appendix_c_event_topology_compatible")),
            "event_primary_target_admissible": bool(rep.get("appendix_c_event_primary_target_admissible")),
            "event_negative_control_pass": bool(rep.get("appendix_c_event_negative_control_pass")),
            "event_regime_exclusion_pass": bool(rep.get("appendix_c_event_regime_exclusion_pass")),
            "action_status": str(rep.get("appendix_c_action_status") or "none"),
            "action_reason": str(rep.get("appendix_c_action_reason") or ""),
            "action_runtime_action": str(rep.get("appendix_c_action_runtime_action") or "none"),
            "action_packet_admissible": bool(rep.get("appendix_c_action_packet_admissible")),
            "action_packet_admissibility_reason": str(rep.get("appendix_c_action_packet_admissibility_reason") or ""),
            "action_failure_uncertainty_code": str(rep.get("appendix_c_action_failure_uncertainty_code") or "none"),
            "appendix_c_action_primary_daughter_count": int(rep.get("appendix_c_action_primary_daughter_count") or 0),
            "appendix_c_action_primary_daughter_centroids": rep.get("appendix_c_action_primary_daughter_centroids"),
            "appendix_c_action_primary_daughter_strengths": rep.get("appendix_c_action_primary_daughter_strengths"),
            "appendix_c_action_preview_support_bbox": rep.get("appendix_c_action_preview_support_bbox"),
            "appendix_c_action_preview_nonleaking": bool(rep.get("appendix_c_action_preview_nonleaking", True)),
            "appendix_c_action_preview_build_reason": str(rep.get("appendix_c_action_preview_build_reason") or ""),
            "split_block_routeb_missing_fraction": run_summary.get("split_block_routeb_missing_fraction"),
            "split_block_window_stability_missing_fraction": run_summary.get("split_block_window_stability_missing_fraction"),
            "split_block_front_instability_only_fraction": run_summary.get("split_block_front_instability_only_fraction"),
            "action_policy_pins_pass": bool(
                str(run_summary.get("appendix_c_action_policy_id") or "") == str(action_policy.get("policy_id") or "")
                and str(run_summary.get("appendix_c_event_policy_id") or "") == str(args.appendix_c_event_policy_id)
                and str(run_summary.get("normal_form_witness_policy_id") or "") == str(args.normal_form_witness_policy_id)
                and str(run_summary.get("appendix_c_action_matched_baseline_id") or "")
                == "p22_appendix_e_runtime_expected_set_v3_stable_broadening_fullmatrix"
            ),
        }
        row["action_payload_hash"] = _canonical_action_payload_hash(row)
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
                    for item in device_jobs:
                        local_rows.append(_run_job(item))
                    with rows_lock:
                        rows.extend(local_rows)

                futures.append(executor.submit(_worker, device, queue))
            for future in as_completed(futures):
                future.result()

    rows.sort(key=lambda r: (int(r["rerun"]), str(r["tranche"]), str(r["combo_id"]), str(r["cell_id"])))

    action_status_counts_by_tranche: dict[str, dict[str, int]] = {}
    action_runtime_counts_by_tranche: dict[str, dict[str, int]] = {}
    preview_positive_stable_count = 0
    preview_positive_non_stable_count = 0
    preview_positive_negative_control_count = 0

    for row in rows:
        tranche = str(row.get("tranche") or "unknown")
        action_cls = str(row.get("packet_action_classification") or "none")
        runtime = str(row.get("action_runtime_action") or "none")
        action_status_counts_by_tranche.setdefault(tranche, {})
        action_status_counts_by_tranche[tranche][action_cls] = int(
            action_status_counts_by_tranche[tranche].get(action_cls, 0) + 1
        )
        action_runtime_counts_by_tranche.setdefault(tranche, {})
        action_runtime_counts_by_tranche[tranche][runtime] = int(
            action_runtime_counts_by_tranche[tranche].get(runtime, 0) + 1
        )
        if bool(row.get("action_positive")):
            if tranche == "stable_trusted_anchor":
                preview_positive_stable_count += 1
            else:
                preview_positive_non_stable_count += 1
                if tranche == "negative_control":
                    preview_positive_negative_control_count += 1

    expected_rows_per_rerun = 8 if not bool(args.include_debug_sentinels) else 16
    row_count_expected_pass = len(rows) == int(args.reruns) * expected_rows_per_rerun
    non_stable_preview_zero_pass = preview_positive_non_stable_count == 0
    negative_control_preview_zero_pass = preview_positive_negative_control_count == 0
    policy_pins_all_pass = all(bool(r.get("action_policy_pins_pass")) for r in rows)

    prohibited_runtime_actions = {"seed_daughters", "mutate_support", "execute_split"}
    runtime_action_bounded_pass = all(
        str(r.get("action_runtime_action") or "none") not in prohibited_runtime_actions for r in rows
    )
    row_contract_fields_present_pass = all(
        ("action_packet_admissible" in r)
        and ("appendix_c_action_primary_daughter_count" in r)
        and ("appendix_c_event_regime_label" in r)
        and ("action_reason" in r)
        for r in rows
    )

    checks = {
        "row_count_expected_pass": bool(row_count_expected_pass),
        "non_stable_preview_zero_pass": bool(non_stable_preview_zero_pass),
        "negative_control_preview_zero_pass": bool(negative_control_preview_zero_pass),
        "policy_pins_all_pass": bool(policy_pins_all_pass),
        "runtime_action_bounded_pass": bool(runtime_action_bounded_pass),
        "row_contract_fields_present_pass": bool(row_contract_fields_present_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w2_preview_runner",
        },
        "inputs": {
            "sim_script": str(args.sim_script),
            "action_policy_path": _rel(action_policy_path),
            "action_policy_sha256": _sha256(action_policy_path),
            "witness_policy_id": str(args.normal_form_witness_policy_id),
            "event_policy_id": str(args.appendix_c_event_policy_id),
            "cuda_devices": [str(x) for x in cuda_devices],
            "reruns": int(args.reruns),
            "headless_steps": int(args.headless_steps),
            "include_debug_sentinels": bool(args.include_debug_sentinels),
        },
        "counts": {
            "row_count": len(rows),
            "preview_positive_stable_count": int(preview_positive_stable_count),
            "preview_positive_non_stable_count": int(preview_positive_non_stable_count),
            "preview_positive_negative_control_count": int(preview_positive_negative_control_count),
            "action_status_counts_by_tranche": action_status_counts_by_tranche,
            "action_runtime_counts_by_tranche": action_runtime_counts_by_tranche,
        },
        "checks": checks,
    }

    reports = out_root / "reports"
    assignment_json = reports / "p22_appendix_f_preview_device_assignment_v1.json"
    rows_json = reports / "p22_appendix_f_preview_rows_v1.json"
    rows_csv = reports / "p22_appendix_f_preview_rows_v1.csv"
    summary_json = reports / "p22_appendix_f_preview_summary_v1.json"
    summary_md = reports / "p22_appendix_f_preview_summary_v1.md"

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
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [assignment_json, rows_json, rows_csv, summary_json, summary_md, action_policy_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w2_preview_runner",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
