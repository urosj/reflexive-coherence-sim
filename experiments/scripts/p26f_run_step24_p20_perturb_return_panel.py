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

import numpy as np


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
        "packet_slug": "routeb_spindle_stabilized_positive_v1",
    },
    "holdout": {
        "lane_id": "p26_spindle_center_coupling_blocked_lane",
        "field_subdir": "holdout",
        "packet_slug": "routeb_spindle_sharpened_holdout_v1",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P26F Step-24 P20 perturb/return minimal panel.")
    parser.add_argument("--out-root", type=Path, default=Path("outputs/p26/p26f-p20-perturb-return-step19-2-v1"))
    parser.add_argument("--base-field-root", type=Path, default=Path("outputs/p26/step19-2-fields-512"))
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--lanes", nargs="+", choices=sorted(LANES), default=["control", "positive", "holdout"])
    parser.add_argument("--perturbations", type=float, nargs="+", default=[-0.05, 0.05])
    parser.add_argument(
        "--work-items",
        nargs="+",
        default=None,
        help="Optional explicit perturbation:seed pairs, e.g. -0.1:2701 -0.025:2701. Lanes still expand normally.",
    )
    parser.add_argument(
        "--work-items-csv",
        default=None,
        help="Optional comma-separated perturbation:seed pairs. Prefer this for negative magnitudes.",
    )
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


def _perturbation_label(value: float) -> str:
    sign = "plus" if value >= 0 else "minus"
    magnitude = int(round(abs(value) * 1000))
    return f"{sign}{magnitude:03d}"


def _prepare_fields(*, base_field_root: Path, out_root: Path, perturbations: list[float], lanes: list[str]) -> dict[str, Any]:
    field_root = out_root / "fields"
    records: list[dict[str, Any]] = []
    for perturbation in perturbations:
        label = _perturbation_label(perturbation)
        factor = 1.0 + float(perturbation)
        if factor <= 0:
            raise ValueError(f"invalid perturbation factor {factor}")
        for lane_name in lanes:
            lane = LANES[lane_name]
            source = base_field_root / lane["field_subdir"] / "init_field.npz"
            target = field_root / label / lane["field_subdir"] / "init_field.npz"
            target.parent.mkdir(parents=True, exist_ok=True)
            payload = np.load(source)
            arrays = {key: payload[key] for key in payload.files}
            arrays["C0"] = np.clip(arrays["C0"].astype(np.float32) * np.float32(factor), 0.0, None)
            np.savez_compressed(target, **arrays)
            records.append(
                {
                    "perturbation": float(perturbation),
                    "perturbation_label": label,
                    "lane_name": lane_name,
                    "source_init_field": _env_path(source),
                    "perturbed_init_field": _env_path(target),
                    "amplitude_factor": float(factor),
                    "topology_changed": False,
                    "masks_and_labels_preserved": True,
                }
            )
    return {"field_root": _env_path(field_root), "records": records}


def _parse_work_items(args: argparse.Namespace) -> list[tuple[float, int, str]]:
    if args.work_items and args.work_items_csv:
        raise ValueError("use only one of --work-items or --work-items-csv")
    raw_items = args.work_items
    if args.work_items_csv:
        raw_items = [item.strip() for item in args.work_items_csv.split(",") if item.strip()]
    if not raw_items:
        return [
            (float(perturbation), int(seed), str(lane_name))
            for perturbation in args.perturbations
            for seed in args.seeds
            for lane_name in args.lanes
        ]
    pairs: list[tuple[float, int]] = []
    for raw in raw_items:
        if ":" not in raw:
            raise ValueError(f"--work-items entries must use perturbation:seed format, got {raw!r}")
        perturbation_raw, seed_raw = raw.split(":", 1)
        pairs.append((float(perturbation_raw), int(seed_raw)))
    return [
        (float(perturbation), int(seed), str(lane_name))
        for perturbation, seed in pairs
        for lane_name in args.lanes
    ]


def _command(*, lane_name: str, init_field: Path, seed: int, perturbation_label: str, args: argparse.Namespace, run_dir: Path) -> list[str]:
    lane = LANES[lane_name]
    # Keep Appendix-C packet ids inside the Step-19.2 policy allowlist; perturbation scope is
    # recorded in the campaign manifest, not smuggled into packet semantics.
    packet_id = f"p26_step19_2::{lane_name}::{lane['packet_slug']}"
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
        str(init_field),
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
        packet_id,
        "--appendix-c-split-packet-id",
        packet_id,
        "--video-out",
        str(run_dir / f"{lane_name}-seed-{seed}.mp4"),
    ]


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return _env_path(matches[-1]) if matches else None


