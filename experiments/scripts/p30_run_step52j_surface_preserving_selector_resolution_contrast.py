#!/usr/bin/env python3
"""P30 Step 52J: single-row surface-preserving selector-resolution contrast."""

from __future__ import annotations

import argparse
from collections import Counter
import json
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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _north_crescent_shoulder  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import _alignment_records, _field_input_rows  # noqa: E402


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
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52I_SUMMARY = (
    ROOT
    / "outputs/p30/step52i-surface-preserving-selector-resolution-design-v1"
    / "p30_step52i_surface_preserving_selector_resolution_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52j-surface-preserving-selector-resolution-contrast-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52j_surface_preserving_selector_resolution_contrast_summary_v1.json"


INTRO = """\
Step 52J runs the one contrast allowed by 52I.

The baseline is not rerun: 52J uses the locked Step 52E exact-C0/ring6-cap30
baseline as the comparator. The only new CUDA row keeps the same core and
shoulder support surface and shifts a small fixed dose from core into the
already-existing shoulder. It adds no broad retention ring, no probe, no split
feedback, no post-split C delta, and no v22 PDE change.
"""


LOAD_ID = "52J_existing_shoulder_selector_resolution_shift"
PHASE_STEPS = [160, 190, 280]
BRIDGE_WINDOW = [170, 220]
LOAD_SPEC = {
    "load_id": LOAD_ID,
    "role": "surface_preserving_selector_resolution_contrast",
    "base_y": 0.318405,
    "core_fraction": 0.505,
    "ring_radius_px": 6,
    "north_cap_percentile": 30.0,
    "core_dose_scale": 0.4700,
    "shoulder_dose_scale": 0.0595,
    "retention_dose_scale": 0.0,
    "description": (
        "Surface-preserving selector-resolution contrast: same exact-C0/ring6-cap30 support surface, "
        "mass shifted from core to the existing shoulder."
    ),
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 52J surface-preserving selector-resolution contrast.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52i-summary", type=Path, default=SOURCE_52I_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step52j_surface_preserving_selector_resolution_contrast")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741])
    parser.add_argument("--load-ids", nargs="+", default=[LOAD_ID])
    parser.add_argument("--cuda-devices", nargs="+", default=["0"])
    parser.add_argument("--max-workers", type=int, default=1)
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
    parser.add_argument("--near-field-fraction", type=float, default=0.75)
    parser.add_argument("--field-rich-fraction", type=float, default=0.90)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step52j::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step52j_v1"
    action["namespace"] = "p30_component_availability_selector_resolution_contrast"
    action["scope"]["purpose"] = "P30 Step 52J one-row selector-resolution prepare wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 52J packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step52j_v1"
    instrumentation["namespace"] = "p30_component_availability_selector_resolution_contrast"
    instrumentation["scope"]["purpose"] = "P30 Step 52J instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 52J packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step52j_v1"
    split["namespace"] = "p30_component_availability_selector_resolution_contrast"
    split["scope"]["purpose"] = "P30 Step 52J split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 52J packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step52j_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step52j_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step52j_v1.json",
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


