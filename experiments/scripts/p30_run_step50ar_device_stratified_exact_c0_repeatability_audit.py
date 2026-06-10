#!/usr/bin/env python3
"""P30 Step 50AR: device-stratified exact-C0 repeatability audit."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import p30_run_step49r_reproduction_selector_availability_expansion as step49r  # noqa: E402
from p29_run_step7_replay_harness import BASE_ACTION_POLICY, BASE_INSTRUMENTATION_POLICY, BASE_SPLIT_POLICY  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json, _write_npz  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _prepare_surface, _run_prepare_row  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import SIM_V22, SIM_V23, _sha256, _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import (  # noqa: E402
    SOURCE_50D_SUMMARY,
    SOURCE_50G_SUMMARY,
    _post_result,
    _support_contract,
)
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import (  # noqa: E402
    _alignment_records,
    _field_input_rows,
)


SOURCE_50AP_ROOT = ROOT / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
SOURCE_50AP_INIT = (
    SOURCE_50AP_ROOT
    / "prepare_search/source/50AP_exactC0_repA_core04820_ring6_cap30_s00475_init_field.npz"
)
SOURCE_50AP_SIDECAR = (
    SOURCE_50AP_ROOT
    / "prepare_search/source/50AP_exactC0_repA_core04820_ring6_cap30_s00475_init_field.json"
)
SOURCE_50AP_SUMMARY = SOURCE_50AP_ROOT / "p30_step50ap_exact_c0_repeatability_audit_summary.json"
SOURCE_50AQ_SUMMARY = (
    ROOT
    / "outputs/p30/step50aq-exact-c0-device-stratified-classifier-v1"
    / "p30_step50aq_exact_c0_device_stratified_classifier_summary.json"
)

OUT_ROOT = ROOT / "outputs/p30/step50ar-device-stratified-exact-c0-repeatability-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ar_device_stratified_exact_c0_repeatability_audit_summary_v1.json"
TF32_OFF_WRAPPER = ROOT / "experiments/scripts/p30_torch_tf32_off_simulation_v22_wrapper.py"

FIXED_PACKET_ID = "p30_step50ar::exact_c0_anchor_fixed_packet::seed2741"

INTRO = """\
Step 50AR follows the 50AQ device-stratified exact-C0 classification.

50AP showed that four duplicate rows with the same C0 content hash and seed
split by GPU model stratum: the RTX 5060 Ti rows reproduced the near selector
branch, while the RTX 3060 rows did not. That was strong enough to stop
geometry continuation, but not strong enough to say that GPU model was the only
cause. 50AP still allowed packet/load identity, init-field file path, output
path, physical device, process ordering, and GPU model to move together.

