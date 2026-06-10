#!/usr/bin/env python3
"""P30 Step 59R: inspect temporal formation of CM4 material/balance edges."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step58g_spatial_synchronized_coarrival_audit import _dilate_mask, _normal_fields  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59r-cm4-edge-trajectory-timing-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59r_cm4_edge_trajectory_timing_audit_summary_v1.json"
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
SOURCE_59Q = (
    ROOT
    / "outputs/p30/step59q-counterbalanced-edge-near-miss-boundary-v1"
    / "p30_step59q_counterbalanced_edge_near_miss_boundary_summary.json"
)


INTRO = """\
Step 59R audits the temporal formation of the CM4 material/balance compatible
edge.

59Q blocked immediate near-miss repair. 59R asks when the three parts of the
counterbalanced edge relation co-form: material-band mass, opposed
material/ambient components, and non-negative edge margin. This is still
analysis-only and uses existing field dumps.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit CM4 compatible-edge trajectory timing.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58i", type=Path, default=SOURCE_58I)
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59q", type=Path, default=SOURCE_59Q)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59r_cm4_edge_trajectory_timing_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--start-step", type=int, default=65)
    parser.add_argument("--end-step", type=int, default=120)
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


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): idx for idx, step in enumerate(np.asarray(steps).tolist())}


def _max_run(steps: list[int], stride: int) -> int:
    if not steps:
        return 0
    best = 1
    current = 1
    prev = steps[0]
    for step in steps[1:]:
        if int(step) - int(prev) == int(stride):
            current += 1
        else:
            best = max(best, current)
            current = 1
        prev = step
    return max(best, current)


def _threshold_from_58j(post_58j: dict[str, Any]) -> float:
    rows = post_58j.get("route_rows") or []
    for row in rows:
        if row.get("band_dj_mean") is not None and row.get("band_dj_margin_to_positive_envelope") is not None:
            return float(row["band_dj_mean"]) - float(row["band_dj_margin_to_positive_envelope"])
    return -0.0009435219690203667


