#!/usr/bin/env python3
"""P30 Step 51D: existing-evidence carrier support pool audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51C_SUMMARY = (
    ROOT
    / "outputs/p30/step51c-carrier-ecology-support-function-inventory-v1"
    / "p30_step51c_carrier_ecology_support_function_inventory_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51d-existing-evidence-carrier-support-pool-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51d_existing_evidence_carrier_support_pool_audit_summary_v1.json"


INTRO = """\
Step 51D audits existing P24-P30 evidence for abundance_support.

The question is not whether any one row can be tuned into a support generator.
The question is whether prior work already shows a reusable support pool:
multiple eligible support objects produced by the regime rather than one
scarce selected object.

This is analysis-only. No CUDA should run in Step 51D.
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
        description="Audit P24-P30 evidence for carrier support pool availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51c-summary", type=Path, default=SOURCE_51C_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51d_existing_evidence_carrier_support_pool_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _paper_rows() -> list[dict[str, Any]]:
    return [
        {
            "paper": "P24",
            "source_documents": [
                "experiments/papers/24B-CoherenceLoops-GovernedCampaigns-Specification.md",
                "experiments/papers/24C-CoherenceLoops-GovernedCampaigns-UserAgenticGuide.md",
                "experiments/papers/24D-CoherenceLoops-ExperimentationLog.md",
            ],
            "support_pool_observation": (
                "P24 mainly contributes governance: probe/campaign separation, conversion discipline, and non-authoritative probe markers."
            ),
            "support_pool_class": "governed_probe_boundary_not_carrier_pool",
            "reusable_value": "prevents probe outputs from being promoted as native support evidence",
            "abundance_support_status": "not_evidence",
        },
        {
            "paper": "P25",
            "source_documents": [
                "experiments/papers/25-ConservedIdentity-Collapse-SparkFormation.md",
                "experiments/papers/25E-ConservedIdentity-EvidenceClassMapping.md",
            ],
            "support_pool_observation": (
                "P25 contributes identity/collapse language and evidence ceilings, but does not supply empirical support-pool evidence."
            ),
            "support_pool_class": "theory_boundary_no_empirical_support_pool",
            "reusable_value": "keeps identity/collapse claims from being inferred from local support objects",
            "abundance_support_status": "not_evidence",
        },
        {
            "paper": "P26",
            "source_documents": [
                "experiments/papers/26-LandscapeRepresentationInPDE-RC.md",
                "experiments/papers/26B-RichBasinRegionDescriptorsInPDE-RC.md",
                "experiments/papers/26H-DomainHomeostasisEnvelopeComparisonForP26GStableCells.md",
            ],
            "support_pool_observation": (
                "P26 contributes landscape descriptors, envelope/domain comparisons, and support/descriptor vocabulary. It suggests support "
                "families, but not an audited pool of native carrier support objects."
            ),
            "support_pool_class": "descriptor_support_family_partial",
            "reusable_value": "provides descriptor language for future support-pool inventory",
            "abundance_support_status": "partial_language_not_pool",
        },
        {
            "paper": "P27",
            "source_documents": [
                "experiments/papers/27-ReflexiveCoherenceObservabilityAndSeedProtocol.md",
                "experiments/papers/27A-ReflexiveCoherenceObservabilityAndSeedProtocol-ImplementationChecklist.md",
            ],
            "support_pool_observation": (
                "P27 contributes observability and seed protocol discipline. It improves how support objects can be observed, but is not itself "
                "support-pool evidence."
            ),
            "support_pool_class": "observability_protocol_not_support_pool",
            "reusable_value": "helps define how future support pools should be sampled and compared",
            "abundance_support_status": "protocol_only",
        },
        {
            "paper": "P28",
            "source_documents": [
                "experiments/papers/28-ExperienceAsFluxCurvatureAlignmentInPDE-RC.md",
                "experiments/papers/28-Handoff.md",
            ],
            "support_pool_observation": (
                "P28 established active nulls and selected-region comparators as essential. This is a pool-like methodological object: "
                "real targets must beat active flux-supported non-qualified comparators."
            ),
            "support_pool_class": "active_null_comparator_pool_method",
            "reusable_value": "turns local/null specificity into a reusable support-pool control requirement",
            "abundance_support_status": "method_pool_not_native_support_pool",
        },
        {
            "paper": "P29",
            "source_documents": [
                "experiments/papers/29-LearningAsGeometricAftereffectInPDE-RC.md",
                "experiments/papers/29E-LearningAftereffectHandoff.md",
            ],
            "support_pool_observation": (
                "P29 found carrier ecology: coherence concentrates, migrates, depletes, leaves body/ghost structure, and local nulls can be "
                "stronger than authored targets. This is the strongest predecessor evidence for carrier support pools, but specificity and "
                "stable reinforcement remained weak."
            ),
            "support_pool_class": "carrier_ecology_pool_candidate_weak_specificity",
            "reusable_value": "establishes carrier ecology as a real substrate behavior rather than a target-only artifact",
            "abundance_support_status": "candidate_pool_unpromoted",
        },
        {
            "paper": "P30",
            "source_documents": [
                "experiments/papers/30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md",
                "experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md",
            ],
            "support_pool_observation": (
                "P30 separated authored targets, peaks, bodies, active-null bodies, background coherence, envelope regimes, and support size. "
                "It built an object ladder but did not yet promote abundance support."
            ),
            "support_pool_class": "support_object_ladder_without_abundance_promotion",
            "reusable_value": "provides the object vocabulary needed to audit support pools without collapsing them into authored targets",
            "abundance_support_status": "object_ladder_ready_pool_unproven",
        },
    ]


