#!/usr/bin/env python3
"""P30 Step 50H: design the next natural focus-retention/regeneration pilot."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50h-focus-retention-regeneration-pilot-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50h_focus_retention_regeneration_pilot_design_summary_v1.json"

SOURCE_50G_SUMMARY = (
    ROOT
    / "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1"
    / "p30_step50g_selector_field_alignment_axis_classifier_summary.json"
)


INTRO = """\
Step 50H turns the 50G classification into the next admissible experiment.

50G showed a selector-field phase split:

  field concentration exists, mostly in selector-weak rows;
  selector competence exists, mostly later and field-weakened;
  no row in the existing panel aligns both.

Therefore the next naturalization experiment should not amplify feedback and
should not add a local C/polarity probe. It should cultivate the missing
alignment before coupling: retain or regenerate split-neighborhood field
concentration into the mature selector window.
"""


CLASSES = [
    {
        "class_id": "step50h_focus_retention_regeneration_pilot_design",
        "definition": "Defines the next no-probe pilot after the selector-field phase split classification.",
        "introduced_by": "P30 Step 50H",
        "promotion_allowed": False,
    },
    {
        "class_id": "focus_retention_or_regeneration_pilot_defined",
        "definition": "The next experiment is defined around retaining or regenerating field focus into the selector-competent window.",
        "introduced_by": "P30 Step 50H",
        "promotion_allowed": False,
    },
    {
        "class_id": "coupling_validation_deferred_until_alignment",
        "definition": "No fixed-coupling consequence test should be counted until selector-field alignment appears before coupling.",
        "introduced_by": "P30 Step 50H",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 50H focus-retention/regeneration pilot.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50h_focus_retention_regeneration_pilot_design")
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


def _design_contract(source_50g: dict[str, Any]) -> dict[str, Any]:
    post_50g = source_50g.get("post_result_classification") or {}
    return {
        "design_id": "p30_step50h_focus_retention_regeneration_pilot_design",
        "source_class": post_50g.get("overall_class"),
        "target_missing_alignment": "selector_competence_and_split_neighborhood_field_focus",
        "method_rule": "classification_before_coupling_validation",
        "forbidden_as_naturalization_evidence": [
            "local_c_polarity_probe_v1",
            "post_split_explicit_C_delta",
            "feedback_strength_scaling_as_primary_search",
            "probe-only support lobes",
            "counting broad fixed-coupling C delta as local focusing",
        ],
        "allowed_surfaces": [
            "authored initial geometry/load variants",
            "ordinary PDE evolution",
            "prepare-window selection",
            "field-dump diagnostics",
            "fixed existing split feedback only after pre-event alignment appears",
        ],
        "pilot_axes": [
            {
                "axis_id": "focus_retention",
                "question": "Can the high field-focus phase be held until the mature selector window?",
                "observed_basis": "50G top field-focus rows are mostly selector-weak and pre-mature; 50G selector rows are later and weaker.",
                "natural_changes_to_try": [
                    "slower envelope or longer carrier-body support",
                    "wider body support around the source family",
                    "reduced depletion near the split neighborhood",
                    "late-window prepare selection before any feedback validation",
                ],
            },
            {
                "axis_id": "focus_regeneration",
                "question": "Can the regime regenerate a second split-neighborhood concentration event in the mature selector window?",
                "observed_basis": "field concentration appears naturally but at the wrong phase.",
                "natural_changes_to_try": [
                    "geometry that creates a delayed neck/saddle concentration",
                    "two-stage support body with a later narrowing phase",
                    "source-family variants that preserve the y3185 selector but increase late local gradients",
                ],
            },
            {
                "axis_id": "selector_phase_shift",
                "question": "Can selector competence appear earlier, while field concentration is still present?",
                "observed_basis": "high field-focus rows have low selector score or non-joint selector status.",
                "natural_changes_to_try": [
                    "move y3185 selector geometry toward the high-focus y3175/y3180 families",
                    "adjust north-cap support without changing to explicit probe support",
                    "select earlier windows only if they satisfy the same 50D/50G joint criteria",
                ],
            },
        ],
        "gates": [
            {
                "gate_id": "G1_prepare_alignment",
                "requirement": "At least one no-probe prepare row is selector-competent and high-field-focus before coupling.",
                "evidence": "50G alignment class selector_field_aligned_candidate.",
            },
            {
                "gate_id": "G2_source_control_specificity",
                "requirement": "Aligned rows must be source-favored or control-rejecting under the field-level metrics.",
                "evidence": "50E-style source/control separation or a stricter replacement metric.",
            },
            {
                "gate_id": "G3_fixed_coupling_consequence",
                "requirement": "Only after G1/G2, run fixed existing split feedback and classify post-event consequence.",
                "evidence": "50B/49ZZ-style matched C delta; broad consequence is not enough.",
            },
            {
                "gate_id": "G4_recurrence_deferred",
                "requirement": "Recurrence/availability is tested only after local source-specific consequence appears.",
                "evidence": "No reproduction, abundance, or recurrent polarity claim before this gate.",
            },
        ],
        "next_step": {
            "step_id": "50I",
            "name": "No-Probe Focus Retention/Regeneration Prepare Pilot",
            "first_phase": "CUDA prepare-only natural geometry/envelope panel with field dumps",
            "second_phase": "run 50E/50G-style classification on the new prepare surface",
            "third_phase": "run fixed-coupling validation only if pre-event selector-field alignment appears",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50H - Focus Retention/Regeneration Pilot Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Next step: `{post['next_step_id']}`",
        f"- First required gate: `{post['first_required_gate']}`",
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
    source_50g = _load_json(args.source_50g_summary)
    design = _design_contract(source_50g)
    checks = {
        "source_50g_loaded": source_50g.get("verdict") == "step50g_selector_field_phase_split_classified_non_promoting",
        "design_has_probe_exclusions": bool(design["forbidden_as_naturalization_evidence"]),
        "design_defers_coupling_until_alignment": design["gates"][2]["gate_id"] == "G3_fixed_coupling_consequence",
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    post = {
        "verdict": "step50h_focus_retention_regeneration_pilot_defined_non_promoting",
        "overall_class": "focus_retention_or_regeneration_pilot_defined",
        "next_step_id": "50I",
        "first_required_gate": "G1_prepare_alignment",
        "next_cultivation_object": "retain_or_regenerate_field_focus_into_selector_window",
    }
    interpretation = (
        "50H defines the next naturalization experiment as a prepare-first cultivation branch. "
        "The system already expresses selector competence and field concentration, but not in the same phase. "
        "Therefore the next pilot should try to retain or regenerate split-neighborhood field concentration into the mature selector window before any fixed-coupling validation is counted."
    )
    next_step = (
        "Run Step 50I as a no-probe prepare pilot over natural geometry/envelope variants. "
        "The first success criterion is not post-event consequence; it is pre-event selector-field alignment under the 50E/50G metrics."
    )
    summary = {
        "schema_name": "P30Step50HFocusRetentionRegenerationPilotDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50H",
        "phase_status": "completed_focus_retention_regeneration_pilot_design"
        if check_pass == len(checks)
        else "incomplete_focus_retention_regeneration_pilot_design",
        "promotion_status": "non_promoting_design_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {"50g": _rel(args.source_50g_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "classes": CLASSES,
        "design_contract": design,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "design_only": True,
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
    contract_path = out_root / f"{args.artifact_stem}_design_contract.json"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(contract_path, design)
    _write_json(ladder_path, {"schema_name": "P30Step50HDesignClasses", "classes": CLASSES})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "next_step_id": post["next_step_id"],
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
