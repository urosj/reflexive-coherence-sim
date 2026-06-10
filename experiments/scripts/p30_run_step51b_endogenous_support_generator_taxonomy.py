#!/usr/bin/env python3
"""P30 Step 51B: define reusable endogenous support-generator classes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51A_SUMMARY = (
    ROOT
    / "outputs/p30/step51a-step49-50-foundational-gap-review-v1"
    / "p30_step51a_step49_50_foundational_gap_review_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51b-endogenous-support-generator-taxonomy-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51b_endogenous_support_generator_taxonomy_summary_v1.json"


INTRO = """\
Step 51B follows the Step 51A method reset.

The missing object is not another selector/focus proxy. It is an endogenous
support generator: a regime-native process that supplies the function a probe
or coupling layer had previously supplied from outside.

51B is a taxonomy step. It defines reusable candidate classes and rejects
routes that are only proxy optimization or direct support translation.

No CUDA should run in Step 51B.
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
        description="Define P30 Step 51B endogenous support-generator taxonomy.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51a-summary", type=Path, default=SOURCE_51A_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51b_endogenous_support_generator_taxonomy")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _taxonomy() -> list[dict[str, Any]]:
    return [
        {
            "class_id": "carrier_ecology_support_generator",
            "status": "primary_candidate_class",
            "support_function": (
                "Generate local support through native carrier-body, ghost/body, peak/body, or coherence-concentration ecology rather "
                "than through authored local C/polarity injection."
            ),
            "why_reusable": (
                "Carrier ecology appeared across P29/P30 as a general substrate behavior: coherence concentrates, migrates, leaves "
                "body/ghost structure, and competes with authored targets."
            ),
            "native_expression_requirement": [
                "support structure appears before the measured consequence",
                "support appears without local C/polarity probe",
                "support is not only a fixed authored target",
                "support is observable across more than one local geometry or source family",
            ],
            "proxy_risk": "mistaking peak/body metrics for the support-generating function itself",
            "next_question": "Can a declared regime naturally form support-bearing carrier objects before an event or perturbation?",
        },
        {
            "class_id": "regime_level_boundary_generator",
            "status": "primary_candidate_class",
            "support_function": (
                "Generate boundary/support through background coherence, envelope, homeostat/domain dynamics, and support-size conditions "
                "rather than through a local geometry tweak."
            ),
            "why_reusable": (
                "P30 showed that background, absolute mass, support size, envelope type, and carrier body matter. These are regime-level "
                "conditions, not just target edits."
            ),
            "native_expression_requirement": [
                "support function varies with declared regime rather than local target proxy",
                "same support class can appear in multiple source placements",
                "withdrawal or weakening of local support does not immediately erase the class",
            ],
            "proxy_risk": "turning the regime into another scalar sweep without identifying the support function",
            "next_question": "Which regime-level conditions make support generation abundant rather than hand-selected?",
        },
        {
            "class_id": "event_coupled_feedback_generator",
            "status": "conditional_candidate_class",
            "support_function": (
                "Use an event-coupled feedback layer to convert a policy-gated event into a PDE field difference."
            ),
            "why_reusable": (
                "Step 48/49 separated event telemetry, post-split difference, and geometric consequence. Feedback can create difference, "
                "but it remains a coupling layer unless the regime learns to generate equivalent support."
            ),
            "native_expression_requirement": [
                "feedback consequence is localized or interpretable, not only broad signed body response",
                "the same function is later expressed with less explicit feedback support",
                "controls are not competitive",
            ],
            "proxy_risk": "mistaking explicit policy/coupling effect for native PDE-RC support generation",
            "next_question": "Can feedback be used only as an interrogation bridge, then withdrawn or replaced by native carrier/regime structure?",
        },
        {
            "class_id": "near_critical_runtime_amplification_surface",
            "status": "diagnostic_only",
            "support_function": (
                "Reveal that a surface is close enough to a bifurcation boundary that runtime stratum changes qualitative class."
            ),
            "why_reusable": "This is a general diagnostic class, but not a generator class.",
            "native_expression_requirement": [
                "not eligible for native promotion",
                "use only to locate sensitivity and design for margin",
            ],
            "proxy_risk": "trying to make a hardware-sensitive row portable instead of treating it as a diagnostic surface",
            "next_question": "What margin or abundance would move the phenomenon away from the numerical cliff?",
        },
        {
            "class_id": "direct_probe_support_translation",
            "status": "rejected_as_generator_class",
            "support_function": (
                "Translate the externally supplied probe support directly into local authored geometry or local C/polarity support."
            ),
            "why_reusable": "It is reusable only as a failure mode: support translation is not naturalization.",
            "native_expression_requirement": [
                "not applicable unless support is withdrawn or replaced by an endogenous process",
            ],
            "proxy_risk": "maximal; this is the proxy-localization trap itself",
            "next_question": "Which endogenous process supplies the same function without direct translation?",
        },
    ]


