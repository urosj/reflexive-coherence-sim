#!/usr/bin/env python3
"""P30 Step 50Z: define the next endogenous timing/scaffold test."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50z-endogenous-timing-scaffold-design-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50z_endogenous_timing_scaffold_design_classifier_summary_v1.json"

SOURCE_50Y_SUMMARY = (
    ROOT
    / "outputs/p30/step50y-native-precondition-boundary-arc-classifier-v1"
    / "p30_step50y_native_precondition_boundary_arc_classifier_summary.json"
)
SOURCE_50V_SUMMARY = (
    ROOT
    / "outputs/p30/step50v-field-focus-restoration-outcome-classifier-v1"
    / "p30_step50v_field_focus_restoration_outcome_classifier_summary.json"
)
SOURCE_50X_SUMMARY = (
    ROOT
    / "outputs/p30/step50x-phase-bridge-outcome-classifier-v1"
    / "p30_step50x_phase_bridge_outcome_classifier_summary.json"
)


INTRO = """\
Step 50Z is the design classifier after the 50Y naturalization boundary.

50Y closed the scalar interpolation branch. The no-probe regime can produce
strict selector rows and field-focus rows, but it does not compose them in one
strict selector-field aligned row. 50W/50X showed that simply interpolating
dose/cap/y between the late strict selector row and the mature field-rich row
preserves field focus while collapsing selector score.

The next object is therefore not another scalar sweep. It is an endogenous
timing/scaffold question: can authored initial geometry make the field-rich
phase last into, or overlap with, the selector-competent phase without using a
local C/polarity probe, split feedback, or post-split C delta?

