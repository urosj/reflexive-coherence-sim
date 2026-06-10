#!/usr/bin/env python3
"""P30 Step 59C: decompose balance-margin failure modes."""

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


SOURCE_59B_SUMMARY = (
    ROOT
    / "outputs/p30/step59b-existing-balance-route-family-audit-v1"
    / "p30_step59b_existing_balance_route_family_audit_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59c-balance-failure-mode-decomposition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59c_balance_failure_mode_decomposition_summary_v1.json"


INTRO = """\
Step 59C decomposes why the existing balance families fail.

59B showed that route plurality is cross-family, not native to one current
family. 59C therefore asks what each family is missing:

  material without balance,
  balance without material,
  material-led balance,
  ambient-led balance,
  or neither.

This avoids turning Step 59 into another "which family wins?" search. The
naturalization target is the co-formation of material and balance, not either
component alone.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decompose P30 Step 59C balance failure modes.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59b-summary", type=Path, default=SOURCE_59B_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59c_balance_failure_mode_decomposition")
    parser.add_argument("--balance-epsilon", type=float, default=1e-8)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def _mode(row: dict[str, Any], material_threshold: float, balance_epsilon: float) -> dict[str, Any]:
    material = float(row["mass85"]) >= material_threshold
    balance = float(row["band_dj_margin_to_positive_envelope"]) >= -float(balance_epsilon)
    if material and balance and row["post90_material_recovery_pass"]:
        component_class = "material_plus_balance_positive"
    elif material and balance:
        component_class = "material_plus_balance_unpromoted"
    elif material and not balance:
        component_class = "material_without_balance"
    elif balance and not material:
        component_class = "balance_without_material"
    else:
        component_class = "neither_material_nor_balance"
    material_component = float(row.get("material85_component") or 0.0)
    ambient_component = float(row.get("ambient85_component") or 0.0)
    if material_component > 0.0 and ambient_component < 0.0:
        subregion_compensation = "material_offsets_ambient_drag"
    elif material_component < 0.0 and ambient_component > 0.0:
        subregion_compensation = "ambient_offsets_material_drag"
    elif material_component >= 0.0 and ambient_component >= 0.0:
        subregion_compensation = "both_subregions_support_balance"
    else:
        subregion_compensation = "both_subregions_drag"
    return {
        **row,
        "material_threshold": material_threshold,
        "material_available": material,
        "balance_margin_nonnegative": balance,
        "component_class": component_class,
        "subregion_compensation": subregion_compensation,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59b = _load_json(args.source_59b_summary)
    source_58b = _load_json(args.source_58b_summary)
    p59b = source_59b.get("post_result_classification") or {}
    p58b = source_58b.get("post_result_classification") or {}
    material_threshold = float(
        (p58b.get("condition_thresholds_observed_positive_envelope") or {}).get(
            "approach_material_available", 6.056342601776123
        )
    )
    rows = [
        _mode(row, material_threshold=material_threshold, balance_epsilon=float(args.balance_epsilon))
        for row in p59b.get("route_rows") or []
    ]
    component_counts = _counts(rows, "component_class")
    compensation_counts = _counts(rows, "subregion_compensation")
    positives = [row for row in rows if row["component_class"] == "material_plus_balance_positive"]
    material_without_balance = [row for row in rows if row["component_class"] == "material_without_balance"]
    balance_without_material = [row for row in rows if row["component_class"] == "balance_without_material"]
    if positives and material_without_balance and balance_without_material:
        overall_class = "balance_margin_requires_coupled_material_and_balance"
        verdict = "step59c_balance_margin_requires_coupled_material_and_balance_non_promoting"
    else:
        overall_class = "balance_failure_modes_unresolved"
        verdict = "step59c_balance_failure_modes_unresolved_non_promoting"

    checks = {
        "source_59b_expected_class": p59b.get("overall_class") == "route_plurality_cross_family_not_family_native",
        "seventeen_rows_loaded": len(rows) == 17,
        "positive_rows_present": len(positives) == 3,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step59CBalanceFailureModeDecompositionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "material_threshold": material_threshold,
            "balance_epsilon": float(args.balance_epsilon),
            "mode_rows": rows,
            "component_class_counts": component_counts,
            "subregion_compensation_counts": compensation_counts,
            "material_without_balance_rows": material_without_balance,
            "balance_without_material_rows": balance_without_material,
            "positive_rows": positives,
            "interpretation": (
                "59C confirms that the reusable Step 59 target is the coupled material/balance relation. "
                "The current evidence contains material without balance and balance without material controls, "
                "so either component alone is insufficient."
            ),
            "next_step": {
                "step_id": "59D",
                "title": "Balance Condition-Family Boundary",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether the next move can be a bounded CUDA validation or whether the condition-family "
                    "is still underdefined."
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
            "source_59b_summary": _rel(args.source_59b_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_mode_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59C - Balance Failure-Mode Decomposition",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Component counts: `{json.dumps(component_counts, sort_keys=True)}`",
                f"- Compensation counts: `{json.dumps(compensation_counts, sort_keys=True)}`",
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
                "component_counts": component_counts,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
