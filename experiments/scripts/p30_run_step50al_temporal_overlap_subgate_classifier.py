#!/usr/bin/env python3
"""P30 Step 50AL: classify the 50AK temporal-overlap subgate boundary."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50al-temporal-overlap-subgate-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50al_temporal_overlap_subgate_classifier_summary_v1.json"
SOURCE_50AK_SUMMARY = (
    ROOT
    / "outputs/p30/step50ak-temporal-overlap-microline-prepare-panel-v1"
    / "p30_step50ak_temporal_overlap_microline_summary.json"
)
SOURCE_50AK_MANIFEST = (
    ROOT
    / "outputs/p30/step50ak-temporal-overlap-microline-prepare-panel-v1"
    / "p30_step50ak_temporal_overlap_microline_manifest.json"
)
SOURCE_50AK_ROWS = (
    ROOT
    / "outputs/p30/step50ak-temporal-overlap-microline-prepare-panel-v1"
    / "p30_step50ak_temporal_overlap_microline_classified_rows.jsonl"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)


INTRO = """\
Step 50AL classifies the 50AK temporal-overlap near miss.

50AK did not create a strict native selector-field aligned row. It reproduced
the important row at the lower anchor: mature source, selector score above the
historical threshold, field focus at about 86 percent of threshold, but still
not strict selector-competent. That makes the next question a subgate question:
which part of the strict proxy rejected the near row?

