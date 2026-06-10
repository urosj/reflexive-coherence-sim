#!/usr/bin/env python3
"""P30 Step 50O: no-probe compact-selector/high-focus composition panel."""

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
from p30_run_step47_east_b_decontamination_rung import ORIGINAL_EAST_MASK, _load_step43_source, _make_loaded_c0  # noqa: E402
from p30_run_step47g_gate_lift_shape_refinement import _north_cap_morph  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _prepare_surface, _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import SIM_V22, SIM_V23, _sha256, _write_jsonl, _write_text  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import _analyze_fields, _role_summary as _field_role_summary  # noqa: E402
from p30_run_step50i_no_probe_focus_retention_regeneration_prepare_pilot import (  # noqa: E402
    _alignment_records,
    _field_input_rows,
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
SOURCE_50N_SUMMARY = (
    ROOT
    / "outputs/p30/step50n-neck-score-lift-outcome-classifier-v1"
    / "p30_step50n_neck_score_lift_outcome_classifier_summary.json"
)

OUT_ROOT = ROOT / "outputs/p30/step50o-compact-selector-high-focus-composition-prepare-panel-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50o_compact_selector_high_focus_composition_prepare_panel_summary_v1.json"


LOAD_SPECS = [
    (
        "50O_y318405_northcap51_compose_low",
        0.318405,
        0.51,
        "compact_selector_high_focus_composition_family",
        "Interpolate just above the 50M y31840 compact selector expression.",
    ),
    (
        "50O_y318415_northcap51_compose_low_mid",
        0.318415,
        0.51,
        "compact_selector_high_focus_composition_family",
        "Test whether the compact selector score survives while moving toward the y31845 high-focus expression.",
    ),
    (
        "50O_y318425_northcap51_compose_mid",
        0.318425,
        0.51,
        "compact_selector_high_focus_composition_family",
        "Midpoint between the 50M compact selector row and source high-focus row.",
    ),
    (
        "50O_y318435_northcap51_compose_high_mid",
        0.318435,
        0.51,
        "compact_selector_high_focus_composition_family",
        "Test the high-focus side of the interpolation while keeping the cap fixed.",
    ),
    (
        "50O_y318445_northcap51_compose_high",
        0.318445,
        0.51,
        "compact_selector_high_focus_composition_family",
        "Approach the 50M y31845 source high-focus expression without fully returning to it.",
    ),
    (
        "50O_y318425_northcap515_compose_cap_bridge",
        0.318425,
        0.515,
        "compact_selector_high_focus_cap_bridge_family",
        "Hold the midpoint y while adding slight cap support to test whether field focus returns to compact selector rows.",
    ),
]


INTRO = """\
Step 50O follows the 50N classification of the 50M neck/score lift panel.

50N found partial movement rather than promotion. The y31840/cap51 family
produced compact mature selector rows with improved selector score and good
neck proximity, but those rows were not high-field-focus rows and were too
compact to pass the lobe-separation gate. The y31845/cap51 family retained a
source high-focus row and improved neck distance and score relative to 50K, but
it remained unbalanced, high-amplitude, and still outside the strict neck and
score gates.

50O therefore treats the next object as composition, not more support. It runs
a narrow no-probe interpolation between those two observed expressions, with
one slight-cap midpoint variant. It does not add feedback, local C/polarity
probe support, or post-split C deltas. The first gate remains strict pre-event
selector-field alignment.
"""


CLASSES = [
    {
        "class_id": "step50o_compact_selector_high_focus_composition_prepare_panel",
        "definition": "Runs a narrow no-probe prepare panel to compose compact selector score with source high-field focus.",
        "introduced_by": "P30 Step 50O",
        "promotion_allowed": False,
    },
    {
        "class_id": "bridge_selector_field_alignment_candidate",
        "definition": "A no-probe row reaches strict selector-field alignment before coupling.",
        "introduced_by": "P30 Step 50O",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_lift_without_field_focus",
        "definition": "Selector strength improves, but high field focus is lost.",
        "introduced_by": "P30 Step 50O",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_focus_without_selector_lift",
        "definition": "High field focus persists, but selector strength remains below the joint gate.",
        "introduced_by": "P30 Step 50O",
        "promotion_allowed": False,
    },
    {
        "class_id": "bridge_panel_no_alignment_progress",
        "definition": "The no-probe panel does not improve either selector-field alignment component.",
        "introduced_by": "P30 Step 50O",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50O compact-selector/high-focus composition prepare panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--source-50n-summary", type=Path, default=SOURCE_50N_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step50o_compact_selector_high_focus_composition_prepare_panel")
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
    return f"p30_step50o::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step50o_v1"
    action["namespace"] = "p30_compact_selector_high_focus_composition_prepare"
    action["scope"]["purpose"] = "P30 Step 50O no-probe compact-selector/high-focus composition prepare wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 50O packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step50o_v1"
    instrumentation["namespace"] = "p30_compact_selector_high_focus_composition_prepare"
    instrumentation["scope"]["purpose"] = "P30 Step 50O compact-selector/high-focus composition instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 50O packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = [
        packet for packet in packets if "cap_bridge" in packet
    ]
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step50o_v1"
    split["namespace"] = "p30_compact_selector_high_focus_composition_prepare"
    split["scope"]["purpose"] = "P30 Step 50O split telemetry wrapper; no feedback validation."
    split["lineage"]["wrapper_reason"] = "Allow Step 50O packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step50o_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step50o_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step50o_v1.json",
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
            "row_family": "50O_compact_selector_high_focus_composition_prepare",
            "loaded_mask_key": f"local_null_east_B_50o_{load_id}_mask",
            "mask": mask,
            "shape_strategy": "area_preserving_north_cap_compact_selector_high_focus_composition_search",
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
            "schema_name": "P30Step50OPrepareInitField",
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
            "claim_boundary": "step50o_prepare_first_no_probe_no_feedback",
        }
        sidecar_path = init_path.with_suffix(".json")
        _write_json(sidecar_path, sidecar)
        setup_variants.append(sidecar)
        for seed in args.seeds:
            row = {
                "row_id": f"50o_prepare_{load_id}_seed{int(seed)}",
                "row_family": spec["row_family"],
                "row_role": spec["row_role"],
                "variant_id": "step50o_compact_selector_high_focus_composition_prepare",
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
        "schema_name": "P30Step50OCompactSelectorHighFocusCompositionPrepareSetup",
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


def _post_result(alignment_rows: list[dict[str, Any]], high_focus_threshold: float) -> dict[str, Any]:
    selector_pool = [row for row in alignment_rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    joint = [row for row in alignment_rows if bool(row.get("selector_competent"))]
    high_focus = [row for row in alignment_rows if bool(row.get("high_field_focus"))]
    aligned = [row for row in alignment_rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    weak_selector_high_focus = [
        row
        for row in high_focus
        if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool" and not bool(row.get("selector_competent"))
    ]
    if aligned:
        verdict = "step50o_bridge_selector_field_alignment_candidate_non_promoting"
        overall = "bridge_selector_field_alignment_candidate"
        first_gate = "G1_prepare_alignment_passed_candidate"
        next_action = "audit_source_control_specificity_before_coupling"
    elif joint and not high_focus:
        verdict = "step50o_selector_lift_without_field_focus_non_promoting"
        overall = "selector_lift_without_field_focus"
        first_gate = "G1_prepare_alignment_failed_no_high_field_focus"
        next_action = "restore_field_focus_without_losing_selector_strength"
    elif high_focus and not joint:
        verdict = "step50o_field_focus_without_selector_lift_non_promoting"
        overall = "field_focus_without_selector_lift"
        first_gate = "G1_prepare_alignment_failed_no_joint_selector"
        next_action = "further_lift_selector_strength_inside_focus_family"
    elif selector_pool:
        verdict = "step50o_selector_pool_without_focus_or_joint_gate_non_promoting"
        overall = "selector_pool_without_focus_or_joint_gate"
        first_gate = "G1_prepare_alignment_failed_selector_pool_only"
        next_action = "rebalance_selector_and_focus_axes"
    else:
        verdict = "step50o_bridge_panel_no_alignment_progress_non_promoting"
        overall = "bridge_panel_no_alignment_progress"
        first_gate = "G1_prepare_alignment_failed_no_components"
        next_action = "redesign_bridge_panel"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "first_gate_status": first_gate,
        "next_action": next_action,
        "high_focus_threshold": high_focus_threshold,
        "selector_pool_rows": len(selector_pool),
        "joint_selector_rows": len(joint),
        "high_field_focus_rows": len(high_focus),
        "aligned_candidate_rows": len(aligned),
        "weak_selector_high_focus_rows": len(weak_selector_high_focus),
        "source_high_field_focus_rows": sum(1 for row in high_focus if row.get("role") == "source"),
        "control_high_field_focus_rows": sum(1 for row in high_focus if row.get("role") == "control"),
        "selector_pool_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in selector_pool).items())),
        "high_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in high_focus).items())),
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


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50O - Compact Selector / High-Focus Composition Prepare Panel",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- First gate: `{post['first_gate_status']}`",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Joint-selector rows: {post['joint_selector_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Aligned candidate rows: {post['aligned_candidate_rows']}",
        f"- Weak selector/high-focus rows: {post['weak_selector_high_focus_rows']}",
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
    source_50d = _load_json(args.source_50d_summary)
    source_50g = _load_json(args.source_50g_summary)
    source_50n = _load_json(args.source_50n_summary)
    high_focus_threshold = (
        float(args.high_focus_threshold)
        if args.high_focus_threshold is not None
        else float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold"))
    )

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        prepare_runs = manifest.get("prepare_runs") or []
        if not prepare_runs:
            fallback = out_root / "prepare_search" / "p30_step49r_prepare_search_manifest.json"
            if fallback.exists():
                fallback_manifest = _load_json(fallback)
                prepare_runs = fallback_manifest.get("runs") or fallback_manifest.get("prepare_runs") or []
                manifest["prepare_runs"] = sorted(prepare_runs, key=lambda item: item["row_id"])
        catalog = manifest.get("prepare_catalog") or []
        prepare_surface = manifest.get("prepare_surface") or {}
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
            "schema_name": "P30Step50OCompactSelectorHighFocusCompositionPreparePanelManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_50d_summary": _rel(args.source_50d_summary),
                "source_50g_summary": _rel(args.source_50g_summary),
                "source_50n_summary": _rel(args.source_50n_summary),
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
    post = _post_result(alignment_rows, high_focus_threshold)
    prepare_pass = sum(1 for row in prepare_runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in prepare_runs for item in row.get("command", []))
    checks = {
        "source_50n_loaded": source_50n.get("verdict")
        == "step50n_partial_neck_score_lift_with_selector_pool_loss_non_promoting",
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
            "50O found a no-probe row that reaches pre-event selector-field alignment before coupling. "
            "This passes the first prepare gate only; source/control specificity and post-event consequence remain deferred."
        )
    else:
        interpretation = (
            "50O did not find strict selector-field alignment in the compact-selector/high-focus composition panel. "
            f"It found {post['selector_pool_rows']} selector-pool rows, {post['joint_selector_rows']} strict joint-selector rows, "
            f"{post['high_field_focus_rows']} high-field-focus rows, and {post['weak_selector_high_focus_rows']} weak selector/high-focus rows. "
            "The result should be classified before any feedback validation."
        )
    next_step = (
        "If aligned candidates exist, Step 50P should audit source/control specificity before fixed-coupling validation. "
        "If not, Step 50P should classify whether the compact-selector/high-focus composition moved the coupled gate."
    )
    summary = {
        "schema_name": "P30Step50OCompactSelectorHighFocusCompositionPreparePanelSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50O",
        "phase_status": "completed_compact_selector_high_focus_composition_prepare_panel"
        if check_pass == len(checks)
        else "incomplete_compact_selector_high_focus_composition_prepare_panel",
        "promotion_status": "non_promoting_prepare_first_pilot",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50g_summary": _rel(args.source_50g_summary),
            "source_50n_summary": _rel(args.source_50n_summary),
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
    _write_json(ladder_path, {"schema_name": "P30Step50OClasses", "classes": CLASSES})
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
                "selector_pool_rows": post["selector_pool_rows"],
                "joint_selector_rows": post["joint_selector_rows"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "aligned_candidate_rows": post["aligned_candidate_rows"],
                "weak_selector_high_focus_rows": post["weak_selector_high_focus_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
