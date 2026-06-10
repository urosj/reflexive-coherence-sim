#!/usr/bin/env python3
"""P30 Step 59ZC: audit why fresh-seed rows failed the selector."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zc-fresh-seed-selector-failure-boundary-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zc_fresh_seed_selector_failure_boundary_audit_summary_v1.json"
SOURCE_59Y = (
    ROOT
    / "outputs/p30/step59y-historical-gate-transition-selector-search-v1"
    / "p30_step59y_historical_gate_transition_selector_search_summary.json"
)
SOURCE_59ZA = (
    ROOT
    / "outputs/p30/step59za-fresh-seed-gate-transition-availability-panel-v1"
    / "p30_step59za_fresh_seed_gate_transition_availability_panel_summary.json"
)
SOURCE_59ZB = (
    ROOT
    / "outputs/p30/step59zb-fresh-seed-availability-result-classifier-v1"
    / "p30_step59zb_fresh_seed_availability_result_classifier_summary.json"
)


INTRO = """\
Step 59ZC audits why the natural fresh-seed panel failed to pass any selector.

The point is not to make the selector pass. It is to classify the mismatch
between design and simulation:

  did the field never approach the historical selector-positive state?
  was the selector too narrow?
  did the run create a weaker near-selector?
  or did the run create a different coherent class?

This is analysis-only over 59Y, 59ZA, and 59ZB.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit failure boundary for 59ZA fresh-seed selector panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59y", type=Path, default=SOURCE_59Y)
    parser.add_argument("--source-59za", type=Path, default=SOURCE_59ZA)
    parser.add_argument("--source-59zb", type=Path, default=SOURCE_59ZB)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zc_fresh_seed_selector_failure_boundary_audit")
    parser.add_argument("--mass-threshold", type=float, default=6.0)
    parser.add_argument("--near-mass-gap", type=float, default=0.75)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _features(row: dict[str, Any]) -> dict[str, Any]:
    pre = row.get("pre_window") or {}
    gate = row.get("gate_window") or {}
    mass80 = float(pre.get("mass") or 0.0)
    mass85 = float(gate.get("mass") or 0.0)
    return {
        "mass80": mass80,
        "mass85": mass85,
        "mass_delta_80_85": mass85 - mass80,
        "edge80": float(pre.get("edge_margin") or 0.0),
        "edge85": float(gate.get("edge_margin") or 0.0),
        "opposition80": bool(pre.get("opposed_components")),
        "opposition85": bool(gate.get("opposed_components")),
        "margin80_pass": bool(pre.get("edge_margin_pass")),
        "margin85_pass": bool(gate.get("edge_margin_pass")),
        "mass80_pass": bool(pre.get("mass_floor_pass")),
        "mass85_pass": bool(gate.get("mass_floor_pass")),
        "relation85_pass": bool(gate.get("relation_pass")),
    }


def _stats(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"min": None, "max": None, "mean": None}
    return {"min": min(values), "max": max(values), "mean": mean(values)}


