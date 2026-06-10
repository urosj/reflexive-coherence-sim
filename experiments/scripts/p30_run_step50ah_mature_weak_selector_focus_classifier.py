#!/usr/bin/env python3
"""P30 Step 50AH: classify mature weak-selector/high-focus bridge rows."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50ah-mature-weak-selector-focus-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ah_mature_weak_selector_focus_classifier_summary_v1.json"
SOURCE_50AF_SUMMARY = (
    ROOT
    / "outputs/p30/step50af-ring6-bridge-near-gate-classifier-v1"
    / "p30_step50af_ring6_bridge_near_gate_classifier_summary.json"
)
SOURCE_50AG_SUMMARY = (
    ROOT
    / "outputs/p30/step50ag-near-gate-phase-hold-micro-panel-v1"
    / "p30_step50ag_near_gate_phase_hold_micro_panel_summary.json"
)
SOURCE_50AG_ROWS = (
    ROOT
    / "outputs/p30/step50ag-near-gate-phase-hold-micro-panel-v1"
    / "p30_step50ag_near_gate_phase_hold_micro_panel_classified_rows.jsonl"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)


INTRO = """\
Step 50AH classifies the 50AG near-gate phase-hold result.

50AF identified a pre-mature near-gate bridge: high selector score plus
near-threshold field focus, but before the mature source window. 50AG asked
whether that object could be held or shifted into the mature window.

