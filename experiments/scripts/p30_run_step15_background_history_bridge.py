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
from p30_run_step13_reservoir_shoulder_refinement import (  # noqa: E402
    _dilate,
    _mean_bool_downsample,
    _safe_mean,
)


PYTHON = ROOT / "venv/bin/python"
OUT_ROOT = ROOT / "outputs/p30/step15-background-history-bridge-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step15_background_history_bridge_summary_v1.json"
P29_POCKET_MASK = ROOT / (
    "outputs/p29/step20-evolved-pocket-support-v1/seed2703/step16-pocket-map/masks/"
    "curvature_strength_weighted_load__13E.1_fixed_absolute__east_organelle_pressure_baffle__S3__dynamic_top10.npz"
)
P29_S3_C = ROOT / (
    "outputs/p29/step20-evolved-pocket-support-v1/seed2703/13e1_curvature_fixed/P_at_S3/native_c_checkpoints/"
    "v22-v22-seed-2703-nx-512-ny-512-steps-600/"
    "p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2703-step600-declared_checkpoint-eeb66041.npz"
)


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 15 P29/P30 background-history bridge probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--landscape", type=Path, default=DEFAULT_LANDSCAPE)
    parser.add_argument("--target-region", default="east_organelle_pressure_baffle")
    parser.add_argument("--pocket-mask", type=Path, default=P29_POCKET_MASK)
    parser.add_argument("--p29-history-c", type=Path, default=P29_S3_C)
    parser.add_argument("--background", type=float, default=0.25)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--seed", type=int, default=2703)
    parser.add_argument("--envelope", default="E1_p21e_dt_drop_adaptive_homeostat_i3")
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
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


def _load_npz_array(path: Path, key: str) -> np.ndarray:
    with np.load(path) as z:
        return np.asarray(z[key])


