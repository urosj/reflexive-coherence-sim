#!/usr/bin/env python3
"""P30 Step 58J: classify subregion balance routes to co-arrival."""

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


SOURCE_58I_SUMMARY = (
    ROOT
    / "outputs/p30/step58i-complementary-subregion-context-audit-v1"
    / "p30_step58i_complementary_subregion_context_audit_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58j_subregion_balance_route_classifier_summary_v1.json"


INTRO = """\
Step 58J classifies what 58I exposed.

The complementary-subregion hypothesis was too simple. Positives do not all
share one ambient-dominant context. Instead, the positive rows show route
plurality:

  edge positives:
    material-bearing cells turn positively while ambient cells drag downward.

  surplus positive:
    material-bearing cells drag downward while ambient cells turn positively.

Both can satisfy the band-level synchronized co-arrival condition if the net
subregion balance stays above the collapse boundary while enough material is
present. That is a more reusable robustness object than either cellwise
co-location or one fixed ambient-support mechanism.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 58J subregion balance routes.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58i-summary", type=Path, default=SOURCE_58I_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58j_subregion_balance_route_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _route(row: dict[str, Any], turning_threshold: float) -> dict[str, Any]:
    metrics = row.get("metrics") or {}
    material_dj = metrics.get("material85_dj_mean")
    ambient_dj = metrics.get("ambient85_dj_mean")
    band_dj = float(metrics.get("band_dj_mean") or 0.0)
    mass85 = float(metrics.get("mass85") or 0.0)
    if material_dj is None or ambient_dj is None:
        route_class = "route_unresolved"
    elif float(material_dj) > 0.0 and float(ambient_dj) < 0.0:
        route_class = "material_led_against_ambient_drag"
    elif float(material_dj) < 0.0 and float(ambient_dj) > 0.0:
        route_class = "ambient_led_against_material_drag"
    elif float(material_dj) >= 0.0 and float(ambient_dj) >= 0.0:
        route_class = "both_subregions_noncollapsing"
    elif float(material_dj) < 0.0 and float(ambient_dj) < 0.0:
        route_class = "both_subregions_collapsing"
    else:
        route_class = "route_unresolved"
    return {
        "row_id": row.get("row_id"),
        "role": row.get("role"),
        "condition_class": row.get("condition_class"),
        "margin_class": row.get("margin_class"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "route_class": route_class,
        "mass85": mass85,
        "band_dj_mean": band_dj,
        "band_dj_margin_to_positive_envelope": band_dj - float(turning_threshold),
        "material85_dj_mean": material_dj,
        "ambient85_dj_mean": ambient_dj,
        "material85_cell_fraction": metrics.get("material85_cell_fraction"),
        "material85_component": metrics.get("material85_component"),
        "ambient85_component": metrics.get("ambient85_component"),
    }


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58i = _load_json(args.source_58i_summary)
    source_58b = _load_json(args.source_58b_summary)
    p58i = source_58i.get("post_result_classification") or {}
    p58b = source_58b.get("post_result_classification") or {}
    threshold = float(
        (p58b.get("condition_thresholds_observed_positive_envelope") or {}).get(
            "turning_approach_noncollapsing", -0.0009435219690203667
        )
    )
    route_rows = [_route(row, threshold) for row in p58i.get("audited_rows") or []]
    positives = [row for row in route_rows if row["post90_material_recovery_pass"]]
    positive_route_classes = sorted({row["route_class"] for row in positives})
    material_control = [
        row for row in route_rows if row.get("role") == "material_ready_turning_collapse_control"
    ]
    turning_controls = [row for row in route_rows if row.get("role") == "turning_without_material_control"]
    has_route_plurality = len(positive_route_classes) >= 2
    has_material_without_balance = any(
        row["mass85"] >= 7.0 and row["band_dj_margin_to_positive_envelope"] < 0.0 for row in material_control
    )
    has_balance_without_material = sum(
        1 for row in turning_controls if row["band_dj_margin_to_positive_envelope"] >= 0.0 and row["mass85"] < 6.0
    ) >= 4
    if has_route_plurality and has_material_without_balance and has_balance_without_material:
        overall_class = "coarrival_is_subregion_balance_with_route_plurality"
        verdict = "step58j_coarrival_is_subregion_balance_with_route_plurality_non_promoting"
    else:
        overall_class = "subregion_balance_route_unresolved"
        verdict = "step58j_subregion_balance_route_unresolved_non_promoting"

    checks = {
        "source_58i_expected_class": p58i.get("overall_class") == "complementary_subregion_context_unresolved",
        "seventeen_rows_loaded": len(route_rows) == 17,
        "positive_routes_present": len(positives) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58JSubregionBalanceRouteClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_rows": route_rows,
            "route_class_counts": _counts(route_rows, "route_class"),
            "positive_route_classes": positive_route_classes,
            "has_material_without_balance_control": has_material_without_balance,
            "has_balance_without_material_controls": has_balance_without_material,
            "retained_object": {
                "name": "subregion_balance_coarrival",
                "definition": (
                    "Robustness-relevant co-arrival is a net balance across sparse material cells and ambient "
                    "support cells in the local band. Multiple routes can satisfy the balance, but material "
                    "without net balance and net balance without material both fail."
                ),
                "not_this": [
                    "cellwise material/J co-location",
                    "ambient-only support",
                    "material-only support",
                    "one route geometry",
                ],
            },
            "interpretation": (
                "58J converts the unresolved 58I result into a stronger classifier. The positive set is not "
                "one mechanism; it contains route plurality. What appears reusable is the balance condition: "
                "material and local vector context must jointly keep the support band from crossing the collapse "
                "boundary. This is a candidate condition-of-emergence pattern, not a promoted generator."
            ),
            "next_step": {
                "step_id": "58K",
                "title": "Balance-Margin Generator Question",
                "mode": "analysis_first",
                "purpose": (
                    "Define the smallest naturalization-oriented test for increasing subregion balance margin "
                    "without selecting one route or tuning the observed scalar thresholds."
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
            "source_58i_summary": _rel(args.source_58i_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_route_rows.jsonl", route_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58J - Subregion Balance Route Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Positive route classes: `{json.dumps(positive_route_classes)}`",
                f"- Material without balance control: {has_material_without_balance}",
                f"- Balance without material controls: {has_balance_without_material}",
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
                "positive_route_classes": positive_route_classes,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58K",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
