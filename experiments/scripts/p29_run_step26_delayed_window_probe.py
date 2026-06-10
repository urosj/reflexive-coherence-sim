#!/usr/bin/env python3
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
PYTHON = ROOT / "venv" / "bin" / "python"

if str(ROOT / "experiments/scripts") not in sys.path:
    sys.path.insert(0, str(ROOT / "experiments/scripts"))

from p29_run_step7_replay_harness import (  # noqa: E402
    CHECKPOINT_AUTHORITY,
    _build_command,
    _find_alias,
    _find_envelope,
    _latest_checkpoint_sidecar,
    _load_json,
    _rel,
    _repo_path,
    _run_sim,
    _sha256,
    _write_policy_wrappers,
    DEFAULT_PLAN,
)


PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
OUT_ROOT = ROOT / "outputs/p29/step26-delayed-window-pressure-fingerprint-v1"

SOURCES = {
    2701: ROOT / "outputs/p29/step13e1-fixed-absolute-chain-v1/curvature_strength_weighted__east_organelle_pressure_baffle__pulse0p050__seed2701_r2/P_at_S2/native_c_checkpoints/v22-v22-seed-2701-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2701-step600-declared_checkpoint-eeb66041.npz",
    2702: ROOT / "outputs/p29/step18-seed-replication-v1/seed2702/13e1_curvature_fixed/P_at_S2/native_c_checkpoints/v22-v22-seed-2702-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2702-step600-declared_checkpoint-eeb66041.npz",
    2703: ROOT / "outputs/p29/step20-evolved-pocket-support-v1/seed2703/13e1_curvature_fixed/P_at_S2/native_c_checkpoints/v22-v22-seed-2703-nx-512-ny-512-steps-600/p29c-native-C-init_fields-adaptive-homeostat-domain-nonlocal-on-closure-soft-seed2703-step600-declared_checkpoint-eeb66041.npz",
}

MASKS = {
    2701: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/masks/pressure_baffle_seed2701__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/masks/pressure_baffle_seed2701__fingerprint_geometry_times_laterC.npz",
    },
    2702: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/masks/pressure_baffle_seed2702__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/masks/pressure_baffle_seed2702__fingerprint_geometry_times_laterC.npz",
    },
    2703: {
        "geometry_only": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/masks/pressure_baffle_seed2703__fingerprint_geometry_only.npz",
        "geometry_times_laterC": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/masks/pressure_baffle_seed2703__fingerprint_geometry_times_laterC.npz",
    },
}

IMMEDIATE_STEP9 = {
    2701: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/pressure_fingerprint_geometry_only/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2701/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
    },
    2702: {
        "geometry_only": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/pressure_fingerprint_geometry_only/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
        "geometry_times_laterC": ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/seed2702/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
    },
    2703: {
        "geometry_only": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/pressure_fingerprint_geometry_only/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
        "geometry_times_laterC": ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/pressure_fingerprint_geometry_times_laterC/step9-g3-g4/p29_step9_g3_g4_summary_v1.json",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P29 Step 26 delayed-window probe for pressure fingerprint masks.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--seeds", type=int, nargs="+", default=[2701, 2702, 2703])
    parser.add_argument("--policies", nargs="+", default=["geometry_only", "geometry_times_laterC"])
    parser.add_argument("--recovery-steps", type=int, default=600)
    parser.add_argument("--replay-steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--fixed-pulse-mass", type=float, default=38.64005737304688)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--recovery-workers", type=int, default=3)
    parser.add_argument("--replay-workers", type=int, default=4)
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _run_recovery(seed: int, *, out_root: Path, cuda_device: str, steps: int, field_interval: int, field_downsample: int, execute: bool) -> dict[str, Any]:
    plan = _load_json(PLAN)
    alias = _find_alias(plan, "cell_4_stable_withtransit")
    envelope = _find_envelope(plan, "E1_p21e_dt_drop_adaptive_homeostat_i3")
    run_dir = out_root / f"seed{seed}" / "delay600_recovery"
    policy_ids = [f"p29_step26_delay_seed{seed}"]
    policies = _write_policy_wrappers(out_root=run_dir, packet_ids=policy_ids)
    cmd = _build_command(
        plan=plan,
        envelope=envelope,
        init_field=SOURCES[seed],
        run_dir=run_dir,
        seed=seed,
        steps=steps,
        packet_id=policy_ids[0],
        policies=policies,
    )
    result = _run_sim(
        cmd=cmd,
        run_dir=run_dir,
        telemetry_dir=run_dir / "telemetry",
        checkpoint_dir=run_dir / "native_c_checkpoints",
        seed=seed,
        steps=steps,
        cuda_device=cuda_device,
        field_interval=field_interval,
        field_downsample=field_downsample,
        execute=execute,
    )
    checkpoint = _latest_checkpoint_sidecar(run_dir / "native_c_checkpoints") if execute else None
    result["seed"] = seed
    result["source_s3_npz"] = _rel(SOURCES[seed])
    result["delayed_checkpoint"] = checkpoint
    return result


