#!/usr/bin/env python3
"""P30 Step 48D: paired-anchor Appendix-C execute-eligibility probe."""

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


STEP48B_ROOT = ROOT / "outputs/p30/step48b-stable-prepare-search-v1"
STEP48B_MANIFEST = STEP48B_ROOT / "p30_step48b_stable_prepare_search_manifest.json"
STEP48B_SUMMARY = STEP48B_ROOT / "p30_step48b_stable_prepare_search_summary.json"
STEP48C_SUMMARY = (
    ROOT
    / "outputs/p30/step48c-stable-late-prepare-classifier-v1/"
    / "p30_step48c_stable_late_prepare_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48d_paired_anchor_execute_eligibility_summary_v1.json"


STEP48D_INTRO = """\
Preserving the pair is not about promoting both. It is about keeping the
distinction alive while testing the next rung.

If we jump to only 48B_y3180_northcap30, then a split result would be ambiguous:
did it work because late prepare matters, or did it fail because gate competence
was too weak?

If we jump to only 48B_y3170_northcap40, the reverse ambiguity appears: did gate
help, or did reduced late/loaded prepare make the object worse?

The pair is the smallest useful experimental instrument we currently have for
asking whether execute-split eligibility follows loaded/late prepare, follows
gate competence, needs both, or shows that prepare-only is still insufficient.

So preserve the pair means: carry both forward as anchor/comparator, under the
same policy and regime, until the next observation tells us whether one axis
dominates, both are required, or neither is enough. It is the observation-first
method continuing: do not collapse a split property back into one predicted
winner too early.
"""


STEP48D_CLASSES = [
    {
        "class_id": "step48d_prepared_hash_execute_reached",
        "definition": "execute_split status is reached under an expected prepare hash from Step 48B.",
        "promotion_allowed": "split_execution_telemetry_only",
        "introduced_by": "P30 Step 48D",
    },
    {
        "class_id": "step48d_paired_axes_execute_comparator",
        "definition": "loaded/late anchor and gate-adjacent comparator are both carried into execute mode.",
        "promotion_allowed": "paired_axis_comparison_only",
        "introduced_by": "P30 Step 48D",
    },
    {
        "class_id": "step48d_no_post_split_basin_audit",
        "definition": "execute_split telemetry was not followed by post-split persistence or basin-object audit.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48D",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 48D paired-anchor execute-eligibility probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step48b-summary", type=Path, default=STEP48B_SUMMARY)
    parser.add_argument("--step48c-summary", type=Path, default=STEP48C_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step48d_paired_anchor_execute_eligibility")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--prepare-hash-strategy", choices=["latest", "first", "middle"], default="latest")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _read_prepare_hash_records(run: dict[str, Any]) -> list[dict[str, Any]]:
    hook = ROOT / str(run["hook_stream"])
    records: list[dict[str, Any]] = []
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            prepare_hash = str(record.get("appendix_c_split_prepare_hash") or "")
            if not prepare_hash:
                continue
            records.append(
                {
                    "step": int(record.get("step") or 0),
                    "prepare_hash": prepare_hash,
                    "split_status": record.get("appendix_c_split_status"),
                    "split_reason": record.get("appendix_c_split_reason"),
                    "action_status": record.get("appendix_c_action_status"),
                    "event_status": record.get("appendix_c_event_status"),
                    "daughter_count": int(record.get("appendix_c_split_daughter_count") or 0),
                    "support_seed_count": int(record.get("appendix_c_action_support_seed_count") or 0),
                    "mu_hat": record.get("normal_form_authoritative_mu_hat"),
                    "sigma_hat": record.get("normal_form_authoritative_sigma_hat"),
                }
            )
    return records


def _select_prepare_hash(run: dict[str, Any], strategy: str) -> dict[str, Any]:
    records = _read_prepare_hash_records(run)
    if not records:
        raise ValueError(f"{run['row_id']} has no prepare hash records")
    records = sorted(records, key=lambda item: int(item["step"]))
    if strategy == "first":
        selected = records[0]
    elif strategy == "middle":
        selected = records[len(records) // 2]
    else:
        selected = records[-1]
    return {
        "selected_prepare_hash": selected["prepare_hash"],
        "selected_prepare_step": int(selected["step"]),
        "selected_prepare_strategy": strategy,
        "available_prepare_hash_count": len(records),
        "available_prepare_steps": [int(item["step"]) for item in records],
        "selected_prepare_record": selected,
    }


def _selected_runs(
    *,
    manifest: dict[str, Any],
    step48c: dict[str, Any],
    strategy: str,
) -> list[dict[str, Any]]:
    primary = str(step48c["classification_result"]["primary_anchor"])
    comparator = str(step48c["classification_result"]["paired_comparator"])
    roles = {
        primary: "loaded_late_prepare_anchor",
        comparator: "gate_adjacent_prepare_comparator",
    }
    rows: list[dict[str, Any]] = []
    for run in manifest["runs"]:
        if str(run.get("load_id")) not in roles:
            continue
        if str(run.get("status")) != "pass":
            raise ValueError(f"source run {run.get('row_id')} is not pass")
        selected = _select_prepare_hash(run, strategy)
        row = dict(run)
        row.update(selected)
        row["source_prepare_row_id"] = run["row_id"]
        row["row_id"] = f"48d_execute_{run['load_id']}_seed{int(run['seed'])}"
        row["row_role"] = roles[str(run["load_id"])]
        row["row_family"] = "48D_paired_anchor_execute_eligibility"
        row["packet_id"] = run["packet_id"]
        rows.append(row)
    return sorted(rows, key=lambda item: (str(item["load_id"]), int(item["seed"])))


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
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step48d"),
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
    assignments: list[tuple[dict[str, Any], str]] = []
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


def _parse_execute_row(row: dict[str, Any]) -> dict[str, Any]:
    hook = ROOT / str(row["hook_stream"])
    status_counts: Counter[str] = Counter()
    reason_counts: Counter[str] = Counter()
    action_reason_counts: Counter[str] = Counter()
    prepare_hash_steps: list[int] = []
    expected_hash_steps: list[int] = []
    executed_steps: list[int] = []
    mismatch_steps: list[int] = []
    execution_examples: list[dict[str, Any]] = []
    sampled_count = 0
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            if bool(record.get("normal_form_witness_sampled")):
                sampled_count += 1
            status = str(record.get("appendix_c_split_status") or "none")
            reason = str(record.get("appendix_c_split_reason") or "none")
            status_counts[status] += 1
            reason_counts[reason] += 1
            action_reason_counts[str(record.get("appendix_c_action_reason") or "none")] += 1
            prepare_hash = str(record.get("appendix_c_split_prepare_hash") or "")
            if prepare_hash:
                prepare_hash_steps.append(step)
            if prepare_hash and prepare_hash == str(row["selected_prepare_hash"]):
                expected_hash_steps.append(step)
            if status == "split_executed":
                executed_steps.append(step)
                if len(execution_examples) < 8:
                    execution_examples.append(
                        {
                            "step": step,
                            "reason": reason,
                            "prepare_hash_match_pass": record.get("appendix_c_split_prepare_hash_match_pass"),
                            "daughter_count": record.get("appendix_c_split_daughter_count"),
                            "committed_daughter_count": record.get("appendix_c_split_committed_daughter_count"),
                            "committed_support_budget_used": record.get(
                                "appendix_c_split_committed_support_budget_used"
                            ),
                            "event_id": record.get("appendix_c_split_event_id"),
                        }
                    )
            if reason == "prepare_hash_mismatch_execute":
                mismatch_steps.append(step)
    return {
        "row_id": row["row_id"],
        "source_prepare_row_id": row["source_prepare_row_id"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "row_role": row["row_role"],
        "packet_id": row["packet_id"],
        "selected_prepare_step": int(row["selected_prepare_step"]),
        "selected_prepare_strategy": row["selected_prepare_strategy"],
        "selected_prepare_hash": row["selected_prepare_hash"],
        "sampled_count": sampled_count,
        "prepare_hash_steps": prepare_hash_steps,
        "expected_hash_steps": expected_hash_steps,
        "executed_split_steps": executed_steps,
        "executed_split_count": len(executed_steps),
        "prepare_hash_mismatch_steps": mismatch_steps,
        "split_status_counts": dict(sorted(status_counts.items())),
        "split_reason_counts": dict(sorted(reason_counts.items())),
        "action_reason_counts": dict(sorted(action_reason_counts.items())),
        "execution_examples": execution_examples,
    }


def _aggregate_execution(row_audits: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in row_audits:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, rows in sorted(by_load.items()):
        status = Counter()
        reasons = Counter()
        for row in rows:
            status.update(row["split_status_counts"])
            reasons.update(row["split_reason_counts"])
        out[load_id] = {
            "row_count": len(rows),
            "executed_seed_count": sum(1 for row in rows if int(row["executed_split_count"]) > 0),
            "executed_split_count": sum(int(row["executed_split_count"]) for row in rows),
            "selected_prepare_steps": [int(row["selected_prepare_step"]) for row in rows],
            "executed_steps": [step for row in rows for step in row["executed_split_steps"]],
            "expected_hash_match_steps": [step for row in rows for step in row["expected_hash_steps"]],
            "prepare_hash_mismatch_count": sum(len(row["prepare_hash_mismatch_steps"]) for row in rows),
            "split_status_counts": dict(sorted(status.items())),
            "split_reason_counts": dict(sorted(reasons.items())),
        }
    return out


def _summary_from_manifest(
    manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
) -> dict[str, Any]:
    step48b = _load_json(_repo_path(args.step48b_summary))
    step48c = _load_json(_repo_path(args.step48c_summary))
    row_audits = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(row_audits)
    primary = str(step48c["classification_result"]["primary_anchor"])
    comparator = str(step48c["classification_result"]["paired_comparator"])
    primary_exec = int((execution.get(primary) or {}).get("executed_seed_count") or 0)
    comparator_exec = int((execution.get(comparator) or {}).get("executed_seed_count") or 0)
    row_count = int((execution.get(primary) or {}).get("row_count") or 0)
    comparator_count = int((execution.get(comparator) or {}).get("row_count") or 0)
    all_pair_execute = bool(primary_exec == row_count and comparator_exec == comparator_count and row_count > 0)
    if all_pair_execute:
        verdict = "step48d_prepared_hash_execute_reached_for_pair_non_promoting"
    elif primary_exec > comparator_exec:
        verdict = "step48d_execute_reached_more_on_loaded_late_anchor_non_promoting"
    elif comparator_exec > primary_exec:
        verdict = "step48d_execute_reached_more_on_gate_adjacent_comparator_non_promoting"
    else:
        verdict = "step48d_execute_not_reached_under_prepared_hash_non_promoting"
    assigned = ["step48d_paired_axes_execute_comparator", "step48d_no_post_split_basin_audit"]
    if primary_exec + comparator_exec > 0:
        assigned.append("step48d_prepared_hash_execute_reached")
    return {
        "schema_name": "P30Step48DPairedAnchorExecuteEligibilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_paired_anchor_execute_eligibility_probe",
        "verdict": verdict,
        "intro": STEP48D_INTRO,
        "source_manifest": _rel(manifest_path),
        "source_step48b_summary": _rel(_repo_path(args.step48b_summary)),
        "source_step48c_summary": _rel(_repo_path(args.step48c_summary)),
        "source_step48b_verdict": step48b.get("verdict"),
        "source_step48c_verdict": step48c.get("verdict"),
        "method": {
            "mode": "paired_anchor_execute_split_with_step48b_prepare_hashes",
            "cuda_dispatched": not bool(args.dry_run),
            "prepare_hash_strategy": args.prepare_hash_strategy,
            "uses_step48b_policy_ids": True,
            "execute_split_requested": True,
            "split_feedback_enabled": False,
            "post_split_persistence_audit": False,
        },
        "paired_axes": {
            "loaded_late_prepare_anchor": primary,
            "gate_adjacent_prepare_comparator": comparator,
            "reason_for_pair": step48c["classification_result"]["reason"],
        },
        "assigned_classes": assigned,
        "execution_metrics": execution,
        "row_execute_audit": row_audits,
        "classification": {
            "primary_executed_seed_count": primary_exec,
            "primary_row_count": row_count,
            "comparator_executed_seed_count": comparator_exec,
            "comparator_row_count": comparator_count,
            "all_pair_rows_execute": all_pair_execute,
            "result_interpretation": (
                "execute_split follows the prepared-hash path for both carried axes; this opens "
                "a split-execution telemetry rung but does not choose between loaded/late prepare "
                "and gate competence, and does not define a basin."
                if all_pair_execute
                else "execute_split did not reach uniformly across the pair; classify the asymmetry before any post-split audit."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "first_split_execution_probe": True,
            "uses_expected_prepare_hash_from_step48b": True,
            "no_split_feedback": True,
            "no_post_split_persistence_audit": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "Classify 48D execution result. If both axes execute, the next rung is a post-split "
            "persistence/object audit with paired controls, not an identity or basin claim."
        ),
    }


def _write_ladder(out_root: Path) -> None:
    step48c_ladder = (
        ROOT
        / "outputs/p30/step48c-stable-late-prepare-classifier-v1/"
        / "p30_step48c_classification_ladder_v15.json"
    )
    ladder = _load_json(step48c_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP48D_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48DExecuteEligibilityClassificationLadderV16"
    out["schema_version"] = "1.0.0"
    out["status"] = "step48d_execute_eligibility_extension"
    out["classes"] = classes
    _write_json(out_root / "p30_step48d_classification_ladder_v16.json", out)


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    row_path = out_root / f"{args.artifact_stem}_row_execute_audit.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_execute_audit"]) + "\n",
        encoding="utf-8",
    )
    _write_ladder(out_root)
    lines = [
        "# P30 Step 48D - Paired-Anchor Execute-Eligibility Probe",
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
        "## Execution Metrics",
        "",
        "| load | role | executed seeds | executed steps | selected prepare steps | mismatch count |",
        "|---|---|---:|---:|---|---:|",
    ]
    roles = {
        summary["paired_axes"]["loaded_late_prepare_anchor"]: "loaded_late_prepare_anchor",
        summary["paired_axes"]["gate_adjacent_prepare_comparator"]: "gate_adjacent_prepare_comparator",
    }
    for load_id, item in summary["execution_metrics"].items():
        lines.append(
            f"| {load_id} | {roles.get(load_id, '')} | {item['executed_seed_count']} / {item['row_count']} | "
            f"{item['executed_split_count']} | {item['selected_prepare_steps']} | "
            f"{item['prepare_hash_mismatch_count']} |"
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
            "48D is the first split-execution telemetry probe for the paired Step 48 axes.",
            "It uses expected prepare hashes from Step 48B and keeps split feedback disabled.",
            "No post-split persistence audit is run here. No basin, identity, abundance,",
            "commitment, learning, or collapse claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    contract = _load_json(_repo_path(args.contract))
    plan = _load_json(_repo_path(args.plan))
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
    source_manifest = _load_json(_repo_path(args.step48b_manifest))
    step48c = _load_json(_repo_path(args.step48c_summary))
    rows = _selected_runs(manifest=source_manifest, step48c=step48c, strategy=args.prepare_hash_strategy)
    policies = source_manifest["policies"]
    manifest: dict[str, Any] = {
        "schema_name": "P30Step48DPairedAnchorExecuteEligibilityManifest",
        "schema_version": "1.0.0",
        "purpose": "Carry the Step 48C pair into execute_split mode using Step 48B prepare hashes.",
        "intro": STEP48D_INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_step48b_manifest": _rel(_repo_path(args.step48b_manifest)),
        "source_step48c_summary": _rel(_repo_path(args.step48c_summary)),
        "prepare_hash_strategy": args.prepare_hash_strategy,
        "policies": policies,
        "paired_axes": {
            "loaded_late_prepare_anchor": step48c["classification_result"]["primary_anchor"],
            "gate_adjacent_prepare_comparator": step48c["classification_result"]["paired_comparator"],
        },
        "claim_boundary": {
            "first_split_execution_probe": True,
            "uses_step48b_prepare_hashes": True,
            "no_split_feedback": True,
            "no_post_split_persistence_audit": True,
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
                "available_prepare_steps": row["available_prepare_steps"],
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
