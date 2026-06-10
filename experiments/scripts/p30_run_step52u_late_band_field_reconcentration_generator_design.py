#!/usr/bin/env python3
"""P30 Step 52U: late-band field re-concentration generator design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52T_SUMMARY = (
    ROOT
    / "outputs/p30/step52t-late-band-ca1-reformation-precursor-audit-v1"
    / "p30_step52t_late_band_ca1_reformation_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52u-late-band-field-reconcentration-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52u_late_band_field_reconcentration_generator_design_summary_v1.json"


INTRO = """\
Step 52U defines the late-band field re-concentration generator question.

52T showed that the late selector band is not field-empty: it carries a
stable subthreshold field residual while selector competence is already native.
The next move must not become "raise field_focus_fraction until it passes."
The reusable pattern is whether a protected same-cadence regime can reform the
field/near bridge function after an internal event-band transition.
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
        description="Define Step 52U late-band field re-concentration generator.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52t-summary", type=Path, default=SOURCE_52T_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52u_late_band_field_reconcentration_generator_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52t = args.source_52t_summary if args.source_52t_summary.is_absolute() else ROOT / args.source_52t_summary
    summary_52t = _load_json(source_52t)
    post_52t = summary_52t.get("post_result_classification") or {}
    generator_ladder = [
        {
            "rung": "R0",
            "name": "late_residual_only",
            "status": "observed",
            "definition": "Late selector band contains subthreshold field residual but no CA1-like bridge.",
        },
        {
            "rung": "R1",
            "name": "localized_residual_carrier",
            "status": "next_analysis_target",
            "definition": "Residual is spatially localized to the relevant support/near field rather than diffuse background.",
        },
        {
            "rung": "R2",
            "name": "transport_aligned_residual",
            "status": "next_analysis_target",
            "definition": "Flux/gradient structure around the residual points toward re-concentration instead of simple leakage.",
        },
        {
            "rung": "R3",
            "name": "event_band_reconcentration_precursor",
            "status": "future",
            "definition": "A same-cadence event phase shows residual localization strengthening after the protected domain update.",
        },
        {
            "rung": "R4",
            "name": "late_band_ca1_reformation_candidate",
            "status": "future",
            "definition": "A CA1-like bridge reforms inside the late selector band without support mass or cadence changes.",
        },
    ]
    candidate_surfaces = [
        {
            "surface_id": "support_mask_localization",
            "question": "Is late residual still concentrated in or near the locked support surface?",
            "use": "distinguish localized carrier residual from diffuse background decay",
        },
        {
            "surface_id": "near_ring_transport_alignment",
            "question": "Does J/gradC in the near ring point inward, outward, or tangential relative to the support object?",
            "use": "distinguish re-concentration precursor from residual leakage",
        },
        {
            "surface_id": "domain_update_phase_relation",
            "question": "Does residual localization change after the protected 250/300 domain updates?",
            "use": "test event-band reformation under same cadence",
        },
    ]
    verdict = "step52u_late_band_field_reconcentration_generator_defined_non_promoting"
    classification = "late_band_field_reconcentration_generator_defined"
    checks = {
        "source_52t_loaded": bool(summary_52t),
        "source_52t_late_residual_confirmed": post_52t.get("overall_class")
        == "late_selector_band_subthreshold_field_bridge_residual",
        "no_scalar_lift_target": True,
        "reconcentration_ladder_defined": len(generator_ladder) == 5,
        "read_only_field_audit_next": True,
        "no_cuda_allowed_next": True,
    }
    result = {
        "schema_name": "P30Step52ULateBandFieldReconcentrationGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52t_class": post_52t.get("overall_class"),
            "generator_ladder": generator_ladder,
            "candidate_surfaces": candidate_surfaces,
            "method_decision": (
                "Before any generator run, audit existing fields to classify whether the late residual is localized, "
                "transport-aligned, or merely diffuse decay. Do not optimize the field-focus scalar directly."
            ),
            "next_step": {
                "step_id": "52V",
                "title": "Late-Band Residual Localization and Transport Audit",
                "mode": "analysis_only_existing_fields",
                "purpose": "Classify the late residual as diffuse, localized, or transport-aligned using existing C/J/gradC fields.",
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
            "source_52t_summary": _rel(source_52t),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52U - Late-Band Field Re-Concentration Generator Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Next: 52V read-only residual localization and transport audit",
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52V",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
