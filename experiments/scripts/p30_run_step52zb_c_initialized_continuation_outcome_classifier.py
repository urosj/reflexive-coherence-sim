#!/usr/bin/env python3
"""P30 Step 52ZB: classify the 52ZA C-initialized continuation outcome."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZA_SUMMARY = (
    ROOT
    / "outputs/p30/step52za-late-band-c-initialized-continuation-validation-v1"
    / "p30_step52za_late_band_c_initialized_continuation_validation_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52zb-c-initialized-continuation-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zb_c_initialized_continuation_outcome_classifier_summary_v1.json"


INTRO = """\
Step 52ZB classifies what 52ZA actually showed.

52ZA was meant to test whether late-band native C states can be carried forward
as staged C-initialized continuation candidates. The first naive classification
looked like a containment hold, but the corrected metric showed the opposite
boundary: both exported late-band C fields began with high-surface pixels above
the declared background floor and then fell below that floor before the first
continuation dump.

So 52ZB does not ask how to improve the C chain. It asks what this observation
means for the naturalization method. If a property disappears when only C is
restored, the property is not C-field-native in the replay sense. The missing
object is runtime context: flux, operator/readback state, domain/homeostat
phase, identity/event state, or their live coupling.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify Step 52ZA C-initialized continuation outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52za-summary", type=Path, default=SOURCE_52ZA_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zb_c_initialized_continuation_outcome_classifier")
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


def _row_summary(row: dict[str, Any]) -> dict[str, Any]:
    source = row.get("source_metrics") or {}
    first = (row.get("field_rows") or [{}])[0]
    final = (row.get("field_rows") or [{}])[-1]
    return {
        "row_id": row.get("row_id"),
        "source_step": row.get("source_step"),
        "row_class": row.get("classification"),
        "source_global_peak_c": source.get("global_peak_c"),
        "source_high_pixel_count": source.get("high_pixel_count"),
        "first_dump_step": first.get("step"),
        "first_global_peak_c": first.get("global_peak_c"),
        "first_high_pixel_count": first.get("high_pixel_count"),
        "final_dump_step": final.get("step"),
        "final_global_peak_c": final.get("global_peak_c"),
        "final_high_pixel_count": final.get("high_pixel_count"),
        "source_to_first_global_peak_delta": row.get("source_to_first_global_peak_delta"),
        "source_to_first_high_pixel_delta": row.get("source_to_first_high_pixel_delta"),
        "support_fraction_delta_low_structured": row.get("support_fraction_delta"),
        "near_fraction_delta_low_structured": row.get("near_fraction_delta"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_52za_summary)
    classification = source.get("post_result_classification") or {}
    rows = classification.get("row_metrics") or []
    row_summaries = [_row_summary(row) for row in rows]

    all_reset = bool(rows) and all(
        row.get("classification") == "cinit_high_surface_reset_below_background_floor" for row in rows
    )
    all_had_source_high = bool(rows) and all(
        ((row.get("source_metrics") or {}).get("high_pixel_count") or 0) > 0 for row in rows
    )
    all_lost_by_first = bool(rows) and all(
        (((row.get("field_rows") or [{}])[0]).get("high_pixel_count") or 0) == 0 for row in rows
    )
    all_claim_bounded = all(
        item
        in classification.get("not_claimed", [])
        for item in ["exact replay", "native runtime restore", "naturalization"]
    )

    if all_reset and all_had_source_high and all_lost_by_first:
        overall_class = "c_only_replay_loses_late_surface_context"
        verdict = "step52zb_c_only_replay_loses_late_surface_context_non_promoting"
    else:
        overall_class = "c_initialized_continuation_outcome_unresolved"
        verdict = "step52zb_c_initialized_continuation_outcome_unresolved_non_promoting"

    checks = {
        "source_52za_loaded": bool(source),
        "source_52za_completed": source.get("phase_status") == "completed_c_initialized_continuation_validation",
        "two_rows_available": len(rows) == 2,
        "both_source_rows_had_high_surface": all_had_source_high,
        "both_lost_high_surface_by_first_dump": all_lost_by_first,
        "claim_ceiling_preserved": all_claim_bounded,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZBCInitializedContinuationOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "row_summaries": row_summaries,
            "interpretation": (
                "The late-band surface did not survive as a C-only replay object. "
                "The observation demotes staged C-initialized chaining for this property and redirects "
                "the arc toward runtime-context dependency."
            ),
            "method_lesson": (
                "Naturalization cannot be inferred from carrying forward C alone when the expressed "
                "property depends on live PDE context. The next step should classify which context "
                "channels differ between the native source row and the staged C restart."
            ),
            "next_step": {
                "step_id": "52ZC",
                "title": "Runtime-Context Dependency Contrast",
                "mode": "analysis_only",
                "purpose": (
                    "Compare native source fields at steps 280/300 against the first staged continuation dumps "
                    "to classify whether the missing support is scalar amplitude, flux, gradient/operator, "
                    "readback, domain phase, or their coupling."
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
        "source_artifacts": {"source_52za_summary": _rel(args.source_52za_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZB - C-Initialized Continuation Outcome Classifier",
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
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZC",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
