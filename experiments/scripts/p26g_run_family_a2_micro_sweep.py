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
        "packet_id": "p26_step19_2::control::cell1",
    },
    "holdout": {
        "lane_id": "p26g_family_a_routeb_stabilized_holdout_lane",
        "field_subdir": "holdout",
        "packet_id": "p26_step19_2::holdout::routeb_spindle_sharpened_holdout_v1",
    },
    "positive_a2_low": {
        "lane_id": "p26g_family_a2_low_routeb_positive_lane",
        "field_subdir": "positive_a2_low",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
    "positive_a2_shape": {
        "lane_id": "p26g_family_a2_shape_routeb_positive_lane",
        "field_subdir": "positive_a2_shape",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
    "positive_a3_bridge": {
        "lane_id": "p26g_family_a3_bridge_routeb_positive_lane",
        "field_subdir": "positive_a3_bridge",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
    "positive_a3_relief": {
        "lane_id": "p26g_family_a3_relief_routeb_positive_lane",
        "field_subdir": "positive_a3_relief",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
    "positive_a4_half_bridge": {
        "lane_id": "p26g_family_a4_half_bridge_routeb_positive_lane",
        "field_subdir": "positive_a4_half_bridge",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
    "positive_a4_anchor_persistence": {
        "lane_id": "p26g_family_a4_anchor_persistence_routeb_positive_lane",
        "field_subdir": "positive_a4_anchor_persistence",
        "packet_id": "p26_step19_2::positive::routeb_spindle_stabilized_positive_v1",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P26G Step-29-B Family A.2 seed-2703 micro-sweep.")
    parser.add_argument("--out-root", type=Path, default=Path("outputs/p26/p26g-family-a2-micro-sweep-batch1-v1"))
    parser.add_argument("--field-root", type=Path, default=Path("outputs/p26/p26g-family-a2-micro-sweep-fields-512"))
    parser.add_argument("--step-id", default="p26g_step_29b")
    parser.add_argument("--family-id", default="family_a2_seed2703_rescue_micro_sweep")
    parser.add_argument(
        "--static-review-ref",
        default="experiments/configs/p26g_family_a2_micro_sweep_static_review_v1.json",
    )
    parser.add_argument("--seed", type=int, default=2703)
    parser.add_argument("--seeds", type=int, nargs="+")
    parser.add_argument("--lanes", nargs="+", choices=sorted(LANES), default=list(LANES))
    parser.add_argument("--nx", type=int, default=512)
    parser.add_argument("--ny", type=int, default=512)
    parser.add_argument("--dx", type=float, default=0.1)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path) -> Path:
    return path if path.is_absolute() else ROOT / path


def _env_path(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _command(*, lane_name: str, lane: dict[str, str], seed: int, args: argparse.Namespace, run_dir: Path) -> list[str]:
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
        str(_repo_path(args.field_root) / lane["field_subdir"] / "init_field.npz"),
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
        "routeb_legible_split_support",
        "--appendix-c-action-enabled",
        "--appendix-c-action-policy-id",
        "p26_appendix_c_action_policy_step19_2_positive_stability_v1",
        "--appendix-c-action-policy-path",
        "experiments/policies/p26/appendix_c/p26_appendix_c_action_policy_step19_2_positive_stability_v1.json",
        "--appendix-c-instrumentation-enabled",
        "--appendix-c-instrumentation-policy-id",
        "p26_appendix_c_instrumentation_policy_step19_2_positive_stability_v1",
        "--appendix-c-instrumentation-policy-path",
        "experiments/policies/p26/appendix_c/p26_appendix_c_instrumentation_policy_step19_2_positive_stability_v1.json",
        "--appendix-c-split-enabled",
        "--appendix-c-split-policy-id",
        "p26_appendix_c_split_execution_policy_step19_2_positive_stability_v1",
        "--appendix-c-split-policy-path",
        "experiments/policies/p26/appendix_c/p26_appendix_c_split_execution_policy_step19_2_positive_stability_v1.json",
        "--appendix-c-action-packet-id",
        lane["packet_id"],
        "--appendix-c-split-packet-id",
        lane["packet_id"],
        "--video-out",
        str(run_dir / f"{lane_name}-seed-{seed}.mp4"),
    ]


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _env_path(matches[-1]) if matches else None


def _run_one(*, out_root: Path, seed: int, lane_name: str, args: argparse.Namespace, cuda_device: str) -> dict[str, Any]:
    lane = LANES[lane_name]
    run_id = f"{lane_name}-seed-{seed}"
    run_dir = out_root / run_id
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = _command(lane_name=lane_name, lane=lane, seed=seed, args=args, run_dir=run_dir)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p26g-family-a2-micro"),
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
        "init_field": str(_repo_path(args.field_root) / lane["field_subdir"] / "init_field.npz"),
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
    entry["log_path"] = _env_path(log_path)
    entry["hook_stream"] = _latest(telemetry_dir, "*.jsonl")
    entry["field_dump"] = _latest(telemetry_dir, "*.fields.npz")
    entry["status"] = "pass" if proc.returncode == 0 else "fail"
    return entry


def main() -> int:
    args = _parse_args()
    if args.max_workers < 1:
        raise ValueError("--max-workers must be >= 1")
    out_root = _repo_path(args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    manifest: dict[str, Any] = {
        "schema_name": "P26GFamilyA2MicroSweepBatchManifest",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": args.step_id,
        "campaign_id": out_root.name,
        "family_id": args.family_id,
        "static_review_ref": args.static_review_ref,
        "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        "nx": args.nx,
        "ny": args.ny,
        "dx": args.dx,
        "steps": args.steps,
        "seed": args.seed if args.seeds is None else None,
        "seeds": args.seeds if args.seeds is not None else [args.seed],
        "lanes": args.lanes,
        "max_workers": args.max_workers,
        "cuda_devices": args.cuda_devices,
        "field_root": _env_path(_repo_path(args.field_root)),
        "detector_or_threshold_changes": False,
        "solver_changes": False,
        "paper25_gate_relaxation": False,
        "seed_specific_discovery_only": True,
        "runs": [],
    }

    seeds = args.seeds if args.seeds is not None else [args.seed]
    assigned = [
        (seed, lane_name, args.cuda_devices[index % len(args.cuda_devices)])
        for index, (seed, lane_name) in enumerate((seed, lane_name) for seed in seeds for lane_name in args.lanes)
    ]
    if args.dry_run or args.max_workers == 1:
        for seed, lane_name, cuda_device in assigned:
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
                for seed, lane_name, cuda_device in assigned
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
