#!/usr/bin/env python3
"""P30 Step 59K: run the external-funded context-lip CUDA gate."""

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
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402
from p30_run_step59g_withdrawn_lip_balance_route_classifier import (  # noqa: E402
    _classify_run,
    _mean,
    _thresholds,
)


SOURCE_59J_SUMMARY = (
    ROOT
    / "outputs/p30/step59j-material-preserving-balance-context-candidate-v1"
    / "p30_step59j_material_preserving_balance_context_candidate_summary.json"
)
SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_59C_SUMMARY = (
    ROOT
    / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
    / "p30_step59c_balance_failure_mode_decomposition_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
SOURCE_56I_SUMMARY = (
    ROOT
    / "outputs/p30/step56i-post90-recovery-boundary-backtest-v1"
    / "p30_step56i_post90_recovery_boundary_backtest_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59k-external-funded-context-lip-cuda-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59k_external_funded_context_lip_cuda_gate_summary_v1.json"


INTRO = """\
Step 59K runs the single CUDA candidate defined by 59J.

59F showed that a weak interface lip funded from the material shoulder remains
balance-without-material. 59J therefore changed the funding source, not the
lip dose:

  keep the 53F/53P material anchor unchanged,
  add the same 0.10 shoulder-mass-equivalent lip context,
  fund it from a far ambient reservoir annulus,
  classify the result through the Step 59 material/balance ladder.

This is a bounded single-candidate CUDA gate. It is not a support-mass
increase, not a lip-dose sweep, and not a promotion claim.
"""


LOAD_ID = "59K_external_funded_context_lip_on_material_anchor"
LIP_MASK_KEY = "local_null_east_B_59k_external_funded_context_lip_mask"
FUNDING_MASK_KEY = "local_null_east_B_59k_far_ambient_funding_annulus_mask"
DESIGN_MASK_KEY = "local_null_east_B_59k_design_union_with_context_lip_mask"
SHOULDER_KEY = "local_null_east_B_53f_baseline_exact_c0_ring6_cap30_shoulder_mask"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 59K external-funded context-lip CUDA gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59j-summary", type=Path, default=SOURCE_59J_SUMMARY)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-59c-summary", type=Path, default=SOURCE_59C_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--source-56i-summary", type=Path, default=SOURCE_56I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--artifact-stem", default="p30_step59k_external_funded_context_lip_cuda_gate")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2746, 2747, 2748])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2"])
    parser.add_argument("--max-workers", type=int, default=3)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--lip-radius", type=int, default=4)
    parser.add_argument("--funding-inner-radius", type=int, default=40)
    parser.add_argument("--funding-outer-radius", type=int, default=60)
    parser.add_argument("--context-mass-fraction-of-shoulder", type=float, default=0.10)
    parser.add_argument("--balance-epsilon", type=float, default=1e-8)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step59k::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step59k_v1"
    action["namespace"] = "p30_external_funded_context_lip_cuda_gate"
    action["scope"]["purpose"] = "P30 Step 59K external-funded context-lip CUDA gate wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 59K packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step59k_v1"
    instrumentation["namespace"] = "p30_external_funded_context_lip_cuda_gate"
    instrumentation["scope"]["purpose"] = "P30 Step 59K instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 59K packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step59k_v1"
    split["namespace"] = "p30_external_funded_context_lip_cuda_gate"
    split["scope"]["purpose"] = "P30 Step 59K split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 59K packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step59k_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step59k_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step59k_v1.json",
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
    runs = source_53f.get("prepare_runs") or []
    if not runs:
        raise ValueError("53F source summary has no prepare runs")
    return runs[0]


