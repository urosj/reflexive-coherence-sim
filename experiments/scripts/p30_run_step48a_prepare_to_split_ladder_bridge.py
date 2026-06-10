#!/usr/bin/env python3
"""P30 Step 48A: bridge Step 47I observations into the prepare-to-split ladder."""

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
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402


STEP47I_SUMMARY = (
    ROOT
    / "outputs/p30/step47i-appendix-c-prepare-surface-classification-v1/"
    / "p30_step47i_appendix_c_prepare_surface_classification_summary.json"
)
STEP47I_LADDER = (
    ROOT
    / "outputs/p30/step47i-appendix-c-prepare-surface-classification-v1/"
    / "p30_step47i_classification_ladder_v12.json"
)
OUT_ROOT = ROOT / "outputs/p30/step48a-prepare-to-split-ladder-bridge-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step48a_prepare_to_split_ladder_bridge_summary_v1.json"


STEP48_CLASSES = [
    {
        "class_id": "step48_report_only_surface",
        "definition": "Appendix-C semantic_event_report_only activity, without requiring seedable prepare.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48A",
    },
    {
        "class_id": "step48_seedable_prepare_surface",
        "definition": "Action seedable-only and split execution-eligible prepare surface under prepare-only policy.",
        "promotion_allowed": "prepare_surface_only",
        "introduced_by": "P30 Step 48A",
    },
    {
        "class_id": "step48_stable_seedable_prepare_surface",
        "definition": "Seedable prepare appears in all tested seeds for a support object.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48A",
    },
    {
        "class_id": "step48_recurrent_seedable_prepare_surface",
        "definition": "Seedable prepare appears in more than one temporal window.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48A",
    },
    {
        "class_id": "step48_late_recurrent_seedable_prepare_surface",
        "definition": "Seedable prepare recurs into the late window after the initial/mid transient.",
        "promotion_allowed": "bounded_next_design_anchor_only",
        "introduced_by": "P30 Step 48A",
    },
    {
        "class_id": "step48_execute_split_unreached",
        "definition": "The prepare ladder has not yet produced an executed split row.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 48A",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Bridge P30 Step 47I into the Step 48 prepare-to-split ladder.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--step47i-summary", type=Path, default=STEP47I_SUMMARY)
    parser.add_argument("--step47i-ladder", type=Path, default=STEP47I_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step48a_prepare_to_split_ladder_bridge")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _window_count(item: dict[str, Any]) -> int:
    return sum(1 for value in (item.get("prepare_window_counts") or {}).values() if int(value) > 0)


def _class_for_load(load_id: str, item: dict[str, Any]) -> list[str]:
    classes: list[str] = []
    report = int(item.get("event_report_only_count") or 0) > 0
    prepare = int(item.get("prepare_step_count") or 0) > 0
    stable = int(item.get("prepare_seed_count") or 0) == int(item.get("row_count") or 3)
    recurrent = _window_count(item) >= 2
    late = int((item.get("prepare_window_counts") or {}).get("late") or 0) > 0
    if report:
        classes.append("step48_report_only_surface")
    if prepare:
        classes.append("step48_seedable_prepare_surface")
    if stable and prepare:
        classes.append("step48_stable_seedable_prepare_surface")
    if recurrent and prepare:
        classes.append("step48_recurrent_seedable_prepare_surface")
    if late:
        classes.append("step48_late_recurrent_seedable_prepare_surface")
    if report and not prepare:
        classes.append("normal_form_active_prepare_silent_member")
    return classes


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step47i_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {item["class_id"] for item in classes}
    for item in STEP48_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step48PrepareToSplitLadderV13"
    out["schema_version"] = "1.0.0"
    out["status"] = "step48_ladder_defined_from_step47i"
    out["classes"] = classes
    out["step48_ladder"] = [
        "step48_report_only_surface",
        "step48_seedable_prepare_surface",
        "step48_stable_seedable_prepare_surface",
        "step48_recurrent_seedable_prepare_surface",
        "step48_late_recurrent_seedable_prepare_surface",
        "execute_split_candidate_future",
        "executed_split_future",
        "post_split_persistence_basin_object_audit_future",
    ]
    return out


def _summary(step47i: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    loads = step47i["load_prepare_surface_metrics"]
    mapped: dict[str, Any] = {}
    for load_id, item in loads.items():
        mapped[load_id] = {
            "source_step47i_classes": item.get("assigned_load_classes"),
            "step48_classes": _class_for_load(load_id, item),
            "event_report_only_count": item.get("event_report_only_count"),
            "prepare_step_count": item.get("prepare_step_count"),
            "prepare_seed_count": item.get("prepare_seed_count"),
            "prepare_window_counts": item.get("prepare_window_counts"),
            "load_gate_competent": item.get("load_gate_competent"),
            "load_loaded_coupled": item.get("load_loaded_coupled"),
            "next_design_role": (
                "late_recurrent_prepare_anchor"
                if "step48_late_recurrent_seedable_prepare_surface" in _class_for_load(load_id, item)
                else "gate_low_overlap_prepare_comparator"
                if load_id == "47F_boundary_y3100"
                else "loaded_partial_gate_prepare_comparator"
                if int(item.get("prepare_step_count") or 0) > 0
                else "prepare_silent_normal_form_comparator"
            ),
        }

    late = [
        load_id
        for load_id, item in mapped.items()
        if "step48_late_recurrent_seedable_prepare_surface" in item["step48_classes"]
    ]
    prepare = [
        load_id
        for load_id, item in mapped.items()
        if "step48_seedable_prepare_surface" in item["step48_classes"]
    ]
    silent = [
        load_id
        for load_id, item in mapped.items()
        if "normal_form_active_prepare_silent_member" in item["step48_classes"]
    ]
    return {
        "schema_name": "P30Step48APrepareToSplitLadderBridgeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_audit_only_no_cuda",
        "verdict": "step48a_prepare_to_split_ladder_bridge_defined_non_promoting",
        "source_step47i_summary": _rel(_repo(args.step47i_summary)),
        "source_step47i_verdict": step47i.get("verdict"),
        "reason_for_new_step": (
            "Step 47 optimized and classified gate/loaded-overlap support geometry. "
            "Step 48 follows a different object discovered by heavy observation: "
            "Appendix-C report-only and seedable-prepare surfaces. Shape remains an axis, "
            "but the ladder object is now prepare-to-split activity."
        ),
        "step48_ladder": [
            "report_only_surface",
            "seedable_prepare_surface",
            "stable_recurrent_seedable_prepare_surface",
            "execute_split_candidate",
            "executed_split",
            "post_split_persistence_or_basin_object_audit",
        ],
        "load_step48_mapping": mapped,
        "current_best_anchor": late[0] if late else None,
        "late_recurrent_prepare_loads": late,
        "seedable_prepare_loads": prepare,
        "prepare_silent_normal_form_loads": silent,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "audit_only_no_cuda": True,
            "no_executed_split": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "next_recommended_step": (
            "P30 Step 48B should search near 47G_y3180_northcap40 for stable/"
            "late-recurrent seedable prepare, with 47F_boundary_y3100 retained as "
            "gate-competent low-overlap comparator."
        ),
    }


def _write_outputs(out_root: Path, summary: dict[str, Any], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step48_prepare_to_split_ladder_v13.json", ladder)
    lines = [
        "# P30 Step 48A - Prepare-To-Split Ladder Bridge",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Reason",
        "",
        summary["reason_for_new_step"],
        "",
        "## Ladder",
        "",
        "```text",
        "\n".join(summary["step48_ladder"]),
        "```",
        "",
        "## Load Mapping",
        "",
        "| load | report | prepare | seeds | windows | Step 48 classes | next role |",
        "|---|---:|---:|---:|---|---|---|",
    ]
    for load_id, item in summary["load_step48_mapping"].items():
        lines.append(
            f"| {load_id} | {item['event_report_only_count']} | {item['prepare_step_count']} | "
            f"{item['prepare_seed_count']} | {json.dumps(item['prepare_window_counts'], sort_keys=True)} | "
            f"{', '.join(item['step48_classes'])} | {item['next_design_role']} |"
        )
    lines.extend(
        [
            "",
            "## Boundary",
            "",
            "```text",
            "Step 48A defines a new ladder opened by Step 47H/47I.",
            "It does not execute split and does not promote basin, identity, abundance, learning, or collapse claims.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step47i = _load_json(_repo(args.step47i_summary))
    summary = _summary(step47i, args)
    ladder = _build_ladder(args)
    out_root = _repo(args.out_root)
    _write_outputs(out_root, summary, ladder, args)
    print(json.dumps({"verdict": summary["verdict"], "output_root": _rel(out_root)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
