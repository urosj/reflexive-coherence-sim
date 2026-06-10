#!/usr/bin/env python3
"""P30 Step 57I: close the bounded integration arc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCES = {
    "57A": ROOT
    / "outputs/p30/step57a-post90-recovery-evidence-integration-plan-v1"
    / "p30_step57a_post90_recovery_evidence_integration_plan_summary.json",
    "57B": ROOT
    / "outputs/p30/step57b-targeted-historical-backcast-v1"
    / "p30_step57b_targeted_historical_backcast_summary.json",
    "57C": ROOT
    / "outputs/p30/step57c-historical-candidate-integration-classifier-v1"
    / "p30_step57c_historical_candidate_integration_classifier_summary.json",
    "57D": ROOT
    / "outputs/p30/step57d-recovery-axis-decomposition-v1"
    / "p30_step57d_recovery_axis_decomposition_summary.json",
    "57E": ROOT
    / "outputs/p30/step57e-pre-step90-recovery-handle-backcast-v1"
    / "p30_step57e_pre_step90_recovery_handle_backcast_summary.json",
    "57F": ROOT
    / "outputs/p30/step57f-local-handle-general-precursor-reconciliation-v1"
    / "p30_step57f_local_handle_general_precursor_reconciliation_summary.json",
    "57G": ROOT
    / "outputs/p30/step57g-bounded-composite-handle-audit-v1"
    / "p30_step57g_bounded_composite_handle_audit_summary.json",
    "57H": ROOT
    / "outputs/p30/step57h-composite-robustness-guard-v1"
    / "p30_step57h_composite_robustness_guard_summary.json",
}
OUT_ROOT = ROOT / "outputs/p30/step57i-bounded-integration-arc-closure-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57i_bounded_integration_arc_closure_summary_v1.json"


INTRO = """\
Step 57I closes the bounded integration arc.

The arc tested the revised method after Step 56:

  do not keep moving forward into new probes,
  and do not endlessly re-check history.

Instead, when a classifier reaches reuse grade, apply a bounded integration
gate: choose a fixed historical slice, backcast the classifier, integrate what
the old evidence adds, and then guard any newly exposed handle against local
proxy fixation.

Step 57 found real historical structure, but it also blocked the tempting
shortcut. Step 52 already contained post90 recovery positives, but the pre90
material-growth handle was local and non-specific. A perfect at90 composite
existed on the 55M surface, but it failed the robustness guard. That is the
method working: recover old evidence without turning the recovered proxy into
the next optimization target.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close P30 Step 57 bounded integration arc.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57i_bounded_integration_arc_closure")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _class(summary: dict[str, Any]) -> str:
    return str((summary.get("post_result_classification") or {}).get("overall_class"))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sources = {step: _load_json(path) for step, path in SOURCES.items()}
    classes = {step: _class(summary) for step, summary in sources.items()}
    p57b = sources["57B"].get("post_result_classification") or {}
    p57h = sources["57H"].get("post_result_classification") or {}
    expected_classes = {
        "57A": "bounded_historical_backcast_slice_available",
        "57B": "historical_slice_contains_post90_material_recovery_candidates",
        "57C": "step52_history_reclassified_as_recovery_axis_with_selector_shift_loss",
        "57D": "material_floor_plus_post90_turning_separates_recovery_axis_not_area",
        "57E": "small_slice_pre90_material_growth_handle_for_historical_recovery_axis",
        "57F": "pre90_material_growth_is_local_handle_but_general_non_specific",
        "57G": "at90_approach_material_turning_composite_selects_post90_recovery_existing_surface",
        "57H": "composite_handle_is_positive_envelope_boundary_not_robust",
    }
    checks = {
        f"{step}_expected_class": classes.get(step) == expected
        for step, expected in expected_classes.items()
    }
    checks["analysis_only"] = True
    overall_class = "bounded_integration_recovers_historical_axis_and_blocks_proxy_design"
    verdict = "step57i_bounded_integration_recovers_historical_axis_and_blocks_proxy_design_non_promoting"
    result = {
        "schema_name": "P30Step57IBoundedIntegrationArcClosureSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_arc_closure",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step_classes": classes,
            "arc_findings": [
                "A fixed historical slice was available: 3 rows.",
                "Two Step 52E rows were post90 material-recovery positives under the reuse-grade classifier.",
                "Step 52 history is now reclassified as a recovery-axis object plus selector-shift loss, not only CA1/CA2 failure.",
                "The recovery axis is material floor plus post90 turning, not source area or raw J_outward at step90.",
                "Pre90 material growth is a local Step 52 handle but leaks on the broader 55M surface.",
                "A bounded material-plus-turning composite can select the existing 55M positives only in the at90 approach window.",
                "The perfect composite fails robustness: leave-one-positive-out pass count is 1/3 and 2 positives sit on zero margin.",
            ],
            "historical_positive_count": len(p57b.get("selected_rows") or []),
            "composite_loo_pass_count": p57h.get("leave_one_positive_out_pass_count"),
            "composite_loo_total": len(p57h.get("leave_one_positive_out_rows") or []),
            "retained_objects": {
                "reusable_classifier": "post90_material_recovery",
                "historical_axis": "step52_recovery_axis",
                "permissive_context": "pre90_material_growth",
                "blocked_proxy": "at90_positive_envelope_material_turning_composite",
                "missing_generator": "robust_context_coupling_that_turns_material_growth_into_post90_recovery",
            },
            "method_lesson": (
                "Bounded integration made the knowledge less brittle without becoming circular. It recovered an "
                "older positive axis from Step 52, then reconciled it against broader evidence and rejected the "
                "overfit composite. This is the intended correction to both forward-only experimentation and "
                "unbounded reclassification: integrate only reuse-grade classifiers, then guard exposed handles "
                "against proxy fixation."
            ),
            "next_step": {
                "step_id": "58A",
                "title": "Robust Context-Coupling Question",
                "mode": "analysis_first",
                "purpose": (
                    "Start from the retained missing generator, not from the brittle 57G composite: what context "
                    "couples pre90 material growth to post90 turning without requiring a positive-envelope threshold?"
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {step: _rel(path) for step, path in SOURCES.items()},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57I - Bounded Integration Arc Closure",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Historical positives: {len(p57b.get('selected_rows') or [])}",
                f"- Composite LOO pass count: {p57h.get('leave_one_positive_out_pass_count')}/{len(p57h.get('leave_one_positive_out_rows') or [])}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "historical_positive_count": len(p57b.get("selected_rows") or []),
                "composite_loo_pass_count": p57h.get("leave_one_positive_out_pass_count"),
                "composite_loo_total": len(p57h.get("leave_one_positive_out_rows") or []),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58A",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
