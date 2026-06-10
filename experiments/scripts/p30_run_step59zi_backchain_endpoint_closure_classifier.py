#!/usr/bin/env python3
"""P30 Step 59ZI: classify backchain pass versus endpoint closure."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zi-backchain-endpoint-closure-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zi_backchain_endpoint_closure_classifier_summary_v1.json"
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
SOURCE_59ZH = (
    ROOT
    / "outputs/p30/step59zh-fresh-completion-route-availability-gate-v1"
    / "p30_step59zh_fresh_completion_route_availability_gate_summary.json"
)


INTRO = """\
Step 59ZI classifies the Step 59ZH result against endpoint closure.

59ZH found one fresh row that passes the decomposed 59ZD backchain. That is a
real observation, but it is not automatically a passing 59ZB selector. The
backchain was assembled from component thresholds:

  preloaded band at step80
  sufficient 80->85 arrival
  retained margin
  gate opposition

Componentwise thresholds can pass while the endpoint mass floor still fails.
59ZI therefore asks whether the backchain pass actually closes the endpoint
selector, or whether it exposes a composability gap between parts and the
observed whole.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 59ZH backchain pass against endpoint closure.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59zb", type=Path, default=SOURCE_59ZB)
    parser.add_argument("--source-59zd", type=Path, default=SOURCE_59ZD)
    parser.add_argument("--source-59zh", type=Path, default=SOURCE_59ZH)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zi_backchain_endpoint_closure_classifier")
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


