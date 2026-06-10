#!/usr/bin/env python3
"""P30 Step 50AJ: classify selector/focus decoupling after 50AI."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50aj-selector-focus-decoupling-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50aj_selector_focus_decoupling_classifier_summary_v1.json"
SOURCE_50AH_SUMMARY = (
    ROOT
    / "outputs/p30/step50ah-mature-weak-selector-focus-classifier-v1"
    / "p30_step50ah_mature_weak_selector_focus_classifier_summary.json"
)
SOURCE_50AI_SUMMARY = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_summary.json"
)
SOURCE_50AI_ROWS = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_classified_rows.jsonl"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)


INTRO = """\
Step 50AJ classifies the 50AI selector-lift result.

50AI made a large jump: strict joint-selector rows appeared without probes,
high-field-focus rows remained available, and the selector pool expanded. But
no row passed strict selector-field alignment. The components are now both
native inside the same narrow microfamily, but they are temporally and
compositionally decoupled.

This is not a generic failure. It is a more precise naturalization boundary:
the regime can express mature high focus, and it can express strict selector
competence, but the field-rich state drains before the strict selector state
fully arrives.
"""


CLASSES = [
    {
        "class_id": "step50aj_selector_focus_decoupling_classifier",
        "definition": "Classifies the strict-selector/high-focus decoupling after 50AI.",
        "introduced_by": "P30 Step 50AJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "strict_selector_and_high_focus_components_native_but_decoupled",
        "definition": "Strict selector rows and high-focus rows both appear without probes inside the same microfamily, but no row is aligned.",
        "introduced_by": "P30 Step 50AJ",
        "promotion_allowed": False,
    },
    {
        "class_id": "temporal_overlap_gap_with_numeric_near_alignment",
        "definition": "A near-overlap row reaches selector-score and near-focus thresholds numerically, but not the strict selector-competent class.",
        "introduced_by": "P30 Step 50AJ",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AI selector/focus decoupling.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ah-summary", type=Path, default=SOURCE_50AH_SUMMARY)
    parser.add_argument("--source-50ai-summary", type=Path, default=SOURCE_50AI_SUMMARY)
    parser.add_argument("--source-50ai-rows", type=Path, default=SOURCE_50AI_ROWS)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50aj_selector_focus_decoupling_classifier")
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


def _digest(row: dict[str, Any] | None, selector_threshold: float, focus_threshold: float) -> dict[str, Any] | None:
    if row is None:
        return None
    selector = _finite(row.get("selector_score"))
    focus = _finite(row.get("field_focus_score"))
    return {
        "candidate_id": row.get("candidate_id"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "phase_band": row.get("phase_band"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "selector_score": selector,
        "field_focus_score": focus,
        "selector_fraction": selector / (selector_threshold + 1e-12),
        "focus_fraction": focus / (focus_threshold + 1e-12),
        "high_field_focus": bool(row.get("high_field_focus")),
        "selector_competent": bool(row.get("selector_competent")),
        "alignment_class": row.get("selector_field_alignment_class"),
    }


def _post_result(
    source_50ah: dict[str, Any],
    source_50ai: dict[str, Any],
    source_50d: dict[str, Any],
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    post_50ai = source_50ai.get("post_result_classification") or {}
    focus_threshold = _finite(post_50ai.get("high_focus_threshold"))
    selector_threshold = _finite((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    aligned = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    strict = [row for row in rows if bool(row.get("selector_competent"))]
    high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
    selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    mature_high_focus = [row for row in high_focus if str(row.get("phase_band")) == "mature_or_late"]
    numeric_near = [
        row
        for row in rows
        if str(row.get("phase_band")) == "mature_or_late"
        and _finite(row.get("selector_score")) >= selector_threshold
        and _finite(row.get("field_focus_score")) >= 0.80 * focus_threshold
    ]
    best_overlap = max(
        rows,
        key=lambda row: min(
            _finite(row.get("selector_score")) / (selector_threshold + 1e-12),
            _finite(row.get("field_focus_score")) / (focus_threshold + 1e-12),
        ),
        default=None,
    )
    best_numeric_near = max(
        numeric_near,
        key=lambda row: min(
            _finite(row.get("selector_score")) / (selector_threshold + 1e-12),
            _finite(row.get("field_focus_score")) / (focus_threshold + 1e-12),
        ),
        default=None,
    )
    best_strict = max(strict, key=lambda row: _finite(row.get("field_focus_score")), default=None)
    best_focus = max(high_focus, key=lambda row: _finite(row.get("selector_score")), default=None)
    if aligned:
        verdict = "step50aj_alignment_candidate_found_requires_specificity_non_promoting"
        overall = "alignment_candidate_found_requires_specificity"
        next_step = "specificity_audit_before_coupling"
    elif strict and high_focus:
        verdict = "step50aj_strict_selector_and_high_focus_components_decoupled_non_promoting"
        overall = "strict_selector_and_high_focus_components_native_but_decoupled"
        next_step = "temporal_overlap_microline_between_core0482_and_core0484"
    else:
        verdict = "step50aj_components_not_both_available_non_promoting"
        overall = "components_not_both_available"
        next_step = "return_to_previous_ladder_rung"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50ah_class": (source_50ah.get("post_result_classification") or {}).get("overall_class"),
        "source_50ai_class": post_50ai.get("overall_class"),
        "prepare_catalog_rows": int(post_50ai.get("prepare_catalog_rows") or 0),
        "selector_pool_rows": len(selector_pool),
        "strict_selector_rows": len(strict),
        "high_field_focus_rows": len(high_focus),
        "mature_high_focus_rows": len(mature_high_focus),
        "aligned_candidate_rows": len(aligned),
        "numeric_near_alignment_rows": len(numeric_near),
        "selector_score_threshold": selector_threshold,
        "high_focus_threshold": focus_threshold,
        "best_overlap_row": _digest(best_overlap, selector_threshold, focus_threshold),
        "best_numeric_near_alignment_row": _digest(best_numeric_near, selector_threshold, focus_threshold),
        "best_strict_selector_row_by_focus": _digest(best_strict, selector_threshold, focus_threshold),
        "best_high_focus_row_by_selector": _digest(best_focus, selector_threshold, focus_threshold),
        "strict_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in strict).items())),
        "high_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in high_focus).items())),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AJ - Selector/Focus Decoupling Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Strict selector rows: {post['strict_selector_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Numeric near-alignment rows: {post['numeric_near_alignment_rows']}",
        f"- Aligned rows: {post['aligned_candidate_rows']}",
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
    source_50ah = _load_json(args.source_50ah_summary)
    source_50ai = _load_json(args.source_50ai_summary)
    source_50d = _load_json(args.source_50d_summary)
    rows = _load_jsonl(args.source_50ai_rows)
    post = _post_result(source_50ah, source_50ai, source_50d, rows)
    checks = {
        "source_50ah_loaded": source_50ah.get("step_id") == "50AH",
        "source_50ai_loaded": source_50ai.get("step_id") == "50AI",
        "source_50ai_completed": source_50ai.get("phase_status") == "completed_mature_focus_selector_lift_micro_panel",
        "classified_rows_loaded": len(rows) == int(post["prepare_catalog_rows"]),
        "decoupling_classified": post["overall_class"] == "strict_selector_and_high_focus_components_native_but_decoupled",
        "no_cuda_launched": True,
        "claim_ceiling_non_promoting": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50AJ records the strongest naturalization evidence so far: strict selector rows and high-field-focus rows are both "
        "available without probes inside the same narrow microfamily. The block is now temporal/compositional overlap, not "
        "component availability. The best numeric near-alignment row is mature and has selector score above threshold with "
        "field focus at more than 80% of the high-focus threshold, but it is not selector-competent under the strict class."
    )
    next_step = (
        "Step 50AK should be a very narrow temporal-overlap microline between core0482/s00475 and core0484/s00475, with "
        "shoulder held near 0.0475. Do not run coupling until a strict aligned row appears."
    )
    summary = {
        "schema_name": "P30Step50AJSelectorFocusDecouplingClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AJ",
        "phase_status": "completed_selector_focus_decoupling_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50ah_summary": _rel(args.source_50ah_summary),
            "source_50ai_summary": _rel(args.source_50ai_summary),
            "source_50ai_rows": _rel(args.source_50ai_rows),
            "source_50d_summary": _rel(args.source_50d_summary),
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
            "schema_name": "P30Step50AJSelectorFocusDecouplingClassifierConfig",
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
                "strict_selector_rows": post["strict_selector_rows"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "numeric_near_alignment_rows": post["numeric_near_alignment_rows"],
                "best_numeric_near_alignment_row": post["best_numeric_near_alignment_row"],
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
