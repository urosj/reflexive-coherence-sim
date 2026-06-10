#!/usr/bin/env python3
"""P30 Step 59B: audit existing route families for balance-margin plurality."""

from __future__ import annotations

import argparse
from statistics import mean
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


SOURCE_59A_SUMMARY = (
    ROOT
    / "outputs/p30/step59a-bounded-balance-margin-naturalization-test-design-v1"
    / "p30_step59a_bounded_balance_margin_naturalization_test_design_summary.json"
)
SOURCE_58J_SUMMARY = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step59b-existing-balance-route-family-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59b_existing_balance_route_family_audit_summary_v1.json"


INTRO = """\
Step 59B audits whether balance-route plurality is native to any existing
source family.

Step 59A requires the next CUDA step, if any, to be a declared condition-family
test. The first check is therefore not "which row is best?" but:

  does any current family already express both positive balance routes,
  or is route plurality only visible when we compare families?

If route plurality is cross-family only, then one-source-family repetition
cannot be called naturalization. It can at most be an abundance baseline for a
single route.
"""


ROUTE_A = "material_led_against_ambient_drag"
ROUTE_B = "ambient_led_against_material_drag"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 59B existing balance-route families.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59a-summary", type=Path, default=SOURCE_59A_SUMMARY)
    parser.add_argument("--source-58j-summary", type=Path, default=SOURCE_58J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59b_existing_balance_route_family_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _family(row_id: str) -> str:
    if row_id.startswith("53f_"):
        return "53F_baseline_exact_c0_ring6_cap30"
    if row_id.startswith("53j_"):
        return "53J_context_role_availability"
    if row_id.startswith("53p_"):
        return "53P_pre_domain_near_carrier_availability"
    if row_id.startswith("54f_"):
        return "54F_early_route_availability"
    if row_id.startswith("54s_"):
        return "54S_inner_near_capture_availability"
    if row_id.startswith("55j_"):
        return "55J_interface_capture_lip_mass_preserving"
    return row_id.split("_seed")[0]


def _counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def _mean(values: list[float]) -> float | None:
    return float(mean(values)) if values else None


def _family_summary(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row["family"]), []).append(row)
    out = []
    for family, family_rows in sorted(grouped.items()):
        positives = [row for row in family_rows if row["post90_material_recovery_pass"]]
        balance_rows = [row for row in family_rows if float(row["band_dj_margin_to_positive_envelope"]) >= 0.0]
        material_rows = [row for row in family_rows if float(row["mass85"]) >= 6.056342601776123]
        positive_routes = sorted({row["route_class"] for row in positives})
        route_counts = _counts(family_rows, "route_class")
        if set(positive_routes) == {ROUTE_A, ROUTE_B}:
            family_class = "family_contains_positive_route_plurality"
        elif positives and positive_routes == [ROUTE_A]:
            family_class = "family_material_led_positive_only"
        elif positives and positive_routes == [ROUTE_B]:
            family_class = "family_ambient_led_positive_only"
        elif material_rows and not positives:
            family_class = "family_material_without_recovery"
        elif balance_rows and not positives:
            family_class = "family_balance_without_recovery"
        else:
            family_class = "family_no_recovery_route"
        out.append(
            {
                "family": family,
                "family_class": family_class,
                "row_count": len(family_rows),
                "positive_count": len(positives),
                "balance_margin_nonnegative_count": len(balance_rows),
                "material_available_count": len(material_rows),
                "positive_routes": positive_routes,
                "route_counts": route_counts,
                "row_ids": [row["row_id"] for row in family_rows],
                "positive_row_ids": [row["row_id"] for row in positives],
                "mean_mass85": _mean([float(row["mass85"]) for row in family_rows]),
                "mean_balance_margin": _mean(
                    [float(row["band_dj_margin_to_positive_envelope"]) for row in family_rows]
                ),
            }
        )
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59a = _load_json(args.source_59a_summary)
    source_58j = _load_json(args.source_58j_summary)
    p59a = source_59a.get("post_result_classification") or {}
    p58j = source_58j.get("post_result_classification") or {}
    rows = []
    for row in p58j.get("route_rows") or []:
        rows.append({**row, "family": _family(str(row["row_id"]))})
    families = _family_summary(rows)
    route_plurality_families = [
        row for row in families if row["family_class"] == "family_contains_positive_route_plurality"
    ]
    material_led_positive_families = [
        row for row in families if row["family_class"] == "family_material_led_positive_only"
    ]
    ambient_led_positive_families = [
        row for row in families if row["family_class"] == "family_ambient_led_positive_only"
    ]
    if not route_plurality_families and material_led_positive_families and ambient_led_positive_families:
        overall_class = "route_plurality_cross_family_not_family_native"
        verdict = "step59b_route_plurality_cross_family_not_family_native_non_promoting"
    elif route_plurality_families:
        overall_class = "route_plurality_family_candidate_exists"
        verdict = "step59b_route_plurality_family_candidate_exists_non_promoting"
    else:
        overall_class = "route_family_availability_unresolved"
        verdict = "step59b_route_family_availability_unresolved_non_promoting"

    checks = {
        "source_59a_expected_class": p59a.get("overall_class")
        == "bounded_balance_margin_naturalization_contract_defined",
        "seventeen_rows_loaded": len(rows) == 17,
        "families_present": len(families) >= 5,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step59BExistingBalanceRouteFamilyAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "route_rows": rows,
            "family_rows": families,
            "route_plurality_families": route_plurality_families,
            "material_led_positive_families": material_led_positive_families,
            "ambient_led_positive_families": ambient_led_positive_families,
            "interpretation": (
                "59B shows whether the Step 58 balance relation belongs to one existing source family or is "
                "only visible across families. Cross-family route plurality is useful evidence, but it is not "
                "yet a native family-level generator."
            ),
            "next_step": {
                "step_id": "59C",
                "title": "Balance Failure-Mode Decomposition",
                "mode": "analysis_only",
                "purpose": (
                    "Classify which balance components fail in the material-only, balance-only, and route-specific "
                    "rows before designing any CUDA condition-family test."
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
            "source_59a_summary": _rel(args.source_59a_summary),
            "source_58j_summary": _rel(args.source_58j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_family_rows.jsonl", families)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 59B - Existing Balance-Route Family Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Route-plurality families: {len(route_plurality_families)}",
                f"- Material-led positive families: {len(material_led_positive_families)}",
                f"- Ambient-led positive families: {len(ambient_led_positive_families)}",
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
                "route_plurality_families": len(route_plurality_families),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "59C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
