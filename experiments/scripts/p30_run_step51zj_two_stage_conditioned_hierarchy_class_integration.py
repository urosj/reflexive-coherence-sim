#!/usr/bin/env python3
"""P30 Step 51ZJ: two-stage conditioned hierarchy class integration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZI_SUMMARY = (
    ROOT
    / "outputs/p30/step51zi-existing-phase-topology-discriminant-classifier-v1"
    / "p30_step51zi_existing_phase_topology_discriminant_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zj-two-stage-conditioned-hierarchy-class-integration-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zj_two_stage_conditioned_hierarchy_class_integration_summary_v1.json"


INTRO = """\
Step 51ZJ integrates the Step 51ZI result.

The reusable object is no longer a single support anchor or even a recurring
hierarchy by itself. The current object is a two-stage conditioned hierarchy:
topology gates whether functional components are available or weakened, and
phase/timing gates whether available components align.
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
        description="Integrate the two-stage conditioned support hierarchy class.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zi-summary", type=Path, default=SOURCE_51ZI_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zj_two_stage_conditioned_hierarchy_class_integration")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _class_contract() -> dict[str, Any]:
    return {
        "class_id": "two_stage_conditioned_support_hierarchy_boundary",
        "stage_0_substrate": {
            "name": "role_resolved_support_hierarchy",
            "status": "recurs across existing Step50 families",
            "insufficient_alone": True,
        },
        "stage_1_topology_gate": {
            "name": "topology_gates_component_strength_or_availability",
            "observed_classes": {
                "50AI": "components_available_but_phase_decoupled",
                "50AO": "weak_component_surface",
                "50AP": "near_or_selector_component_without_alignment",
            },
        },
        "stage_2_phase_gate": {
            "name": "phase_timing_gates_alignment",
            "observed_classes": [
                "field_rich_selector_weak_phase",
                "selector_rich_field_weakened_phase",
                "numeric_near_overlap_phase",
                "near_focus_selector_weak_phase",
            ],
            "aligned_class_observed": False,
        },
        "method_rule": (
            "Do not optimize a support score until substrate, topology gate, and phase gate are separately classified."
        ),
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZK",
        "title": "Fixed Two-Stage Validation Question Design",
        "mode": "analysis_only_design",
        "purpose": (
            "Define the smallest future validation question for the two-stage class without launching a parameter panel."
        ),
        "cuda_gate": "No CUDA until the validation question declares fixed rows, fixed topology, fixed phase windows, and stop criteria.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZJ - Two-Stage Conditioned Hierarchy Class Integration",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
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
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51zi_summary if args.source_51zi_summary.is_absolute() else ROOT / args.source_51zi_summary
    source_51zi = _load_json(source_path)
    contract = _class_contract()
    next_step = _next_step()
    post = {
        "class": "two_stage_conditioned_support_hierarchy_boundary",
        "input_class": source_51zi.get("post_result_classification", {}).get("class"),
        "class_contract": contract,
        "current_rung": "CH2_condition_separated_support_outcomes",
        "next_step": next_step,
        "not_claimed": [
            "condition-predictive validation",
            "aligned conditioned hierarchy",
            "endogenous generator",
            "naturalization",
        ],
    }
    checks = {
        "source_51zi_loaded": source_51zi.get("verdict") == "step51zi_topology_first_phase_second_conditioned_hierarchy_boundary_non_promoting",
        "substrate_marked_insufficient": contract["stage_0_substrate"]["insufficient_alone"] is True,
        "topology_gate_declared": bool(contract["stage_1_topology_gate"]["observed_classes"]),
        "phase_gate_declared": contract["stage_2_phase_gate"]["aligned_class_observed"] is False,
        "method_rule_blocks_score_optimization": "separately classified" in contract["method_rule"],
        "next_step_is_design_not_cuda": next_step["mode"] == "analysis_only_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZJTwoStageConditionedHierarchyClassIntegrationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZJ",
        "phase_status": "completed_two_stage_conditioned_hierarchy_class_integration"
        if check_pass == len(checks)
        else "incomplete_two_stage_conditioned_hierarchy_class_integration",
        "promotion_status": "analysis_only_class_integration",
        "verdict": "step51zj_two_stage_conditioned_support_hierarchy_boundary_integrated_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zi_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZJ is the current Step 51 discovery object. Support is not a point object and not a recurring hierarchy alone. "
            "It is a conditioned hierarchy: topology controls component availability or strength, and phase/timing controls alignment."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "class_integration_only": True,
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
            "schema_name": "P30Step51ZJTwoStageConditionedHierarchyClassIntegrationConfig",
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
