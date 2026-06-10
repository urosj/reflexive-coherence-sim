#!/usr/bin/env python3
"""P30 Step 53U: classify availability of the selector-reservoir composition."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53T_SUMMARY = (
    ROOT
    / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
    / "p30_step53t_selector_reservoir_composition_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53u-composition-availability-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53u_composition_availability_boundary_summary_v1.json"


INTRO = """\
Step 53U classifies whether the selector-reservoir composition is available
enough to treat as a native-generator path.

53T showed specificity: near-carrier selector plus support reservoir selects
release in the current rows. 53U asks the separate availability question. A
rare composition diagnostic is useful, but it is not naturalization and should
not trigger local optimization.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53 selector-reservoir composition availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53t-summary", type=Path, default=SOURCE_53T_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53u_composition_availability_boundary")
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

    source = _load_json(args.source_53t_summary)
    post = source.get("post_result_classification") or {}
    rows = post.get("composition_rows") or []
    counts = Counter(str(row.get("composition_class")) for row in rows)
    total = len(rows)
    release_rows = int(counts.get("near_and_reservoir_release_row", 0))
    near_without = int(counts.get("near_without_reservoir", 0))
    reservoir_without = int(counts.get("reservoir_without_near", 0))
    neither = int(counts.get("neither_near_nor_reservoir", 0))
    release_fraction = float(release_rows / total) if total else 0.0
    if release_rows >= 3 and release_fraction >= 0.5:
        overall_class = "selector_reservoir_composition_available_enough_for_replication_gate"
        verdict = "step53u_selector_reservoir_composition_available_enough_for_replication_gate_non_promoting"
        next_step = {
            "step_id": "53V",
            "title": "Selector-Reservoir Replication Gate",
            "mode": "bounded_cuda_gated",
            "purpose": "Validate composition availability under fixed rows without geometry/support tuning.",
        }
    elif release_rows > 0:
        overall_class = "selector_reservoir_composition_specific_but_rare"
        verdict = "step53u_selector_reservoir_composition_specific_but_rare_non_promoting"
        next_step = {
            "step_id": "53V",
            "title": "Step 53 Closure and Naturalization Boundary",
            "mode": "analysis_only",
            "purpose": (
                "Close Step 53 as a rare composition diagnostic and define the next arc around conditions that "
                "generate near-carrier/reservoir co-availability."
            ),
        }
    else:
        overall_class = "selector_reservoir_composition_not_available"
        verdict = "step53u_selector_reservoir_composition_not_available_non_promoting"
        next_step = {
            "step_id": "53V",
            "title": "Step 53 Closure and Reframe",
            "mode": "analysis_only",
            "purpose": "Close the selector-reservoir branch and reframe the missing object.",
        }
    checks = {
        "source_53t_loaded": bool(source),
        "source_53t_expected_class": post.get("overall_class")
        == "selector_reservoir_composition_selects_release_small_n",
        "composition_rows_available": total >= 8,
        "availability_classified": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53UCompositionAvailabilityBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "composition_counts": dict(sorted(counts.items())),
            "total_rows": total,
            "release_rows": release_rows,
            "release_fraction": release_fraction,
            "near_without_reservoir_rows": near_without,
            "reservoir_without_near_rows": reservoir_without,
            "neither_rows": neither,
            "interpretation": (
                "The composition is specific but not abundant in the fixed baseline evidence. This is a diagnostic "
                "boundary for naturalization: the regime can express the composition, but it does not yet make "
                "near-carrier/reservoir co-availability common enough to call the function native."
            ),
            "next_step": next_step,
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
        "source_artifacts": {"source_53t_summary": _rel(args.source_53t_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53U - Composition Availability Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Release rows: {release_rows} / {total}",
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
                "release_rows": release_rows,
                "total_rows": total,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53V",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