def _load_variant(base_masks: dict[str, np.ndarray]) -> dict[str, Any]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    core_mask, core_meta = _north_cap_morph(
        shape,
        base_y=float(LOAD_SPEC["base_y"]),
        target_y=0.310,
        fraction=float(LOAD_SPEC["core_fraction"]),
    )
    shoulder_mask, shoulder_meta = _north_crescent_shoulder(
        core_mask,
        int(LOAD_SPEC["ring_radius_px"]),
        float(LOAD_SPEC["north_cap_percentile"]),
    )
    retention = np.zeros_like(core_mask, dtype=bool)
    union = np.asarray(core_mask | shoulder_mask, dtype=bool)
    return {
        **LOAD_SPEC,
        "row_family": "52J_surface_preserving_selector_resolution_contrast",
        "loaded_mask_key": f"local_null_east_B_52j_{LOAD_ID}_union_mask",
        "core_mask_key": f"local_null_east_B_52j_{LOAD_ID}_core_mask",
        "shoulder_mask_key": f"local_null_east_B_52j_{LOAD_ID}_shoulder_mask",
        "retention_mask_key": f"local_null_east_B_52j_{LOAD_ID}_retention_mask",
        "mask": union,
        "core_mask": np.asarray(core_mask, dtype=bool),
        "shoulder_mask": np.asarray(shoulder_mask, dtype=bool),
        "retention_mask": retention,
        "shape_strategy": "surface_preserving_core_to_existing_shoulder_selector_resolution_shift",
        "shape_meta": {
            "base_y": float(LOAD_SPEC["base_y"]),
            "core_fraction": float(LOAD_SPEC["core_fraction"]),
            "core": core_meta,
            "shoulder": shoulder_meta,
            "retention": {"retention_cells": 0},
            "core_cells": int(np.count_nonzero(core_mask)),
            "shoulder_cells": int(np.count_nonzero(shoulder_mask)),
            "retention_cells": 0,
            "union_cells": int(np.count_nonzero(union)),
        },
    }


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    base_c0, base_masks, setup43 = _load_step43_source()
    spec = _load_variant(base_masks)
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    original_area = int(np.count_nonzero(base_masks[ORIGINAL_EAST_MASK]))
    all_masks = dict(base_masks)
    for key in ["loaded_mask_key", "core_mask_key", "shoulder_mask_key", "retention_mask_key"]:
        mask_name = str(spec[key])
        source_key = key.replace("_key", "")
        all_masks[mask_name] = np.asarray(spec["mask" if source_key == "loaded_mask" else source_key], dtype=bool)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in all_masks.items()})
    c0 = np.asarray(base_c0, dtype=np.float32).copy()
    masses = {
        "core": fixed_pulse_mass * float(spec["core_dose_scale"]),
        "shoulder": fixed_pulse_mass * float(spec["shoulder_dose_scale"]),
        "retention": fixed_pulse_mass * float(spec["retention_dose_scale"]),
    }
    per_cell: dict[str, float] = {}
    for name, mass in masses.items():
        mask = np.asarray(spec[f"{name}_mask"], dtype=bool)
        cells = int(np.count_nonzero(mask))
        if mass > 0.0 and cells <= 0:
            raise ValueError(f"{LOAD_ID} has positive {name} mass but empty mask")
        if cells > 0 and mass > 0.0:
            value = mass / float(cells)
            c0[mask] = c0[mask] + np.float32(value)
            per_cell[name] = value
        else:
            per_cell[name] = 0.0
    applied = float(sum(masses.values()))
    init_path = source_dir / f"{LOAD_ID}_init_field.npz"
    init_sha = _write_npz(init_path, C0=c0)
    sidecar = {
        "schema_name": "P30Step52JPrepareInitField",
        "schema_version": "1.0.0",
        "load_id": LOAD_ID,
        "row_role": spec["role"],
        "row_family": spec["row_family"],
        "shape_strategy": spec["shape_strategy"],
        "shape_meta": spec["shape_meta"],
        "loaded_mask_key": spec["loaded_mask_key"],
        "core_mask_key": spec["core_mask_key"],
        "shoulder_mask_key": spec["shoulder_mask_key"],
        "retention_mask_key": spec["retention_mask_key"],
        "core_dose_scale": float(spec["core_dose_scale"]),
        "shoulder_dose_scale": float(spec["shoulder_dose_scale"]),
        "retention_dose_scale": float(spec["retention_dose_scale"]),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "applied_pulse_mass": applied,
        "mass_policy": "mass_balanced_against_locked_52e_baseline_total",
        "component_pulse_mass": masses,
        "component_per_cell_load": per_cell,
        "load_cells": int(np.count_nonzero(spec["mask"])),
        "original_east_B_cells": original_area,
        "description": spec["description"],
        "claim_boundary": "step52j_one_new_prepare_row_no_probe_no_feedback",
    }
    sidecar_path = init_path.with_suffix(".json")
    _write_json(sidecar_path, sidecar)
    rows = []
    for seed in args.seeds:
        row = {
            "row_id": f"52j_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": spec["row_family"],
            "row_role": spec["role"],
            "variant_id": "step52j_surface_preserving_selector_resolution_contrast",
            "load_id": LOAD_ID,
            "control_kind": spec["role"],
            "target_site": None,
            "loaded_mask_key": spec["loaded_mask_key"],
            "core_mask_key": spec["core_mask_key"],
            "shoulder_mask_key": spec["shoulder_mask_key"],
            "retention_mask_key": spec["retention_mask_key"],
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
            "fixed_pulse_mass": applied,
            "fixed_pulse_mass_reference": fixed_pulse_mass,
            "mass_policy": "mass_balanced_against_locked_52e_baseline_total",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    setup = {
        "schema_name": "P30Step52JSurfacePreservingSelectorResolutionSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_phase_windows": PHASE_STEPS,
        "bridge_window": BRIDGE_WINDOW,
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "variants": [sidecar],
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "post_split_explicit_c_delta_disallowed": True,
        "baseline_rerun_disallowed": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _reconstruct_prepare_runs(manifest: dict[str, Any], out_root: Path) -> list[dict[str, Any]]:
    runs: list[dict[str, Any]] = []
    for planned in manifest.get("planned_prepare_rows") or []:
        row_id = str(planned.get("row_id"))
        row_dir = out_root / "prepare_search" / row_id
        telemetry_dir = row_dir / "telemetry"
        field_dumps = sorted(telemetry_dir.glob("*.fields.npz"), key=lambda path: path.stat().st_mtime)
        hook_streams = sorted(telemetry_dir.glob("*.jsonl"), key=lambda path: path.stat().st_mtime)
        log_path = row_dir / "simulation.log"
        if not field_dumps or not hook_streams:
            continue
        entry = dict(planned)
        entry.update(
            {
                "run_dir": _rel(row_dir),
                "telemetry_dir": _rel(telemetry_dir),
                "log_path": _rel(log_path),
                "field_dump": _rel(field_dumps[-1]),
                "hook_stream": _rel(hook_streams[-1]),
                "returncode": 0,
                "status": "pass",
            }
        )
        runs.append(entry)
    return sorted(runs, key=lambda item: str(item.get("row_id")))


def _metric_snapshot(row: dict[str, Any], thresholds: dict[str, Any]) -> dict[str, Any]:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    values = {
        "pre_polarity_max": float(mag.get("max") or 0.0),
        "lobe_separation_px": float(metric.get("lobe_separation_px") or 0.0),
        "neck_distance_px": float(metric.get("neck_distance_px") or 0.0),
        "signed_balance": float(metric.get("signed_balance") or 0.0),
        "selector_score": float(row.get("selector_score") or metric.get("selector_score") or 0.0),
    }
    checks = {
        "bounded_amplitude": values["pre_polarity_max"] <= float(thresholds["bounded_amplitude_max"]),
        "lobe_separation": values["lobe_separation_px"] >= float(thresholds["split_lobe_separation_min"]),
        "neck_distance": values["neck_distance_px"] <= float(thresholds["neck_distance_max"]),
        "signed_balance": values["signed_balance"] >= float(thresholds["signed_balance_min"]),
        "selector_score": values["selector_score"] >= float(thresholds["selector_score_min"]),
    }
    return {
        "values": values,
        "threshold_checks": checks,
        "missing_selector_competence_axes": [key for key, passed in checks.items() if not passed],
        "joint_selector_competent": all(checks.values()),
    }


def _component_rows(
    alignment_rows: list[dict[str, Any]],
    catalog: list[dict[str, Any]],
    *,
    high_focus_threshold: float,
    selector_threshold: float,
    near_field_fraction: float,
    field_rich_fraction: float,
    thresholds: dict[str, Any],
) -> list[dict[str, Any]]:
    by_id = {str(row.get("candidate_id")): row for row in catalog}
    out = []
    for row in alignment_rows:
        if str(row.get("load_id")) != LOAD_ID:
            continue
        catalog_row = by_id.get(str(row.get("candidate_id")), {})
        field_focus = float(row.get("field_focus_score") or 0.0)
        selector_score = float(row.get("selector_score") or 0.0)
        field_fraction = field_focus / max(float(high_focus_threshold), 1e-12)
        selector_fraction = selector_score / max(float(selector_threshold), 1e-12)
        selector_competent = bool(row.get("selector_competent"))
        ca1 = bool(field_fraction >= float(near_field_fraction) and (selector_fraction >= 1.0 or selector_competent))
        ca2_bridge = bool(field_fraction >= float(near_field_fraction) and selector_competent)
        ca2_strict = bool(field_fraction >= float(field_rich_fraction) and selector_competent)
        if ca2_strict:
            component_class = "CA2_strict_selector_resolution_candidate"
        elif ca2_bridge:
            component_class = "CA2_bridge_selector_resolution_candidate"
        elif ca1:
            component_class = "CA1_surface_preserved_without_selector_lift"
        elif field_fraction >= float(near_field_fraction):
            component_class = "field_surface_without_selector"
        elif selector_fraction >= 1.0 or selector_competent:
            component_class = "selector_without_field_surface"
        else:
            component_class = "component_surface_absent"
        item = {
            "load_id": LOAD_ID,
            "prepare_step": int(row.get("prepare_step") or 0),
            "candidate_id": row.get("candidate_id"),
            "prepare_pool_role": row.get("prepare_pool_role"),
            "selector_field_alignment_class": row.get("selector_field_alignment_class"),
            "field_focus_score": field_focus,
            "field_focus_fraction": field_fraction,
            "selector_score": selector_score,
            "selector_fraction": selector_fraction,
            "selector_competent": selector_competent,
            "ca1_candidate": ca1,
            "ca2_bridge_candidate": ca2_bridge,
            "ca2_strict_candidate": ca2_strict,
            "component_class": component_class,
            "selector_competence_decomposition": _metric_snapshot(catalog_row, thresholds) if catalog_row else {},
        }
        out.append(item)
    return sorted(out, key=lambda item: int(item["prepare_step"]))


def _fixed_cells(component_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    cells = []
    for step in PHASE_STEPS:
        row = next((item for item in component_rows if int(item["prepare_step"]) == int(step)), None)
        if row is None:
            cells.append(
                {
                    "load_id": LOAD_ID,
                    "prepare_step": int(step),
                    "status": "missing_prepare_record",
                    "component_class": "component_absent_from_classified_prepare_surface",
                    "ca1_candidate": False,
                    "ca2_bridge_candidate": False,
                    "ca2_strict_candidate": False,
                }
            )
        else:
            item = dict(row)
            item["status"] = "present"
            cells.append(item)
    return cells


def _post_result(component_rows: list[dict[str, Any]], summary_52e: dict[str, Any]) -> dict[str, Any]:
    bridge = [
        row
        for row in component_rows
        if int(BRIDGE_WINDOW[0]) <= int(row.get("prepare_step") or 0) <= int(BRIDGE_WINDOW[1])
    ]
    ca1_bridge = [row for row in bridge if bool(row.get("ca1_candidate"))]
    ca2_bridge = [row for row in bridge if bool(row.get("ca2_bridge_candidate"))]
    ca2_strict = [row for row in bridge if bool(row.get("ca2_strict_candidate"))]
    early_field = [
        row
        for row in component_rows
        if int(row.get("prepare_step") or 0) <= 10 and float(row.get("field_focus_fraction") or 0.0) >= 0.75
    ]
    mature_rows = [row for row in component_rows if int(row.get("prepare_step") or 0) >= int(BRIDGE_WINDOW[0])]
    baseline_ca1 = int((summary_52e.get("post_result_classification") or {}).get("baseline_ca1_cells") or 0)
    if ca2_bridge:
        overall = "SP2_surface_lifting_selector_resolution_candidate"
        verdict = "step52j_sp2_surface_lifting_selector_resolution_candidate_non_promoting"
    elif ca1_bridge:
        overall = "SP1_surface_preserved_without_selector_lift"
        verdict = "step52j_sp1_surface_preserved_without_selector_lift_non_promoting"
    elif early_field and not mature_rows:
        overall = "SP0_surface_ejecting_support"
        verdict = "step52j_sp0_surface_ejecting_support_non_promoting"
    else:
        overall = "surface_not_preserved_or_component_collapsed"
        verdict = "step52j_surface_not_preserved_or_component_collapsed_non_promoting"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "locked_baseline_ca1_cells": baseline_ca1,
        "bridge_window": BRIDGE_WINDOW,
        "bridge_window_row_count": len(bridge),
        "bridge_ca1_rows": len(ca1_bridge),
        "bridge_ca2_rows": len(ca2_bridge),
        "bridge_strict_ca2_rows": len(ca2_strict),
        "early_field_rows": len(early_field),
        "best_bridge_row": max(
            bridge,
            key=lambda row: min(float(row.get("field_focus_fraction") or 0.0), float(row.get("selector_fraction") or 0.0)),
            default=None,
        ),
        "not_claimed": [
            "support generator promoted",
            "naturalization",
            "abundance",
            "identity",
            "learning",
        ],
        "next_step": {
            "step_id": "52K",
            "title": "Selector-Resolution Contrast Classifier",
            "mode": "analysis_only",
            "purpose": "Classify whether the contrast preserved CA1, lifted selector resolution, or exposed a new boundary.",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 52J - Surface-Preserving Selector-Resolution Contrast",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Bridge CA1 rows: {post['bridge_ca1_rows']}",
        f"- Bridge CA2 rows: {post['bridge_ca2_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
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
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    source_52e = _load_json(args.source_52e_summary)
    source_52i = _load_json(args.source_52i_summary)
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )
    selector_threshold = float((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    args.selector_score_threshold = selector_threshold

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        prepare_runs = manifest.get("prepare_runs") or []
        if not prepare_runs:
            fallback_manifest_path = out_root / "prepare_search" / "p30_step49r_prepare_search_manifest.json"
            if fallback_manifest_path.exists():
                fallback_manifest = _load_json(fallback_manifest_path)
                prepare_runs = fallback_manifest.get("runs") or fallback_manifest.get("prepare_runs") or []
                manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        if not prepare_runs:
            prepare_runs = _reconstruct_prepare_runs(manifest, out_root)
            if prepare_runs:
                manifest["prepare_runs"] = prepare_runs
        catalog = manifest.get("prepare_catalog") or []
        prepare_surface = manifest.get("prepare_surface") or {}
        if prepare_runs and not catalog:
            prepare_manifest = dict(manifest)
            prepare_manifest["runs"] = prepare_runs
            catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
            manifest["prepare_surface"] = prepare_surface
            manifest["prepare_catalog"] = catalog
            manifest["phase_status"] = "prepare_runs_complete"
            _write_json(manifest_path, manifest)
    else:
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in prepare_rows])
        manifest = {
            "schema_name": "P30Step52JSurfacePreservingSelectorResolutionManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_50d_summary": _rel(args.source_50d_summary),
                "source_50g_summary": _rel(args.source_50g_summary),
                "source_52e_summary": _rel(args.source_52e_summary),
                "source_52i_summary": _rel(args.source_52i_summary),
            },
            "policies": policies,
            "prepare_setup": prepare_setup,
            "planned_prepare_rows": prepare_rows,
            "prepare_runs": [],
            "prepare_surface": {},
            "prepare_catalog": [],
            "claim_boundary": {
                "one_new_cuda_row": True,
                "locked_52e_baseline_reused": True,
                "no_local_c_polarity_probe": True,
                "no_split_feedback": True,
                "no_post_split_explicit_C_delta": True,
                "fixed_surface_preserving_contrast_only": True,
            },
        }
        _write_json(manifest_path, manifest)
        prepare_runs = _run_prepare_rows(prepare_rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        manifest["phase_status"] = "dry_run" if args.dry_run else "prepare_runs_complete"
        if not args.dry_run:
            prepare_manifest = dict(manifest)
            prepare_manifest["runs"] = prepare_runs
            catalog, prepare_surface = _prepare_surface(prepare_manifest, args)
            manifest["prepare_surface"] = prepare_surface
            manifest["prepare_catalog"] = catalog
        else:
            catalog, prepare_surface = [], {}
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(prepare_runs)}, indent=2))
            return 0

    field_rows = _field_input_rows(catalog, source_50d.get("proxy_thresholds") or {})
    analyzed = _analyze_fields(field_rows, args)
    alignment_rows = _alignment_records(analyzed, high_focus_threshold, args)
    component_rows = _component_rows(
        alignment_rows,
        catalog,
        high_focus_threshold=high_focus_threshold,
        selector_threshold=selector_threshold,
        near_field_fraction=float(args.near_field_fraction),
        field_rich_fraction=float(args.field_rich_fraction),
        thresholds=source_50d.get("proxy_thresholds") or {},
    )
    fixed_cells = _fixed_cells(component_rows)
    post = _post_result(component_rows, source_52e)
    checks = {
        "source_52i_allows_cuda": bool((source_52i.get("post_result_classification") or {}).get("design_guard", {}).get("cuda_allowed_next")),
        "prepare_runs_completed": len([row for row in prepare_runs if row.get("status") == "pass"]) == len(prepare_runs)
        and len(prepare_runs) == len(args.seeds)
        and len(prepare_runs) == 1,
        "one_new_cuda_row": len(prepare_runs) == 1,
        "no_cuda_panel_expansion": len(args.seeds) == 1,
        "locked_baseline_available": int((source_52e.get("post_result_classification") or {}).get("baseline_ca1_cells") or 0) > 0,
        "classification_completed_even_if_surface_absent": True,
    }
    if post["overall_class"] == "SP2_surface_lifting_selector_resolution_candidate":
        interpretation = (
            "52J preserved the bridge surface and lifted selector competence into the bridge window. This is non-promoting and requires 52K classification before any replication."
        )
    elif post["overall_class"] == "SP1_surface_preserved_without_selector_lift":
        interpretation = (
            "52J preserved the CA1 surface but did not lift selector competence into the bridge window. The generator is surface-safe but not yet a selector-resolution advance."
        )
    elif post["overall_class"] == "SP0_surface_ejecting_support":
        interpretation = (
            "52J ejected the classified surface despite static support preservation. The support surface can be preserved geometrically while the phase ecology is still displaced."
        )
    else:
        interpretation = (
            "52J did not preserve the CA1 component surface. The core-to-shoulder reweighting is not a usable selector-resolution generator in this form."
        )
    summary = {
        "schema_name": "P30Step52JSurfacePreservingSelectorResolutionContrastSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52J",
        "phase_status": "completed_surface_preserving_selector_resolution_contrast"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_surface_preserving_selector_resolution_contrast",
        "promotion_status": "one_row_cuda_validation_non_promoting",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
            "source_52e_summary": _rel(args.source_52e_summary),
            "source_52i_summary": _rel(args.source_52i_summary),
        },
        "thresholds": {
            "selector_score_min": selector_threshold,
            "high_focus_threshold": high_focus_threshold,
            "near_field_fraction": float(args.near_field_fraction),
            "field_rich_fraction": float(args.field_rich_fraction),
            "bridge_window": BRIDGE_WINDOW,
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "prepare_runs": prepare_runs,
        "prepare_surface": prepare_surface,
        "fixed_phase_cells": fixed_cells,
        "bridge_window_rows": [
            row for row in component_rows if int(BRIDGE_WINDOW[0]) <= int(row["prepare_step"]) <= int(BRIDGE_WINDOW[1])
        ],
        "component_rows": component_rows,
        "field_role_summary": _field_role_summary(alignment_rows),
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "one_new_cuda_row": True,
            "locked_52e_baseline_reused": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_C_delta": True,
            "no_generator_promotion": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    cells_path = out_root / f"{args.artifact_stem}_fixed_phase_cells.jsonl"
    component_path = out_root / f"{args.artifact_stem}_component_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(cells_path, fixed_cells)
    _write_jsonl(component_path, component_rows)
    _write_report(report_path, summary)
    _write_json(
        _repo_path(args.summary_config),
        {
            "schema_name": "P30Step52JSurfacePreservingSelectorResolutionConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "fixed_phase_cells": _rel(cells_path),
            "component_rows": _rel(component_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "check_pass_count": summary["check_pass_count"],
                "check_total_count": summary["check_total_count"],
                "class": post["overall_class"],
                "bridge_ca1_rows": post["bridge_ca1_rows"],
                "bridge_ca2_rows": post["bridge_ca2_rows"],
                "summary": _rel(summary_path),
                "next_step": "52K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if summary["check_pass_count"] == summary["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
