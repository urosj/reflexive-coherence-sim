#!/usr/bin/env python3
"""P30 Step 51E: support pool audit design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51D_SUMMARY = (
    ROOT
    / "outputs/p30/step51d-existing-evidence-carrier-support-pool-audit-v1"
    / "p30_step51d_existing_evidence_carrier_support_pool_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51e-support-pool-audit-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51e_support_pool_audit_design_summary_v1.json"


INTRO = """\
Step 51E defines the support-pool audit before any new CUDA run is allowed.

The purpose is to prevent Step 51 from becoming another local proxy search.
The next CUDA run may only test a reusable support-pool class: whether a
declared regime produces multiple eligible support objects and whether those
objects supply a function that could later be naturalized.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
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
        description="Define the P30 Step 51 support-pool audit design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51d-summary", type=Path, default=SOURCE_51D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51e_support_pool_audit_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _audit_objects() -> list[dict[str, str]]:
    return [
        {
            "name": "support_object",
            "definition": "The local structure being counted: peak, body, peak/body union, active-null body, local-null body, polarity pair, carrier body, or background split object.",
            "must_not_be_confused_with": "the function it supplies or the claim that it is native",
        },
        {
            "name": "support_function",
            "definition": "What the object supplies: localization, contrast, phase/timing, polarity, or abundance.",
            "must_not_be_confused_with": "a target class or endpoint promotion",
        },
        {
            "name": "pool_availability",
            "definition": "Whether the declared regime produces multiple eligible support objects without selecting one scarce winner.",
            "must_not_be_confused_with": "one high-scoring row",
        },
        {
            "name": "pool_quality",
            "definition": "Whether the available objects retain source specificity, active-null separation, endpoint interpretability, spatial distinctness, and cross-seed/regime recurrence.",
            "must_not_be_confused_with": "raw count alone",
        },
        {
            "name": "naturalization_claim",
            "definition": "A later claim that the system supplies the support function natively under declared conditions.",
            "must_not_be_confused_with": "a pool candidate or a probe-exposed capacity",
        },
    ]


def _pool_ladder() -> list[dict[str, Any]]:
    return [
        {
            "rung": "A0",
            "class": "no_support_pool_evidence",
            "meaning": "No eligible support objects are found beyond the authored or observer-selected target.",
            "cuda_implication": "do not broaden; reclassify the regime or object detector first",
        },
        {
            "rung": "A1",
            "class": "singleton_support_object",
            "meaning": "One selected object expresses a support function, but the regime has not shown availability.",
            "cuda_implication": "not enough for naturalization; avoid local singleton tuning",
        },
        {
            "rung": "A2",
            "class": "local_support_pool_candidate",
            "meaning": "At least two spatially distinct eligible support objects appear in the same declared regime/run family.",
            "cuda_implication": "eligible for small audit, not promotion",
        },
        {
            "rung": "A3",
            "class": "cross_seed_or_source_support_pool_candidate",
            "meaning": "Support objects recur across seeds, sources, load families, or matched initial surfaces.",
            "cuda_implication": "eligible for replication audit",
        },
        {
            "rung": "A4",
            "class": "control_separated_support_pool",
            "meaning": "Pool objects remain available while active-null/local-null comparators are classified separately.",
            "cuda_implication": "eligible for source-specific quality audit",
        },
        {
            "rung": "A5",
            "class": "withdrawal_resilient_support_pool",
            "meaning": "The pool survives weakened or removed external support under the declared regime.",
            "cuda_implication": "eligible for naturalization audit",
        },
        {
            "rung": "A6",
            "class": "native_abundance_support_candidate",
            "meaning": "The regime produces the support pool without the original probe or support scaffold.",
            "cuda_implication": "diagnostic naturalization candidate only",
        },
        {
            "rung": "A7",
            "class": "recurrent_support_generator_candidate",
            "meaning": "The support pool is regenerated through repeated or staged evolution, not merely preserved.",
            "cuda_implication": "future recurrence arc; still no identity or agency claim",
        },
    ]


