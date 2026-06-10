#!/usr/bin/env python3
"""P30 Step 50AX: robust-margin precondition design panel."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import BASE_ACTION_POLICY, BASE_INSTRUMENTATION_POLICY, BASE_SPLIT_POLICY  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json, _write_npz  # noqa: E402
from p30_run_step47_east_b_decontamination_rung import ORIGINAL_EAST_MASK, _load_step43_source  # noqa: E402
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _prepare_surface, _run_prepare_row  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import SIM_V22, SIM_V23, _sha256, _write_jsonl, _write_text  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import (  # noqa: E402
    _alignment_records,
    _field_input_rows,
)


SOURCE_50AL_CONFIG = ROOT / "experiments/configs/p30_step50al_temporal_overlap_subgate_classifier_summary_v1.json"
SOURCE_50AW_CONFIG = ROOT / "experiments/configs/p30_step50aw_backend_control_matrix_classifier_summary_v1.json"
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50G_SUMMARY = (
    ROOT
    / "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1"
    / "p30_step50g_selector_field_alignment_axis_classifier_summary.json"
)

OUT_ROOT = ROOT / "outputs/p30/step50ax-robust-margin-precondition-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ax_robust_margin_precondition_design_summary_v1.json"


INTRO = """\
Step 50AX follows the 50AR-50AW runtime-stratum boundary.

The lower-anchor exact-C0 row is useful, but it is no longer a promotable
native precondition. It is a near-critical runtime-amplification surface: the
same C0, seed, and packet expressed different classes across GPU model strata,
and the obvious backend controls did not collapse that split.

50AX therefore does not try to make that exact row portable. It uses the row as
a diagnostic boundary and moves away from the numerical cliff. The design asks
whether the no-probe support geometry can compose selector strength and field
focus with enough margin to survive declared runtime strata.

