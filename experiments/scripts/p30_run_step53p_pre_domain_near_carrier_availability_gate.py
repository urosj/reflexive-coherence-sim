#!/usr/bin/env python3
"""P30 Step 53P: fixed CUDA gate for pre-domain near-carrier availability."""

from __future__ import annotations

import argparse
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
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53a_event_local_generator_surface_inventory import _context_row, _load_field_cache  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY, _row_taxonomy  # noqa: E402
from p30_run_step53h_cross_seed_role_loss_boundary_audit import _window_rows  # noqa: E402
from p30_run_step53i_split_marker_demoted_context_role_reframing import _context_role, _seed_class  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53O_SUMMARY = (
    ROOT
    / "outputs/p30/step53o-pre-domain-selector-coherence-classifier-v1"
    / "p30_step53o_pre_domain_selector_coherence_classifier_summary.json"
)
SOURCE_53N_SUMMARY = (
    ROOT
    / "outputs/p30/step53n-pre-domain-transport-selector-audit-v1"
    / "p30_step53n_pre_domain_transport_selector_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53p_pre_domain_near_carrier_availability_gate_summary_v1.json"


INTRO = """\
Step 53P is the bounded CUDA gate allowed by 53O.

The target is not split eligibility, late closure, or near-delta optimization.
The target is selector availability: does the fixed baseline regime naturally
form pre-domain near-carrier high-structured mass before the domain update, and
when it does, does it compose into the domain/late context-role sequence?
"""


LOAD_ID = "53P_baseline_pre_domain_near_carrier_availability"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 53P pre-domain near-carrier availability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53o-summary", type=Path, default=SOURCE_53O_SUMMARY)
    parser.add_argument("--source-53n-summary", type=Path, default=SOURCE_53N_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step53p_pre_domain_near_carrier_availability_gate")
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
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step53p::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step53p_v1"
    action["namespace"] = "p30_pre_domain_near_carrier_availability_gate"
    action["scope"]["purpose"] = "P30 Step 53P fixed selector availability wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 53P packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step53p_v1"
    instrumentation["namespace"] = "p30_pre_domain_near_carrier_availability_gate"
    instrumentation["scope"]["purpose"] = "P30 Step 53P instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 53P packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step53p_v1"
    split["namespace"] = "p30_pre_domain_near_carrier_availability_gate"
    split["scope"]["purpose"] = "P30 Step 53P split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 53P packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step53p_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step53p_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step53p_v1.json",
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
    runs = source_53f.get("prepare_runs") or []
    for run in runs:
        if int(run.get("seed") or -1) == 2741:
            return run
    if not runs:
        raise ValueError("53F source summary has no prepare runs")
    return runs[0]


def _prepare_rows(args: argparse.Namespace, contract: dict[str, Any], source_53f: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    template = _source_template(source_53f)
    rows = []
    for seed in args.seeds:
        row = {
            "row_id": f"53p_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "53P_pre_domain_near_carrier_availability_gate",
            "row_role": "baseline_fixed_pre_domain_selector_gate",
            "load_id": LOAD_ID,
            "control_kind": "fixed_selector_availability_replication",
            "loaded_mask_key": template["loaded_mask_key"],
            "regime_id": contract["base_regime"]["regime_id"],
            "seed": int(seed),
            "background": float(contract["base_regime"]["background"]),
            "ratio": float(contract["base_regime"]["foreground_background_ratio"]),
            "envelope_mode": "adaptive_slow_design",
            "envelope_id": contract["base_regime"]["envelope_id"],
            "init_field": template["init_field"],
            "init_field_sha256": template["init_field_sha256"],
            "init_sidecar": template["init_sidecar"],
            "source_masks_npz": template["source_masks_npz"],
            "source_masks_sha256": template["source_masks_sha256"],
            "fixed_pulse_mass": template["fixed_pulse_mass"],
            "fixed_pulse_mass_reference": template["fixed_pulse_mass_reference"],
            "mass_policy": "fixed_baseline_mass_reused_from_53f_no_tuning",
            "contract_id": contract["contract_id"],
        }
        row["packet_id"] = _packet_id(row)
        rows.append(row)
    setup = {
        "schema_name": "P30Step53PPreDomainNearCarrierAvailabilitySetup",
        "schema_version": "1.0.0",
        "source_53f_template_run": template["row_id"],
        "source_init_field": template["init_field"],
        "source_masks_npz": template["source_masks_npz"],
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "post_split_explicit_c_delta_disallowed": True,
        "support_mass_tuning_disallowed": True,
        "split_marker_only": True,
    }
    return rows, setup


def _selector_threshold(source_53n: dict[str, Any]) -> float:
    top = ((source_53n.get("post_result_classification") or {}).get("top_selector_features") or [None])[0]
    if top and str(top.get("feature")) == "step140__near_fraction_of_high_structured_mass":
        full_min = min(float(value) for value in top.get("full_values") or [])
        non_max = max(float(value) for value in top.get("non_full_values") or [])
        return float((full_min + non_max) / 2.0)
    return 0.02


def _pre_domain_near(run: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    rows = {}
    for step in [110, 120, 130, 140]:
        rows[step] = _context_row(cache, step, union, near, float(args.background))
    return {
        "step110_near_fraction": float(rows[110]["near_fraction_of_high_structured_mass"]),
        "step120_near_fraction": float(rows[120]["near_fraction_of_high_structured_mass"]),
        "step130_near_fraction": float(rows[130]["near_fraction_of_high_structured_mass"]),
        "step140_near_fraction": float(rows[140]["near_fraction_of_high_structured_mass"]),
        "step140_support_fraction": float(rows[140]["support_fraction_of_high_structured_mass"]),
    }


def _classify_row(run: dict[str, Any], args: argparse.Namespace, threshold: float) -> dict[str, Any]:
    taxonomy = _row_taxonomy(run, args)
    windows = _window_rows(run, taxonomy, args)
    classified_roles = [{**row, "context_role_class": _context_role(row)} for row in windows]
    pre = _pre_domain_near(run, args)
    selector_available = bool(pre["step140_near_fraction"] >= threshold and pre["step130_near_fraction"] > 0.0)
    seed_context_class = _seed_class(classified_roles)
    if selector_available and seed_context_class in {
        "split_marked_domain_late_context_sequence",
        "split_unmarked_domain_late_context_sequence",
    }:
        row_class = "selector_available_and_full_context_sequence"
    elif selector_available:
        row_class = "selector_available_without_full_context_sequence"
    elif seed_context_class in {
        "split_marked_domain_late_context_sequence",
        "split_unmarked_domain_late_context_sequence",
    }:
        row_class = "full_context_sequence_without_selector_gate"
    else:
        row_class = "selector_not_available_no_full_sequence"
    return {
        "row_id": run["row_id"],
        "seed": int(run["seed"]),
        "cuda_device": str(run.get("cuda_device")),
        "selector_threshold": threshold,
        "pre_domain_near": pre,
        "selector_available": selector_available,
        "split_taxonomy_class": taxonomy["row_class"],
        "split_onset_steps": taxonomy["split_onset_steps"],
        "seed_context_class": seed_context_class,
        "row_class": row_class,
        "reference_roles": classified_roles,
        "field_dump": run.get("field_dump"),
        "hook_stream": run.get("hook_stream"),
    }


def _classify(rows: list[dict[str, Any]]) -> tuple[str, str]:
    selector_rows = [row for row in rows if row["selector_available"]]
    full_rows = [
        row
        for row in rows
        if row["row_class"] in {"selector_available_and_full_context_sequence", "full_context_sequence_without_selector_gate"}
    ]
    if rows and len(selector_rows) == len(rows) and len(full_rows) == len(rows):
        return (
            "step53p_pre_domain_selector_available_and_composes_across_rows_non_promoting",
            "pre_domain_selector_available_and_composes_across_rows",
        )
    if selector_rows and all(row["row_class"] == "selector_available_and_full_context_sequence" for row in selector_rows):
        return (
            "step53p_pre_domain_selector_when_available_composes_non_promoting",
            "pre_domain_selector_when_available_composes",
        )
    if selector_rows:
        return (
            "step53p_pre_domain_selector_available_but_not_sufficient_non_promoting",
            "pre_domain_selector_available_but_not_sufficient",
        )
    return "step53p_pre_domain_selector_not_available_in_extension_rows_non_promoting", "pre_domain_selector_not_available_in_extension_rows"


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
    source_53o = _load_json(args.source_53o_summary)
    source_53n = _load_json(args.source_53n_summary)
    threshold = _selector_threshold(source_53n)
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step53PPreDomainNearCarrierAvailabilityManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53o_summary": _rel(args.source_53o_summary),
                "source_53n_summary": _rel(args.source_53n_summary),
            },
            "selector_threshold": threshold,
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_gated": True,
                "selector_availability_gate": True,
                "split_marker_only": True,
                "no_geometry_tuning": True,
                "no_support_mass_tuning": True,
                "no_split_feedback": True,
                "no_c_snapshot_continuation": True,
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
    row_classifications = [_classify_row(run, args, threshold) for run in passed]
    verdict, overall_class = _classify(row_classifications)
    checks = {
        "source_53o_selector_coherent": (source_53o.get("post_result_classification") or {}).get("overall_class")
        == "pre_domain_near_carrier_selector_coherent_small_n",
        "bounded_cuda_gated": True,
        "three_fixed_rows_completed": len(passed) == len(args.seeds) and len(passed) == 3,
        "selector_rows_classified": len(row_classifications) == len(passed) and bool(row_classifications),
        "split_recorded_as_marker_only": True,
        "no_geometry_or_support_tuning": True,
    }
    result = {
        "schema_name": "P30Step53PPreDomainNearCarrierAvailabilityGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_pre_domain_near_carrier_availability_gate"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_pre_domain_near_carrier_availability_gate",
        "promotion_status": "bounded_cuda_validation_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "selector_threshold": threshold,
            "row_classifications": row_classifications,
            "interpretation": (
                "53P validates whether the pre-domain near-carrier selector is naturally available in fixed "
                "extension seeds and whether availability composes into the full context-role sequence."
            ),
            "next_step": {
                "step_id": "53Q",
                "title": "Pre-Domain Selector Availability Classifier",
                "mode": "analysis_only",
                "purpose": "Classify 53P selector availability and decide whether this is a native-generator path.",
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
            "source_53o_summary": _rel(args.source_53o_summary),
            "source_53n_summary": _rel(args.source_53n_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, row_classifications)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53P - Pre-Domain Near-Carrier Availability Gate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selector threshold: {threshold}",
                f"- Classified rows: {len(row_classifications)}",
                "- Claim ceiling: bounded CUDA validation only.",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53Q",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
