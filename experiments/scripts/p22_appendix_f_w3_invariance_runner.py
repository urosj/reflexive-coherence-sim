#!/usr/bin/env python3
"""Appendix F-A W3 invariance runner (preview-on/off paired checks)."""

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
POLICY_ID = "p22_appendix_f_w3_invariance_runner_policy_v1"
SUMMARY_SCHEMA_ID = "p22_appendix_f_w3_invariance_summary_v1"
ROWS_SCHEMA_ID = "p22_appendix_f_w3_invariance_rows_v1"
PAIR_SCHEMA_ID = "p22_appendix_f_w3_invariance_pairs_v1"
ASSIGNMENT_SCHEMA_ID = "p22_appendix_f_w3_invariance_device_assignment_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p22/S058-e027-i13-appendixfa-w3-invariance-2026-03-20-r1"
DEFAULT_ACTION_POLICY_PATH = (
    "experiments/policies/v22/appendix_c_action/p22_appendix_c_action_policy_bifurcation_preview_v1.json"
)
DEFAULT_WITNESS_POLICY_ID = "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1"
DEFAULT_EVENT_POLICY_ID = "p22_appendix_c_event_policy_report_only_v1"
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

INHERITED_RUN_FIELDS = [
    "split_semantics",
    "shadow_split_semantics",
    "normal_form_witness_policy_id",
    "normal_form_authoritative_fitting_surface",
    "normal_form_comparison_surface",
    "normal_form_witness_sampled_steps",
    "appendix_c_event_policy_id",
    "appendix_c_event_runtime_action_cap",
    "appendix_c_event_primary_daughter_target_kind",
    "appendix_c_event_regime_label",
    "appendix_c_event_status_counts_json",
    "appendix_c_event_reason_counts_json",
    "appendix_c_event_sampled_steps",
    "appendix_c_event_sampled_fraction",
    "appendix_c_event_candidate_fraction",
    "appendix_c_event_positive_fraction",
    "appendix_c_event_emit_only_fraction",
]

PROHIBITED_SPLIT_RUNTIME_ACTIONS = {"seed_daughters", "mutate_support", "execute_split"}


@dataclass(frozen=True)
class Job:
    rerun: int
    mode: str
    packet_id: str
    combo_id: str
    cell_id: str
    force_scale: float
    spark_softness: float
    spark_threshold_base: float
    spark_threshold_closure_slope: float
    regime_label: str
    tranche: str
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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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


def _normalize_jsonish(value: Any) -> Any:
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    if isinstance(value, int):
        return int(value)
    if isinstance(value, float):
        v = 0.0 if value == -0.0 else value
        return round(float(v), 12)
    if isinstance(value, dict):
        return {str(k): _normalize_jsonish(v) for k, v in sorted(value.items(), key=lambda x: str(x[0]))}
    if isinstance(value, list):
        return [_normalize_jsonish(v) for v in value]
    return value


def _hash_jsonish(value: Any) -> str:
    canonical = _normalize_jsonish(value)
    payload = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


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


def _load_hook_rows(path: Path) -> list[dict[str, Any]]:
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


