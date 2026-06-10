#!/usr/bin/env python3
"""Run P21E E-001/I1 baseline envelope packets for r1/r2 roots."""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import os
import re
import subprocess
from copy import deepcopy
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
    *, cell: str, hook_stream_rel: str, run_summary_record: dict[str, Any], knob_echo_payload: dict[str, Any]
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
        "cell": cell,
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
            f"- cell: `{payload.get('cell')}`",
            f"- hook_stream: `{payload.get('hook_stream')}`",
            f"- sim_device: `{s.get('sim_device')}`",
            f"- spark_proxy_direct_force_scale: `{_fmt(s.get('spark_proxy_direct_force_scale'))}`",
            f"- spark_threshold_base: `{_fmt(s.get('spark_threshold_base'))}`",
            f"- spark_softness: `{_fmt(s.get('spark_softness'))}`",
            f"- spark_threshold_closure_slope: `{_fmt(s.get('spark_threshold_closure_slope'))}`",
            "",
        ]
    )


def _run_cell(
    *,
    repo_root: Path,
    root: Path,
    cell: str,
    force_scale: float,
    spark_softness: float,
    threshold_base: float,
    slope: float,
    headless_steps: int,
    snapshot_interval: int,
    cuda_device: str | None,
) -> dict[str, Any]:
    cell_root = root / cell
    cell_root.mkdir(parents=True, exist_ok=True)
    run_log = cell_root / "run.log"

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
        str((cell_root / "snapshots").resolve()),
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
    _run(sim_cmd, cwd=cell_root, env=env, stdout_path=run_log)

    hook_stream_rel = _extract_hook_stream(run_log)
    hook_stream = _resolve_hook_stream_path(repo_root=repo_root, packet_root=cell_root, hook_stream_rel=hook_stream_rel)

    dt_summary_paths: dict[str, Path] = {}
    dt_rows_paths: dict[str, Path] = {}
    for family in ("dip", "control", "shift"):
        s0, s1 = CELL_WINDOWS[cell][family]
        out_dir = cell_root / f"dt_{family}"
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
        dt_rows_paths[family] = out_dir / "reports" / "dt_collapse_rows_v1.json"

    section5_root = cell_root / "section5_levela"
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

    run_summary_record = _load_run_summary_record(hook_stream)
    knob_echo = _extract_knob_echo(run_log)
    run_summary_payload = _build_run_summary_payload(
        cell=cell,
        hook_stream_rel=hook_stream_rel,
        run_summary_record=run_summary_record,
        knob_echo_payload=knob_echo,
    )
    run_summary_json = cell_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    run_summary_md = cell_root / "reports" / "v21_run_summary_with_spark_provenance_v1.md"
    _write_json(run_summary_json, run_summary_payload)
    _write_text(run_summary_md, _run_summary_markdown(run_summary_payload))

    return {
        "cell_root": cell_root,
        "run_log": run_log,
        "hook_stream": hook_stream,
        "dt_summary_paths": dt_summary_paths,
        "dt_rows_paths": dt_rows_paths,
        "section5_json": section5_json,
        "section5_md": section5_md,
        "run_summary_json": run_summary_json,
        "run_summary_md": run_summary_md,
        "run_summary_payload": run_summary_payload,
    }


def _build_baseline_packet_summary(*, cell_artifacts: dict[str, dict[str, Any]], routeb_payload: dict[str, Any]) -> dict[str, Any]:
    out = {
        "schema_id": "p21e_stagea_baseline_packet_summary_v1",
        "policy_id": "p21e_stagea_baseline_packet_summary_policy_v1",
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
        "cell_windows": {},
        "routeb_key_findings": dict(routeb_payload.get("key_findings") or {}),
        "stagea_checks": {},
    }
    for cell in ("cell1", "cell4"):
        c = cell_artifacts[cell]
        dip = _read_json(c["dt_summary_paths"]["dip"]).get("selected_range") or {}
        control = _read_json(c["dt_summary_paths"]["control"]).get("selected_range") or {}
        shift = _read_json(c["dt_summary_paths"]["shift"]).get("selected_range") or {}
        out["cell_windows"][cell] = {"dip": dip, "control": control, "shift": shift}
        out["stagea_checks"][f"{cell}_dip_detected"] = dip.get("first_dip_step") is not None
        out["stagea_checks"][f"{cell}_control_negative"] = control.get("first_dip_step") is None
        out["stagea_checks"][f"{cell}_shift_negative"] = shift.get("first_dip_step") is None
    out["stagea_checks"]["routeb_timeshift_falsification_pass"] = bool(
        (routeb_payload.get("key_findings") or {}).get("timeshift_falsification_pass")
    )
    out["stagea_checks"]["all_pass"] = all(bool(v) for v in out["stagea_checks"].values())
    return out


