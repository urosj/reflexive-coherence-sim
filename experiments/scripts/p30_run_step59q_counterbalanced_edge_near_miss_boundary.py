#!/usr/bin/env python3
"""P30 Step 59Q: classify near misses around the CM4 compatibility edge."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59q-counterbalanced-edge-near-miss-boundary-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59q_counterbalanced_edge_near_miss_boundary_summary_v1.json"
SOURCE_59P = (
    ROOT
    / "outputs/p30/step59p-compatibility-preserving-generator-question-v1"
    / "p30_step59p_compatibility_preserving_generator_question_summary.json"
)
SOURCE_59L = (
    ROOT
    / "outputs/p30/step59l-external-funded-context-lip-verdict-v1"
    / "p30_step59l_external_funded_context_lip_verdict_summary.json"
)


INTRO = """\
Step 59Q classifies the near-miss surfaces around the CM4 material/balance
compatible edge.

59P found a relation that selects the CM4 rows without false positives:
high material-band mass, opposed material/ambient components, and a
non-negative balance edge. 59Q asks what kind of next step follows from that
relation without falling back into additive repair.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59Q counterbalanced-edge near-miss boundaries.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59p", type=Path, default=SOURCE_59P)
    parser.add_argument("--source-59l", type=Path, default=SOURCE_59L)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59q_counterbalanced_edge_near_miss_boundary")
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


def _classify_boundary(row: dict[str, Any], converted_ids: set[str]) -> dict[str, Any]:
    relation_class = row.get("relation_class")
    if relation_class == "counterbalanced_high_mass_edge_relation":
        boundary_class = "cm4_reference_edge"
        repair_status = "preserve_relation_not_repair"
    elif relation_class == "high_mass_counterbalanced_margin_deficit":
        boundary_class = "margin_deficit_with_material_and_opposition"
        repair_status = (
            "additive_balance_repair_rejected_by_59k"
            if row.get("row_id") in converted_ids
            else "balance_repair_unproven_high_risk"
        )
    elif relation_class == "counterbalanced_balance_edge_low_mass":
        boundary_class = "mass_deficit_with_balance_and_opposition"
        repair_status = "material_floor_repair_unproven_additive_risk"
    elif relation_class == "high_mass_balance_edge_no_opposition":
        boundary_class = "opposition_deficit_with_mass_and_margin"
        repair_status = "route_opposition_generator_needed"
    else:
        boundary_class = "subthreshold_or_mixed_boundary"
        repair_status = "not_a_minimal_next_candidate"
    return {
        "row_id": row.get("row_id"),
        "relation_class": relation_class,
        "boundary_class": boundary_class,
        "repair_status": repair_status,
        "route_class": row.get("route_class"),
        "mass85": row.get("mass85"),
        "material85_component": row.get("material85_component"),
        "ambient85_component": row.get("ambient85_component"),
        "band_dj_margin_to_positive_envelope": row.get("band_dj_margin_to_positive_envelope"),
        "actual_compatibility_class": row.get("actual_compatibility_class"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59p = _load_json(args.source_59p)
    source_59l = _load_json(args.source_59l)
    p59p = _post(source_59p)
    p59l = _post(source_59l)
    converted_ids = {str(row.get("baseline_53p_row_id")) for row in p59l.get("seed_comparisons") or []}
    rows = [_classify_boundary(row, converted_ids) for row in p59p.get("relation_rows") or []]
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["boundary_class"]] = counts.get(row["boundary_class"], 0) + 1
    rejected_margin_rows = [
        row for row in rows if row["repair_status"] == "additive_balance_repair_rejected_by_59k"
    ]
    cm4_reference_rows = [row for row in rows if row["boundary_class"] == "cm4_reference_edge"]
    low_mass_rows = [row for row in rows if row["boundary_class"] == "mass_deficit_with_balance_and_opposition"]
    no_opposition_rows = [row for row in rows if row["boundary_class"] == "opposition_deficit_with_mass_and_margin"]
    if cm4_reference_rows and rejected_margin_rows and low_mass_rows and no_opposition_rows:
        overall_class = "near_miss_surfaces_define_edge_preservation_before_repair"
        verdict = "step59q_near_miss_surfaces_define_edge_preservation_before_repair_non_promoting"
    else:
        overall_class = "near_miss_surface_boundary_incomplete"
        verdict = "step59q_near_miss_surface_boundary_incomplete_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59p_expected_class": p59p.get("overall_class")
        == "counterbalanced_high_mass_edge_selects_cm4_material_balance_compatibility",
        "cm4_reference_edges_present": len(cm4_reference_rows) == 3,
        "margin_deficit_additive_repair_rejected": len(rejected_margin_rows) >= 2,
        "low_mass_boundary_present": bool(low_mass_rows),
        "opposition_boundary_present": bool(no_opposition_rows),
    }
    result = {
        "schema_name": "P30Step59QCounterbalancedEdgeNearMissBoundarySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_near_miss_boundary",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "boundary_rows": rows,
            "boundary_class_counts": counts,
            "interpretation": (
                "The near misses split into different missing functions. High-mass margin-deficit rows are "
                "not safe next repair targets because 59K already tested an additive balance-context repair "
                "on that family and converted them to balance-only compensation. Low-mass balance edges and "
                "opposition-deficit rows expose other missing functions, but repairing them by adding the "
                "missing ingredient would repeat the same composability error. The next step should inspect "
                "the CM4 reference edges temporally and ask what preserves the relation before any repair run."
            ),
            "next_step": {
                "step_id": "59R",
                "title": "CM4 Compatible-Edge Trajectory Timing Audit",
                "mode": "analysis_first",
                "purpose": (
                    "Inspect the CM4 reference edge trajectories to determine when mass floor, component "
                    "opposition, and edge margin co-form. Do this before choosing any CUDA perturbation or "
                    "near-miss repair."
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
            "source_59p": _rel(args.source_59p),
            "source_59l": _rel(args.source_59l),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_boundary_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59Q - Counterbalanced Edge Near-Miss Boundary",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Boundary Counts",
                "",
                json.dumps(counts, indent=2, sort_keys=True),
                "",
                "CUDA: none; analysis-only.",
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
                "next_step": "59R",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