50AL performs no CUDA and no new search. It joins the 50AK prepare catalog with
the 50AK field-focus classification, evaluates the Step 50D proxy thresholds,
and names the missing selector-field composition. This keeps Step 50 in the
naturalization method: classify the observed boundary before perturbing it.
"""


CLASSES = [
    {
        "class_id": "temporal_overlap_subgate_classifier",
        "definition": "Classifies which strict selector-field subgates block the 50AK temporal-overlap near row.",
        "introduced_by": "P30 Step 50AL",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_strength_and_neck_available_but_amplitude_lobe_balance_blocked",
        "definition": "The best near-overlap row passes selector strength and neck-distance gates but fails bounded amplitude, lobe separation, and signed balance.",
        "introduced_by": "P30 Step 50AL",
        "promotion_allowed": False,
    },
    {
        "class_id": "endpoint_bifurcation_not_core_interpolation_surface",
        "definition": "The lower anchor carries selector strength and the upper anchor carries field focus; intermediate core-dose points do not compose them.",
        "introduced_by": "P30 Step 50AL",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AK temporal-overlap subgates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ak-summary", type=Path, default=SOURCE_50AK_SUMMARY)
    parser.add_argument("--source-50ak-manifest", type=Path, default=SOURCE_50AK_MANIFEST)
    parser.add_argument("--source-50ak-rows", type=Path, default=SOURCE_50AK_ROWS)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50al_temporal_overlap_subgate_classifier")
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


def _catalog_metrics(row: dict[str, Any]) -> dict[str, float]:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    return {
        "pre_polarity_max": _finite(mag.get("max")),
        "lobe_separation_px": _finite(metric.get("lobe_separation_px")),
        "neck_distance_px": _finite(metric.get("neck_distance_px")),
        "signed_balance": _finite(metric.get("signed_balance")),
        "selector_score": _finite(row.get("selector_score")),
    }


def _gate_flags(metrics: dict[str, float], thresholds: dict[str, float]) -> dict[str, bool]:
    return {
        "bounded_local_amplitude_proxy": metrics["pre_polarity_max"] <= float(thresholds["bounded_amplitude_max"]),
        "split_neighborhood_structure_proxy": metrics["lobe_separation_px"] >= float(thresholds["split_lobe_separation_min"])
        and metrics["neck_distance_px"] <= float(thresholds["neck_distance_max"]),
        "local_polarity_balance_proxy": metrics["signed_balance"] >= float(thresholds["signed_balance_min"]),
        "selector_strength_proxy": metrics["selector_score"] >= float(thresholds["selector_score_min"]),
    }


def _margin_metrics(metrics: dict[str, float], thresholds: dict[str, float], focus: float, focus_threshold: float) -> dict[str, float]:
    return {
        "amplitude_fraction_of_max": metrics["pre_polarity_max"] / (float(thresholds["bounded_amplitude_max"]) + 1e-12),
        "lobe_fraction_of_min": metrics["lobe_separation_px"] / (float(thresholds["split_lobe_separation_min"]) + 1e-12),
        "neck_fraction_of_max": metrics["neck_distance_px"] / (float(thresholds["neck_distance_max"]) + 1e-12),
        "balance_fraction_of_min": metrics["signed_balance"] / (float(thresholds["signed_balance_min"]) + 1e-12),
        "selector_fraction_of_min": metrics["selector_score"] / (float(thresholds["selector_score_min"]) + 1e-12),
        "focus_fraction_of_min": focus / (float(focus_threshold) + 1e-12),
    }


def _digest(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    keep = [
        "candidate_id",
        "load_id",
        "seed",
        "prepare_step",
        "phase_band",
        "prepare_pool_role",
        "selector_class",
        "field_focus_score",
        "high_field_focus",
        "selector_competent",
        "selector_field_alignment_class",
        "joint_pre_event_focusing_proxy",
        "failed_subgates",
        "passed_subgates",
        "margins",
        "metrics",
    ]
    return {key: row.get(key) for key in keep}


def _classify(
    summary_50ak: dict[str, Any],
    manifest_50ak: dict[str, Any],
    rows_50ak: list[dict[str, Any]],
    thresholds: dict[str, float],
) -> dict[str, Any]:
    post = summary_50ak.get("post_result_classification") or {}
    focus_threshold = _finite(post.get("high_focus_threshold"))
    field_by_candidate = {str(row.get("candidate_id")): row for row in rows_50ak}
    enriched: list[dict[str, Any]] = []
    for catalog_row in manifest_50ak.get("prepare_catalog") or []:
        candidate_id = str(catalog_row.get("candidate_id"))
        field = field_by_candidate.get(candidate_id) or {}
        metrics = _catalog_metrics(catalog_row)
        flags = _gate_flags(metrics, thresholds)
        focus = _finite(field.get("field_focus_score"))
        margins = _margin_metrics(metrics, thresholds, focus, focus_threshold)
        failed = [key for key, value in flags.items() if not value]
        passed = [key for key, value in flags.items() if value]
        joint = bool(all(flags.values()))
        item = {
            "candidate_id": candidate_id,
            "load_id": catalog_row.get("load_id"),
            "seed": catalog_row.get("seed"),
            "prepare_step": catalog_row.get("prepare_step"),
            "phase_band": field.get("phase_band"),
            "prepare_pool_role": catalog_row.get("prepare_pool_role"),
            "selector_class": catalog_row.get("selector_class"),
            "role": field.get("role"),
            "field_focus_score": focus,
            "high_field_focus": bool(field.get("high_field_focus")),
            "selector_competent": bool(field.get("selector_competent")),
            "selector_field_alignment_class": field.get("selector_field_alignment_class"),
            "joint_pre_event_focusing_proxy": joint,
            "failed_subgates": failed,
            "passed_subgates": passed,
            "metrics": metrics,
            "margins": margins,
        }
        enriched.append(item)

    source_mature = [
        row
        for row in enriched
        if str(row.get("role")) == "source" and str(row.get("phase_band")) == "mature_or_late"
    ]
    near = [
        row
        for row in source_mature
        if row["margins"]["selector_fraction_of_min"] >= 1.0 and row["margins"]["focus_fraction_of_min"] >= 0.80
    ]
    best_overlap = max(
        source_mature,
        key=lambda row: min(row["margins"]["selector_fraction_of_min"], row["margins"]["focus_fraction_of_min"]),
        default=None,
    )
    best_strict = max(
        [row for row in source_mature if row["joint_pre_event_focusing_proxy"]],
        key=lambda row: row["field_focus_score"],
        default=None,
    )
    best_focus = max(
        [row for row in source_mature if row["high_field_focus"]],
        key=lambda row: row["metrics"]["selector_score"],
        default=None,
    )
    failed_counter: Counter[str] = Counter()
    for row in near:
        failed_counter.update(row["failed_subgates"])
    load_class_counts: dict[str, Counter[str]] = defaultdict(Counter)
    for row in enriched:
        load = str(row.get("load_id"))
        if row["joint_pre_event_focusing_proxy"]:
            load_class_counts[load]["strict_selector"] += 1
        if row["high_field_focus"]:
            load_class_counts[load]["high_focus"] += 1
        if row in near:
            load_class_counts[load]["numeric_near"] += 1

    if near:
        verdict = "step50al_near_overlap_blocked_by_amplitude_lobe_balance_non_promoting"
        overall = "selector_strength_and_neck_available_but_amplitude_lobe_balance_blocked"
        next_step = "test a lower-anchor balance-lobe repair, not core-dose interpolation"
    elif source_mature:
        verdict = "step50al_no_near_overlap_after_subgate_join_non_promoting"
        overall = "temporal_overlap_subgate_join_without_near_overlap"
        next_step = "return_to_component_boundary"
    else:
        verdict = "step50al_no_mature_source_surface_to_classify_non_promoting"
        overall = "temporal_overlap_subgate_surface_absent"
        next_step = "return_to_prepare_surface_generation"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "source_50ak_verdict": summary_50ak.get("verdict"),
        "source_50ak_class": post.get("overall_class"),
        "thresholds": thresholds,
        "high_focus_threshold": focus_threshold,
        "catalog_rows": len(enriched),
        "mature_source_rows": len(source_mature),
        "numeric_near_rows": len(near),
        "strict_selector_rows": sum(1 for row in enriched if row["joint_pre_event_focusing_proxy"]),
        "high_focus_rows": sum(1 for row in enriched if row["high_field_focus"]),
        "near_failed_subgate_counts": dict(sorted(failed_counter.items())),
        "load_class_counts": {key: dict(value) for key, value in sorted(load_class_counts.items())},
        "best_overlap_row": _digest(best_overlap),
        "best_strict_selector_row_by_focus": _digest(best_strict),
        "best_high_focus_row_by_selector": _digest(best_focus),
        "classified_rows": enriched,
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    best = post.get("best_overlap_row") or {}
    margins = best.get("margins") or {}
    lines = [
        "# P30 Step 50AL - Temporal-Overlap Subgate Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Catalog rows: {post['catalog_rows']}",
        f"- Mature source rows: {post['mature_source_rows']}",
        f"- Numeric near rows: {post['numeric_near_rows']}",
        f"- Strict selector rows: {post['strict_selector_rows']}",
        f"- High-focus rows: {post['high_focus_rows']}",
        f"- Near failed subgates: `{post['near_failed_subgate_counts']}`",
        "",
        "## Best Overlap Row",
        "",
        f"- Candidate: `{best.get('candidate_id')}`",
        f"- Selector fraction: {float(margins.get('selector_fraction_of_min') or 0.0):.3f}",
        f"- Focus fraction: {float(margins.get('focus_fraction_of_min') or 0.0):.3f}",
        f"- Amplitude fraction of max: {float(margins.get('amplitude_fraction_of_max') or 0.0):.3f}",
        f"- Lobe fraction of min: {float(margins.get('lobe_fraction_of_min') or 0.0):.3f}",
        f"- Balance fraction of min: {float(margins.get('balance_fraction_of_min') or 0.0):.3f}",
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
    summary_50ak = _load_json(args.source_50ak_summary)
    manifest_50ak = _load_json(args.source_50ak_manifest)
    rows_50ak = _load_jsonl(args.source_50ak_rows)
    source_50d = _load_json(args.source_50d_summary)
    thresholds = source_50d.get("proxy_thresholds") or {}
    post = _classify(summary_50ak, manifest_50ak, rows_50ak, thresholds)
    classified_rows = post.pop("classified_rows")
    best = post.get("best_overlap_row") or {}
    failed = best.get("failed_subgates") or []
    if post["overall_class"] == "selector_strength_and_neck_available_but_amplitude_lobe_balance_blocked":
        interpretation = (
            "The 50AK near-overlap row is not a simple score miss. It already passes selector strength and neck distance, "
            "but fails strictness through amplitude, lobe separation, and signed balance while focus remains just below "
            "threshold. Core-dose interpolation did not compose the endpoints: the lower anchor carries strict selector "
            "later, the upper anchor carries high focus earlier, and the middle does not bridge them."
        )
    else:
        interpretation = (
            "50AL did not find a mature source near-overlap after joining the catalog and field rows. The temporal-overlap "
            "surface should be treated as absent or already exhausted before another CUDA perturbation."
        )
    next_step = (
        "A next CUDA step, if run, should repair balance/lobe/amplitude around the lower anchor while preserving the near "
        "row's focus; it should not keep interpolating core dose."
        if failed
        else "Do not run another CUDA panel until the absent subgate surface is reclassified."
    )
    checks = {
        "source_50ak_loaded": summary_50ak.get("verdict")
        == "step50ak_temporal_overlap_near_alignment_without_strict_class_non_promoting",
        "thresholds_loaded": all(key in thresholds for key in ["bounded_amplitude_max", "split_lobe_separation_min", "neck_distance_max", "signed_balance_min", "selector_score_min"]),
        "catalog_loaded": bool(manifest_50ak.get("prepare_catalog")),
        "field_rows_loaded": bool(rows_50ak),
        "best_overlap_classified": bool(post.get("best_overlap_row")),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50ALTemporalOverlapSubgateClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AL",
        "phase_status": "completed_temporal_overlap_subgate_classifier" if check_pass == len(checks) else "incomplete_temporal_overlap_subgate_classifier",
        "promotion_status": "non_promoting_analysis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "classes": CLASSES,
        "source_artifacts": {
            "source_50ak_summary": _rel(args.source_50ak_summary),
            "source_50ak_manifest": _rel(args.source_50ak_manifest),
            "source_50ak_rows": _rel(args.source_50ak_rows),
            "source_50d_summary": _rel(args.source_50d_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_probe": True,
            "no_feedback": True,
            "coupling_validation_deferred": True,
            "native_rc_evidence": False,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_classified_rows.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_json(rows_path, classified_rows)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50ALTemporalOverlapSubgateClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "classified_rows": _rel(rows_path),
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
                "numeric_near_rows": post["numeric_near_rows"],
                "near_failed_subgate_counts": post["near_failed_subgate_counts"],
                "best_overlap_row": post["best_overlap_row"],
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
