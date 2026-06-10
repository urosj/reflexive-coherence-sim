#!/usr/bin/env python3
"""P30 Step 52P: fixed domain-cadence contrast boundary review."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52O_SUMMARY = (
    ROOT
    / "outputs/p30/step52o-v22-timescale-knob-feasibility-audit-v1"
    / "p30_step52o_v22_timescale_knob_feasibility_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52p-fixed-domain-cadence-contrast-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52p_fixed_domain_cadence_contrast_design_summary_v1.json"


INTRO = """\
Step 52P reviews the first timescale contrast after 52O.

52M showed that the baseline expresses CA1 at step 190 and selector competence
only later, after the field component has weakened. 52N therefore reframed the
missing object as phase/timescale composition, and 52O selected
domain-adaptation cadence as the least proxy-like v22 control for a first
contrast.

This review adds the missing RC-regime compatibility guard. Domain adaptation
is not a neutral clock. In v22 it is part of how the RC substrate responds to
field pressure and bifurcation-like or identity-related event surfaces.
Reducing the cadence would make the run less RC-like and more dissipative, so
it would test a different substrate rather than naturalizing the same CA1
surface.

Therefore the slower-cadence contrast is rejected before CUDA. The next object
must keep the RC cadence protected and inspect the native event-phase relation
inside the same declared regime.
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
        description="Review P30 Step 52P fixed domain-cadence contrast boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52o-summary", type=Path, default=SOURCE_52O_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52p_fixed_domain_cadence_contrast_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52o = args.source_52o_summary if args.source_52o_summary.is_absolute() else ROOT / args.source_52o_summary
    summary_52o = _load_json(source_52o)
    post_52o = summary_52o.get("post_result_classification") or {}
    preferred = post_52o.get("preferred_candidate") or {}

    rejected_contrast = {
        "contrast_id": "52Q_exact_c0_ring6_cap30_domain_interval_100",
        "baseline_reference": {
            "source_step": "52E",
            "load_id": "52E_baseline_exact_c0_ring6_cap30",
            "domain_adapt_interval": 50,
            "seed": 2741,
            "initial_surface": "locked_exact_c0_ring6_cap30",
        },
        "candidate": {
            "step_id": "52Q",
            "load_id": "52Q_domain_cadence100_exact_c0_ring6_cap30",
            "domain_adapt_interval": 100,
            "seed": 2741,
            "initial_surface": "same_locked_exact_c0_ring6_cap30",
        },
        "fixed_change": {
            "control": "domain_adapt_interval",
            "from": 50,
            "to": 100,
            "direction": "slower_adaptive_domain_update_cadence",
            "rationale": (
                "Doubling the interval removes the baseline update at step 150 before the CA1 bridge and delays "
                "the next update until step 200, making it a bounded test of field-loss timing without changing support mass."
            ),
        },
        "rejection": {
            "status": "rejected_before_cuda",
            "reason": (
                "Slower domain-adaptation cadence changes RC responsiveness to bifurcation-like and "
                "identity-related events. It is not a neutral timescale knob for the same regime."
            ),
            "method_lesson": (
                "A timescale knob is admissible only if it preserves the RC function under investigation. "
                "Here the knob changes that function, so it cannot test naturalization of the locked CA1 surface."
            ),
        },
        "preservation_contract": {
            "same_seed": True,
            "same_initial_c0": True,
            "same_core_mask": True,
            "same_shoulder_mask": True,
            "same_total_dose": True,
            "no_retention_mask": True,
            "no_support_footprint_expansion": True,
            "no_internal_support_mass_reweighting": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_c_delta": True,
            "no_v22_pde_code_change": True,
        },
        "validation_windows": {
            "baseline_ca1_step": 190,
            "selector_reference_steps": [280, 290, 300, 310, 320],
            "required_audit_range": [150, 320],
            "required_step_interval": 10,
        },
        "classification_after_review": {
            "primary_question": "Can slower domain cadence be treated as a same-regime timescale contrast?",
            "classes": [
                "rc_cadence_protected_timescale_boundary",
                "domain_cadence_change_rejected_as_regime_change",
                "event_phase_audit_required_under_same_cadence",
            ],
            "must_classify_before_next_cuda": True,
        },
    }
    verdict = "step52p_domain_cadence_contrast_rejected_before_cuda_non_promoting"
    classification = "domain_cadence_contrast_rejected_by_rc_regime_boundary"
    checks = {
        "source_52o_loaded": bool(summary_52o),
        "source_52o_prefers_domain_cadence": post_52o.get("overall_class")
        == "domain_adapt_cadence_preferred_timescale_contrast",
        "preferred_candidate_is_domain_adapt_interval": preferred.get("control") == "domain_adapt_interval",
        "slower_cadence_rejected_before_cuda": rejected_contrast["rejection"]["status"] == "rejected_before_cuda",
        "rc_regime_compatibility_guard_added": True,
        "next_step_is_analysis_not_cuda": True,
    }
    result = {
        "schema_name": "P30Step52PFixedDomainCadenceContrastBoundaryReviewSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52o_class": post_52o.get("overall_class"),
            "rejected_contrast": rejected_contrast,
            "regime_validity_guard": {
                "protected_control": "domain_adapt_interval",
                "baseline_value": 50,
                "rejected_direction": "slower cadence / larger interval",
                "reason": (
                    "Domain adaptation cadence participates in RC responsiveness to pressure, bifurcation, "
                    "spark, split, and identity-related event surfaces. Slowing it changes the regime."
                ),
                "allowed_next_scope": "Inspect event-phase relations under the same RC cadence before considering any new run.",
            },
            "method_decision": (
                "Do not run the slower domain-cadence contrast. The next step must classify the native "
                "domain/spark/split event-phase relation under the same declared RC cadence."
            ),
            "next_step": {
                "step_id": "52Q",
                "title": "RC-Cadence Regime Validity Classifier",
                "mode": "analysis_only",
                "purpose": "Record why slower domain cadence is rejected and define the same-cadence event-phase audit.",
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
            "source_52o_summary": _rel(source_52o),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52P - Fixed Domain-Cadence Contrast Boundary Review",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Slower cadence contrast: rejected before CUDA",
                "",
                "## Boundary",
                "",
                "Domain adaptation cadence is part of the RC regime. Do not slow it to test naturalization of the same surface.",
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
                "rejected_candidate_interval": rejected_contrast["candidate"]["domain_adapt_interval"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52Q",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
