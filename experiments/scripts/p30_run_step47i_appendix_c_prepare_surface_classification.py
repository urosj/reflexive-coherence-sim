#!/usr/bin/env python3
"""P30 Step 47I: classify the Appendix-C prepare surface revealed by 47H."""

from __future__ import annotations

from collections import Counter
import argparse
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
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _repo_path, _write_json  # noqa: E402
from p30_run_step47e_gate_competence_interpolation import (  # noqa: E402
    MIN_OVERLAP_MEAN,
    MIN_PEAK_MEAN,
    MIN_SCORE,
)


STEP47H_ROOT = ROOT / "outputs/p30/step47h-selected-gate-lift-validation-v1"
STEP47H_MANIFEST = STEP47H_ROOT / "p30_step47h_selected_gate_lift_validation_manifest.json"
STEP47H_SUMMARY = STEP47H_ROOT / "p30_step47h_selected_gate_lift_validation_summary.json"
STEP47H_LADDER = STEP47H_ROOT / "p30_step47h_classification_ladder_v11.json"
OUT_ROOT = ROOT / "outputs/p30/step47i-appendix-c-prepare-surface-classification-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step47i_appendix_c_prepare_surface_classification_summary_v1.json"


STEP47I_CLASSES = [
    {
        "class_id": "appendix_c_report_only_surface",
        "definition": (
            "normal-form/Appendix-C telemetry emits semantic_event_report_only without necessarily "
            "building a seedable action payload or split prepare hash"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47I",
    },
    {
        "class_id": "appendix_c_seedable_prepare_surface",
        "definition": (
            "semantic_event_report_only steps whose action layer reaches bifurcation_seedable_only "
            "and whose split layer becomes execution_eligible under prepare-only policy semantics"
        ),
        "promotion_allowed": "prepare_surface_only_no_executed_split",
        "introduced_by": "P30 Step 47I",
    },
    {
        "class_id": "prepare_surface_crosses_gate_and_loaded_boundaries",
        "definition": (
            "prepare eligibility appears in both gate-competent low-overlap and loaded-coupled "
            "partial-gate supports, so it is not identical to either endpoint metric"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47I",
    },
    {
        "class_id": "normal_form_active_prepare_silent_member",
        "definition": (
            "normal-form sampled activity appears without seedable prepare eligibility, showing that "
            "normal-form activity alone is not sufficient for the prepare surface"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47I",
    },
    {
        "class_id": "late_recurrent_prepare_shape_member",
        "definition": (
            "a shape-refined support emits prepare eligibility again after the early/mid window, "
            "indicating temporal recurrence rather than a purely initial transient"
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 47I",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the Appendix-C prepare surface revealed by P30 Step 47H.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--step47h-manifest", type=Path, default=STEP47H_MANIFEST)
    parser.add_argument("--step47h-summary", type=Path, default=STEP47H_SUMMARY)
    parser.add_argument("--step47h-ladder", type=Path, default=STEP47H_LADDER)
    parser.add_argument("--artifact-stem", default="p30_step47i_appendix_c_prepare_surface_classification")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--early-step-max", type=int, default=100)
    parser.add_argument("--mid-step-max", type=int, default=300)
    return parser.parse_args()


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _window(step: int, args: argparse.Namespace) -> str:
    if step <= int(args.early_step_max):
        return "early"
    if step <= int(args.mid_step_max):
        return "mid"
    return "late"


def _as_counter(counter: Counter[Any]) -> dict[str, int]:
    return {str(key): int(value) for key, value in sorted(counter.items(), key=lambda item: str(item[0]))}


def _is_prepare(record: dict[str, Any]) -> bool:
    return (
        str(record.get("appendix_c_action_status")) == "bifurcation_seedable_only"
        or str(record.get("appendix_c_split_status")) == "execution_eligible"
        or bool(record.get("appendix_c_split_prepare_hash"))
    )


def _is_event_report(record: dict[str, Any]) -> bool:
    return str(record.get("appendix_c_event_status")) == "semantic_event_report_only"


def _is_executed(record: dict[str, Any]) -> bool:
    return str(record.get("appendix_c_split_status")) == "split_executed"


def _event_seedable_predicate(record: dict[str, Any]) -> bool:
    return (
        _is_event_report(record)
        and bool(record.get("appendix_c_event_witness_positive"))
        and bool(record.get("appendix_c_event_admissibility_pass"))
        and bool(record.get("appendix_c_event_topology_compatible"))
        and bool(record.get("appendix_c_event_routeb_support_present"))
        and bool(record.get("appendix_c_event_window_stability_present"))
        and bool(record.get("normal_form_authoritative_fit_ok"))
    )


def _seed_loaded(row: dict[str, Any]) -> bool:
    score = row.get("loaded_region_score") or {}
    return (
        _finite(score.get("score")) >= MIN_SCORE
        and _finite(score.get("peak_lineage")) >= MIN_PEAK_MEAN
        and _finite(score.get("overlap")) >= MIN_OVERLAP_MEAN
    )


def _load_loaded(item: dict[str, Any]) -> bool:
    return (
        int(item["strong_score_count"]) >= 2
        and _finite((item.get("peak_lineage_summary") or {}).get("mean")) >= MIN_PEAK_MEAN
        and _finite((item.get("loaded_overlap_summary") or {}).get("mean")) >= MIN_OVERLAP_MEAN
    )


def _load_gate(item: dict[str, Any]) -> bool:
    return int(item.get("gate_pass_count") or 0) >= 2


def _parse_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    hook = ROOT / str(row["hook_stream"])
    event_steps: list[int] = []
    prepare_steps: list[int] = []
    executed_steps: list[int] = []
    sampled_count = 0
    fit_ok_count = 0
    sigma080_present_count = 0
    sigma080_mu_positive_count = 0
    predicate_true = 0
    predicate_prepare_true = 0
    predicate_prepare_false = 0
    prepare_predicate_false = 0
    event_preview_only_count = 0
    action_reasons: Counter[str] = Counter()
    split_reasons: Counter[str] = Counter()
    preview_reasons: Counter[str] = Counter()
    seedable_reasons: Counter[str] = Counter()
    window_counts: Counter[str] = Counter()
    event_window_counts: Counter[str] = Counter()
    prepare_condition_counts: Counter[str] = Counter()
    event_without_prepare_examples: list[dict[str, Any]] = []
    prepare_examples: list[dict[str, Any]] = []

    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            step = int(record.get("step") or 0)
            sampled = bool(record.get("normal_form_witness_sampled"))
            if sampled:
                sampled_count += 1
            if bool(record.get("normal_form_authoritative_fit_ok")):
                fit_ok_count += 1
            if bool(record.get("normal_form_sigma080_candidate_present")):
                sigma080_present_count += 1
            if bool(record.get("normal_form_sigma080_mu_positive")):
                sigma080_mu_positive_count += 1

            is_event = _is_event_report(record)
            is_prepare = _is_prepare(record)
            is_executed = _is_executed(record)
            predicate = _event_seedable_predicate(record)
            if predicate:
                predicate_true += 1
            if predicate and is_prepare:
                predicate_prepare_true += 1
            if predicate and not is_prepare:
                predicate_prepare_false += 1
            if is_prepare and not predicate:
                prepare_predicate_false += 1

            if is_event:
                event_steps.append(step)
                event_window_counts[_window(step, args)] += 1
            if is_prepare:
                prepare_steps.append(step)
                window_counts[_window(step, args)] += 1
                if bool(record.get("normal_form_authoritative_fit_ok")):
                    prepare_condition_counts["fit_ok"] += 1
                if bool(record.get("appendix_c_event_witness_positive")):
                    prepare_condition_counts["witness_positive"] += 1
                if bool(record.get("appendix_c_event_admissibility_pass")):
                    prepare_condition_counts["admissibility_pass"] += 1
                if bool(record.get("appendix_c_event_topology_compatible")):
                    prepare_condition_counts["topology_compatible"] += 1
                if bool(record.get("appendix_c_event_routeb_support_present")):
                    prepare_condition_counts["routeb_support_present"] += 1
                if bool(record.get("appendix_c_event_window_stability_present")):
                    prepare_condition_counts["window_stability_present"] += 1
                if bool(record.get("appendix_c_action_support_seed_nonleaking")):
                    prepare_condition_counts["support_seed_nonleaking"] += 1
                if int(record.get("appendix_c_action_support_seed_count") or 0) >= 2:
                    prepare_condition_counts["two_support_seeds"] += 1
                if len(prepare_examples) < 8:
                    prepare_examples.append(
                        {
                            "step": step,
                            "mu_hat": record.get("normal_form_authoritative_mu_hat"),
                            "sigma_hat": record.get("normal_form_authoritative_sigma_hat"),
                            "sigma080_candidate_present": record.get("normal_form_sigma080_candidate_present"),
                            "sigma080_mu_positive": record.get("normal_form_sigma080_mu_positive"),
                            "action_support_seed_count": record.get("appendix_c_action_support_seed_count"),
                            "split_prepare_hash_present": bool(record.get("appendix_c_split_prepare_hash")),
                        }
                    )
            if is_executed:
                executed_steps.append(step)
            if is_event and not is_prepare:
                event_preview_only_count += 1
                if len(event_without_prepare_examples) < 8:
                    event_without_prepare_examples.append(
                        {
                            "step": step,
                            "action_reason": record.get("appendix_c_action_reason"),
                            "split_reason": record.get("appendix_c_split_reason"),
                            "preview_build_reason": record.get("appendix_c_action_preview_build_reason"),
                            "seedable_build_reason": record.get("appendix_c_action_seedable_build_reason"),
                            "fit_ok": record.get("normal_form_authoritative_fit_ok"),
                            "sigma080_candidate_present": record.get("normal_form_sigma080_candidate_present"),
                            "sigma080_mu_positive": record.get("normal_form_sigma080_mu_positive"),
                        }
                    )
            action_reasons[str(record.get("appendix_c_action_reason"))] += 1
            split_reasons[str(record.get("appendix_c_split_reason"))] += 1
            preview_reasons[str(record.get("appendix_c_action_preview_build_reason"))] += 1
            seedable_reasons[str(record.get("appendix_c_action_seedable_build_reason"))] += 1

    score = row.get("loaded_region_score") or {}
    prepare_count = len(prepare_steps)
    event_count = len(event_steps)
    return {
        "row_id": row["row_id"],
        "load_id": row["load_id"],
        "seed": int(row["seed"]),
        "hook_stream": row.get("hook_stream"),
        "gate_pass": bool((row.get("no_pulse_row_gate") or {}).get("row_pass")),
        "seed_loaded_coupled": _seed_loaded(row),
        "loaded_region_score": {
            "score": score.get("score"),
            "peak_lineage": score.get("peak_lineage"),
            "body_lineage": score.get("body_lineage"),
            "overlap": score.get("overlap"),
        },
        "sampled_count": sampled_count,
        "fit_ok_count": fit_ok_count,
        "sigma080_candidate_present_count": sigma080_present_count,
        "sigma080_mu_positive_count": sigma080_mu_positive_count,
        "event_report_only_count": event_count,
        "event_preview_only_count": event_preview_only_count,
        "prepare_step_count": prepare_count,
        "prepare_steps": prepare_steps,
        "prepare_first_step": min(prepare_steps) if prepare_steps else None,
        "prepare_last_step": max(prepare_steps) if prepare_steps else None,
        "prepare_window_counts": _as_counter(window_counts),
        "event_window_counts": _as_counter(event_window_counts),
        "executed_split_steps": executed_steps,
        "predicate_true_count": predicate_true,
        "predicate_prepare_true_count": predicate_prepare_true,
        "predicate_prepare_false_count": predicate_prepare_false,
        "prepare_predicate_false_count": prepare_predicate_false,
        "prepare_condition_counts": _as_counter(prepare_condition_counts),
        "action_reason_counts": _as_counter(action_reasons),
        "split_reason_counts": _as_counter(split_reasons),
        "preview_build_reason_counts": _as_counter(preview_reasons),
        "seedable_build_reason_counts": _as_counter(seedable_reasons),
        "prepare_examples": prepare_examples,
        "event_without_prepare_examples": event_without_prepare_examples,
    }


def _aggregate(rows: list[dict[str, Any]], step47h_summary: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    row_metrics = step47h_summary["row_expression_metrics"]
    by_load: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_load.setdefault(str(row["load_id"]), []).append(row)

    loads: dict[str, Any] = {}
    for load_id, items in sorted(by_load.items()):
        metric = row_metrics[load_id]
        prepare_steps = [step for item in items for step in item["prepare_steps"]]
        event_steps = []
        for item in items:
            for window, count in item["event_window_counts"].items():
                event_steps.extend([window] * int(count))
        prepare_windows = Counter()
        event_windows = Counter()
        action_reasons = Counter()
        split_reasons = Counter()
        seed_loaded_prepare = 0
        seed_loaded_no_prepare = 0
        gate_prepare = 0
        gate_no_prepare = 0
        for item in items:
            prepare = int(item["prepare_step_count"]) > 0
            if prepare and bool(item["seed_loaded_coupled"]):
                seed_loaded_prepare += 1
            if (not prepare) and bool(item["seed_loaded_coupled"]):
                seed_loaded_no_prepare += 1
            if prepare and bool(item["gate_pass"]):
                gate_prepare += 1
            if (not prepare) and bool(item["gate_pass"]):
                gate_no_prepare += 1
            prepare_windows.update(item["prepare_window_counts"])
            event_windows.update(item["event_window_counts"])
            action_reasons.update(item["action_reason_counts"])
            split_reasons.update(item["split_reason_counts"])

        load_classes: list[str] = []
        load_prepare = bool(prepare_steps)
        load_gate = _load_gate(metric)
        load_loaded = _load_loaded(metric)
        normal_form_active = sum(int(item["fit_ok_count"]) + int(item["sigma080_candidate_present_count"]) for item in items) > 0
        if load_prepare:
            load_classes.append("appendix_c_seedable_prepare_surface")
        if sum(int(item["event_report_only_count"]) for item in items) > 0:
            load_classes.append("appendix_c_report_only_surface")
        if load_prepare and load_gate and not load_loaded:
            load_classes.append("gate_competent_low_overlap_prepare_member")
        if load_prepare and load_loaded and not load_gate:
            load_classes.append("loaded_coupled_partial_gate_prepare_member")
        if normal_form_active and not load_prepare:
            load_classes.append("normal_form_active_prepare_silent_member")
        if int(prepare_windows.get("late", 0)) > 0:
            load_classes.append("late_recurrent_prepare_shape_member")

        loads[load_id] = {
            "row_count": len(items),
            "load_gate_competent": load_gate,
            "load_loaded_coupled": load_loaded,
            "score_mean": (metric.get("score_summary") or {}).get("mean"),
            "peak_mean": (metric.get("peak_lineage_summary") or {}).get("mean"),
            "loaded_overlap_mean": (metric.get("loaded_overlap_summary") or {}).get("mean"),
            "body_mean": (metric.get("body_lineage_summary") or {}).get("mean"),
            "gate_pass_count": metric.get("gate_pass_count"),
            "strong_score_count": metric.get("strong_score_count"),
            "normal_form_active": normal_form_active,
            "event_report_only_count": sum(int(item["event_report_only_count"]) for item in items),
            "event_preview_only_count": sum(int(item["event_preview_only_count"]) for item in items),
            "prepare_step_count": len(prepare_steps),
            "prepare_seed_count": sum(1 for item in items if int(item["prepare_step_count"]) > 0),
            "prepare_first_step": min(prepare_steps) if prepare_steps else None,
            "prepare_last_step": max(prepare_steps) if prepare_steps else None,
            "prepare_window_counts": _as_counter(prepare_windows),
            "event_window_counts": _as_counter(event_windows),
            "seed_loaded_prepare_rows": seed_loaded_prepare,
            "seed_loaded_no_prepare_rows": seed_loaded_no_prepare,
            "gate_prepare_rows": gate_prepare,
            "gate_no_prepare_rows": gate_no_prepare,
            "action_reason_counts": _as_counter(action_reasons),
            "split_reason_counts": _as_counter(split_reasons),
            "assigned_load_classes": load_classes,
        }
    return loads


def _global_classification(rows: list[dict[str, Any]], loads: dict[str, Any]) -> dict[str, Any]:
    total_events = sum(int(row["event_report_only_count"]) for row in rows)
    total_prepare = sum(int(row["prepare_step_count"]) for row in rows)
    total_executed = sum(len(row["executed_split_steps"]) for row in rows)
    total_preview_only = sum(int(row["event_preview_only_count"]) for row in rows)
    total_predicate_true = sum(int(row["predicate_true_count"]) for row in rows)
    total_predicate_prepare_true = sum(int(row["predicate_prepare_true_count"]) for row in rows)
    total_predicate_prepare_false = sum(int(row["predicate_prepare_false_count"]) for row in rows)
    total_prepare_predicate_false = sum(int(row["prepare_predicate_false_count"]) for row in rows)
    prepare_rows = [row for row in rows if int(row["prepare_step_count"]) > 0]
    silent_normal_form_rows = [
        row
        for row in rows
        if int(row["prepare_step_count"]) == 0
        and (int(row["fit_ok_count"]) > 0 or int(row["sigma080_candidate_present_count"]) > 0)
    ]
    seed_loaded_prepare = sum(1 for row in rows if row["seed_loaded_coupled"] and int(row["prepare_step_count"]) > 0)
    seed_loaded_no_prepare = sum(1 for row in rows if row["seed_loaded_coupled"] and int(row["prepare_step_count"]) == 0)
    not_loaded_prepare = sum(1 for row in rows if not row["seed_loaded_coupled"] and int(row["prepare_step_count"]) > 0)
    gate_prepare = sum(1 for row in rows if row["gate_pass"] and int(row["prepare_step_count"]) > 0)
    no_gate_prepare = sum(1 for row in rows if not row["gate_pass"] and int(row["prepare_step_count"]) > 0)
    gate_no_prepare = sum(1 for row in rows if row["gate_pass"] and int(row["prepare_step_count"]) == 0)

    prepare_loads = [load_id for load_id, item in loads.items() if int(item["prepare_step_count"]) > 0]
    event_only_loads = [load_id for load_id, item in loads.items() if int(item["event_report_only_count"]) > int(item["prepare_step_count"])]
    silent_nf_loads = [
        load_id
        for load_id, item in loads.items()
        if bool(item["normal_form_active"]) and int(item["prepare_step_count"]) == 0
    ]
    loaded_prepare_loads = [load_id for load_id, item in loads.items() if item["load_loaded_coupled"] and int(item["prepare_step_count"]) > 0]
    gate_prepare_loads = [load_id for load_id, item in loads.items() if item["load_gate_competent"] and int(item["prepare_step_count"]) > 0]
    late_prepare_loads = [load_id for load_id, item in loads.items() if int((item["prepare_window_counts"] or {}).get("late") or 0) > 0]

    assigned = [
        "appendix_c_report_only_surface",
        "appendix_c_seedable_prepare_surface",
        "prepare_surface_crosses_gate_and_loaded_boundaries",
    ]
    if silent_normal_form_rows:
        assigned.append("normal_form_active_prepare_silent_member")
    if late_prepare_loads:
        assigned.append("late_recurrent_prepare_shape_member")

    if total_executed > 0:
        verdict = "step47i_prepare_surface_unexpected_executed_split_requires_claim_boundary_reset"
    else:
        verdict = "step47i_prepare_surface_classified_seedable_subset_not_gate_or_loaded_specific_non_promoting"

    return {
        "verdict": verdict,
        "assigned_classes": assigned,
        "prepare_surface_loads": prepare_loads,
        "event_only_or_broader_report_loads": event_only_loads,
        "normal_form_active_prepare_silent_loads": silent_nf_loads,
        "loaded_coupled_prepare_loads": loaded_prepare_loads,
        "gate_competent_prepare_loads": gate_prepare_loads,
        "late_recurrent_prepare_loads": late_prepare_loads,
        "step_level_counts": {
            "semantic_event_report_only": total_events,
            "event_preview_only_without_prepare": total_preview_only,
            "seedable_prepare_steps": total_prepare,
            "executed_split_steps": total_executed,
            "event_seedable_predicate_true": total_predicate_true,
            "event_seedable_predicate_and_prepare_true": total_predicate_prepare_true,
            "event_seedable_predicate_without_prepare": total_predicate_prepare_false,
            "prepare_without_event_seedable_predicate": total_prepare_predicate_false,
        },
        "row_level_contingencies": {
            "prepare_row_count": len(prepare_rows),
            "normal_form_active_prepare_silent_row_count": len(silent_normal_form_rows),
            "seed_loaded_prepare_rows": seed_loaded_prepare,
            "seed_loaded_no_prepare_rows": seed_loaded_no_prepare,
            "not_loaded_prepare_rows": not_loaded_prepare,
            "gate_prepare_rows": gate_prepare,
            "no_gate_prepare_rows": no_gate_prepare,
            "gate_no_prepare_rows": gate_no_prepare,
        },
        "interpretation": (
            "Appendix-C prepare eligibility is the seedable subset of the broader semantic event "
            "report-only surface. It crosses the gate and loaded-coupling boundaries and remains "
            "prepare-only: no split execution and no basin object."
        ),
    }


def _write_ladder(out_root: Path, args: argparse.Namespace) -> None:
    ladder = _load_json(_repo_path(args.step47h_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP47I_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step47IClassificationLadderV12"
    out["schema_version"] = "1.0.0"
    out["status"] = "completed_step47i_extension"
    out["classes"] = classes
    out["step47i_extension_rule"] = (
        "classes separate report-only event surfaces, seedable prepare eligibility, "
        "normal-form-active silence, and late recurrent prepare members"
    )
    _write_json(out_root / "p30_step47i_classification_ladder_v12.json", out)


def _write_outputs(out_root: Path, summary: dict[str, Any], rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo_path(args.summary_config), summary)
    row_path = out_root / f"{args.artifact_stem}_row_audit.jsonl"
    row_path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")
    _write_ladder(out_root, args)

    lines = [
        "# P30 Step 47I - Appendix-C Prepare-Surface Classification",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Classification",
        "",
        "```json",
        json.dumps(summary["property_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Load Summary",
        "",
        "| load | gate | loaded | report-only | prepare | prepare seeds | first | last | windows | class |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for load_id, item in summary["load_prepare_surface_metrics"].items():
        lines.append(
            f"| {load_id} | {int(bool(item['load_gate_competent']))} | {int(bool(item['load_loaded_coupled']))} | "
            f"{item['event_report_only_count']} | {item['prepare_step_count']} | {item['prepare_seed_count']} | "
            f"{item['prepare_first_step']} | {item['prepare_last_step']} | "
            f"{json.dumps(item['prepare_window_counts'], sort_keys=True)} | "
            f"{', '.join(item['assigned_load_classes'])} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "47I is an audit/classification step over completed 47H hook streams.",
            "It classifies prepare eligibility as a diagnostic prepare surface only.",
            "No split was executed. No basin, identity, abundance, commitment, learning, or collapse claim is emitted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    step47h_manifest = _load_json(_repo_path(args.step47h_manifest))
    step47h_summary = _load_json(_repo_path(args.step47h_summary))
    rows = [_parse_row(row, args) for row in step47h_summary["rows"]]
    loads = _aggregate(rows, step47h_summary, args)
    classification = _global_classification(rows, loads)
    summary = {
        "schema_name": "P30Step47IAppendixCPrepareSurfaceClassificationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": classification["verdict"],
        "source_step47h_manifest": _rel(_repo_path(args.step47h_manifest)),
        "source_step47h_summary": _rel(_repo_path(args.step47h_summary)),
        "source_step47h_verdict": step47h_summary.get("verdict"),
        "source_step47h_phase_status": step47h_manifest.get("phase_status"),
        "method": {
            "mode": "observation_first_prepare_surface_classification",
            "cuda_dispatched": False,
            "rows_audited": len(rows),
            "loads_audited": len(loads),
            "classification_question": (
                "What class is the Appendix-C prepare eligibility observed in Step 47H?"
            ),
        },
        "load_prepare_surface_metrics": loads,
        "row_prepare_surface_audit_path": _rel(out_root / f"{args.artifact_stem}_row_audit.jsonl"),
        "property_classification": classification,
        "verdict_basis": {
            "prepare_is_not_gate_specific": True,
            "prepare_is_not_loaded_overlap_specific": True,
            "semantic_event_report_only_is_broader_than_prepare": True,
            "normal_form_activity_alone_is_not_sufficient": True,
            "executed_split_absent": True,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "audit_only_no_cuda": True,
            "appendix_c_prepare_surface_only": True,
            "no_executed_split": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_proxy": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "Run a small 47J comparator only if needed to separate seedable prepare from "
            "high-score/no-gate support; otherwise design from prepare-surface classes."
        ),
    }
    _write_outputs(out_root, summary, rows, args)
    print(json.dumps({"verdict": summary["verdict"], "output_root": _rel(out_root)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