def _baseline_md(payload: dict[str, Any]) -> str:
    checks = payload.get("stagea_checks") or {}
    return "\n".join(
        [
            "# P21E Stage-A Baseline Packet Summary",
            "",
            f"- all_pass: `{checks.get('all_pass')}`",
            f"- routeb_timeshift_falsification_pass: `{checks.get('routeb_timeshift_falsification_pass')}`",
            f"- cell1 first_dip_step: `{((payload.get('cell_windows') or {}).get('cell1') or {}).get('dip', {}).get('first_dip_step')}`",
            f"- cell4 first_dip_step: `{((payload.get('cell_windows') or {}).get('cell4') or {}).get('dip', {}).get('first_dip_step')}`",
            "",
        ]
    )


def _build_root_manifest(
    *,
    repo_root: Path,
    root: Path,
    experiment_id: str,
    iter_id: str,
    declared_artifacts: list[Path],
) -> None:
    payload = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "generated_at_utc": _now_utc(),
        "experiment_id": experiment_id,
        "iteration_context": [iter_id],
        "output_root": _rel(root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            "simulations/active/simulation-v21-cuda.py",
            "experiments/scripts/v20_dt_collapse_lens.py",
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
            "experiments/papers/21E-PehnomenonolgyExperiments.md",
            "experiments/papers/21F-PhenomenologyExperiments-Log.md",
        ],
        "declared_artifacts": [_rel(p, repo_root) for p in declared_artifacts],
        "artifact_hashes": {_rel(p, repo_root): _sha256(p) for p in declared_artifacts if p.exists()},
        "hash_meta": {
            "hash_alg": "sha256",
            "hash_canonicalization": "raw_bytes_for_files",
            "manifest_hash_canonicalization": "canonical_json_sorted_keys_without_manifest_hash_field",
        },
        "repo_git_rev": _git_rev(repo_root),
        "repo_dirty": _git_dirty(repo_root),
        "scope": {"lane": "explore_only", "non_promotion": True, "claim_surface_change_allowed": False},
    }
    payload["manifest_hash_sha256"] = _canonical_hash(payload)
    _write_json(root / "p21e_root_manifest_v1.json", payload)


