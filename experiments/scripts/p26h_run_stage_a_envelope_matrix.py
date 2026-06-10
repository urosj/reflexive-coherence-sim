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
PYTHON = ROOT / "venv" / "bin" / "python"
SIM = ROOT / "simulations" / "active" / "simulation-v22-cuda.py"
BUILD_LANDSCAPE = ROOT / "experiments" / "scripts" / "build_coherence_landscape.py"
BASE_ACTION_POLICY = ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_action_policy_step19_1_geometry_only_v1.json"
BASE_INSTRUMENTATION_POLICY = (
    ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_instrumentation_policy_step19_1_geometry_only_v1.json"
)
BASE_SPLIT_POLICY = ROOT / "experiments/policies/p26/appendix_c/p26_appendix_c_split_execution_policy_step19_1_geometry_only_v1.json"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run P26H envelope matrix campaigns.")
    parser.add_argument(
        "--plan",
        type=Path,
        default=Path("experiments/configs/p26h_domain_homeostasis_envelope_comparison_plan_v1.json"),
    )
    parser.add_argument("--out-root", type=Path, default=Path("outputs/p26/p26h-stage-a-envelope-matrix-v1"))
    parser.add_argument("--field-root", type=Path, default=Path("outputs/p26/p26h-stage-a-fields-512"))
    parser.add_argument("--stage-id", default="stage_a")
    parser.add_argument("--aliases", nargs="+", default=None)
    parser.add_argument("--envelopes", nargs="+", default=None)
    parser.add_argument("--seeds", type=int, nargs="+", default=None)
    parser.add_argument("--max-workers", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo_path(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        payload = json.load(fh)
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _slug(value: str) -> str:
    return (
        value.strip()
        .lower()
        .replace("/", "_")
        .replace("-", "_")
        .replace(".", "_")
        .replace(" ", "_")
    )


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        return str(path)


def _compile_fields(
    *,
    plan: dict[str, Any],
    field_root: Path,
    dry_run: bool,
    selected_alias_ids: set[str] | None,
) -> dict[str, str]:
    runtime = plan["runtime_surface"]
    field_root.mkdir(parents=True, exist_ok=True)
    compiled: dict[str, str] = {}
    for alias in plan["promoted_aliases_under_test"]:
        if not alias.get("stage_a_include"):
            continue
        alias_id = str(alias["alias_id"])
        if selected_alias_ids is not None and alias_id not in selected_alias_ids:
            continue
        out_dir = field_root / alias_id
        init_field = out_dir / "init_field.npz"
        compiled[alias_id] = _rel(init_field)
        if init_field.exists():
            continue
        cmd = [
            str(PYTHON),
            str(BUILD_LANDSCAPE),
            "--spec",
            str(_repo_path(alias["landscape_ref"])),
            "--nx",
            str(runtime["nx"]),
            "--ny",
            str(runtime["ny"]),
            "--dx",
            str(runtime["dx"]),
            "--out",
            str(out_dir),
        ]
        if dry_run:
            continue
        subprocess.run(cmd, cwd=ROOT, check=True)
    return compiled


def _flag_name(name: str) -> str:
    return "--" + name.replace("_", "-")


def _append_cli_args(cmd: list[str], cli_args: dict[str, Any]) -> None:
    for key, value in cli_args.items():
        if isinstance(value, bool):
            if value:
                cmd.append(_flag_name(key))
            continue
        cmd.extend([_flag_name(key), str(value)])


def _packet_id(alias: dict[str, Any], envelope: dict[str, Any], seed: int) -> str:
    return f"p26h::{alias['alias_id']}::{envelope['envelope_id']}::seed{seed}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str], stage_id: str) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    stage_slug = _slug(stage_id)

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = f"p26_appendix_c_action_policy_p26h_{stage_slug}_v1"
    action["namespace"] = "p26h_domain_homeostasis_envelope_comparison"
    action["scope"]["purpose"] = f"P26H {stage_id} domain/homeostasis envelope comparison action wrapper."
    action["lineage"]["wrapper_reason"] = (
        f"Allow P26H {stage_id} alias/envelope packet ids without changing Appendix-C gate semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packet_ids

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = f"p26_appendix_c_instrumentation_policy_p26h_{stage_slug}_v1"
    instrumentation["namespace"] = "p26h_domain_homeostasis_envelope_comparison"
    instrumentation["scope"]["purpose"] = f"P26H {stage_id} domain/homeostasis envelope comparison instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        f"Allow P26H {stage_id} alias/envelope packet ids without changing Appendix-C gate semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packet_ids
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packet_ids if "::cell_1_stable::" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = f"p26_appendix_c_split_execution_policy_p26h_{stage_slug}_v1"
    split["namespace"] = "p26h_domain_homeostasis_envelope_comparison"
    split["scope"]["purpose"] = f"P26H {stage_id} domain/homeostasis envelope comparison split wrapper."
    split["lineage"]["wrapper_reason"] = (
        f"Allow P26H {stage_id} alias/envelope packet ids without changing Appendix-C gate semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packet_ids

    paths = {
        "action_policy_path": policy_dir / f"p26_appendix_c_action_policy_p26h_{stage_slug}_v1.json",
        "instrumentation_policy_path": policy_dir / f"p26_appendix_c_instrumentation_policy_p26h_{stage_slug}_v1.json",
        "split_policy_path": policy_dir / f"p26_appendix_c_split_execution_policy_p26h_{stage_slug}_v1.json",
    }
    paths["action_policy_path"].write_text(json.dumps(action, indent=2) + "\n", encoding="utf-8")
    paths["instrumentation_policy_path"].write_text(json.dumps(instrumentation, indent=2) + "\n", encoding="utf-8")
    paths["split_policy_path"].write_text(json.dumps(split, indent=2) + "\n", encoding="utf-8")
    return {
        "action_policy_id": str(action["policy_id"]),
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": str(instrumentation["policy_id"]),
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": str(split["policy_id"]),
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda p: p.stat().st_mtime)
    return str(matches[-1].relative_to(ROOT)) if matches else None


def _run_command(
    *,
    plan: dict[str, Any],
    alias: dict[str, Any],
    envelope: dict[str, Any],
    init_field: str,
    run_dir: Path,
    seed: int,
    policies: dict[str, str],
) -> list[str]:
    runtime = plan["runtime_surface"]
    packet_id = _packet_id(alias, envelope, seed)
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(runtime["steps"]),
        "--nx",
        str(runtime["nx"]),
        "--ny",
        str(runtime["ny"]),
        "--dx",
        str(runtime["dx"]),
        "--seed",
        str(seed),
        "--storage-mode",
        str(runtime["storage_mode"]),
        "--snapshot-interval",
        str(runtime["snapshot_interval"]),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--init-mode",
        "field",
        "--init-field",
        str(_repo_path(init_field)),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _append_cli_args(cmd, dict(envelope["cli_args"]))
    if runtime.get("normal_form_witness_enabled"):
        cmd.extend(
            [
                "--normal-form-witness-enabled",
                "--normal-form-witness-policy-id",
                "p22_normal_form_witness_policy_v2b_multiscale_routeb_guard_v1",
                "--normal-form-witness-every-n-steps",
                "10",
            ]
        )
    if runtime.get("v_guard_claim_gate_enabled"):
        cmd.append("--v-guard-claim-gate-enabled")
    if runtime.get("appendix_c_event_enabled"):
        cmd.extend(["--appendix-c-event-enabled", "--appendix-c-event-regime-label", "routeb_legible_split_support"])
    if runtime.get("appendix_c_action_enabled"):
        cmd.extend(
            [
                "--appendix-c-action-enabled",
                "--appendix-c-action-policy-id",
                policies["action_policy_id"],
                "--appendix-c-action-policy-path",
                policies["action_policy_path"],
                "--appendix-c-action-packet-id",
                packet_id,
            ]
        )
    if runtime.get("appendix_c_split_enabled"):
        cmd.extend(
            [
                "--appendix-c-instrumentation-enabled",
                "--appendix-c-instrumentation-policy-id",
                policies["instrumentation_policy_id"],
                "--appendix-c-instrumentation-policy-path",
                policies["instrumentation_policy_path"],
                "--appendix-c-split-enabled",
                "--appendix-c-split-policy-id",
                policies["split_policy_id"],
                "--appendix-c-split-policy-path",
                policies["split_policy_path"],
                "--appendix-c-split-packet-id",
                packet_id,
            ]
        )
    return cmd


def _run_one(
    *,
    plan: dict[str, Any],
    alias: dict[str, Any],
    envelope: dict[str, Any],
    init_field: str,
    out_root: Path,
    seed: int,
    cuda_device: str,
    dry_run: bool,
    policies: dict[str, str],
) -> dict[str, Any]:
    alias_id = str(alias["alias_id"])
    envelope_id = str(envelope["envelope_id"])
    run_id = f"{alias_id}__{envelope_id}__seed{seed}"
    run_dir = out_root / run_id
    telemetry_dir = run_dir / "telemetry"
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    cmd = _run_command(
        plan=plan,
        alias=alias,
        envelope=envelope,
        init_field=init_field,
        run_dir=run_dir,
        seed=seed,
        policies=policies,
    )
    entry: dict[str, Any] = {
        "run_id": run_id,
        "alias_id": alias_id,
        "landscape_ref": alias["landscape_ref"],
        "source_step": alias.get("source_step"),
        "envelope_id": envelope_id,
        "envelope_role": envelope.get("role"),
        "seed": seed,
        "init_field": init_field,
        "cuda_device": cuda_device,
        "command": cmd,
        "status": "dry_run" if dry_run else "pending",
    }
    if dry_run:
        return entry

    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p26h"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": "4",
            "RC_READBACK_FIELD_INTERVAL": "50",
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_TELEMETRY_BASE_DIR": str(telemetry_dir.relative_to(ROOT)),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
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
    plan_path = _repo_path(args.plan)
    plan = _load_json(plan_path)
    out_root = _repo_path(args.out_root).resolve()
    field_root = _repo_path(args.field_root).resolve()
    if out_root.exists() and any(out_root.iterdir()) and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
    out_root.mkdir(parents=True, exist_ok=True)

    selected_alias_ids = set(args.aliases) if args.aliases else None
    selected_envelope_ids = set(args.envelopes) if args.envelopes else None
    compiled = _compile_fields(
        plan=plan,
        field_root=field_root,
        dry_run=args.dry_run,
        selected_alias_ids=selected_alias_ids,
    )
    aliases = [
        a
        for a in plan["promoted_aliases_under_test"]
        if a.get("stage_a_include") and (selected_alias_ids is None or str(a["alias_id"]) in selected_alias_ids)
    ]
    envelopes = [
        e
        for e in plan["envelopes"]
        if selected_envelope_ids is None or str(e["envelope_id"]) in selected_envelope_ids
    ]
    seeds = list(args.seeds) if args.seeds else [int(plan["stage_a"]["seed"])]
    missing_aliases = sorted((selected_alias_ids or set()) - {str(a["alias_id"]) for a in aliases})
    missing_envelopes = sorted((selected_envelope_ids or set()) - {str(e["envelope_id"]) for e in envelopes})
    if missing_aliases:
        raise ValueError(f"Unknown alias ids: {missing_aliases}")
    if missing_envelopes:
        raise ValueError(f"Unknown envelope ids: {missing_envelopes}")
    work_items = [(seed, alias, envelope) for seed in seeds for alias in aliases for envelope in envelopes]
    packet_ids = [_packet_id(alias, envelope, seed) for seed, alias, envelope in work_items]
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=packet_ids, stage_id=args.stage_id)

    manifest: dict[str, Any] = {
        "schema_name": "P26HEnvelopeMatrixManifest",
        "schema_version": "1.0.0",
        "campaign_id": out_root.name,
        "stage_id": args.stage_id,
        "plan_ref": str(plan_path.relative_to(ROOT)),
        "runtime_code_surface": plan["runtime_surface"]["runtime_code_surface"],
        "seeds": seeds,
        "run_count_expected": len(work_items),
        "max_workers": args.max_workers,
        "cuda_devices": args.cuda_devices,
        "field_root": _rel(field_root),
        "policy_wrappers": policies,
        "claim_boundary": plan["claim_boundary"],
        "runs": [],
    }

    assigned = [
        (seed, alias, envelope, args.cuda_devices[index % len(args.cuda_devices)])
        for index, (seed, alias, envelope) in enumerate(work_items)
    ]
    manifest_path = out_root / "campaign_manifest.json"

    if args.dry_run or args.max_workers == 1:
        for seed, alias, envelope, cuda_device in assigned:
            entry = _run_one(
                plan=plan,
                alias=alias,
                envelope=envelope,
                init_field=compiled[str(alias["alias_id"])],
                out_root=out_root,
                seed=seed,
                cuda_device=cuda_device,
                dry_run=args.dry_run,
                policies=policies,
            )
            manifest["runs"].append(entry)
            manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
            if entry["status"] == "fail":
                print(f"[FAIL] {entry['run_id']} rc={entry['returncode']} log={entry['log_path']}", file=sys.stderr)
                return int(entry.get("returncode") or 1)
            print(f"[{entry['status'].upper()}] {entry['run_id']}")
    else:
        with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
            futures = {
                executor.submit(
                    _run_one,
                    plan=plan,
                    alias=alias,
                    envelope=envelope,
                    init_field=compiled[str(alias["alias_id"])],
                    out_root=out_root,
                    seed=seed,
                    cuda_device=cuda_device,
                    dry_run=False,
                    policies=policies,
                ): (seed, alias, envelope)
                for seed, alias, envelope, cuda_device in assigned
            }
            for future in as_completed(futures):
                entry = future.result()
                manifest["runs"].append(entry)
                manifest["runs"].sort(key=lambda row: (row["seed"], row["alias_id"], row["envelope_id"]))
                manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
                if entry["status"] == "fail":
                    print(f"[FAIL] {entry['run_id']} rc={entry['returncode']} log={entry['log_path']}", file=sys.stderr)
                else:
                    print(f"[OK] {entry['run_id']} wall_seconds={entry['wall_seconds']}")
        failed = [entry for entry in manifest["runs"] if entry["status"] == "fail"]
        if failed:
            return int(failed[0].get("returncode") or 1)

    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
