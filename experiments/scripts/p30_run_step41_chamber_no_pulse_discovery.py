#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, deque
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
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


PYTHON = ROOT / "venv/bin/python"
SIM = ROOT / "simulations/active/simulation-v22-cuda.py"
PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
CONTRACT = ROOT / "experiments/configs/p30_step40_identity_abundance_commitment_chamber_contract_v1.json"
OUT_ROOT = ROOT / "outputs/p30/step41-identity-abundance-commitment-chamber-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step41_chamber_no_pulse_discovery_summary_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 41A-C chamber no-pulse discovery.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step41_chamber_no_pulse_discovery")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_npz(path: Path, **arrays: np.ndarray) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    return _sha256(path)


def _json_sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(key): _json_sanitize(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_sanitize(item) for item in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    return value


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_sanitize(payload), indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")


def _safe_label(value: Any) -> str:
    return str(value).replace("/", "_").replace(":", "_").replace(".", "p").replace("-", "_")


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    return np.meshgrid(x, y)


def _gaussian(
    x: np.ndarray,
    y: np.ndarray,
    *,
    center: tuple[float, float],
    sigma_x: float,
    sigma_y: float,
    weight: float = 1.0,
) -> np.ndarray:
    dx = (x - float(center[0])) / max(float(sigma_x), 1.0e-9)
    dy = (y - float(center[1])) / max(float(sigma_y), 1.0e-9)
    return float(weight) * np.exp(-0.5 * (dx * dx + dy * dy))


def _segment_distance(x: np.ndarray, y: np.ndarray, a: tuple[float, float], b: tuple[float, float]) -> np.ndarray:
    ax, ay = a
    bx, by = b
    vx = bx - ax
    vy = by - ay
    denom = max(vx * vx + vy * vy, 1.0e-12)
    t = np.clip(((x - ax) * vx + (y - ay) * vy) / denom, 0.0, 1.0)
    px = ax + t * vx
    py = ay + t * vy
    return np.sqrt((x - px) ** 2 + (y - py) ** 2)


def _corridor(
    x: np.ndarray,
    y: np.ndarray,
    *,
    a: tuple[float, float],
    b: tuple[float, float],
    sigma: float,
    weight: float,
) -> np.ndarray:
    d = _segment_distance(x, y, a, b)
    return float(weight) * np.exp(-0.5 * (d / max(float(sigma), 1.0e-9)) ** 2)


def _ellipse_mask(
    x: np.ndarray,
    y: np.ndarray,
    *,
    center: tuple[float, float],
    sigma_x: float,
    sigma_y: float,
    radius: float,
) -> np.ndarray:
    dx = (x - float(center[0])) / max(float(sigma_x), 1.0e-9)
    dy = (y - float(center[1])) / max(float(sigma_y), 1.0e-9)
    return (dx * dx + dy * dy) <= float(radius) ** 2


def _load_contract(args: argparse.Namespace) -> dict[str, Any]:
    return _load_json(_repo_path(args.contract))


def _envelope(plan: dict[str, Any], envelope_id: str) -> dict[str, Any]:
    for item in plan["envelopes"]:
        if str(item["envelope_id"]) == str(envelope_id):
            return item
    raise KeyError(f"envelope {envelope_id!r} not found")


def _source_delta_and_masks(contract: dict[str, Any]) -> tuple[np.ndarray, dict[str, np.ndarray], dict[str, Any]]:
    chamber = contract["chamber"]
    ny = int(chamber["grid"]["ny"])
    nx = int(chamber["grid"]["nx"])
    x, y = _grid(ny, nx)
    components = chamber["components"]
    shared = components["shared_body"]
    raw = _gaussian(
        x,
        y,
        center=tuple(shared["center"]),
        sigma_x=float(shared["sigma_x"]),
        sigma_y=float(shared["sigma_y"]),
        weight=0.36,
    )
    masks: dict[str, np.ndarray] = {
        "shared_body_mask": _ellipse_mask(
            x,
            y,
            center=tuple(shared["center"]),
            sigma_x=float(shared["sigma_x"]),
            sigma_y=float(shared["sigma_y"]),
            radius=1.15,
        )
    }
    site_centers: dict[str, tuple[float, float]] = {}
    site_meta: list[dict[str, Any]] = []
    for site in components["proposal_sites"]:
        site_id = str(site["site_id"])
        center = tuple(float(v) for v in site["center"])
        site_centers[site_id] = center
        peak_sigma = float(site["peak_sigma"])
        body_sigma_x = float(site["body_sigma_x"])
        body_sigma_y = float(site["body_sigma_y"])
        weight = float(site["relative_peak_weight"])
        raw += _gaussian(x, y, center=center, sigma_x=body_sigma_x, sigma_y=body_sigma_y, weight=0.38 * weight)
        raw += _gaussian(x, y, center=center, sigma_x=peak_sigma, sigma_y=peak_sigma, weight=1.00 * weight)
        masks[f"proposal_{site_id}_peak_mask"] = _ellipse_mask(
            x, y, center=center, sigma_x=peak_sigma, sigma_y=peak_sigma, radius=2.2
        )
        masks[f"proposal_{site_id}_body_mask"] = _ellipse_mask(
            x, y, center=center, sigma_x=body_sigma_x, sigma_y=body_sigma_y, radius=2.0
        )
        site_meta.append({**site, "peak_mask_key": f"proposal_{site_id}_peak_mask", "body_mask_key": f"proposal_{site_id}_body_mask"})
    corridor_meta: list[dict[str, Any]] = []
    for corridor in components["corridors"]:
        corridor_id = str(corridor["corridor_id"])
        left, right = corridor_id.split("_", 1)
        a = site_centers[left]
        b = site_centers[right]
        weight = float(corridor["relative_weight"])
        raw += _corridor(x, y, a=a, b=b, sigma=0.020, weight=weight)
        mask_key = f"corridor_{corridor_id}_mask"
        masks[mask_key] = _segment_distance(x, y, a, b) <= 0.030
        corridor_meta.append({**corridor, "mask_key": mask_key})
    # Declared non-target candidate zones for activity checks only.
    for label, center in {
        "active_null_ne": (0.79, 0.43),
        "active_null_sw": (0.25, 0.58),
        "local_null_east_B": (0.74, 0.42),
        "local_null_west_A": (0.26, 0.42),
    }.items():
        masks[f"{label}_mask"] = _ellipse_mask(x, y, center=center, sigma_x=0.055, sigma_y=0.045, radius=2.0)
    meta = {
        "site_meta": site_meta,
        "corridor_meta": corridor_meta,
        "mask_keys": sorted(masks),
        "raw_delta_sum": float(np.sum(raw)),
        "raw_delta_max": float(np.max(raw)),
    }
    return raw, masks, meta


def _make_c0(raw_delta: np.ndarray, background: float, ratio: float) -> tuple[np.ndarray, float]:
    bg = np.full(raw_delta.shape, float(background), dtype=np.float64)
    target_delta_mass = float(np.sum(bg)) * float(ratio)
    raw_mass = float(np.sum(raw_delta))
    if raw_mass <= 0.0 or not np.isfinite(raw_mass):
        raise ValueError("raw chamber delta has no positive mass")
    delta = raw_delta * (target_delta_mass / raw_mass)
    return (bg + delta).astype(np.float32), float(target_delta_mass)


def _write_chamber_fields(args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    raw_delta, masks, source_meta = _source_delta_and_masks(contract)
    base = contract["base_regime"]
    controls = contract["regime_controls"]
    rows = {
        "base": {
            "regime_id": base["regime_id"],
            "background": float(base["background"]),
            "ratio": float(base["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": base["envelope_id"],
            "seeds": [int(seed) for seed in (args.seeds or base["seeds"])],
        },
        "scarcity": {
            "regime_id": "scarcity_control_bg025_ratio010",
            "background": float(controls["scarcity_control"]["background"]),
            "ratio": float(controls["scarcity_control"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": base["envelope_id"],
            "seeds": [int(seed) for seed in (args.seeds or base["seeds"])],
        },
        "takeover": {
            "regime_id": "takeover_control_bg065_ratio010",
            "background": float(controls["takeover_control"]["background"]),
            "ratio": float(controls["takeover_control"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": base["envelope_id"],
            "seeds": [int(seed) for seed in (args.seeds or base["seeds"])],
        },
        "fixed_envelope": {
            "regime_id": "fixed_envelope_control_bg045_ratio010",
            "background": float(base["background"]),
            "ratio": float(base["foreground_background_ratio"]),
            "envelope_mode": "fixed_envelope_control",
            "envelope_id": "fixed_envelope_control",
            "seeds": [int((args.seeds or base["seeds"])[0])],
        },
    }
    mask_arrays = {key: value.astype(np.uint8) for key, value in masks.items()}
    mask_path = out_root / "chamber_source" / "source_masks.npz"
    mask_sha = _write_npz(mask_path, **mask_arrays)
    out: dict[str, dict[str, Any]] = {}
    for family, spec in rows.items():
        c0, foreground_delta_mass = _make_c0(raw_delta, spec["background"], spec["ratio"])
        init_path = out_root / "chamber_source" / f"{family}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step41ChamberSourceField",
            "schema_version": "1.0.0",
            "family": family,
            "regime_id": spec["regime_id"],
            "chamber_id": contract["chamber"]["chamber_id"],
            "background": float(spec["background"]),
            "foreground_background_ratio": float(spec["ratio"]),
            "foreground_delta_mass": float(foreground_delta_mass),
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(mask_path),
            "source_masks_sha256": mask_sha,
            "C0_min": float(np.min(c0)),
            "C0_max": float(np.max(c0)),
            "C0_mean": float(np.mean(c0)),
            "C0_sum": float(np.sum(c0)),
            "source_meta": source_meta,
            "claim_boundary": "source_field_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        spec.update(
            {
                "init_field": _rel(init_path),
                "init_field_sha256": init_sha,
                "init_sidecar": _rel(sidecar_path),
                "source_masks_npz": _rel(mask_path),
                "source_masks_sha256": mask_sha,
                "source_meta": source_meta,
            }
        )
        out[family] = spec
    return out


def _make_rows(args: argparse.Namespace, contract: dict[str, Any], field_specs: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for family, spec in field_specs.items():
        for seed in spec["seeds"]:
            row_id = f"41_{family}_no_pulse_seed{seed}"
            rows.append(
                {
                    "row_id": row_id,
                    "row_family": family,
                    "regime_id": spec["regime_id"],
                    "seed": int(seed),
                    "background": float(spec["background"]),
                    "ratio": float(spec["ratio"]),
                    "envelope_mode": spec["envelope_mode"],
                    "envelope_id": spec["envelope_id"],
                    "init_field": spec["init_field"],
                    "init_field_sha256": spec["init_field_sha256"],
                    "init_sidecar": spec["init_sidecar"],
                    "source_masks_npz": spec["source_masks_npz"],
                    "source_masks_sha256": spec["source_masks_sha256"],
                    "pulse_fraction": 0.0,
                    "contract_id": contract["contract_id"],
                }
            )
    return rows


def _fixed_envelope_cli() -> dict[str, Any]:
    return {
        "closure_mode": "soft",
        "nonlocal_mode": "on",
        "domain_mode": "fixed",
        "homeostat_mode": "off",
    }


def _build_command(row: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], run_dir: Path) -> list[str]:
    base = contract["base_regime"]
    steps = int(args.steps or base["steps"])
    runtime = plan["runtime_surface"]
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
        "--init-mode",
        "field",
        "--init-field",
        str(ROOT / row["init_field"]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    if row["envelope_mode"] == "fixed_envelope_control":
        _append_cli_args(cmd, _fixed_envelope_cli())
    else:
        _append_cli_args(cmd, dict(_envelope(plan, row["envelope_id"])["cli_args"]))
    return cmd


def _run_row(row: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], cuda_device: str) -> dict[str, Any]:
    out_root = _repo_path(args.out_root)
    row_dir = out_root / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_command(row, args, contract, plan, row_dir)
    entry = {
        **row,
        "cuda_device": cuda_device,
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
    field_interval = int(args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(args.field_downsample or contract["base_regime"]["field_downsample"])
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step41"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(field_interval),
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
    checkpoint_sidecars = sorted(checkpoint_dir.rglob("*.json"), key=lambda path: path.stat().st_mtime)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _rel(hook_streams[-1]) if hook_streams else None,
            "field_dump": _rel(field_dumps[-1]) if field_dumps else None,
            "checkpoint_npz": _rel(checkpoints[-1]) if checkpoints else None,
            "checkpoint_sidecar": _rel(checkpoint_sidecars[-1]) if checkpoint_sidecars else None,
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _write_manifest(out_root: Path, manifest: dict[str, Any], artifact_stem: str) -> Path:
    out_root.mkdir(parents=True, exist_ok=True)
    path = out_root / f"{artifact_stem}_manifest.json"
    _write_json(path, manifest)
    return path


def _top_mask(arr: np.ndarray, fraction: float) -> np.ndarray:
    vals = np.asarray(arr, dtype=np.float64)
    finite = vals[np.isfinite(vals)]
    out = np.zeros_like(vals, dtype=bool)
    if finite.size == 0:
        return out
    count = max(1, int(round(finite.size * float(fraction))))
    threshold = float(np.partition(finite, finite.size - count)[finite.size - count])
    out[np.isfinite(vals) & (vals >= threshold)] = True
    return out


def _components(mask: np.ndarray, min_area: int = 3) -> list[np.ndarray]:
    mask = np.asarray(mask, dtype=bool)
    visited = np.zeros_like(mask, dtype=bool)
    comps: list[np.ndarray] = []
    h, w = mask.shape
    for y in range(h):
        for x in range(w):
            if visited[y, x] or not mask[y, x]:
                continue
            q: deque[tuple[int, int]] = deque([(y, x)])
            visited[y, x] = True
            coords: list[tuple[int, int]] = []
            while q:
                cy, cx = q.popleft()
                coords.append((cy, cx))
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        if dy == 0 and dx == 0:
                            continue
                        ny = cy + dy
                        nx = cx + dx
                        if ny < 0 or nx < 0 or ny >= h or nx >= w:
                            continue
                        if visited[ny, nx] or not mask[ny, nx]:
                            continue
                        visited[ny, nx] = True
                        q.append((ny, nx))
            if len(coords) >= int(min_area):
                comp = np.zeros_like(mask, dtype=bool)
                yy, xx = zip(*coords)
                comp[np.asarray(yy), np.asarray(xx)] = True
                comps.append(comp)
    return comps


def _centroid(arr: np.ndarray, mask: np.ndarray) -> list[float]:
    if not np.any(mask):
        return [float("nan"), float("nan")]
    yy, xx = np.indices(arr.shape)
    weights = np.where(mask, np.maximum(arr, 0.0), 0.0)
    total = float(np.sum(weights))
    if total <= 0.0:
        ys, xs = np.nonzero(mask)
        return [float(np.mean(xs)), float(np.mean(ys))]
    return [float(np.sum(weights * xx) / total), float(np.sum(weights * yy) / total)]


def _distance(a: list[float], b: list[float]) -> float:
    if len(a) != 2 or len(b) != 2 or not np.all(np.isfinite(a)) or not np.all(np.isfinite(b)):
        return float("nan")
    return float(math.sqrt((float(a[0]) - float(b[0])) ** 2 + (float(a[1]) - float(b[1])) ** 2))


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    union = int(np.sum(a | b))
    return float(np.sum(a & b) / union) if union else float("nan")


def _lineage_score(a: dict[str, Any], b: dict[str, Any]) -> float:
    j = _jaccard(a["mask"], b["mask"])
    if not np.isfinite(j):
        j = 0.0
    shift = _distance(a["centroid_xy"], b["centroid_xy"])
    if not np.isfinite(shift):
        shift = 1.0e6
    mass0 = float(a.get("mass", 0.0))
    mass1 = float(b.get("mass", 0.0))
    mass_ratio = mass1 / mass0 if abs(mass0) > 1.0e-12 else 0.0
    mass_score = min(max(mass_ratio, 0.0), 1.5) / 1.5
    shift_score = 1.0 / (1.0 + max(0.0, shift) / 12.0)
    return float(0.55 * j + 0.25 * mass_score + 0.20 * shift_score)


def _downsample_mask(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    mask = np.asarray(mask, dtype=bool)
    if mask.shape == shape:
        return mask
    fy = mask.shape[0] // shape[0]
    fx = mask.shape[1] // shape[1]
    if fy <= 0 or fx <= 0 or mask.shape[0] % shape[0] or mask.shape[1] % shape[1]:
        raise ValueError(f"cannot downsample mask {mask.shape} to {shape}")
    return mask.reshape(shape[0], fy, shape[1], fx).mean(axis=(1, 3)) > 0.0


def _label_component(mask: np.ndarray, source_masks: dict[str, np.ndarray]) -> tuple[str, dict[str, float]]:
    overlaps: dict[str, float] = {}
    area = max(int(np.sum(mask)), 1)
    for key, src in source_masks.items():
        if not (key.startswith("proposal_") or key.startswith("active_null") or key.startswith("local_null")):
            continue
        overlaps[key] = float(np.sum(mask & src) / area)
    best_key = max(overlaps, key=lambda key: overlaps[key]) if overlaps else "unmapped"
    best = overlaps.get(best_key, 0.0)
    if best < 0.10:
        return "background_or_unmapped_carrier", overlaps
    if best_key.startswith("proposal_"):
        return f"proposal_carrier::{best_key}", overlaps
    if best_key.startswith("active_null"):
        return f"active_null_candidate::{best_key}", overlaps
    if best_key.startswith("local_null"):
        return f"local_null_candidate::{best_key}", overlaps
    return "background_or_unmapped_carrier", overlaps


def _component_items(arr: np.ndarray, comps: list[np.ndarray], source_masks: dict[str, np.ndarray], prefix: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    for idx, comp in enumerate(comps):
        label, overlaps = _label_component(comp, source_masks)
        area = int(np.sum(comp))
        mass = float(np.nansum(np.where(comp, arr, 0.0)))
        items.append(
            {
                "component_id": f"{prefix}_c{idx:03d}",
                "mask": comp,
                "area": area,
                "mass": mass,
                "mean_C": float(np.nanmean(arr[comp])) if area else float("nan"),
                "max_C": float(np.nanmax(arr[comp])) if area else float("nan"),
                "centroid_xy": _centroid(arr, comp),
                "label": label,
                "source_overlaps": overlaps,
            }
        )
    return items


def _body_for_peak(peak: dict[str, Any], bodies: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not bodies:
        return None
    return max(bodies, key=lambda item: int(np.sum(peak["mask"] & item["mask"])))


def _track_peak_components(samples: list[list[dict[str, Any]]]) -> dict[str, Any]:
    tracks: dict[str, dict[str, Any]] = {}
    next_id = 0
    prev_active: dict[str, dict[str, Any]] = {}
    for step_index, items in enumerate(samples):
        used_prev: set[str] = set()
        current_active: dict[str, dict[str, Any]] = {}
        for item in sorted(items, key=lambda entry: float(entry["mass"]), reverse=True):
            best_id: str | None = None
            best_score = 0.0
            for track_id, prev in prev_active.items():
                if track_id in used_prev:
                    continue
                score = _lineage_score(prev, item)
                if score > best_score:
                    best_id = track_id
                    best_score = score
            if best_id is None or best_score < 0.12:
                best_id = f"carrier_{next_id:03d}"
                next_id += 1
                tracks[best_id] = {
                    "carrier_id": best_id,
                    "observations": [],
                    "step_scores": [],
                }
                best_score = float("nan")
            else:
                used_prev.add(best_id)
                tracks[best_id]["step_scores"].append(float(best_score))
            obs = {key: value for key, value in item.items() if key != "mask"}
            obs["sample_index"] = int(step_index)
            tracks[best_id]["observations"].append(obs)
            current_active[best_id] = item
        prev_active = current_active
    return tracks


def _load_source_masks(row: dict[str, Any], shape: tuple[int, int]) -> dict[str, np.ndarray]:
    with np.load(ROOT / row["source_masks_npz"]) as z:
        return {key: _downsample_mask(np.asarray(z[key]).astype(bool), shape) for key in z.files}


def _analyze_row(row: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    if row.get("status") != "pass" or not row.get("field_dump"):
        return {**row, "analysis_status": "unavailable"}
    field_dump = ROOT / str(row["field_dump"])
    if not field_dump.exists():
        return {**row, "analysis_status": "missing_field_dump"}
    with np.load(field_dump) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
        steps = [int(v) for v in np.asarray(z["post_core_pre_closure__C_field__steps"]).tolist()]
        jmag = np.asarray(z["post_J_postclamp__J_mag_field"], dtype=np.float64) if "post_J_postclamp__J_mag_field" in z else None
        rb_trace = np.asarray(z["post_K_raw__T_rb_trace_field"], dtype=np.float64) if "post_K_raw__T_rb_trace_field" in z else None
    source_masks = _load_source_masks(row, c.shape[1:])
    peak_samples: list[list[dict[str, Any]]] = []
    body_samples: list[list[dict[str, Any]]] = []
    for index, frame in enumerate(c):
        peaks = _component_items(
            frame,
            _components(_top_mask(frame, float(args.top_peak_fraction)), int(args.min_component_area)),
            source_masks,
            f"s{index:02d}_peak",
        )
        bodies = _component_items(
            frame,
            _components(_top_mask(frame, float(args.top_body_fraction)), int(args.min_component_area)),
            source_masks,
            f"s{index:02d}_body",
        )
        peak_samples.append(peaks)
        body_samples.append(bodies)
    tracks = _track_peak_components(peak_samples)
    carrier_events = []
    carrier_summaries = []
    final_index = len(peak_samples) - 1
    final_bodies = body_samples[-1] if body_samples else []
    structured_body_mass = float(sum(item["mass"] for item in final_bodies))
    max_body_share = (
        max((float(item["mass"]) for item in final_bodies), default=0.0) / structured_body_mass
        if structured_body_mass > 0.0
        else float("nan")
    )
    for track in tracks.values():
        observations = track["observations"]
        if not observations or observations[-1]["sample_index"] != final_index:
            continue
        last_obs = observations[-1]
        final_peak_item = next(
            (item for item in peak_samples[-1] if item["component_id"] == last_obs["component_id"]),
            None,
        )
        if final_peak_item is None:
            continue
        final_body = _body_for_peak(final_peak_item, final_bodies)
        body_lineage = float("nan")
        if final_body is not None and body_samples[0]:
            first_body = max(body_samples[0], key=lambda item: _lineage_score(item, final_body))
            body_lineage = _lineage_score(first_body, final_body)
        peak_scores = [float(score) for score in track.get("step_scores", []) if np.isfinite(float(score))]
        peak_lineage = float(np.mean(peak_scores)) if peak_scores else float("nan")
        birth_index = int(observations[0]["sample_index"])
        carrier_id = track["carrier_id"]
        carrier_type = "peak_body_relation" if final_body is not None else "peak"
        summary = {
            "carrier_id": carrier_id,
            "carrier_type": carrier_type,
            "birth_or_occupation_step": int(steps[birth_index]),
            "last_observed_step": int(steps[final_index]),
            "observation_count": len(observations),
            "peak_lineage": peak_lineage,
            "body_lineage": body_lineage,
            "peak_stable": bool(np.isfinite(peak_lineage) and peak_lineage >= float(contract["no_pulse_gate"]["min_peak_lineage"])),
            "body_stable": bool(np.isfinite(body_lineage) and body_lineage >= float(contract["no_pulse_gate"]["min_body_lineage"])),
            "final_peak": {key: value for key, value in final_peak_item.items() if key != "mask"},
            "final_body": {key: value for key, value in final_body.items() if key != "mask"} if final_body is not None else None,
        }
        carrier_summaries.append(summary)
        carrier_events.append(
            {
                "event_id": f"{row['row_id']}::{carrier_id}::carrier_object_classified",
                "step_window": [int(steps[birth_index]), int(steps[final_index])],
                "event_type": "carrier_object_classified",
                "carrier_id": carrier_id,
                "evidence_surface": "post_core_pre_closure__C_field",
                "comparator_status": "no_pulse_discovery",
                "endpoint_label": "same_run_no_pulse_discovery",
                "claim_effect": "carrier_only",
                "notes": f"final label {summary['final_peak']['label']}",
            }
        )
    active_null_activity = []
    for key, mask in source_masks.items():
        if not key.startswith("active_null"):
            continue
        c_final = c[-1]
        j_final = jmag[-1] if jmag is not None and jmag.shape[0] else None
        rb_final = rb_trace[-1] if rb_trace is not None and rb_trace.shape[0] else None
        active_null_activity.append(
            {
                "mask_key": key,
                "C_mean_final": float(np.nanmean(c_final[mask])) if np.any(mask) else float("nan"),
                "C_mass_final": float(np.nansum(c_final[mask])) if np.any(mask) else float("nan"),
                "J_mag_mean_final": float(np.nanmean(j_final[mask])) if j_final is not None and np.any(mask) else float("nan"),
                "rb_trace_abs_mean_final": float(np.nanmean(np.abs(rb_final[mask]))) if rb_final is not None and np.any(mask) else float("nan"),
            }
        )
    active_null_eligible = any(
        np.isfinite(item["J_mag_mean_final"]) and item["J_mag_mean_final"] > 0.0 and np.isfinite(item["C_mass_final"]) and item["C_mass_final"] > 0.0
        for item in active_null_activity
    )
    active_carrier_count = len(carrier_summaries)
    stable_carrier_count = sum(1 for item in carrier_summaries if item["peak_stable"] and item["body_stable"])
    row_gate = {
        "active_carrier_count": active_carrier_count,
        "stable_carrier_count": stable_carrier_count,
        "max_single_body_structured_mass_share": max_body_share,
        "active_null_eligible": active_null_eligible,
        "carrier_count_pass": active_carrier_count >= int(contract["no_pulse_gate"]["min_active_carriers"]),
        "body_share_pass": bool(np.isfinite(max_body_share) and max_body_share <= float(contract["no_pulse_gate"]["max_single_body_structured_mass_share"])),
        "stable_carrier_pass": stable_carrier_count >= 2,
        "active_null_pass": bool(active_null_eligible),
    }
    row_gate["row_pass"] = bool(
        row_gate["carrier_count_pass"]
        and row_gate["body_share_pass"]
        and row_gate["stable_carrier_pass"]
        and row_gate["active_null_pass"]
    )
    return {
        **row,
        "analysis_status": "emitted",
        "field_steps": steps,
        "final_peak_component_count": len(peak_samples[-1]) if peak_samples else 0,
        "final_body_component_count": len(final_bodies),
        "structured_body_mass": structured_body_mass,
        "max_single_body_structured_mass_share": max_body_share,
        "carrier_summaries": carrier_summaries,
        "carrier_events": carrier_events,
        "active_null_activity": active_null_activity,
        "no_pulse_row_gate": row_gate,
        "endpoint_label": "no_pulse_discovery",
    }


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path, args: argparse.Namespace, contract: dict[str, Any]) -> dict[str, Any]:
    analyzed = [_analyze_row(row, args, contract) for row in rows]
    base = [row for row in analyzed if row.get("row_family") == "base"]
    base_pass_count = sum(1 for row in base if row.get("no_pulse_row_gate", {}).get("row_pass"))
    required = int(contract["no_pulse_gate"]["required_seed_pass_count"])
    family_counts = {
        family: {
            "row_count": len(items),
            "pass_count": sum(1 for row in items if row.get("no_pulse_row_gate", {}).get("row_pass")),
            "mean_active_carrier_count": _mean([row.get("no_pulse_row_gate", {}).get("active_carrier_count") for row in items]),
            "mean_stable_carrier_count": _mean([row.get("no_pulse_row_gate", {}).get("stable_carrier_count") for row in items]),
            "mean_max_body_share": _mean([row.get("no_pulse_row_gate", {}).get("max_single_body_structured_mass_share") for row in items]),
        }
        for family, items in _group_by_family(analyzed).items()
    }
    verdict = (
        "step41_no_pulse_discovery_passes_base_gate_non_promoting"
        if base_pass_count >= required
        else "step41_no_pulse_discovery_fails_base_gate_non_promoting"
    )
    return {
        "schema_name": "P30Step41ChamberNoPulseDiscoverySummary",
        "schema_version": "1.0.0",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "contract": _rel(_repo_path(args.contract)),
        "step40_contract_artifact": contract.get("paper_artifact"),
        "no_pulse_gate": contract["no_pulse_gate"],
        "gate": {
            "base_seed_pass_count": base_pass_count,
            "required_base_seed_pass_count": required,
            "base_gate_pass": bool(base_pass_count >= required),
            "family_counts": family_counts,
        },
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step41_no_pulse_discovery_only": True,
            "no_perturbation_rows": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_p29_learning_claim": True,
            "no_appendix_c_execution": True,
        },
    }


def _mean(values: list[Any]) -> float:
    vals = np.asarray([float(v) for v in values if v is not None and np.isfinite(float(v))], dtype=np.float64)
    return float(np.mean(vals)) if vals.size else float("nan")


def _group_by_family(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        out.setdefault(str(row.get("row_family")), []).append(row)
    return out


def _fmt(value: Any) -> str:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return "null"
    return f"{out:.6f}" if np.isfinite(out) else "null"


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    summary_json = out_root / f"{args.artifact_stem}_summary.json"
    summary_md = out_root / f"{args.artifact_stem}_summary.md"
    events_jsonl = out_root / "carrier_lineage_events.jsonl"
    report_json = out_root / "carrier_discovery_report.json"
    _write_json(summary_json, summary)
    _write_json(report_json, {"schema_name": "P30Step41CarrierDiscoveryReport", "schema_version": "1.0.0", **summary})
    lines = [
        "# P30 Step 41 - Chamber No-Pulse Discovery",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Gate",
        "",
        "```json",
        json.dumps(_json_sanitize(summary["gate"]), indent=2, sort_keys=True, allow_nan=False),
        "```",
        "",
        "## Rows",
        "",
        "| row | family | status | carriers | stable | max body share | active null | pass |",
        "|---|---|---|---:|---:|---:|---:|---:|",
    ]
    event_lines: list[str] = []
    for row in summary["rows"]:
        gate = row.get("no_pulse_row_gate", {})
        lines.append(
            f"| {row['row_id']} | {row.get('row_family')} | {row.get('status')} | "
            f"{gate.get('active_carrier_count', 'null')} | {gate.get('stable_carrier_count', 'null')} | "
            f"{_fmt(gate.get('max_single_body_structured_mass_share'))} | "
            f"{int(bool(gate.get('active_null_eligible')))} | {int(bool(gate.get('row_pass')))} |"
        )
        for event in row.get("carrier_events", []):
            event_lines.append(json.dumps(_json_sanitize(event), sort_keys=True, allow_nan=False))
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 41A-C is no-pulse chamber discovery only.",
            "It emits carrier-only and discovery-gate evidence, not identity, abundance, commitment, or learning claims.",
            "Perturbation rows remain deferred until no-pulse discovery passes or fails cleanly.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")
    events_jsonl.write_text(("\n".join(event_lines) + "\n") if event_lines else "", encoding="utf-8")
    config = _repo_path(args.summary_config)
    config.parent.mkdir(parents=True, exist_ok=True)
    _write_json(config, summary)


def _run_rows(rows: list[dict[str, Any]], args: argparse.Namespace, contract: dict[str, Any], plan: dict[str, Any], manifest: dict[str, Any]) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_row, row, args, contract, plan, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_manifest(_repo_path(args.out_root), manifest, args.artifact_stem)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    contract = _load_contract(args)
    plan = _load_json(_repo_path(args.plan))
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        summary = _summary_from_rows(manifest["runs"], manifest_path, args, contract)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    field_specs = _write_chamber_fields(args, contract)
    rows = _make_rows(args, contract, field_specs)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step41ChamberNoPulseDiscoveryManifest",
        "schema_version": "1.0.0",
        "purpose": "Run P30 Step 41A-C chamber C0 build, no-pulse controls, and carrier discovery.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "paper_artifact": contract.get("paper_artifact"),
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "field_specs": field_specs,
        "claim_boundary": {
            "step41_no_pulse_discovery_only": True,
            "no_perturbation_rows": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_appendix_c_execution": True,
        },
        "runs": [],
    }
    _write_manifest(out_root, manifest, args.artifact_stem)
    start = time.time()
    results = _run_rows(rows, args, contract, plan, manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_manifest(out_root, manifest, args.artifact_stem)
    if not args.dry_run:
        summary = _summary_from_rows(manifest["runs"], manifest_path, args, contract)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
