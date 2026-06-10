#!/usr/bin/env python3
"""P30 Step 50N: classify the Step 50M neck/score lift outcome."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50n-neck-score-lift-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50n_neck_score_lift_outcome_classifier_summary_v1.json"

SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50L_SUMMARY = (
    ROOT
    / "outputs/p30/step50l-joint-gate-component-failure-classifier-v1"
    / "p30_step50l_joint_gate_component_failure_classifier_summary.json"
)
SOURCE_50L_ROWS = (
    ROOT
    / "outputs/p30/step50l-joint-gate-component-failure-classifier-v1"
    / "p30_step50l_joint_gate_component_failure_classifier_audited_rows.jsonl"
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


INTRO = """\
Step 50N classifies the Step 50M result without running more CUDA.

50L said the missing naturalization object was not field focus alone, but
neck-proximity and selector-score lift inside focus-retaining rows. 50M tested
that directly with a no-probe prepare panel. 50N asks what actually moved:
field focus, selector-pool abundance, selector score, neck proximity, or their
co-localization.
"""


CLASSES = [
    {
        "class_id": "step50n_neck_score_lift_outcome_classifier",
        "definition": "Classifies whether Step 50M moved neck proximity and selector score inside high-focus prepare rows.",
        "introduced_by": "P30 Step 50N",
        "promotion_allowed": False,
    },
    {
        "class_id": "partial_neck_score_lift_with_selector_pool_loss",
        "definition": "Neck/score metrics improve in some rows, but selector-pool abundance and strict co-localized alignment do not survive.",
        "introduced_by": "P30 Step 50N",
        "promotion_allowed": False,
    },
    {
        "class_id": "compact_selector_score_without_field_focus",
        "definition": "A mature compact selector has improved score and neck proximity, but does not retain high field focus or sufficient lobe separation.",
        "introduced_by": "P30 Step 50N",
        "promotion_allowed": False,
    },
    {
        "class_id": "source_high_focus_neck_improved_but_unbalanced",
        "definition": "A source high-focus row improves neck distance and selector score but still fails balance, amplitude, score, or neck threshold.",
        "introduced_by": "P30 Step 50N",
        "promotion_allowed": False,
    },
    {
        "class_id": "strict_prepare_alignment_not_reached",
        "definition": "No no-probe prepare row reaches the strict 50D selector-field alignment gate.",
        "introduced_by": "P30 Step 50N",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50N neck/score lift outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50l-summary", type=Path, default=SOURCE_50L_SUMMARY)
    parser.add_argument("--source-50l-rows", type=Path, default=SOURCE_50L_ROWS)
    parser.add_argument("--source-50m-summary", type=Path, default=SOURCE_50M_SUMMARY)
    parser.add_argument("--source-50m-manifest", type=Path, default=SOURCE_50M_MANIFEST)
    parser.add_argument("--source-50m-rows", type=Path, default=SOURCE_50M_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50n_neck_score_lift_outcome_classifier")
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
    summary_50l: dict[str, Any],
    rows_50l: list[dict[str, Any]],
    summary_50m: dict[str, Any],
    rows_50m: list[dict[str, Any]],
    thresholds: dict[str, Any],
) -> dict[str, Any]:
    post_50l = summary_50l.get("post_result_classification") or {}
    post_50m = summary_50m.get("post_result_classification") or {}
    selector_50m = [row for row in rows_50m if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    high_50m = [row for row in rows_50m if row.get("high_field_focus")]
    source_high_50m = [row for row in high_50m if row.get("role") == "source"]
    weak_high_50m = [row for row in rows_50m if row.get("weak_selector_high_focus")]
    strict_50m = [row for row in rows_50m if row.get("strict_joint_selector")]

    selector_50l = [row for row in rows_50l if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    weak_high_50l = [row for row in rows_50l if row.get("weak_selector_high_focus")]

    best_selector_50m = _best(selector_50m, "selector_score")
    best_source_high_50m = _best(source_high_50m, "selector_score")
    best_weak_high_50l = _best(weak_high_50l, "selector_score")
    best_selector_50l_score = _f(post_50l.get("best_selector_score"))

    best_selector_score = _f(best_selector_50m.get("selector_score") if best_selector_50m else 0.0)
    best_source_high_score = _f(best_source_high_50m.get("selector_score") if best_source_high_50m else 0.0)
    prior_source_high_score = _f(best_weak_high_50l.get("selector_score") if best_weak_high_50l else 0.0)

    selector_pool_delta = int(post_50m.get("selector_pool_rows") or 0) - int(post_50l.get("selector_pool_rows") or 0)
    weak_high_delta = int(post_50m.get("weak_selector_high_focus_rows") or 0) - int(post_50l.get("weak_selector_high_focus_rows") or 0)
    high_focus_delta = int(post_50m.get("high_field_focus_rows") or 0) - int(post_50l.get("high_field_focus_rows") or 0)

    source_high_improved = bool(best_source_high_score > max(prior_source_high_score * 1.25, prior_source_high_score + 0.015))
    selector_score_improved = bool(best_selector_score > best_selector_50l_score * 1.25)
    selector_pool_lost = selector_pool_delta < 0
    strict_reached = bool(strict_50m)

    if strict_reached:
        verdict = "step50n_strict_prepare_alignment_candidate_found_non_promoting"
        overall = "strict_prepare_alignment_candidate"
        next_axis = "source_control_specificity_audit_before_coupling"
    elif selector_score_improved and source_high_improved and selector_pool_lost:
        verdict = "step50n_partial_neck_score_lift_with_selector_pool_loss_non_promoting"
        overall = "partial_neck_score_lift_with_selector_pool_loss"
        next_axis = "compose_compact_selector_score_with_source_high_focus"
    elif selector_score_improved:
        verdict = "step50n_compact_selector_score_without_field_focus_non_promoting"
        overall = "compact_selector_score_without_field_focus"
        next_axis = "restore_field_focus_to_compact_selector_rows"
    elif source_high_improved:
        verdict = "step50n_source_high_focus_neck_improved_but_unbalanced_non_promoting"
        overall = "source_high_focus_neck_improved_but_unbalanced"
        next_axis = "repair_balance_amplitude_score_inside_source_high_focus_rows"
    else:
        verdict = "step50n_no_neck_score_lift_non_promoting"
        overall = "no_neck_score_lift"
        next_axis = "stop_neck_pullback_branch_or_redesign"

    failure_counts = Counter(component for row in rows_50m for component in row.get("failed_components", []))
    weak_failure_counts = Counter(component for row in weak_high_50m for component in row.get("failed_components", []))
    selector_failure_counts = Counter(component for row in selector_50m for component in row.get("failed_components", []))
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "strict_joint_selector_rows": len(strict_50m),
        "selector_pool_rows_50m": int(post_50m.get("selector_pool_rows") or 0),
        "selector_pool_rows_50k": int(post_50l.get("selector_pool_rows") or 0),
        "selector_pool_delta_vs_50k": selector_pool_delta,
        "high_field_focus_rows_50m": int(post_50m.get("high_field_focus_rows") or 0),
        "high_field_focus_rows_50k": int(post_50l.get("high_field_focus_rows") or 0),
        "high_field_focus_delta_vs_50k": high_focus_delta,
        "weak_selector_high_focus_rows_50m": int(post_50m.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_rows_50k": int(post_50l.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_delta_vs_50k": weak_high_delta,
        "best_selector_score_50m": best_selector_score,
        "best_selector_score_50k": best_selector_50l_score,
        "best_selector_score_fraction_of_threshold_50m": best_selector_score / _f(thresholds["selector_score_min"], 1.0),
        "best_source_high_focus_selector_score_50m": best_source_high_score,
        "best_source_high_focus_selector_score_50k": prior_source_high_score,
        "source_high_focus_score_improved": source_high_improved,
        "selector_score_improved": selector_score_improved,
        "selector_pool_lost": selector_pool_lost,
        "failure_counts_50m": dict(sorted(failure_counts.items())),
        "selector_pool_failure_counts_50m": dict(sorted(selector_failure_counts.items())),
        "weak_selector_high_focus_failure_counts_50m": dict(sorted(weak_failure_counts.items())),
        "best_selector_row_50m": _compact(best_selector_50m),
        "best_source_high_focus_row_50m": _compact(best_source_high_50m),
        "best_weak_high_row_50k": _compact(best_weak_high_50l),
        "selector_pool_load_counts_50m": dict(sorted(Counter(str(row.get("load_id")) for row in selector_50m).items())),
        "high_focus_load_counts_50m": dict(sorted(Counter(str(row.get("load_id")) for row in high_50m).items())),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50N - Neck/Score Lift Outcome Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Strict joint-selector rows: {post['strict_joint_selector_rows']}",
        f"- Selector-pool delta vs 50K: {post['selector_pool_delta_vs_50k']}",
        f"- High-field-focus delta vs 50K: {post['high_field_focus_delta_vs_50k']}",
        f"- Weak selector/high-focus delta vs 50K: {post['weak_selector_high_focus_delta_vs_50k']}",
        f"- Best selector score / threshold: {post['best_selector_score_fraction_of_threshold_50m']:.3f}",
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
    summary_50l = _load_json(args.source_50l_summary)
    rows_50l = _load_jsonl(args.source_50l_rows)
    summary_50m = _load_json(args.source_50m_summary)
    manifest_50m = _load_json(args.source_50m_manifest)
    rows_50m_alignment = _load_jsonl(args.source_50m_rows)
    thresholds = summary_50d["proxy_thresholds"]
    rows_50m = _audit_50m_rows(manifest_50m, rows_50m_alignment, thresholds)
    post = _classify(summary_50l, rows_50l, summary_50m, rows_50m, thresholds)
    checks = {
        "source_50l_loaded": summary_50l.get("verdict")
        == "step50l_neck_distance_and_selector_score_gate_block_non_promoting",
        "source_50m_loaded": summary_50m.get("verdict")
        == "step50m_field_focus_without_selector_lift_non_promoting",
        "audited_rows_available": len(rows_50m) > 0,
        "comparison_rows_available": len(rows_50l) > 0,
        "classification_emitted": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if value)
    interpretation = (
        "50M did move part of the intended axis: the best mature selector score rose and a source high-focus row "
        "improved its selector score relative to the 50K weak high-focus rows. But the move was not compositional. "
        "Selector-pool abundance collapsed, the best compact selector rows were not high-field-focus rows, and the one "
        "source high-focus row still failed neck distance, balance, amplitude, and selector score. The naturalization "
        "object is now a composition problem: compact neck-proximal selector score and source high-focus retention appear "
        "in neighboring expressions, but not yet in one strict prepare row."
    )
    next_step = (
        "Step 50O should stay no-probe and prepare-first. It should compose the 50M y31840 compact selector-score row "
        "with the 50M y31845 source high-focus row, using a narrow geometry panel rather than adding feedback. The first "
        "gate remains strict pre-event selector-field alignment."
    )
    summary = {
        "schema_name": "P30Step50NNeckScoreLiftOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50N",
        "phase_status": "completed_neck_score_lift_outcome_classifier"
        if check_pass == len(checks)
        else "incomplete_neck_score_lift_outcome_classifier",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50l_summary": _rel(args.source_50l_summary),
            "source_50l_rows": _rel(args.source_50l_rows),
            "source_50m_summary": _rel(args.source_50m_summary),
            "source_50m_manifest": _rel(args.source_50m_manifest),
            "source_50m_rows": _rel(args.source_50m_rows),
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
    _write_json(ladder_path, {"schema_name": "P30Step50NClasses", "classes": CLASSES})
    _write_jsonl(audited_path, rows_50m)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "selector_pool_delta_vs_50k": post["selector_pool_delta_vs_50k"],
                "best_selector_score_fraction_of_threshold_50m": post[
                    "best_selector_score_fraction_of_threshold_50m"
                ],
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
