#!/usr/bin/env python3
"""P30 Step 51ZH: minimal conditioned-hierarchy discriminant design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZG_SUMMARY = (
    ROOT
    / "outputs/p30/step51zg-existing-conditioning-axis-evidence-matrix-v1"
    / "p30_step51zg_existing_conditioning_axis_evidence_matrix_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zh-minimal-conditioned-hierarchy-discriminant-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zh_minimal_conditioned_hierarchy_discriminant_design_summary_v1.json"


INTRO = """\
Step 51ZH fixes the next discriminant object.

The discriminant must keep the recurring hierarchy fixed and ask which
condition changes its function. The existing evidence points to topology plus
phase/timing. Therefore the next object is a minimal phase-topology
discriminant over existing classified rows, not a new parameter panel.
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
        description="Define the minimal phase-topology discriminant for conditioned support hierarchy.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zg-summary", type=Path, default=SOURCE_51ZG_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zh_minimal_conditioned_hierarchy_discriminant_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _discriminant_contract() -> dict[str, Any]:
    return {
        "fixed_hierarchy_condition": {
            "required_class": "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            "source": "51ZD/51ZG",
            "meaning": "Only compare rows/families where the recurring hierarchy is present.",
        },
        "topology_conditions": [
            {
                "condition_id": "Tg_A",
                "label": "ring6_bridge_scaffold_microfamily",
                "source_family": "50AI",
                "expected_function_class": "components_available_but_decoupled",
            },
            {
                "condition_id": "Tg_B",
                "label": "lower_anchor_placement_phase_microline",
                "source_family": "50AO",
                "expected_function_class": "catalog_without_components",
            },
            {
                "condition_id": "Tg_C",
                "label": "exact_c0_repeatability_anchor",
                "source_family": "50AP",
                "expected_function_class": "near_alignment_preserved_without_strict_class",
            },
        ],
        "phase_conditions": [
            {
                "condition_id": "Ph_field_rich",
                "definition": "high or near-high field focus with weak selector competence",
            },
            {
                "condition_id": "Ph_near_overlap",
                "definition": "selector score near or above threshold with field focus near but below high-focus threshold",
            },
            {
                "condition_id": "Ph_selector_rich",
                "definition": "selector competence or strict selector rows with weakened field focus",
            },
        ],
        "fixed_existing_inputs": [
            "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1/p30_step50ai_mature_focus_selector_lift_micro_panel_classified_rows.jsonl",
            "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1/p30_step50ao_lower_anchor_placement_phase_microline_classified_rows.jsonl",
            "outputs/p30/step50ap-exact-c0-repeatability-audit-v1/p30_step50ap_exact_c0_repeatability_audit_classified_rows.jsonl",
        ],
        "classification_outputs": [
            "topology_condition_to_function_level",
            "phase_condition_to_function_level",
            "whether topology or phase is the smaller discriminant",
            "whether existing rows are sufficient or fixed capture is required",
        ],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZI",
        "title": "Existing Phase-Topology Discriminant Classifier",
        "mode": "analysis_only_existing_rows",
        "purpose": (
            "Apply the fixed 51ZH discriminant to existing 50AI/50AO/50AP classified rows."
        ),
        "cuda_gate": "No CUDA; existing classified rows are the declared input.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZH - Minimal Conditioned-Hierarchy Discriminant Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Discriminant",
        "",
        f"`{post['class']}`",
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51zg_summary if args.source_51zg_summary.is_absolute() else ROOT / args.source_51zg_summary
    source_51zg = _load_json(source_path)
    contract = _discriminant_contract()
    next_step = _next_step()
    post = {
        "class": "minimal_phase_topology_conditioned_hierarchy_discriminant_defined",
        "input_class": source_51zg.get("post_result_classification", {}).get("class"),
        "discriminant_contract": contract,
        "current_rung": "CH2_design_condition_separated_support_outcomes",
        "next_step": next_step,
        "not_claimed": [
            "condition-separated outcome proven",
            "condition-predictive hierarchy",
            "endogenous generator",
            "naturalization",
        ],
    }
    checks = {
        "source_51zg_loaded": source_51zg.get("verdict") == "step51zg_multi_axis_conditioned_support_hierarchy_required_non_promoting",
        "fixed_hierarchy_condition_present": bool(contract["fixed_hierarchy_condition"]["required_class"]),
        "topology_conditions_defined": len(contract["topology_conditions"]) == 3,
        "phase_conditions_defined": len(contract["phase_conditions"]) == 3,
        "existing_inputs_declared": len(contract["fixed_existing_inputs"]) == 3,
        "next_step_uses_existing_rows": next_step["mode"] == "analysis_only_existing_rows",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZHMinimalConditionedHierarchyDiscriminantDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZH",
        "phase_status": "completed_minimal_conditioned_hierarchy_discriminant_design"
        if check_pass == len(checks)
        else "incomplete_minimal_conditioned_hierarchy_discriminant_design",
        "promotion_status": "analysis_only_design",
        "verdict": "step51zh_minimal_phase_topology_conditioned_hierarchy_discriminant_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zg_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZH fixes the next evidence object as a phase-topology discriminant over existing classified rows. "
            "This is the narrowest useful test of conditioned hierarchy before any new simulation."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "design_only": True,
            "no_condition_predictive_claim": True,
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
            "schema_name": "P30Step51ZHMinimalConditionedHierarchyDiscriminantDesignConfig",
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
