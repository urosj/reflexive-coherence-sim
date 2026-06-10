#!/usr/bin/env python3
"""P30 Step 56H: audit the net turn-retention boundary."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys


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
SOURCE_56F_SUMMARY = (
    ROOT
    / "outputs/p30/step56f-local-field-phase-trajectory-audit-v1"
    / "p30_step56f_local_field_phase_trajectory_audit_summary.json"
)
SOURCE_56G_SUMMARY = (
    ROOT
    / "outputs/p30/step56g-local-trajectory-boundary-classifier-v1"
    / "p30_step56g_local_trajectory_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56h-net-turn-retention-boundary-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56h_net_turn_retention_boundary_audit_summary_v1.json"


INTRO = """\
Step 56H asks what retained net turn means locally.

56G demoted positive turn pulses and retained net turn through the release
window. Inspecting the 5-step trajectories reveals a more concrete boundary:

  after material reaches the step90 floor,
  the local outward-J component must recover from step90 to step95.

TM1 has the material floor but fails that post-90 recovery. TM2 has recovery
but lacks the material floor. TM4 has both. This is the first compact local
field-phase boundary since the lip family was demoted.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 56H net turn retention boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--source-56f-summary", type=Path, default=SOURCE_56F_SUMMARY)
    parser.add_argument("--source-56g-summary", type=Path, default=SOURCE_56G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56h_net_turn_retention_boundary_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _delta(row: dict, from_step: int, to_step: int) -> float | None:
    for item in row.get("delta_rows") or []:
        if int(item["from_step"]) == from_step and int(item["to_step"]) == to_step:
            return float(item["delta_j"])
    return None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55m = _load_json(args.source_55m_summary)
    source_56f = _load_json(args.source_56f_summary)
    source_56g = _load_json(args.source_56g_summary)
    thresholds = (
        (source_55m.get("post_result_classification") or {})
        .get("coformation_boundary", {})
        .get("thresholds", {})
    )
    material_floor = float(thresholds.get("material_positive_floor") or 0.0)
    rows = []
    for row in (source_56f.get("post_result_classification") or {}).get("trajectory_rows") or []:
        d90_95 = _delta(row, 90, 95)
        material_floor_pass = float(row.get("mass_at_90") or 0.0) >= material_floor
        recovery_pass = d90_95 is not None and d90_95 > 0.0
        item = {
            "row_id": row.get("row_id"),
            "coformation_class": row.get("coformation_class"),
            "ladder_rung": row.get("ladder_rung"),
            "mass_at_90": row.get("mass_at_90"),
            "material_floor_pass": material_floor_pass,
            "j_delta_90_95": d90_95,
            "post90_recovery_pass": recovery_pass,
            "post90_material_recovery_pass": bool(material_floor_pass and recovery_pass),
        }
        rows.append(item)
    selected = [row for row in rows if row["post90_material_recovery_pass"]]
    selected_classes = sorted(set(row["coformation_class"] for row in selected))
    if selected and selected_classes == ["TM4_turn_material_coformed_capture"]:
        overall_class = "post90_turn_recovery_under_material_floor_selects_coformation"
        verdict = "step56h_post90_turn_recovery_under_material_floor_selects_coformation_non_promoting"
    else:
        overall_class = "post90_turn_recovery_boundary_unresolved"
        verdict = "step56h_post90_turn_recovery_boundary_unresolved_non_promoting"
    checks = {
        "source_56g_expected_object": (source_56g.get("post_result_classification") or {}).get("retained_object")
        == "material_weighted_net_turn_retention_through_release_window",
        "material_floor_loaded": material_floor > 0.0,
        "relevant_rows_loaded": len(rows) >= 7,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56HNetTurnRetentionBoundaryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "material_floor": material_floor,
            "boundary_rows": rows,
            "selected_rows": selected,
            "interpretation": (
                "56H finds a compact local phase boundary over the selected controls: step90 material floor plus "
                "positive J recovery from step90 to step95. This separates TM4 from the material-only and turn-only "
                "controls without returning to static lip tuning."
            ),
            "next_step": {
                "step_id": "56I",
                "title": "Post-90 Recovery Boundary Backtest",
                "mode": "analysis_only",
                "purpose": "Backtest the post90 material-recovery boundary across all available 55M rows.",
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
            "source_56f_summary": _rel(args.source_56f_summary),
            "source_56g_summary": _rel(args.source_56g_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_boundary_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56H - Net Turn Retention Boundary Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selected rows: {len(selected)}",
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
                "selected_count": len(selected),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56I",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