def _run_baseline_root(
    *,
    repo_root: Path,
    out_root: Path,
    root_label: str,
    force_scale: float,
    spark_softness: float,
    threshold_base: float,
    slope: float,
    headless_steps: int,
    snapshot_interval: int,
    cell_cuda_devices: dict[str, str | None],
    max_workers: int,
) -> None:
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {out_root}")
    out_root.mkdir(parents=True, exist_ok=True)

    jobs = [("cell1", cell_cuda_devices.get("cell1")), ("cell4", cell_cuda_devices.get("cell4"))]
    worker_count = max(1, min(int(max_workers), len(jobs)))
    cell_artifacts: dict[str, dict[str, Any]] = {}
    if worker_count == 1:
        for cell, device in jobs:
            cell_artifacts[cell] = _run_cell(
                repo_root=repo_root,
                root=out_root,
                cell=cell,
                force_scale=force_scale,
                spark_softness=spark_softness,
                threshold_base=threshold_base,
                slope=slope,
                headless_steps=headless_steps,
                snapshot_interval=snapshot_interval,
                cuda_device=device,
            )
    else:
        with concurrent.futures.ThreadPoolExecutor(max_workers=worker_count) as ex:
            futures: dict[concurrent.futures.Future[dict[str, Any]], str] = {}
            for cell, device in jobs:
                fut = ex.submit(
                    _run_cell,
                    repo_root=repo_root,
                    root=out_root,
                    cell=cell,
                    force_scale=force_scale,
                    spark_softness=spark_softness,
                    threshold_base=threshold_base,
                    slope=slope,
                    headless_steps=headless_steps,
                    snapshot_interval=snapshot_interval,
                    cuda_device=device,
                )
                futures[fut] = cell
            for fut in concurrent.futures.as_completed(futures):
                cell_artifacts[futures[fut]] = fut.result()

    routeb_root = out_root / "routeb_evaluability"
    _run(
        [
            str(repo_root / "venv/bin/python"),
            "experiments/scripts/v21_dt_collapse_routeb_evaluability.py",
            "build-report",
            "--cell1-dip-summary",
            _rel(cell_artifacts["cell1"]["dt_summary_paths"]["dip"], repo_root),
            "--cell1-control-summary",
            _rel(cell_artifacts["cell1"]["dt_summary_paths"]["control"], repo_root),
            "--cell1-shift-summary",
            _rel(cell_artifacts["cell1"]["dt_summary_paths"]["shift"], repo_root),
            "--cell4-dip-summary",
            _rel(cell_artifacts["cell4"]["dt_summary_paths"]["dip"], repo_root),
            "--cell4-control-summary",
            _rel(cell_artifacts["cell4"]["dt_summary_paths"]["control"], repo_root),
            "--cell4-shift-summary",
            _rel(cell_artifacts["cell4"]["dt_summary_paths"]["shift"], repo_root),
            "--routeb-policy-id",
            "p21e_routeb_evaluability_packets_v1",
            "--out-dir",
            _rel(routeb_root, repo_root),
        ],
        cwd=repo_root,
    )
    routeb_json = routeb_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.json"
    routeb_md = routeb_root / "reports" / "dt_collapse_routeb_evaluability_report_v1.md"
    routeb_payload = _read_json(routeb_json)

    baseline_payload = _build_baseline_packet_summary(cell_artifacts=cell_artifacts, routeb_payload=routeb_payload)
    baseline_json = out_root / "reports" / "p21e_stagea_baseline_packet_summary_v1.json"
    baseline_md = out_root / "reports" / "p21e_stagea_baseline_packet_summary_v1.md"
    _write_json(baseline_json, baseline_payload)
    _write_text(baseline_md, _baseline_md(baseline_payload))

    declared: list[Path] = [baseline_json, baseline_md, routeb_json, routeb_md]
    for cell in ("cell1", "cell4"):
        c = cell_artifacts[cell]
        declared.extend(
            [
                c["run_summary_json"],
                c["run_summary_md"],
                c["section5_json"],
                c["section5_md"],
            ]
        )
        for family in ("dip", "control", "shift"):
            declared.append(c["dt_summary_paths"][family])
            declared.append(c["dt_rows_paths"][family])

    scheduler_json = out_root / "reports" / "p21e_i1_baseline_scheduler_table_v1.json"
    scheduler_payload = {
        "schema_id": "p21e_i1_baseline_scheduler_table_v1",
        "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
        "root_label": root_label,
        "out_root": str(out_root.resolve()),
        "max_workers": worker_count,
        "rows": [
            {
                "root_label": root_label,
                "cell": cell,
                "cuda_device": cell_cuda_devices.get(cell),
                "cell_root": str((out_root / cell).resolve()),
            }
            for cell in ("cell1", "cell4")
        ],
    }
    _write_json(scheduler_json, scheduler_payload)
    declared.append(scheduler_json)

    _build_root_manifest(
        repo_root=repo_root,
        root=out_root,
        experiment_id="E-001",
        iter_id="I1",
        declared_artifacts=declared,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run E-001 baseline packets (r1/r2) under locked envelope.")
    ap.add_argument("--out-root-r1", required=True)
    ap.add_argument("--out-root-r2", required=True)
    ap.add_argument("--headless-steps", type=int, default=700)
    ap.add_argument("--snapshot-interval", type=int, default=100)
    ap.add_argument("--cuda-devices", default="")
    ap.add_argument("--max-workers", type=int, default=0)
    ap.add_argument("--cuda-device-r1", default=None)
    ap.add_argument("--cuda-device-r2", default=None)
    ap.add_argument("--force-scale", type=float, default=0.05)
    ap.add_argument("--spark-softness", type=float, default=0.08)
    ap.add_argument("--spark-threshold-base", type=float, default=0.50)
    ap.add_argument("--spark-threshold-closure-slope", type=float, default=0.35)
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    r1 = (repo_root / args.out_root_r1).resolve()
    r2 = (repo_root / args.out_root_r2).resolve()

    if r1.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {r1}")
    if r2.exists():
        raise ValueError(f"Output root already exists; immutable-root policy requires new root: {r2}")

    explicit_devices = _parse_device_list(str(args.cuda_devices))
    assignment_order = [("r1", "cell1"), ("r1", "cell4"), ("r2", "cell1"), ("r2", "cell4")]
    root_cell_device: dict[str, dict[str, str | None]] = {
        "r1": {"cell1": None, "cell4": None},
        "r2": {"cell1": None, "cell4": None},
    }
    if explicit_devices:
        for idx, (root_label, cell) in enumerate(assignment_order):
            root_cell_device[root_label][cell] = explicit_devices[idx % len(explicit_devices)]
    else:
        root_cell_device["r1"]["cell1"] = args.cuda_device_r1
        root_cell_device["r1"]["cell4"] = args.cuda_device_r1
        root_cell_device["r2"]["cell1"] = args.cuda_device_r2
        root_cell_device["r2"]["cell4"] = args.cuda_device_r2

    default_workers = len(explicit_devices) if explicit_devices else 1
    max_workers = int(args.max_workers) if int(args.max_workers) > 0 else default_workers
    max_workers = max(1, min(max_workers, 4))

    r1_device_set = {d for d in root_cell_device["r1"].values() if d is not None}
    r2_device_set = {d for d in root_cell_device["r2"].values() if d is not None}
    roots_can_run_concurrently = bool(explicit_devices) and r1_device_set.isdisjoint(r2_device_set)

    if roots_can_run_concurrently:
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as ex:
            futures = [
                ex.submit(
                    _run_baseline_root,
                    repo_root=repo_root,
                    out_root=r1,
                    root_label="r1",
                    force_scale=float(args.force_scale),
                    spark_softness=float(args.spark_softness),
                    threshold_base=float(args.spark_threshold_base),
                    slope=float(args.spark_threshold_closure_slope),
                    headless_steps=int(args.headless_steps),
                    snapshot_interval=int(args.snapshot_interval),
                    cell_cuda_devices=root_cell_device["r1"],
                    max_workers=max_workers,
                ),
                ex.submit(
                    _run_baseline_root,
                    repo_root=repo_root,
                    out_root=r2,
                    root_label="r2",
                    force_scale=float(args.force_scale),
                    spark_softness=float(args.spark_softness),
                    threshold_base=float(args.spark_threshold_base),
                    slope=float(args.spark_threshold_closure_slope),
                    headless_steps=int(args.headless_steps),
                    snapshot_interval=int(args.snapshot_interval),
                    cell_cuda_devices=root_cell_device["r2"],
                    max_workers=max_workers,
                ),
            ]
            for fut in concurrent.futures.as_completed(futures):
                fut.result()
    else:
        _run_baseline_root(
            repo_root=repo_root,
            out_root=r1,
            root_label="r1",
            force_scale=float(args.force_scale),
            spark_softness=float(args.spark_softness),
            threshold_base=float(args.spark_threshold_base),
            slope=float(args.spark_threshold_closure_slope),
            headless_steps=int(args.headless_steps),
            snapshot_interval=int(args.snapshot_interval),
            cell_cuda_devices=root_cell_device["r1"],
            max_workers=max_workers,
        )
        _run_baseline_root(
            repo_root=repo_root,
            out_root=r2,
            root_label="r2",
            force_scale=float(args.force_scale),
            spark_softness=float(args.spark_softness),
            threshold_base=float(args.spark_threshold_base),
            slope=float(args.spark_threshold_closure_slope),
            headless_steps=int(args.headless_steps),
            snapshot_interval=int(args.snapshot_interval),
            cell_cuda_devices=root_cell_device["r2"],
            max_workers=max_workers,
        )

    print(
        json.dumps(
            {
                "status": "ok",
                "r1_root": str(r1),
                "r2_root": str(r2),
                "manifest_r1": str(r1 / "p21e_root_manifest_v1.json"),
                "manifest_r2": str(r2 / "p21e_root_manifest_v1.json"),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
