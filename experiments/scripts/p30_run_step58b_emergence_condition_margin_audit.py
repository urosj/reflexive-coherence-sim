#!/usr/bin/env python3
"""P30 Step 58B: audit margin inside the robustness emergence condition triad."""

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


SOURCE_58A_SUMMARY = (
    ROOT
    / "outputs/p30/step58a-robustness-emergence-conditions-classifier-v1"
    / "p30_step58a_robustness_emergence_conditions_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58b_emergence_condition_margin_audit_summary_v1.json"


INTRO = """\
Step 58B asks whether the emergence condition triad has margin.

58A showed that recovery appears when three conditions co-occur:

  approach material availability,
  step90 material floor,
  and non-collapsing J_outward during the 85-to-90 approach.

But Step 57 already warned that the composite may be a positive-envelope
boundary. 58B therefore asks a different robustness question:

  do recovery rows have surplus across the conditions,
  or are they merely sitting on the weakest-positive thresholds?

Robustness cannot be inferred from exact boundary co-presence. It requires
condition surplus, redundancy, or context coupling that gives the relation
room to survive variation.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 58B emergence condition margins.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58a-summary", type=Path, default=SOURCE_58A_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58b_emergence_condition_margin_audit")
    parser.add_argument("--zero-epsilon", type=float, default=1e-12)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _margin_class(row: dict[str, Any], zero_epsilon: float) -> str:
    margins = row.get("condition_margins") or {}
    if not row.get("post90_material_recovery_pass"):
        if row.get("condition_count") == 3:
            return "negative_full_triad_leak"
        if row.get("condition_count") == 2:
            return "negative_two_condition_near_miss"
        if row.get("condition_count") == 1:
            return "negative_single_condition_component"
        return "negative_no_condition"
    min_margin = min(float(value) for value in margins.values())
    zero_count = sum(1 for value in margins.values() if abs(float(value)) <= zero_epsilon)
    if zero_count:
        return "positive_boundary_edge"
    if min_margin > 0.0:
        return "positive_surplus_condition_candidate"
    return "positive_margin_unresolved"


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row[key])
        out[value] = out.get(value, 0) + 1
    return out


def _compact(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "row_id": row.get("row_id"),
        "coformation_class": row.get("coformation_class"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "condition_class": row.get("condition_class"),
        "margin_class": row.get("margin_class"),
        "condition_values": row.get("condition_values"),
        "condition_margins": row.get("condition_margins"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58a = _load_json(args.source_58a_summary)
    p58a = source_58a.get("post_result_classification") or {}
    rows = []
    for row in p58a.get("condition_rows") or []:
        item = dict(row)
        item["margin_class"] = _margin_class(item, float(args.zero_epsilon))
        rows.append(item)
    positives = [row for row in rows if row["post90_material_recovery_pass"]]
    surplus = [row for row in positives if row["margin_class"] == "positive_surplus_condition_candidate"]
    edge = [row for row in positives if row["margin_class"] == "positive_boundary_edge"]
    two_condition_near = [row for row in rows if row["margin_class"] == "negative_two_condition_near_miss"]
    single_components = [row for row in rows if row["margin_class"] == "negative_single_condition_component"]

    if surplus and edge:
        overall_class = "emergence_conditions_present_but_positive_set_margin_sparse"
        verdict = "step58b_emergence_conditions_present_but_positive_set_margin_sparse_non_promoting"
        next_title = "Surplus Context Source Audit"
        next_purpose = "Ask what distinguishes the surplus positive context from edge positives and near-miss negatives."
    elif surplus and not edge:
        overall_class = "emergence_condition_surplus_present_across_positive_set"
        verdict = "step58b_emergence_condition_surplus_present_across_positive_set_non_promoting"
        next_title = "Surplus Robustness Validation"
        next_purpose = "Validate whether surplus condition co-presence survives broader contexts."
    else:
        overall_class = "emergence_condition_triad_is_boundary_only"
        verdict = "step58b_emergence_condition_triad_is_boundary_only_non_promoting"
        next_title = "Condition Reframe"
        next_purpose = "Do not design from the triad; search for a different emergence condition."

    checks = {
        "source_58a_expected_class": p58a.get("overall_class")
        == "emergence_condition_triad_selects_recovery_but_components_leak",
        "seventeen_rows_loaded": len(rows) == 17,
        "positive_rows_present": len(positives) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58BEmergenceConditionMarginAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "condition_thresholds_observed_positive_envelope": p58a.get("condition_thresholds_observed_positive_envelope"),
            "margin_rows": rows,
            "margin_class_counts": _counts(rows, "margin_class"),
            "surplus_positive_rows": [_compact(row) for row in surplus],
            "edge_positive_rows": [_compact(row) for row in edge],
            "two_condition_near_miss_rows": [_compact(row) for row in two_condition_near],
            "single_condition_component_rows": [_compact(row) for row in single_components],
            "interpretation": (
                "58B shows why condition co-presence is still not robustness. The triad exists, but the positive "
                "set has sparse margin: two positives sit on the observed envelope boundary and only one positive "
                "has surplus across the triad. Robustness therefore likely requires a surplus context, not simply "
                "the logical conjunction of the three conditions."
            ),
            "next_step": {
                "step_id": "58C",
                "title": next_title,
                "mode": "analysis_only",
                "purpose": next_purpose,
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
            "source_58a_summary": _rel(args.source_58a_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_margin_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58B - Emergence Condition Margin Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Surplus positives: {len(surplus)}",
                f"- Edge positives: {len(edge)}",
                f"- Two-condition near misses: {len(two_condition_near)}",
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
                "surplus_positive_count": len(surplus),
                "edge_positive_count": len(edge),
                "two_condition_near_miss_count": len(two_condition_near),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
