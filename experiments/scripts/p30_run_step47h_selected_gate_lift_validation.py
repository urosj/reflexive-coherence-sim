#!/usr/bin/env python3
"""P30 Step 47H: selected gate-lift validation under heavier observation."""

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
    _gate_competent,
    _loaded_coupled,
    _mean,
)
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step47h-selected-gate-lift-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47h_selected_gate_lift_validation_summary_v1.json"
STEP47G_LADDER = (
    ROOT
    / "outputs/p30/step47g-gate-lift-shape-refinement-v1/"
    / "p30_step47g_classification_ladder_v10.json"
)

STEP47H_CLASSES = [
    {
        "class_id": "heavy_observation_preserved_shape_refined_gate_lift_loaded_coupled_support",
        "definition": (
            "a Step 47G shape-refined candidate preserves loaded coupling and gate competence "
            "under P29-like witness, v-guard, and Appendix-C instrumentation"
        ),
        "promotion_allowed": "bounded_p30_candidate_only",
        "introduced_by": "P30 Step 47H",
    },
    {
        "class_id": "heavy_observation_demoted_lightweight_gate_lift",
        "definition": (
            "a lightweight Step 47G gate/loaded-overlap candidate loses either gate competence "
            "or loaded coupling under heavier observation"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47H",
    },
    {
        "class_id": "appendix_c_silent_heavy_observation_support",
        "definition": (
            "normal-form/Appendix-C surfaces remain diagnostic and do not emit an event, action, "
            "or split-support claim for the selected support"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47H",
    },
    {
        "class_id": "appendix_c_prepare_eligible_heavy_observation_support",
        "definition": (
            "heavy observation emits semantic event report-only, bifurcation seedable-only, "
            "or split execution-eligible prepare surfaces under policy-gated prepare-only semantics"
        ),
        "promotion_allowed": "appendix_c_prepare_surface_only_no_executed_split_or_basin_claim",
        "introduced_by": "P30 Step 47H",
    },
    {
        "class_id": "normal_form_activity_without_appendix_c_promotion",
        "definition": (
            "normal-form sampled candidate activity appears in hook telemetry but remains blocked "
            "from Appendix-C event/action/split promotion"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47H",
    },
    {
        "class_id": "normal_form_activity_with_appendix_c_prepare_eligibility",
        "definition": (
            "normal-form sampled candidate activity coincides with policy-gated Appendix-C prepare "
            "eligibility but still does not execute a split or define a basin object"
        ),
        "promotion_allowed": "diagnostic_prepare_surface_only",
        "introduced_by": "P30 Step 47H",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 47H selected gate-lift validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step47h_selected_gate_lift_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2704, 2705, 2706])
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _safe_counter_key(value: Any) -> str:
    if value is None:
        return "null"
    return str(value)


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step47h::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step47h_v1"
    action["namespace"] = "p30_selected_gate_lift_validation"
    action["scope"]["purpose"] = "P30 Step 47H selected gate-lift validation action wrapper."
    action["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 47H selected support packet ids without changing Appendix-C semantics."
    )
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packet_ids

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step47h_v1"
    instrumentation["namespace"] = "p30_selected_gate_lift_validation"
    instrumentation["scope"]["purpose"] = "P30 Step 47H selected gate-lift validation instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 47H selected support packet ids without changing Appendix-C semantics."
    )
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packet_ids
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packet_ids if "47F_boundary_y3100" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step47h_v1"
    split["namespace"] = "p30_selected_gate_lift_validation"
    split["scope"]["purpose"] = "P30 Step 47H selected gate-lift validation split wrapper."
    split["lineage"]["wrapper_reason"] = (
        "Allow P30 Step 47H selected support packet ids without changing Appendix-C semantics."
    )
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packet_ids

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step47h_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step47h_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step47h_v1.json",
    }
    for key, path in paths.items():
        policy = action if key.startswith("action") else instrumentation if key.startswith("instrumentation") else split
        path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "action_policy_id": action["policy_id"],
        "action_policy_path": _rel(paths["action_policy_path"]),
        "instrumentation_policy_id": instrumentation["policy_id"],
        "instrumentation_policy_path": _rel(paths["instrumentation_policy_path"]),
        "split_policy_id": split["policy_id"],
        "split_policy_path": _rel(paths["split_policy_path"]),
    }


