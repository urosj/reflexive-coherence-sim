#!/usr/bin/env python3
"""Run Phase-B runtime parity/readability recheck for v22 carried-forward + additive witness surfaces."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
POLICY_ID = "p22_phaseb_runtime_parity_readability_recheck_v1"
SUMMARY_SCHEMA_ID = "p22_phaseb_runtime_parity_readability_summary_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p22_output_manifest_v1"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)

CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {
        "dip": (500, 600),
        "control": (300, 400),
        "shift": (600, 700),
    },
    "cell4": {
        "dip": (400, 500),
        "control": (250, 350),
        "shift": (500, 600),
    },
}

CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}


def _now_utc() -> str:
    return datetime.now(timezone.utc).isoformat()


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


def _ensure_output_root(out_root: Path, allow_overwrite: bool) -> None:
    if out_root.exists():
        existing = list(out_root.iterdir())
        if existing and not allow_overwrite:
            raise ValueError(
                f"Output root exists and is non-empty: {out_root}. "
                "Use a new immutable root or pass --allow-overwrite."
            )
    out_root.mkdir(parents=True, exist_ok=True)


def _run(cmd: list[str], *, cwd: Path, env: dict[str, str] | None = None, stdout_path: Path | None = None) -> None:
    if stdout_path is not None:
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
        return
    proc = subprocess.run(cmd, cwd=cwd, env=env, check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            "Command failed with non-zero exit code.\n"
            f"cmd={shlex.join(cmd)}\n"
            f"stdout={proc.stdout}"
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


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected object payload: {path}")
    return payload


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


def _matches_locked_envelope(row: dict[str, Any]) -> bool:
    expected = {
        "homeostat_mode": "domain",
        "homeostat_target": "A_active",
        "homeostat_setpoint_policy": "VALUE",
        "closure_mode": "soft",
        "domain_mode": "adaptive",
        "nonlocal_mode": "on",
        "domain_adapt_interval": 3,
    }
    for key, val in expected.items():
        if row.get(key) != val:
            return False
    float_expected = {
        "homeostat_gain": 0.0005,
        "homeostat_cap": 0.02,
        "homeostat_ema_gamma": 0.02,
        "spark_proxy_direct_force_scale": 0.05,
        "spark_softness": 0.08,
        "spark_threshold_base": 0.5,
        "spark_threshold_closure_slope": 0.35,
    }
    for key, val in float_expected.items():
        obs = row.get(key)
        if not isinstance(obs, (int, float)):
            return False
        if abs(float(obs) - float(val)) > 1e-9:
            return False
    return True


def _summary_md(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P22 Phase-B Runtime Parity/Readability Recheck",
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
        if key == "all_pass":
            continue
        lines.append(f"- `{key}`: `{checks[key]}`")
    lines.append("")
    return "\n".join(lines) + "\n"


def _parse_cuda_devices(text: str) -> list[str]:
    devices = [token.strip() for token in str(text).split(",") if token.strip()]
    if not devices:
        raise ValueError("--cuda-devices must specify at least one device id")
    return devices


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out-root",
        default="outputs/p22/S013-e004-i3-runtime-parity-readability-recheck-2026-03-13-r2",
        help="Deterministic output root for parity/readability recheck.",
    )
    parser.add_argument("--headless-steps", type=int, default=700)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument(
        "--normal-form-witness-every-n-steps",
        type=int,
        default=10,
        help="Sampling cadence for additive normal-form witness fields.",
    )
    parser.add_argument(
        "--cuda-devices",
        type=str,
        default="0,1",
        help="Comma-separated CUDA device ids used in round-robin for per-cell runs.",
    )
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
    cuda_devices = _parse_cuda_devices(args.cuda_devices)
    cell_order = ("cell1", "cell4")
    cell_device_map = {cell_id: cuda_devices[idx % len(cuda_devices)] for idx, cell_id in enumerate(cell_order)}

    run_logs: dict[str, Path] = {}
    hook_streams: dict[str, Path] = {}
    run_summary_rows: dict[str, dict[str, Any]] = {}
    first_post_core_rows: dict[str, dict[str, Any]] = {}
    dt_summary_paths: dict[str, Path] = {}

    def _run_cell(cell_id: str, cuda_device: str) -> tuple[str, Path, Path, dict[str, Any], dict[str, Any]]:
        sim_root = out_root / cell_id
        run_log = sim_root / "run.log"
        telemetry_dir = out_root / "telemetry" / cell_id

        sim_cmd = [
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
            str((sim_root / "snapshots").resolve()),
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
            "0.5",
            "--spark-threshold-closure-slope",
            "0.35",
            "--metric-blend",
            "0.05",
            "--k-iso-eps",
            "0.001",
            "--init-mode",
            "field",
            "--init-field",
            str((ROOT / CELL_INIT_FIELDS[cell_id]).resolve()),
            "--init-field-key",
            "C0",
            "--init-flux-hints",
            "off",
            "--normal-form-witness-enabled",
            "--normal-form-authoritative-fitting-surface",
            "smoothed_C",
            "--normal-form-comparison-surface",
            "phi",
            "--normal-form-witness-every-n-steps",
            str(int(args.normal_form_witness_every_n_steps)),
        ]

        env = dict(os.environ)
        env["RC_READBACK_HOOKS"] = "1"
        env["RC_READBACK_TELEMETRY_BASE_DIR"] = str(telemetry_dir)
        env["RC_V21_SPARK_PROXY_DIRECT_FORCE_SCALE"] = "0.05"
        env["CUDA_VISIBLE_DEVICES"] = str(cuda_device)

        _run(sim_cmd, cwd=ROOT, env=env, stdout_path=run_log)
        hook_stream = _extract_hook_stream(run_log)

        hook_records = _load_hook_records(hook_stream)
        run_summary = [r for r in hook_records if str(r.get("stage") or "") == "run_summary"]
        if not run_summary:
            raise ValueError(f"No run_summary record found in hook stream for {cell_id}")
        first_post_core = next((r for r in hook_records if str(r.get("stage") or "") == "post_core_pre_closure"), None)
        if first_post_core is None:
            raise ValueError(f"No post_core_pre_closure records found for {cell_id}")
        return cell_id, run_log, hook_stream, run_summary[-1], first_post_core

    if len(cell_order) > 1 and len(cuda_devices) > 1:
        max_workers = min(len(cell_order), len(cuda_devices))
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            future_map = {
                executor.submit(_run_cell, cell_id, cell_device_map[cell_id]): cell_id for cell_id in cell_order
            }
            for future in as_completed(future_map):
                cell_id, run_log, hook_stream, run_summary_row, first_post_core_row = future.result()
                run_logs[cell_id] = run_log
                hook_streams[cell_id] = hook_stream
                run_summary_rows[cell_id] = run_summary_row
                first_post_core_rows[cell_id] = first_post_core_row
    else:
        for cell_id in cell_order:
            cell_id, run_log, hook_stream, run_summary_row, first_post_core_row = _run_cell(
                cell_id, cell_device_map[cell_id]
            )
            run_logs[cell_id] = run_log
            hook_streams[cell_id] = hook_stream
            run_summary_rows[cell_id] = run_summary_row
            first_post_core_rows[cell_id] = first_post_core_row

    for cell_id in cell_order:
        hook_stream = hook_streams[cell_id]
        for family in ("dip", "control", "shift"):
            s0, s1 = CELL_WINDOWS[cell_id][family]
            out_dir = out_root / (
                f"v21-gic-dt-collapse-r6-{cell_id}-{family}-{s0}-{s1}-"
                "p22-phaseb-runtime-parity-readability-v1"
            )
            cmd = [
                str(ROOT / "venv/bin/python"),
                "experiments/scripts/v20_dt_collapse_lens.py",
                "analyze-range",
                "--hook-stream",
                _rel(hook_stream),
                "--s0",
                str(s0),
                "--s1",
                str(s1),
                "--out-dir",
                _rel(out_dir),
            ]
            _run(cmd, cwd=ROOT)
            dt_summary_paths[f"{cell_id}_{family}"] = out_dir / "reports" / "dt_collapse_summary_v1.json"

    routeb_root = out_root / "routeb_evaluability"
    routeb_cmd = [
        str(ROOT / "venv/bin/python"),
        "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
        "build-report",
        "--cell1-dip-summary",
        _rel(dt_summary_paths["cell1_dip"]),
        "--cell1-control-summary",
        _rel(dt_summary_paths["cell1_control"]),
        "--cell1-shift-summary",
        _rel(dt_summary_paths["cell1_shift"]),
        "--cell4-dip-summary",
        _rel(dt_summary_paths["cell4_dip"]),
        "--cell4-control-summary",
        _rel(dt_summary_paths["cell4_control"]),
        "--cell4-shift-summary",
        _rel(dt_summary_paths["cell4_shift"]),
        "--routeb-policy-id",
        POLICY_ID,
        "--out-dir",
        _rel(routeb_root),
    ]
    _run(routeb_cmd, cwd=ROOT)
    routeb_report = routeb_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json"

    stability_root = out_root / "routeb_window_stability"
    stability_cmd = [
        str(ROOT / "venv/bin/python"),
        "experiments/scripts/v21_dt_collapse_routeb_window_stability.py",
        "build-report",
    ]
    for p in dt_summary_paths.values():
        stability_cmd.extend(["--summary", _rel(p)])
    stability_cmd.extend(["--expected-offset", "0"])
    stability_cmd.extend(
        [
            "--window-stability-policy-id",
            POLICY_ID,
            "--out-dir",
            _rel(stability_root),
        ]
    )
    _run(stability_cmd, cwd=ROOT)
    stability_report = stability_root / "reports" / "dt_collapse_routeb_window_stability_v1.json"

    dt_payloads = {k: _read_json(v) for k, v in dt_summary_paths.items()}
    routeb_payload = _read_json(routeb_report)
    stability_payload = _read_json(stability_report)

    checks = {
        "sim_device_cuda_both_cells": all(
            str(run_summary_rows[cell_id].get("sim_device") or "") == "cuda" for cell_id in ("cell1", "cell4")
        ),
        "sim_family_v22_both_cells": all(
            str(run_summary_rows[cell_id].get("sim_family") or "") == "v22" for cell_id in ("cell1", "cell4")
        ),
        "split_semantics_none_both_cells": all(
            str(run_summary_rows[cell_id].get("split_semantics") or "") == "none" for cell_id in ("cell1", "cell4")
        ),
        "locked_envelope_matches_21e_A": all(
            _matches_locked_envelope(run_summary_rows[cell_id]) for cell_id in ("cell1", "cell4")
        ),
        "carryforward_shadow_semantics_present": all(
            bool(run_summary_rows[cell_id].get("shadow_split_semantics")) for cell_id in ("cell1", "cell4")
        ),
        "carryforward_topology_policy_present": all(
            bool(run_summary_rows[cell_id].get("topology_witness_policy_id")) for cell_id in ("cell1", "cell4")
        ),
        "carryforward_shadow_partition_policy_present": all(
            bool(run_summary_rows[cell_id].get("shadow_partition_policy_id")) for cell_id in ("cell1", "cell4")
        ),
        "normal_form_enabled_run_summary": all(
            bool(run_summary_rows[cell_id].get("normal_form_witness_enabled")) for cell_id in ("cell1", "cell4")
        ),
        "normal_form_authoritative_surface_locked": all(
            str(run_summary_rows[cell_id].get("normal_form_authoritative_fitting_surface") or "") == "smoothed_C"
            for cell_id in ("cell1", "cell4")
        ),
        "normal_form_policy_ids_present": all(
            bool(
                run_summary_rows[cell_id].get("normal_form_witness_policy_id")
                and run_summary_rows[cell_id].get("normal_form_authoritative_fitting_surface_policy_id")
                and run_summary_rows[cell_id].get("normal_form_candidate_policy_id")
                and run_summary_rows[cell_id].get("normal_form_quartic_fit_policy_id")
                and run_summary_rows[cell_id].get("normal_form_persistence_policy_id")
            )
            for cell_id in ("cell1", "cell4")
        ),
        "normal_form_first_packet_fields_present": all(
            "normal_form_witness_enabled" in first_post_core_rows[cell_id]
            and "normal_form_authoritative_fitting_surface" in first_post_core_rows[cell_id]
            and "normal_form_witness_policy_id" in first_post_core_rows[cell_id]
            and "normal_form_authoritative_fitting_surface_policy_id" in first_post_core_rows[cell_id]
            for cell_id in ("cell1", "cell4")
        ),
        "normal_form_first_packet_sampled": all(
            bool(first_post_core_rows[cell_id].get("normal_form_witness_sampled")) for cell_id in ("cell1", "cell4")
        ),
        "dt_summary_schemas_ok": all(
            str(payload.get("schema_id") or "") == "v20_dt_collapse_summary_v1" for payload in dt_payloads.values()
        ),
        "routeb_report_schema_ok": str(routeb_payload.get("schema_id") or "")
        == "v20_dt_collapse_routeb_evaluability_report_v1",
        "routeb_report_readable": bool((routeb_payload.get("key_findings") or {}).get("timeshift_falsification_pass") is not None),
        "window_stability_schema_ok": str(stability_payload.get("schema_id") or "")
        == "v20_dt_collapse_routeb_window_stability_v1",
        "window_stability_readable": bool(
            (stability_payload.get("key_findings") or {}).get("routeb_local_window_stability_pass") is not None
        ),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseB_runtime_parity_readability_recheck",
        },
        "checks": checks,
        "artifacts": {
            **{f"run_log_{cell_id}": _rel(path) for cell_id, path in run_logs.items()},
            **{f"hook_stream_{cell_id}": _rel(path) for cell_id, path in hook_streams.items()},
            "routeb_report": _rel(routeb_report),
            "window_stability_report": _rel(stability_report),
            **{f"dt_summary_{k}": _rel(v) for k, v in dt_summary_paths.items()},
        },
    }

    reports = out_root / "reports"
    summary_json = reports / "p22_phaseb_runtime_parity_readability_summary_v1.json"
    summary_md = reports / "p22_phaseb_runtime_parity_readability_summary_v1.md"
    _write_json(summary_json, summary)
    _write_text(summary_md, _summary_md(summary))

    artifact_paths = [summary_json, summary_md, routeb_report, stability_report]
    artifact_paths.extend(run_logs.values())
    artifact_paths.extend(hook_streams.values())
    artifact_paths.extend(dt_summary_paths.values())

    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": _now_utc(),
        "output_root": _rel(out_root),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "phaseB_runtime_parity_readability_recheck",
        },
        "checks": checks,
        "artifacts": [_rel(p) for p in artifact_paths],
        "artifact_hashes": {_rel(p): _sha256(p) for p in artifact_paths},
    }
    _write_json(out_root / "p22_root_manifest_v1.json", manifest)


if __name__ == "__main__":
    main()
