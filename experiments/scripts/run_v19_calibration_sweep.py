#!/usr/bin/env python3
"""Generate (and optionally execute) the v19 Section-3 calibration sweep grid."""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import Any

import build_v19_calibration_bundle as calibration_builder

ROOT = Path(__file__).resolve().parents[2]
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)
MAX_NUMPY_SEED = (2**32) - 1


def _parse_csv_ints(raw: str, *, label: str) -> list[int]:
    values: list[int] = []
    for token in raw.split(","):
        tok = token.strip()
        if not tok:
            continue
        values.append(int(tok))
    if not values:
        raise ValueError(f"{label} produced an empty list")
    return values


def _normalize_seed(seed: int) -> int:
    seed_i = int(seed)
    if seed_i < 0 or seed_i > MAX_NUMPY_SEED:
        raise ValueError(f"seed out of supported range [0, {MAX_NUMPY_SEED}]: {seed_i}")
    return seed_i


def _run_id(nx: int, seed: int) -> str:
    return f"nx{int(nx):03d}_seed{int(seed):03d}"


def build_run_specs(*, nx_values: list[int], seeds: list[int], dx: float, steps: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for nx in sorted({int(v) for v in nx_values}):
        for seed in sorted({_normalize_seed(int(v)) for v in seeds}):
            rows.append(
                {
                    "run_id": _run_id(nx, seed),
                    "nx": int(nx),
                    "ny": int(nx),
                    "dx": float(dx),
                    "steps": int(steps),
                    "seed": int(seed),
                }
            )
    rows.sort(key=lambda item: str(item["run_id"]))
    return rows


def _find_hook_stream(stdout_text: str) -> Path:
    matches = list(HOOK_STREAM_RE.finditer(stdout_text))
    if not matches:
        raise RuntimeError("No telemetry hook stream path found in simulator output")
    path = Path(matches[-1].group("path").strip())
    if not path.is_absolute():
        path = (ROOT / path).resolve()
    if not path.exists():
        raise RuntimeError(f"Telemetry hook stream path does not exist: {path}")
    return path


def _load_run_summary_from_stream(path: Path) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            row = json.loads(line)
            if row.get("stage") == "run_summary":
                summary = row
    if not summary:
        raise RuntimeError(f"No run_summary row found in telemetry stream: {path}")
    return summary


def _assert_cuda_runtime(*, run_id: str, run_summary: dict[str, Any], cuda_visible_devices: str) -> None:
    sim_device = str(run_summary.get("sim_device") or "").strip().lower()
    if sim_device != "cuda":
        raise RuntimeError(
            "Calibration run did not execute on CUDA while --cuda-devices was set: "
            f"run_id={run_id} sim_device={sim_device!r} cuda_visible_devices={cuda_visible_devices!r}"
        )


def _assert_required_native_contract(*, run_id: str, run_summary: dict[str, Any], run_summary_path: Path) -> None:
    errors, _ = calibration_builder.validate_run_summary_contract(
        run_summary=run_summary,
        run_summary_path=run_summary_path,
    )
    if errors:
        raise RuntimeError(
            "Calibration run summary failed required native contract: "
            f"run_id={run_id} errors={' ; '.join(errors)}"
        )


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--calib-id", type=str, default="v19-s4-calibration-candidate")
    parser.add_argument("--out-root", type=Path, default=ROOT / "outputs" / "v19-calibration-s3")
    parser.add_argument("--nx-values", type=str, default="64,128,512")
    parser.add_argument("--seeds", type=str, default="1,42,43")
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=40)
    parser.add_argument("--snapshot-interval", type=int, default=100)
    parser.add_argument("--storage-mode", choices=("memory", "disk"), default="memory")
    parser.add_argument(
        "--sim-script",
        type=str,
        default="simulations/active/simulation-v19-cuda.py",
    )
    parser.add_argument(
        "--python-bin",
        type=str,
        default=str(ROOT / "venv" / "bin" / "python"),
    )
    parser.add_argument("--cuda-devices", type=str, default="0")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--sim-extra-args", type=str, default="")
    parser.add_argument(
        "--allow-reuse-calib-id",
        action="store_true",
        help="Allow writing into an existing non-empty <out-root>/<calib-id> directory.",
    )
    parser.add_argument("--expected-guard-schema-version", type=str, default="v19_guard_v1")
    parser.add_argument("--expected-v-guard-quantile-method", type=str, default="nearest_rank_kthvalue")
    parser.add_argument("--expected-metric-reg-policy-id", type=str, default="v19_metric_reg_relative_spd_v1")
    parser.add_argument("--expected-k-reg-policy-id", type=str, default="v19_k_reg_relative_spd_v1")
    parser.add_argument("--expected-v-guard-claim-gate-enabled", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    nx_values = _parse_csv_ints(args.nx_values, label="--nx-values")
    seeds = _parse_csv_ints(args.seeds, label="--seeds")
    devices = [token.strip() for token in str(args.cuda_devices).split(",") if token.strip()]
    if not devices:
        devices = ["0"]

    calib_root = (args.out_root / str(args.calib_id)).resolve()
    if calib_root.exists() and any(calib_root.iterdir()) and not bool(args.allow_reuse_calib_id):
        raise FileExistsError(
            f"Calibration root already exists and is non-empty; choose a new --calib-id or set --allow-reuse-calib-id: {calib_root}"
        )
    reports_dir = calib_root / "reports"
    runs_dir = calib_root / "runs"
    reports_dir.mkdir(parents=True, exist_ok=True)
    runs_dir.mkdir(parents=True, exist_ok=True)

    run_specs = build_run_specs(nx_values=nx_values, seeds=seeds, dx=float(args.dx), steps=int(args.steps))
    sim_extra_args = shlex.split(str(args.sim_extra_args)) if str(args.sim_extra_args).strip() else []
    run_plan_payload = {
        "schema_id": "v19_calibration_sweep_plan_v1",
        "calib_id": str(args.calib_id),
        "sim_script": str(args.sim_script),
        "python_bin": str(args.python_bin),
        "nx_values": [int(v) for v in sorted(set(nx_values))],
        "seeds": [int(v) for v in sorted(set(seeds))],
        "dx": float(args.dx),
        "steps": int(args.steps),
        "snapshot_interval": int(args.snapshot_interval),
        "storage_mode": str(args.storage_mode),
        "cuda_devices": [str(token) for token in devices],
        "sim_extra_args": list(sim_extra_args),
        "execute": bool(args.execute),
        "contract_pins": {
            "guard_schema_version": str(args.expected_guard_schema_version),
            "v_guard_quantile_method": str(args.expected_v_guard_quantile_method),
            "metric_reg_policy_id": str(args.expected_metric_reg_policy_id),
            "k_reg_policy_id": str(args.expected_k_reg_policy_id),
            "v_guard_claim_gate_enabled": bool(args.expected_v_guard_claim_gate_enabled),
            "sim_device": "cuda",
        },
        "run_specs": run_specs,
    }
    _write_json(reports_dir / "v19_calibration_run_plan.json", run_plan_payload)

    run_index: list[dict[str, Any]] = []

    for idx, spec in enumerate(run_specs):
        run_id = str(spec["run_id"])
        run_dir = runs_dir / run_id
        run_dir.mkdir(parents=True, exist_ok=True)
        run_log = run_dir / "run.log"
        row: dict[str, Any] = {
            **spec,
            "run_dir": str(run_dir),
            "status": "planned" if not args.execute else "pending",
            "run_log": str(run_log),
        }
        if not args.execute:
            run_index.append(row)
            continue
        cmd = [
            str(args.python_bin),
            str(args.sim_script),
            "--headless",
            "--headless-steps",
            str(spec["steps"]),
            "--nx",
            str(spec["nx"]),
            "--ny",
            str(spec["ny"]),
            "--dx",
            str(spec["dx"]),
            "--seed",
            str(spec["seed"]),
            "--snapshot-interval",
            str(args.snapshot_interval),
            "--storage-mode",
            str(args.storage_mode),
        ]
        cmd.extend(sim_extra_args)
        env = dict(os.environ)
        env["CUDA_VISIBLE_DEVICES"] = devices[idx % len(devices)]
        proc = subprocess.run(
            cmd,
            cwd=ROOT,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        run_log.write_text(proc.stdout, encoding="utf-8")
        row["command"] = cmd
        row["cuda_visible_devices"] = env["CUDA_VISIBLE_DEVICES"]
        row["return_code"] = int(proc.returncode)
        if proc.returncode != 0:
            row["status"] = "failed"
            run_index.append(row)
            _write_json(reports_dir / "v19_calibration_run_index.json", {"rows": run_index})
            raise RuntimeError(f"Calibration run failed: run_id={run_id}; see {run_log}")
        hook_stream = _find_hook_stream(proc.stdout)
        run_summary = _load_run_summary_from_stream(hook_stream)
        run_summary["run_id"] = run_id
        run_summary["nx"] = int(spec["nx"])
        run_summary["ny"] = int(spec["ny"])
        run_summary["dx"] = float(spec["dx"])
        run_summary["seed"] = int(spec["seed"])
        run_summary["steps"] = int(spec["steps"])
        run_summary_path = run_dir / "run_summary.json"
        _assert_cuda_runtime(
            run_id=run_id,
            run_summary=run_summary,
            cuda_visible_devices=env["CUDA_VISIBLE_DEVICES"],
        )
        _assert_required_native_contract(
            run_id=run_id,
            run_summary=run_summary,
            run_summary_path=run_summary_path,
        )
        _write_json(run_summary_path, run_summary)
        row["status"] = "ok"
        row["telemetry_path"] = str(hook_stream)
        row["run_summary_path"] = str(run_summary_path)
        run_index.append(row)

    _write_json(reports_dir / "v19_calibration_run_index.json", {"rows": run_index})
    print(
        json.dumps(
            {
                "status": "ok",
                "calib_id": str(args.calib_id),
                "out_dir": str(calib_root),
                "run_count": len(run_specs),
                "executed": bool(args.execute),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
