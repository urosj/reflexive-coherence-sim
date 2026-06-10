#!/usr/bin/env python3
"""Run a 4-example video pack under locked P21E envelope settings.

Execution shape (locked):
- 1 experiment root
- 4 combo roots (1 per CUDA device)
- 8 cell packet roots (4 combos x 2 cells)

Primary outputs:
- MP4 video per combo/cell (snapshot cadence every 10 steps by default)
- Standard run artifacts for later analysis (hook stream, dt lens summaries,
  section5 level-a, run summary payload, manifests)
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

ROOT = Path(__file__).resolve().parents[2]

HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
KNOB_ECHO_RE = re.compile(r"^\[P18_KNOB_ECHO\]\s+(?P<payload>\{.+\})$", re.MULTILINE)
COMBO_RE = re.compile(r"^fs(?P<fs>\d+p\d+)-tb(?P<tb>\d+p\d+)-ss(?P<ss>\d+p\d+)-sl(?P<sl>\d+p\d+)$")

CELL_WINDOWS: dict[str, dict[str, tuple[int, int]]] = {
    "cell1": {"dip": (500, 600), "control": (300, 400), "shift": (600, 700)},
    "cell4": {"dip": (400, 500), "control": (250, 350), "shift": (500, 600)},
}

CELL_INIT_FIELDS: dict[str, str] = {
    "cell1": "outputs/landscapes/cell-1-nx512/init_field.npz",
    "cell4": "outputs/landscapes/cell-4-nx512/init_field.npz",
}

FOUR_EXAMPLES: list[tuple[str, str]] = [
    ("stable_a", "fs0p00-tb0p50-ss0p08-sl0p35"),
    ("stable_b", "fs0p10-tb0p50-ss0p08-sl0p50"),
    ("unstable_a", "fs0p00-tb0p50-ss0p05-sl0p50"),
    ("unstable_b", "fs0p10-tb0p50-ss0p05-sl0p35"),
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


def _write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    if not rows:
        raise ValueError(f"Cannot write empty CSV: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def _write_markdown_table(path: Path, title: str, headers: list[str], rows: list[list[str]]) -> None:
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
    for row in rows:
        lines.append("| " + " | ".join(row) + " |")
    lines.append("")
    _write_text(path, "\n".join(lines))


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: dict[str, Any]) -> str:
    data = dict(payload)
    data.pop("manifest_hash_sha256", None)
    raw = json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("utf-8")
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
        subprocess.run(cmd, cwd=cwd, env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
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


def _parse_combo(combo_id: str) -> tuple[float, float, float, float]:
    m = COMBO_RE.match(combo_id)
    if m is None:
        raise ValueError(f"Invalid combo id: {combo_id}")
    fs = float(m.group("fs").replace("p", "."))
    tb = float(m.group("tb").replace("p", "."))
    ss = float(m.group("ss").replace("p", "."))
    sl = float(m.group("sl").replace("p", "."))
    return fs, tb, ss, sl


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
        "policy_id": "p21e_video_examples_run_summary_policy_v1",
        "row_id": row_id,
        "hook_stream": hook_stream_rel,
        "run_summary_record": run_summary_record,
        "summary": summary,
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
    }


@dataclass
class CellResult:
    combo_id: str
    combo_label: str
    cell_id: str
    packet_root: Path
    run_log: Path
    hook_stream_path: Path
    run_summary_path: Path
    section5_path: Path
    dt_paths: dict[str, Path]
    video_mp4_path: Path
    cell_manifest_path: Path


@dataclass
class ComboResult:
    combo_id: str
    combo_label: str
    assigned_device: str | None
    combo_root: Path
    cell_results: dict[str, CellResult]
    combo_manifest_path: Path


def _run_cell_packet(
    *,
    repo_root: Path,
    out_root: Path,
    combo_id: str,
    combo_label: str,
    cell_id: str,
    force_scale: float,
    threshold_base: float,
    spark_softness: float,
    spark_threshold_closure_slope: float,
    headless_steps: int,
    snapshot_interval: int,
    cuda_visible_device: str | None,
) -> CellResult:
    packet_root = out_root / combo_id / cell_id
    packet_root.mkdir(parents=True, exist_ok=True)
    run_log = packet_root / "run.log"
    video_dir = packet_root / "video"
    video_dir.mkdir(parents=True, exist_ok=True)
    video_mp4 = video_dir / f"{combo_id}-{cell_id}.mp4"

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
        "--fps",
        "10",
        "--animate-interval",
        "100",
        "--video-out",
        str(video_mp4.resolve()),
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
    _run(sim_cmd, cwd=packet_root, env=env, stdout_path=run_log)

    hook_stream_rel = _extract_hook_stream(run_log)
    hook_stream_path = _resolve_hook_stream_path(
        repo_root=repo_root,
        packet_root=packet_root,
        hook_stream_rel=hook_stream_rel,
    )

    dt_paths: dict[str, Path] = {}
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
            stdout_path=out_dir / "lens.log",
        )
        dt_paths[family] = out_dir / "reports" / "dt_collapse_summary_v1.json"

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
        stdout_path=section5_root / "section5.log",
    )
    section5_path = section5_root / "reports" / "v21_section5_levela_diagnostics_v1.json"

    run_summary_record = _load_run_summary_record(hook_stream_path)
    knob_echo = _extract_knob_echo(run_log)
    run_summary_payload = _build_run_summary_payload(
        row_id=f"{cell_id}-{combo_id}",
        hook_stream_rel=hook_stream_rel,
        run_summary_record=run_summary_record,
        knob_echo_payload=knob_echo,
    )
    run_summary_path = packet_root / "reports" / "v21_run_summary_with_spark_provenance_v1.json"
    _write_json(run_summary_path, run_summary_payload)

    required = [
        run_log,
        hook_stream_path,
        dt_paths["dip"],
        dt_paths["control"],
        dt_paths["shift"],
        section5_path,
        run_summary_path,
        video_mp4,
    ]
    missing = [_rel(p, repo_root) for p in required if not p.exists()]
    cell_manifest = {
        "schema_id": "p21e_i10_video_example_cell_manifest_v1",
        "policy_id": "p21e_i10_video_examples_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "combo_id": combo_id,
        "combo_label": combo_label,
        "cell_id": cell_id,
        "required_artifacts": [_rel(p, repo_root) for p in required],
        "missing_artifacts": sorted(missing),
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    cell_manifest["manifest_hash_sha256"] = _canonical_hash(cell_manifest)
    cell_manifest_path = packet_root / "p21e_i10_video_example_cell_manifest_v1.json"
    _write_json(cell_manifest_path, cell_manifest)

    return CellResult(
        combo_id=combo_id,
        combo_label=combo_label,
        cell_id=cell_id,
        packet_root=packet_root,
        run_log=run_log,
        hook_stream_path=hook_stream_path,
        run_summary_path=run_summary_path,
        section5_path=section5_path,
        dt_paths=dt_paths,
        video_mp4_path=video_mp4,
        cell_manifest_path=cell_manifest_path,
    )


def _run_combo(
    *,
    repo_root: Path,
    out_root: Path,
    combo_label: str,
    combo_id: str,
    cuda_device: str | None,
    headless_steps: int,
    snapshot_interval: int,
) -> ComboResult:
    fs, tb, ss, sl = _parse_combo(combo_id)
    combo_root = out_root / combo_id
    combo_root.mkdir(parents=True, exist_ok=True)

    cell_results: dict[str, CellResult] = {}
    for cell_id in ("cell1", "cell4"):
        cell_results[cell_id] = _run_cell_packet(
            repo_root=repo_root,
            out_root=out_root,
            combo_id=combo_id,
            combo_label=combo_label,
            cell_id=cell_id,
            force_scale=fs,
            threshold_base=tb,
            spark_softness=ss,
            spark_threshold_closure_slope=sl,
            headless_steps=headless_steps,
            snapshot_interval=snapshot_interval,
            cuda_visible_device=cuda_device,
        )

    required = [
        cell_results["cell1"].cell_manifest_path,
        cell_results["cell4"].cell_manifest_path,
        cell_results["cell1"].video_mp4_path,
        cell_results["cell4"].video_mp4_path,
    ]
    missing = [_rel(p, repo_root) for p in required if not p.exists()]
    combo_manifest = {
        "schema_id": "p21e_i10_video_example_combo_manifest_v1",
        "policy_id": "p21e_i10_video_examples_packet_policy_v1",
        "generated_at_utc": _now_utc(),
        "combo_id": combo_id,
        "combo_label": combo_label,
        "force_scale": fs,
        "spark_threshold_base": tb,
        "spark_softness": ss,
        "spark_threshold_closure_slope": sl,
        "cuda_device_assigned": cuda_device,
        "required_artifacts": [_rel(p, repo_root) for p in required],
        "missing_artifacts": sorted(missing),
        "all_required_artifacts_present": len(missing) == 0,
        "artifact_hashes": {_rel(p, repo_root): _sha256_path(p) for p in required if p.exists()},
        "scope": {"lane": "explore_only", "non_promotion": True},
    }
    combo_manifest["manifest_hash_sha256"] = _canonical_hash(combo_manifest)
    combo_manifest_path = combo_root / "p21e_i10_video_example_combo_manifest_v1.json"
    _write_json(combo_manifest_path, combo_manifest)

    return ComboResult(
        combo_id=combo_id,
        combo_label=combo_label,
        assigned_device=cuda_device,
        combo_root=combo_root,
        cell_results=cell_results,
        combo_manifest_path=combo_manifest_path,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Run P21E 4-example video pack with locked envelope.")
    ap.add_argument("--out-root", required=True, help="Output root under outputs/p21e/Sxx-*.")
    ap.add_argument("--headless-steps", type=int, default=1000)
    ap.add_argument("--snapshot-interval", type=int, default=10)
    ap.add_argument(
        "--cuda-devices",
        default="",
        help="Comma-separated CUDA devices (default: CUDA_VISIBLE_DEVICES or detected devices).",
    )
    ap.add_argument(
        "--max-workers",
        type=int,
        default=0,
        help="Max concurrent combo workers (default: min(combo_count, device_count)).",
    )
    args = ap.parse_args()

    repo_root = ROOT.resolve()
    out_root = (repo_root / args.out_root).resolve()
    if out_root.exists():
        raise ValueError(f"Output root already exists; immutable root required: {out_root}")
    reports_root = out_root / "reports"
    reports_root.mkdir(parents=True, exist_ok=True)

    requested_devices = _parse_device_list(str(args.cuda_devices))
    if requested_devices:
        cuda_devices = requested_devices
    else:
        visible = _parse_device_list(str(os.environ.get("CUDA_VISIBLE_DEVICES") or ""))
        if visible:
            cuda_devices = visible
        else:
            detected = _detect_cuda_devices()
            cuda_devices = detected if detected else ["0"]
    if not cuda_devices:
        raise ValueError("No CUDA devices resolved.")
    if len(cuda_devices) < 4:
        raise ValueError(f"Expected at least 4 CUDA devices for this run; resolved={cuda_devices}")

    combos = list(FOUR_EXAMPLES)
    scheduler_rows: list[dict[str, Any]] = []
    jobs: list[tuple[str, str, str | None]] = []
    for idx, (combo_label, combo_id) in enumerate(combos):
        assigned = cuda_devices[idx]
        jobs.append((combo_label, combo_id, assigned))
        fs, tb, ss, sl = _parse_combo(combo_id)
        scheduler_rows.append(
            {
                "combo_label": combo_label,
                "combo_id": combo_id,
                "force_scale": fs,
                "spark_threshold_base": tb,
                "spark_softness": ss,
                "spark_threshold_closure_slope": sl,
                "cuda_device_assigned": assigned,
                "combo_root": _rel(out_root / combo_id, repo_root),
            }
        )

    max_workers = int(args.max_workers) if int(args.max_workers) > 0 else len(jobs)
    max_workers = max(1, min(max_workers, len(jobs)))

    combo_results: list[ComboResult] = []
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futures = [
            ex.submit(
                _run_combo,
                repo_root=repo_root,
                out_root=out_root,
                combo_label=combo_label,
                combo_id=combo_id,
                cuda_device=assigned,
                headless_steps=int(args.headless_steps),
                snapshot_interval=int(args.snapshot_interval),
            )
            for combo_label, combo_id, assigned in jobs
        ]
        for fut in as_completed(futures):
            combo_results.append(fut.result())
    combo_results.sort(key=lambda r: r.combo_id)

    scheduler_rows.sort(key=lambda r: str(r["combo_id"]))
    scheduler_json = reports_root / "p21e_i10_video_examples_scheduler_table_v1.json"
    scheduler_csv = reports_root / "p21e_i10_video_examples_scheduler_table_v1.csv"
    scheduler_md = reports_root / "p21e_i10_video_examples_scheduler_table_v1.md"
    _write_json(
        scheduler_json,
        {
            "schema_id": "p21e_i10_video_examples_scheduler_table_v1",
            "policy_id": "p21e_cuda_multigpu_scheduler_policy_v1",
            "generated_at_utc": _now_utc(),
            "cuda_devices": cuda_devices,
            "max_workers": max_workers,
            "row_count": len(scheduler_rows),
            "rows": scheduler_rows,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_csv(scheduler_csv, scheduler_rows)
    _write_markdown_table(
        scheduler_md,
        "P21E I10 Video Examples Scheduler",
        ["combo_label", "combo_id", "softness", "slope", "cuda_device_assigned", "combo_root"],
        [
            [
                str(r["combo_label"]),
                str(r["combo_id"]),
                str(r["spark_softness"]),
                str(r["spark_threshold_closure_slope"]),
                str(r["cuda_device_assigned"]),
                str(r["combo_root"]),
            ]
            for r in scheduler_rows
        ],
    )

    combo_manifest_paths = sorted([r.combo_manifest_path for r in combo_results], key=str)
    cell_manifest_paths = sorted(
        [c.cell_manifest_path for r in combo_results for c in r.cell_results.values()],
        key=str,
    )
    completeness_rows: list[dict[str, Any]] = []
    for manifest_path in combo_manifest_paths + cell_manifest_paths:
        payload = _read_json(manifest_path)
        completeness_rows.append(
            {
                "manifest_path": _rel(manifest_path, repo_root),
                "all_required_artifacts_present": bool(payload.get("all_required_artifacts_present")),
                "missing_artifact_count": len(payload.get("missing_artifacts") or []),
            }
        )
    all_complete = all(bool(r["all_required_artifacts_present"]) for r in completeness_rows)

    video_rows: list[dict[str, Any]] = []
    sim_cuda_rows: list[dict[str, Any]] = []
    for result in combo_results:
        for cell_id, cell_res in sorted(result.cell_results.items()):
            video_rows.append(
                {
                    "combo_id": result.combo_id,
                    "combo_label": result.combo_label,
                    "cell_id": cell_id,
                    "video_mp4_path": _rel(cell_res.video_mp4_path, repo_root),
                    "video_exists": cell_res.video_mp4_path.exists(),
                }
            )
            summary = _read_json(cell_res.run_summary_path)
            sim_device = str(((summary.get("summary") or {}).get("sim_device")) or "")
            sim_cuda_rows.append(
                {
                    "combo_id": result.combo_id,
                    "cell_id": cell_id,
                    "sim_device": sim_device,
                    "sim_device_is_cuda": sim_device == "cuda",
                }
            )
    all_videos = all(bool(r["video_exists"]) for r in video_rows)
    all_cuda = all(bool(r["sim_device_is_cuda"]) for r in sim_cuda_rows)

    completeness_json = reports_root / "p21e_i10_video_examples_completeness_report_v1.json"
    completeness_md = reports_root / "p21e_i10_video_examples_completeness_report_v1.md"
    _write_json(
        completeness_json,
        {
            "schema_id": "p21e_i10_video_examples_completeness_report_v1",
            "policy_id": "p21e_i10_video_examples_packet_policy_v1",
            "generated_at_utc": _now_utc(),
            "all_required_artifacts_complete": all_complete,
            "all_videos_present": all_videos,
            "sim_device_cuda_all_pass": all_cuda,
            "combo_count_expected": 4,
            "combo_count_observed": len(combo_manifest_paths),
            "cell_packet_count_expected": 8,
            "cell_packet_count_observed": len(cell_manifest_paths),
            "video_rows": video_rows,
            "sim_cuda_rows": sim_cuda_rows,
            "rows": completeness_rows,
            "scope": {"lane": "explore_only", "non_promotion": True},
        },
    )
    _write_text(
        completeness_md,
        "\n".join(
            [
                "# P21E I10 Video Examples Completeness",
                "",
                f"- all_required_artifacts_complete: `{all_complete}`",
                f"- all_videos_present: `{all_videos}`",
                f"- sim_device_cuda_all_pass: `{all_cuda}`",
                f"- combo_count_observed: `{len(combo_manifest_paths)}`",
                f"- cell_packet_count_observed: `{len(cell_manifest_paths)}`",
                "",
            ]
        ),
    )

    declared_root_artifacts = [
        scheduler_json,
        scheduler_csv,
        scheduler_md,
        completeness_json,
        completeness_md,
    ] + combo_manifest_paths + cell_manifest_paths

    root_manifest = {
        "schema_id": "p21e_output_manifest_v1",
        "manifest_version_id": "p21e_output_manifest_v1",
        "policy_id": "p21e_output_manifest_policy_v1",
        "experiment_id": "E-011-video-examples",
        "iteration_context": ["I10-video-pack"],
        "generated_at_utc": _now_utc(),
        "scope": {"lane": "explore_only", "claim_surface_change_allowed": False, "non_promotion": True},
        "output_root": _rel(out_root, repo_root),
        "output_root_family": "outputs/p21e/Sxx-*",
        "canonical_output_roots": ["outputs/p21e/Sxx-...-YYYY-MM-DD-rN"],
        "declared_sources": [
            _rel(Path(__file__).resolve(), repo_root),
            "simulations/active/simulation-v21-cuda.py",
            "experiments/scripts/v20_dt_collapse_lens.py",
            "experiments/scripts/v21_section5_levela_diagnostics.py",
            "experiments/papers/21E-PehnomenonolgyExperiments.md",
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
                "combo_count": len(combo_manifest_paths),
                "cell_packet_count": len(cell_manifest_paths),
                "all_required_artifacts_complete": all_complete,
                "all_videos_present": all_videos,
                "sim_device_cuda_all_pass": all_cuda,
                "scheduler_cuda_devices": cuda_devices[:4],
                "scheduler_max_workers": max_workers,
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
