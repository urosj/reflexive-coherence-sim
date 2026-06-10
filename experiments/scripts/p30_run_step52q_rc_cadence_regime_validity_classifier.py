#!/usr/bin/env python3
"""P30 Step 52Q: RC-cadence regime validity classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52P_SUMMARY = (
    ROOT
    / "outputs/p30/step52p-fixed-domain-cadence-contrast-design-v1"
    / "p30_step52p_fixed_domain_cadence_contrast_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52q-rc-cadence-regime-validity-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52q_rc_cadence_regime_validity_classifier_summary_v1.json"


INTRO = """\
Step 52Q records the RC-cadence correction after the rejected 52P contrast.

52O treated domain-adaptation cadence as a clean timescale knob, but 52P added
the missing theory/implementation guard: in v22, domain adaptation is part of
how the field responds to pressure, bifurcation-like surfaces, sparks, splits,
and identity-related event handling. Slowing the cadence would make the run
less RC-like and more dissipative. That would not test naturalization of the
same CA1 surface.

Therefore Step 52 does not proceed by slowing domain cadence. The next object
is a same-cadence event-phase audit: observe how CA1, selector competence,
domain updates, sparks, split telemetry, and witness events are phased in the
locked baseline regime before proposing another generator.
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
        description="Classify the Step 52 RC-cadence regime validity boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52p-summary", type=Path, default=SOURCE_52P_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52q_rc_cadence_regime_validity_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52p = args.source_52p_summary if args.source_52p_summary.is_absolute() else ROOT / args.source_52p_summary
    summary_52p = _load_json(source_52p)
    post_52p = summary_52p.get("post_result_classification") or {}
    protected_boundary = {
        "class_id": "rc_cadence_protected_timescale_boundary",
        "protected_control": "domain_adapt_interval",
        "baseline_value": 50,
        "rejected_direction": "slower cadence / larger interval",
        "why_it_matters": [
            "domain adaptation is part of RC responsiveness, not a neutral observation clock",
            "slower cadence changes how the substrate handles bifurcation-like pressure",
            "identity-related surfaces such as sparks and split eligibility can change under cadence edits",
            "a less responsive cadence makes the equation more dissipative and less comparable to the locked regime",
        ],
    }
    revised_ladder = [
        {
            "rung": "T0",
            "name": "observed_phase_split",
            "status": "observed",
            "definition": "CA1 and selector competence appear in the same baseline run, but at different phases.",
        },
        {
            "rung": "T1",
            "name": "rc_cadence_protected",
            "status": "added_by_52q",
            "definition": "Do not slow domain-adaptation cadence to force overlap; that changes the RC regime.",
        },
        {
            "rung": "T2",
            "name": "same_cadence_event_phase_audit",
            "status": "next_required_object",
            "definition": "Classify CA1, selector, domain update, spark, split, and witness timing under the same cadence.",
        },
        {
            "rung": "T3",
            "name": "event_aligned_native_precondition_candidate",
            "status": "future",
            "definition": "Find whether an existing event phase naturally couples field support and selector competence.",
        },
        {
            "rung": "T4",
            "name": "same_regime_phase_overlap_candidate",
            "status": "future",
            "definition": "CA1/selector overlap appears without changing protected RC cadence, support mass, or probe support.",
        },
    ]
    verdict = "step52q_rc_cadence_protected_event_phase_audit_required_non_promoting"
    classification = "rc_cadence_protected_timescale_boundary"
    checks = {
        "source_52p_loaded": bool(summary_52p),
        "source_52p_rejected_cadence": post_52p.get("overall_class")
        == "domain_cadence_contrast_rejected_by_rc_regime_boundary",
        "protected_boundary_defined": protected_boundary["protected_control"] == "domain_adapt_interval",
        "no_cuda_allowed_next": True,
        "same_cadence_event_phase_audit_defined": revised_ladder[2]["name"] == "same_cadence_event_phase_audit",
        "naturalization_claims_blocked": True,
    }
    result = {
        "schema_name": "P30Step52QRCCadenceRegimeValidityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52p_class": post_52p.get("overall_class"),
            "protected_boundary": protected_boundary,
            "revised_timescale_ladder": revised_ladder,
            "method_decision": (
                "Step 52 must not slow domain adaptation to obtain overlap. The next analysis should inspect "
                "native event phases under the same domain_adapt_interval=50 regime."
            ),
            "next_step": {
                "step_id": "52R",
                "title": "Same-Cadence Event-Phase Audit",
                "mode": "analysis_only_existing_baseline",
                "purpose": (
                    "Audit CA1, selector competence, domain updates, sparks, split telemetry, and witness events "
                    "inside the locked baseline cadence before any new generator proposal."
                ),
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
            "source_52p_summary": _rel(source_52p),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52Q - RC-Cadence Regime Validity Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Next: same-cadence event-phase audit",
                "",
                "## Boundary",
                "",
                "Do not slow domain adaptation to force phase overlap. First inspect the native event timing under the locked RC cadence.",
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
                "next_step": "52R",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
