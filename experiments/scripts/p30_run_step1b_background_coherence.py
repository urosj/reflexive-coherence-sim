#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
DEFAULT_PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
DEFAULT_LANDSCAPE = ROOT / "configs/landscapes/cell-4-stable-withtransit.json"

CONTRACT_ID = "p30_step1b_background_coherence_baseline_v1"
SELECTED_REGION = "east_organelle_pressure_baffle"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Paper 30 Step 1B background-coherence baseline regimes.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default=SELECTED_REGION)
    parser.add_argument("--out-root", type=Path, default=Path("outputs/p30/step1b-background-coherence-baseline-v1"))
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--envelope", default="E1_p21e_dt_drop_adaptive_homeostat_i3")
    parser.add_argument("--foreground-delta", type=float, default=0.05)
    parser.add_argument("--matched-background", type=float, default=0.05)
    parser.add_argument("--high-background", type=float, default=0.25)
    parser.add_argument("--regimes", nargs="+", default=["B0_empty_background", "B1_matched_background", "B2_high_background"])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2"])
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--snapshot-interval", type=int, default=200)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(_repo_path(path).read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _primitive_center(primitive: dict[str, Any], by_name: dict[str, dict[str, Any]]) -> tuple[float, float] | None:
    center = primitive.get("center")
    if isinstance(center, list) and len(center) == 2:
        return float(center[0]), float(center[1])
    parent = primitive.get("parent")
    if isinstance(parent, str) and parent in by_name:
        return _primitive_center(by_name[parent], by_name)
    return None


def _ellipse_radius(
    x: np.ndarray,
    y: np.ndarray,
    center: tuple[float, float],
    *,
    anisotropy: float = 1.0,
    orientation_deg: float = 0.0,
) -> np.ndarray:
    theta = math.radians(float(orientation_deg))
    ct = math.cos(theta)
    st = math.sin(theta)
    dx = x - center[0]
    dy = y - center[1]
    xr = ct * dx + st * dy
    yr = -st * dx + ct * dy
    a = max(float(anisotropy), 1e-6)
    return np.sqrt((xr / a) ** 2 + (yr * a) ** 2)


def _region_mask(*, landscape_path: Path, region_id: str, ny: int, nx: int) -> tuple[np.ndarray, dict[str, Any]]:
    landscape = _load_json(landscape_path)
    primitives = [item for item in landscape.get("primitives", []) if isinstance(item, dict)]
    by_name = {str(item["name"]): item for item in primitives if isinstance(item.get("name"), str)}
    primitive = by_name.get(region_id)
    if primitive is None:
        raise KeyError(f"region {region_id!r} not found in {landscape_path}")
    center = _primitive_center(primitive, by_name)
    if center is None:
        raise ValueError(f"region {region_id!r} has no reconstructable center")
    x, y = _grid(ny, nx)
    dist = _ellipse_radius(
        x,
        y,
        center,
        anisotropy=float(primitive.get("anisotropy_ratio", 1.0)),
        orientation_deg=float(primitive.get("orientation_deg", 0.0)),
    )
    kind = str(primitive.get("type") or "")
    if kind == "basin":
        mask = dist <= float(primitive["radius"])
    elif kind == "ridge":
        mask = (dist >= float(primitive["inner_radius"])) & (dist <= float(primitive["outer_radius"]))
    else:
        raise ValueError(f"region {region_id!r} has unsupported primitive type {kind!r}")
    if not np.any(mask):
        raise ValueError(f"region {region_id!r} produced an empty mask")
    primitive_meta = {
        "name": region_id,
        "primitive_type": kind,
        "center": [float(center[0]), float(center[1])],
        "radius": float(primitive.get("radius")) if "radius" in primitive else None,
        "coherence": float(primitive.get("coherence")) if "coherence" in primitive else None,
        "mask_cells": int(np.sum(mask)),
        "mask_fraction": float(np.mean(mask)),
    }
    return mask.astype(bool), primitive_meta


def _background_value(regime: str, *, matched_background: float, high_background: float) -> float:
    if regime == "B0_empty_background":
        return 0.0
    if regime == "B1_matched_background":
        return float(matched_background)
    if regime == "B2_high_background":
        return float(high_background)
    raise ValueError(f"unsupported regime {regime!r}")


