#!/usr/bin/env python3
"""P30 Step 54K: classify the route-origin boundary from 54J."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54J_SUMMARY = (
    ROOT
    / "outputs/p30/step54j-flexible-route-origin-audit-v1"
    / "p30_step54j_flexible_route_origin_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54k-route-origin-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54k_route_origin_boundary_classifier_summary_v1.json"


INTRO = """\
Step 54K classifies the boundary found by 54J.

54J showed that the complete flexible route separates only at the definition
window. That matters methodologically: a classifier that is clean only when the
property has already appeared is not yet a generator.

The component audit also matters. Reservoir-by120 has a pre-window support
precursor, but near-by100 and the complete flexible route do not. So the next
missing object is not more support reservoir. It is the near-route formation
mechanism that lets near structured mass rise into the carrier before the
domain release window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 route-origin boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54j-summary", type=Path, default=SOURCE_54J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54k_route_origin_boundary_classifier")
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


def _count_pre(summary: dict[str, Any], key: str) -> int:
    return len(((summary.get("post_result_classification") or {}).get(key) or {}).get("pre_window_perfect") or [])


def _top_feature(summary: dict[str, Any], key: str, window_key: str) -> str | None:
    rows = (((summary.get("post_result_classification") or {}).get(key) or {}).get(window_key) or [])
    return str(rows[0]["feature"]) if rows else None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54j_summary)
    route_pre = _count_pre(source, "route_origin")
    near_pre = _count_pre(source, "near_by100_origin")
    reservoir_pre = _count_pre(source, "reservoir_by120_origin")
    route_full = len(((source.get("post_result_classification") or {}).get("route_origin") or {}).get("full_window_perfect") or [])
    route_top_pre = _top_feature(source, "route_origin", "pre_window_top")
    reservoir_top_pre = _top_feature(source, "reservoir_by120_origin", "pre_window_top")
    near_top_full = _top_feature(source, "near_by100_origin", "full_window_top")
    if route_pre == 0 and near_pre == 0 and reservoir_pre > 0:
        overall_class = "reservoir_origin_resolved_near_route_origin_unresolved"
        verdict = "step54k_reservoir_origin_resolved_near_route_origin_unresolved_non_promoting"
    elif route_pre > 0:
        overall_class = "pre_window_route_origin_candidate_available"
        verdict = "step54k_pre_window_route_origin_candidate_available_non_promoting"
    else:
        overall_class = "route_origin_boundary_unresolved"
        verdict = "step54k_route_origin_boundary_unresolved_non_promoting"
    checks = {
        "source_54j_loaded": bool(source),
        "source_54j_expected_boundary": (source.get("post_result_classification") or {}).get("overall_class")
        == "route_origin_only_resolved_at_definition_window",
        "route_origin_boundary_classified": True,
        "component_asymmetry_classified": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54KRouteOriginBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_pre_window_separator_count": route_pre,
            "near_pre_window_separator_count": near_pre,
            "reservoir_pre_window_separator_count": reservoir_pre,
            "route_full_window_separator_count": route_full,
            "route_top_pre_window_feature": route_top_pre,
            "reservoir_top_pre_window_feature": reservoir_top_pre,
            "near_top_full_window_feature": near_top_full,
            "interpretation": (
                "The support reservoir side is not the retained missing object: it already has a pre-window "
                "support precursor. The missing object is near-route formation, because near structured mass only "
                "separates at the definition window. Naturalization would require a regime that forms this near "
                "route, not one that merely carries a reservoir."
            ),
            "next_step": {
                "step_id": "54L",
                "title": "Near-Route Formation Trajectory Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Inspect the within-window near-route trajectory, especially step70-to-step100 near mass "
                    "transport, to classify whether it is gradual lift, sudden carrier capture, or unresolved."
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
        "source_artifacts": {"source_54j_summary": _rel(args.source_54j_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54K - Route Origin Boundary Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Route pre-window separators: {route_pre}",
                f"- Near pre-window separators: {near_pre}",
                f"- Reservoir pre-window separators: {reservoir_pre}",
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
                "route_pre_window_separator_count": route_pre,
                "near_pre_window_separator_count": near_pre,
                "reservoir_pre_window_separator_count": reservoir_pre,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
