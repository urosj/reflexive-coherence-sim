#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_analyze_step5_c_distribution import _classify_lane  # noqa: E402
from p30_run_step1b_background_coherence import (  # noqa: E402
    DEFAULT_LANDSCAPE,
    DEFAULT_PLAN,
    ROOT,
    SIM,
    _append_cli_args,
    _load_json,
    _region_mask,
    _select_envelope,
)


PYTHON = ROOT / "venv" / "bin" / "python"
OUT_ROOT = ROOT / "outputs/p30/step13-reservoir-shoulder-refinement-v1"
SUMMARY_JSON = OUT_ROOT / "p30_step13_reservoir_shoulder_refinement_summary.json"
SUMMARY_MD = OUT_ROOT / "p30_step13_reservoir_shoulder_refinement_summary.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step13_reservoir_shoulder_refinement_summary_v1.json"
CONTRACT_ID = "p30_step13_reservoir_shoulder_refinement_v1"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 13 reservoir/shoulder refinement design probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default="east_organelle_pressure_baffle")
    parser.add_argument("--variants", nargs="+", default=["baseline_target_only", "soft_shoulder_buffer", "side_reservoir_pockets", "containment_ring"])
    parser.add_argument("--backgrounds", nargs="+", type=float, default=[0.25])
    parser.add_argument("--ratios", nargs="+", type=float, default=[0.10])
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--seeds", nargs="+", type=int, default=None)
    parser.add_argument("--envelope", default="E1_p21e_dt_drop_adaptive_homeostat_i3")
    parser.add_argument("--envelopes", nargs="+", default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--snapshot-interval", type=int, default=200)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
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


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _dilate(mask: np.ndarray, iterations: int) -> np.ndarray:
    out = np.asarray(mask).astype(bool)
    for _ in range(iterations):
        m = out
        out = (
            m
            | np.roll(m, 1, axis=0)
            | np.roll(m, -1, axis=0)
            | np.roll(m, 1, axis=1)
            | np.roll(m, -1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, 1, axis=0), -1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), 1, axis=1)
            | np.roll(np.roll(m, -1, axis=0), -1, axis=1)
        )
        out[0, :] = out[-1, :] = out[:, 0] = out[:, -1] = False
    return out


def _disk_mask(shape: tuple[int, int], center_xy: tuple[float, float], radius: float) -> np.ndarray:
    ny, nx = shape
    y = (np.arange(ny, dtype=np.float64) + 0.5) / float(ny)
    x = (np.arange(nx, dtype=np.float64) + 0.5) / float(nx)
    xx, yy = np.meshgrid(x, y)
    return ((xx - center_xy[0]) ** 2 + (yy - center_xy[1]) ** 2) <= radius**2


def _centroid_unit(mask: np.ndarray) -> tuple[float, float]:
    yy, xx = np.indices(mask.shape, dtype=np.float64)
    if not np.any(mask):
        return 0.5, 0.5
    return (float(((xx + 0.5) / mask.shape[1])[mask].mean()), float(((yy + 0.5) / mask.shape[0])[mask].mean()))


def _shift_nonoverlap(mask: np.ndarray, dx: int) -> np.ndarray:
    shifted = np.roll(mask, dx, axis=1)
    shifted &= ~mask
    if int(shifted.sum()) < int(mask.sum() * 0.5):
        shifted = np.roll(mask, -dx, axis=1) & ~mask
    return shifted


