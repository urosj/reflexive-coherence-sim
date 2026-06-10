#!/usr/bin/env python3
"""P30 Step 50Y: classify the Step 50Q-50X native-precondition boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50y-native-precondition-boundary-arc-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50y_native_precondition_boundary_arc_classifier_summary_v1.json"

SOURCE_50Q_SUMMARY = (
    ROOT
    / "outputs/p30/step50q-amplitude-lobe-repair-prepare-panel-v1"
    / "p30_step50q_amplitude_lobe_repair_prepare_panel_summary.json"
)
SOURCE_50R_SUMMARY = (
    ROOT
    / "outputs/p30/step50r-amplitude-lobe-repair-outcome-classifier-v1"
    / "p30_step50r_amplitude_lobe_repair_outcome_classifier_summary.json"
)
SOURCE_50S_SUMMARY = (
    ROOT
    / "outputs/p30/step50s-load-dose-attenuation-prepare-panel-v1"
    / "p30_step50s_load_dose_attenuation_prepare_panel_summary.json"
)
SOURCE_50T_SUMMARY = (
    ROOT
    / "outputs/p30/step50t-load-dose-attenuation-outcome-classifier-v1"
    / "p30_step50t_load_dose_attenuation_outcome_classifier_summary.json"
)
SOURCE_50U_SUMMARY = (
    ROOT
    / "outputs/p30/step50u-dose050-field-focus-restoration-prepare-panel-v1"
    / "p30_step50u_field_focus_restoration_prepare_panel_summary.json"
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
SOURCE_50X_SUMMARY = (
    ROOT
    / "outputs/p30/step50x-phase-bridge-outcome-classifier-v1"
    / "p30_step50x_phase_bridge_outcome_classifier_summary.json"
)


INTRO = """\
Step 50Y closes the local Step 50Q-50X naturalization sub-arc as an
analysis-only classifier.

The point of this arc was not to find a promoted geometry. It was to ask when a
probe-exposed capacity begins to become native to the v22 PDE regime. The
50Q-50X sequence removed explicit local C/polarity probe support and tried to
compose the precondition naturally: field focus, selector score, bounded
amplitude, lobe separation, neck proximity, and source timing.

