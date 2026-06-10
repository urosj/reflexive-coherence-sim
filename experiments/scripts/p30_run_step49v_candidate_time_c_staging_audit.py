#!/usr/bin/env python3
"""P30 Step 49V: candidate-time C staging audit."""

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

from p29_run_step7_replay_harness import (  # noqa: E402
    BASE_ACTION_POLICY,
    BASE_INSTRUMENTATION_POLICY,
    BASE_SPLIT_POLICY,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _write_json  # noqa: E402
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _build_command as _build_feedback_command,
)
from p30_run_step49u_staged_c_initialized_recurrent_split_chain import (  # noqa: E402
    _prepare_surface,
    _run_prepare_rows,
    _sanitize,
    _write_jsonl,
)


SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SOURCE_49T_ROOT = ROOT / "outputs/p30/step49t-sequential-prepare-hash-feasibility-audit-v1"
SOURCE_49U_ROOT = ROOT / "outputs/p30/step49u-staged-c-initialized-recurrent-split-chain-v1"
SOURCE_49R_FEEDBACK_MANIFEST = SOURCE_49R_ROOT / "feedback_execute/p30_step49r_feedback_execute_manifest.json"
SOURCE_49T_PANEL = SOURCE_49T_ROOT / "p30_step49t_sequential_prepare_hash_feasibility_audit_candidate_second_hash_panel.jsonl"
SOURCE_49U_SUMMARY = SOURCE_49U_ROOT / "p30_step49u_staged_c_initialized_recurrent_split_chain_summary.json"
SOURCE_LADDER = SOURCE_49U_ROOT / "p30_step49u_classification_ladder_v39.json"
OUT_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49v_candidate_time_c_staging_audit_summary_v1.json"


INTRO = """\
Step 49V follows from 49U.

49U showed that staged C-only restart is operational, but final post-split C
checkpoints did not carry the mature selector surface forward. Generation 2
started from final generation-1 post-split C fields and produced only a small
pre-mature/unresolved control surface.

49S/49T, however, did not observe the second-generation seedable states only at
the final checkpoint. They observed fresh post-split prepare hashes at specific
candidate times after the first split-feedback event.

So 49V tests the missing axis:

  final post-split C staging
  versus candidate-time C staging

The method is staged and v22-preserving:

  1. rerun selected generation-1 49R feedback rows;
  2. export native C checkpoints at the 49T second-candidate steps;
  3. start generation-2 prepare from those candidate-time C states;
  4. classify the observed generation-2 prepare surface.

49V does not execute second-generation splits. It asks whether candidate-time C
staging restores mature selector availability. If it does, a later step can
execute those fresh generation-local hashes. If it does not, the generation
boundary itself is losing the selector object.

The claim ceiling remains P30 diagnostic only. 49V cannot promote continuous
in-run recurrence, recurrent polarity generation, identity, abundance, basin
objecthood, learning, collapse, or reproduction.
"""


