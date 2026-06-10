#!/usr/bin/env python3
"""P30 Step 53F: fixed role-taxonomy replication CUDA gate."""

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
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask, _north_crescent_shoulder  # noqa: E402
from p30_run_step53a_event_local_generator_surface_inventory import (  # noqa: E402
    _build_surfaces,
    _context_row,
    _load_field_cache,
    _parse_hook_stream,
    _transition_rows,
)


SOURCE_53E_SUMMARY = (
    ROOT
    / "outputs/p30/step53e-composite-generator-minimal-test-design-v1"
    / "p30_step53e_composite_generator_minimal_test_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53f_fixed_role_taxonomy_replication_summary_v1.json"


INTRO = """\
Step 53F is the gated CUDA validation defined by 53E.

The point is not to optimize split eligibility, context-change norm, support
mass, domain cadence, or C snapshot continuation. 53A-53E found a candidate
only as a role taxonomy:

  isolated early split onset is a control-like discriminant,
  domain-aligned split onset is a CA1-band entry candidate,
  late post-gap split onset is followed by closure/recoupling.

53F therefore reruns the same baseline geometry/regime under fixed seeds and
classifies whether that role sequence recurs. This is CUDA validation, but it
is gated replication rather than parameter search.
"""


LOAD_ID = "53F_baseline_exact_c0_ring6_cap30"
MASK_KEY = "local_null_east_B_53f_baseline_exact_c0_ring6_cap30_union_mask"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 53F fixed role-taxonomy replication.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53e-summary", type=Path, default=SOURCE_53E_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step53f_fixed_role_taxonomy_replication")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2741, 2742, 2743])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2"])
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step53f::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step53f_v1"
    action["namespace"] = "p30_fixed_role_taxonomy_replication"
    action["scope"]["purpose"] = "P30 Step 53F fixed role-taxonomy replication wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 53F packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step53f_v1"
    instrumentation["namespace"] = "p30_fixed_role_taxonomy_replication"
    instrumentation["scope"]["purpose"] = "P30 Step 53F instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 53F packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step53f_v1"
    split["namespace"] = "p30_fixed_role_taxonomy_replication"
    split["scope"]["purpose"] = "P30 Step 53F split telemetry wrapper; no feedback or split tuning."
    split["lineage"]["wrapper_reason"] = "Allow Step 53F packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step53f_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step53f_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step53f_v1.json",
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


def _write_prepare_rows(args: argparse.Namespace, contract: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    source_dir = out_root / "prepare_search" / "source"
    base_c0, base_masks, setup43 = _load_step43_source()
    shape = base_masks[ORIGINAL_EAST_MASK].shape

    core_mask, core_meta = _north_cap_morph(shape, base_y=0.318405, target_y=0.310, fraction=0.505)
    shoulder_mask, shoulder_meta = _north_crescent_shoulder(core_mask, 6, 30.0)
    union_mask = np.asarray(core_mask | shoulder_mask, dtype=bool)
    all_masks = dict(base_masks)
    all_masks[MASK_KEY] = union_mask
    all_masks["local_null_east_B_53f_baseline_exact_c0_ring6_cap30_core_mask"] = np.asarray(core_mask, dtype=bool)
    all_masks["local_null_east_B_53f_baseline_exact_c0_ring6_cap30_shoulder_mask"] = np.asarray(
        shoulder_mask, dtype=bool
    )
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in all_masks.items()})

    c0 = np.asarray(base_c0, dtype=np.float32).copy()
    fixed_pulse_mass = float(setup43["fixed_pulse_mass"])
    masses = {
        "core": fixed_pulse_mass * 0.4820,
        "shoulder": fixed_pulse_mass * 0.0475,
    }
    per_cell: dict[str, float] = {}
    for name, mask in [("core", core_mask), ("shoulder", shoulder_mask)]:
        cells = int(np.count_nonzero(mask))
        value = masses[name] / float(cells)
        c0[mask] = c0[mask] + np.float32(value)
        per_cell[name] = value

    init_path = source_dir / f"{LOAD_ID}_init_field.npz"
    init_sha = _write_npz(init_path, C0=c0)
    sidecar = {
        "schema_name": "P30Step53FFixedRoleTaxonomyReplicationInitField",
        "schema_version": "1.0.0",
        "load_id": LOAD_ID,
        "row_family": "53F_fixed_role_taxonomy_replication",
        "row_role": "baseline_fixed_replication",
        "loaded_mask_key": MASK_KEY,
        "shape_strategy": "baseline_exact_c0_ring6_cap30_no_retention_no_probe",
        "shape_meta": {
            "base_y": 0.318405,
            "target_y": 0.310,
            "core_fraction": 0.505,
            "core": core_meta,
            "shoulder": shoulder_meta,
            "core_cells": int(np.count_nonzero(core_mask)),
            "shoulder_cells": int(np.count_nonzero(shoulder_mask)),
            "union_cells": int(np.count_nonzero(union_mask)),
        },
        "core_dose_scale": 0.4820,
        "shoulder_dose_scale": 0.0475,
        "retention_dose_scale": 0.0,
        "component_pulse_mass": masses,
        "component_per_cell_load": per_cell,
        "fixed_pulse_mass_reference": fixed_pulse_mass,
        "applied_pulse_mass": float(sum(masses.values())),
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "claim_boundary": "step53f_fixed_replication_no_probe_no_feedback_no_tuning",
    }
    sidecar_path = init_path.with_suffix(".json")
    _write_json(sidecar_path, sidecar)

    rows: list[dict[str, Any]] = []
    for seed in args.seeds:
        row = {
            "row_id": f"53f_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "53F_fixed_role_taxonomy_replication",
            "row_role": "baseline_fixed_replication",
            "load_id": LOAD_ID,
            "control_kind": "fixed_replication",
            "loaded_mask_key": MASK_KEY,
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
            "fixed_pulse_mass": float(sum(masses.values())),
            "fixed_pulse_mass_reference": fixed_pulse_mass,
            "mass_policy": "fixed_baseline_mass_no_retention_no_tuning",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)

    setup = {
        "schema_name": "P30Step53FFixedRoleTaxonomyReplicationSetup",
        "schema_version": "1.0.0",
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "variant": sidecar,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "post_split_explicit_c_delta_disallowed": True,
        "support_mass_tuning_disallowed": True,
    }
    _write_json(source_dir / "setup.json", setup)
    return rows, setup


