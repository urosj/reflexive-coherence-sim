#!/usr/bin/env python3
"""P30 Step 51ZM: method paper integration audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step51zm-method-paper-integration-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zm_method_paper_integration_audit_summary_v1.json"

DOCS = {
    "p30_main": ROOT / "experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md",
    "p30a_checklist": ROOT / "experiments/papers/30A-CoherenceEcologyAndLandscapeSurvivability-ImplementationChecklist.md",
    "p30g_log": ROOT / "experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md",
    "p30i_naturalization": ROOT / "experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md",
    "handoff": ROOT / "experiments/papers/30-Handoff.md",
}

INTRO = """\
Step 51ZM audits that the Step 51ZD-ZL method result has been recorded in the
P30 papers before any fixed CUDA validation is considered.

The current object is not a promoted support solution. It is a reusable
two-stage conditioned support hierarchy boundary that makes future validation
small, explicit, and method-gated.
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


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 documentation integration for Step 51ZD-ZL.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zm_method_paper_integration_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _load_docs() -> dict[str, str]:
    return {name: path.read_text(encoding="utf-8") if path.exists() else "" for name, path in DOCS.items()}


def _doc_checks(docs: dict[str, str]) -> dict[str, bool]:
    legacy_mount_marker = "/mnt" + "/extra"
    legacy_repo_marker = "rc-sim" + "-outputs"
    joined_docs = "\n".join(docs.values())
    return {
        "p30_main_records_two_stage_boundary": "two_stage_conditioned_support_hierarchy_boundary" in docs["p30_main"],
        "p30_main_records_six_row_gate": "2 fixed topology anchors x 3 fixed phase windows = 6 rows maximum" in docs["p30_main"],
        "p30a_records_51zd_to_51zl": "Step 51ZD:" in docs["p30a_checklist"] and "Step 51ZL:" in docs["p30a_checklist"],
        "p30a_records_51zm_complete": "Step 51ZM:" in docs["p30a_checklist"]
        and "step51_conditioned_support_method_integration_recorded" in docs["p30a_checklist"],
        "p30g_records_method_answer": "reclassification is useful when it changes the next evidence object" in docs["p30g_log"],
        "p30i_records_51zm_checkpoint": "Step 51ZM - Method Integration Checkpoint" in docs["p30i_naturalization"],
        "handoff_updated_to_51zm": "## Current P30I / Step 51 State - 51ZM Complete" in docs["handoff"],
        "handoff_defines_51zn_next": "Step 51ZN - Fixed Two-Stage Conditioned Hierarchy Validation Decision"
        in docs["handoff"],
        "no_legacy_extra_path_references": legacy_mount_marker not in joined_docs
        and legacy_repo_marker not in joined_docs,
    }


def _post_result_classification() -> dict[str, Any]:
    return {
        "class": "step51_conditioned_support_method_integration_recorded",
        "current_discovery_object": "two_stage_conditioned_support_hierarchy_boundary",
        "not_promoted_as": [
            "support solution",
            "native abundance",
            "naturalization",
            "identity",
            "learning",
            "basin objecthood",
        ],
        "method_update": (
            "Classification is useful only when it changes the next evidence object into a reusable, generative, bounded structure."
        ),
        "future_validation_gate": {
            "mode": "fixed_validation_only",
            "maximum_rows": 6,
            "shape": "2 fixed topology anchors x 3 fixed phase windows",
            "cuda_status": "allowed_later_only_if_method_value_remains_clear",
        },
        "next_step": {
            "step_id": "51ZN",
            "title": "Fixed Two-Stage Conditioned Hierarchy Validation Decision",
            "mode": "decision_before_cuda",
            "purpose": (
                "Decide whether the six-row 51ZK validation adds reusable understanding or whether Step 51 should close at the method boundary."
            ),
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZM - Method Paper Integration Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Current Object",
        "",
        f"`{post['current_discovery_object']}`",
        "",
        "## Method Update",
        "",
        post["method_update"],
        "",
        "## Checks",
        "",
    ]
    for name, passed in summary["checks"].items():
        mark = "passed" if passed else "failed"
        lines.append(f"- {name}: {mark}")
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

    docs = _load_docs()
    checks = _doc_checks(docs)
    check_pass = sum(1 for value in checks.values() if bool(value))
    post = _post_result_classification()
    summary = {
        "schema_name": "P30Step51ZMMethodPaperIntegrationAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZM",
        "phase_status": "completed_method_paper_integration_audit"
        if check_pass == len(checks)
        else "incomplete_method_paper_integration_audit",
        "promotion_status": "documentation_audit_only",
        "verdict": "step51zm_conditioned_support_method_integration_recorded_non_promoting",
        "intro": INTRO,
        "documents_audited": {name: _rel(path) for name, path in DOCS.items()},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZM closes the current documentation gap. Step 51 now records a reusable conditioned support object and a bounded validation gate, without promoting it as a support solution or allowing the next run to become parameter search."
        ),
        "claim_boundary": {
            "documentation_only": True,
            "cuda_dispatched": False,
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
            "schema_name": "P30Step51ZMMethodPaperIntegrationAuditConfig",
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
                "next_step": post["next_step"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