def _selected_variants(base_masks: dict[str, np.ndarray]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    y3180_shape, y3180_meta = _north_cap_morph(shape, base_y=0.318, target_y=0.310, fraction=0.40)
    y3190_shape, y3190_meta = _north_cap_morph(shape, base_y=0.319, target_y=0.310, fraction=0.60)
    return {
        "47G_y3180_northcap40": {
            "row_role": "primary_shape_refined_candidate",
            "source_step": "47G",
            "loaded_mask_key": "local_null_east_B_47h_47G_y3180_northcap40_mask",
            "mask": y3180_shape,
            "shape_strategy": "area_preserving_north_cap_south_trim",
            "shape_meta": y3180_meta,
            "description": "Selected 47G gate/loaded-overlap candidate: y=0.318 north-cap 40%.",
        },
        "47G_y3190_northcap60": {
            "row_role": "primary_shape_refined_candidate",
            "source_step": "47G",
            "loaded_mask_key": "local_null_east_B_47h_47G_y3190_northcap60_mask",
            "mask": y3190_shape,
            "shape_strategy": "area_preserving_north_cap_south_trim",
            "shape_meta": y3190_meta,
            "description": "Selected 47G gate/loaded-overlap candidate: y=0.319 north-cap 60%.",
        },
        "47F_boundary_y3180": {
            "row_role": "loaded_coupled_boundary_comparator",
            "source_step": "47F",
            "loaded_mask_key": "local_null_east_B_47h_47F_boundary_y3180_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.318)),
            "shape_strategy": "same_ellipse_boundary",
            "shape_meta": {"center_x": 0.6450, "center_y": 0.318},
            "description": "47F loaded-coupled partial-gate boundary comparator.",
        },
        "47F_boundary_y3190": {
            "row_role": "loaded_coupled_boundary_comparator",
            "source_step": "47F",
            "loaded_mask_key": "local_null_east_B_47h_47F_boundary_y3190_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.319)),
            "shape_strategy": "same_ellipse_boundary",
            "shape_meta": {"center_x": 0.6450, "center_y": 0.319},
            "description": "47F loaded-coupled partial-gate boundary comparator.",
        },
        "47F_boundary_y3100": {
            "row_role": "gate_positive_low_overlap_comparator",
            "source_step": "47F",
            "loaded_mask_key": "local_null_east_B_47h_47F_boundary_y3100_mask",
            "mask": _ellipse_like(shape, (0.6450, 0.310)),
            "shape_strategy": "same_ellipse_gate_positive_comparator",
            "shape_meta": {"center_x": 0.6450, "center_y": 0.310},
            "description": "47F gate-positive/lower-overlap comparator.",
        },
    }


def _write_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "selected_gate_lift_source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _selected_variants(base_masks)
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
            "schema_name": "P30Step47HSelectedGateLiftInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_family": "47H_selected_gate_lift_validation",
            "row_role": spec["row_role"],
            "source_step": spec["source_step"],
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
            "claim_boundary": "step47h_selected_gate_lift_validation_only_no_identity_or_abundance_claim",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            rows.append(
                {
                    "row_id": f"47h_{load_id}_seed{int(seed)}",
                    "row_family": "47H_selected_gate_lift_validation",
                    "row_role": spec["row_role"],
                    "variant_id": "combined_boundary_candidate",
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
                    "packet_id": f"p30_step47h::{load_id}::seed{int(seed)}",
                }
            )

    setup = {
        "schema_name": "P30Step47HSelectedGateLiftSetup",
        "schema_version": "1.0.0",
        "source_step47g_ladder": _rel(STEP47G_LADDER),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "selected_panel": list(variants),
        "heavy_observation_surface": {
            "normal_form_witness_enabled": True,
            "v_guard_claim_gate_enabled": True,
            "appendix_c_event_enabled": True,
            "appendix_c_action_enabled": True,
            "appendix_c_split_enabled": True,
            "appendix_c_split_mode": "default_prepare_only_unless_runtime_policy_escalates",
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


def _hook_summary(hook_stream: str | None) -> dict[str, Any]:
    if not hook_stream:
        return {"status": "missing_hook_stream"}
    path = ROOT / hook_stream
    if not path.exists():
        return {"status": "missing_hook_stream_file", "hook_stream": hook_stream}

    metadata: dict[str, Any] = {}
    run_summary: dict[str, Any] = {}
    counts: dict[str, Counter[str]] = {
        "appendix_c_event_status": Counter(),
        "appendix_c_event_reason": Counter(),
        "appendix_c_action_status": Counter(),
        "appendix_c_action_reason": Counter(),
        "appendix_c_instrumentation_status": Counter(),
        "appendix_c_instrumentation_reason": Counter(),
        "appendix_c_split_status": Counter(),
        "appendix_c_split_reason": Counter(),
    }
    sampled = 0
    sampled_fit_ok = 0
    sampled_mu_positive = 0
    sampled_candidate_present = 0
    split_execution_eligible = 0
    split_daughter_count_max = 0
    nonempty_prepare_hashes = 0

    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("record_type") == "hook_stream_metadata":
                metadata = {
                    key: record.get(key)
                    for key in [
                        "split_semantics",
                        "normal_form_witness_enabled",
                        "appendix_c_event_enabled",
                        "appendix_c_action_enabled",
                        "appendix_c_instrumentation_enabled",
                        "appendix_c_split_enabled",
                        "appendix_c_split_mode",
                        "v_guard_claim_gate_enabled",
                    ]
                    if key in record
                }
            if record.get("stage") == "post_core_pre_closure":
                if bool(record.get("normal_form_witness_sampled")):
                    sampled += 1
                    if bool(record.get("normal_form_authoritative_fit_ok")):
                        sampled_fit_ok += 1
                    if bool(record.get("normal_form_sigma080_mu_positive")):
                        sampled_mu_positive += 1
                    if bool(record.get("normal_form_sigma080_candidate_present")):
                        sampled_candidate_present += 1
                for key, counter in counts.items():
                    counter[_safe_counter_key(record.get(key))] += 1
                if bool(record.get("appendix_c_split_execution_eligible")):
                    split_execution_eligible += 1
                split_daughter_count_max = max(
                    split_daughter_count_max,
                    int(record.get("appendix_c_split_daughter_count") or 0),
                    int(record.get("appendix_c_split_committed_daughter_count") or 0),
                )
                if str(record.get("appendix_c_split_prepare_hash") or ""):
                    nonempty_prepare_hashes += 1
            if record.get("stage") == "run_summary":
                run_summary = record

    selected_summary_keys = [
        "normal_form_sigma080_candidate_present_fraction",
        "normal_form_sigma080_fit_ok_fraction",
        "normal_form_sigma080_mu_positive_fraction",
        "appendix_c_event_status_counts_json",
        "appendix_c_action_status_counts_json",
        "appendix_c_instrumentation_status_counts_json",
        "appendix_c_split_status_counts_json",
        "appendix_c_split_execution_eligible_fraction",
        "appendix_c_split_candidate_fraction",
        "appendix_c_split_prepare_hash_nonempty_count",
        "appendix_c_split_committed_daughter_count_max",
        "appendix_c_split_cumulative_daughter_count_max",
    ]
    return {
        "status": "emitted",
        "metadata": metadata,
        "sampled_step_count": sampled,
        "sampled_authoritative_fit_ok_count": sampled_fit_ok,
        "sampled_sigma080_candidate_present_count": sampled_candidate_present,
        "sampled_sigma080_mu_positive_count": sampled_mu_positive,
        "appendix_c_counts": {key: dict(counter) for key, counter in counts.items()},
        "split_execution_eligible_count": split_execution_eligible,
        "split_daughter_count_max": split_daughter_count_max,
        "split_prepare_hash_nonempty_count": nonempty_prepare_hashes,
        "run_summary_selected": {
            key: run_summary.get(key)
            for key in selected_summary_keys
            if key in run_summary
        },
    }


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
            "MPLCONFIGDIR": str(Path("/tmp") / "mpl-p30-step47h"),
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
            "appendix_c_hook_summary": _hook_summary(hook_stream),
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


def _aggregate_hook_summaries(rows_by_load: dict[str, list[dict[str, Any]]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for load_id, rows in sorted(rows_by_load.items()):
        counts = Counter()
        event_status = Counter()
        action_status = Counter()
        split_status = Counter()
        sampled = 0
        fit_ok = 0
        candidate_present = 0
        mu_positive = 0
        split_eligible = 0
        split_daughters = 0
        prepare_hashes = 0
        for row in rows:
            hook = row.get("appendix_c_hook_summary") or {}
            counts[str(hook.get("status"))] += 1
            sampled += int(hook.get("sampled_step_count") or 0)
            fit_ok += int(hook.get("sampled_authoritative_fit_ok_count") or 0)
            candidate_present += int(hook.get("sampled_sigma080_candidate_present_count") or 0)
            mu_positive += int(hook.get("sampled_sigma080_mu_positive_count") or 0)
            split_eligible += int(hook.get("split_execution_eligible_count") or 0)
            split_daughters = max(split_daughters, int(hook.get("split_daughter_count_max") or 0))
            prepare_hashes += int(hook.get("split_prepare_hash_nonempty_count") or 0)
            appendix = hook.get("appendix_c_counts") or {}
            event_status.update((appendix.get("appendix_c_event_status") or {}))
            action_status.update((appendix.get("appendix_c_action_status") or {}))
            split_status.update((appendix.get("appendix_c_split_status") or {}))
        out[load_id] = {
            "row_count": len(rows),
            "hook_status_counts": dict(counts),
            "sampled_step_count": sampled,
            "sampled_authoritative_fit_ok_count": fit_ok,
            "sampled_sigma080_candidate_present_count": candidate_present,
            "sampled_sigma080_mu_positive_count": mu_positive,
            "appendix_c_event_status_counts": dict(event_status),
            "appendix_c_action_status_counts": dict(action_status),
            "appendix_c_split_status_counts": dict(split_status),
            "split_execution_eligible_count": split_eligible,
            "split_daughter_count_max": split_daughters,
            "split_prepare_hash_nonempty_count": prepare_hashes,
        }
    return out


def _classify(row_metrics: dict[str, Any], hook_metrics: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    primary_loads = ["47G_y3180_northcap40", "47G_y3190_northcap60"]
    preserved_primary = [
        load_id
        for load_id in primary_loads
        if load_id in row_metrics and _loaded_coupled(row_metrics[load_id], args) and _gate_competent(row_metrics[load_id], args)
    ]
    demoted_primary = [
        load_id
        for load_id in primary_loads
        if load_id in row_metrics and load_id not in preserved_primary
    ]
    loaded_coupled = [load_id for load_id, item in row_metrics.items() if _loaded_coupled(item, args)]
    gate_competent = [load_id for load_id, item in row_metrics.items() if _gate_competent(item, args)]
    appendix_prepare_eligible = [
        load_id
        for load_id, item in hook_metrics.items()
        if int(item.get("split_execution_eligible_count") or 0) > 0
        or int(item.get("split_daughter_count_max") or 0) > 0
        or int(item.get("split_prepare_hash_nonempty_count") or 0) > 0
    ]
    appendix_executed = [
        load_id
        for load_id, item in hook_metrics.items()
        if int((item.get("appendix_c_split_status_counts") or {}).get("split_executed") or 0) > 0
    ]
    normal_form_active = [
        load_id
        for load_id, item in hook_metrics.items()
        if int(item.get("sampled_authoritative_fit_ok_count") or 0) > 0
        or int(item.get("sampled_sigma080_candidate_present_count") or 0) > 0
    ]

    assigned: list[str] = []
    if preserved_primary:
        assigned.append("heavy_observation_preserved_shape_refined_gate_lift_loaded_coupled_support")
    if demoted_primary:
        assigned.append("heavy_observation_demoted_lightweight_gate_lift")
    if appendix_prepare_eligible:
        assigned.append("appendix_c_prepare_eligible_heavy_observation_support")
    if not appendix_prepare_eligible and not appendix_executed:
        assigned.append("appendix_c_silent_heavy_observation_support")
    if normal_form_active and appendix_prepare_eligible:
        assigned.append("normal_form_activity_with_appendix_c_prepare_eligibility")
    if normal_form_active and not appendix_prepare_eligible:
        assigned.append("normal_form_activity_without_appendix_c_promotion")

    if preserved_primary and appendix_prepare_eligible:
        verdict = "step47h_heavy_observation_preserves_selected_gate_lift_and_reveals_appendix_c_prepare_surface_non_promoting"
    elif preserved_primary:
        verdict = "step47h_heavy_observation_preserves_selected_gate_lift_candidate_non_promoting"
    elif appendix_prepare_eligible:
        verdict = "step47h_heavy_observation_splits_gate_loaded_coupling_and_reveals_appendix_c_prepare_surface_non_promoting"
    elif gate_competent and loaded_coupled:
        verdict = "step47h_heavy_observation_splits_gate_and_loaded_coupling_non_promoting"
    else:
        verdict = "step47h_heavy_observation_demotes_lightweight_gate_lift_non_promoting"

    ranked = sorted(
        row_metrics,
        key=lambda load_id: (
            int(row_metrics[load_id]["gate_pass_count"]),
            _mean(row_metrics[load_id], "loaded_overlap_summary"),
            _mean(row_metrics[load_id], "score_summary"),
        ),
        reverse=True,
    )
    return {
        "verdict": verdict,
        "assigned_classes": assigned,
        "preserved_primary_candidates": preserved_primary,
        "demoted_primary_candidates": demoted_primary,
        "loaded_coupled_loads": loaded_coupled,
        "gate_competent_loads": gate_competent,
        "appendix_c_prepare_eligible_loads": appendix_prepare_eligible,
        "appendix_c_executed_loads": appendix_executed,
        "normal_form_active_loads": normal_form_active,
        "ranked_loads_by_gate_overlap_score": ranked,
        "gate": {
            "min_loaded_score": float(args.min_loaded_score),
            "required_seed_pass_count": int(args.required_seed_pass_count),
            "min_peak_mean": MIN_PEAK_MEAN,
            "min_loaded_overlap_mean": MIN_OVERLAP_MEAN,
        },
    }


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
            source[load_id]["source_step"] = variant.get("source_step")
            source[load_id]["shape_strategy"] = variant.get("shape_strategy")
            source[load_id]["shape_meta"] = variant.get("shape_meta")
    rows_by_load: dict[str, list[dict[str, Any]]] = {}
    for row in analyzed:
        rows_by_load.setdefault(str(row.get("load_id")), []).append(row)
    row_metrics = {
        load_id: _load_summary(load_rows, float(args.min_loaded_score))
        for load_id, load_rows in sorted(rows_by_load.items())
    }
    hook_metrics = _aggregate_hook_summaries(rows_by_load)
    classification = _classify(row_metrics, hook_metrics, args)
    return {
        "schema_name": "P30Step47HSelectedGateLiftValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_selected_gate_lift_heavy_observation",
        "verdict": classification["verdict"],
        "source_manifest": _rel(manifest_path),
        "basis": {
            "declared_observed_class": "shape_refined_gate_lift_loaded_coupled_support",
            "source_step47g_verdict": "step47g_shape_refined_gate_lift_loaded_coupled_candidate_non_promoting",
            "method": "observe_what_the_47g_class_becomes_under_heavier_p29_like_instrumentation",
        },
        "method": {
            "mode": "selected_panel_heavy_observation_validation",
            "cuda_dispatched": not bool(args.dry_run),
            "seeds": [int(seed) for seed in args.seeds],
            "variant_count": len(row_metrics),
            "row_count": len(analyzed),
            "instrumentation": manifest.get("setup", {}).get("heavy_observation_surface"),
        },
        "source_exposure_metrics": source,
        "row_expression_metrics": row_metrics,
        "heavy_hook_metrics": hook_metrics,
        "property_classification": classification,
        "rows": analyzed,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "step47h_heavy_observation_validation_only": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "appendix_c_surfaces_are_diagnostic_unless_explicitly_promoted_by_summary": True,
        },
        "next_recommended_step": "decide_whether_to_add_47d_high_score_no_gate_comparator_or_move_to_transition_from_preserved_or_demoted_class",
    }


def _build_ladder_v11() -> dict[str, Any]:
    ladder = _load_json(STEP47G_LADDER)
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47H_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47HClassificationLadderV11"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47h_extension"
    out["classes"] = classes
    out["step47h_extension_rule"] = "classes_capture_heavy_observation_survival_or_demotion_of_step47g_discovered_supports"
    return out


def _write_summary(out_root: Path, summary: dict[str, Any], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    _write_json(out_root / "p30_step47h_classification_ladder_v11.json", _build_ladder_v11())
    lines = [
        "# P30 Step 47H - Selected Gate-Lift Validation",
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
        "| load | role | score mean | peak mean | overlap mean | body mean | gate pass | strong score | sampled NF | Appendix-C prepare eligible |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["row_expression_metrics"].items():
        exposure = summary["source_exposure_metrics"].get(load_id) or {}
        hooks = summary["heavy_hook_metrics"].get(load_id) or {}
        lines.append(
            f"| {load_id} | {exposure.get('row_role', '')} | "
            f"{_fmt(item['score_summary']['mean'])} | {_fmt(item['peak_lineage_summary']['mean'])} | "
            f"{_fmt(item['loaded_overlap_summary']['mean'])} | {_fmt(item['body_lineage_summary']['mean'])} | "
            f"{item['gate_pass_count']} / {item['row_count']} | {item['strong_score_count']} / {item['row_count']} | "
            f"{hooks.get('sampled_step_count', 0)} | {hooks.get('split_execution_eligible_count', 0)} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 47H is a heavy-observation validation of a Step 47G lightweight class.",
            "Appendix-C prepare eligibility is diagnostic here; no split execution or basin object is claimed.",
            "It does not promote identity, abundance, commitment, learning, collapse, or executed Appendix-C claims.",
            "The classification question is what the observed 47G class becomes under heavier instrumentation.",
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
        "schema_name": "P30Step47HSelectedGateLiftValidationManifest",
        "schema_version": "1.0.0",
        "purpose": "Validate five selected Step 47F/47G support objects under P29-like heavy observation.",
        "contract": _rel(_repo_path(args.contract)),
        "contract_id": contract["contract_id"],
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "setup": setup,
        "policies": policies,
        "claim_boundary": {
            "step47h_selected_gate_lift_validation_only": True,
            "normal_form_witness_is_diagnostic": True,
            "appendix_c_surfaces_are_diagnostic_until_summary_promotion": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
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
