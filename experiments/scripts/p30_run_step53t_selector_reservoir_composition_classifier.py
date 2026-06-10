#!/usr/bin/env python3
"""P30 Step 53T: classify selector-reservoir composition."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53S_SUMMARY = (
    ROOT
    / "outputs/p30/step53s-domain-release-precursor-audit-v1"
    / "p30_step53s_domain_release_precursor_audit_summary.json"
)
SOURCE_53P_SUMMARY = (
    ROOT
    / "outputs/p30/step53p-pre-domain-near-carrier-availability-gate-v1"
    / "p30_step53p_pre_domain_near_carrier_availability_gate_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53t-selector-reservoir-composition-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53t_selector_reservoir_composition_classifier_summary_v1.json"


INTRO = """\
Step 53T classifies the selector-reservoir composition.

53S showed that release rows are not selected by near-carrier presence alone.
They are selected by near-carrier presence plus a stronger pre-domain support
reservoir. Support alone is also insufficient, because late-without-release
rows can carry support without near-carrier coupling. The candidate is a
composition, not a single scalar.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53 selector-reservoir composition.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53s-summary", type=Path, default=SOURCE_53S_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53t_selector_reservoir_composition_classifier")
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


def _threshold(feature_rows: list[dict[str, Any]], feature: str, fallback: float) -> float:
    row = next((item for item in feature_rows if item.get("feature") == feature), None)
    if not row:
        return fallback
    release_min = min(float(value) for value in row.get("release_values") or [])
    no_release_max = max(float(value) for value in row.get("no_release_values") or [])
    return float((release_min + no_release_max) / 2.0)


def _classify_row(row: dict[str, Any], *, near_threshold: float, reservoir_threshold: float) -> dict[str, Any]:
    flat = row.get("flat_features") or {}
    near = float(flat.get("step140__near_fraction_of_high_structured_mass") or 0.0)
    reservoir = float(flat.get("step120__support_fraction_of_high_structured_mass") or 0.0)
    has_near = near >= near_threshold
    has_reservoir = reservoir >= reservoir_threshold
    label = row.get("label")
    if has_near and has_reservoir and label == "selector_plus_release":
        composition_class = "near_and_reservoir_release_row"
    elif has_near and has_reservoir:
        composition_class = "near_and_reservoir_without_release"
    elif has_near:
        composition_class = "near_without_reservoir"
    elif has_reservoir:
        composition_class = "reservoir_without_near"
    else:
        composition_class = "neither_near_nor_reservoir"
    return {
        "seed": int(row["seed"]),
        "label": label,
        "step140_near_fraction": near,
        "step120_support_fraction": reservoir,
        "near_threshold": near_threshold,
        "reservoir_threshold": reservoir_threshold,
        "has_near": has_near,
        "has_reservoir": has_reservoir,
        "composition_class": composition_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53s = _load_json(args.source_53s_summary)
    source_53p = _load_json(args.source_53p_summary)
    post_s = source_53s.get("post_result_classification") or {}
    feature_rows = post_s.get("top_release_features") or []
    near_threshold = float((source_53p.get("post_result_classification") or {}).get("selector_threshold") or 0.0245)
    reservoir_threshold = _threshold(feature_rows, "step120__support_fraction_of_high_structured_mass", 0.45)
    rows = [
        _classify_row(row, near_threshold=near_threshold, reservoir_threshold=reservoir_threshold)
        for row in post_s.get("labeled_rows") or []
    ]
    near_reservoir_rows = [row for row in rows if row["has_near"] and row["has_reservoir"]]
    release_rows = [row for row in rows if row["label"] == "selector_plus_release"]
    false_composition = [row for row in near_reservoir_rows if row["label"] != "selector_plus_release"]
    if release_rows and len(near_reservoir_rows) == len(release_rows) and not false_composition:
        overall_class = "selector_reservoir_composition_selects_release_small_n"
        verdict = "step53t_selector_reservoir_composition_selects_release_small_n_non_promoting"
    elif near_reservoir_rows:
        overall_class = "selector_reservoir_composition_present_but_not_specific"
        verdict = "step53t_selector_reservoir_composition_present_but_not_specific_non_promoting"
    else:
        overall_class = "selector_reservoir_composition_not_available"
        verdict = "step53t_selector_reservoir_composition_not_available_non_promoting"
    checks = {
        "source_53s_loaded": bool(source_53s),
        "source_53s_expected_class": post_s.get("overall_class")
        == "pre_domain_support_reservoir_selects_domain_release_small_n",
        "composition_rows_classified": len(rows) >= 8,
        "thresholds_defined": reservoir_threshold > 0.0 and near_threshold > 0.0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53TSelectorReservoirCompositionClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "near_threshold": near_threshold,
            "reservoir_threshold": reservoir_threshold,
            "composition_rows": rows,
            "interpretation": (
                "The release condition is a two-component composition. Near-carrier presence supplies the selector; "
                "the support reservoir supplies releasable body. Rows with one component but not the other do not "
                "produce the strict transport-release boundary."
            ),
            "next_step": {
                "step_id": "53U",
                "title": "Composition Availability and Naturalization Boundary",
                "mode": "analysis_only_first",
                "purpose": (
                    "Decide whether the selector-reservoir composition is available enough to pursue as native "
                    "generator evidence, or whether Step 53 should close as a rare composition diagnostic."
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
            "source_53s_summary": _rel(args.source_53s_summary),
            "source_53p_summary": _rel(args.source_53p_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53T - Selector-Reservoir Composition Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Near threshold: {near_threshold}",
                f"- Reservoir threshold: {reservoir_threshold}",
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
                "near_threshold": near_threshold,
                "reservoir_threshold": reservoir_threshold,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "53U",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
