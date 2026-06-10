#!/usr/bin/env python3
"""P30 Step 49U: staged C-initialized recurrent split-chain probe."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace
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
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    PYTHON,
    SIM,
    _envelope,
    _repo_path,
    _write_json,
)
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _aggregate_execution,
    _parse_execute_row,
    _run_rows as _run_no_feedback_rows,
)
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _aggregate as _aggregate_feedback_rows,
    _parse_feedback_row,
    _run_rows as _run_feedback_rows,
)
from p30_run_step49j_selector_only_split_neck_cohort import _candidate_catalog  # noqa: E402
from p30_run_step49l_mature_low_delta_selector_validation import (  # noqa: E402
    _args_with,
    _pair_like,
    _pair_row_class,
    _safe,
)
from p30_run_step49p_prepare_backed_selector_stability import _classify_prepare_candidate  # noqa: E402


SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SOURCE_49T_ROOT = ROOT / "outputs/p30/step49t-sequential-prepare-hash-feasibility-audit-v1"
SOURCE_49R_FEEDBACK_MANIFEST = SOURCE_49R_ROOT / "feedback_execute/p30_step49r_feedback_execute_manifest.json"
SOURCE_49R_OUTCOMES = SOURCE_49R_ROOT / "p30_step49r_reproduction_selector_availability_expansion_outcome_rows.jsonl"
SOURCE_49T_PANEL = SOURCE_49T_ROOT / "p30_step49t_sequential_prepare_hash_feasibility_audit_candidate_second_hash_panel.jsonl"
SOURCE_LADDER = SOURCE_49T_ROOT / "p30_step49t_classification_ladder_v38.json"
OUT_ROOT = ROOT / "outputs/p30/step49u-staged-c-initialized-recurrent-split-chain-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49u_staged_c_initialized_recurrent_split_chain_summary_v1.json"


INTRO = """\
Step 49U follows from 49T and changes the object from continuous in-run
recurrent execution to a staged C-initialized recurrent split chain.

49T showed that unchanged v22 cannot authorize parent_hash then post_split_hash
inside one trajectory. But v22 can export the post-split C field, and it can
start a later run from that exported C field under the already validated
C_initialized_replay_only authority.

So 49U asks an observation-first question:

  If we start generation 2 from the post-split C field produced by generation 1,
  does the PDE state produce fresh executable split candidates?

The step intentionally does not reuse the 49S post-split hashes as execution
tokens. Those hashes include run_id, packet_id, step, parent identity, policy
ids, and daughter targets from the first run. A staged run must discover fresh
generation-local prepare hashes, then rerun the same generation-local C start
with the selected hash.

49U therefore runs a bounded staged chain:

  generation 1:
    existing 49R feedback rows supply post-split C checkpoints.

  generation 2 prepare:
    start from generation-1 post-split C checkpoints and discover fresh prepare
    hashes.

  generation 2 execute:
    rerun from the same generation-1 C checkpoints with selected generation-2
    hashes, with matched no-feedback and split-feedback rows.

  generation 3 prepare audit:
    if generation-2 feedback executes, start from selected generation-2
    post-split C checkpoints and ask whether a further prepare surface appears.

