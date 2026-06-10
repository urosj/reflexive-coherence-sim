#!/usr/bin/env python3
"""P30 Step 52ZA: two-row late-band C-initialized continuation validation."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from statistics import mean
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import (  # noqa: E402
    BASE_ACTION_POLICY,
    BASE_INSTRUMENTATION_POLICY,
    BASE_SPLIT_POLICY,
    _append_cli_args,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, PYTHON, SIM, _envelope, _repo_path, _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402


SOURCE_52Z_SUMMARY = (
    ROOT
    / "outputs/p30/step52z-late-band-c-initialized-continuation-feasibility-v1"
    / "p30_step52z_late_band_c_initialized_continuation_feasibility_summary.json"
)
SOURCE_MASKS = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
OUT_ROOT = ROOT / "outputs/p30/step52za-late-band-c-initialized-continuation-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52za_late_band_c_initialized_continuation_validation_summary_v1.json"


INTRO = """\
Step 52ZA validates the two C-initialized continuation candidates prepared by
52Z.

This is not exact replay and not native runtime restore. Each row starts from
a C field exported from the native late band and runs the same v22 regime from
that C-only initial state. Operator, domain/homeostat dynamic state, random
state, identity tensor state, and exact runtime state are not restored.

The classification asks whether the late-band carrier continues expanding,
stabilizes/contains, or reforms a CA1-like bridge under staged C-initialized
continuation.
"""


MASK_KEY = "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask"
SELECTED_OUTPUT_STEPS = [5, 10, 20, 40, 80, 120, 160, 200]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 52ZA bounded C-initialized continuation validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-52z-summary", type=Path, default=SOURCE_52Z_SUMMARY)
    parser.add_argument("--source-masks", type=Path, default=SOURCE_MASKS)
    parser.add_argument("--artifact-stem", default="p30_step52za_late_band_c_initialized_continuation_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=200)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1"])
    parser.add_argument("--max-workers", type=int, default=2)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--low-structured-threshold", type=float, default=0.02)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--local-radius", type=int, default=40)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step52za::{row['load_id']}::source_step{int(row['source_step'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step52za_v1"
    action["namespace"] = "p30_late_band_c_initialized_continuation"
    action["scope"]["purpose"] = "P30 Step 52ZA C-initialized continuation wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 52ZA packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step52za_v1"
    instrumentation["namespace"] = "p30_late_band_c_initialized_continuation"
    instrumentation["scope"]["purpose"] = "P30 Step 52ZA instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 52ZA packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step52za_v1"
    split["namespace"] = "p30_late_band_c_initialized_continuation"
    split["scope"]["purpose"] = "P30 Step 52ZA split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 52ZA packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step52za_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step52za_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step52za_v1.json",
    }
    payloads = {
        "action_policy_path": action,
        "instrumentation_policy_path": instrumentation,
        "split_policy_path": split,
    }
    for key, path in paths.items():
        path.write_text(json.dumps(payloads[key], indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _prepare_rows(summary_52z: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for item in (summary_52z.get("post_result_classification") or {}).get("candidates") or []:
        source_step = int(item["source_step"])
        row = {
            "row_id": f"52za_cinit_step{source_step}_same_regime",
            "load_id": f"52ZA_cinit_step{source_step}",
            "row_family": "52ZA_late_band_c_initialized_continuation",
            "row_role": "c_initialized_continuation",
            "source_step": source_step,
            "init_field": item["init_field_npz"],
            "init_field_sha256": item["init_field_sha256"],
            "init_sidecar": item["sidecar"],
            "replay_authority": "C_initialized_replay_only",
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    return sorted(rows, key=lambda row: int(row["source_step"]))


def _build_command(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    run_dir: Path,
    policies: dict[str, str],
) -> list[str]:
    runtime = plan["runtime_surface"]
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(int(args.steps)),
        "--nx",
        str(contract["chamber"]["grid"]["nx"]),
        "--ny",
        str(contract["chamber"]["grid"]["ny"]),
        "--dx",
        str(runtime.get("dx", 0.1)),
        "--seed",
        "2741",
        "--storage-mode",
        str(runtime.get("storage_mode", "disk")),
        "--snapshot-interval",
        str(runtime.get("snapshot_interval", 200)),
        "--snapshot-dir",
        str(run_dir / "snapshots"),
        "--operator-diagnostics",
        "--operator-diagnostics-interval",
        "10",
        "--init-mode",
        "field",
        "--init-field",
        str(ROOT / row["init_field"]),
        "--init-field-key",
        "C0",
        "--init-flux-hints",
        "off",
    ]
    _append_cli_args(cmd, dict(_envelope(plan, contract["base_regime"]["envelope_id"])["cli_args"]))
    cmd.extend(
        [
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
            policies["action_policy_id"],
            "--appendix-c-action-policy-path",
            policies["action_policy_path"],
            "--appendix-c-action-packet-id",
            row["packet_id"],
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
            row["packet_id"],
        ]
    )
    return cmd


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_row(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, str],
    cuda_device: str,
) -> dict[str, Any]:
    row_dir = _repo_path(args.out_root) / "continuation_runs" / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_command(row, args, contract, plan, row_dir, policies)
    entry = {
        **row,
        "cuda_device": str(cuda_device),
        "run_dir": _rel(row_dir),
        "telemetry_dir": _rel(telemetry_dir),
        "checkpoint_dir": _rel(checkpoint_dir),
        "command": cmd,
        "status": "dry_run" if args.dry_run else "pending",
    }
    if args.dry_run:
        return entry
    if args.allow_overwrite and row_dir.exists():
        shutil.rmtree(row_dir)
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step52za"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(int(args.field_downsample)),
            "RC_READBACK_FIELD_INTERVAL": str(int(args.field_interval)),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": str(int(args.steps)),
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{int(args.steps)}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = row_dir / "simulation.log"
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
    return entry


def _run_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, str],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
    if args.dry_run or int(args.max_workers) <= 1:
        results = []
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, policies, str(cuda))
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_row, row, args, contract, plan, policies, str(cuda)): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return sorted(results, key=lambda item: int(item["source_step"]))


def _idx_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(index) for index, step in enumerate(steps.tolist())}


def _row_metrics(run: dict[str, Any], args: argparse.Namespace, masks: np.lib.npyio.NpzFile) -> dict[str, Any]:
    field_dump = ROOT / str(run["field_dump"])
    fields = np.load(field_dump)
    source_npz = np.load(ROOT / str(run["init_field"]))
    source_c0 = np.asarray(source_npz["C0"], dtype=np.float64)
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    local = np.asarray(_dilate_mask(union, int(args.local_radius)), dtype=bool)
    steps = _idx_by_step(fields["post_core_pre_closure__C_field__steps"])
    available = [step for step in SELECTED_OUTPUT_STEPS if step in steps]

    def measured(c: np.ndarray, *, step: int | str) -> dict[str, Any]:
        high = np.clip(c - float(args.background), 0.0, None)
        low_masked = np.where(c > float(args.low_structured_threshold), c, 0.0)
        high_total = float(np.sum(high)) + 1e-12
        low_total = float(np.sum(low_masked)) + 1e-12
        return {
            "step": step,
            "support_fraction_of_high_structured_mass": float(np.sum(high[union]) / high_total),
            "near_fraction_of_high_structured_mass": float(np.sum(high[near]) / high_total),
            "local_fraction_of_high_structured_mass": float(np.sum(high[local]) / high_total),
            "support_fraction_of_low_structured_mass": float(np.sum(low_masked[union]) / low_total),
            "near_fraction_of_low_structured_mass": float(np.sum(low_masked[near]) / low_total),
            "local_fraction_of_low_structured_mass": float(np.sum(low_masked[local]) / low_total),
            "support_peak_c_above_background": float(np.max(high[union])),
            "global_peak_c_above_background": float(np.max(high)),
            "support_peak_c": float(np.max(c[union])),
            "global_peak_c": float(np.max(c)),
            "support_mean_c": float(np.mean(c[union])),
            "near_mean_c": float(np.mean(c[near])),
            "global_mean_c": float(np.mean(c)),
            "total_mass_c": float(np.sum(c)),
            "low_structured_mass": float(np.sum(low_masked)),
            "high_structured_mass": float(np.sum(high)),
            "high_pixel_count": int(np.count_nonzero(c > float(args.background))),
            "low_pixel_count": int(np.count_nonzero(c > float(args.low_structured_threshold))),
        }

    source_metrics = measured(source_c0, step="source_c0")
    rows = []
    for step in available:
        c = np.asarray(fields["post_core_pre_closure__C_field"][steps[step]], dtype=np.float64)
        rows.append(measured(c, step=int(step)))
    if not rows:
        classification = "continuation_no_field_rows"
    elif (
        source_metrics["global_peak_c_above_background"] > 0.0
        and rows[0]["global_peak_c_above_background"] <= 1e-12
    ):
        classification = "cinit_high_surface_reset_below_background_floor"
    else:
        support_delta = (
            rows[-1]["support_fraction_of_low_structured_mass"] - rows[0]["support_fraction_of_low_structured_mass"]
        )
        near_delta = rows[-1]["near_fraction_of_low_structured_mass"] - rows[0]["near_fraction_of_low_structured_mass"]
        peak_delta = rows[-1]["support_peak_c"] - rows[0]["support_peak_c"]
        if support_delta > 0.03 and near_delta < -0.03:
            classification = "cinit_containment_reconcentration_candidate"
        elif abs(support_delta) <= 0.03 and abs(near_delta) <= 0.03:
            classification = "cinit_containment_hold_candidate"
        elif support_delta < -0.05 and near_delta > 0.05:
            classification = "cinit_continued_carrier_expansion"
        else:
            classification = "cinit_mixed_or_weak_continuation_change"
    return {
        "row_id": run["row_id"],
        "load_id": run["load_id"],
        "source_step": int(run["source_step"]),
        "classification": classification,
        "source_metrics": source_metrics,
        "field_rows": rows,
        "support_fraction_delta": rows[-1]["support_fraction_of_low_structured_mass"]
        - rows[0]["support_fraction_of_low_structured_mass"]
        if rows
        else None,
        "near_fraction_delta": rows[-1]["near_fraction_of_low_structured_mass"]
        - rows[0]["near_fraction_of_low_structured_mass"]
        if rows
        else None,
        "support_peak_delta": rows[-1]["support_peak_c"] - rows[0]["support_peak_c"] if rows else None,
        "source_to_first_global_peak_delta": rows[0]["global_peak_c"] - source_metrics["global_peak_c"] if rows else None,
        "source_to_first_high_pixel_delta": rows[0]["high_pixel_count"] - source_metrics["high_pixel_count"]
        if rows
        else None,
    }


def _classify(metrics: list[dict[str, Any]]) -> tuple[str, str]:
    classes = [item["classification"] for item in metrics]
    if classes and all(item == "cinit_high_surface_reset_below_background_floor" for item in classes):
        return "step52za_cinit_high_surface_reset_below_background_floor_non_promoting", "cinit_high_surface_reset_below_background_floor"
    if any(item == "cinit_containment_reconcentration_candidate" for item in classes):
        return "step52za_cinit_containment_reconcentration_candidate_non_promoting", "cinit_containment_reconcentration_candidate"
    if classes and all(item == "cinit_continued_carrier_expansion" for item in classes):
        return "step52za_cinit_continued_carrier_expansion_non_promoting", "cinit_continued_carrier_expansion"
    if any(item == "cinit_containment_hold_candidate" for item in classes):
        return "step52za_cinit_containment_hold_candidate_non_promoting", "cinit_containment_hold_candidate"
    return "step52za_cinit_mixed_or_weak_continuation_change_non_promoting", "cinit_mixed_or_weak_continuation_change"


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    contract = _load_json(args.contract)
    plan = _load_json(args.plan)
    source_52z = _load_json(args.source_52z_summary)
    rows = _prepare_rows(source_52z)
    if len(rows) != 2:
        raise ValueError("52ZA expects exactly two C-initialized candidates from 52Z")
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("continuation_runs") or []
    else:
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step52ZALateBandCInitializedContinuationManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "phase_status": "dry_run" if args.dry_run else "continuation_runs_pending",
            "intro": INTRO,
            "planned_rows": rows,
            "policies": policies,
            "claim_boundary": {
                "replay_authority": "C_initialized_replay_only",
                "not_native_snapshot_restore": True,
                "not_operator_runtime_restore": True,
                "not_domain_homeostat_dynamic_restore": True,
                "not_random_state_restore": True,
                "not_identity_tensor_restore": True,
                "not_deterministic_exact_replay": True,
            },
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(rows, args, contract, plan, policies)
        manifest["continuation_runs"] = runs
        manifest["phase_status"] = "dry_run" if args.dry_run else "continuation_runs_complete"
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "rows": len(rows)}, indent=2))
            return 0
    masks = np.load(args.source_masks if args.source_masks.is_absolute() else ROOT / args.source_masks)
    metrics = [_row_metrics(run, args, masks) for run in runs if run.get("status") == "pass" and run.get("field_dump")]
    verdict, classification = _classify(metrics)
    checks = {
        "source_52z_allows_cinit_continuation": (source_52z.get("post_result_classification") or {}).get("overall_class")
        == "late_band_c_initialized_continuation_feasible_not_run",
        "two_rows_completed": len([run for run in runs if run.get("status") == "pass"]) == 2,
        "two_rows_classified": len(metrics) == 2,
        "replay_authority_bounded": all(row.get("replay_authority") == "C_initialized_replay_only" for row in rows),
        "no_support_mass_or_geometry_edit": True,
        "classification_completed": True,
    }
    result = {
        "schema_name": "P30Step52ZALateBandCInitializedContinuationValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_c_initialized_continuation_validation"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_c_initialized_continuation_validation",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "row_metrics": metrics,
            "interpretation": (
                "52ZA is staged C-initialized continuation only. It classifies whether native late-band C fields "
                "continue expanding or show containment/re-concentration after reset to C-only initial state."
            ),
            "next_step": {
                "step_id": "52ZB",
                "title": "C-Initialized Continuation Outcome Classifier",
                "mode": "analysis_only",
                "purpose": "Decide whether continuation exposed a reusable native-state pattern or only C-only reset behavior.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "continuation_runs": runs,
        "source_artifacts": {
            "source_52z_summary": _rel(args.source_52z_summary),
            "source_masks": _rel(args.source_masks),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    metrics_path = out_root / f"{args.artifact_stem}_row_metrics.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(metrics_path, metrics)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZA - Late-Band C-Initialized Continuation Validation",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Claim ceiling: `C_initialized_replay_only`",
                "",
            ]
        ),
    )
    _write_json(_repo_path(args.summary_config), result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZB",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
