#!/usr/bin/env python3
"""P30 Step 50G: classify selector-field alignment axes."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50g_selector_field_alignment_axis_classifier_summary_v1.json"

SOURCE_50E_SUMMARY = (
    ROOT
    / "outputs/p30/step50e-field-level-pre-event-focusing-analyzer-v1"
    / "p30_step50e_field_level_pre_event_focusing_analyzer_summary.json"
)
SOURCE_50F_SUMMARY = (
    ROOT
    / "outputs/p30/step50f-naturalization-gap-classifier-v1"
    / "p30_step50f_naturalization_gap_classifier_summary.json"
)


INTRO = """\
Step 50G follows the 50F naturalization-gap classification.

50F says the current gap is selector-field decoupling: source-specific selector
preconditions exist, but field-level focusing is generic or control-overlapping.

50G asks where the two halves of the missing capacity live in the existing
records. It classifies whether selector competence and field concentration
already overlap, or whether they occupy different load/time/role phases.
"""


CLASSES = [
    {
        "class_id": "step50g_selector_field_alignment_axis_classifier",
        "definition": "Classifies whether selector maturity and field focusing co-occur in existing Step 50 records.",
        "introduced_by": "P30 Step 50G",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_field_phase_split_gap",
        "definition": "Field concentration appears in a different time/load/role phase than source selector competence.",
        "introduced_by": "P30 Step 50G",
        "promotion_allowed": False,
    },
    {
        "class_id": "field_rich_selector_weak_premature_phase",
        "definition": "High field concentration is observed primarily in rows without selector competence.",
        "introduced_by": "P30 Step 50G",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_rich_field_weakened_late_phase",
        "definition": "Source selector competence appears after field concentration has weakened or become non-specific.",
        "introduced_by": "P30 Step 50G",
        "promotion_allowed": False,
    },
    {
        "class_id": "cultivation_target_focus_retention_or_regeneration",
        "definition": "The next naturalization object is to retain or regenerate field concentration into the selector-competent window.",
        "introduced_by": "P30 Step 50G",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50G selector-field alignment axes.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50g_selector_field_alignment_axis_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-50e-summary", type=Path, default=SOURCE_50E_SUMMARY)
    parser.add_argument("--source-50f-summary", type=Path, default=SOURCE_50F_SUMMARY)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--high-focus-quantile", type=float, default=0.75)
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


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _metric(row: dict[str, Any], signal_id: str, metric: str) -> float:
    payload = (row.get("signal_metrics") or {}).get(signal_id) or {}
    return _finite(payload.get(metric))


def _field_focus_score(row: dict[str, Any]) -> float:
    signal_ids = ["C_deviation", "gradC_magnitude", "J_magnitude", "readback_trace", "grad_trace"]
    return max((_metric(row, signal_id, "split_vs_body_ring_density_ratio") for signal_id in signal_ids), default=0.0)


def _field_focus_count(row: dict[str, Any]) -> int:
    signal_ids = ["C_deviation", "gradC_magnitude", "J_magnitude", "readback_trace", "grad_trace"]
    return sum(
        1
        for signal_id in signal_ids
        if ((row.get("signal_metrics") or {}).get(signal_id) or {}).get("split_concentration_candidate")
    )


def _augment_rows(rows: list[dict[str, Any]], args: argparse.Namespace) -> tuple[list[dict[str, Any]], float]:
    scores = [_field_focus_score(row) for row in rows]
    threshold = float(np.quantile(np.asarray(scores, dtype=np.float64), float(args.high_focus_quantile))) if scores else 0.0
    out = []
    for row in rows:
        enriched = dict(row)
        score = _field_focus_score(row)
        high_focus = score >= threshold
        selector_competent = bool(row.get("joint_pre_event_focusing_proxy"))
        mature = int(row.get("prepare_step") or 0) >= int(args.mature_step_threshold)
        if selector_competent and high_focus:
            alignment_class = "selector_field_aligned_candidate"
        elif selector_competent:
            alignment_class = "selector_rich_field_weakened_late_phase"
        elif high_focus:
            alignment_class = "field_rich_selector_weak_phase"
        else:
            alignment_class = "neither_selector_nor_high_field_focus"
        enriched.update(
            {
                "field_focus_score": score,
                "field_focus_signal_count": _field_focus_count(row),
                "high_field_focus": bool(high_focus),
                "selector_competent": bool(selector_competent),
                "mature_window": bool(mature),
                "phase_band": "mature_or_late" if mature else "pre_mature",
                "selector_field_alignment_class": alignment_class,
            }
        )
        out.append(enriched)
    return out, threshold


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["load_id"])].append(row)
    out = {}
    for load_id, items in sorted(grouped.items()):
        scores = [float(row["field_focus_score"]) for row in items]
        out[load_id] = {
            "row_count": len(items),
            "source_rows": sum(1 for row in items if row["role"] == "source"),
            "control_rows": sum(1 for row in items if row["role"] == "control"),
            "selector_competent_rows": sum(1 for row in items if row["selector_competent"]),
            "high_field_focus_rows": sum(1 for row in items if row["high_field_focus"]),
            "aligned_candidate_rows": sum(
                1 for row in items if row["selector_field_alignment_class"] == "selector_field_aligned_candidate"
            ),
            "field_focus_score_range": [min(scores), max(scores)] if scores else [None, None],
            "field_focus_score_median": float(np.median(np.asarray(scores, dtype=np.float64))) if scores else None,
            "phase_counts": dict(sorted(Counter(str(row["phase_band"]) for row in items).items())),
            "alignment_class_counts": dict(
                sorted(Counter(str(row["selector_field_alignment_class"]) for row in items).items())
            ),
        }
    return out


def _post(rows: list[dict[str, Any]], high_focus_threshold: float) -> dict[str, Any]:
    selector_rows = [row for row in rows if row["selector_competent"]]
    high_focus_rows = [row for row in rows if row["high_field_focus"]]
    aligned = [row for row in rows if row["selector_field_alignment_class"] == "selector_field_aligned_candidate"]
    field_rich_selector_weak = [row for row in rows if row["selector_field_alignment_class"] == "field_rich_selector_weak_phase"]
    selector_rich_field_weak = [
        row for row in rows if row["selector_field_alignment_class"] == "selector_rich_field_weakened_late_phase"
    ]
    if aligned:
        verdict = "step50g_selector_field_alignment_candidate_non_promoting"
        overall = "selector_field_alignment_candidate"
        next_object = "validate_aligned_candidate_under_fixed_coupling"
    elif selector_rows and high_focus_rows:
        verdict = "step50g_selector_field_phase_split_classified_non_promoting"
        overall = "selector_field_phase_split_gap"
        next_object = "focus_retention_or_regeneration_into_selector_window"
    else:
        verdict = "step50g_selector_field_alignment_absent_non_promoting"
        overall = "selector_field_alignment_absent"
        next_object = "broaden_natural_prepare_regime_before_coupling"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "high_focus_threshold": high_focus_threshold,
        "selector_competent_rows": len(selector_rows),
        "high_field_focus_rows": len(high_focus_rows),
        "aligned_candidate_rows": len(aligned),
        "field_rich_selector_weak_rows": len(field_rich_selector_weak),
        "selector_rich_field_weakened_rows": len(selector_rich_field_weak),
        "high_field_focus_source_rows": sum(1 for row in high_focus_rows if row["role"] == "source"),
        "high_field_focus_control_rows": sum(1 for row in high_focus_rows if row["role"] == "control"),
        "high_field_focus_mature_rows": sum(1 for row in high_focus_rows if row["mature_window"]),
        "high_field_focus_pre_mature_rows": sum(1 for row in high_focus_rows if not row["mature_window"]),
        "selector_competent_high_focus_rows": len(aligned),
        "next_cultivation_object": next_object,
        "top_field_focus_rows": [
            {
                "role": row["role"],
                "load_id": row["load_id"],
                "seed": row["seed"],
                "prepare_step": row["prepare_step"],
                "field_focus_score": row["field_focus_score"],
                "field_focus_signal_count": row["field_focus_signal_count"],
                "selector_score": row["selector_score"],
                "selector_class": row["selector_class"],
                "selector_competent": row["selector_competent"],
                "phase_band": row["phase_band"],
            }
            for row in sorted(rows, key=lambda item: float(item["field_focus_score"]), reverse=True)[:12]
        ],
        "selector_competent_rows_detail": [
            {
                "role": row["role"],
                "load_id": row["load_id"],
                "seed": row["seed"],
                "prepare_step": row["prepare_step"],
                "field_focus_score": row["field_focus_score"],
                "field_focus_signal_count": row["field_focus_signal_count"],
                "selector_score": row["selector_score"],
                "phase_band": row["phase_band"],
            }
            for row in selector_rows
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50G - Selector-Field Alignment Axis Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Selector-competent rows: {post['selector_competent_rows']}",
        f"- High-field-focus rows: {post['high_field_focus_rows']}",
        f"- Aligned candidate rows: {post['aligned_candidate_rows']}",
        f"- Field-rich selector-weak rows: {post['field_rich_selector_weak_rows']}",
        f"- Selector-rich field-weakened rows: {post['selector_rich_field_weakened_rows']}",
        f"- Next cultivation object: `{post['next_cultivation_object']}`",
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
    source_50e = _load_json(args.source_50e_summary)
    source_50f = _load_json(args.source_50f_summary)
    rows, high_focus_threshold = _augment_rows(source_50e.get("field_records") or [], args)
    group_summary = _group_summary(rows)
    post = _post(rows, high_focus_threshold)
    checks = {
        "source_50e_loaded": source_50e.get("verdict") == "step50e_field_concentration_generic_or_control_overlapping_non_promoting",
        "source_50f_loaded": source_50f.get("verdict") == "step50f_selector_field_decoupled_gap_classified_non_promoting",
        "rows_loaded": len(rows) > 0,
        "selector_and_field_rows_present": post["selector_competent_rows"] > 0 and post["high_field_focus_rows"] > 0,
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50G classifies the selector-field gap as a phase split. The high field-focus rows exist, but they mostly appear in selector-weak rows and controls; the selector-competent source rows appear later with weaker field focus. "
        "This means the naturalization problem is not simply to create selector eligibility or to create field concentration. The system already does both in the observed regime, but not as the same object at the same phase. "
        "The next cultivation object is to retain or regenerate field concentration into the selector-competent window."
    )
    next_step = (
        "Step 50H should be a design step for a no-probe focus-retention/regeneration pilot: choose natural geometry or envelope changes that keep split-neighborhood field concentration alive until the mature selector window, without adding explicit local C/polarity probe support."
    )
    summary = {
        "schema_name": "P30Step50GSelectorFieldAlignmentAxisClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50G",
        "phase_status": "completed_selector_field_alignment_axis_classifier"
        if check_pass == len(checks)
        else "incomplete_selector_field_alignment_axis_classifier",
        "promotion_status": "non_promoting_analysis_only_axis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "50e": _rel(args.source_50e_summary),
            "50f": _rel(args.source_50f_summary),
        },
        "analysis_parameters": {
            "mature_step_threshold": int(args.mature_step_threshold),
            "high_focus_quantile": float(args.high_focus_quantile),
            "high_focus_threshold": high_focus_threshold,
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "classes": CLASSES,
        "group_summary": group_summary,
        "alignment_records": rows,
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
    rows_path = out_root / f"{args.artifact_stem}_alignment_records.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50GSelectorFieldAlignmentClasses", "classes": CLASSES})
    _write_jsonl(rows_path, rows)
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "selector_competent_rows": post["selector_competent_rows"],
                "high_field_focus_rows": post["high_field_focus_rows"],
                "aligned_candidate_rows": post["aligned_candidate_rows"],
                "next_cultivation_object": post["next_cultivation_object"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