The claim ceiling remains P30 diagnostic only. This is not continuous in-run
recurrent split execution, not exact replay, not identity persistence, not
abundance, not a basin object, and not recurrent polarity generation.
"""


CLASSES = [
    {
        "class_id": "step49u_staged_c_initialized_recurrent_split_chain_probe",
        "definition": "Uses C-only checkpoints to stage later split generations without changing v22.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_generation2_prepare_surface_from_post_split_c",
        "definition": "Generation-2 prepare candidates are discovered from generation-1 post-split C checkpoints.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_generation2_execute_reached",
        "definition": "Selected generation-2 local prepare hashes execute in a staged C-initialized rerun.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_generation2_split_feedback_geometry_observed",
        "definition": "Generation-2 split feedback couples into the PDE field under matched no-feedback/feedback comparison.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_generation3_prepare_surface_audited",
        "definition": "Generation-3 prepare availability is audited from generation-2 feedback checkpoints.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_c_initialized_replay_only_boundary",
        "definition": "Only C is carried across generation boundaries; operator/domain/random/identity/latch state is not restored.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
    {
        "class_id": "step49u_no_recurrent_polarity_generation_yet",
        "definition": "49U tests staged split-chain feasibility only and does not promote recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49U",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49U staged C-initialized recurrent split-chain probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49r-feedback-manifest", type=Path, default=SOURCE_49R_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49r-outcomes", type=Path, default=SOURCE_49R_OUTCOMES)
    parser.add_argument("--source-49t-panel", type=Path, default=SOURCE_49T_PANEL)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49u_staged_c_initialized_recurrent_split_chain")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--source-count", type=int, default=4)
    parser.add_argument("--premature-source-count", type=int, default=1)
    parser.add_argument("--selector-count", type=int, default=4)
    parser.add_argument("--premature-control-count", type=int, default=1)
    parser.add_argument("--scar-control-count", type=int, default=0)
    parser.add_argument("--generation3-source-count", type=int, default=3)
    parser.add_argument("--run-generation3-prepare", action=argparse.BooleanOptionalAction, default=True)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=None)
    parser.add_argument("--prepare-field-downsample", type=int, default=None)
    parser.add_argument("--max-selected-per-source", type=int, default=1)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--classification-roi-radius", type=int, default=80)
    parser.add_argument("--classification-min-component-pixels", type=int, default=12)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--high-delta-threshold", type=float, default=0.25)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--selector-pass-fraction", type=float, default=0.50)
    parser.add_argument("--force-validation", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value).strip("_")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step49u::g{int(row['generation'])}::{row['source_chain_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step49u_v1"
    action["namespace"] = "p30_staged_c_initialized_recurrent_split_chain"
    action["scope"]["purpose"] = "P30 Step 49U staged C-initialized split-chain action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49U staged generation packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step49u_v1"
    instrumentation["namespace"] = "p30_staged_c_initialized_recurrent_split_chain"
    instrumentation["scope"]["purpose"] = "P30 Step 49U staged C-initialized split-chain instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49U staged generation packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = sorted(set(packet_ids))
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in sorted(set(packet_ids)) if "premature" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step49u_v1"
    split["namespace"] = "p30_staged_c_initialized_recurrent_split_chain"
    split["scope"]["purpose"] = "P30 Step 49U staged C-initialized split-chain execution wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49U staged generation packet ids without changing Appendix-C semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step49u_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step49u_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step49u_v1.json",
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


def _write_feedback_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_policies: dict[str, Any],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(_repo(base_policy_path))
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49u_v1"
    policy["namespace"] = "p30_staged_c_initialized_recurrent_split_chain"
    policy["scope"]["purpose"] = "P30 Step 49U staged split-feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49U staged generation packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49u_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _build_prepare_command(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    run_dir: Path,
    policies: dict[str, Any],
) -> list[str]:
    runtime = plan["runtime_surface"]
    steps = int(args.steps or contract["base_regime"]["steps"])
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
        ]
    )
    return cmd


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_prepare_row(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    cuda_device: str,
    *,
    phase_dir: Path,
) -> dict[str, Any]:
    row_dir = phase_dir / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_prepare_command(row, args, contract, plan, row_dir, policies)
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
    steps = int(args.steps or contract["base_regime"]["steps"])
    field_interval = int(args.prepare_field_interval or args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(
        args.prepare_field_downsample or args.field_downsample or contract["base_regime"]["field_downsample"]
    )
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step49u"),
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


def _run_prepare_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    manifest: dict[str, Any],
    *,
    phase_dir: Path,
    manifest_path: Path,
) -> list[dict[str, Any]]:
    assignments = [(row, str(args.cuda_devices[index % len(args.cuda_devices)])) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_prepare_row(row, args, contract, plan, policies, cuda, phase_dir=phase_dir)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(
                _run_prepare_row,
                row,
                args,
                contract,
                plan,
                policies,
                cuda,
                phase_dir=phase_dir,
            ): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(manifest_path, manifest)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _source_rows_from_49t(args: argparse.Namespace, contract: dict[str, Any]) -> list[dict[str, Any]]:
    feedback_manifest = _load_json(_repo(args.source_49r_feedback_manifest))
    feedback_by_id = {str(row["row_id"]): row for row in feedback_manifest.get("runs", [])}
    outcomes = _load_jsonl(args.source_49r_outcomes)
    outcomes_by_feedback_id = {str(row["feedback_row_id"]): row for row in outcomes}
    panel = _load_jsonl(args.source_49t_panel)

    selected: list[dict[str, Any]] = []
    used: set[str] = set()
    for item in panel:
        if str(item.get("candidate_class")) != "selected_low_delta_pair_like_second_hash_candidate":
            continue
        source_id = str(item.get("source_feedback_row_id"))
        if source_id in used:
            continue
        if source_id not in feedback_by_id:
            continue
        selected.append(item)
        used.add(source_id)
        if len(selected) >= int(args.source_count):
            break
    for item in panel:
        if int(args.premature_source_count) <= 0:
            break
        if str(item.get("candidate_class")) != "premature_leakage_second_hash_candidate":
            continue
        source_id = str(item.get("source_feedback_row_id"))
        if source_id in used or source_id not in feedback_by_id:
            continue
        selected.append(item)
        used.add(source_id)
        if sum(1 for row in selected if str(row.get("candidate_class")) == "premature_leakage_second_hash_candidate") >= int(args.premature_source_count):
            break

    rows: list[dict[str, Any]] = []
    for index, item in enumerate(selected, start=1):
        source_id = str(item["source_feedback_row_id"])
        source = dict(feedback_by_id[source_id])
        checkpoint_npz = source.get("checkpoint_npz")
        checkpoint_sidecar = source.get("checkpoint_sidecar")
        if not checkpoint_npz:
            raise ValueError(f"source feedback row lacks checkpoint_npz: {source_id}")
        outcome = outcomes_by_feedback_id.get(source_id, {})
        role = (
            "generation1_selector_pair_like_post_split_c_source"
            if str(item.get("candidate_class")) == "selected_low_delta_pair_like_second_hash_candidate"
            else "generation1_premature_leakage_post_split_c_source"
        )
        chain_id = f"49u_src{index:02d}_{_sanitize(str(source.get('load_id')))}_seed{int(source['seed'])}_{str(source.get('selected_prepare_hash'))[:8]}"
        row = {
            "row_id": f"49u_g2_prepare_{chain_id}",
            "source_chain_id": chain_id,
            "generation": 2,
            "row_family": "49U_staged_c_initialized_recurrent_split_chain",
            "row_role": role,
            "control_kind": role,
            "load_id": f"49U_g2_from_{_sanitize(str(source.get('load_id')))}",
            "source_feedback_row_id": source_id,
            "source_generation1_load_id": source.get("load_id"),
            "source_generation1_seed": int(source["seed"]),
            "source_generation1_prepare_hash": source.get("selected_prepare_hash"),
            "source_generation1_prepare_step": source.get("selected_prepare_step"),
            "source_generation1_observed_post_split_class": outcome.get("observed_post_split_class"),
            "source_generation1_pair_like_observed": bool(outcome.get("pair_like_observed")),
            "source_generation1_low_delta_observed": bool(outcome.get("low_delta_observed")),
            "source_generation1_checkpoint_npz": checkpoint_npz,
            "source_generation1_checkpoint_sidecar": checkpoint_sidecar,
            "source_49t_candidate_step": int(item.get("second_candidate_step") or -1),
            "source_49t_candidate_hash": item.get("second_generation_prepare_hash"),
            "seed": int(source["seed"]),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": source.get("envelope_id") or contract["base_regime"]["envelope_id"],
            "init_field": checkpoint_npz,
            "init_sidecar": checkpoint_sidecar,
            "replay_authority": "C_initialized_replay_only",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    return rows


def _prepare_surface(manifest: dict[str, Any], args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    load_ids = sorted({str(row.get("load_id")) for row in manifest.get("runs", [])})
    surface_args = _args_with(args, load_ids=load_ids)
    catalog = [_classify_prepare_candidate(row, surface_args) for row in _candidate_catalog(manifest, surface_args)]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in catalog:
        grouped[str(row.get("prepare_pool_role"))].append(row)
    role_summary: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        role_summary[role] = {
            "row_count": len(items),
            "source_count": len({str(row.get("source_run_row_id")) for row in items}),
            "seed_count": len({int(row.get("seed")) for row in items if row.get("seed") is not None}),
            "load_count": len({str(row.get("load_id")) for row in items}),
            "selector_class_counts": dict(sorted(Counter(str(row.get("selector_class")) for row in items).items())),
            "axis_counts": dict(sorted(Counter(str(row.get("observed_pre_split_axis")) for row in items).items())),
            "load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in items).items())),
        }
    return catalog, {
        "candidate_count": len(catalog),
        "source_run_count": len({str(row.get("source_run_row_id")) for row in catalog}),
        "role_summary": role_summary,
    }


def _balanced_pick(
    pool: list[dict[str, Any]],
    *,
    count: int,
    role: str,
    expected_class: str,
    reason: str,
    used_ids: set[str],
    per_source: Counter[str],
    args: argparse.Namespace,
    prefer_high_score: bool = True,
) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    load_counts: Counter[str] = Counter()
    seed_counts: Counter[int] = Counter()
    while len(selected) < int(count):
        eligible = [
            row
            for row in pool
            if str(row["candidate_id"]) not in used_ids
            and per_source[str(row["source_run_row_id"])] < int(args.max_selected_per_source)
        ]
        if not eligible:
            break

        def sort_key(row: dict[str, Any]) -> tuple[Any, ...]:
            score = _finite(row.get("selector_score"))
            score_key = -score if prefer_high_score else score
            return (
                load_counts[str(row["load_id"])],
                seed_counts[int(row["seed"])],
                score_key,
                str(row["load_id"]),
                int(row["seed"]),
                int(row["prepare_step"]),
            )

        item = dict(sorted(eligible, key=sort_key)[0])
        item["selection_role"] = role
        item["selection_reason"] = reason
        item["expected_class"] = expected_class
        selected.append(item)
        used_ids.add(str(item["candidate_id"]))
        per_source[str(item["source_run_row_id"])] += 1
        load_counts[str(item["load_id"])] += 1
        seed_counts[int(item["seed"])] += 1
    return selected


def _select_panel(catalog: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    selector_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    scar_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "resolved_neck_scar_control_pool"]
    premature_pool = [row for row in catalog if str(row.get("prepare_pool_role")) == "pre_mature_unresolved_control_pool"]
    selector_pool = sorted(selector_pool, key=lambda row: (-_finite(row.get("selector_score")), int(row["prepare_step"])))
    scar_pool = sorted(scar_pool, key=lambda row: (-_finite(row.get("selector_score")), int(row["prepare_step"])))
    premature_pool = sorted(
        premature_pool,
        key=lambda row: (
            str(row.get("selector_class")) != "selector_weak_or_no_polarity",
            _finite(row.get("selector_score")),
            int(row["prepare_step"]),
        ),
    )
    used: set[str] = set()
    per_source: Counter[str] = Counter()
    selected: list[dict[str, Any]] = []
    selected.extend(
        _balanced_pick(
            selector_pool,
            count=int(args.selector_count),
            role="generation2_non_resolved_neck_selector_candidate",
            expected_class="generation2_pair_like_low_delta_or_recurrent_transform_candidate",
            reason="49U staged C-initialized generation-2 mature/non-resolved-neck selector candidate",
            used_ids=used,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            scar_pool,
            count=int(args.scar_control_count),
            role="generation2_resolved_neck_scar_control",
            expected_class="generation2_resolved_single_bipolar_scar_control",
            reason="49U staged C-initialized generation-2 resolved neck-proximal scar control",
            used_ids=used,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            premature_pool,
            count=int(args.premature_control_count),
            role="generation2_pre_mature_unresolved_control",
            expected_class="generation2_boundary_leakage_control",
            reason="49U staged C-initialized generation-2 pre-mature leakage/boundary control",
            used_ids=used,
            per_source=per_source,
            args=args,
            prefer_high_score=False,
        )
    )
    return sorted(
        selected,
        key=lambda row: (str(row["selection_role"]), str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])),
    )


def _row_from_candidate(candidate: dict[str, Any], source_rows: dict[str, dict[str, Any]], *, feedback: bool) -> dict[str, Any]:
    source = dict(source_rows[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _sanitize(str(candidate["load_id"]))
    row_prefix = "49u_g2_feedback" if feedback else "49u_g2_execute"
    row = dict(source)
    source_prepare_row_id = (
        f"{candidate['source_run_row_id']}::step{int(candidate['prepare_step'])}::"
        f"{str(candidate['prepare_hash'])[:12]}"
    )
    row.update(
        {
            "source_prepare_row_id": source_prepare_row_id,
            "source_run_row_id": candidate["source_run_row_id"],
            "row_id": f"{row_prefix}_{load_tag}_seed{int(candidate['seed'])}_step{int(candidate['prepare_step'])}_{role_tag}_{str(candidate['prepare_hash'])[:8]}",
            "row_family": "49U_staged_c_initialized_generation2_execute",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "staged_c_initialized_generation2_fresh_prepare_hash",
            "available_prepare_steps": [],
            "selected_prepare_record": candidate["record"],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate["selector_class"],
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "selector_neck_metric": candidate["neck_metric"],
            "selector_pre_field_step": candidate.get("pre_field_step"),
            "selector_pre_field_available": bool(candidate.get("pre_field_available")),
            "selector_selection_role": str(candidate["selection_role"]),
            "selection_reason": str(candidate["selection_reason"]),
            "expected_class": str(candidate["expected_class"]),
            "observed_pre_split_axis": str(candidate["observed_pre_split_axis"]),
            "prepare_pool_role": str(candidate["prepare_pool_role"]),
        }
    )
    return row


def _execute_summary(manifest: dict[str, Any], manifest_path: Path) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest.get("runs", []) if str(row.get("status")) == "pass"]
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    return {
        "schema_name": "P30Step49UGeneration2NoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_generation2_no_feedback_execute_rows",
        "verdict": (
            "step49u_generation2_selected_hashes_execute_reached_non_promoting"
            if rows and executed_rows == len(rows)
            else "step49u_generation2_selected_hashes_partial_or_no_execute_non_promoting"
        ),
        "source_manifest": _rel(manifest_path),
        "execution_metrics": _aggregate_execution(rows),
        "row_execute_audit": rows,
        "classification": {
            "row_count": len(rows),
            "executed_row_count": executed_rows,
            "all_selected_rows_execute": bool(rows and executed_rows == len(rows)),
        },
    }


def _feedback_summary(manifest: dict[str, Any], manifest_path: Path, no_feedback_manifest: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    no_feedback = {str(row["source_prepare_row_id"]): row for row in no_feedback_manifest.get("runs", [])}
    rows = [
        _parse_feedback_row(row, no_feedback[str(row["source_prepare_row_id"])], args)
        for row in manifest.get("runs", [])
        if str(row.get("status")) == "pass" and str(row.get("source_prepare_row_id")) in no_feedback
    ]
    feedback_core = sum(1 for row in rows if bool(row["feedback_core_after_split"]))
    delta_rows = sum(1 for row in rows if bool(row["field_delta_present"]))
    return {
        "schema_name": "P30Step49UGeneration2FeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_generation2_feedback_execute_rows",
        "verdict": (
            "step49u_generation2_split_feedback_couples_into_geometry_non_promoting"
            if feedback_core and delta_rows
            else "step49u_generation2_split_feedback_no_detected_geometry_non_promoting"
        ),
        "source_manifest": _rel(manifest_path),
        "aggregate_by_load": _aggregate_feedback_rows(rows),
        "row_feedback_audit": rows,
        "classification": {
            "feedback_core_rows": feedback_core,
            "field_delta_rows": delta_rows,
            "post_split_geometric_consequence_observed": bool(feedback_core and delta_rows),
        },
    }


def _run_classifiers(out_root: Path, args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    feedback_manifest = out_root / "generation2_feedback_execute/p30_step49u_generation2_feedback_execute_manifest.json"
    feedback_summary = out_root / "generation2_feedback_execute/p30_step49u_generation2_feedback_execute_summary.json"
    polarity_root = out_root / "generation2_resolvable_polarity_probe"
    pair_root = out_root / "generation2_component_pair_classifier"
    subprocess.run(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py"),
            "--feedback-manifest",
            str(feedback_manifest),
            "--feedback-summary",
            str(feedback_summary),
            "--source-ladder",
            str(_repo(args.source_ladder)),
            "--out-root",
            str(polarity_root),
            "--artifact-stem",
            "p30_step49u_generation2_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49u_generation2_resolvable_polarity_probe_summary_v1.json"),
            "--roi-radius",
            str(int(args.classification_roi_radius)),
            "--min-component-pixels",
            str(int(args.classification_min_component_pixels)),
        ],
        cwd=ROOT,
        text=True,
        check=True,
    )
    subprocess.run(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py"),
            "--step49b-summary",
            str(polarity_root / "p30_step49u_generation2_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49u_generation2_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49u_generation2_component_pair_classifier_summary_v1.json"),
        ],
        cwd=ROOT,
        text=True,
        check=True,
    )
    return (
        _load_json(polarity_root / "p30_step49u_generation2_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49u_generation2_component_pair_classifier_summary.json"),
    )


def _outcome_rows(
    selected: list[dict[str, Any]],
    feedback_manifest: dict[str, Any],
    pair_summary: dict[str, Any],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    selected_by_id = {str(item["candidate_id"]): item for item in selected}
    manifest_by_id = {str(row["source_prepare_row_id"]): row for row in feedback_manifest.get("runs", [])}
    pair_by_row = {str(row["row_id"]): row for row in pair_summary.get("row_classifications", [])}
    rows: list[dict[str, Any]] = []
    for candidate_id, feedback_row in sorted(manifest_by_id.items()):
        selected_row = selected_by_id[candidate_id]
        pair_row = pair_by_row.get(str(feedback_row["row_id"]), {})
        label = _pair_row_class(pair_row) if pair_row else "classification_missing"
        peak_delta = _safe((pair_row.get("metrics") or {}).get("peak_delta_magnitude_max")) if pair_row else 0.0
        low_delta = peak_delta < float(args.low_delta_threshold)
        high_delta = peak_delta >= float(args.high_delta_threshold)
        pair_like = _pair_like(label)
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step": int(selected_row["prepare_step"]),
                "selection_role": selected_row["selection_role"],
                "selection_reason": selected_row["selection_reason"],
                "expected_class": selected_row["expected_class"],
                "observed_pre_split_axis": selected_row["observed_pre_split_axis"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "low_delta_observed": low_delta,
                "high_delta_observed": high_delta,
                "peak_delta_magnitude_max": peak_delta,
                "observed_post_split_class": label,
                "pair_like_observed": pair_like,
                "single_bipolar_observed": label == "resolved_single_bipolar_scar",
                "pair_metrics": pair_row.get("metrics") or {},
                "assigned_pair_classes": pair_row.get("assigned_row_classes") or [],
                "checkpoint_npz": feedback_row.get("checkpoint_npz"),
                "checkpoint_sidecar": feedback_row.get("checkpoint_sidecar"),
            }
        )
    return rows


def _aggregate_outcomes(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["selection_role"])].append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        out[role] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "low_delta_rows": sum(1 for row in items if bool(row["low_delta_observed"])),
            "high_delta_rows": sum(1 for row in items if bool(row["high_delta_observed"])),
            "class_counts": dict(sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())),
            "median_peak_delta": float(np.median([_safe(row["peak_delta_magnitude_max"]) for row in items])) if items else 0.0,
        }
    return out


def _generation3_rows_from_generation2(outcomes: list[dict[str, Any]], feedback_manifest: dict[str, Any], args: argparse.Namespace, contract: dict[str, Any]) -> list[dict[str, Any]]:
    feedback_by_id = {str(row["row_id"]): row for row in feedback_manifest.get("runs", [])}
    preferred = [
        row for row in outcomes
        if str(row.get("selection_role")) == "generation2_non_resolved_neck_selector_candidate"
        and row.get("checkpoint_npz")
    ]
    if not preferred:
        preferred = [row for row in outcomes if row.get("checkpoint_npz")]
    rows: list[dict[str, Any]] = []
    for index, outcome in enumerate(preferred[: int(args.generation3_source_count)], start=1):
        feedback = feedback_by_id[str(outcome["feedback_row_id"])]
        chain_id = f"49u_g3_src{index:02d}_{_sanitize(str(outcome['load_id']))}_seed{int(outcome['seed'])}_{str(feedback.get('selected_prepare_hash'))[:8]}"
        row = {
            "row_id": f"49u_g3_prepare_{chain_id}",
            "source_chain_id": chain_id,
            "generation": 3,
            "row_family": "49U_staged_c_initialized_recurrent_split_chain_generation3_prepare_audit",
            "row_role": "generation2_feedback_post_split_c_source",
            "control_kind": "generation2_feedback_post_split_c_source",
            "load_id": f"49U_g3_from_{_sanitize(str(outcome['load_id']))}",
            "source_generation2_feedback_row_id": outcome["feedback_row_id"],
            "source_generation2_observed_post_split_class": outcome["observed_post_split_class"],
            "source_generation2_pair_like_observed": bool(outcome["pair_like_observed"]),
            "source_generation2_low_delta_observed": bool(outcome["low_delta_observed"]),
            "source_generation2_checkpoint_npz": outcome["checkpoint_npz"],
            "source_generation2_checkpoint_sidecar": outcome["checkpoint_sidecar"],
            "seed": int(outcome["seed"]),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": feedback.get("envelope_id") or contract["base_regime"]["envelope_id"],
            "init_field": outcome["checkpoint_npz"],
            "init_sidecar": outcome["checkpoint_sidecar"],
            "replay_authority": "C_initialized_replay_only",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    return rows


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49UStagedCInitializedRecurrentSplitChainLadderV39"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49u_staged_c_initialized_recurrent_split_chain"
    out["classes"] = classes
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "phase_placement_selector_candidate",
        "selector_stability_availability",
        "prepare_backed_selector_stability_validation",
        "reproduction_relevant_selector_availability_expansion",
        "post_split_seedable_recurrence",
        "sequential_prepare_hash_feasibility_boundary",
        "staged_c_initialized_recurrent_split_chain",
        "generation2_execute_feedback_transform",
        "generation3_prepare_availability_audit",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _post_result_classification(
    *,
    generation2_surface: dict[str, Any],
    selected: list[dict[str, Any]],
    execute_summary: dict[str, Any] | None,
    feedback_summary: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    generation3_surface: dict[str, Any] | None,
) -> dict[str, Any]:
    selector_pool = (generation2_surface.get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    selected_selector = [row for row in selected if str(row.get("selection_role")) == "generation2_non_resolved_neck_selector_candidate"]
    outcome_selector = [row for row in outcomes if str(row.get("selection_role")) == "generation2_non_resolved_neck_selector_candidate"]
    selector_pair_like = sum(1 for row in outcome_selector if bool(row.get("pair_like_observed")))
    selector_low_delta = sum(1 for row in outcome_selector if bool(row.get("low_delta_observed")))
    execute_rows = int(((execute_summary or {}).get("classification") or {}).get("executed_row_count") or 0)
    execute_total = int(((execute_summary or {}).get("classification") or {}).get("row_count") or 0)
    feedback_core = int(((feedback_summary or {}).get("classification") or {}).get("feedback_core_rows") or 0)
    feedback_delta = int(((feedback_summary or {}).get("classification") or {}).get("field_delta_rows") or 0)
    g3_selector = ((generation3_surface or {}).get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    return {
        "automatic_classification_layer": {
            "class": "post_result_classification_integrated_in_runner",
            "integrated": True,
        },
        "generation2_prepare": {
            "class": (
                "generation2_post_split_c_prepare_surface_selector_available"
                if int(selector_pool.get("row_count") or 0) > 0
                else "generation2_post_split_c_prepare_surface_no_selector_pool"
            ),
            "selector_pool_rows": int(selector_pool.get("row_count") or 0),
            "selector_pool_sources": int(selector_pool.get("source_count") or 0),
            "selector_pool_loads": int(selector_pool.get("load_count") or 0),
        },
        "generation2_execute": {
            "class": (
                "generation2_selected_hashes_execute_reached"
                if execute_total and execute_rows == execute_total
                else "generation2_selected_hashes_partial_or_no_execute"
            ),
            "executed_rows": execute_rows,
            "execute_total_rows": execute_total,
        },
        "generation2_feedback_geometry": {
            "class": (
                "generation2_split_feedback_geometry_observed"
                if feedback_core and feedback_delta
                else "generation2_split_feedback_geometry_not_observed"
            ),
            "feedback_core_rows": feedback_core,
            "field_delta_rows": feedback_delta,
        },
        "generation2_transform": {
            "class": (
                "generation2_selector_pair_like_transform_present"
                if outcome_selector and selector_pair_like > 0
                else "generation2_selector_pair_like_transform_not_observed"
            ),
            "selected_selector_rows": len(selected_selector),
            "selector_pair_like_rows": selector_pair_like,
            "selector_low_delta_rows": selector_low_delta,
        },
        "generation3_prepare": {
            "class": (
                "generation3_prepare_surface_selector_available"
                if int(g3_selector.get("row_count") or 0) > 0
                else "generation3_prepare_surface_selector_not_observed_or_not_run"
            ),
            "generation3_selector_pool_rows": int(g3_selector.get("row_count") or 0),
            "generation3_selector_pool_sources": int(g3_selector.get("source_count") or 0),
        },
        "claim_boundary": {
            "class": "staged_c_initialized_chain_not_recurrent_polarity_generation",
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49U - Staged C-Initialized Recurrent Split Chain",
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
        summary["verdict"],
        "```",
        "",
        "## Generation 2 Prepare Surface",
        "",
        "```json",
        json.dumps(summary["generation2_prepare_surface"], indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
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
        "49U uses C_initialized_replay_only staged runs.",
        "It does not restore operator/domain/random/identity/split-feedback-latch state.",
        "It does not promote continuous in-run recurrence, recurrent polarity generation, identity, abundance, basin, learning, collapse, or reproduction.",
        "```",
    ]
    return "\n".join(lines) + "\n"


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    post = summary["post_result_classification"]
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49U"
    manifest["latest_p30_extension_result"] = {
        "step": "49U",
        "name": "Staged C-Initialized Recurrent Split Chain",
        "runner": "experiments/scripts/p30_run_step49u_staged_c_initialized_recurrent_split_chain.py",
        "output_root": "outputs/p30/step49u-staged-c-initialized-recurrent-split-chain-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": bool(summary["method"]["cuda_dispatched"]),
            "simulator_v22_modified": False,
            "generation2_prepare_rows": summary["method"]["generation2_prepare_rows"],
            "generation2_selected_rows": summary["selected_count"],
            "generation3_prepare_rows": summary["method"]["generation3_prepare_rows"],
        },
        "classification": {
            "generation2_prepare_class": post["generation2_prepare"]["class"],
            "generation2_execute_class": post["generation2_execute"]["class"],
            "generation2_feedback_geometry_class": post["generation2_feedback_geometry"]["class"],
            "generation2_transform_class": post["generation2_transform"]["class"],
            "generation3_prepare_class": post["generation3_prepare"]["class"],
            "recurrent_polarity_generation_promoted": False,
        },
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"]["summary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_step49v_candidate_time_c_staging"
    manifest["next_recommended_experiment_shape"] = (
        "generation-boundary selector preservation audit: compare final post-split C staging "
        "against candidate-time C staging before adding a sequential policy layer"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo(args.out_root)
    g2_prepare_root = out_root / "generation2_prepare_search"
    no_feedback_root = out_root / "generation2_no_feedback_execute"
    feedback_root = out_root / "generation2_feedback_execute"
    g3_prepare_root = out_root / "generation3_prepare_audit"
    g2_prepare_manifest_path = g2_prepare_root / "p30_step49u_generation2_prepare_search_manifest.json"
    no_feedback_manifest_path = no_feedback_root / "p30_step49u_generation2_no_feedback_execute_manifest.json"
    feedback_manifest_path = feedback_root / "p30_step49u_generation2_feedback_execute_manifest.json"
    g3_prepare_manifest_path = g3_prepare_root / "p30_step49u_generation3_prepare_audit_manifest.json"

    if args.analyze_only:
        g2_prepare_manifest = _load_json(g2_prepare_manifest_path)
        selected_payload = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selected_payload.get("selected") or []
        g2_catalog, g2_surface = _prepare_surface(g2_prepare_manifest, args)
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path) if no_feedback_manifest_path.exists() else None
        no_feedback_manifest = _load_json(no_feedback_manifest_path) if no_feedback_manifest_path.exists() else {"runs": []}
        feedback_manifest = _load_json(feedback_manifest_path) if feedback_manifest_path.exists() else {"runs": []}
        feedback_summary = (
            _feedback_summary(feedback_manifest, feedback_manifest_path, no_feedback_manifest, _args_with(args, step49u_no_feedback_manifest=no_feedback_manifest_path))
            if feedback_manifest_path.exists()
            else None
        )
        polarity_summary = None
        pair_summary = None
        outcomes: list[dict[str, Any]] = []
        if feedback_manifest_path.exists():
            polarity_summary, pair_summary = _run_classifiers(out_root, args)
            outcomes = _outcome_rows(selected, feedback_manifest, pair_summary, args)
        g3_catalog: list[dict[str, Any]] = []
        g3_surface = None
        if g3_prepare_manifest_path.exists():
            g3_catalog, g3_surface = _prepare_surface(_load_json(g3_prepare_manifest_path), args)
        summary, ladder = _make_summary(
            args=args,
            g2_prepare_manifest=g2_prepare_manifest,
            g2_catalog=g2_catalog,
            g2_surface=g2_surface,
            selected=selected,
            execute_summary=execute_summary,
            feedback_summary=feedback_summary,
            polarity_summary=polarity_summary,
            pair_summary=pair_summary,
            outcomes=outcomes,
            g3_prepare_manifest=_load_json(g3_prepare_manifest_path) if g3_prepare_manifest_path.exists() else None,
            g3_catalog=g3_catalog,
            g3_surface=g3_surface,
        )
        _write_final_outputs(summary, ladder, g2_catalog, selected, outcomes, g3_catalog, args)
        return 0

    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    for path in (g2_prepare_root, no_feedback_root, feedback_root, g3_prepare_root):
        path.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    g2_rows = _source_rows_from_49t(args, contract)
    policies = _write_policy_wrappers(out_root=g2_prepare_root, packet_ids=[row["packet_id"] for row in g2_rows])
    g2_prepare_manifest: dict[str, Any] = {
        "schema_name": "P30Step49UGeneration2PrepareSearchManifest",
        "schema_version": "1.0.0",
        "purpose": "Run generation-2 prepare search from generation-1 post-split C checkpoints.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_49r_feedback_manifest": _rel(_repo(args.source_49r_feedback_manifest)),
        "source_49t_panel": _rel(_repo(args.source_49t_panel)),
        "policies": policies,
        "claim_boundary": {
            "c_initialized_replay_only": True,
            "no_exact_replay_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "runs": [],
    }
    _write_json(g2_prepare_manifest_path, g2_prepare_manifest)
    start = time.time()
    g2_prepare_results = _run_prepare_rows(
        g2_rows,
        args,
        contract,
        plan,
        policies,
        g2_prepare_manifest,
        phase_dir=g2_prepare_root,
        manifest_path=g2_prepare_manifest_path,
    )
    g2_prepare_manifest["runs"] = sorted(g2_prepare_results, key=lambda item: item["row_id"])
    g2_prepare_manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    g2_prepare_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(g2_prepare_manifest_path, g2_prepare_manifest)
    failed = [row for row in g2_prepare_manifest["runs"] if row.get("status") == "fail"]
    if failed or args.dry_run:
        return int(failed[0].get("returncode") or 1) if failed else 0

    g2_catalog, g2_surface = _prepare_surface(g2_prepare_manifest, args)
    selected = _select_panel(g2_catalog, args)
    _write_json(
        out_root / f"{args.artifact_stem}_selection_catalog.json",
        {
            "selected": selected,
            "selected_count": len(selected),
            "generation2_prepare_surface": g2_surface,
            "intro": INTRO,
        },
    )
    _write_jsonl(out_root / f"{args.artifact_stem}_selection_catalog.jsonl", selected)

    selected_selector_count = sum(1 for row in selected if row.get("selection_role") == "generation2_non_resolved_neck_selector_candidate")
    validation_executed = bool(args.force_validation or selected_selector_count > 0)
    execute_summary = None
    feedback_summary = None
    polarity_summary = None
    pair_summary = None
    outcomes: list[dict[str, Any]] = []
    feedback_manifest = {"runs": []}

    if validation_executed:
        source_rows = {str(row["row_id"]): row for row in g2_prepare_manifest.get("runs", [])}
        no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
        feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]
        no_feedback_manifest: dict[str, Any] = {
            "schema_name": "P30Step49UGeneration2NoFeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "purpose": "Run selected generation-2 hashes without split feedback.",
            "intro": INTRO,
            "phase_status": "runs_pending",
            "source_prepare_manifest": _rel(g2_prepare_manifest_path),
            "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
            "policies": policies,
            "runs": [],
        }
        _write_json(no_feedback_manifest_path, no_feedback_manifest)
        no_feedback_args = _args_with(args, out_root=no_feedback_root, artifact_stem="p30_step49u_generation2_no_feedback_execute")
        start = time.time()
        no_feedback_results = _run_no_feedback_rows(no_feedback_rows, no_feedback_args, contract, plan, policies, no_feedback_manifest)
        no_feedback_manifest["runs"] = sorted(no_feedback_results, key=lambda item: item["row_id"])
        no_feedback_manifest["phase_status"] = "runs_complete"
        no_feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(no_feedback_manifest_path, no_feedback_manifest)
        execute_summary = _execute_summary(no_feedback_manifest, no_feedback_manifest_path)
        _write_json(no_feedback_root / "p30_step49u_generation2_no_feedback_execute_summary.json", execute_summary)
        _write_jsonl(no_feedback_root / "p30_step49u_generation2_no_feedback_execute_row_execute_audit.jsonl", execute_summary["row_execute_audit"])

        feedback_policies = dict(policies)
        feedback_policies.update(
            _write_feedback_policy_wrapper(
                out_root=out_root,
                base_policy_path=_repo(args.base_feedback_policy),
                source_policies=policies,
                packet_ids=[str(row["packet_id"]) for row in feedback_rows],
            )
        )
        feedback_manifest = {
            "schema_name": "P30Step49UGeneration2FeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "purpose": "Run selected generation-2 hashes with split feedback.",
            "intro": INTRO,
            "phase_status": "runs_pending",
            "source_prepare_manifest": _rel(g2_prepare_manifest_path),
            "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
            "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
            "policies": feedback_policies,
            "runs": [],
        }
        _write_json(feedback_manifest_path, feedback_manifest)
        feedback_args = _args_with(
            args,
            out_root=feedback_root,
            artifact_stem="p30_step49u_generation2_feedback_execute",
            step49u_no_feedback_manifest=no_feedback_manifest_path,
        )
        start = time.time()
        feedback_results = _run_feedback_rows(feedback_rows, feedback_args, contract, plan, feedback_policies, feedback_manifest)
        feedback_manifest["runs"] = sorted(feedback_results, key=lambda item: item["row_id"])
        feedback_manifest["phase_status"] = "runs_complete"
        feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(feedback_manifest_path, feedback_manifest)
        feedback_summary = _feedback_summary(feedback_manifest, feedback_manifest_path, no_feedback_manifest, feedback_args)
        _write_json(feedback_root / "p30_step49u_generation2_feedback_execute_summary.json", feedback_summary)
        _write_jsonl(feedback_root / "p30_step49u_generation2_feedback_execute_row_feedback_audit.jsonl", feedback_summary["row_feedback_audit"])
        failed = [row for row in no_feedback_manifest["runs"] + feedback_manifest["runs"] if row.get("status") == "fail"]
        if failed:
            return int(failed[0].get("returncode") or 1)
        polarity_summary, pair_summary = _run_classifiers(out_root, args)
        outcomes = _outcome_rows(selected, feedback_manifest, pair_summary, args)

    g3_prepare_manifest = None
    g3_catalog: list[dict[str, Any]] = []
    g3_surface = None
    if args.run_generation3_prepare and outcomes:
        g3_rows = _generation3_rows_from_generation2(outcomes, feedback_manifest, args, contract)
        if g3_rows:
            g3_policies = _write_policy_wrappers(out_root=g3_prepare_root, packet_ids=[row["packet_id"] for row in g3_rows])
            g3_prepare_manifest = {
                "schema_name": "P30Step49UGeneration3PrepareAuditManifest",
                "schema_version": "1.0.0",
                "purpose": "Audit generation-3 prepare availability from generation-2 post-split C checkpoints.",
                "intro": INTRO,
                "phase_status": "runs_pending",
                "source_generation2_feedback_manifest": _rel(feedback_manifest_path),
                "policies": g3_policies,
                "claim_boundary": {
                    "prepare_audit_only": True,
                    "c_initialized_replay_only": True,
                    "no_generation3_execute_claim": True,
                },
                "runs": [],
            }
            _write_json(g3_prepare_manifest_path, g3_prepare_manifest)
            start = time.time()
            g3_results = _run_prepare_rows(
                g3_rows,
                args,
                contract,
                plan,
                g3_policies,
                g3_prepare_manifest,
                phase_dir=g3_prepare_root,
                manifest_path=g3_prepare_manifest_path,
            )
            g3_prepare_manifest["runs"] = sorted(g3_results, key=lambda item: item["row_id"])
            g3_prepare_manifest["phase_status"] = "runs_complete"
            g3_prepare_manifest["wall_seconds"] = round(time.time() - start, 3)
            _write_json(g3_prepare_manifest_path, g3_prepare_manifest)
            failed = [row for row in g3_prepare_manifest["runs"] if row.get("status") == "fail"]
            if failed:
                return int(failed[0].get("returncode") or 1)
            g3_catalog, g3_surface = _prepare_surface(g3_prepare_manifest, args)

    summary, ladder = _make_summary(
        args=args,
        g2_prepare_manifest=g2_prepare_manifest,
        g2_catalog=g2_catalog,
        g2_surface=g2_surface,
        selected=selected,
        execute_summary=execute_summary,
        feedback_summary=feedback_summary,
        polarity_summary=polarity_summary,
        pair_summary=pair_summary,
        outcomes=outcomes,
        g3_prepare_manifest=g3_prepare_manifest,
        g3_catalog=g3_catalog,
        g3_surface=g3_surface,
    )
    _write_final_outputs(summary, ladder, g2_catalog, selected, outcomes, g3_catalog, args)
    _update_manifest(summary)
    print(json.dumps({"verdict": summary["verdict"], "post_result_classification": summary["post_result_classification"], "out_root": _rel(out_root)}, indent=2, sort_keys=True))
    return 0


def _make_summary(
    *,
    args: argparse.Namespace,
    g2_prepare_manifest: dict[str, Any],
    g2_catalog: list[dict[str, Any]],
    g2_surface: dict[str, Any],
    selected: list[dict[str, Any]],
    execute_summary: dict[str, Any] | None,
    feedback_summary: dict[str, Any] | None,
    polarity_summary: dict[str, Any] | None,
    pair_summary: dict[str, Any] | None,
    outcomes: list[dict[str, Any]],
    g3_prepare_manifest: dict[str, Any] | None,
    g3_catalog: list[dict[str, Any]],
    g3_surface: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    post = _post_result_classification(
        generation2_surface=g2_surface,
        selected=selected,
        execute_summary=execute_summary,
        feedback_summary=feedback_summary,
        outcomes=outcomes,
        generation3_surface=g3_surface,
    )
    assigned = [
        "step49u_staged_c_initialized_recurrent_split_chain_probe",
        "step49u_generation2_prepare_surface_from_post_split_c",
        "step49u_c_initialized_replay_only_boundary",
        "step49u_no_recurrent_polarity_generation_yet",
    ]
    if post["generation2_execute"]["class"] == "generation2_selected_hashes_execute_reached":
        assigned.append("step49u_generation2_execute_reached")
    if post["generation2_feedback_geometry"]["class"] == "generation2_split_feedback_geometry_observed":
        assigned.append("step49u_generation2_split_feedback_geometry_observed")
    if g3_prepare_manifest is not None:
        assigned.append("step49u_generation3_prepare_surface_audited")
    g2_execute_ok = post["generation2_execute"]["class"] == "generation2_selected_hashes_execute_reached"
    g2_feedback_ok = post["generation2_feedback_geometry"]["class"] == "generation2_split_feedback_geometry_observed"
    g3_available = post["generation3_prepare"]["class"] == "generation3_prepare_surface_selector_available"
    verdict = (
        "step49u_staged_c_chain_generation2_execute_feedback_and_generation3_prepare_observed_non_promoting"
        if g2_execute_ok and g2_feedback_ok and g3_available
        else "step49u_staged_c_chain_generation2_execute_feedback_observed_non_promoting"
        if g2_execute_ok and g2_feedback_ok
        else "step49u_staged_c_chain_prepare_only_or_partial_non_promoting"
    )
    selected_selector_count = sum(
        1 for row in selected if str(row.get("selection_role")) == "generation2_non_resolved_neck_selector_candidate"
    )
    selected_control_count = len(selected) - selected_selector_count
    if execute_summary is None and feedback_summary is None:
        validation_sentence = (
            "No matched execute/feedback validation was dispatched because "
            f"selected mature selector rows = {selected_selector_count}. "
        )
    else:
        validation_sentence = (
            f"Matched execute/feedback validation was dispatched for {len(selected)} selected generation-2 rows. "
        )
    next_recommended_step = (
        "Classify the generation-2 post-split C surface that was actually observed. If mature selectors are absent "
        "but pre-mature/unresolved control candidates are present, compare final post-split C staging against "
        "candidate-time C staging before adding a new sequential policy layer."
        if post["generation2_prepare"]["class"] == "generation2_post_split_c_prepare_surface_no_selector_pool"
        and g2_surface.get("candidate_count", 0)
        else "Classify 49U as staged chain feasibility. If generation-3 prepare is available, the next bounded "
        "step can execute selected generation-3 hashes; otherwise classify which generation boundary loses selector availability."
    )
    interpretation = (
        "49U tests whether the split-chain object can be staged through C-only checkpoints. "
        f"Generation 2 started from {len(g2_prepare_manifest.get('runs', []))} generation-1 post-split C checkpoints "
        f"and produced {g2_surface.get('candidate_count', 0)} prepare candidates. "
        f"{len(selected)} generation-2 candidates were selected into the panel "
        f"({selected_selector_count} mature selector, {selected_control_count} control). "
        f"{validation_sentence}"
        f"The generation-2 execute class is {post['generation2_execute']['class']}; "
        f"the feedback geometry class is {post['generation2_feedback_geometry']['class']}; "
        f"the generation-2 transform class is {post['generation2_transform']['class']}; "
        f"the generation-3 prepare class is {post['generation3_prepare']['class']}. "
        "This is staged C-initialized recurrence, not continuous in-run recurrence or recurrent polarity generation."
    )
    summary = {
        "schema_name": "P30Step49UStagedCInitializedRecurrentSplitChainSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_cuda_with_integrated_post_result_classification",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "staged_C_initialized_replay_only_generation2_prepare_execute_feedback_plus_generation3_prepare_audit",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "generation2_prepare_rows": len(g2_prepare_manifest.get("runs", [])),
            "generation2_selected_rows": len(selected),
            "generation3_prepare_rows": len((g3_prepare_manifest or {}).get("runs", [])),
            "replay_authority": "C_initialized_replay_only",
        },
        "assigned_classes": assigned,
        "generation2_prepare_surface": g2_surface,
        "generation2_prepare_catalog_count": len(g2_catalog),
        "selected_count": len(selected),
        "selected_role_counts": dict(sorted(Counter(str(row.get("selection_role")) for row in selected).items())),
        "execute_summary": execute_summary,
        "feedback_summary": feedback_summary,
        "polarity_summary": polarity_summary,
        "pair_summary": pair_summary,
        "outcome_aggregate_by_role": _aggregate_outcomes(outcomes),
        "generation3_prepare_surface": g3_surface,
        "generation3_prepare_catalog_count": len(g3_catalog),
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "staged_c_initialized_chain_generation2_execute_observed": bool(g2_execute_ok),
            "staged_c_initialized_chain_generation2_feedback_geometry_observed": bool(g2_feedback_ok),
            "staged_c_initialized_chain_generation3_prepare_available": bool(g3_available),
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; staged C_initialized_replay_only chain. No continuous in-run recurrence, "
                "exact replay, recurrent polarity generation, identity, abundance, basin, learning, collapse, "
                "or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "c_initialized_replay_only": True,
            "simulator_v22_unchanged": True,
            "no_exact_replay_claim": True,
            "no_continuous_in_run_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": next_recommended_step,
    }
    return summary, _build_ladder(args)


def _write_final_outputs(
    summary: dict[str, Any],
    ladder: dict[str, Any],
    g2_catalog: list[dict[str, Any]],
    selected: list[dict[str, Any]],
    outcomes: list[dict[str, Any]],
    g3_catalog: list[dict[str, Any]],
    args: argparse.Namespace,
) -> None:
    out_root = _repo(args.out_root)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49u_classification_ladder_v39.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_generation2_prepare_catalog.jsonl", g2_catalog)
    _write_jsonl(out_root / f"{args.artifact_stem}_selected_rows.jsonl", selected)
    _write_jsonl(out_root / f"{args.artifact_stem}_generation2_outcome_rows.jsonl", outcomes)
    _write_jsonl(out_root / f"{args.artifact_stem}_generation3_prepare_catalog.jsonl", g3_catalog)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")


if __name__ == "__main__":
    raise SystemExit(main())
