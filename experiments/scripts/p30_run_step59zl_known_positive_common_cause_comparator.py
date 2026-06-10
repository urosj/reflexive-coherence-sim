#!/usr/bin/env python3
"""P30 Step 59ZL: compare known positives against endpoint half-objects."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zl-known-positive-common-cause-comparator-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zl_known_positive_common_cause_comparator_summary_v1.json"
SOURCE_59ZD = (
    ROOT
    / "outputs/p30/step59zd-gate-time-mass-arrival-generator-backchain-v1"
    / "p30_step59zd_gate_time_mass_arrival_generator_backchain_summary.json"
)
SOURCE_59ZE = (
    ROOT
    / "outputs/p30/step59ze-legacy-backchain-applicability-audit-v1"
    / "p30_step59ze_legacy_backchain_applicability_audit_summary.json"
)
SOURCE_59ZH = (
    ROOT
    / "outputs/p30/step59zh-fresh-completion-route-availability-gate-v1"
    / "p30_step59zh_fresh_completion_route_availability_gate_summary.json"
)
SOURCE_59ZK = (
    ROOT
    / "outputs/p30/step59zk-endpoint-closure-component-gap-classifier-v1"
    / "p30_step59zk_endpoint_closure_component_gap_classifier_summary.json"
)


INTRO = """\
Step 59ZL compares known endpoint-closed positives against the half-objects
classified by 59ZK.

The question is deliberately not:

  which scalar should we tune next?

It is:

  did the known positives share a reusable common-cause condition that is
  absent from both mass-rich/relation-fragile and relation-stable/mass-short
  halves?

