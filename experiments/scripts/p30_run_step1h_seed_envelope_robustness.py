#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"
RUNNER = ROOT / "experiments/scripts/p30_run_step1b_background_coherence.py"
OUT_ROOT = ROOT / "outputs/p30/step1h-seed-envelope-robustness-v1"

ENVELOPES = [
    "E0_p26g_fixed_baseline",
    "E1_p21e_dt_drop_adaptive_homeostat_i3",
    "E2_adaptive_i3_homeostat_off",
    "E3_fixed_domain_homeostat_on",
    "E4_p21e_adaptive_homeostat_i50_counterexample",
]
SEEDS = [2701, 2702, 2703]
SETTINGS = [
    {
        "setting_id": "good_middle_bg0p25_ratio0p10",
        "background": 0.25,
        "foreground_delta": 0.025,
        "expected_role": "selected_shape_good_middle_candidate",
    },
    {
        "setting_id": "suppression_bg0p45_ratio0p10",
        "background": 0.45,
        "foreground_delta": 0.045,
        "expected_role": "suppression_failure_comparator",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 1H selected-shape seed/envelope robustness panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _row_id(setting: dict[str, Any], seed: int, envelope: str) -> str:
    short_env = envelope.split("_", 1)[0].lower()
    return f"{setting['setting_id']}__seed{seed}__{short_env}"


def _run_one(row: dict[str, Any], cuda_device: str, args: argparse.Namespace) -> dict[str, Any]:
    row_dir = args.out_root / row["row_id"]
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
        row["envelope"],
        "--foreground-delta",
        str(row["foreground_delta"]),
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
    log_path = row_dir / "step1h_runner.log"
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
        **row,
        "cuda_device": cuda_device,
        "returncode": int(proc.returncode),
        "status": "pass" if proc.returncode == 0 else "fail",
        "wall_seconds": round(time.time() - start, 3),
        "row_dir": _rel(row_dir),
        "log_path": _rel(log_path),
        "manifest_path": _rel(manifest_path) if manifest_path.exists() else None,
        "field_dump": field_dump,
    }


def _run_rows(args: argparse.Namespace) -> list[dict[str, Any]]:
    rows = []
    for setting in SETTINGS:
        for seed in SEEDS:
            for envelope in ENVELOPES:
                rows.append(
                    {
                        "row_id": _row_id(setting, seed, envelope),
                        "setting_id": setting["setting_id"],
                        "expected_role": setting["expected_role"],
                        "background": setting["background"],
                        "foreground_delta": setting["foreground_delta"],
                        "seed": seed,
                        "envelope": envelope,
                    }
                )
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {executor.submit(_run_one, row, cuda, args): row["row_id"] for row, cuda in assignments}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            results.sort(key=lambda r: (r["setting_id"], r["seed"], r["envelope"]))
            _write_manifest(args.out_root, results)
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result['cuda_device']} wall={result['wall_seconds']}"
            )
    return results


