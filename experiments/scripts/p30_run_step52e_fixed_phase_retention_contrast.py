#!/usr/bin/env python3
"""P30 Step 52E: fixed phase-retention contrast validation."""

from __future__ import annotations

import argparse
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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask, _north_crescent_shoulder  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import _alignment_records, _field_input_rows  # noqa: E402


SOURCE_52D_SUMMARY = (
    ROOT
    / "outputs/p30/step52d-fixed-phase-retention-contrast-feasibility-v1"
    / "p30_step52d_fixed_phase_retention_contrast_feasibility_summary.json"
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

OUT_ROOT = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52e_fixed_phase_retention_contrast_summary_v1.json"


INTRO = """\
Step 52E is the fixed phase-retention contrast validation.

It runs only two prepare rows:

  baseline exact-C0 ring6/cap30;
  the same topology with one fixed weak outer retention/body support.

No local C/polarity probe, split feedback, post-split C delta, v22 PDE logic
change, geometry panel, or moved phase window is allowed. The validation cells
are fixed at prepare steps 160, 190, and 280.
"""


PHASE_STEPS = [160, 190, 280]


LOAD_SPECS = [
    {
        "load_id": "52E_baseline_exact_c0_ring6_cap30",
        "role": "baseline",
        "base_y": 0.318405,
        "core_fraction": 0.505,
        "ring_radius_px": 6,
        "north_cap_percentile": 30.0,
        "core_dose_scale": 0.4820,
        "shoulder_dose_scale": 0.0475,
        "retention_radius_px": 14,
        "retention_inner_radius_px": 6,
        "retention_cap_percentile": 55.0,
        "retention_dose_scale": 0.0,
        "description": "Baseline copy of the 50AP exact-C0 ring6/cap30 topology.",
    },
    {
        "load_id": "52E_phase_retention_body_reflux_support",
        "role": "fixed_retention_contrast",
        "base_y": 0.318405,
        "core_fraction": 0.505,
        "ring_radius_px": 6,
        "north_cap_percentile": 30.0,
        "core_dose_scale": 0.4700,
        "shoulder_dose_scale": 0.0475,
        "retention_radius_px": 14,
        "retention_inner_radius_px": 6,
        "retention_cap_percentile": 55.0,
        "retention_dose_scale": 0.0120,
        "description": (
            "Mass-balanced phase-retention contrast: a small fraction of core mass is redistributed into a fixed weak outer body support."
        ),
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 52E fixed phase-retention contrast validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-52d-summary", type=Path, default=SOURCE_52D_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step52e_fixed_phase_retention_contrast")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741])
    parser.add_argument("--load-ids", nargs="+", default=[item["load_id"] for item in LOAD_SPECS])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1"])
    parser.add_argument("--max-workers", type=int, default=2)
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
    return f"p30_step52e::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step52e_v1"
    action["namespace"] = "p30_component_availability_phase_retention_contrast"
    action["scope"]["purpose"] = "P30 Step 52E fixed phase-retention contrast prepare wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 52E packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step52e_v1"
    instrumentation["namespace"] = "p30_component_availability_phase_retention_contrast"
    instrumentation["scope"]["purpose"] = "P30 Step 52E fixed phase-retention contrast instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 52E packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "baseline" in packet
    ]
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step52e_v1"
    split["namespace"] = "p30_component_availability_phase_retention_contrast"
    split["scope"]["purpose"] = "P30 Step 52E split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 52E packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step52e_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step52e_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step52e_v1.json",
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


def _retention_mask(core_mask: np.ndarray, *, outer_radius: int, inner_radius: int, cap_percentile: float) -> tuple[np.ndarray, dict[str, Any]]:
    core = np.asarray(core_mask, dtype=bool)
    outer = _dilate_mask(core, int(outer_radius))
    inner = _dilate_mask(core, int(inner_radius))
    ring = np.asarray(outer & ~inner, dtype=bool)
    yy, _ = np.nonzero(core)
    cap_y = float(np.percentile(yy, float(cap_percentile))) if yy.size else 0.0
    y_index = np.arange(core.shape[0], dtype=np.float64)[:, None]
    retention = np.asarray(ring & (y_index <= cap_y), dtype=bool)
    return retention, {
        "outer_radius_px": int(outer_radius),
        "inner_radius_px": int(inner_radius),
        "retention_cap_percentile": float(cap_percentile),
        "retention_cap_y": cap_y,
        "retention_cells": int(np.count_nonzero(retention)),
        "ring_cells": int(np.count_nonzero(ring)),
    }


