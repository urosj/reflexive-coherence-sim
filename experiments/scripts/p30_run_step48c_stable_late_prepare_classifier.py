#!/usr/bin/env python3
"""P30 Step 48C: classify Step 48B stable/late prepare surfaces before split."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402


STEP48B_SUMMARY = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_summary.json"
)
STEP48A_SUMMARY = (
    ROOT
    / "outputs/p30/step48a-prepare-to-split-ladder-bridge-v1/"
    / "p30_step48a_prepare_to_split_ladder_bridge_summary.json"
)
STEP48B_LADDER = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_classification_ladder_v14.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48c-stable-late-prepare-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48c_stable_late_prepare_classifier_summary_v1.json"


STEP48C_CLASSES = [
    {
        "class_id": "step48c_loaded_late_prepare_anchor",
        "definition": (
            "Stable seedable prepare member with loaded-overlap coupling and late "
            "prepare recurrence above the Step 47G late anchor."
        ),
        "promotion_allowed": "bounded_prepare_surface_anchor_only",
        "introduced_by": "P30 Step 48C",
    },
    {
        "class_id": "step48c_gate_adjacent_prepare_comparator",
        "definition": (
            "Stable seedable prepare member that preserves the stronger gate axis "
            "while not matching the best loaded/late recurrence axis."
        ),
        "promotion_allowed": "comparator_or_pair_anchor_only",
        "introduced_by": "P30 Step 48C",
    },
    {
        "class_id": "step48c_overcap_late_suppressed_prepare_member",
        "definition": (
            "Stable seedable prepare member where the larger cap preserves prepare "
            "but suppresses late recurrence and gate competence."
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48C",
    },
    {
        "class_id": "step48c_gate_late_axis_split",
        "definition": "The best loaded/late prepare member and best gate member are different supports.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48C",
    },
    {
        "class_id": "step48c_no_singleton_execute_anchor",
        "definition": (
            "No single support simultaneously reaches stable prepare, strong late "
            "recurrence, loaded-overlap coupling, and gate competence."
        ),
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48C",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 48B stable/late prepare surfaces before execute-split branching.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step48b-summary", type=Path, default=STEP48B_SUMMARY)
    parser.add_argument("--step48a-summary", type=Path, default=STEP48A_SUMMARY)
    parser.add_argument("--step48b-ladder", type=Path, default=STEP48B_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step48c_stable_late_prepare_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--min-loaded-overlap", type=float, default=0.60)
    parser.add_argument("--required-gate-pass-count", type=int, default=2)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _ratio(numerator: float, denominator: float) -> float:
    if denominator <= 0:
        return 0.0
    return float(numerator) / float(denominator)


def _append_classes(ladder: dict[str, Any]) -> dict[str, Any]:
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP48C_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48CStableLatePrepareClassifierLadderV15"
    out["schema_version"] = "1.0.0"
    out["status"] = "step48c_loaded_late_gate_axis_split_classified"
    out["classes"] = classes
    out["step48c_added_classes"] = [item["class_id"] for item in STEP48C_CLASSES]
    return out


def _load_context(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    step48b = _load_json(_repo(args.step48b_summary))
    step48a = _load_json(_repo(args.step48a_summary))
    ladder = _load_json(_repo(args.step48b_ladder))
    return step48b, step48a, ladder


def _classify_loads(step48b: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    expression = step48b["row_expression_metrics"]
    prepare = step48b["prepare_surface_metrics"]
    exposure = step48b.get("source_exposure_metrics") or {}
    anchor_late = int(step48b["property_classification"].get("anchor_late_prepare_count") or 0)
    rows: dict[str, Any] = {}
    for load_id in sorted(prepare):
        p = prepare[load_id]
        e = expression[load_id]
        x = exposure.get(load_id) or {}
        row_count = int(e.get("row_count") or 0)
        gate_count = int(e.get("gate_pass_count") or 0)
        prepare_seed_count = int(p.get("prepare_seed_count") or 0)
        prepare_count = int(p.get("prepare_step_count") or 0)
        event_count = int(p.get("event_report_only_count") or 0)
        late_count = int(p.get("late_prepare_count") or 0)
        overlap_mean = float(e["loaded_overlap_summary"]["mean"])
        score_mean = float(e["score_summary"]["mean"])
        body_mean = float(e["body_lineage_summary"]["mean"])
        peak_mean = float(e["peak_lineage_summary"]["mean"])
        stable = row_count > 0 and prepare_seed_count == row_count
        gate_competent = gate_count >= int(args.required_gate_pass_count)
        loaded_coupled = overlap_mean >= float(args.min_loaded_overlap)
        late_recurrent = late_count > 0
        late_strong = late_count > anchor_late
        classes: list[str] = []
        if stable:
            classes.append("step48b_stable_seedable_prepare_candidate")
        if late_recurrent:
            classes.append("step48b_late_recurrent_seedable_prepare_candidate")
        if stable and late_strong and loaded_coupled:
            classes.append("step48c_loaded_late_prepare_anchor")
        if stable and gate_competent and not late_strong:
            classes.append("step48c_gate_adjacent_prepare_comparator")
        if stable and late_count == 0:
            classes.append("step48c_overcap_late_suppressed_prepare_member")
        singleton_ready = bool(stable and late_strong and loaded_coupled and gate_competent)
        if singleton_ready:
            classes.append("step48c_singleton_execute_anchor_candidate")
        rows[load_id] = {
            "load_id": load_id,
            "assigned_classes": classes,
            "stable_prepare": stable,
            "gate_competent": gate_competent,
            "loaded_coupled": loaded_coupled,
            "late_recurrent": late_recurrent,
            "late_strong_over_47g_anchor": late_strong,
            "singleton_execute_anchor_candidate": singleton_ready,
            "row_count": row_count,
            "score_mean": score_mean,
            "peak_lineage_mean": peak_mean,
            "body_lineage_mean": body_mean,
            "loaded_overlap_mean": overlap_mean,
            "loaded_overlap_min": float(e["loaded_overlap_summary"]["min"]),
            "gate_pass_count": gate_count,
            "gate_pass_fraction": _ratio(gate_count, row_count),
            "prepare_seed_count": prepare_seed_count,
            "prepare_step_count": prepare_count,
            "late_prepare_count": late_count,
            "prepare_window_counts": p.get("prepare_window_counts") or {},
            "event_report_only_count": event_count,
            "prepare_to_event_ratio": _ratio(prepare_count, event_count),
            "late_to_prepare_ratio": _ratio(late_count, prepare_count),
            "source_role": x.get("row_role"),
            "shape_strategy": x.get("shape_strategy"),
            "shape_meta": x.get("shape_meta"),
            "overlap_with_proposal_B_body": x.get("overlap_with_proposal_B_body"),
            "overlap_with_shared_body": x.get("overlap_with_shared_body"),
        }
    return rows


def _rankings(rows: dict[str, Any]) -> dict[str, Any]:
    by_loaded_late = sorted(
        rows,
        key=lambda load_id: (
            rows[load_id]["late_prepare_count"],
            rows[load_id]["loaded_overlap_mean"],
            rows[load_id]["prepare_step_count"],
            rows[load_id]["score_mean"],
        ),
        reverse=True,
    )
    by_gate = sorted(
        rows,
        key=lambda load_id: (
            rows[load_id]["gate_pass_count"],
            rows[load_id]["late_prepare_count"],
            rows[load_id]["loaded_overlap_mean"],
            rows[load_id]["score_mean"],
        ),
        reverse=True,
    )
    by_balanced = sorted(
        rows,
        key=lambda load_id: (
            rows[load_id]["stable_prepare"],
            min(rows[load_id]["gate_pass_fraction"], 1.0),
            rows[load_id]["late_to_prepare_ratio"],
            rows[load_id]["loaded_overlap_mean"],
        ),
        reverse=True,
    )
    return {
        "by_loaded_late_prepare": by_loaded_late,
        "by_gate_adjacency": by_gate,
        "by_balanced_gate_late_overlap_proxy": by_balanced,
    }


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    step48b, step48a, ladder = _load_context(args)
    rows = _classify_loads(step48b, args)
    rankings = _rankings(rows)
    top_loaded_late = rankings["by_loaded_late_prepare"][0] if rankings["by_loaded_late_prepare"] else None
    top_gate = rankings["by_gate_adjacency"][0] if rankings["by_gate_adjacency"] else None
    singleton_candidates = [
        load_id for load_id, item in rows.items() if item["singleton_execute_anchor_candidate"]
    ]
    loaded_late_anchors = [
        load_id for load_id, item in rows.items() if "step48c_loaded_late_prepare_anchor" in item["assigned_classes"]
    ]
    gate_comparators = [
        load_id for load_id, item in rows.items() if "step48c_gate_adjacent_prepare_comparator" in item["assigned_classes"]
    ]
    suppressed = [
        load_id
        for load_id, item in rows.items()
        if "step48c_overcap_late_suppressed_prepare_member" in item["assigned_classes"]
    ]
    axis_split = bool(top_loaded_late and top_gate and top_loaded_late != top_gate)
    assigned_classes: list[str] = []
    if loaded_late_anchors:
        assigned_classes.append("step48c_loaded_late_prepare_anchor")
    if gate_comparators:
        assigned_classes.append("step48c_gate_adjacent_prepare_comparator")
    if suppressed:
        assigned_classes.append("step48c_overcap_late_suppressed_prepare_member")
    if axis_split:
        assigned_classes.append("step48c_gate_late_axis_split")
    if not singleton_candidates:
        assigned_classes.append("step48c_no_singleton_execute_anchor")

    if axis_split and not singleton_candidates:
        verdict = "step48c_loaded_late_and_gate_adjacent_axes_split_no_singleton_execute_anchor_non_promoting"
    elif singleton_candidates:
        verdict = "step48c_singleton_execute_anchor_candidate_classified_non_promoting"
    else:
        verdict = "step48c_stable_prepare_classified_no_execute_anchor_non_promoting"

    summary = {
        "schema_name": "P30Step48CStableLatePrepareClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": verdict,
        "source_step48b_summary": _rel(_repo(args.step48b_summary)),
        "source_step48a_summary": _rel(_repo(args.step48a_summary)),
        "source_step48b_verdict": step48b.get("verdict"),
        "source_step48a_verdict": step48a.get("verdict"),
        "method": {
            "mode": "post_48b_observation_first_classification",
            "cuda_dispatched": False,
            "classification_question": (
                "Given the observed stable/late prepare surfaces, what class is this property, "
                "and is any single support ready to serve as the next execute-split anchor?"
            ),
            "min_loaded_overlap": float(args.min_loaded_overlap),
            "required_gate_pass_count": int(args.required_gate_pass_count),
        },
        "axis_thresholds": {
            "stable_prepare": "prepare_seed_count == row_count",
            "loaded_coupled": f"loaded_overlap_mean >= {float(args.min_loaded_overlap):.2f}",
            "gate_competent": f"gate_pass_count >= {int(args.required_gate_pass_count)}",
            "late_strong": "late_prepare_count > Step 47G anchor late count",
            "singleton_execute_anchor_candidate": (
                "stable_prepare and loaded_coupled and gate_competent and late_strong"
            ),
        },
        "anchor_late_prepare_count": step48b["property_classification"].get("anchor_late_prepare_count"),
        "assigned_classes": assigned_classes,
        "rows": rows,
        "rankings": rankings,
        "top_loaded_late_prepare": top_loaded_late,
        "top_gate_adjacency": top_gate,
        "loaded_late_prepare_anchors": loaded_late_anchors,
        "gate_adjacent_prepare_comparators": gate_comparators,
        "late_suppressed_members": suppressed,
        "singleton_execute_anchor_candidates": singleton_candidates,
        "axis_split": {
            "gate_late_axes_split": axis_split,
            "interpretation": (
                "The best late/loaded prepare member and the best gate member are different supports."
                if axis_split
                else "The same support leads both late/loaded prepare and gate axes."
            ),
        },
        "classification_result": {
            "primary_anchor": top_loaded_late,
            "paired_comparator": top_gate if axis_split else None,
            "do_not_use_singleton_execute_split": not bool(singleton_candidates),
            "reason": (
                "48B_y3180_northcap30 improves the loaded/late prepare axis, but "
                "48B_y3170_northcap40 is the stronger gate-adjacent member. The "
                "axes remain split, so the next branch should preserve both as a "
                "paired anchor/comparator rather than prematurely executing split "
                "on one singleton."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "audit_only_no_cuda": True,
            "no_execute_split_requested": True,
            "no_executed_split_claim": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "P30 Step 48D should run a bounded paired-anchor execute-eligibility design "
            "only after preserving 48C's axis split: 48B_y3180_northcap30 as loaded/"
            "late prepare anchor, 48B_y3170_northcap40 as gate-adjacent comparator. "
            "If execute_split is enabled, it must be explicitly labeled as first "
            "split-execution probe, not basin proof."
        ),
    }
    return summary, _append_classes(ladder)


def _write_outputs(summary: dict[str, Any], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step48c_classification_ladder_v15.json", ladder)
    lines = [
        "# P30 Step 48C - Stable/Late Prepare Classifier",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Assigned Classes",
        "",
        "```text",
        "\n".join(summary["assigned_classes"]),
        "```",
        "",
        "## Rows",
        "",
        "| load | score | overlap | gate | prepare seeds | prepare | late | classes |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for load_id, item in summary["rows"].items():
        lines.append(
            f"| {load_id} | {_fmt(item['score_mean'])} | {_fmt(item['loaded_overlap_mean'])} | "
            f"{item['gate_pass_count']} / {item['row_count']} | "
            f"{item['prepare_seed_count']} / {item['row_count']} | "
            f"{item['prepare_step_count']} | {item['late_prepare_count']} | "
            f"{', '.join(item['assigned_classes'])} |"
        )
    lines.extend(
        [
            "",
            "## Classification",
            "",
            "```text",
            f"top_loaded_late_prepare: {summary['top_loaded_late_prepare']}",
            f"top_gate_adjacency:      {summary['top_gate_adjacency']}",
            f"singleton_execute_anchor_candidates: {summary['singleton_execute_anchor_candidates']}",
            "",
            summary["classification_result"]["reason"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "Step 48C is audit-only. It classifies the Step 48B surfaces before any",
            "execute-split branch. It does not execute split and does not promote a",
            "basin, identity, abundance, commitment, learning, collapse, or persistence claim.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, ladder = _summary(args)
    _write_outputs(summary, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
