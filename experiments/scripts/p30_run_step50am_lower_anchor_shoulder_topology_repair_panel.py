#!/usr/bin/env python3
"""P30 Step 50AM: lower-anchor shoulder-topology repair prepare panel."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil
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
from p30_run_step49r_reproduction_selector_availability_expansion import _prepare_surface, _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import SIM_V22, SIM_V23, _sha256, _write_jsonl, _write_text  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import (  # noqa: E402
    _alignment_records,
    _field_input_rows,
)


SOURCE_50AI_SUMMARY = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_summary.json"
)
SOURCE_50AJ_SUMMARY = (
    ROOT
    / "outputs/p30/step50aj-selector-focus-decoupling-classifier-v1"
    / "p30_step50aj_selector_focus_decoupling_classifier_summary.json"
)
SOURCE_50AL_SUMMARY = (
    ROOT
    / "outputs/p30/step50al-temporal-overlap-subgate-classifier-v1"
    / "p30_step50al_temporal_overlap_subgate_classifier_summary.json"
)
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

OUT_ROOT = ROOT / "outputs/p30/step50am-lower-anchor-shoulder-topology-repair-panel-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50am_lower_anchor_shoulder_topology_repair_summary_v1.json"


INTRO = """\
Step 50AM follows the 50AL temporal-overlap subgate classifier.

50AK showed that core-dose interpolation does not compose the two native
components. The lower anchor carries selector strength and neck proximity, with
field focus close to threshold. The upper anchor carries strong mature field
focus with weak selector strength. 50AL then classified the best lower-anchor
near row: it passes selector strength and neck proximity, but fails bounded
amplitude, lobe separation, and signed balance while field focus remains at
about 86 percent of threshold.

