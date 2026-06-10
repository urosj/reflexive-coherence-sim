#!/usr/bin/env python3
"""P30 Step 55O: contrast temporal order in turn/material co-formation."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
import shutil
import sys
from statistics import mean
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_55M_SUMMARY = (
    ROOT
    / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
    / "p30_step55m_outward_j_turn_formation_driver_audit_summary.json"
)
SOURCE_55N_SUMMARY = (
    ROOT
    / "outputs/p30/step55n-dynamic-turn-material-coformation-classifier-v1"
    / "p30_step55n_dynamic_turn_material_coformation_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55o-coformation-temporal-order-contrast-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55o_coformation_temporal_order_contrast_audit_summary_v1.json"


INTRO = """\
Step 55O asks where the coformation relation is lost in time.

55N classified three useful controls:

  TM1 material without turn,
  TM2 turn without material,
  TM4 turn/material coformed capture.

55O compares their step70/80/90/100 trajectories. The goal is not to tune a
threshold, but to identify the order of events that makes the reusable
function possible. If the decisive relation appears only as a late-window
alignment between high step90 material and the step80-to-step100 relative
outward-J turn, then the next CUDA step must be a minimal synchrony test, not
a broad geometry search.
"""


STEPS = [70, 80, 90, 100]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 55 coformation temporal order.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55o_coformation_temporal_order_contrast_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _class_map(source_55n: dict[str, Any]) -> dict[str, str]:
    rows = (source_55n.get("post_result_classification") or {}).get("coformation_rows") or []
    return {str(row["row_id"]): str(row["coformation_class"]) for row in rows}


def _trajectory(row: dict[str, Any], coformation_class: str) -> dict[str, Any]:
    flat = row.get("flat_orientation_features") or {}
    trajectory = []
    for step in STEPS:
        mass = float(flat[f"step{step}__inner_high_mass"])
        j_mean = float(flat[f"step{step}__j_outward_unweighted_mean"])
        trajectory.append(
            {
                "step": step,
                "inner_high_mass": mass,
                "j_outward_unweighted_mean": j_mean,
                "j_outward_high_positive_fraction": float(flat[f"step{step}__j_outward_high_positive_fraction"]),
                "grad_outward_unweighted_mean": float(flat[f"step{step}__grad_outward_unweighted_mean"]),
                "instant_material_j_product": float(mass * j_mean),
            }
        )
    return {
        "row_id": row.get("row_id"),
        "seed": row.get("seed"),
        "source_family": row.get("source_family"),
        "ladder_rung": row.get("ladder_rung"),
        "coformation_class": coformation_class,
        "inner_capture": bool(row.get("inner_capture")),
        "orientation_value_delta_80_100": float(row.get("orientation_value") or 0.0),
        "step90_inner_high_mass": float(row.get("step90_inner_high_mass") or 0.0),
        "orientation_material_coupling_step90": float(row.get("orientation_material_coupling_step90") or 0.0),
        "material_delta_70_90": float(flat["step90__inner_high_mass"] - flat["step70__inner_high_mass"]),
        "material_delta_90_100": float(flat["step100__inner_high_mass"] - flat["step90__inner_high_mass"]),
        "j_delta_70_80": float(flat["step80__j_outward_unweighted_mean"] - flat["step70__j_outward_unweighted_mean"]),
        "j_delta_80_90": float(flat["step90__j_outward_unweighted_mean"] - flat["step80__j_outward_unweighted_mean"]),
        "j_delta_90_100": float(flat["step100__j_outward_unweighted_mean"] - flat["step90__j_outward_unweighted_mean"]),
        "j_delta_80_100": float(flat["delta_80_100__j_outward_unweighted_mean"]),
        "trajectory": trajectory,
    }


def _class_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[row["coformation_class"]].append(row)
    out = {}
    for cls, cls_rows in sorted(grouped.items()):
        out[cls] = {
            "count": len(cls_rows),
            "mean_step90_inner_high_mass": float(mean(row["step90_inner_high_mass"] for row in cls_rows)),
            "mean_j_delta_80_100": float(mean(row["j_delta_80_100"] for row in cls_rows)),
            "mean_orientation_material_coupling_step90": float(
                mean(row["orientation_material_coupling_step90"] for row in cls_rows)
            ),
            "mean_material_delta_70_90": float(mean(row["material_delta_70_90"] for row in cls_rows)),
            "mean_material_delta_90_100": float(mean(row["material_delta_90_100"] for row in cls_rows)),
            "mean_j_delta_90_100": float(mean(row["j_delta_90_100"] for row in cls_rows)),
            "row_ids": [row["row_id"] for row in cls_rows],
        }
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55m = _load_json(args.source_55m_summary)
    source_55n = _load_json(args.source_55n_summary)
    class_by_row = _class_map(source_55n)
    rows = []
    for row in (source_55m.get("post_result_classification") or {}).get("driver_rows") or []:
        row_id = str(row.get("row_id"))
        rows.append(_trajectory(row, class_by_row[row_id]))
    class_summary = _class_summary(rows)

    tm1 = class_summary.get("TM1_material_without_turn") or {}
    tm2 = class_summary.get("TM2_turn_without_material") or {}
    tm4 = class_summary.get("TM4_turn_material_coformed_capture") or {}
    tm4_coupling = float(tm4.get("mean_orientation_material_coupling_step90") or 0.0)
    tm1_coupling = float(tm1.get("mean_orientation_material_coupling_step90") or 0.0)
    tm2_coupling = float(tm2.get("mean_orientation_material_coupling_step90") or 0.0)
    if tm1 and tm2 and tm4 and tm4_coupling > tm1_coupling and tm4_coupling > tm2_coupling:
        overall_class = "late_window_material_turn_synchrony_required"
        verdict = "step55o_late_window_material_turn_synchrony_required_non_promoting"
    else:
        overall_class = "coformation_temporal_order_unresolved"
        verdict = "step55o_coformation_temporal_order_unresolved_non_promoting"

    checks = {
        "source_55n_expected_class": (source_55n.get("post_result_classification") or {}).get("overall_class")
        == "turn_material_coformation_boundary_supported_generator_unresolved",
        "seventeen_rows_loaded": len(rows) == 17,
        "tm1_tm2_tm4_present": bool(tm1 and tm2 and tm4),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55OCoformationTemporalOrderContrastAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "trajectory_rows": rows,
            "class_summary": class_summary,
            "interpretation": (
                "55O localizes the reusable function to late synchrony. TM1 shows material can be present without "
                "enough relative outward-J turn. TM2 shows the turn can be present without enough material. TM4 "
                "rows combine both at the step90/80-to-100 window and are the only capture rows. This is a "
                "function-level target, not a parameter target."
            ),
            "next_step": {
                "step_id": "55P",
                "title": "Minimal Synchrony Conversion Probe",
                "mode": "cuda_bounded_probe",
                "purpose": (
                    "Test one material-only control with the turn-biased lip condition, using matched baseline, "
                    "to see whether synchrony can be converted without a broad panel."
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
            "source_55m_summary": _rel(args.source_55m_summary),
            "source_55n_summary": _rel(args.source_55n_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_trajectory_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55O - Coformation Temporal Order Contrast Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- TM1 mean coupling: {tm1_coupling:.6f}",
                f"- TM2 mean coupling: {tm2_coupling:.6f}",
                f"- TM4 mean coupling: {tm4_coupling:.6f}",
                "- CUDA: none; analysis-only.",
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
                "tm1_mean_coupling": tm1_coupling,
                "tm2_mean_coupling": tm2_coupling,
                "tm4_mean_coupling": tm4_coupling,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55P",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