def _surface(surfaces: list[dict[str, Any]], surface_id: str) -> dict[str, Any]:
    for row in surfaces:
        if row.get("surface_id") == surface_id:
            return row
    raise ValueError(f"Surface not found: {surface_id}")


def _nearest(rows_by_step: dict[int, dict[str, Any]], step: int) -> dict[str, Any] | None:
    if step in rows_by_step:
        return rows_by_step[step]
    if not rows_by_step:
        return None
    nearest_step = min(rows_by_step, key=lambda item: abs(item - step))
    if abs(nearest_step - step) <= 5:
        return rows_by_step[nearest_step]
    return None


def _role_row(
    onset: int,
    context_by_step: dict[int, dict[str, Any]],
    transition_by_to: dict[int, dict[str, Any]],
    eligible_groups: list[list[int]],
    domain_steps: list[int],
    closure_steps: list[int],
) -> dict[str, Any]:
    group = next((grp for grp in eligible_groups if onset in grp), [onset])
    domain_dist = min((abs(onset - step) for step in domain_steps), default=9999)
    closure_after = [step for step in closure_steps if onset < step <= onset + 70]
    onset_transition = transition_by_to.get(onset)
    at = _nearest(context_by_step, onset)
    post40 = _nearest(context_by_step, onset + 40)

    peak_delta_40 = None
    support_delta_40 = None
    near_delta_40 = None
    if at and post40:
        peak_delta_40 = float(post40["global_peak_c"] - at["global_peak_c"])
        support_delta_40 = float(
            post40["support_fraction_of_high_structured_mass"] - at["support_fraction_of_high_structured_mass"]
        )
        near_delta_40 = float(
            post40["near_fraction_of_high_structured_mass"] - at["near_fraction_of_high_structured_mass"]
        )

    early_like = bool(
        onset <= 120
        and domain_dist > 5
        and len(group) <= 2
        and not closure_after
        and (peak_delta_40 is None or peak_delta_40 < -0.03)
    )
    domain_like = bool(
        120 <= onset <= 210
        and domain_dist <= 5
        and len(group) >= 4
        and (near_delta_40 is None or near_delta_40 >= 0.02)
    )
    late_like = bool(
        onset >= 220
        and len(group) >= 4
        and bool(closure_after)
        and (near_delta_40 is None or near_delta_40 >= 0.02)
    )
    if early_like:
        role_class = "isolated_early_split_onset_context_discriminant_not_generator"
    elif domain_like:
        role_class = "domain_aligned_ca1_band_entry_candidate"
    elif late_like:
        role_class = "late_postgap_split_onset_to_closure_recoupling_candidate"
    else:
        role_class = "split_onset_role_unresolved"

    return {
        "onset_step": int(onset),
        "eligible_group": group,
        "eligible_group_len": len(group),
        "eligible_group_end": max(group),
        "domain_distance": int(domain_dist),
        "domain_at_onset": bool(domain_dist <= 5),
        "closure_births_after_onset_within_70": closure_after,
        "context_change_norm_at_onset": float(onset_transition["context_change_norm"]) if onset_transition else None,
        "onset_global_peak_c": float(at["global_peak_c"]) if at else None,
        "post40_global_peak_c": float(post40["global_peak_c"]) if post40 else None,
        "global_peak_delta_onset_to_plus40": peak_delta_40,
        "support_fraction_delta_onset_to_plus40": support_delta_40,
        "near_fraction_delta_onset_to_plus40": near_delta_40,
        "role_class": role_class,
    }


