#!/usr/bin/env python3
"""P30 Step 50X: classify the Step 50W phase bridge outcome."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50x-phase-bridge-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50x_phase_bridge_outcome_classifier_summary_v1.json"

SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50V_SUMMARY = (
    ROOT
    / "outputs/p30/step50v-field-focus-restoration-outcome-classifier-v1"
    / "p30_step50v_field_focus_restoration_outcome_classifier_summary.json"
)
SOURCE_50W_SUMMARY = (
    ROOT
    / "outputs/p30/step50w-phase-bridge-prepare-panel-v1"
    / "p30_step50w_phase_bridge_prepare_panel_summary.json"
)
SOURCE_50W_MANIFEST = (
    ROOT
    / "outputs/p30/step50w-phase-bridge-prepare-panel-v1"
    / "p30_step50w_phase_bridge_prepare_panel_manifest.json"
)
SOURCE_50W_ROWS = (
    ROOT
    / "outputs/p30/step50w-phase-bridge-prepare-panel-v1"
    / "p30_step50w_phase_bridge_prepare_panel_alignment_records.jsonl"
)


INTRO = """\
Step 50X classifies the Step 50W no-probe phase bridge bracket.

50V named the 50U boundary as a dose/phase tradeoff: strict selector rows and
field-focus rows were both available, but not in the same row. Step 50W tested
the natural interpolation hypothesis directly by inserting intermediate
dose/cap/y points between the dose050 strict row and the dose055 field-rich
near-selector row.