The important result is component availability without native composition. The
system can produce strict selector rows without a probe. It can produce
high-field-focus rows without a probe. It can even produce a source high-focus
near-score row. But it did not produce the full strict selector-field aligned
row, and Step 50W/50X showed that the missing composition is not repaired by
smooth interpolation between the two nearby states.
"""


CLASSES = [
    {
        "class_id": "step50y_native_precondition_boundary_arc_classifier",
        "definition": "Classifies the Step 50Q-50X no-probe naturalization sub-arc.",
        "introduced_by": "P30 Step 50Y",
        "promotion_allowed": False,
    },
    {
        "class_id": "native_components_available_without_native_composition",
        "definition": "No-probe rows express required components, but no single row composes them into the target precondition.",
        "introduced_by": "P30 Step 50Y",
        "promotion_allowed": False,
    },
    {
        "class_id": "nonmonotone_phase_sensitive_selector_pocket",
        "definition": "The near-selector high-focus pocket is discontinuous or phase-sensitive rather than smoothly interpolable.",
        "introduced_by": "P30 Step 50Y",
        "promotion_allowed": False,
    },
    {
        "class_id": "partial_naturalization_component_level_only",
        "definition": "The original probe function has not naturalized, but individual precondition components are available natively.",
        "introduced_by": "P30 Step 50Y",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50Y native-precondition boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50q-summary", type=Path, default=SOURCE_50Q_SUMMARY)
    parser.add_argument("--source-50r-summary", type=Path, default=SOURCE_50R_SUMMARY)
    parser.add_argument("--source-50s-summary", type=Path, default=SOURCE_50S_SUMMARY)
    parser.add_argument("--source-50t-summary", type=Path, default=SOURCE_50T_SUMMARY)
    parser.add_argument("--source-50u-summary", type=Path, default=SOURCE_50U_SUMMARY)
    parser.add_argument("--source-50v-summary", type=Path, default=SOURCE_50V_SUMMARY)
    parser.add_argument("--source-50w-summary", type=Path, default=SOURCE_50W_SUMMARY)
    parser.add_argument("--source-50x-summary", type=Path, default=SOURCE_50X_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50y_native_precondition_boundary_arc_classifier")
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


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _classify(summaries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    q = _post(summaries["50Q"])
    t = _post(summaries["50T"])
    u = _post(summaries["50U"])
    v = _post(summaries["50V"])
    w = _post(summaries["50W"])
    x = _post(summaries["50X"])

    strict_selector_available = int(t.get("strict_joint_selector_rows_50s") or 0) > 0 or int(
        u.get("joint_selector_rows") or 0
    ) > 0
    high_focus_available = int(q.get("high_field_focus_rows") or 0) > 0 or int(u.get("high_field_focus_rows") or 0) > 0
    source_high_focus_available = int(u.get("source_high_field_focus_rows") or 0) > 0
    near_score_source_high_available = int(v.get("near_score_source_high_rows") or 0) > 0
    aligned_available = int(q.get("aligned_candidate_rows") or 0) > 0 or int(u.get("aligned_candidate_rows") or 0) > 0
    smooth_bridge_available = int(w.get("joint_selector_rows") or 0) > 0 and int(w.get("aligned_candidate_rows") or 0) > 0

    if strict_selector_available and high_focus_available and not aligned_available and not smooth_bridge_available:
        verdict = "step50y_native_components_available_without_native_composition_non_promoting"
        overall = "native_components_available_without_native_composition"
        naturalization_class = "partial_naturalization_component_level_only"
        next_axis = "naturalization_requires_endogenous_timing_or_scaffold_not_parameter_interpolation"
    elif aligned_available:
        verdict = "step50y_native_precondition_candidate_present_non_promoting"
        overall = "native_precondition_candidate_present"
        naturalization_class = "candidate_native_precondition_requires_specificity_audit"
        next_axis = "source_control_specificity_before_feedback"
    else:
        verdict = "step50y_native_precondition_not_available_non_promoting"
        overall = "native_precondition_not_available"
        naturalization_class = "probe_dependent_or_unresolved"
        next_axis = "return_to_probe_decomposition"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "naturalization_class": naturalization_class,
        "next_axis": next_axis,
        "strict_selector_available": strict_selector_available,
        "high_focus_available": high_focus_available,
        "source_high_focus_available": source_high_focus_available,
        "near_score_source_high_available": near_score_source_high_available,
        "aligned_candidate_available": aligned_available,
        "smooth_bridge_available": smooth_bridge_available,
        "step_observation_ladder": [
            {
                "step_id": "50Q",
                "class": q.get("overall_class"),
                "observation": "field focus persisted, but no strict joint selector appeared",
            },
            {
                "step_id": "50R",
                "class": _post(summaries["50R"]).get("overall_class"),
                "observation": "repair components were available but decoupled",
            },
            {
                "step_id": "50S/50T",
                "class": t.get("overall_class"),
                "observation": "dose attenuation recovered one strict joint selector but separated it from field focus",
            },
            {
                "step_id": "50U/50V",
                "class": v.get("overall_class"),
                "observation": "strict selector and high-focus rows coexisted as a dose/phase tradeoff",
            },
            {
                "step_id": "50W/50X",
                "class": x.get("overall_class"),
                "observation": "intermediate bridge preserved field focus but collapsed selector score",
            },
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50Y - Native Precondition Boundary Arc Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Naturalization class: `{post['naturalization_class']}`",
        f"- Strict selector available: {post['strict_selector_available']}",
        f"- High focus available: {post['high_focus_available']}",
        f"- Source high focus available: {post['source_high_focus_available']}",
        f"- Near-score source high focus available: {post['near_score_source_high_available']}",
        f"- Aligned candidate available: {post['aligned_candidate_available']}",
        f"- Smooth bridge available: {post['smooth_bridge_available']}",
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
    summaries = {
        "50Q": _load_json(args.source_50q_summary),
        "50R": _load_json(args.source_50r_summary),
        "50S": _load_json(args.source_50s_summary),
        "50T": _load_json(args.source_50t_summary),
        "50U": _load_json(args.source_50u_summary),
        "50V": _load_json(args.source_50v_summary),
        "50W": _load_json(args.source_50w_summary),
        "50X": _load_json(args.source_50x_summary),
    }
    post = _classify(summaries)
    checks = {
        "source_50q_loaded": summaries["50Q"].get("verdict") == "step50q_field_focus_without_selector_lift_non_promoting",
        "source_50r_loaded": summaries["50R"].get("verdict")
        == "step50r_repair_components_available_but_decoupled_non_promoting",
        "source_50t_loaded": summaries["50T"].get("verdict")
        == "step50t_dose_attenuation_recovers_strict_joint_selector_but_separates_field_focus_non_promoting",
        "source_50v_loaded": summaries["50V"].get("verdict")
        == "step50v_dose_phase_tradeoff_decouples_selector_and_field_focus_non_promoting",
        "source_50x_loaded": summaries["50X"].get("verdict")
        == "step50x_intermediate_bridge_collapses_selector_score_without_losing_field_focus_non_promoting",
        "classification_emitted": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if value)
    interpretation = (
        "The 50Q-50X arc is positive evidence for component-level naturalization and negative evidence for native "
        "composition. Removing explicit probe support did not make the target precondition vanish completely: strict "
        "selector rows, field-focus rows, source high-focus rows, and one near-score source high-focus row all appeared "
        "inside no-probe prepare runs. But they did not compose into a strict selector-field aligned row. The attempted "
        "smooth bridge from dose050 to dose055 failed by collapsing selector score while retaining field focus, so the "
        "missing object is not another scalar interpolation. It is an endogenous timing/scaffold problem: the regime "
        "would need to hold a field-rich row neck-proximal and amplitude-bounded long enough for strict selector "
        "competence to occur."
    )
    next_step = (
        "The next P30I step should avoid broad parameter search. A useful continuation is to design or classify an "
        "endogenous timing/scaffold mechanism: what native structure could slow field drain, keep the neck local, or "
        "make the field-rich row ask the selector question of itself without an explicit probe?"
    )
    summary = {
        "schema_name": "P30Step50YNativePreconditionBoundaryArcClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50Y",
        "phase_status": "completed_native_precondition_boundary_arc_classifier"
        if check_pass == len(checks)
        else "incomplete_native_precondition_boundary_arc_classifier",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50q_summary": _rel(args.source_50q_summary),
            "source_50r_summary": _rel(args.source_50r_summary),
            "source_50s_summary": _rel(args.source_50s_summary),
            "source_50t_summary": _rel(args.source_50t_summary),
            "source_50u_summary": _rel(args.source_50u_summary),
            "source_50v_summary": _rel(args.source_50v_summary),
            "source_50w_summary": _rel(args.source_50w_summary),
            "source_50x_summary": _rel(args.source_50x_summary),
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
            "native_component_evidence": True,
            "native_composition_evidence": False,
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
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, {"schema_name": "P30Step50YClasses", "classes": CLASSES})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "naturalization_class": post["naturalization_class"],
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
