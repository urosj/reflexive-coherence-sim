#!/usr/bin/env python3
"""P30 Step 50I: no-probe focus-retention/regeneration prepare pilot."""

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

from p29_run_step7_replay_harness import (  # noqa: E402
    BASE_ACTION_POLICY,
    BASE_INSTRUMENTATION_POLICY,
    BASE_SPLIT_POLICY,
)
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    _repo_path,
    _write_json,
    _write_npz,
)
from p30_run_step47_east_b_decontamination_rung import (  # noqa: E402
    ORIGINAL_EAST_MASK,
    _load_step43_source,
    _make_loaded_c0,
)
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import (  # noqa: E402
    _prepare_surface,
    _run_prepare_rows,
)
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    SIM_V22,
    SIM_V23,
    _sha256,
    _write_jsonl,
    _write_text,
)
from p30_run_step50e_field_level_pre_event_focusing_analyzer import (  # noqa: E402
    _analyze_fields,
    _role_summary as _field_role_summary,
)


SOURCE_50H_SUMMARY = (
    ROOT
    / "outputs/p30/step50h-focus-retention-regeneration-pilot-design-v1"
    / "p30_step50h_focus_retention_regeneration_pilot_design_summary.json"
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

OUT_ROOT = ROOT / "outputs/p30/step50i-no-probe-focus-retention-regeneration-prepare-pilot-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50i_no_probe_focus_retention_regeneration_prepare_pilot_summary_v1.json"


LOAD_SPECS = [
    (
        "50I_y3180_northcap54_focus_anchor",
        0.3180,
        0.54,
        "field_focus_anchor_family",
        "Observed in 50G as high field-focus but selector-weak.",
    ),
    (
        "50I_y3182_northcap54_phase_bridge",
        0.3182,
        0.54,
        "selector_field_phase_bridge_family",
        "Bridge between y3180 high-focus phase and y3185 selector family.",
    ),
    (
        "50I_y3185_northcap54_retention",
        0.3185,
        0.54,
        "late_selector_focus_retention_family",
        "Preserve y3185 selector tendency while adding high-cap field retention pressure.",
    ),
]


INTRO = """\
Step 50I is the first CUDA step after the 50H focus-retention/regeneration
design.

50G showed a phase split: field concentration appears mostly earlier and
selector-weak, while selector competence appears later and field-weakened.
50H therefore defined the next naturalization object as retaining or
regenerating split-neighborhood field focus into the selector-competent window.

50I is prepare-first. It runs no local C/polarity probe, no split feedback, and
no post-split explicit C delta. The first gate is pre-event selector-field
alignment before coupling. Fixed-coupling validation remains deferred unless
that gate appears.
"""


CLASSES = [
    {
        "class_id": "step50i_no_probe_focus_retention_regeneration_prepare_pilot",
        "definition": "Runs a no-probe prepare-first pilot for selector-field alignment.",
        "introduced_by": "P30 Step 50I",
        "promotion_allowed": False,
    },
    {
        "class_id": "prepare_alignment_candidate_found",
        "definition": "A no-probe prepare row is selector-competent and high-field-focus before coupling.",
        "introduced_by": "P30 Step 50I",
        "promotion_allowed": False,
    },
    {
        "class_id": "phase_split_persists_under_retention_geometry",
        "definition": "Selector competence and high field focus remain present but do not align.",
        "introduced_by": "P30 Step 50I",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_focus_retention_without_selector_competence",
        "definition": "High field focus appears but selector competence is absent.",
        "introduced_by": "P30 Step 50I",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_competence_without_field_focus_retention",
        "definition": "Selector competence appears but high field focus is absent.",
        "introduced_by": "P30 Step 50I",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50I no-probe focus-retention/regeneration prepare pilot.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50h-summary", type=Path, default=SOURCE_50H_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step50i_no_probe_focus_retention_regeneration_prepare_pilot")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741, 2742])
    parser.add_argument("--load-ids", nargs="+", default=[item[0] for item in LOAD_SPECS])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=10)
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step50i::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step50i_v1"
    action["namespace"] = "p30_focus_retention_regeneration_prepare"
    action["scope"]["purpose"] = "P30 Step 50I no-probe prepare-first focus retention/regeneration wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 50I packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step50i_v1"
    instrumentation["namespace"] = "p30_focus_retention_regeneration_prepare"
    instrumentation["scope"]["purpose"] = "P30 Step 50I no-probe prepare-first instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 50I packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "focus_anchor" in packet
    ]

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step50i_v1"
    split["namespace"] = "p30_focus_retention_regeneration_prepare"
    split["scope"]["purpose"] = "P30 Step 50I split telemetry wrapper; prepare-first, no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 50I packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step50i_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step50i_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step50i_v1.json",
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
    for load_id, base_y, fraction, role, description in LOAD_SPECS:
        if load_id not in keep:
            continue
        mask, meta = _north_cap_morph(shape, base_y=base_y, target_y=0.310, fraction=fraction)
        variants[load_id] = {
            "row_role": role,
            "row_family": "50I_focus_retention_regeneration_prepare",
            "loaded_mask_key": f"local_null_east_B_50i_{load_id}_mask",
            "mask": mask,
            "shape_strategy": "area_preserving_north_cap_focus_retention_regeneration_search",
            "shape_meta": meta,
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
    for spec in variants.values():
        all_masks[str(spec["loaded_mask_key"])] = np.asarray(spec["mask"], dtype=bool)
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in all_masks.items()})

    rows: list[dict[str, Any]] = []
    setup_variants: list[dict[str, Any]] = []
    for load_id, spec in variants.items():
        mask = np.asarray(spec["mask"], dtype=bool)
        c0 = _make_loaded_c0(base_c0, mask, fixed_pulse_mass)
        init_path = source_dir / f"{load_id}_init_field.npz"
        init_sha = _write_npz(init_path, C0=c0)
        sidecar = {
            "schema_name": "P30Step50IPrepareInitField",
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
            "claim_boundary": "step50i_prepare_first_no_probe_no_feedback",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"50i_prepare_{load_id}_seed{int(seed)}",
                "row_family": spec["row_family"],
                "row_role": spec["row_role"],
                "variant_id": "step50i_focus_retention_regeneration_prepare",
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
            }
            row["packet_id"] = _packet_id(row)
            rows.append(row)

    setup = {
        "schema_name": "P30Step50IFocusRetentionRegenerationPrepareSetup",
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
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _proxy_joint(row: dict[str, Any], thresholds: dict[str, Any]) -> bool:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    return bool(
        float(mag.get("max") or 0.0) <= float(thresholds["bounded_amplitude_max"])
        and float(metric.get("lobe_separation_px") or 0.0) >= float(thresholds["split_lobe_separation_min"])
        and float(metric.get("neck_distance_px") or 0.0) <= float(thresholds["neck_distance_max"])
        and float(metric.get("signed_balance") or 0.0) >= float(thresholds["signed_balance_min"])
        and float(row.get("selector_score") or 0.0) >= float(thresholds["selector_score_min"])
    )


def _field_input_rows(catalog: list[dict[str, Any]], thresholds: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in catalog:
        role = "source" if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool" else "control"
        center = (row.get("record") or {}).get("candidate_xy_512") or row.get("split_midpoint_field") or [256.0, 256.0]
        rows.append(
            {
                "candidate_id": row.get("candidate_id"),
                "source_run_row_id": row.get("source_run_row_id"),
                "role": role,
                "prepare_pool_role": row.get("prepare_pool_role"),
                "load_id": row.get("load_id"),
                "seed": int(row.get("seed") or 0),
                "prepare_step": int(row.get("prepare_step") or row.get("pre_field_step") or 0),
                "field_dump": row.get("field_dump"),
                "split_midpoint_xy": [float(center[0]), float(center[1])],
                "selector_class": row.get("selector_class"),
                "selector_score": float(row.get("selector_score") or 0.0),
                "joint_pre_event_focusing_proxy": _proxy_joint(row, thresholds),
                "tested_in_50b": False,
                "50b_shape_class": None,
                "50b_max_abs_delta_C": 0.0,
                "50b_split_radius_l1_fraction": 0.0,
                "50b_body_radius_l1_fraction": 0.0,
                "50b_split_local": False,
            }
        )
    return rows


def _field_focus_score(row: dict[str, Any]) -> float:
    signal_ids = ["C_deviation", "gradC_magnitude", "J_magnitude", "readback_trace", "grad_trace"]
    values = []
    for signal_id in signal_ids:
        payload = (row.get("signal_metrics") or {}).get(signal_id) or {}
        values.append(float(payload.get("split_vs_body_ring_density_ratio") or 0.0))
    return max(values) if values else 0.0


def _alignment_records(field_rows: list[dict[str, Any]], high_focus_threshold: float, args: argparse.Namespace) -> list[dict[str, Any]]:
    out = []
    for row in field_rows:
        enriched = dict(row)
        score = _field_focus_score(row)
        selector_competent = bool(row.get("role") == "source" and row.get("joint_pre_event_focusing_proxy"))
        high_focus = score >= float(high_focus_threshold)
        mature = int(row.get("prepare_step") or 0) >= int(args.mature_step_threshold)
        if selector_competent and high_focus:
            alignment_class = "selector_field_aligned_candidate"
        elif selector_competent:
            alignment_class = "selector_rich_field_weakened_late_phase"
        elif high_focus:
            alignment_class = "field_rich_selector_weak_phase"
        else:
            alignment_class = "neither_selector_nor_high_field_focus"
        enriched.update(
            {
                "field_focus_score": score,
                "high_field_focus": high_focus,
                "selector_competent": selector_competent,
                "mature_window": mature,
                "phase_band": "mature_or_late" if mature else "pre_mature",
                "selector_field_alignment_class": alignment_class,
            }
        )
        out.append(enriched)
    return out


def _post_result(alignment_rows: list[dict[str, Any]], high_focus_threshold: float) -> dict[str, Any]:
    selector = [row for row in alignment_rows if row["selector_competent"]]
    high_focus = [row for row in alignment_rows if row["high_field_focus"]]
    aligned = [row for row in alignment_rows if row["selector_field_alignment_class"] == "selector_field_aligned_candidate"]
    field_rich = [row for row in alignment_rows if row["selector_field_alignment_class"] == "field_rich_selector_weak_phase"]
    selector_rich = [
        row for row in alignment_rows if row["selector_field_alignment_class"] == "selector_rich_field_weakened_late_phase"
    ]
    if aligned:
        verdict = "step50i_prepare_alignment_candidate_found_non_promoting"
        overall = "prepare_alignment_candidate_found"
        first_gate = "G1_prepare_alignment_passed_candidate"
        next_action = "run_source_control_specificity_classifier_before_coupling_validation"
    elif selector and high_focus:
        verdict = "step50i_phase_split_persists_under_retention_geometry_non_promoting"
        overall = "phase_split_persists_under_retention_geometry"
        first_gate = "G1_prepare_alignment_failed_phase_split_persists"
        next_action = "revise_retention_or_regeneration_geometry"
    elif high_focus:
        verdict = "step50i_field_focus_retention_without_selector_competence_non_promoting"
        overall = "field_focus_retention_without_selector_competence"
        first_gate = "G1_prepare_alignment_failed_no_selector_competence"
        next_action = "shift_selector_competence_earlier_or_toward_focus_family"
    elif selector:
        verdict = "step50i_selector_competence_without_field_focus_retention_non_promoting"
        overall = "selector_competence_without_field_focus_retention"
        first_gate = "G1_prepare_alignment_failed_no_high_field_focus"
        next_action = "increase_focus_retention_without_probe_support"
    else:
        verdict = "step50i_no_selector_field_alignment_components_non_promoting"
        overall = "no_selector_field_alignment_components"
        first_gate = "G1_prepare_alignment_failed"
        next_action = "redesign_natural_geometry_surface"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "first_gate_status": first_gate,
        "next_action": next_action,
        "high_focus_threshold": high_focus_threshold,
        "selector_competent_rows": len(selector),
        "high_field_focus_rows": len(high_focus),
        "aligned_candidate_rows": len(aligned),
        "field_rich_selector_weak_rows": len(field_rich),
        "selector_rich_field_weakened_rows": len(selector_rich),
        "high_field_focus_source_rows": sum(1 for row in high_focus if row["role"] == "source"),
        "high_field_focus_control_rows": sum(1 for row in high_focus if row["role"] == "control"),
        "top_field_focus_rows": [
            {
                "role": row["role"],
                "load_id": row["load_id"],
                "seed": row["seed"],
                "prepare_step": row["prepare_step"],
                "field_focus_score": row["field_focus_score"],
                "selector_score": row["selector_score"],
                "selector_competent": row["selector_competent"],
                "alignment_class": row["selector_field_alignment_class"],
            }
            for row in sorted(alignment_rows, key=lambda item: float(item["field_focus_score"]), reverse=True)[:12]
        ],
        "aligned_candidates": [
            {
                "candidate_id": row["candidate_id"],
                "load_id": row["load_id"],
                "seed": row["seed"],
                "prepare_step": row["prepare_step"],
                "field_focus_score": row["field_focus_score"],
                "selector_score": row["selector_score"],
            }
            for row in aligned
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50I - No-Probe Focus Retention/Regeneration Prepare Pilot",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- First gate: `{post['first_gate_status']}`",
        f"- Selector-competent rows: {post['selector_competent_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Aligned candidate rows: {post['aligned_candidate_rows']}",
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
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(args.contract)
    plan = _load_json(args.plan)
    source_50h = _load_json(args.source_50h_summary)
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )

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
            "schema_name": "P30Step50IFocusRetentionRegenerationPreparePilotManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_50h_summary": _rel(args.source_50h_summary),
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
        manifest.update(
            {
                "phase_status": "dry_run_complete" if args.dry_run else "prepare_runs_complete",
                "prepare_runs": sorted(prepare_runs, key=lambda item: item["row_id"]),
                "prepare_surface": prepare_surface,
                "prepare_catalog": catalog,
            }
        )
        _write_json(manifest_path, manifest)

    if args.dry_run:
        print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(prepare_runs)}, indent=2))
        return 0

    thresholds = source_50d["proxy_thresholds"]
    field_rows = _field_input_rows(catalog, thresholds)
    analyzed = _analyze_fields(field_rows, args)
    alignment_rows = _alignment_records(analyzed, high_focus_threshold, args)
    post = _post_result(alignment_rows, high_focus_threshold)
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in prepare_runs for item in row.get("command", []))
    checks = {
        "source_50h_loaded": source_50h.get("verdict") == "step50h_focus_retention_regeneration_pilot_defined_non_promoting",
        "prepare_runs_passed": prepare_pass == len(prepare_runs) and len(prepare_runs) > 0,
        "prepare_catalog_available": len(catalog) > 0,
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
            "50I found at least one no-probe prepare row where the 50D selector proxy and 50G high-field-focus criterion align before coupling. "
            "This passes the first prepare gate only; source/control specificity and fixed-coupling consequence remain deferred."
        )
    else:
        interpretation = (
            "50I did not find pre-event selector-field alignment in the focus-retention/regeneration pilot. "
            f"It found {post['selector_competent_rows']} selector-competent rows and {post['high_field_focus_rows']} high-field-focus rows, "
            "but no row where both were the same object. The phase split therefore persists under this first retention-geometry panel."
        )
    next_step = (
        "If aligned rows exist, Step 50J should audit source/control specificity before fixed-coupling validation. "
        "If no aligned rows exist, Step 50J should classify which axis failed and redesign the natural prepare panel rather than running feedback."
    )
    summary = {
        "schema_name": "P30Step50INoProbeFocusRetentionRegenerationPreparePilotSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50I",
        "phase_status": "completed_no_probe_focus_retention_regeneration_prepare_pilot"
        if check_pass == len(checks)
        else "incomplete_no_probe_focus_retention_regeneration_prepare_pilot",
        "promotion_status": "non_promoting_prepare_first_pilot",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50h_summary": _rel(args.source_50h_summary),
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
        },
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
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
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, {"schema_name": "P30Step50IClasses", "classes": CLASSES})
    _write_jsonl(out_root / f"{args.artifact_stem}_alignment_records.jsonl", alignment_rows)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "prepare_runs": f"{prepare_pass}/{len(prepare_runs)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "first_gate_status": post["first_gate_status"],
                "selector_competent_rows": post["selector_competent_rows"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "aligned_candidate_rows": post["aligned_candidate_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
