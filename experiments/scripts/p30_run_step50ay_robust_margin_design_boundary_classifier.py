#!/usr/bin/env python3
"""P30 Step 50AY: robust-margin design-boundary classifier."""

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


SOURCE_50AX_SUMMARY = (
    ROOT
    / "outputs/p30/step50ax-robust-margin-precondition-design-v1"
    / "p30_step50ax_robust_margin_precondition_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step50ay-robust-margin-design-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ay_robust_margin_design_boundary_classifier_summary_v1.json"


INTRO = """\
Step 50AY classifies the Step 50AX result before any further CUDA.

50AX was the first robust-margin design attempt after the HW-sensitive
lower-anchor boundary. It did the right methodological thing: it stopped trying
to promote the device-pinned exact row and asked whether a bounded no-probe
focus-cap scaffold could move selector/focus composition away from the
runtime-sensitive cliff.

The answer was still non-promoting, but informative. The reference row
reproduced the previous split: numeric-near selector/focus overlap on RTX 5060
Ti and catalog-only behavior on RTX 3060. The focus-cap rows did not create a
cross-stratum alignment candidate. Instead, they mostly converted the 5060 Ti
branch into high-focus-only behavior while the 3060 branch stayed catalog-only
or empty.

50AY therefore names the design boundary. The missing object is not more
focus-cap amplitude. It is a cross-stratum selector floor: a no-probe support
geometry that can produce the non-resolved-neck selector pool on the weaker
runtime stratum before field-focus margin is layered back in.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AX robust-margin design boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ax-summary", type=Path, default=SOURCE_50AX_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50ay_robust_margin_design_boundary_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _model_rows(load: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(model): dict(row) for model, row in (load.get("by_model") or {}).items()}


def _has_component(model_row: dict[str, Any], key: str) -> bool:
    return int(model_row.get(key) or 0) > 0


def _classify_load(load_id: str, load: dict[str, Any]) -> dict[str, Any]:
    by_model = _model_rows(load)
    model_classes = {
        model: dict(row.get("branch_counts") or {})
        for model, row in by_model.items()
    }
    selector_models = sorted(model for model, row in by_model.items() if _has_component(row, "selector_pool_rows"))
    strict_models = sorted(model for model, row in by_model.items() if _has_component(row, "strict_selector_rows"))
    high_focus_models = sorted(model for model, row in by_model.items() if _has_component(row, "high_focus_rows"))
    numeric_near_models = sorted(model for model, row in by_model.items() if _has_component(row, "numeric_near_rows"))
    aligned_models = sorted(model for model, row in by_model.items() if _has_component(row, "aligned_rows"))
    if aligned_models and len(aligned_models) == len(by_model):
        boundary_class = "cross_stratum_aligned"
    elif numeric_near_models and len(numeric_near_models) < len(by_model):
        boundary_class = "numeric_near_runtime_stratified"
    elif high_focus_models and len(high_focus_models) < len(by_model):
        boundary_class = "focus_lift_runtime_stratified"
    elif selector_models and len(selector_models) < len(by_model):
        boundary_class = "selector_floor_runtime_stratified"
    elif not selector_models and high_focus_models:
        boundary_class = "focus_without_selector_floor"
    elif not selector_models:
        boundary_class = "selector_floor_absent"
    else:
        boundary_class = "cross_stratum_components_unresolved"
    return {
        "load_id": load_id,
        "source_load_class": load.get("load_class"),
        "boundary_class": boundary_class,
        "model_branch_counts": model_classes,
        "selector_models": selector_models,
        "strict_selector_models": strict_models,
        "high_focus_models": high_focus_models,
        "numeric_near_models": numeric_near_models,
        "aligned_models": aligned_models,
        "best_selector_score": load.get("best_selector_score"),
        "best_focus_score": load.get("best_focus_score"),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AY - Robust-Margin Design-Boundary Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Load boundary counts: `{post['load_boundary_counts']}`",
        f"- Next step: `{post['next_step']}`",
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
    source = _load_json(args.source_50ax_summary)
    post_50ax = source.get("post_result_classification") or {}
    load_rows = [
        _classify_load(load_id, load)
        for load_id, load in sorted((post_50ax.get("by_load") or {}).items())
    ]
    counts = Counter(str(row.get("boundary_class")) for row in load_rows)
    focus_stratified = int(counts.get("focus_lift_runtime_stratified") or 0)
    numeric_stratified = int(counts.get("numeric_near_runtime_stratified") or 0)
    selector_absent = int(counts.get("selector_floor_absent") or 0)
    selector_stratified = int(counts.get("selector_floor_runtime_stratified") or 0)
    if focus_stratified or numeric_stratified or selector_stratified:
        overall = "focus_cap_amplifies_runtime_stratum_without_selector_floor"
        verdict = "step50ay_focus_cap_amplifies_runtime_stratum_without_selector_floor_non_promoting"
        next_step = "step50az_cross_stratum_selector_floor_design_defined_not_run"
        interpretation = (
            "50AY classifies 50AX as a design-boundary result. The focus-cap axis did not create robust selector/focus composition; "
            "it amplified the runtime split. The 5060 Ti branch could express numeric-near or high-focus-only classes, while the 3060 "
            "branch mostly lacked the selector floor. The next CUDA object should therefore target cross-stratum selector availability "
            "before trying to lift field focus again."
        )
    elif selector_absent == len(load_rows):
        overall = "focus_cap_removes_selector_floor"
        verdict = "step50ay_focus_cap_removes_selector_floor_non_promoting"
        next_step = "step50az_cross_stratum_selector_floor_design_defined_not_run"
        interpretation = (
            "50AY classifies 50AX as selector-floor loss. The focus-cap geometry did not preserve the basic selector pool, so further "
            "focus-cap amplitude tuning would be uninformative."
        )
    else:
        overall = "robust_margin_boundary_unresolved"
        verdict = "step50ay_robust_margin_boundary_unresolved_non_promoting"
        next_step = "step50az_define_minimal_selector_floor_or_reinspect_classifier"
        interpretation = (
            "50AY did not find a single dominant design-boundary class. Further CUDA should still be deferred until the missing "
            "component is narrowed."
        )

    post = {
        "verdict": verdict,
        "overall_class": overall,
        "source_50ax_verdict": source.get("verdict"),
        "source_50ax_class": post_50ax.get("overall_class"),
        "load_rows": load_rows,
        "load_boundary_counts": dict(sorted(counts.items())),
        "next_step": next_step,
    }
    checks = {
        "source_50ax_loaded": source.get("verdict") == "step50ax_panel_still_runtime_stratified_non_promoting",
        "source_50ax_completed": source.get("phase_status") == "completed_robust_margin_precondition_design",
        "load_rows_classified": len(load_rows) > 0,
        "next_step_defined": bool(next_step),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50AYRobustMarginDesignBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50AY",
        "phase_status": "completed_robust_margin_design_boundary_classifier"
        if check_pass == len(checks)
        else "incomplete_robust_margin_design_boundary_classifier",
        "promotion_status": "non_promoting_cpu_classifier",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {"source_50ax_summary": _rel(args.source_50ax_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": (
            "Run 50AZ as a capped CUDA design panel only after accepting the new target: restore cross-stratum selector-floor "
            "availability first; do not add focus cap, coupling, split feedback, or local C/polarity probes."
        ),
        "claim_boundary": {
            "cpu_classifier_only": True,
            "coupling_validation_deferred": True,
            "no_explicit_probe_support": True,
            "native_rc_evidence": False,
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
            "schema_name": "P30Step50AYRobustMarginDesignBoundaryClassifierConfig",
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
                "load_boundary_counts": post["load_boundary_counts"],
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
