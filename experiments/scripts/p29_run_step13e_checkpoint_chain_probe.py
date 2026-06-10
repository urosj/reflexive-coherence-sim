#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import subprocess
import time
from typing import Any

import numpy as np

from p29_run_step7_replay_harness import (
    CHECKPOINT_AUTHORITY,
    CONTRACT_ID,
    ROOT,
    SIM,
    PYTHON,
    _build_command,
    _find_alias,
    _find_envelope,
    _initial_field_ref,
    _latest,
    _latest_checkpoint_sidecar,
    _load_json,
    _perturb_field,
    _rel,
    _repo_path,
    _sha256,
    _write_policy_wrappers,
)


DEFAULT_INVENTORY = ROOT / "experiments/configs/p29_step3_p28_qualified_target_inventory_v1.json"
DEFAULT_PLAN = ROOT / "experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p29/step13e-checkpoint-chain-probe-v1"
STEP8 = ROOT / "experiments/scripts/p29_analyze_step8_g0_g2.py"
STEP9 = ROOT / "experiments/scripts/p29_analyze_step9_g3_g4_region_gates.py"
STEP10 = ROOT / "experiments/scripts/p29_analyze_step10_g5_g6_persistence_retuning.py"
STEP11 = ROOT / "experiments/scripts/p29_build_step11_initial_panel_summary.py"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run Paper 29 Step 13E fixed/relative checkpoint-chain probes.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--inventory", type=Path, default=DEFAULT_INVENTORY)
    parser.add_argument("--plan", type=Path, default=DEFAULT_PLAN)
    parser.add_argument("--out-root", type=Path, default=DEFAULT_OUT_ROOT)
    parser.add_argument("--alias", default="cell_4_stable_withtransit")
    parser.add_argument("--envelope", default="E1_p21e_dt_drop_adaptive_homeostat_i3")
    parser.add_argument("--target-region", default="east_organelle_pressure_baffle")
    parser.add_argument(
        "--pulse-profile",
        choices=[
            "uniform_region_load",
            "curvature_strength_weighted_load",
            "axis_ramp_load",
            "mass_redistribution_dipole",
        ],
        default="curvature_strength_weighted_load",
    )
    parser.add_argument("--pulse-fraction", type=float, default=0.05)
    parser.add_argument("--schedule", choices=["13E.1_fixed_absolute", "13E.2_relative_mass"], required=True)
    parser.add_argument("--seed", type=int, default=2701)
    parser.add_argument("--transitions", type=int, default=3, help="Number of substrate transitions to compare; runs P@S0 through P@S{transitions}.")
    parser.add_argument("--headless-steps", type=int, default=600)
    parser.add_argument("--field-interval", type=int, default=50)
    parser.add_argument("--field-downsample", type=int, default=4)
    parser.add_argument("--cuda-device", default="0")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--analyze", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _run_sim_with_role(
    *,
    cmd: list[str],
    run_dir: Path,
    telemetry_dir: Path,
    checkpoint_dir: Path,
    steps: int,
    cuda_device: str,
    field_interval: int,
    field_downsample: int,
    checkpoint_role: str,
    execute: bool,
) -> dict[str, Any]:
    entry: dict[str, Any] = {
        "command": cmd,
        "status": "dry_run" if not execute else "pending",
        "run_dir": _rel(run_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "cuda_device": cuda_device,
        "checkpoint_replay_authority": CHECKPOINT_AUTHORITY,
        "checkpoint_role": checkpoint_role,
    }
    if not execute:
        return entry
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p29"),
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
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:{checkpoint_role}",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    entry.update(
        {
            "returncode": proc.returncode,
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _latest(telemetry_dir, "*.jsonl"),
            "field_dump": _latest(telemetry_dir, "*.fields.npz"),
            "checkpoint_sidecar": _latest(checkpoint_dir, "**/*.json"),
            "checkpoint_npz": _latest(checkpoint_dir, "**/*.npz"),
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    return entry


def _target_mass(source_npz: Path, landscape_path: Path, target_region: str) -> float:
    sidecar = _perturb_field(
        source_npz=source_npz,
        out_npz=Path("/tmp") / f"p29_mass_probe_{os.getpid()}.npz",
        landscape_path=landscape_path,
        target_region=target_region,
        pulse_profile="uniform_region_load",
        pulse_fraction=0.0,
        fixed_pulse_mass=0.0,
        fixed_profile_weights=None,
        external_pulse_profile_npz=None,
        external_pulse_profile_key="weight",
        perturb_mask_npz=None,
        perturb_mask_key="mask",
        source_role="mass_probe",
    )
    for suffix in (".npz", ".json"):
        path = Path("/tmp") / f"p29_mass_probe_{os.getpid()}{suffix}"
        if path.exists():
            path.unlink()
    profile = Path("/tmp") / f"p29_mass_probe_{os.getpid()}_pulse_profile.npz"
    if profile.exists():
        profile.unlink()
    return float(sidecar["source_target_mass"])


def _packet_id(alias_id: str, envelope_id: str, seed: int, stage: str) -> str:
    return f"p29_step13e::{stage}::{alias_id}::{envelope_id}::seed{seed}"


def _analyze_pair(pair_dir: Path, pair_manifest: Path) -> dict[str, Any]:
    step8 = pair_dir / "step8-g0-g2" / "p29_step8_g0_g2_summary_v1.json"
    step9 = pair_dir / "step9-g3-g4" / "p29_step9_g3_g4_summary_v1.json"
    step10 = pair_dir / "step10-g5-g6" / "p29_step10_g5_g6_summary_v1.json"
    step11 = pair_dir / "p29_step11_initial_aftereffect_panel_summary_v1.json"
    commands = [
        [
            str(PYTHON),
            str(STEP8),
            "--manifest",
            str(pair_manifest),
            "--out-dir",
            str(step8.parent),
            "--summary-path",
            str(step8),
        ],
        [
            str(PYTHON),
            str(STEP9),
            "--manifest",
            str(pair_manifest),
            "--out-dir",
            str(step9.parent),
            "--summary-path",
            str(step9),
        ],
        [
            str(PYTHON),
            str(STEP10),
            "--step8-summary",
            str(step8),
            "--step9-summary",
            str(step9),
            "--out-dir",
            str(step10.parent),
            "--summary-path",
            str(step10),
        ],
        [
            str(PYTHON),
            str(STEP11),
            "--manifest",
            str(pair_manifest),
            "--step8-summary",
            str(step8),
            "--step9-summary",
            str(step9),
            "--step10-summary",
            str(step10),
            "--out-dir",
            str(pair_dir),
            "--summary-path",
            str(step11),
        ],
    ]
    results = []
    for cmd in commands:
        proc = subprocess.run(cmd, cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
        results.append({"command": cmd, "returncode": proc.returncode, "output": proc.stdout[-4000:]})
        if proc.returncode != 0 and cmd[1] != str(STEP11):
            break
    core_passed = len(results) >= 3 and all(row["returncode"] == 0 for row in results[:3])
    step11_available = step11.exists()
    if all(row["returncode"] == 0 for row in results):
        status = "pass"
    elif core_passed and step11_available:
        status = "analysis_available_audit_failed"
    else:
        status = "fail"
    return {
        "pair_dir": _rel(pair_dir),
        "pair_manifest": _rel(pair_manifest),
        "step8_summary": _rel(step8) if step8.exists() else None,
        "step9_summary": _rel(step9) if step9.exists() else None,
        "step10_summary": _rel(step10) if step10.exists() else None,
        "step11_summary": _rel(step11) if step11.exists() else None,
        "status": status,
        "commands": results,
    }


def main() -> int:
    args = _parse_args()
    if args.transitions < 1:
        raise ValueError("--transitions must be >= 1")
    inventory = _load_json(args.inventory)
    plan = _load_json(args.plan)
    alias = _find_alias(plan, args.alias)
    envelope = _find_envelope(plan, args.envelope)
    out_root = _repo_path(args.out_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    initial_field = _repo_path(_initial_field_ref(inventory, args.alias)).resolve()
    landscape_path = _repo_path(alias["landscape_ref"]).resolve()
    response_count = args.transitions + 1
    packet_ids = [_packet_id(args.alias, args.envelope, args.seed, f"P_at_S{i}") for i in range(response_count)]
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=packet_ids)

    manifest: dict[str, Any] = {
        "schema_name": "P29Step13ECheckpointChainProbe",
        "schema_version": "1.0.0",
        "step": "29A_step13E_checkpoint_chain_probe",
        "contract_id": "p29_step13e_checkpoint_chain_probe_v1",
        "execution_authority": CHECKPOINT_AUTHORITY,
        "state_replay_mode": "C_only",
        "schedule": args.schedule,
        "status": "executed" if args.execute else "dry_run_manifest_only",
        "inputs": {
            "inventory": _rel(_repo_path(args.inventory)),
            "plan": _rel(_repo_path(args.plan)),
            "initial_field": _rel(initial_field),
            "landscape": _rel(landscape_path),
            "alias": args.alias,
            "envelope": args.envelope,
            "target_region": args.target_region,
            "seed": args.seed,
            "pulse_fraction": args.pulse_fraction,
            "pulse_profile": args.pulse_profile,
            "transitions": args.transitions,
            "response_count": response_count,
        },
        "freeze": {
            "simulation_v22_sha256": _sha256(SIM),
            "script_sha256": _sha256(Path(__file__)),
        },
        "policy_wrappers": policies,
        "claim_boundary": {
            "solver_semantics_changed": False,
            "step_function_changed": False,
            "candidate_geometric_learning_claim_emitted": False,
            "G_rung_evidence_emitted_by_runner": False,
        },
        "responses": [],
        "pair_manifests": [],
        "analysis": [],
    }
    manifest_path = out_root / "p29_step13e_checkpoint_chain_manifest_v1.json"

    current_source = initial_field
    fixed_profile_weights: np.ndarray | None = None
    fixed_pulse_mass: float | None = None
    response_runs: list[dict[str, Any]] = []
    for index in range(response_count):
        stage = f"P_at_S{index}"
        init_dir = out_root / "init_fields"
        init_dir.mkdir(parents=True, exist_ok=True)
        init_field = init_dir / f"{stage}_init_field.npz"
        if index == 0:
            fixed_mass_arg = None
        elif args.schedule == "13E.1_fixed_absolute":
            fixed_mass_arg = fixed_pulse_mass
        else:
            fixed_mass_arg = None
        sidecar = _perturb_field(
            source_npz=current_source,
            out_npz=init_field,
            landscape_path=landscape_path,
            target_region=args.target_region,
            pulse_profile=args.pulse_profile,
            pulse_fraction=args.pulse_fraction,
            fixed_pulse_mass=fixed_mass_arg,
            fixed_profile_weights=fixed_profile_weights,
            external_pulse_profile_npz=None,
            external_pulse_profile_key="weight",
            perturb_mask_npz=None,
            perturb_mask_key="mask",
            source_role=f"S{index}",
        )
        if index == 0:
            fixed_profile_weights = sidecar.pop("_profile_weights")
            fixed_pulse_mass = float(sidecar["pulse_mass"])
        else:
            sidecar.pop("_profile_weights", None)
        run_dir = out_root / stage
        cmd = _build_command(
            plan=plan,
            envelope=envelope,
            init_field=init_field,
            run_dir=run_dir,
            seed=args.seed,
            steps=args.headless_steps,
            packet_id=packet_ids[index],
            policies=policies,
        )
        run = _run_sim_with_role(
            cmd=cmd,
            run_dir=run_dir,
            telemetry_dir=run_dir / "telemetry",
            checkpoint_dir=run_dir / "native_c_checkpoints",
            steps=args.headless_steps,
            cuda_device=args.cuda_device,
            field_interval=args.field_interval,
            field_downsample=args.field_downsample,
            checkpoint_role="S1" if index == 0 else "declared_checkpoint",
            execute=args.execute,
        )
        response_row = {
            "stage": stage,
            "source_state": f"S{index}",
            "result_state": f"S{index + 1}",
            "init_field": _rel(init_field),
            "perturbation_sidecar": sidecar,
            "run": run,
        }
        response_runs.append(response_row)
        manifest["responses"] = response_runs
        _write_json(manifest_path, manifest)
        if run["status"] == "fail":
            manifest["status"] = "fail"
            _write_json(manifest_path, manifest)
            print(f"[P29_STEP13E] manifest={_rel(manifest_path)} status=fail")
            return 1
        checkpoint = _latest_checkpoint_sidecar(run_dir / "native_c_checkpoints") if args.execute else None
        if args.execute and checkpoint is None:
            manifest["status"] = "fail_missing_checkpoint"
            _write_json(manifest_path, manifest)
            print(f"[P29_STEP13E] manifest={_rel(manifest_path)} status=fail_missing_checkpoint")
            return 1
        if args.execute:
            current_source = _repo_path(checkpoint["npz_path"])

    if args.execute:
        pair_specs = [(0, 1), (1, 2), (2, 3), (0, 3)] if response_count >= 4 else [(0, 1)]
        for left, right in pair_specs:
            pair_dir = out_root / f"pair_S{left}_S{right}"
            pair_manifest = pair_dir / "p29_step7_replay_harness_manifest_v1.json"
            pair_run = {
                "seed": args.seed,
                "alias_id": args.alias,
                "envelope_id": args.envelope,
                "landscape_ref": alias["landscape_ref"],
                "target_region": args.target_region,
                "state_replay_mode": "C_only",
                "replay_authority": CHECKPOINT_AUTHORITY,
                "runs": {
                    "P_at_S0": response_runs[left]["run"],
                    "P_at_S1": response_runs[right]["run"],
                },
                "S1_checkpoint": response_runs[left]["run"].get("checkpoint_sidecar")
                and _load_json(_repo_path(response_runs[left]["run"]["checkpoint_sidecar"])),
            }
            pair_payload = {
                "schema_name": "P29Step13EPairManifest",
                "schema_version": "1.0.0",
                "contract_id": CONTRACT_ID,
                "status": "executed",
                "execution_authority": CHECKPOINT_AUTHORITY,
                "state_replay_mode": "C_only",
                "exact_native_snapshot_replay": "unsupported",
                "operator_runtime_state_restore": "unsupported",
                "domain_homeostat_dynamic_state_restore": "unsupported",
                "random_state_restore": "unsupported",
                "identity_tensor_restore": "unsupported",
                "aftereffect_claims_emitted": False,
                "G_rung_evidence_emitted": False,
                "inputs": {
                    "initial_field": _rel(initial_field),
                    "alias": args.alias,
                    "envelope": args.envelope,
                    "target_region": args.target_region,
                    "seeds": [args.seed],
                    "steps": args.headless_steps,
                    "pulse_fraction": args.pulse_fraction,
                    "pair": f"S{left}_S{right}",
                    "schedule": args.schedule,
                },
                "control_policy_ref": {
                    "include_no_exposure": False,
                    "include_reset_replay": False,
                    "include_sham": False,
                    "active_null_policy_locked": True,
                    "active_nulls_executed_by_step7": False,
                },
                "freeze": manifest["freeze"],
                "policy_wrappers": policies,
                "runs": [pair_run],
            }
            _write_json(pair_manifest, pair_payload)
            manifest["pair_manifests"].append(_rel(pair_manifest))
            if args.analyze:
                manifest["analysis"].append(_analyze_pair(pair_dir, pair_manifest))
            _write_json(manifest_path, manifest)

    failures = [row for row in manifest.get("analysis", []) if row.get("status") == "fail"]
    if failures:
        manifest["status"] = "analysis_failed"
    _write_json(manifest_path, manifest)
    print(f"[P29_STEP13E] manifest={_rel(manifest_path)} status={manifest['status']}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