def _run_replay(
    seed: int,
    policy: str,
    *,
    delayed_npz: Path,
    out_root: Path,
    cuda_device: str,
    replay_steps: int,
    field_interval: int,
    field_downsample: int,
    fixed_pulse_mass: float,
    execute: bool,
) -> dict[str, Any]:
    row_root = out_root / f"seed{seed}" / f"pressure_fingerprint_{policy}_delay600"
    cmd = [
        str(PYTHON),
        str(ROOT / "experiments/scripts/p29_run_step7_replay_harness.py"),
        "--out-root",
        str(row_root),
        "--alias",
        "cell_4_stable_withtransit",
        "--initial-field-override",
        str(delayed_npz),
        "--initial-state-role",
        "S3_delay600",
        "--target-region",
        "east_organelle_pressure_baffle",
        "--perturb-mask-npz",
        str(MASKS[seed][policy]),
        "--perturb-mask-key",
        "mask",
        "--pulse-profile",
        "curvature_strength_weighted_load",
        "--fixed-pulse-mass",
        str(fixed_pulse_mass),
        "--seeds",
        str(seed),
        "--headless-steps",
        str(replay_steps),
        "--field-interval",
        str(field_interval),
        "--field-downsample",
        str(field_downsample),
        "--cuda-devices",
        str(cuda_device),
    ]
    if execute:
        cmd.append("--execute")
    start_status = "pending" if execute else "dry_run"
    entry = {
        "seed": seed,
        "policy": policy,
        "row_root": _rel(row_root),
        "cuda_device": cuda_device,
        "command": cmd,
        "status": start_status,
    }
    if not execute:
        return entry
    proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    entry.update(
        {
            "returncode": proc.returncode,
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
            "manifest": _rel(row_root / "p29_step7_replay_harness_manifest_v1.json"),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _run_analyzers(row_root: Path, primary: str, secondary: str) -> dict[str, Any]:
    manifest = row_root / "p29_step7_replay_harness_manifest_v1.json"
    step8 = row_root / "step8-g0-g2" / "p29_step8_g0_g2_summary_v1.json"
    step9 = row_root / "step9-g3-g4" / "p29_step9_g3_g4_summary_v1.json"
    step10 = row_root / "step10-g5-g6" / "p29_step10_g5_g6_summary_v1.json"
    cmds = [
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p29_analyze_step8_g0_g2.py"),
            "--manifest",
            str(manifest),
            "--out-dir",
            str(row_root / "step8-g0-g2"),
            "--summary-path",
            str(step8),
        ],
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p29_analyze_step9_g3_g4_region_gates.py"),
            "--manifest",
            str(manifest),
            "--out-dir",
            str(row_root / "step9-g3-g4"),
            "--summary-path",
            str(step9),
            "--target-regions",
            primary,
            secondary,
        ],
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p29_analyze_step10_g5_g6_persistence_retuning.py"),
            "--step8-summary",
            str(step8),
            "--step9-summary",
            str(step9),
            "--out-dir",
            str(row_root / "step10-g5-g6"),
            "--summary-path",
            str(step10),
        ],
    ]
    results = []
    for cmd in cmds:
        proc = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
        results.append({"cmd": cmd, "returncode": proc.returncode, "stdout": proc.stdout.strip(), "stderr": proc.stderr.strip()})
        if proc.returncode != 0:
            break
    return {
        "row_root": _rel(row_root),
        "step8_summary": _rel(step8),
        "step9_summary": _rel(step9),
        "step10_summary": _rel(step10),
        "results": results,
        "status": "pass" if all(item["returncode"] == 0 for item in results) else "fail",
    }