def build_variant_masks(target: np.ndarray, variant: str) -> dict[str, np.ndarray]:
    target = np.asarray(target).astype(bool)
    shoulder = _dilate(target, 5) & ~target
    wide_shoulder = _dilate(target, 9) & ~target
    ring = _dilate(target, 7) & ~_dilate(target, 2)
    cx, cy = _centroid_unit(target)
    reservoir_left = _disk_mask(target.shape, (max(0.03, cx - 0.065), cy), 0.020) & ~target
    reservoir_right = _disk_mask(target.shape, (min(0.97, cx + 0.065), cy), 0.020) & ~target
    far_reservoir_left = _disk_mask(target.shape, (max(0.03, cx - 0.120), cy), 0.018) & ~_dilate(target, 8)
    far_reservoir_right = _disk_mask(target.shape, (min(0.97, cx + 0.120), cy), 0.018) & ~_dilate(target, 8)
    gap_reservoir_left = _disk_mask(target.shape, (max(0.03, cx - 0.090), cy), 0.015) & ~_dilate(target, 10)
    gap_reservoir_right = _disk_mask(target.shape, (min(0.97, cx + 0.090), cy), 0.015) & ~_dilate(target, 10)
    downstream_drain = _disk_mask(target.shape, (min(0.97, cx + 0.060), cy), 0.026) & ~_dilate(target, 3)

    if variant == "baseline_target_only":
        buffer_mask = np.zeros_like(target)
        reservoir_mask = np.zeros_like(target)
    elif variant == "soft_shoulder_buffer":
        buffer_mask = shoulder
        reservoir_mask = np.zeros_like(target)
    elif variant == "side_reservoir_pockets":
        buffer_mask = shoulder
        reservoir_mask = reservoir_left | reservoir_right
    elif variant == "containment_ring":
        buffer_mask = ring
        reservoir_mask = np.zeros_like(target)
    elif variant == "widened_local_support_shoulder":
        buffer_mask = wide_shoulder
        reservoir_mask = np.zeros_like(target)
    elif variant == "weak_soft_shoulder_0p15x":
        buffer_mask = shoulder
        reservoir_mask = np.zeros_like(target)
    elif variant == "weak_containment_ring_0p15x":
        buffer_mask = ring
        reservoir_mask = np.zeros_like(target)
    elif variant == "far_side_reservoir_0p25x":
        buffer_mask = np.zeros_like(target)
        reservoir_mask = far_reservoir_left | far_reservoir_right
    elif variant == "gap_separated_reservoir_0p25x":
        buffer_mask = np.zeros_like(target)
        reservoir_mask = gap_reservoir_left | gap_reservoir_right
    elif variant == "downstream_drain_buffer_0p15x":
        buffer_mask = downstream_drain
        reservoir_mask = np.zeros_like(target)
    else:
        raise ValueError(f"unsupported variant {variant!r}")

    support = target | buffer_mask | reservoir_mask
    local_null = _shift_nonoverlap(target, max(12, int(round(target.shape[1] * 0.075))))
    return {
        "target_mask": target,
        "buffer_mask": buffer_mask,
        "reservoir_mask": reservoir_mask,
        "support_mask": support,
        "local_null_mask": local_null,
    }


def _variant_weights(variant: str) -> tuple[float, float]:
    if variant == "baseline_target_only":
        return 0.0, 0.0
    if variant in {"weak_soft_shoulder_0p15x", "weak_containment_ring_0p15x", "downstream_drain_buffer_0p15x"}:
        return 0.15, 0.0
    if variant in {"far_side_reservoir_0p25x", "gap_separated_reservoir_0p25x"}:
        return 0.0, 0.25
    if variant in {"soft_shoulder_buffer", "containment_ring", "widened_local_support_shoulder"}:
        return 0.50, 0.0
    if variant == "side_reservoir_pockets":
        return 0.50, 0.75
    raise ValueError(f"unsupported variant {variant!r}")


def _envelope_short(envelope_id: str) -> str:
    return envelope_id.split("_", 1)[0].lower()


