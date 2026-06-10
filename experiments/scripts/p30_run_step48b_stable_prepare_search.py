#!/usr/bin/env python3
"""P30 Step 48B: small search for stable/recurrent seedable prepare support."""

from __future__ import annotations

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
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
    _fmt,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    ORIGINAL_EAST_MASK,
    _analyze_rows,
    _load_step43_source,
    _load_summary,
    _make_loaded_c0,
    _source_exposure_metrics,
)
from p30_run_step47e_gate_competence_interpolation import (  # noqa: E402
    MIN_OVERLAP_MEAN,
    MIN_PEAK_MEAN,
    MIN_SCORE,
    _ellipse_like,
    _mean,
)
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402
from p30_run_step47i_appendix_c_prepare_surface_classification import _parse_row  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step48b-stable-prepare-search-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48b_stable_prepare_search_summary_v1.json"
STEP47I_SUMMARY = (
    ROOT
    / "outputs/p30/step47i-appendix-c-prepare-surface-classification-v1/"
    / "p30_step47i_appendix_c_prepare_surface_classification_summary.json"
)
STEP48A_SUMMARY = (
    ROOT
    / "outputs/p30/step48a-prepare-to-split-ladder-bridge-v1/"
    / "p30_step48a_prepare_to_split_ladder_bridge_summary.json"
)
STEP48A_LADDER = (
    ROOT
    / "outputs/p30/step48a-prepare-to-split-ladder-bridge-v1/"
    / "p30_step48_prepare_to_split_ladder_v13.json"
)


