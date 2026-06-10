#!/usr/bin/env python3
"""P30 Step 60E: long Gaussian/blob relaxation turning-point audit."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import _append_cli_args  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel, _sha256  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    PYTHON,
    SIM,
    _envelope,
    _write_json,
    _write_npz,
)


OUT_ROOT = ROOT / "outputs/p30/step60e-long-gaussian-relaxation-turning-point-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60e_long_gaussian_relaxation_turning_point_summary_v1.json"
SOURCE_60D = (
    ROOT
    / "outputs/p30/step60d-anti-concentration-requirement-definition-v1"
    / "p30_step60d_anti_concentration_requirement_definition_summary.json"
)


INTRO = """\
Step 60E validates the gaussian/blob concentration hypothesis under the same
runtime envelope family used by Step 47+.

The short P29C blob-init smoke audit did not validate rapid collapse: it showed
only weak early drift over two steps. Step 60E therefore runs a longer
turning-point audit under the Step 47 E4 adaptive-slow envelope:

  nx/ny: 512
  steps: 600
  envelope: E4_p21e_adaptive_homeostat_i50_counterexample
  background/ratio for controlled fields: bg=0.45, ratio=0.10

The audit is source-mode aware:

  legacy_blob_config:
    actual simulator legacy blob initializer using configs/blobs.json.

  controlled_single_gaussian_bg045_ratio010:
    smooth single Gaussian init-field, loaded through the same init-field path
    used by P30 source fields.

  controlled_multi_gaussian_bg045_ratio010:
    smooth multi-Gaussian init-field matching configs/blobs centers/sigmas but
    normalized onto the P30 bg/ratio scale.

This step asks whether there is a delayed concentration turning point and
whether metric support becomes a low-C ghost after that point.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run long Gaussian/blob relaxation turning-point audit under Step 47 E4 envelope.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-60d", type=Path, default=SOURCE_60D)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60e_long_gaussian_relaxation_turning_point")
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2701, 2702, 2703])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--top-frac", type=float, default=0.01)
    parser.add_argument("--ghost-top-frac", type=float, default=0.05)
    parser.add_argument("--baseline-quantile", type=float, default=0.05)
    parser.add_argument("--concentration-top-threshold", type=float, default=0.35)
    parser.add_argument("--concentration-effective-area-threshold", type=float, default=0.10)
    parser.add_argument("--turning-top-delta", type=float, default=0.02)
    parser.add_argument("--turning-effective-area-drop", type=float, default=0.05)
    parser.add_argument("--low-c-threshold", type=float, default=0.02)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _json_sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _json_sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_sanitize(v) for v in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    return value


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _gaussian_norm(
    x: np.ndarray,
    y: np.ndarray,
    *,
    center: tuple[float, float],
    sigma_x: float,
    sigma_y: float,
    weight: float = 1.0,
) -> np.ndarray:
    dx = (x - float(center[0])) / max(float(sigma_x), 1.0e-12)
    dy = (y - float(center[1])) / max(float(sigma_y), 1.0e-12)
    return float(weight) * np.exp(-0.5 * (dx * dx + dy * dy))


def _load_blobs() -> list[dict[str, Any]]:
    payload = _load_json(ROOT / "configs/blobs.json")
    return list(payload["blobs"])


def _controlled_c0(raw_delta: np.ndarray, *, background: float, ratio: float) -> tuple[np.ndarray, float]:
    bg = np.full(raw_delta.shape, float(background), dtype=np.float64)
    target_delta_mass = float(np.sum(bg)) * float(ratio)
    raw_mass = float(np.sum(raw_delta))
    if raw_mass <= 0.0 or not np.isfinite(raw_mass):
        raise ValueError("raw delta has no positive mass")
    out = bg + raw_delta * (target_delta_mass / raw_mass)
    return out.astype(np.float32), float(target_delta_mass)