def _classify_taxonomy(rows: list[dict[str, Any]]) -> dict[str, Any]:
    primary = [row["class_id"] for row in rows if row["status"] == "primary_candidate_class"]
    conditional = [row["class_id"] for row in rows if row["status"] == "conditional_candidate_class"]
    diagnostic = [row["class_id"] for row in rows if row["status"] == "diagnostic_only"]
    rejected = [row["class_id"] for row in rows if row["status"] == "rejected_as_generator_class"]
    return {
        "overall_class": "endogenous_support_generator_taxonomy_defined",
        "primary_candidate_classes": primary,
        "conditional_candidate_classes": conditional,
        "diagnostic_only_classes": diagnostic,
        "rejected_generator_classes": rejected,
        "preferred_next_class": "carrier_ecology_support_generator",
        "why_preferred": (
            "It is the broadest reusable class already supported by P29/P30 observations and least tied to Step 50's selector proxy."
        ),
        "next_step": {
            "step_id": "51C",
            "title": "Carrier-Ecology Support Function Inventory",
            "mode": "analysis_only_first",
            "purpose": (
                "Inventory existing P29/P30 observations for native carrier objects that supplied localization, contrast, or support "
                "without explicit probe support."
            ),
            "cuda_gate": (
                "No CUDA until 51C identifies a support function and a minimal discriminant that is not a proxy-optimization target."
            ),
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51B - Endogenous Support Generator Taxonomy",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Primary Candidate Classes",
        "",
        *[f"- `{item}`" for item in post["primary_candidate_classes"]],
        "",
        "## Preferred Next Class",
        "",
        f"`{post['preferred_next_class']}`",
        "",
        post["why_preferred"],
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
    source = _load_json(args.source_51a_summary if args.source_51a_summary.is_absolute() else ROOT / args.source_51a_summary)
    rows = _taxonomy()
    post = _classify_taxonomy(rows)
    checks = {
        "source_51a_loaded": source.get("verdict") == "step51a_endogenous_support_generator_gap_classified_non_promoting",
        "primary_candidate_exists": len(post["primary_candidate_classes"]) > 0,
        "rejected_direct_probe_translation": "direct_probe_support_translation" in post["rejected_generator_classes"],
        "next_step_defined": post["next_step"]["step_id"] == "51C",
        "cuda_blocked": "No CUDA" in post["next_step"]["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51BEndogenousSupportGeneratorTaxonomySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51B",
        "phase_status": "completed_endogenous_support_generator_taxonomy"
        if check_pass == len(checks)
        else "incomplete_endogenous_support_generator_taxonomy",
        "promotion_status": "analysis_only_generator_taxonomy",
        "verdict": "step51b_endogenous_support_generator_taxonomy_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51a_summary": _rel(args.source_51a_summary if args.source_51a_summary.is_absolute() else ROOT / args.source_51a_summary)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "taxonomy_rows": rows,
        "post_result_classification": post,
        "interpretation": (
            "Step 51B defines generator classes rather than proxy targets. The most reusable next object is carrier ecology as a "
            "support generator, because it asks whether the regime naturally forms support-bearing carrier objects before event or "
            "perturbation, instead of tuning selector/focus metrics."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "taxonomy_not_evidence": True,
            "no_native_generator_claim": True,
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
            "schema_name": "P30Step51BEndogenousSupportGeneratorTaxonomyConfig",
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
                "preferred_next_class": post["preferred_next_class"],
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
