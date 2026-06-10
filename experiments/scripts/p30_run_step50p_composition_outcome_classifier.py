#!/usr/bin/env python3
"""P30 Step 50P: classify the Step 50O composition outcome."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50p-composition-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50p_composition_outcome_classifier_summary_v1.json"

SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50N_SUMMARY = (
    ROOT
    / "outputs/p30/step50n-neck-score-lift-outcome-classifier-v1"
    / "p30_step50n_neck_score_lift_outcome_classifier_summary.json"
)
SOURCE_50M_SUMMARY = (
    ROOT
    / "outputs/p30/step50m-neck-proximity-selector-score-lift-prepare-panel-v1"
    / "p30_step50m_neck_proximity_selector_score_lift_prepare_panel_summary.json"
)
SOURCE_50M_MANIFEST = (
    ROOT
    / "outputs/p30/step50m-neck-proximity-selector-score-lift-prepare-panel-v1"
    / "p30_step50m_neck_proximity_selector_score_lift_prepare_panel_manifest.json"
)
SOURCE_50M_ROWS = (
    ROOT
    / "outputs/p30/step50m-neck-proximity-selector-score-lift-prepare-panel-v1"
    / "p30_step50m_neck_proximity_selector_score_lift_prepare_panel_alignment_records.jsonl"
)
SOURCE_50O_SUMMARY = (
    ROOT
    / "outputs/p30/step50o-compact-selector-high-focus-composition-prepare-panel-v1"
    / "p30_step50o_compact_selector_high_focus_composition_prepare_panel_summary.json"
)
SOURCE_50O_MANIFEST = (
    ROOT
    / "outputs/p30/step50o-compact-selector-high-focus-composition-prepare-panel-v1"
    / "p30_step50o_compact_selector_high_focus_composition_prepare_panel_manifest.json"
)
SOURCE_50O_ROWS = (
    ROOT
    / "outputs/p30/step50o-compact-selector-high-focus-composition-prepare-panel-v1"
    / "p30_step50o_compact_selector_high_focus_composition_prepare_panel_alignment_records.jsonl"
)


INTRO = """\
Step 50P classifies the Step 50O composition panel without running more CUDA.