def _row_windows(
    row: dict[str, Any],
    *,
    background: float,
    inner_radius: int,
    mass_floor_threshold: float,
    edge_margin_threshold: float,
    turning_threshold: float,
    start_step: int,
    end_step: int,
    stride: int,
) -> list[dict[str, Any]]:
    field_path = ROOT / str(row["field_dump"])
    masks_path = ROOT / str(row["source_masks_npz"])
    mask_key = str(row["loaded_mask_key"])
    with np.load(masks_path) as masks:
        union = np.asarray(masks[mask_key], dtype=bool)
    band = _dilate_mask(union, int(inner_radius)) & ~union
    nx, ny = _normal_fields(union)
    band_cells = max(int(np.count_nonzero(band)), 1)
    out = []
    with np.load(field_path) as fields:
        c_arr = np.asarray(fields["post_core_pre_closure__C_field"], dtype=np.float32)
        c_steps = _index_by_step(fields["post_core_pre_closure__C_field__steps"])
        jx_arr = np.asarray(fields["post_J_postclamp__Jx_field"], dtype=np.float32)
        jy_arr = np.asarray(fields["post_J_postclamp__Jy_field"], dtype=np.float32)
        j_steps = _index_by_step(fields["post_J_postclamp__Jx_field__steps"])
        for step in range(int(start_step), int(end_step) + 1, int(stride)):
            next_step = int(step) + int(stride)
            if step not in c_steps or next_step not in c_steps or step not in j_steps or next_step not in j_steps:
                continue
            c_t = c_arr[c_steps[step]]
            high_t = np.clip(c_t - float(background), 0.0, None)
            material = band & (high_t > 0.0)
            ambient = band & ~material
            j_t = jx_arr[j_steps[step]] * nx + jy_arr[j_steps[step]] * ny
            j_next = jx_arr[j_steps[next_step]] * nx + jy_arr[j_steps[next_step]] * ny
            dj = j_next - j_t
            material_cells = int(np.count_nonzero(material))
            ambient_cells = int(np.count_nonzero(ambient))
            material_mean = float(np.mean(dj[material])) if material_cells else 0.0
            ambient_mean = float(np.mean(dj[ambient])) if ambient_cells else 0.0
            material_component = (material_cells / band_cells) * material_mean
            ambient_component = (ambient_cells / band_cells) * ambient_mean
            band_dj_mean = float(np.mean(dj[band]))
            margin = band_dj_mean - float(turning_threshold)
            mass = float(np.sum(high_t[band]))
            mass_floor_pass = mass >= mass_floor_threshold
            opposed = material_component * ambient_component < 0.0
            edge_margin_pass = margin >= edge_margin_threshold
            relation_pass = mass_floor_pass and opposed and edge_margin_pass
            out.append(
                {
                    "row_id": row.get("row_id"),
                    "step": step,
                    "next_step": next_step,
                    "mass": mass,
                    "material_cell_fraction": material_cells / band_cells,
                    "material_component": material_component,
                    "ambient_component": ambient_component,
                    "band_dj_mean": band_dj_mean,
                    "edge_margin": margin,
                    "mass_floor_pass": mass_floor_pass,
                    "opposed_components": opposed,
                    "edge_margin_pass": edge_margin_pass,
                    "relation_pass": relation_pass,
                }
            )
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58i = _load_json(args.source_58i)
    source_58j = _load_json(args.source_58j)
    source_59q = _load_json(args.source_59q)
    p58i = _post(source_58i)
    p58j = _post(source_58j)
    p59q = _post(source_59q)
    turning_threshold = _threshold_from_58j(p58j)
    fields_by_id = {row["row_id"]: row for row in p58i.get("audited_rows") or []}
    boundary_rows = p59q.get("boundary_rows") or []
    selected_boundary_classes = {
        "cm4_reference_edge",
        "margin_deficit_with_material_and_opposition",
        "mass_deficit_with_balance_and_opposition",
        "opposition_deficit_with_mass_and_margin",
    }
    selected = [row for row in boundary_rows if row.get("boundary_class") in selected_boundary_classes]
    all_windows: list[dict[str, Any]] = []
    trajectory_rows: list[dict[str, Any]] = []
    for boundary in selected:
        field_row = fields_by_id.get(str(boundary["row_id"]))
        if not field_row:
            continue
        windows = _row_windows(
            field_row,
            background=float(args.background),
            inner_radius=int(args.inner_radius),
            mass_floor_threshold=float(args.mass_floor_threshold),
            edge_margin_threshold=float(args.edge_margin_threshold),
            turning_threshold=turning_threshold,
            start_step=int(args.start_step),
            end_step=int(args.end_step),
            stride=int(args.step_stride),
        )
        relation_steps = [int(row["step"]) for row in windows if row["relation_pass"]]
        mass_steps = [int(row["step"]) for row in windows if row["mass_floor_pass"]]
        opposed_steps = [int(row["step"]) for row in windows if row["opposed_components"]]
        margin_steps = [int(row["step"]) for row in windows if row["edge_margin_pass"]]
        window85 = next((row for row in windows if row["step"] == 85), None)
        if relation_steps:
            timing_class = "relation_window_available"
        elif mass_steps and opposed_steps and margin_steps:
            timing_class = "components_temporally_misaligned"
        elif mass_steps and opposed_steps:
            timing_class = "margin_missing_over_window"
        elif opposed_steps and margin_steps:
            timing_class = "mass_floor_missing_over_window"
        elif mass_steps and margin_steps:
            timing_class = "opposition_missing_over_window"
        else:
            timing_class = "relation_components_sparse_or_absent"
        trajectory_rows.append(
            {
                "row_id": boundary["row_id"],
                "boundary_class": boundary["boundary_class"],
                "actual_compatibility_class": boundary.get("actual_compatibility_class"),
                "route_class": boundary.get("route_class"),
                "timing_class": timing_class,
                "relation_steps": relation_steps,
                "first_relation_step": relation_steps[0] if relation_steps else None,
                "last_relation_step": relation_steps[-1] if relation_steps else None,
                "relation_window_count": len(relation_steps),
                "max_relation_run": _max_run(relation_steps, int(args.step_stride)),
                "mass_floor_step_count": len(mass_steps),
                "opposed_step_count": len(opposed_steps),
                "edge_margin_step_count": len(margin_steps),
                "relation_at_85": bool(window85 and window85["relation_pass"]),
                "window85": window85,
            }
        )
        all_windows.extend({**row, "boundary_class": boundary["boundary_class"]} for row in windows)

    cm4_rows = [row for row in trajectory_rows if row["boundary_class"] == "cm4_reference_edge"]
    cm4_relation_at_85 = sum(1 for row in cm4_rows if row["relation_at_85"])
    cm4_has_relation = sum(1 for row in cm4_rows if row["relation_window_count"] > 0)
    near_miss_has_relation = [
        row
        for row in trajectory_rows
        if row["boundary_class"] != "cm4_reference_edge" and row["relation_window_count"] > 0
    ]
    if cm4_relation_at_85 == len(cm4_rows) and cm4_has_relation == len(cm4_rows) and not near_miss_has_relation:
        overall_class = "cm4_edge_relation_is_temporal_coformation_not_static_copresence"
        verdict = "step59r_cm4_edge_trajectory_timing_classified_non_promoting"
    else:
        overall_class = "cm4_edge_trajectory_timing_unresolved"
        verdict = "step59r_cm4_edge_trajectory_timing_unresolved_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59q_expected_class": p59q.get("overall_class")
        == "near_miss_surfaces_define_edge_preservation_before_repair",
        "selected_rows_loaded": len(selected) >= 10,
        "cm4_rows_loaded": len(cm4_rows) == 3,
        "cm4_relation_at_85": cm4_relation_at_85 == 3,
        "near_misses_do_not_reach_relation": not near_miss_has_relation,
    }
    result = {
        "schema_name": "P30Step59RCM4EdgeTrajectoryTimingAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_trajectory_timing",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "turning_threshold": turning_threshold,
            "trajectory_rows": trajectory_rows,
            "window_rows": all_windows,
            "interpretation": (
                "The CM4 edge relation should be treated as temporal co-formation. The relevant question is "
                "not whether a row contains material and balance ingredients, but whether mass floor, component "
                "opposition, and edge margin overlap in time. Near misses expose missing or mistimed components."
            ),
            "next_step": {
                "step_id": "59S",
                "title": "CM4 Edge Preservation Test Design",
                "mode": "analysis_first_then_optional_cuda",
                "purpose": (
                    "Define the smallest CUDA test that perturbs or repeats CM4 edge rows while measuring "
                    "whether the temporal overlap relation survives, rather than repairing near misses by "
                    "adding ingredients."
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
            "source_58i": _rel(args.source_58i),
            "source_58j": _rel(args.source_58j),
            "source_59q": _rel(args.source_59q),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    traj_path = out_root / f"{args.artifact_stem}_trajectory_rows.jsonl"
    win_path = out_root / f"{args.artifact_stem}_window_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(traj_path, trajectory_rows)
    _write_jsonl(win_path, all_windows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59R - CM4 Edge Trajectory Timing Audit",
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
                f"- Selected rows: {len(selected)}",
                f"- CM4 rows: {len(cm4_rows)}",
                f"- CM4 relation at step 85: {cm4_relation_at_85}",
                f"- Near misses with any relation window: {len(near_miss_has_relation)}",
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
                "next_step": "59S",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
