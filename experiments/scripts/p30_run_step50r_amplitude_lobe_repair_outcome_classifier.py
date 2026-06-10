#!/usr/bin/env python3
"""P30 Step 50R: classify the Step 50Q amplitude/lobe repair outcome."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50r-amplitude-lobe-repair-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50r_amplitude_lobe_repair_outcome_classifier_summary_v1.json"

SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50P_SUMMARY = (
    ROOT
    / "outputs/p30/step50p-composition-outcome-classifier-v1"
    / "p30_step50p_composition_outcome_classifier_summary.json"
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
SOURCE_50Q_SUMMARY = (
    ROOT
    / "outputs/p30/step50q-amplitude-lobe-repair-prepare-panel-v1"
    / "p30_step50q_amplitude_lobe_repair_prepare_panel_summary.json"
)
SOURCE_50Q_MANIFEST = (
    ROOT
    / "outputs/p30/step50q-amplitude-lobe-repair-prepare-panel-v1"
    / "p30_step50q_amplitude_lobe_repair_prepare_panel_manifest.json"
)
SOURCE_50Q_ROWS = (
    ROOT
    / "outputs/p30/step50q-amplitude-lobe-repair-prepare-panel-v1"
    / "p30_step50q_amplitude_lobe_repair_prepare_panel_alignment_records.jsonl"
)


INTRO = """\
Step 50R classifies the Step 50Q repair panel without running more CUDA.