50AR tightens the question. It uses one copied C0 anchor file, one seed, one
fixed Appendix-C packet id, no probe, no split feedback, and no coupling. The
only intentional experimental axis is CUDA device assignment, with repeated
runs pinned to each requested physical CUDA index. This is still not a
promotion step. It is a runtime-stratum boundary audit for the native
precondition surface.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50AR device-stratified exact-C0 repeatability audit.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50ap-summary", type=Path, default=SOURCE_50AP_SUMMARY)
    parser.add_argument("--source-50aq-summary", type=Path, default=SOURCE_50AQ_SUMMARY)
    parser.add_argument("--source-50ap-init", type=Path, default=SOURCE_50AP_INIT)
    parser.add_argument("--source-50ap-sidecar", type=Path, default=SOURCE_50AP_SIDECAR)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step50ar_device_stratified_exact_c0_repeatability_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--reported-step-id", default="50AR")
    parser.add_argument("--runtime-control-label", default="default_torch_backend")
    parser.add_argument("--sim-script-override", type=Path, default=None)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741])
    parser.add_argument("--load-ids", nargs="+", default=["50AR_exactC0_fixed_anchor"])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--repeats-per-device", type=int, default=2)
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--split-radius-px", type=float, default=24.0)
    parser.add_argument("--body-radius-px", type=float, default=80.0)
    parser.add_argument("--density-ratio-threshold", type=float, default=1.5)
    parser.add_argument("--split-fraction-threshold", type=float, default=0.03)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--high-focus-threshold", type=float, default=None)
    parser.add_argument("--min-shoulder-cells", type=int, default=256)
    parser.add_argument("--max-shoulder-core-per-cell-ratio", type=float, default=2.0)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _intro_for(args: argparse.Namespace) -> str:
    if str(args.reported_step_id).upper() == "50AV" or str(args.runtime_control_label) == "torch_deterministic_jit_off_v1":
        return """\
Step 50AV follows the 50AU TF32 control classifier with a second backend-axis
audit.

50AT showed that disabling matmul TF32 and cuDNN TF32 did not collapse the
GPU-model branch split. The next plausible implementation-level suspect is not
TF32 specifically, but backend determinism and runtime kernel selection:

  torch.use_deterministic_algorithms(True)
  torch.backends.cudnn.benchmark = False
  torch._C._jit_set_profiling_executor(False)
  torch._C._jit_set_profiling_mode(False)

50AV reruns the fixed-C0/fixed-packet device-stratified audit through a wrapper
that applies those controls before loading simulation-v22-cuda.py. This does
not change v22 itself. It is a runtime-control audit, not a geometry or
naturalization promotion step.
"""
    if str(args.reported_step_id).upper() == "50AT" or str(args.runtime_control_label) == "torch_tf32_off_v1":
        return """\
Step 50AT follows the 50AR runtime-stratum boundary with a targeted TF32 control.

50AR showed that the exact same C0, seed, and fixed Appendix-C packet id still
split by GPU model stratum: the RTX 5060 Ti rows reproduced the near selector
branch, while the RTX 3060 rows did not. One plausible implementation-level
suspect is reduced-precision backend behavior. External PyTorch reports
matmul TF32 disabled already, but cuDNN TF32 enabled by default.

50AT therefore reruns the fixed-C0/fixed-packet device-stratified audit through
a wrapper that executes:

  torch.backends.cuda.matmul.allow_tf32 = False
  torch.backends.cudnn.allow_tf32 = False
  torch.set_float32_matmul_precision("highest")

before loading simulation-v22-cuda.py. This does not change v22 itself. It is a
runtime-control audit, not a geometry or naturalization promotion step.
"""
    return INTRO


def _apply_sim_script_override(args: argparse.Namespace) -> str | None:
    if args.sim_script_override is None:
        return None
    override = _repo_path(args.sim_script_override)
    if not override.exists():
        raise FileNotFoundError(f"Missing sim script override: {override}")
    step49r.SIM = override
    return _rel(override)


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step50ar_v1"
    action["namespace"] = "p30_device_stratified_exact_c0_repeatability_audit"
    action["scope"]["purpose"] = "P30 Step 50AR fixed-C0 fixed-packet device-stratum audit wrapper."
    action["lineage"]["wrapper_reason"] = "Allow the fixed Step 50AR packet id without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step50ar_v1"
    instrumentation["namespace"] = "p30_device_stratified_exact_c0_repeatability_audit"
    instrumentation["scope"]["purpose"] = "P30 Step 50AR device-stratum audit instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow the fixed Step 50AR packet id without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step50ar_v1"
    split["namespace"] = "p30_device_stratified_exact_c0_repeatability_audit"
    split["scope"]["purpose"] = "P30 Step 50AR split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow the fixed Step 50AR packet id without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step50ar_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step50ar_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step50ar_v1.json",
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


def _gpu_inventory() -> dict[str, dict[str, str]]:
    cmd = [
        "nvidia-smi",
        "--query-gpu=index,name,uuid,pci.bus_id",
        "--format=csv,noheader",
    ]
    try:
        completed = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, check=False)
    except OSError:
        return {}
    if completed.returncode != 0:
        return {}
    inventory: dict[str, dict[str, str]] = {}
    for line in completed.stdout.splitlines():
        parts = [part.strip() for part in line.split(",")]
        if len(parts) < 4:
            continue
        index, name, uuid, bus_id = parts[:4]
        inventory[index] = {
            "cuda_device": index,
            "gpu_model": name,
            "gpu_uuid": uuid,
            "gpu_bus_id": bus_id,
        }
    return inventory


def _parse_gpu_model(log_path: str | None) -> str | None:
    if not log_path:
        return None
    path = ROOT / log_path
    if not path.exists():
        return None
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines()[:20]:
        if line.startswith("GPU:"):
            return line.split(":", 1)[1].strip()
    return None


def _runtime_control_seen(log_path: str | None, runtime_control_label: str) -> bool:
    if not log_path:
        return False
    path = ROOT / log_path
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8", errors="replace")
    if runtime_control_label == "torch_tf32_off_v1":
        return "[P30_TF32_CONTROL]" in text and "cudnn.allow_tf32=False" in text
    if runtime_control_label == "torch_deterministic_jit_off_v1":
        return (
            "[P30_BACKEND_CONTROL]" in text
            and "deterministic_algorithms=True" in text
            and "cudnn.benchmark=False" in text
            and "jit_profiling_executor=set" in text
            and "jit_profiling_mode=set" in text
        )
    return True


