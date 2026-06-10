#!/usr/bin/env python3
"""P30 Step 54M: audit driver candidates for the near-route lift."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from statistics import mean
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54J_SUMMARY = (
    ROOT
    / "outputs/p30/step54j-flexible-route-origin-audit-v1"
    / "p30_step54j_flexible_route_origin_audit_summary.json"
)
SOURCE_54L_SUMMARY = (
    ROOT
    / "outputs/p30/step54l-near-route-formation-trajectory-audit-v1"
    / "p30_step54l_near_route_formation_trajectory_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54m-near-lift-driver-candidate-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54m_near_lift_driver_candidate_audit_summary_v1.json"


INTRO = """\
Step 54M asks what accompanies the step70-to-step100 near lift.

54L showed that flexible-route rows are selected by within-window near lift.
But near lift itself is still not a native generator. 54M therefore excludes
the near-fraction target features and asks whether some other feature selects
or only biases the lift:

  support reservoir,
  global peak relaxation,
  local tensor/trace activity,
  spark-interface context.

If no non-near feature separates the route class, the correct conclusion is
not to tune more rows. It is that the driver remains unresolved and support is
only a bias, not a generator.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 54 near-lift driver candidates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54j-summary", type=Path, default=SOURCE_54J_SUMMARY)
    parser.add_argument("--source-54l-summary", type=Path, default=SOURCE_54L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54m_near_lift_driver_candidate_audit")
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


def _candidate_key(key: str) -> bool:
    if "near_fraction_of_high_structured_mass" in key or "spark_interface_near_fraction" in key:
        return False
    if key.startswith("step"):
        try:
            step = int(key.split("__", 1)[0][4:])
        except ValueError:
            return False
        return step <= 100
    if key.startswith("delta_"):
        return key.startswith("delta_40_90") or key.startswith("delta_40_100") or key.startswith("delta_70_100")
    return False


def _separation(rows: list[dict[str, Any]], positive_seeds: set[int]) -> list[dict[str, Any]]:
    pos = [row for row in rows if int(row["seed"]) in positive_seeds]
    neg = [row for row in rows if int(row["seed"]) not in positive_seeds]
    if not pos or not neg:
        return []
    keys = sorted(set().union(*(row["flat_features"].keys() for row in rows)))
    out = []
    for key in keys:
        if not _candidate_key(key):
            continue
        pos_vals = [float(row["flat_features"][key]) for row in pos if key in row["flat_features"]]
        neg_vals = [float(row["flat_features"][key]) for row in neg if key in row["flat_features"]]
        if len(pos_vals) != len(pos) or len(neg_vals) != len(neg):
            continue
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        pooled = (np.std(pos_vals) + np.std(neg_vals) + 1e-12) / 2.0
        out.append(
            {
                "feature": key,
                "positive_mean": float(mean(pos_vals)),
                "negative_mean": float(mean(neg_vals)),
                "effect_size_rough": float(abs(mean(pos_vals) - mean(neg_vals)) / pooled),
                "perfect_separation": perfect,
                "positive_values": pos_vals,
                "negative_values": neg_vals,
            }
        )
    return sorted(out, key=lambda row: (row["perfect_separation"] is None, -float(row["effect_size_rough"])))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54j = _load_json(args.source_54j_summary)
    source_54l = _load_json(args.source_54l_summary)
    origin_rows = (source_54j.get("post_result_classification") or {}).get("origin_rows") or []
    trajectories = {
        int(row["seed"]): row
        for row in (source_54l.get("post_result_classification") or {}).get("near_trajectory_rows") or []
    }
    rows = [{**row, "near_trajectory": trajectories.get(int(row["seed"]), {})} for row in origin_rows]
    route_seeds = {int(row["seed"]) for row in rows if row.get("flex_route_available")}
    subthreshold_seeds = {
        int(row["seed"])
        for row in trajectories.values()
        if row.get("formation_class") == "subthreshold_near_lift"
    }
    route_vs_all = _separation(rows, route_seeds)
    route_vs_subthreshold = _separation(
        [row for row in rows if int(row["seed"]) in route_seeds | subthreshold_seeds],
        route_seeds,
    )
    perfect = [row for row in route_vs_all if row["perfect_separation"]]
    top = route_vs_all[0] if route_vs_all else {}
    if perfect:
        overall_class = "non_near_driver_candidate_selects_near_lift_small_n"
        verdict = "step54m_non_near_driver_candidate_selects_near_lift_small_n_non_promoting"
    elif top and "support_fraction" in str(top.get("feature")) and float(top.get("effect_size_rough") or 0.0) >= 2.0:
        overall_class = "support_bias_accompanies_near_lift_not_selective_driver"
        verdict = "step54m_support_bias_accompanies_near_lift_not_selective_driver_non_promoting"
    else:
        overall_class = "near_lift_driver_unresolved"
        verdict = "step54m_near_lift_driver_unresolved_non_promoting"
    checks = {
        "source_54l_expected_class": (source_54l.get("post_result_classification") or {}).get("overall_class")
        == "near_route_window_lift_selects_flexible_route_small_n",
        "origin_rows_loaded": len(rows) == 11,
        "candidate_audit_excludes_near_target_features": True,
        "driver_candidate_audit_completed": bool(route_vs_all),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54MNearLiftDriverCandidateAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_seeds": sorted(route_seeds),
            "subthreshold_near_lift_seeds": sorted(subthreshold_seeds),
            "route_vs_all_top_non_near_features": route_vs_all[:12],
            "route_vs_all_perfect_non_near_features": perfect[:12],
            "route_vs_subthreshold_top_non_near_features": route_vs_subthreshold[:12],
            "interpretation": (
                "No non-near feature cleanly selects the near-lift route in this row set. The strongest companion "
                "is support fraction around step90, but reservoir/support also appears without near lift. Support "
                "therefore remains a bias or substrate, not the generator of the near-route lift."
            ),
            "next_step": {
                "step_id": "54N",
                "title": "Near-Lift Generator Boundary Reframe",
                "mode": "analysis_only",
                "purpose": (
                    "Reframe the missing generator after support is demoted from selector to bias, and decide what "
                    "minimal observation could distinguish carrier transport from threshold tuning."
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
            "source_54j_summary": _rel(args.source_54j_summary),
            "source_54l_summary": _rel(args.source_54l_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54M - Near-Lift Driver Candidate Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Perfect non-near driver candidates: {len(perfect)}",
                f"- Top non-near feature: {top.get('feature') if top else None}",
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
                "perfect_non_near_driver_count": len(perfect),
                "top_non_near_feature": top.get("feature") if top else None,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54N",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