def _run_one(
    *,
    out_root: Path,
    seed: int,
    lane_name: str,
    perturbation: float,
    args: argparse.Namespace,
    cuda_device: str,
) -> dict[str, Any]:
    perturbation_label = _perturbation_label(perturbation)
    lane = LANES[lane_name]
    init_field = out_root / "fields" / perturbation_label / lane["field_subdir"] / "init_field.npz"
    run_id = f"{perturbation_label}-{lane_name}-seed-{seed}"
    run_dir = out_root / run_id
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = _command(
        lane_name=lane_name,
        init_field=init_field,
        seed=seed,
        perturbation_label=perturbation_label,
        args=args,
        run_dir=run_dir,
    )
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p26f-step24-p20"),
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
        "perturbation": float(perturbation),
        "perturbation_label": perturbation_label,
        "init_field": _env_path(init_field),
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
    base_field_root = _repo_path(args.base_field_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)
    work_items = _parse_work_items(args)
    active_perturbations = sorted({float(perturbation) for perturbation, _, _ in work_items})
    active_seeds = sorted({int(seed) for _, seed, _ in work_items})
    fields = _prepare_fields(
        base_field_root=base_field_root,
        out_root=out_root,
        perturbations=active_perturbations,
        lanes=list(args.lanes),
    )
    assigned_work_items = [
        (perturbation, seed, lane_name, args.cuda_devices[index % len(args.cuda_devices)])
        for index, (perturbation, seed, lane_name) in enumerate(work_items)
    ]
    manifest: dict[str, Any] = {
        "schema_name": "P26FStep24P20PerturbReturnCampaignManifest",
        "schema_version": "1.0.0",
        "paper_id": "paper_26",
        "step_id": "p26f_step_24_p20",
        "campaign_id": out_root.name,
        "runtime_code_surface": "simulations/active/simulation-v22-cuda.py",
        "base_field_root": _env_path(base_field_root),
        "field_preparation": fields,
        "nx": args.nx,
        "ny": args.ny,
        "dx": args.dx,
        "steps": args.steps,
        "seeds": active_seeds,
        "lanes": args.lanes,
        "perturbations": active_perturbations,
        "explicit_work_items": args.work_items or args.work_items_csv or [],
        "max_workers": args.max_workers,
        "cuda_devices": args.cuda_devices,
        "runtime_scope": {
            "topology_changed": False,
            "c0_amplitude_only_perturbation": True,
            "appendix_c_event_action_split_gates_same_as_step19_2": True,
            "v_guard_claim_gate_enabled": True,
            "solver_or_detector_semantics_changed": False,
        },
        "runs": [],
    }

    def write_manifest() -> None:
        (out_root / "campaign_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if args.dry_run or args.max_workers == 1:
        for perturbation, seed, lane_name, cuda_device in assigned_work_items:
            entry = _run_one(
                out_root=out_root,
                seed=seed,
                lane_name=lane_name,
                perturbation=float(perturbation),
                args=args,
                cuda_device=cuda_device,
            )
            manifest["runs"].append(entry)
            write_manifest()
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
                    perturbation=float(perturbation),
                    args=args,
                    cuda_device=cuda_device,
                ): (perturbation, seed, lane_name)
                for perturbation, seed, lane_name, cuda_device in assigned_work_items
            }
            for future in as_completed(futures):
                entry = future.result()
                manifest["runs"].append(entry)
                manifest["runs"].sort(key=lambda row: (row["perturbation"], row["seed"], row["lane_name"]))
                write_manifest()
                if entry["status"] == "fail":
                    print(f"[FAIL] {entry['run_id']} rc={entry['returncode']} log={entry['log_path']}", file=sys.stderr)
                else:
                    print(f"[OK] {entry['run_id']} wall_seconds={entry['wall_seconds']}")
        failed = [entry for entry in manifest["runs"] if entry["status"] == "fail"]
        if failed:
            return int(failed[0].get("returncode", 1))

    write_manifest()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
