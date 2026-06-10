#!/usr/bin/env python3
"""P30 30H H5: v23 old-mode split-feedback compatibility check."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402


SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
SIM_V23 = ROOT / "simulations/active/simulation-v23-cuda.py"
SOURCE_49Y_MANIFEST = (
    ROOT
    / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1/"
    / "feedback_execute/p30_step49y_feedback_execute_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/30h-h5-v23-old-mode-compatibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_30h_h5_v23_old_mode_compatibility_summary_v1.json"
EXPECTED_V22_SHA256 = "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1"


INTRO = """\
30H H5 verifies the old split-feedback mode after the v23 fork.

This is not a new scalar-pair experiment. It reuses one existing Step 49Y
old-mode feedback execute row, keeps the existing p22 masked-flux feedback
policy, and swaps only the simulator executable to simulation-v23-cuda.py plus
fresh output directories.

The purpose is compatibility:

  masked_flux_coefficients_v1 remains runnable in v23;
  old feedback policy JSON still needs no scalar-pair fields;
  old-mode telemetry does not emit scalar-pair feedback keys;
  execute_split and split-feedback core coupling still occur under the old
  49Y-style command surface.

The result is non-promoting and does not classify post-split geometry.
"""


CLASSES = [
    {
        "class_id": "p30_30h_h5_v23_old_mode_compatibility_check",
        "definition": "Runs a v23 old-mode 49Y-style split-feedback compatibility row.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H5",
    },
    {
        "class_id": "p30_30h_h5_old_policy_no_scalar_fields_required",
        "definition": "The old p22 masked-flux feedback policy remains valid without scalar_pair_feedback_contract.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H5",
    },
    {
        "class_id": "p30_30h_h5_masked_flux_branch_still_active",
        "definition": "v23 reaches execute_split and old masked-flux core coupling under a legacy command.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H5",
    },
    {
        "class_id": "p30_30h_h5_no_scalar_pair_leakage_in_old_mode",
        "definition": "Old-mode telemetry contains no scalar-pair feedback fields.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H5",
    },
    {
        "class_id": "p30_30h_h5_no_geometry_claim",
        "definition": "H5 verifies compatibility only and does not promote a geometry or reproduction claim.",
        "promotion_allowed": False,
        "introduced_by": "P30 30H H5",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 30H H5 v23 old-mode compatibility check.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-manifest", type=Path, default=SOURCE_49Y_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_30h_h5_v23_old_mode_compatibility")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-row-index", type=int, default=0)
    parser.add_argument("--source-row-id", default="")
    parser.add_argument("--cuda-device", default="")
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _sha256(path: Path | str) -> str:
    return hashlib.sha256(_repo(path).read_bytes()).hexdigest()


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path | str, text: str) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def _arg_value(cmd: list[str], flag: str) -> str:
    if flag not in cmd:
        return ""
    idx = cmd.index(flag)
    return str(cmd[idx + 1]) if idx + 1 < len(cmd) else ""


def _set_arg_value(cmd: list[str], flag: str, value: str) -> None:
    if flag not in cmd:
        raise ValueError(f"Command is missing required flag {flag}")
    idx = cmd.index(flag)
    if idx + 1 >= len(cmd):
        raise ValueError(f"Command flag {flag} has no value")
    cmd[idx + 1] = str(value)


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _selected_source_run(manifest: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    runs = [row for row in manifest.get("runs", []) if str(row.get("status")) == "pass"]
    if not runs:
        raise ValueError("Source 49Y feedback manifest has no pass rows.")
    if args.source_row_id:
        for row in runs:
            if str(row.get("row_id")) == str(args.source_row_id):
                return row
        raise ValueError(f"Source row id not found: {args.source_row_id}")
    index = max(0, min(int(args.source_row_index), len(runs) - 1))
    return runs[index]


def _rewrite_command_for_v23(source_cmd: list[str], run_dir: Path) -> list[str]:
    cmd = [str(item) for item in source_cmd]
    replaced = False
    for idx, part in enumerate(cmd):
        if part.endswith("simulations/active/simulation-v22-cuda.py"):
            cmd[idx] = str(SIM_V23)
            replaced = True
            break
    if not replaced:
        raise ValueError("Could not find simulation-v22-cuda.py in source command.")
    _set_arg_value(cmd, "--snapshot-dir", str(run_dir / "snapshots"))
    return cmd


def _policy_contract(path: str) -> dict[str, Any]:
    payload = _load_json(path)
    contract = payload.get("policy_contract") or {}
    mode_contract = contract.get("feedback_mode_contract") or {}
    coefficient_contract = contract.get("feedback_coefficient_map_contract") or {}
    scalar_contract = contract.get("scalar_pair_feedback_contract") or {}
    return {
        "policy_id": str(payload.get("policy_id") or ""),
        "selected_mode": str(mode_contract.get("selected_mode") or ""),
        "allowed_modes": [str(x) for x in (mode_contract.get("allowed_modes") or [])],
        "coefficient_mode": str(coefficient_contract.get("mode") or ""),
        "coupling_beta": coefficient_contract.get("coupling_beta"),
        "has_scalar_pair_feedback_contract": bool(scalar_contract),
    }


def _parse_hook(path: str | None) -> dict[str, Any]:
    if not path:
        return {"available": False}
    hook_path = _repo(path)
    if not hook_path.exists():
        return {"available": False, "path": _rel(hook_path)}

    metadata: dict[str, Any] = {}
    execute_steps: list[int] = []
    feedback_active_steps: list[int] = []
    feedback_core_steps: list[int] = []
    feedback_fail_closed_true_steps: list[int] = []
    scalar_pair_key_examples: list[str] = []
    modes: set[str] = set()
    coefficient_means: list[float] = []
    coefficient_mins: list[float] = []
    coefficient_maxs: list[float] = []

    for line in hook_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("record_type") == "hook_stream_metadata":
            metadata = row
        step = int(row.get("step") or row.get("normal_form_step") or -1)
        for key in row:
            if key.startswith("appendix_c_split_feedback_scalar_pair"):
                if key not in scalar_pair_key_examples:
                    scalar_pair_key_examples.append(key)
        mode = row.get("appendix_c_split_feedback_mode")
        if mode:
            modes.add(str(mode))
        if row.get("appendix_c_split_status") == "split_executed":
            execute_steps.append(step)
        if bool(row.get("appendix_c_split_feedback_active")):
            feedback_active_steps.append(step)
        if bool(row.get("appendix_c_split_feedback_core_coupling_applied")):
            feedback_core_steps.append(step)
        if bool(row.get("appendix_c_split_feedback_fail_closed")):
            feedback_fail_closed_true_steps.append(step)
        for key, target in [
            ("appendix_c_split_feedback_core_coefficient_mean", coefficient_means),
            ("appendix_c_split_feedback_core_coefficient_min", coefficient_mins),
            ("appendix_c_split_feedback_core_coefficient_max", coefficient_maxs),
        ]:
            value = row.get(key)
            if isinstance(value, (int, float)):
                target.append(float(value))

    return {
        "available": True,
        "path": _rel(hook_path),
        "metadata": {
            "sim_script_name": str(metadata.get("sim_script_name") or ""),
            "sim_script_hash": str(metadata.get("sim_script_hash") or ""),
            "sim_family": str(metadata.get("sim_family") or ""),
            "sim_version": str(metadata.get("sim_version") or ""),
            "feedback_mode": str(metadata.get("appendix_c_split_feedback_mode") or ""),
            "feedback_policy_id": str(metadata.get("appendix_c_split_feedback_policy_id") or ""),
            "feedback_coupling_beta": metadata.get("appendix_c_split_feedback_coupling_beta"),
            "split_run_id": str(metadata.get("appendix_c_split_run_id") or ""),
        },
        "execute_steps": sorted(set(step for step in execute_steps if step >= 0)),
        "feedback_active_steps": sorted(set(step for step in feedback_active_steps if step >= 0)),
        "feedback_core_coupling_steps": sorted(set(step for step in feedback_core_steps if step >= 0)),
        "feedback_fail_closed_true_steps": sorted(
            set(step for step in feedback_fail_closed_true_steps if step >= 0)
        ),
        "feedback_modes_seen": sorted(modes),
        "scalar_pair_key_examples": scalar_pair_key_examples[:16],
        "coefficient_mean_minmax": {
            "mean_min": min(coefficient_means) if coefficient_means else None,
            "mean_max": max(coefficient_means) if coefficient_means else None,
            "coeff_min_min": min(coefficient_mins) if coefficient_mins else None,
            "coeff_max_max": max(coefficient_maxs) if coefficient_maxs else None,
        },
    }


def _run_v23_old_mode(source_run: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    out_root = _repo(args.out_root)
    run_dir = out_root / "v23_old_mode_49y_style_single_row"
    telemetry_dir = run_dir / "telemetry"
    checkpoint_dir = run_dir / "native_c_checkpoints"
    if args.allow_overwrite and run_dir.exists():
        shutil.rmtree(run_dir)
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    cmd = _rewrite_command_for_v23([str(x) for x in source_run["command"]], run_dir)
    steps = int(_arg_value(cmd, "--headless-steps") or 120)
    cuda_device = str(args.cuda_device or source_run.get("cuda_device") or "0")
    entry = {
        "row_id": "30h_h5_v23_old_mode_49y_style_single_row",
        "source_49y_row_id": str(source_run.get("row_id") or ""),
        "source_49y_hook_stream": source_run.get("hook_stream"),
        "run_dir": _rel(run_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "cuda_device": cuda_device,
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry

    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-30h-h5"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(int(args.field_downsample)),
            "RC_READBACK_FIELD_INTERVAL": str(int(args.field_interval)),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": str(steps),
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": cuda_device,
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    checkpoints = sorted(checkpoint_dir.rglob("*.npz"), key=lambda path: path.stat().st_mtime)
    checkpoint_sidecars = sorted(checkpoint_dir.rglob("*.json"), key=lambda path: path.stat().st_mtime)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _latest(telemetry_dir, "*.jsonl"),
            "field_dump": _latest(telemetry_dir, "*.fields.npz"),
            "checkpoint_npz": _rel(checkpoints[-1]) if checkpoints else None,
            "checkpoint_sidecar": _rel(checkpoint_sidecars[-1]) if checkpoint_sidecars else None,
            "status": "pass" if proc.returncode == 0 else "fail",
        }
    )
    if proc.returncode != 0 and log_path.exists():
        entry["log_tail"] = "\n".join(log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-40:])
    return entry


def main() -> None:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_manifest = _load_json(args.source_49y_manifest)
    source_run = _selected_source_run(source_manifest, args)
    old_feedback_policy_path = _arg_value([str(x) for x in source_run["command"]], "--appendix-c-split-feedback-policy-path")
    old_policy = _policy_contract(old_feedback_policy_path)

    run_entry = _run_v23_old_mode(source_run, args)
    v23_hook = _parse_hook(run_entry.get("hook_stream"))
    source_hook = _parse_hook(source_run.get("hook_stream"))

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_compiled_runtime_exists": SIM_V23.exists(),
        "old_policy_mode_is_masked_flux": old_policy["selected_mode"] == "masked_flux_coefficients_v1",
        "old_policy_has_no_scalar_pair_contract": not bool(old_policy["has_scalar_pair_feedback_contract"]),
        "old_command_contains_no_scalar_pair_flags": all(
            "scalar_pair" not in str(part) and "scalar-pair" not in str(part)
            for part in run_entry.get("command", [])
        ),
        "v23_run_passed": str(run_entry.get("status")) in {"pass", "dry_run"},
        "v23_hook_available": bool(v23_hook.get("available")) if not args.dry_run else True,
        "v23_metadata_reports_v23_script": (
            v23_hook.get("metadata", {}).get("sim_script_name") == "simulation-v23-cuda.py"
            if not args.dry_run
            else True
        ),
        "v23_feedback_mode_is_masked_flux": (
            v23_hook.get("metadata", {}).get("feedback_mode") == "masked_flux_coefficients_v1"
            if not args.dry_run
            else True
        ),
        "v23_execute_split_reached": bool(v23_hook.get("execute_steps")) if not args.dry_run else True,
        "v23_feedback_core_coupling_reached": bool(v23_hook.get("feedback_core_coupling_steps"))
        if not args.dry_run
        else True,
        "v23_feedback_not_fail_closed": not bool(v23_hook.get("feedback_fail_closed_true_steps"))
        if not args.dry_run
        else True,
        "v23_old_mode_has_no_scalar_pair_telemetry_keys": not bool(v23_hook.get("scalar_pair_key_examples"))
        if not args.dry_run
        else True,
        "source_v22_old_mode_reference_available": bool(source_hook.get("available")),
        "source_v22_old_mode_reference_reached_feedback_core": bool(
            source_hook.get("feedback_core_coupling_steps")
        ),
    }
    pass_count = sum(1 for value in checks.values() if bool(value))
    all_checks_pass = all(bool(value) for value in checks.values())

    manifest = {
        "schema_name": "P30_30H_H5_V23OldModeCompatibilityManifest",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "phase_status": "dry_run" if args.dry_run else ("run_passed" if run_entry.get("status") == "pass" else "run_failed"),
        "intro": INTRO,
        "source_49y_manifest": _rel(args.source_49y_manifest),
        "source_49y_row": {
            "row_id": source_run.get("row_id"),
            "hook_stream": source_run.get("hook_stream"),
            "cuda_device": source_run.get("cuda_device"),
        },
        "old_feedback_policy": old_policy,
        "run": run_entry,
    }
    summary = {
        "schema_name": "P30_30H_H5_V23OldModeCompatibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "30H-H5",
        "phase_status": "h5_complete" if all_checks_pass else "h5_incomplete",
        "promotion_status": "non_promoting_compatibility_verification",
        "intro": INTRO,
        "classification_ladder": CLASSES,
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
            "source_49y_manifest": _rel(args.source_49y_manifest),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "manifest_path": _rel(out_root / f"{args.artifact_stem}_manifest.json"),
        "checks": checks,
        "check_pass_count": pass_count,
        "check_total_count": len(checks),
        "old_feedback_policy": old_policy,
        "v23_hook_audit": v23_hook,
        "source_v22_hook_audit": source_hook,
        "interpretation": {
            "h5": (
                "v23 old-mode compatibility is verified when the legacy masked-flux policy "
                "runs without scalar-pair fields, reaches execute_split, and applies old "
                "split-feedback core coupling without scalar-pair telemetry leakage."
            ),
            "claim_ceiling": (
                "H5 is compatibility verification only. It does not test scalar-pair feedback "
                "or classify post-split geometry."
            ),
        },
    }

    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(manifest_path, manifest)
    _write_json(summary_path, summary)
    _write_json(ladder_path, CLASSES)
    _write_json(args.summary_config, summary)

    report_lines = [
        "# P30 30H H5 v23 Old-Mode Compatibility",
        "",
        f"Status: {summary['phase_status']}",
        "",
        INTRO.strip(),
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        report_lines.append(f"- {'PASS' if value else 'FAIL'}: `{key}`")
    report_lines.extend(
        [
            "",
            "## Interpretation",
            "",
            summary["interpretation"]["h5"],
            "",
            summary["interpretation"]["claim_ceiling"],
            "",
        ]
    )
    _write_text(report_path, "\n".join(report_lines))
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{pass_count}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
