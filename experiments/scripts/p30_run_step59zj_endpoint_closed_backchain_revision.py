#!/usr/bin/env python3
"""P30 Step 59ZJ: revise the backchain with endpoint closure."""

from __future__ import annotations

import argparse
import json
import shutil
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zj-endpoint-closed-backchain-revision-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zj_endpoint_closed_backchain_revision_summary_v1.json"
SOURCE_59ZB = (
    ROOT
    / "outputs/p30/step59zb-fresh-seed-availability-result-classifier-v1"
    / "p30_step59zb_fresh_seed_availability_result_classifier_summary.json"
)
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
SOURCE_59ZI = (
    ROOT
    / "outputs/p30/step59zi-backchain-endpoint-closure-classifier-v1"
    / "p30_step59zi_backchain_endpoint_closure_classifier_summary.json"
)


INTRO = """\
Step 59ZJ revises the 59ZD backchain after 59ZI exposed a composability gap.

The previous backchain treated the condition as four independently measured
parts:

  preloaded band
  sufficient 80->85 arrival
  retained margin
  gate opposition

59ZH showed that this is not enough: a row can pass those component thresholds
while still staying below the endpoint selector's gate-mass floor. That means
the parts did not compose into the intended whole.

59ZJ therefore adds an explicit endpoint-closure rung:

  endpoint gate-mass floor reached
  retained margin
  gate opposition

and re-audits historical, legacy, and fresh-route rows before any further CUDA
search. The method point is simple: do not optimize a decomposed proxy after it
has decoupled from the phenomenon it was meant to represent.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Revise P30 Step 59ZD backchain with endpoint closure.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59zb", type=Path, default=SOURCE_59ZB)
    parser.add_argument("--source-59zd", type=Path, default=SOURCE_59ZD)
    parser.add_argument("--source-59ze", type=Path, default=SOURCE_59ZE)
    parser.add_argument("--source-59zh", type=Path, default=SOURCE_59ZH)
    parser.add_argument("--source-59zi", type=Path, default=SOURCE_59ZI)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zj_endpoint_closed_backchain_revision")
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


def _source_rows(p59zd: dict[str, Any], p59ze: dict[str, Any], p59zh: dict[str, Any]) -> list[dict[str, Any]]:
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


def _classify_endpoint_closed(row: dict[str, Any], *, mass_floor: float, historical_gate85_floor: float) -> dict[str, Any]:
    backchain_pass = row.get("backchain_class") == "backchain_condition_pass"
    gate_mass = float(row.get("band_mass85") or 0.0)
    margin = bool(row.get("margin_retained"))
    opposition = bool(row.get("opposition85"))
    endpoint_mass_floor = gate_mass >= mass_floor
    endpoint_historical_floor = gate_mass >= historical_gate85_floor
    endpoint_closed = endpoint_mass_floor and margin and opposition
    historical_endpoint_closed = endpoint_historical_floor and margin and opposition
    if backchain_pass and endpoint_closed:
        revised_class = "endpoint_closed_backchain_pass"
    elif backchain_pass:
        revised_class = "component_backchain_pass_endpoint_shortfall"
    elif endpoint_closed:
        revised_class = "endpoint_closed_missing_backchain_part"
    elif row.get("backchain_class") == "near_backchain_condition":
        revised_class = "near_backchain_without_endpoint_closure"
    else:
        revised_class = "endpoint_closed_backchain_absent"
    missing = []
    if not backchain_pass:
        missing.append("full_backchain")
    if not endpoint_mass_floor:
        missing.append("endpoint_mass_floor")
    if not margin:
        missing.append("margin_retention")
    if not opposition:
        missing.append("gate_opposition")
    return {
        "row_id": row.get("row_id"),
        "seed": row.get("seed"),
        "family": row.get("family"),
        "route": row.get("route"),
        "audit_source": row.get("audit_source"),
        "source_step": row.get("source_step"),
        "backchain_class": row.get("backchain_class"),
        "backchain_parts": row.get("backchain_parts"),
        "revised_endpoint_class": revised_class,
        "missing_revised_parts": missing,
        "band_mass80": row.get("band_mass80"),
        "band_mass85": gate_mass,
        "mass_delta_80_85": row.get("mass_delta_80_85"),
        "margin_retained": margin,
        "opposition85": opposition,
        "endpoint_mass_floor": mass_floor,
        "historical_gate85_floor": historical_gate85_floor,
        "endpoint_mass_floor_pass": endpoint_mass_floor,
        "historical_gate85_floor_pass": endpoint_historical_floor,
        "endpoint_closed": endpoint_closed,
        "historical_endpoint_closed": historical_endpoint_closed,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    p59zb = _post(_load_json(args.source_59zb))
    p59zd = _post(_load_json(args.source_59zd))
    p59ze = _post(_load_json(args.source_59ze))
    p59zh = _post(_load_json(args.source_59zh))
    p59zi = _post(_load_json(args.source_59zi))
    thresholds = dict((p59zd.get("backchain_condition") or {}).get("thresholds") or {})
    mass_floor = float((p59zb.get("gate85_mass_range") or {}).get("threshold") or 6.0)
    historical_gate85_floor = float(thresholds.get("historical_min_band_mass85") or mass_floor)
    rows = _source_rows(p59zd, p59ze, p59zh)
    classified_rows = [
        _classify_endpoint_closed(row, mass_floor=mass_floor, historical_gate85_floor=historical_gate85_floor)
        for row in rows
    ]
    class_counts = Counter(str(row["revised_endpoint_class"]) for row in classified_rows)
    source_counts: dict[str, dict[str, int]] = {}
    for row in classified_rows:
        source = str(row.get("audit_source"))
        if source not in source_counts:
            source_counts[source] = {
                "total": 0,
                "endpoint_closed_backchain_pass": 0,
                "component_backchain_pass_endpoint_shortfall": 0,
                "endpoint_closed_missing_backchain_part": 0,
                "near_backchain_without_endpoint_closure": 0,
                "endpoint_closed_backchain_absent": 0,
            }
        source_counts[source]["total"] += 1
        source_counts[source][str(row["revised_endpoint_class"])] += 1

    fresh_route_endpoint_pass = [
        row
        for row in classified_rows
        if row["audit_source"] == "59zh_fresh_completion_route"
        and row["revised_endpoint_class"] == "endpoint_closed_backchain_pass"
    ]
    historical_endpoint_pass = [
        row
        for row in classified_rows
        if row["audit_source"] == "59zd_historical"
        and row["revised_endpoint_class"] == "endpoint_closed_backchain_pass"
    ]
    legacy_endpoint_pass = [
        row
        for row in classified_rows
        if row["audit_source"] == "59ze_legacy"
        and row["revised_endpoint_class"] == "endpoint_closed_backchain_pass"
    ]
    component_shortfall = [
        row for row in classified_rows if row["revised_endpoint_class"] == "component_backchain_pass_endpoint_shortfall"
    ]
    if historical_endpoint_pass and not fresh_route_endpoint_pass and component_shortfall:
        overall_class = "endpoint_closed_backchain_preserves_known_surface_and_rejects_componentwise_shortfall"
        verdict = "step59zj_endpoint_closed_backchain_rejects_componentwise_shortfall_non_promoting"
    elif fresh_route_endpoint_pass:
        overall_class = "fresh_endpoint_closed_backchain_candidate_present"
        verdict = "step59zj_fresh_endpoint_closed_backchain_candidate_present_non_promoting"
    else:
        overall_class = "endpoint_closed_backchain_surface_absent_or_unresolved"
        verdict = "step59zj_endpoint_closed_backchain_surface_absent_or_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zi_expected_class": p59zi.get("overall_class")
        == "componentwise_backchain_pass_without_endpoint_selector_closure",
        "rows_loaded": len(rows) > 0,
        "historical_endpoint_pass_present": bool(historical_endpoint_pass),
        "fresh_completion_endpoint_pass_absent": len(fresh_route_endpoint_pass) == 0,
        "classification_complete": len(classified_rows) == len(rows),
    }
    result = {
        "schema_name": "P30Step59ZJEndpointClosedBackchainRevisionSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_endpoint_closed_backchain_revision",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "classified_rows": classified_rows,
            "class_counts": dict(class_counts),
            "source_counts": source_counts,
            "historical_endpoint_pass_count": len(historical_endpoint_pass),
            "legacy_endpoint_pass_count": len(legacy_endpoint_pass),
            "fresh_completion_endpoint_pass_count": len(fresh_route_endpoint_pass),
            "component_shortfall_count": len(component_shortfall),
            "revised_condition": {
                "name": "endpoint_closed_backchain",
                "parts": [
                    "preloaded_band",
                    "sufficient_gate_arrival",
                    "retained_margin",
                    "gate_opposition",
                    "endpoint_gate_mass_floor",
                ],
                "endpoint_mass_floor": mass_floor,
                "historical_gate85_floor": historical_gate85_floor,
            },
            "interpretation": (
                "Adding endpoint closure keeps the known historical/legacy positive surface but rejects the "
                "59ZH componentwise pass. The useful observation is not that 53P nearly succeeded; it is that "
                "component-provider evidence must be checked against the endpoint whole before it becomes a "
                "naturalization target."
            ),
            "next_step": {
                "step_id": "59ZK",
                "title": "Endpoint-Closure Component Gap Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Use the revised endpoint-closed condition to classify which rows have endpoint mass but "
                    "lose relation, which have relation but miss endpoint mass, and which historical rows have "
                    "both. This should define a reusable generator-gap object before any new CUDA run."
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
            "source_59zb": _rel(args.source_59zb),
            "source_59zd": _rel(args.source_59zd),
            "source_59ze": _rel(args.source_59ze),
            "source_59zh": _rel(args.source_59zh),
            "source_59zi": _rel(args.source_59zi),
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
                "# P30 Step 59ZJ - Endpoint-Closed Backchain Revision",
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
                f"- Rows audited: {len(classified_rows)}",
                f"- Historical endpoint pass: {len(historical_endpoint_pass)}",
                f"- Legacy endpoint pass: {len(legacy_endpoint_pass)}",
                f"- Fresh completion endpoint pass: {len(fresh_route_endpoint_pass)}",
                f"- Component shortfall: {len(component_shortfall)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only re-audit.",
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
                "next_step": "59ZK",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
