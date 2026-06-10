#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
PYTHON = ROOT / "venv" / "bin" / "python"

LANES = {
    "control": {
        "lane_id": "p26_cell_1_control_lane",
        "field_subdir": "control",
        "packet_slug": "cell1",
    },
    "positive": {
        "lane_id": "p26_spindle_transfer_mediation_lane",
        "field_subdir": "positive",
        "packet_slug": "spindle_transfer_mediation",
    },
    "holdout": {
        "lane_id": "p26_spindle_center_coupling_blocked_lane",
        "field_subdir": "holdout",
        "packet_slug": "spindle_center_coupling_blocked",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the P26 Step-18 same-seed/replicate envelope campaign.")
    parser.add_argument("--out-root", type=Path, default=Path("outputs/p26/step18-envelope-campaign-v1"))
    parser.add_argument("--field-root", type=Path, default=Path("outputs/p26/step18-fields-512"))
    parser.add_argument("--packet-prefix", default="p26_step18")
    parser.add_argument("--control-packet-slug", default=LANES["control"]["packet_slug"])
    parser.add_argument("--positive-packet-slug", default=LANES["positive"]["packet_slug"])
    parser.add_argument("--holdout-packet-slug", default=LANES["holdout"]["packet_slug"])
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--lanes", nargs="+", choices=sorted(LANES), default=["control", "positive", "holdout"])
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--appendix-c-event-regime-label", default="routeb_legible_split_support")
    parser.add_argument("--appendix-c-action-policy-id", default="p26_appendix_c_action_policy_spindle_seedable_v1")
    parser.add_argument(
        "--appendix-c-action-policy-path",
        default="experiments/policies/p26/appendix_c/p26_appendix_c_action_policy_spindle_seedable_v1.json",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-policy-id",
        default="p26_appendix_c_instrumentation_policy_spindle_validation_v1",
    )
    parser.add_argument(
        "--appendix-c-instrumentation-policy-path",
        default="experiments/policies/p26/appendix_c/p26_appendix_c_instrumentation_policy_spindle_validation_v1.json",
    )
    parser.add_argument("--appendix-c-split-policy-id", default="p26_appendix_c_split_execution_policy_spindle_v1")
    parser.add_argument(
        "--appendix-c-split-policy-path",
        default="experiments/policies/p26/appendix_c/p26_appendix_c_split_execution_policy_spindle_v1.json",
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _lane_config(lane_name: str, args: argparse.Namespace) -> dict[str, str]:
    lane = LANES[lane_name]
    slug = getattr(args, f"{lane_name}_packet_slug")
    return {
        "lane_id": lane["lane_id"],
        "init_field": str(args.field_root / lane["field_subdir"] / "init_field.npz"),
        "packet_id": f"{args.packet_prefix}::{lane_name}::{slug}",
    }


def _command(*, lane_name: str, lane: dict[str, str], seed: int, args: argparse.Namespace, run_dir: Path) -> list[str]:
    telemetry_dir = run_dir / "telemetry"
    return [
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
        str(seed),
        "--storage-mode",
        "memory",
        "--snapshot-interval",
        "50",
        "--closure-mode",
        "soft",
        "--nonlocal-mode",
        "on",
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--domain-mode",
        "fixed",
        "--homeostat-mode",
        "off",
        "--init-mode",
        "field",
        "--init-field",
        lane["init_field"],
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
        "--normal-form-witness-enabled",
        "--normal-form-witness-policy-id",
        "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
        "--normal-form-witness-every-n-steps",
        "10",
        "--v-guard-claim-gate-enabled",
        "--appendix-c-event-enabled",
        "--appendix-c-event-regime-label",
        args.appendix_c_event_regime_label,
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        args.appendix_c_action_policy_id,
        "--appendix-c-action-policy-path",
        args.appendix_c_action_policy_path,
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        args.appendix_c_instrumentation_policy_id,
        "--appendix-c-instrumentation-policy-path",
        args.appendix_c_instrumentation_policy_path,
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        args.appendix_c_split_policy_id,
        "--appendix-c-split-policy-path",
        args.appendix_c_split_policy_path,
        "--appendix-c-action-packet-id",
        lane["packet_id"],
        "--appendix-c-split-packet-id",
        lane["packet_id"],
        "--video-out",
        str(run_dir / f"{lane_name}-seed-{seed}.mp4"),
    ]


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return str(matches[-1].relative_to(ROOT)) if matches else None


def _env_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _run_one(*, out_root: Path, seed: int, lane_name: str, args: argparse.Namespace, cuda_device: str) -> dict[str, Any]:
    lane = _lane_config(lane_name, args)
    run_id = f"{lane_name}-seed-{seed}"
    run_dir = out_root / run_id
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = _command(lane_name=lane_name, lane=lane, seed=seed, args=args, run_dir=run_dir)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p26-step18"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": "4",
            "RC_READBACK_FIELD_INTERVAL": "10",
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_TELEMETRY_BASE_DIR": _env_path(telemetry_dir),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
    entry: dict[str, Any] = {
        "run_id": run_id,
        "lane_name": lane_name,
        "lane_id": lane["lane_id"],
        "seed": seed,
        "packet_id": lane["packet_id"],
        "init_field": lane["init_field"],
        "command": cmd,
        "cuda_device": cuda_device,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry

    start = time.time()
    log_path = run_dir / "simulation.log"
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry["returncode"] = proc.returncode
    entry["wall_seconds"] = round(time.time() - start, 3)
    entry["log_path"] = str(log_path.relative_to(ROOT))
    entry["hook_stream"] = _latest(telemetry_dir, "*.jsonl")
    entry["field_dump"] = _latest(telemetry_dir, "*.fields.npz")
    entry["status"] = "pass" if proc.returncode == 0 else "fail"
    return entry


def main() -> int:
    args = _parse_args()
    if args.max_workers < 1:
        raise ValueError("--max-workers must be >= 1")
    out_root = (ROOT / args.out_root).resolve() if not args.out_root.is_absolute() else args.out_root
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {
        "schema_name": "P26Step18EnvelopeCampaignManifest",
        "schema_version": "1.0.0",
        "campaign_id": out_root.name,
        "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        "nx": args.nx,
        "ny": args.ny,
        "dx": args.dx,
        "steps": args.steps,
        "seeds": args.seeds,
        "lanes": args.lanes,
        "max_workers": args.max_workers,
        "cuda_devices": args.cuda_devices,
        "field_root": str(args.field_root),
        "packet_prefix": args.packet_prefix,
        "appendix_c_event_regime_label": args.appendix_c_event_regime_label,
        "appendix_c_action_policy_id": args.appendix_c_action_policy_id,
        "appendix_c_action_policy_path": args.appendix_c_action_policy_path,
        "appendix_c_instrumentation_policy_id": args.appendix_c_instrumentation_policy_id,
        "appendix_c_instrumentation_policy_path": args.appendix_c_instrumentation_policy_path,
        "appendix_c_split_policy_id": args.appendix_c_split_policy_id,
        "appendix_c_split_policy_path": args.appendix_c_split_policy_path,
        "runs": [],
    }

    work_items = [(seed, lane_name) for seed in args.seeds for lane_name in args.lanes]
    assigned_work_items = [
        (seed, lane_name, args.cuda_devices[index % len(args.cuda_devices)])
        for index, (seed, lane_name) in enumerate(work_items)
    ]
    if args.dry_run or args.max_workers == 1:
        for seed, lane_name, cuda_device in assigned_work_items:
            entry = _run_one(out_root=out_root, seed=seed, lane_name=lane_name, args=args, cuda_device=cuda_device)
            manifest["runs"].append(entry)
            (out_root / "campaign_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            if entry["status"] == "fail":
                print(f"[FAIL] {entry['run_id']} rc={entry['returncode']} log={entry['log_path']}", file=sys.stderr)
                return int(entry["returncode"])
            if entry["status"] == "pass":
                print(f"[OK] {entry['run_id']} wall_seconds={entry['wall_seconds']}")
    else:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(
                    _run_one,
                    out_root=out_root,
                    seed=seed,
                    lane_name=lane_name,
                    args=args,
                    cuda_device=cuda_device,
                ): (seed, lane_name)
                for seed, lane_name, cuda_device in assigned_work_items
            }
            for future in as_completed(futures):
                entry = future.result()
                manifest["runs"].append(entry)
                manifest["runs"].sort(key=lambda row: (row["seed"], row["lane_name"]))
                (out_root / "campaign_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                if entry["status"] == "fail":
                    print(f"[FAIL] {entry['run_id']} rc={entry['returncode']} log={entry['log_path']}", file=sys.stderr)
                else:
                    print(f"[OK] {entry['run_id']} wall_seconds={entry['wall_seconds']}")

        failed = [entry for entry in manifest["runs"] if entry["status"] == "fail"]
        if failed:
            return int(failed[0].get("returncode", 1))

    (out_root / "campaign_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
