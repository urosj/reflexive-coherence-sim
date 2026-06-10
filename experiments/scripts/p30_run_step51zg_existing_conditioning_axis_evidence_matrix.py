#!/usr/bin/env python3
"""P30 Step 51ZG: existing conditioning-axis evidence matrix."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZF_SUMMARY = (
    ROOT
    / "outputs/p30/step51zf-conditioned-support-hierarchy-taxonomy-v1"
    / "p30_step51zf_conditioned_support_hierarchy_taxonomy_summary.json"
)
SOURCE_51ZD_SUMMARY = (
    ROOT
    / "outputs/p30/step51zd-existing-role-hierarchy-recurrence-audit-v1"
    / "p30_step51zd_existing_role_hierarchy_recurrence_audit_summary.json"
)
SOURCE_51ZE_SUMMARY = (
    ROOT
    / "outputs/p30/step51ze-role-hierarchy-function-relevance-classifier-v1"
    / "p30_step51ze_role_hierarchy_function_relevance_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zg-existing-conditioning-axis-evidence-matrix-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zg_existing_conditioning_axis_evidence_matrix_summary_v1.json"


INTRO = """\
Step 51ZG maps the existing Step43/50 evidence onto the conditioning axes from
51ZF.

The point is to avoid turning "conditioned hierarchy" into another broad
search. If existing evidence already says which axis matters, the next step can
be a fixed discriminant. If not, the correct class is multi-axis conditioning,
not another parameter panel.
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
        description="Build the Step 51 conditioning-axis evidence matrix.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zf-summary", type=Path, default=SOURCE_51ZF_SUMMARY)
    parser.add_argument("--source-51zd-summary", type=Path, default=SOURCE_51ZD_SUMMARY)
    parser.add_argument("--source-51ze-summary", type=Path, default=SOURCE_51ZE_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zg_existing_conditioning_axis_evidence_matrix")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _axis_matrix(source_51zd: dict[str, Any], source_51ze: dict[str, Any]) -> list[dict[str, Any]]:
    family_classes = source_51zd.get("post_result_classification", {}).get("family_classes", {})
    function_rows = source_51ze.get("post_result_classification", {}).get("family_function_table", [])
    function_by_family = {row["family_id"]: row for row in function_rows}
    return [
        {
            "axis_id": "H_mode",
            "axis": "hierarchy_mode",
            "evidence": [
                "Step43 is corridor-dominant in 21 / 21 rows.",
                "50AI/50AO/50AP are proposal-peak/corridor/local-null hierarchy families in 20 / 20 rows.",
            ],
            "separates": ["specificity_surface_vs_step50_prepare_families"],
            "does_not_separate": ["50AI_vs_50AO_vs_50AP_function_outcomes"],
            "explanatory_class": "broad_family_separator_not_function_sufficient",
            "support": {
                "step43": family_classes.get("step43_combined_boundary_specificity", {}),
                "step50ai": family_classes.get("step50ai_mature_focus_selector_lift", {}),
                "step50ao": family_classes.get("step50ao_lower_anchor_phase_microline", {}),
                "step50ap": family_classes.get("step50ap_exact_c0_repeatability", {}),
            },
        },
        {
            "axis_id": "G_topology",
            "axis": "geometry_topology",
            "evidence": [
                "50AI expresses component availability with decoupling under ring6 bridge-scaffold microfamily.",
                "50AO keeps proposal hierarchy but loses components under lower-anchor placement/phase microline.",
                "50AN records shoulder-topology repair as topology-rigid rather than restorative.",
            ],
            "separates": ["component_availability_vs_catalog_without_components"],
            "does_not_separate": ["temporal_overlap_within_component_available_rows"],
            "explanatory_class": "strong_conditioning_axis",
            "support": {
                "50AI_function": function_by_family.get("step50ai_mature_focus_selector_lift", {}),
                "50AO_function": function_by_family.get("step50ao_lower_anchor_phase_microline", {}),
            },
        },
        {
            "axis_id": "T_phase",
            "axis": "phase_timing",
            "evidence": [
                "50AJ classifies strict selector and high-focus components as native but temporally/compositionally decoupled.",
                "50AP preserves near alignment without strict class; selector-rich and field-rich states do not fully coincide.",
            ],
            "separates": ["component_available_but_decoupled_vs_functionally_aligned"],
            "does_not_separate": ["presence_of_proposal_hierarchy"],
            "explanatory_class": "strong_conditioning_axis",
            "support": {
                "50AI_function": function_by_family.get("step50ai_mature_focus_selector_lift", {}),
                "50AP_function": function_by_family.get("step50ap_exact_c0_repeatability", {}),
            },
        },
        {
            "axis_id": "S_exact_state",
            "axis": "exact_state_or_C0",
            "evidence": [
                "50AP preserves exact-C0 near alignment without strict class.",
                "Step50 backend audit showed near-boundary effects can be device/runtime sensitive.",
            ],
            "separates": ["repeatability_of_near_surface"],
            "does_not_separate": ["robust_functional_alignment"],
            "explanatory_class": "boundary_condition_axis",
            "support": {
                "50AP_function": function_by_family.get("step50ap_exact_c0_repeatability", {}),
            },
        },
        {
            "axis_id": "L_load_family",
            "axis": "load_family",
            "evidence": [
                "Step43 shows target, local-null, active-null, and no-load rows all sit inside a corridor-dominant hierarchy.",
                "50AI/50AO/50AP local-null-primary rows sit inside proposal-peak hierarchy.",
            ],
            "separates": ["contextual_load_surfaces"],
            "does_not_separate": ["function_outcome_without_geometry_phase_context"],
            "explanatory_class": "context_axis_not_primary_discriminant",
            "support": {},
        },
        {
            "axis_id": "F_function",
            "axis": "declared_support_function",
            "evidence": [
                "The same proposal hierarchy maps to multiple functions: component availability, catalog without components, near alignment preservation.",
                "Function must be declared before hierarchy evidence can be interpreted.",
            ],
            "separates": ["which_property_is_being_audited"],
            "does_not_separate": ["mechanism_by_itself"],
            "explanatory_class": "required_label_axis",
            "support": function_by_family,
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZH",
        "title": "Minimal Conditioned-Hierarchy Discriminant Design",
        "mode": "analysis_only_design",
        "purpose": (
            "Define the smallest non-search discriminant that tests topology plus phase/timing on the recurring hierarchy."
        ),
        "cuda_gate": "CUDA only after the discriminant is fixed; no panel until the class boundary is declared.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZG - Existing Conditioning-Axis Evidence Matrix",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Axis Classes",
        "",
    ]
    for axis in post["axis_matrix"]:
        lines.append(f"- {axis['axis_id']} {axis['axis']}: {axis['explanatory_class']}")
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            summary["interpretation"],
            "",
            "## Next",
            "",
            f"{post['next_step']['step_id']} - {post['next_step']['title']}",
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51zf_path = args.source_51zf_summary if args.source_51zf_summary.is_absolute() else ROOT / args.source_51zf_summary
    source_51zd_path = args.source_51zd_summary if args.source_51zd_summary.is_absolute() else ROOT / args.source_51zd_summary
    source_51ze_path = args.source_51ze_summary if args.source_51ze_summary.is_absolute() else ROOT / args.source_51ze_summary
    source_51zf = _load_json(source_51zf_path)
    source_51zd = _load_json(source_51zd_path)
    source_51ze = _load_json(source_51ze_path)
    matrix = _axis_matrix(source_51zd, source_51ze)
    strong_axes = [axis["axis_id"] for axis in matrix if axis["explanatory_class"] == "strong_conditioning_axis"]
    next_step = _next_step()
    post = {
        "class": "multi_axis_conditioned_support_hierarchy_required",
        "axis_matrix": matrix,
        "strong_axes": strong_axes,
        "primary_discriminant_axes": ["G_topology", "T_phase"],
        "secondary_axes": ["H_mode", "S_exact_state", "L_load_family", "F_function"],
        "method_result": (
            "The existing evidence does not support a single hierarchy score; topology and phase/timing must be tested as conditioning axes."
        ),
        "next_step": next_step,
        "not_claimed": [
            "single-axis sufficiency",
            "condition-predictive hierarchy",
            "naturalization",
        ],
    }
    checks = {
        "source_51zf_loaded": source_51zf.get("verdict") == "step51zf_conditioned_support_hierarchy_taxonomy_defined_non_promoting",
        "source_51zd_loaded": source_51zd.get("verdict") == "step51zd_role_resolved_support_hierarchy_recurrent_beyond_50ai_non_promoting",
        "source_51ze_loaded": source_51ze.get("verdict") == "step51ze_recurring_support_hierarchy_substrate_not_sufficient_function_solution_non_promoting",
        "topology_and_phase_identified": set(strong_axes) == {"G_topology", "T_phase"},
        "next_step_is_discriminant_design_not_cuda": next_step["mode"] == "analysis_only_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZGExistingConditioningAxisEvidenceMatrixSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZG",
        "phase_status": "completed_existing_conditioning_axis_evidence_matrix"
        if check_pass == len(checks)
        else "incomplete_existing_conditioning_axis_evidence_matrix",
        "promotion_status": "analysis_only_matrix",
        "verdict": "step51zg_multi_axis_conditioned_support_hierarchy_required_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51zf_summary": _rel(source_51zf_path),
            "source_51zd_summary": _rel(source_51zd_path),
            "source_51ze_summary": _rel(source_51ze_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "Existing evidence points to a multi-axis conditioned hierarchy. H_mode is useful as a broad family separator, but not function-sufficient. "
            "The best current discriminant pair is topology plus phase/timing: topology separates component availability from catalog-without-components, while phase/timing explains why available components remain decoupled."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "matrix_only": True,
            "no_single_axis_sufficiency_claim": True,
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
            "schema_name": "P30Step51ZGExistingConditioningAxisEvidenceMatrixConfig",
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
                "primary_discriminant_axes": post["primary_discriminant_axes"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
