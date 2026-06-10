#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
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

from p30_build_step1g_operating_map import _analyze_run, _counts, _load_json


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"
RUNNER = ROOT / "experiments/scripts/p30_run_step1b_background_coherence.py"
OUT_ROOT = ROOT / "outputs/p30/step25-e4-slow-adaptive-operating-map-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step25_e4_slow_adaptive_operating_map_v1.json"

ENVELOPE = "E4_p21e_adaptive_homeostat_i50_counterexample"
SEEDS = [2701, 2702, 2703]
BACKGROUND_VALUES = [0.20, 0.25, 0.30, 0.35, 0.45]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 25 E4 slow-adaptive operating-map search.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--backgrounds", nargs="+", type=float, default=BACKGROUND_VALUES)
    parser.add_argument("--seeds", nargs="+", type=int, default=SEEDS)
    parser.add_argument("--ratio", type=float, default=0.10)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _safe_float_label(value: float) -> str:
    return f"{value:.3f}".rstrip("0").rstrip(".").replace(".", "p")


def _setting_id(background: float, ratio: float) -> str:
    return f"e4_bg{_safe_float_label(background)}_ratio{_safe_float_label(ratio)}"


def _row_id(background: float, ratio: float, seed: int) -> str:
    return f"{_setting_id(background, ratio)}__seed{seed}"