def _audit_schema() -> dict[str, Any]:
    return {
        "unit": "declared_regime_x_support_function_x_object_family",
        "required_fields": [
            "regime_id",
            "support_function",
            "object_family",
            "object_count",
            "spatial_distinctness",
            "source_relation",
            "active_null_relation",
            "local_null_relation",
            "endpoint_semantics",
            "cross_seed_or_source_presence",
            "withdrawal_status",
            "classification_rung",
        ],
        "disallowed_shortcuts": [
            "promote one high score as a pool",
            "count active nulls as failures before classifying their support function",
            "treat probe-supported expression as native abundance",
            "optimize a detector threshold until the pool appears",
            "collapse pool availability into source specificity",
        ],
        "minimum_candidate_condition": (
            "A pool candidate starts at A2: at least two eligible spatially distinct support objects in a declared regime/run family. "
            "The count is a floor for classification, not a promotion metric."
        ),
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51F",
        "title": "Existing Artifact Support-Pool Surface Inventory",
        "mode": "analysis_only",
        "purpose": (
            "Inventory currently available outputs for candidate support-pool surfaces using the 51E schema, before designing any new CUDA run."
        ),
        "cuda_gate": (
            "No CUDA until existing artifacts are classified as A0/A1/A2+ and the missing rung is known."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51E - Support Pool Audit Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Audit Ladder",
        "",
    ]
    for rung in summary["pool_availability_ladder"]:
        lines.append(f"- {rung['rung']} `{rung['class']}`: {rung['meaning']}")
    lines.extend(
        [
            "",
            "## Classification",
            "",
            f"- Class: `{post['class']}`",
            f"- CUDA allowed next: `{post['cuda_allowed_next']}`",
            f"- Next step: `{post['next_step']['step_id']} - {post['next_step']['title']}`",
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

    source_path = args.source_51d_summary if args.source_51d_summary.is_absolute() else ROOT / args.source_51d_summary
    source = _load_json(source_path)
    objects = _audit_objects()
    ladder = _pool_ladder()
    schema = _audit_schema()
    next_step = _next_step()
    post = {
        "class": "support_pool_audit_design_defined_cuda_blocked",
        "first_auditable_rung": "A2",
        "reusable_value": "separates support-pool availability from singleton proxy optimization",
        "cuda_allowed_next": False,
        "next_step": next_step,
    }
    checks = {
        "source_51d_loaded": source.get("verdict") == "step51d_support_pool_evidence_suggested_but_not_native_abundance_non_promoting",
        "audit_objects_separated": len(objects) == 5,
        "pool_ladder_has_native_and_recurrent_rungs": ladder[-2]["rung"] == "A6" and ladder[-1]["rung"] == "A7",
        "schema_blocks_singleton_proxy_promotion": "promote one high score as a pool" in schema["disallowed_shortcuts"],
        "next_step_analysis_only": next_step["mode"] == "analysis_only" and "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ESupportPoolAuditDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51E",
        "phase_status": "completed_support_pool_audit_design"
        if check_pass == len(checks)
        else "incomplete_support_pool_audit_design",
        "promotion_status": "analysis_only_method_gate",
        "verdict": "step51e_support_pool_audit_design_defined_cuda_blocked_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51d_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "audit_objects": objects,
        "pool_availability_ladder": ladder,
        "audit_schema": schema,
        "post_result_classification": post,
        "interpretation": (
            "Step 51E turns abundance_support into an auditable class. The first meaningful target is not a score improvement, "
            "but an A2 or higher support-pool surface: multiple eligible spatially distinct support objects under a declared regime."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
            "no_identity_or_basin_claim": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ESupportPoolAuditDesignConfig",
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
                "class": post["class"],
                "first_auditable_rung": post["first_auditable_rung"],
                "next_step": next_step["step_id"],
                "cuda_allowed_next": post["cuda_allowed_next"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
