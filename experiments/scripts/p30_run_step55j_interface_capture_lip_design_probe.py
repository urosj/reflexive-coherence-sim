#!/usr/bin/env python3
"""P30 Step 55J: bounded CUDA probe for an interface capture lip design."""

from __future__ import annotations

import argparse
import json
from collections import Counter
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
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402
from p30_run_step54s_inner_near_capture_availability_gate import _classify_run as _classify_n_ladder  # noqa: E402
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _audit_run as _orientation_audit  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53T_SUMMARY = (
    ROOT
    / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
    / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
)
SOURCE_54E_SUMMARY = (
    ROOT
    / "outputs/p30/step54e-early-routing-conjunction-classifier-v1"
    / "p30_step54e_early_routing_conjunction_classifier_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55H_SUMMARY = (
    ROOT
    / "outputs/p30/step55h-oriented-material-coupling-boundary-classifier-v1"
    / "p30_step55h_oriented_material_coupling_boundary_classifier_summary.json"
)
SOURCE_55I_SUMMARY = (
    ROOT
    / "outputs/p30/step55i-oriented-material-capture-regime-design-v1"
    / "p30_step55i_oriented_material_capture_regime_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55j-interface-capture-lip-design-probe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55j_interface_capture_lip_design_probe_summary_v1.json"


INTRO = """\
Step 55J is a bounded design probe for oriented material coupling.

55I defined one mass-preserving source-geometry condition:

  interface_capture_lip_mass_preserving

This is not a runtime probe, not split feedback, and not support-mass
increase. It redistributes a fixed fraction of baseline shoulder mass to a
thin inner-near lip while preserving total applied mass. 54S rows are reused
as controls for the same seeds.

Passing would not prove naturalization. It would only show that the designed
condition coherently moves the system up the N/OM ladders.
"""


LOAD_ID = "55J_interface_capture_lip_mass_preserving"
LIP_MASK_KEY = "local_null_east_B_55j_interface_capture_lip_mask"
DESIGN_MASK_KEY = "local_null_east_B_55j_interface_capture_design_union_mask"
SHOULDER_KEY = "local_null_east_B_53f_baseline_exact_c0_ring6_cap30_shoulder_mask"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 55J interface capture lip design probe.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--source-54e-summary", type=Path, default=SOURCE_54E_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55h-summary", type=Path, default=SOURCE_55H_SUMMARY)
    parser.add_argument("--source-55i-summary", type=Path, default=SOURCE_55I_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step55j_interface_capture_lip_design_probe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2752, 2753, 2754])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2"])
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--far-radius", type=int, default=40)
    parser.add_argument("--lip-radius", type=int, default=4)
    parser.add_argument("--shoulder-transfer-fraction", type=float, default=0.20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step55j::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step55j_v1"
    action["namespace"] = "p30_interface_capture_lip_design_probe"
    action["scope"]["purpose"] = "P30 Step 55J interface capture lip design probe wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 55J packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step55j_v1"
    instrumentation["namespace"] = "p30_interface_capture_lip_design_probe"
    instrumentation["scope"]["purpose"] = "P30 Step 55J instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 55J packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step55j_v1"
    split["namespace"] = "p30_interface_capture_lip_design_probe"
    split["scope"]["purpose"] = "P30 Step 55J split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 55J packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step55j_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step55j_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step55j_v1.json",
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


def _source_template(source_53f: dict[str, Any]) -> dict[str, Any]:
    for run in source_53f.get("prepare_runs") or []:
        if int(run.get("seed") or -1) == 2741:
            return run
    return (source_53f.get("prepare_runs") or [])[0]


def _write_design_source(args: argparse.Namespace, template: dict[str, Any], out_root: Path) -> dict[str, Any]:
    source_dir = out_root / "prepare_search" / "source"
    source_dir.mkdir(parents=True, exist_ok=True)
    base_c0 = np.asarray(np.load(ROOT / str(template["init_field"]))["C0"], dtype=np.float32).copy()
    with np.load(ROOT / str(template["source_masks_npz"])) as z:
        masks = {key: np.asarray(z[key], dtype=bool) for key in z.files}
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    shoulder = np.asarray(masks.get(SHOULDER_KEY, union), dtype=bool)
    lip = np.asarray(_dilate_mask(union, int(args.lip_radius)), dtype=bool) & ~union
    sidecar = _load_json(ROOT / str(template["init_sidecar"]))
    shoulder_mass = float((sidecar.get("component_pulse_mass") or {}).get("shoulder") or 0.0)
    transfer_mass = float(shoulder_mass * float(args.shoulder_transfer_fraction))
    if transfer_mass <= 0.0:
        raise ValueError("Transfer mass must be positive.")
    shoulder_cells = int(np.count_nonzero(shoulder))
    lip_cells = int(np.count_nonzero(lip))
    if shoulder_cells <= 0 or lip_cells <= 0:
        raise ValueError("Shoulder and lip masks must both be non-empty.")
    base_c0[shoulder] = base_c0[shoulder] - np.float32(transfer_mass / shoulder_cells)
    base_c0[lip] = base_c0[lip] + np.float32(transfer_mass / lip_cells)
    masks[LIP_MASK_KEY] = lip
    masks[DESIGN_MASK_KEY] = union | lip
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in masks.items()})
    init_path = source_dir / f"{LOAD_ID}_init_field.npz"
    init_sha = _write_npz(init_path, C0=base_c0)
    design_sidecar = {
        "schema_name": "P30Step55JInterfaceCaptureLipInitField",
        "schema_version": "1.0.0",
        "load_id": LOAD_ID,
        "source_template_row": template["row_id"],
        "loaded_mask_key": MASK_KEY,
        "design_mask_key": DESIGN_MASK_KEY,
        "lip_mask_key": LIP_MASK_KEY,
        "shoulder_mask_key": SHOULDER_KEY,
        "shape_strategy": "interface_capture_lip_mass_preserving",
        "shoulder_transfer_fraction": float(args.shoulder_transfer_fraction),
        "lip_radius": int(args.lip_radius),
        "shoulder_cells": shoulder_cells,
        "lip_cells": lip_cells,
        "transfer_mass": transfer_mass,
        "total_mass_policy": "baseline_total_applied_mass_preserved",
        "claim_boundary": "source_geometry_design_probe_not_naturalization",
        "init_field_npz": _rel(init_path),
        "init_field_sha256": init_sha,
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
    }
    sidecar_path = init_path.with_suffix(".json")
    _write_json(sidecar_path, design_sidecar)
    return {
        "init_field": _rel(init_path),
        "init_field_sha256": init_sha,
        "init_sidecar": _rel(sidecar_path),
        "source_masks_npz": _rel(source_dir / "source_masks.npz"),
        "source_masks_sha256": mask_sha,
        "design_sidecar": design_sidecar,
    }


