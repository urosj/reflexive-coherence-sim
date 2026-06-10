#!/usr/bin/env python3
"""P30 Step 51ZF: conditioned support hierarchy taxonomy."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZE_SUMMARY = (
    ROOT
    / "outputs/p30/step51ze-role-hierarchy-function-relevance-classifier-v1"
    / "p30_step51ze_role_hierarchy_function_relevance_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zf-conditioned-support-hierarchy-taxonomy-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zf_conditioned_support_hierarchy_taxonomy_summary_v1.json"


INTRO = """\
Step 51ZF defines the next reusable object after 51ZE.

51ZE showed that a recurring hierarchy is not a sufficient support solution.
The next object is therefore not a stronger hierarchy score. It is the
conditioning structure that lets the same hierarchy express different
functional outcomes.
"""


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(p.resolve().relative_to(ROOT))
    except (OSError, ValueError):
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define the conditioned support hierarchy taxonomy after 51ZE.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51ze-summary", type=Path, default=SOURCE_51ZE_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zf_conditioned_support_hierarchy_taxonomy")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _conditioning_axes() -> list[dict[str, Any]]:
    return [
        {
            "axis_id": "H_mode",
            "name": "hierarchy_mode",
            "observed_values": [
                "corridor_dominant_hierarchy_with_secondary_local_null",
                "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            ],
            "why_it_matters": "Separates Step43 specificity/comparator ecology from Step50 proposal-peak hierarchy families.",
        },
        {
            "axis_id": "G_topology",
            "name": "geometry_topology",
            "observed_values": [
                "ring6_cap30_bridge_scaffold",
                "lower_anchor_placement_phase_microline",
                "exact_c0_repeatability_anchor",
            ],
            "why_it_matters": "50AN/50AO show that topology changes can remove components even when hierarchy recurs.",
        },
        {
            "axis_id": "T_phase",
            "name": "phase_timing",
            "observed_values": [
                "pre_mature_control",
                "mature_or_late_selector_rich",
                "field_rich_selector_weak",
                "selector_rich_field_weakened",
            ],
            "why_it_matters": "50AJ/50AP show selector and field focus components can be available but temporally decoupled.",
        },
        {
            "axis_id": "S_exact_state",
            "name": "exact_state_or_C0",
            "observed_values": [
                "exact_c0_repeatable_near_alignment",
                "device_stratified_near_boundary_sensitivity",
            ],
            "why_it_matters": "50AP and the later Step50 backend audit show near surfaces can depend on exact state and numerical stratum.",
        },
        {
            "axis_id": "L_load_family",
            "name": "load_family",
            "observed_values": [
                "local_null_primary",
                "target_body",
                "active_null_body",
                "no_load",
            ],
            "why_it_matters": "Step43 and Step51 show support expression is not authored-target-only; load role changes context.",
        },
        {
            "axis_id": "F_function",
            "name": "declared_support_function",
            "observed_values": [
                "component_availability",
                "temporal_overlap",
                "near_alignment_preservation",
                "specificity_pressure",
                "field_focus",
                "selector_competence",
            ],
            "why_it_matters": "A hierarchy is only useful if it explains a declared function rather than merely recurring.",
        },
    ]


def _conditioned_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "CH0",
            "class": "recurring_support_hierarchy",
            "meaning": "A role-resolved hierarchy recurs across rows or families.",
        },
        {
            "rung": "CH1",
            "class": "conditioned_support_hierarchy",
            "meaning": "The hierarchy is paired with explicit conditioning axes.",
        },
        {
            "rung": "CH2",
            "class": "condition_separated_support_outcomes",
            "meaning": "Different conditioning states explain different downstream function classes.",
        },
        {
            "rung": "CH3",
            "class": "condition_predictive_support_hierarchy",
            "meaning": "A declared condition predicts the function class under fixed hierarchy extraction.",
        },
        {
            "rung": "CH4",
            "class": "condition_withdrawal_resilient_support_hierarchy",
            "meaning": "The hierarchy-function relation survives weakening of external support.",
        },
        {
            "rung": "CH5",
            "class": "endogenous_conditioned_support_generator",
            "meaning": "The regime generates both the hierarchy and the functional conditioning structure.",
        },
        {
            "rung": "CH6",
            "class": "naturalized_conditioned_support_generator",
            "meaning": "The hierarchy and its conditioning recur as a native regime structure under declared withdrawal and control tests.",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZG",
        "title": "Existing Conditioning-Axis Evidence Matrix",
        "mode": "analysis_only_existing_artifacts",
        "purpose": (
            "Map Step43/50AI/50AO/50AP evidence onto the conditioning axes and classify which axis is most explanatory before any new run."
        ),
        "cuda_gate": "No CUDA until a conditioning axis is selected by existing evidence, not by search.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZF - Conditioned Support Hierarchy Taxonomy",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Axes",
        "",
    ]
    for axis in post["conditioning_axes"]:
        lines.append(f"- {axis['axis_id']} {axis['name']}: {axis['why_it_matters']}")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"{post['next_step']['step_id']} - {post['next_step']['title']}",
            "",
            summary["interpretation"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51ze_summary if args.source_51ze_summary.is_absolute() else ROOT / args.source_51ze_summary
    source_51ze = _load_json(source_path)
    axes = _conditioning_axes()
    ladder = _conditioned_ladder()
    next_step = _next_step()
    post = {
        "class": "conditioned_support_hierarchy_taxonomy_defined",
        "input_class": source_51ze.get("post_result_classification", {}).get("class"),
        "conditioning_axes": axes,
        "conditioned_ladder": ladder,
        "current_rung": "CH1_conditioned_support_hierarchy_design",
        "next_step": next_step,
        "not_claimed": [
            "condition-separated outcomes",
            "condition-predictive hierarchy",
            "endogenous conditioned support generator",
            "naturalization",
        ],
    }
    checks = {
        "source_51ze_loaded": source_51ze.get("verdict") == "step51ze_recurring_support_hierarchy_substrate_not_sufficient_function_solution_non_promoting",
        "axes_cover_hierarchy_geometry_phase_state_load_function": {axis["axis_id"] for axis in axes}
        == {"H_mode", "G_topology", "T_phase", "S_exact_state", "L_load_family", "F_function"},
        "ladder_preserves_taxonomy_before_prediction": ladder[0]["rung"] == "CH0" and ladder[2]["rung"] == "CH2",
        "next_step_is_existing_matrix_not_cuda": next_step["mode"] == "analysis_only_existing_artifacts",
        "no_naturalization_claim": "naturalization" in post["not_claimed"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZFConditionedSupportHierarchyTaxonomySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZF",
        "phase_status": "completed_conditioned_support_hierarchy_taxonomy"
        if check_pass == len(checks)
        else "incomplete_conditioned_support_hierarchy_taxonomy",
        "promotion_status": "analysis_only_taxonomy",
        "verdict": "step51zf_conditioned_support_hierarchy_taxonomy_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51ze_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZF turns the recurring hierarchy into a usable discovery object by adding conditioning axes. "
            "The next evidence question is which condition separates the observed functional outcomes, not how to tune the hierarchy."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "taxonomy_only": True,
            "no_condition_predictive_claim": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZFConditionedSupportHierarchyTaxonomyConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": post["class"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