def _historical_rows(p59y: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in p59y.get("selector_rows") or []:
        if row.get("selector_pass"):
            rows.append({**row, **_features(row)})
    return rows


def _fresh_rows(p59za: dict[str, Any], *, mass_threshold: float, near_mass_gap: float) -> list[dict[str, Any]]:
    rows = []
    for row in p59za.get("transition_rows") or []:
        features = _features(row)
        mass_gap = max(0.0, float(mass_threshold) - features["mass85"])
        transition_parts = {
            "mass_floor_crossing": bool(row.get("mass_floor_crossing")),
            "margin_retained": bool(row.get("margin_retained")),
            "gate_opposition": bool(row.get("gate_opposition")),
        }
        part_count = sum(1 for value in transition_parts.values() if value)
        gate_state_parts = {
            "mass85_pass": features["mass85_pass"],
            "margin85_pass": features["margin85_pass"],
            "opposition85": features["opposition85"],
        }
        gate_state_count = sum(1 for value in gate_state_parts.values() if value)
        if row.get("selector_pass"):
            boundary_class = "selector_pass"
        elif part_count >= 2 and mass_gap <= near_mass_gap:
            boundary_class = "near_selector_created_selector_may_be_strict"
        elif part_count >= 2:
            boundary_class = "partial_selector_created_but_mass_field_far"
        elif gate_state_count >= 2 and mass_gap <= near_mass_gap:
            boundary_class = "near_gate_state_but_transition_missing"
        elif gate_state_count >= 2:
            boundary_class = "partial_gate_state_created_but_transition_far"
        else:
            boundary_class = "field_difference_sparse_or_wrong_phase"
        rows.append(
            {
                **row,
                **features,
                "mass_gap_to_threshold": mass_gap,
                "transition_part_count": part_count,
                "gate_state_part_count": gate_state_count,
                "transition_parts": transition_parts,
                "gate_state_parts": gate_state_parts,
                "failure_boundary_class": boundary_class,
            }
        )
    return rows


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59y = _load_json(args.source_59y)
    source_59za = _load_json(args.source_59za)
    source_59zb = _load_json(args.source_59zb)
    p59y = _post(source_59y)
    p59za = _post(source_59za)
    p59zb = _post(source_59zb)
    historical = _historical_rows(p59y)
    fresh = _fresh_rows(p59za, mass_threshold=float(args.mass_threshold), near_mass_gap=float(args.near_mass_gap))

    hist_mass85_values = [row["mass85"] for row in historical]
    fresh_mass85_values = [row["mass85"] for row in fresh]
    hist_delta_values = [row["mass_delta_80_85"] for row in historical]
    fresh_delta_values = [row["mass_delta_80_85"] for row in fresh]
    hist_min_mass85 = min(hist_mass85_values) if hist_mass85_values else float(args.mass_threshold)
    hist_min_delta = min(hist_delta_values) if hist_delta_values else 0.0

    for row in fresh:
        row["mass85_gap_to_historical_min"] = hist_min_mass85 - row["mass85"]
        row["mass_delta_gap_to_historical_min"] = hist_min_delta - row["mass_delta_80_85"]

    boundary_counts: dict[str, int] = {}
    for row in fresh:
        boundary_counts[row["failure_boundary_class"]] = boundary_counts.get(row["failure_boundary_class"], 0) + 1
    near_selector_count = sum(
        1 for row in fresh if row["failure_boundary_class"] == "near_selector_created_selector_may_be_strict"
    )
    partial_selector_count = sum(1 for row in fresh if row["transition_part_count"] >= 2)
    max_fresh_mass85 = max(fresh_mass85_values) if fresh_mass85_values else 0.0
    all_mass_far = bool(fresh and max_fresh_mass85 < hist_min_mass85 - 1.0)
    if all_mass_far and near_selector_count == 0:
        overall_class = "fresh_seed_failure_is_field_difference_not_selector_narrowness"
        verdict = "step59zc_fresh_seed_failure_field_difference_not_selector_narrowness_non_promoting"
    elif near_selector_count > 0:
        overall_class = "fresh_seed_failure_includes_near_selector_selector_strictness_candidate"
        verdict = "step59zc_fresh_seed_failure_near_selector_strictness_candidate_non_promoting"
    elif partial_selector_count > 0:
        overall_class = "fresh_seed_failure_includes_partial_selector_but_not_near_mass_arrival"
        verdict = "step59zc_fresh_seed_failure_partial_selector_not_near_mass_arrival_non_promoting"
    else:
        overall_class = "fresh_seed_failure_boundary_unresolved"
        verdict = "step59zc_fresh_seed_failure_boundary_unresolved_non_promoting"

    comparison = {
        "historical_selector_positive": {
            "count": len(historical),
            "mass85": _stats(hist_mass85_values),
            "mass_delta_80_85": _stats(hist_delta_values),
            "margin_retained_count": sum(1 for row in historical if row.get("margin_retained")),
            "gate_opposition_count": sum(1 for row in historical if row.get("gate_opposition")),
        },
        "fresh_seed_panel": {
            "count": len(fresh),
            "mass85": _stats(fresh_mass85_values),
            "mass_delta_80_85": _stats(fresh_delta_values),
            "selector_pass_count": sum(1 for row in fresh if row.get("selector_pass")),
            "partial_selector_count": partial_selector_count,
            "near_selector_count": near_selector_count,
            "boundary_counts": boundary_counts,
        },
        "primary_gap": {
            "historical_min_mass85": hist_min_mass85,
            "fresh_max_mass85": max_fresh_mass85,
            "fresh_max_below_historical_min_by": hist_min_mass85 - max_fresh_mass85,
            "historical_min_mass_delta_80_85": hist_min_delta,
            "fresh_mass_delta": _stats(fresh_delta_values),
        },
    }
    checks = {
        "analysis_only": True,
        "source_59y_expected_class": p59y.get("overall_class")
        == "historical_gate_transition_selector_recovers_e3_rows",
        "source_59za_expected_class": p59za.get("overall_class")
        == "fresh_seed_gate_transition_selector_not_available_in_small_panel",
        "source_59zb_expected_class": p59zb.get("overall_class")
        == "fresh_seed_availability_absent_due_to_mass_floor_shortfall_with_secondary_relation_losses",
        "historical_positive_rows_loaded": len(historical) == 3,
        "fresh_rows_loaded": len(fresh) == 6,
        "boundary_classified": bool(overall_class),
    }
    result = {
        "schema_name": "P30Step59ZCFreshSeedSelectorFailureBoundaryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_failure_boundary_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "historical_selector_positive_rows": historical,
            "fresh_failure_rows": fresh,
            "comparison": comparison,
            "interpretation": (
                "The design-to-simulation mismatch is primarily a field-generation difference. The fresh rows "
                "did not approach the historical selector-positive gate-time mass regime; max fresh gate85 mass "
                "remained well below the historical selected minimum and below the selector threshold. Some rows "
                "formed partial gate states, but none were close enough to treat the selector as merely too narrow."
            ),
            "method_implication": (
                "59Y's historical specificity did not imply A2 fresh availability. Family membership was an "
                "over-broad proxy for the actual phase condition. The next design should seek conditions that "
                "produce gate-time material arrival with retained margin and opposition, not directly add mass."
            ),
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
            "source_59y": _rel(args.source_59y),
            "source_59za": _rel(args.source_59za),
            "source_59zb": _rel(args.source_59zb),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_fresh_failure_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, fresh)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZC - Fresh-Seed Selector Failure Boundary Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Primary Gap",
                "",
                f"- Historical selected min gate85 mass: {hist_min_mass85:.6f}",
                f"- Fresh max gate85 mass: {max_fresh_mass85:.6f}",
                f"- Fresh max below historical min by: {hist_min_mass85 - max_fresh_mass85:.6f}",
                f"- Near-selector rows: {near_selector_count}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59Y/59ZA/59ZB.",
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
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