def _build_controlled_fields(args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "source_fields"
    chamber = contract["chamber"]
    nx = int(chamber["grid"]["nx"])
    ny = int(chamber["grid"]["ny"])
    bg = float(contract["base_regime"]["background"])
    ratio = float(contract["base_regime"]["foreground_background_ratio"])
    x, y = _grid(ny, nx)

    single = _gaussian_norm(x, y, center=(0.52, 0.50), sigma_x=0.070, sigma_y=0.055, weight=1.0)
    c0_single, mass_single = _controlled_c0(single, background=bg, ratio=ratio)

    blobs = _load_blobs()
    multi = np.zeros((ny, nx), dtype=np.float64)
    # Convert legacy physical sigmas to normalized widths using the v22 dx=0.1, nx=512 domain width.
    domain_scale = 0.1 * max(nx - 1, 1)
    for blob in blobs:
        sigma = float(blob["sigma"]) / domain_scale
        multi += _gaussian_norm(
            x,
            y,
            center=(float(blob["x"]), float(blob["y"])),
            sigma_x=sigma,
            sigma_y=sigma,
            weight=1.0,
        )
    c0_multi, mass_multi = _controlled_c0(multi, background=bg, ratio=ratio)

    fields = {
        "controlled_single_gaussian_bg045_ratio010": {
            "C0": c0_single,
            "foreground_delta_mass": mass_single,
            "source_mode": "compiled_init_field",
            "baseline_mode": "fixed_background",
            "baseline_value": bg,
            "description": "single smooth Gaussian on P30 bg/ratio scale",
        },
        "controlled_multi_gaussian_bg045_ratio010": {
            "C0": c0_multi,
            "foreground_delta_mass": mass_multi,
            "source_mode": "compiled_init_field",
            "baseline_mode": "fixed_background",
            "baseline_value": bg,
            "description": "configs/blobs centers/sigmas normalized onto P30 bg/ratio scale, no random noise",
        },
    }
    out: dict[str, dict[str, Any]] = {}
    for source_id, spec in fields.items():
        init_path = source_dir / f"{source_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=np.asarray(spec["C0"], dtype=np.float32))
        sidecar = {
            "schema_name": "P30Step60EGaussianInitField",
            "schema_version": "1.0.0",
            "source_id": source_id,
            "source_mode": spec["source_mode"],
            "description": spec["description"],
            "background": bg,
            "foreground_background_ratio": ratio,
            "foreground_delta_mass": spec["foreground_delta_mass"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "C0_min": float(np.min(spec["C0"])),
            "C0_max": float(np.max(spec["C0"])),
            "C0_mean": float(np.mean(spec["C0"])),
            "C0_sum": float(np.sum(spec["C0"])),
            "claim_boundary": "controlled_gaussian_source_field_only_no_blob_init_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        out[source_id] = {
            **{k: v for k, v in spec.items() if k != "C0"},
            "init_field": _rel(init_path),
            "init_field_sha256": init_sha,
            "init_sidecar": _rel(sidecar_path),
        }
    return out


def _make_rows(args: argparse.Namespace, contract: dict[str, Any], controlled: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    base = contract["base_regime"]
    rows: list[dict[str, Any]] = []
    for seed in args.seeds:
        rows.append(
            {
                "row_id": f"60e_legacy_blob_config_seed{int(seed)}",
                "source_id": "legacy_blob_config",
                "source_mode": "legacy_blob_initializer",
                "seed": int(seed),
                "init_mode": "blob",
                "init_field": None,
                "init_field_sha256": None,
                "baseline_mode": "dynamic_quantile",
                "baseline_value": None,
                "regime_id": base["regime_id"],
                "envelope_id": base["envelope_id"],
                "envelope_mode": "adaptive_slow_design",
                "claim_boundary": "legacy_blob_initializer_validation_only",
            }
        )
    for source_id, spec in controlled.items():
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"60e_{source_id}_seed{int(seed)}",
                    "source_id": source_id,
                    "source_mode": spec["source_mode"],
                    "seed": int(seed),
                    "init_mode": "field",
                    "init_field": spec["init_field"],
                    "init_field_sha256": spec["init_field_sha256"],
                    "baseline_mode": spec["baseline_mode"],
                    "baseline_value": spec["baseline_value"],
                    "regime_id": base["regime_id"],
                    "envelope_id": base["envelope_id"],
                    "envelope_mode": "adaptive_slow_design",
                    "claim_boundary": "controlled_gaussian_init_field_validation_only",
                }
            )
    return rows


def _build_command(row: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], run_dir: Path) -> list[str]:
    base = contract["base_regime"]
    runtime = plan["runtime_surface"]
    steps = int(args.steps or base["steps"])
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(steps),
        "--nx",
        str(contract["chamber"]["grid"]["nx"]),
        "--ny",
        str(contract["chamber"]["grid"]["ny"]),
        "--dx",
        str(runtime.get("dx", 0.1)),
        "--seed",
        str(row["seed"]),
        "--storage-mode",
        str(runtime.get("storage_mode", "disk")),
        "--snapshot-interval",
        str(runtime.get("snapshot_interval", 200)),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
    ]
    if row["init_mode"] == "field":
        cmd.extend(
            [
                "--init-mode",
                "field",
                "--init-field",
                str(ROOT / str(row["init_field"])),
                "--init-field-key",
                "C0",
                "--init-flux-hints",
                "off",
            ]
        )
    else:
        cmd.extend(["--init-mode", "blob"])
    _append_cli_args(cmd, dict(_envelope(plan, row["envelope_id"])["cli_args"]))
    return cmd


