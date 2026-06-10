#!/usr/bin/env python3
"""P30 Step 59ZH: fresh completion-route availability gate."""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _threshold_from_58j  # noqa: E402
from p30_run_step59zd_gate_time_mass_arrival_generator_backchain import (  # noqa: E402
    _apply_backchain_condition,
    _row_backchain,
)


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zh-fresh-completion-route-availability-gate-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59zh_fresh_completion_route_availability_gate_summary_v1.json"
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59ZD = (
    ROOT
    / "outputs/p30/step59zd-gate-time-mass-arrival-generator-backchain-v1"
    / "p30_step59zd_gate_time_mass_arrival_generator_backchain_summary.json"
)
SOURCE_59ZG = (
    ROOT
    / "outputs/p30/step59zg-completion-route-boundary-design-v1"
    / "p30_step59zg_completion_route_boundary_design_summary.json"
)


INTRO = """\
Step 59ZH runs the fresh completion-route availability gate defined by 59ZG.

Primary route:

  52E retention-support and 53J context rows
  already supplied preload + arrival + margin in legacy near rows
  missing gate opposition

Secondary comparator:

  53P pre-domain near-carrier rows
  already supplied preload + arrival + opposition in legacy near rows
  missing margin retention

No direct mass, margin, or opposition repair is allowed. The only question is
whether existing route families produce the full 59ZD backchain under fresh
seeds.
"""


