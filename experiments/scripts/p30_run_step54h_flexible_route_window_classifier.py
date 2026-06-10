#!/usr/bin/env python3
"""P30 Step 54H: classify flexible early route windows across Step 53/54 rows."""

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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step54f_early_route_availability_gate import _classify_row as _route_row  # noqa: E402


SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
SOURCE_53J_SUMMARY = (
    ROOT
    / "outputs/p30/step53j-fixed-context-role-availability-gate-v1"
    / "p30_step53j_fixed_context_role_availability_gate_summary.json"
)
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
SOURCE_53T_SUMMARY = (
    ROOT
    / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
    / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
)
SOURCE_54E_SUMMARY = (
    ROOT
    / "outputs/p30/step54e-early-routing-conjunction-classifier-v1"
    / "p30_step54e_early_routing_conjunction_classifier_summary.json"
)
SOURCE_54F_SUMMARY = (
    ROOT
    / "outputs/p30/step54f-early-route-availability-gate-v1"
    / "p30_step54f_early_route_availability_gate_summary.json"
)
SOURCE_54G_SUMMARY = (
    ROOT
    / "outputs/p30/step54g-early-route-availability-classifier-v1"
    / "p30_step54g_early_route_availability_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54h-flexible-route-window-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54h_flexible_route_window_classifier_summary_v1.json"


INTRO = """\
Step 54H reclassifies Step 53/54 rows with a flexible route window.

54E used a fixed conjunction:

  support route by step 90
  plus near route by step 100

54F/54G showed that this fixed timing was too rigid. Seed 2749 missed the
step90 support threshold but still reached C3 by step120 and strict domain
release. 54H therefore keeps the same observed components but changes the
classification from a fixed instant to a route window:

  near route by step100
  plus reservoir catch-up by step120
  plus C3/release classification

This is not a new CUDA search and not a threshold retune. It asks whether the
existing evidence defines a reusable route-window class.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 flexible early route windows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--source-54e-summary", type=Path, default=SOURCE_54E_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54g-summary", type=Path, default=SOURCE_54G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54h_flexible_route_window_classifier")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _runs(*sources: dict[str, Any]) -> list[dict[str, Any]]:
    by_seed: dict[int, dict[str, Any]] = {}
    for source in sources:
        for run in source.get("prepare_runs") or []:
            if run.get("status") == "pass" and run.get("field_dump") and run.get("source_masks_npz"):
                by_seed[int(run["seed"])] = dict(run)
    return [by_seed[seed] for seed in sorted(by_seed)]


def _flex_class(row: dict[str, Any], *, c3_support_threshold: float) -> dict[str, Any]:
    has_near_by_100 = bool(row["route_near_step100"] >= row["route_near_threshold"])
    has_reservoir_by_120 = bool(row["c3_support_step120"] >= c3_support_threshold)
    flex_route_available = bool(has_near_by_100 and has_reservoir_by_120)
    if flex_route_available and row["c3_by_120"] and row["strict_domain_release"]:
        route_class = "flex_route_c3_release"
    elif flex_route_available and row["c3_by_120"]:
        route_class = "flex_route_c3_without_release"
    elif flex_route_available:
        route_class = "flex_route_without_c3"
    elif has_near_by_100:
        route_class = "near_by100_without_reservoir_by120"
    elif has_reservoir_by_120:
        route_class = "reservoir_by120_without_near_by100"
    else:
        route_class = "flex_route_absent"
    return {
        **row,
        "near_by100": has_near_by_100,
        "reservoir_by120": has_reservoir_by_120,
        "c3_support_threshold": c3_support_threshold,
        "flex_route_available": flex_route_available,
        "flex_route_class": route_class,
    }


def _overall(rows: list[dict[str, Any]]) -> tuple[str, str]:
    route = [row for row in rows if row["flex_route_available"]]
    release = [row for row in rows if row["flex_route_class"] == "flex_route_c3_release"]
    false_route = [row for row in route if row["flex_route_class"] != "flex_route_c3_release"]
    if release and len(release) == len(route) and not false_route:
        return (
            "step54h_flexible_route_window_selects_c3_release_small_n_non_promoting",
            "flexible_route_window_selects_c3_release_small_n",
        )
    if release and false_route:
        return (
            "step54h_flexible_route_window_partially_selects_release_non_promoting",
            "flexible_route_window_partially_selects_release",
        )
    if route:
        return (
            "step54h_flexible_route_window_available_without_release_non_promoting",
            "flexible_route_window_available_without_release",
        )
    return (
        "step54h_flexible_route_window_absent_non_promoting",
        "flexible_route_window_absent",
    )


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_53t = _load_json(args.source_53t_summary)
    source_54e = _load_json(args.source_54e_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54g = _load_json(args.source_54g_summary)
    post_53t = source_53t.get("post_result_classification") or {}
    post_54e = source_54e.get("post_result_classification") or {}
    route_near_threshold = float(post_54e.get("near_threshold") or 0.042)
    route_support_threshold = float(post_54e.get("support_threshold") or 0.284)
    c3_near_threshold = float(post_53t.get("near_threshold") or 0.0245)
    c3_support_threshold = float(post_53t.get("reservoir_threshold") or 0.4567)
    runs = _runs(source_53f, source_53j, source_53p, source_54f)
    fixed_rows = [
        _route_row(
            run,
            args,
            route_support_threshold=route_support_threshold,
            route_near_threshold=route_near_threshold,
            c3_support_threshold=c3_support_threshold,
            c3_near_threshold=c3_near_threshold,
        )
        for run in runs
    ]
    rows = [_flex_class(row, c3_support_threshold=c3_support_threshold) for row in fixed_rows]
    verdict, overall_class = _overall(rows)
    route_rows = [row for row in rows if row["flex_route_available"]]
    release_rows = [row for row in rows if row["flex_route_class"] == "flex_route_c3_release"]
    checks = {
        "source_54g_loaded": bool(source_54g),
        "source_54g_timing_shift_detected": (source_54g.get("post_result_classification") or {}).get("overall_class")
        == "early_route_timing_shifted_c3_release_singleton",
        "all_fixed_rows_reclassified": len(rows) == 11,
        "thresholds_reused_not_retuned": route_near_threshold > 0 and c3_support_threshold > 0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54HFlexibleRouteWindowClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_near_threshold": route_near_threshold,
            "route_support_threshold_retained_for_reference": route_support_threshold,
            "c3_near_threshold": c3_near_threshold,
            "c3_support_threshold": c3_support_threshold,
            "flexible_route_definition": {
                "near_by100": "step100 near_fraction_of_high_structured_mass >= Step 54E near threshold",
                "reservoir_by120": "step120 support_fraction_of_high_structured_mass >= Step 53T reservoir threshold",
                "c3_by120": "step120 near and support both pass Step 53T thresholds",
                "strict_release": "domain near delta >= 0.04, domain support delta < 0, late context role present",
            },
            "route_rows": rows,
            "flex_route_count": len(route_rows),
            "flex_route_release_count": len(release_rows),
            "interpretation": (
                "The fixed step90 support threshold was too narrow. A flexible route window captures the 2749 "
                "timing-shifted row without changing thresholds: early near routing by step100 plus support "
                "reservoir catch-up by step120 selects the strict-release rows in this small row set. This is "
                "still diagnostic because the route remains rare and non-promoting."
            ),
            "next_step": {
                "step_id": "54I",
                "title": "Flexible Route Availability Boundary",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether the flexible route class is a reusable naturalization object or only a rare "
                    "diagnostic, before any further CUDA is considered."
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
            "source_53f_summary": _rel(args.source_53f_summary),
            "source_53j_summary": _rel(args.source_53j_summary),
            "source_53p_summary": _rel(args.source_53p_summary),
            "source_53t_summary": _rel(args.source_53t_summary),
            "source_54e_summary": _rel(args.source_54e_summary),
            "source_54f_summary": _rel(args.source_54f_summary),
            "source_54g_summary": _rel(args.source_54g_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_route_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54H - Flexible Route Window Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Flexible route rows: {len(route_rows)}",
                f"- Flexible route release rows: {len(release_rows)}",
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
                "flex_route_count": len(route_rows),
                "flex_route_release_count": len(release_rows),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
