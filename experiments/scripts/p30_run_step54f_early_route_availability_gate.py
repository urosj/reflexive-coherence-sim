#!/usr/bin/env python3
"""P30 Step 54F: fixed CUDA gate for early route availability."""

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
OUT_ROOT = ROOT / "outputs/p30/step54f-early-route-availability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54f_early_route_availability_gate_summary_v1.json"


INTRO = """\
Step 54F is the bounded CUDA gate for the early support-near route.

54E found a conjunction that selects release in existing rows:

  support route by step 90
  plus near route by step 100

54F runs fresh fixed seeds with the same baseline C0/regime and classifies
whether that route appears, whether it reaches C3 by step 120, and whether it
composes into strict domain release. No geometry, support mass, split, or C
snapshot tuning is allowed.
"""


LOAD_ID = "54F_baseline_early_route_availability"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 54F early route availability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--source-54e-summary", type=Path, default=SOURCE_54E_SUMMARY)
    parser.add_argument("--artifact-stem", default="p30_step54f_early_route_availability_gate")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--seeds", nargs="+", type=int, default=[2749, 2750, 2751])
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
    return f"p30_step54f::{row['load_id']}::seed{int(row['seed'])}"


def _write_policy_wrappers(*, out_root: Path, packet_ids: list[str]) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    packets = sorted(set(packet_ids))
    action = _load_json(BASE_ACTION_POLICY)
    action["policy_id"] = "p26_appendix_c_action_policy_p30_step54f_v1"
    action["namespace"] = "p30_early_route_availability_gate"
    action["scope"]["purpose"] = "P30 Step 54F fixed early-route availability wrapper."
    action["lineage"]["wrapper_reason"] = "Allow Step 54F packet ids without changing Appendix-C action semantics."
    action["policy_contract"]["admissible_tranche"]["allowed_packet_ids"] = packets
    instrumentation = _load_json(BASE_INSTRUMENTATION_POLICY)
    instrumentation["policy_id"] = "p26_appendix_c_instrumentation_policy_p30_step54f_v1"
    instrumentation["namespace"] = "p30_early_route_availability_gate"
    instrumentation["scope"]["purpose"] = "P30 Step 54F instrumentation wrapper."
    instrumentation["lineage"]["wrapper_reason"] = "Allow Step 54F packet ids without changing instrumentation semantics."
    instrumentation["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    instrumentation["policy_contract"]["validation_tranche"]["authoritative_stable_anchor_packet_ids"] = packets
    instrumentation["policy_contract"]["validation_tranche"]["comparator_control_packet_ids"] = []
    split = _load_json(BASE_SPLIT_POLICY)
    split["policy_id"] = "p26_appendix_c_split_execution_policy_p30_step54f_v1"
    split["namespace"] = "p30_early_route_availability_gate"
    split["scope"]["purpose"] = "P30 Step 54F split telemetry wrapper; split remains marker only."
    split["lineage"]["wrapper_reason"] = "Allow Step 54F packet ids without changing split semantics."
    split["lineage"]["required_seedable_action_policy_ids"] = [action["policy_id"]]
    split["lineage"]["required_instrumentation_policy_ids"] = [instrumentation["policy_id"]]
    split["policy_contract"]["execution_tranche"]["allowed_packet_ids"] = packets
    paths = {
        "action_policy_path": policy_dir / "p26_appendix_c_action_policy_p30_step54f_v1.json",
        "instrumentation_policy_path": policy_dir / "p26_appendix_c_instrumentation_policy_p30_step54f_v1.json",
        "split_policy_path": policy_dir / "p26_appendix_c_split_execution_policy_p30_step54f_v1.json",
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
            "row_id": f"54f_prepare_{LOAD_ID}_seed{int(seed)}",
            "row_family": "54F_early_route_availability_gate",
            "row_role": "baseline_fixed_early_route_gate",
            "load_id": LOAD_ID,
            "control_kind": "fixed_early_route_replication",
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
        "schema_name": "P30Step54FEarlyRouteAvailabilitySetup",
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


def _role(row: dict[str, Any], step: int) -> dict[str, Any]:
    for item in row:
        if int(item.get("reference_step")) == step:
            return item
    return {}


def _classify_row(
    run: dict[str, Any],
    args: argparse.Namespace,
    *,
    route_support_threshold: float,
    route_near_threshold: float,
    c3_support_threshold: float,
    c3_near_threshold: float,
) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks[MASK_KEY], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    cache = _load_field_cache(fields)
    row90 = _context_row(cache, 90, union, near, float(args.background))
    row100 = _context_row(cache, 100, union, near, float(args.background))
    row120 = _context_row(cache, 120, union, near, float(args.background))
    route_support = float(row90["support_fraction_of_high_structured_mass"])
    route_near = float(row100["near_fraction_of_high_structured_mass"])
    c3_support = float(row120["support_fraction_of_high_structured_mass"])
    c3_near = float(row120["near_fraction_of_high_structured_mass"])
    route_available = bool(route_support >= route_support_threshold and route_near >= route_near_threshold)
    c3_by_120 = bool(c3_support >= c3_support_threshold and c3_near >= c3_near_threshold)
    taxonomy = _row_taxonomy(run, args)
    windows = _window_rows(run, taxonomy, args)
    reference_roles = [{**row, "context_role_class": _context_role(row)} for row in windows]
    domain = _role(reference_roles, 150)
    late = _role(reference_roles, 260)
    domain_near = float(domain.get("near_fraction_delta_reference_to_plus40") or 0.0)
    domain_support = float(domain.get("support_fraction_delta_reference_to_plus40") or 0.0)
    late_context = "late_context_role" in str(late.get("context_role_class"))
    strict_release = bool(domain_near >= 0.04 and domain_support < 0.0 and late_context)
    if route_available and c3_by_120 and strict_release:
        row_class = "route_available_c3_and_strict_release"
    elif route_available and c3_by_120:
        row_class = "route_available_c3_without_strict_release"
    elif route_available:
        row_class = "route_available_without_c3"
    else:
        row_class = "route_not_available"
    return {
        "row_id": run["row_id"],
        "seed": int(run["seed"]),
        "cuda_device": str(run.get("cuda_device")),
        "route_support_step90": route_support,
        "route_near_step100": route_near,
        "route_support_threshold": route_support_threshold,
        "route_near_threshold": route_near_threshold,
        "route_available": route_available,
        "c3_support_step120": c3_support,
        "c3_near_step120": c3_near,
        "c3_by_120": c3_by_120,
        "seed_context_class": _seed_class(reference_roles),
        "strict_domain_release": strict_release,
        "domain_near_delta": domain_near,
        "domain_support_delta": domain_support,
        "late_context_role": late.get("context_role_class"),
        "split_taxonomy_class": taxonomy["row_class"],
        "split_onset_steps": taxonomy["split_onset_steps"],
        "row_class": row_class,
        "reference_roles": reference_roles,
    }


def _classify(rows: list[dict[str, Any]]) -> tuple[str, str]:
    route = [row for row in rows if row["route_available"]]
    release = [row for row in rows if row["row_class"] == "route_available_c3_and_strict_release"]
    if rows and len(release) == len(rows):
        return "step54f_early_route_available_and_releases_across_rows_non_promoting", "early_route_available_and_releases_across_rows"
    if release and len(release) == len(route):
        return "step54f_early_route_when_available_releases_non_promoting", "early_route_when_available_releases"
    if route:
        return "step54f_early_route_available_but_not_sufficient_non_promoting", "early_route_available_but_not_sufficient"
    return "step54f_early_route_not_available_in_extension_rows_non_promoting", "early_route_not_available_in_extension_rows"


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
    post_54e = source_54e.get("post_result_classification") or {}
    route_support_threshold = float(post_54e.get("support_threshold") or 0.284)
    route_near_threshold = float(post_54e.get("near_threshold") or 0.042)
    post_53t = source_53t.get("post_result_classification") or {}
    c3_support_threshold = float(post_53t.get("reservoir_threshold") or 0.4567)
    c3_near_threshold = float(post_53t.get("near_threshold") or 0.0245)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("prepare_runs") or []
    else:
        rows, setup = _prepare_rows(args, contract, source_53f)
        policies = _write_policy_wrappers(out_root=out_root, packet_ids=[row["packet_id"] for row in rows])
        manifest = {
            "schema_name": "P30Step54FEarlyRouteAvailabilityManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-31",
            "phase_status": "dry_run" if args.dry_run else "prepare_runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_53f_summary": _rel(args.source_53f_summary),
                "source_53t_summary": _rel(args.source_53t_summary),
                "source_54e_summary": _rel(args.source_54e_summary),
            },
            "thresholds": {
                "route_support_threshold": route_support_threshold,
                "route_near_threshold": route_near_threshold,
                "c3_support_threshold": c3_support_threshold,
                "c3_near_threshold": c3_near_threshold,
            },
            "policies": policies,
            "prepare_setup": setup,
            "planned_prepare_rows": rows,
            "claim_boundary": {
                "bounded_cuda_gated": True,
                "route_availability_gate": True,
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
    route_rows = [
        _classify_row(
            run,
            args,
            route_support_threshold=route_support_threshold,
            route_near_threshold=route_near_threshold,
            c3_support_threshold=c3_support_threshold,
            c3_near_threshold=c3_near_threshold,
        )
        for run in passed
    ]
    verdict, overall_class = _classify(route_rows)
    checks = {
        "source_54e_route_defined": post_54e.get("overall_class")
        == "early_support_near_route_conjunction_selects_release_small_n",
        "bounded_cuda_gated": True,
        "three_fixed_rows_completed": len(passed) == len(args.seeds) and len(passed) == 3,
        "route_rows_classified": len(route_rows) == len(passed) and bool(route_rows),
        "split_recorded_as_marker_only": True,
        "no_geometry_or_support_tuning": True,
    }
    result = {
        "schema_name": "P30Step54FEarlyRouteAvailabilityGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_early_route_availability_gate"
        if sum(1 for value in checks.values() if value) == len(checks)
        else "incomplete_early_route_availability_gate",
        "promotion_status": "bounded_cuda_validation_non_promoting",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_rows": route_rows,
            "interpretation": (
                "54F validates route availability in fresh fixed rows. It does not tune route thresholds or "
                "support mass; the result is a bounded availability classification."
            ),
            "next_step": {
                "step_id": "54G",
                "title": "Early Route Availability Classifier",
                "mode": "analysis_only",
                "purpose": "Classify 54F route availability and decide whether Step 54 remains a rare-route diagnostic.",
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
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_route_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, route_rows)
    _write_json(_repo_path(args.summary_config), result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54F - Early Route Availability Gate",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Classified rows: {len(route_rows)}",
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
                "next_step": "54G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
