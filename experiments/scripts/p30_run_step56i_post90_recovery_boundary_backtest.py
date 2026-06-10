#!/usr/bin/env python3
"""P30 Step 56I: backtest post-90 recovery boundary across 55M rows."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any

import numpy as np


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402
from p30_run_step53f_fixed_role_taxonomy_replication import MASK_KEY  # noqa: E402
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _field, _normal_fields  # noqa: E402
from p30_run_step56d_event_phase_coupling_audit import (  # noqa: E402
    SOURCE_53F_SUMMARY,
    SOURCE_53J_SUMMARY,
    SOURCE_53P_SUMMARY,
    SOURCE_54F_SUMMARY,
    SOURCE_54S_SUMMARY,
    SOURCE_55J_SUMMARY,
    SOURCE_55N_SUMMARY,
    _run_map,
)


SOURCE_55M_SUMMARY = (
    ROOT
    / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
    / "p30_step55m_outward_j_turn_formation_driver_audit_summary.json"
)
SOURCE_56H_SUMMARY = (
    ROOT
    / "outputs/p30/step56h-net-turn-retention-boundary-audit-v1"
    / "p30_step56h_net_turn_retention_boundary_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56i-post90-recovery-boundary-backtest-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56i_post90_recovery_boundary_backtest_summary_v1.json"


INTRO = """\
Step 56I backtests the post90 material-recovery boundary.

56H found that, in the focused TM1/TM2/TM4 controls, coformation is selected
by:

  step90 material floor is present,
  and J_outward recovers from step90 to step95.

56I applies the same rule across the full 17-row 55M surface. This is still
analysis-only. It tests whether the compact local boundary survives broader
observation before any new CUDA design is considered.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backtest P30 Step 56I post90 recovery boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--source-56h-summary", type=Path, default=SOURCE_56H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56i_post90_recovery_boundary_backtest")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _boundary_for_run(run: dict[str, Any], args: argparse.Namespace) -> dict[str, float]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks_npz = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks_npz[MASK_KEY], dtype=bool)
    inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
    nx, ny, _, _ = _normal_fields(union)
    c90 = _field(fields, "post_core_pre_closure__C_field", 90)
    high90 = np.clip(c90 - float(args.background), 0.0, None)
    jx90 = _field(fields, "post_J_postclamp__Jx_field", 90)
    jy90 = _field(fields, "post_J_postclamp__Jy_field", 90)
    jx95 = _field(fields, "post_J_postclamp__Jx_field", 95)
    jy95 = _field(fields, "post_J_postclamp__Jy_field", 95)
    j90 = float(np.mean((jx90 * nx + jy90 * ny)[inner]))
    j95 = float(np.mean((jx95 * nx + jy95 * ny)[inner]))
    return {
        "mass_at_90": float(np.sum(high90[inner])),
        "j_outward_mean_90": j90,
        "j_outward_mean_95": j95,
        "j_delta_90_95": float(j95 - j90),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_53f = _load_json(args.source_53f_summary)
    source_53j = _load_json(args.source_53j_summary)
    source_53p = _load_json(args.source_53p_summary)
    source_54f = _load_json(args.source_54f_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55j = _load_json(args.source_55j_summary)
    source_55n = _load_json(args.source_55n_summary)
    source_55m = _load_json(args.source_55m_summary)
    source_56h = _load_json(args.source_56h_summary)
    run_by_id = _run_map(source_53f, source_53j, source_53p, source_54f, source_54s, source_55j)
    material_floor = float((source_56h.get("post_result_classification") or {}).get("material_floor") or 0.0)
    class_by_row = {
        str(row["row_id"]): row
        for row in (source_55n.get("post_result_classification") or {}).get("coformation_rows") or []
    }
    rows = []
    for row_id, class_row in sorted(class_by_row.items()):
        run = run_by_id.get(row_id)
        if not run or not run.get("field_dump"):
            continue
        metrics = _boundary_for_run(run, args)
        boundary_pass = metrics["mass_at_90"] >= material_floor and metrics["j_delta_90_95"] > 0.0
        rows.append(
            {
                "row_id": row_id,
                "seed": class_row.get("seed"),
                "coformation_class": class_row.get("coformation_class"),
                "ladder_rung": class_row.get("ladder_rung"),
                "inner_capture": bool(class_row.get("inner_capture")),
                "post90_material_recovery_pass": bool(boundary_pass),
                **metrics,
            }
        )
    selected = [row for row in rows if row["post90_material_recovery_pass"]]
    false_positive = [row for row in selected if row["coformation_class"] != "TM4_turn_material_coformed_capture"]
    false_negative = [
        row
        for row in rows
        if row["coformation_class"] == "TM4_turn_material_coformed_capture" and not row["post90_material_recovery_pass"]
    ]
    if selected and not false_positive and not false_negative:
        overall_class = "post90_material_recovery_boundary_backtest_passes_full_55m_surface"
        verdict = "step56i_post90_material_recovery_boundary_backtest_passes_full_55m_surface_non_promoting"
    elif selected:
        overall_class = "post90_material_recovery_boundary_backtest_has_leakage"
        verdict = "step56i_post90_material_recovery_boundary_backtest_has_leakage_non_promoting"
    else:
        overall_class = "post90_material_recovery_boundary_backtest_fails"
        verdict = "step56i_post90_material_recovery_boundary_backtest_fails_non_promoting"
    checks = {
        "source_56h_expected_class": (source_56h.get("post_result_classification") or {}).get("overall_class")
        == "post90_turn_recovery_under_material_floor_selects_coformation",
        "material_floor_loaded": material_floor > 0.0,
        "seventeen_rows_loaded": len(rows) == 17,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56IPost90RecoveryBoundaryBacktestSummary",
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
            "false_positive_rows": false_positive,
            "false_negative_rows": false_negative,
            "interpretation": (
                "56I backtests the post90 material-recovery boundary across the full 55M surface. Passing here "
                "would make the boundary a reusable local field-phase classifier, not a promoted generator."
            ),
            "next_step": {
                "step_id": "56J",
                "title": "Post-90 Recovery Evidence Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether the post90 boundary is reusable enough to guide a new minimal design.",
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
            "source_56h_summary": _rel(args.source_56h_summary),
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
                "# P30 Step 56I - Post-90 Recovery Boundary Backtest",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selected rows: {len(selected)}",
                f"- False positives: {len(false_positive)}",
                f"- False negatives: {len(false_negative)}",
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
                "false_positive_count": len(false_positive),
                "false_negative_count": len(false_negative),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