def _write_npz(path: Path, **arrays: np.ndarray) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)
    return _sha256(path)


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _make_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    out_root = _repo_path(args.out_root)
    target, _ = _region_mask(
        landscape_path=_repo_path(args.landscape),
        region_id=args.target_region,
        ny=args.ny,
        nx=args.nx,
    )
    pocket = _load_npz_array(_repo_path(args.pocket_mask), "mask").astype(bool)
    p29_c = _load_npz_array(_repo_path(args.p29_history_c), "C0").astype(np.float32)
    if target.shape != pocket.shape or target.shape != p29_c.shape:
        raise ValueError(f"shape mismatch target={target.shape} pocket={pocket.shape} p29_c={p29_c.shape}")
    delta = float(args.background * args.ratio)
    row_specs = [
        {
            "row_id": "15A_p30_bg0p25_authored_mask",
            "bridge_direction": "15A_p30_background_on_p29_mask",
            "mask_kind": "authored_scaffold",
            "analysis_mask": target,
            "c0": np.clip(np.full(target.shape, args.background, dtype=np.float32) + target.astype(np.float32) * delta, 0.0, 1.0),
        },
        {
            "row_id": "15A_p30_bg0p25_evolved_pocket",
            "bridge_direction": "15A_p30_background_on_p29_mask",
            "mask_kind": "evolved_pocket",
            "analysis_mask": pocket,
            "c0": np.clip(np.full(target.shape, args.background, dtype=np.float32) + pocket.astype(np.float32) * delta, 0.0, 1.0),
        },
        {
            "row_id": "15B_p29_history_raw_evolved_pocket",
            "bridge_direction": "15B_p29_history_controlled_background",
            "mask_kind": "evolved_pocket",
            "analysis_mask": pocket,
            "c0": np.clip(p29_c, 0.0, 1.0).astype(np.float32),
        },
        {
            "row_id": "15B_p29_history_bg0p25_floor_evolved_pocket",
            "bridge_direction": "15B_p29_history_controlled_background",
            "mask_kind": "evolved_pocket",
            "analysis_mask": pocket,
            "c0": np.maximum(np.clip(p29_c, 0.0, 1.0), np.float32(args.background)).astype(np.float32),
        },
    ]
    rows: list[dict[str, Any]] = []
    sidecars: dict[str, dict[str, Any]] = {}
    for spec in row_specs:
        row_dir = out_root / spec["row_id"] / "init"
        init_path = row_dir / "init_field.npz"
        masks_path = row_dir / "masks.npz"
        c0 = spec.pop("c0")
        analysis_mask = spec.pop("analysis_mask").astype(bool)
        near_ring = _dilate(analysis_mask, 2) & ~analysis_mask
        _write_npz(init_path, C0=c0)
        _write_npz(masks_path, analysis_mask=analysis_mask.astype(np.uint8), near_ring_mask=near_ring.astype(np.uint8))
        sidecar = {
            "schema_name": "P30Step15BackgroundHistoryBridgeInitField",
            "schema_version": "1.0.0",
            "row_id": spec["row_id"],
            "bridge_direction": spec["bridge_direction"],
            "mask_kind": spec["mask_kind"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": _sha256(init_path),
            "masks_npz": _rel(masks_path),
            "masks_sha256": _sha256(masks_path),
            "background": float(args.background),
            "ratio": float(args.ratio),
            "foreground_delta": delta,
            "p29_pocket_mask_ref": _rel(_repo_path(args.pocket_mask)),
            "p29_history_c_ref": _rel(_repo_path(args.p29_history_c)),
            "C0_min": float(c0.min()),
            "C0_max": float(c0.max()),
            "C0_mean": float(c0.mean()),
            "C0_sum": float(c0.sum()),
        }
        sidecar_path = init_path.with_suffix(".json")
        sidecar_path.write_text(json.dumps(sidecar, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        sidecar["sidecar_path"] = _rel(sidecar_path)
        row = {
            **spec,
            "seed": int(args.seed),
            "envelope": args.envelope,
            "background": float(args.background),
            "ratio": float(args.ratio),
            "field_downsample": int(args.field_downsample),
        }
        rows.append(row)
        sidecars[row["row_id"]] = sidecar
    return rows, sidecars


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


def _mean_series(c: np.ndarray, mask: np.ndarray) -> np.ndarray:
    if not np.any(mask):
        return np.full(c.shape[0], np.nan, dtype=np.float64)
    return np.asarray([np.nanmean(frame[mask]) for frame in c], dtype=np.float64)


def _top_fraction_series(c: np.ndarray, mask: np.ndarray, fraction: float = 0.01) -> np.ndarray:
    out = []
    n = max(1, int(round(c.shape[1] * c.shape[2] * fraction)))
    flat_mask = mask.ravel().astype(bool)
    for frame in c:
        flat = frame.ravel()
        threshold = np.partition(flat, flat.size - n)[flat.size - n]
        top = flat >= threshold
        out.append(float(np.count_nonzero(top & flat_mask) / max(np.count_nonzero(top), 1)))
    return np.asarray(out, dtype=np.float64)


def _classify(row: dict[str, Any]) -> str:
    top_delta = float(row["top1pct_mask_fraction_delta"])
    near_delta = float(row["near_to_mask_ratio_delta"])
    mask_delta = float(row["mask_mean_delta"])
    if top_delta > 0.02 and near_delta <= 0.0:
        return "pocket_contraction"
    if mask_delta > 0.02 and abs(top_delta) <= 0.005 and near_delta <= 0.0:
        return "broad_mask_growth_without_contraction"
    if mask_delta > 0.005 and near_delta < -0.02:
        return "redistributive_lane_rescue"
    if mask_delta < -0.00001 and (near_delta > 0.20 or top_delta < -0.02):
        return "pocket_depletion_or_spill"
    if mask_delta < -0.005 and near_delta > 0.02:
        return "reservoir_or_background_takeover"
    return "neutral_or_inert"


def _analyze_row(run: dict[str, Any]) -> dict[str, Any]:
    if run.get("status") != "pass" or not run.get("field_dump"):
        return {**run, "analysis_status": "unavailable"}
    sidecar = _load_json(ROOT / str(run["init_sidecar"]))
    with np.load(ROOT / str(run["field_dump"])) as z:
        c = np.asarray(z["post_core_pre_closure__C_field"], dtype=np.float64)
        steps = [int(step) for step in np.asarray(z["post_core_pre_closure__C_field__steps"]).tolist()]
    with np.load(ROOT / str(sidecar["masks_npz"])) as z:
        native_mask = np.asarray(z["analysis_mask"]).astype(bool)
        native_near = np.asarray(z["near_ring_mask"]).astype(bool)
    mask = _mean_bool_downsample(native_mask, c.shape[1:])
    near = _mean_bool_downsample(native_near, c.shape[1:])
    mask_mean = _mean_series(c, mask)
    near_mean = _mean_series(c, near)
    top_fraction = _top_fraction_series(c, mask)
    near_ratio = near_mean / np.maximum(mask_mean, 1e-12)
    row = {
        **run,
        "analysis_status": "emitted",
        "sampled_steps": steps,
        "mask_mean_initial": float(mask_mean[0]),
        "mask_mean_final": float(mask_mean[-1]),
        "mask_mean_delta": float(mask_mean[-1] - mask_mean[0]),
        "mask_retention_ratio": float(mask_mean[-1] / max(mask_mean[0], 1e-12)),
        "near_to_mask_ratio_initial": float(near_ratio[0]),
        "near_to_mask_ratio_final": float(near_ratio[-1]),
        "near_to_mask_ratio_delta": float(near_ratio[-1] - near_ratio[0]),
        "top1pct_mask_fraction_initial": float(top_fraction[0]),
        "top1pct_mask_fraction_final": float(top_fraction[-1]),
        "top1pct_mask_fraction_delta": float(top_fraction[-1] - top_fraction[0]),
        "mask_mean_series": [float(v) for v in mask_mean],
        "near_to_mask_ratio_series": [float(v) for v in near_ratio],
        "top1pct_mask_fraction_series": [float(v) for v in top_fraction],
    }
    row["bridge_outcome_class"] = _classify(row)
    return row


def _write_manifest(out_root: Path, payload: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step15_background_history_bridge_manifest.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step15_background_history_bridge_summary.json"
    summary_md = out_root / "p30_step15_background_history_bridge_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 15 - P29/P30 Background-History Bridge",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Rows",
        "",
        "| row | direction | mask | class | mask_delta | near_ratio_delta | top1pct_delta |",
        "|---|---|---|---|---:|---:|---:|",
    ]
    for row in summary["rows"]:
        mask_delta = row.get("mask_mean_delta")
        near_delta = row.get("near_to_mask_ratio_delta")
        top_delta = row.get("top1pct_mask_fraction_delta")
        lines.append(
            f"| {row['row_id']} | {row['bridge_direction']} | {row['mask_kind']} | {row.get('bridge_outcome_class')} | "
            f"{_fmt(mask_delta)} | {_fmt(near_delta)} | {_fmt(top_delta)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 15 is a mechanism bridge only.",
            "It does not emit P29 learning claims or P30 landscape-readiness claims.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / "p30_step15_background_history_bridge_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        rows = [_analyze_row(row) for row in manifest["runs"]]
        summary = _summary_from_rows(rows, manifest_path)
        _write_summary(out_root, summary)
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    plan = _load_json(_repo_path(args.plan))
    envelope = _select_envelope(plan, args.envelope)
    rows, sidecars = _make_rows(args)
    manifest: dict[str, Any] = {
        "schema_name": "P30Step15BackgroundHistoryBridgeManifest",
        "schema_version": "1.0.0",
        "purpose": "Two-way P29/P30 background-history mechanism bridge.",
        "runs": [],
        "claim_boundary": {
            "mechanism_bridge_only": True,
            "no_p29_learning_claim": True,
            "no_p30_readiness_claim": True,
        },
    }
    _write_manifest(out_root, manifest)
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_row(row, sidecars[row["row_id"]], envelope, args, cuda) for row, cuda in assignments]
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(_run_row, row, sidecars[row["row_id"]], envelope, args, cuda): row["row_id"]
                for row, cuda in assignments
            }
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
                _write_manifest(out_root, manifest)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    _write_manifest(out_root, manifest)
    analyzed = [_analyze_row(row) for row in manifest["runs"]]
    summary = _summary_from_rows(analyzed, out_root / "p30_step15_background_history_bridge_manifest.json")
    _write_summary(out_root, summary)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


def _summary_from_rows(rows: list[dict[str, Any]], manifest_path: Path) -> dict[str, Any]:
    classes: dict[str, int] = {}
    for row in rows:
        klass = str(row.get("bridge_outcome_class"))
        classes[klass] = classes.get(klass, 0) + 1
    return {
        "schema_name": "P30Step15BackgroundHistoryBridgeSummary",
        "schema_version": "1.0.0",
        "verdict": "background_history_bridge_emitted_non_promoting",
        "source_refs": [_rel(manifest_path)],
        "rows": rows,
        "aggregate": {
            "row_count": len(rows),
            "bridge_outcome_class_counts": dict(sorted(classes.items())),
        },
        "claim_boundary": {
            "mechanism_bridge_only": True,
            "no_p29_learning_claim": True,
            "no_p30_readiness_claim": True,
        },
    }


if __name__ == "__main__":
    raise SystemExit(main())