def _build_jobs(
    *,
    reruns: int,
    cuda_devices: list[str],
    allowed_packet_ids: list[str],
) -> list[list[Job]]:
    jobs_by_rerun: list[list[Job]] = []
    for rerun in range(1, reruns + 1):
        jobs: list[Job] = []
        for mode in ("baseline_non_preview", "preview_enabled"):
            for packet_id in allowed_packet_ids:
                if "::" not in packet_id:
                    continue
                combo_id, cell_id = packet_id.split("::", 1)
                if combo_id not in COMBO_PARAMS:
                    raise ValueError(f"Missing combo parameters for packet id: {packet_id}")
                params = COMBO_PARAMS[combo_id]
                jobs.append(
                    Job(
                        rerun=rerun,
                        mode=mode,
                        packet_id=packet_id,
                        combo_id=combo_id,
                        cell_id=cell_id,
                        force_scale=float(params["force_scale"]),
                        spark_softness=float(params["spark_softness"]),
                        spark_threshold_base=float(params["spark_threshold_base"]),
                        spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                        regime_label="routeb_legible_split_support",
                        tranche="stable_trusted_anchor",
                        cuda_device="",
                    )
                )
                jobs.append(
                    Job(
                        rerun=rerun,
                        mode=mode,
                        packet_id=packet_id,
                        combo_id=combo_id,
                        cell_id=cell_id,
                        force_scale=float(params["force_scale"]),
                        spark_softness=float(params["spark_softness"]),
                        spark_threshold_base=float(params["spark_threshold_base"]),
                        spark_threshold_closure_slope=float(params["spark_threshold_closure_slope"]),
                        regime_label="negative_control",
                        tranche="negative_control",
                        cuda_device="",
                    )
                )
        assigned: list[Job] = []
        for idx, job in enumerate(jobs):
            assigned.append(Job(**{**job.__dict__, "cuda_device": cuda_devices[idx % len(cuda_devices)]}))
        jobs_by_rerun.append(assigned)
    return jobs_by_rerun


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Appendix F-A W3 Invariance",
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
            f"- `pair_row_count`: `{payload['counts']['pair_row_count']}`",
            f"- `preview_positive_stable_count`: `{payload['counts']['preview_positive_stable_count']}`",
            f"- `preview_positive_non_stable_count`: `{payload['counts']['preview_positive_non_stable_count']}`",
            f"- `preview_positive_negative_control_count`: `{payload['counts']['preview_positive_negative_control_count']}`",
            "",
        ]
    )
    return "\n".join(lines) + "\n"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    parser.add_argument("--sim-script", default="simulations/active/simulation-v22-cuda.py")
    parser.add_argument("--appendix-c-action-policy-path", default=DEFAULT_ACTION_POLICY_PATH)
    parser.add_argument("--normal-form-witness-policy-id", default=DEFAULT_WITNESS_POLICY_ID)
    parser.add_argument("--appendix-c-event-policy-id", default=DEFAULT_EVENT_POLICY_ID)
    parser.add_argument("--cuda-devices", type=str, default="0,1,2,3")
    parser.add_argument("--reruns", type=int, default=2)
    parser.add_argument("--headless-steps", type=int, default=20)
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--normal-form-witness-every-n-steps", type=int, default=1)
    parser.add_argument("--normal-form-witness-smoothing-sigma", type=float, default=1.1)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out_root = (ROOT / args.out_root).resolve()
    _ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    if int(args.reruns) < 2:
        raise ValueError("--reruns must be >= 2 for W3 determinism checks")

    cuda_devices = _parse_cuda_devices(args.cuda_devices)
    action_policy_path = (ROOT / args.appendix_c_action_policy_path).resolve()
    action_policy = _read_json(action_policy_path)
    contract = action_policy.get("policy_contract") or {}
    allowed_packet_ids = [
        str(x) for x in (((contract.get("admissible_tranche") or {}).get("allowed_packet_ids")) or [])
    ]
    if not allowed_packet_ids:
        raise ValueError("No allowed packet ids in action policy")

    jobs_by_rerun = _build_jobs(
        reruns=int(args.reruns),
        cuda_devices=cuda_devices,
        allowed_packet_ids=allowed_packet_ids,
    )

    assignment_rows: list[dict[str, Any]] = []
    for jobs in jobs_by_rerun:
        for job in jobs:
            assignment_rows.append(
                {
                    "schema_id": ASSIGNMENT_SCHEMA_ID,
                    "policy_id": POLICY_ID,
                    "rerun": job.rerun,
                    "mode": job.mode,
                    "packet_id": job.packet_id,
                    "combo_id": job.combo_id,
                    "cell_id": job.cell_id,
                    "tranche": job.tranche,
                    "regime_label": job.regime_label,
                    "cuda_device_assigned": job.cuda_device,
                }
            )

    rows: list[dict[str, Any]] = []
    rows_lock = threading.Lock()

    def _run_job(job: Job) -> dict[str, Any]:
        mode_dir = "preview_on" if job.mode == "preview_enabled" else "preview_off"
        packet_root = out_root / f"r{job.rerun}" / mode_dir / job.tranche / job.combo_id / job.cell_id
        run_log = packet_root / "run.log"
        video_out = packet_root / "simulation_output.mp4"
        telemetry_dir = out_root / f"r{job.rerun}" / "telemetry" / mode_dir / job.tranche / job.combo_id / job.cell_id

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
            "--video-out",
            str(video_out),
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
        ]

        if job.mode == "preview_enabled":
            cmd.extend(
                [
                    "--appendix-c-action-enabled",
                    "--appendix-c-action-policy-path",
                    str(action_policy_path),
                    "--appendix-c-action-policy-id",
                    str(action_policy.get("policy_id") or ""),
                    "--appendix-c-action-packet-id",
                    str(job.packet_id),
                ]
            )

        env = dict(os.environ)
        mpl_dir = (
            Path("/tmp")
            / "mpl-p22-w3"
            / f"r{job.rerun}"
            / str(job.mode)
            / str(job.tranche)
            / str(job.combo_id)
            / str(job.cell_id)
            / f"cuda{job.cuda_device}"
        )
        mpl_dir.mkdir(parents=True, exist_ok=True)
        env["MPLCONFIGDIR"] = str(mpl_dir)
        env["CUDA_VISIBLE_DEVICES"] = str(job.cuda_device)
        env["RC_READBACK_HOOKS"] = "1"
        env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
        env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = f"{job.force_scale:.2f}"
        _run(cmd, cwd=ROOT, env=env, stdout_path=run_log)

        hook_stream = _extract_hook_stream(run_log)
        hook_rows = _load_hook_rows(hook_stream)
        run_summaries = [r for r in hook_rows if str(r.get("stage") or "") == "run_summary"]
        if not run_summaries:
            raise ValueError(f"Missing run_summary row for {job.packet_id} ({job.mode})")
        run_summary = run_summaries[-1]
        post_rows = [r for r in hook_rows if str(r.get("stage") or "") == "post_core_pre_closure"]
        if not post_rows:
            raise ValueError(f"Missing post_core_pre_closure rows for {job.packet_id} ({job.mode})")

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

        core_step_series = [
            {
                "step": int(r.get("step") or 0),
                "dt": float(r.get("dt") or 0.0),
                "C_mass": float(r.get("C_mass") or 0.0),
            }
            for r in post_rows
        ]
        witness_event_series = []
        action_series = []
        for r in post_rows:
            w = {"step": int(r.get("step") or 0)}
            for key in sorted(r.keys()):
                if key.startswith("normal_form_") or key.startswith("appendix_c_event_"):
                    w[key] = r.get(key)
            witness_event_series.append(w)

            a = {"step": int(r.get("step") or 0)}
            for key in sorted(r.keys()):
                if key.startswith("appendix_c_action_"):
                    a[key] = r.get(key)
            action_series.append(a)

        inherited_projection = {k: run_summary.get(k) for k in INHERITED_RUN_FIELDS}

        row = {
            "schema_id": ROWS_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "rerun": int(job.rerun),
            "mode": job.mode,
            "packet_id": job.packet_id,
            "combo_id": job.combo_id,
            "cell_id": job.cell_id,
            "tranche": job.tranche,
            "regime_label": job.regime_label,
            "cuda_device": job.cuda_device,
            "run_log": _rel(run_log),
            "hook_stream": _rel(hook_stream),
            "post_core_rows": int(len(post_rows)),
            "split_semantics": str(run_summary.get("split_semantics") or ""),
            "shadow_split_semantics": str(run_summary.get("shadow_split_semantics") or ""),
            "witness_policy_id": str(run_summary.get("normal_form_witness_policy_id") or ""),
            "appendix_c_event_policy_id": str(run_summary.get("appendix_c_event_policy_id") or ""),
            "appendix_c_action_policy_id": str(run_summary.get("appendix_c_action_policy_id") or ""),
            "appendix_c_action_enabled": bool(run_summary.get("appendix_c_action_enabled")),
            "appendix_c_event_status_counts": event_status_counts,
            "appendix_c_event_reason_counts": event_reason_counts,
            "appendix_c_action_status_counts": action_status_counts,
            "appendix_c_action_reason_counts": action_reason_counts,
            "packet_action_classification": action_classification,
            "action_positive": bool(action_positive),
            "observed_action_runtime_actions": observed_action_runtime_actions,
            "appendix_c_action_packet_admissible_fraction": float(
                run_summary.get("appendix_c_action_packet_admissible_fraction") or 0.0
            ),
            "dt_hash": str(run_summary.get("dt_hash") or ""),
            "core_step_hash": _hash_jsonish(core_step_series),
            "witness_event_step_hash": _hash_jsonish(witness_event_series),
            "action_step_hash": _hash_jsonish(action_series),
            "inherited_run_projection_hash": _hash_jsonish(inherited_projection),
            "policy_pins_pass": bool(
                str(run_summary.get("normal_form_witness_policy_id") or "") == str(args.normal_form_witness_policy_id)
                and str(run_summary.get("appendix_c_event_policy_id") or "") == str(args.appendix_c_event_policy_id)
                and str(run_summary.get("normal_form_authoritative_fitting_surface") or "") == "smoothed_C"
                and str(run_summary.get("normal_form_comparison_surface") or "") == "phi"
            ),
        }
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

    rows.sort(key=lambda r: (int(r["rerun"]), str(r["mode"]), str(r["tranche"]), str(r["combo_id"]), str(r["cell_id"])))

    by_key: dict[tuple[int, str, str, str], dict[str, dict[str, Any]]] = {}
    for row in rows:
        key = (int(row["rerun"]), str(row["packet_id"]), str(row["tranche"]), str(row["regime_label"]))
        by_key.setdefault(key, {})
        by_key[key][str(row["mode"])] = row

    pair_rows: list[dict[str, Any]] = []
    for key in sorted(by_key.keys()):
        pair = by_key[key]
        off = pair.get("baseline_non_preview")
        on = pair.get("preview_enabled")
        if off is None or on is None:
            continue
        pair_rows.append(
            {
                "schema_id": PAIR_SCHEMA_ID,
                "policy_id": POLICY_ID,
                "rerun": int(key[0]),
                "packet_id": str(key[1]),
                "tranche": str(key[2]),
                "regime_label": str(key[3]),
                "no_pde_mutation_pass": bool(
                    str(off.get("dt_hash") or "") == str(on.get("dt_hash") or "")
                    and str(off.get("core_step_hash") or "") == str(on.get("core_step_hash") or "")
                ),
                "no_inherited_surface_drift_pass": bool(
                    str(off.get("inherited_run_projection_hash") or "")
                    == str(on.get("inherited_run_projection_hash") or "")
                ),
                "no_upstream_witness_event_drift_pass": bool(
                    str(off.get("witness_event_step_hash") or "")
                    == str(on.get("witness_event_step_hash") or "")
                    and str(off.get("appendix_c_event_status_counts") or "")
                    == str(on.get("appendix_c_event_status_counts") or "")
                    and str(off.get("appendix_c_event_reason_counts") or "")
                    == str(on.get("appendix_c_event_reason_counts") or "")
                ),
                "no_split_runtime_semantics_intro_pass": bool(
                    str(off.get("split_semantics") or "") == "none"
                    and str(on.get("split_semantics") or "") == "none"
                    and str(off.get("shadow_split_semantics") or "") == str(on.get("shadow_split_semantics") or "")
                ),
                "off_action_classification": str(off.get("packet_action_classification") or "none"),
                "on_action_classification": str(on.get("packet_action_classification") or "none"),
                "off_action_runtime": list(off.get("observed_action_runtime_actions") or []),
                "on_action_runtime": list(on.get("observed_action_runtime_actions") or []),
            }
        )

    preview_rows = [r for r in rows if str(r.get("mode") or "") == "preview_enabled"]
    baseline_rows = [r for r in rows if str(r.get("mode") or "") == "baseline_non_preview"]
    preview_positive_stable_count = int(
        sum(1 for r in preview_rows if str(r.get("tranche") or "") == "stable_trusted_anchor" and bool(r.get("action_positive")))
    )
    preview_positive_non_stable_count = int(
        sum(1 for r in preview_rows if str(r.get("tranche") or "") != "stable_trusted_anchor" and bool(r.get("action_positive")))
    )
    preview_positive_negative_control_count = int(
        sum(1 for r in preview_rows if str(r.get("tranche") or "") == "negative_control" and bool(r.get("action_positive")))
    )

    # Determinism checks across reruns.
    class_by_mode_packet: dict[tuple[str, str, str], set[str]] = {}
    action_payload_hash_by_packet: dict[tuple[str, str], set[str]] = {}
    for r in rows:
        key = (str(r["mode"]), str(r["packet_id"]), str(r["tranche"]))
        class_by_mode_packet.setdefault(key, set()).add(str(r.get("packet_action_classification") or "none"))
        if str(r["mode"]) == "preview_enabled":
            hkey = (str(r["packet_id"]), str(r["tranche"]))
            action_payload_hash_by_packet.setdefault(hkey, set()).add(str(r.get("action_step_hash") or ""))

    classification_determinism_pass = all(len(v) == 1 for v in class_by_mode_packet.values())
    action_payload_determinism_pass = all(len(v) == 1 for v in action_payload_hash_by_packet.values())

    row_count_expected = int(args.reruns) * 16
    row_count_expected_pass = len(rows) == row_count_expected
    pair_row_count_expected_pass = len(pair_rows) == int(args.reruns) * 8
    policy_pins_all_pass = all(bool(r.get("policy_pins_pass")) for r in rows)
    no_pde_mutation_pass = all(bool(r.get("no_pde_mutation_pass")) for r in pair_rows)
    no_inherited_surface_drift_pass = all(bool(r.get("no_inherited_surface_drift_pass")) for r in pair_rows)
    no_upstream_witness_event_drift_pass = all(bool(r.get("no_upstream_witness_event_drift_pass")) for r in pair_rows)
    no_split_runtime_semantics_intro_pass = all(
        bool(r.get("no_split_runtime_semantics_intro_pass")) for r in pair_rows
    ) and all(
        all(str(x) not in PROHIBITED_SPLIT_RUNTIME_ACTIONS for x in (r.get("observed_action_runtime_actions") or []))
        for r in rows
    )
    no_non_stable_preview_action_pass = (
        preview_positive_non_stable_count == 0
        and preview_positive_negative_control_count == 0
        and all(
            str(r.get("packet_action_classification") or "none") == "none"
            for r in preview_rows
            if str(r.get("tranche") or "") == "negative_control"
        )
    )

    checks = {
        "row_count_expected_pass": bool(row_count_expected_pass),
        "pair_row_count_expected_pass": bool(pair_row_count_expected_pass),
        "policy_pins_all_pass": bool(policy_pins_all_pass),
        "no_pde_mutation_pass": bool(no_pde_mutation_pass),
        "no_inherited_surface_drift_pass": bool(no_inherited_surface_drift_pass),
        "no_upstream_witness_event_drift_pass": bool(no_upstream_witness_event_drift_pass),
        "no_non_stable_preview_action_pass": bool(no_non_stable_preview_action_pass),
        "classification_determinism_pass": bool(classification_determinism_pass),
        "action_payload_determinism_pass": bool(action_payload_determinism_pass),
        "no_split_runtime_semantics_intro_pass": bool(no_split_runtime_semantics_intro_pass),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w3_invariance_checks",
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
        },
        "counts": {
            "row_count": len(rows),
            "pair_row_count": len(pair_rows),
            "preview_positive_stable_count": preview_positive_stable_count,
            "preview_positive_non_stable_count": preview_positive_non_stable_count,
            "preview_positive_negative_control_count": preview_positive_negative_control_count,
        },
        "checks": checks,
    }

    reports = out_root / "reports"
    assignment_json = reports / "p22_appendix_f_w3_invariance_device_assignment_v1.json"
    rows_json = reports / "p22_appendix_f_w3_invariance_rows_v1.json"
    rows_csv = reports / "p22_appendix_f_w3_invariance_rows_v1.csv"
    pairs_json = reports / "p22_appendix_f_w3_invariance_pairs_v1.json"
    pairs_csv = reports / "p22_appendix_f_w3_invariance_pairs_v1.csv"
    summary_json = reports / "p22_appendix_f_w3_invariance_summary_v1.json"
    summary_md = reports / "p22_appendix_f_w3_invariance_summary_v1.md"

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
    _write_json(
        pairs_json,
        {
            "schema_id": PAIR_SCHEMA_ID,
            "policy_id": POLICY_ID,
            "generated_at_utc": _now_utc(),
            "row_count": len(pair_rows),
            "rows": pair_rows,
        },
    )
    _write_csv(pairs_csv, pair_rows)
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifacts = [
        assignment_json,
        rows_json,
        rows_csv,
        pairs_json,
        pairs_csv,
        summary_json,
        summary_md,
        action_policy_path,
    ]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "appendix_fa_w3_invariance_checks",
        },
        "artifacts": [_rel(p) for p in artifacts],
        "artifacts_sha256": {str(_rel(p)): _sha256(p) for p in artifacts},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)
    print(_rel(summary_json))


if __name__ == "__main__":
    main()
