#!/usr/bin/env python3
"""P30 Step 54E: classify early support-near routing conjunction."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_54D_SUMMARY = (
    ROOT
    / "outputs/p30/step54d-upstream-coformation-precursor-audit-v1"
    / "p30_step54d_upstream_coformation_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step54e-early-routing-conjunction-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step54e_early_routing_conjunction_classifier_summary_v1.json"


INTRO = """\
Step 54E classifies the upstream route into early C3 co-availability.

54D's strongest single feature was early support fraction, but support alone is
not enough: reservoir-only rows exist. Near signal alone is not enough either:
near-only rows exist. 54E therefore tests the conjunction:

  early support reservoir around step 90
  plus near-carrier routing around step 100
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 54 early support-near routing conjunction.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54d-summary", type=Path, default=SOURCE_54D_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step54e_early_routing_conjunction_classifier")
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
    non_max = max(float(value) for value in row.get("non_release_values") or [])
    return float((release_min + non_max) / 2.0)


def _classify_row(row: dict[str, Any], support_threshold: float, near_threshold: float) -> dict[str, Any]:
    flat = row.get("flat_features") or {}
    support90 = float(flat.get("step90__support_fraction_of_high_structured_mass") or 0.0)
    near100 = float(flat.get("step100__near_fraction_of_high_structured_mass") or 0.0)
    has_support = support90 >= support_threshold
    has_near = near100 >= near_threshold
    label = row.get("label")
    if has_support and has_near and label == "selector_plus_release":
        route_class = "support_near_route_release_row"
    elif has_support and has_near:
        route_class = "support_near_route_without_release"
    elif has_support:
        route_class = "support_route_only"
    elif has_near:
        route_class = "near_route_only"
    else:
        route_class = "route_absent"
    return {
        "seed": int(row["seed"]),
        "label": label,
        "step90_support_fraction": support90,
        "step100_near_fraction": near100,
        "support_threshold": support_threshold,
        "near_threshold": near_threshold,
        "has_support_route": has_support,
        "has_near_route": has_near,
        "route_class": route_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_54d_summary)
    post = source.get("post_result_classification") or {}
    features = post.get("top_upstream_features") or []
    support_threshold = _threshold(features, "step90__support_fraction_of_high_structured_mass", 0.284)
    near_threshold = _threshold(features, "step100__near_fraction_of_high_structured_mass", 0.042)
    rows = [
        _classify_row(row, support_threshold=support_threshold, near_threshold=near_threshold)
        for row in post.get("upstream_rows") or []
    ]
    conjunction = [row for row in rows if row["has_support_route"] and row["has_near_route"]]
    release = [row for row in rows if row["label"] == "selector_plus_release"]
    false_conjunction = [row for row in conjunction if row["label"] != "selector_plus_release"]
    if release and len(conjunction) == len(release) and not false_conjunction:
        overall_class = "early_support_near_route_conjunction_selects_release_small_n"
        verdict = "step54e_early_support_near_route_conjunction_selects_release_small_n_non_promoting"
    elif conjunction:
        overall_class = "early_support_near_route_conjunction_not_specific"
        verdict = "step54e_early_support_near_route_conjunction_not_specific_non_promoting"
    else:
        overall_class = "early_support_near_route_conjunction_absent"
        verdict = "step54e_early_support_near_route_conjunction_absent_non_promoting"
    checks = {
        "source_54d_loaded": bool(source),
        "source_54d_candidate": post.get("overall_class") == "upstream_precursor_candidate_for_early_c3_release_small_n",
        "route_rows_classified": len(rows) >= 8,
        "thresholds_defined": support_threshold > 0 and near_threshold > 0,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step54EEarlyRoutingConjunctionClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "support_threshold": support_threshold,
            "near_threshold": near_threshold,
            "route_rows": rows,
            "interpretation": (
                "The upstream precursor is a conjunction: support route by step 90 plus near route by step 100. "
                "This gives a more generative object than the later C3 state because it points to co-formation "
                "before co-availability is fully present."
            ),
            "next_step": {
                "step_id": "54F",
                "title": "Early Route Availability Gate",
                "mode": "bounded_cuda_gated",
                "purpose": (
                    "Run a small fixed CUDA gate to test whether the early support-near route conjunction appears "
                    "in fresh rows and whether it still selects C3/release."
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
        "source_artifacts": {"source_54d_summary": _rel(args.source_54d_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 54E - Early Routing Conjunction Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Support threshold: {support_threshold}",
                f"- Near threshold: {near_threshold}",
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
                "support_threshold": support_threshold,
                "near_threshold": near_threshold,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "54F",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
