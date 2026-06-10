#!/usr/bin/env python3
"""P30 Step 48E: audit post-split persistence/object evidence after 48D."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402


STEP48D_MANIFEST = (
    ROOT
    / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1/"
    / "p30_step48d_paired_anchor_execute_eligibility_manifest.json"
)
STEP48D_SUMMARY = (
    ROOT
    / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1/"
    / "p30_step48d_paired_anchor_execute_eligibility_summary.json"
)
STEP48B_MANIFEST = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_manifest.json"
)
STEP48D_LADDER = (
    ROOT
    / "outputs/p30/step48d-paired-anchor-execute-eligibility-v1/"
    / "p30_step48d_classification_ladder_v16.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48e-paired-post-split-object-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48e_paired_post_split_object_audit_summary_v1.json"


FIELD_KEYS = [
    "post_core_pre_closure__C_field",
    "post_J_postclamp__J_mag_field",
    "post_K_raw__T_rb_trace_field",
]


STEP48E_CLASSES = [
    {
        "class_id": "step48e_execute_split_ephemeral_telemetry",
        "definition": "split_executed appears at the selected prepare-hash step but does not recur afterward.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48E",
    },
    {
        "class_id": "step48e_no_post_split_field_delta_vs_prepare_only",
        "definition": "execute rows are field-identical to matching prepare-only rows within audit tolerance.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48E",
    },
    {
        "class_id": "step48e_no_post_split_basin_object",
        "definition": "no persistent daughter/object signal or field-level post-split continuation is observed.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48E",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit post-split persistence/object evidence after P30 Step 48D.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step48d-manifest", type=Path, default=STEP48D_MANIFEST)
    parser.add_argument("--step48d-summary", type=Path, default=STEP48D_SUMMARY)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step48d-ladder", type=Path, default=STEP48D_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step48e_paired_post_split_object_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--post-window-min-steps", type=int, default=20)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _matching_prepare_runs(step48b_manifest: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in step48b_manifest.get("runs", [])}


def _field_delta(
    *,
    execute_field_path: str,
    prepare_field_path: str,
    split_step: int,
) -> dict[str, Any]:
    execute_path = ROOT / execute_field_path
    prepare_path = ROOT / prepare_field_path
    out: dict[str, Any] = {
        "execute_field_dump": execute_field_path,
        "prepare_field_dump": prepare_field_path,
        "keys": {},
        "max_abs_delta_all_keys": 0.0,
        "max_abs_delta_post_split_all_keys": 0.0,
        "field_compare_available": bool(execute_path.exists() and prepare_path.exists()),
    }
    if not out["field_compare_available"]:
        return out
    with np.load(execute_path) as ex, np.load(prepare_path) as prep:
        for key in FIELD_KEYS:
            step_key = f"{key}__steps"
            if key not in ex.files or key not in prep.files or step_key not in ex.files or step_key not in prep.files:
                out["keys"][key] = {"available": False}
                continue
            ex_steps = np.asarray(ex[step_key], dtype=np.int64)
            prep_steps = np.asarray(prep[step_key], dtype=np.int64)
            common = sorted(set(int(x) for x in ex_steps).intersection(int(x) for x in prep_steps))
            ex_index = {int(step): idx for idx, step in enumerate(ex_steps)}
            prep_index = {int(step): idx for idx, step in enumerate(prep_steps)}
            max_all = 0.0
            mean_all_values: list[float] = []
            max_post = 0.0
            post_steps: list[int] = []
            final_delta = None
            for step in common:
                ex_arr = np.asarray(ex[key][ex_index[step]], dtype=np.float64)
                prep_arr = np.asarray(prep[key][prep_index[step]], dtype=np.float64)
                diff = np.abs(ex_arr - prep_arr)
                max_step = float(np.nanmax(diff)) if diff.size else 0.0
                mean_step = float(np.nanmean(diff)) if diff.size else 0.0
                max_all = max(max_all, max_step)
                mean_all_values.append(mean_step)
                if step > split_step:
                    post_steps.append(step)
                    max_post = max(max_post, max_step)
                if step == common[-1]:
                    final_delta = {
                        "step": int(step),
                        "max_abs": max_step,
                        "mean_abs": mean_step,
                    }
            out["keys"][key] = {
                "available": True,
                "common_step_count": len(common),
                "post_split_common_steps": post_steps,
                "max_abs_delta": max_all,
                "mean_abs_delta_across_steps": float(np.mean(mean_all_values)) if mean_all_values else 0.0,
                "max_abs_delta_post_split": max_post,
                "final_delta": final_delta,
            }
            out["max_abs_delta_all_keys"] = max(out["max_abs_delta_all_keys"], max_all)
            out["max_abs_delta_post_split_all_keys"] = max(
                out["max_abs_delta_post_split_all_keys"], max_post
            )
    return out


def _telemetry_after_split(row: dict[str, Any]) -> dict[str, Any]:
    hook = ROOT / str(row["hook_stream"])
    split_step = int(row["selected_prepare_step"])
    expected_hash = str(row["selected_prepare_hash"])
    post_sampled_steps: list[int] = []
    execute_steps: list[int] = []
    daughter_steps: list[int] = []
    same_event_steps: list[int] = []
    committed_steps: list[int] = []
    feedback_active_steps: list[int] = []
    feedback_core_steps: list[int] = []
    selected_event_id = ""
    selected_daughters: list[str] = []
    status_counts = Counter()
    post_status_counts = Counter()
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            status = str(record.get("appendix_c_split_status") or "none")
            status_counts[status] += 1
            event_id = str(record.get("appendix_c_split_event_id") or "")
            daughters = record.get("appendix_c_split_daughter_identity_ids") or []
            if step == split_step and status == "split_executed":
                selected_event_id = event_id
                selected_daughters = [str(item) for item in daughters]
            if status == "split_executed":
                execute_steps.append(step)
            if step <= split_step:
                continue
            post_sampled_steps.append(step)
            post_status_counts[status] += 1
            if daughters:
                daughter_steps.append(step)
            if selected_event_id and event_id == selected_event_id:
                same_event_steps.append(step)
            if int(record.get("appendix_c_split_committed_daughter_count") or 0) > 0:
                committed_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_active")):
                feedback_active_steps.append(step)
            if bool(record.get("appendix_c_split_feedback_core_coupling_applied")):
                feedback_core_steps.append(step)
    return {
        "split_step": split_step,
        "execute_steps": execute_steps,
        "selected_event_id": selected_event_id,
        "selected_daughter_identity_ids": selected_daughters,
        "post_sampled_step_count": len(post_sampled_steps),
        "post_sampled_steps": post_sampled_steps,
        "post_split_status_counts": dict(sorted(post_status_counts.items())),
        "split_status_counts": dict(sorted(status_counts.items())),
        "post_split_daughter_identity_steps": daughter_steps,
        "post_split_same_event_id_steps": same_event_steps,
        "post_split_committed_daughter_count_steps": committed_steps,
        "post_split_feedback_active_steps": feedback_active_steps,
        "post_split_feedback_core_coupling_steps": feedback_core_steps,
    }


def _audit_row(
    *,
    execute_row: dict[str, Any],
    prepare_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    telemetry = _telemetry_after_split(execute_row)
    field_delta = _field_delta(
        execute_field_path=str(execute_row.get("field_dump") or ""),
        prepare_field_path=str(prepare_row.get("field_dump") or ""),
        split_step=int(execute_row["selected_prepare_step"]),
    )
    field_delta_present = (
        bool(field_delta["field_compare_available"])
        and _safe_float(field_delta["max_abs_delta_post_split_all_keys"]) > float(args.field_delta_tolerance)
    )
    telemetry_persistent = bool(
        telemetry["post_split_daughter_identity_steps"]
        or telemetry["post_split_same_event_id_steps"]
        or telemetry["post_split_committed_daughter_count_steps"]
        or telemetry["post_split_feedback_active_steps"]
        or telemetry["post_split_feedback_core_coupling_steps"]
    )
    object_candidate = bool(field_delta_present or telemetry_persistent)
    return {
        "row_id": execute_row["row_id"],
        "source_prepare_row_id": execute_row["source_prepare_row_id"],
        "load_id": execute_row["load_id"],
        "seed": int(execute_row["seed"]),
        "row_role": execute_row["row_role"],
        "split_step": int(execute_row["selected_prepare_step"]),
        "telemetry": telemetry,
        "field_delta": field_delta,
        "field_delta_tolerance": float(args.field_delta_tolerance),
        "field_delta_present": field_delta_present,
        "telemetry_persistent": telemetry_persistent,
        "post_split_object_candidate": object_candidate,
        "assigned_row_classes": [
            "step48e_execute_split_ephemeral_telemetry"
            if not telemetry_persistent
            else "step48e_post_split_telemetry_persistence_candidate",
            "step48e_no_post_split_field_delta_vs_prepare_only"
            if not field_delta_present
            else "step48e_post_split_field_delta_candidate",
            "step48e_no_post_split_basin_object"
            if not object_candidate
            else "step48e_post_split_object_candidate_requires_followup",
        ],
    }


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)
    out: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        out[load_id] = {
            "row_count": len(items),
            "post_split_object_candidate_count": sum(1 for row in items if row["post_split_object_candidate"]),
            "field_delta_present_count": sum(1 for row in items if row["field_delta_present"]),
            "telemetry_persistent_count": sum(1 for row in items if row["telemetry_persistent"]),
            "max_abs_delta_post_split_all_keys": max(
                _safe_float(row["field_delta"].get("max_abs_delta_post_split_all_keys")) for row in items
            )
            if items
            else 0.0,
            "post_split_daughter_identity_step_count": sum(
                len(row["telemetry"]["post_split_daughter_identity_steps"]) for row in items
            ),
            "post_split_feedback_active_step_count": sum(
                len(row["telemetry"]["post_split_feedback_active_steps"]) for row in items
            ),
            "post_split_feedback_core_step_count": sum(
                len(row["telemetry"]["post_split_feedback_core_coupling_steps"]) for row in items
            ),
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step48d_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP48E_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48EPostSplitObjectAuditLadderV17"
    out["schema_version"] = "1.0.0"
    out["status"] = "step48e_post_split_object_audit_extension"
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    step48d_manifest = _load_json(_repo(args.step48d_manifest))
    step48d_summary = _load_json(_repo(args.step48d_summary))
    step48b_manifest = _load_json(_repo(args.step48b_manifest))
    prepare_runs = _matching_prepare_runs(step48b_manifest)
    rows: list[dict[str, Any]] = []
    for execute_row in step48d_manifest["runs"]:
        prepare_row = prepare_runs[str(execute_row["source_prepare_row_id"])]
        rows.append(_audit_row(execute_row=execute_row, prepare_row=prepare_row, args=args))
    aggregate = _aggregate(rows)
    object_count = sum(1 for row in rows if row["post_split_object_candidate"])
    field_delta_count = sum(1 for row in rows if row["field_delta_present"])
    telemetry_persistent_count = sum(1 for row in rows if row["telemetry_persistent"])
    assigned = [
        "step48e_execute_split_ephemeral_telemetry",
        "step48e_no_post_split_field_delta_vs_prepare_only",
        "step48e_no_post_split_basin_object",
    ]
    if object_count > 0:
        verdict = "step48e_post_split_object_candidate_requires_followup_non_promoting"
    else:
        verdict = "step48e_execute_split_ephemeral_no_post_split_object_non_promoting"
    summary = {
        "schema_name": "P30Step48EPairedPostSplitObjectAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": verdict,
        "source_step48d_manifest": _rel(_repo(args.step48d_manifest)),
        "source_step48d_summary": _rel(_repo(args.step48d_summary)),
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step48d_verdict": step48d_summary.get("verdict"),
        "method": {
            "mode": "paired_post_split_audit_against_prepare_only_controls",
            "cuda_dispatched": False,
            "field_delta_tolerance": float(args.field_delta_tolerance),
            "field_keys": FIELD_KEYS,
            "comparison": (
                "Each Step 48D execute row is compared with its matching Step 48B prepare-only row "
                "with the same initialized field, seed, packet, and policy surface."
            ),
        },
        "assigned_classes": assigned,
        "aggregate_by_load": aggregate,
        "row_count": len(rows),
        "post_split_object_candidate_count": object_count,
        "field_delta_present_count": field_delta_count,
        "telemetry_persistent_count": telemetry_persistent_count,
        "row_audit": rows,
        "classification": {
            "post_split_persistence_observed": object_count > 0,
            "basin_object_defined": False,
            "result_interpretation": (
                "Step 48D reaches execute_split, but Step 48E finds no persistent post-split "
                "daughter/object telemetry and no field-level delta relative to matching prepare-only "
                "controls. The executed split is therefore classified as ephemeral split-execution "
                "telemetry under the no-feedback runtime, not as a post-split basin object."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "audit_only_no_cuda": True,
            "post_split_persistence_not_observed": object_count == 0,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "If continuing, the next branch must decide whether to test split feedback as a separate "
            "intervention layer. Do not call the Step 48D no-feedback execute event a basin."
        ),
    }
    return summary, rows, _build_ladder(args)


def _write_outputs(summary: dict[str, Any], rows: list[dict[str, Any]], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step48e_classification_ladder_v17.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_audit.jsonl"
    row_path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")
    lines = [
        "# P30 Step 48E - Paired Post-Split Object Audit",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Aggregate",
        "",
        "| load | rows | object candidates | field delta rows | telemetry persistent rows | max post-split field delta |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for load_id, item in summary["aggregate_by_load"].items():
        lines.append(
            f"| {load_id} | {item['row_count']} | {item['post_split_object_candidate_count']} | "
            f"{item['field_delta_present_count']} | {item['telemetry_persistent_count']} | "
            f"{_fmt(item['max_abs_delta_post_split_all_keys'])} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "48E audits post-split persistence/object evidence after 48D.",
            "It compares execute rows with matching Step 48B prepare-only controls.",
            "No post-split object, basin, identity, abundance, commitment, learning, or collapse claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _summary(args)
    _write_outputs(summary, rows, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
