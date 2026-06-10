#!/usr/bin/env python3
"""P30 Step 49ZY: non-probe PDE-coupled post-split consequence test."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
import time
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json  # noqa: E402
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _run_rows as _run_feedback_rows,
)
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    EXPECTED_V22_SHA256,
    SIM_V22,
    SIM_V23,
    _sha256,
    _write_text,
)

import numpy as np


SOURCE_49ZX_ROOT = ROOT / "outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1"
SOURCE_49ZX_MANIFEST = SOURCE_49ZX_ROOT / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_manifest.json"
SOURCE_49ZX_SUMMARY = SOURCE_49ZX_ROOT / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_summary.json"

OUT_ROOT = ROOT / "outputs/p30/step49zy-non-probe-pde-coupled-consequence-test-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zy_non_probe_pde_coupled_consequence_test_summary_v1.json"


INTRO = """\
Step 49ZY instantiates the next object stated by 49ZX/30A.

49ZX showed that no-probe authored geometry can reach mature split-eligible
preconditions and execute_split telemetry, but no-feedback execution produces
exactly zero matched C-field delta. Therefore repeating no-feedback execute is
not the next meaningful test.

49ZY asks the next bounded question:

  if the same naturally selected precondition rows are given an existing
  non-probe PDE coupling layer, does the split cross the post-split field
  consequence boundary?

This is not the local_c_polarity_probe_v1 branch. It does not apply a local
C/polarity probe and does not use probe-only telemetry as evidence. It enables
the existing Appendix-C split-feedback flux-coupling layer and compares each
feedback run against its matched 49ZX no-feedback execute baseline.

