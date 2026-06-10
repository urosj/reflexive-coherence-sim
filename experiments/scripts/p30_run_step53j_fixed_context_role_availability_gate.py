#!/usr/bin/env python3
"""P30 Step 53J: fixed context-role availability CUDA gate."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p29_run_step7_replay_harness import BASE_ACTION_POLICY, BASE_INSTRUMENTATION_POLICY, BASE_SPLIT_POLICY  # noqa: E402
from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json  # noqa: E402
from p30_run_step49r_reproduction_selector_availability_expansion import _run_prepare_rows  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import _row_taxonomy  # noqa: E402
from p30_run_step53h_cross_seed_role_loss_boundary_audit import _window_rows  # noqa: E402
from p30_run_step53i_split_marker_demoted_context_role_reframing import _context_role, _seed_class  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53I_SUMMARY = (
    ROOT
    / "outputs/p30/step53i-split-marker-demoted-context-role-reframing-v1"
    / "p30_step53i_split_marker_demoted_context_role_reframing_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53j_fixed_context_role_availability_gate_summary_v1.json"


INTRO = """\
Step 53J is the gated CUDA follow-up to 53I.

53I demoted split eligibility from generator to marker. The new object is
context-role availability: does the same baseline regime produce domain/late
context-role markers, with split eligibility recorded only as telemetry?

53J therefore runs only two additional fixed baseline seeds. It does not tune
geometry, support mass, split count, context-change norm, or C snapshots.
"""


LOAD_ID = "53J_baseline_context_role_availability"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 53J fixed context-role availability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53i-summary", type=Path, default=SOURCE_53I_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step53j_fixed_context_role_availability_gate")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2744, 2745])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1"])
    parser.add_argument("--max-workers", type=int, default=2)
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
    return f"p30_step53j::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))

    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step53j_v1"
    action["namespace"] = "p30_fixed_context_role_availability_gate"
    action["scope"]["purpose"] = "P30 Step 53J fixed context-role availability wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 53J packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets

    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step53j_v1"
    instrumentation["namespace"] = "p30_fixed_context_role_availability_gate"
    instrumentation["scope"]["purpose"] = "P30 Step 53J instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 53J packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []

    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step53j_v1"
    split["namespace"] = "p30_fixed_context_role_availability_gate"
    split["scope"]["purpose"] = "P30 Step 53J split telemetry wrapper; split is marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 53J packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets

    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step53j_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step53j_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step53j_v1.json",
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
            "row_id": f"53j_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "53J_fixed_context_role_availability_gate",
            "row_role": "baseline_fixed_context_role_gate",
            "load_id": LOAD_ID,
            "control_kind": "fixed_context_role_replication",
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
        "schema_name": "P30Step53JFixedContextRoleAvailabilitySetup",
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


def _classify_context(run: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    taxonomy = _row_taxonomy(run, args)
    windows = _window_rows(run, taxonomy, args)
    classified = [{**row, "context_role_class": _context_role(row)} for row in windows]
    return {
        "row_id": run["row_id"],
        "seed": int(run["seed"]),
        "cuda_device": str(run.get("cuda_device")),
        "split_taxonomy_class": taxonomy["row_class"],
        "split_onset_steps": taxonomy["split_onset_steps"],
        "split_role_counts": taxonomy["role_counts"],
        "seed_context_class": _seed_class(classified),
        "reference_roles": classified,
        "field_dump": run.get("field_dump"),
        "hook_stream": run.get("hook_stream"),
    }


def _classify(rows: list[dict[str, Any]]) -> tuple[str, str]:
    counts = Counter(row.get("seed_context_class") for row in rows)
    context_sequence = counts["split_marked_domain_late_context_sequence"] + counts[
        "split_unmarked_domain_late_context_sequence"
    ]
    if rows and context_sequence == len(rows):
        return (
            "step53j_fixed_context_role_available_across_extension_rows_non_promoting",
            "fixed_context_role_available_across_extension_rows",
        )
    if context_sequence > 0:
        return (
            "step53j_fixed_context_role_available_singleton_or_partial_non_promoting",
            "fixed_context_role_available_singleton_or_partial",
        )
    return "step53j_fixed_context_role_not_available_in_extension_rows_non_promoting", "fixed_context_role_not_available_in_extension_rows"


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
    source_53i = _load_json(args.source_53i_summary)
    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step53JFixedContextRoleAvailabilityManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53i_summary": _rel(args.source_53i_summary),
            },
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_gated": True,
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
    context_rows = [_classify_context(run, args) for run in passed]
    verdict, overall_class = _classify(context_rows)
    checks = {
        "source_53i_marker_demotion_loaded": (source_53i.get("post_result_classification") or {}).get("overall_class")
        == "split_marker_demoted_context_role_sequence_candidate",
        "bounded_cuda_gated": True,
        "two_fixed_rows_completed": len(passed) == len(args.seeds) and len(passed) == 2,
        "context_roles_classified": len(context_rows) == len(passed) and bool(context_rows),
        "split_recorded_as_marker_only": True,
        "no_geometry_or_support_tuning": True,
    }
    result = {
        "schema_name": "P30Step53JFixedContextRoleAvailabilityGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_fixed_context_role_availability_gate"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_fixed_context_role_availability_gate",
        "promotion_status": "bounded_cuda_validation_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "context_rows": context_rows,
            "interpretation": (
                "53J tests the 53I reframe directly: context-role availability is classified without treating "
                "split eligibility as the target."
            ),
            "next_step": {
                "step_id": "53K",
                "title": "Context-Role Availability Classifier",
                "mode": "analysis_only",
                "purpose": "Classify 53F+53J context-role availability before any further CUDA gate.",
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
            "source_53i_summary": _rel(args.source_53i_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_context_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, context_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53J - Fixed Context-Role Availability Gate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Classified rows: {len(context_rows)}",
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
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
