#!/usr/bin/env python3
"""P30 Step 52L: CA1 dynamic surface invariant decomposition."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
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
SOURCE_52I_SUMMARY = (
    ROOT
    / "outputs/p30/step52i-surface-preserving-selector-resolution-design-v1"
    / "p30_step52i_surface_preserving_selector_resolution_design_summary.json"
)
SOURCE_52J_SUMMARY = (
    ROOT
    / "outputs/p30/step52j-surface-preserving-selector-resolution-contrast-v1"
    / "p30_step52j_surface_preserving_selector_resolution_contrast_summary.json"
)
SOURCE_52K_SUMMARY = (
    ROOT
    / "outputs/p30/step52k-selector-resolution-contrast-classifier-v1"
    / "p30_step52k_selector_resolution_contrast_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52l-ca1-dynamic-surface-invariant-decomposition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52l_ca1_dynamic_surface_invariant_decomposition_summary_v1.json"


INTRO = """\
Step 52L decomposes the CA1 dynamic surface after two rejected generator
classes.

52E showed that broad body retention ejects the surface into early
field-rich/selector-weak rows. 52J showed that preserving the static support
mask is still not enough: a core-to-shoulder mass reweighting erased the
classified prepare surface. Therefore CA1 is not just a mask geometry and not
just a field-support amount. It is a coupled dynamic relation.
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
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decompose P30 Step 52 CA1 dynamic surface invariants.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52f-summary", type=Path, default=SOURCE_52F_SUMMARY)
    parser.add_argument("--source-52i-summary", type=Path, default=SOURCE_52I_SUMMARY)
    parser.add_argument("--source-52j-summary", type=Path, default=SOURCE_52J_SUMMARY)
    parser.add_argument("--source-52k-summary", type=Path, default=SOURCE_52K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52l_ca1_dynamic_surface_invariant_decomposition")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52f = args.source_52f_summary if args.source_52f_summary.is_absolute() else ROOT / args.source_52f_summary
    source_52i = args.source_52i_summary if args.source_52i_summary.is_absolute() else ROOT / args.source_52i_summary
    source_52j = args.source_52j_summary if args.source_52j_summary.is_absolute() else ROOT / args.source_52j_summary
    source_52k = args.source_52k_summary if args.source_52k_summary.is_absolute() else ROOT / args.source_52k_summary
    summary_52e = _load_json(source_52e)
    summary_52f = _load_json(source_52f)
    summary_52i = _load_json(source_52i)
    summary_52j = _load_json(source_52j)
    summary_52k = _load_json(source_52k)

    ca1_state = (summary_52i.get("post_result_classification") or {}).get("ca1_bridge_state") or {}
    contrast = (summary_52i.get("post_result_classification") or {}).get("contrast") or {}
    invariants = [
        {
            "invariant_id": "I0_static_support_footprint",
            "status_after_52e": "violated_by_added_retention_body",
            "status_after_52j": "preserved",
            "lesson": "The exact support footprint matters, but preserving it is not sufficient.",
        },
        {
            "invariant_id": "I1_mass_distribution_within_surface",
            "status_after_52e": "violated_by_core_reduction_plus_retention_addition",
            "status_after_52j": "violated_by_core_to_shoulder_reweighting",
            "lesson": "CA1 depends on internal mass distribution, not merely total mass or mask support.",
        },
        {
            "invariant_id": "I2_no_broad_body_support",
            "status_after_52e": "violated",
            "status_after_52j": "preserved",
            "lesson": "Broad support creates early field-rich selector-weak ejection rather than bridge preservation.",
        },
        {
            "invariant_id": "I3_temporal_maturation_phase",
            "status_after_52e": "ejected_to_steps_1_10",
            "status_after_52j": "classified_prepare_surface_absent",
            "lesson": "The bridge is a temporal relation around step 190, not an arbitrary static object.",
        },
        {
            "invariant_id": "I4_seedable_prepare_surface",
            "status_after_52e": "baseline_has_seedable_ca1_reference",
            "status_after_52j": "candidate_count_zero",
            "lesson": "Semantic event telemetry alone is not the CA1 surface; seedable prepare records must survive.",
        },
    ]
    verdict = "step52l_ca1_dynamic_surface_invariants_defined_non_promoting"
    classification = "ca1_dynamic_surface_invariants_defined"
    checks = {
        "source_52e_loaded": bool(summary_52e),
        "source_52f_loaded": bool(summary_52f),
        "source_52i_loaded": bool(summary_52i),
        "source_52j_loaded": bool(summary_52j),
        "source_52k_loaded": bool(summary_52k),
        "invariants_defined": len(invariants) == 5,
    }
    result = {
        "schema_name": "P30Step52LCA1DynamicSurfaceInvariantDecompositionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "ca1_bridge_reference": ca1_state,
            "rejected_generator_classes": [
                {
                    "step": "52E/52F",
                    "generator": "broad_body_retention",
                    "class": (summary_52f.get("post_result_classification") or {}).get("overall_class"),
                },
                {
                    "step": "52J/52K",
                    "generator": "core_to_existing_shoulder_reweighting",
                    "class": (summary_52k.get("post_result_classification") or {}).get("overall_class"),
                },
            ],
            "static_contrast_contract": contrast.get("static_surface_preservation_contract"),
            "ca1_dynamic_surface_invariants": invariants,
            "method_decision": (
                "Do not run another support-addition or mass-reweighting contrast yet. The next useful object is the "
                "native baseline transition from CA1 at step 190 to selector competence at step 280."
            ),
            "next_step": {
                "step_id": "52M",
                "title": "Native CA1-to-Selector Maturation Path Audit",
                "mode": "analysis_only_existing_baseline",
                "purpose": "Observe the locked baseline transition before designing another generator.",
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
            "source_52e_summary": _rel(source_52e),
            "source_52f_summary": _rel(source_52f),
            "source_52i_summary": _rel(source_52i),
            "source_52j_summary": _rel(source_52j),
            "source_52k_summary": _rel(source_52k),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52L - CA1 Dynamic Surface Invariant Decomposition",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "",
                "## Interpretation",
                "",
                "CA1 is a coupled support-footprint, mass-distribution, temporal-phase, and seedable-prepare relation.",
                "",
                "## Next",
                "",
                "52M - Native CA1-to-Selector Maturation Path Audit",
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
                "invariant_count": len(invariants),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52M",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
