#!/usr/bin/env python3
"""P30 Step 50BC: classify dual-shoulder selector-window bridge failure."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _repo_path, _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_50BB_SUMMARY = (
    ROOT
    / "outputs/p30/step50bb-dual-shoulder-selector-window-bridge-v1"
    / "p30_step50bb_dual_shoulder_selector_window_bridge_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step50bc-dual-shoulder-window-failure-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50bc_dual_shoulder_window_failure_classifier_summary_v1.json"


INTRO = """\
Step 50BC classifies 50BB before another CUDA design.

50BB asked whether the shifted selector windows from 50BA could be bridged by
putting two observed shoulder phases onto disjoint inner/outer north-shoulder
bands. It could not. The important observation is not just that no row passed
cross-stratum selector-floor availability. The dual-shoulder construction
changed the class of the surface:

  - several rows became catalog-empty on one or both strata;
  - some rows produced high field focus without selector-floor rows;
  - the closest row, inner470_outer475, produced weak mature selector rows on
    RTX 3060 while RTX 5060 Ti retained only a near numeric selector signal.

This means the shifted selector windows are not simply additive. Adding the
two shoulder phases broadened support and increased shoulder mass at the same
time, so the next design must isolate those factors before treating the bridge
as a failed naturalization route.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50BB dual-shoulder selector-window failure.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50bb-summary", type=Path, default=SOURCE_50BB_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50bc_dual_shoulder_window_failure_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--numeric-near-fraction", type=float, default=0.20)
    return parser.parse_args()


def _model_class(model_row: dict[str, Any], *, numeric_near_fraction: float) -> str:
    selector_rows = int(model_row.get("selector_pool_rows") or 0)
    strict_rows = int(model_row.get("strict_selector_rows") or 0)
    high_focus_rows = int(model_row.get("high_focus_rows") or 0)
    best_fraction = float(model_row.get("best_selector_fraction") or 0.0)
    branch_counts = model_row.get("branch_counts") or {}
    if strict_rows > 0:
        return "strict_selector_floor"
    if selector_rows > 0:
        return "weak_selector_floor"
    if best_fraction >= float(numeric_near_fraction):
        return "numeric_near_selector_without_floor"
    if high_focus_rows > 0:
        return "field_focus_without_selector_floor"
    if "catalog_empty" in branch_counts:
        return "catalog_empty_or_suppressed"
    return "catalog_without_selector_floor"