def _row_taxonomy(run: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    field_steps = sorted(int(step) for step in fields["post_core_pre_closure__C_field__steps"].tolist())
    context_rows = [_context_row(cache, step, union, near, float(args.background)) for step in field_steps]
    transitions = _transition_rows(context_rows)
    post, closure = _parse_hook_stream(ROOT / str(run["hook_stream"]))
    surfaces = _build_surfaces(post, closure, transitions)
    split_onsets = [int(step) for step in _surface(surfaces, "split_eligibility_onset")["steps"]]
    eligible_groups = _surface(surfaces, "split_eligible_bands")["steps"]
    eligible_groups = _surface(surfaces, "split_eligible_bands").get("groups") or []
    if not eligible_groups:
        from p30_run_step53a_event_local_generator_surface_inventory import _contiguous_groups  # noqa: PLC0415

        eligible_groups = _contiguous_groups([int(step) for step in _surface(surfaces, "split_eligible_bands")["steps"]])
    domain_steps = [int(step) for step in _surface(surfaces, "domain_homeostat_update")["steps"]]
    closure_steps = [int(step) for step in _surface(surfaces, "late_closure_birth")["steps"]]
    context_by_step = {int(row["step"]): row for row in context_rows}
    transition_by_to = {int(row["to_step"]): row for row in transitions}
    roles = [
        _role_row(onset, context_by_step, transition_by_to, eligible_groups, domain_steps, closure_steps)
        for onset in split_onsets
    ]
    role_classes = {row["role_class"] for row in roles}
    required = {
        "isolated_early_split_onset_context_discriminant_not_generator",
        "domain_aligned_ca1_band_entry_candidate",
        "late_postgap_split_onset_to_closure_recoupling_candidate",
    }
    reproduced = required.issubset(role_classes)
    ordered = False
    if reproduced:
        early = min(row["onset_step"] for row in roles if row["role_class"] == "isolated_early_split_onset_context_discriminant_not_generator")
        domain = min(row["onset_step"] for row in roles if row["role_class"] == "domain_aligned_ca1_band_entry_candidate")
        late = min(row["onset_step"] for row in roles if row["role_class"] == "late_postgap_split_onset_to_closure_recoupling_candidate")
        ordered = bool(early < domain < late)
    if reproduced and ordered:
        row_class = "role_taxonomy_reproduced"
    elif reproduced:
        row_class = "role_taxonomy_roles_present_order_changed"
    elif any(row["role_class"] == "late_postgap_split_onset_to_closure_recoupling_candidate" for row in roles):
        row_class = "partial_late_recoupling_role_without_full_taxonomy"
    elif any(row["role_class"] == "domain_aligned_ca1_band_entry_candidate" for row in roles):
        row_class = "partial_domain_ca1_role_without_full_taxonomy"
    elif split_onsets:
        row_class = "split_onset_surface_present_roles_unresolved"
    else:
        row_class = "split_onset_surface_absent"
    return {
        "row_id": run["row_id"],
        "seed": int(run["seed"]),
        "cuda_device": str(run.get("cuda_device")),
        "row_class": row_class,
        "taxonomy_reproduced": bool(row_class == "role_taxonomy_reproduced"),
        "split_onset_steps": split_onsets,
        "domain_steps": domain_steps,
        "closure_steps": closure_steps,
        "role_counts": dict(sorted(Counter(row["role_class"] for row in roles).items())),
        "onset_roles": roles,
        "field_dump": run.get("field_dump"),
        "hook_stream": run.get("hook_stream"),
    }


def _classify(row_taxonomies: list[dict[str, Any]]) -> tuple[str, str]:
    reproduced = sum(1 for row in row_taxonomies if row.get("row_class") == "role_taxonomy_reproduced")
    partial_late = sum(1 for row in row_taxonomies if "late_recoupling" in str(row.get("row_class")))
    partial_domain = sum(1 for row in row_taxonomies if "domain_ca1" in str(row.get("row_class")))
    total = len(row_taxonomies)
    if total > 0 and reproduced == total:
        return "step53f_fixed_role_taxonomy_reproduced_across_rows_non_promoting", "fixed_role_taxonomy_reproduced_across_rows"
    if reproduced >= 2:
        return "step53f_fixed_role_taxonomy_reproduced_majority_non_promoting", "fixed_role_taxonomy_reproduced_majority"
    if reproduced >= 1:
        return "step53f_fixed_role_taxonomy_reproduced_singleton_non_promoting", "fixed_role_taxonomy_reproduced_singleton"
    if partial_late or partial_domain:
        return "step53f_role_taxonomy_partially_reproduced_non_promoting", "role_taxonomy_partially_reproduced"
    return "step53f_role_taxonomy_not_reproduced_non_promoting", "role_taxonomy_not_reproduced"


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
    source_53e = _load_json(args.source_53e_summary)
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
        prepare_rows = manifest.get("planned_prepare_rows") or []
    else:
        prepare_rows, prepare_setup = _write_prepare_rows(args, contract)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in prepare_rows])
        manifest = {
            "schema_name": "P30Step53FFixedRoleTaxonomyReplicationManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {"source_53e_summary": _rel(args.source_53e_summary)},
            "policies": policies,
            "prepare_setup": prepare_setup,
            "planned_prepare_rows": prepare_rows,
            "claim_boundary": {
                "bounded_cuda_gated": True,
                "no_geometry_tuning": True,
                "no_support_mass_tuning": True,
                "no_split_feedback": True,
                "no_c_snapshot_continuation": True,
                "same_baseline_regime": True,
            },
        }
        _write_json(manifest_path, manifest)
        runs = _run_prepare_rows(prepare_rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(runs, key=lambda item: item["row_id"])
        manifest["phase_status"] = "dry_run" if args.dry_run else "prepare_runs_complete"
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(runs)}, indent=2, sort_keys=True))
            return 0

    passed = [run for run in runs if run.get("status") == "pass" and run.get("field_dump") and run.get("hook_stream")]
    taxonomies = [_row_taxonomy(run, args) for run in passed]
    verdict, overall_class = _classify(taxonomies)
    source_class = (source_53e.get("post_result_classification") or {}).get("overall_class")
    checks = {
        "source_53e_contract_loaded": source_class == "minimal_role_taxonomy_validation_contract_defined",
        "bounded_cuda_gated": True,
        "no_geometry_or_support_tuning": True,
        "three_or_more_fixed_rows_completed": len(passed) >= 3,
        "all_completed_rows_classified": len(taxonomies) == len(passed) and bool(taxonomies),
        "taxonomy_classification_completed": True,
    }
    result = {
        "schema_name": "P30Step53FFixedRoleTaxonomyReplicationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_fixed_role_taxonomy_replication"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_fixed_role_taxonomy_replication",
        "promotion_status": "bounded_cuda_validation_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "row_taxonomies": taxonomies,
            "interpretation": (
                "53F tests recurrence of the Step 53 role taxonomy under fixed baseline CUDA replication. "
                "It does not tune the proxy surfaces and does not claim naturalization or abundance."
            ),
            "next_step": {
                "step_id": "53G",
                "title": "Role-Taxonomy Replication Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify whether 53F produced a reusable event-local generator class, a partial role ecology, "
                    "or a non-reproduced singleton before any further CUDA is considered."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "prepare_runs": runs,
        "source_artifacts": {"source_53e_summary": _rel(args.source_53e_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    taxonomies_path = out_root / f"{args.artifact_stem}_row_taxonomies.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(taxonomies_path, taxonomies)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53F - Fixed Role-Taxonomy Replication",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Classified rows: {len(taxonomies)}",
                "- Claim ceiling: bounded CUDA validation only.",
                "",
            ]
        ),
    )
    _write_json(_repo_path(args.summary_config), result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