50AM therefore does not keep interpolating core dose. It holds the lower-anchor
core dose fixed and perturbs only the shoulder topology: ring width and north
cap extent. The purpose is to ask whether a more distributed or differently
balanced endogenous shoulder can repair amplitude/lobe/balance without losing
the near row's field focus. No local C/polarity probe, split feedback, or
post-split C delta is allowed. Coupling remains deferred until a strict native
selector-field aligned prepare row appears.
"""


LOAD_SPECS = [
    # load_id, base_y, core_fraction, ring_radius_px, north_cap_percentile, shoulder_dose_scale, core_dose_scale, role, description
    (
        "50AM_core04820_ring5_cap30_s00475",
        0.318405,
        0.505,
        5,
        30.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Compact shoulder control around the lower-anchor near row.",
    ),
    (
        "50AM_core04820_ring6_cap30_s00475",
        0.318405,
        0.505,
        6,
        30.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Exact 50AK lower-anchor near-row topology.",
    ),
    (
        "50AM_core04820_ring7_cap30_s00475",
        0.318405,
        0.505,
        7,
        30.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Broader shoulder repair at the same north cap.",
    ),
    (
        "50AM_core04820_ring8_cap30_s00475",
        0.318405,
        0.505,
        8,
        30.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Broadest shoulder repair at the same north cap.",
    ),
    (
        "50AM_core04820_ring6_cap25_s00475",
        0.318405,
        0.505,
        6,
        25.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Narrower north cap balance repair at ring6.",
    ),
    (
        "50AM_core04820_ring6_cap35_s00475",
        0.318405,
        0.505,
        6,
        35.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Wider north cap balance repair at ring6.",
    ),
    (
        "50AM_core04820_ring7_cap25_s00475",
        0.318405,
        0.505,
        7,
        25.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Broader shoulder with narrower north cap.",
    ),
    (
        "50AM_core04820_ring7_cap35_s00475",
        0.318405,
        0.505,
        7,
        35.0,
        0.0475,
        0.4820,
        "lower_anchor_shoulder_topology_repair_family",
        "Broader shoulder with wider north cap.",
    ),
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50AM lower-anchor shoulder-topology repair prepare panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50ai-summary", type=Path, default=SOURCE_50AI_SUMMARY)
    parser.add_argument("--source-50aj-summary", type=Path, default=SOURCE_50AJ_SUMMARY)
    parser.add_argument("--source-50al-summary", type=Path, default=SOURCE_50AL_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step50am_lower_anchor_shoulder_topology_repair")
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step50am::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step50am_v1"
    action["namespace"] = "p30_lower_anchor_shoulder_topology_repair_prepare"
    action["scope"]["purpose"] = "P30 Step 50AM no-probe lower-anchor shoulder-topology repair wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 50AM packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step50am_v1"
    instrumentation["namespace"] = "p30_lower_anchor_shoulder_topology_repair_prepare"
    instrumentation["scope"]["purpose"] = "P30 Step 50AM lower-anchor shoulder-topology repair instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 50AM packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "core050" in packet
    ]
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step50am_v1"
    split["namespace"] = "p30_lower_anchor_shoulder_topology_repair_prepare"
    split["scope"]["purpose"] = "P30 Step 50AM split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 50AM packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step50am_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step50am_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step50am_v1.json",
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
        core_dose_scale,
        role,
        description,
    ) in LOAD_SPECS:
        if load_id not in keep:
            continue
        core_mask, core_meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=core_fraction)
        shoulder_mask, shoulder_meta = _north_crescent_shoulder(
            core_mask,
            int(ring_radius),
            float(north_cap_percentile),
        )
        union_mask = np.asarray(core_mask | shoulder_mask, dtype=bool)
        variants[load_id] = {
            "row_role": role,
            "row_family": "50AM_lower_anchor_shoulder_topology_repair_prepare",
            "loaded_mask_key": f"local_null_east_B_50am_{load_id}_union_mask",
            "core_mask_key": f"local_null_east_B_50am_{load_id}_core_mask",
            "shoulder_mask_key": f"local_null_east_B_50am_{load_id}_shoulder_mask",
            "mask": union_mask,
            "core_mask": np.asarray(core_mask, dtype=bool),
            "shoulder_mask": shoulder_mask,
            "shape_strategy": "lower_anchor_shoulder_topology_repair_core_plus_north_crescent_shoulder",
            "shape_meta": {
                "base_y": float(base_y),
                "core": core_meta,
                "core_fraction": float(core_fraction),
                "core_cells": int(np.count_nonzero(core_mask)),
                "shoulder": shoulder_meta,
                "shoulder_cells": int(np.count_nonzero(shoulder_mask)),
                "union_cells": int(np.count_nonzero(union_mask)),
            },
            "core_dose_scale": float(core_dose_scale),
            "shoulder_dose_scale": float(shoulder_dose_scale),
            "dose_scale": float(core_dose_scale) + float(shoulder_dose_scale),
            "description": description,
        }
    return variants


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    base_c0, base_masks, setup43 = _load_step43_source()
    variants = _load_variants(base_masks, {str(item) for item in args.load_ids})
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))
    all_masks = dict(base_masks)
    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
        all_masks[str(spec["core_mask_key"])] = np.asarray(spec["core_mask"], dtype=bool)
        all_masks[str(spec["shoulder_mask_key"])] = np.asarray(spec["shoulder_mask"], dtype=bool)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in all_masks.items()})
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        core_mask = np.asarray(spec["core_mask"], dtype=bool)
        shoulder_mask = np.asarray(spec["shoulder_mask"], dtype=bool)
        core_pulse_mass = fixed_pulse_mass * float(spec["core_dose_scale"])
        shoulder_pulse_mass = fixed_pulse_mass * float(spec["shoulder_dose_scale"])
        applied_pulse_mass = core_pulse_mass + shoulder_pulse_mass
        c0 = np.asarray(base_c0, dtype=np.float32).copy()
        core_cells = int(np.count_nonzero(core_mask))
        shoulder_cells = int(np.count_nonzero(shoulder_mask))
        if core_cells <= 0 or shoulder_cells <= 0:
            raise ValueError(f"empty core/shoulder mask for {load_id}")
        c0[core_mask] = c0[core_mask] + np.float32(core_pulse_mass / float(core_cells))
        c0[shoulder_mask] = c0[shoulder_mask] + np.float32(shoulder_pulse_mass / float(shoulder_cells))
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        core_per_cell = core_pulse_mass / float(core_cells)
        shoulder_per_cell = shoulder_pulse_mass / float(shoulder_cells)
        sidecar = {
            "schema_name": "P30Step50AMPrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
            "row_role": spec["row_role"],
            "row_family": spec["row_family"],
            "loaded_mask_key": spec["loaded_mask_key"],
            "core_mask_key": spec["core_mask_key"],
            "shoulder_mask_key": spec["shoulder_mask_key"],
            "shape_strategy": spec["shape_strategy"],
            "shape_meta": spec["shape_meta"],
            "core_dose_scale": float(spec["core_dose_scale"]),
            "shoulder_dose_scale": float(spec["shoulder_dose_scale"]),
            "description": spec["description"],
            "init_field_npz": _rel(init_path),
            "init_field_sha256": init_sha,
            "source_masks_npz": _rel(source_dir / "source_masks.npz"),
            "source_masks_sha256": mask_sha,
            "mass_policy": "lower_anchor_shoulder_topology_repair_two_component_scaled_fixed_mass",
            "applied_pulse_mass": applied_pulse_mass,
            "core_pulse_mass": core_pulse_mass,
            "shoulder_pulse_mass": shoulder_pulse_mass,
            "fixed_pulse_mass_reference": fixed_pulse_mass,
            "load_cells": int(mask.sum()),
            "core_cells": core_cells,
            "shoulder_cells": shoulder_cells,
            "original_east_B_cells": original_area,
            "core_per_cell_load": core_per_cell,
            "shoulder_per_cell_load": shoulder_per_cell,
            "shoulder_to_core_per_cell_load_ratio": shoulder_per_cell / (core_per_cell + 1e-12),
            "claim_boundary": "step50am_prepare_first_no_probe_no_feedback",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"50am_prepare_{load_id}_seed{int(seed)}",
                "row_family": spec["row_family"],
                "row_role": spec["row_role"],
                "variant_id": "step50am_lower_anchor_shoulder_topology_repair_prepare",
                "load_id": load_id,
                "control_kind": spec["row_role"],
                "target_site": None,
                "loaded_mask_key": spec["loaded_mask_key"],
                "core_mask_key": spec["core_mask_key"],
                "shoulder_mask_key": spec["shoulder_mask_key"],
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
                "core_pulse_mass": core_pulse_mass,
                "shoulder_pulse_mass": shoulder_pulse_mass,
                "core_dose_scale": float(spec["core_dose_scale"]),
                "shoulder_dose_scale": float(spec["shoulder_dose_scale"]),
                "dose_scale": float(spec["dose_scale"]),
                "mass_policy": "lower_anchor_shoulder_topology_repair_two_component_scaled_fixed_mass",
                "contract_id": contract["contract_id"],
            }
            row["packet_id"] = _packet_id(row)
            rows.append(row)
    setup = {
        "schema_name": "P30Step50AMLowerAnchorShoulderTopologyRepairPrepareSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "original_east_B_cells": original_area,
        "seeds": [int(seed) for seed in args.seeds],
        "variant_count": len(variants),
        "row_count": len(rows),
        "variants": setup_variants,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "first_gate": "pre_event_selector_field_alignment_before_coupling",
        "lower_anchor_shoulder_topology_repair": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _candidate_digest(
    row: dict[str, Any] | None,
    *,
    selector_threshold: float,
    high_focus_threshold: float,
) -> dict[str, Any] | None:
    if row is None:
        return None
    selector = _finite(row.get("selector_score"))
    focus = _finite(row.get("field_focus_score"))
    return {
        "candidate_id": row.get("candidate_id"),
        "role": row.get("role"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "phase_band": row.get("phase_band"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "selector_score": selector,
        "field_focus_score": focus,
        "selector_fraction": selector / (selector_threshold + 1e-12),
        "focus_fraction": focus / (high_focus_threshold + 1e-12),
        "high_field_focus": bool(row.get("high_field_focus")),
        "selector_competent": bool(row.get("selector_competent")),
        "alignment_class": row.get("selector_field_alignment_class"),
    }


def _post_result(
    alignment_rows: list[dict[str, Any]],
    high_focus_threshold: float,
    catalog: list[dict[str, Any]],
    selector_threshold: float,
) -> dict[str, Any]:
    selector_pool = [row for row in alignment_rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    joint = [row for row in alignment_rows if bool(row.get("selector_competent"))]
    high_focus = [row for row in alignment_rows if bool(row.get("high_field_focus"))]
    aligned = [row for row in alignment_rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    numeric_near_alignment = [
        row
        for row in alignment_rows
        if str(row.get("phase_band")) == "mature_or_late"
        and str(row.get("role")) == "source"
        and _finite(row.get("selector_score")) >= float(selector_threshold)
        and _finite(row.get("field_focus_score")) >= 0.80 * float(high_focus_threshold)
    ]
    weak_selector_high_focus = [
        row
        for row in high_focus
        if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool" and not bool(row.get("selector_competent"))
    ]
    best_overlap = max(
        alignment_rows,
        key=lambda row: min(
            _finite(row.get("selector_score")) / (float(selector_threshold) + 1e-12),
            _finite(row.get("field_focus_score")) / (float(high_focus_threshold) + 1e-12),
        ),
        default=None,
    )
    best_numeric_near = max(
        numeric_near_alignment,
        key=lambda row: min(
            _finite(row.get("selector_score")) / (float(selector_threshold) + 1e-12),
            _finite(row.get("field_focus_score")) / (float(high_focus_threshold) + 1e-12),
        ),
        default=None,
    )
    best_strict_by_focus = max(joint, key=lambda row: _finite(row.get("field_focus_score")), default=None)
    best_focus_by_selector = max(high_focus, key=lambda row: _finite(row.get("selector_score")), default=None)
    if aligned:
        verdict = "step50am_lower_anchor_shoulder_repair_alignment_candidate_non_promoting"
        overall = "lower_anchor_shoulder_repair_native_alignment_candidate"
        first_gate = "G1_prepare_alignment_passed_candidate"
        next_action = "audit_source_control_specificity_before_coupling"
    elif numeric_near_alignment:
        verdict = "step50am_lower_anchor_shoulder_repair_near_alignment_without_strict_class_non_promoting"
        overall = "lower_anchor_shoulder_repair_near_alignment_without_strict_class"
        first_gate = "G1_prepare_alignment_failed_near_numeric_overlap"
        next_action = "classify_strict_selector_subgate_or_adjust_timing_without_coupling"
    elif joint and high_focus:
        verdict = "step50am_lower_anchor_shoulder_repair_components_decoupled_non_promoting"
        overall = "lower_anchor_shoulder_repair_components_native_but_decoupled"
        first_gate = "G1_prepare_alignment_failed_decoupled_components"
        next_action = "classify_local_tradeoff_before_more_cuda"
    elif joint:
        verdict = "step50am_lower_anchor_shoulder_repair_selector_without_focus_non_promoting"
        overall = "lower_anchor_shoulder_repair_selector_without_focus"
        first_gate = "G1_prepare_alignment_failed_no_high_field_focus"
        next_action = "restore_field_focus_without_losing_selector_strength"
    elif high_focus:
        verdict = "step50am_lower_anchor_shoulder_repair_focus_without_selector_non_promoting"
        overall = "lower_anchor_shoulder_repair_focus_without_selector"
        first_gate = "G1_prepare_alignment_failed_no_joint_selector"
        next_action = "lift_selector_strength_inside_broad_scaffold_family"
    elif selector_pool:
        verdict = "step50am_lower_anchor_shoulder_repair_selector_pool_only_non_promoting"
        overall = "lower_anchor_shoulder_repair_selector_pool_only"
        first_gate = "G1_prepare_alignment_failed_selector_pool_only"
        next_action = "rebalance_selector_and_focus_axes"
    elif catalog:
        verdict = "step50am_lower_anchor_shoulder_repair_catalog_without_components_non_promoting"
        overall = "lower_anchor_shoulder_repair_catalog_without_components"
        first_gate = "G1_prepare_alignment_failed_catalog_without_components"
        next_action = "classify_catalog_surface_before_redesign"
    else:
        verdict = "step50am_lower_anchor_shoulder_repair_catalog_empty_non_promoting"
        overall = "lower_anchor_shoulder_repair_catalog_empty"
        first_gate = "G1_prepare_alignment_failed_empty_catalog"
        next_action = "reduce_scaffold_intrusion_or_change_timing_axis"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "first_gate_status": first_gate,
        "next_action": next_action,
        "high_focus_threshold": high_focus_threshold,
        "selector_score_threshold": selector_threshold,
        "prepare_catalog_rows": len(catalog),
        "selector_pool_rows": len(selector_pool),
        "joint_selector_rows": len(joint),
        "high_field_focus_rows": len(high_focus),
        "aligned_candidate_rows": len(aligned),
        "numeric_near_alignment_rows": len(numeric_near_alignment),
        "weak_selector_high_focus_rows": len(weak_selector_high_focus),
        "source_high_field_focus_rows": sum(1 for row in high_focus if row.get("role") == "source"),
        "control_high_field_focus_rows": sum(1 for row in high_focus if row.get("role") == "control"),
        "selector_pool_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in selector_pool).items())),
        "joint_selector_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in joint).items())),
        "high_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in high_focus).items())),
        "best_overlap_row": _candidate_digest(
            best_overlap,
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        ),
        "best_numeric_near_alignment_row": _candidate_digest(
            best_numeric_near,
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        ),
        "best_strict_selector_row_by_focus": _candidate_digest(
            best_strict_by_focus,
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        ),
        "best_high_focus_row_by_selector": _candidate_digest(
            best_focus_by_selector,
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        ),
        "aligned_candidates": [
            {
                "candidate_id": row.get("candidate_id"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "field_focus_score": row.get("field_focus_score"),
                "selector_score": row.get("selector_score"),
            }
            for row in aligned
        ],
        "weak_selector_high_focus_candidates": [
            {
                "candidate_id": row.get("candidate_id"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "field_focus_score": row.get("field_focus_score"),
                "selector_score": row.get("selector_score"),
                "selector_class": row.get("selector_class"),
            }
            for row in weak_selector_high_focus
        ],
        "top_field_focus_rows": [
            {
                "role": row.get("role"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "field_focus_score": row.get("field_focus_score"),
                "selector_score": row.get("selector_score"),
                "prepare_pool_role": row.get("prepare_pool_role"),
                "alignment_class": row.get("selector_field_alignment_class"),
            }
            for row in sorted(alignment_rows, key=lambda item: float(item.get("field_focus_score") or 0.0), reverse=True)[:12]
        ],
    }


def _support_contract(prepare_setup: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    variants = prepare_setup.get("variants") or []
    shoulder_cells = [int(row.get("shoulder_cells") or 0) for row in variants]
    ratios = [float(row.get("shoulder_to_core_per_cell_load_ratio") or 0.0) for row in variants]
    return {
        "variant_count": len(variants),
        "min_shoulder_cells": min(shoulder_cells) if shoulder_cells else 0,
        "max_shoulder_cells": max(shoulder_cells) if shoulder_cells else 0,
        "max_shoulder_to_core_per_cell_load_ratio": max(ratios) if ratios else 0.0,
        "min_required_shoulder_cells": int(args.min_shoulder_cells),
        "max_allowed_shoulder_to_core_per_cell_load_ratio": float(args.max_shoulder_core_per_cell_ratio),
        "ring6_s004_bridge_passed": bool(
            shoulder_cells
            and min(shoulder_cells) >= int(args.min_shoulder_cells)
            and max(ratios) <= float(args.max_shoulder_core_per_cell_ratio)
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    support = summary["support_contract"]
    best = post.get("best_overlap_row") or {}
    lines = [
        "# P30 Step 50AM - Lower-Anchor Shoulder-Topology Repair Prepare Panel",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- First gate: `{post['first_gate_status']}`",
        f"- Prepare catalog rows: {post['prepare_catalog_rows']}",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Joint-selector rows: {post['joint_selector_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Aligned candidate rows: {post['aligned_candidate_rows']}",
        f"- Numeric near-alignment rows: {post['numeric_near_alignment_rows']}",
        f"- Shoulder cells: {support['min_shoulder_cells']} to {support['max_shoulder_cells']}",
        f"- Max shoulder/core per-cell load ratio: {support['max_shoulder_to_core_per_cell_load_ratio']:.3f}",
        f"- Best overlap row: `{best.get('candidate_id')}`",
        f"- Best overlap selector fraction: {float(best.get('selector_fraction') or 0.0):.3f}",
        f"- Best overlap focus fraction: {float(best.get('focus_fraction') or 0.0):.3f}",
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
    source_50ai = _load_json(args.source_50ai_summary)
    source_50aj = _load_json(args.source_50aj_summary)
    source_50al = _load_json(args.source_50al_summary)
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    selector_threshold = float((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        prepare_runs = manifest.get("prepare_runs") or []
        catalog = manifest.get("prepare_catalog") or []
        prepare_surface = manifest.get("prepare_surface") or {}
        prepare_setup = manifest.get("prepare_setup") or {}
        if prepare_runs and not catalog:
            prepare_manifest = dict(manifest)
            prepare_manifest["runs"] = prepare_runs
            catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
            manifest["prepare_catalog"] = catalog
            manifest["prepare_surface"] = prepare_surface
            manifest["phase_status"] = "prepare_runs_complete"
            _write_json(manifest_path, manifest)
    else:
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in prepare_rows])
        manifest = {
            "schema_name": "P30Step50AMLowerAnchorShoulderTopologyRepairPreparePanelManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_50ai_summary": _rel(args.source_50ai_summary),
                "source_50aj_summary": _rel(args.source_50aj_summary),
                "source_50al_summary": _rel(args.source_50al_summary),
                "source_50d_summary": _rel(args.source_50d_summary),
                "source_50g_summary": _rel(args.source_50g_summary),
            },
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
            },
        }
        _write_json(manifest_path, manifest)
        prepare_runs = _run_prepare_rows(prepare_rows, args, contract, plan, policies, manifest)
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
    post = _post_result(alignment_rows, high_focus_threshold, catalog, selector_threshold)
    support_contract = _support_contract(prepare_setup, args)
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in prepare_runs for item in row.get("command", []))
    checks = {
        "source_50ai_loaded": source_50ai.get("verdict")
        == "step50ai_ring6_s004_bridge_scaffold_components_decoupled_non_promoting",
        "source_50aj_loaded": source_50aj.get("verdict")
        == "step50aj_strict_selector_and_high_focus_components_decoupled_non_promoting",
        "source_50al_loaded": source_50al.get("verdict")
        == "step50al_near_overlap_blocked_by_amplitude_lobe_balance_non_promoting",
        "support_contract_ring6_s004_bridge": support_contract["ring6_s004_bridge_passed"],
        "prepare_runs_passed": prepare_pass == len(prepare_runs) and len(prepare_runs) > 0,
        "field_rows_analyzed": len(alignment_rows) == len(catalog),
        "first_gate_classified": bool(post.get("first_gate_status")),
        "no_split_feedback_enabled": "--appendix-c-split-feedback-enabled" not in command_text,
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "v22_unchanged": _sha256(SIM_V22) == "eeb660415aed429e69a318e406b61fb3bacda0977cc149f617d5f512d132adb1",
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    if post["aligned_candidate_rows"] > 0:
        interpretation = (
            "50AM found a no-probe temporal-overlap row that reaches strict pre-event selector-field alignment. "
            "This only passes the first prepare gate; source/control specificity and coupling consequence remain deferred."
        )
    elif post["numeric_near_alignment_rows"] > 0:
        best_near = post.get("best_numeric_near_alignment_row") or {}
        interpretation = (
            "50AM preserved the observed temporal-overlap near miss. At least one mature source row crossed the selector-score "
            "threshold and reached at least 80 percent of the high-focus threshold, but strict selector competence or high-focus "
            "classification still did not coincide. Best near row: "
            f"{best_near.get('candidate_id')} with selector fraction {float(best_near.get('selector_fraction') or 0.0):.3f} "
            f"and focus fraction {float(best_near.get('focus_fraction') or 0.0):.3f}."
        )
    elif post["prepare_catalog_rows"] == 0:
        interpretation = (
            "50AM stayed inside the lower-anchor shoulder-topology repair family, but the prepare catalog went empty. "
            "That would make the boundary stronger: the observed near row does not survive topology repair."
        )
    else:
        interpretation = (
            "50AM bracketed the lower-anchor shoulder-topology repair surface and produced a catalog, but did not find strict selector-field "
            f"alignment. It found {post['selector_pool_rows']} selector-pool rows, {post['joint_selector_rows']} strict "
            f"joint-selector rows, {post['high_field_focus_rows']} high-field-focus rows, "
            f"{post['numeric_near_alignment_rows']} numeric near-alignment rows, and "
            f"{post['weak_selector_high_focus_rows']} weak selector/high-focus rows."
        )
    if post["aligned_candidate_rows"] > 0:
        next_step = "Run source/control specificity on the aligned prepare row before enabling coupling."
    elif post["numeric_near_alignment_rows"] > 0:
        next_step = "Classify the strict selector subgate around the numeric near-alignment row before adding coupling."
    else:
        next_step = (
            "Classify which component moved along the lower-anchor shoulder topology before adding coupling; do not broaden the search "
            "until the decoupling mechanism is named."
        )
    summary = {
        "schema_name": "P30Step50AMLowerAnchorShoulderTopologyRepairPreparePanelSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AM",
        "phase_status": "completed_lower_anchor_shoulder_topology_repair"
        if check_pass == len(checks)
        else "incomplete_lower_anchor_shoulder_topology_repair",
        "promotion_status": "non_promoting_prepare_first_pilot",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50ai_summary": _rel(args.source_50ai_summary),
            "source_50aj_summary": _rel(args.source_50aj_summary),
            "source_50al_summary": _rel(args.source_50al_summary),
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
            "schema_name": "P30Step50AMLowerAnchorShoulderTopologyRepairPreparePanelConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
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
                "first_gate_status": post["first_gate_status"],
                "prepare_runs": f"{prepare_pass}/{len(prepare_runs)}",
                "prepare_catalog_rows": post["prepare_catalog_rows"],
                "selector_pool_rows": post["selector_pool_rows"],
                "joint_selector_rows": post["joint_selector_rows"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "aligned_candidate_rows": post["aligned_candidate_rows"],
                "numeric_near_alignment_rows": post["numeric_near_alignment_rows"],
                "best_overlap_row": post["best_overlap_row"],
                "support_contract": {
                    "shoulder_cells": [
                        support_contract["min_shoulder_cells"],
                        support_contract["max_shoulder_cells"],
                    ],
                    "max_per_cell_ratio": support_contract["max_shoulder_to_core_per_cell_load_ratio"],
                },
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