50Z defines the smallest concrete test of that idea: a low-dose selector core
plus a weak shoulder/reservoir shell. The core preserves the low-amplitude
strict-selector tendency seen in 50U. The shoulder is ordinary initial geometry,
not probe telemetry; its job is to test whether neighboring support can slow
field drain or hold the neck local long enough for selector competence.
"""


CLASSES = [
    {
        "class_id": "step50z_endogenous_timing_scaffold_design_classifier",
        "definition": "Defines the next no-probe endogenous timing/scaffold prepare test after Step 50Y.",
        "introduced_by": "P30 Step 50Z",
        "promotion_allowed": False,
    },
    {
        "class_id": "core_shoulder_scaffold_prepare_panel_defined",
        "definition": "The next CUDA object is a no-probe low-dose selector core plus weak shoulder/reservoir initial geometry panel.",
        "introduced_by": "P30 Step 50Z",
        "promotion_allowed": False,
    },
    {
        "class_id": "scalar_interpolation_branch_closed",
        "definition": "Step 50W/50X reject continuing simple dose/cap/y interpolation as the main discovery path.",
        "introduced_by": "P30 Step 50Z",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the P30 Step 50Z endogenous timing/scaffold design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50y-summary", type=Path, default=SOURCE_50Y_SUMMARY)
    parser.add_argument("--source-50v-summary", type=Path, default=SOURCE_50V_SUMMARY)
    parser.add_argument("--source-50x-summary", type=Path, default=SOURCE_50X_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50z_endogenous_timing_scaffold_design_classifier")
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


def _design_contract(source_50y: dict[str, Any], source_50v: dict[str, Any], source_50x: dict[str, Any]) -> dict[str, Any]:
    post_y = _post(source_50y)
    post_v = _post(source_50v)
    post_x = _post(source_50x)
    return {
        "design_id": "p30_step50z_endogenous_timing_scaffold_design",
        "source_boundary": post_y.get("overall_class"),
        "naturalization_class": post_y.get("naturalization_class"),
        "closed_branch": post_x.get("overall_class"),
        "observed_strict_selector_anchor": post_v.get("best_joint_selector_row"),
        "observed_field_rich_near_selector_anchor": post_v.get("best_near_score_source_high_row"),
        "method_rule": "do_not_continue_scalar_interpolation; test endogenous scaffold composition",
        "forbidden_as_evidence": [
            "local_c_polarity_probe_v1",
            "split_feedback",
            "post_split_explicit_C_delta",
            "counting control high-focus rows as source alignment",
            "field focus alone as naturalization success",
        ],
        "allowed_surface": [
            "authored no-probe initial C geometry",
            "low-dose selector core",
            "weak shoulder or reservoir shell adjacent to the core",
            "ordinary v22 PDE evolution",
            "pre-event field and selector diagnostics",
        ],
        "next_step": {
            "step_id": "50AA",
            "runner": "experiments/scripts/p30_run_step50aa_core_shoulder_scaffold_prepare_panel.py",
            "first_gate": "strict_pre_event_selector_field_alignment",
            "panel_shape": "core_plus_weak_shoulder_no_probe_prepare_panel",
            "seed_policy": "start_with_seed_2741_where_both sides_of_50U_tradeoff_were_observed",
        },
        "candidate_axes": [
            {
                "axis_id": "core_dose",
                "values": [0.45, 0.50],
                "reason": "50U strict selector rows appeared at low dose and late phase.",
            },
            {
                "axis_id": "shoulder_shell",
                "values": ["northcap5075_minus_core", "northcap510_minus_core"],
                "reason": "weak nearby support should test field retention without flooding the core.",
            },
            {
                "axis_id": "shoulder_dose",
                "values": [0.06, 0.10, 0.14],
                "reason": "shoulder must be weaker than the core to avoid repeating amplitude-high field-rich rows.",
            },
        ],
        "success_ladder": [
            "field_focus_with_selector_pool",
            "field_focus_with_near_score_source_selector",
            "strict_selector_with_field_focus",
            "source_specific_strict_selector_field_alignment",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50Z - Endogenous Timing / Scaffold Design Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Closed branch: `{post['closed_branch']}`",
        f"- Next step: `{post['next_step']['step_id']}`",
        f"- First gate: `{post['next_step']['first_gate']}`",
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
    source_50y = _load_json(args.source_50y_summary)
    source_50v = _load_json(args.source_50v_summary)
    source_50x = _load_json(args.source_50x_summary)
    contract = _design_contract(source_50y, source_50v, source_50x)
    checks = {
        "source_50y_loaded": source_50y.get("verdict")
        == "step50y_native_components_available_without_native_composition_non_promoting",
        "source_50v_loaded": source_50v.get("verdict")
        == "step50v_dose_phase_tradeoff_decouples_selector_and_field_focus_non_promoting",
        "source_50x_loaded": source_50x.get("verdict")
        == "step50x_intermediate_bridge_collapses_selector_score_without_losing_field_focus_non_promoting",
        "strict_anchor_available": bool(contract["observed_strict_selector_anchor"]),
        "field_rich_near_selector_anchor_available": bool(contract["observed_field_rich_near_selector_anchor"]),
        "next_step_defined": contract["next_step"]["step_id"] == "50AA",
    }
    check_pass = sum(1 for value in checks.values() if value)
    post = {
        "verdict": "step50z_core_shoulder_scaffold_prepare_panel_defined_non_promoting",
        "overall_class": "core_shoulder_scaffold_prepare_panel_defined",
        "closed_branch": "scalar_interpolation_branch_closed",
        "design_contract": contract,
        "next_step": contract["next_step"],
    }
    interpretation = (
        "50Z turns the 50Y naturalization boundary into a concrete no-probe test. Since scalar interpolation preserved "
        "field focus while collapsing selector score, the next design should stop treating dose as a single knob. "
        "The core/shoulder scaffold separates functions spatially: the low-dose core carries the late strict-selector "
        "tendency, while a weak adjacent shoulder tests whether ordinary initial geometry can retain field focus or "
        "neck locality without becoming an explicit probe."
    )
    next_step = (
        "Run Step 50AA as a no-probe prepare panel over core-plus-shoulder initial geometries. First gate remains "
        "strict pre-event selector-field alignment; do not run coupling validation unless that gate is reached."
    )
    summary = {
        "schema_name": "P30Step50ZEndogenousTimingScaffoldDesignClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50Z",
        "phase_status": "completed_endogenous_timing_scaffold_design_classifier"
        if check_pass == len(checks)
        else "incomplete_endogenous_timing_scaffold_design_classifier",
        "promotion_status": "non_promoting_design_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50y_summary": _rel(args.source_50y_summary),
            "source_50v_summary": _rel(args.source_50v_summary),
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
            "no_probe_support_added": True,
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
    _write_json(ladder_path, {"schema_name": "P30Step50ZClasses", "classes": CLASSES})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": post["verdict"],
                "overall_class": post["overall_class"],
                "closed_branch": post["closed_branch"],
                "next_step": post["next_step"]["step_id"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