CLASSES = [
    {
        "class_id": "step49v_candidate_time_c_staging_audit",
        "definition": "Compares final post-split C staging against C exported at observed second-candidate times.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
    {
        "class_id": "step49v_candidate_time_c_export_completed",
        "definition": "Selected generation-1 feedback reruns exported C checkpoints at 49T second-candidate steps.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
    {
        "class_id": "step49v_candidate_time_selector_restored",
        "definition": "Generation-2 prepare from candidate-time C states produced mature non-resolved-neck selector rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
    {
        "class_id": "step49v_candidate_time_selector_not_restored",
        "definition": "Generation-2 prepare from candidate-time C states did not produce mature selector rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
    {
        "class_id": "step49v_generation_boundary_selector_preservation",
        "definition": "49V classifies whether selector availability survives the C-only generation boundary at candidate time.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
    {
        "class_id": "step49v_no_second_generation_execute_yet",
        "definition": "49V stops at generation-2 prepare classification and does not execute second-generation splits.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49V",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49V candidate-time C staging audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49r-feedback-manifest", type=Path, default=SOURCE_49R_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49t-panel", type=Path, default=SOURCE_49T_PANEL)
    parser.add_argument("--source-49u-summary", type=Path, default=SOURCE_49U_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49v_candidate_time_c_staging_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=600)
    parser.add_argument("--generation2-steps", type=int, default=120)
    parser.add_argument("--generation2-field-interval", type=int, default=1)
    parser.add_argument("--source-count", type=int, default=4)
    parser.add_argument("--premature-source-count", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=None)
    parser.add_argument("--prepare-field-downsample", type=int, default=None)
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


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step49v_v1"
    action["namespace"] = "p30_candidate_time_c_staging"
    action["scope"]["purpose"] = "P30 Step 49V candidate-time C staging action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49V candidate-time staging packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step49v_v1"
    instrumentation["namespace"] = "p30_candidate_time_c_staging"
    instrumentation["scope"]["purpose"] = "P30 Step 49V candidate-time C staging instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49V candidate-time staging packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "premature" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step49v_v1"
    split["namespace"] = "p30_candidate_time_c_staging"
    split["scope"]["purpose"] = "P30 Step 49V candidate-time C staging split wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 49V candidate-time staging packet ids without changing split execution semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step49v_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step49v_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step49v_v1.json",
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
    source_policies: dict[str, str],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(_repo(base_policy_path))
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49v_v1"
    policy["namespace"] = "p30_candidate_time_c_staging"
    policy["scope"]["purpose"] = "P30 Step 49V candidate-time split-feedback rerun wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49V candidate-time checkpoint export without changing feedback semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49v_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _packet_id(chain_id: str, seed: int, generation: int) -> str:
    return f"p30_step49v::g{generation}::{chain_id}::seed{int(seed)}"


def _source_panel(args: argparse.Namespace, contract: dict[str, Any]) -> list[dict[str, Any]]:
    feedback_manifest = _load_json(_repo(args.source_49r_feedback_manifest))
    feedback_by_id = {str(row["row_id"]): row for row in feedback_manifest.get("runs", [])}
    panel = _load_jsonl(args.source_49t_panel)

    selected: list[dict[str, Any]] = []
    used: set[str] = set()
    for item in panel:
        if str(item.get("candidate_class")) != "selected_low_delta_pair_like_second_hash_candidate":
            continue
        source_id = str(item.get("source_feedback_row_id"))
        if source_id in used or source_id not in feedback_by_id:
            continue
        selected.append(item)
        used.add(source_id)
        if len(selected) >= int(args.source_count):
            break

    premature_count = 0
    for item in panel:
        if premature_count >= int(args.premature_source_count):
            break
        if str(item.get("candidate_class")) != "premature_leakage_second_hash_candidate":
            continue
        source_id = str(item.get("source_feedback_row_id"))
        if source_id in used or source_id not in feedback_by_id:
            continue
        selected.append(item)
        used.add(source_id)
        premature_count += 1

    rows: list[dict[str, Any]] = []
    for index, candidate in enumerate(selected, start=1):
        source = dict(feedback_by_id[str(candidate["source_feedback_row_id"])])
        step = int(candidate["second_candidate_step"])
        source["source_feedback_row_id"] = source["row_id"]
        source["source_candidate_class"] = str(candidate.get("candidate_class"))
        source["source_observed_post_split_class"] = candidate.get("observed_post_split_class")
        source["source_pair_like_observed"] = bool(candidate.get("pair_like_observed"))
        source["source_low_delta_observed"] = bool(candidate.get("low_delta_observed"))
        source["first_split_step"] = int(candidate.get("first_split_step") or source.get("selected_prepare_step"))
        source["second_candidate_step"] = step
        source["second_candidate_delta_after_first_split"] = int(candidate.get("second_candidate_delta_after_first_split") or 0)
        source["second_generation_prepare_hash"] = candidate.get("second_generation_prepare_hash")
        source["envelope_id"] = source.get("envelope_id") or contract["base_regime"]["envelope_id"]
        chain_id = (
            f"49v_src{index:02d}_{_sanitize(str(source.get('load_id')))}_"
            f"seed{int(source['seed'])}_cand{step}_{str(source.get('second_generation_prepare_hash'))[:8]}"
        )
        source["source_chain_id"] = chain_id
        source["row_id"] = f"49v_candidate_time_export_{chain_id}"
        source["row_family"] = "49V_candidate_time_c_export"
        source["control_kind"] = "candidate_time_selector_source"
        source["checkpoint_steps"] = [step]
        source["packet_id"] = _packet_id(chain_id, int(source["seed"]), 1)
        rows.append(source)
    return rows


def _checkpoint_records(checkpoint_dir: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for sidecar in sorted(checkpoint_dir.rglob("*.json")):
        data = json.loads(sidecar.read_text(encoding="utf-8"))
        if data.get("schema_id") != "p29c_native_C_checkpoint_sidecar_v1":
            continue
        npz_path = Path(str(data.get("npz_path") or sidecar.with_suffix(".npz")))
        if not npz_path.is_absolute():
            npz_path = ROOT / npz_path
        if not npz_path.exists():
            npz_path = sidecar.with_suffix(".npz")
        records.append(
            {
                "step_id": int(data.get("step_id")),
                "checkpoint_role": data.get("checkpoint_role"),
                "checkpoint_npz": _rel(npz_path),
                "checkpoint_sidecar": _rel(sidecar),
                "replay_authority": data.get("replay_authority"),
                "unsupported_state": data.get("unsupported_state", {}),
            }
        )
    return sorted(records, key=lambda row: int(row["step_id"]))


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _run_export_row(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, str],
    cuda_device: str,
    *,
    phase_dir: Path,
) -> dict[str, Any]:
    row_dir = phase_dir / row["row_id"]
    telemetry_dir = row_dir / "telemetry"
    checkpoint_dir = row_dir / "native_c_checkpoints"
    cmd = _build_feedback_command(row, args, contract, plan, policies, row_dir)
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
    field_interval = int(args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(args.field_downsample or contract["base_regime"]["field_downsample"])
    steps_csv = ",".join(str(int(step)) for step in sorted(set(row["checkpoint_steps"])))
    roles_csv = ",".join(f"{int(step)}:declared_checkpoint" for step in sorted(set(row["checkpoint_steps"])))
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step49v"),
            "RC_READBACK_HOOKS": "1",
            "RC_READBACK_FIELD_DUMP": "1",
            "RC_READBACK_FIELD_DOWNSAMPLE": str(field_downsample),
            "RC_READBACK_FIELD_INTERVAL": str(field_interval),
            "RC_READBACK_BETA_RB": "1.0",
            "RC_READBACK_OPERATOR_TENSOR_DUMP": "1",
            "RC_READBACK_TELEMETRY_BASE_DIR": _rel(telemetry_dir),
            "RC_HEADLESS_SKIP_ANIMATION": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_DUMP": "1",
            "RC_P29_NATIVE_C_CHECKPOINT_STEPS": steps_csv,
            "RC_P29_NATIVE_C_CHECKPOINT_ROLES": roles_csv,
            "RC_P29_NATIVE_C_CHECKPOINT_DIR": _rel(checkpoint_dir),
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = row_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, text=True, check=False)
    checkpoints = _checkpoint_records(checkpoint_dir)
    by_step = {int(item["step_id"]): item for item in checkpoints}
    candidate_checkpoint = by_step.get(int(row["second_candidate_step"]))
    entry.update(
        {
            "returncode": int(proc.returncode),
            "wall_seconds": round(time.time() - start, 3),
            "log_path": _rel(log_path),
            "hook_stream": _latest(telemetry_dir, "*.jsonl"),
            "field_dump": _latest(telemetry_dir, "*.fields.npz"),
            "checkpoint_records": checkpoints,
            "candidate_checkpoint_npz": candidate_checkpoint.get("checkpoint_npz") if candidate_checkpoint else None,
            "candidate_checkpoint_sidecar": candidate_checkpoint.get("checkpoint_sidecar") if candidate_checkpoint else None,
            "candidate_checkpoint_available": bool(candidate_checkpoint),
            "status": "pass" if proc.returncode == 0 and candidate_checkpoint else "fail",
        }
    )
    return entry


def _run_export_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, str],
    manifest: dict[str, Any],
    *,
    phase_dir: Path,
    manifest_path: Path,
) -> list[dict[str, Any]]:
    assignments = [(row, str(args.cuda_devices[index % len(args.cuda_devices)])) for index, row in enumerate(rows)]
    results: list[dict[str, Any]] = []
    if args.dry_run or args.max_workers == 1:
        for row, cuda in assignments:
            result = _run_export_row(row, args, contract, plan, policies, cuda, phase_dir=phase_dir)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']}")
        return results
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {
            executor.submit(_run_export_row, row, args, contract, plan, policies, cuda, phase_dir=phase_dir): row["row_id"]
            for row, cuda in assignments
        }
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            manifest["runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(manifest_path, manifest)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['cuda_device']} wall={result.get('wall_seconds')}")
    return results


def _prepare_rows_from_exports(export_manifest: dict[str, Any], contract: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for source in export_manifest.get("runs", []):
        if str(source.get("status")) != "pass" or not source.get("candidate_checkpoint_npz"):
            continue
        step = int(source["second_candidate_step"])
        chain_id = f"{source['source_chain_id']}_g2fromstep{step}"
        row = {
            "row_id": f"49v_g2_prepare_{chain_id}",
            "source_chain_id": chain_id,
            "generation": 2,
            "row_family": "49V_candidate_time_c_initialized_generation2_prepare",
            "row_role": "generation2_prepare_from_candidate_time_c",
            "control_kind": source.get("source_candidate_class"),
            "load_id": f"49V_g2_candidate_time_from_{_sanitize(str(source.get('load_id')))}",
            "source_feedback_row_id": source.get("source_feedback_row_id"),
            "source_export_row_id": source.get("row_id"),
            "source_generation1_load_id": source.get("load_id"),
            "source_generation1_seed": int(source["seed"]),
            "source_generation1_prepare_hash": source.get("selected_prepare_hash"),
            "source_generation1_prepare_step": int(source.get("selected_prepare_step")),
            "source_generation1_candidate_step": step,
            "source_generation1_candidate_hash": source.get("second_generation_prepare_hash"),
            "source_candidate_class": source.get("source_candidate_class"),
            "source_observed_post_split_class": source.get("source_observed_post_split_class"),
            "source_pair_like_observed": bool(source.get("source_pair_like_observed")),
            "source_low_delta_observed": bool(source.get("source_low_delta_observed")),
            "source_candidate_checkpoint_npz": source.get("candidate_checkpoint_npz"),
            "source_candidate_checkpoint_sidecar": source.get("candidate_checkpoint_sidecar"),
            "seed": int(source["seed"]),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": source.get("envelope_id") or contract["base_regime"]["envelope_id"],
            "init_field": source.get("candidate_checkpoint_npz"),
            "init_sidecar": source.get("candidate_checkpoint_sidecar"),
            "replay_authority": "C_initialized_replay_only",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(chain_id, int(row["seed"]), 2)
        rows.append(row)
    return rows


def _role_summary_count(surface: dict[str, Any], role: str, key: str = "row_count") -> int:
    return int(((surface.get("role_summary") or {}).get(role) or {}).get(key) or 0)


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49VCandidateTimeCStagingLadderV40"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49v_candidate_time_c_staging_audit"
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
        "candidate_time_c_staging",
        "generation_boundary_selector_preservation",
        "second_generation_execute_validation",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _post_result_classification(
    *,
    export_manifest: dict[str, Any],
    g2_surface: dict[str, Any],
    source_49u_summary: dict[str, Any],
) -> dict[str, Any]:
    export_total = len(export_manifest.get("runs", []))
    export_pass = sum(1 for row in export_manifest.get("runs", []) if str(row.get("status")) == "pass")
    selector_rows = _role_summary_count(g2_surface, "non_resolved_neck_selector_pool")
    premature_rows = _role_summary_count(g2_surface, "pre_mature_unresolved_control_pool")
    scar_rows = _role_summary_count(g2_surface, "resolved_neck_scar_control_pool")
    unreadable_rows = _role_summary_count(g2_surface, "unreadable_or_zero_score_prepare_row")
    candidate_count = int(g2_surface.get("candidate_count") or 0)
    final_post = source_49u_summary.get("post_result_classification") or {}
    final_selector_rows = int(((final_post.get("generation2_prepare") or {}).get("selector_pool_rows")) or 0)
    unreadable_dominates = bool(candidate_count and unreadable_rows == candidate_count)
    return {
        "automatic_classification_layer": {
            "class": "post_result_classification_integrated_in_runner",
            "integrated": True,
        },
        "candidate_time_c_export": {
            "class": (
                "candidate_time_c_export_complete"
                if export_total and export_total == export_pass
                else "candidate_time_c_export_partial_or_failed"
            ),
            "export_total_rows": export_total,
            "export_pass_rows": export_pass,
        },
        "generation2_prepare": {
            "class": (
                "candidate_time_c_prepare_surface_selector_restored"
                if selector_rows > 0
                else "candidate_time_c_prepare_surface_unreadable"
                if unreadable_dominates
                else "candidate_time_c_prepare_surface_no_selector_restoration"
            ),
            "selector_pool_rows": selector_rows,
            "premature_pool_rows": premature_rows,
            "scar_pool_rows": scar_rows,
            "unreadable_or_zero_score_rows": unreadable_rows,
            "candidate_count": candidate_count,
            "source_run_count": int(g2_surface.get("source_run_count") or 0),
        },
        "final_vs_candidate_time": {
            "class": (
                "candidate_time_restores_selector_absent_at_final_checkpoint"
                if final_selector_rows == 0 and selector_rows > 0
                else "candidate_time_inconclusive_unreadable_surface"
                if unreadable_dominates
                else "candidate_time_matches_final_no_selector_surface"
                if final_selector_rows == 0 and selector_rows == 0
                else "candidate_time_does_not_improve_final_selector_surface"
            ),
            "final_checkpoint_selector_rows": final_selector_rows,
            "candidate_time_selector_rows": selector_rows,
        },
        "claim_boundary": {
            "class": "candidate_time_c_staging_not_second_generation_execute",
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _make_summary(
    *,
    args: argparse.Namespace,
    export_manifest: dict[str, Any],
    g2_prepare_manifest: dict[str, Any],
    g2_catalog: list[dict[str, Any]],
    g2_surface: dict[str, Any],
    source_49u_summary: dict[str, Any],
) -> tuple[dict[str, Any], dict[str, Any]]:
    post = _post_result_classification(
        export_manifest=export_manifest,
        g2_surface=g2_surface,
        source_49u_summary=source_49u_summary,
    )
    selector_rows = post["generation2_prepare"]["selector_pool_rows"]
    export_ok = post["candidate_time_c_export"]["class"] == "candidate_time_c_export_complete"
    selector_restored = post["generation2_prepare"]["class"] == "candidate_time_c_prepare_surface_selector_restored"
    unreadable_surface = post["generation2_prepare"]["class"] == "candidate_time_c_prepare_surface_unreadable"
    verdict = (
        "step49v_candidate_time_selector_restored_non_promoting"
        if export_ok and selector_restored
        else "step49v_candidate_time_surface_unreadable_non_promoting"
        if export_ok and unreadable_surface
        else "step49v_candidate_time_staging_no_selector_restoration_non_promoting"
        if export_ok
        else "step49v_candidate_time_export_partial_non_promoting"
    )
    assigned = [
        "step49v_candidate_time_c_staging_audit",
        "step49v_generation_boundary_selector_preservation",
        "step49v_no_second_generation_execute_yet",
    ]
    if export_ok:
        assigned.append("step49v_candidate_time_c_export_completed")
    assigned.append(
        "step49v_candidate_time_selector_restored"
        if selector_restored
        else "step49v_candidate_time_selector_not_restored"
    )
    interpretation = (
        "49V tests whether candidate-time C export preserves the selector surface that final post-split C staging lost. "
        f"It reran {len(export_manifest.get('runs', []))} generation-1 feedback rows and started generation-2 prepare from "
        f"{len(g2_prepare_manifest.get('runs', []))} candidate-time C checkpoints. "
        f"Generation-2 prepare produced {g2_surface.get('candidate_count', 0)} candidates across "
        f"{g2_surface.get('source_run_count', 0)} source runs. "
        f"Mature selector rows = {selector_rows}; pre-mature control rows = "
        f"{post['generation2_prepare']['premature_pool_rows']}; scar-control rows = "
        f"{post['generation2_prepare']['scar_pool_rows']}; unreadable/zero-score rows = "
        f"{post['generation2_prepare']['unreadable_or_zero_score_rows']}. "
        f"The final-versus-candidate-time class is {post['final_vs_candidate_time']['class']}. "
        "The observed candidate-time surface is therefore readable but generation-local pre-mature. "
        "This exposes a lineage-age boundary: C-only staging carries C geometry, but it does not carry the "
        "maturity semantics used by the current absolute-step selector classifier. 49V does not execute "
        "second-generation splits."
    )
    next_step = (
        "Run a bounded second-generation execute validation from the restored candidate-time selector rows, with matched no-feedback/feedback controls."
        if selector_restored
        else "Repeat candidate-time staging with denser early readback before interpreting selector absence."
        if unreadable_surface
        else "Classify generation-local maturity versus inherited lineage maturity before adding a sequential policy layer or executing second-generation hashes."
    )
    summary = {
        "schema_name": "P30Step49VCandidateTimeCStagingAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_cuda_with_integrated_post_result_classification",
        "verdict": verdict,
        "intro": INTRO,
        "method": {
            "mode": "candidate_time_C_initialized_replay_only_generation2_prepare_audit",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "generation1_feedback_export_rows": len(export_manifest.get("runs", [])),
            "generation1_feedback_export_steps": int(args.steps),
            "generation2_prepare_rows": len(g2_prepare_manifest.get("runs", [])),
            "generation2_prepare_steps": int(args.generation2_steps),
            "generation2_field_interval": int(args.generation2_field_interval),
            "second_generation_execute_rows": 0,
            "replay_authority": "C_initialized_replay_only",
        },
        "assigned_classes": assigned,
        "candidate_time_export_runs": export_manifest.get("runs", []),
        "generation2_prepare_surface": g2_surface,
        "generation2_prepare_catalog_count": len(g2_catalog),
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "candidate_time_selector_restored": bool(selector_restored),
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; candidate-time C_initialized_replay_only staging. "
                "No second-generation execute, continuous in-run recurrence, exact replay, recurrent polarity generation, "
                "identity, abundance, basin, learning, collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "c_initialized_replay_only": True,
            "simulator_v22_unchanged": True,
            "no_second_generation_execute_claim": True,
            "no_exact_replay_claim": True,
            "no_continuous_in_run_recurrent_execute_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_basin_object": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": next_step,
    }
    return summary, _build_ladder(_load_json(_repo(args.source_ladder)))


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49V - Candidate-Time C Staging Audit",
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
        summary["claim_boundary"]["summary"],
        "```",
        "",
        "## Next",
        "",
        "```text",
        summary["next_recommended_step"],
        "```",
    ]
    return "\n".join(lines) + "\n"


def _write_outputs(
    *,
    args: argparse.Namespace,
    summary: dict[str, Any],
    ladder: dict[str, Any],
    g2_catalog: list[dict[str, Any]],
) -> None:
    out_root = _repo(args.out_root)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49v_classification_ladder_v40.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_generation2_prepare_catalog.jsonl", g2_catalog)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    post = summary["post_result_classification"]
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49V"
    manifest["latest_p30_extension_result"] = {
        "step": "49V",
        "name": "Candidate-Time C Staging Audit",
        "runner": "experiments/scripts/p30_run_step49v_candidate_time_c_staging_audit.py",
        "output_root": "outputs/p30/step49v-candidate-time-c-staging-audit-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": bool(summary["method"]["cuda_dispatched"]),
            "simulator_v22_modified": False,
            "generation1_feedback_export_rows": summary["method"]["generation1_feedback_export_rows"],
            "generation2_prepare_rows": summary["method"]["generation2_prepare_rows"],
            "second_generation_execute_rows": 0,
        },
        "classification": {
            "candidate_time_export_class": post["candidate_time_c_export"]["class"],
            "generation2_prepare_class": post["generation2_prepare"]["class"],
            "final_vs_candidate_time_class": post["final_vs_candidate_time"]["class"],
            "second_generation_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"]["summary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49v"
    manifest["next_recommended_experiment_shape"] = (
        "second-generation execute validation if candidate-time selector rows were restored; otherwise classify generation-boundary selector loss"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo(args.out_root)
    export_root = out_root / "generation1_candidate_time_export"
    g2_prepare_root = out_root / "generation2_candidate_time_prepare"
    export_manifest_path = export_root / "p30_step49v_generation1_candidate_time_export_manifest.json"
    g2_prepare_manifest_path = g2_prepare_root / "p30_step49v_generation2_candidate_time_prepare_manifest.json"

    if args.analyze_only:
        export_manifest = _load_json(export_manifest_path)
        g2_prepare_manifest = _load_json(g2_prepare_manifest_path)
        g2_catalog, g2_surface = _prepare_surface(g2_prepare_manifest, args)
        summary, ladder = _make_summary(
            args=args,
            export_manifest=export_manifest,
            g2_prepare_manifest=g2_prepare_manifest,
            g2_catalog=g2_catalog,
            g2_surface=g2_surface,
            source_49u_summary=_load_json(_repo(args.source_49u_summary)),
        )
        _write_outputs(args=args, summary=summary, ladder=ladder, g2_catalog=g2_catalog)
        _update_manifest(summary)
        return 0

    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    export_root.mkdir(parents=True, exist_ok=True)
    g2_prepare_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    source_rows = _source_panel(args, contract)
    export_policies = _write_policy_wrappers(out_root=export_root, packet_ids=[str(row["packet_id"]) for row in source_rows])
    export_policies.update(
        _write_feedback_policy_wrapper(
            out_root=export_root,
            base_policy_path=_repo(args.base_feedback_policy),
            source_policies=export_policies,
            packet_ids=[str(row["packet_id"]) for row in source_rows],
        )
    )
    export_manifest: dict[str, Any] = {
        "schema_name": "P30Step49VGeneration1CandidateTimeExportManifest",
        "schema_version": "1.0.0",
        "purpose": "Rerun selected 49R feedback rows and export C at 49T second-candidate steps.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_49r_feedback_manifest": _rel(_repo(args.source_49r_feedback_manifest)),
        "source_49t_panel": _rel(_repo(args.source_49t_panel)),
        "policies": export_policies,
        "claim_boundary": {
            "candidate_time_c_export_only": True,
            "c_initialized_replay_only_next_phase": True,
            "no_second_generation_execute_claim": True,
        },
        "runs": [],
    }
    _write_json(export_manifest_path, export_manifest)
    start = time.time()
    export_results = _run_export_rows(
        source_rows,
        args,
        contract,
        plan,
        export_policies,
        export_manifest,
        phase_dir=export_root,
        manifest_path=export_manifest_path,
    )
    export_manifest["runs"] = sorted(export_results, key=lambda item: item["row_id"])
    export_manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    export_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(export_manifest_path, export_manifest)
    failed = [row for row in export_manifest["runs"] if row.get("status") == "fail"]
    if failed or args.dry_run:
        return int(failed[0].get("returncode") or 1) if failed else 0

    g2_rows = _prepare_rows_from_exports(export_manifest, contract)
    g2_args = argparse.Namespace(**vars(args))
    g2_args.steps = int(args.generation2_steps)
    g2_args.prepare_field_interval = int(args.generation2_field_interval)
    g2_policies = _write_policy_wrappers(out_root=g2_prepare_root, packet_ids=[str(row["packet_id"]) for row in g2_rows])
    g2_prepare_manifest: dict[str, Any] = {
        "schema_name": "P30Step49VGeneration2CandidateTimePrepareManifest",
        "schema_version": "1.0.0",
        "purpose": "Run generation-2 prepare search from candidate-time C checkpoints.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_generation1_candidate_time_export_manifest": _rel(export_manifest_path),
        "policies": g2_policies,
        "claim_boundary": {
            "prepare_search_only": True,
            "c_initialized_replay_only": True,
            "no_second_generation_execute_claim": True,
        },
        "runs": [],
    }
    _write_json(g2_prepare_manifest_path, g2_prepare_manifest)
    start = time.time()
    g2_results = _run_prepare_rows(
        g2_rows,
        g2_args,
        contract,
        plan,
        g2_policies,
        g2_prepare_manifest,
        phase_dir=g2_prepare_root,
        manifest_path=g2_prepare_manifest_path,
    )
    g2_prepare_manifest["runs"] = sorted(g2_results, key=lambda item: item["row_id"])
    g2_prepare_manifest["phase_status"] = "runs_complete"
    g2_prepare_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(g2_prepare_manifest_path, g2_prepare_manifest)
    failed = [row for row in g2_prepare_manifest["runs"] if row.get("status") == "fail"]
    if failed:
        return int(failed[0].get("returncode") or 1)

    g2_catalog, g2_surface = _prepare_surface(g2_prepare_manifest, args)
    summary, ladder = _make_summary(
        args=args,
        export_manifest=export_manifest,
        g2_prepare_manifest=g2_prepare_manifest,
        g2_catalog=g2_catalog,
        g2_surface=g2_surface,
        source_49u_summary=_load_json(_repo(args.source_49u_summary)),
    )
    _write_outputs(args=args, summary=summary, ladder=ladder, g2_catalog=g2_catalog)
    _update_manifest(summary)
    print(json.dumps({"verdict": summary["verdict"], "post_result_classification": summary["post_result_classification"], "out_root": _rel(out_root)}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
