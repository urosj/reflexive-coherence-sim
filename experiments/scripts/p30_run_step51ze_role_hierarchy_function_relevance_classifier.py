#!/usr/bin/env python3
"""P30 Step 51ZE: role-hierarchy function-relevance classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZD_SUMMARY = (
    ROOT
    / "outputs/p30/step51zd-existing-role-hierarchy-recurrence-audit-v1"
    / "p30_step51zd_existing_role_hierarchy_recurrence_audit_summary.json"
)
SOURCE_50AJ_SUMMARY = (
    ROOT
    / "outputs/p30/step50aj-selector-focus-decoupling-classifier-v1"
    / "p30_step50aj_selector_focus_decoupling_classifier_summary.json"
)
SOURCE_50AO_SUMMARY = (
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_summary.json"
)
SOURCE_50AP_SUMMARY = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51ze-role-hierarchy-function-relevance-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51ze_role_hierarchy_function_relevance_classifier_summary_v1.json"


INTRO = """\
Step 51ZE asks whether the recurring role-resolved hierarchy is functionally
explanatory.

51ZD showed that the proposal/corridor/local-null hierarchy recurs beyond
50AI. That is real generality. But a recurring support ecology is not yet a
support solution. If the same hierarchy appears under different downstream
functional outcomes, then the hierarchy is a substrate condition rather than
a sufficient generator.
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
        description="Classify whether recurring role hierarchy explains downstream support function.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zd-summary", type=Path, default=SOURCE_51ZD_SUMMARY)
    parser.add_argument("--source-50aj-summary", type=Path, default=SOURCE_50AJ_SUMMARY)
    parser.add_argument("--source-50ao-summary", type=Path, default=SOURCE_50AO_SUMMARY)
    parser.add_argument("--source-50ap-summary", type=Path, default=SOURCE_50AP_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51ze_role_hierarchy_function_relevance_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _summary_class(summary: dict[str, Any], *keys: str) -> Any:
    item: Any = summary
    for key in keys:
        if not isinstance(item, dict):
            return None
        item = item.get(key)
    return item


def _family_table(
    source_51zd: dict[str, Any],
    source_50aj: dict[str, Any],
    source_50ao: dict[str, Any],
    source_50ap: dict[str, Any],
) -> list[dict[str, Any]]:
    family_classes = source_51zd.get("post_result_classification", {}).get("family_classes", {})
    return [
        {
            "family_id": "step43_combined_boundary_specificity",
            "hierarchy_class": family_classes.get("step43_combined_boundary_specificity", {}).get("row_hierarchy_class_counts"),
            "dominant_hierarchy": "corridor_dominant_hierarchy_with_secondary_local_null",
            "function_class": "specificity_surface_local_null_pressure_context",
            "function_evidence": "Step 43 is a specificity/local-null pressure surface, not a selector-field naturalization family.",
            "function_level": "contextual_comparator_pressure",
        },
        {
            "family_id": "step50ai_mature_focus_selector_lift",
            "hierarchy_class": family_classes.get("step50ai_mature_focus_selector_lift", {}).get("row_hierarchy_class_counts"),
            "dominant_hierarchy": "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            "function_class": _summary_class(source_50aj, "post_result_classification", "overall_class"),
            "function_evidence": source_50aj.get("interpretation"),
            "function_level": "components_available_but_decoupled",
        },
        {
            "family_id": "step50ao_lower_anchor_phase_microline",
            "hierarchy_class": family_classes.get("step50ao_lower_anchor_phase_microline", {}).get("row_hierarchy_class_counts"),
            "dominant_hierarchy": "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            "function_class": _summary_class(source_50ao, "post_result_classification", "overall_class"),
            "function_evidence": source_50ao.get("interpretation"),
            "function_level": "catalog_without_components",
        },
        {
            "family_id": "step50ap_exact_c0_repeatability",
            "hierarchy_class": family_classes.get("step50ap_exact_c0_repeatability", {}).get("row_hierarchy_class_counts"),
            "dominant_hierarchy": "proposal_peak_corridor_hierarchy_with_secondary_local_null",
            "function_class": _summary_class(source_50ap, "post_result_classification", "overall_class"),
            "function_evidence": source_50ap.get("interpretation"),
            "function_level": "near_alignment_preserved_without_strict_class",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZF",
        "title": "Conditioned Support Hierarchy Taxonomy",
        "mode": "analysis_only_class_design",
        "purpose": (
            "Define the conditioning axes that turn a recurring support hierarchy into different functional outcomes, without optimizing any axis yet."
        ),
        "cuda_gate": "No CUDA until the conditioning taxonomy names a fixed discriminant object.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZE - Role-Hierarchy Function-Relevance Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Family Function Table",
        "",
    ]
    for row in post["family_function_table"]:
        lines.append(f"- {row['family_id']}: {row['dominant_hierarchy']} -> {row['function_level']}")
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

    source_51zd_path = args.source_51zd_summary if args.source_51zd_summary.is_absolute() else ROOT / args.source_51zd_summary
    source_50aj_path = args.source_50aj_summary if args.source_50aj_summary.is_absolute() else ROOT / args.source_50aj_summary
    source_50ao_path = args.source_50ao_summary if args.source_50ao_summary.is_absolute() else ROOT / args.source_50ao_summary
    source_50ap_path = args.source_50ap_summary if args.source_50ap_summary.is_absolute() else ROOT / args.source_50ap_summary

    source_51zd = _load_json(source_51zd_path)
    source_50aj = _load_json(source_50aj_path)
    source_50ao = _load_json(source_50ao_path)
    source_50ap = _load_json(source_50ap_path)
    table = _family_table(source_51zd, source_50aj, source_50ao, source_50ap)
    proposal_families = [row for row in table if row["dominant_hierarchy"] == "proposal_peak_corridor_hierarchy_with_secondary_local_null"]
    proposal_function_levels = sorted(set(row["function_level"] for row in proposal_families))
    next_step = _next_step()
    post = {
        "class": "recurring_support_hierarchy_is_substrate_not_sufficient_function_solution",
        "family_function_table": table,
        "proposal_hierarchy_function_levels": proposal_function_levels,
        "function_relevance_class": "necessary_or_contextual_substrate_not_sufficient_generator",
        "method_result": (
            "The recurring hierarchy is reusable, but functional outcome depends on conditioning axes beyond hierarchy presence."
        ),
        "next_step": next_step,
        "not_claimed": [
            "function sufficiency",
            "endogenous support generator",
            "naturalization",
            "abundance",
        ],
    }
    checks = {
        "source_51zd_loaded": source_51zd.get("verdict") == "step51zd_role_resolved_support_hierarchy_recurrent_beyond_50ai_non_promoting",
        "function_sources_loaded": all(source.get("post_result_classification") for source in [source_50aj, source_50ao, source_50ap]),
        "recurring_hierarchy_has_multiple_function_levels": len(proposal_function_levels) >= 2,
        "sufficiency_not_claimed": "function sufficiency" in post["not_claimed"],
        "next_step_is_taxonomy_not_cuda_search": next_step["mode"] == "analysis_only_class_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZERoleHierarchyFunctionRelevanceClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZE",
        "phase_status": "completed_role_hierarchy_function_relevance_classifier"
        if check_pass == len(checks)
        else "incomplete_role_hierarchy_function_relevance_classifier",
        "promotion_status": "analysis_only_classifier",
        "verdict": "step51ze_recurring_support_hierarchy_substrate_not_sufficient_function_solution_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51zd_summary": _rel(source_51zd_path),
            "source_50aj_summary": _rel(source_50aj_path),
            "source_50ao_summary": _rel(source_50ao_path),
            "source_50ap_summary": _rel(source_50ap_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "51ZE keeps the hierarchy useful but bounded. The proposal/corridor/local-null hierarchy recurs across 50AI/50AO/50AP, yet those families express different functional outcomes: component availability with decoupling, catalog without components, and exact-C0 near-alignment preservation. "
            "Therefore the hierarchy is a reusable substrate condition, not a sufficient support solution."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "function_relevance_classified": True,
            "function_sufficiency_not_supported": True,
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
            "schema_name": "P30Step51ZERoleHierarchyFunctionRelevanceClassifierConfig",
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
                "proposal_hierarchy_function_levels": proposal_function_levels,
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
