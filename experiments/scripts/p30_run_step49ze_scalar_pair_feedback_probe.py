#!/usr/bin/env python3
"""P30 Step 49ZE / 30H H6: first v23 scalar-pair feedback probe."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import math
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

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49a_polarity_transform_audit import (  # noqa: E402
    _classify_row as _classify_49a_row,
)
from p30_run_step49c_polarity_multiplication_classifier import (  # noqa: E402
    _component_surfaces,
)


SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"
SIM_V23 = ROOT / "simulations/active/simulation-v23-cuda.py"
EXPECTED_V22_SHA256 = "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1"

SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "feedback_execute/p30_step49y_feedback_execute_manifest.json"
SOURCE_49Y_NO_FEEDBACK_MANIFEST = (
    SOURCE_49Y_ROOT / "no_feedback_execute/p30_step49y_no_feedback_execute_manifest.json"
)
SOURCE_49ZC_ROWS = (
    ROOT
    / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1/"
    / "p30_step49zc_dual_boundary_complementarity_classifier_classified_rows.jsonl"
)
BASE_SCALAR_POLICY = (
    ROOT
    / "experiments/policies/v23/appendix_c_split/"
    / "p23_appendix_c_split_feedback_scalar_pair_policy_v1.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49ze_scalar_pair_feedback_probe_summary_v1.json"

FIELD_KEYS = [
    "post_J_postclamp__Jx_field",
    "post_J_postclamp__Jy_field",
    "post_J_postclamp__J_mag_field",
    "post_core_pre_closure__C_field",
]

INTRO = """\
Step 49ZE is also 30H H6: the first bounded CUDA probe of the new v23
scalar_pair_feedback_v1 mode.

H5 established that the v23 fork still runs old masked_flux_coefficients_v1
feedback without requiring scalar-pair policy fields or leaking scalar-pair
telemetry. H6 now changes exactly one experimental axis: the feedback mode is
switched from the old hashed flux-coefficient map to the new scalar-pair
targeted coefficient map.

The probe is deliberately small and matched:

  one 49Y/49ZC source row with checkpoint-local scalar C pair proxy;
  one 49Y/49ZC premature-lineage control without checkpoint-local scalar C
    pair proxy;
  each row rerun in v23 as no-feedback, old masked-flux feedback, and new
    scalar-pair feedback.

This is not a recurrence, identity, reproduction, abundance, or basin claim.
The first question is observational:

  What does the new v23 scalar-pair layer actually detect and couple to, and
  what endpoint class does that produce relative to matched no-feedback and
  old-feedback rows?

