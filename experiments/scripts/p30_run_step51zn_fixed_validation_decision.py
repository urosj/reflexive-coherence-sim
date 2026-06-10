#!/usr/bin/env python3
"""P30 Step 51ZN: fixed validation decision for the conditioned hierarchy."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZK_SUMMARY = (
    ROOT
    / "outputs/p30/step51zk-fixed-two-stage-validation-question-design-v1"
    / "p30_step51zk_fixed_two_stage_validation_question_design_summary.json"
)
SOURCE_51ZM_SUMMARY = (
    ROOT
    / "outputs/p30/step51zm-method-paper-integration-audit-v1"
    / "p30_step51zm_method_paper_integration_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zn-fixed-validation-decision-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zn_fixed_validation_decision_summary_v1.json"

INTRO = """\
Step 51ZN decides whether the fixed two-stage conditioned hierarchy validation
adds reusable understanding or whether Step 51 should close at the method
boundary.

This is not a CUDA step. It is the guard between classification and validation.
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
        description="Decide whether to run the fixed two-stage conditioned hierarchy validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zk-summary", type=Path, default=SOURCE_51ZK_SUMMARY)
    parser.add_argument("--source-51zm-summary", type=Path, default=SOURCE_51ZM_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zn_fixed_validation_decision")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _decision_contract() -> dict[str, Any]:
    return {
        "decision": "run_fixed_validation_next_but_do_not_expand_panel",
        "reason": (
            "The six-row validation tests whether the Step 51 classification has predictive structure: topology should gate component availability, and phase should gate alignment. "
            "That is a reusable support question rather than local proxy tuning."
        ),
        "validation_is_method_bearing_because": [
            "the object is a conditioned hierarchy, not a single near-pass row",
            "the topology and phase axes were declared before validation",
            "the row count is bounded to six",
            "non-aligned outcomes have a valid classification path",
            "the run can falsify the topology-first/phase-second boundary without retuning",
        ],
        "validation_risk": (
            "If rows are added, phases are moved, or topologies are changed after seeing results, the step becomes parameter search and should be marked invalid for the method claim."
        ),
        "allowed_future_cuda": {
            "step_id": "51ZO",
            "title": "Fixed Two-Stage Conditioned Hierarchy Validation",
            "maximum_rows": 6,
            "shape": "2 fixed topology anchors x 3 fixed phase windows",
            "policy": "fixed_validation_only",
        },
        "mandatory_stop_rules": [
            "Do not add topology variants inside 51ZO.",
            "Do not move phase windows after seeing results.",
            "If all six rows are non-aligned, classify the boundary and stop.",
            "If one aligned row appears, classify it as candidate only and replicate before promotion.",
            "Do not tune selector, focus, shoulder, or support metrics inside 51ZO.",
        ],
    }


def _post_result_classification(contract: dict[str, Any]) -> dict[str, Any]:
    return {
        "class": "fixed_two_stage_conditioned_validation_approved_as_bounded_method_test",
        "decision": contract["decision"],
        "current_object": "two_stage_conditioned_support_hierarchy_boundary",
        "what_validation_tests": [
            "whether topology gates component strength and availability",
            "whether phase/timing gates alignment of available components",
            "whether the conditioned hierarchy class survives fixed validation without tuning",
        ],
        "what_validation_does_not_test": [
            "support abundance",
            "naturalization",
            "identity persistence",
            "learning",
            "basin objecthood",
        ],
        "allowed_future_cuda": contract["allowed_future_cuda"],
        "mandatory_stop_rules": contract["mandatory_stop_rules"],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZN - Fixed Validation Decision",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Decision",
        "",
        post["decision"],
        "",
        "## Next",
        "",
        f"{post['allowed_future_cuda']['step_id']} - {post['allowed_future_cuda']['title']}",
        "",
        "## Stop Rules",
        "",
    ]
    for rule in post["mandatory_stop_rules"]:
        lines.append(f"- {rule}")
    lines.extend(["", summary["interpretation"], ""])
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51zk_path = args.source_51zk_summary if args.source_51zk_summary.is_absolute() else ROOT / args.source_51zk_summary
    source_51zm_path = args.source_51zm_summary if args.source_51zm_summary.is_absolute() else ROOT / args.source_51zm_summary
    source_51zk = _load_json(source_51zk_path)
    source_51zm = _load_json(source_51zm_path)
    contract = _decision_contract()
    post = _post_result_classification(contract)
    checks = {
        "source_51zk_loaded": source_51zk.get("verdict") == "step51zk_fixed_two_stage_conditioned_hierarchy_validation_question_defined_non_promoting",
        "source_51zm_loaded": source_51zm.get("verdict") == "step51zm_conditioned_support_method_integration_recorded_non_promoting",
        "decision_is_fixed_validation_not_search": contract["decision"] == "run_fixed_validation_next_but_do_not_expand_panel",
        "future_cuda_bounded_to_six_rows": contract["allowed_future_cuda"]["maximum_rows"] == 6,
        "stop_rules_block_panel_expansion": any("Do not add topology variants" in rule for rule in contract["mandatory_stop_rules"]),
        "stop_rules_block_metric_tuning": any("Do not tune selector" in rule for rule in contract["mandatory_stop_rules"]),
        "non_promoting_claim_boundary_preserved": "naturalization" in post["what_validation_does_not_test"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZNFixedValidationDecisionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZN",
        "phase_status": "completed_fixed_validation_decision"
        if check_pass == len(checks)
        else "incomplete_fixed_validation_decision",
        "promotion_status": "analysis_only_decision",
        "verdict": "step51zn_fixed_two_stage_validation_approved_as_bounded_method_test_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51zk_summary": _rel(source_51zk_path),
            "source_51zm_summary": _rel(source_51zm_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "decision_contract": contract,
        "post_result_classification": post,
        "interpretation": (
            "51ZN approves the six-row validation because it tests a reusable conditioned support class rather than optimizing a local proxy. "
            "The approval is conditional: 51ZO must remain fixed, stop on classification, and avoid any panel expansion or metric tuning."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "future_cuda_allowed_as_fixed_validation": True,
            "no_support_solution_claim": True,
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
            "schema_name": "P30Step51ZNFixedValidationDecisionConfig",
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
                "next_step": contract["allowed_future_cuda"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