def _write_init_field(
    *,
    out_dir: Path,
    regime: str,
    mask: np.ndarray,
    primitive_meta: dict[str, Any],
    landscape_path: Path,
    args: argparse.Namespace,
) -> dict[str, Any]:
    background = _background_value(
        regime,
        matched_background=args.matched_background,
        high_background=args.high_background,
    )
    c0 = np.full(mask.shape, background, dtype=np.float32)
    delta = np.where(mask, np.float32(args.foreground_delta), np.float32(0.0))
    c0 = np.clip(c0 + delta, 0.0, 1.0).astype(np.float32, copy=False)

    regime_dir = out_dir / regime / "init"
    regime_dir.mkdir(parents=True, exist_ok=True)
    init_path = regime_dir / "init_field.npz"
    mask_path = regime_dir / "foreground_mask.npz"
    np.savez_compressed(init_path, C0=c0)
    np.savez_compressed(mask_path, mask=mask.astype(np.uint8), foreground_delta=delta.astype(np.float32))

    foreground_mass = float(np.sum(delta))
    background_mass = float(background * mask.size)
    local_background_mass = float(background * np.sum(mask))
    sidecar = {
        "schema_name": "P30BackgroundCoherenceInitField",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "regime": regime,
        "landscape_ref": _rel(landscape_path),
        "landscape_sha256": _sha256(landscape_path),
        "target_region": args.target_region,
        "shape_source": "source_defined_region_mask",
        "anchor_mode": "source_defined_geometry",
        "first_pass_profile": "uniform_region_load",
        "primitive": primitive_meta,
        "nx": int(args.nx),
        "ny": int(args.ny),
        "dx": float(args.dx),
        "background_value": float(background),
        "foreground_delta": float(args.foreground_delta),
        "foreground_added_C_mass": foreground_mass,
        "background_C_mass": background_mass,
        "local_background_C_mass_under_mask": local_background_mass,
        "foreground_to_background_mass_ratio": (
            foreground_mass / background_mass if background_mass > 0.0 else None
        ),
        "foreground_to_local_background_ratio": (
            foreground_mass / local_background_mass if local_background_mass > 0.0 else None
        ),
        "foreground_contrast_over_background": (
            float(args.foreground_delta) / background if background > 0.0 else None
        ),
        "C0_min": float(np.min(c0)),
        "C0_max": float(np.max(c0)),
        "C0_mean": float(np.mean(c0)),
        "C0_sum": float(np.sum(c0)),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": _sha256(init_path),
        "foreground_mask_npz": _rel(mask_path),
        "foreground_mask_sha256": _sha256(mask_path),
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_solver_semantics_change": True,
        },
    }
    sidecar_path = init_path.with_suffix(".json")
    sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sidecar["sidecar_path"] = _rel(sidecar_path)
    return sidecar


def _flag_name(name: str) -> str:
    return "--" + name.replace("_", "-")


def _append_cli_args(cmd: list[str], cli_args: dict[str, Any]) -> None:
    for key, value in cli_args.items():
        if isinstance(value, bool):
            if value:
                cmd.append(_flag_name(key))
            continue
        cmd.extend([_flag_name(key), str(value)])