The result remains P30 diagnostic only.
"""

CLASSES = [
    {
        "class_id": "step49ze_v23_scalar_pair_feedback_probe",
        "definition": "Runs the first matched v23 scalar_pair_feedback_v1 source/control probe.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_matched_no_feedback_old_feedback_scalar_feedback_panel",
        "definition": "Each selected source/control row is rerun as no-feedback, old masked-flux feedback, and new scalar-pair feedback.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_scalar_pair_feedback_target_detected_and_coupled",
        "definition": "scalar_pair_feedback_v1 detected an eligible scalar C pair at split commit and applied core coupling after the split.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_scalar_pair_feedback_no_target_detected_fail_closed",
        "definition": "scalar_pair_feedback_v1 emitted scalar-pair telemetry but failed closed because no eligible scalar pair was detected.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_scalar_pair_feedback_control_competitive_detection",
        "definition": "A control row also reached scalar-pair target detection, so target specificity is not established.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_endpoint_scalar_pair_proxy_present",
        "definition": "The final C endpoint contains a high-C scalar component-pair proxy under the H6 endpoint classifier.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_endpoint_scalar_pair_proxy_absent",
        "definition": "The final C endpoint does not contain a high-C scalar component-pair proxy under the H6 endpoint classifier.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_delta_polarity_classified",
        "definition": "The feedback-induced delta-J endpoint was classified with the Step 49A/49C polarity components.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
    {
        "class_id": "step49ze_no_recurrent_polarity_generation_claim",
        "definition": "49ZE/H6 is a first intervention probe only and does not claim recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZE / 30H H6",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZE / 30H H6 v23 scalar-pair feedback probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49ze_scalar_pair_feedback_probe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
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


def _load_json(path: Path | str) -> Any:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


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


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in str(value)).strip("_")


def _latest(path: Path, pattern: str) -> str | None:
    matches = sorted(path.glob(pattern), key=lambda item: item.stat().st_mtime)
    return _rel(matches[-1]) if matches else None


def _source_role(row: dict[str, Any]) -> str:
    if str(row.get("selection_role")) == "lineage_aware_inherited_selector_like_candidate":
        return "source_scalar_checkpoint_pair_proxy"
    return "premature_control_no_scalar_checkpoint_pair_proxy"


def _selected_source_control_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    feedback_manifest = _load_json(args.source_49y_feedback_manifest)
    no_feedback_manifest = _load_json(args.source_49y_no_feedback_manifest)
    zc_rows = _load_jsonl(args.source_49zc_rows)

    feedback_by_candidate = {
        str(row["source_prepare_row_id"]): row
        for row in feedback_manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    }
    no_feedback_by_candidate = {
        str(row["source_prepare_row_id"]): row
        for row in no_feedback_manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    }

    source = next(
        (
            row
            for row in zc_rows
            if str(row.get("selection_role")) == "lineage_aware_inherited_selector_like_candidate"
            and bool(row.get("checkpoint_scalar_pair_proxy"))
            and str(row.get("candidate_id")) in feedback_by_candidate
            and str(row.get("candidate_id")) in no_feedback_by_candidate
        ),
        None,
    )
    control = next(
        (
            row
            for row in zc_rows
            if str(row.get("selection_role")) == "premature_lineage_early_polarity_control"
            and not bool(row.get("checkpoint_scalar_pair_proxy"))
            and str(row.get("candidate_id")) in feedback_by_candidate
            and str(row.get("candidate_id")) in no_feedback_by_candidate
        ),
        None,
    )
    if source is None or control is None:
        raise ValueError("Could not find matched 49Y/49ZC source and control rows for H6.")

    selected: list[dict[str, Any]] = []
    for zc in [source, control]:
        candidate_id = str(zc["candidate_id"])
        selected.append(
            {
                "candidate_id": candidate_id,
                "selection_role": str(zc.get("selection_role") or ""),
                "h6_role": _source_role(zc),
                "load_id": str(zc.get("load_id") or ""),
                "seed": int(zc.get("seed") or feedback_by_candidate[candidate_id].get("seed") or 0),
                "checkpoint_scalar_pair_proxy": bool(zc.get("checkpoint_scalar_pair_proxy")),
                "checkpoint_scalar_component_count": int(zc.get("checkpoint_scalar_component_count") or 0),
                "checkpoint_scalar_component_spread_px": float(zc.get("checkpoint_scalar_component_spread_px") or 0.0),
                "source_pair_relation_observed": bool(zc.get("source_pair_relation_observed")),
                "split_feedback_observed_post_split_class": str(
                    zc.get("split_feedback_observed_post_split_class") or ""
                ),
                "split_feedback_transform_class": str(zc.get("split_feedback_transform_class") or ""),
                "feedback_source_run": feedback_by_candidate[candidate_id],
                "no_feedback_source_run": no_feedback_by_candidate[candidate_id],
            }
        )
    return selected, feedback_manifest, no_feedback_manifest


def _write_scalar_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
) -> dict[str, str]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49ze_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49ze_v23_scalar_pair_feedback_probe"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZE / 30H H6 scalar-pair feedback wrapper."
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = (
        "Allow the bounded 49Y/49ZC H6 packet ids while preserving scalar_pair_feedback_v1 semantics."
    )

    contract = policy.setdefault("policy_contract", {})
    execution = contract.setdefault("execution_tranche", {})
    execution["stable_trusted_anchors_only"] = False
    execution["allowed_packet_ids"] = packet_ids
    packet_shape = contract.setdefault("baseline_packet_shape_contract", {})
    packet_shape["seed"] = "per_row"
    packet_shape["headless_steps"] = "per_regime"

    mode_contract = contract.setdefault("feedback_mode_contract", {})
    mode_contract["selected_mode"] = "scalar_pair_feedback_v1"
    mode_contract["allowed_modes"] = ["scalar_pair_feedback_v1"]

    coeff_contract = contract.setdefault("feedback_coefficient_map_contract", {})
    coeff_contract["mode"] = "scalar_pair_feedback_v1"
    coeff_contract["coupling_beta"] = 0.15

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
    }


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


def _h6_rows(selected_rows: list[dict[str, Any]], scalar_policy: dict[str, str], out_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        for mode in ["no_feedback", "old_masked_flux_feedback", "scalar_pair_feedback"]:
            source_run = (
                selected["no_feedback_source_run"]
                if mode == "no_feedback"
                else selected["feedback_source_run"]
            )
            row_id = f"49ze_{mode}_{role}_{hash_prefix}"
            run_dir = out_root / mode / row_id
            cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
            if mode == "scalar_pair_feedback":
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", scalar_policy["feedback_policy_id"])
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", scalar_policy["feedback_policy_path"])
            rows.append(
                {
                    "row_id": row_id,
                    "mode": mode,
                    "feedback_enabled": mode != "no_feedback",
                    "feedback_mode_expected": (
                        "disabled"
                        if mode == "no_feedback"
                        else (
                            "masked_flux_coefficients_v1"
                            if mode == "old_masked_flux_feedback"
                            else "scalar_pair_feedback_v1"
                        )
                    ),
                    "candidate_id": selected["candidate_id"],
                    "source_prepare_row_id": selected["candidate_id"],
                    "source_49y_row_id": source_run["row_id"],
                    "h6_role": selected["h6_role"],
                    "selection_role": selected["selection_role"],
                    "row_role": selected["selection_role"],
                    "load_id": selected["load_id"],
                    "seed": int(selected["seed"]),
                    "packet_id": str(source_run.get("packet_id") or ""),
                    "selected_prepare_hash": str(source_run.get("selected_prepare_hash") or ""),
                    "selected_prepare_step": int(source_run.get("selected_prepare_step") or 0),
                    "checkpoint_scalar_pair_proxy": bool(selected["checkpoint_scalar_pair_proxy"]),
                    "checkpoint_scalar_component_count": int(selected["checkpoint_scalar_component_count"]),
                    "checkpoint_scalar_component_spread_px": float(
                        selected["checkpoint_scalar_component_spread_px"]
                    ),
                    "source_pair_relation_observed": bool(selected["source_pair_relation_observed"]),
                    "source_49zc_split_feedback_class": selected["split_feedback_observed_post_split_class"],
                    "source_49zc_split_feedback_transform_class": selected["split_feedback_transform_class"],
                    "run_dir": _rel(run_dir),
                    "telemetry_dir": _rel(run_dir / "telemetry"),
                    "checkpoint_dir": _rel(run_dir / "native_c_checkpoints"),
                    "command": cmd,
                    "status": "pending",
                }
            )
    return rows


def _run_row(row: dict[str, Any], args: argparse.Namespace, cuda_device: str) -> dict[str, Any]:
    run_dir = _repo(row["run_dir"])
    telemetry_dir = _repo(row["telemetry_dir"])
    checkpoint_dir = _repo(row["checkpoint_dir"])
    if args.allow_overwrite and run_dir.exists():
        shutil.rmtree(run_dir)
    telemetry_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)

    entry = dict(row)
    entry["cuda_device"] = str(cuda_device)
    if args.dry_run:
        entry["status"] = "dry_run"
        return entry

    steps = int(_arg_value(entry["command"], "--headless-steps") or 120)
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step49ze"),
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
            "CUDA_VISIBLE_DEVICES": str(cuda_device),
        }
    )
    log_path = run_dir / "simulation.log"
    start = time.time()
    with log_path.open("w", encoding="utf-8") as log:
        proc = subprocess.run(
            entry["command"],
            cwd=ROOT,
            env=env,
            stdout=log,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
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
        entry["log_tail"] = "\n".join(log_path.read_text(encoding="utf-8", errors="replace").splitlines()[-50:])
    return entry


def _run_rows(rows: list[dict[str, Any]], args: argparse.Namespace, manifest_path: Path) -> list[dict[str, Any]]:
    devices = [str(item) for item in args.cuda_devices] or ["0"]
    assignments = [(row, devices[index % len(devices)]) for index, row in enumerate(rows)]
    if args.dry_run or args.max_workers <= 1:
        results = []
        for row, cuda in assignments:
            result = _run_row(row, args, cuda)
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result.get('cuda_device')}")
        return results

    results: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=int(args.max_workers)) as executor:
        futures = {executor.submit(_run_row, row, args, cuda): row["row_id"] for row, cuda in assignments}
        for future in as_completed(futures):
            result = future.result()
            results.append(result)
            _write_json(
                manifest_path,
                {
                    "schema_name": "P30Step49ZEV23ScalarPairFeedbackProbeManifest",
                    "schema_version": "1.0.0",
                    "date": "2026-05-27",
                    "phase_status": "running",
                    "intro": INTRO,
                    "runs": sorted(results, key=lambda item: item["row_id"]),
                },
            )
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result.get('cuda_device')} wall={result.get('wall_seconds')}"
            )
    return results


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
    feedback_activation_steps: list[int] = []
    fail_closed_steps: list[int] = []
    scalar_steps: list[int] = []
    scalar_detected_steps: list[int] = []
    scalar_reasons = Counter()
    scalar_component_counts: list[int] = []
    scalar_eligible_counts: list[int] = []
    scalar_separations: list[float] = []
    scalar_balances: list[float] = []
    feedback_modes = Counter()
    feedback_reasons = Counter()
    coeff_means: list[float] = []
    coeff_mins: list[float] = []
    coeff_maxs: list[float] = []

    for line in hook_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if record.get("record_type") == "hook_stream_metadata":
            metadata = record
            continue
        if record.get("stage") != "post_core_pre_closure":
            continue
        step = int(record.get("step") or 0)
        if str(record.get("appendix_c_split_status") or "") == "split_executed":
            execute_steps.append(step)
        mode = record.get("appendix_c_split_feedback_mode")
        if mode:
            feedback_modes[str(mode)] += 1
        if bool(record.get("appendix_c_split_feedback_active")):
            feedback_active_steps.append(step)
        if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
            feedback_core_steps.append(step)
        activation = record.get("appendix_c_split_feedback_activation_step")
        if activation not in (None, "", 0):
            feedback_activation_steps.append(int(activation))
        if bool(record.get("appendix_c_split_feedback_fail_closed")):
            fail_closed_steps.append(step)
        reason = str(record.get("appendix_c_split_feedback_fail_closed_reason") or "")
        if reason:
            feedback_reasons[reason] += 1
        if "appendix_c_split_feedback_scalar_pair_detected" in record:
            scalar_steps.append(step)
            detected = bool(record.get("appendix_c_split_feedback_scalar_pair_detected"))
            if detected:
                scalar_detected_steps.append(step)
            scalar_reasons[str(record.get("appendix_c_split_feedback_scalar_pair_reason") or "")] += 1
            scalar_component_counts.append(int(record.get("appendix_c_split_feedback_scalar_pair_component_count") or 0))
            scalar_eligible_counts.append(
                int(record.get("appendix_c_split_feedback_scalar_pair_eligible_component_count") or 0)
            )
            sep = record.get("appendix_c_split_feedback_scalar_pair_selected_separation_px")
            bal = record.get("appendix_c_split_feedback_scalar_pair_selected_balance")
            if isinstance(sep, (int, float)):
                scalar_separations.append(float(sep))
            if isinstance(bal, (int, float)):
                scalar_balances.append(float(bal))
        for key, target in [
            ("appendix_c_split_feedback_core_coefficient_mean", coeff_means),
            ("appendix_c_split_feedback_core_coefficient_min", coeff_mins),
            ("appendix_c_split_feedback_core_coefficient_max", coeff_maxs),
        ]:
            value = record.get(key)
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
            "feedback_enabled": bool(metadata.get("appendix_c_split_feedback_enabled")),
            "feedback_mode": str(metadata.get("appendix_c_split_feedback_mode") or ""),
            "feedback_policy_id": str(metadata.get("appendix_c_split_feedback_policy_id") or ""),
            "feedback_coupling_beta": metadata.get("appendix_c_split_feedback_coupling_beta"),
            "split_run_id": str(metadata.get("appendix_c_split_run_id") or ""),
        },
        "execute_steps": sorted(set(execute_steps)),
        "feedback_active_steps": sorted(set(feedback_active_steps)),
        "feedback_core_coupling_steps": sorted(set(feedback_core_steps)),
        "feedback_activation_steps": sorted(set(feedback_activation_steps)),
        "feedback_fail_closed_steps": sorted(set(fail_closed_steps)),
        "feedback_modes_seen": dict(sorted(feedback_modes.items())),
        "feedback_fail_closed_reason_counts": dict(sorted(feedback_reasons.items())),
        "scalar_pair_telemetry_steps": sorted(set(scalar_steps)),
        "scalar_pair_detected_steps": sorted(set(scalar_detected_steps)),
        "scalar_pair_reason_counts": dict(sorted(scalar_reasons.items())),
        "scalar_pair_component_count_max": max(scalar_component_counts) if scalar_component_counts else 0,
        "scalar_pair_eligible_component_count_max": max(scalar_eligible_counts) if scalar_eligible_counts else 0,
        "scalar_pair_selected_separation_px_max": max(scalar_separations) if scalar_separations else None,
        "scalar_pair_selected_balance_max": max(scalar_balances) if scalar_balances else None,
        "coefficient_mean_minmax": {
            "mean_min": min(coeff_means) if coeff_means else None,
            "mean_max": max(coeff_means) if coeff_means else None,
            "coeff_min_min": min(coeff_mins) if coeff_mins else None,
            "coeff_max_max": max(coeff_maxs) if coeff_maxs else None,
        },
    }


def _field_delta(feedback_field_path: str | None, no_feedback_field_path: str | None, split_step: int) -> dict[str, Any]:
    out: dict[str, Any] = {
        "feedback_field_dump": feedback_field_path,
        "no_feedback_field_dump": no_feedback_field_path,
        "field_compare_available": False,
        "keys": {},
        "max_abs_delta_post_activation_all_keys": 0.0,
    }
    if not feedback_field_path or not no_feedback_field_path:
        return out
    fb_path = _repo(feedback_field_path)
    nf_path = _repo(no_feedback_field_path)
    out["field_compare_available"] = bool(fb_path.exists() and nf_path.exists())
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
            final = None
            post_steps: list[int] = []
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
                float(out["max_abs_delta_post_activation_all_keys"]),
                max_post,
            )
    return out


def _distance_xy(a: list[float], b: list[float]) -> float:
    return float(math.hypot(float(a[0]) - float(b[0]), float(a[1]) - float(b[1])))


def _component_records(mask: np.ndarray, weights: np.ndarray, min_pixels: int) -> list[dict[str, Any]]:
    seen = np.zeros(mask.shape, dtype=bool)
    height, width = mask.shape
    records: list[dict[str, Any]] = []
    for y in range(height):
        for x in range(width):
            if seen[y, x] or not bool(mask[y, x]):
                continue
            stack = [(y, x)]
            seen[y, x] = True
            pixels: list[tuple[int, int]] = []
            while stack:
                cy, cx = stack.pop()
                pixels.append((cy, cx))
                for ny in (cy - 1, cy, cy + 1):
                    for nx in (cx - 1, cx, cx + 1):
                        if ny == cy and nx == cx:
                            continue
                        if 0 <= ny < height and 0 <= nx < width and not seen[ny, nx] and bool(mask[ny, nx]):
                            seen[ny, nx] = True
                            stack.append((ny, nx))
            if len(pixels) < int(min_pixels):
                continue
            ys = np.asarray([item[0] for item in pixels], dtype=np.int64)
            xs = np.asarray([item[1] for item in pixels], dtype=np.int64)
            ws = np.asarray(weights[ys, xs], dtype=np.float64)
            total = float(np.sum(ws))
            if total <= 0.0:
                continue
            records.append(
                {
                    "component_id": len(records),
                    "pixel_count": int(len(pixels)),
                    "l1": total,
                    "peak": float(np.max(ws)),
                    "centroid_xy": [
                        float(np.sum(xs * ws) / total),
                        float(np.sum(ys * ws) / total),
                    ],
                    "bbox_xyxy": [int(np.min(xs)), int(np.min(ys)), int(np.max(xs)), int(np.max(ys))],
                }
            )
    return sorted(records, key=lambda item: float(item["l1"]), reverse=True)


def _endpoint_scalar_pair_proxy(field_dump: str | None, args: argparse.Namespace) -> dict[str, Any]:
    if not field_dump:
        return {"available": False}
    path = _repo(field_dump)
    if not path.exists():
        return {"available": False, "path": _rel(path)}
    with np.load(path) as npz:
        key = "post_core_pre_closure__C_field"
        step_key = f"{key}__steps"
        if key not in npz.files or step_key not in npz.files:
            return {"available": False, "path": _rel(path)}
        steps = [int(x) for x in np.asarray(npz[step_key], dtype=np.int64)]
        idx = {step: index for index, step in enumerate(steps)}[max(steps)]
        arr = np.asarray(npz[key][idx], dtype=np.float64)
    finite = arr[np.isfinite(arr)]
    if finite.size == 0:
        return {"available": True, "pair_proxy": False, "reason": "no_finite_values"}
    threshold = float(np.quantile(finite, float(args.endpoint_scalar_threshold_quantile)))
    mask = arr >= threshold
    weights = np.where(mask, arr - threshold, 0.0)
    comps = _component_records(mask, weights, int(args.endpoint_min_component_pixels))
    eligible = []
    for index, comp_a in enumerate(comps):
        for comp_b in comps[index + 1 :]:
            sep = _distance_xy(comp_a["centroid_xy"], comp_b["centroid_xy"])
            if sep < float(args.endpoint_min_separation_px) or sep > float(args.endpoint_max_separation_px):
                continue
            balance = min(float(comp_a["l1"]), float(comp_b["l1"])) / max(float(comp_a["l1"]), float(comp_b["l1"]))
            eligible.append(
                {
                    "component_a_id": int(comp_a["component_id"]),
                    "component_b_id": int(comp_b["component_id"]),
                    "separation_px": sep,
                    "balance": balance,
                    "score": balance * min(float(comp_a["l1"]), float(comp_b["l1"])) / max(sep, 1e-6),
                }
            )
    selected = sorted(eligible, key=lambda item: float(item["score"]), reverse=True)
    return {
        "available": True,
        "path": _rel(path),
        "threshold": threshold,
        "component_count": len(comps),
        "eligible_pair_count": len(selected),
        "pair_proxy": bool(selected),
        "selected_pair": selected[0] if selected else None,
        "top_components": comps[:8],
    }


def _polarity_args(args: argparse.Namespace) -> SimpleNamespace:
    return SimpleNamespace(
        grid_nx=int(args.grid_nx),
        grid_ny=int(args.grid_ny),
        roi_radius=int(args.roi_radius),
        sign_threshold_frac=float(args.sign_threshold_frac),
        balance_threshold=float(args.balance_threshold),
        resolved_separation_threshold=float(args.resolved_separation_threshold),
        axis_alignment_threshold=float(args.axis_alignment_threshold),
        min_component_pixels=int(args.min_component_pixels),
        min_local_pair_separation=float(args.min_local_pair_separation),
        max_local_pair_separation=float(args.max_local_pair_separation),
        min_pair_balance=float(args.min_pair_balance),
        min_pair_center_spread=float(args.min_pair_center_spread),
        min_paired_l1_fraction=float(args.min_paired_l1_fraction),
    )


def _runtime_class(row: dict[str, Any], hook: dict[str, Any]) -> str:
    if row["mode"] == "no_feedback":
        return "no_feedback_execute_baseline"
    if row["mode"] == "old_masked_flux_feedback":
        return "old_masked_flux_feedback_core_coupled" if hook.get("feedback_core_coupling_steps") else "old_masked_flux_feedback_no_core_coupling"
    if hook.get("scalar_pair_detected_steps") and hook.get("feedback_core_coupling_steps"):
        return "step49ze_scalar_pair_feedback_target_detected_and_coupled"
    if hook.get("scalar_pair_telemetry_steps") and hook.get("feedback_fail_closed_steps"):
        return "step49ze_scalar_pair_feedback_no_target_detected_fail_closed"
    if hook.get("scalar_pair_detected_steps"):
        return "scalar_pair_feedback_target_detected_without_core_coupling"
    return "scalar_pair_feedback_no_scalar_telemetry_observed"


def _delta_geometry_class(polarity: dict[str, Any] | None, component_pair: dict[str, Any] | None) -> str:
    if not polarity:
        return "delta_geometry_not_classified"
    metrics = polarity.get("metrics") or {}
    comp_metrics = (component_pair or {}).get("metrics") or {}
    if bool(comp_metrics.get("local_pair_multiplicity")):
        return "local_polarity_pair_multiplicity_candidate"
    if bool(metrics.get("bipolar_transform_candidate")):
        return "resolved_single_bipolar_transform_without_pair_multiplication"
    if bool(metrics.get("projection_polarity_present") or metrics.get("source_sink_polarity_present")):
        return "polarity_bearing_scar"
    return "no_resolved_delta_polarity"


def _classify_runs(runs: list[dict[str, Any]], args: argparse.Namespace) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    run_by_key = {(str(row["candidate_id"]), str(row["mode"])): row for row in runs}
    hook_audits = {str(row["row_id"]): _parse_hook(row.get("hook_stream")) for row in runs}
    p_args = _polarity_args(args)
    row_audits: list[dict[str, Any]] = []
    classified: list[dict[str, Any]] = []

    for row in sorted(runs, key=lambda item: item["row_id"]):
        hook = hook_audits[str(row["row_id"])]
        runtime_class = _runtime_class(row, hook)
        endpoint_scalar = _endpoint_scalar_pair_proxy(row.get("field_dump"), args)
        row_audit = {
            "row_id": row["row_id"],
            "candidate_id": row["candidate_id"],
            "mode": row["mode"],
            "h6_role": row["h6_role"],
            "selection_role": row["selection_role"],
            "load_id": row["load_id"],
            "seed": int(row["seed"]),
            "split_step": int(row["selected_prepare_step"]),
            "runtime_class": runtime_class,
            "hook_audit": hook,
            "endpoint_scalar_pair_proxy": endpoint_scalar,
        }
        if row["mode"] != "no_feedback":
            no_feedback = run_by_key.get((str(row["candidate_id"]), "no_feedback"))
            delta = _field_delta(
                row.get("field_dump"),
                no_feedback.get("field_dump") if no_feedback else None,
                int(row["selected_prepare_step"]),
            )
            row_audit["no_feedback_row_id"] = no_feedback.get("row_id") if no_feedback else None
            row_audit["field_delta"] = delta
            row_audit["field_delta_present"] = (
                bool(delta.get("field_compare_available"))
                and float(delta.get("max_abs_delta_post_activation_all_keys") or 0.0)
                > float(args.field_delta_tolerance)
            )
            polarity = None
            component_pair = None
            if row_audit["field_delta_present"]:
                try:
                    manifest_row = dict(row)
                    manifest_row.setdefault("row_role", row.get("selection_role") or row.get("h6_role") or "")
                    polarity = _classify_49a_row(manifest_row=manifest_row, summary_row=row_audit, args=p_args)
                    try:
                        surfaces = _component_surfaces(
                            row=polarity,
                            feedback_summary_row=row_audit,
                            args=p_args,
                        )
                        multiplicity_surfaces = [
                            name for name, analysis in surfaces.items() if bool(analysis["local_pair_multiplicity"])
                        ]
                        component_pair = {
                            "component_pair_surfaces": surfaces,
                            "metrics": {
                                "local_pair_multiplicity": bool(multiplicity_surfaces),
                                "multiplicity_surfaces": multiplicity_surfaces,
                                "local_pair_count_max": max(int(item["local_pair_count"]) for item in surfaces.values()),
                                "local_pair_center_spread_max": max(
                                    float(item["local_pair_center_spread_px"]) for item in surfaces.values()
                                ),
                                "local_pair_paired_l1_fraction_max": max(
                                    float(item["local_pair_paired_l1_fraction"]) for item in surfaces.values()
                                ),
                            },
                        }
                    except Exception as exc:  # noqa: BLE001
                        component_pair = {"classification_error": str(exc)}
                except Exception as exc:  # noqa: BLE001
                    polarity = {"classification_error": str(exc)}
            row_audit["polarity_delta_classification"] = polarity
            row_audit["component_pair_delta_classification"] = component_pair
            row_audit["delta_geometry_class"] = (
                _delta_geometry_class(polarity, component_pair)
                if row_audit["field_delta_present"]
                else "no_feedback_induced_field_delta"
            )
        row_audits.append(row_audit)

        classes = ["step49ze_v23_scalar_pair_feedback_probe"]
        if row["mode"] != "no_feedback":
            classes.append("step49ze_delta_polarity_classified")
        if bool(endpoint_scalar.get("pair_proxy")):
            classes.append("step49ze_endpoint_scalar_pair_proxy_present")
        elif endpoint_scalar.get("available"):
            classes.append("step49ze_endpoint_scalar_pair_proxy_absent")
        if runtime_class.startswith("step49ze_"):
            classes.append(runtime_class)
        classes.append("step49ze_no_recurrent_polarity_generation_claim")
        classified.append(
            {
                "row_id": row["row_id"],
                "candidate_id": row["candidate_id"],
                "mode": row["mode"],
                "h6_role": row["h6_role"],
                "selection_role": row["selection_role"],
                "seed": int(row["seed"]),
                "checkpoint_scalar_pair_proxy": bool(row.get("checkpoint_scalar_pair_proxy")),
                "runtime_class": runtime_class,
                "execute_reached": bool(hook.get("execute_steps")),
                "execute_steps": hook.get("execute_steps") or [],
                "endpoint_scalar_pair_proxy": bool(endpoint_scalar.get("pair_proxy")),
                "endpoint_scalar_component_count": int(endpoint_scalar.get("component_count") or 0),
                "endpoint_scalar_eligible_pair_count": int(endpoint_scalar.get("eligible_pair_count") or 0),
                "field_delta_present": bool(row_audit.get("field_delta_present")),
                "max_abs_delta_post_activation_all_keys": float(
                    (row_audit.get("field_delta") or {}).get("max_abs_delta_post_activation_all_keys") or 0.0
                ),
                "delta_geometry_class": str(row_audit.get("delta_geometry_class") or "not_applicable"),
                "scalar_pair_detected_steps": hook.get("scalar_pair_detected_steps") or [],
                "scalar_pair_reason_counts": hook.get("scalar_pair_reason_counts") or {},
                "assigned_row_classes": classes,
            }
        )

    return row_audits, classified


def _aggregate(classified: list[dict[str, Any]]) -> dict[str, Any]:
    by_role_mode: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in classified:
        by_role_mode[f"{row['h6_role']}::{row['mode']}"].append(row)
    out: dict[str, Any] = {}
    for key, rows in sorted(by_role_mode.items()):
        out[key] = {
            "row_count": len(rows),
            "runtime_class_counts": dict(sorted(Counter(str(row["runtime_class"]) for row in rows).items())),
            "delta_geometry_class_counts": dict(
                sorted(Counter(str(row["delta_geometry_class"]) for row in rows).items())
            ),
            "endpoint_scalar_pair_proxy_rows": sum(1 for row in rows if bool(row["endpoint_scalar_pair_proxy"])),
            "field_delta_rows": sum(1 for row in rows if bool(row["field_delta_present"])),
            "max_abs_delta_post_activation_all_keys": max(
                float(row["max_abs_delta_post_activation_all_keys"]) for row in rows
            )
            if rows
            else 0.0,
        }
    return out


def _post_result_interpretation(classified: list[dict[str, Any]]) -> dict[str, Any]:
    scalar_rows = [row for row in classified if row["mode"] == "scalar_pair_feedback"]
    source_rows = [row for row in scalar_rows if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    control_rows = [
        row for row in scalar_rows if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"
    ]
    source_detected = any(row["scalar_pair_detected_steps"] for row in source_rows)
    control_detected = any(row["scalar_pair_detected_steps"] for row in control_rows)
    source_endpoint_pair = any(bool(row["endpoint_scalar_pair_proxy"]) for row in source_rows)
    source_pair_delta = any(
        str(row["delta_geometry_class"]) == "local_polarity_pair_multiplicity_candidate"
        for row in source_rows
    )
    no_feedback_source_execute = any(
        bool(row.get("execute_reached"))
        for row in classified
        if row["mode"] == "no_feedback" and row["h6_role"] == "source_scalar_checkpoint_pair_proxy"
    )
    no_feedback_control_execute = any(
        bool(row.get("execute_reached"))
        for row in classified
        if row["mode"] == "no_feedback"
        and row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"
    )
    if source_detected and not control_detected:
        specificity = "scalar_pair_runtime_detection_source_specific_in_h6_panel"
    elif source_detected and control_detected:
        specificity = "step49ze_scalar_pair_feedback_control_competitive_detection"
    elif not source_detected and control_detected:
        specificity = "scalar_pair_runtime_detection_control_only_unexpected"
    else:
        specificity = "scalar_pair_runtime_detection_absent_in_h6_panel"

    if source_pair_delta:
        endpoint = "scalar_pair_feedback_pair_multiplication_candidate_requires_replication"
    elif source_endpoint_pair:
        endpoint = "scalar_pair_feedback_endpoint_scalar_pair_proxy_present_non_promoting"
    elif source_detected:
        endpoint = "scalar_pair_feedback_targeted_nonpair_endpoint_consequence"
    else:
        endpoint = "scalar_pair_feedback_no_source_target_detected_no_endpoint_claim"

    return {
        "specificity_class": specificity,
        "endpoint_class": endpoint,
        "baseline_execution_class": (
            "matched_no_feedback_baselines_execute_for_both_rows"
            if no_feedback_source_execute and no_feedback_control_execute
            else "no_feedback_control_baseline_did_not_execute_split_boundary"
        ),
        "source_scalar_detected": source_detected,
        "control_scalar_detected": control_detected,
        "source_endpoint_scalar_pair_proxy": source_endpoint_pair,
        "source_local_pair_delta": source_pair_delta,
        "no_feedback_source_execute_reached": no_feedback_source_execute,
        "no_feedback_control_execute_reached": no_feedback_control_execute,
        "claim_ceiling": (
            "49ZE/H6 is a bounded v23 intervention probe. It can report detection, "
            "coupling, field deltas, and endpoint classes, but not recurrence, "
            "identity, reproduction, abundance, basin objecthood, learning, or collapse."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 49ZE / 30H H6 v23 Scalar-Pair Feedback Probe",
        "",
        f"Status: {summary['phase_status']}",
        "",
        INTRO.strip(),
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']} passed",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']} passed",
        f"- Specificity class: `{summary['post_result_interpretation']['specificity_class']}`",
        f"- Endpoint class: `{summary['post_result_interpretation']['endpoint_class']}`",
        f"- Baseline execution class: `{summary['post_result_interpretation']['baseline_execution_class']}`",
        "",
        "## Classes",
        "",
    ]
    for key, item in summary["aggregate_by_role_mode"].items():
        lines.append(f"- `{key}`: {item}")
    lines.extend(
        [
            "",
            "## Claim Ceiling",
            "",
            summary["post_result_interpretation"]["claim_ceiling"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> None:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    selected_rows, source_feedback_manifest, no_feedback_manifest = _selected_source_control_rows(args)
    scalar_policy = _write_scalar_policy_wrapper(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=source_feedback_manifest,
        selected_rows=selected_rows,
    )
    planned_rows = _h6_rows(selected_rows, scalar_policy, out_root)

    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZEV23ScalarPairFeedbackProbeManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_manifests": {
                "feedback_49y": _rel(args.source_49y_feedback_manifest),
                "no_feedback_49y": _rel(args.source_49y_no_feedback_manifest),
                "classifier_49zc_rows": _rel(args.source_49zc_rows),
            },
            "selected_rows": [
                {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
                for row in selected_rows
            ],
            "scalar_pair_policy": scalar_policy,
            "planned_rows": planned_rows,
            "runs": [],
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(planned_rows, args, manifest_path)
        manifest["phase_status"] = "dry_run" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    row_audits, classified = _classify_runs(runs, args) if not args.dry_run else ([], [])
    aggregate = _aggregate(classified)
    interpretation = _post_result_interpretation(classified) if classified else {
        "specificity_class": "dry_run_not_classified",
        "endpoint_class": "dry_run_not_classified",
        "claim_ceiling": "Dry run only.",
    }

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "base_scalar_policy_exists": _repo(args.base_scalar_policy).exists(),
        "scalar_wrapper_policy_written": _repo(scalar_policy["feedback_policy_path"]).exists(),
        "selected_source_and_control_rows": len(selected_rows) == 2,
        "planned_six_matched_rows": len(planned_rows) == 6,
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "old_mode_rows_have_no_scalar_telemetry": all(
            not bool(audit["hook_audit"].get("scalar_pair_telemetry_steps"))
            for audit in row_audits
            if audit["mode"] == "old_masked_flux_feedback"
        )
        if row_audits
        else bool(args.dry_run),
        "scalar_mode_rows_emit_scalar_telemetry": all(
            bool(audit["hook_audit"].get("scalar_pair_telemetry_steps"))
            for audit in row_audits
            if audit["mode"] == "scalar_pair_feedback"
        )
        if row_audits
        else bool(args.dry_run),
        "automatic_classification_emitted": bool(classified) or bool(args.dry_run),
    }
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    all_checks_pass = all(bool(value) for value in checks.values())
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})

    summary = {
        "schema_name": "P30Step49ZEV23ScalarPairFeedbackProbeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZE / 30H-H6",
        "phase_status": (
            "h6_complete_scalar_pair_probe_non_promoting"
            if all_checks_pass and not args.dry_run
            else ("dry_run" if args.dry_run else "h6_incomplete")
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "intro": INTRO,
        "classification_ladder": CLASSES,
        "source_artifacts": {
            "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49zc_rows": _rel(args.source_49zc_rows),
        },
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
            "base_scalar_policy": _rel(args.base_scalar_policy),
            "manifest": _rel(manifest_path),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
            "scalar_wrapper_policy": scalar_policy["feedback_policy_sha256"],
        },
        "selected_rows": [
            {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
            for row in selected_rows
        ],
        "scalar_pair_policy": scalar_policy,
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "aggregate_by_role_mode": aggregate,
        "post_result_interpretation": interpretation,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "simulator_v22_unchanged": True,
            "simulator_v23_only": True,
            "scalar_pair_feedback_opt_in_only": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    audit_path = out_root / f"{args.artifact_stem}_row_audits.jsonl"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(audit_path, row_audits)
    _write_jsonl(classified_path, classified)
    _write_json(ladder_path, CLASSES)
    _write_json(args.summary_config, summary)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "runs": f"{run_pass_count}/{len(runs)}",
                "checks": f"{check_pass_count}/{len(checks)}",
                "specificity_class": interpretation["specificity_class"],
                "endpoint_class": interpretation["endpoint_class"],
                "summary": _rel(summary_path),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