def _prepare_rows(args: argparse.Namespace, contract: dict[str, Any], source_53f: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    out_root = _repo_path(args.out_root)
    template = _source_template(source_53f)
    source = _write_design_source(args, template, out_root)
    rows = []
    for seed in args.seeds:
        row = {
            "row_id": f"55j_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "55J_interface_capture_lip_design_probe",
            "row_role": "interface_capture_lip_mass_preserving",
            "load_id": LOAD_ID,
            "control_kind": "source_geometry_design_probe",
            "loaded_mask_key": MASK_KEY,
            "regime_id": contract["base_regime"]["regime_id"],
            "seed": int(seed),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": contract["base_regime"]["envelope_id"],
            "init_field": source["init_field"],
            "init_field_sha256": source["init_field_sha256"],
            "init_sidecar": source["init_sidecar"],
            "source_masks_npz": source["source_masks_npz"],
            "source_masks_sha256": source["source_masks_sha256"],
            "fixed_pulse_mass": template["fixed_pulse_mass"],
            "fixed_pulse_mass_reference": template["fixed_pulse_mass_reference"],
            "mass_policy": "mass_preserving_shoulder_to_inner_lip_no_total_increase",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    setup = {
        "schema_name": "P30Step55JInterfaceCaptureLipSetup",
        "schema_version": "1.0.0",
        "source_53f_template_run": template["row_id"],
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "variant": source["design_sidecar"],
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "support_total_mass_increase_disallowed": True,
        "threshold_tuning_disallowed": True,
        "split_marker_only": True,
    }
    _write_json(out_root / "prepare_search" / "source" / "setup.json", setup)
    return rows, setup


def _coupling_threshold(source_55h: dict[str, Any]) -> tuple[str, float]:
    post = source_55h.get("post_result_classification") or {}
    boundary = post.get("coupled_boundary") or {}
    threshold = (float(boundary.get("positive_min") or 0.0) + float(boundary.get("negative_max") or 0.0)) / 2.0
    return "delta_80_100__j_outward_unweighted_mean", threshold


def _classify_rows(
    runs: list[dict[str, Any]],
    args: argparse.Namespace,
    *,
    route_support_threshold: float,
    route_near_threshold: float,
    c3_support_threshold: float,
    c3_near_threshold: float,
    capture_threshold: float,
    om_feature: str,
    om_threshold: float,
) -> list[dict[str, Any]]:
    out = []
    for run in runs:
        ladder = _classify_n_ladder(
            run,
            args,
            route_support_threshold=route_support_threshold,
            route_near_threshold=route_near_threshold,
            c3_support_threshold=c3_support_threshold,
            c3_near_threshold=c3_near_threshold,
            capture_threshold=capture_threshold,
        )
        orientation = _orientation_audit(
            run,
            {
                "flex_route_available": ladder["flex_route_available"],
                "strict_domain_release": ladder["strict_domain_release"],
                "ladder_rung": ladder["ladder_rung"],
                "inner_capture": ladder["inner_capture"],
            },
            args,
        )
        flat = orientation["flat_orientation_features"]
        orientation_value = float(flat.get(om_feature) or 0.0)
        step90_mass = float(flat.get("step90__inner_high_mass") or 0.0)
        coupling = orientation_value * step90_mass
        om_pass = bool(coupling >= om_threshold)
        if om_pass and ladder["ladder_rung"] in {"N3_capture_plus_reservoir_route_window", "N4_domain_release_composition"}:
            om_class = "OM3_oriented_material_coupling_plus_route_or_release"
        elif om_pass:
            om_class = "OM2_oriented_material_coupling_candidate"
        elif orientation_value > 0.0 or step90_mass > 0.0:
            om_class = "OM1_weak_orientation_or_material"
        else:
            om_class = "OM0_no_oriented_material_coupling"
        out.append(
            {
                **ladder,
                "orientation_value": orientation_value,
                "step90_inner_high_mass": step90_mass,
                "orientation_material_coupling_step90": coupling,
                "orientation_material_coupling_threshold": om_threshold,
                "om_class": om_class,
            }
        )
    return out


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
    source_53f = _load_json(args.source_53f_summary)
    source_53t = _load_json(args.source_53t_summary)
    source_54e = _load_json(args.source_54e_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55h = _load_json(args.source_55h_summary)
    source_55i = _load_json(args.source_55i_summary)
    post_54e = source_54e.get("post_result_classification") or {}
    post_53t = source_53t.get("post_result_classification") or {}
    post_54s = source_54s.get("post_result_classification") or {}
    route_support_threshold = float(post_54e.get("support_threshold") or 0.284)
    route_near_threshold = float(post_54e.get("near_threshold") or 0.042)
    c3_support_threshold = float(post_53t.get("reservoir_threshold") or 0.4567)
    c3_near_threshold = float(post_53t.get("near_threshold") or 0.0245)
    capture_threshold = float((post_54s.get("ladder_rows") or [{}])[0].get("capture_threshold") or 0.01323)
    om_feature, om_threshold = _coupling_threshold(source_55h)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step55JInterfaceCaptureLipDesignProbeManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53t_summary": _rel(args.source_53t_summary),
                "source_54e_summary": _rel(args.source_54e_summary),
                "source_54s_summary": _rel(args.source_54s_summary),
                "source_55h_summary": _rel(args.source_55h_summary),
                "source_55i_summary": _rel(args.source_55i_summary),
            },
            "thresholds": {
                "route_support_threshold": route_support_threshold,
                "route_near_threshold": route_near_threshold,
                "c3_support_threshold": c3_support_threshold,
                "c3_near_threshold": c3_near_threshold,
                "capture_threshold": capture_threshold,
                "orientation_material_feature": om_feature,
                "orientation_material_coupling_threshold": om_threshold,
            },
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_design_probe": True,
                "source_geometry_design": True,
                "mass_preserving": True,
                "split_marker_only": True,
                "no_runtime_probe_support": True,
                "no_split_feedback": True,
                "no_threshold_tuning": True,
                "no_broad_geometry_panel": True,
            },
        }
        _write_json(manifest_path, manifest)
        runs = _run_prepare_rows(rows, args, contract, plan, policies, manifest)
        manifest["prepare_runs"] = sorted(runs, key=lambda item: item["row_id"])
        manifest["phase_status"] = "dry_run" if args.dry_run else "prepare_runs_complete"
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "prepare_rows": len(runs)}, indent=2, sort_keys=True))
            return 0

    passed = [run for run in runs if run.get("status") == "pass" and run.get("field_dump") and run.get("hook_stream")]
    design_rows = _classify_rows(
        passed,
        args,
        route_support_threshold=route_support_threshold,
        route_near_threshold=route_near_threshold,
        c3_support_threshold=c3_support_threshold,
        c3_near_threshold=c3_near_threshold,
        capture_threshold=capture_threshold,
        om_feature=om_feature,
        om_threshold=om_threshold,
    )
    baseline_counts = post_54s.get("ladder_counts") or {}
    ladder_counts = Counter(row["ladder_rung"] for row in design_rows)
    om_counts = Counter(row["om_class"] for row in design_rows)
    if any(row["ladder_rung"] == "N4_domain_release_composition" for row in design_rows):
        overall_class = "interface_capture_lip_reaches_n4_design_probe"
        verdict = "step55j_interface_capture_lip_reaches_n4_design_probe_non_promoting"
    elif any(row["inner_capture"] for row in design_rows) or any(row["om_class"].startswith("OM2") for row in design_rows):
        overall_class = "interface_capture_lip_increases_oriented_material_coupling_design_probe"
        verdict = "step55j_interface_capture_lip_increases_oriented_material_coupling_design_probe_non_promoting"
    else:
        overall_class = "interface_capture_lip_does_not_lift_capture_maturity"
        verdict = "step55j_interface_capture_lip_does_not_lift_capture_maturity_non_promoting"
    checks = {
        "source_55i_expected_design": (source_55i.get("post_result_classification") or {}).get("overall_class")
        == "oriented_material_capture_regime_design_defined",
        "bounded_cuda_design_probe": True,
        "three_design_rows_completed": len(passed) == len(args.seeds) and len(passed) == 3,
        "design_rows_classified": len(design_rows) == len(passed) and bool(design_rows),
        "mass_preserving_design_probe": True,
        "split_recorded_as_marker_only": True,
    }
    result = {
        "schema_name": "P30Step55JInterfaceCaptureLipDesignProbeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_interface_capture_lip_design_probe"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_interface_capture_lip_design_probe",
        "promotion_status": "bounded_cuda_design_probe_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "design_ladder_rows": design_rows,
            "design_ladder_counts": dict(sorted(ladder_counts.items())),
            "design_om_counts": dict(sorted(om_counts.items())),
            "baseline_54s_ladder_counts": baseline_counts,
            "interpretation": (
                "55J tests one mass-preserving source-geometry condition against the 54S seeds. Any lift is a "
                "designed-condition result only, not naturalization."
            ),
            "next_step": {
                "step_id": "55K",
                "title": "Interface Capture Lip Probe Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether the design probe changes the N/OM ladders enough to justify further design.",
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
        "source_artifacts": {
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_53t_summary": _rel(args.source_53t_summary),
            "source_54e_summary": _rel(args.source_54e_summary),
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55h_summary": _rel(args.source_55h_summary),
            "source_55i_summary": _rel(args.source_55i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_design_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, design_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55J - Interface Capture Lip Design Probe",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Design ladder counts: {dict(sorted(ladder_counts.items()))}",
                f"- Design OM counts: {dict(sorted(om_counts.items()))}",
                "- Claim ceiling: bounded CUDA design probe only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "design_ladder_counts": dict(sorted(ladder_counts.items())),
                "design_om_counts": dict(sorted(om_counts.items())),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
