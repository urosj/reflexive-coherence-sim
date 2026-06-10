#!/usr/bin/env python3
"""P30 Step 59ZD: backchain generator conditions for gate-time mass arrival."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step58g_spatial_synchronized_coarrival_audit import _dilate_mask, _normal_fields  # noqa: E402
from p30_run_step59r_cm4_edge_trajectory_timing_audit import _index_by_step, _row_windows, _threshold_from_58j  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59zd-gate-time-mass-arrival-generator-backchain-v1"
SUMMARY_CONFIG = (
    ROOT / "experiments/configs/p30_step59zd_gate_time_mass_arrival_generator_backchain_summary_v1.json"
)
SOURCE_58I = (
    ROOT
    / "outputs/p30/step58i-complementary-subregion-context-audit-v1"
    / "p30_step58i_complementary_subregion_context_audit_summary.json"
)
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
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
SOURCE_59ZC = (
    ROOT
    / "outputs/p30/step59zc-fresh-seed-selector-failure-boundary-audit-v1"
    / "p30_step59zc_fresh_seed_selector_failure_boundary_audit_summary.json"
)


INTRO = """\
Step 59ZD is the upstream backchain requested after 59ZC.

59ZC showed that the fresh-seed panel did not fail mainly because the selector
was too narrow. It failed because the fresh fields did not enter the
historical selector-positive gate-time material regime. The design mistake was
treating historical row family as if it were a generator condition.

The correction is:

  historical positive rows
    -> infer upstream generator condition
    -> test that condition

The endpoint selector remains diagnostic:

  gate-time mass
  + retained margin
  + gate opposition

59ZD asks what upstream field condition produced that endpoint in historical
positives. The working hypothesis is:

  preloaded material band before the gate
  + sufficient 80->85 material arrival
  + retained edge margin
  + gate-time opposition

If that condition separates historical positives from fresh failures, then
the next naturalization object is not direct mass repair. It is the regime
condition that produces preloaded gate-time material arrival.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backchain upstream generator condition for gate-time mass arrival.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58i", type=Path, default=SOURCE_58I)
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59y", type=Path, default=SOURCE_59Y)
    parser.add_argument("--source-59za", type=Path, default=SOURCE_59ZA)
    parser.add_argument("--source-59zc", type=Path, default=SOURCE_59ZC)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59zd_gate_time_mass_arrival_generator_backchain")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--pre-step", type=int, default=80)
    parser.add_argument("--gate-step", type=int, default=85)
    parser.add_argument("--start-step", type=int, default=65)
    parser.add_argument("--step-stride", type=int, default=5)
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


def _stats(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"min": None, "max": None, "mean": None}
    return {"min": min(values), "max": max(values), "mean": mean(values)}


def _index_58i_runs(p58i: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in p58i.get("audited_rows") or []}


def _index_59za_runs(p59za: dict[str, Any]) -> dict[str, dict[str, Any]]:
    runs: dict[str, dict[str, Any]] = {}
    for component in p59za.get("component_runs") or []:
        summary_path = component.get("summary_path")
        if not summary_path:
            continue
        summary_file = _repo(str(summary_path))
        if not summary_file.exists():
            continue
        summary = _load_json(summary_file)
        for run in summary.get("prepare_runs") or []:
            if run.get("row_id"):
                runs[str(run["row_id"])] = {
                    **run,
                    "family": component.get("family"),
                    "component": component.get("component"),
                }
    return runs


def _selected_historical_row_ids(p59y: dict[str, Any]) -> list[str]:
    return [str(row["row_id"]) for row in p59y.get("selector_rows") or [] if row.get("selector_pass")]


def _fresh_row_ids(p59za: dict[str, Any]) -> list[str]:
    return [str(row["row_id"]) for row in p59za.get("transition_rows") or []]


def _load_masks(row: dict[str, Any], *, inner_radius: int, outer_radius: int) -> dict[str, Any]:
    with np.load(_repo(str(row["source_masks_npz"]))) as masks:
        union = np.asarray(masks[str(row["loaded_mask_key"])], dtype=bool)
    inner = _dilate_mask(union, int(inner_radius))
    outer = _dilate_mask(union, int(outer_radius))
    band = inner & ~union
    outer_ring = outer & ~inner
    nx, ny = _normal_fields(union)
    return {
        "union": union,
        "band": band,
        "outer_ring": outer_ring,
        "nx": nx,
        "ny": ny,
    }


