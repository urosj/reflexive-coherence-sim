#!/usr/bin/env python3
"""P30 Step 52N: timescale-preserving generator design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52M_SUMMARY = (
    ROOT
    / "outputs/p30/step52m-native-ca1-to-selector-maturation-path-audit-v1"
    / "p30_step52m_native_ca1_to_selector_maturation_path_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52n-timescale-preserving-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52n_timescale_preserving_generator_design_summary_v1.json"


INTRO = """\
Step 52N defines the next generator class after the native CA1-to-selector
path audit.

52M showed that the locked baseline already expresses both parts, but not at
the same time: CA1 appears at step 190 and selector competence appears from
step 280 onward after field support has decayed. The next generator should not
add support mass or reweight the CA1 surface. It should target phase/timescale
composition while preserving the baseline initial support.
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
        description="Define P30 Step 52N timescale-preserving generator design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52m-summary", type=Path, default=SOURCE_52M_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52n_timescale_preserving_generator_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52m = args.source_52m_summary if args.source_52m_summary.is_absolute() else ROOT / args.source_52m_summary
    summary_52m = _load_json(source_52m)
    post_52m = summary_52m.get("post_result_classification") or {}
    design_ladder = [
        {
            "rung": "T0",
            "name": "observed_phase_split",
            "definition": "CA1 and selector competence both appear, but at different phases.",
            "current_status": "observed",
        },
        {
            "rung": "T1",
            "name": "initial_surface_preserved",
            "definition": "The baseline C0/support surface is not changed.",
            "current_status": "required_for_next_design",
        },
        {
            "rung": "T2",
            "name": "field_loss_slowed_without_support_mass",
            "definition": "Field/near support remains available into the selector-competent phase without adding or reweighting support mass.",
            "current_status": "candidate_generator_function",
        },
        {
            "rung": "T3",
            "name": "selector_maturation_advanced_without_support_mass",
            "definition": "Selector competence appears earlier while the CA1 bridge still exists, without perturbing the CA1 support surface.",
            "current_status": "candidate_generator_function",
        },
        {
            "rung": "T4",
            "name": "phase_overlap_candidate",
            "definition": "CA1 field/bridge support and selector competence overlap in the same native run.",
            "current_status": "future_validation_target",
        },
        {
            "rung": "T5",
            "name": "recurrent_phase_overlap_pool",
            "definition": "The overlap appears recurrently across seeds or declared equivalent starts.",
            "current_status": "deferred",
        },
    ]
    candidate_design = {
        "design_id": "baseline_initial_surface_timescale_contrast",
        "allowed_changes": [
            "declared regime-level timescale parameter only",
            "no initial C0 geometry change",
            "no support mass addition",
            "no core-to-shoulder reweighting",
            "no local C/polarity probe",
            "no split feedback",
            "no post-split C delta",
        ],
        "forbidden_changes": [
            "broad body retention",
            "support-footprint expansion",
            "internal support mass reweighting",
            "geometry panel",
            "multi-row tuning sweep",
        ],
        "next_required_analysis": (
            "Identify which v22-exposed regime knobs count as declared timescale changes rather than geometry/support perturbations."
        ),
    }
    verdict = "step52n_timescale_preserving_generator_design_defined_non_promoting"
    classification = "timescale_preserving_generator_design_defined"
    checks = {
        "source_52m_loaded": bool(summary_52m),
        "temporal_mismatch_source_confirmed": post_52m.get("overall_class") == "native_ca1_to_selector_temporal_mismatch",
        "no_support_mass_generator_allowed_next": True,
        "initial_surface_preservation_required": True,
        "timescale_ladder_defined": len(design_ladder) == 6,
        "next_step_analysis_only": True,
    }
    result = {
        "schema_name": "P30Step52NTimescalePreservingGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52m_class": post_52m.get("overall_class"),
            "ca1_bridge_steps": post_52m.get("ca1_bridge_steps"),
            "selector_competent_steps": post_52m.get("selector_competent_steps"),
            "timescale_generator_ladder": design_ladder,
            "candidate_design": candidate_design,
            "method_decision": (
                "The Step 52 arc should pause CUDA until an analysis-only feasibility audit identifies a legitimate "
                "v22 regime/timescale contrast. The next contrast must preserve the baseline initial surface."
            ),
            "next_step": {
                "step_id": "52O",
                "title": "v22 Timescale Knob Feasibility Audit",
                "mode": "analysis_only",
                "purpose": "Classify which existing v22 controls can test phase/timescale composition without becoming support-mass search.",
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
            "source_52m_summary": _rel(source_52m),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52N - Timescale-Preserving Generator Design",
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
                "The next generator should target phase/timescale composition while preserving the baseline initial support surface.",
                "",
                "## Next",
                "",
                "52O - v22 Timescale Knob Feasibility Audit",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52O",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
