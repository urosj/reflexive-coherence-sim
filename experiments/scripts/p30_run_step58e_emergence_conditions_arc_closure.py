#!/usr/bin/env python3
"""P30 Step 58E: close the first robustness-emergence conditions arc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCES = {
    "58A": ROOT
    / "outputs/p30/step58a-robustness-emergence-conditions-classifier-v1"
    / "p30_step58a_robustness_emergence_conditions_classifier_summary.json",
    "58B": ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json",
    "58C": ROOT
    / "outputs/p30/step58c-surplus-context-source-audit-v1"
    / "p30_step58c_surplus_context_source_audit_summary.json",
    "58D": ROOT
    / "outputs/p30/step58d-condition-synchronization-trajectory-audit-v1"
    / "p30_step58d_condition_synchronization_trajectory_audit_summary.json",
}
OUT_ROOT = ROOT / "outputs/p30/step58e-emergence-conditions-arc-closure-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58e_emergence_conditions_arc_closure_summary_v1.json"


INTRO = """\
Step 58E closes the first robustness-emergence conditions arc.

The arc tested the user's reframing:

  maybe the missing bit is not searching for functions or stable structures,
  but searching for conditions under which robustness emerges.

58A-D support that reframing. The post90 recovery surface is not explained by
material alone, turning alone, a static context family, or a stable threshold
composite. The useful object is synchronized co-arrival:

  material availability and material floor
  co-arrive with non-collapsing local J_outward
  during the 85-to-90 approach window.

The evidence remains non-promoting because surplus is sparse. But the missing
generator is now better named: create or identify a regime where synchronized
co-arrival has margin, rather than optimizing the scalar triad directly.
"""


EXPECTED_CLASSES = {
    "58A": "emergence_condition_triad_selects_recovery_but_components_leak",
    "58B": "emergence_conditions_present_but_positive_set_margin_sparse",
    "58C": "surplus_condition_is_row_specific_not_context_family_robust",
    "58D": "robustness_condition_is_synchronized_coarrival_with_sparse_surplus",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close P30 Step 58E robustness-emergence conditions arc.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58e_emergence_conditions_arc_closure")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _class(summary: dict[str, Any]) -> str:
    return str((summary.get("post_result_classification") or {}).get("overall_class"))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    sources = {step: _load_json(path) for step, path in SOURCES.items()}
    classes = {step: _class(summary) for step, summary in sources.items()}
    p58b = sources["58B"].get("post_result_classification") or {}
    p58d = sources["58D"].get("post_result_classification") or {}
    checks = {f"{step}_expected_class": classes.get(step) == expected for step, expected in EXPECTED_CLASSES.items()}
    checks["analysis_only"] = True

    overall_class = "robustness_reframed_as_synchronized_condition_coarrival"
    verdict = "step58e_robustness_reframed_as_synchronized_condition_coarrival_non_promoting"
    result = {
        "schema_name": "P30Step58EEmergenceConditionsArcClosureSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_arc_closure",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step_classes": classes,
            "arc_findings": [
                "The emergence triad selects current recovery rows, but its components leak separately.",
                "The positive set has sparse margin: one surplus row and two boundary-edge rows.",
                "Surplus is row-specific, not a reliable source-family property.",
                "The retained robustness condition is synchronized co-arrival, not material amount, turning amount, or static context family.",
            ],
            "surplus_positive_count": len(p58b.get("surplus_positive_rows") or []),
            "edge_positive_count": len(p58b.get("edge_positive_rows") or []),
            "sync_group_summary": p58d.get("sync_group_summary"),
            "retained_object": {
                "robustness_condition": "synchronized_condition_coarrival",
                "condition_components": [
                    "approach material availability",
                    "step90 material floor",
                    "non-collapsing J_outward in the 85-to-90 approach",
                ],
                "evidence_limit": "sparse_surplus_non_promoting",
                "blocked_interpretations": [
                    "material amount alone",
                    "turning amount alone",
                    "stable source family",
                    "positive-envelope scalar composite",
                ],
            },
            "method_lesson": (
                "Step 58 shows why conditions of emergence are a better object than another function search here. "
                "The system does not merely need more material or stronger turning; it needs the relevant conditions "
                "to co-arrive in phase with enough surplus margin. Robustness should therefore be studied as an "
                "ecological synchronization property."
            ),
            "next_step": {
                "step_id": "58F",
                "title": "Synchronized Co-Arrival Minimal Test Design",
                "mode": "analysis_first",
                "purpose": (
                    "Define the smallest future test that asks whether a regime can increase synchronized co-arrival "
                    "margin without directly optimizing the observed thresholds."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {step: _rel(path) for step, path in SOURCES.items()},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58E - Emergence Conditions Arc Closure",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Surplus positives: {len(p58b.get('surplus_positive_rows') or [])}",
                f"- Edge positives: {len(p58b.get('edge_positive_rows') or [])}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "surplus_positive_count": len(p58b.get("surplus_positive_rows") or []),
                "edge_positive_count": len(p58b.get("edge_positive_rows") or []),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