def _write_prepare_rows(
    args: argparse.Namespace,
    contract: dict[str, Any],
    *,
    source_sidecar: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    source_dir.mkdir(parents=True, exist_ok=True)

    source_init = _repo_path(args.source_50ap_init)
    if not source_init.exists():
        raise FileNotFoundError(f"Missing source C0 anchor: {source_init}")
    with np.load(source_init) as data:
        c0 = np.asarray(data["C0"], dtype=np.float32)
    init_path = source_dir / "50AR_exact_c0_anchor_fixed_file.npz"
    init_sha = _write_npz(init_path, C0=c0)
    sidecar = {
        "schema_name": "P30Step50ARPrepareInitField",
        "schema_version": "1.0.0",
        "load_id": "50AR_exact_c0_anchor_fixed_file",
        "source_50ap_init_field": _rel(source_init),
        "source_50ap_sidecar": _rel(args.source_50ap_sidecar),
        "source_50ap_init_field_sha256": source_sidecar.get("init_field_sha256"),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "source_shape_meta": source_sidecar.get("shape_meta"),
        "core_cells": source_sidecar.get("core_cells"),
        "shoulder_cells": source_sidecar.get("shoulder_cells"),
        "core_per_cell_load": source_sidecar.get("core_per_cell_load"),
        "shoulder_per_cell_load": source_sidecar.get("shoulder_per_cell_load"),
        "shoulder_to_core_per_cell_load_ratio": source_sidecar.get("shoulder_to_core_per_cell_load_ratio"),
        "claim_boundary": "step50ar_fixed_c0_fixed_packet_device_stratum_audit",
    }
    sidecar_path = init_path.with_suffix(".json")
    _write_json(sidecar_path, sidecar)

    seeds = [int(seed) for seed in args.seeds]
    if len(seeds) != 1:
        raise ValueError("50AR requires exactly one seed to keep seed fixed while auditing device stratum.")
    seed = seeds[0]
    rows: list[dict[str, Any]] = []
    for repeat_index in range(1, int(args.repeats_per_device) + 1):
        for cuda_device in [str(item) for item in args.cuda_devices]:
            row = {
                "row_id": f"50ar_prepare_dev{cuda_device}_rep{repeat_index:02d}_exactC0_seed{seed}",
                "row_family": "50AR_device_stratified_exact_c0_repeatability_audit",
                "row_role": "fixed_c0_fixed_packet_device_repeat",
                "variant_id": "step50ar_device_stratified_exact_c0_repeatability_audit",
                "load_id": "50AR_exactC0_fixed_anchor",
                "control_kind": "device_stratum_repeat",
                "target_site": None,
                "loaded_mask_key": source_sidecar.get("loaded_mask_key"),
                "core_mask_key": source_sidecar.get("core_mask_key"),
                "shoulder_mask_key": source_sidecar.get("shoulder_mask_key"),
                "regime_id": contract["base_regime"]["regime_id"],
                "seed": seed,
                "background": float(contract["base_regime"]["background"]),
                "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                "envelope_mode": "adaptive_slow_design",
                "envelope_id": contract["base_regime"]["envelope_id"],
                "init_field": _rel(init_path),
                "init_field_sha256": init_sha,
                "init_sidecar": _rel(sidecar_path),
                "pulse_fraction": None,
                "fixed_pulse_mass": source_sidecar.get("applied_pulse_mass"),
                "fixed_pulse_mass_reference": source_sidecar.get("fixed_pulse_mass_reference"),
                "core_pulse_mass": source_sidecar.get("core_pulse_mass"),
                "shoulder_pulse_mass": source_sidecar.get("shoulder_pulse_mass"),
                "core_dose_scale": source_sidecar.get("core_dose_scale"),
                "shoulder_dose_scale": source_sidecar.get("shoulder_dose_scale"),
                "mass_policy": source_sidecar.get("mass_policy"),
                "assigned_cuda_device": cuda_device,
                "device_repeat_index": repeat_index,
                "packet_id": FIXED_PACKET_ID,
                "contract_id": contract["contract_id"],
                "runtime_control_label": str(args.runtime_control_label),
            }
            rows.append(row)
    setup = {
        "schema_name": "P30Step50ARDeviceStratifiedExactC0RepeatabilityAuditSetup",
        "schema_version": "1.0.0",
        "source_50ap_init_field": _rel(source_init),
        "source_50ap_sidecar": _rel(args.source_50ap_sidecar),
        "init_field": _rel(init_path),
        "init_field_sha256": init_sha,
        "source_50ap_init_field_sha256": source_sidecar.get("init_field_sha256"),
        "same_c0_file_for_all_rows": True,
        "same_packet_id_for_all_rows": True,
        "fixed_packet_id": FIXED_PACKET_ID,
        "runtime_control_label": str(args.runtime_control_label),
        "sim_script_override": _rel(args.sim_script_override) if args.sim_script_override else None,
        "seeds": seeds,
        "cuda_devices": [str(item) for item in args.cuda_devices],
        "repeats_per_device": int(args.repeats_per_device),
        "row_count": len(rows),
        "variants": [sidecar],
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "coupling_disallowed": True,
        "first_gate": "device_stratum_repeatability_before_geometry_continuation",
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _run_device_pinned_rows(
    rows: list[dict[str, Any]],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    policies: dict[str, Any],
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    manifest_path = _repo_path(args.out_root) / f"{args.artifact_stem}_manifest.json"
    if args.dry_run or int(args.max_workers) == 1:
        for row in rows:
            result = _run_prepare_row(row, args, contract, plan, policies, str(row["assigned_cuda_device"]))
            result["assigned_cuda_device"] = str(row["assigned_cuda_device"])
            result["gpu_model_from_log"] = _parse_gpu_model(result.get("log_path"))
            result["runtime_control_seen_in_log"] = _runtime_control_seen(
                result.get("log_path"), str(args.runtime_control_label)
            )
            results.append(result)
            print(f"[{result['status'].upper()}] {result['row_id']} gpu={result['assigned_cuda_device']}")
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
                str(row["assigned_cuda_device"]),
            ): row
            for row in rows
        }
        for future in as_completed(futures):
            row = futures[future]
            result = future.result()
            result["assigned_cuda_device"] = str(row["assigned_cuda_device"])
            result["gpu_model_from_log"] = _parse_gpu_model(result.get("log_path"))
            result["runtime_control_seen_in_log"] = _runtime_control_seen(
                result.get("log_path"), str(args.runtime_control_label)
            )
            results.append(result)
            manifest["prepare_runs"] = sorted(results, key=lambda item: item["row_id"])
            _write_json(manifest_path, manifest)
            print(
                f"[{result['status'].upper()}] {result['row_id']} "
                f"gpu={result['assigned_cuda_device']} model={result.get('gpu_model_from_log')} "
                f"wall={result.get('wall_seconds')}"
            )
    return results


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _per_run_branch(
    alignment_rows: list[dict[str, Any]],
    *,
    selector_threshold: float,
    high_focus_threshold: float,
) -> dict[str, dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in alignment_rows:
        grouped[str(row.get("source_run_row_id"))].append(row)
    out: dict[str, dict[str, Any]] = {}
    for row_id, rows in grouped.items():
        selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
        strict = [row for row in rows if bool(row.get("selector_competent"))]
        high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
        aligned = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
        numeric_near = [
            row
            for row in rows
            if str(row.get("phase_band")) == "mature_or_late"
            and str(row.get("role")) == "source"
            and _finite(row.get("selector_score")) >= float(selector_threshold)
            and _finite(row.get("field_focus_score")) >= 0.80 * float(high_focus_threshold)
        ]
        if aligned:
            branch = "aligned_selector_branch_reproduced"
        elif selector_pool or strict or numeric_near:
            branch = "near_selector_branch_reproduced"
        else:
            branch = "near_selector_branch_absent"
        out[row_id] = {
            "row_id": row_id,
            "branch_class": branch,
            "catalog_rows": len(rows),
            "selector_pool_rows": len(selector_pool),
            "strict_selector_rows": len(strict),
            "numeric_near_rows": len(numeric_near),
            "high_focus_rows": len(high_focus),
            "aligned_rows": len(aligned),
            "best_selector_score": max((_finite(row.get("selector_score")) for row in rows), default=0.0),
            "best_focus_score": max((_finite(row.get("field_focus_score")) for row in rows), default=0.0),
        }
    return out


def _group_summary(items: list[dict[str, Any]]) -> dict[str, Any]:
    branches = Counter(str(item.get("branch_class")) for item in items)
    if not items:
        group_class = "no_rows"
    elif len(branches) == 1:
        group_class = next(iter(branches))
    else:
        group_class = "mixed_branch_repeatability"
    return {
        "row_count": len(items),
        "branch_class": group_class,
        "branch_counts": dict(sorted(branches.items())),
        "selector_pool_rows": sum(int(item.get("selector_pool_rows") or 0) for item in items),
        "strict_selector_rows": sum(int(item.get("strict_selector_rows") or 0) for item in items),
        "numeric_near_rows": sum(int(item.get("numeric_near_rows") or 0) for item in items),
        "high_focus_rows": sum(int(item.get("high_focus_rows") or 0) for item in items),
        "best_selector_score": max((_finite(item.get("best_selector_score")) for item in items), default=0.0),
        "best_focus_score": max((_finite(item.get("best_focus_score")) for item in items), default=0.0),
    }


def _device_classification(
    prepare_runs: list[dict[str, Any]],
    alignment_rows: list[dict[str, Any]],
    *,
    selector_threshold: float,
    high_focus_threshold: float,
    gpu_inventory: dict[str, dict[str, str]],
) -> dict[str, Any]:
    branches = _per_run_branch(
        alignment_rows,
        selector_threshold=selector_threshold,
        high_focus_threshold=high_focus_threshold,
    )
    run_rows: list[dict[str, Any]] = []
    for run in sorted(prepare_runs, key=lambda item: str(item.get("row_id"))):
        cuda_device = str(run.get("assigned_cuda_device") or run.get("cuda_device"))
        inventory = gpu_inventory.get(cuda_device) or {}
        branch = branches.get(str(run.get("row_id"))) or {
            "row_id": run.get("row_id"),
            "branch_class": "near_selector_branch_absent",
            "catalog_rows": 0,
            "selector_pool_rows": 0,
            "strict_selector_rows": 0,
            "numeric_near_rows": 0,
            "high_focus_rows": 0,
            "aligned_rows": 0,
            "best_selector_score": 0.0,
            "best_focus_score": 0.0,
        }
        row = {
            **branch,
            "row_id": run.get("row_id"),
            "load_id": run.get("load_id"),
            "seed": run.get("seed"),
            "status": run.get("status"),
            "assigned_cuda_device": cuda_device,
            "cuda_visible_devices": run.get("cuda_device"),
            "gpu_model": run.get("gpu_model_from_log") or inventory.get("gpu_model"),
            "gpu_uuid": inventory.get("gpu_uuid"),
            "gpu_bus_id": inventory.get("gpu_bus_id"),
            "device_repeat_index": run.get("device_repeat_index"),
            "init_field_sha256": run.get("init_field_sha256"),
            "packet_id": run.get("packet_id"),
            "runtime_control_seen_in_log": bool(run.get("runtime_control_seen_in_log")),
        }
        run_rows.append(row)

    by_device: dict[str, dict[str, Any]] = {}
    by_model: dict[str, dict[str, Any]] = {}
    for cuda_device in sorted({str(row.get("assigned_cuda_device")) for row in run_rows}):
        items = [row for row in run_rows if str(row.get("assigned_cuda_device")) == cuda_device]
        by_device[cuda_device] = {
            **_group_summary(items),
            "cuda_device": cuda_device,
            "gpu_model": items[0].get("gpu_model") if items else None,
            "gpu_uuid": items[0].get("gpu_uuid") if items else None,
            "gpu_bus_id": items[0].get("gpu_bus_id") if items else None,
            "row_ids": [str(item.get("row_id")) for item in items],
        }
    for gpu_model in sorted({str(row.get("gpu_model")) for row in run_rows}):
        items = [row for row in run_rows if str(row.get("gpu_model")) == gpu_model]
        by_model[gpu_model] = {
            **_group_summary(items),
            "gpu_model": gpu_model,
            "cuda_devices": sorted({str(item.get("assigned_cuda_device")) for item in items}),
            "row_ids": [str(item.get("row_id")) for item in items],
        }

    device_classes = Counter(str(item.get("branch_class")) for item in by_device.values())
    model_classes = Counter(str(item.get("branch_class")) for item in by_model.values())
    per_device_stable = all(str(item.get("branch_class")) != "mixed_branch_repeatability" for item in by_device.values())
    per_model_stable = all(str(item.get("branch_class")) != "mixed_branch_repeatability" for item in by_model.values())
    reproduced_models = [
        model for model, item in by_model.items() if str(item.get("branch_class")) in {"near_selector_branch_reproduced", "aligned_selector_branch_reproduced"}
    ]
    absent_models = [model for model, item in by_model.items() if str(item.get("branch_class")) == "near_selector_branch_absent"]
    if per_model_stable and reproduced_models and absent_models:
        overall = "gpu_model_stratified_fixed_c0_near_surface"
        verdict = "step50ar_gpu_model_stratified_fixed_c0_near_surface_non_promoting"
        next_step = "classify_runtime_stratum_policy_before_geometry_continuation"
    elif per_device_stable and len(device_classes) > 1:
        overall = "physical_device_stratified_fixed_c0_near_surface"
        verdict = "step50ar_physical_device_stratified_fixed_c0_near_surface_non_promoting"
        next_step = "repeat_each_physical_device_or_pin_single_device_before_geometry_continuation"
    elif len(model_classes) == 1 and reproduced_models:
        overall = "fixed_c0_near_surface_reproducible_across_devices"
        verdict = "step50ar_fixed_c0_near_surface_reproducible_across_devices_non_promoting"
        next_step = "resume_geometry_or_coupling_only_with_fixed_device_contract"
    elif len(model_classes) == 1 and absent_models:
        overall = "fixed_c0_near_surface_absent_across_devices"
        verdict = "step50ar_fixed_c0_near_surface_absent_across_devices_non_promoting"
        next_step = "return_to_precondition_design_or_inspect_50ap_artifact_mismatch"
    else:
        overall = "unresolved_runtime_stratum_fixed_c0_near_surface"
        verdict = "step50ar_unresolved_runtime_stratum_fixed_c0_near_surface_non_promoting"
        next_step = "serial_repeat_order_audit_before_geometry_continuation"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "run_rows": run_rows,
        "by_device": by_device,
        "by_model": by_model,
        "branch_class_counts_by_device": dict(sorted(device_classes.items())),
        "branch_class_counts_by_model": dict(sorted(model_classes.items())),
        "per_device_repeatability_stable": per_device_stable,
        "per_model_repeatability_stable": per_model_stable,
        "fixed_packet_id": FIXED_PACKET_ID,
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AR - Device-Stratified Exact-C0 Repeatability Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Fixed C0 hash: `{summary['support_contract']['init_field_sha256_values'][0]}`",
        f"- Fixed packet id: `{post['fixed_packet_id']}`",
        f"- Prepare runs: {summary['prepare_run_pass_count']} / {summary['prepare_run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        "",
        "## Device Strata",
        "",
    ]
    for cuda_device, item in sorted((post.get("by_device") or {}).items()):
        lines.extend(
            [
                f"### CUDA {cuda_device}",
                "",
                f"- GPU: `{item.get('gpu_model')}`",
                f"- Branch class: `{item.get('branch_class')}`",
                f"- Selector-pool rows: {item.get('selector_pool_rows')}",
                f"- Strict-selector rows: {item.get('strict_selector_rows')}",
                f"- Numeric-near rows: {item.get('numeric_near_rows')}",
                "",
            ]
        )
    lines.extend(["## Interpretation", "", summary["interpretation"], "", "## Next", "", summary["next_step_recommendation"], ""])
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    if int(args.repeats_per_device) < 1:
        raise ValueError("--repeats-per-device must be >= 1")

    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(args.contract)
    plan = _load_json(args.plan)
    source_50ap = _load_json(args.source_50ap_summary)
    source_50aq = _load_json(args.source_50aq_summary)
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    source_sidecar = _load_json(args.source_50ap_sidecar)
    sim_script_override = _apply_sim_script_override(args)
    selector_threshold = float((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )
    gpu_inventory = _gpu_inventory()

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        gpu_inventory = manifest.get("gpu_inventory") or gpu_inventory
        prepare_runs = manifest.get("prepare_runs") or []
        prepare_setup = manifest.get("prepare_setup") or {}
        catalog = manifest.get("prepare_catalog") or []
        if prepare_runs and not catalog:
            prepare_manifest = dict(manifest)
            prepare_manifest["runs"] = prepare_runs
            catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
            manifest["prepare_catalog"] = catalog
            manifest["prepare_surface"] = prepare_surface
            manifest["phase_status"] = "prepare_runs_complete"
            _write_json(manifest_path, manifest)
        else:
            prepare_surface = manifest.get("prepare_surface") or {}
    else:
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract, source_sidecar=source_sidecar)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[FIXED_PACKET_ID])
        manifest = {
            "schema_name": "P30Step50ARDeviceStratifiedExactC0RepeatabilityAuditManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": _intro_for(args),
            "source_artifacts": {
                "source_50ap_summary": _rel(args.source_50ap_summary),
                "source_50aq_summary": _rel(args.source_50aq_summary),
                "source_50ap_init": _rel(args.source_50ap_init),
                "source_50ap_sidecar": _rel(args.source_50ap_sidecar),
                "source_50d_summary": _rel(args.source_50d_summary),
                "source_50g_summary": _rel(args.source_50g_summary),
            },
            "gpu_inventory": gpu_inventory,
            "runtime_control": {
                "runtime_control_label": str(args.runtime_control_label),
                "sim_script_override": sim_script_override,
                "torch_tf32_disabled_by_wrapper": str(args.runtime_control_label) == "torch_tf32_off_v1",
            },
            "policies": policies,
            "prepare_setup": prepare_setup,
            "planned_prepare_rows": prepare_rows,
            "prepare_runs": [],
            "prepare_surface": {},
            "prepare_catalog": [],
            "claim_boundary": {
                "same_c0_file_for_all_rows": True,
                "same_seed_for_all_rows": True,
                "same_packet_id_for_all_rows": True,
                "runtime_control_label": str(args.runtime_control_label),
                "no_local_c_polarity_probe": True,
                "no_split_feedback": True,
                "no_post_split_explicit_C_delta": True,
                "coupling_validation_deferred": True,
            },
        }
        _write_json(manifest_path, manifest)
        prepare_runs = _run_device_pinned_rows(prepare_rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        prepare_manifest = dict(manifest)
        prepare_manifest["runs"] = manifest["prepare_runs"]
        catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
        manifest["prepare_catalog"] = catalog
        manifest["prepare_surface"] = prepare_surface
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "prepare_runs_complete"
        _write_json(manifest_path, manifest)

    if args.dry_run:
        print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(prepare_runs)}, indent=2))
        return 0

    field_rows = _field_input_rows(catalog, source_50d["proxy_thresholds"])
    analyzed = _analyze_fields(field_rows, args)
    alignment_rows = _alignment_records(analyzed, high_focus_threshold, args)
    post_aggregate = _post_result(alignment_rows, high_focus_threshold, catalog, selector_threshold)
    device_post = _device_classification(
        prepare_runs,
        alignment_rows,
        selector_threshold=selector_threshold,
        high_focus_threshold=high_focus_threshold,
        gpu_inventory=gpu_inventory,
    )
    reported_step = str(args.reported_step_id).upper()
    if reported_step != "50AR":
        device_post["verdict"] = str(device_post["verdict"]).replace("step50ar_", f"step{reported_step.lower()}_")
    support_contract = _support_contract(prepare_setup, args)
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in prepare_runs for item in row.get("command", []))
    packet_ids = {str(row.get("packet_id")) for row in prepare_runs}
    init_hashes = {str(row.get("init_field_sha256")) for row in prepare_runs}
    require_runtime_control_log = str(args.runtime_control_label) != "default_torch_backend"
    checks = {
        "source_50ap_loaded": source_50ap.get("verdict")
        == "step50ap_exact_c0_replicates_near_alignment_without_strict_class_non_promoting",
        "source_50aq_loaded": source_50aq.get("verdict")
        == "step50aq_exact_c0_device_stratified_repeatability_split_non_promoting",
        "fixed_c0_hashes_match": len(init_hashes) == 1 and support_contract["exact_c0_replicates_passed"],
        "fixed_packet_id_only": packet_ids == {FIXED_PACKET_ID},
        "prepare_runs_passed": prepare_pass == len(prepare_runs) and len(prepare_runs) > 0,
        "one_or_more_rows_per_requested_device": all(
            any(str(row.get("assigned_cuda_device")) == str(cuda) for row in prepare_runs)
            for cuda in args.cuda_devices
        ),
        "field_rows_analyzed": len(alignment_rows) == len(catalog),
        "device_classified": bool(device_post.get("overall_class")),
        "no_split_feedback_enabled": "--appendix-c-split-feedback-enabled" not in command_text,
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "runtime_control_logged": (not require_runtime_control_log)
        or all(bool(row.get("runtime_control_seen_in_log")) for row in prepare_runs),
        "v22_unchanged": _sha256(SIM_V22) == "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1",
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))

    if device_post["overall_class"] == "gpu_model_stratified_fixed_c0_near_surface":
        interpretation = (
            "50AR reproduced the 50AQ boundary under a tighter contract: one C0 file, one seed, and one fixed packet id. "
            "The near selector branch remained stratified by GPU model. This makes runtime/device stratum part of the declared "
            "regime for this surface; Step 50 should not use the lower-anchor near surface as native geometry unless device "
            "stratum is pinned or replaced by a more robust precondition."
        )
    elif device_post["overall_class"] == "fixed_c0_near_surface_reproducible_across_devices":
        interpretation = (
            "50AR removed the 50AQ device split under the fixed-C0/fixed-packet contract. The previous split likely involved "
            "packet/path/order or a less controlled runtime condition rather than GPU model alone. Geometry continuation would "
            "still need the fixed-device contract recorded."
        )
    elif device_post["overall_class"] == "fixed_c0_near_surface_absent_across_devices":
        interpretation = (
            "50AR made the near surface disappear under the fixed-C0/fixed-packet contract. That means the 50AP near branch was "
            "not a stable native precondition and should not be used for coupling or naturalization continuation."
        )
    else:
        interpretation = (
            "50AR did not collapse the repeatability boundary into a clean model-level or device-level class. Runtime stratum "
            "remains unresolved, and the lower-anchor near surface is still blocked as a geometry continuation substrate."
        )

    next_step = {
        "classify_runtime_stratum_policy_before_geometry_continuation": (
            "Define Step 50AS as a CPU-only runtime-stratum policy classifier: decide whether the arc pins a matched GPU stratum, "
            "abandons this fragile surface, or redesigns for cross-device robustness before any further CUDA geometry search."
        ),
        "repeat_each_physical_device_or_pin_single_device_before_geometry_continuation": (
            "Define Step 50AS as a physical-device repeat classifier and only then decide whether to pin one physical device."
        ),
        "resume_geometry_or_coupling_only_with_fixed_device_contract": (
            "Define Step 50AS as a fixed-contract readiness classifier before any coupling run."
        ),
        "return_to_precondition_design_or_inspect_50ap_artifact_mismatch": (
            "Define Step 50AS as a disappearance classifier and return to natural precondition design."
        ),
        "serial_repeat_order_audit_before_geometry_continuation": (
            "Define Step 50AS as an unresolved-runtime classifier, with any serial order audit deferred."
        ),
    }[device_post["next_step"]]

    summary = {
            "schema_name": f"P30Step{reported_step}DeviceStratifiedExactC0RepeatabilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": reported_step,
        "phase_status": "completed_device_stratified_exact_c0_repeatability_audit"
        if check_pass == len(checks)
        else "incomplete_device_stratified_exact_c0_repeatability_audit",
        "promotion_status": "non_promoting_runtime_stratum_boundary_audit",
        "verdict": device_post["verdict"],
        "intro": _intro_for(args),
        "source_artifacts": {
            "source_50ap_summary": _rel(args.source_50ap_summary),
            "source_50aq_summary": _rel(args.source_50aq_summary),
            "source_50ap_init": _rel(args.source_50ap_init),
            "source_50ap_sidecar": _rel(args.source_50ap_sidecar),
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
        },
        "runtime_control": {
            "runtime_control_label": str(args.runtime_control_label),
            "sim_script_override": sim_script_override,
            "torch_tf32_disabled_by_wrapper": require_runtime_control_log,
        },
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
        "support_contract": support_contract,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "prepare_run_pass_count": prepare_pass,
        "prepare_run_total_count": len(prepare_runs),
        "prepare_surface": prepare_surface,
        "aggregate_prepare_classification": post_aggregate,
        "field_role_summary": _field_role_summary(alignment_rows),
        "post_result_classification": device_post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "prepare_first": True,
            "runtime_stratum_boundary_audit": True,
            "coupling_validation_deferred": True,
            "no_explicit_probe_support": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_C_delta": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(classified_path, alignment_rows)
    _write_report(report_path, summary)
    _write_json(
        _repo_path(args.summary_config),
        {
            "schema_name": "P30Step50ARDeviceStratifiedExactC0RepeatabilityAuditConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "classified_rows": _rel(classified_path),
            "verdict": summary["verdict"],
            "post_result_classification": device_post,
            "support_contract": support_contract,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": device_post["overall_class"],
                "prepare_runs": f"{prepare_pass}/{len(prepare_runs)}",
                "by_device": device_post["by_device"],
                "by_model": device_post["by_model"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
