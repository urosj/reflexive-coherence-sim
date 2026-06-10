#!/usr/bin/env python3
"""P30 Step 48F: run paired execute_split with split-feedback coupling enabled."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import _append_cli_args  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    PYTHON,
    SIM,
    _envelope,
    _fmt,
    _repo_path,
    _write_json,
)
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _selected_runs,
)


BASE_FEEDBACK_POLICY = (
    ROOT
    / "experiments/policies/v22/appendix_c_split/"
    / "p22_appendix_c_split_feedback_execution_policy_v1.json"
)
STEP48B_MANIFEST = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_manifest.json"
)
STEP48C_SUMMARY = (
    ROOT
    / "outputs/p30/step48c-stable-late-prepare-classifier-v1/"
    / "p30_step48c_stable_late_prepare_classifier_summary.json"
)
STEP48D_MANIFEST = (
    ROOT
    / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1/"
    / "p30_step48d_paired_anchor_execute_eligibility_manifest.json"
)
STEP48D_SUMMARY = (
    ROOT
    / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1/"
    / "p30_step48d_paired_anchor_execute_eligibility_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48f-split-feedback-intervention-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48f_split_feedback_intervention_summary_v1.json"


STEP48F_INTRO = """\
We have now separated three things that were easy to conflate:

  prepare eligibility
  execute_split event
  post-split geometric consequence

Step 48D proves the policy-gated execute_split event is reachable for the paired
surface. Step 48E proves that, without split feedback, the event does not become
geometry.

That is a useful v22 result because it tells us where the implementation
boundary actually is:

  Appendix-C split execution records a valid event.
  It does not, by itself, alter the PDE substrate.
  Geometry change requires an explicit coupling/intervention layer.