def _select_envelope(plan: dict[str, Any], envelope_id: str) -> dict[str, Any]:
    for envelope in plan.get("envelopes", []):
        if str(envelope.get("envelope_id")) == envelope_id:
            return envelope
    raise KeyError(f"envelope {envelope_id!r} not found in {DEFAULT_PLAN}")


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_one(
    *,
    regime: str,
    sidecar: dict[str, Any],
    envelope: dict[str, Any],
    args: argparse.Namespace,
    out_root: Path,
    cuda_device: str,
) -> dict[str, Any]:
    run_dir = out_root / regime / "run"
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(args.steps),
        "--nx",
        str(args.nx),
        "--ny",
        str(args.ny),
        "--dx",
        str(args.dx),
        "--seed",
        str(args.seed),
        "--storage-mode",
        "disk",
        "--snapshot-interval",
        str(args.snapshot_interval),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--init-mode",
        "field",
        "--init-field",
        str(ROOT / sidecar["init_field_npz"]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _append_cli_args(cmd, dict(envelope["cli_args"]))
    entry: dict[str, Any] = {
        "regime": regime,
        "status": "dry_run" if args.dry_run else "pending",
        "seed": int(args.seed),
        "cuda_device": cuda_device,
        "command": cmd,
        "init_field": sidecar["init_field_npz"],
        "init_sidecar": sidecar["sidecar_path"],
    }
    if args.dry_run:
        return entry

    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(args.field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(args.field_interval),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _latest(telemetry_dir, "*.jsonl"),
            "field_dump": _latest(telemetry_dir, "*.fields.npz"),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def main() -> int:
    args = _parse_args()
    if args.nx <= 0 or args.ny <= 0:
        raise ValueError("--nx and --ny must be > 0")
    if args.foreground_delta <= 0.0:
        raise ValueError("--foreground-delta must be > 0")
    if args.max_workers < 1:
        raise ValueError("--max-workers must be >= 1")
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")

    out_root = _repo_path(args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    plan = _load_json(_repo_path(args.plan))
    envelope = _select_envelope(plan, args.envelope)
    landscape_path = _repo_path(args.landscape)
    mask, primitive_meta = _region_mask(
        landscape_path=landscape_path,
        region_id=args.target_region,
        ny=args.ny,
        nx=args.nx,
    )

    init_sidecars = {
        regime: _write_init_field(
            out_dir=out_root,
            regime=regime,
            mask=mask,
            primitive_meta=primitive_meta,
            landscape_path=landscape_path,
            args=args,
        )
        for regime in args.regimes
    }

    manifest: dict[str, Any] = {
        "schema_name": "P30Step1BBackgroundCoherenceRunManifest",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "campaign_id": out_root.name,
        "paper_id": "paper_30",
        "step_id": "1B",
        "purpose": "Compare the same fixed foreground pressure-baffle shape under different background coherence regimes.",
        "target_region": args.target_region,
        "landscape_ref": _rel(landscape_path),
        "envelope_id": args.envelope,
        "seed": int(args.seed),
        "runtime": {
            "script": _rel(SIM),
            "nx": int(args.nx),
            "ny": int(args.ny),
            "dx": float(args.dx),
            "steps": int(args.steps),
            "field_interval": int(args.field_interval),
            "field_downsample": int(args.field_downsample),
        },
        "background_regimes": {
            regime: {key: value for key, value in sidecar.items() if key != "claim_boundary"}
            for regime, sidecar in init_sidecars.items()
        },
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_p29_g_rung_evidence": True,
            "no_solver_semantics_change": True,
        },
        "runs": [],
    }
    manifest_path = out_root / "p30_step1b_run_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    assignments = [
        (regime, args.cuda_devices[index % len(args.cuda_devices)])
        for index, regime in enumerate(args.regimes)
    ]
    if args.dry_run or args.max_workers == 1:
        for regime, cuda_device in assignments:
            entry = _run_one(
                regime=regime,
                sidecar=init_sidecars[regime],
                envelope=envelope,
                args=args,
                out_root=out_root,
                cuda_device=cuda_device,
            )
            manifest["runs"].append(entry)
            manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
            print(f"[{entry['status'].upper()}] {regime}")
            if entry["status"] == "fail":
                return int(entry.get("returncode") or 1)
    else:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(
                    _run_one,
                    regime=regime,
                    sidecar=init_sidecars[regime],
                    envelope=envelope,
                    args=args,
                    out_root=out_root,
                    cuda_device=cuda_device,
                ): regime
                for regime, cuda_device in assignments
            }
            for future in as_completed(futures):
                entry = future.result()
                manifest["runs"].append(entry)
                manifest["runs"].sort(key=lambda row: row["regime"])
                manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                print(f"[{entry['status'].upper()}] {entry['regime']} wall_seconds={entry.get('wall_seconds')}")
        failed = [entry for entry in manifest["runs"] if entry["status"] == "fail"]
        if failed:
            return int(failed[0].get("returncode") or 1)

    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