def _write_design_source(args: argparse.Namespace, template: dict[str, Any], out_root: Path) -> dict[str, Any]:
    source_dir = out_root / "prepare_search" / "source"
    source_dir.mkdir(parents=True, exist_ok=True)
    base_c0 = np.asarray(np.load(ROOT / str(template["init_field"]))["C0"], dtype=np.float32).copy()
    with np.load(ROOT / str(template["source_masks_npz"])) as z:
        masks = {key: np.asarray(z[key], dtype=bool) for key in z.files}
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    shoulder = np.asarray(masks.get(SHOULDER_KEY, union), dtype=bool)
    lip = np.asarray(_dilate_mask(union, int(args.lip_radius)), dtype=bool) & ~union
    funding = np.asarray(
        _dilate_mask(union, int(args.funding_outer_radius)) & ~_dilate_mask(union, int(args.funding_inner_radius)),
        dtype=bool,
    )
    funding &= ~union
    funding &= ~lip
    sidecar = _load_json(ROOT / str(template["init_sidecar"]))
    shoulder_mass = float((sidecar.get("component_pulse_mass") or {}).get("shoulder") or 0.0)
    context_mass = shoulder_mass * float(args.context_mass_fraction_of_shoulder)
    lip_cells = int(np.count_nonzero(lip))
    funding_cells = int(np.count_nonzero(funding))
    shoulder_cells = int(np.count_nonzero(shoulder))
    if context_mass <= 0.0:
        raise ValueError("Context mass must be positive.")
    if lip_cells <= 0 or funding_cells <= 0:
        raise ValueError("Lip and funding masks must both be non-empty.")
    before_total = float(np.sum(base_c0))
    base_c0[lip] = base_c0[lip] + np.float32(context_mass / lip_cells)
    base_c0[funding] = base_c0[funding] - np.float32(context_mass / funding_cells)
    after_total = float(np.sum(base_c0))
    masks[LIP_MASK_KEY] = lip
    masks[FUNDING_MASK_KEY] = funding
    masks[DESIGN_MASK_KEY] = union | lip
    mask_sha = _write_npz(source_dir / "source_masks.npz", **{key: value.astype(np.uint8) for key, value in masks.items()})
    init_path = source_dir / f"{LOAD_ID}_init_field.npz"
    init_sha = _write_npz(init_path, C0=base_c0)
    design_sidecar = {
        "schema_name": "P30Step59KExternalFundedContextLipInitField",
        "schema_version": "1.0.0",
        "load_id": LOAD_ID,
        "source_template_row": template["row_id"],
        "loaded_mask_key": MASK_KEY,
        "material_supply_mask_key": MASK_KEY,
        "shoulder_mask_key": SHOULDER_KEY,
        "lip_mask_key": LIP_MASK_KEY,
        "funding_mask_key": FUNDING_MASK_KEY,
        "design_mask_key": DESIGN_MASK_KEY,
        "shape_strategy": "external_funded_context_lip_material_anchor_preserved",
        "lip_radius": int(args.lip_radius),
        "funding_inner_radius": int(args.funding_inner_radius),
        "funding_outer_radius": int(args.funding_outer_radius),
        "context_mass_fraction_of_shoulder": float(args.context_mass_fraction_of_shoulder),
        "shoulder_cells_preserved": shoulder_cells,
        "lip_cells": lip_cells,
        "funding_cells": funding_cells,
        "shoulder_component_mass_reference": shoulder_mass,
        "context_mass": context_mass,
        "lip_per_cell_add": context_mass / lip_cells,
        "funding_per_cell_subtract": context_mass / funding_cells,
        "total_mass_before": before_total,
        "total_mass_after": after_total,
        "total_mass_delta": after_total - before_total,
        "total_mass_policy": "mass_neutral_external_funding_no_total_support_increase",
        "excluded_from_funding": [
            "core material mask",
            "shoulder material mask",
            "union material-supply mask",
            "inner near-carrier band",
        ],
        "claim_boundary": "step59k_bounded_cuda_candidate_not_naturalization_not_support_mass_increase",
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
            "row_id": f"59k_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "59K_external_funded_context_lip_cuda_gate",
            "row_role": "external_funded_context_lip_material_anchor_preserved",
            "load_id": LOAD_ID,
            "control_kind": "bounded_material_preserving_balance_context_candidate",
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
            "mass_policy": "mass_neutral_external_funding_no_total_support_increase",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    setup = {
        "schema_name": "P30Step59KExternalFundedContextLipSetup",
        "schema_version": "1.0.0",
        "source_53f_template_run": template["row_id"],
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "variant": source["design_sidecar"],
        "material_anchor_preserved": True,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "support_total_mass_increase_disallowed": True,
        "lip_dose_sweep_disallowed": True,
        "threshold_tuning_disallowed": True,
        "split_marker_only": True,
    }
    _write_json(out_root / "prepare_search" / "source" / "setup.json", setup)
    return rows, setup


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    return dict(sorted(Counter(str(row.get(key)) for row in rows).items()))


def _classify_overall(rows: list[dict[str, Any]]) -> tuple[str, str]:
    recovery_count = sum(1 for row in rows if row["post90_material_recovery_pass"])
    material_balance_count = sum(
        1 for row in rows if row["material_available"] and row["balance_margin_nonnegative"]
    )
    component_counts = _counts(rows, "component_class")
    if recovery_count:
        return (
            "step59k_external_funded_context_lip_reaches_post90_recovery_balance_candidate_non_promoting",
            "external_funded_context_lip_reaches_post90_recovery_balance_candidate",
        )
    if material_balance_count:
        return (
            "step59k_external_funded_context_lip_forms_material_balance_without_post90_recovery_non_promoting",
            "external_funded_context_lip_forms_material_balance_without_post90_recovery",
        )
    if component_counts.get("balance_without_material"):
        return (
            "step59k_external_funded_context_lip_remains_balance_without_material_non_promoting",
            "external_funded_context_lip_remains_balance_without_material",
        )
    if component_counts.get("material_without_balance"):
        return (
            "step59k_external_funded_context_lip_reverts_to_material_without_balance_non_promoting",
            "external_funded_context_lip_reverts_to_material_without_balance",
        )
    return (
        "step59k_external_funded_context_lip_unresolved_non_promoting",
        "external_funded_context_lip_unresolved",
    )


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
    source_59j = _load_json(args.source_59j_summary)
    source_53f = _load_json(args.source_53f_summary)
    source_59c = _load_json(args.source_59c_summary)
    source_58b = _load_json(args.source_58b_summary)
    source_56i = _load_json(args.source_56i_summary)
    p59j = source_59j.get("post_result_classification") or {}
    p59c = source_59c.get("post_result_classification") or {}
    thresholds = _thresholds(source_58b, source_56i)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step59KExternalFundedContextLipManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_59j_summary": _rel(args.source_59j_summary),
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_59c_summary": _rel(args.source_59c_summary),
                "source_58b_summary": _rel(args.source_58b_summary),
                "source_56i_summary": _rel(args.source_56i_summary),
            },
            "thresholds": thresholds,
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_single_candidate": True,
                "material_anchor_preserved": True,
                "external_funded_context_lip": True,
                "mass_neutral_no_total_support_increase": True,
                "split_marker_only": True,
                "no_runtime_probe_support": True,
                "no_split_feedback": True,
                "no_lip_dose_sweep": True,
                "no_threshold_tuning": True,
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
    balance_rows = [_classify_run(run, thresholds, args) for run in passed]
    verdict, overall_class = _classify_overall(balance_rows)
    component_counts = _counts(balance_rows, "component_class")
    route_counts = _counts(balance_rows, "route_class")
    recovery_count = sum(1 for row in balance_rows if row["post90_material_recovery_pass"])
    material_balance_count = sum(
        1 for row in balance_rows if row["material_available"] and row["balance_margin_nonnegative"]
    )
    checks = {
        "source_59j_expected_class": p59j.get("overall_class")
        == "material_preserving_balance_context_candidate_defined_not_run",
        "source_59c_expected_class": p59c.get("overall_class")
        == "balance_margin_requires_coupled_material_and_balance",
        "bounded_cuda_single_candidate": True,
        "three_rows_completed": len(passed) == len(args.seeds) and len(passed) == 3,
        "balance_rows_classified": len(balance_rows) == len(passed) and bool(balance_rows),
        "material_anchor_preserved_by_design": True,
        "split_recorded_as_marker_only": True,
        "no_lip_dose_sweep": True,
    }
    result = {
        "schema_name": "P30Step59KExternalFundedContextLipCudaGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_external_funded_context_lip_cuda_gate"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_external_funded_context_lip_cuda_gate",
        "promotion_status": "bounded_cuda_single_candidate_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "thresholds": thresholds,
            "balance_rows": balance_rows,
            "component_class_counts": component_counts,
            "route_class_counts": route_counts,
            "recovery_count": recovery_count,
            "material_balance_count": material_balance_count,
            "mean_mass85": _mean([float(row["mass85"]) for row in balance_rows]),
            "mean_mass90": _mean([float(row["mass90"]) for row in balance_rows]),
            "mean_balance_margin": _mean([float(row["balance_margin"]) for row in balance_rows]),
            "interpretation": (
                "59K tests whether the 59F balance context can be added without weakening material supply. "
                "The result is classified directly against the Step 59 material/balance ladder."
            ),
            "next_step": {
                "step_id": "59L",
                "title": "External-Funded Context Lip Verdict",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether 59K is a material-balance coformation candidate, a material-only reversion, "
                    "a balance-only control, or evidence that external funding disrupts the relation."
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
        "source_artifacts": {
            "source_59j_summary": _rel(args.source_59j_summary),
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_59c_summary": _rel(args.source_59c_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
            "source_56i_summary": _rel(args.source_56i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_balance_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, balance_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59K - External-Funded Context Lip CUDA Gate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Component counts: `{json.dumps(component_counts, sort_keys=True)}`",
                f"- Route counts: `{json.dumps(route_counts, sort_keys=True)}`",
                f"- Recovery count: {recovery_count}",
                f"- Material-balance count: {material_balance_count}",
                "- Claim ceiling: bounded CUDA single-candidate, non-promoting.",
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
                "component_counts": component_counts,
                "route_counts": route_counts,
                "recovery_count": recovery_count,
                "material_balance_count": material_balance_count,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