STEP48B_CLASSES = [
    {
        "class_id": "step48b_stable_seedable_prepare_candidate",
        "definition": "Searched support emits seedable prepare in all tested seeds.",
        "promotion_allowed": "prepare_surface_candidate_only",
        "introduced_by": "P30 Step 48B",
    },
    {
        "class_id": "step48b_late_recurrent_seedable_prepare_candidate",
        "definition": "Searched support emits seedable prepare in the late window.",
        "promotion_allowed": "bounded_next_design_anchor_only",
        "introduced_by": "P30 Step 48B",
    },
    {
        "class_id": "step48b_prepare_suppressed_shape_member",
        "definition": "Searched shape remains normal-form/report active but loses seedable prepare.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48B",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 48B stable/recurrent prepare search.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step47i-summary", type=Path, default=STEP47I_SUMMARY)
    parser.add_argument("--step48a-summary", type=Path, default=STEP48A_SUMMARY)
    parser.add_argument("--step48a-ladder", type=Path, default=STEP48A_LADDER)
    parser.add_argument("--artifact-stem", default="p30_step48b_stable_prepare_search")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2704, 2705, 2706])
    parser.add_argument("--only-load-ids", nargs="+", default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=None)
    parser.add_argument("--min-component-area", type=int, default=3)
    parser.add_argument("--top-peak-fraction", type=float, default=0.01)
    parser.add_argument("--top-body-fraction", type=float, default=0.05)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.10)
    parser.add_argument("--min-loaded-score", type=float, default=MIN_SCORE)
    parser.add_argument("--required-seed-pass-count", type=int, default=2)
    parser.add_argument("--early-step-max", type=int, default=100)
    parser.add_argument("--mid-step-max", type=int, default=300)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step48b::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step48b_v1"
    action["namespace"] = "p30_prepare_to_split_ladder"
    action["scope"]["purpose"] = "P30 Step 48B stable/recurrent prepare search action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 48B prepare-surface packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packet_ids

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step48b_v1"
    instrumentation["namespace"] = "p30_prepare_to_split_ladder"
    instrumentation["scope"]["purpose"] = "P30 Step 48B stable/recurrent prepare search instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 48B prepare-surface packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packet_ids
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packet_ids if "northcap30" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step48b_v1"
    split["namespace"] = "p30_prepare_to_split_ladder"
    split["scope"]["purpose"] = "P30 Step 48B stable/recurrent prepare search split wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 48B prepare-surface packet ids without changing Appendix-C semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packet_ids

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step48b_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step48b_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step48b_v1.json",
    }
    paths["action_policy_path"].write_text(json.dumps(action, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    paths["instrumentation_policy_path"].write_text(json.dumps(instrumentation, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    paths["split_policy_path"].write_text(json.dumps(split, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _search_variants(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    specs = [
        ("48B_y3180_northcap30", 0.318, 0.30, "less_cap_than_late_recurrent_anchor"),
        ("48B_y3180_northcap50", 0.318, 0.50, "more_cap_than_late_recurrent_anchor"),
        ("48B_y3170_northcap40", 0.317, 0.40, "slightly_north_base_with_anchor_cap_fraction"),
    ]
    variants: dict[str, dict[str, Any]] = {}
    for load_id, base_y, fraction, role in specs:
        mask, meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=fraction)
        variants[load_id] = {
            "row_role": role,
            "row_family": "48B_stable_recurrent_prepare_search",
            "loaded_mask_key": f"local_null_east_B_48b_{load_id}_mask",
            "mask": mask,
            "shape_strategy": "area_preserving_north_cap_south_trim_prepare_search",
            "shape_meta": meta,
            "description": (
                "Search near the 47G_y3180_northcap40 late-recurrent prepare anchor "
                "for stable/recurrent seedable prepare."
            ),
        }
    return variants


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "stable_prepare_source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _search_variants(base_masks)
    if args.only_load_ids:
        keep = {str(item) for item in args.only_load_ids}
        missing = sorted(keep.difference(variants))
        if missing:
            raise ValueError(f"unknown --only-load-ids: {missing}")
        variants = {load_id: spec for load_id, spec in variants.items() if load_id in keep}
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))

    all_masks = dict(base_masks)
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(
        source_dir / "source_masks.npz",
        **{key: value.astype(np.uint8) for key, value in all_masks.items()},
    )

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step48BStablePrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "fixed_mass",
            "applied_pulse_mass": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "original_east_B_cells": original_area,
            "claim_boundary": "step48b_prepare_surface_search_only_no_executed_split_or_basin_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"48b_{load_id}_seed{int(seed)}",
                    "row_family": spec["row_family"],
                    "row_role": spec["row_role"],
                    "variant_id": "step48_prepare_surface_search",
                    "load_id": load_id,
                    "control_kind": spec["row_role"],
                    "target_site": None,
                    "loaded_mask_key": spec["loaded_mask_key"],
                    "regime_id": contract["base_regime"]["regime_id"],
                    "seed": int(seed),
                    "background": float(contract["base_regime"]["background"]),
                    "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
                    "envelope_mode": "adaptive_slow_design",
                    "envelope_id": contract["base_regime"]["envelope_id"],
                    "init_field": _rel(init_path),
                    "init_field_sha256": init_sha,
                    "init_sidecar": _rel(sidecar_path),
                    "source_masks_npz": _rel(source_dir / "source_masks.npz"),
                    "source_masks_sha256": mask_sha,
                    "pulse_fraction": float(setup43["pulse_fraction"]),
                    "fixed_pulse_mass": fixed_pulse_mass,
                    "mass_policy": "fixed_mass",
                    "contract_id": contract["contract_id"],
                    "packet_id": f"p30_step48b::{load_id}::seed{int(seed)}",
                }
            )

    setup = {
        "schema_name": "P30Step48BStablePrepareSearchSetup",
        "schema_version": "1.0.0",
        "source_step48a_summary": _rel(_repo_path(args.step48a_summary)),
        "source_step47i_summary": _rel(_repo_path(args.step47i_summary)),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "anchor_comparators_from_step47i": [
            "47G_y3180_northcap40",
            "47F_boundary_y3100",
        ],
        "heavy_observation_surface": {
            "normal_form_witness_enabled": True,
            "v_guard_claim_gate_enabled": True,
            "appendix_c_event_enabled": True,
            "appendix_c_action_enabled": True,
            "appendix_c_split_enabled": True,
            "appendix_c_split_mode": "prepare_only_default_no_execute_split",
        },
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _build_command(
    row: dict[str, Any],
    args: argparse.Namespace,
    contract: dict[str, Any],
    plan: dict[str, Any],
    run_dir: Path,
    policies: dict[str, str],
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
            _packet_id(row),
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
            _packet_id(row),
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
    out_root = _repo_path(args.out_root)
    row_dir = out_root / row["row_id"]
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

    steps = int(args.steps or contract["base_regime"]["steps"])
    field_interval = int(args.field_interval or contract["base_regime"]["field_interval"])
    field_downsample = int(args.field_downsample or contract["base_regime"]["field_downsample"])
    env = os.environ.copy()
    env.update(
        {
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step48b"),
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
    policies: dict[str, str],
    manifest: dict[str, Any],
) -> list[dict[str, Any]]:
    assignments = [(row, args.cuda_devices[index % len(args.cuda_devices)]) for index, row in enumerate(rows)]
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


def _window_count(item: dict[str, Any]) -> int:
    return sum(1 for value in (item.get("prepare_window_counts") or {}).values() if int(value) > 0)


def _aggregate_prepare(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        windows = Counter()
        for item in items:
            windows.update(item["prepare_window_counts"])
        out[load_id] = {
            "prepare_step_count": sum(int(item["prepare_step_count"]) for item in items),
            "prepare_seed_count": sum(1 for item in items if int(item["prepare_step_count"]) > 0),
            "event_report_only_count": sum(int(item["event_report_only_count"]) for item in items),
            "executed_split_steps": sum(len(item["executed_split_steps"]) for item in items),
            "prepare_window_counts": dict(sorted(windows.items())),
            "late_prepare_count": int(windows.get("late", 0)),
            "window_count": _window_count({"prepare_window_counts": windows}),
            "normal_form_active_prepare_silent_rows": sum(
                1
                for item in items
                if int(item["prepare_step_count"]) == 0
                and (int(item["fit_ok_count"]) > 0 or int(item["sigma080_candidate_present_count"]) > 0)
            ),
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo_path(args.step48a_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP48B_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48BClassificationLadderV14"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step48b_extension"
    out["classes"] = classes
    return out


def _summary_from_manifest(
    manifest: dict[str, Any],
    manifest_path: Path,
    args: argparse.Namespace,
    contract: dict[str, Any],
) -> dict[str, Any]:
    analyzed = _analyze_rows(manifest["runs"], args, contract)
    source = _source_exposure_metrics(manifest["setup"])
    for variant in manifest["setup"].get("variants", []):
        load_id = str(variant["load_id"])
        if load_id in source:
            source[load_id]["load_id"] = load_id
            source[load_id]["row_role"] = variant.get("row_role")
            source[load_id]["shape_strategy"] = variant.get("shape_strategy")
            source[load_id]["shape_meta"] = variant.get("shape_meta")
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    parsed_rows = [_parse_row(row, args) for row in analyzed]
    prepare_metrics = _aggregate_prepare(parsed_rows)
    step47i = _load_json(_repo_path(args.step47i_summary))
    anchors = {
        load_id: step47i["load_prepare_surface_metrics"].get(load_id)
        for load_id in ["47G_y3180_northcap40", "47F_boundary_y3100"]
    }
    stable = [
        load_id for load_id, item in prepare_metrics.items() if int(item["prepare_seed_count"]) == len(args.seeds)
    ]
    late = [
        load_id for load_id, item in prepare_metrics.items() if int(item["late_prepare_count"]) > 0
    ]
    stable_late = [load_id for load_id in stable if load_id in late]
    suppressed = [
        load_id
        for load_id, item in prepare_metrics.items()
        if int(item["prepare_step_count"]) == 0 and int(item["event_report_only_count"]) > 0
    ]
    anchor_late_count = int((anchors["47G_y3180_northcap40"] or {}).get("prepare_window_counts", {}).get("late") or 0)
    improved_late = [
        load_id for load_id, item in prepare_metrics.items() if int(item["late_prepare_count"]) > anchor_late_count
    ]
    assigned: list[str] = []
    if stable:
        assigned.append("step48b_stable_seedable_prepare_candidate")
    if late:
        assigned.append("step48b_late_recurrent_seedable_prepare_candidate")
    if suppressed:
        assigned.append("step48b_prepare_suppressed_shape_member")
    if improved_late:
        verdict = "step48b_late_recurrent_prepare_improved_candidate_non_promoting"
    elif stable_late:
        verdict = "step48b_late_recurrent_prepare_reproduced_candidate_non_promoting"
    elif stable:
        verdict = "step48b_stable_prepare_without_late_recurrence_non_promoting"
    else:
        verdict = "step48b_prepare_search_no_stable_candidate_non_promoting"

    ranked = sorted(
        prepare_metrics,
        key=lambda load_id: (
            int(prepare_metrics[load_id]["prepare_seed_count"]),
            int(prepare_metrics[load_id]["late_prepare_count"]),
            int(prepare_metrics[load_id]["prepare_step_count"]),
            _mean(row_metrics[load_id], "loaded_overlap_summary"),
        ),
        reverse=True,
    )
    return {
        "schema_name": "P30Step48BStablePrepareSearchSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_stable_prepare_search",
        "verdict": verdict,
        "source_manifest": _rel(manifest_path),
        "basis": {
            "source_step48a_summary": _rel(_repo_path(args.step48a_summary)),
            "source_step47i_summary": _rel(_repo_path(args.step47i_summary)),
            "declared_design_object": "stable_recurrent_seedable_prepare_support",
            "not_designing_for": "gate_loaded_overlap_endpoint_promotion_or_execute_split",
        },
        "method": {
            "mode": "small_shape_search_around_late_recurrent_prepare_anchor",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
            "variant_count": len(row_metrics),
            "row_count": len(analyzed),
        },
        "anchor_comparators_from_step47i": anchors,
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "prepare_surface_metrics": prepare_metrics,
        "property_classification": {
            "verdict": verdict,
            "assigned_classes": assigned,
            "stable_prepare_candidates": stable,
            "late_recurrent_prepare_candidates": late,
            "stable_late_recurrent_prepare_candidates": stable_late,
            "late_recurrence_improved_over_47g_anchor": improved_late,
            "prepare_suppressed_shape_members": suppressed,
            "ranked_loads_by_seed_late_prepare_overlap": ranked,
            "anchor_late_prepare_count": anchor_late_count,
        },
        "rows": analyzed,
        "row_prepare_surface_audit": parsed_rows,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step48b_prepare_surface_search_only": True,
            "no_execute_split_requested": True,
            "no_executed_split_claim": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": "classify_48b_result_before_any_execute_split_branch",
    }


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step48b_classification_ladder_v14.json", _build_ladder(args))
    row_path = out_root / f"{args.artifact_stem}_row_prepare_audit.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_prepare_surface_audit"]) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 48B - Stable/Recurrent Prepare Search",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Classification",
        "",
        "```json",
        json.dumps(summary["property_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Rows",
        "",
        "| load | score | overlap | gate | prepare seeds | prepare | late | windows |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for load_id, prep in summary["prepare_surface_metrics"].items():
        metric = summary["row_expression_metrics"][load_id]
        lines.append(
            f"| {load_id} | {_fmt(metric['score_summary']['mean'])} | "
            f"{_fmt(metric['loaded_overlap_summary']['mean'])} | "
            f"{metric['gate_pass_count']} / {metric['row_count']} | "
            f"{prep['prepare_seed_count']} / {metric['row_count']} | "
            f"{prep['prepare_step_count']} | {prep['late_prepare_count']} | "
            f"{json.dumps(prep['prepare_window_counts'], sort_keys=True)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 48B searches for stable/recurrent seedable prepare only.",
            "It keeps Appendix-C in prepare-only mode and does not request execute_split.",
            "No basin, identity, abundance, learning, or collapse claim is emitted.",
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
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
        return 0
    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    rows, setup = _write_rows(args, contract)
    policies = _write_policy_wrappers(out_root=out_root, packet_ids=[_packet_id(row) for row in rows])
    manifest: dict[str, Any] = {
        "schema_name": "P30Step48BStablePrepareSearchManifest",
        "schema_version": "1.0.0",
        "purpose": "Search near the Step 47G late-recurrent prepare anchor for stable/recurrent seedable prepare supports.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "policies": policies,
        "claim_boundary": {
            "step48b_prepare_surface_search_only": True,
            "appendix_c_prepare_only_no_execute_split": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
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
        summary = _summary_from_manifest(manifest, manifest_path, args, contract)
        _write_summary(out_root, summary, args)
    failed = [row for row in manifest["runs"] if row.get("status") == "fail"]
    return int(failed[0].get("returncode") or 1) if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