def _write_init(row_dir: Path, row: dict[str, Any], masks: dict[str, np.ndarray], args: argparse.Namespace) -> dict[str, Any]:
    background = float(row["background"])
    delta = float(row["foreground_delta"])
    target = masks["target_mask"]
    buffer_mask = masks["buffer_mask"]
    reservoir_mask = masks["reservoir_mask"]
    buffer_weight, reservoir_weight = _variant_weights(str(row["variant"]))

    c0 = np.full(target.shape, background, dtype=np.float32)
    c0[target] += np.float32(delta)
    c0[buffer_mask] += np.float32(delta * buffer_weight)
    c0[reservoir_mask] += np.float32(delta * reservoir_weight)
    c0 = np.clip(c0, 0.0, 1.0).astype(np.float32, copy=False)

    init_dir = row_dir / "init"
    init_dir.mkdir(parents=True, exist_ok=True)
    init_path = init_dir / "init_field.npz"
    masks_path = init_dir / "masks.npz"
    np.savez_compressed(init_path, C0=c0)
    np.savez_compressed(masks_path, **{key: val.astype(np.uint8) for key, val in masks.items()})
    sidecar = {
        "schema_name": "P30Step13ReservoirShoulderInitField",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "row_id": row["row_id"],
        "variant": row["variant"],
        "background": background,
        "local_ratio": float(row["ratio"]),
        "foreground_delta": delta,
        "target_region": args.target_region,
        "target_mask_cells": int(target.sum()),
        "buffer_mask_cells": int(buffer_mask.sum()),
        "reservoir_mask_cells": int(reservoir_mask.sum()),
        "support_mask_cells": int(masks["support_mask"].sum()),
        "buffer_delta_multiplier": float(buffer_weight),
        "reservoir_delta_multiplier": float(reservoir_weight),
        "same_mask_scoring_object": "target_mask",
        "buffer_support_counts_as_same_mask_support": False,
        "init_field_npz": _rel(init_path),
        "init_field_sha256": _sha256(init_path),
        "masks_npz": _rel(masks_path),
        "masks_sha256": _sha256(masks_path),
        "C0_min": float(c0.min()),
        "C0_max": float(c0.max()),
        "C0_mean": float(c0.mean()),
        "C0_sum": float(c0.sum()),
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_p29_readiness_claim": True,
        },
    }
    sidecar_path = init_path.with_suffix(".json")
    sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    sidecar["sidecar_path"] = _rel(sidecar_path)
    return sidecar


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_row(row: dict[str, Any], sidecar: dict[str, Any], envelope: dict[str, Any], args: argparse.Namespace, cuda_device: str) -> dict[str, Any]:
    row_dir = _repo_path(args.out_root) / row["row_id"]
    run_dir = row_dir / "run"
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
        str(row["seed"]),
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
    entry = {
        **row,
        "cuda_device": cuda_device,
        "command": cmd,
        "init_sidecar": sidecar["sidecar_path"],
        "init_field": sidecar["init_field_npz"],
        "status": "dry_run" if args.dry_run else "pending",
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


def _mean_bool_downsample(mask: np.ndarray, shape: tuple[int, int]) -> np.ndarray:
    mask = np.asarray(mask).astype(bool)
    if mask.shape == shape:
        return mask
    sy = mask.shape[0] // shape[0]
    sx = mask.shape[1] // shape[1]
    if sy <= 0 or sx <= 0 or mask.shape[0] % shape[0] or mask.shape[1] % shape[1]:
        raise ValueError(f"cannot block-downsample mask {mask.shape} to {shape}")
    return mask.reshape(shape[0], sy, shape[1], sx).mean(axis=(1, 3)) > 0.25


def _safe_mean(arr: np.ndarray, mask: np.ndarray) -> float | None:
    if not np.any(mask):
        return None
    value = float(np.nanmean(arr[mask]))
    return value if np.isfinite(value) else None


def _top10_over_mean(arr: np.ndarray, mask: np.ndarray) -> float | None:
    vals = np.asarray(arr[mask], dtype=np.float64)
    vals = vals[np.isfinite(vals)]
    if vals.size == 0:
        return None
    mean = float(vals.mean())
    if abs(mean) < 1e-12:
        return None
    n = max(1, int(round(vals.size * 0.10)))
    return float(np.partition(vals, vals.size - n)[-n:].mean() / mean)


def _analyze_row(row: dict[str, Any]) -> dict[str, Any]:
    if row.get("status") != "pass" or not row.get("field_dump"):
        return {**row, "analysis_status": "unavailable"}
    field_path = ROOT / str(row["field_dump"])
    sidecar = _load_json(ROOT / str(row["init_sidecar"]))
    masks_path = ROOT / str(sidecar["masks_npz"])
    with np.load(field_path) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
    with np.load(masks_path) as z:
        masks_native = {key: np.asarray(z[key]).astype(bool) for key in z.files}

    # Keep lane classification comparable with the existing P30 Step-5/Step-1G
    # analyzers, which use the first sampled field dump rather than raw C0.
    initial = c[0]
    final = c[-1]
    target = _mean_bool_downsample(masks_native["target_mask"], final.shape)
    buffer_mask = _mean_bool_downsample(masks_native["buffer_mask"], final.shape)
    reservoir_mask = _mean_bool_downsample(masks_native["reservoir_mask"], final.shape)
    support = _mean_bool_downsample(masks_native["support_mask"], final.shape)
    local_null = _mean_bool_downsample(masks_native["local_null_mask"], final.shape)
    near_ring = _dilate(target, 2) & ~target
    far_background = ~(support | near_ring | local_null)

    target_initial = _safe_mean(initial, target)
    target_final = _safe_mean(final, target)
    far_final = _safe_mean(final, far_background)
    near_final = _safe_mean(final, near_ring)
    null_final = _safe_mean(final, local_null)
    buffer_final = _safe_mean(final, buffer_mask)
    reservoir_final = _safe_mean(final, reservoir_mask)
    final_contrast = None if target_final is None or far_final is None else target_final - far_final
    target_retention = None if target_initial in (None, 0.0) or target_final is None else target_final / target_initial
    near_ratio = None if target_final in (None, 0.0) or near_final is None else near_final / target_final
    null_delta = None if target_final is None or null_final is None else target_final - null_final
    buffer_ratio = None if target_final in (None, 0.0) or buffer_final is None else buffer_final / target_final
    reservoir_ratio = None if target_final in (None, 0.0) or reservoir_final is None else reservoir_final / target_final
    lane_metrics = {
        "foreground_contrast_over_background_final": final_contrast,
        "region_retention_ratio": target_retention,
        "near_ring_to_target_final_ratio": near_ratio,
        "target_top10_over_mean_final": _top10_over_mean(final, target),
    }
    lane_class = _classify_lane(lane_metrics)
    return {
        **row,
        "analysis_status": "emitted",
        "target_initial_mean": target_initial,
        "target_final_mean": target_final,
        "target_retention_ratio": target_retention,
        "final_contrast": final_contrast,
        "near_ring_to_target_final_ratio": near_ratio,
        "local_null_final_mean": null_final,
        "target_minus_local_null_final_mean": null_delta,
        "buffer_to_target_final_ratio": buffer_ratio,
        "reservoir_to_target_final_ratio": reservoir_ratio,
        "target_top10_over_mean_final": lane_metrics["target_top10_over_mean_final"],
        "lane_class": lane_class,
        "same_mask_survivable": lane_class == "viable_target_lane",
        "local_null_stronger_than_target": bool(null_delta is not None and null_delta < 0.0),
        "buffer_support_replaces_target_warning": bool(
            (buffer_ratio is not None and buffer_ratio >= 0.90)
            or (reservoir_ratio is not None and reservoir_ratio >= 0.90)
        ),
    }


def _write_manifest(out_root: Path, payload: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step13_run_manifest.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(summary: dict[str, Any], out_root: Path) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step13_reservoir_shoulder_refinement_summary.json"
    summary_md = out_root / "p30_step13_reservoir_shoulder_refinement_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if "step13b" in out_root.name.lower():
        summary_config = ROOT / "experiments/configs/p30_step13b_weak_separated_reservoir_refinement_summary_v1.json"
    elif "step13c" in out_root.name.lower():
        summary_config = ROOT / "experiments/configs/p30_step13c_rescue_on_failure_refinement_summary_v1.json"
    else:
        summary_config = SUMMARY_CONFIG
    summary_config.parent.mkdir(parents=True, exist_ok=True)
    summary_config.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 13 - Reservoir/Shoulder Refinement Probe",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Rows",
        "",
        "| variant | bg | ratio | lane | target_ret | contrast | near/target | target-null | buffer/target | reservoir/target |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in summary["rows"]:
        lines.append(
            f"| {row['variant']} | {row['background']:.3f} | {row['ratio']:.3f} | "
            f"{row.get('lane_class')} | {_fmt(row.get('target_retention_ratio'))} | "
            f"{_fmt(row.get('final_contrast'))} | {_fmt(row.get('near_ring_to_target_final_ratio'))} | "
            f"{_fmt(row.get('target_minus_local_null_final_mean'))} | "
            f"{_fmt(row.get('buffer_to_target_final_ratio'))} | {_fmt(row.get('reservoir_to_target_final_ratio'))} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 13 is an initial design probe.",
            "It does not emit P29 readiness, aftereffect, or learning claims.",
            "Reservoir/buffer support is not counted as same-mask support.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _verdict_for_out_root(out_root: Path) -> str:
    if "step13b" in out_root.name.lower():
        return "weak_separated_reservoir_probe_non_promoting"
    if "step13c" in out_root.name.lower():
        return "rescue_on_failure_refinement_partial_signal_non_promoting"
    return "initial_reservoir_shoulder_probe_emitted_non_promoting"


def _fmt(value: Any) -> str:
    return f"{float(value):.4f}" if isinstance(value, (int, float)) and np.isfinite(float(value)) else "null"


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root).resolve()
    manifest_path = out_root / "p30_step13_run_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        analyzed = [_analyze_row(row) for row in manifest["runs"]]
        same_mask_count = sum(1 for row in analyzed if row.get("same_mask_survivable"))
        local_null_blocked = sum(1 for row in analyzed if row.get("local_null_stronger_than_target"))
        buffer_replacement_warnings = sum(1 for row in analyzed if row.get("buffer_support_replaces_target_warning"))
        summary = {
            "schema_name": "P30Step13ReservoirShoulderRefinementSummary",
            "schema_version": "1.0.0",
            "generated_at_utc": __import__("datetime").datetime.now(__import__("datetime").UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
            "verdict": _verdict_for_out_root(out_root),
            "source_refs": [_rel(manifest_path)],
            "rows": analyzed,
            "aggregate": {
                "row_count": len(analyzed),
                "same_mask_survivable_count": same_mask_count,
                "local_null_stronger_than_target_count": local_null_blocked,
                "buffer_replacement_warning_count": buffer_replacement_warnings,
            },
            "claim_boundary": {
                "no_learning_claim": True,
                "no_aftereffect_claim": True,
                "no_p29_readiness_claim": True,
                "paper_30_design_probe_only": True,
                "buffer_support_not_same_mask_support": True,
            },
        }
        _write_summary(summary, out_root)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    plan = _load_json(_repo_path(args.plan))
    envelope_ids = args.envelopes if args.envelopes is not None else [args.envelope]
    envelopes = {envelope_id: _select_envelope(plan, envelope_id) for envelope_id in envelope_ids}
    seeds = args.seeds if args.seeds is not None else [args.seed]
    landscape_path = _repo_path(args.landscape)
    target, primitive_meta = _region_mask(landscape_path=landscape_path, region_id=args.target_region, ny=args.ny, nx=args.nx)

    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    for variant in args.variants:
        for seed in seeds:
            for envelope_id in envelope_ids:
                masks = build_variant_masks(target, variant)
                envelope_short = _envelope_short(envelope_id)
                for background in args.backgrounds:
                    for ratio in args.ratios:
                        row_id = (
                            f"{variant}__bg{str(background).replace('.', 'p')}__ratio{str(ratio).replace('.', 'p')}"
                            f"__seed{seed}__{envelope_short}"
                        )
                        row = {
                            "row_id": row_id,
                            "variant": variant,
                            "background": float(background),
                            "ratio": float(ratio),
                            "foreground_delta": float(background * ratio),
                            "seed": int(seed),
                            "envelope": envelope_id,
                            "envelope_short": envelope_short,
                            "field_downsample": int(args.field_downsample),
                        }
                        row_dir = out_root / row_id
                        sidecars[row_id] = _write_init(row_dir, row, masks, args)
                        rows.append(row)

    manifest: dict[str, Any] = {
        "schema_name": "P30Step13ReservoirShoulderRefinementManifest",
        "schema_version": "1.0.0",
        "contract_id": CONTRACT_ID,
        "purpose": "Initial reservoir/shoulder design probe for same-mask selected-baffle survivability.",
        "landscape_ref": _rel(landscape_path),
        "target_region": args.target_region,
        "primitive": primitive_meta,
        "runtime": {
            "script": _rel(SIM),
            "nx": int(args.nx),
            "ny": int(args.ny),
            "steps": int(args.steps),
            "field_interval": int(args.field_interval),
            "field_downsample": int(args.field_downsample),
        },
        "same_mask_scoring_object": "target_mask",
        "buffer_support_counts_as_same_mask_support": False,
        "runs": [],
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_p29_readiness_claim": True,
            "paper_30_design_probe_only": True,
        },
    }
    _write_manifest(out_root, manifest)

    assignments = [
        (row, envelopes[str(row["envelope"])], args.cuda_devices[index % len(args.cuda_devices)])
        for index, row in enumerate(rows)
    ]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = []
        for row, envelope, cuda in assignments:
            iterator.append(_run_row(row, sidecars[row["row_id"]], envelope, args, cuda))
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], envelope, args, cuda): row["row_id"]
                for row, envelope, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
                _write_manifest(out_root, manifest)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
        iterator = []

    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    _write_manifest(out_root, manifest)

    analyzed = [_analyze_row(row) for row in manifest["runs"]]
    same_mask_count = sum(1 for row in analyzed if row.get("same_mask_survivable"))
    local_null_blocked = sum(1 for row in analyzed if row.get("local_null_stronger_than_target"))
    buffer_replacement_warnings = sum(1 for row in analyzed if row.get("buffer_support_replaces_target_warning"))
    summary = {
        "schema_name": "P30Step13ReservoirShoulderRefinementSummary",
        "schema_version": "1.0.0",
        "generated_at_utc": __import__("datetime").datetime.now(__import__("datetime").UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": _verdict_for_out_root(out_root),
        "source_refs": [_rel(out_root / "p30_step13_run_manifest.json")],
        "rows": analyzed,
        "aggregate": {
            "row_count": len(analyzed),
            "same_mask_survivable_count": same_mask_count,
            "local_null_stronger_than_target_count": local_null_blocked,
            "buffer_replacement_warning_count": buffer_replacement_warnings,
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_p29_readiness_claim": True,
            "paper_30_design_probe_only": True,
            "buffer_support_not_same_mask_support": True,
        },
    }
    _write_summary(summary, out_root)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