def _run_row(row: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], cuda_device: str) -> dict[str, Any]:
    out_root = _repo_path(args.out_root)
    row_dir = out_root / "runs" / str(row["row_id"])
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_command(row, args, contract, plan, row_dir)
    entry: dict[str, Any] = {
        **row,
        "cuda_device": str(cuda_device),
        "run_dir": _rel(row_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry
    if args.allow_overwrite and row_dir.exists():
        shutil.rmtree(row_dir)
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    steps = int(args.steps or contract["base_regime"]["steps"])
    field_downsample = int(args.field_downsample or contract["base_regime"]["field_downsample"])
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step60e"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(int(args.field_interval)),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": str(steps),
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = row_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    field_dumps = sorted(telemetry_dir.glob("*.fields.npz"), key=lambda path: path.stat().st_mtime)
    hook_streams = sorted(telemetry_dir.glob("*.jsonl"), key=lambda path: path.stat().st_mtime)
    checkpoints = sorted(checkpoint_dir.rglob("*.npz"), key=lambda path: path.stat().st_mtime)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _rel(hook_streams[-1]) if hook_streams else None,
            "field_dump": _rel(field_dumps[-1]) if field_dumps else None,
            "checkpoint_npz": _rel(checkpoints[-1]) if checkpoints else None,
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _run_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any]) -> list[dict[str, Any]]:
    if args.dry_run:
        return [
            _run_row(row, args, contract, plan, args.cuda_devices[idx % len(args.cuda_devices)])
            for idx, row in enumerate(rows)
        ]
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as pool:
        futures = {
            pool.submit(_run_row, row, args, contract, plan, args.cuda_devices[idx % len(args.cuda_devices)]): row
            for idx, row in enumerate(rows)
        }
        for future in as_completed(futures):
            results.append(future.result())
            print(json.dumps({"completed": results[-1]["row_id"], "status": results[-1]["status"]}), flush=True)
    return sorted(results, key=lambda item: str(item["row_id"]))


def _top_mask(values: np.ndarray, frac: float) -> np.ndarray:
    flat = values.reshape(-1)
    n = int(flat.size)
    k = max(1, int(round(float(frac) * n)))
    if k >= n:
        threshold = float(np.min(flat))
    else:
        threshold = float(np.partition(flat, n - k)[n - k])
    return values >= threshold


def _mass_metrics(C: np.ndarray, row: dict[str, Any], args: argparse.Namespace) -> dict[str, float]:
    values = np.asarray(C, dtype=np.float32)
    if row["baseline_mode"] == "fixed_background":
        baseline = float(row["baseline_value"])
    else:
        baseline = float(np.quantile(values, float(args.baseline_quantile)))
    excess = np.clip(values - baseline, 0.0, None)
    total = float(np.sum(excess, dtype=np.float64))
    n = int(excess.size)
    if total <= 1.0e-12:
        return {
            "baseline": baseline,
            "structured_mass": 0.0,
            "top_mass_fraction": 0.0,
            "effective_area_fraction": 0.0,
            "max_to_positive_mean": 0.0,
            "positive_area_fraction": 0.0,
        }
    top = _top_mask(excess, float(args.top_frac))
    top_mass = float(np.sum(excess[top], dtype=np.float64))
    sum_sq = float(np.sum(excess * excess, dtype=np.float64))
    positive = excess > 0.0
    positive_mean = float(np.mean(excess[positive])) if np.any(positive) else 0.0
    return {
        "baseline": baseline,
        "structured_mass": total,
        "top_mass_fraction": float(top_mass / (total + 1.0e-12)),
        "effective_area_fraction": float((total * total) / ((sum_sq + 1.0e-12) * float(n))),
        "max_to_positive_mean": float(np.max(excess) / (positive_mean + 1.0e-12)),
        "positive_area_fraction": float(np.count_nonzero(positive) / max(n, 1)),
    }