def _load_variants(base_masks: dict[str, np.ndarray], keep: set[str]) -> dict[str, dict[str, Any]]:
    shape = base_masks[ORIGINAL_EAST_MASK].shape
    variants: dict[str, dict[str, Any]] = {}
    for spec in LOAD_SPECS:
        load_id = str(spec["load_id"])
        if load_id not in keep:
            continue
        core_mask, core_meta = _north_cap_morph(
            shape,
            base_y=float(spec["base_y"]),
            target_y=0.310,
            fraction=float(spec["core_fraction"]),
        )
        shoulder_mask, shoulder_meta = _north_crescent_shoulder(
            core_mask,
            int(spec["ring_radius_px"]),
            float(spec["north_cap_percentile"]),
        )
        retention, retention_meta = _retention_mask(
            core_mask,
            outer_radius=int(spec["retention_radius_px"]),
            inner_radius=int(spec["retention_inner_radius_px"]),
            cap_percentile=float(spec["retention_cap_percentile"]),
        )
        if float(spec["retention_dose_scale"]) <= 0.0:
            retention = np.zeros_like(core_mask, dtype=bool)
            retention_meta["retention_cells"] = 0
        union = np.asarray(core_mask | shoulder_mask | retention, dtype=bool)
        variants[load_id] = {
            **spec,
            "row_family": "52E_fixed_phase_retention_contrast",
            "loaded_mask_key": f"local_null_east_B_52e_{load_id}_union_mask",
            "core_mask_key": f"local_null_east_B_52e_{load_id}_core_mask",
            "shoulder_mask_key": f"local_null_east_B_52e_{load_id}_shoulder_mask",
            "retention_mask_key": f"local_null_east_B_52e_{load_id}_retention_mask",
            "mask": union,
            "core_mask": np.asarray(core_mask, dtype=bool),
            "shoulder_mask": np.asarray(shoulder_mask, dtype=bool),
            "retention_mask": np.asarray(retention, dtype=bool),
            "shape_strategy": "fixed_phase_retention_core_shoulder_outer_body_support",
            "shape_meta": {
                "base_y": float(spec["base_y"]),
                "core_fraction": float(spec["core_fraction"]),
                "core": core_meta,
                "shoulder": shoulder_meta,
                "retention": retention_meta,
                "core_cells": int(np.count_nonzero(core_mask)),
                "shoulder_cells": int(np.count_nonzero(shoulder_mask)),
                "retention_cells": int(np.count_nonzero(retention)),
                "union_cells": int(np.count_nonzero(union)),
            },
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
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
        all_masks[str(spec["core_mask_key"])] = np.asarray(spec["core_mask"], dtype=bool)
        all_masks[str(spec["shoulder_mask_key"])] = np.asarray(spec["shoulder_mask"], dtype=bool)
        all_masks[str(spec["retention_mask_key"])] = np.asarray(spec["retention_mask"], dtype=bool)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in all_masks.items()})

    rows: list[dict[str, Any]] = []
    setup_variants = []
    for load_id, spec in variants.items():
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
                raise ValueError(f"{load_id} has positive {name} mass but empty mask")
            if cells > 0 and mass > 0.0:
                value = mass / float(cells)
                c0[mask] = c0[mask] + np.float32(value)
                per_cell[name] = value
            else:
                per_cell[name] = 0.0
        applied = float(sum(masses.values()))
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step52EPrepareInitField",
            "schema_version": "1.0.0",
            "load_id": load_id,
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
            "mass_policy": "fixed_phase_retention_mass_balanced_against_baseline_total",
            "component_pulse_mass": masses,
            "component_per_cell_load": per_cell,
            "load_cells": int(np.count_nonzero(spec["mask"])),
            "original_east_B_cells": original_area,
            "description": spec["description"],
            "claim_boundary": "step52e_prepare_first_no_probe_no_feedback",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"52e_prepare_{load_id}_seed{int(seed)}",
                "row_family": spec["row_family"],
                "row_role": spec["role"],
                "variant_id": "step52e_fixed_phase_retention_contrast",
                "load_id": load_id,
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
                "mass_policy": "fixed_phase_retention_mass_balanced_against_baseline_total",
                "contract_id": contract["contract_id"],
            }
            row["packet_id"] = _packet_id(row)
            rows.append(row)
    setup = {
        "schema_name": "P30Step52EFixedPhaseRetentionContrastSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "fixed_phase_windows": PHASE_STEPS,
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": len(variants),
        "variants": setup_variants,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "post_split_explicit_c_delta_disallowed": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _phase_cell(load_id: str, step: int, rows: list[dict[str, Any]], high_focus_threshold: float, args: argparse.Namespace) -> dict[str, Any]:
    row = next((item for item in rows if str(item.get("load_id")) == load_id and int(item.get("prepare_step") or 0) == int(step)), None)
    if row is None:
        return {
            "load_id": load_id,
            "prepare_step": int(step),
            "status": "missing_prepare_record",
            "component_class": "component_absent_from_classified_prepare_surface",
            "field_focus_fraction": None,
            "selector_fraction": None,
            "selector_competent": False,
            "ca2_candidate": False,
        }
    selector_threshold = float(getattr(args, "selector_score_threshold", 0.18713400950898618))
    field_focus = float(row.get("field_focus_score") or 0.0)
    selector_score = float(row.get("selector_score") or 0.0)
    field_fraction = field_focus / max(float(high_focus_threshold), 1e-12)
    selector_fraction = selector_score / max(selector_threshold, 1e-12)
    selector_competent = bool(row.get("selector_competent"))
    ca1 = bool(field_fraction >= float(args.near_field_fraction) and (selector_fraction >= 1.0 or selector_competent))
    ca2 = bool(field_fraction >= float(args.field_rich_fraction) and selector_competent)
    if ca2:
        component_class = "CA2_phase_retention_component_coavailability_candidate"
    elif ca1:
        component_class = "CA1_bridge_reproduced_without_CA2"
    elif field_fraction >= float(args.near_field_fraction):
        component_class = "field_retained_selector_lost"
    elif selector_fraction >= 1.0 or selector_competent:
        component_class = "selector_retained_field_not_lifted"
    else:
        component_class = "component_availability_collapsed_or_absent"
    return {
        "load_id": load_id,
        "prepare_step": int(step),
        "status": "present",
        "candidate_id": row.get("candidate_id"),
        "role": row.get("role"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_field_alignment_class": row.get("selector_field_alignment_class"),
        "field_focus_score": field_focus,
        "field_focus_fraction": field_fraction,
        "selector_score": selector_score,
        "selector_fraction": selector_fraction,
        "selector_competent": selector_competent,
        "high_field_focus": bool(row.get("high_field_focus")),
        "component_class": component_class,
        "ca1_candidate": ca1,
        "ca2_candidate": ca2,
    }


def _post_result(cells: list[dict[str, Any]]) -> dict[str, Any]:
    retention = [cell for cell in cells if str(cell["load_id"]) == "52E_phase_retention_body_reflux_support"]
    baseline = [cell for cell in cells if str(cell["load_id"]) == "52E_baseline_exact_c0_ring6_cap30"]
    ca2_retention = [cell for cell in retention if bool(cell.get("ca2_candidate"))]
    ca1_retention = [cell for cell in retention if bool(cell.get("ca1_candidate"))]
    selector_retained = [
        cell for cell in retention if str(cell.get("component_class")) == "selector_retained_field_not_lifted"
    ]
    field_retained = [cell for cell in retention if str(cell.get("component_class")) == "field_retained_selector_lost"]
    if ca2_retention:
        verdict = "step52e_ca2_phase_retention_component_coavailability_candidate_non_promoting"
        overall = "CA2_phase_retention_component_coavailability_candidate"
    elif ca1_retention:
        verdict = "step52e_ca1_bridge_reproduced_without_ca2_non_promoting"
        overall = "CA1_bridge_reproduced_without_CA2"
    elif field_retained and not selector_retained:
        verdict = "step52e_field_retained_selector_lost_non_promoting"
        overall = "field_retained_selector_lost"
    elif selector_retained:
        verdict = "step52e_selector_retained_field_not_lifted_non_promoting"
        overall = "selector_retained_field_not_lifted"
    else:
        verdict = "step52e_component_availability_collapsed_non_promoting"
        overall = "component_availability_collapsed"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "retention_ca2_cells": len(ca2_retention),
        "retention_ca1_cells": len(ca1_retention),
        "baseline_ca1_cells": sum(1 for cell in baseline if bool(cell.get("ca1_candidate"))),
        "baseline_ca2_cells": sum(1 for cell in baseline if bool(cell.get("ca2_candidate"))),
        "next_step": {
            "step_id": "52F",
            "title": "Fixed Contrast Outcome Classifier",
            "mode": "analysis_only_classification",
            "purpose": "Classify what the fixed retention contrast changed before any further run.",
        },
        "not_claimed": [
            "support generator promoted",
            "naturalization",
            "abundance",
            "identity",
            "learning",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 52E - Fixed Phase-Retention Contrast",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Retention CA2 cells: {post['retention_ca2_cells']}",
        f"- Retention CA1 cells: {post['retention_ca1_cells']}",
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
    source_52d = _load_json(args.source_52d_summary)
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )
    args.selector_score_threshold = float((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        prepare_runs = manifest.get("prepare_runs") or []
        if not prepare_runs:
            fallback_manifest_path = out_root / "prepare_search" / "p30_step49r_prepare_search_manifest.json"
            if fallback_manifest_path.exists():
                fallback_manifest = _load_json(fallback_manifest_path)
                prepare_runs = fallback_manifest.get("runs") or fallback_manifest.get("prepare_runs") or []
                manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        prepare_surface = manifest.get("prepare_surface") or {}
        catalog = manifest.get("prepare_catalog") or []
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
            "schema_name": "P30Step52EFixedPhaseRetentionContrastManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_52d_summary": _rel(args.source_52d_summary),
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
                "fixed_geometry_contrast_only": True,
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
    cells = [
        _phase_cell(load_id, step, alignment_rows, high_focus_threshold, args)
        for load_id in [item["load_id"] for item in LOAD_SPECS if item["load_id"] in set(args.load_ids)]
        for step in PHASE_STEPS
    ]
    post = _post_result(cells)
    checks = {
        "source_52d_loaded": source_52d.get("verdict")
        == "step52d_fixed_phase_retention_contrast_feasible_without_pde_change_non_promoting",
        "prepare_runs_completed": len([row for row in prepare_runs if row.get("status") == "pass"]) == len(prepare_runs)
        and len(prepare_runs) == len(args.load_ids) * len(args.seeds),
        "two_prepare_rows_max": len(prepare_runs) <= 2,
        "six_phase_cells_max": len(cells) <= 6,
        "no_cuda_panel_expansion": len(args.load_ids) <= 2 and len(args.seeds) == 1,
        "analysis_rows_available": len(alignment_rows) > 0,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    if post["overall_class"] == "CA2_phase_retention_component_coavailability_candidate":
        interpretation = (
            "52E finds a CA2 phase-retention component co-availability candidate in the fixed retention contrast. This is non-promoting and must be classified/replicated before any generator claim."
        )
    elif post["overall_class"] == "CA1_bridge_reproduced_without_CA2":
        interpretation = (
            "52E reproduces the CA1 bridge but does not lift it to CA2. The retention contrast did not make field-rich support and selector competence co-available."
        )
    elif post["overall_class"] == "field_retained_selector_lost":
        interpretation = (
            "52E retained field support but lost selector availability. The contrast shifted the balance rather than generating co-availability."
        )
    elif post["overall_class"] == "selector_retained_field_not_lifted":
        interpretation = (
            "52E retained selector availability but did not lift field support into the selector window. The Step51/52 boundary persists."
        )
    else:
        interpretation = (
            "52E collapsed component availability under the fixed retention contrast. That is still useful: this generator class should not be locally optimized without reclassification."
        )
    summary = {
        "schema_name": "P30Step52EFixedPhaseRetentionContrastSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52E",
        "phase_status": "completed_fixed_phase_retention_contrast"
        if check_pass == len(checks)
        else "incomplete_fixed_phase_retention_contrast",
        "promotion_status": "fixed_cuda_validation_non_promoting",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_52d_summary": _rel(args.source_52d_summary),
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
        },
        "thresholds": {
            "selector_score_min": args.selector_score_threshold,
            "high_focus_threshold": high_focus_threshold,
            "near_field_fraction": float(args.near_field_fraction),
            "field_rich_fraction": float(args.field_rich_fraction),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "prepare_runs": prepare_runs,
        "prepare_surface": prepare_surface,
        "fixed_phase_cells": cells,
        "field_role_summary": _field_role_summary(alignment_rows),
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "fixed_cuda_validation": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_C_delta": True,
            "no_generator_promotion": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    cells_path = out_root / f"{args.artifact_stem}_fixed_phase_cells.jsonl"
    classified_path = out_root / f"{args.artifact_stem}_alignment_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(cells_path, cells)
    _write_jsonl(classified_path, alignment_rows)
    _write_report(report_path, summary)
    _write_json(
        _repo_path(args.summary_config),
        {
            "schema_name": "P30Step52EFixedPhaseRetentionContrastConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "fixed_phase_cells": _rel(cells_path),
            "alignment_rows": _rel(classified_path),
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": post["overall_class"],
                "next_step": post["next_step"]["step_id"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