def _classify_loads(source: dict[str, Any], *, numeric_near_fraction: float) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    by_load = (source.get("post_result_classification") or {}).get("by_load") or {}
    for load_id, load in sorted(by_load.items()):
        model_classes: dict[str, str] = {}
        model_scores: dict[str, dict[str, Any]] = {}
        for model, model_row in sorted((load.get("by_model") or {}).items()):
            row = dict(model_row)
            model_classes[str(model)] = _model_class(row, numeric_near_fraction=numeric_near_fraction)
            model_scores[str(model)] = {
                "best_selector_fraction": row.get("best_selector_fraction"),
                "best_selector_score": row.get("best_selector_score"),
                "best_focus_score": row.get("best_focus_score"),
                "selector_pool_rows": row.get("selector_pool_rows"),
                "strict_selector_rows": row.get("strict_selector_rows"),
                "high_focus_rows": row.get("high_focus_rows"),
                "branch_counts": row.get("branch_counts"),
            }
        classes = set(model_classes.values())
        if "weak_selector_floor" in classes and "numeric_near_selector_without_floor" in classes:
            boundary_class = "weak_selector_plus_numeric_near_asymmetric_bridge"
        elif "weak_selector_floor" in classes:
            boundary_class = "runtime_stratified_weak_selector_bridge"
        elif "field_focus_without_selector_floor" in classes:
            boundary_class = "focus_without_selector_bridge"
        elif "catalog_empty_or_suppressed" in classes:
            boundary_class = "dual_shoulder_catalog_suppression"
        else:
            boundary_class = "dual_shoulder_no_selector_floor"
        rows.append(
            {
                "load_id": load_id,
                "source_load_class": load.get("load_class"),
                "boundary_class": boundary_class,
                "model_classes": model_classes,
                "model_scores": model_scores,
            }
        )
    return rows


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50BC - Dual-Shoulder Window Failure Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Boundary counts: `{post['boundary_counts']}`",
        f"- Closest bridge loads: `{post['closest_bridge_loads']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo_path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source = _load_json(args.source_50bb_summary)
    load_rows = _classify_loads(source, numeric_near_fraction=float(args.numeric_near_fraction))
    counts = Counter(str(row.get("boundary_class")) for row in load_rows)
    closest = [
        row
        for row in load_rows
        if row.get("boundary_class") == "weak_selector_plus_numeric_near_asymmetric_bridge"
    ]
    suppressed = [row for row in load_rows if row.get("boundary_class") == "dual_shoulder_catalog_suppression"]
    if closest:
        overall = "dual_shoulder_additive_bridge_fails_but_leaves_asymmetric_near_selector"
        verdict = "step50bc_dual_shoulder_additive_bridge_fails_with_asymmetric_near_selector_non_promoting"
        next_step = "step50bd_mass_normalized_broad_support_isolation_defined_not_run"
        interpretation = (
            "50BC classifies 50BB as an additive dual-shoulder bridge failure, not as a total absence of signal. "
            "The closest row has weak mature selector rows on one runtime stratum and a near numeric selector signal on the other. "
            "Because 50BB changed both support width and total shoulder mass, the next design should isolate mass from support width."
        )
    elif suppressed:
        overall = "dual_shoulder_catalog_suppression_without_selector_bridge"
        verdict = "step50bc_dual_shoulder_catalog_suppression_non_promoting"
        next_step = "step50bd_mass_normalized_broad_support_isolation_defined_not_run"
        interpretation = (
            "50BC classifies 50BB as catalog suppression. The dual-shoulder construction appears too invasive before it becomes a bridge. "
            "A mass-normalized broad-support isolation step is needed before abandoning support broadening."
        )
    else:
        overall = "dual_shoulder_no_bridge_no_suppression"
        verdict = "step50bc_dual_shoulder_no_bridge_no_suppression_non_promoting"
        next_step = "step50bd_regime_side_selector_window_pivot_defined_not_run"
        interpretation = (
            "50BC did not find a bridge or suppression signature. The next move should pivot away from dual-shoulder support composition."
        )
    post = {
        "verdict": verdict,
        "overall_class": overall,
        "source_50bb_verdict": source.get("verdict"),
        "source_50bb_class": (source.get("post_result_classification") or {}).get("overall_class"),
        "numeric_near_fraction": float(args.numeric_near_fraction),
        "load_rows": load_rows,
        "boundary_counts": dict(sorted(counts.items())),
        "closest_bridge_loads": [row["load_id"] for row in closest],
        "suppressed_loads": [row["load_id"] for row in suppressed],
        "next_step": next_step,
    }
    checks = {
        "source_50bb_loaded": source.get("verdict")
        == "step50bb_dual_shoulder_window_still_runtime_stratified_non_promoting",
        "source_50bb_completed": source.get("phase_status") == "completed_dual_shoulder_selector_window_bridge",
        "load_rows_classified": len(load_rows) > 0,
        "next_step_defined": bool(next_step),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50BCDualShoulderWindowFailureClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50BC",
        "phase_status": "completed_dual_shoulder_window_failure_classifier"
        if check_pass == len(checks)
        else "incomplete_dual_shoulder_window_failure_classifier",
        "promotion_status": "non_promoting_cpu_classifier",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {"source_50bb_summary": _rel(args.source_50bb_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": (
            "Run 50BD only as a bounded isolation step: keep probe/coupling/split feedback disabled, and separate support-width "
            "broadening from extra shoulder mass before more selector-window composition."
        ),
        "claim_boundary": {
            "cpu_classifier_only": True,
            "native_rc_evidence": False,
            "coupling_validation_deferred": True,
            "focus_margin_deferred": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo_path(args.summary_config),
        {
            "schema_name": "P30Step50BCDualShoulderWindowFailureClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "verdict": verdict,
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": verdict,
                "overall_class": overall,
                "boundary_counts": post["boundary_counts"],
                "closest_bridge_loads": post["closest_bridge_loads"],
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
