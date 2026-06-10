#!/usr/bin/env python3
"""P30 Step 54N: reframe the near-lift generator boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54M_SUMMARY = (
    ROOT
    / "outputs/p30/step54m-near-lift-driver-candidate-audit-v1"
    / "p30_step54m_near_lift_driver_candidate_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54n-near-lift-generator-boundary-reframe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54n_near_lift_generator_boundary_reframe_summary_v1.json"


INTRO = """\
Step 54N reframes the generator boundary after 54M.

The route-window class is specific, but low-abundance. The near lift from step
70 to step100 selects the route, but no non-near scalar feature selects that
lift. Support fraction is the strongest companion, yet support also appears
without near lift.

So the retained missing generator is not "more support." It is the local
carrier-routing/capture process that turns support-biased conditions into near
structured mass at the correct window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Reframe P30 Step 54 near-lift generator boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54m-summary", type=Path, default=SOURCE_54M_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54n_near_lift_generator_boundary_reframe")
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
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54m_summary)
    post = source.get("post_result_classification") or {}
    expected = post.get("overall_class") == "support_bias_accompanies_near_lift_not_selective_driver"
    result = {
        "schema_name": "P30Step54NNearLiftGeneratorBoundaryReframeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": "step54n_near_lift_generator_reframed_to_local_carrier_routing_non_promoting",
        "post_result_classification": {
            "overall_class": "near_lift_generator_reframed_to_local_carrier_routing",
            "retained_object": "local_carrier_routing_or_capture_process",
            "demoted_objects": [
                "support_amount_as_selector",
                "reservoir_presence_as_generator",
                "route_window_as_naturalization_proof",
            ],
            "method_guard": (
                "Do not tune support fraction or route thresholds. Support is a bias/substrate, not a selective "
                "driver. The next observation must resolve where near structured mass comes from during the "
                "70-to-100 lift."
            ),
            "interpretation": (
                "Step 54 has now separated support substrate, route-window classifier, near-lift formation, and "
                "driver. The generator remains unresolved because no non-near scalar feature selects the lift. "
                "This is progress because the missing object is now a local transport/capture process rather than "
                "a broad parameter target."
            ),
            "next_step": {
                "step_id": "54O",
                "title": "Banded Near-Lift Transport Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Measure support/inner-near/outer-near/background band changes from step70 to step100 to "
                    "classify whether near lift looks like local spillover, carrier capture, global rise, or an "
                    "unresolved threshold effect."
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
        "checks": {
            "source_54m_loaded": bool(source),
            "source_54m_expected_boundary": expected,
            "generator_boundary_reframed": True,
            "analysis_only": True,
        },
        "source_artifacts": {"source_54m_summary": _rel(args.source_54m_summary)},
    }
    result["check_pass_count"] = sum(1 for value in result["checks"].values() if value)
    result["check_total_count"] = len(result["checks"])
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54N - Near-Lift Generator Boundary Reframe",
                "",
                "## Verdict",
                "",
                result["verdict"],
                "",
                "## Classification",
                "",
                "- Overall class: `near_lift_generator_reframed_to_local_carrier_routing`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": result["verdict"],
                "class": result["post_result_classification"]["overall_class"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "54O",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