def _classify(rows: list[dict[str, Any]]) -> dict[str, Any]:
    candidate_rows = [
        row
        for row in rows
        if row["abundance_support_status"] in {"candidate_pool_unpromoted", "object_ladder_ready_pool_unproven"}
    ]
    method_rows = [
        row
        for row in rows
        if row["abundance_support_status"] in {"method_pool_not_native_support_pool", "partial_language_not_pool"}
    ]
    return {
        "overall_class": "support_pool_evidence_suggested_but_not_audited_as_native_abundance",
        "candidate_pool_sources": [row["paper"] for row in candidate_rows],
        "method_support_sources": [row["paper"] for row in method_rows],
        "blocked_claims": [
            "native abundance",
            "recurrent native expression",
            "identity",
            "basin objecthood",
            "learning",
        ],
        "next_step": {
            "step_id": "51E",
            "title": "Support Pool Audit Design",
            "mode": "analysis_only",
            "purpose": (
                "Define a reusable audit design for support-pool availability using P30 object ladder terms: authored target, peak, body, "
                "peak/body union, active-null body, local null, carrier body, and background."
            ),
            "cuda_gate": (
                "No CUDA until the audit design states what counts as pool availability without optimizing a single proxy."
            ),
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51D - Existing-Evidence Carrier Support Pool Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Candidate pool sources: `{post['candidate_pool_sources']}`",
        f"- Method support sources: `{post['method_support_sources']}`",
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
    source = _load_json(args.source_51c_summary if args.source_51c_summary.is_absolute() else ROOT / args.source_51c_summary)
    rows = _paper_rows()
    post = _classify(rows)
    checks = {
        "source_51c_loaded": source.get("verdict") == "step51c_carrier_ecology_support_function_inventory_defined_non_promoting",
        "p24_to_p30_rows_present": {row["paper"] for row in rows} == {"P24", "P25", "P26", "P27", "P28", "P29", "P30"},
        "candidate_pool_source_exists": bool(post["candidate_pool_sources"]),
        "next_step_defined": post["next_step"]["step_id"] == "51E",
        "cuda_blocked": "No CUDA" in post["next_step"]["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51DExistingEvidenceCarrierSupportPoolAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51D",
        "phase_status": "completed_existing_evidence_carrier_support_pool_audit"
        if check_pass == len(checks)
        else "incomplete_existing_evidence_carrier_support_pool_audit",
        "promotion_status": "analysis_only_cross_paper_audit",
        "verdict": "step51d_support_pool_evidence_suggested_but_not_native_abundance_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51c_summary": _rel(args.source_51c_summary if args.source_51c_summary.is_absolute() else ROOT / args.source_51c_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "paper_rows": rows,
        "post_result_classification": post,
        "interpretation": (
            "P24-P30 contain strong method and vocabulary for support pools, and P29/P30 suggest carrier ecology as a candidate pool source. "
            "They do not yet audit native abundance support. Step 51E should design that audit before any CUDA."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "cross_paper_review_not_new_evidence": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
            "step50_closed": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51DExistingEvidenceCarrierSupportPoolAuditConfig",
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
                "overall_class": post["overall_class"],
                "candidate_pool_sources": post["candidate_pool_sources"],
                "next_step": post["next_step"]["step_id"],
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