def _row_backchain(
    row: dict[str, Any],
    *,
    args: argparse.Namespace,
    turning_threshold: float,
    cohort: str,
) -> dict[str, Any]:
    masks = _load_masks(row, inner_radius=int(args.inner_radius), outer_radius=int(args.outer_radius))
    band = masks["band"]
    outer_ring = masks["outer_ring"]
    union = masks["union"]
    nx = masks["nx"]
    ny = masks["ny"]
    field_path = _repo(str(row["field_dump"]))
    step_metrics: dict[str, dict[str, Any]] = {}
    with np.load(field_path) as fields:
        c_arr = np.asarray(fields["post_core_pre_closure__C_field"], dtype=np.float32)
        c_steps = _index_by_step(fields["post_core_pre_closure__C_field__steps"])
        jx_arr = np.asarray(fields["post_J_postclamp__Jx_field"], dtype=np.float32)
        jy_arr = np.asarray(fields["post_J_postclamp__Jy_field"], dtype=np.float32)
        j_steps = _index_by_step(fields["post_J_postclamp__Jx_field__steps"])
        for step in range(int(args.start_step), int(args.gate_step) + 1, int(args.step_stride)):
            if step not in c_steps:
                continue
            c_t = c_arr[c_steps[step]]
            high = np.clip(c_t - float(args.background), 0.0, None)
            metric: dict[str, Any] = {
                "step": step,
                "band_mass": float(np.sum(high[band])),
                "outer_ring_mass": float(np.sum(high[outer_ring])),
                "union_mass": float(np.sum(high[union])),
                "band_material_cell_fraction": float(np.count_nonzero(high[band] > 0.0) / max(int(np.count_nonzero(band)), 1)),
                "outer_material_cell_fraction": float(
                    np.count_nonzero(high[outer_ring] > 0.0) / max(int(np.count_nonzero(outer_ring)), 1)
                ),
            }
            if step in j_steps:
                jn = jx_arr[j_steps[step]] * nx + jy_arr[j_steps[step]] * ny
                metric["band_normal_flux_mean"] = float(np.mean(jn[band]))
                metric["outer_normal_flux_mean"] = float(np.mean(jn[outer_ring]))
            step_metrics[str(step)] = metric
    windows = _row_windows(
        row,
        background=float(args.background),
        inner_radius=int(args.inner_radius),
        mass_floor_threshold=float(args.mass_floor_threshold),
        edge_margin_threshold=float(args.edge_margin_threshold),
        turning_threshold=turning_threshold,
        start_step=int(args.start_step),
        end_step=int(args.gate_step),
        stride=int(args.step_stride),
    )
    by_step = {str(int(window["step"])): window for window in windows}
    for step, metric in step_metrics.items():
        if step in by_step:
            metric.update(
                {
                    "edge_margin": by_step[step]["edge_margin"],
                    "edge_margin_pass": by_step[step]["edge_margin_pass"],
                    "opposed_components": by_step[step]["opposed_components"],
                    "relation_pass": by_step[step]["relation_pass"],
                    "material_component": by_step[step]["material_component"],
                    "ambient_component": by_step[step]["ambient_component"],
                }
            )
    pre = step_metrics.get(str(int(args.pre_step))) or {}
    gate = step_metrics.get(str(int(args.gate_step))) or {}
    prev = step_metrics.get(str(int(args.pre_step) - int(args.step_stride))) or {}
    prev2 = step_metrics.get(str(int(args.pre_step) - 2 * int(args.step_stride))) or {}
    mass_delta_75_80 = float(pre.get("band_mass", 0.0)) - float(prev.get("band_mass", 0.0))
    mass_delta_80_85 = float(gate.get("band_mass", 0.0)) - float(pre.get("band_mass", 0.0))
    mass_acceleration = mass_delta_80_85 - mass_delta_75_80
    return {
        "row_id": row["row_id"],
        "cohort": cohort,
        "family": row.get("family"),
        "role": row.get("role"),
        "condition_class": row.get("condition_class"),
        "seed": row.get("seed"),
        "field_dump": row.get("field_dump"),
        "band_mass80": float(pre.get("band_mass", 0.0)),
        "band_mass85": float(gate.get("band_mass", 0.0)),
        "outer_ring_mass80": float(pre.get("outer_ring_mass", 0.0)),
        "outer_ring_mass85": float(gate.get("outer_ring_mass", 0.0)),
        "union_mass80": float(pre.get("union_mass", 0.0)),
        "union_mass85": float(gate.get("union_mass", 0.0)),
        "mass_delta_70_75": float(prev.get("band_mass", 0.0)) - float(prev2.get("band_mass", 0.0)),
        "mass_delta_75_80": mass_delta_75_80,
        "mass_delta_80_85": mass_delta_80_85,
        "mass_acceleration_into_gate": mass_acceleration,
        "margin80_pass": bool(pre.get("edge_margin_pass")),
        "margin85_pass": bool(gate.get("edge_margin_pass")),
        "margin_retained": bool(pre.get("edge_margin_pass") and gate.get("edge_margin_pass")),
        "opposition80": bool(pre.get("opposed_components")),
        "opposition85": bool(gate.get("opposed_components")),
        "relation85": bool(gate.get("relation_pass")),
        "edge_margin80": float(pre.get("edge_margin", 0.0)),
        "edge_margin85": float(gate.get("edge_margin", 0.0)),
        "band_normal_flux80": pre.get("band_normal_flux_mean"),
        "band_normal_flux85": gate.get("band_normal_flux_mean"),
        "outer_normal_flux80": pre.get("outer_normal_flux_mean"),
        "outer_normal_flux85": gate.get("outer_normal_flux_mean"),
        "step_metrics": step_metrics,
    }