def _ghost_metric(G: np.ndarray | None, C: np.ndarray, row: dict[str, Any], args: argparse.Namespace) -> float | None:
    if G is None:
        return None
    if row["baseline_mode"] == "fixed_background":
        baseline = float(row["baseline_value"])
    else:
        baseline = float(np.quantile(C, float(args.baseline_quantile)))
    excess = np.clip(np.asarray(C, dtype=np.float32) - baseline, 0.0, None)
    low_c = excess <= float(args.low_c_threshold)
    centered = np.abs(np.asarray(G, dtype=np.float32) - np.nanmedian(G))
    if float(np.nanmax(centered)) <= 1.0e-12:
        return 0.0
    top = _top_mask(np.nan_to_num(centered, nan=0.0), float(args.ghost_top_frac))
    return float(np.count_nonzero(top & low_c) / max(int(np.count_nonzero(top)), 1))


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(idx) for idx, step in enumerate(steps.tolist())}


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    path_ref = row.get("field_dump")
    if not path_ref:
        return {**row, "analysis_status": "missing_field_dump"}
    path = ROOT / str(path_ref)
    if not path.exists():
        return {**row, "analysis_status": "field_dump_not_found"}
    c_key = "post_core_pre_closure__C_field"
    g_key = "post_g_postblend__G_frob_field"
    with np.load(path) as z:
        if c_key not in z.files or f"{c_key}__steps" not in z.files:
            return {**row, "analysis_status": "missing_C_field"}
        c_steps = z[f"{c_key}__steps"]
        c_index = _index_by_step(c_steps)
        g_index = _index_by_step(z[f"{g_key}__steps"]) if g_key in z.files and f"{g_key}__steps" in z.files else {}
        c_series = np.asarray(z[c_key], dtype=np.float32)
        g_series = np.asarray(z[g_key], dtype=np.float32) if g_key in z.files else None
        samples: list[dict[str, Any]] = []
        for step in sorted(c_index):
            c_idx = c_index[step]
            C = c_series[c_idx]
            G = None
            if g_series is not None and step in g_index:
                G = g_series[g_index[step]]
            metrics = _mass_metrics(C, row, args)
            samples.append(
                {
                    "step": int(step),
                    **metrics,
                    "metric_ghost_top_low_c_fraction": _ghost_metric(G, C, row, args),
                }
            )
    if not samples:
        return {**row, "analysis_status": "no_samples"}
    first = samples[0]
    concentrated_flags = [
        (float(s["top_mass_fraction"]) >= float(args.concentration_top_threshold))
        or (float(s["effective_area_fraction"]) <= float(args.concentration_effective_area_threshold))
        for s in samples
    ]
    first_concentrated = bool(concentrated_flags[0])
    first_conc_idx = next((idx for idx, value in enumerate(concentrated_flags) if value), None)
    delayed_turn_idx = None
    for idx, sample in enumerate(samples):
        if idx == 0:
            continue
        top_delta = float(sample["top_mass_fraction"]) - float(first["top_mass_fraction"])
        eff_drop = float(first["effective_area_fraction"]) - float(sample["effective_area_fraction"])
        if top_delta >= float(args.turning_top_delta) or eff_drop >= float(args.turning_effective_area_drop):
            delayed_turn_idx = idx
            break
    if first_concentrated:
        class_id = "already_concentrated_at_first_observed_sample"
    elif delayed_turn_idx is not None:
        class_id = "delayed_concentration_turning_point_observed"
    elif first_conc_idx is not None and first_conc_idx > 0:
        class_id = "threshold_concentration_without_delta_turning_point"
    else:
        top_trend = float(samples[-1]["top_mass_fraction"]) - float(first["top_mass_fraction"])
        eff_trend = float(first["effective_area_fraction"]) - float(samples[-1]["effective_area_fraction"])
        class_id = (
            "gradual_weak_concentration_drift"
            if top_trend > 0.0 or eff_trend > 0.0
            else "no_concentration_onset_observed"
        )
    turn_idx = 0 if first_concentrated else delayed_turn_idx if delayed_turn_idx is not None else first_conc_idx
    turn_sample = samples[turn_idx] if turn_idx is not None else None
    after = samples[turn_idx:] if turn_idx is not None else samples
    ghost_values = [
        float(s["metric_ghost_top_low_c_fraction"])
        for s in after
        if s.get("metric_ghost_top_low_c_fraction") is not None
    ]
    return {
        **row,
        "analysis_status": "classified",
        "sample_count": len(samples),
        "sample_steps": [int(s["step"]) for s in samples],
        "first_sample": first,
        "last_sample": samples[-1],
        "turning_point_sample": turn_sample,
        "turning_point_step": None if turn_sample is None else int(turn_sample["step"]),
        "relaxation_class": class_id,
        "top_mass_delta_first_to_last": float(samples[-1]["top_mass_fraction"]) - float(first["top_mass_fraction"]),
        "effective_area_delta_first_to_last": float(samples[-1]["effective_area_fraction"])
        - float(first["effective_area_fraction"]),
        "maxmean_delta_first_to_last": float(samples[-1]["max_to_positive_mean"]) - float(first["max_to_positive_mean"]),
        "post_turn_metric_ghost_fraction_mean": float(sum(ghost_values) / len(ghost_values)) if ghost_values else None,
        "samples": samples,
    }


