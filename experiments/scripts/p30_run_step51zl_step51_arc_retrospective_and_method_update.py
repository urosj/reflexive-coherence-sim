#!/usr/bin/env python3
"""P30 Step 51ZL: Step 51 arc retrospective and method update."""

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
OUT_ROOT = ROOT / "outputs/p30/step51zl-step51-arc-retrospective-and-method-update-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zl_step51_arc_retrospective_and_method_update_summary_v1.json"


INTRO = """\
Step 51ZL records what Step 51 actually contributed.

The question is whether reclassification was merely protocol hygiene or a path
toward a general support solution. The answer from the arc is conditional:
classification became useful when it changed the object from a local proxy to a
reusable support structure with explicit conditioning and validation gates.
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
        description="Record the Step 51 retrospective and method update.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zk-summary", type=Path, default=SOURCE_51ZK_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zl_step51_arc_retrospective_and_method_update")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _method_progression() -> list[dict[str, str]]:
    return [
        {
            "stage": "proxy closure",
            "step_range": "51A-51C",
            "result": "reframed the Step50 failure as missing endogenous support generator, not missing parameter tweak",
        },
        {
            "stage": "support object audit",
            "step_range": "51D-51W",
            "result": "found recurrent contextual local-null singleton support, then kept it bounded as A1r",
        },
        {
            "stage": "quality comparison",
            "step_range": "51X-51ZA",
            "result": "showed the local-null singleton is real but secondary to proposal-peak comparators",
        },
        {
            "stage": "support ecology reframe",
            "step_range": "51ZB-51ZC",
            "result": "lifted the object to role-resolved support hierarchy",
        },
        {
            "stage": "generality and function test",
            "step_range": "51ZD-51ZE",
            "result": "found hierarchy recurrence beyond 50AI but classified it as substrate, not sufficient solution",
        },
        {
            "stage": "conditioning and bounded validation",
            "step_range": "51ZF-51ZK",
            "result": "defined topology-first, phase-second conditioned hierarchy and a six-row maximum validation question",
        },
    ]


def _method_rules() -> list[str]:
    return [
        "Classification is useful only when it changes the next evidence object into a reusable structure.",
        "A recurring object is not a solution until quality, comparators, and function relevance are checked.",
        "If a candidate object is secondary, do not tune it until it becomes primary; classify the ecology that made it secondary.",
        "A recurring hierarchy can be substrate without being sufficient generator.",
        "Conditioning axes must be declared before CUDA validation.",
        "Future CUDA is allowed only as fixed validation after object, condition, rows, phase windows, and stop rules are declared.",
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZM",
        "title": "P30I/Method Paper Integration",
        "mode": "documentation_update",
        "purpose": (
            "Update P30I and method notes with the Step 51 discovery pattern before deciding whether to run the fixed 51ZK validation."
        ),
        "cuda_gate": "No CUDA; record the method result first.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZL - Step 51 Arc Retrospective and Method Update",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Method Result",
        "",
        f"`{post['class']}`",
        "",
        "## Rules",
        "",
    ]
    for rule in post["method_rules"]:
        lines.append(f"- {rule}")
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

    source_path = args.source_51zk_summary if args.source_51zk_summary.is_absolute() else ROOT / args.source_51zk_summary
    source_51zk = _load_json(source_path)
    progression = _method_progression()
    rules = _method_rules()
    next_step = _next_step()
    post = {
        "class": "classification_to_conditioned_support_generator_method_update",
        "method_progression": progression,
        "method_rules": rules,
        "current_discovery_object": "two_stage_conditioned_support_hierarchy_boundary",
        "bounded_future_validation": "2 fixed topology anchors x 3 fixed phase windows",
        "answer_to_reclassification_question": (
            "Reclassification was discovery, not protocol-only, because it changed the object from a local singleton proxy to a transferable conditioned hierarchy with fixed validation gates."
        ),
        "next_step": next_step,
        "not_claimed": [
            "support solution completed",
            "condition-predictive validation",
            "endogenous generator",
            "naturalization",
        ],
    }
    checks = {
        "source_51zk_loaded": source_51zk.get("verdict") == "step51zk_fixed_two_stage_conditioned_hierarchy_validation_question_defined_non_promoting",
        "progression_has_six_stages": len(progression) == 6,
        "method_rules_include_reusability": any("reusable structure" in rule for rule in rules),
        "future_validation_bounded": "2 fixed topology" in post["bounded_future_validation"],
        "next_step_is_documentation_update": next_step["mode"] == "documentation_update",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZLStep51ArcRetrospectiveAndMethodUpdateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZL",
        "phase_status": "completed_step51_arc_retrospective_and_method_update"
        if check_pass == len(checks)
        else "incomplete_step51_arc_retrospective_and_method_update",
        "promotion_status": "analysis_only_retrospective",
        "verdict": "step51zl_classification_to_conditioned_support_generator_method_update_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zk_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "Step 51 shows how classification can become a path to general support discovery: classify observed objects, quality-check them, lift secondary objects into ecology, test recurrence, then add conditioning before validation. "
            "It does not solve support yet, but it produces a reusable two-stage support boundary and prevents another proxy optimization loop."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "retrospective_only": True,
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
            "schema_name": "P30Step51ZLStep51ArcRetrospectiveAndMethodUpdateConfig",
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
