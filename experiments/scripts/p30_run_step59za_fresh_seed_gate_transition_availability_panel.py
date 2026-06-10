#!/usr/bin/env python3
"""P30 Step 59ZA: fresh-seed availability panel for the gate-transition selector."""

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

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _row_windows, _threshold_from_58j  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59za-fresh-seed-gate-transition-availability-panel-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_step59za_fresh_seed_gate_transition_availability_panel_summary_v1.json"
)
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59Z = (
    ROOT
    / "outputs/p30/step59z-gate-transition-native-availability-boundary-v1"
    / "p30_step59z_gate_transition_native_availability_boundary_summary.json"
)


INTRO = """\
Step 59ZA is the A2 fresh-seed availability test defined by 59Z.

It does not repair mass, edge margin, or opposition. It reruns two historically
selected families with fresh seeds and applies the fixed 59X selector:

  mass floor crosses from step80 to step85
  edge margin is retained from step80 to step85
  opposition is present at step85

The output is selector availability evidence only, not a generator,
naturalization, or abundance proof.
"""


COMPONENTS = {
    "53f": {
        "script": "p30_run_step53f_fixed_role_taxonomy_replication.py",
        "default_seeds": [2761, 2762, 2763],
        "stem": "p30_step59za_component_53f_fresh_seed_selector_availability",
        "family": "53F_baseline_exact_c0_ring6_cap30",
    },
    "54f": {
        "script": "p30_run_step54f_early_route_availability_gate.py",
        "default_seeds": [2764, 2765, 2766],
        "stem": "p30_step59za_component_54f_fresh_seed_selector_availability",
        "family": "54F_baseline_early_route_availability",
    },
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 59ZA fresh-seed selector availability panel.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-59z", type=Path, default=SOURCE_59Z)
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59za_fresh_seed_gate_transition_availability_panel")
    parser.add_argument("--seeds-53f", nargs="+", type=int, default=COMPONENTS["53f"]["default_seeds"])
    parser.add_argument("--seeds-54f", nargs="+", type=int, default=COMPONENTS["54f"]["default_seeds"])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--field-interval", type=int, default=5)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=5)
    parser.add_argument("--prepare-field-downsample", type=int, default=1)
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--pre-step", type=int, default=80)
    parser.add_argument("--gate-step", type=int, default=85)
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
    return list(args.seeds_53f if component == "53f" else args.seeds_54f)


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
        "family": spec["family"],
        "seeds": seeds,
        "command": command,
        "summary_path": _rel(summary_path),
        "summary_config": _rel(summary_config),
        "returncode": int(completed.returncode),
    }


