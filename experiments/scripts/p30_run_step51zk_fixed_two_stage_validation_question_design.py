#!/usr/bin/env python3
"""P30 Step 51ZK: fixed two-stage validation question design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZJ_SUMMARY = (
    ROOT
    / "outputs/p30/step51zj-two-stage-conditioned-hierarchy-class-integration-v1"
    / "p30_step51zj_two_stage_conditioned_hierarchy_class_integration_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zk-fixed-two-stage-validation-question-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zk_fixed_two_stage_validation_question_design_summary_v1.json"


INTRO = """\
Step 51ZK defines the smallest future validation question for the two-stage
conditioned hierarchy class.

This is still not a run. The design exists to prevent the next CUDA step from
becoming another parameter panel. If run later, it must use fixed topology
anchors, fixed phase windows, fixed stop criteria, and a declared demotion rule.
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
        description="Define fixed validation question for the two-stage conditioned hierarchy class.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zj-summary", type=Path, default=SOURCE_51ZJ_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zk_fixed_two_stage_validation_question_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _validation_contract() -> dict[str, Any]:
    return {
        "question": (
            "Under a recurring proposal/corridor/local-null hierarchy, do fixed topology and fixed phase windows separate component availability from alignment?"
        ),
        "fixed_substrate": {
            "hierarchy_class": "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            "extractor": "contextual_anchor_top_c_q90_min_area16_v1",
            "reason": "51ZD/51ZG established the recurring hierarchy; validation must not retune this detector.",
        },
        "fixed_topology_anchors": [
            {
                "anchor_id": "topology_A_component_available",
                "source": "50AI_core0482_ring6_s00475 or exact matching 50AP C0 anchor",
                "class_from_existing_evidence": "components_available_or_near_alignment",
            },
            {
                "anchor_id": "topology_B_component_weakened",
                "source": "50AO_y3180_core04820_ring6_cap30_s00475",
                "class_from_existing_evidence": "weak_component_surface",
            },
        ],
        "fixed_phase_windows": [
            {
                "window_id": "field_rich",
                "existing_examples": ["50AI step50/80", "50AP step150/160"],
                "expected_class": "field_or_near_focus_with_weak_selector",
            },
            {
                "window_id": "near_overlap",
                "existing_examples": ["50AI step190", "50AP step190"],
                "expected_class": "selector_score_near_threshold_with_near_focus",
            },
            {
                "window_id": "selector_rich",
                "existing_examples": ["50AI step300", "50AP step280"],
                "expected_class": "selector_competent_with_weakened_field",
            },
        ],
        "minimal_future_capture_if_needed": {
            "row_count": 6,
            "shape": "2 fixed topology anchors x 3 fixed phase windows",
            "no_parameter_search": True,
            "reuse_existing_rows_first": True,
        },
        "success_classes": [
            "topology_first_phase_second_boundary_replicated",
            "topology_not_discriminative_phase_only_boundary",
            "phase_not_discriminative_topology_only_boundary",
            "two_stage_boundary_not_replicated",
        ],
        "stop_rules": [
            "Do not add new topology variants inside this validation step.",
            "Do not move phase windows after seeing results.",
            "If all six rows are non-aligned, classify the boundary; do not tune for alignment.",
            "If one aligned row appears, run replication before promotion.",
        ],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZL",
        "title": "Step 51 Arc Retrospective and Method Update",
        "mode": "analysis_only_retrospective",
        "purpose": (
            "Record what Step 51 added to the method before deciding whether to run the fixed 51ZK validation later."
        ),
        "cuda_gate": "No CUDA until the retrospective confirms the fixed validation adds general understanding.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZK - Fixed Two-Stage Validation Question Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Question",
        "",
        post["validation_contract"]["question"],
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

    source_path = args.source_51zj_summary if args.source_51zj_summary.is_absolute() else ROOT / args.source_51zj_summary
    source_51zj = _load_json(source_path)
    contract = _validation_contract()
    next_step = _next_step()
    post = {
        "class": "fixed_two_stage_conditioned_hierarchy_validation_question_defined",
        "input_class": source_51zj.get("post_result_classification", {}).get("class"),
        "validation_contract": contract,
        "next_step": next_step,
        "not_claimed": [
            "validation run completed",
            "alignment",
            "condition-predictive class",
            "naturalization",
        ],
    }
    checks = {
        "source_51zj_loaded": source_51zj.get("verdict") == "step51zj_two_stage_conditioned_support_hierarchy_boundary_integrated_non_promoting",
        "fixed_substrate_declared": contract["fixed_substrate"]["hierarchy_class"] == "proposal_peak_corridor_hierarchy_with_secondary_local_null",
        "two_topology_anchors_declared": len(contract["fixed_topology_anchors"]) == 2,
        "three_phase_windows_declared": len(contract["fixed_phase_windows"]) == 3,
        "minimal_future_capture_bounded_to_six_rows": contract["minimal_future_capture_if_needed"]["row_count"] == 6,
        "stop_rules_block_parameter_search": any("Do not add new topology variants" in rule for rule in contract["stop_rules"]),
        "next_step_is_retrospective": next_step["mode"] == "analysis_only_retrospective",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZKFixedTwoStageValidationQuestionDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZK",
        "phase_status": "completed_fixed_two_stage_validation_question_design"
        if check_pass == len(checks)
        else "incomplete_fixed_two_stage_validation_question_design",
        "promotion_status": "analysis_only_design",
        "verdict": "step51zk_fixed_two_stage_conditioned_hierarchy_validation_question_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zj_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZK defines a bounded future validation. The maximum new capture, if needed, is six fixed rows: two topology anchors by three phase windows. "
            "That makes CUDA usable later as validation rather than search."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "design_only": True,
            "future_cuda_bounded": True,
            "no_validation_claim": True,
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
            "schema_name": "P30Step51ZKFixedTwoStageValidationQuestionDesignConfig",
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