50P classified the 50O y318405/cap51 expression as a co-localized compact
source-high-focus near-gate row. 50Q then tried to repair the remaining
amplitude, lobe-separation, and selector-score failures using small y shifts
and reduced cap fractions. 50R asks what actually moved and whether the repair
kept the composed object together.
"""


CLASSES = [
    {
        "class_id": "step50r_amplitude_lobe_repair_outcome_classifier",
        "definition": "Classifies whether Step 50Q repaired amplitude/lobe/score without losing the composed object.",
        "introduced_by": "P30 Step 50R",
        "promotion_allowed": False,
    },
    {
        "class_id": "repair_components_available_but_decoupled",
        "definition": "The repair panel creates score, lobe, and focus components, but not in the same strict source high-focus compact row.",
        "introduced_by": "P30 Step 50R",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_score_lift_without_field_focus",
        "definition": "A selector row reaches the score gate but is not a high-field-focus composed row.",
        "introduced_by": "P30 Step 50R",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_focus_lobe_lift_neck_distant",
        "definition": "High-field-focus rows gain lobe structure but remain neck-distant and low-score.",
        "introduced_by": "P30 Step 50R",
        "promotion_allowed": False,
    },
    {
        "class_id": "strict_prepare_alignment_not_reached",
        "definition": "No no-probe prepare row reaches the strict 50D selector-field alignment gate.",
        "introduced_by": "P30 Step 50R",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50R amplitude/lobe repair outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50p-summary", type=Path, default=SOURCE_50P_SUMMARY)
    parser.add_argument("--source-50o-summary", type=Path, default=SOURCE_50O_SUMMARY)
    parser.add_argument("--source-50o-manifest", type=Path, default=SOURCE_50O_MANIFEST)
    parser.add_argument("--source-50o-rows", type=Path, default=SOURCE_50O_ROWS)
    parser.add_argument("--source-50q-summary", type=Path, default=SOURCE_50Q_SUMMARY)
    parser.add_argument("--source-50q-manifest", type=Path, default=SOURCE_50Q_MANIFEST)
    parser.add_argument("--source-50q-rows", type=Path, default=SOURCE_50Q_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50r_amplitude_lobe_repair_outcome_classifier")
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
    summary_50o: dict[str, Any],
    rows_50o: list[dict[str, Any]],
    summary_50q: dict[str, Any],
    rows_50q: list[dict[str, Any]],
    thresholds: dict[str, Any],
) -> dict[str, Any]:
    post_50o = summary_50o.get("post_result_classification") or {}
    post_50q = summary_50q.get("post_result_classification") or {}
    selector_50q = [row for row in rows_50q if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    high_50q = [row for row in rows_50q if row.get("high_field_focus")]
    source_high_50q = [row for row in high_50q if row.get("role") == "source"]
    weak_high_50q = [row for row in rows_50q if row.get("weak_selector_high_focus")]
    strict_50q = [row for row in rows_50q if row.get("strict_joint_selector")]
    selector_50o = [row for row in rows_50o if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    weak_high_50o = [row for row in rows_50o if row.get("weak_selector_high_focus")]

    best_selector_50q = _best(selector_50q, "selector_score")
    best_source_high_50q = _best(source_high_50q, "selector_score")
    best_weak_high_50q = _best(weak_high_50q, "selector_score")

    selector_pool_delta = int(post_50q.get("selector_pool_rows") or 0) - int(post_50o.get("selector_pool_rows") or 0)
    weak_high_delta = int(post_50q.get("weak_selector_high_focus_rows") or 0) - int(
        post_50o.get("weak_selector_high_focus_rows") or 0
    )
    high_focus_delta = int(post_50q.get("high_field_focus_rows") or 0) - int(post_50o.get("high_field_focus_rows") or 0)
    score_threshold = _f(thresholds["selector_score_min"], 1.0)
    lobe_threshold = _f(thresholds["split_lobe_separation_min"], 1.0)
    amp_threshold = _f(thresholds["bounded_amplitude_max"], 1.0)

    composed_candidates = [
        row
        for row in weak_high_50q
        if row.get("selector_class") == "selector_neck_proximal_compact_or_unresolved"
        and bool((row.get("gate_passed") or {}).get("neck_distance"))
        and bool((row.get("gate_passed") or {}).get("signed_balance"))
    ]
    best_composed = _best(composed_candidates, "selector_score")
    best_composed_values = (best_composed or {}).get("gate_values") or {}
    best_composed_score_fraction = _f(best_composed_values.get("selector_score")) / score_threshold
    best_composed_lobe_fraction = _f(best_composed_values.get("lobe_separation_px")) / lobe_threshold
    best_composed_amp_ratio = _f(best_composed_values.get("pre_polarity_max")) / amp_threshold

    score_gate_rows = [row for row in selector_50q if bool((row.get("gate_passed") or {}).get("selector_score"))]
    lobe_neck_balance_rows = [
        row
        for row in selector_50q
        if bool((row.get("gate_passed") or {}).get("lobe_separation"))
        and bool((row.get("gate_passed") or {}).get("neck_distance"))
        and bool((row.get("gate_passed") or {}).get("signed_balance"))
    ]
    high_focus_lobe_rows = [
        row for row in weak_high_50q if bool((row.get("gate_passed") or {}).get("lobe_separation"))
    ]
    best_score_gate = _best(score_gate_rows, "selector_score")
    best_lobe_neck_balance = _best(lobe_neck_balance_rows, "selector_score")
    best_high_focus_lobe = _best(high_focus_lobe_rows, "selector_score")

    strict_reached = bool(strict_50q)
    if strict_reached:
        verdict = "step50r_strict_prepare_alignment_candidate_found_non_promoting"
        overall = "strict_prepare_alignment_candidate"
        next_axis = "source_control_specificity_audit_before_coupling"
    elif composed_candidates:
        verdict = "step50r_repaired_composed_near_gate_non_promoting"
        overall = "repaired_composed_near_gate"
        next_axis = "attenuate_amplitude_and_lift_lobe_separation_without_losing_score_focus"
    elif score_gate_rows and lobe_neck_balance_rows and high_focus_lobe_rows:
        verdict = "step50r_repair_components_available_but_decoupled_non_promoting"
        overall = "repair_components_available_but_decoupled"
        next_axis = "load_dose_or_timing_attenuation_for_composed_anchor"
    elif score_gate_rows:
        verdict = "step50r_selector_score_lift_without_field_focus_non_promoting"
        overall = "selector_score_lift_without_field_focus"
        next_axis = "restore_field_focus_to_score_gate_row"
    elif high_focus_lobe_rows:
        verdict = "step50r_field_focus_lobe_lift_neck_distant_non_promoting"
        overall = "field_focus_lobe_lift_neck_distant"
        next_axis = "restore_neck_proximity_to_field_focus_lobe_rows"
    else:
        verdict = "step50r_repair_no_joint_gate_progress_non_promoting"
        overall = "repair_no_joint_gate_progress"
        next_axis = "stop_repair_branch_or_redesign"

    failure_counts = Counter(component for row in rows_50q for component in row.get("failed_components", []))
    weak_failure_counts = Counter(component for row in weak_high_50q for component in row.get("failed_components", []))
    selector_failure_counts = Counter(component for row in selector_50q for component in row.get("failed_components", []))
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "strict_joint_selector_rows": len(strict_50q),
        "selector_pool_rows_50q": int(post_50q.get("selector_pool_rows") or 0),
        "selector_pool_rows_50o": int(post_50o.get("selector_pool_rows") or 0),
        "selector_pool_delta_vs_50o": selector_pool_delta,
        "high_field_focus_rows_50q": int(post_50q.get("high_field_focus_rows") or 0),
        "high_field_focus_rows_50o": int(post_50o.get("high_field_focus_rows") or 0),
        "high_field_focus_delta_vs_50o": high_focus_delta,
        "weak_selector_high_focus_rows_50q": int(post_50q.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_rows_50o": int(post_50o.get("weak_selector_high_focus_rows") or 0),
        "weak_selector_high_focus_delta_vs_50o": weak_high_delta,
        "score_gate_rows_50q": len(score_gate_rows),
        "lobe_neck_balance_rows_50q": len(lobe_neck_balance_rows),
        "high_focus_lobe_rows_50q": len(high_focus_lobe_rows),
        "best_selector_score_50q": _f(best_selector_50q.get("selector_score") if best_selector_50q else 0.0),
        "best_source_high_focus_selector_score_50q": _f(
            best_source_high_50q.get("selector_score") if best_source_high_50q else 0.0
        ),
        "best_weak_high_score_50q": _f(best_weak_high_50q.get("selector_score") if best_weak_high_50q else 0.0),
        "best_composed_score_fraction_of_threshold": best_composed_score_fraction,
        "best_composed_lobe_fraction_of_threshold": best_composed_lobe_fraction,
        "best_composed_amplitude_ratio_to_threshold": best_composed_amp_ratio,
        "best_score_gate_row_50q": _compact(best_score_gate),
        "best_lobe_neck_balance_row_50q": _compact(best_lobe_neck_balance),
        "best_high_focus_lobe_row_50q": _compact(best_high_focus_lobe),
        "failure_counts_50q": dict(sorted(failure_counts.items())),
        "selector_pool_failure_counts_50q": dict(sorted(selector_failure_counts.items())),
        "weak_selector_high_focus_failure_counts_50q": dict(sorted(weak_failure_counts.items())),
        "best_selector_row_50q": _compact(best_selector_50q),
        "best_source_high_focus_row_50q": _compact(best_source_high_50q),
        "best_weak_high_row_50q": _compact(best_weak_high_50q),
        "best_composed_row_50q": _compact(best_composed),
        "selector_pool_load_counts_50q": dict(sorted(Counter(str(row.get("load_id")) for row in selector_50q).items())),
        "high_focus_load_counts_50q": dict(sorted(Counter(str(row.get("load_id")) for row in high_50q).items())),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50R - Amplitude / Lobe Repair Outcome Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Strict joint-selector rows: {post['strict_joint_selector_rows']}",
        f"- Selector-pool delta vs 50O: {post['selector_pool_delta_vs_50o']}",
        f"- High-field-focus delta vs 50O: {post['high_field_focus_delta_vs_50o']}",
        f"- Weak selector/high-focus delta vs 50O: {post['weak_selector_high_focus_delta_vs_50o']}",
        f"- Score-gate rows: {post['score_gate_rows_50q']}",
        f"- Lobe/neck/balance rows: {post['lobe_neck_balance_rows_50q']}",
        f"- High-focus/lobe rows: {post['high_focus_lobe_rows_50q']}",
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
    summary_50p = _load_json(args.source_50p_summary)
    summary_50o = _load_json(args.source_50o_summary)
    manifest_50o = _load_json(args.source_50o_manifest)
    rows_50o_alignment = _load_jsonl(args.source_50o_rows)
    summary_50q = _load_json(args.source_50q_summary)
    manifest_50q = _load_json(args.source_50q_manifest)
    rows_50q_alignment = _load_jsonl(args.source_50q_rows)
    thresholds = summary_50d["proxy_thresholds"]
    rows_50o = _audit_50m_rows(manifest_50o, rows_50o_alignment, thresholds)
    rows_50q = _audit_50m_rows(manifest_50q, rows_50q_alignment, thresholds)
    post = _classify(summary_50o, rows_50o, summary_50q, rows_50q, thresholds)
    checks = {
        "source_50p_loaded": summary_50p.get("verdict")
        == "step50p_co_localized_compact_source_high_focus_near_gate_non_promoting",
        "source_50o_loaded": summary_50o.get("verdict")
        == "step50o_field_focus_without_selector_lift_non_promoting",
        "source_50q_loaded": summary_50q.get("verdict")
        == "step50q_field_focus_without_selector_lift_non_promoting",
        "audited_rows_available": len(rows_50q) > 0,
        "comparison_rows_available": len(rows_50o) > 0,
        "classification_emitted": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if value)
    interpretation = (
        "50Q did not repair the composed object. It made useful components more available: one mature selector row "
        "passed the selector-score gate, another passed lobe/neck/balance with a near-threshold score, and high-focus "
        "rows with lobe structure appeared. But those components split across rows and seeds. The source high-focus "
        "rows were neck-distant, while the best selector/lobe repair rows were not the co-localized high-field-focus "
        "compact rows from 50O."
    )
    next_step = (
        "Step 50S should not keep adjusting cap geometry alone. The next no-probe branch should test whether load-dose "
        "or timing attenuation can reduce amplitude on the y318405/cap505 anchor without separating score, lobe, and "
        "source high-field focus."
    )
    summary = {
        "schema_name": "P30Step50RAmplitudeLobeRepairOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50R",
        "phase_status": "completed_amplitude_lobe_repair_outcome_classifier"
        if check_pass == len(checks)
        else "incomplete_amplitude_lobe_repair_outcome_classifier",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50p_summary": _rel(args.source_50p_summary),
            "source_50o_summary": _rel(args.source_50o_summary),
            "source_50o_manifest": _rel(args.source_50o_manifest),
            "source_50o_rows": _rel(args.source_50o_rows),
            "source_50q_summary": _rel(args.source_50q_summary),
            "source_50q_manifest": _rel(args.source_50q_manifest),
            "source_50q_rows": _rel(args.source_50q_rows),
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
    _write_json(ladder_path, {"schema_name": "P30Step50RClasses", "classes": CLASSES})
    _write_jsonl(audited_path, rows_50q)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "selector_pool_delta_vs_50o": post["selector_pool_delta_vs_50o"],
                "score_gate_rows_50q": post["score_gate_rows_50q"],
                "lobe_neck_balance_rows_50q": post["lobe_neck_balance_rows_50q"],
                "high_focus_lobe_rows_50q": post["high_focus_lobe_rows_50q"],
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