50N said the missing object was composition: compact neck-proximal selector
score and source high-field focus appeared in neighboring 50M expressions, but
not in the same strict prepare row. 50O interpolated between those expressions.
50P asks whether that composition moved the actual joint gate, or merely
restored the older field-focus/selector decoupling.
"""


CLASSES = [
    {
        "class_id": "step50p_composition_outcome_classifier",
        "definition": "Classifies whether Step 50O composed compact selector score with source high-field focus.",
        "introduced_by": "P30 Step 50P",
        "promotion_allowed": False,
    },
    {
        "class_id": "co_localized_compact_source_high_focus_near_gate",
        "definition": "A source high-focus row is also a compact or neck-proximal selector row, but still misses the strict gate.",
        "introduced_by": "P30 Step 50P",
        "promotion_allowed": False,
    },
    {
        "class_id": "amplitude_and_lobe_separation_gate_block",
        "definition": "The best composed row passes neck and balance but fails amplitude, lobe separation, and selector score.",
        "introduced_by": "P30 Step 50P",
        "promotion_allowed": False,
    },
    {
        "class_id": "composition_restores_weak_high_focus_pool",
        "definition": "Composition increases weak selector/high-focus rows compared with Step 50M, but not enough for strict alignment.",
        "introduced_by": "P30 Step 50P",
        "promotion_allowed": False,
    },
    {
        "class_id": "strict_prepare_alignment_not_reached",
        "definition": "No no-probe prepare row reaches the strict 50D selector-field alignment gate.",
        "introduced_by": "P30 Step 50P",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50P composition outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50n-summary", type=Path, default=SOURCE_50N_SUMMARY)
    parser.add_argument("--source-50m-summary", type=Path, default=SOURCE_50M_SUMMARY)
    parser.add_argument("--source-50m-manifest", type=Path, default=SOURCE_50M_MANIFEST)
    parser.add_argument("--source-50m-rows", type=Path, default=SOURCE_50M_ROWS)
    parser.add_argument("--source-50o-summary", type=Path, default=SOURCE_50O_SUMMARY)
    parser.add_argument("--source-50o-manifest", type=Path, default=SOURCE_50O_MANIFEST)
    parser.add_argument("--source-50o-rows", type=Path, default=SOURCE_50O_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50p_composition_outcome_classifier")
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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _f(value: Any, default: float = 0.0) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _gate(row: dict[str, Any], thresholds: dict[str, Any]) -> dict[str, Any]:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    values = {
        "pre_polarity_max": _f(mag.get("max")),
        "lobe_separation_px": _f(metric.get("lobe_separation_px")),
        "neck_distance_px": _f(metric.get("neck_distance_px")),
        "signed_balance": _f(metric.get("signed_balance")),
        "selector_score": _f(row.get("selector_score")),
    }
    passed = {
        "bounded_amplitude": values["pre_polarity_max"] <= _f(thresholds["bounded_amplitude_max"]),
        "lobe_separation": values["lobe_separation_px"] >= _f(thresholds["split_lobe_separation_min"]),
        "neck_distance": values["neck_distance_px"] <= _f(thresholds["neck_distance_max"]),
        "signed_balance": values["signed_balance"] >= _f(thresholds["signed_balance_min"]),
        "selector_score": values["selector_score"] >= _f(thresholds["selector_score_min"]),
    }
    return {
        "values": values,
        "passed": passed,
        "pass_count": sum(1 for value in passed.values() if value),
        "failed_components": [key for key, value in passed.items() if not value],
    }


def _audit_50m_rows(manifest: dict[str, Any], alignment_rows: list[dict[str, Any]], thresholds: dict[str, Any]) -> list[dict[str, Any]]:
    by_id = {str(row.get("candidate_id")): row for row in alignment_rows}
    out: list[dict[str, Any]] = []
    for row in manifest.get("prepare_catalog") or []:
        align = by_id.get(str(row.get("candidate_id"))) or {}
        gate = _gate(row, thresholds)
        out.append(
            {
                "candidate_id": row.get("candidate_id"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "prepare_pool_role": row.get("prepare_pool_role"),
                "selector_class": row.get("selector_class"),
                "selector_score": _f(row.get("selector_score")),
                "field_focus_score": _f(align.get("field_focus_score")),
                "high_field_focus": bool(align.get("high_field_focus")),
                "role": align.get("role"),
                "gate_values": gate["values"],
                "gate_passed": gate["passed"],
                "gate_pass_count": gate["pass_count"],
                "failed_components": gate["failed_components"],
                "strict_joint_selector": gate["pass_count"] == 5,
                "weak_selector_high_focus": bool(
                    align.get("high_field_focus") and row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"
                ),
            }
        )
    return out


def _best(rows: list[dict[str, Any]], key: str, *, reverse: bool = True) -> dict[str, Any] | None:
    if not rows:
        return None
    return sorted(rows, key=lambda row: _f(row.get(key)), reverse=reverse)[0]


def _compact(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "candidate_id": row.get("candidate_id"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "field_focus_score": row.get("field_focus_score"),
        "selector_score": row.get("selector_score"),
        "gate_pass_count": row.get("gate_pass_count"),
        "failed_components": row.get("failed_components"),
        "gate_values": row.get("gate_values"),
    }


def _classify(
    summary_50m: dict[str, Any],
    rows_50m: list[dict[str, Any]],
    summary_50o: dict[str, Any],
    rows_50o: list[dict[str, Any]],
    thresholds: dict[str, Any],
) -> dict[str, Any]:
    post_50m = summary_50m.get("post_result_classification") or {}
    post_50o = summary_50o.get("post_result_classification") or {}
    selector_50o = [row for row in rows_50o if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    high_50o = [row for row in rows_50o if row.get("high_field_focus")]
    source_high_50o = [row for row in high_50o if row.get("role") == "source"]
    weak_high_50o = [row for row in rows_50o if row.get("weak_selector_high_focus")]
    strict_50o = [row for row in rows_50o if row.get("strict_joint_selector")]
    weak_high_50m = [row for row in rows_50m if row.get("weak_selector_high_focus")]

    best_selector_50o = _best(selector_50o, "selector_score")
    best_source_high_50o = _best(source_high_50o, "selector_score")
    best_weak_high_50m = _best(weak_high_50m, "selector_score")
    best_weak_high_50o = _best(weak_high_50o, "selector_score")

    selector_pool_delta = int(post_50o.get("selector_pool_rows") or 0) - int(post_50m.get("selector_pool_rows") or 0)
    weak_high_delta = int(post_50o.get("weak_selector_high_focus_rows") or 0) - int(
        post_50m.get("weak_selector_high_focus_rows") or 0
    )
    high_focus_delta = int(post_50o.get("high_field_focus_rows") or 0) - int(post_50m.get("high_field_focus_rows") or 0)
    score_threshold = _f(thresholds["selector_score_min"], 1.0)
    lobe_threshold = _f(thresholds["split_lobe_separation_min"], 1.0)
    amp_threshold = _f(thresholds["bounded_amplitude_max"], 1.0)

    composed_candidates = [
        row
        for row in weak_high_50o
        if row.get("selector_class") == "selector_neck_proximal_compact_or_unresolved"
        and bool((row.get("gate_passed") or {}).get("neck_distance"))
        and bool((row.get("gate_passed") or {}).get("signed_balance"))
    ]
    best_composed = _best(composed_candidates, "selector_score")
    best_composed_values = (best_composed or {}).get("gate_values") or {}
    best_composed_score_fraction = _f(best_composed_values.get("selector_score")) / score_threshold
    best_composed_lobe_fraction = _f(best_composed_values.get("lobe_separation_px")) / lobe_threshold
    best_composed_amp_ratio = _f(best_composed_values.get("pre_polarity_max")) / amp_threshold

    strict_reached = bool(strict_50o)
    if strict_reached:
        verdict = "step50p_strict_prepare_alignment_candidate_found_non_promoting"
        overall = "strict_prepare_alignment_candidate"
        next_axis = "source_control_specificity_audit_before_coupling"
    elif composed_candidates:
        verdict = "step50p_co_localized_compact_source_high_focus_near_gate_non_promoting"
        overall = "co_localized_compact_source_high_focus_near_gate"
        next_axis = "attenuate_amplitude_and_lift_lobe_separation_without_losing_score_focus"
    elif weak_high_delta > 0:
        verdict = "step50p_composition_restores_weak_high_focus_pool_non_promoting"
        overall = "composition_restores_weak_high_focus_pool"
        next_axis = "classify_missing_compact_selector_component"
    else:
        verdict = "step50p_composition_no_joint_gate_progress_non_promoting"
        overall = "composition_no_joint_gate_progress"
        next_axis = "stop_composition_branch_or_redesign"

    failure_counts = Counter(component for row in rows_50o for component in row.get("failed_components", []))
    weak_failure_counts = Counter(component for row in weak_high_50o for component in row.get("failed_components", []))
    selector_failure_counts = Counter(component for row in selector_50o for component in row.get("failed_components", []))
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "strict_joint_selector_rows": len(strict_50o),
        "selector_pool_rows_50o": int(post_50o.get("selector_pool_rows") or 0),
        "selector_pool_rows_50m": int(post_50m.get("selector_pool_rows") or 0),
        "selector_pool_delta_vs_50m": selector_pool_delta,
        "high_field_focus_rows_50o": int(post_50o.get("high_field_focus_rows") or 0),
        "high_field_focus_rows_50m": int(post_50m.get("high_field_focus_rows") or 0),
        "high_field_focus_delta_vs_50m": high_focus_delta,
        "weak_selector_high_focus_rows_50o": int(post_50o.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_rows_50m": int(post_50m.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_delta_vs_50m": weak_high_delta,
        "best_selector_score_50o": _f(best_selector_50o.get("selector_score") if best_selector_50o else 0.0),
        "best_source_high_focus_selector_score_50o": _f(
            best_source_high_50o.get("selector_score") if best_source_high_50o else 0.0
        ),
        "best_weak_high_score_50m": _f(best_weak_high_50m.get("selector_score") if best_weak_high_50m else 0.0),
        "best_weak_high_score_50o": _f(best_weak_high_50o.get("selector_score") if best_weak_high_50o else 0.0),
        "best_composed_score_fraction_of_threshold": best_composed_score_fraction,
        "best_composed_lobe_fraction_of_threshold": best_composed_lobe_fraction,
        "best_composed_amplitude_ratio_to_threshold": best_composed_amp_ratio,
        "failure_counts_50o": dict(sorted(failure_counts.items())),
        "selector_pool_failure_counts_50o": dict(sorted(selector_failure_counts.items())),
        "weak_selector_high_focus_failure_counts_50o": dict(sorted(weak_failure_counts.items())),
        "best_selector_row_50o": _compact(best_selector_50o),
        "best_source_high_focus_row_50o": _compact(best_source_high_50o),
        "best_weak_high_row_50m": _compact(best_weak_high_50m),
        "best_weak_high_row_50o": _compact(best_weak_high_50o),
        "best_composed_row_50o": _compact(best_composed),
        "selector_pool_load_counts_50o": dict(sorted(Counter(str(row.get("load_id")) for row in selector_50o).items())),
        "high_focus_load_counts_50o": dict(sorted(Counter(str(row.get("load_id")) for row in high_50o).items())),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50P - Composition Outcome Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Strict joint-selector rows: {post['strict_joint_selector_rows']}",
        f"- Selector-pool delta vs 50M: {post['selector_pool_delta_vs_50m']}",
        f"- High-field-focus delta vs 50M: {post['high_field_focus_delta_vs_50m']}",
        f"- Weak selector/high-focus delta vs 50M: {post['weak_selector_high_focus_delta_vs_50m']}",
        f"- Best composed score / threshold: {post['best_composed_score_fraction_of_threshold']:.3f}",
        f"- Best composed lobe / threshold: {post['best_composed_lobe_fraction_of_threshold']:.3f}",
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
    summary_50d = _load_json(args.source_50d_summary)
    summary_50n = _load_json(args.source_50n_summary)
    summary_50m = _load_json(args.source_50m_summary)
    manifest_50m = _load_json(args.source_50m_manifest)
    rows_50m_alignment = _load_jsonl(args.source_50m_rows)
    summary_50o = _load_json(args.source_50o_summary)
    manifest_50o = _load_json(args.source_50o_manifest)
    rows_50o_alignment = _load_jsonl(args.source_50o_rows)
    thresholds = summary_50d["proxy_thresholds"]
    rows_50m = _audit_50m_rows(manifest_50m, rows_50m_alignment, thresholds)
    rows_50o = _audit_50m_rows(manifest_50o, rows_50o_alignment, thresholds)
    post = _classify(summary_50m, rows_50m, summary_50o, rows_50o, thresholds)
    checks = {
        "source_50n_loaded": summary_50n.get("verdict")
        == "step50n_partial_neck_score_lift_with_selector_pool_loss_non_promoting",
        "source_50m_loaded": summary_50m.get("verdict")
        == "step50m_field_focus_without_selector_lift_non_promoting",
        "source_50o_loaded": summary_50o.get("verdict")
        == "step50o_field_focus_without_selector_lift_non_promoting",
        "audited_rows_available": len(rows_50o) > 0,
        "comparison_rows_available": len(rows_50m) > 0,
        "classification_emitted": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if value)
    interpretation = (
        "50O did not reach the strict joint gate, but it changed the quality of the near miss. "
        "The composition panel produced source high-focus rows that were also compact/neck-proximal selector rows. "
        "The best composed row passed neck distance and signed balance and reached roughly three quarters of the "
        "selector-score threshold, while missing lobe separation only narrowly. The remaining block is now mainly "
        "amplitude attenuation plus lobe-separation and score lift, not the earlier absence of co-localized source "
        "high focus and compact selector structure."
    )
    next_step = (
        "Step 50Q should stay no-probe and prepare-first. It should work around the 50O y318405/cap51 composed row, "
        "targeting amplitude attenuation and a small lobe-separation lift without losing source high-field focus or "
        "the compact neck-proximal selector score."
    )
    summary = {
        "schema_name": "P30Step50PCompositionOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50P",
        "phase_status": "completed_composition_outcome_classifier"
        if check_pass == len(checks)
        else "incomplete_composition_outcome_classifier",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50n_summary": _rel(args.source_50n_summary),
            "source_50m_summary": _rel(args.source_50m_summary),
            "source_50m_manifest": _rel(args.source_50m_manifest),
            "source_50m_rows": _rel(args.source_50m_rows),
            "source_50o_summary": _rel(args.source_50o_summary),
            "source_50o_manifest": _rel(args.source_50o_manifest),
            "source_50o_rows": _rel(args.source_50o_rows),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "coupling_validation_deferred": True,
            "no_cuda_run": True,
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
    audited_path = out_root / f"{args.artifact_stem}_audited_rows.jsonl"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, {"schema_name": "P30Step50PClasses", "classes": CLASSES})
    _write_jsonl(audited_path, rows_50o)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "selector_pool_delta_vs_50m": post["selector_pool_delta_vs_50m"],
                "best_composed_score_fraction_of_threshold": post["best_composed_score_fraction_of_threshold"],
                "best_composed_lobe_fraction_of_threshold": post["best_composed_lobe_fraction_of_threshold"],
                "next_axis": post["next_axis"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