The panel is capped and prepare-first. It keeps the lower-anchor source family
but replaces scalar core-dose interpolation with a two-zone core/focus-cap
scaffold: most mass remains distributed across the lower-anchor core, while a
small bounded north-core cap redistributes part of the core mass to test
whether field focus can be lifted without losing selector strength. No local
C/polarity probe, split feedback, or coupling is allowed.
"""


LOAD_SPECS = [
    # load_id, base_y, core_fraction, ring_radius_px, north_cap_percentile,
    # shoulder_dose_scale, core_total_scale, focus_cap_percentile, focus_cap_scale, role, description
    (
        "50AX_reference_core04820_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4820,
        20.0,
        0.0000,
        "robust_margin_reference_lower_anchor",
        "Exact lower-anchor mass geometry retained as runtime-sensitive reference.",
    ),
    (
        "50AX_cap20_core04820_f0004_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4820,
        20.0,
        0.0004,
        "robust_margin_focus_cap_family",
        "Conservative fixed-total core redistribution into a north 20 percent focus cap.",
    ),
    (
        "50AX_cap20_core04820_f0008_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4820,
        20.0,
        0.0008,
        "robust_margin_focus_cap_family",
        "Moderate fixed-total core redistribution into a north 20 percent focus cap.",
    ),
    (
        "50AX_cap20_core04820_f0012_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4820,
        20.0,
        0.0012,
        "robust_margin_focus_cap_family",
        "Strong fixed-total core redistribution into a north 20 percent focus cap.",
    ),
    (
        "50AX_cap20_core04830_f0008_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4830,
        20.0,
        0.0008,
        "robust_margin_focus_cap_family",
        "Small total-core lift plus moderate north-cap redistribution.",
    ),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50AX robust-margin precondition design panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50al-config", type=Path, default=SOURCE_50AL_CONFIG)
    parser.add_argument("--source-50aw-config", type=Path, default=SOURCE_50AW_CONFIG)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step50ax_robust_margin_precondition_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741])
    parser.add_argument("--load-ids", nargs="+", default=[item[0] for item in LOAD_SPECS])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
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
    parser.add_argument("--max-focus-cap-core-per-cell-ratio", type=float, default=0.10)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _dilate_mask(mask: np.ndarray, radius: int) -> np.ndarray:
    source = np.asarray(mask, dtype=bool)
    out = np.zeros_like(source, dtype=bool)
    height, width = source.shape
    for dy in range(-int(radius), int(radius) + 1):
        for dx in range(-int(radius), int(radius) + 1):
            if dx * dx + dy * dy > int(radius) * int(radius):
                continue
            src_y0 = max(0, -dy)
            src_y1 = height - max(0, dy)
            dst_y0 = max(0, dy)
            dst_y1 = height - max(0, -dy)
            src_x0 = max(0, -dx)
            src_x1 = width - max(0, dx)
            dst_x0 = max(0, dx)
            dst_x1 = width - max(0, -dx)
            out[dst_y0:dst_y1, dst_x0:dst_x1] |= source[src_y0:src_y1, src_x0:src_x1]
    return out


def _north_crescent_shoulder(
    core_mask: np.ndarray,
    radius: int,
    north_cap_percentile: float,
) -> tuple[np.ndarray, dict[str, Any]]:
    core = np.asarray(core_mask, dtype=bool)
    dilated = _dilate_mask(core, int(radius))
    ring = np.asarray(dilated & ~core, dtype=bool)
    yy, _ = np.nonzero(core)
    cap_y = float(np.percentile(yy, float(north_cap_percentile))) if yy.size else 0.0
    y_index = np.arange(core.shape[0], dtype=np.float64)[:, None]
    shoulder = np.asarray(ring & (y_index <= cap_y), dtype=bool)
    return shoulder, {
        "ring_radius_px": int(radius),
        "ring_cells": int(np.count_nonzero(ring)),
        "north_cap_y_percentile": float(north_cap_percentile),
        "north_cap_y": cap_y,
        "shoulder_cells": int(np.count_nonzero(shoulder)),
    }


def _focus_cap(core_mask: np.ndarray, cap_percentile: float) -> tuple[np.ndarray, dict[str, Any]]:
    core = np.asarray(core_mask, dtype=bool)
    yy, _ = np.nonzero(core)
    cap_y = float(np.percentile(yy, float(cap_percentile))) if yy.size else 0.0
    y_index = np.arange(core.shape[0], dtype=np.float64)[:, None]
    cap = np.asarray(core & (y_index <= cap_y), dtype=bool)
    return cap, {
        "focus_cap_y_percentile": float(cap_percentile),
        "focus_cap_y": cap_y,
        "focus_cap_cells": int(np.count_nonzero(cap)),
    }


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step50ax::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step50ax_v1"
    action["namespace"] = "p30_robust_margin_precondition_design_prepare"
    action["scope"]["purpose"] = "P30 Step 50AX no-probe robust-margin precondition design wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 50AX packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step50ax_v1"
    instrumentation["namespace"] = "p30_robust_margin_precondition_design_prepare"
    instrumentation["scope"]["purpose"] = "P30 Step 50AX robust-margin prepare instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 50AX packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step50ax_v1"
    split["namespace"] = "p30_robust_margin_precondition_design_prepare"
    split["scope"]["purpose"] = "P30 Step 50AX split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 50AX packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step50ax_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step50ax_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step50ax_v1.json",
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


def _load_variants(base_masks: dict[str, np.ndarray], keep: set[str]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}
    for (
        load_id,
        base_y,
        core_fraction,
        ring_radius,
        north_cap_percentile,
        shoulder_dose_scale,
        core_total_scale,
        focus_cap_percentile,
        focus_cap_scale,
        role,
        description,
    ) in LOAD_SPECS:
        if load_id not in keep:
            continue
        if float(focus_cap_scale) > float(core_total_scale):
            raise ValueError(f"focus cap scale exceeds core total scale for {load_id}")
        core_mask, core_meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=core_fraction)
        shoulder_mask, shoulder_meta = _north_crescent_shoulder(core_mask, int(ring_radius), float(north_cap_percentile))
        focus_cap_mask, focus_cap_meta = _focus_cap(core_mask, float(focus_cap_percentile))
        union_mask = np.asarray(core_mask | shoulder_mask, dtype=bool)
        variants[load_id] = {
            "row_role": role,
            "row_family": "50AX_robust_margin_precondition_design",
            "loaded_mask_key": f"local_null_east_B_50ax_{load_id}_union_mask",
            "core_mask_key": f"local_null_east_B_50ax_{load_id}_core_mask",
            "shoulder_mask_key": f"local_null_east_B_50ax_{load_id}_shoulder_mask",
            "focus_cap_mask_key": f"local_null_east_B_50ax_{load_id}_focus_cap_mask",
            "mask": union_mask,
            "core_mask": np.asarray(core_mask, dtype=bool),
            "shoulder_mask": shoulder_mask,
            "focus_cap_mask": focus_cap_mask,
            "shape_strategy": "robust_margin_two_zone_core_focus_cap_plus_north_crescent_shoulder",
            "shape_meta": {
                "base_y": float(base_y),
                "core": core_meta,
                "core_fraction": float(core_fraction),
                "core_cells": int(np.count_nonzero(core_mask)),
                "shoulder": shoulder_meta,
                "shoulder_cells": int(np.count_nonzero(shoulder_mask)),
                "focus_cap": focus_cap_meta,
                "focus_cap_cells": int(np.count_nonzero(focus_cap_mask)),
                "union_cells": int(np.count_nonzero(union_mask)),
            },
            "core_total_scale": float(core_total_scale),
            "core_base_scale": float(core_total_scale) - float(focus_cap_scale),
            "focus_cap_scale": float(focus_cap_scale),
            "shoulder_dose_scale": float(shoulder_dose_scale),
            "dose_scale": float(core_total_scale) + float(shoulder_dose_scale),
            "description": description,
        }
    return variants


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    source_dir.mkdir(parents=True, exist_ok=True)
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _load_variants(base_masks, {str(item) for item in args.load_ids})
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))
    all_masks = dict(base_masks)
    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=np.uint8)
        all_masks[str(spec["core_mask_key"])] = np.asarray(spec["core_mask"], dtype=np.uint8)
        all_masks[str(spec["shoulder_mask_key"])] = np.asarray(spec["shoulder_mask"], dtype=np.uint8)
        all_masks[str(spec["focus_cap_mask_key"])] = np.asarray(spec["focus_cap_mask"], dtype=np.uint8)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **all_masks)

    for load_id, spec in variants.items():
        core_mask = np.asarray(spec["core_mask"], dtype=bool)
        shoulder_mask = np.asarray(spec["shoulder_mask"], dtype=bool)
        focus_cap_mask = np.asarray(spec["focus_cap_mask"], dtype=bool)
        core_cells = int(np.count_nonzero(core_mask))
        shoulder_cells = int(np.count_nonzero(shoulder_mask))
        focus_cap_cells = int(np.count_nonzero(focus_cap_mask))
        if core_cells <= 0 or shoulder_cells <= 0 or focus_cap_cells <= 0:
            raise ValueError(f"empty core/shoulder/focus-cap mask for {load_id}")

        core_base_mass = fixed_pulse_mass * float(spec["core_base_scale"])
        focus_cap_mass = fixed_pulse_mass * float(spec["focus_cap_scale"])
        shoulder_mass = fixed_pulse_mass * float(spec["shoulder_dose_scale"])
        applied_pulse_mass = core_base_mass + focus_cap_mass + shoulder_mass

        c0 = np.asarray(base_c0, dtype=np.float32).copy()
        c0[core_mask] = c0[core_mask] + np.float32(core_base_mass / float(core_cells))
        if focus_cap_mass > 0.0:
            c0[focus_cap_mask] = c0[focus_cap_mask] + np.float32(focus_cap_mass / float(focus_cap_cells))
        c0[shoulder_mask] = c0[shoulder_mask] + np.float32(shoulder_mass / float(shoulder_cells))

        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        core_per_cell = core_base_mass / float(core_cells)
        focus_cap_per_cell = focus_cap_mass / float(focus_cap_cells)
        shoulder_per_cell = shoulder_mass / float(shoulder_cells)
        sidecar = {
            "schema_name": "P30Step50AXPrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "core_mask_key": spec["core_mask_key"],
            "shoulder_mask_key": spec["shoulder_mask_key"],
            "focus_cap_mask_key": spec["focus_cap_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "core_total_scale": float(spec["core_total_scale"]),
            "core_base_scale": float(spec["core_base_scale"]),
            "focus_cap_scale": float(spec["focus_cap_scale"]),
            "shoulder_dose_scale": float(spec["shoulder_dose_scale"]),
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "robust_margin_two_zone_core_redistributed_fixed_mass",
            "applied_pulse_mass": applied_pulse_mass,
            "core_base_pulse_mass": core_base_mass,
            "focus_cap_pulse_mass": focus_cap_mass,
            "shoulder_pulse_mass": shoulder_mass,
            "fixed_pulse_mass_reference": fixed_pulse_mass,
            "load_cells": int(np.count_nonzero(spec["mask"])),
            "core_cells": core_cells,
            "shoulder_cells": shoulder_cells,
            "focus_cap_cells": focus_cap_cells,
            "original_east_B_cells": original_area,
            "core_base_per_cell_load": core_per_cell,
            "focus_cap_per_cell_load": focus_cap_per_cell,
            "shoulder_per_cell_load": shoulder_per_cell,
            "focus_cap_to_core_per_cell_load_ratio": focus_cap_per_cell / (core_per_cell + 1e-12),
            "shoulder_to_core_per_cell_load_ratio": shoulder_per_cell / (core_per_cell + 1e-12),
            "claim_boundary": "step50ax_prepare_first_no_probe_no_feedback_cross_stratum_margin_design",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            for cuda_device in [str(item) for item in args.cuda_devices]:
                row = {
                    "row_id": f"50ax_prepare_dev{cuda_device}_{load_id}_seed{int(seed)}",
                    "row_family": spec["row_family"],
                    "row_role": spec["row_role"],
                    "variant_id": "step50ax_robust_margin_precondition_design",
                    "load_id": load_id,
                    "control_kind": spec["row_role"],
                    "target_site": None,
                    "loaded_mask_key": spec["loaded_mask_key"],
                    "core_mask_key": spec["core_mask_key"],
                    "shoulder_mask_key": spec["shoulder_mask_key"],
                    "focus_cap_mask_key": spec["focus_cap_mask_key"],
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
                    "fixed_pulse_mass": applied_pulse_mass,
                    "fixed_pulse_mass_reference": fixed_pulse_mass,
                    "core_base_pulse_mass": core_base_mass,
                    "focus_cap_pulse_mass": focus_cap_mass,
                    "shoulder_pulse_mass": shoulder_mass,
                    "core_total_scale": float(spec["core_total_scale"]),
                    "core_base_scale": float(spec["core_base_scale"]),
                    "focus_cap_scale": float(spec["focus_cap_scale"]),
                    "shoulder_dose_scale": float(spec["shoulder_dose_scale"]),
                    "dose_scale": float(spec["dose_scale"]),
                    "mass_policy": "robust_margin_two_zone_core_redistributed_fixed_mass",
                    "assigned_cuda_device": cuda_device,
                    "contract_id": contract["contract_id"],
                }
                row["packet_id"] = _packet_id(row)
                rows.append(row)
    setup = {
        "schema_name": "P30Step50AXRobustMarginPreconditionDesignSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "cuda_devices": [str(item) for item in args.cuda_devices],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "coupling_disallowed": True,
        "first_gate": "cross_stratum_prepare_alignment_before_coupling",
        "robust_margin_design": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _gpu_inventory() -> dict[str, dict[str, str]]:
    cmd = ["nvidia-smi", "--query-gpu=index,name,uuid,pci.bus_id", "--format=csv,noheader"]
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
        inventory[index] = {"cuda_device": index, "gpu_model": name, "gpu_uuid": uuid, "gpu_bus_id": bus_id}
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
    return out if math.isfinite(out) else default


def _branch_for_rows(
    rows: list[dict[str, Any]],
    *,
    selector_threshold: float,
    high_focus_threshold: float,
) -> dict[str, Any]:
    selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    strict = [row for row in rows if bool(row.get("selector_competent"))]
    high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
    aligned = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    numeric_near = [
        row
        for row in rows
        if str(row.get("phase_band")) == "mature_or_late"
        and str(row.get("role")) == "source"
        and _finite(row.get("selector_score")) >= selector_threshold
        and _finite(row.get("field_focus_score")) >= 0.80 * high_focus_threshold
    ]
    best = max(
        rows,
        key=lambda row: min(
            _finite(row.get("selector_score")) / (selector_threshold + 1e-12),
            _finite(row.get("field_focus_score")) / (high_focus_threshold + 1e-12),
        ),
        default=None,
    )
    if aligned:
        branch = "aligned_selector_field_candidate"
    elif numeric_near:
        branch = "numeric_near_selector_focus_overlap"
    elif strict and high_focus:
        branch = "strict_selector_and_high_focus_decoupled_same_run"
    elif strict:
        branch = "strict_selector_only"
    elif high_focus:
        branch = "high_focus_only"
    elif selector_pool:
        branch = "selector_pool_only"
    elif rows:
        branch = "catalog_only"
    else:
        branch = "catalog_empty"
    return {
        "branch_class": branch,
        "catalog_rows": len(rows),
        "selector_pool_rows": len(selector_pool),
        "strict_selector_rows": len(strict),
        "high_focus_rows": len(high_focus),
        "aligned_rows": len(aligned),
        "numeric_near_rows": len(numeric_near),
        "best_selector_score": max((_finite(row.get("selector_score")) for row in rows), default=0.0),
        "best_focus_score": max((_finite(row.get("field_focus_score")) for row in rows), default=0.0),
        "best_overlap_row": {
            "candidate_id": best.get("candidate_id"),
            "load_id": best.get("load_id"),
            "prepare_step": best.get("prepare_step"),
            "selector_score": _finite(best.get("selector_score")),
            "field_focus_score": _finite(best.get("field_focus_score")),
            "selector_fraction": _finite(best.get("selector_score")) / (selector_threshold + 1e-12),
            "focus_fraction": _finite(best.get("field_focus_score")) / (high_focus_threshold + 1e-12),
            "alignment_class": best.get("selector_field_alignment_class"),
        }
        if best
        else None,
    }


def _aggregate_branch(items: list[dict[str, Any]]) -> dict[str, Any]:
    counts = Counter(str(item.get("branch_class")) for item in items)
    return {
        "row_count": len(items),
        "branch_counts": dict(sorted(counts.items())),
        "selector_pool_rows": sum(int(item.get("selector_pool_rows") or 0) for item in items),
        "strict_selector_rows": sum(int(item.get("strict_selector_rows") or 0) for item in items),
        "high_focus_rows": sum(int(item.get("high_focus_rows") or 0) for item in items),
        "aligned_rows": sum(int(item.get("aligned_rows") or 0) for item in items),
        "numeric_near_rows": sum(int(item.get("numeric_near_rows") or 0) for item in items),
        "best_selector_score": max((_finite(item.get("best_selector_score")) for item in items), default=0.0),
        "best_focus_score": max((_finite(item.get("best_focus_score")) for item in items), default=0.0),
    }


def _cross_stratum_classification(
    prepare_runs: list[dict[str, Any]],
    alignment_rows: list[dict[str, Any]],
    *,
    selector_threshold: float,
    high_focus_threshold: float,
    gpu_inventory: dict[str, dict[str, str]],
) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in alignment_rows:
        grouped[str(row.get("source_run_row_id"))].append(row)

    run_rows: list[dict[str, Any]] = []
    for run in sorted(prepare_runs, key=lambda item: str(item.get("row_id"))):
        cuda_device = str(run.get("assigned_cuda_device") or run.get("cuda_device"))
        inventory = gpu_inventory.get(cuda_device) or {}
        branch = _branch_for_rows(
            grouped.get(str(run.get("row_id")), []),
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        )
        run_rows.append(
            {
                **branch,
                "row_id": run.get("row_id"),
                "load_id": run.get("load_id"),
                "seed": run.get("seed"),
                "status": run.get("status"),
                "assigned_cuda_device": cuda_device,
                "gpu_model": run.get("gpu_model_from_log") or inventory.get("gpu_model"),
                "gpu_uuid": inventory.get("gpu_uuid"),
                "gpu_bus_id": inventory.get("gpu_bus_id"),
                "init_field_sha256": run.get("init_field_sha256"),
                "packet_id": run.get("packet_id"),
            }
        )

    by_load: dict[str, dict[str, Any]] = {}
    for load_id in sorted({str(row.get("load_id")) for row in run_rows}):
        load_items = [row for row in run_rows if str(row.get("load_id")) == load_id]
        by_model: dict[str, dict[str, Any]] = {}
        for model in sorted({str(row.get("gpu_model")) for row in load_items}):
            model_items = [row for row in load_items if str(row.get("gpu_model")) == model]
            by_model[model] = {
                **_aggregate_branch(model_items),
                "gpu_model": model,
                "cuda_devices": sorted({str(row.get("assigned_cuda_device")) for row in model_items}),
            }
        model_branch_sets = {
            model: set((item.get("branch_counts") or {}).keys())
            for model, item in by_model.items()
        }
        all_models = len(by_model) >= 2
        aligned_all = all_models and all(
            "aligned_selector_field_candidate" in branches for branches in model_branch_sets.values()
        )
        near_all = all_models and all(
            bool({"aligned_selector_field_candidate", "numeric_near_selector_focus_overlap"} & branches)
            for branches in model_branch_sets.values()
        )
        components_all = all_models and all(
            bool(
                {
                    "aligned_selector_field_candidate",
                    "numeric_near_selector_focus_overlap",
                    "strict_selector_and_high_focus_decoupled_same_run",
                }
                & branches
            )
            for branches in model_branch_sets.values()
        )
        if aligned_all:
            load_class = "cross_stratum_aligned_prepare_candidate"
        elif near_all:
            load_class = "cross_stratum_numeric_near_prepare_candidate"
        elif components_all:
            load_class = "cross_stratum_component_available_but_decoupled"
        elif len({tuple(sorted(branches)) for branches in model_branch_sets.values()}) > 1:
            load_class = "runtime_stratified_load_response"
        else:
            load_class = "cross_stratum_no_margin_candidate"
        by_load[load_id] = {
            **_aggregate_branch(load_items),
            "load_id": load_id,
            "load_class": load_class,
            "by_model": by_model,
        }

    class_counts = Counter(str(item.get("load_class")) for item in by_load.values())
    aligned_loads = [load for load, item in by_load.items() if item.get("load_class") == "cross_stratum_aligned_prepare_candidate"]
    near_loads = [load for load, item in by_load.items() if item.get("load_class") == "cross_stratum_numeric_near_prepare_candidate"]
    component_loads = [load for load, item in by_load.items() if item.get("load_class") == "cross_stratum_component_available_but_decoupled"]
    stratified_loads = [load for load, item in by_load.items() if item.get("load_class") == "runtime_stratified_load_response"]
    if aligned_loads:
        overall = "robust_margin_aligned_prepare_candidate"
        verdict = "step50ax_robust_margin_aligned_prepare_candidate_non_promoting"
        next_step = "audit_source_control_specificity_and_repeat_margin_before_coupling"
    elif near_loads:
        overall = "robust_margin_numeric_near_candidate"
        verdict = "step50ax_cross_stratum_numeric_near_margin_candidate_non_promoting"
        next_step = "classify_missing_subgate_then_repeat_best_load_before_coupling"
    elif component_loads:
        overall = "robust_margin_components_available_but_decoupled"
        verdict = "step50ax_cross_stratum_components_decoupled_non_promoting"
        next_step = "classify_timing_or_subgate_decoupling_inside_cross_stratum_load"
    elif stratified_loads:
        overall = "robust_margin_panel_still_runtime_stratified"
        verdict = "step50ax_panel_still_runtime_stratified_non_promoting"
        next_step = "abandon_focus_cap_or_increase_margin_farther_from_boundary"
    else:
        overall = "robust_margin_panel_no_cross_stratum_candidate"
        verdict = "step50ax_no_cross_stratum_margin_candidate_non_promoting"
        next_step = "classify_which_axis_was_lost_before_more_cuda"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "run_rows": run_rows,
        "by_load": by_load,
        "load_class_counts": dict(sorted(class_counts.items())),
        "cross_stratum_aligned_loads": aligned_loads,
        "cross_stratum_numeric_near_loads": near_loads,
        "cross_stratum_component_loads": component_loads,
        "runtime_stratified_loads": stratified_loads,
    }


def _support_contract(prepare_setup: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    variants = prepare_setup.get("variants") or []
    shoulder_cells = [int(row.get("shoulder_cells") or 0) for row in variants]
    focus_cells = [int(row.get("focus_cap_cells") or 0) for row in variants]
    shoulder_ratios = [float(row.get("shoulder_to_core_per_cell_load_ratio") or 0.0) for row in variants]
    focus_ratios = [float(row.get("focus_cap_to_core_per_cell_load_ratio") or 0.0) for row in variants]
    return {
        "variant_count": len(variants),
        "min_shoulder_cells": min(shoulder_cells) if shoulder_cells else 0,
        "max_shoulder_cells": max(shoulder_cells) if shoulder_cells else 0,
        "min_focus_cap_cells": min(focus_cells) if focus_cells else 0,
        "max_focus_cap_cells": max(focus_cells) if focus_cells else 0,
        "max_shoulder_to_core_per_cell_load_ratio": max(shoulder_ratios) if shoulder_ratios else 0.0,
        "max_focus_cap_to_core_per_cell_load_ratio": max(focus_ratios) if focus_ratios else 0.0,
        "min_required_shoulder_cells": int(args.min_shoulder_cells),
        "max_allowed_shoulder_to_core_per_cell_load_ratio": float(args.max_shoulder_core_per_cell_ratio),
        "max_allowed_focus_cap_to_core_per_cell_load_ratio": float(args.max_focus_cap_core_per_cell_ratio),
        "bounded_support_passed": bool(
            shoulder_cells
            and min(shoulder_cells) >= int(args.min_shoulder_cells)
            and max(shoulder_ratios or [0.0]) <= float(args.max_shoulder_core_per_cell_ratio)
            and max(focus_ratios or [0.0]) <= float(args.max_focus_cap_core_per_cell_ratio)
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AX - Robust-Margin Precondition Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Prepare runs: {summary['prepare_run_pass_count']} / {summary['prepare_run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Load classes: `{post['load_class_counts']}`",
        f"- Cross-stratum aligned loads: `{post['cross_stratum_aligned_loads']}`",
        f"- Cross-stratum numeric-near loads: `{post['cross_stratum_numeric_near_loads']}`",
        f"- Cross-stratum component loads: `{post['cross_stratum_component_loads']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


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
    source_50al = _load_json(args.source_50al_config)
    source_50aw = _load_json(args.source_50aw_config)
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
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
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in prepare_rows])
        manifest = {
            "schema_name": "P30Step50AXRobustMarginPreconditionDesignManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_50al_config": _rel(args.source_50al_config),
                "source_50aw_config": _rel(args.source_50aw_config),
                "source_50d_summary": _rel(args.source_50d_summary),
                "source_50g_summary": _rel(args.source_50g_summary),
            },
            "gpu_inventory": gpu_inventory,
            "policies": policies,
            "prepare_setup": prepare_setup,
            "planned_prepare_rows": prepare_rows,
            "prepare_runs": [],
            "prepare_surface": {},
            "prepare_catalog": [],
            "claim_boundary": {
                "no_local_c_polarity_probe": True,
                "no_split_feedback": True,
                "no_post_split_explicit_C_delta": True,
                "coupling_validation_deferred": True,
                "device_strata_declared": True,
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
    post = _cross_stratum_classification(
        prepare_runs,
        alignment_rows,
        selector_threshold=selector_threshold,
        high_focus_threshold=high_focus_threshold,
        gpu_inventory=gpu_inventory,
    )
    support_contract = _support_contract(prepare_setup, args)
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in prepare_runs for item in row.get("command", []))
    checks = {
        "source_50al_loaded": source_50al.get("verdict")
        == "step50al_near_overlap_blocked_by_amplitude_lobe_balance_non_promoting",
        "source_50aw_loaded": source_50aw.get("verdict")
        == "step50aw_backend_controls_do_not_resolve_gpu_model_stratum_non_promoting",
        "bounded_support_contract": support_contract["bounded_support_passed"],
        "prepare_runs_passed": prepare_pass == len(prepare_runs) and len(prepare_runs) > 0,
        "one_or_more_rows_per_requested_device": all(
            any(str(row.get("assigned_cuda_device")) == str(cuda) for row in prepare_runs)
            for cuda in args.cuda_devices
        ),
        "field_rows_analyzed": len(alignment_rows) == len(catalog),
        "cross_stratum_classified": bool(post.get("overall_class")),
        "no_split_feedback_enabled": "--appendix-c-split-feedback-enabled" not in command_text,
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "v22_unchanged": _sha256(SIM_V22) == "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1",
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))

    if post["overall_class"] == "robust_margin_aligned_prepare_candidate":
        interpretation = (
            "50AX found at least one no-probe load whose selector-field aligned prepare class survived both GPU model strata. "
            "This is still prepare-first and non-promoting, but it is a better result path than the lower-anchor near row because "
            "the class is no longer pinned to one hardware stratum."
        )
    elif post["overall_class"] == "robust_margin_numeric_near_candidate":
        interpretation = (
            "50AX moved the surface away from the single-device cliff: at least one load produced numeric near selector/focus overlap "
            "across GPU model strata. The strict aligned class is still missing, so the next object is the remaining subgate rather than "
            "coupling."
        )
    elif post["overall_class"] == "robust_margin_components_available_but_decoupled":
        interpretation = (
            "50AX produced cross-stratum component availability but did not compose selector and focus in the same observed row. "
            "That is a safer boundary than the HW-sensitive lower anchor, but still not a native precondition."
        )
    elif post["overall_class"] == "robust_margin_panel_still_runtime_stratified":
        interpretation = (
            "50AX did not escape runtime-stratum sensitivity. The focus-cap scaffold still produced load responses whose class depends "
            "on GPU model, so the design remains too close to a numerical cliff."
        )
    else:
        interpretation = (
            "50AX preserved the no-probe and cross-stratum contract but did not produce a cross-stratum margin candidate. The useful result "
            "is classificatory: the two-zone focus cap did not naturally replace the missing support function."
        )

    next_map = {
        "audit_source_control_specificity_and_repeat_margin_before_coupling": (
            "Define 50AY as a source/control specificity and repeat-margin audit for the aligned load; keep coupling deferred."
        ),
        "classify_missing_subgate_then_repeat_best_load_before_coupling": (
            "Define 50AY as a subgate classifier for the cross-stratum numeric-near load, then repeat only the best load if it has a clear missing gate."
        ),
        "classify_timing_or_subgate_decoupling_inside_cross_stratum_load": (
            "Define 50AY as a classifier over the cross-stratum component load to decide whether timing, selector strength, or focus decay is the blocker."
        ),
        "abandon_focus_cap_or_increase_margin_farther_from_boundary": (
            "Define 50AY as a design-boundary classifier before any further focus-cap CUDA; do not tune blindly."
        ),
        "classify_which_axis_was_lost_before_more_cuda": (
            "Define 50AY as a lost-axis classifier comparing selector, focus, and catalog loss across the five load classes."
        ),
    }
    next_step = next_map[post["next_step"]]

    summary = {
        "schema_name": "P30Step50AXRobustMarginPreconditionDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50AX",
        "phase_status": "completed_robust_margin_precondition_design"
        if check_pass == len(checks)
        else "incomplete_robust_margin_precondition_design",
        "promotion_status": "non_promoting_prepare_first_cross_stratum_design",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50al_config": _rel(args.source_50al_config),
            "source_50aw_config": _rel(args.source_50aw_config),
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
        },
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
        "support_contract": support_contract,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "prepare_run_pass_count": prepare_pass,
        "prepare_run_total_count": len(prepare_runs),
        "prepare_surface": prepare_surface,
        "field_role_summary": _field_role_summary(alignment_rows),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "prepare_first": True,
            "cross_stratum_design": True,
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
            "schema_name": "P30Step50AXRobustMarginPreconditionDesignConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "classified_rows": _rel(classified_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "support_contract": support_contract,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "prepare_runs": f"{prepare_pass}/{len(prepare_runs)}",
                "load_class_counts": post["load_class_counts"],
                "cross_stratum_aligned_loads": post["cross_stratum_aligned_loads"],
                "cross_stratum_numeric_near_loads": post["cross_stratum_numeric_near_loads"],
                "cross_stratum_component_loads": post["cross_stratum_component_loads"],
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
