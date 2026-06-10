#!/usr/bin/env python3
"""P30 Step 59ZK: classify endpoint-closure component gaps."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zk-endpoint-closure-component-gap-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zk_endpoint_closure_component_gap_classifier_summary_v1.json"
SOURCE_59ZJ = (
    ROOT
    / "outputs/p30/step59zj-endpoint-closed-backchain-revision-v1"
    / "p30_step59zj_endpoint_closed_backchain_revision_summary.json"
)


INTRO = """\
Step 59ZK classifies how endpoint closure fails after 59ZJ.

59ZJ showed that a decomposed backchain pass is not enough. 59ZK asks what the
non-passing rows actually express:

  endpoint mass without retained relation
  retained relation without endpoint mass
  component backchain without endpoint closure
  known endpoint-closed positive surface

This is the composability guard in operational form. We do not assume that a
mass-rich row and a relation-stable row can simply be combined into the desired
whole. We first classify the half-objects and ask what kind of generator gap
they expose.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59ZJ endpoint closure component gaps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59zj", type=Path, default=SOURCE_59ZJ)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zk_endpoint_closure_component_gap_classifier")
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


def _gap_class(row: dict[str, Any]) -> str:
    endpoint_mass = bool(row.get("endpoint_mass_floor_pass"))
    margin = bool(row.get("margin_retained"))
    opposition = bool(row.get("opposition85"))
    relation = margin and opposition
    backchain_pass = row.get("backchain_class") == "backchain_condition_pass"
    if row.get("revised_endpoint_class") == "endpoint_closed_backchain_pass":
        return "known_endpoint_closed_positive_surface"
    if backchain_pass and relation and not endpoint_mass:
        return "component_backchain_relation_stable_mass_shortfall"
    if endpoint_mass and not relation:
        if margin and not opposition:
            return "endpoint_mass_with_margin_missing_opposition"
        if opposition and not margin:
            return "endpoint_mass_with_opposition_missing_margin"
        return "endpoint_mass_without_relation"
    if relation and not endpoint_mass:
        return "relation_stable_without_endpoint_mass"
    parts = row.get("backchain_parts") or {}
    if parts.get("preloaded_band") and parts.get("sufficient_gate_arrival") and not endpoint_mass:
        return "arrival_components_without_endpoint_mass"
    if parts.get("margin_retained") or parts.get("gate_opposition"):
        return "partial_relation_without_endpoint_mass"
    return "no_endpoint_closure_components"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    p59zj = _post(_load_json(args.source_59zj))
    rows = list(p59zj.get("classified_rows") or [])
    classified_rows = []
    for row in rows:
        gap = _gap_class(row)
        classified_rows.append(
            {
                "row_id": row.get("row_id"),
                "seed": row.get("seed"),
                "family": row.get("family"),
                "route": row.get("route"),
                "audit_source": row.get("audit_source"),
                "source_step": row.get("source_step"),
                "backchain_class": row.get("backchain_class"),
                "revised_endpoint_class": row.get("revised_endpoint_class"),
                "gap_class": gap,
                "band_mass80": row.get("band_mass80"),
                "band_mass85": row.get("band_mass85"),
                "mass_delta_80_85": row.get("mass_delta_80_85"),
                "endpoint_mass_floor_pass": row.get("endpoint_mass_floor_pass"),
                "margin_retained": row.get("margin_retained"),
                "opposition85": row.get("opposition85"),
                "backchain_parts": row.get("backchain_parts"),
            }
        )

    class_counts = Counter(row["gap_class"] for row in classified_rows)
    source_gap_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    route_gap_counts: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for row in classified_rows:
        source_gap_counts[str(row.get("audit_source"))][str(row["gap_class"])] += 1
        route_gap_counts[str(row.get("route") or row.get("family"))][str(row["gap_class"])] += 1

    mass_without_relation = [
        row for row in classified_rows if str(row["gap_class"]).startswith("endpoint_mass_with")
    ]
    relation_without_mass = [
        row
        for row in classified_rows
        if row["gap_class"]
        in {
            "relation_stable_without_endpoint_mass",
            "component_backchain_relation_stable_mass_shortfall",
        }
    ]
    component_shortfall = [
        row for row in classified_rows if row["gap_class"] == "component_backchain_relation_stable_mass_shortfall"
    ]
    if mass_without_relation and relation_without_mass:
        overall_class = "endpoint_closure_gap_splits_into_mass_rich_relation_fragile_and_relation_stable_mass_short_halves"
        verdict = "step59zk_endpoint_closure_gap_splits_into_complementary_halves_non_promoting"
    elif relation_without_mass:
        overall_class = "endpoint_closure_gap_dominated_by_relation_stable_mass_shortfall"
        verdict = "step59zk_endpoint_closure_gap_relation_stable_mass_shortfall_non_promoting"
    elif mass_without_relation:
        overall_class = "endpoint_closure_gap_dominated_by_mass_rich_relation_fragility"
        verdict = "step59zk_endpoint_closure_gap_mass_rich_relation_fragility_non_promoting"
    else:
        overall_class = "endpoint_closure_gap_not_resolved_into_reusable_halves"
        verdict = "step59zk_endpoint_closure_gap_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zj_expected_class": p59zj.get("overall_class")
        == "endpoint_closed_backchain_preserves_known_surface_and_rejects_componentwise_shortfall",
        "rows_loaded": len(rows) > 0,
        "known_positive_surface_present": class_counts["known_endpoint_closed_positive_surface"] > 0,
        "gap_classification_complete": len(classified_rows) == len(rows),
        "component_shortfall_preserved": bool(component_shortfall),
    }
    result = {
        "schema_name": "P30Step59ZKEndpointClosureComponentGapClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_endpoint_closure_component_gap_classifier",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "classified_rows": classified_rows,
            "class_counts": dict(class_counts),
            "source_gap_counts": {k: dict(v) for k, v in source_gap_counts.items()},
            "route_gap_counts": {k: dict(v) for k, v in route_gap_counts.items()},
            "mass_without_relation_count": len(mass_without_relation),
            "relation_without_mass_count": len(relation_without_mass),
            "component_shortfall_count": len(component_shortfall),
            "interpretation": (
                "Endpoint closure does not fail as one scalar deficit. The rows separate into complementary "
                "half-objects: some create endpoint mass while losing retained relation, while others retain "
                "relation but remain short of endpoint mass. This supports the composition warning: the next "
                "generator question is not how to add the halves, but what regime condition co-forms them."
            ),
            "next_step": {
                "step_id": "59ZL",
                "title": "Known-Positive Common-Cause Comparator",
                "mode": "analysis_only",
                "purpose": (
                    "Compare endpoint-closed known positives against the two half-object classes to identify "
                    "which upstream features are common to the whole and absent from both halves."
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
            "source_59zj": _rel(args.source_59zj),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, classified_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZK - Endpoint-Closure Component Gap Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- Rows classified: {len(classified_rows)}",
                f"- Mass without relation: {len(mass_without_relation)}",
                f"- Relation without mass: {len(relation_without_mass)}",
                f"- Component shortfall: {len(component_shortfall)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59ZJ.",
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
                "next_step": "59ZL",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