So the ladder is doing its job. It prevented us from calling telemetry a basin,
but also gave us a precise next object: split-feedback coupling as a separate,
testable intervention.
"""


FIELD_KEYS = [
    "post_core_pre_closure__C_field",
    "post_J_postclamp__J_mag_field",
    "post_K_raw__T_rb_trace_field",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 48F split-feedback intervention.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step48c-summary", type=Path, default=STEP48C_SUMMARY)
    parser.add_argument("--step48d-manifest", type=Path, default=STEP48D_MANIFEST)
    parser.add_argument("--step48d-summary", type=Path, default=STEP48D_SUMMARY)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step48f_split_feedback_intervention")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--prepare-hash-strategy", choices=["latest", "first", "middle"], default="latest")
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _write_feedback_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_policies: dict[str, Any],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(base_policy_path)
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step48f_v1"
    policy["namespace"] = "p30_prepare_to_split_ladder"
    policy["scope"]["purpose"] = "P30 Step 48F split-feedback intervention wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 48 paired packet ids and Step 48 policy lineage without changing feedback semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = packet_ids
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step48f_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "feedback_policy_id": policy["policy_id"],
        "feedback_policy_path": _rel(path),
    }


def _build_command(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    run_dir: Path,
) -> list[str]:
    base = contract["base_regime"]
    runtime = plan["runtime_surface"]
    steps = int(args.steps or base["steps"])
    cmd = [
        str(PYTHON),
        str(SIM),
        "--headless",
        "--headless-steps",
        str(steps),
        "--nx",
        str(contract["chamber"]["grid"]["nx"]),
        "--ny",
        str(contract["chamber"]["grid"]["ny"]),
        "--dx",
        str(runtime.get("dx", 0.1)),
        "--seed",
        str(row["seed"]),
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
    _append_cli_args(cmd, dict(_envelope(plan, row["envelope_id"])["cli_args"]))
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
            "--appendix-c-split-mode",
            "execute_split",
            "--appendix-c-split-expected-prepare-hash",
            row["selected_prepare_hash"],
            "--appendix-c-split-feedback-enabled",
            "--appendix-c-split-feedback-policy-id",
            policies["feedback_policy_id"],
            "--appendix-c-split-feedback-policy-path",
            policies["feedback_policy_path"],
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
    policies: dict[str, Any],
    cuda_device: str,
) -> dict[str, Any]:
    out_root = _repo_path(args.out_root)
    row_dir = out_root / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_command(row, args, contract, plan, policies, row_dir)
    entry = {
        "row_id": row["row_id"],
        "source_prepare_row_id": row["source_prepare_row_id"],
        "row_family": row["row_family"],
        "row_role": row["row_role"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "packet_id": row["packet_id"],
        "selected_prepare_hash": row["selected_prepare_hash"],
        "selected_prepare_step": int(row["selected_prepare_step"]),
        "selected_prepare_strategy": row["selected_prepare_strategy"],
        "available_prepare_steps": row["available_prepare_steps"],
        "source_cuda_device": str(row.get("cuda_device")),
        "cuda_device": str(cuda_device),
        "init_field": row["init_field"],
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

    steps = int(args.steps or contract["base_regime"]["steps"])
    field_interval = int(args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(args.field_downsample or contract["base_regime"]["field_downsample"])
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step48f"),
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
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": f"{steps}:S1",
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = row_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    field_dump = _latest(telemetry_dir, "*.fields.npz")
    hook_stream = _latest(telemetry_dir, "*.jsonl")
    checkpoints = sorted(checkpoint_dir.rglob("*.npz"), key=lambda path: path.stat().st_mtime)
    checkpoint_sidecars = sorted(checkpoint_dir.rglob("*.json"), key=lambda path: path.stat().st_mtime)
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": hook_stream,
            "field_dump": field_dump,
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
    policies: dict[str, Any],
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    allowed = {str(item) for item in args.cuda_devices}
    assignments = []
    for index, row in enumerate(rows):
        source_cuda = str(row.get("cuda_device") or "")
        cuda = source_cuda if source_cuda in allowed else str(args.cuda_devices[index % len(args.cuda_devices)])
        assignments.append((row, cuda))
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_row(row, args, contract, plan, policies, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_row, row, args, contract, plan, policies, cuda): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(_repo_path(args.out_root) / f"{args.artifact_stem}_manifest.json", manifest)
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result['cuda_device']} wall={result.get('wall_seconds')}"
            )
    return results


def _field_delta(
    *,
    feedback_field_path: str,
    no_feedback_field_path: str,
    split_step: int,
) -> dict[str, Any]:
    fb_path = ROOT / feedback_field_path
    nf_path = ROOT / no_feedback_field_path
    out: dict[str, Any] = {
        "feedback_field_dump": feedback_field_path,
        "no_feedback_field_dump": no_feedback_field_path,
        "field_compare_available": bool(fb_path.exists() and nf_path.exists()),
        "keys": {},
        "max_abs_delta_post_activation_all_keys": 0.0,
    }
    if not out["field_compare_available"]:
        return out
    with np.load(fb_path) as fb, np.load(nf_path) as nf:
        for key in FIELD_KEYS:
            step_key = f"{key}__steps"
            if key not in fb.files or key not in nf.files or step_key not in fb.files or step_key not in nf.files:
                out["keys"][key] = {"available": False}
                continue
            fb_steps = np.asarray(fb[step_key], dtype=np.int64)
            nf_steps = np.asarray(nf[step_key], dtype=np.int64)
            common = sorted(set(int(x) for x in fb_steps).intersection(int(x) for x in nf_steps))
            fb_idx = {int(step): idx for idx, step in enumerate(fb_steps)}
            nf_idx = {int(step): idx for idx, step in enumerate(nf_steps)}
            max_post = 0.0
            post_steps: list[int] = []
            final = None
            for step in common:
                diff = np.abs(
                    np.asarray(fb[key][fb_idx[step]], dtype=np.float64)
                    - np.asarray(nf[key][nf_idx[step]], dtype=np.float64)
                )
                max_step = float(np.nanmax(diff)) if diff.size else 0.0
                mean_step = float(np.nanmean(diff)) if diff.size else 0.0
                if step > split_step:
                    post_steps.append(step)
                    max_post = max(max_post, max_step)
                if step == common[-1]:
                    final = {"step": int(step), "max_abs": max_step, "mean_abs": mean_step}
            out["keys"][key] = {
                "available": True,
                "common_step_count": len(common),
                "post_activation_common_steps": post_steps,
                "max_abs_delta_post_activation": max_post,
                "final_delta": final,
            }
            out["max_abs_delta_post_activation_all_keys"] = max(
                out["max_abs_delta_post_activation_all_keys"], max_post
            )
    return out


def _parse_feedback_row(row: dict[str, Any], no_feedback_row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    hook = ROOT / str(row["hook_stream"])
    split_step = int(row["selected_prepare_step"])
    execute_steps: list[int] = []
    feedback_active_steps: list[int] = []
    feedback_core_steps: list[int] = []
    feedback_activation_steps: list[int] = []
    feedback_fail_closed = Counter()
    split_reason_counts = Counter()
    feedback_reason_counts = Counter()
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            if str(record.get("appendix_c_split_status") or "none") == "split_executed":
                execute_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_active")):
                feedback_active_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
                feedback_core_steps.append(step)
            activation = record.get("appendix_c_split_feedback_activation_step")
            if activation not in (None, "", 0):
                feedback_activation_steps.append(int(activation))
            feedback_fail_closed[str(record.get("appendix_c_split_feedback_fail_closed"))] += 1
            split_reason_counts[str(record.get("appendix_c_split_reason") or "none")] += 1
            feedback_reason_counts[str(record.get("appendix_c_split_feedback_fail_closed_reason") or "none")] += 1
    delta = _field_delta(
        feedback_field_path=str(row.get("field_dump") or ""),
        no_feedback_field_path=str(no_feedback_row.get("field_dump") or ""),
        split_step=split_step,
    )
    field_delta_present = (
        bool(delta.get("field_compare_available"))
        and float(delta.get("max_abs_delta_post_activation_all_keys") or 0.0) > float(args.field_delta_tolerance)
    )
    return {
        "row_id": row["row_id"],
        "no_feedback_row_id": no_feedback_row["row_id"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "row_role": row["row_role"],
        "split_step": split_step,
        "execute_steps": execute_steps,
        "feedback_active_steps": feedback_active_steps,
        "feedback_core_coupling_steps": feedback_core_steps,
        "feedback_activation_steps": sorted(set(feedback_activation_steps)),
        "feedback_active_after_split": bool(feedback_active_steps),
        "feedback_core_after_split": bool(feedback_core_steps),
        "field_delta": delta,
        "field_delta_present": field_delta_present,
        "split_reason_counts": dict(sorted(split_reason_counts.items())),
        "feedback_fail_closed_counts": dict(sorted(feedback_fail_closed.items())),
        "feedback_fail_closed_reason_counts": dict(sorted(feedback_reason_counts.items())),
    }


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        out[load_id] = {
            "row_count": len(items),
            "execute_seed_count": sum(1 for row in items if row["execute_steps"]),
            "feedback_active_seed_count": sum(1 for row in items if row["feedback_active_after_split"]),
            "feedback_core_seed_count": sum(1 for row in items if row["feedback_core_after_split"]),
            "field_delta_seed_count": sum(1 for row in items if row["field_delta_present"]),
            "max_abs_delta_post_activation_all_keys": max(
                float(row["field_delta"].get("max_abs_delta_post_activation_all_keys") or 0.0)
                for row in items
            )
            if items
            else 0.0,
            "feedback_active_step_count": sum(len(row["feedback_active_steps"]) for row in items),
            "feedback_core_step_count": sum(len(row["feedback_core_coupling_steps"]) for row in items),
        }
    return out


def _summary_from_manifest(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    step48d_manifest = _load_json(_repo_path(args.step48d_manifest))
    no_feedback = {str(row["source_prepare_row_id"]): row for row in step48d_manifest["runs"]}
    rows = [
        _parse_feedback_row(row, no_feedback[str(row["source_prepare_row_id"])], args)
        for row in manifest["runs"]
        if str(row.get("status")) == "pass"
    ]
    aggregate = _aggregate(rows)
    total_feedback = sum(1 for row in rows if row["feedback_core_after_split"])
    total_delta = sum(1 for row in rows if row["field_delta_present"])
    if total_feedback and total_delta:
        verdict = "step48f_split_feedback_couples_into_geometry_non_promoting"
    elif total_feedback:
        verdict = "step48f_feedback_active_without_detected_field_delta_non_promoting"
    else:
        verdict = "step48f_feedback_did_not_activate_non_promoting"
    return {
        "schema_name": "P30Step48FSplitFeedbackInterventionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_split_feedback_intervention",
        "verdict": verdict,
        "intro": STEP48F_INTRO,
        "source_manifest": _rel(manifest_path),
        "source_step48b_manifest": _rel(_repo_path(args.step48b_manifest)),
        "source_step48c_summary": _rel(_repo_path(args.step48c_summary)),
        "source_step48d_manifest": _rel(_repo_path(args.step48d_manifest)),
        "source_step48d_summary": _rel(_repo_path(args.step48d_summary)),
        "method": {
            "mode": "paired_execute_split_with_split_feedback_enabled",
            "cuda_dispatched": not bool(args.dry_run),
            "prepare_hash_strategy": args.prepare_hash_strategy,
            "feedback_policy_id": manifest["policies"]["feedback_policy_id"],
            "split_feedback_layer_enabled": True,
            "comparison": "field deltas are measured against matching Step 48D no-feedback execute rows",
            "field_delta_tolerance": float(args.field_delta_tolerance),
            "field_keys": FIELD_KEYS,
        },
        "aggregate_by_load": aggregate,
        "row_feedback_audit": rows,
        "classification": {
            "feedback_core_rows": total_feedback,
            "field_delta_rows": total_delta,
            "post_split_geometric_consequence_observed": bool(total_feedback and total_delta),
            "basin_object_defined": False,
            "result_interpretation": (
                "Split feedback activates and changes the PDE field relative to no-feedback execute rows. "
                "This is post-split geometric coupling, not yet post-split basin objecthood."
                if total_feedback and total_delta
                else "Split feedback did not produce a detected post-split geometric consequence under this run."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "split_feedback_is_new_intervention_layer": True,
            "not_retroactive_promotion_of_step48d": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "If feedback couples into geometry, classify the feedback-induced geometry before any persistence/basin claim."
        ),
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    row_path = out_root / f"{args.artifact_stem}_row_feedback_audit.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_feedback_audit"]) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 48F - Split Feedback Intervention",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | execute seeds | feedback core seeds | field delta seeds | max post-activation delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['execute_seed_count']} | "
            f"{item['feedback_core_seed_count']} | {item['field_delta_seed_count']} | "
            f"{_fmt(item['max_abs_delta_post_activation_all_keys'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "48F tests split-feedback as a separate intervention layer.",
            "A field delta here is post-split geometric coupling, not basin proof.",
            "No basin, identity, abundance, commitment, learning, or collapse claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        summary = _summary_from_manifest(manifest, manifest_path, args)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
    source_manifest = _load_json(_repo_path(args.step48b_manifest))
    step48c = _load_json(_repo_path(args.step48c_summary))
    rows = _selected_runs(manifest=source_manifest, step48c=step48c, strategy=args.prepare_hash_strategy)
    for row in rows:
        row["row_id"] = f"48f_feedback_{row['load_id']}_seed{int(row['seed'])}"
        row["row_family"] = "48F_split_feedback_intervention"
    packet_ids = [str(row["packet_id"]) for row in rows]
    policies = dict(source_manifest["policies"])
    policies.update(
        _write_feedback_policy_wrapper(
            out_root=out_root,
            base_policy_path=_repo_path(args.base_feedback_policy),
            source_policies=policies,
            packet_ids=packet_ids,
        )
    )
    manifest: dict[str, Any] = {
        "schema_name": "P30Step48FSplitFeedbackInterventionManifest",
        "schema_version": "1.0.0",
        "purpose": "Run Step 48 paired execute_split with split-feedback coupling enabled.",
        "intro": STEP48F_INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_step48b_manifest": _rel(_repo_path(args.step48b_manifest)),
        "source_step48c_summary": _rel(_repo_path(args.step48c_summary)),
        "source_step48d_manifest": _rel(_repo_path(args.step48d_manifest)),
        "prepare_hash_strategy": args.prepare_hash_strategy,
        "policies": policies,
        "claim_boundary": {
            "split_feedback_is_new_intervention_layer": True,
            "not_retroactive_promotion_of_step48d": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "planned_rows": [
            {
                "row_id": row["row_id"],
                "source_prepare_row_id": row["source_prepare_row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "row_role": row["row_role"],
                "packet_id": row["packet_id"],
                "selected_prepare_step": int(row["selected_prepare_step"]),
                "selected_prepare_hash": row["selected_prepare_hash"],
            }
            for row in rows
        ],
        "runs": [],
    }
    _write_json(manifest_path, manifest)
    start = time.time()
    results = _run_rows(rows, args, contract, plan, policies, manifest)
    manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
    manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(manifest_path, manifest)
    if not args.dry_run:
        summary = _summary_from_manifest(manifest, manifest_path, args)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
