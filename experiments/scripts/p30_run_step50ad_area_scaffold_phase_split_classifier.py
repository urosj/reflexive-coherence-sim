#!/usr/bin/env python3
"""P30 Step 50AD: classify the 50AC area-scaffold phase split."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50ad-area-scaffold-phase-split-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ad_area_scaffold_phase_split_classifier_summary_v1.json"
SOURCE_50AB_SUMMARY = (
    ROOT
    / "outputs/p30/step50ab-core-shoulder-scaffold-outcome-classifier-v1"
    / "p30_step50ab_core_shoulder_scaffold_outcome_classifier_summary.json"
)
SOURCE_50AC_SUMMARY = (
    ROOT
    / "outputs/p30/step50ac-area-preserving-shoulder-scaffold-prepare-panel-v1"
    / "p30_step50ac_area_preserving_shoulder_scaffold_prepare_panel_summary.json"
)
SOURCE_50AC_ROWS = (
    ROOT
    / "outputs/p30/step50ac-area-preserving-shoulder-scaffold-prepare-panel-v1"
    / "p30_step50ac_area_preserving_shoulder_scaffold_prepare_panel_classified_rows.jsonl"
)


INTRO = """\
Step 50AD classifies the corrected 50AC scaffold result.

50AB showed that 50AA was not a fair weak-scaffold test: the shoulder was a
one/two-cell point spike. 50AC repaired that by using an area-preserving
north-crescent shoulder with bounded per-cell loading. That repair mattered:
the prepare catalog returned and field-focus rows appeared.