def _analyze_rows(manifest_rows: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    return [_analyze_row(row, args) for row in manifest_rows]


def _counter(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return dict(sorted(out.items()))


def _mean(values: list[float | None]) -> float | None:
    vals = [float(v) for v in values if v is not None and math.isfinite(float(v))]
    return float(sum(vals) / len(vals)) if vals else None


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_source: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_source.setdefault(str(row.get("source_id")), []).append(row)
    out: dict[str, Any] = {}
    for source_id, source_rows in sorted(by_source.items()):
        out[source_id] = {
            "row_count": len(source_rows),
            "class_counts": _counter(source_rows, "relaxation_class"),
            "turning_point_steps": [
                row.get("turning_point_step") for row in source_rows if row.get("turning_point_step") is not None
            ],
            "mean_top_mass_delta_first_to_last": _mean(
                [row.get("top_mass_delta_first_to_last") for row in source_rows]
            ),
            "mean_effective_area_delta_first_to_last": _mean(
                [row.get("effective_area_delta_first_to_last") for row in source_rows]
            ),
            "mean_post_turn_metric_ghost_fraction": _mean(
                [row.get("post_turn_metric_ghost_fraction_mean") for row in source_rows]
            ),
        }
    return out


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    if out_root.exists() and args.allow_overwrite and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
    source_60d = _load_json(_repo_path(args.source_60d)) if _repo_path(args.source_60d).exists() else {}
    if args.analyze_only:
        manifest = _load_json(out_root / f"{args.artifact_stem}_manifest.json")
        manifest_rows = manifest.get("rows", [])
    else:
        controlled = _build_controlled_fields(args, contract)
        rows = _make_rows(args, contract, controlled)
        manifest_rows = _run_rows(rows, args, contract, plan)
        manifest = {
            "schema_name": "P30Step60ELongGaussianRelaxationTurningPointManifest",
            "schema_version": "1.0.0",
            "intro": INTRO,
            "rows": manifest_rows,
            "step47_envelope": {
                "regime_id": contract["base_regime"]["regime_id"],
                "envelope_id": contract["base_regime"]["envelope_id"],
                "steps": int(args.steps or contract["base_regime"]["steps"]),
                "field_interval": int(args.field_interval),
                "field_downsample": int(args.field_downsample or contract["base_regime"]["field_downsample"]),
            },
            "source_60d": _rel(args.source_60d),
            "source_60d_sha256": _sha256(_repo_path(args.source_60d)) if _repo_path(args.source_60d).exists() else None,
        }
        _write_json(out_root / f"{args.artifact_stem}_manifest.json", manifest)

    analyzed = _analyze_rows(manifest_rows, args)
    passed_rows = [row for row in analyzed if row.get("status") in {"pass", "dry_run"} and row.get("analysis_status") == "classified"]
    class_counts = _counter(passed_rows, "relaxation_class")
    delayed_count = class_counts.get("delayed_concentration_turning_point_observed", 0)
    already_count = class_counts.get("already_concentrated_at_first_observed_sample", 0)
    weak_count = class_counts.get("gradual_weak_concentration_drift", 0)
    if delayed_count > 0:
        overall_class = "long_step47_envelope_gaussian_relaxation_shows_delayed_concentration_turning_point"
        verdict = "step60e_delayed_concentration_turning_point_observed_non_promoting"
    elif already_count > 0 and weak_count > 0:
        overall_class = "long_step47_envelope_blob_relaxation_mixed_already_concentrated_and_weak_drift"
        verdict = "step60e_mixed_blob_relaxation_no_new_delayed_turning_point_non_promoting"
    elif weak_count > 0:
        overall_class = "long_step47_envelope_gaussian_relaxation_weak_drift_only"
        verdict = "step60e_long_gaussian_weak_drift_only_non_promoting"
    elif passed_rows:
        overall_class = "long_step47_envelope_gaussian_relaxation_no_concentration_onset_observed"
        verdict = "step60e_long_gaussian_no_onset_observed_non_promoting"
    else:
        overall_class = "long_step47_envelope_gaussian_relaxation_no_classified_rows"
        verdict = "step60e_long_gaussian_no_classified_rows_non_promoting"

    checks = {
        "source_60d_requirement_loaded": bool(source_60d),
        "rows_defined": len(manifest_rows) == 3 * len(args.seeds),
        "runs_completed_or_dry": all(row.get("status") in {"pass", "dry_run"} for row in manifest_rows),
        "rows_classified": len(passed_rows) == len(manifest_rows),
        "step47_envelope_used": contract["base_regime"]["envelope_id"] == "E4_p21e_adaptive_homeostat_i50_counterexample",
        "source_mode_segregation": len({row.get("source_mode") for row in manifest_rows}) >= 2,
    }
    result = {
        "schema_name": "P30Step60ELongGaussianRelaxationTurningPointSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_long_gaussian_relaxation_turning_point_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "class_counts": class_counts,
            "group_summary": _group_summary(passed_rows),
            "row_count": len(manifest_rows),
            "classified_row_count": len(passed_rows),
            "step47_envelope": {
                "regime_id": contract["base_regime"]["regime_id"],
                "envelope_id": contract["base_regime"]["envelope_id"],
                "steps": int(args.steps or contract["base_regime"]["steps"]),
                "field_interval": int(args.field_interval),
                "field_downsample": int(args.field_downsample or contract["base_regime"]["field_downsample"]),
                "observation_note": (
                    "Runtime envelope matches Step 47+ E4 adaptive-slow regime; field interval is denser "
                    "than Step 47 default to detect turning points."
                ),
            },
            "thresholds": {
                "top_frac": float(args.top_frac),
                "ghost_top_frac": float(args.ghost_top_frac),
                "baseline_quantile": float(args.baseline_quantile),
                "concentration_top_threshold": float(args.concentration_top_threshold),
                "concentration_effective_area_threshold": float(args.concentration_effective_area_threshold),
                "turning_top_delta": float(args.turning_top_delta),
                "turning_effective_area_drop": float(args.turning_effective_area_drop),
            },
            "interpretation": (
                "A turning point is a first sampled step where concentration increases from the first observed "
                "sample by the declared top-mass or effective-area criterion. Already-concentrated rows are "
                "kept separate from delayed turning-point rows."
            ),
            "next_step": {
                "step_id": "60F",
                "title": "Active Body Coupling Diagnostic",
                "mode": "analysis_first",
                "purpose": (
                    "Use Step 60B/60E fingerprints to distinguish active distributed C transport support from "
                    "passive metric ghost support."
                ),
            },
            "not_claimed": [
                "proof of RC theory",
                "naturalization",
                "abundance",
                "identity persistence",
                "universal gaussian collapse",
            ],
        },
        "rows": analyzed,
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60d": _rel(args.source_60d),
            "contract": _rel(args.contract),
            "plan": _rel(args.plan),
            "manifest": _rel(out_root / f"{args.artifact_stem}_manifest.json"),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_rows.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(rows_path, {"rows": analyzed})
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 60E - Long Gaussian Relaxation Turning-Point Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- Rows: {len(manifest_rows)}",
                f"- Classified rows: {len(passed_rows)}",
                f"- Class counts: {json.dumps(class_counts, sort_keys=True)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: yes, unless dry-run/analyze-only was used.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "row_count": len(manifest_rows),
                "class_counts": class_counts,
                "summary": _rel(summary_path),
                "next_step": "60F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