def _load_component_summaries(component_runs: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out = {}
    for item in component_runs:
        path = _repo(str(item["summary_path"]))
        if path.exists():
            out[str(item["component"])] = _load_json(path)
    return out


def _index_runs(component_summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for component, summary in component_summaries.items():
        family = COMPONENTS[component]["family"]
        for run in summary.get("prepare_runs") or []:
            rows.append({**run, "component": component, "family": family})
    return rows


def _classify_transition(
    run: dict[str, Any],
    *,
    args: argparse.Namespace,
    turning_threshold: float,
) -> dict[str, Any]:
    windows = _row_windows(
        run,
        background=float(args.background),
        inner_radius=int(args.inner_radius),
        mass_floor_threshold=float(args.mass_floor_threshold),
        edge_margin_threshold=float(args.edge_margin_threshold),
        turning_threshold=turning_threshold,
        start_step=int(args.pre_step),
        end_step=int(args.gate_step),
        stride=int(args.gate_step) - int(args.pre_step),
    )
    by_step = {int(row["step"]): row for row in windows}
    pre = by_step.get(int(args.pre_step)) or {}
    gate = by_step.get(int(args.gate_step)) or {}
    mass_floor_crossing = bool((not pre.get("mass_floor_pass")) and gate.get("mass_floor_pass"))
    margin_retained = bool(pre.get("edge_margin_pass") and gate.get("edge_margin_pass"))
    gate_opposition = bool(gate.get("opposed_components"))
    selector_pass = bool(mass_floor_crossing and margin_retained and gate_opposition)
    if selector_pass:
        transition_class = "fresh_seed_selector_pass"
    elif mass_floor_crossing and not gate_opposition:
        transition_class = "mass_crossing_without_gate_opposition"
    elif mass_floor_crossing and not margin_retained:
        transition_class = "mass_crossing_without_margin_retention"
    elif margin_retained and gate_opposition:
        transition_class = "margin_opposition_without_mass_crossing"
    elif mass_floor_crossing:
        transition_class = "mass_crossing_with_other_missing_relation"
    else:
        transition_class = "selector_absent_sparse_or_subthreshold"
    return {
        "row_id": run.get("row_id"),
        "component": run.get("component"),
        "family": run.get("family"),
        "seed": run.get("seed"),
        "run_status": run.get("status"),
        "field_dump": run.get("field_dump"),
        "selector_pass": selector_pass,
        "transition_class": transition_class,
        "mass_floor_crossing": mass_floor_crossing,
        "margin_retained": margin_retained,
        "gate_opposition": gate_opposition,
        "pre_window": pre,
        "gate_window": gate,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_59z = _load_json(args.source_59z)
    source_58j = _load_json(args.source_58j)
    p59z = _post(source_59z)
    p58j = _post(source_58j)
    turning_threshold = _threshold_from_58j(p58j)

    component_runs = []
    if not args.analyze_only:
        for component in ["53f", "54f"]:
            component_runs.append(_run_component(component, COMPONENTS[component], args=args, out_root=out_root))
    else:
        for component, spec in COMPONENTS.items():
            summary_path = out_root / "component_runs" / component / f"{spec['stem']}_summary.json"
            component_runs.append(
                {
                    "component": component,
                    "family": spec["family"],
                    "seeds": _component_seeds(args, component),
                    "command": None,
                    "summary_path": _rel(summary_path),
                    "summary_config": _rel(out_root / "component_configs" / f"{component}_summary.json"),
                    "returncode": 0 if summary_path.exists() else 1,
                }
            )

    component_summaries = _load_component_summaries(component_runs)
    run_rows = _index_runs(component_summaries)
    expected_count = len(args.seeds_53f) + len(args.seeds_54f)
    passed_runs = [row for row in run_rows if row.get("status") == "pass" and row.get("field_dump")]
    transition_rows = [
        _classify_transition(row, args=args, turning_threshold=turning_threshold)
        for row in passed_runs
    ]
    selected = [row for row in transition_rows if row["selector_pass"]]
    selected_families = sorted({str(row["family"]) for row in selected})
    family_counts: dict[str, dict[str, int]] = {}
    transition_class_counts: dict[str, int] = {}
    for row in transition_rows:
        family = str(row["family"])
        if family not in family_counts:
            family_counts[family] = {"total": 0, "selected": 0}
        family_counts[family]["total"] += 1
        if row["selector_pass"]:
            family_counts[family]["selected"] += 1
        transition_class_counts[row["transition_class"]] = transition_class_counts.get(row["transition_class"], 0) + 1

    if len(selected_families) == 2 and len(selected) >= 2:
        overall_class = "fresh_seed_gate_transition_selector_family_plural_available"
        verdict = "step59za_fresh_seed_gate_transition_selector_family_plural_available_non_promoting"
    elif selected:
        overall_class = "fresh_seed_gate_transition_selector_available_but_family_limited_or_rare"
        verdict = "step59za_fresh_seed_gate_transition_selector_available_but_family_limited_or_rare_non_promoting"
    else:
        overall_class = "fresh_seed_gate_transition_selector_not_available_in_small_panel"
        verdict = "step59za_fresh_seed_gate_transition_selector_not_available_in_small_panel_non_promoting"

    checks = {
        "source_59z_expected_class": p59z.get("overall_class")
        == "native_availability_requires_fresh_selector_frequency_not_feature_repair",
        "component_summaries_loaded": len(component_summaries) == 2,
        "expected_rows_loaded": len(run_rows) == expected_count,
        "all_loaded_runs_passed": len(passed_runs) == expected_count,
        "transition_rows_classified": len(transition_rows) == expected_count,
        "fixed_selector_no_repair": True,
    }
    result = {
        "schema_name": "P30Step59ZAFreshSeedGateTransitionAvailabilityPanelSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_bounded_cuda_then_classifier" if not args.dry_run else "dry_run",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "turning_threshold": turning_threshold,
            "component_runs": component_runs,
            "transition_rows": transition_rows,
            "selected_count": len(selected),
            "fresh_row_count": len(transition_rows),
            "selected_families": selected_families,
            "family_counts": family_counts,
            "transition_class_counts": transition_class_counts,
            "interpretation": (
                "59ZA is the first native-availability panel for the 59X selector. It tests whether fresh "
                "seeds in historically selected families produce the transition without direct feature repair."
            ),
            "next_step": {
                "step_id": "59ZB",
                "title": "Fresh-Seed Availability Result Classifier",
                "mode": "analysis_only",
                "purpose": (
                    "Classify 59ZA as fresh availability, family-limited rarity, or absence before any broader "
                    "regime design."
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
            "source_59z": _rel(args.source_59z),
            "source_58j": _rel(args.source_58j),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_transition_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, transition_rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZA - Fresh-Seed Gate-Transition Availability Panel",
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
                f"- Fresh rows: {len(transition_rows)}",
                f"- Selector passes: {len(selected)}",
                f"- Selected families: {', '.join(selected_families) if selected_families else 'none'}",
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
                "next_step": "59ZB",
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