def _run_one(row: dict[str, Any], cuda_device: str, args: argparse.Namespace) -> dict[str, Any]:
    row_dir = args.out_root / row["row_id"]
    foreground_delta = float(row["background"] * args.ratio)
    cmd = [
        str(PYTHON),
        str(RUNNER),
        "--out-root",
        str(row_dir),
        "--nx",
        "512",
        "--ny",
        "512",
        "--steps",
        str(args.steps),
        "--seed",
        str(row["seed"]),
        "--envelope",
        ENVELOPE,
        "--foreground-delta",
        str(foreground_delta),
        "--matched-background",
        str(row["background"]),
        "--high-background",
        str(row["background"]),
        "--regimes",
        "B1_matched_background",
        "--cuda-devices",
        cuda_device,
        "--max-workers",
        "1",
        "--field-interval",
        str(args.field_interval),
        "--field-downsample",
        str(args.field_downsample),
        "--allow-overwrite",
    ]
    entry = {
        **row,
        "foreground_delta": foreground_delta,
        "cuda_device": cuda_device,
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry
    log_path = row_dir / "step25_runner.log"
    row_dir.mkdir(parents=True, exist_ok=True)
    start = time.time()
    env = os.environ.copy()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    manifest_path = row_dir / "p30_step1b_run_manifest.json"
    field_dump = None
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            runs = manifest.get("runs") or []
            if runs and isinstance(runs[0], dict):
                field_dump = runs[0].get("field_dump")
        except json.JSONDecodeError:
            field_dump = None
    return {
        **entry,
        "returncode": int(proc.returncode),
        "status": "pass" if proc.returncode == 0 else "fail",
        "wall_seconds": round(time.time() - start, 3),
        "row_dir": _rel(row_dir),
        "log_path": _rel(log_path),
        "manifest_path": _rel(manifest_path) if manifest_path.exists() else None,
        "field_dump": field_dump,
    }


def _write_manifest(out_root: Path, rows: list[dict[str, Any]]) -> None:
    payload = {
        "schema_name": "P30Step25E4SlowAdaptiveOperatingMapManifest",
        "schema_version": "1.0.0",
        "envelope_regime": "adaptive_slow_design",
        "envelope": ENVELOPE,
        "rows": rows,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_envelope_design_regime": True,
            "no_p29_readiness_claim": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
        },
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step25_e4_slow_adaptive_operating_map_manifest.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _analyze(out_root: Path) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    for manifest_path in sorted(out_root.glob("*/p30_step1b_run_manifest.json")):
        manifest = _load_json(manifest_path)
        row_root = manifest_path.parent
        for run in manifest.get("runs", []):
            analyzed = _analyze_run(row_root, manifest, run)
            if analyzed is None:
                continue
            parts = row_root.name.split("__")
            analyzed["step25_row_id"] = row_root.name
            analyzed["setting_id"] = parts[0] if parts else row_root.name
            analyzed["seed"] = next((int(p[4:]) for p in parts if p.startswith("seed")), None)
            analyzed["envelope_short"] = "e4"
            analyzed["envelope_regime"] = "adaptive_slow_design"
            rows.append(analyzed)
    rows.sort(key=lambda row: (row["setting_id"], int(row.get("seed") or 0)))
    by_setting: dict[str, Any] = {}
    for setting in sorted({row["setting_id"] for row in rows}):
        selected = [row for row in rows if row["setting_id"] == setting]
        by_setting[setting] = {
            "n": len(selected),
            "background": selected[0]["background_value"] if selected else None,
            "foreground_delta": selected[0]["foreground_delta"] if selected else None,
            "positive_final_contrast_count": sum(1 for row in selected if row["final_contrast"] > 0.0),
            "viable_target_lane_count": sum(1 for row in selected if row["lane_class"] == "viable_target_lane"),
            "migrating_count": sum(1 for row in selected if row["lane_class"] == "spill_or_background_lane_competition"),
            "lane_class_counts": _counts(selected, "lane_class"),
            "mean_final_contrast": float(np.mean([row["final_contrast"] for row in selected])) if selected else None,
            "mean_target_retention": float(np.mean([row["target_retention_ratio"] for row in selected])) if selected else None,
            "mean_near_ring_to_target_final_ratio": float(np.mean([row["near_ring_to_target_final_ratio"] for row in selected])) if selected else None,
        }
    viable_rank = sorted(
        by_setting.items(),
        key=lambda item: (
            item[1]["viable_target_lane_count"],
            item[1]["positive_final_contrast_count"],
            -(item[1]["mean_near_ring_to_target_final_ratio"] or 999.0),
            item[1]["mean_final_contrast"] or -999.0,
        ),
        reverse=True,
    )
    recommended = viable_rank[0][0] if viable_rank else None
    return {
        "schema_name": "P30Step25E4SlowAdaptiveOperatingMapSummary",
        "schema_version": "1.0.0",
        "verdict": "e4_slow_adaptive_operating_map_emitted_non_promoting",
        "envelope_regime": "adaptive_slow_design",
        "envelope": ENVELOPE,
        "rows": rows,
        "by_setting": by_setting,
        "recommended_step26_setting": recommended,
        "claim_boundary": {
            "paper_30_ecology_only": True,
            "single_envelope_design_regime": True,
            "no_p29_readiness_claim": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
            "no_landscape_readiness_claim": True,
        },
    }


def _fmt(value: Any) -> str:
    if isinstance(value, (int, float)) and np.isfinite(float(value)):
        return f"{float(value):.6f}"
    return "null"


def _write_summary(out_root: Path, summary: dict[str, Any]) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    summary_json = out_root / "p30_step25_e4_slow_adaptive_operating_map_summary.json"
    summary_md = out_root / "p30_step25_e4_slow_adaptive_operating_map_summary.md"
    summary_json.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 25 - E4 Slow-Adaptive Operating Map",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Setting Summary",
        "",
        "| setting | n | viable lanes | positive contrast | migrating | mean target retention | mean contrast | mean near/target |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for setting, item in summary["by_setting"].items():
        lines.append(
            f"| {setting} | {item['n']} | {item['viable_target_lane_count']} | "
            f"{item['positive_final_contrast_count']} | {item['migrating_count']} | "
            f"{_fmt(item['mean_target_retention'])} | {_fmt(item['mean_final_contrast'])} | "
            f"{_fmt(item['mean_near_ring_to_target_final_ratio'])} |"
        )
    lines.extend(
        [
            "",
            "## Recommended Step 26 Setting",
            "",
            "```text",
            str(summary["recommended_step26_setting"]),
            "```",
            "",
            "## Rows",
            "",
            "| row | seed | background | target retention | contrast | near/target | lane |",
            "|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for row in summary["rows"]:
        lines.append(
            f"| {row['step25_row_id']} | {row.get('seed')} | {_fmt(row['background_value'])} | "
            f"{_fmt(row['target_retention_ratio'])} | {_fmt(row['final_contrast'])} | "
            f"{_fmt(row['near_ring_to_target_final_ratio'])} | {row['lane_class']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 25 is E4 slow-adaptive design-regime ecology evidence only.",
            "It emits no P29 readiness, aftereffect, learning, or landscape-readiness claim.",
            "```",
        ]
    )
    summary_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if args.analyze_only:
        _write_summary(out_root, _analyze(out_root))
        return 0
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    rows = [
        {
            "row_id": _row_id(background, args.ratio, seed),
            "setting_id": _setting_id(background, args.ratio),
            "background": float(background),
            "seed": int(seed),
            "ratio": float(args.ratio),
            "envelope": ENVELOPE,
            "envelope_regime": "adaptive_slow_design",
        }
        for background in args.backgrounds
        for seed in args.seeds
    ]
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        iterator = [_run_one(row, cuda, args) for row, cuda in assignments]
    else:
        iterator = []
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {executor.submit(_run_one, row, cuda, args): row["row_id"] for row, cuda in assignments}
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                results.sort(key=lambda item: (item["setting_id"], item["seed"]))
                _write_manifest(out_root, results)
                print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    for result in iterator:
        results.append(result)
        print(f"[{result['status'].upper()}] {result['row_id']}")
    results.sort(key=lambda item: (item["setting_id"], item["seed"]))
    _write_manifest(out_root, results)
    if not args.dry_run:
        _write_summary(out_root, _analyze(out_root))
    failed = [row for row in results if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
