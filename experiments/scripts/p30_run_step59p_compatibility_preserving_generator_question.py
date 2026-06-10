#!/usr/bin/env python3
"""P30 Step 59P: define the compatibility-preserving generator question."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59p-compatibility-preserving-generator-question-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59p_compatibility_preserving_generator_question_summary_v1.json"
SOURCE_59O = (
    ROOT
    / "outputs/p30/step59o-material-balance-compatibility-slice-v1"
    / "p30_step59o_material_balance_compatibility_slice_summary.json"
)


INTRO = """\
Step 59P converts the 59O compatible-edge result into a bounded generator
question.

The question is no longer how to add balance to a material anchor. It is how
to preserve or reproduce the observed CM4 edge relation. 59P therefore tests
whether the compatible rows share a minimal reusable relation that also
rejects the material-only, balance-only, and 59K route-conversion controls.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define the P30 Step 59P compatibility-preserving generator question.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59o", type=Path, default=SOURCE_59O)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59p_compatibility_preserving_generator_question")
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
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


def _row_relation(row: dict[str, Any], *, mass_floor_threshold: float, edge_margin_threshold: float) -> dict[str, Any]:
    material = float(row.get("material85_component") or 0.0)
    ambient = float(row.get("ambient85_component") or 0.0)
    mass85 = float(row.get("mass85") or 0.0)
    margin = float(row.get("band_dj_margin_to_positive_envelope") or 0.0)
    mass_floor_pass = mass85 >= mass_floor_threshold
    opposed_components = material * ambient < 0.0
    edge_margin_pass = margin >= edge_margin_threshold
    relation_pass = mass_floor_pass and opposed_components and edge_margin_pass
    actual_cm4 = row.get("compatibility_class") == "CM4_material_balance_compatible_edge"
    if relation_pass:
        relation_class = "counterbalanced_high_mass_edge_relation"
    elif mass_floor_pass and opposed_components and not edge_margin_pass:
        relation_class = "high_mass_counterbalanced_margin_deficit"
    elif opposed_components and edge_margin_pass and not mass_floor_pass:
        relation_class = "counterbalanced_balance_edge_low_mass"
    elif mass_floor_pass and edge_margin_pass and not opposed_components:
        relation_class = "high_mass_balance_edge_no_opposition"
    elif mass_floor_pass:
        relation_class = "material_floor_without_balance_edge"
    elif edge_margin_pass:
        relation_class = "balance_edge_without_material_floor"
    else:
        relation_class = "subthreshold_no_relation"
    return {
        "row_id": row.get("row_id"),
        "source_role": row.get("source_role"),
        "condition_class": row.get("condition_class"),
        "route_class": row.get("route_class"),
        "actual_compatibility_class": row.get("compatibility_class"),
        "actual_cm4_compatible": actual_cm4,
        "mass85": mass85,
        "material85_component": material,
        "ambient85_component": ambient,
        "band_dj_margin_to_positive_envelope": margin,
        "mass_floor_threshold": mass_floor_threshold,
        "edge_margin_threshold": edge_margin_threshold,
        "mass_floor_pass": mass_floor_pass,
        "opposed_components": opposed_components,
        "edge_margin_pass": edge_margin_pass,
        "relation_pass": relation_pass,
        "relation_class": relation_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59o = _load_json(args.source_59o)
    post_59o = _post(source_59o)
    rows = [
        _row_relation(
            row,
            mass_floor_threshold=args.mass_floor_threshold,
            edge_margin_threshold=args.edge_margin_threshold,
        )
        for row in post_59o.get("archive_rows") or []
    ]
    true_positives = [row for row in rows if row["relation_pass"] and row["actual_cm4_compatible"]]
    false_positives = [row for row in rows if row["relation_pass"] and not row["actual_cm4_compatible"]]
    false_negatives = [row for row in rows if (not row["relation_pass"]) and row["actual_cm4_compatible"]]
    high_mass_margin_deficits = [row for row in rows if row["relation_class"] == "high_mass_counterbalanced_margin_deficit"]
    low_mass_balance_edges = [row for row in rows if row["relation_class"] == "counterbalanced_balance_edge_low_mass"]
    high_mass_no_opposition = [row for row in rows if row["relation_class"] == "high_mass_balance_edge_no_opposition"]
    if true_positives and not false_positives and not false_negatives:
        overall_class = "counterbalanced_high_mass_edge_selects_cm4_material_balance_compatibility"
        verdict = "step59p_counterbalanced_high_mass_edge_generator_question_defined_non_promoting"
    else:
        overall_class = "counterbalanced_high_mass_edge_relation_incomplete"
        verdict = "step59p_counterbalanced_high_mass_edge_relation_incomplete_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59o_expected_class": post_59o.get("overall_class")
        == "material_balance_composition_exists_as_route_plural_compatible_edge",
        "relation_selects_all_cm4_edges": len(true_positives) == int(post_59o.get("compatible_edge_count") or 0),
        "relation_has_no_false_positives": not false_positives,
        "relation_has_no_false_negatives": not false_negatives,
        "near_miss_classes_present": bool(high_mass_margin_deficits or low_mass_balance_edges or high_mass_no_opposition),
    }
    result = {
        "schema_name": "P30Step59PCompatibilityPreservingGeneratorQuestionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_generator_question",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "relation_name": "counterbalanced_high_mass_edge_relation",
            "relation_definition": (
                "A CM4 material/balance compatible edge is selected by high material-band mass, opposed "
                "material/ambient subregion components, and a non-negative balance edge margin. This is a "
                "relation among subregions, not an additive ingredient list."
            ),
            "thresholds": {
                "mass_floor_threshold": args.mass_floor_threshold,
                "edge_margin_threshold": args.edge_margin_threshold,
            },
            "relation_rows": rows,
            "true_positive_count": len(true_positives),
            "false_positive_count": len(false_positives),
            "false_negative_count": len(false_negatives),
            "high_mass_margin_deficit_count": len(high_mass_margin_deficits),
            "low_mass_balance_edge_count": len(low_mass_balance_edges),
            "high_mass_no_opposition_count": len(high_mass_no_opposition),
            "generator_question": (
                "Can the regime preserve or reproduce the counterbalanced high-mass edge relation through "
                "evolution, increasing availability without converting the row to material-only, balance-only, "
                "or route-converted classes?"
            ),
            "do_not_do": [
                "do not add balance context to a material anchor as an ingredient",
                "do not optimize mass alone",
                "do not optimize balance margin alone",
                "do not force one route class",
            ],
            "next_step": {
                "step_id": "59Q",
                "title": "Counterbalanced Edge Near-Miss Design Boundary",
                "mode": "analysis_first",
                "purpose": (
                    "Use the near-miss classes to define the smallest bounded candidate that tests whether "
                    "a margin-deficit or low-mass edge can be moved toward the CM4 relation without additive "
                    "composition assumptions."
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
        "source_artifacts": {"source_59o": _rel(args.source_59o)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_relation_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59P - Compatibility-Preserving Generator Question",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Relation",
                "",
                "counterbalanced_high_mass_edge_relation",
                "",
                "## Counts",
                "",
                f"- True positives: {len(true_positives)}",
                f"- False positives: {len(false_positives)}",
                f"- False negatives: {len(false_negatives)}",
                f"- High-mass margin deficits: {len(high_mass_margin_deficits)}",
                f"- Low-mass balance edges: {len(low_mass_balance_edges)}",
                f"- High-mass no-opposition rows: {len(high_mass_no_opposition)}",
                "",
                "CUDA: none; analysis-only over 59O.",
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
                "next_step": "59Q",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
