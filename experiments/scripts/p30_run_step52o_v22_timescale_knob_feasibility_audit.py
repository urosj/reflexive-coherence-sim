#!/usr/bin/env python3
"""P30 Step 52O: v22 timescale knob feasibility audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52N_SUMMARY = (
    ROOT
    / "outputs/p30/step52n-timescale-preserving-generator-design-v1"
    / "p30_step52n_timescale_preserving_generator_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52o-v22-timescale-knob-feasibility-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52o_v22_timescale_knob_feasibility_audit_summary_v1.json"


INTRO = """\
Step 52O audits existing v22 controls for a legitimate timescale contrast.

The next contrast must preserve the baseline initial C0/support surface and
avoid support-mass tuning. Therefore the audit separates declared regime
timescale knobs from geometry, support, probe, and operator-strength knobs.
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
        description="Audit v22 controls for Step 52 timescale-preserving generator design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52n-summary", type=Path, default=SOURCE_52N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52o_v22_timescale_knob_feasibility_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52n = args.source_52n_summary if args.source_52n_summary.is_absolute() else ROOT / args.source_52n_summary
    summary_52n = _load_json(source_52n)
    controls = [
        {
            "control": "domain_adapt_interval",
            "surface_preserving": True,
            "regime_timescale": True,
            "support_mass_tuning": False,
            "status": "preferred_first_candidate",
            "reason": "Existing active E4 regime already uses adaptive domain updates; changing cadence is a declared timescale contrast without changing initial C0.",
            "fixed_contrast_direction": "increase interval from 50 to a slower declared value",
        },
        {
            "control": "domain_adapt_strength",
            "surface_preserving": True,
            "regime_timescale": False,
            "support_mass_tuning": False,
            "status": "secondary_regime_shape_candidate",
            "reason": "Changes adaptive-domain strength, not just timing; may be useful later but is less clean than cadence.",
        },
        {
            "control": "homeostat_ema_gamma",
            "surface_preserving": True,
            "regime_timescale": True,
            "support_mass_tuning": True,
            "status": "deferred_high_risk",
            "reason": "It changes homeostat temporal tracking, but homeostat action is source-coupled and can become support tuning.",
        },
        {
            "control": "homeostat_gain_or_cap",
            "surface_preserving": True,
            "regime_timescale": False,
            "support_mass_tuning": True,
            "status": "deferred_support_tuning_risk",
            "reason": "Directly changes homeostat source/action magnitude; too close to the support-mass trap.",
        },
        {
            "control": "nonlocal_strength_or_kernel_passes",
            "surface_preserving": True,
            "regime_timescale": False,
            "support_mass_tuning": False,
            "status": "deferred_broad_regime_change",
            "reason": "Potentially changes global transport/smoothing, but it is broader than the first timescale test.",
        },
        {
            "control": "readback_delay_or_beta_rb",
            "surface_preserving": True,
            "regime_timescale": "partial",
            "support_mass_tuning": False,
            "status": "deferred_operator_path_change",
            "reason": "Readback controls alter the operator path; useful for later theory but less direct for field-loss timing in the active E4 regime.",
        },
    ]
    preferred = [item for item in controls if item["status"] == "preferred_first_candidate"]
    verdict = "step52o_v22_timescale_knob_feasibility_audit_prefers_domain_cadence_non_promoting"
    classification = "domain_adapt_cadence_preferred_timescale_contrast"
    checks = {
        "source_52n_loaded": bool(summary_52n),
        "source_52n_timescale_design_confirmed": (summary_52n.get("post_result_classification") or {}).get("overall_class")
        == "timescale_preserving_generator_design_defined",
        "controls_classified": len(controls) == 6,
        "preferred_single_candidate_defined": len(preferred) == 1,
        "support_mass_controls_deferred": all(item["status"] != "preferred_first_candidate" for item in controls if item["support_mass_tuning"]),
        "next_step_can_be_design_not_cuda": True,
    }
    result = {
        "schema_name": "P30Step52OV22TimescaleKnobFeasibilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "control_audit": controls,
            "preferred_candidate": preferred[0],
            "method_decision": (
                "The next step should define one fixed domain-adapt-cadence contrast using the locked baseline initial C0. "
                "It should not run a cadence sweep and should not touch homeostat gain/cap or support mass."
            ),
            "next_step": {
                "step_id": "52P",
                "title": "Fixed Domain-Cadence Contrast Design",
                "mode": "analysis_only_design",
                "purpose": "Define one declared slower-domain-cadence contrast before any CUDA.",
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
            "source_52n_summary": _rel(source_52n),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52O - v22 Timescale Knob Feasibility Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Preferred candidate: `domain_adapt_interval`",
                "",
                "## Next",
                "",
                "52P - Fixed Domain-Cadence Contrast Design",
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
                "preferred_candidate": "domain_adapt_interval",
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52P",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
