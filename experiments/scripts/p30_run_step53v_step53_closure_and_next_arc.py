#!/usr/bin/env python3
"""P30 Step 53V: close Step 53 and define the next arc."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53U_SUMMARY = (
    ROOT
    / "outputs/p30/step53u-composition-availability-boundary-v1"
    / "p30_step53u_composition_availability_boundary_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53v-step53-closure-and-next-arc-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53v_step53_closure_and_next_arc_summary_v1.json"


INTRO = """\
Step 53V closes the Step 53 arc.

Step 53 started from the Step 52 missing object: selective event-local coupled
context generation. It moved through split-onset role taxonomy, demoted split
eligibility to marker, found domain-step transport, found a pre-domain
near-carrier selector, then found that selector alone is insufficient. The
final useful object is selector-reservoir composition:

  near-carrier presence
  plus pre-domain support reservoir
  selects domain-step support release

53U showed this composition is specific but rare. That is not naturalization.
It is a diagnostic boundary for the next arc.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Close P30 Step 53 and define the next arc.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53u-summary", type=Path, default=SOURCE_53U_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53v_step53_closure_and_next_arc")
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

    source = _load_json(args.source_53u_summary)
    ready = (source.get("post_result_classification") or {}).get("overall_class") == (
        "selector_reservoir_composition_specific_but_rare"
    )
    if ready:
        overall_class = "step53_closed_rare_selector_reservoir_composition_diagnostic"
        verdict = "step53v_step53_closed_rare_selector_reservoir_composition_diagnostic_non_promoting"
    else:
        overall_class = "step53_closure_blocked"
        verdict = "step53v_step53_closure_blocked_non_promoting"
    next_arc = {
        "step_id": "54A",
        "title": "Selector-Reservoir Co-Availability Generator Design",
        "mode": "analysis_first",
        "purpose": (
            "Ask what regime structure generates near-carrier presence and support reservoir together, rather "
            "than searching seeds or optimizing either component alone."
        ),
        "forbidden_shortcuts": [
            "seed sweep as substitute for generator",
            "near-carrier threshold tuning",
            "support reservoir threshold tuning",
            "split eligibility optimization",
            "direct support release intervention as proof",
        ],
    }
    checks = {
        "source_53u_loaded": bool(source),
        "source_53u_expected_boundary": ready,
        "closure_non_promoting": True,
        "next_arc_defined": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53VClosureAndNextArcSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "step53_lineage": [
                "selective_event_local_coupled_context_generator_missing",
                "role_resolved_split_onset_composite_generator_candidate",
                "split_marker_demoted_context_role_sequence_candidate",
                "domain_step_support_to_near_transport_selects_full_context_sequence",
                "pre_domain_near_carrier_selector_coherent_small_n",
                "pre_domain_selector_available_but_release_bottlenecked",
                "selector_reservoir_composition_selects_release_small_n",
                "selector_reservoir_composition_specific_but_rare",
            ],
            "interpretation": (
                "Step 53 found a meaningful diagnostic composition, not a native generator. The next arc should "
                "investigate generation of co-availability: how the regime produces near-carrier presence and "
                "support reservoir together before the domain step."
            ),
            "next_step": next_arc,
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
        "source_artifacts": {"source_53u_summary": _rel(args.source_53u_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53V - Step 53 Closure and Next Arc",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Next arc: `{next_arc['step_id']} - {next_arc['title']}`",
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
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": next_arc["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