The observation is sharper than "intermediate dose did not promote." The bridge
interval preserved field-rich rows but collapsed selector score and produced no
strict joint selector. That means the 50U dose055 near-score pocket was not a
smooth monotone midpoint between dose050 and dose055. The naturalization gap is
now a discontinuous or phase-sensitive pocket: availability exists, but the
bridge cannot be recovered by simple interpolation.
"""


CLASSES = [
    {
        "class_id": "step50x_phase_bridge_outcome_classifier",
        "definition": "Classifies whether Step 50W composed strict selector eligibility and field focus in one no-probe bridge row.",
        "introduced_by": "P30 Step 50X",
        "promotion_allowed": False,
    },
    {
        "class_id": "intermediate_bridge_collapses_selector_score_without_losing_field_focus",
        "definition": "Intermediate no-probe bridge rows preserve field focus but lose strict selector competence.",
        "introduced_by": "P30 Step 50X",
        "promotion_allowed": False,
    },
    {
        "class_id": "nonmonotone_phase_sensitive_selector_pocket",
        "definition": "The previously observed near-selector pocket is not recovered by smooth dose/cap/y interpolation.",
        "introduced_by": "P30 Step 50X",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_rich_neck_distant_near_selector_rows",
        "definition": "Source high-field-focus rows approach selector score but fail strict composition through neck distance, amplitude, or score.",
        "introduced_by": "P30 Step 50X",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50X phase bridge outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50v-summary", type=Path, default=SOURCE_50V_SUMMARY)
    parser.add_argument("--source-50w-summary", type=Path, default=SOURCE_50W_SUMMARY)
    parser.add_argument("--source-50w-manifest", type=Path, default=SOURCE_50W_MANIFEST)
    parser.add_argument("--source-50w-rows", type=Path, default=SOURCE_50W_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50x_phase_bridge_outcome_classifier")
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


def _merge_rows(manifest: dict[str, Any], alignment_rows: list[dict[str, Any]], thresholds: dict[str, Any]) -> list[dict[str, Any]]:
    align_by_id = {str(row.get("candidate_id")): row for row in alignment_rows}
    rows: list[dict[str, Any]] = []
    for row in manifest.get("prepare_catalog") or []:
        align = align_by_id.get(str(row.get("candidate_id"))) or {}
        gate = _gate(row, thresholds)
        values = gate["values"]
        rows.append(
            {
                "candidate_id": row.get("candidate_id"),
                "load_id": row.get("load_id"),
                "seed": row.get("seed"),
                "prepare_step": row.get("prepare_step"),
                "role": align.get("role"),
                "prepare_pool_role": row.get("prepare_pool_role"),
                "selector_class": row.get("selector_class"),
                "selector_score": values["selector_score"],
                "field_focus_score": _f(align.get("field_focus_score")),
                "high_field_focus": bool(align.get("high_field_focus")),
                "selector_competent": bool(align.get("selector_competent")),
                "alignment_class": align.get("selector_field_alignment_class"),
                "phase_band": align.get("phase_band"),
                "gate_values": values,
                "gate_passed": gate["passed"],
                "gate_pass_count": gate["pass_count"],
                "failed_components": gate["failed_components"],
            }
        )
    return rows


def _best(rows: list[dict[str, Any]], key: str) -> dict[str, Any] | None:
    if not rows:
        return None
    return sorted(rows, key=lambda row: _f(row.get(key)), reverse=True)[0]


def _compact(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "candidate_id": row.get("candidate_id"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "prepare_step": row.get("prepare_step"),
        "role": row.get("role"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "selector_class": row.get("selector_class"),
        "selector_score": row.get("selector_score"),
        "field_focus_score": row.get("field_focus_score"),
        "high_field_focus": row.get("high_field_focus"),
        "selector_competent": row.get("selector_competent"),
        "gate_pass_count": row.get("gate_pass_count"),
        "failed_components": row.get("failed_components"),
        "gate_values": row.get("gate_values"),
        "alignment_class": row.get("alignment_class"),
    }


def _classify(summary_50u: dict[str, Any], rows: list[dict[str, Any]], thresholds: dict[str, Any]) -> dict[str, Any]:
    post_50u = summary_50u.get("post_result_classification") or {}
    high_threshold = _f(post_50u.get("high_focus_threshold"))
    selector_threshold = _f(thresholds["selector_score_min"])
    joint_rows = [row for row in rows if row.get("selector_competent")]
    high_rows = [row for row in rows if row.get("high_field_focus")]
    aligned_rows = [row for row in rows if row.get("selector_competent") and row.get("high_field_focus")]
    source_high = [row for row in high_rows if row.get("role") == "source"]
    weak_source_high = [row for row in source_high if not row.get("selector_competent")]
    near_score_high = [
        row
        for row in source_high
        if _f(row.get("selector_score")) >= 0.90 * selector_threshold and not row.get("selector_competent")
    ]
    source_high_gate3 = [
        row
        for row in source_high
        if int(row.get("gate_pass_count") or 0) >= 3 and not row.get("selector_competent")
    ]
    joint_load_counts = Counter(str(row.get("load_id")) for row in joint_rows)
    high_load_counts = Counter(str(row.get("load_id")) for row in high_rows)
    source_high_load_counts = Counter(str(row.get("load_id")) for row in source_high)
    joint_steps = [_f(row.get("prepare_step")) for row in joint_rows]
    source_high_steps = [_f(row.get("prepare_step")) for row in source_high]

    if aligned_rows:
        verdict = "step50x_selector_field_alignment_candidate_present_non_promoting"
        overall = "selector_field_alignment_candidate_present"
        next_axis = "source_control_specificity_before_coupling"
    elif joint_rows and source_high:
        verdict = "step50x_dose_phase_tradeoff_decouples_selector_and_field_focus_non_promoting"
        overall = "dose_phase_tradeoff_decouples_selector_and_field_focus"
        next_axis = "phase_bridge_between_late_selector_rows_and_mature_field_rows"
    elif joint_rows:
        verdict = "step50x_late_selector_rich_field_weakened_non_promoting"
        overall = "late_selector_rich_field_weakened_rows"
        next_axis = "restore_field_focus_to_late_selector_rows"
    elif source_high:
        verdict = "step50x_intermediate_bridge_collapses_selector_score_without_losing_field_focus_non_promoting"
        overall = "intermediate_bridge_collapses_selector_score_without_losing_field_focus"
        next_axis = "stop_interpolation_branch_and_record_nonmonotone_selector_pocket"
    else:
        verdict = "step50x_no_useful_component_progress_non_promoting"
        overall = "no_useful_component_progress"
        next_axis = "stop_branch_or_redesign_regime"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_axis": next_axis,
        "high_focus_threshold": high_threshold,
        "selector_score_threshold": selector_threshold,
        "aligned_rows": len(aligned_rows),
        "joint_selector_rows": len(joint_rows),
        "high_field_focus_rows": len(high_rows),
        "source_high_field_focus_rows": len(source_high),
        "weak_source_high_field_focus_rows": len(weak_source_high),
        "near_score_source_high_rows": len(near_score_high),
        "source_high_gate3_rows": len(source_high_gate3),
        "joint_load_counts": dict(sorted(joint_load_counts.items())),
        "high_focus_load_counts": dict(sorted(high_load_counts.items())),
        "source_high_focus_load_counts": dict(sorted(source_high_load_counts.items())),
        "joint_step_range": [min(joint_steps), max(joint_steps)] if joint_steps else None,
        "source_high_step_range": [min(source_high_steps), max(source_high_steps)] if source_high_steps else None,
        "best_joint_selector_row": _compact(_best(joint_rows, "selector_score")),
        "best_source_high_focus_row_by_selector": _compact(_best(source_high, "selector_score")),
        "best_source_high_focus_row_by_focus": _compact(_best(source_high, "field_focus_score")),
        "best_near_score_source_high_row": _compact(_best(near_score_high, "selector_score")),
        "best_source_high_gate3_row": _compact(_best(source_high_gate3, "selector_score")),
        "failure_counts_all": dict(sorted(Counter(item for row in rows for item in row.get("failed_components", [])).items())),
        "failure_counts_source_high": dict(
            sorted(Counter(item for row in source_high for item in row.get("failed_components", [])).items())
        ),
        "failure_counts_joint": dict(
            sorted(Counter(item for row in joint_rows for item in row.get("failed_components", [])).items())
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50X - Phase Bridge Outcome Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Aligned rows: {post['aligned_rows']}",
        f"- Joint-selector rows: {post['joint_selector_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Source high-field-focus rows: {post['source_high_field_focus_rows']}",
        f"- Near-score source high-focus rows: {post['near_score_source_high_rows']}",
        f"- Joint step range: {post['joint_step_range']}",
        f"- Source high-focus step range: {post['source_high_step_range']}",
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
    summary_50v = _load_json(args.source_50v_summary)
    summary_50w = _load_json(args.source_50w_summary)
    manifest_50w = _load_json(args.source_50w_manifest)
    alignment_50w = _load_jsonl(args.source_50w_rows)
    thresholds = summary_50d["proxy_thresholds"]
    rows = _merge_rows(manifest_50w, alignment_50w, thresholds)
    post = _classify(summary_50w, rows, thresholds)
    checks = {
        "source_50v_loaded": summary_50v.get("verdict")
        == "step50v_dose_phase_tradeoff_decouples_selector_and_field_focus_non_promoting",
        "source_50w_loaded": summary_50w.get("verdict")
        == "step50w_field_focus_without_selector_lift_non_promoting",
        "rows_loaded": len(rows) > 0,
        "classification_emitted": bool(post.get("overall_class")),
        "no_aligned_candidate_claim": int(post["aligned_rows"]) == 0,
    }
    check_pass = sum(1 for value in checks.values() if value)
    interpretation = (
        "50W disproves the simple interpolation version of the phase-bridge hypothesis. Intermediate dose/cap/y rows "
        "preserved field focus, including source high-focus rows, but they collapsed selector competence: no strict "
        "joint selector remained and the best source selector scores were far below the 50U dose055 near-score pocket. "
        "The useful class is therefore nonmonotone phase-sensitive selector availability. The system can express the "
        "pieces, but the route between them is not a smooth parameter bridge."
    )
    next_step = (
        "Do not keep interpolating dose/cap around this pocket. The next useful P30I move is a short arc-level "
        "classifier for Steps 50Q-50X: which native-precondition components are now available, which composition "
        "boundary is still missing, and what would count as naturalization rather than another found pocket."
    )
    summary = {
        "schema_name": "P30Step50XPhaseBridgeOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50X",
        "phase_status": "completed_phase_bridge_outcome_classifier"
        if check_pass == len(checks)
        else "incomplete_phase_bridge_outcome_classifier",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50d_summary": _rel(args.source_50d_summary),
            "source_50v_summary": _rel(args.source_50v_summary),
            "source_50w_summary": _rel(args.source_50w_summary),
            "source_50w_manifest": _rel(args.source_50w_manifest),
            "source_50w_rows": _rel(args.source_50w_rows),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda_run": True,
            "no_probe_support_added": True,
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
    _write_json(ladder_path, {"schema_name": "P30Step50XClasses", "classes": CLASSES})
    _write_jsonl(audited_path, rows)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "aligned_rows": post["aligned_rows"],
                "joint_selector_rows": post["joint_selector_rows"],
                "source_high_field_focus_rows": post["source_high_field_focus_rows"],
                "near_score_source_high_rows": post["near_score_source_high_rows"],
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