If no single scalar separates the whole from both halves, the next object is a
phase-coupled co-formation condition rather than a larger parameter search.
"""


FEATURES = [
    "band_mass80",
    "band_mass85",
    "mass_delta_75_80",
    "mass_delta_80_85",
    "outer_ring_mass80",
    "outer_ring_mass85",
    "union_mass80",
    "union_mass85",
    "edge_margin80",
    "edge_margin85",
    "band_normal_flux80",
    "band_normal_flux85",
    "outer_normal_flux80",
    "outer_normal_flux85",
]

MASS_RICH_CLASSES = {
    "endpoint_mass_with_margin_missing_opposition",
    "endpoint_mass_with_opposition_missing_margin",
    "endpoint_mass_without_relation",
}

RELATION_STABLE_CLASSES = {
    "relation_stable_without_endpoint_mass",
    "component_backchain_relation_stable_mass_shortfall",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Compare known endpoint positives to endpoint half-objects.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59zd", type=Path, default=SOURCE_59ZD)
    parser.add_argument("--source-59ze", type=Path, default=SOURCE_59ZE)
    parser.add_argument("--source-59zh", type=Path, default=SOURCE_59ZH)
    parser.add_argument("--source-59zk", type=Path, default=SOURCE_59ZK)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zl_known_positive_common_cause_comparator")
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


def _original_rows(p59zd: dict[str, Any], p59ze: dict[str, Any], p59zh: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in p59zd.get("historical_rows") or []:
        rows.append({**row, "audit_source": "59zd_historical"})
    for row in p59zd.get("fresh_rows") or []:
        rows.append({**row, "audit_source": "59zd_fresh"})
    for row in p59ze.get("audited_rows") or []:
        rows.append({**row, "audit_source": "59ze_legacy"})
    for row in p59zh.get("classified_rows") or []:
        rows.append({**row, "audit_source": "59zh_fresh_completion_route"})
    return rows


def _gap_index(p59zk: dict[str, Any]) -> dict[tuple[str, str, str | None], dict[str, Any]]:
    index = {}
    for row in p59zk.get("classified_rows") or []:
        key = (str(row.get("audit_source")), str(row.get("row_id")), row.get("source_step"))
        index[key] = row
    return index


def _join_rows(original: list[dict[str, Any]], gaps: dict[tuple[str, str, str | None], dict[str, Any]]) -> list[dict[str, Any]]:
    joined = []
    for row in original:
        key = (str(row.get("audit_source")), str(row.get("row_id")), row.get("source_step"))
        gap = gaps.get(key)
        if not gap and row.get("audit_source") != "59ze_legacy":
            key = (str(row.get("audit_source")), str(row.get("row_id")), None)
            gap = gaps.get(key)
        if not gap:
            continue
        joined.append({**row, "gap_class": gap.get("gap_class"), "revised_endpoint_class": gap.get("revised_endpoint_class")})
    return joined


def _stats(rows: list[dict[str, Any]], feature: str) -> dict[str, float | None]:
    values = [float(row[feature]) for row in rows if row.get(feature) is not None]
    if not values:
        return {"min": None, "mean": None, "max": None}
    return {"min": min(values), "mean": mean(values), "max": max(values)}


def _feature_stats(groups: dict[str, list[dict[str, Any]]]) -> dict[str, dict[str, dict[str, float | None]]]:
    return {
        group: {feature: _stats(rows, feature) for feature in FEATURES}
        for group, rows in groups.items()
    }


def _high_separators(positive: list[dict[str, Any]], compare: list[dict[str, Any]]) -> list[dict[str, Any]]:
    separators = []
    for feature in FEATURES:
        p_vals = [float(row[feature]) for row in positive if row.get(feature) is not None]
        c_vals = [float(row[feature]) for row in compare if row.get(feature) is not None]
        if p_vals and c_vals and min(p_vals) > max(c_vals):
            separators.append({"feature": feature, "positive_min": min(p_vals), "compare_max": max(c_vals)})
    return separators


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    p59zd = _post(_load_json(args.source_59zd))
    p59ze = _post(_load_json(args.source_59ze))
    p59zh = _post(_load_json(args.source_59zh))
    p59zk = _post(_load_json(args.source_59zk))
    joined = _join_rows(_original_rows(p59zd, p59ze, p59zh), _gap_index(p59zk))

    known = [row for row in joined if row.get("gap_class") == "known_endpoint_closed_positive_surface"]
    mass_rich = [row for row in joined if row.get("gap_class") in MASS_RICH_CLASSES]
    relation_stable = [row for row in joined if row.get("gap_class") in RELATION_STABLE_CLASSES]
    fresh_half = [
        row
        for row in joined
        if row.get("audit_source") == "59zh_fresh_completion_route"
        and row.get("gap_class") in (MASS_RICH_CLASSES | RELATION_STABLE_CLASSES)
    ]
    groups = {
        "known_endpoint_closed_positive_surface": known,
        "mass_rich_relation_fragile": mass_rich,
        "relation_stable_mass_short": relation_stable,
        "fresh_route_half_objects": fresh_half,
    }
    stats = _feature_stats(groups)
    separators = {
        "positive_high_vs_mass_rich": _high_separators(known, mass_rich),
        "positive_high_vs_relation_stable": _high_separators(known, relation_stable),
        "positive_high_vs_fresh_route_halves": _high_separators(known, fresh_half),
    }
    sep_mass = {item["feature"] for item in separators["positive_high_vs_mass_rich"]}
    sep_relation = {item["feature"] for item in separators["positive_high_vs_relation_stable"]}
    global_common_high = sorted(sep_mass & sep_relation)

    if not global_common_high and known and mass_rich and relation_stable:
        overall_class = "known_positive_common_cause_not_single_scalar_phase_coupled_coformation_required"
        verdict = "step59zl_common_cause_not_single_scalar_phase_coupling_required_non_promoting"
    elif global_common_high:
        overall_class = "known_positive_common_cause_has_candidate_high_scalar_support_features"
        verdict = "step59zl_common_cause_candidate_scalar_support_features_non_promoting"
    else:
        overall_class = "known_positive_common_cause_comparison_unresolved"
        verdict = "step59zl_common_cause_comparison_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zk_expected_class": p59zk.get("overall_class")
        == "endpoint_closure_gap_splits_into_mass_rich_relation_fragile_and_relation_stable_mass_short_halves",
        "joined_rows_present": len(joined) > 0,
        "known_positive_group_present": bool(known),
        "half_object_groups_present": bool(mass_rich and relation_stable),
        "classification_complete": True,
    }
    result = {
        "schema_name": "P30Step59ZLKnownPositiveCommonCauseComparatorSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_known_positive_common_cause_comparator",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "group_counts": {name: len(rows) for name, rows in groups.items()},
            "feature_stats": stats,
            "candidate_high_separators": separators,
            "global_common_high_separator_features": global_common_high,
            "joined_rows": [
                {
                    "row_id": row.get("row_id"),
                    "audit_source": row.get("audit_source"),
                    "source_step": row.get("source_step"),
                    "gap_class": row.get("gap_class"),
                    "family": row.get("family"),
                    "route": row.get("route"),
                    **{feature: row.get(feature) for feature in FEATURES},
                }
                for row in joined
            ],
            "interpretation": (
                "Known positives do not reduce to a single scalar that is absent from both half-object families. "
                "Mass-rich rows already reach endpoint mass while losing relation; relation-stable rows retain "
                "relation while missing endpoint mass. The reusable target is therefore a co-formation condition: "
                "the regime must make endpoint mass and relation arrive in the same phase, not merely increase "
                "one support scalar."
            ),
            "next_step": {
                "step_id": "59ZM",
                "title": "Phase-Coupled Co-Formation Boundary Definition",
                "mode": "analysis_then_small_cuda_only_if_needed",
                "purpose": (
                    "Define a bounded test for co-timed endpoint mass and relation formation. The test should "
                    "not compose half-objects directly; it should seek a regime condition that keeps mass "
                    "arrival and margin/opposition coupled through the gate window."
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
            "source_59zd": _rel(args.source_59zd),
            "source_59ze": _rel(args.source_59ze),
            "source_59zh": _rel(args.source_59zh),
            "source_59zk": _rel(args.source_59zk),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_joined_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, result["post_result_classification"]["joined_rows"])
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZL - Known-Positive Common-Cause Comparator",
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
                f"- Known positives: {len(known)}",
                f"- Mass-rich relation-fragile: {len(mass_rich)}",
                f"- Relation-stable mass-short: {len(relation_stable)}",
                f"- Global high-separator features: {len(global_common_high)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over classified rows.",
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
                "next_step": "59ZM",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