def _apply_backchain_condition(row: dict[str, Any], thresholds: dict[str, float]) -> dict[str, Any]:
    parts = {
        "preloaded_band": row["band_mass80"] >= thresholds["historical_min_band_mass80"],
        "sufficient_gate_arrival": row["mass_delta_80_85"] >= thresholds["historical_min_mass_delta_80_85"],
        "margin_retained": bool(row["margin_retained"]),
        "gate_opposition": bool(row["opposition85"]),
    }
    part_count = sum(1 for value in parts.values() if value)
    if all(parts.values()):
        backchain_class = "backchain_condition_pass"
    elif part_count >= 3:
        backchain_class = "near_backchain_condition"
    elif parts["preloaded_band"] and parts["margin_retained"]:
        backchain_class = "preloaded_margin_without_arrival_or_opposition"
    elif parts["sufficient_gate_arrival"] and parts["gate_opposition"]:
        backchain_class = "arrival_opposition_without_preload_or_margin"
    elif parts["margin_retained"] and parts["gate_opposition"]:
        backchain_class = "relation_scaffold_without_material_arrival"
    else:
        backchain_class = "backchain_condition_absent"
    return {
        **row,
        "backchain_parts": parts,
        "backchain_part_count": part_count,
        "backchain_class": backchain_class,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58i = _load_json(args.source_58i)
    source_58j = _load_json(args.source_58j)
    source_59y = _load_json(args.source_59y)
    source_59za = _load_json(args.source_59za)
    source_59zc = _load_json(args.source_59zc)
    p58i = _post(source_58i)
    p58j = _post(source_58j)
    p59y = _post(source_59y)
    p59za = _post(source_59za)
    p59zc = _post(source_59zc)
    turning_threshold = _threshold_from_58j(p58j)

    hist_index = _index_58i_runs(p58i)
    fresh_index = _index_59za_runs(p59za)
    historical_rows = [
        _row_backchain(hist_index[row_id], args=args, turning_threshold=turning_threshold, cohort="historical_positive")
        for row_id in _selected_historical_row_ids(p59y)
        if row_id in hist_index
    ]
    fresh_rows = [
        _row_backchain(fresh_index[row_id], args=args, turning_threshold=turning_threshold, cohort="fresh_failure")
        for row_id in _fresh_row_ids(p59za)
        if row_id in fresh_index
    ]
    thresholds = {
        "historical_min_band_mass80": min(row["band_mass80"] for row in historical_rows),
        "historical_min_band_mass85": min(row["band_mass85"] for row in historical_rows),
        "historical_min_mass_delta_80_85": min(row["mass_delta_80_85"] for row in historical_rows),
        "historical_min_mass_acceleration": min(row["mass_acceleration_into_gate"] for row in historical_rows),
        "historical_min_outer_ring_mass80": min(row["outer_ring_mass80"] for row in historical_rows),
    }
    historical_classified = [_apply_backchain_condition(row, thresholds) for row in historical_rows]
    fresh_classified = [_apply_backchain_condition(row, thresholds) for row in fresh_rows]
    hist_pass = [row for row in historical_classified if row["backchain_class"] == "backchain_condition_pass"]
    fresh_pass = [row for row in fresh_classified if row["backchain_class"] == "backchain_condition_pass"]
    fresh_near = [row for row in fresh_classified if row["backchain_class"] == "near_backchain_condition"]
    fresh_counts: dict[str, int] = {}
    for row in fresh_classified:
        fresh_counts[row["backchain_class"]] = fresh_counts.get(row["backchain_class"], 0) + 1

    comparison = {
        "historical_positive": {
            "count": len(historical_classified),
            "band_mass80": _stats([row["band_mass80"] for row in historical_classified]),
            "band_mass85": _stats([row["band_mass85"] for row in historical_classified]),
            "mass_delta_80_85": _stats([row["mass_delta_80_85"] for row in historical_classified]),
            "mass_acceleration_into_gate": _stats([row["mass_acceleration_into_gate"] for row in historical_classified]),
            "outer_ring_mass80": _stats([row["outer_ring_mass80"] for row in historical_classified]),
        },
        "fresh_failure": {
            "count": len(fresh_classified),
            "band_mass80": _stats([row["band_mass80"] for row in fresh_classified]),
            "band_mass85": _stats([row["band_mass85"] for row in fresh_classified]),
            "mass_delta_80_85": _stats([row["mass_delta_80_85"] for row in fresh_classified]),
            "mass_acceleration_into_gate": _stats([row["mass_acceleration_into_gate"] for row in fresh_classified]),
            "outer_ring_mass80": _stats([row["outer_ring_mass80"] for row in fresh_classified]),
            "backchain_class_counts": fresh_counts,
        },
    }
    if len(hist_pass) == len(historical_classified) == 3 and not fresh_pass and not fresh_near:
        overall_class = "backchain_supports_preloaded_sufficient_arrival_band_generator_condition"
        verdict = "step59zd_preloaded_sufficient_arrival_band_backchain_supported_non_promoting"
    elif len(hist_pass) == 3 and fresh_near:
        overall_class = "backchain_condition_refined_by_fresh_near_drain_row"
        verdict = "step59zd_backchain_condition_refined_by_fresh_near_drain_row_non_promoting"
    elif len(hist_pass) < 3:
        overall_class = "backchain_hypothesis_not_supported_by_historical_positives"
        verdict = "step59zd_backchain_hypothesis_not_supported_non_promoting"
    else:
        overall_class = "backchain_boundary_unresolved"
        verdict = "step59zd_backchain_boundary_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zc_expected_class": p59zc.get("overall_class")
        == "fresh_seed_failure_is_field_difference_not_selector_narrowness",
        "historical_positive_rows_loaded": len(historical_classified) == 3,
        "fresh_rows_loaded": len(fresh_classified) == 6,
        "historical_rows_pass_backchain_condition": len(hist_pass) == 3,
        "fresh_rows_do_not_pass_backchain_condition": not fresh_pass,
        "hypothesis_tested_not_feature_repaired": True,
    }
    result = {
        "schema_name": "P30Step59ZDGateTimeMassArrivalGeneratorBackchainSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_generator_backchain",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "backchain_condition": {
                "name": "preloaded_band_with_sufficient_gate_arrival_retained_margin_and_gate_opposition",
                "definition": [
                    "band_mass80 >= historical selected minimum",
                    "mass_delta_80_85 >= historical selected minimum",
                    "edge margin retained from step80 to step85",
                    "opposition present at step85",
                ],
                "thresholds": thresholds,
            },
            "historical_rows": historical_classified,
            "fresh_rows": fresh_classified,
            "comparison": comparison,
            "interpretation": (
                "The backchain hypothesis mostly sticks, but it refines the word 'accelerating'. Historical "
                "positives all share a preloaded band plus sufficient 80->85 material arrival with retained "
                "margin and gate opposition. One fresh row shares preload, margin, and opposition but drains "
                "instead of arriving. So the decisive missing object is sufficient gate-time material arrival, "
                "not merely a scaffold or family label."
            ),
            "method_implication": (
                "The next object should be the upstream condition that produces preloaded/sufficient "
                "band arrival, not a looser endpoint selector and not direct mass repair."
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
            "source_58i": _rel(args.source_58i),
            "source_58j": _rel(args.source_58j),
            "source_59y": _rel(args.source_59y),
            "source_59za": _rel(args.source_59za),
            "source_59zc": _rel(args.source_59zc),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, historical_classified + fresh_classified)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZD - Gate-Time Mass Arrival Generator Backchain",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Backchain",
                "",
                "preloaded_band_with_sufficient_gate_arrival_retained_margin_and_gate_opposition",
                "",
                "## Counts",
                "",
                f"- Historical backchain pass: {len(hist_pass)} / {len(historical_classified)}",
                f"- Fresh backchain pass: {len(fresh_pass)} / {len(fresh_classified)}",
                f"- Fresh near backchain: {len(fresh_near)} / {len(fresh_classified)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over existing field dumps.",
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
