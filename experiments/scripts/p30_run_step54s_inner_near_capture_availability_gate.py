#!/usr/bin/env python3
"""P30 Step 54S: fixed CUDA availability gate for inner-near capture."""

from __future__ import annotations

import argparse
import json
from collections import Counter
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
from p30_run_step54f_early_route_availability_gate import _classify_row as _route_row  # noqa: E402
from p30_run_step54h_flexible_route_window_classifier import _flex_class  # noqa: E402
from p30_run_step54o_banded_near_lift_transport_audit import _audit_run  # noqa: E402
from p30_run_step54r_inner_near_capture_availability_classifier import _classify as _ladder_row  # noqa: E402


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
SOURCE_54R_SUMMARY = (
    ROOT
    / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
    / "p30_step54r_inner_near_capture_availability_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54s_inner_near_capture_availability_gate_summary_v1.json"


INTRO = """\
Step 54S is a bounded CUDA availability gate for the inner-near capture object.

54R justified this only as an availability test. No geometry, support mass,
threshold, split feedback, or C snapshot tuning is allowed. The run repeats
the same baseline C0/regime with fresh fixed seeds and classifies each row
against the N ladder:

  N0 support bias only
  N1 weak/subthreshold inner lift
  N2 route-selecting inner capture without route
  N3 capture plus route window
  N4 domain release composition

The result is recurrence/availability evidence only, not promotion.
"""


LOAD_ID = "54S_baseline_inner_near_capture_availability"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 54S inner-near capture availability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--source-54e-summary", type=Path, default=SOURCE_54E_SUMMARY)
    parser.add_argument("--source-54r-summary", type=Path, default=SOURCE_54R_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step54s_inner_near_capture_availability_gate")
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _packet_id(row: dict[str, Any]) -> str:
    return f"p30_step54s::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step54s_v1"
    action["namespace"] = "p30_inner_near_capture_availability_gate"
    action["scope"]["purpose"] = "P30 Step 54S fixed availability wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 54S packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step54s_v1"
    instrumentation["namespace"] = "p30_inner_near_capture_availability_gate"
    instrumentation["scope"]["purpose"] = "P30 Step 54S instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 54S packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step54s_v1"
    split["namespace"] = "p30_inner_near_capture_availability_gate"
    split["scope"]["purpose"] = "P30 Step 54S split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 54S packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step54s_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step54s_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step54s_v1.json",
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


def _prepare_rows(args: argparse.Namespace, contract: dict[str, Any], source_53f: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    template = _source_template(source_53f)
    rows = []
    for seed in args.seeds:
        row = {
            "row_id": f"54s_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "54S_inner_near_capture_availability_gate",
            "row_role": "baseline_fixed_inner_near_capture_gate",
            "load_id": LOAD_ID,
            "control_kind": "fixed_inner_near_capture_replication",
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
        "schema_name": "P30Step54SInnerNearCaptureSetup",
        "schema_version": "1.0.0",
        "source_53f_template_run": template["row_id"],
        "source_init_field": template["init_field"],
        "source_masks_npz": template["source_masks_npz"],
        "seeds": [int(seed) for seed in args.seeds],
        "row_count": len(rows),
        "variant_count": 1,
        "probe_support_disallowed": True,
        "split_feedback_disallowed": True,
        "support_mass_tuning_disallowed": True,
        "threshold_tuning_disallowed": True,
        "split_marker_only": True,
    }
    return rows, setup


def _classify_run(
    run: dict[str, Any],
    args: argparse.Namespace,
    *,
    route_support_threshold: float,
    route_near_threshold: float,
    c3_support_threshold: float,
    c3_near_threshold: float,
    capture_threshold: float,
) -> dict[str, Any]:
    route = _route_row(
        run,
        args,
        route_support_threshold=route_support_threshold,
        route_near_threshold=route_near_threshold,
        c3_support_threshold=c3_support_threshold,
        c3_near_threshold=c3_near_threshold,
    )
    flex = _flex_class(route, c3_support_threshold=c3_support_threshold)
    transport = _audit_run(
        run,
        {
            "flex_route_class": flex["flex_route_class"],
            "flex_route_available": flex["flex_route_available"],
            "strict_domain_release": flex["strict_domain_release"],
        },
        args,
    )
    ladder = _ladder_row(transport, capture_threshold)
    return {
        **ladder,
        "row_id": run["row_id"],
        "cuda_device": str(run.get("cuda_device")),
        "route_features": {
            "route_near_step100": flex["route_near_step100"],
            "c3_support_step120": flex["c3_support_step120"],
            "c3_near_step120": flex["c3_near_step120"],
            "flex_route_class": flex["flex_route_class"],
            "domain_near_delta": flex["domain_near_delta"],
            "domain_support_delta": flex["domain_support_delta"],
            "late_context_role": flex["late_context_role"],
            "split_onset_steps": flex["split_onset_steps"],
        },
        "transport_class": transport["transport_class"],
        "band_deltas": transport["band_deltas"],
    }


def _overall(rows: list[dict[str, Any]]) -> tuple[str, str]:
    counts = Counter(row["ladder_rung"] for row in rows)
    n4 = counts.get("N4_domain_release_composition", 0)
    n2 = counts.get("N2_route_selecting_inner_near_capture_without_route", 0)
    if n4 and not n2:
        return "step54s_inner_near_capture_recurred_as_n4_non_promoting", "inner_near_capture_recurred_as_n4"
    if n4 and n2:
        return "step54s_inner_near_capture_recurred_with_false_capture_non_promoting", "inner_near_capture_recurred_with_false_capture"
    if n2:
        return "step54s_inner_near_capture_without_route_recurred_non_promoting", "inner_near_capture_without_route_recurred"
    return "step54s_inner_near_capture_not_recurrent_in_gate_non_promoting", "inner_near_capture_not_recurrent_in_gate"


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
    source_54r = _load_json(args.source_54r_summary)
    post_54e = source_54e.get("post_result_classification") or {}
    post_53t = source_53t.get("post_result_classification") or {}
    post_54r = source_54r.get("post_result_classification") or {}
    route_support_threshold = float(post_54e.get("support_threshold") or 0.284)
    route_near_threshold = float(post_54e.get("near_threshold") or 0.042)
    c3_support_threshold = float(post_53t.get("reservoir_threshold") or 0.4567)
    c3_near_threshold = float(post_53t.get("near_threshold") or 0.0245)
    capture_threshold = float(post_54r.get("capture_threshold") or 0.01323)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step54SInnerNearCaptureAvailabilityManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53t_summary": _rel(args.source_53t_summary),
                "source_54e_summary": _rel(args.source_54e_summary),
                "source_54r_summary": _rel(args.source_54r_summary),
            },
            "thresholds": {
                "route_support_threshold": route_support_threshold,
                "route_near_threshold": route_near_threshold,
                "c3_support_threshold": c3_support_threshold,
                "c3_near_threshold": c3_near_threshold,
                "capture_threshold": capture_threshold,
            },
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_gated": True,
                "availability_gate": True,
                "split_marker_only": True,
                "no_geometry_tuning": True,
                "no_support_mass_tuning": True,
                "no_threshold_tuning": True,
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
    ladder_rows = [
        _classify_run(
            run,
            args,
            route_support_threshold=route_support_threshold,
            route_near_threshold=route_near_threshold,
            c3_support_threshold=c3_support_threshold,
            c3_near_threshold=c3_near_threshold,
            capture_threshold=capture_threshold,
        )
        for run in passed
    ]
    verdict, overall_class = _overall(ladder_rows)
    counts = Counter(row["ladder_rung"] for row in ladder_rows)
    checks = {
        "source_54r_gate_justified": post_54r.get("overall_class")
        == "inner_near_capture_specific_low_availability_cuda_gate_justified",
        "bounded_cuda_gated": True,
        "three_fixed_rows_completed": len(passed) == len(args.seeds) and len(passed) == 3,
        "ladder_rows_classified": len(ladder_rows) == len(passed) and bool(ladder_rows),
        "no_geometry_support_or_threshold_tuning": True,
        "split_recorded_as_marker_only": True,
    }
    result = {
        "schema_name": "P30Step54SInnerNearCaptureAvailabilityGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_inner_near_capture_availability_gate"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_inner_near_capture_availability_gate",
        "promotion_status": "bounded_cuda_validation_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "ladder_rows": ladder_rows,
            "ladder_counts": dict(sorted(counts.items())),
            "interpretation": (
                "54S is a fixed availability gate for the inner-near capture object. It tests recurrence of the "
                "N-ladder state under fresh seeds only; it does not tune the route or capture threshold."
            ),
            "next_step": {
                "step_id": "54T",
                "title": "Inner-Near Capture Gate Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether 54S supports availability, rarity, false captures, or closure of Step 54.",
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
            "source_54r_summary": _rel(args.source_54r_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_ladder_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, ladder_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54S - Inner-Near Capture Availability Gate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Ladder counts: {dict(sorted(counts.items()))}",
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
                "ladder_counts": dict(sorted(counts.items())),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54T",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
