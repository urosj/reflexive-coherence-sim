#!/usr/bin/env python3
"""P30 Step 59ZF: select completion routes from legacy near-backchain families."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zf-near-family-completion-route-selection-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zf_near_family_completion_route_selection_summary_v1.json"
SOURCE_59ZE = (
    ROOT
    / "outputs/p30/step59ze-legacy-backchain-applicability-audit-v1"
    / "p30_step59ze_legacy_backchain_applicability_audit_summary.json"
)


INTRO = """\
Step 59ZF reuses existing lanes through the new 59ZD/59ZE evidence.

This is not "try the 53 lane again" in the old sense. Earlier Step 53 asked
whether event roles, context roles, pre-domain selectors, or release outcomes
reproduced. 59ZF asks a different question:

  what part of the gate-time material-arrival backchain does each old lane
  naturally provide, and which single part is missing?

The backchain is:

  preloaded band
  + sufficient 80->85 material arrival
  + retained margin
  + gate opposition

The purpose is to choose a completion route from observed near-families,
without pretending a historical row family is itself a generator condition.
"""


PART_WEIGHTS = {
    "preloaded_band": 2.0,
    "sufficient_gate_arrival": 3.0,
    "margin_retained": 1.5,
    "gate_opposition": 1.25,
}

MISSING_RISK = {
    "sufficient_gate_arrival": 3.0,
    "preloaded_band": 2.0,
    "margin_retained": 1.25,
    "gate_opposition": 1.0,
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Select next completion route from 59ZE legacy near-backchain families.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59ze", type=Path, default=SOURCE_59ZE)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zf_near_family_completion_route_selection")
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


def _missing_parts(row: dict[str, Any]) -> list[str]:
    return [part for part, present in (row.get("backchain_parts") or {}).items() if not present]


def _route_kind(missing: list[str]) -> str:
    if missing == ["gate_opposition"]:
        return "opposition_completion_route"
    if missing == ["margin_retained"]:
        return "margin_retention_completion_route"
    if missing == ["preloaded_band"]:
        return "preload_completion_route"
    if missing == ["sufficient_gate_arrival"]:
        return "arrival_retention_completion_route"
    return "multi_missing_or_unclassified_route"


def _route_title(route_kind: str) -> str:
    return {
        "opposition_completion_route": "preload_arrival_margin_provider_missing_gate_opposition",
        "margin_retention_completion_route": "preload_arrival_opposition_provider_missing_margin",
        "preload_completion_route": "arrival_margin_opposition_provider_missing_preload",
        "arrival_retention_completion_route": "preload_margin_opposition_provider_missing_sufficient_arrival",
    }.get(route_kind, route_kind)


def _row_brief(row: dict[str, Any]) -> dict[str, Any]:
    missing = _missing_parts(row)
    return {
        "row_id": row.get("row_id"),
        "source_step": row.get("source_step"),
        "route_kind": _route_kind(missing),
        "missing_parts": missing,
        "backchain_parts": row.get("backchain_parts"),
        "band_mass80": row.get("band_mass80"),
        "band_mass85": row.get("band_mass85"),
        "mass_delta_80_85": row.get("mass_delta_80_85"),
        "margin_retained": row.get("margin_retained"),
        "opposition85": row.get("opposition85"),
    }


def _score_route(rows: list[dict[str, Any]], part_availability: dict[str, float]) -> dict[str, Any]:
    missing = _missing_parts(rows[0]) if rows else []
    supplied_parts = [part for part, present in (rows[0].get("backchain_parts") or {}).items() if present]
    supplied_score = sum(PART_WEIGHTS.get(part, 1.0) for part in supplied_parts)
    missing_risk = sum(MISSING_RISK.get(part, 1.0) for part in missing)
    missing_availability = sum(part_availability.get(part, 0.0) for part in missing) / max(len(missing), 1)
    distinct_row_ids = sorted({str(row.get("row_id")) for row in rows})
    distinct_source_steps = sorted({str(row.get("source_step")) for row in rows})
    # The score is only a ranking aid; the class text remains authoritative.
    route_score = supplied_score - missing_risk + missing_availability + min(len(distinct_source_steps), 3) * 0.15
    return {
        "route_kind": _route_kind(missing),
        "route_title": _route_title(_route_kind(missing)),
        "missing_parts": missing,
        "supplied_parts": supplied_parts,
        "row_count": len(rows),
        "distinct_row_ids": distinct_row_ids,
        "distinct_source_steps": distinct_source_steps,
        "part_availability_of_missing": missing_availability,
        "supplied_score": supplied_score,
        "missing_risk": missing_risk,
        "route_score": route_score,
        "rows": [_row_brief(row) for row in rows],
    }


def _route_class(route: dict[str, Any]) -> str:
    kind = route["route_kind"]
    if kind == "opposition_completion_route":
        return "least_destructive_completion_candidate"
    if kind == "margin_retention_completion_route":
        return "arrival_stress_margin_retention_candidate"
    if kind == "preload_completion_route":
        return "late_arrival_scaffold_candidate_but_missing_rare_preload"
    if kind == "arrival_retention_completion_route":
        return "drain_boundary_diagnostic_not_completion_first"
    return "unranked_completion_candidate"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59ze = _load_json(args.source_59ze)
    p59ze = _post(source_59ze)
    audited = p59ze.get("audited_rows") or []
    near = p59ze.get("near_rows") or []
    parts = ["preloaded_band", "sufficient_gate_arrival", "margin_retained", "gate_opposition"]
    part_availability = {
        part: sum(1 for row in audited if (row.get("backchain_parts") or {}).get(part)) / max(len(audited), 1)
        for part in parts
    }
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in near:
        grouped.setdefault(_route_kind(_missing_parts(row)), []).append(row)
    route_rows = [_score_route(rows, part_availability) for rows in grouped.values()]
    for route in route_rows:
        route["route_class"] = _route_class(route)
    route_rows.sort(key=lambda row: row["route_score"], reverse=True)

    primary = next((row for row in route_rows if row["route_class"] == "least_destructive_completion_candidate"), None)
    secondary = next((row for row in route_rows if row["route_class"] == "arrival_stress_margin_retention_candidate"), None)
    drain = next((row for row in route_rows if row["route_class"] == "drain_boundary_diagnostic_not_completion_first"), None)
    if primary and secondary:
        overall_class = "near_family_reuse_selects_opposition_completion_primary_and_53p_margin_stress_secondary"
        verdict = "step59zf_completion_route_selection_primary_opposition_secondary_53p_margin_non_promoting"
    elif secondary:
        overall_class = "near_family_reuse_selects_53p_margin_retention_completion"
        verdict = "step59zf_completion_route_selection_53p_margin_retention_non_promoting"
    elif primary:
        overall_class = "near_family_reuse_selects_opposition_completion_route"
        verdict = "step59zf_completion_route_selection_opposition_completion_non_promoting"
    else:
        overall_class = "near_family_completion_route_selection_unresolved"
        verdict = "step59zf_completion_route_selection_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59ze_expected_class": p59ze.get("overall_class")
        == "legacy_backchain_reproduces_known_positive_surface_with_near_component_families",
        "near_rows_loaded": len(near) == 11,
        "routes_classified": bool(route_rows),
        "primary_route_selected": primary is not None,
        "secondary_route_identified": secondary is not None,
        "no_cuda": True,
    }
    result = {
        "schema_name": "P30Step59ZFNearFamilyCompletionRouteSelectionSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_route_selection",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "part_availability": part_availability,
            "route_rows": route_rows,
            "primary_route": primary,
            "secondary_route": secondary,
            "drain_boundary_route": drain,
            "interpretation": (
                "The old lanes become useful when reclassified as component providers. The primary route is "
                "not simply '53 again': the least destructive completion candidate is the lane family that "
                "already has preload, sufficient arrival, and retained margin while missing only gate "
                "opposition. The 53P lane remains important as a secondary stress route because it preserves "
                "preload, arrival, and opposition but loses margin under arrival."
            ),
            "next_step": {
                "step_id": "59ZG",
                "title": "Completion Route Boundary Design",
                "mode": "analysis_only_then_optional_cuda_gate",
                "purpose": (
                    "Define a bounded fresh test for the primary opposition-completion route, with 53P margin "
                    "stress as comparator, without direct feature forcing."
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
            "source_59ze": _rel(args.source_59ze),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    routes_path = out_root / f"{args.artifact_stem}_routes.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(routes_path, route_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZF - Near-Family Completion Route Selection",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Routes",
                "",
                *(f"- {row['route_title']}: {row['route_class']} ({row['row_count']} rows)" for row in route_rows),
                "",
                "CUDA: none; analysis-only over 59ZE near families.",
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
                "next_step": "59ZG",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
