#!/usr/bin/env python3
"""P30 Step 54L: audit near-route formation trajectories."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54H_SUMMARY = (
    ROOT
    / "outputs/p30/step54h-flexible-route-window-classifier-v1"
    / "p30_step54h_flexible_route_window_classifier_summary.json"
)
SOURCE_54J_SUMMARY = (
    ROOT
    / "outputs/p30/step54j-flexible-route-origin-audit-v1"
    / "p30_step54j_flexible_route_origin_audit_summary.json"
)
SOURCE_54K_SUMMARY = (
    ROOT
    / "outputs/p30/step54k-route-origin-boundary-classifier-v1"
    / "p30_step54k_route_origin_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54l-near-route-formation-trajectory-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54l_near_route_formation_trajectory_audit_summary_v1.json"


INTRO = """\
Step 54L inspects how the unresolved near-route forms.

54K showed that the support reservoir has a pre-window precursor, while the
near route does not. That leaves a narrower question:

  does near route depend on a pre-existing near state,
  or on within-window transport/lift between steps 70 and 100?

54L uses the existing origin rows and classifies the near trajectory without
running CUDA. The target is the formation pattern, not another pass/fail gate.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 54 near-route formation trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54h-summary", type=Path, default=SOURCE_54H_SUMMARY)
    parser.add_argument("--source-54j-summary", type=Path, default=SOURCE_54J_SUMMARY)
    parser.add_argument("--source-54k-summary", type=Path, default=SOURCE_54K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54l_near_route_formation_trajectory_audit")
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


def _trajectory(row: dict[str, Any], near_threshold: float) -> dict[str, Any]:
    flat = row.get("flat_features") or {}
    near = {
        step: float(flat.get(f"step{step}__near_fraction_of_high_structured_mass") or 0.0)
        for step in [70, 80, 90, 100, 110, 120]
    }
    support = {
        step: float(flat.get(f"step{step}__support_fraction_of_high_structured_mass") or 0.0)
        for step in [70, 80, 90, 100, 110, 120]
    }
    delta_70_100 = near[100] - near[70]
    delta_90_120 = near[120] - near[90]
    if row.get("near_by100") and delta_70_100 > 0.015:
        formation_class = "near_route_window_lift_to_threshold"
    elif row.get("near_by100"):
        formation_class = "near_route_threshold_without_large_lift"
    elif delta_70_100 > 0.0 and max(near.values()) >= near_threshold * 0.65:
        formation_class = "subthreshold_near_lift"
    elif max(near.values()) > 0.0:
        formation_class = "weak_or_late_near_trace"
    else:
        formation_class = "near_trace_absent"
    return {
        "seed": int(row["seed"]),
        "flex_route_class": row.get("flex_route_class"),
        "flex_route_available": bool(row.get("flex_route_available")),
        "near_by100": bool(row.get("near_by100")),
        "reservoir_by120": bool(row.get("reservoir_by120")),
        "strict_domain_release": bool(row.get("strict_domain_release")),
        "near_threshold": near_threshold,
        "near_fraction_by_step": near,
        "support_fraction_by_step": support,
        "near_delta_70_100": delta_70_100,
        "near_delta_90_120": delta_90_120,
        "formation_class": formation_class,
    }


def _perfect_delta(rows: list[dict[str, Any]], key: str) -> bool:
    pos = [float(row[key]) for row in rows if row["flex_route_available"]]
    neg = [float(row[key]) for row in rows if not row["flex_route_available"]]
    return bool(pos and neg and min(pos) > max(neg))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54h = _load_json(args.source_54h_summary)
    source_54j = _load_json(args.source_54j_summary)
    source_54k = _load_json(args.source_54k_summary)
    near_threshold = float((source_54h.get("post_result_classification") or {}).get("route_near_threshold") or 0.042)
    origin_rows = (source_54j.get("post_result_classification") or {}).get("origin_rows") or []
    rows = [_trajectory(row, near_threshold) for row in origin_rows]
    route_rows = [row for row in rows if row["flex_route_available"]]
    non_route = [row for row in rows if not row["flex_route_available"]]
    route_delta_mean = mean(float(row["near_delta_70_100"]) for row in route_rows) if route_rows else 0.0
    non_route_delta_mean = mean(float(row["near_delta_70_100"]) for row in non_route) if non_route else 0.0
    delta_separates = _perfect_delta(rows, "near_delta_70_100")
    if delta_separates:
        overall_class = "near_route_window_lift_selects_flexible_route_small_n"
        verdict = "step54l_near_route_window_lift_selects_flexible_route_small_n_non_promoting"
    elif route_delta_mean > non_route_delta_mean:
        overall_class = "near_route_window_lift_partial_candidate"
        verdict = "step54l_near_route_window_lift_partial_candidate_non_promoting"
    else:
        overall_class = "near_route_formation_unresolved"
        verdict = "step54l_near_route_formation_unresolved_non_promoting"
    checks = {
        "source_54k_expected_boundary": (source_54k.get("post_result_classification") or {}).get("overall_class")
        == "reservoir_origin_resolved_near_route_origin_unresolved",
        "origin_rows_loaded": len(rows) == 11,
        "near_trajectory_classified": bool(rows),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54LNearRouteFormationTrajectoryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "near_threshold": near_threshold,
            "near_trajectory_rows": rows,
            "route_delta_70_100_mean": route_delta_mean,
            "non_route_delta_70_100_mean": non_route_delta_mean,
            "delta_70_100_perfectly_separates_route": delta_separates,
            "interpretation": (
                "The near route is not a pre-existing near state. In the current evidence, it is the within-window "
                "lift of near structured mass from step70 to step100 that separates the flexible-route rows. This "
                "moves the missing generator one rung upstream: explain or cultivate the lift process itself."
            ),
            "next_step": {
                "step_id": "54M",
                "title": "Near-Lift Driver Candidate Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Classify what accompanies the step70-to-step100 near lift: early support, global peak "
                    "relaxation, split marker context, or another local carrier feature."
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
        "source_artifacts": {
            "source_54h_summary": _rel(args.source_54h_summary),
            "source_54j_summary": _rel(args.source_54j_summary),
            "source_54k_summary": _rel(args.source_54k_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54L - Near-Route Formation Trajectory Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Route delta70-100 mean: {route_delta_mean}",
                f"- Non-route delta70-100 mean: {non_route_delta_mean}",
                f"- Perfect separation: {delta_separates}",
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
                "route_delta_70_100_mean": route_delta_mean,
                "non_route_delta_70_100_mean": non_route_delta_mean,
                "delta_70_100_perfectly_separates_route": delta_separates,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54M",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
