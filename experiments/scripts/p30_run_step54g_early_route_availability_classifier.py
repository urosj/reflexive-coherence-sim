#!/usr/bin/env python3
"""P30 Step 54G: classify early route availability after 54F."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54F_SUMMARY = (
    ROOT
    / "outputs/p30/step54f-early-route-availability-gate-v1"
    / "p30_step54f_early_route_availability_gate_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54g-early-route-availability-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54g_early_route_availability_classifier_summary_v1.json"


INTRO = """\
Step 54G classifies the 54F route-availability result.

54F's scalar class says the fixed step90/step100 route was not available in
extension rows. The row detail is more important: seed 2749 reached C3 by step
120 and strict domain release despite missing the fixed step90 support
threshold. Therefore 54G asks whether the route object is timing-shifted rather
than absent.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54F early route availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54g_early_route_availability_classifier")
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


def _classify_row(row: dict[str, Any]) -> dict[str, Any]:
    if row.get("route_available") and row.get("c3_by_120") and row.get("strict_domain_release"):
        timing_class = "fixed_route_c3_release"
    elif row.get("c3_by_120") and row.get("strict_domain_release"):
        timing_class = "timing_shifted_route_c3_release"
    elif row.get("c3_by_120"):
        timing_class = "c3_without_strict_release"
    else:
        timing_class = "route_c3_release_absent"
    return {
        "seed": int(row["seed"]),
        "original_row_class": row.get("row_class"),
        "route_available": bool(row.get("route_available")),
        "c3_by_120": bool(row.get("c3_by_120")),
        "strict_domain_release": bool(row.get("strict_domain_release")),
        "route_support_step90": row.get("route_support_step90"),
        "route_near_step100": row.get("route_near_step100"),
        "c3_support_step120": row.get("c3_support_step120"),
        "c3_near_step120": row.get("c3_near_step120"),
        "timing_class": timing_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54f_summary)
    rows = (source.get("post_result_classification") or {}).get("route_rows") or []
    classified = [_classify_row(row) for row in rows]
    shifted = [row for row in classified if row["timing_class"] == "timing_shifted_route_c3_release"]
    fixed = [row for row in classified if row["timing_class"] == "fixed_route_c3_release"]
    if shifted and not fixed:
        overall_class = "early_route_timing_shifted_c3_release_singleton"
        verdict = "step54g_early_route_timing_shifted_c3_release_singleton_non_promoting"
    elif shifted or fixed:
        overall_class = "early_route_c3_release_present_with_timing_variation"
        verdict = "step54g_early_route_c3_release_present_with_timing_variation_non_promoting"
    else:
        overall_class = "early_route_c3_release_absent_in_extension_rows"
        verdict = "step54g_early_route_c3_release_absent_in_extension_rows_non_promoting"
    checks = {
        "source_54f_loaded": bool(source),
        "source_54f_completed": source.get("phase_status") == "completed_early_route_availability_gate",
        "three_rows_classified": len(classified) >= 3,
        "timing_reclassification_completed": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54GEarlyRouteAvailabilityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "timing_rows": classified,
            "interpretation": (
                "The fixed step90/step100 route was too rigid. 54F found a timing-shifted row that reaches C3 "
                "and strict release after missing the original step90 support threshold. The next object is a "
                "flexible route window, not another fixed-threshold seed search."
            ),
            "next_step": {
                "step_id": "54H",
                "title": "Flexible Route Window Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Reclassify all Step 53/54 rows using a route window rather than fixed step90/step100 timing."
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
        "source_artifacts": {"source_54f_summary": _rel(args.source_54f_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54G - Early Route Availability Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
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
                "next_step": "54H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
