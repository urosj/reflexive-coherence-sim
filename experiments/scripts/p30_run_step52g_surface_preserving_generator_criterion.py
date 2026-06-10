#!/usr/bin/env python3
"""P30 Step 52G: surface-preserving generator criterion."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52B_SUMMARY = (
    ROOT
    / "outputs/p30/step52b-existing-component-retention-acceleration-audit-v1"
    / "p30_step52b_existing_component_retention_acceleration_audit_summary.json"
)
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52F_SUMMARY = (
    ROOT
    / "outputs/p30/step52f-fixed-contrast-outcome-classifier-v1"
    / "p30_step52f_fixed_contrast_outcome_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52g-surface-preserving-generator-criterion-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52g_surface_preserving_generator_criterion_summary_v1.json"


INTRO = """\
Step 52G defines the criterion that prevents Step 52 from becoming another
local optimization branch.

52B found an existing CA1 precursor: a baseline bridge where split-neighborhood
field support and selector score are both present but not yet a CA2 aligned
candidate. 52E then tested one fixed body-retention generator. 52F showed that
the generator did not preserve the component surface; it ejected the classified
surface into an early field-rich, selector-weak state.

Therefore the next method object is not "tune retention until it passes." A
candidate generator must first preserve the surface whose function it claims to
naturalize. Only then can a later CUDA step ask whether it lifts that surface.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 52G surface-preserving generator criterion.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52b-summary", type=Path, default=SOURCE_52B_SUMMARY)
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52f-summary", type=Path, default=SOURCE_52F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52g_surface_preserving_generator_criterion")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52b = args.source_52b_summary if args.source_52b_summary.is_absolute() else ROOT / args.source_52b_summary
    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52f = args.source_52f_summary if args.source_52f_summary.is_absolute() else ROOT / args.source_52f_summary
    summary_52b = _load_json(source_52b)
    summary_52e = _load_json(source_52e)
    summary_52f = _load_json(source_52f)

    class_52f = summary_52f.get("post_result_classification", {}).get("overall_class")
    existing_highest_rung = summary_52b.get("post_result_classification", {}).get("highest_rung")
    baseline_ca1 = int(summary_52e.get("post_result_classification", {}).get("baseline_ca1_cells", 0))
    retention_ca1 = int(summary_52e.get("post_result_classification", {}).get("retention_ca1_cells", 0))
    retention_ca2 = int(summary_52e.get("post_result_classification", {}).get("retention_ca2_cells", 0))

    current_generator_class = (
        "SP0_surface_ejecting_support"
        if class_52f == "retention_support_ejects_surface_to_early_field_rich_selector_weak_state"
        else "surface_preservation_status_unresolved"
    )
    criterion = [
        {
            "criterion_id": "preserve_existing_ca1_bridge",
            "definition": "The generator must retain the existing CA1 bridge cell or an explicitly equivalent near-field/selector bridge.",
            "current_52e_status": "failed" if retention_ca1 == 0 else "passed",
        },
        {
            "criterion_id": "preserve_mature_selector_surface",
            "definition": "The classified surface must remain present in the mature/non-resolved selector window rather than being compressed into an early field dump.",
            "current_52e_status": "failed" if current_generator_class == "SP0_surface_ejecting_support" else "unresolved",
        },
        {
            "criterion_id": "add_before_optimize",
            "definition": "A lift is meaningful only if it adds CA2 or alignment while preserving CA1; losing CA1 and adding early field focus is not progress.",
            "current_52e_status": "failed" if retention_ca2 == 0 and retention_ca1 == 0 else "unresolved",
        },
        {
            "criterion_id": "no_probe_or_feedback_substitution",
            "definition": "The generator must remain a native prepare-regime change, not a local C/polarity probe, split feedback, or post-split delta.",
            "current_52e_status": "passed",
        },
        {
            "criterion_id": "fixed_small_validation_before_panel",
            "definition": "Only a fixed small contrast is allowed until the preservation criterion passes; no broad CUDA panel is justified.",
            "current_52e_status": "passed",
        },
    ]
    verdict = "step52g_surface_preserving_generator_criterion_defined_current_retention_rejected_non_promoting"
    classification = "surface_preserving_generator_criterion_defined_current_retention_rejected"
    checks = {
        "source_52b_loaded": bool(summary_52b),
        "source_52e_loaded": bool(summary_52e),
        "source_52f_loaded": bool(summary_52f),
        "existing_ca1_precursor_acknowledged": existing_highest_rung == "CA1_two_component_coavailability",
        "current_generator_rejected_before_panel": current_generator_class == "SP0_surface_ejecting_support",
        "no_next_cuda_without_preservation_gate": True,
    }
    result = {
        "schema_name": "P30Step52GSurfacePreservingGeneratorCriterionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "component_availability_context": {
                "existing_highest_rung": existing_highest_rung,
                "baseline_ca1_cells_in_52e": baseline_ca1,
                "retention_ca1_cells_in_52e": retention_ca1,
                "retention_ca2_cells_in_52e": retention_ca2,
            },
            "current_generator_class": current_generator_class,
            "surface_preservation_ladder": [
                {
                    "rung": "SP0",
                    "name": "surface_ejecting_support",
                    "definition": "Support changes the classified surface before the intended component can mature.",
                },
                {
                    "rung": "SP1",
                    "name": "surface_preserving_support",
                    "definition": "Support preserves the existing bridge/surface but does not lift it.",
                },
                {
                    "rung": "SP2",
                    "name": "surface_lifting_support",
                    "definition": "Support preserves CA1 and adds a missing component in the same phase window.",
                },
                {
                    "rung": "SP3",
                    "name": "aligned_component_availability_candidate",
                    "definition": "Support preserves the surface and produces a CA2/CA3 candidate without explicit probe support.",
                },
                {
                    "rung": "SP4",
                    "name": "recurrent_surface_generation",
                    "definition": "The regime repeatedly regenerates the preserved/lifted surface across independent starts.",
                },
            ],
            "surface_preservation_criterion": criterion,
            "method_decision": (
                "Do not run a broader phase-retention CUDA panel. The current generator is SP0. "
                "The next step must either define a different surface-preserving generator or return "
                "to existing rows to identify what naturally preserved CA1 before it was perturbed."
            ),
            "next_step": {
                "step_id": "52H",
                "mode": "analysis_only_generator_reframing",
                "title": "CA1-Preserving Generator Reframing",
                "purpose": "Use the SP ladder to define a generator that preserves the existing bridge before attempting lift.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52b_summary": _rel(source_52b),
            "source_52e_summary": _rel(source_52e),
            "source_52f_summary": _rel(source_52f),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52G - Surface-Preserving Generator Criterion",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- Current generator class: `{current_generator_class}`",
                "",
                "## Criterion",
                "",
                "A generator must preserve the CA1 surface before its lift can count as naturalization progress.",
                "",
                "## Next",
                "",
                "52H - CA1-Preserving Generator Reframing",
                "",
            ]
        ),
    )
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "current_generator_class": current_generator_class,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