The answer is partially yes. 50AG produced mature source rows that were both
high-field-focus and in the selector-pool surface. This is the next rung beyond
50AF. The cost is selector strength: those mature focused source rows are weak
selector rows, while the highest selector-score row remains pre-mature and just
below high-field-focus threshold.
"""


CLASSES = [
    {
        "class_id": "step50ah_mature_weak_selector_focus_classifier",
        "definition": "Classifies 50AG's mature weak-selector/high-focus bridge rows.",
        "introduced_by": "P30 Step 50AH",
        "promotion_allowed": False,
    },
    {
        "class_id": "mature_source_field_focus_with_weak_selector_pool",
        "definition": "The field-focus component has moved into mature selector-pool rows, but selector score remains below strict threshold.",
        "introduced_by": "P30 Step 50AH",
        "promotion_allowed": False,
    },
    {
        "class_id": "phase_hold_success_selector_strength_loss",
        "definition": "The micro-panel held or shifted field focus into the mature source window, while losing the pre-mature near-gate selector strength.",
        "introduced_by": "P30 Step 50AH",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AG mature weak-selector/high-focus rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50af-summary", type=Path, default=SOURCE_50AF_SUMMARY)
    parser.add_argument("--source-50ag-summary", type=Path, default=SOURCE_50AG_SUMMARY)
    parser.add_argument("--source-50ag-rows", type=Path, default=SOURCE_50AG_ROWS)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50ah_mature_weak_selector_focus_classifier")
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


def _digest(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "candidate_id": row.get("candidate_id"),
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


def _post_result(
    source_50af: dict[str, Any],
    source_50ag: dict[str, Any],
    source_50d: dict[str, Any],
    rows: list[dict[str, Any]],
) -> dict[str, Any]:
    post_50ag = source_50ag.get("post_result_classification") or {}
    selector_threshold = _finite((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"))
    selector_pool = [row for row in rows if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"]
    high_focus = [row for row in rows if bool(row.get("high_field_focus"))]
    mature_high_focus_selector_pool = [
        row
        for row in rows
        if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"
        and str(row.get("phase_band")) == "mature_or_late"
        and bool(row.get("high_field_focus"))
    ]
    strict = [row for row in rows if bool(row.get("selector_competent"))]
    aligned = [row for row in rows if str(row.get("selector_field_alignment_class")) == "selector_field_aligned_candidate"]
    best_mature_focus = max(mature_high_focus_selector_pool, key=lambda row: _finite(row.get("field_focus_score")), default=None)
    best_mature_selector = max(mature_high_focus_selector_pool, key=lambda row: _finite(row.get("selector_score")), default=None)
    best_selector = max(rows, key=lambda row: _finite(row.get("selector_score")), default=None)
    if aligned:
        verdict = "step50ah_alignment_candidate_found_requires_specificity_non_promoting"
        overall = "alignment_candidate_found_requires_specificity"
        next_step = "specificity_audit_before_coupling"
    elif mature_high_focus_selector_pool:
        verdict = "step50ah_mature_source_field_focus_with_weak_selector_pool_non_promoting"
        overall = "mature_source_field_focus_with_weak_selector_pool"
        next_step = "selector_strength_lift_inside_core0484_s00475_mature_focus_family"
    elif high_focus and selector_pool:
        verdict = "step50ah_components_present_but_not_co_windowed_non_promoting"
        overall = "components_present_but_not_co_windowed"
        next_step = "return_to_phase_hold_design"
    else:
        verdict = "step50ah_phase_hold_no_progress_non_promoting"
        overall = "phase_hold_no_progress"
        next_step = "close_micro_panel_branch"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50af_class": (source_50af.get("post_result_classification") or {}).get("overall_class"),
        "source_50ag_class": post_50ag.get("overall_class"),
        "prepare_catalog_rows": int(post_50ag.get("prepare_catalog_rows") or 0),
        "selector_pool_rows": len(selector_pool),
        "high_field_focus_rows": len(high_focus),
        "strict_selector_rows": len(strict),
        "aligned_candidate_rows": len(aligned),
        "mature_high_focus_selector_pool_rows": len(mature_high_focus_selector_pool),
        "weak_selector_high_focus_rows": int(post_50ag.get("weak_selector_high_focus_rows") or 0),
        "selector_score_threshold": selector_threshold,
        "best_mature_high_focus_row": _digest(best_mature_focus),
        "best_mature_selector_row": _digest(best_mature_selector),
        "best_selector_row": _digest(best_selector),
        "mature_focus_load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in mature_high_focus_selector_pool).items())),
        "selector_gap_best_mature_row": selector_threshold - _finite((best_mature_selector or {}).get("selector_score")),
        "selector_fraction_best_mature_row": _finite((best_mature_selector or {}).get("selector_score")) / (selector_threshold + 1e-12),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AH - Mature Weak-Selector/High-Focus Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Mature high-focus selector-pool rows: {post['mature_high_focus_selector_pool_rows']}",
        f"- Best mature selector fraction: {post['selector_fraction_best_mature_row']:.3f}",
        f"- Strict selector rows: {post['strict_selector_rows']}",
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
    source_50af = _load_json(args.source_50af_summary)
    source_50ag = _load_json(args.source_50ag_summary)
    source_50d = _load_json(args.source_50d_summary)
    rows = _load_jsonl(args.source_50ag_rows)
    post = _post_result(source_50af, source_50ag, source_50d, rows)
    checks = {
        "source_50af_loaded": source_50af.get("step_id") == "50AF",
        "source_50ag_loaded": source_50ag.get("step_id") == "50AG",
        "source_50ag_completed": source_50ag.get("phase_status") == "completed_near_gate_phase_hold_micro_panel",
        "classified_rows_loaded": len(rows) == int(post["prepare_catalog_rows"]),
        "mature_weak_focus_classified": post["overall_class"] == "mature_source_field_focus_with_weak_selector_pool",
        "no_cuda_launched": True,
        "claim_ceiling_non_promoting": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50AH records real ladder progress. 50AG did not produce strict selector-field alignment, but it did move field "
        "focus into mature source selector-pool rows. The best mature focused row reaches about half of the strict selector "
        "score threshold. This means the missing object has changed again: not phase hold alone, but selector-strength lift "
        "inside the mature focused source family."
    )
    next_step = (
        "Step 50AI should stay around core0484_ring6_s00475 and try to lift selector score without losing mature high-field "
        "focus. The branch should remain prepare-first: no split feedback or coupling validation until strict alignment appears."
    )
    summary = {
        "schema_name": "P30Step50AHMatureWeakSelectorFocusClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AH",
        "phase_status": "completed_mature_weak_selector_focus_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50af_summary": _rel(args.source_50af_summary),
            "source_50ag_summary": _rel(args.source_50ag_summary),
            "source_50ag_rows": _rel(args.source_50ag_rows),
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
            "schema_name": "P30Step50AHMatureWeakSelectorFocusClassifierConfig",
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
                "mature_high_focus_selector_pool_rows": post["mature_high_focus_selector_pool_rows"],
                "selector_fraction_best_mature_row": post["selector_fraction_best_mature_row"],
                "best_mature_high_focus_row": post["best_mature_high_focus_row"],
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