def _write_manifest(out_root: Path, results: list[dict[str, Any]]) -> None:
    payload = {
        "schema_name": "P30Step1HSeedEnvelopeRobustnessManifest",
        "schema_version": "1.0.0",
        "scope": "selected_baffle_good_middle_vs_suppression_seed_envelope_panel",
        "rows": results,
        "claim_boundary": {
            "selected_shape_only": True,
            "no_cross_landscape_prediction": True,
            "no_final_design_rule": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
        },
    }
    out_root.mkdir(parents=True, exist_ok=True)
    (out_root / "p30_step1h_run_manifest.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _build_summary(out_root: Path) -> None:
    from p30_build_step1g_operating_map import _analyze_run, _counts, _load_json

    rows = []
    for manifest_path in sorted(out_root.glob("*/p30_step1b_run_manifest.json")):
        manifest = _load_json(manifest_path)
        row_root = manifest_path.parent
        for run in manifest.get("runs", []):
            analyzed = _analyze_run(row_root, manifest, run)
            if analyzed is None:
                continue
            parts = row_root.name.split("__")
            analyzed["step1h_row_id"] = row_root.name
            analyzed["setting_id"] = parts[0] if parts else row_root.name
            analyzed["seed"] = next((int(p[4:]) for p in parts if p.startswith("seed")), None)
            analyzed["envelope_short"] = parts[-1] if parts else None
            rows.append(analyzed)

    rows.sort(key=lambda r: (r["setting_id"], r.get("seed") or 0, str(r.get("envelope_short"))))
    by_setting: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_setting.setdefault(row["setting_id"], []).append(row)
    setting_summary = {}
    for setting, setting_rows in by_setting.items():
        positive = sum(1 for row in setting_rows if row["final_contrast"] > 0)
        viable = sum(1 for row in setting_rows if row["lane_class"] == "viable_target_lane")
        suppressed = sum(1 for row in setting_rows if row["lane_class"] == "suppression_or_contrast_reversal")
        setting_summary[setting] = {
            "n": len(setting_rows),
            "positive_final_contrast_count": positive,
            "viable_target_lane_count": viable,
            "suppression_or_reversal_count": suppressed,
            "lane_class_counts": _counts(setting_rows, "lane_class"),
            "mean_final_contrast": sum(float(r["final_contrast"]) for r in setting_rows) / len(setting_rows)
            if setting_rows
            else None,
            "mean_target_retention": sum(float(r["target_retention_ratio"]) for r in setting_rows) / len(setting_rows)
            if setting_rows
            else None,
        }
    payload = {
        "schema_name": "P30Step1HSeedEnvelopeRobustnessSummary",
        "schema_version": "1.0.0",
        "rows": rows,
        "setting_summary": setting_summary,
        "claim_boundary": {
            "selected_shape_only": True,
            "no_cross_landscape_prediction": True,
            "no_final_design_rule": True,
            "no_aftereffect_claim": True,
            "no_learning_claim": True,
        },
    }
    summary_json = out_root / "p30_step1h_seed_envelope_robustness_summary.json"
    summary_json.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 1H - Seed/Envelope Robustness Summary",
        "",
        "Date: 2026-05-19",
        "",
        "## Purpose",
        "",
        "Validate the selected-shape good-middle prior against seed and envelope variation, with a suppression comparator.",
        "",
        "## Setting Summary",
        "",
        "| setting | n | positive contrast | viable lanes | suppression/reversal | mean contrast | mean target ret |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for setting, item in sorted(setting_summary.items()):
        lines.append(
            f"| {setting} | {item['n']} | {item['positive_final_contrast_count']} | "
            f"{item['viable_target_lane_count']} | {item['suppression_or_reversal_count']} | "
            f"{item['mean_final_contrast']:.5f} | {item['mean_target_retention']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Row Details",
            "",
            "| setting | seed | env | target ret | final contrast | near/target | lane |",
            "|---|---:|---|---:|---:|---:|---|",
        ]
    )
    for row in rows:
        near = row.get("near_ring_to_target_final_ratio")
        lines.append(
            f"| {row['setting_id']} | {row.get('seed')} | {row.get('envelope_short')} | "
            f"{row['target_retention_ratio']:.3f} | {row['final_contrast']:.5f} | "
            f"{near:.3f} | {row['lane_class']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "Selected baffle only. No cross-landscape prediction, final design rule, aftereffect claim, or learning claim.",
            "",
        ]
    )
    (out_root / "p30_step1h_seed_envelope_robustness_summary.md").write_text(
        "\n".join(lines),
        encoding="utf-8",
    )


def main() -> int:
    args = _parse_args()
    args.out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if args.out_root.exists() and any(args.out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{args.out_root} is not empty; pass --allow-overwrite")
    args.out_root.mkdir(parents=True, exist_ok=True)
    results = _run_rows(args)
    _write_manifest(args.out_root, results)
    _build_summary(args.out_root)
    failed = [row for row in results if row["status"] == "fail"]
    print(f"completed={len(results)} failed={len(failed)}")
    print(_rel(args.out_root / "p30_step1h_seed_envelope_robustness_summary.md"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