COMPONENTS = {
    "52e_retention": {
        "script": "p30_run_step52e_fixed_phase_retention_contrast.py",
        "stem": "p30_step59zh_component_52e_retention_support_opposition_completion",
        "route": "primary_opposition_completion",
        "family": "52E_phase_retention_body_reflux_support",
        "default_seeds": [2767, 2768, 2769],
        "extra_args": ["--load-ids", "52E_phase_retention_body_reflux_support"],
    },
    "53j_context": {
        "script": "p30_run_step53j_fixed_context_role_availability_gate.py",
        "stem": "p30_step59zh_component_53j_context_opposition_completion",
        "route": "primary_opposition_completion",
        "family": "53J_baseline_context_role_availability",
        "default_seeds": [2770, 2771, 2772],
        "extra_args": [],
    },
    "53p_margin": {
        "script": "p30_run_step53p_pre_domain_near_carrier_availability_gate.py",
        "stem": "p30_step59zh_component_53p_margin_stress_comparator",
        "route": "secondary_margin_stress",
        "family": "53P_baseline_pre_domain_near_carrier_availability",
        "default_seeds": [2773, 2774, 2775],
        "extra_args": [],
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 59ZH fresh completion route availability gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59zd", type=Path, default=SOURCE_59ZD)
    parser.add_argument("--source-59zg", type=Path, default=SOURCE_59ZG)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zh_fresh_completion_route_availability_gate")
    parser.add_argument("--seeds-52e", nargs="+", type=int, default=COMPONENTS["52e_retention"]["default_seeds"])
    parser.add_argument("--seeds-53j", nargs="+", type=int, default=COMPONENTS["53j_context"]["default_seeds"])
    parser.add_argument("--seeds-53p", nargs="+", type=int, default=COMPONENTS["53p_margin"]["default_seeds"])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--pre-step", type=int, default=80)
    parser.add_argument("--gate-step", type=int, default=85)
    parser.add_argument("--start-step", type=int, default=65)
    parser.add_argument("--step-stride", type=int, default=5)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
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


def _component_seeds(args: argparse.Namespace, component: str) -> list[int]:
    if component == "52e_retention":
        return list(args.seeds_52e)
    if component == "53j_context":
        return list(args.seeds_53j)
    if component == "53p_margin":
        return list(args.seeds_53p)
    raise ValueError(component)


def _run_component(component: str, spec: dict[str, Any], *, args: argparse.Namespace, out_root: Path) -> dict[str, Any]:
    seeds = _component_seeds(args, component)
    component_root = out_root / "component_runs" / component
    summary_config = out_root / "component_configs" / f"{component}_summary.json"
    workers = max(1, min(int(args.max_workers), len(seeds)))
    devices = list(args.cuda_devices[: max(1, min(len(args.cuda_devices), len(seeds)))])
    command = [
        sys.executable,
        str(SCRIPT_DIR / spec["script"]),
        "--out-root",
        str(component_root),
        "--summary-config",
        str(summary_config),
        "--artifact-stem",
        str(spec["stem"]),
        "--steps",
        str(int(args.steps)),
        "--seeds",
        *[str(seed) for seed in seeds],
        "--cuda-devices",
        *devices,
        "--max-workers",
        str(workers),
        "--field-interval",
        str(int(args.field_interval)),
        "--field-downsample",
        str(int(args.field_downsample)),
        "--prepare-field-interval",
        str(int(args.prepare_field_interval)),
        "--prepare-field-downsample",
        str(int(args.prepare_field_downsample)),
        *list(spec.get("extra_args") or []),
    ]
    if args.allow_overwrite:
        command.append("--allow-overwrite")
    if args.dry_run:
        command.append("--dry-run")
    if args.analyze_only:
        command.append("--analyze-only")
    completed = subprocess.run(command, cwd=ROOT, check=False)
    summary_path = component_root / f"{spec['stem']}_summary.json"
    return {
        "component": component,
        "route": spec["route"],
        "family": spec["family"],
        "seeds": seeds,
        "command": command,
        "summary_path": _rel(summary_path),
        "summary_config": _rel(summary_config),
        "returncode": int(completed.returncode),
        "returncode_advisory": True,
    }


def _load_component_summaries(component_runs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    summaries = {}
    for item in component_runs:
        path = _repo(str(item["summary_path"]))
        if path.exists():
            summaries[str(item["component"])] = _load_json(path)
    return summaries


def _index_runs(component_summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows = []
    for component, summary in component_summaries.items():
        spec = COMPONENTS[component]
        for run in summary.get("prepare_runs") or []:
            rows.append({**run, "component": component, "route": spec["route"], "family": spec["family"]})
    return rows


def _classify_row(
    run: dict[str, Any],
    *,
    args: argparse.Namespace,
    turning_threshold: float,
    thresholds: dict[str, float],
) -> dict[str, Any]:
    row = _row_backchain(run, args=args, turning_threshold=turning_threshold, cohort="fresh_completion_route")
    row = _apply_backchain_condition(row, thresholds)
    missing = [part for part, present in (row.get("backchain_parts") or {}).items() if not present]
    row.update(
        {
            "route": run.get("route"),
            "family": run.get("family"),
            "component": run.get("component"),
            "missing_parts": missing,
            "fresh_route_class": (
                "fresh_full_backchain_pass"
                if row["backchain_class"] == "backchain_condition_pass"
                else "fresh_near_backchain"
                if row["backchain_class"] == "near_backchain_condition"
                else "fresh_route_incomplete"
            ),
        }
    )
    return row


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58j = _load_json(args.source_58j)
    source_59zd = _load_json(args.source_59zd)
    source_59zg = _load_json(args.source_59zg)
    p58j = _post(source_58j)
    p59zd = _post(source_59zd)
    p59zg = _post(source_59zg)
    turning_threshold = _threshold_from_58j(p58j)
    thresholds = dict((p59zd.get("backchain_condition") or {}).get("thresholds") or {})

    component_runs = []
    if not args.analyze_only:
        for component in ["52e_retention", "53j_context", "53p_margin"]:
            component_runs.append(_run_component(component, COMPONENTS[component], args=args, out_root=out_root))
    else:
        for component, spec in COMPONENTS.items():
            summary_path = out_root / "component_runs" / component / f"{spec['stem']}_summary.json"
            component_runs.append(
                {
                    "component": component,
                    "route": spec["route"],
                    "family": spec["family"],
                    "seeds": _component_seeds(args, component),
                    "command": None,
                    "summary_path": _rel(summary_path),
                    "summary_config": _rel(out_root / "component_configs" / f"{component}_summary.json"),
                    "returncode": 0 if summary_path.exists() else 1,
                    "returncode_advisory": True,
                }
            )
    component_summaries = _load_component_summaries(component_runs)
    run_rows = _index_runs(component_summaries)
    expected_count = len(args.seeds_52e) + len(args.seeds_53j) + len(args.seeds_53p)
    passed_runs = [row for row in run_rows if row.get("status") == "pass" and row.get("field_dump")]
    classified_rows = [
        _classify_row(row, args=args, turning_threshold=turning_threshold, thresholds=thresholds)
        for row in passed_runs
    ]
    full_pass = [row for row in classified_rows if row["fresh_route_class"] == "fresh_full_backchain_pass"]
    near_rows = [row for row in classified_rows if row["fresh_route_class"] == "fresh_near_backchain"]
    route_counts: dict[str, dict[str, int]] = {}
    missing_counts: dict[str, int] = {}
    for row in classified_rows:
        route = str(row.get("route"))
        if route not in route_counts:
            route_counts[route] = {"total": 0, "pass": 0, "near": 0}
        route_counts[route]["total"] += 1
        if row["fresh_route_class"] == "fresh_full_backchain_pass":
            route_counts[route]["pass"] += 1
        if row["fresh_route_class"] == "fresh_near_backchain":
            route_counts[route]["near"] += 1
        for part in row.get("missing_parts") or []:
            missing_counts[part] = missing_counts.get(part, 0) + 1

    primary_pass = [row for row in full_pass if row.get("route") == "primary_opposition_completion"]
    secondary_pass = [row for row in full_pass if row.get("route") == "secondary_margin_stress"]
    if primary_pass and secondary_pass:
        overall_class = "fresh_completion_routes_both_primary_and_secondary_pass"
        verdict = "step59zh_fresh_completion_routes_both_pass_non_promoting"
    elif primary_pass:
        overall_class = "fresh_primary_opposition_completion_route_passes"
        verdict = "step59zh_fresh_primary_opposition_completion_route_passes_non_promoting"
    elif secondary_pass:
        overall_class = "fresh_secondary_53p_margin_stress_route_passes"
        verdict = "step59zh_fresh_secondary_53p_margin_stress_route_passes_non_promoting"
    elif near_rows:
        overall_class = "fresh_completion_routes_near_but_no_full_pass"
        verdict = "step59zh_fresh_completion_routes_near_but_no_full_pass_non_promoting"
    else:
        overall_class = "fresh_completion_routes_do_not_reproduce_backchain"
        verdict = "step59zh_fresh_completion_routes_do_not_reproduce_backchain_non_promoting"

    checks = {
        "source_59zg_expected_class": p59zg.get("overall_class")
        == "completion_route_boundary_defined_primary_opposition_with_53p_margin_stress_comparator",
        "component_summaries_loaded": len(component_summaries) == 3,
        "expected_rows_loaded": len(run_rows) == expected_count,
        "all_loaded_runs_passed": len(passed_runs) == expected_count,
        "classified_rows_complete": len(classified_rows) == expected_count,
        "fixed_backchain_no_direct_repair": True,
    }
    result = {
        "schema_name": "P30Step59ZHFreshCompletionRouteAvailabilityGateSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_bounded_cuda_then_classifier" if not args.dry_run else "dry_run",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "turning_threshold": turning_threshold,
            "thresholds": thresholds,
            "component_runs": component_runs,
            "classified_rows": classified_rows,
            "full_pass_count": len(full_pass),
            "near_count": len(near_rows),
            "route_counts": route_counts,
            "missing_counts": missing_counts,
            "interpretation": (
                "59ZH tests whether near-component route families can complete the fixed 59ZD backchain under "
                "fresh seeds. Return codes from component scripts are advisory; this gate is judged by row "
                "artifacts and the fixed backchain classifier."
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
            "source_58j": _rel(args.source_58j),
            "source_59zd": _rel(args.source_59zd),
            "source_59zg": _rel(args.source_59zg),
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
                "# P30 Step 59ZH - Fresh Completion Route Availability Gate",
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
                f"- Full pass: {len(full_pass)}",
                f"- Near: {len(near_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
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
    if args.dry_run:
        return 0
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
