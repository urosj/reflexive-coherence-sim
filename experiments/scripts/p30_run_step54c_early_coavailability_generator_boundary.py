#!/usr/bin/env python3
"""P30 Step 54C: classify the early co-availability generator boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54B_SUMMARY = (
    ROOT
    / "outputs/p30/step54b-coavailability-formation-trajectory-audit-v1"
    / "p30_step54b_coavailability_formation_trajectory_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54c-early-coavailability-generator-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54c_early_coavailability_generator_boundary_summary_v1.json"


INTRO = """\
Step 54C classifies the early co-availability boundary.

54B showed that release rows reach C3 co-availability by step 120. Rows with
only support reservoir follow a late-without-release path. Rows with only near
carrier follow a near-only path. Therefore the question is no longer whether
either component is useful alone; the next object is the upstream condition
that makes both components appear together early.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 early co-availability boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54b-summary", type=Path, default=SOURCE_54B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54c_early_coavailability_generator_boundary")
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

    source = _load_json(args.source_54b_summary)
    trajectories = (source.get("post_result_classification") or {}).get("trajectories") or []
    release = [row for row in trajectories if row.get("trajectory_class") == "early_c3_coavailability_composes_to_release"]
    reservoir_only = [row for row in trajectories if row.get("trajectory_class") == "reservoir_only_trajectory"]
    near_only = [row for row in trajectories if row.get("trajectory_class") == "near_only_trajectory"]
    no_component = [row for row in trajectories if row.get("trajectory_class") == "no_component_trajectory"]
    if release and reservoir_only and near_only:
        overall_class = "early_c3_coavailability_required_component_split_confirmed"
        verdict = "step54c_early_c3_coavailability_required_component_split_confirmed_non_promoting"
    elif release:
        overall_class = "early_c3_coavailability_boundary_underclassified"
        verdict = "step54c_early_c3_coavailability_boundary_underclassified_non_promoting"
    else:
        overall_class = "early_c3_coavailability_not_supported"
        verdict = "step54c_early_c3_coavailability_not_supported_non_promoting"
    checks = {
        "source_54b_loaded": bool(source),
        "source_54b_expected_class": (source.get("post_result_classification") or {}).get("overall_class")
        == "early_c3_coavailability_by_step120_selects_release_small_n",
        "release_rows_present": bool(release),
        "single_component_controls_present": bool(reservoir_only and near_only),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54CEarlyCoAvailabilityGeneratorBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "counts": {
                "release_early_c3_rows": len(release),
                "reservoir_only_rows": len(reservoir_only),
                "near_only_rows": len(near_only),
                "no_component_rows": len(no_component),
            },
            "interpretation": (
                "Early C3 is not reducible to either near carrier or reservoir alone. The generator problem is "
                "upstream co-formation: what event or trajectory creates both components by step 120?"
            ),
            "next_step": {
                "step_id": "54D",
                "title": "Upstream Co-Formation Precursor Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Audit steps 40-110 in existing rows to identify event or field precursors that lead to early "
                    "C3 co-availability."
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
        "source_artifacts": {"source_54b_summary": _rel(args.source_54b_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54C - Early Co-Availability Generator Boundary",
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
                "next_step": "54D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
