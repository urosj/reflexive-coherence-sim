#!/usr/bin/env python3
"""P30 Step 59Z: define the native-availability boundary for the 59X/59Y selector."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59z-gate-transition-native-availability-boundary-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_step59z_gate_transition_native_availability_boundary_summary_v1.json"
)
SOURCE_59Y = (
    ROOT
    / "outputs/p30/step59y-historical-gate-transition-selector-search-v1"
    / "p30_step59y_historical_gate_transition_selector_search_summary.json"
)


INTRO = """\
Step 59Z converts the 59Y reusable selector into a native-availability
boundary.

The selector is now historically meaningful:

  mass_floor_crossing_with_margin_retention_and_gate_opposition

But naturalization is not proven by naming the selector. The next question is
whether the PDE regime can make that transition available more often without
the observer directly forcing mass, margin, or opposition.

59Z is a design/classification step. It defines what the next CUDA may and may
not do so that the arc does not collapse back into local proxy optimization.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define native-availability boundary for the gate-transition selector.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59y", type=Path, default=SOURCE_59Y)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59z_gate_transition_native_availability_boundary")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59y = _load_json(args.source_59y)
    p59y = _post(source_59y)
    selector = p59y.get("selector") or {
        "name": "mass_floor_crossing_with_margin_retention_and_gate_opposition"
    }
    selected_count = int(p59y.get("selected_count", 0))
    total_rows = len(p59y.get("selector_rows") or [])
    baseline_rate = selected_count / total_rows if total_rows else 0.0
    boundary = {
        "native_availability_object": "gate_transition_selector_availability",
        "selector": selector,
        "current_archive_rate": baseline_rate,
        "current_archive_rate_text": f"{selected_count} / {total_rows}",
        "availability_ladder": [
            {
                "rung": "A0_named_selector",
                "meaning": "The transition class is defined but not yet shown reusable.",
                "status": "complete_by_59x",
            },
            {
                "rung": "A1_historical_specificity",
                "meaning": "The selector recovers historical E3 rows and rejects controls.",
                "status": "complete_by_59y",
            },
            {
                "rung": "A2_fresh_seed_availability",
                "meaning": "Fresh independent rows in the same declared regime produce the selector without direct repair.",
                "status": "next_cuda_boundary",
            },
            {
                "rung": "A3_family_plural_availability",
                "meaning": "The selector appears in more than one compatible row family, not one seed pocket.",
                "status": "future",
            },
            {
                "rung": "A4_regime_assisted_availability",
                "meaning": "A declared regime condition increases selector availability without forcing selector parts.",
                "status": "future",
            },
            {
                "rung": "A5_abundant_native_availability",
                "meaning": "The regime commonly produces selector candidates across seeds and families.",
                "status": "future",
            },
        ],
        "allowed_next_cuda": [
            "fresh seeds in already declared compatible families",
            "same selector thresholds fixed from 59X/59Y",
            "same no-repair classification applied immediately after run",
            "row-family comparison focused on selector availability rate",
        ],
        "forbidden_next_cuda": [
            "add material mass directly to make mass_floor_crossing pass",
            "add or clamp edge margin directly",
            "force material/ambient opposition directly",
            "tune thresholds after output",
            "optimize one seed pocket until it passes",
            "claim naturalization from one selected row",
        ],
        "minimal_next_test": {
            "step_id": "59ZA",
            "title": "Fresh-Seed Gate-Transition Availability Panel",
            "mode": "bounded_cuda_then_immediate_classifier",
            "row_plan": [
                {
                    "family": "53F_baseline_exact_c0_ring6_cap30",
                    "reason": "historically selected family",
                    "fresh_seed_count": 3,
                },
                {
                    "family": "54F_baseline_early_route_availability",
                    "reason": "historically selected family",
                    "fresh_seed_count": 3,
                },
            ],
            "primary_measure": "selector_pass_count / fresh_rows",
            "minimum_useful_result": "at least two independent selector passes with controls classified by missing transition part",
            "failure_result": "selector remains rare or absent under fresh seeds; demote availability and search for broader regime condition",
        },
    }

    overall_class = "native_availability_requires_fresh_selector_frequency_not_feature_repair"
    verdict = "step59z_native_availability_boundary_defined_non_promoting"
    checks = {
        "analysis_only": True,
        "source_59y_expected_class": p59y.get("overall_class")
        == "historical_gate_transition_selector_recovers_e3_rows",
        "selector_present": bool(selector),
        "historical_specificity_present": selected_count == int(p59y.get("e3_count", -1)) == 3,
        "next_cuda_forbids_direct_feature_repair": True,
        "next_cuda_is_small_fresh_seed_availability_panel": True,
    }
    result = {
        "schema_name": "P30Step59ZGateTransitionNativeAvailabilityBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_native_availability_boundary",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "boundary": boundary,
            "interpretation": (
                "Naturalization now means increasing endogenous availability of the transition selector, "
                "not repairing its individual features. The next CUDA must therefore test fresh-seed selector "
                "frequency under fixed classification, with direct mass, margin, and opposition forcing forbidden."
            ),
            "next_step": boundary["minimal_next_test"],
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
        "source_artifacts": {
            "source_59y": _rel(args.source_59y),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59Z - Gate-Transition Native Availability Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Boundary",
                "",
                "Naturalization target: increase selector availability, not feature repair.",
                "",
                f"Current archive rate: {selected_count} / {total_rows}",
                "",
                "CUDA: none; design/classification only.",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "59ZA",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
