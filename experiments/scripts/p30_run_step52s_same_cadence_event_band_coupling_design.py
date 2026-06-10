#!/usr/bin/env python3
"""P30 Step 52S: same-cadence event-band coupling generator design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52R_SUMMARY = (
    ROOT
    / "outputs/p30/step52r-same-cadence-event-phase-audit-v1"
    / "p30_step52r_same_cadence_event_phase_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52s-same-cadence-event-band-coupling-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52s_same_cadence_event_band_coupling_design_summary_v1.json"


INTRO = """\
Step 52S defines the next generator after the same-cadence event-phase audit.

52R showed that the locked RC regime contains two useful event bands:

  150-190:
    pre-update CA1 seedable band

  260-320:
    late selector seedable band

These are separated by a post-update seedability gap. The next generator
should not slow domain cadence, add support mass, preserve a static mask, or
carry the old CA1 bridge forward artificially. The more naturalized question is
whether the regime can form or regenerate a CA1-like bridge inside the late
selector band under the same RC cadence.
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
        description="Define Step 52S same-cadence event-band coupling generator.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52r-summary", type=Path, default=SOURCE_52R_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52s_same_cadence_event_band_coupling_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52r = args.source_52r_summary if args.source_52r_summary.is_absolute() else ROOT / args.source_52r_summary
    summary_52r = _load_json(source_52r)
    post_52r = summary_52r.get("post_result_classification") or {}
    generator_candidates = [
        {
            "candidate_id": "old_ca1_carry_forward",
            "status": "rejected",
            "reason": "It treats the post-update gap as damage to overcome by retention, which already failed as a support-addition pattern.",
        },
        {
            "candidate_id": "early_selector_maturation_inside_150_190_band",
            "status": "secondary",
            "reason": "It could work, but risks becoming another selector-score optimization around the CA1 bridge.",
        },
        {
            "candidate_id": "late_band_field_lift_by_support_mass",
            "status": "rejected",
            "reason": "It repeats the support-mass trap and conflicts with 52E/52J.",
        },
        {
            "candidate_id": "post_update_ca1_reformation_inside_late_selector_band",
            "status": "preferred",
            "reason": (
                "It treats the protected domain update cycle as part of the RC regime and asks whether the "
                "field can regenerate the missing bridge where selector competence is already native."
            ),
        },
    ]
    design = {
        "generator_id": "same_cadence_post_update_ca1_reformation",
        "preferred_candidate": "post_update_ca1_reformation_inside_late_selector_band",
        "protected_boundaries": {
            "domain_adapt_interval": 50,
            "no_support_mass_addition": True,
            "no_static_mask_preservation_claim": True,
            "no_core_to_shoulder_reweighting": True,
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_v22_pde_change": True,
        },
        "target_band": {
            "steps": [260, 270, 280, 290, 300, 310, 320],
            "existing_property": "late selector seedable band",
            "missing_property": "CA1-like field/near bridge support",
        },
        "first_required_analysis": {
            "step_id": "52T",
            "title": "Late-Band CA1-Reformation Precursor Audit",
            "mode": "analysis_only_existing_baseline",
            "purpose": (
                "Inspect the late selector band for weak CA1-like remnants or reformation precursors before "
                "designing any new run."
            ),
        },
    }
    verdict = "step52s_same_cadence_event_band_coupling_generator_defined_non_promoting"
    classification = "same_cadence_post_update_ca1_reformation_generator_defined"
    checks = {
        "source_52r_loaded": bool(summary_52r),
        "source_52r_same_cadence_split_confirmed": post_52r.get("overall_class")
        == "same_cadence_two_band_event_phase_split",
        "preferred_candidate_defined": any(
            item["candidate_id"] == "post_update_ca1_reformation_inside_late_selector_band"
            and item["status"] == "preferred"
            for item in generator_candidates
        ),
        "protected_cadence_preserved": design["protected_boundaries"]["domain_adapt_interval"] == 50,
        "support_mass_routes_rejected": all(
            item["status"] != "preferred" for item in generator_candidates if "support" in item["candidate_id"]
        ),
        "next_step_analysis_only": design["first_required_analysis"]["mode"].startswith("analysis_only"),
    }
    result = {
        "schema_name": "P30Step52SSameCadenceEventBandCouplingDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52r_class": post_52r.get("overall_class"),
            "generator_candidates": generator_candidates,
            "selected_design": design,
            "method_decision": (
                "Do not carry the old CA1 forward by retention and do not tune selector score around the first band. "
                "First inspect whether the late selector band already contains a weak CA1-reformation precursor."
            ),
            "next_step": design["first_required_analysis"],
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
            "source_52r_summary": _rel(source_52r),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52S - Same-Cadence Event-Band Coupling Generator Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Preferred generator: `same_cadence_post_update_ca1_reformation`",
                "",
                "## Next",
                "",
                "52T - Late-Band CA1-Reformation Precursor Audit",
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
                "preferred_generator": design["generator_id"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52T",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