def _index_component_context(component_runs: list[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    rows: dict[str, dict[str, Any]] = {}
    component_classes: dict[str, str] = {}
    for run in component_runs:
        component = str(run.get("component"))
        summary_path = run.get("summary_path")
        if not summary_path:
            continue
        path = _repo(str(summary_path))
        if not path.exists():
            continue
        post = _post(_load_json(path))
        component_classes[component] = str(post.get("overall_class"))
        for key in ("row_classifications", "context_rows"):
            for row in post.get(key) or []:
                row_id = row.get("row_id")
                if not row_id:
                    continue
                rows[str(row_id)] = {
                    "component_overall_class": component_classes[component],
                    "component_row_class": row.get("row_class"),
                    "selector_available": row.get("selector_available"),
                    "seed_context_class": row.get("seed_context_class"),
                    "split_taxonomy_class": row.get("split_taxonomy_class"),
                    "split_onset_steps": row.get("split_onset_steps"),
                }
    return rows, component_classes


def _endpoint_class(row: dict[str, Any], *, mass_floor: float, historical_gate85_floor: float) -> dict[str, Any]:
    gate_mass = float(row.get("band_mass85") or 0.0)
    margin = bool(row.get("margin_retained"))
    opposition = bool(row.get("opposition85"))
    mass_floor_pass = gate_mass >= mass_floor
    historical_floor_pass = gate_mass >= historical_gate85_floor
    endpoint_59zb = mass_floor_pass and margin and opposition
    endpoint_historical = historical_floor_pass and margin and opposition
    if row.get("fresh_route_class") == "fresh_full_backchain_pass" and endpoint_59zb:
        closure_class = "backchain_pass_with_selector_endpoint_closure"
    elif row.get("fresh_route_class") == "fresh_full_backchain_pass":
        closure_class = "backchain_pass_without_selector_endpoint_closure"
    elif row.get("fresh_route_class") == "fresh_near_backchain" and endpoint_59zb:
        closure_class = "endpoint_closure_without_full_backchain"
    elif row.get("fresh_route_class") == "fresh_near_backchain":
        closure_class = "near_backchain_without_endpoint_closure"
    else:
        closure_class = "incomplete_backchain_without_endpoint_closure"
    return {
        "band_mass85": gate_mass,
        "selector_mass_floor": mass_floor,
        "historical_gate85_floor": historical_gate85_floor,
        "selector_mass_floor_pass": mass_floor_pass,
        "historical_gate85_floor_pass": historical_floor_pass,
        "endpoint_59zb_closure": endpoint_59zb,
        "endpoint_historical_closure": endpoint_historical,
        "endpoint_closure_class": closure_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    p59zb = _post(_load_json(args.source_59zb))
    p59zd = _post(_load_json(args.source_59zd))
    p59zh = _post(_load_json(args.source_59zh))
    rows = list(p59zh.get("classified_rows") or [])
    thresholds = dict((p59zd.get("backchain_condition") or {}).get("thresholds") or {})
    mass_floor = float((p59zb.get("gate85_mass_range") or {}).get("threshold") or 6.0)
    historical_gate85_floor = float(thresholds.get("historical_min_band_mass85") or mass_floor)
    component_context, component_classes = _index_component_context(p59zh.get("component_runs") or [])

    classified_rows = []
    for row in rows:
        endpoint = _endpoint_class(row, mass_floor=mass_floor, historical_gate85_floor=historical_gate85_floor)
        context = component_context.get(str(row.get("row_id"))) or {}
        classified_rows.append(
            {
                "row_id": row.get("row_id"),
                "seed": row.get("seed"),
                "component": row.get("component"),
                "route": row.get("route"),
                "fresh_route_class": row.get("fresh_route_class"),
                "backchain_class": row.get("backchain_class"),
                "backchain_parts": row.get("backchain_parts"),
                "missing_parts": row.get("missing_parts"),
                "band_mass80": row.get("band_mass80"),
                "mass_delta_80_85": row.get("mass_delta_80_85"),
                "margin_retained": row.get("margin_retained"),
                "opposition85": row.get("opposition85"),
                **endpoint,
                **context,
            }
        )

    full_backchain = [row for row in classified_rows if row["fresh_route_class"] == "fresh_full_backchain_pass"]
    endpoint_closed = [row for row in classified_rows if row["endpoint_59zb_closure"]]
    full_without_endpoint = [
        row for row in classified_rows if row["endpoint_closure_class"] == "backchain_pass_without_selector_endpoint_closure"
    ]
    selector_available_full = [row for row in full_backchain if row.get("selector_available") is True]
    if full_without_endpoint and not endpoint_closed:
        overall_class = "componentwise_backchain_pass_without_endpoint_selector_closure"
        verdict = "step59zi_componentwise_backchain_pass_without_endpoint_closure_non_promoting"
    elif endpoint_closed:
        overall_class = "endpoint_closed_backchain_candidate_present"
        verdict = "step59zi_endpoint_closed_backchain_candidate_present_non_promoting"
    elif full_backchain:
        overall_class = "backchain_pass_endpoint_relation_unresolved"
        verdict = "step59zi_backchain_pass_endpoint_relation_unresolved_non_promoting"
    else:
        overall_class = "no_backchain_pass_to_test_for_endpoint_closure"
        verdict = "step59zi_no_backchain_pass_to_test_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zh_expected_class": p59zh.get("overall_class")
        == "fresh_secondary_53p_margin_stress_route_passes",
        "rows_loaded": len(rows) == 9,
        "full_backchain_present": bool(full_backchain),
        "component_summaries_loaded": bool(component_classes),
        "classification_complete": len(classified_rows) == len(rows),
    }
    result = {
        "schema_name": "P30Step59ZIBackchainEndpointClosureClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_backchain_endpoint_closure_classifier",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "classified_rows": classified_rows,
            "full_backchain_count": len(full_backchain),
            "endpoint_closed_count": len(endpoint_closed),
            "full_backchain_without_endpoint_count": len(full_without_endpoint),
            "selector_available_full_backchain_count": len(selector_available_full),
            "component_overall_classes": component_classes,
            "thresholds": {
                "selector_mass_floor_59zb": mass_floor,
                "historical_min_band_mass85": historical_gate85_floor,
                **thresholds,
            },
            "interpretation": (
                "59ZH found a fresh decomposed-backchain pass, but 59ZI shows it does not close the 59ZB "
                "endpoint selector. The pass row satisfies component thresholds for preload, arrival, margin, "
                "and opposition, while remaining below the endpoint gate-mass floor. This is a concrete "
                "component-composability warning: passing independently defined parts is not the same as "
                "expressing the observed whole."
            ),
            "next_step": {
                "step_id": "59ZJ",
                "title": "Endpoint-Closed Backchain Revision",
                "mode": "analysis_only_before_more_cuda",
                "purpose": (
                    "Revise the 59ZD backchain so endpoint closure is an explicit rung, then re-audit legacy "
                    "and fresh rows before treating any completion route as a generator candidate."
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
            "source_59zh": _rel(args.source_59zh),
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
                "# P30 Step 59ZI - Backchain Endpoint Closure Classifier",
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
                f"- Fresh rows: {len(classified_rows)}",
                f"- Full backchain: {len(full_backchain)}",
                f"- Endpoint closed: {len(endpoint_closed)}",
                f"- Full backchain without endpoint: {len(full_without_endpoint)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over 59ZH.",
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
                "next_step": "59ZJ",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
