#!/usr/bin/env python3
"""P30 Step 50J: classify the Step 50I prepare-gate failure axis."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50j-prepare-gate-failure-axis-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50j_prepare_gate_failure_axis_classifier_summary_v1.json"

SOURCE_50I_SUMMARY = (
    ROOT
    / "outputs/p30/step50i-no-probe-focus-retention-regeneration-prepare-pilot-v1"
    / "p30_step50i_no_probe_focus_retention_regeneration_prepare_pilot_summary.json"
)
SOURCE_50I_ROWS = (
    ROOT
    / "outputs/p30/step50i-no-probe-focus-retention-regeneration-prepare-pilot-v1"
    / "p30_step50i_no_probe_focus_retention_regeneration_prepare_pilot_alignment_records.jsonl"
)


INTRO = """\
Step 50J classifies the 50I prepare-gate failure.

50I's first gate failed because no row satisfied the strict selector-field
alignment criterion. But the failure is not simply "no selector structure."
The prepare surface did produce non-resolved-neck selector-pool rows in the
bridge family; those rows were below the 50D joint proxy threshold, while high
field-focus rows remained mostly selector-weak.

50J therefore asks which axis failed:

  no field focus,
  no selector pool,
  selector pool below joint gate,
  no overlap between high focus and even weak selector pool,
  or control-dominated focus.
"""


CLASSES = [
    {
        "class_id": "step50j_prepare_gate_failure_axis_classifier",
        "definition": "Classifies why the 50I prepare-first alignment gate failed.",
        "introduced_by": "P30 Step 50J",
        "promotion_allowed": False,
    },
    {
        "class_id": "weak_selector_high_focus_near_miss",
        "definition": "At least one high-field-focus source row exists in the selector pool, but it fails the stricter joint selector gate.",
        "introduced_by": "P30 Step 50J",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_pool_below_joint_gate",
        "definition": "A non-resolved-neck selector pool exists, but no row satisfies the Step 50D joint proxy threshold.",
        "introduced_by": "P30 Step 50J",
        "promotion_allowed": False,
    },
    {
        "class_id": "control_dominated_focus_retention",
        "definition": "High field focus is present, but mostly in control rows.",
        "introduced_by": "P30 Step 50J",
        "promotion_allowed": False,
    },
    {
        "class_id": "next_panel_should_lift_selector_strength_not_focus_amplitude",
        "definition": "The next natural panel should keep the bridge focus path but lift selector strength toward the joint gate.",
        "introduced_by": "P30 Step 50J",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50J prepare-gate failure axis.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50i-summary", type=Path, default=SOURCE_50I_SUMMARY)
    parser.add_argument("--source-50i-rows", type=Path, default=SOURCE_50I_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50j_prepare_gate_failure_axis_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _classify(summary_50i: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
    source_high_focus = [row for row in high_focus if row.get("role") == "source"]
    control_high_focus = [row for row in high_focus if row.get("role") == "control"]
    weak_selector_high_focus = [
        row
        for row in source_high_focus
        if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"
        and not bool(row.get("selector_competent"))
    ]
    joint_selector = [row for row in rows if bool(row.get("selector_competent"))]
    if weak_selector_high_focus:
        verdict = "step50j_weak_selector_high_focus_near_miss_classified_non_promoting"
        overall = "weak_selector_high_focus_near_miss"
        next_axis = "lift_selector_strength_inside_bridge_focus_family"
    elif selector_pool and not joint_selector:
        verdict = "step50j_selector_pool_below_joint_gate_classified_non_promoting"
        overall = "selector_pool_below_joint_gate"
        next_axis = "lift_selector_strength_without_losing_focus"
    elif high_focus and len(control_high_focus) > len(source_high_focus):
        verdict = "step50j_control_dominated_focus_retention_classified_non_promoting"
        overall = "control_dominated_focus_retention"
        next_axis = "shift_focus_from_controls_to_source_family"
    else:
        verdict = "step50j_prepare_gate_failure_unresolved_non_promoting"
        overall = "prepare_gate_failure_unresolved"
        next_axis = "redesign_prepare_panel"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "selector_pool_rows": len(selector_pool),
        "joint_selector_rows": len(joint_selector),
        "high_field_focus_rows": len(high_focus),
        "source_high_field_focus_rows": len(source_high_focus),
        "control_high_field_focus_rows": len(control_high_focus),
        "weak_selector_high_focus_rows": len(weak_selector_high_focus),
        "selector_pool_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in selector_pool).items())),
        "high_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in high_focus).items())),
        "weak_selector_high_focus_candidates": [
            {
                "candidate_id": row.get("candidate_id"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "field_focus_score": row.get("field_focus_score"),
                "selector_score": row.get("selector_score"),
                "selector_class": row.get("selector_class"),
            }
            for row in weak_selector_high_focus
        ],
        "source_50i_overall_class": (summary_50i.get("post_result_classification") or {}).get("overall_class"),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50J - Prepare-Gate Failure Axis Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Joint-selector rows: {post['joint_selector_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Weak selector/high-focus rows: {post['weak_selector_high_focus_rows']}",
        f"- Next axis: `{post['next_axis']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_50i = _load_json(args.source_50i_summary)
    rows = _load_jsonl(args.source_50i_rows)
    post = _classify(source_50i, rows)
    checks = {
        "source_50i_loaded": source_50i.get("verdict")
        == "step50i_field_focus_retention_without_selector_competence_non_promoting",
        "rows_loaded": len(rows) > 0,
        "prepare_gate_failed": (source_50i.get("post_result_classification") or {}).get("aligned_candidate_rows") == 0,
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50J refines the 50I failure: the focus-retention panel did not simply lack selector structure. "
        "It produced a non-resolved-neck selector pool, and one source row combined high field focus with weak selector structure, but no row reached the stricter 50D joint selector gate. "
        "The next axis is therefore to lift selector strength inside the bridge/focus family, not to add feedback or increase field focus amplitude alone."
    )
    next_step = (
        "Step 50K should be a narrow no-probe prepare panel around the bridge family. "
        "Use geometry variants that move the 50I phase bridge back toward the y3185 selector family while keeping the cap high enough to retain field focus. "
        "First gate remains pre-event selector-field alignment before coupling."
    )
    summary = {
        "schema_name": "P30Step50JPrepareGateFailureAxisClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50J",
        "phase_status": "completed_prepare_gate_failure_axis_classifier"
        if check_pass == len(checks)
        else "incomplete_prepare_gate_failure_axis_classifier",
        "promotion_status": "non_promoting_analysis_only_failure_axis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50i_summary": _rel(args.source_50i_summary),
            "source_50i_rows": _rel(args.source_50i_rows),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "classes": CLASSES,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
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
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50JClasses", "classes": CLASSES})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "next_axis": post["next_axis"],
                "weak_selector_high_focus_rows": post["weak_selector_high_focus_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
