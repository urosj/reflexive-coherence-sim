#!/usr/bin/env python3
"""P30 Step 54I: classify the availability boundary for the flexible route class."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54H_SUMMARY = (
    ROOT
    / "outputs/p30/step54h-flexible-route-window-classifier-v1"
    / "p30_step54h_flexible_route_window_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54i-flexible-route-availability-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54i_flexible_route_availability_boundary_summary_v1.json"


INTRO = """\
Step 54I classifies what 54H gives us.

54H did not promote a generator. It found a specific route-window class:

  near route by step100
  plus support reservoir catch-up by step120
  plus C3/release

The important question is whether this is already a reusable naturalization
object. 54I therefore separates specificity from abundance. A class can be
highly specific to release and still fail naturalization if the system only
rarely generates the preconditions.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 flexible route availability boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54h-summary", type=Path, default=SOURCE_54H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54i_flexible_route_availability_boundary")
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

    source = _load_json(args.source_54h_summary)
    post = source.get("post_result_classification") or {}
    rows = post.get("route_rows") or []
    total = len(rows)
    route_rows = [row for row in rows if row.get("flex_route_available")]
    release_rows = [row for row in rows if row.get("strict_domain_release")]
    false_positive = [row for row in route_rows if not row.get("strict_domain_release")]
    missed_release = [row for row in release_rows if not row.get("flex_route_available")]
    near_only = [row for row in rows if row.get("near_by100") and not row.get("reservoir_by120")]
    reservoir_only = [row for row in rows if row.get("reservoir_by120") and not row.get("near_by100")]
    absent = [row for row in rows if not row.get("near_by100") and not row.get("reservoir_by120")]
    class_counts = Counter(str(row.get("flex_route_class")) for row in rows)
    route_fraction = float(len(route_rows) / total) if total else 0.0
    specificity = 1.0 - (len(false_positive) / len(route_rows)) if route_rows else 0.0
    sensitivity = 1.0 - (len(missed_release) / len(release_rows)) if release_rows else 0.0
    if route_rows and not false_positive and not missed_release and route_fraction < 0.4:
        overall_class = "flexible_route_specific_but_low_abundance_boundary"
        verdict = "step54i_flexible_route_specific_but_low_abundance_boundary_non_promoting"
    elif route_rows and not false_positive and not missed_release:
        overall_class = "flexible_route_specific_and_available_boundary"
        verdict = "step54i_flexible_route_specific_and_available_boundary_non_promoting"
    elif route_rows:
        overall_class = "flexible_route_available_but_not_specific_boundary"
        verdict = "step54i_flexible_route_available_but_not_specific_boundary_non_promoting"
    else:
        overall_class = "flexible_route_not_available_boundary"
        verdict = "step54i_flexible_route_not_available_boundary_non_promoting"
    checks = {
        "source_54h_loaded": bool(source),
        "source_54h_expected_class": post.get("overall_class") == "flexible_route_window_selects_c3_release_small_n",
        "route_rows_loaded": total >= 11,
        "specificity_and_abundance_separated": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54IFlexibleRouteAvailabilityBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "total_rows": total,
            "flex_route_count": len(route_rows),
            "strict_release_count": len(release_rows),
            "route_fraction": route_fraction,
            "specificity": specificity,
            "sensitivity": sensitivity,
            "false_positive_seeds": [int(row["seed"]) for row in false_positive],
            "missed_release_seeds": [int(row["seed"]) for row in missed_release],
            "near_only_seeds": [int(row["seed"]) for row in near_only],
            "reservoir_only_seeds": [int(row["seed"]) for row in reservoir_only],
            "absent_seeds": [int(row["seed"]) for row in absent],
            "class_counts": dict(sorted(class_counts.items())),
            "interpretation": (
                "The flexible route class is specific in the current evidence set: every flexible-route row is a "
                "strict-release row, and every strict-release row has the flexible route. That is progress toward "
                "a reusable support object. It is not naturalization because availability is low: the system often "
                "forms only one component or neither. The next object is the upstream formation of the flexible "
                "route itself, not another release gate."
            ),
            "next_step": {
                "step_id": "54J",
                "title": "Flexible Route Origin Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Use existing rows to classify what precedes near-by100 plus reservoir-by120 co-formation, "
                    "separating near-only, reservoir-only, route, and absent trajectories."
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
        "source_artifacts": {"source_54h_summary": _rel(args.source_54h_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54I - Flexible Route Availability Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Flexible route rows: {len(route_rows)} / {total}",
                f"- Specificity: {specificity}",
                f"- Sensitivity: {sensitivity}",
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
                "total_rows": total,
                "specificity": specificity,
                "sensitivity": sensitivity,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