But 50AC still did not reach the first naturalization gate. The surviving
field-focus rows were pre-mature control rows, while the only selector-pool row
was late, weak, and below the strict selector threshold. The observation is
therefore not "broad scaffold failed" in a generic way. It is a sharper phase
split: broad support restores field focus and catalog availability, but it
does not make selector competence co-occur with the field-rich window.
"""


CLASSES = [
    {
        "class_id": "step50ad_area_scaffold_phase_split_classifier",
        "definition": "Classifies the 50AC area-preserving scaffold outcome after the 50AB point-spike boundary.",
        "introduced_by": "P30 Step 50AD",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_area_necessary_not_sufficient",
        "definition": "Broad bounded support restores a catalog surface after the point-spike failure, but does not by itself produce selector-field alignment.",
        "introduced_by": "P30 Step 50AD",
        "promotion_allowed": False,
    },
    {
        "class_id": "area_scaffold_recreates_selector_field_phase_split",
        "definition": "Field focus appears in an early/pre-mature window while selector-pool expression appears late and weak.",
        "introduced_by": "P30 Step 50AD",
        "promotion_allowed": False,
    },
    {
        "class_id": "ring6_s004_local_bridge_candidate",
        "definition": "The ring6/s004 shoulder family is the only observed local bridge: core045 expresses weak late selector, while core050 expresses field focus.",
        "introduced_by": "P30 Step 50AD",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the P30 Step 50AC area-scaffold phase split.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ab-summary", type=Path, default=SOURCE_50AB_SUMMARY)
    parser.add_argument("--source-50ac-summary", type=Path, default=SOURCE_50AC_SUMMARY)
    parser.add_argument("--source-50ac-rows", type=Path, default=SOURCE_50AC_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50ad_area_scaffold_phase_split_classifier")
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
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _row_digest(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "phase_band": row.get("phase_band"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "selector_score": _finite(row.get("selector_score")),
        "field_focus_score": _finite(row.get("field_focus_score")),
        "high_field_focus": bool(row.get("high_field_focus")),
        "selector_competent": bool(row.get("selector_competent")),
        "alignment_class": row.get("selector_field_alignment_class"),
    }


def _post_result(source_50ab: dict[str, Any], source_50ac: dict[str, Any], rows: list[dict[str, Any]]) -> dict[str, Any]:
    post_ac = source_50ac.get("post_result_classification") or {}
    threshold = _finite(post_ac.get("high_focus_threshold"))
    selector_rows = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    high_focus_rows = [row for row in rows if bool(row.get("high_field_focus"))]
    joint_rows = [row for row in rows if bool(row.get("selector_competent"))]
    aligned_rows = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    early_high_focus = [row for row in high_focus_rows if str(row.get("phase_band")) == "pre_mature"]
    late_selector = [row for row in selector_rows if str(row.get("phase_band")) == "mature_or_late"]
    best_selector = max(selector_rows, key=lambda row: _finite(row.get("selector_score")), default=None)
    best_focus = max(high_focus_rows, key=lambda row: _finite(row.get("field_focus_score")), default=None)
    selector_threshold = 0.18713400950898618
    selector_gap = selector_threshold - _finite((best_selector or {}).get("selector_score"))
    high_loads = Counter(str(row.get("load_id")) for row in high_focus_rows)
    selector_loads = Counter(str(row.get("load_id")) for row in selector_rows)
    ring6_bridge = bool("50AC_core045_ring6_s004" in selector_loads and "50AC_core050_ring6_s004" in high_loads)
    if aligned_rows:
        verdict = "step50ad_area_scaffold_alignment_candidate_requires_specificity_non_promoting"
        overall = "area_scaffold_alignment_candidate_requires_specificity"
        next_step = "specificity_audit_before_coupling"
    elif early_high_focus and late_selector:
        verdict = "step50ad_area_scaffold_recreates_selector_field_phase_split_non_promoting"
        overall = "area_scaffold_recreates_selector_field_phase_split"
        next_step = "test_local_bridge_inside_ring6_s004_family"
    elif high_focus_rows and not selector_rows:
        verdict = "step50ad_area_scaffold_field_only_surface_non_promoting"
        overall = "area_scaffold_field_only_surface"
        next_step = "lift_selector_inside_field_family"
    elif selector_rows and not high_focus_rows:
        verdict = "step50ad_area_scaffold_selector_only_surface_non_promoting"
        overall = "area_scaffold_selector_only_surface"
        next_step = "restore_field_focus_inside_selector_family"
    else:
        verdict = "step50ad_area_scaffold_surface_uninformative_non_promoting"
        overall = "area_scaffold_surface_uninformative"
        next_step = "return_to_design_classifier"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50ab_class": (source_50ab.get("post_result_classification") or {}).get("overall_class"),
        "source_50ac_class": post_ac.get("overall_class"),
        "prepare_catalog_rows": int(post_ac.get("prepare_catalog_rows") or 0),
        "selector_pool_rows": len(selector_rows),
        "joint_selector_rows": len(joint_rows),
        "high_field_focus_rows": len(high_focus_rows),
        "aligned_candidate_rows": len(aligned_rows),
        "early_high_focus_rows": len(early_high_focus),
        "late_selector_pool_rows": len(late_selector),
        "high_focus_threshold": threshold,
        "strict_selector_score_threshold": selector_threshold,
        "best_selector_row": _row_digest(best_selector) if best_selector else None,
        "best_focus_row": _row_digest(best_focus) if best_focus else None,
        "best_selector_gap_to_strict_threshold": selector_gap,
        "selector_load_counts": dict(sorted(selector_loads.items())),
        "high_focus_load_counts": dict(sorted(high_loads.items())),
        "ring6_s004_local_bridge_candidate": ring6_bridge,
        "observed_bridge_description": (
            "50AC_core045_ring6_s004 produced the only late selector-pool row, while "
            "50AC_core050_ring6_s004 produced one of the early high-field-focus rows."
            if ring6_bridge
            else "No single local family paired late selector-pool expression with high-field-focus expression."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AD - Area Scaffold Phase-Split Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Catalog rows: {post['prepare_catalog_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Selector-pool rows: {post['selector_pool_rows']}",
        f"- Joint-selector rows: {post['joint_selector_rows']}",
        f"- Ring6/s004 local bridge candidate: {post['ring6_s004_local_bridge_candidate']}",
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
    source_50ab = _load_json(args.source_50ab_summary)
    source_50ac = _load_json(args.source_50ac_summary)
    rows = _load_jsonl(args.source_50ac_rows)
    post = _post_result(source_50ab, source_50ac, rows)
    checks = {
        "source_50ab_loaded": source_50ab.get("step_id") == "50AB",
        "source_50ac_loaded": source_50ac.get("step_id") == "50AC",
        "source_50ac_completed": source_50ac.get("phase_status") == "completed_area_preserving_shoulder_scaffold_prepare_panel",
        "classified_rows_loaded": len(rows) == int(post["prepare_catalog_rows"]),
        "phase_split_classified": post["overall_class"] == "area_scaffold_recreates_selector_field_phase_split",
        "no_cuda_launched": True,
        "claim_ceiling_non_promoting": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50AD separates the useful result from the non-promotion. Broad, bounded support was necessary to recover a "
        "prepare catalog after 50AA's point-spike shoulder suppressed it. It also recovered field-focus rows. But the "
        "field focus stayed early/pre-mature and control-like, while the only selector-pool row was late and far below "
        "the strict selector threshold. The naturalization gap is now a phase/composition gap inside the broad scaffold "
        "family, not an area-support gap."
    )
    next_step = (
        "Step 50AE should test the observed local bridge rather than sweep everything: stay inside the ring6/s004 family "
        "and bracket core dose/shoulder dose around the two observed sides, asking whether late selector expression and "
        "field focus can be made to overlap without probes or feedback."
    )
    summary = {
        "schema_name": "P30Step50ADAreaScaffoldPhaseSplitClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AD",
        "phase_status": "completed_area_scaffold_phase_split_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50ab_summary": _rel(args.source_50ab_summary),
            "source_50ac_summary": _rel(args.source_50ac_summary),
            "source_50ac_rows": _rel(args.source_50ac_rows),
        },
        "classes": CLASSES,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda_launched": True,
            "native_rc_evidence": False,
            "no_reproduction_claim": True,
            "no_basin_object_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50ADAreaScaffoldPhaseSplitClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "ring6_s004_local_bridge_candidate": post["ring6_s004_local_bridge_candidate"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "selector_pool_rows": post["selector_pool_rows"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
