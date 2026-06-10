#!/usr/bin/env python3
"""P30 Step 54A: design the selector-reservoir co-availability generator arc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53V_SUMMARY = (
    ROOT
    / "outputs/p30/step53v-step53-closure-and-next-arc-v1"
    / "p30_step53v_step53_closure_and_next_arc_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54a-selector-reservoir-coavailability-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54a_selector_reservoir_coavailability_generator_design_summary_v1.json"


INTRO = """\
Step 54A starts the next arc after Step 53.

Step 53 found a rare diagnostic composition:

  near-carrier presence
  plus pre-domain support reservoir
  selects domain-step support release

That is not naturalization. Step 54 asks the next question: what regime
structure generates near-carrier/reservoir co-availability before the domain
step? This is not a seed search and not threshold optimization.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 54 selector-reservoir co-availability generator arc.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53v-summary", type=Path, default=SOURCE_53V_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54a_selector_reservoir_coavailability_generator_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53v_summary)
    ready = (source.get("post_result_classification") or {}).get("overall_class") == (
        "step53_closed_rare_selector_reservoir_composition_diagnostic"
    )
    if ready:
        overall_class = "selector_reservoir_coavailability_generator_design_defined"
        verdict = "step54a_selector_reservoir_coavailability_generator_design_defined_non_promoting"
    else:
        overall_class = "selector_reservoir_coavailability_generator_design_blocked"
        verdict = "step54a_selector_reservoir_coavailability_generator_design_blocked_non_promoting"
    generator_contract = {
        "object": "selector_reservoir_coavailability_generator",
        "target_function": "generate_near_carrier_presence_and_support_reservoir_together_before_domain_step",
        "not_object": [
            "near-carrier threshold tuning",
            "support-reservoir threshold tuning",
            "seed sweep as generator substitute",
            "split eligibility optimization",
            "late closure optimization",
            "direct support-release intervention as proof",
        ],
        "component_ladder": [
            "C0 neither near carrier nor reservoir",
            "C1 support reservoir without near carrier",
            "C2 near carrier without reservoir",
            "C3 near carrier plus support reservoir co-available",
            "C4 co-available state composes into domain-step release",
            "C5 recurrent/native co-availability generation",
        ],
        "next_step": {
            "step_id": "54B",
            "title": "Co-Availability Formation Trajectory Audit",
            "mode": "analysis_only",
            "purpose": (
                "Use existing Step 53 rows to classify how near carrier and support reservoir form from steps "
                "110-140, before any new CUDA gate."
            ),
        },
    }
    checks = {
        "source_53v_loaded": bool(source),
        "source_53v_closed_step53": ready,
        "generator_contract_defined": True,
        "analysis_first": True,
        "no_cuda_run": True,
    }
    result = {
        "schema_name": "P30Step54ASelectorReservoirCoAvailabilityGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "generator_contract": generator_contract,
            "interpretation": (
                "Step 54 begins from co-availability generation. The question is not whether a selected seed has "
                "the composition, but what trajectory or regime condition makes the two components form together."
            ),
            "next_step": generator_contract["next_step"],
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
        "source_artifacts": {"source_53v_summary": _rel(args.source_53v_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54A - Selector-Reservoir Co-Availability Generator Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                "- CUDA: none; analysis-only design.",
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
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