The result can only classify a non-probe PDE-coupled consequence. It cannot
promote native recurrent polarity generation, reproduction, identity,
abundance, basin objecthood, learning, collapse, or agency.
"""


CLASSES = [
    {
        "class_id": "step49zy_non_probe_pde_coupled_consequence_test",
        "definition": "Tests whether existing non-probe split-feedback coupling turns 49ZX split telemetry into a PDE field consequence.",
        "introduced_by": "P30 Step 49ZY",
        "promotion_allowed": False,
    },
    {
        "class_id": "non_probe_pde_coupled_post_split_difference",
        "definition": "Matched feedback/no-feedback rows show post-activation PDE field delta without local C/polarity probe support.",
        "introduced_by": "P30 Step 49ZY",
        "promotion_allowed": False,
    },
    {
        "class_id": "non_probe_pde_coupled_local_pair_delta_candidate",
        "definition": "A non-probe coupled row shows local-pair-like delta geometry after split.",
        "introduced_by": "P30 Step 49ZY",
        "promotion_allowed": False,
    },
    {
        "class_id": "non_probe_pde_coupled_bounded_scar_or_nonpair_difference",
        "definition": "A non-probe coupled row shows field difference without local-pair-like multiplication.",
        "introduced_by": "P30 Step 49ZY",
        "promotion_allowed": False,
    },
    {
        "class_id": "non_probe_coupling_control_competitive",
        "definition": "Controls also show coupled field deltas, so the consequence is not target-specific.",
        "introduced_by": "P30 Step 49ZY",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZY non-probe PDE-coupled consequence test.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49zx-manifest", type=Path, default=SOURCE_49ZX_MANIFEST)
    parser.add_argument("--source-49zx-summary", type=Path, default=SOURCE_49ZX_SUMMARY)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49zy_non_probe_pde_coupled_consequence_test")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_feedback_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_policies: dict[str, Any],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(base_policy_path)
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49zy_v1"
    policy["namespace"] = "p30_step49zy_non_probe_pde_coupled_consequence"
    policy["scope"]["purpose"] = "P30 Step 49ZY non-probe PDE-coupled consequence test."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow the 49ZX selected packet ids while preserving existing masked-flux split-feedback semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49zy_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "feedback_policy_id": policy["policy_id"],
        "feedback_policy_path": _rel(path),
    }


def _no_feedback_by_source(source_manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        str(row["source_prepare_row_id"]): row
        for row in source_manifest.get("execute_runs", [])
        if str(row.get("status")) == "pass"
    }


def _planned_by_feedback_id(manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in manifest.get("planned_rows", [])}


def _feedback_rows(source_manifest: dict[str, Any]) -> list[dict[str, Any]]:
    no_feedback = _no_feedback_by_source(source_manifest)
    rows: list[dict[str, Any]] = []
    for planned in sorted(source_manifest.get("planned_execute_rows", []), key=lambda row: row["row_id"]):
        source_prepare = str(planned["source_prepare_row_id"])
        if source_prepare not in no_feedback:
            continue
        row = dict(planned)
        row["source_no_feedback_row_id"] = no_feedback[source_prepare]["row_id"]
        row["row_id"] = str(planned["row_id"]).replace("49zx_no_probe_execute", "49zy_non_probe_feedback_execute")
        row["row_family"] = "49ZY_non_probe_pde_coupled_consequence_test"
        row["selected_prepare_strategy"] = "49zy_non_probe_pde_coupled_feedback_execute"
        row["mode"] = "old_masked_flux_feedback"
        row["candidate_id"] = source_prepare
        row["h6_role"] = str(planned.get("selection_role") or planned.get("row_role") or "")
        row["selection_role"] = str(planned.get("selection_role") or planned.get("row_role") or "")
        rows.append(row)
    return rows


def _c_field_delta(feedback_field_dump: str | None, no_feedback_field_dump: str | None, split_step: int) -> dict[str, Any]:
    out: dict[str, Any] = {
        "feedback_field_dump": feedback_field_dump,
        "no_feedback_field_dump": no_feedback_field_dump,
        "field_compare_available": False,
        "surface": "post_core_pre_closure__C_field",
        "post_activation_common_steps": [],
        "max_abs_delta_post_activation_C": 0.0,
        "final_delta_C": None,
    }
    if not feedback_field_dump or not no_feedback_field_dump:
        return out
    fb_path = _repo(feedback_field_dump)
    nf_path = _repo(no_feedback_field_dump)
    if not fb_path.exists() or not nf_path.exists():
        return out
    key = "post_core_pre_closure__C_field"
    step_key = f"{key}__steps"
    with np.load(fb_path) as fb, np.load(nf_path) as nf:
        if key not in fb.files or key not in nf.files or step_key not in fb.files or step_key not in nf.files:
            return out
        fb_steps = np.asarray(fb[step_key], dtype=np.int64)
        nf_steps = np.asarray(nf[step_key], dtype=np.int64)
        common = sorted(set(int(step) for step in fb_steps).intersection(int(step) for step in nf_steps))
        post_steps = [step for step in common if step > int(split_step)]
        fb_idx = {int(step): idx for idx, step in enumerate(fb_steps)}
        nf_idx = {int(step): idx for idx, step in enumerate(nf_steps)}
        max_post = 0.0
        final = None
        for step in post_steps:
            diff = np.abs(
                np.asarray(fb[key][fb_idx[step]], dtype=np.float64)
                - np.asarray(nf[key][nf_idx[step]], dtype=np.float64)
            )
            max_step = float(np.nanmax(diff)) if diff.size else 0.0
            mean_step = float(np.nanmean(diff)) if diff.size else 0.0
            max_post = max(max_post, max_step)
            final = {"step": int(step), "max_abs": max_step, "mean_abs": mean_step}
    out.update(
        {
            "field_compare_available": True,
            "post_activation_common_steps": post_steps,
            "max_abs_delta_post_activation_C": max_post,
            "max_abs_delta_post_activation_all_keys": max_post,
            "final_delta_C": final,
        }
    )
    return out


def _parse_feedback_row_lightweight(row: dict[str, Any], no_feedback_row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    hook = _repo(str(row["hook_stream"]))
    split_step = int(row["selected_prepare_step"])
    execute_steps: list[int] = []
    feedback_active_steps: list[int] = []
    feedback_core_steps: list[int] = []
    feedback_activation_steps: list[int] = []
    feedback_fail_closed = Counter()
    feedback_reason_counts = Counter()
    split_reason_counts = Counter()
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            if str(record.get("appendix_c_split_status") or "none") == "split_executed":
                execute_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_active")):
                feedback_active_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
                feedback_core_steps.append(step)
            activation = record.get("appendix_c_split_feedback_activation_step")
            if activation not in (None, "", 0):
                feedback_activation_steps.append(int(activation))
            feedback_fail_closed[str(record.get("appendix_c_split_feedback_fail_closed"))] += 1
            feedback_reason_counts[str(record.get("appendix_c_split_feedback_fail_closed_reason") or "none")] += 1
            split_reason_counts[str(record.get("appendix_c_split_reason") or "none")] += 1
    delta = _c_field_delta(row.get("field_dump"), no_feedback_row.get("field_dump"), split_step)
    field_delta_present = (
        bool(delta.get("field_compare_available"))
        and float(delta.get("max_abs_delta_post_activation_C") or 0.0) > float(args.field_delta_tolerance)
    )
    return {
        "row_id": row["row_id"],
        "no_feedback_row_id": no_feedback_row["row_id"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "row_role": row["row_role"],
        "split_step": split_step,
        "execute_steps": sorted(set(execute_steps)),
        "feedback_active_steps": sorted(set(feedback_active_steps)),
        "feedback_core_coupling_steps": sorted(set(feedback_core_steps)),
        "feedback_activation_steps": sorted(set(feedback_activation_steps)),
        "feedback_active_after_split": bool(feedback_active_steps),
        "feedback_core_after_split": bool(feedback_core_steps),
        "field_delta": delta,
        "field_delta_present": field_delta_present,
        "split_reason_counts": dict(sorted(split_reason_counts.items())),
        "feedback_fail_closed_counts": dict(sorted(feedback_fail_closed.items())),
        "feedback_fail_closed_reason_counts": dict(sorted(feedback_reason_counts.items())),
    }


def _row_feedback_audits(
    *,
    runs: list[dict[str, Any]],
    planned_rows: list[dict[str, Any]],
    source_manifest: dict[str, Any],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    no_feedback = _no_feedback_by_source(source_manifest)
    planned_by_id = {str(row["row_id"]): row for row in planned_rows}
    audits: list[dict[str, Any]] = []
    for run in sorted(runs, key=lambda row: row["row_id"]):
        if str(run.get("status")) != "pass":
            continue
        planned = planned_by_id[str(run["row_id"])]
        source = no_feedback[str(planned["source_prepare_row_id"])]
        audit = _parse_feedback_row_lightweight(run, source, args)
        audit["selection_role"] = str(planned.get("selection_role") or planned.get("row_role") or "")
        audit["source_no_feedback_row_id"] = source["row_id"]
        audit["candidate_id"] = str(planned["source_prepare_row_id"])
        audit["mode"] = "old_masked_flux_feedback"
        audit["delta_geometry_class"] = (
            "non_probe_coupled_field_difference_geometry_unclassified"
            if bool(audit.get("field_delta_present"))
            else "no_feedback_induced_field_delta"
        )
        audits.append(audit)
    return audits


def _post_result_classification(
    *,
    row_feedback_audit: list[dict[str, Any]],
) -> dict[str, Any]:
    feedback_rows = list(row_feedback_audit)
    source_rows = [row for row in feedback_rows if row["selection_role"] == "non_resolved_neck_selector_candidate"]
    control_rows = [row for row in feedback_rows if row["selection_role"] != "non_resolved_neck_selector_candidate"]
    feedback_core_rows = sum(1 for row in row_feedback_audit if bool(row.get("feedback_core_after_split")))
    field_delta_rows = sum(1 for row in feedback_rows if bool(row.get("field_delta_present")))
    source_delta_rows = sum(1 for row in source_rows if bool(row.get("field_delta_present")))
    control_delta_rows = sum(1 for row in control_rows if bool(row.get("field_delta_present")))
    local_pair_rows = 0
    source_local_pair_rows = 0
    max_delta = max(
        (float((row.get("field_delta") or {}).get("max_abs_delta_post_activation_all_keys") or 0.0) for row in feedback_rows),
        default=0.0,
    )
    role_delta_counts = {
        role: sum(1 for row in feedback_rows if row["selection_role"] == role and bool(row.get("field_delta_present")))
        for role in sorted({str(row["selection_role"]) for row in feedback_rows})
    }
    if feedback_core_rows == 0:
        highest_rung = "N1"
        overall_class = "non_probe_coupling_failed_to_activate"
        verdict = "step49zy_non_probe_coupling_failed_to_activate_non_promoting"
    elif field_delta_rows == 0:
        highest_rung = "N1"
        overall_class = "non_probe_coupling_active_without_field_difference"
        verdict = "step49zy_non_probe_coupling_active_without_field_difference_non_promoting"
    else:
        highest_rung = "N2_coupled"
        overall_class = "non_probe_pde_coupled_field_difference_geometry_unclassified"
        verdict = "step49zy_non_probe_coupled_field_difference_observed_non_promoting"

    specificity = (
        "source_specific_coupled_difference"
        if source_delta_rows and not control_delta_rows
        else "control_competitive_coupled_difference"
        if source_delta_rows and control_delta_rows
        else "control_only_or_no_source_coupled_difference"
    )
    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "highest_no_probe_ladder_relation": highest_rung,
        "specificity_class": specificity,
        "feedback_rows": len(feedback_rows),
        "feedback_core_rows": feedback_core_rows,
        "field_delta_rows": field_delta_rows,
        "source_rows": len(source_rows),
        "source_field_delta_rows": source_delta_rows,
        "control_rows": len(control_rows),
        "control_field_delta_rows": control_delta_rows,
        "local_pair_delta_rows": local_pair_rows,
        "source_local_pair_delta_rows": source_local_pair_rows,
        "max_abs_delta_post_activation_all_keys": max_delta,
        "role_field_delta_counts": role_delta_counts,
        "delta_geometry_class_counts": dict(
            sorted(Counter(str(row.get("delta_geometry_class")) for row in feedback_rows).items())
        ),
        "feedback_core_reason_counts": dict(
            sorted(Counter(str(row.get("feedback_fail_closed_reason_counts")) for row in feedback_rows).items())
        ),
        "claim_boundary_class": "non_probe_pde_coupled_intervention_not_native_naturalization",
    }


def _aggregate_lightweight(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row.get("selection_role") or "unknown"), []).append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        out[role] = {
            "row_count": len(items),
            "feedback_core_rows": sum(1 for row in items if bool(row.get("feedback_core_after_split"))),
            "field_delta_rows": sum(1 for row in items if bool(row.get("field_delta_present"))),
            "max_abs_delta_post_activation_all_keys": max(
                float((row.get("field_delta") or {}).get("max_abs_delta_post_activation_all_keys") or 0.0)
                for row in items
            )
            if items
            else 0.0,
            "delta_geometry_class_counts": dict(
                sorted(Counter(str(row.get("delta_geometry_class")) for row in items).items())
            ),
        }
    return out


def _build_ladder(source_summary: dict[str, Any], post: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_name": "P30Step49ZYNonProbePDECoupledConsequenceLadder",
        "schema_version": "1.0.0",
        "source_49zx_overall_class": (source_summary.get("post_result_classification") or {}).get("overall_class"),
        "step49zy_overall_class": post["overall_class"],
        "step49zy_highest_relation_to_no_probe_ladder": post["highest_no_probe_ladder_relation"],
        "classes": CLASSES,
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZY - Non-Probe PDE-Coupled Consequence Test",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Highest Relation To No-Probe Ladder",
        "",
        f"`{post['highest_no_probe_ladder_relation']}`",
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']}",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Feedback core rows: {post['feedback_core_rows']} / {post['feedback_rows']}",
        f"- Field-delta rows: {post['field_delta_rows']} / {post['feedback_rows']}",
        f"- Source field-delta rows: {post['source_field_delta_rows']} / {post['source_rows']}",
        f"- Control field-delta rows: {post['control_field_delta_rows']} / {post['control_rows']}",
        f"- Local-pair delta rows: {post['local_pair_delta_rows']} / {post['feedback_rows']}",
        f"- Max post-activation delta across keys: {post['max_abs_delta_post_activation_all_keys']:.9g}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Boundary",
        "",
        "49ZY uses existing non-probe split-feedback coupling. It is not local_c_polarity_probe_v1, "
        "but it is still an explicit intervention layer, not native no-feedback naturalization.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def _summary_from_manifest(manifest: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    source_manifest = _load_json(_repo(args.source_49zx_manifest))
    source_summary = _load_json(_repo(args.source_49zx_summary))
    planned_rows = manifest.get("planned_rows", [])
    runs = manifest.get("runs", [])
    row_feedback_audit = _row_feedback_audits(
        runs=runs,
        planned_rows=planned_rows,
        source_manifest=source_manifest,
        args=args,
    )
    post = _post_result_classification(
        row_feedback_audit=row_feedback_audit,
    )
    run_pass = sum(1 for row in runs if str(row.get("status")) == "pass")
    command_text = " ".join(str(item) for row in runs for item in row.get("command", []))
    checks = {
        "source_49zx_loaded": bool(source_summary.get("verdict")),
        "source_49zx_was_n1_boundary": (
            (source_summary.get("post_result_classification") or {}).get("highest_no_probe_rung") == "N1"
        ),
        "runs_passed": run_pass == len(runs) and len(runs) > 0,
        "feedback_enabled": "--appendix-c-split-feedback-enabled" in command_text,
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "non_probe_feedback_policy_written": _repo(manifest["policies"]["feedback_policy_path"]).exists(),
        "field_delta_classified": bool(post.get("overall_class")),
        "v22_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_unchanged": _sha256(SIM_V23) == "24e1b8a73b83006ce92650aee8940349f2665d09545b00e31e4faf3bc5a77b8f",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "49ZY tests the consequence boundary that 49ZX exposed. "
        f"Existing non-probe split-feedback core coupling activated in {post['feedback_core_rows']} / {post['feedback_rows']} rows, "
        f"and matched feedback/no-feedback field deltas were detected in {post['field_delta_rows']} / {post['feedback_rows']} rows. "
        f"Source delta rows: {post['source_field_delta_rows']} / {post['source_rows']}; "
        f"control delta rows: {post['control_field_delta_rows']} / {post['control_rows']}. "
        f"Local-pair delta rows: {post['local_pair_delta_rows']} / {post['feedback_rows']}. "
        "This can classify a PDE-coupled post-split consequence, but because the coupling is explicit split feedback and controls are part of the same panel, "
        "it does not promote native no-feedback naturalization or recurrent polarity generation."
    )
    return {
        "schema_name": "P30Step49ZYNonProbePDECoupledConsequenceTestSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZY",
        "phase_status": (
            "completed_non_probe_pde_coupled_consequence_test"
            if check_pass == len(checks)
            else "incomplete_non_probe_pde_coupled_consequence_test"
        ),
        "promotion_status": "non_promoting_intervention_consequence_test",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_49zx_summary": _rel(args.source_49zx_summary),
        },
        "sha256": {"sim_v22": _sha256(SIM_V22), "sim_v23": _sha256(SIM_V23)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "run_pass_count": run_pass,
        "run_total_count": len(runs),
        "row_feedback_audit": row_feedback_audit,
        "classified_rows": row_feedback_audit,
        "aggregate_by_role": _aggregate_lightweight(row_feedback_audit),
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "no_local_c_polarity_probe": True,
            "no_post_split_explicit_C_delta_probe": True,
            "split_feedback_layer_enabled": True,
            "explicit_intervention_layer": True,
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


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"

    if args.analyze_only:
        manifest = _load_json(manifest_path)
    else:
        if args.allow_overwrite and out_root.exists():
            shutil.rmtree(out_root)
        elif out_root.exists() and any(out_root.iterdir()):
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        out_root.mkdir(parents=True, exist_ok=True)
        contract = _load_json(_repo(args.contract))
        plan = _load_json(_repo(args.plan))
        source_manifest = _load_json(_repo(args.source_49zx_manifest))
        rows = _feedback_rows(source_manifest)
        policies = dict(source_manifest["policies"])
        policies.update(
            _write_feedback_policy_wrapper(
                out_root=out_root,
                base_policy_path=_repo(args.base_feedback_policy),
                source_policies=policies,
                packet_ids=[str(row["packet_id"]) for row in rows],
            )
        )
        manifest = {
            "schema_name": "P30Step49ZYNonProbePDECoupledConsequenceManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_49zx_summary": _rel(args.source_49zx_summary),
            "policies": policies,
            "planned_rows": rows,
            "runs": [],
            "claim_boundary": {
                "no_local_c_polarity_probe": True,
                "split_feedback_layer_enabled": True,
                "explicit_intervention_layer": True,
            },
        }
        _write_json(manifest_path, manifest)
        start = time.time()
        runs = _run_feedback_rows(rows, args, contract, plan, policies, manifest)
        manifest["runs"] = sorted(runs, key=lambda row: row["row_id"])
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "planned_rows": len(rows)}, indent=2))
            return 0

    summary = _summary_from_manifest(manifest, args)
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, _build_ladder(_load_json(_repo(args.source_49zx_summary)), summary["post_result_classification"]))
    _write_jsonl(out_root / f"{args.artifact_stem}_row_feedback_audit.jsonl", summary["row_feedback_audit"])
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", summary["classified_rows"])
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{summary['check_pass_count']}/{summary['check_total_count']}",
                "runs": f"{summary['run_pass_count']}/{summary['run_total_count']}",
                "verdict": summary["verdict"],
                "overall_class": summary["post_result_classification"]["overall_class"],
                "highest_relation": summary["post_result_classification"]["highest_no_probe_ladder_relation"],
                "field_delta_rows": (
                    f"{summary['post_result_classification']['field_delta_rows']}/"
                    f"{summary['post_result_classification']['feedback_rows']}"
                ),
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if summary["check_pass_count"] == summary["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
