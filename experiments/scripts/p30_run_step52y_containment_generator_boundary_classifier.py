#!/usr/bin/env python3
"""P30 Step 52Y: containment generator boundary classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52X_SUMMARY = (
    ROOT
    / "outputs/p30/step52x-late-band-containment-boundary-precursor-audit-v1"
    / "p30_step52x_late_band_containment_boundary_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52y-containment-generator-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52y_containment_generator_boundary_classifier_summary_v1.json"


INTRO = """\
Step 52Y classifies what generator is still admissible after the weak
containment-boundary result.

52X showed that the late carrier edge has a weak native boundary signature,
but not enough containment. The next step must not become support-mass tuning,
selector-score tuning, cadence slowing, or static-mask preservation. The more
general question is whether a native late-band C state can continue under the
same RC regime and regenerate a containment/bridge function on its own.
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
        description="Classify admissible containment generator boundary for Step 52.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52x-summary", type=Path, default=SOURCE_52X_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52y_containment_generator_boundary_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52x = args.source_52x_summary if args.source_52x_summary.is_absolute() else ROOT / args.source_52x_summary
    summary_52x = _load_json(source_52x)
    post_52x = summary_52x.get("post_result_classification") or {}
    options = [
        {
            "option_id": "support_mass_boundary_lift",
            "status": "rejected",
            "reason": "Repeats 52E/52J support and mass-distribution traps.",
        },
        {
            "option_id": "selector_score_tuning",
            "status": "rejected",
            "reason": "Selector competence is already native in the late band.",
        },
        {
            "option_id": "domain_cadence_slowing",
            "status": "rejected",
            "reason": "Violates the protected RC-cadence boundary from 52P/52Q.",
        },
        {
            "option_id": "static_edge_geometry_edit",
            "status": "deferred_high_risk",
            "reason": "May recreate the static-surface trap unless a native dynamic state first shows the function can recur.",
        },
        {
            "option_id": "late_band_c_initialized_same_regime_continuation",
            "status": "preferred_next_feasibility",
            "reason": (
                "Uses a native late-band C state as the starting surface and keeps the same v22 regime/cadence. "
                "It asks whether the state contains enough structure to regenerate containment without explicit support."
            ),
        },
    ]
    verdict = "step52y_prefers_late_band_c_initialized_same_regime_continuation_feasibility_non_promoting"
    classification = "late_band_c_initialized_continuation_preferred_feasibility"
    checks = {
        "source_52x_loaded": bool(summary_52x),
        "source_52x_weak_boundary_confirmed": post_52x.get("overall_class")
        == "weak_edge_boundary_precursor_without_containment",
        "support_tuning_rejected": next(item for item in options if item["option_id"] == "support_mass_boundary_lift")[
            "status"
        ]
        == "rejected",
        "cadence_slowing_rejected": next(item for item in options if item["option_id"] == "domain_cadence_slowing")[
            "status"
        ]
        == "rejected",
        "preferred_option_defined": any(item["status"] == "preferred_next_feasibility" for item in options),
        "next_step_analysis_only": True,
    }
    result = {
        "schema_name": "P30Step52YContainmentGeneratorBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52x_class": post_52x.get("overall_class"),
            "generator_options": options,
            "claim_boundary": {
                "c_initialized_replay_only": True,
                "not_native_snapshot_restore": True,
                "not_operator_runtime_restore": True,
                "not_domain_homeostat_dynamic_restore": True,
                "not_deterministic_exact_replay": True,
            },
            "method_decision": (
                "Do not run a geometry/support panel. First check whether late-band C states can be staged as "
                "C-initialized same-regime continuation candidates and whether that feasibility test is properly bounded."
            ),
            "next_step": {
                "step_id": "52Z",
                "title": "Late-Band C-Initialized Continuation Feasibility",
                "mode": "analysis_only_export_design",
                "purpose": (
                    "Prepare bounded C-initialized continuation candidates from native late-band states without "
                    "claiming runtime-state restore or exact replay."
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
            "source_52x_summary": _rel(source_52x),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52Y - Containment Generator Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                "- Next: 52Z C-initialized continuation feasibility",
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
                "next_step": "52Z",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