def _extract_rows(summary_path: Path) -> list[dict[str, Any]]:
    payload = json.loads(summary_path.read_text(encoding="utf-8"))
    out = []
    for row in payload.get("rows", []):
        out.append(
            {
                "target_region": row["target_region"],
                "G4_gate_status": row["G4_gate_status"],
                "C_response_delta": row["target_metrics"]["C_response_delta"],
                "target_minus_max_active_null_C_response_delta": row["target_minus_max_active_null_C_response_delta"],
                "target_minus_shifted_C_response_delta": row["shifted_local_null"]["target_minus_shifted_C_response_delta"],
            }
        )
    return out


def _immediate_margin(seed: int, policy: str, target_region: str) -> float | None:
    path = IMMEDIATE_STEP9[seed][policy]
    if not path.exists():
        return None
    for row in _extract_rows(path):
        if row["target_region"] == target_region:
            return float(row["target_minus_max_active_null_C_response_delta"])
    return None


def _write_summary(out_root: Path, manifest: dict[str, Any]) -> None:
    rows = []
    for replay in manifest["replays"]:
        if replay.get("status") != "pass":
            continue
        seed = int(replay["seed"])
        policy = str(replay["policy"])
        row_root = _repo_path(replay["row_root"])
        step9 = row_root / "step9-g3-g4" / "p29_step9_g3_g4_summary_v1.json"
        step10 = row_root / "step10-g5-g6" / "p29_step10_g5_g6_summary_v1.json"
        if not step9.exists():
            continue
        s10 = json.loads(step10.read_text(encoding="utf-8")) if step10.exists() else {}
        g10_by_region = {row["target_region"]: row for row in s10.get("rows", [])}
        for row in _extract_rows(step9):
            immediate = _immediate_margin(seed, policy, row["target_region"])
            delayed = float(row["target_minus_max_active_null_C_response_delta"])
            rows.append(
                {
                    "seed": seed,
                    "policy": policy,
                    **row,
                    "immediate_target_active_margin": immediate,
                    "delayed_target_active_margin": delayed,
                    "delayed_minus_immediate_margin": None if immediate is None else delayed - immediate,
                    "G5_status": g10_by_region.get(row["target_region"], {}).get("G5_status"),
                    "G6_status": g10_by_region.get(row["target_region"], {}).get("G6_status"),
                    "support_depth_class": g10_by_region.get(row["target_region"], {}).get("functional_retuning_classes", {}).get("support_depth"),
                    "flux_response_class": g10_by_region.get(row["target_region"], {}).get("functional_retuning_classes", {}).get("flux_response"),
                    "operator_retuning_class": g10_by_region.get(row["target_region"], {}).get("functional_retuning_classes", {}).get("operator_retuning"),
                }
            )
    pressure_rows = [row for row in rows if row["target_region"] == "east_organelle_pressure_baffle"]
    aggregate = {
        "row_count": len(rows),
        "pressure_target_row_count": len(pressure_rows),
        "pressure_target_G4_emitted_count": sum(1 for row in pressure_rows if row["G4_gate_status"] == "emitted"),
        "pressure_target_delayed_margin_min": min((row["delayed_target_active_margin"] for row in pressure_rows), default=None),
        "pressure_target_delayed_margin_mean": (
            sum(row["delayed_target_active_margin"] for row in pressure_rows) / len(pressure_rows)
            if pressure_rows
            else None
        ),
        "pressure_target_delayed_minus_immediate_mean": (
            sum(row["delayed_minus_immediate_margin"] for row in pressure_rows if row["delayed_minus_immediate_margin"] is not None)
            / max(sum(1 for row in pressure_rows if row["delayed_minus_immediate_margin"] is not None), 1)
            if pressure_rows
            else None
        ),
    }
    verdict = (
        "delayed_pressure_fingerprint_susceptibility_survives_non_promoting"
        if aggregate["pressure_target_G4_emitted_count"] == aggregate["pressure_target_row_count"] and aggregate["pressure_target_row_count"]
        else "delayed_pressure_fingerprint_susceptibility_mixed_or_failed"
    )
    summary = {
        "schema_name": "P29Step26DelayedWindowProbeSummary",
        "schema_version": "1.0.0",
        "step": "29A_step26",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": verdict,
        "aggregate": aggregate,
        "rows": rows,
        "manifest_ref": _rel(out_root / "p29_step26_delayed_window_probe_manifest_v1.json"),
        "claim_boundary": {
            "candidate_geometric_learning_claim_emitted": False,
            "same_object_persistence_claim_emitted": False,
            "mechanism_closure_emitted": False,
            "replay_authority": CHECKPOINT_AUTHORITY,
        },
    }
    summary_path = out_root / "p29_step26_delayed_window_probe_summary_v1.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md = [
        "# P29 Step 26 - Delayed-Window Pressure-Fingerprint Probe",
        "",
        "Verdict:",
        "",
        "```text",
        verdict,
        "```",
        "",
        "Aggregate:",
        "",
        "```text",
        f"pressure target G4 emitted: {aggregate['pressure_target_G4_emitted_count']} / {aggregate['pressure_target_row_count']}",
        f"pressure target delayed margin min: {aggregate['pressure_target_delayed_margin_min']}",
        f"pressure target delayed margin mean: {aggregate['pressure_target_delayed_margin_mean']}",
        f"pressure target delayed-minus-immediate mean: {aggregate['pressure_target_delayed_minus_immediate_mean']}",
        "```",
        "",
        "Rows:",
        "",
    ]
    for row in rows:
        md.extend(
            [
                "```text",
                f"seed {row['seed']} / {row['policy']} / {row['target_region']}:",
                f"  G4 {row['G4_gate_status']}",
                f"  immediate margin {row['immediate_target_active_margin']}",
                f"  delayed margin {row['delayed_target_active_margin']}",
                f"  delayed-minus-immediate {row['delayed_minus_immediate_margin']}",
                f"  G5 {row['G5_status']} / G6 {row['G6_status']}",
                f"  support {row['support_depth_class']} / flux {row['flux_response_class']} / operator {row['operator_retuning_class']}",
                "```",
                "",
            ]
        )
    md.extend(
        [
            "Boundary:",
            "",
            "```text",
            "This is a delayed-window C-initialized replay probe. It does not claim same-object persistence, cognitive learning, semantic memory, or mechanism closure.",
            "```",
            "",
        ]
    )
    (out_root / "p29_step26_delayed_window_probe_summary_v1.md").write_text("\n".join(md), encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)
    for seed in args.seeds:
        if seed not in SOURCES:
            raise ValueError(f"no source configured for seed {seed}")
        for policy in args.policies:
            if policy not in MASKS[seed]:
                raise ValueError(f"no mask configured for seed {seed} policy {policy}")

    manifest: dict[str, Any] = {
        "schema_name": "P29Step26DelayedWindowProbeManifest",
        "schema_version": "1.0.0",
        "step": "29A_step26",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "status": "executed" if args.execute else "dry_run",
        "replay_authority": CHECKPOINT_AUTHORITY,
        "seeds": args.seeds,
        "policies": args.policies,
        "recovery_steps": args.recovery_steps,
        "replay_steps": args.replay_steps,
        "freeze": {
            "simulation_v22_sha256": _sha256(ROOT / "simulations/active/simulation-v22-cuda.py"),
            "plan_sha256": _sha256(DEFAULT_PLAN),
        },
        "recoveries": [],
        "replays": [],
        "analyzers": [],
    }
    manifest_path = out_root / "p29_step26_delayed_window_probe_manifest_v1.json"

    recoveries = []
    with ThreadPoolExecutor(max_workers=args.recovery_workers) as executor:
        futures = {
            executor.submit(
                _run_recovery,
                seed,
                out_root=out_root,
                cuda_device=args.cuda_devices[index % len(args.cuda_devices)],
                steps=args.recovery_steps,
                field_interval=args.field_interval,
                field_downsample=args.field_downsample,
                execute=args.execute,
            ): seed
            for index, seed in enumerate(args.seeds)
        }
        for future in as_completed(futures):
            recoveries.append(future.result())
    recoveries.sort(key=lambda item: int(item["seed"]))
    manifest["recoveries"] = recoveries
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    if args.execute:
        for recovery in recoveries:
            if recovery.get("status") != "pass" or not recovery.get("delayed_checkpoint"):
                manifest["status"] = "fail_recovery"
                manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
                print(f"[P29_STEP26] manifest={_rel(manifest_path)} status=fail_recovery")
                return 1

    replay_tasks = []
    for seed in args.seeds:
        recovery = next(item for item in recoveries if int(item["seed"]) == seed)
        delayed_npz = _repo_path(recovery["delayed_checkpoint"]["npz_path"]) if args.execute else SOURCES[seed]
        for policy in args.policies:
            replay_tasks.append((seed, policy, delayed_npz))

    replays = []
    with ThreadPoolExecutor(max_workers=args.replay_workers) as executor:
        futures = {
            executor.submit(
                _run_replay,
                seed,
                policy,
                delayed_npz=delayed_npz,
                out_root=out_root,
                cuda_device=args.cuda_devices[index % len(args.cuda_devices)],
                replay_steps=args.replay_steps,
                field_interval=args.field_interval,
                field_downsample=args.field_downsample,
                fixed_pulse_mass=args.fixed_pulse_mass,
                execute=args.execute,
            ): (seed, policy)
            for index, (seed, policy, delayed_npz) in enumerate(replay_tasks)
        }
        for future in as_completed(futures):
            replays.append(future.result())
    replays.sort(key=lambda item: (int(item["seed"]), str(item["policy"])))
    manifest["replays"] = replays
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.execute and any(item.get("status") != "pass" for item in replays):
        manifest["status"] = "fail_replay"
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP26] manifest={_rel(manifest_path)} status=fail_replay")
        return 1

    analyzers = []
    if args.execute:
        for replay in replays:
            analyzers.append(
                _run_analyzers(
                    _repo_path(replay["row_root"]),
                    "east_organelle_pressure_baffle",
                    "east_organelle_moderate_membrane",
                )
            )
    manifest["analyzers"] = analyzers
    if args.execute and any(item.get("status") != "pass" for item in analyzers):
        manifest["status"] = "fail_analyzer"
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(f"[P29_STEP26] manifest={_rel(manifest_path)} status=fail_analyzer")
        return 1
    if args.execute:
        _write_summary(out_root, manifest)
    manifest["status"] = "executed" if args.execute else "dry_run"
    manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"[P29_STEP26] manifest={_rel(manifest_path)} status={manifest['status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
