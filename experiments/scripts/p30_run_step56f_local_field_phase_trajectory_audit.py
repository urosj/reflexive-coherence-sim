#!/usr/bin/env python3
"""P30 Step 56F: audit local field phase trajectories."""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
import shutil
import sys
from statistics import mean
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
    SOURCE_55P_SUMMARY,
    SOURCE_56B_SUMMARY,
    _run_map,
    _selected_rows,
)


SOURCE_56E_SUMMARY = (
    ROOT
    / "outputs/p30/step56e-event-phase-boundary-classifier-v1"
    / "p30_step56e_event_phase_boundary_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56f-local-field-phase-trajectory-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56f_local_field_phase_trajectory_audit_summary_v1.json"


INTRO = """\
Step 56F audits the local field trajectory after global event telemetry failed.

The retained object is local field phase: material accumulation, material
release, and relative outward-J turn in the inner-near band. 56F therefore
uses field dumps at 5-step resolution from the same TM1/TM2/TM4 controls and
the two lip probes.

The central feature is not a new scalar target to tune. It is a trajectory
relation: positive late J turn must occur while enough inner-near material is
available.
"""


STEPS = list(range(50, 121, 5))


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 56F local field phase trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--source-53j-summary", type=Path, default=SOURCE_53J_SUMMARY)
    parser.add_argument("--source-53p-summary", type=Path, default=SOURCE_53P_SUMMARY)
    parser.add_argument("--source-54f-summary", type=Path, default=SOURCE_54F_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--source-55n-summary", type=Path, default=SOURCE_55N_SUMMARY)
    parser.add_argument("--source-55p-summary", type=Path, default=SOURCE_55P_SUMMARY)
    parser.add_argument("--source-56b-summary", type=Path, default=SOURCE_56B_SUMMARY)
    parser.add_argument("--source-56e-summary", type=Path, default=SOURCE_56E_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56f_local_field_phase_trajectory_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _trajectory(run: dict[str, Any], row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    fields = np.load(ROOT / str(run["field_dump"]))
    masks_npz = np.load(ROOT / str(run["source_masks_npz"]))
    union = np.asarray(masks_npz[MASK_KEY], dtype=bool)
    inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
    nx, ny, _, _ = _normal_fields(union)
    rows = []
    available = {int(step) for step in np.asarray(fields["post_core_pre_closure__C_field__steps"]).tolist()}
    for step in STEPS:
        if step not in available:
            continue
        c = _field(fields, "post_core_pre_closure__C_field", step)
        high = np.clip(c - float(args.background), 0.0, None)
        jx = _field(fields, "post_J_postclamp__Jx_field", step)
        jy = _field(fields, "post_J_postclamp__Jy_field", step)
        j_out = jx * nx + jy * ny
        rows.append(
            {
                "step": step,
                "inner_high_mass": float(np.sum(high[inner])),
                "j_outward_unweighted_mean": float(np.mean(j_out[inner])),
            }
        )
    by_step = {int(item["step"]): item for item in rows}
    delta_rows = []
    for a, b in zip(rows, rows[1:]):
        delta_j = float(b["j_outward_unweighted_mean"] - a["j_outward_unweighted_mean"])
        delta_rows.append(
            {
                "from_step": a["step"],
                "to_step": b["step"],
                "mass_at_from": a["inner_high_mass"],
                "delta_j": delta_j,
                "positive_mass_weighted_delta_j": float(max(delta_j, 0.0) * a["inner_high_mass"]),
            }
        )
    late = [item for item in delta_rows if 80 <= int(item["from_step"]) <= 95]
    peak = max(rows, key=lambda item: item["inner_high_mass"]) if rows else {}
    return {
        "row_id": row.get("row_id"),
        "seed": row.get("seed"),
        "coformation_class": row.get("coformation_class"),
        "ladder_rung": row.get("ladder_rung"),
        "probe_family": row.get("probe_family"),
        "inner_capture": row.get("inner_capture"),
        "trajectory": rows,
        "delta_rows": delta_rows,
        "mass_peak_step": peak.get("step"),
        "mass_peak_value": peak.get("inner_high_mass"),
        "j_delta_80_100": float(by_step[100]["j_outward_unweighted_mean"] - by_step[80]["j_outward_unweighted_mean"])
        if 80 in by_step and 100 in by_step
        else None,
        "mass_at_90": by_step.get(90, {}).get("inner_high_mass"),
        "late_positive_mass_weighted_turn_integral": float(sum(item["positive_mass_weighted_delta_j"] for item in late)),
        "late_positive_turn_step_count": int(sum(1 for item in late if item["delta_j"] > 0.0)),
    }


def _class_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["coformation_class"])].append(row)
    out = {}
    for cls, cls_rows in sorted(grouped.items()):
        out[cls] = {
            "count": len(cls_rows),
            "row_ids": [row["row_id"] for row in cls_rows],
            "mean_mass_at_90": float(mean(row["mass_at_90"] for row in cls_rows if row["mass_at_90"] is not None)),
            "mean_j_delta_80_100": float(mean(row["j_delta_80_100"] for row in cls_rows if row["j_delta_80_100"] is not None)),
            "mean_late_positive_mass_weighted_turn_integral": float(
                mean(row["late_positive_mass_weighted_turn_integral"] for row in cls_rows)
            ),
            "mean_late_positive_turn_step_count": float(mean(row["late_positive_turn_step_count"] for row in cls_rows)),
        }
    return out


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
    source_55p = _load_json(args.source_55p_summary)
    source_56b = _load_json(args.source_56b_summary)
    source_56e = _load_json(args.source_56e_summary)
    run_by_id = _run_map(source_53f, source_53j, source_53p, source_54f, source_54s, source_55j, source_55p, source_56b)
    rows = []
    for row in _selected_rows(source_55n, source_55p, source_56b):
        run = run_by_id.get(str(row["row_id"]))
        if run and run.get("field_dump") and run.get("source_masks_npz"):
            rows.append(_trajectory(run, row, args))
    class_summary = _class_summary(rows)
    tm4 = float((class_summary.get("TM4_turn_material_coformed_capture") or {}).get("mean_late_positive_mass_weighted_turn_integral") or 0.0)
    tm1 = float((class_summary.get("TM1_material_without_turn") or {}).get("mean_late_positive_mass_weighted_turn_integral") or 0.0)
    tm2 = float((class_summary.get("TM2_turn_without_material") or {}).get("mean_late_positive_mass_weighted_turn_integral") or 0.0)
    if tm4 > tm1 and tm4 > tm2:
        overall_class = "local_mass_weighted_turn_integral_selects_coformation"
        verdict = "step56f_local_mass_weighted_turn_integral_selects_coformation_non_promoting"
    else:
        overall_class = "local_field_phase_trajectory_not_yet_discriminative"
        verdict = "step56f_local_field_phase_trajectory_not_yet_discriminative_non_promoting"
    checks = {
        "source_56e_expected_object": (source_56e.get("post_result_classification") or {}).get("retained_object")
        == "local_field_phase_material_turn_trajectory",
        "relevant_rows_loaded": len(rows) >= 7,
        "tm1_tm2_tm4_present": all(key in class_summary for key in ["TM1_material_without_turn", "TM2_turn_without_material", "TM4_turn_material_coformed_capture"]),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56FLocalFieldPhaseTrajectoryAuditSummary",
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
                "56F tests the local trajectory relation that global event telemetry missed. The mass-weighted "
                "late positive turn integral asks whether positive J turn occurs while material is available, "
                "rather than treating material and turn as independent endpoint scalars."
            ),
            "next_step": {
                "step_id": "56G",
                "title": "Local Trajectory Boundary Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether the local trajectory integral is a reusable generator boundary.",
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
            "source_56e_summary": _rel(args.source_56e_summary),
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
                "# P30 Step 56F - Local Field Phase Trajectory Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Rows loaded: {len(rows)}",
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
                "rows_loaded": len(rows),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
