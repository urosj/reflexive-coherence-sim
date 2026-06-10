#!/usr/bin/env python3
"""P30 Step 57B: backcast post90 recovery classifier on the fixed historical slice."""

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
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _field, _normal_fields  # noqa: E402


SOURCE_57A_SUMMARY = (
    ROOT
    / "outputs/p30/step57a-post90-recovery-evidence-integration-plan-v1"
    / "p30_step57a_post90_recovery_evidence_integration_plan_summary.json"
)
SOURCE_56H_SUMMARY = (
    ROOT
    / "outputs/p30/step56h-net-turn-retention-boundary-audit-v1"
    / "p30_step56h_net_turn_retention_boundary_audit_summary.json"
)
SOURCE_56J_SUMMARY = (
    ROOT
    / "outputs/p30/step56j-post90-recovery-evidence-classifier-v1"
    / "p30_step56j_post90_recovery_evidence_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step57b-targeted-historical-backcast-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step57b_targeted_historical_backcast_summary_v1.json"


INTRO = """\
Step 57B performs the bounded historical backcast selected by Step 57A.

The purpose is integration, not search. The post90 material-recovery classifier
already reached reuse grade on the 55M surface:

  step90 inner-near material floor is present,
  and local J_outward recovers from step90 to step95.

57B applies that rule to only the fixed pre-55M historical rows found by 57A.
If older rows already contain the class, they become historical evidence that
the classifier named something we had not yet known how to see. If they do not,
the result still matters: it says the old surface was not silently carrying the
post90 recovery object, so the next naturalization step should interrogate the
missing step90 boundary rather than keep scanning history.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Backcast P30 Step 57B post90 recovery classifier on fixed historical rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-57a-summary", type=Path, default=SOURCE_57A_SUMMARY)
    parser.add_argument("--source-56h-summary", type=Path, default=SOURCE_56H_SUMMARY)
    parser.add_argument("--source-56j-summary", type=Path, default=SOURCE_56J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step57b_targeted_historical_backcast")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _boundary_for_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    field_path = ROOT / str(row["field_dump"])
    mask_path = ROOT / str(row["source_masks_npz"])
    mask_key = str(row["loaded_mask_key"])
    with np.load(field_path) as fields, np.load(mask_path) as masks:
        union = np.asarray(masks[mask_key], dtype=bool)
        inner = np.asarray(_dilate_mask(union, int(args.inner_radius)), dtype=bool) & ~union
        nx, ny, _, _ = _normal_fields(union)
        c90 = _field(fields, "post_core_pre_closure__C_field", 90)
        high90 = np.clip(c90 - float(args.background), 0.0, None)
        jx90 = _field(fields, "post_J_postclamp__Jx_field", 90)
        jy90 = _field(fields, "post_J_postclamp__Jy_field", 90)
        jx95 = _field(fields, "post_J_postclamp__Jx_field", 95)
        jy95 = _field(fields, "post_J_postclamp__Jy_field", 95)
        j90 = jx90 * nx + jy90 * ny
        j95 = jx95 * nx + jy95 * ny
        if not np.any(inner):
            raise ValueError(f"empty inner band for {row.get('row_id')}")
        return {
            "mask_key": mask_key,
            "source_area_px": int(np.sum(union)),
            "inner_area_px": int(np.sum(inner)),
            "mass_at_90": float(np.sum(high90[inner])),
            "j_outward_mean_90": float(np.mean(j90[inner])),
            "j_outward_mean_95": float(np.mean(j95[inner])),
            "j_delta_90_95": float(np.mean(j95[inner]) - np.mean(j90[inner])),
        }


def _row_class(material_pass: bool, recovery_pass: bool) -> str:
    if material_pass and recovery_pass:
        return "H3_post90_material_recovery_candidate"
    if material_pass:
        return "H1_material_without_post90_recovery"
    if recovery_pass:
        return "H2_recovery_without_material"
    return "H0_no_material_no_recovery"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_57a = _load_json(args.source_57a_summary)
    source_56h = _load_json(args.source_56h_summary)
    source_56j = _load_json(args.source_56j_summary)
    material_floor = float((source_56h.get("post_result_classification") or {}).get("material_floor") or 0.0)
    eligible = (source_57a.get("post_result_classification") or {}).get("eligible_historical_rows") or []
    rows: list[dict[str, Any]] = []
    for row in eligible:
        metrics = _boundary_for_row(row, args)
        material_pass = metrics["mass_at_90"] >= material_floor
        recovery_pass = metrics["j_delta_90_95"] > 0.0
        rows.append(
            {
                "row_id": row.get("row_id"),
                "seed": row.get("seed"),
                "row_family": row.get("row_family"),
                "row_role": row.get("row_role"),
                "load_id": row.get("load_id"),
                "summary_path": row.get("summary_path"),
                "field_dump": row.get("field_dump"),
                "source_masks_npz": row.get("source_masks_npz"),
                "loaded_mask_key": row.get("loaded_mask_key"),
                "material_floor_pass": bool(material_pass),
                "post90_recovery_pass": bool(recovery_pass),
                "post90_material_recovery_pass": bool(material_pass and recovery_pass),
                "historical_backcast_class": _row_class(bool(material_pass), bool(recovery_pass)),
                **metrics,
            }
        )

    selected = [row for row in rows if row["post90_material_recovery_pass"]]
    material_only = [row for row in rows if row["historical_backcast_class"] == "H1_material_without_post90_recovery"]
    recovery_only = [row for row in rows if row["historical_backcast_class"] == "H2_recovery_without_material"]
    absent = [row for row in rows if row["historical_backcast_class"] == "H0_no_material_no_recovery"]
    class_counts: dict[str, int] = {}
    for row in rows:
        key = str(row["historical_backcast_class"])
        class_counts[key] = class_counts.get(key, 0) + 1

    if not rows:
        overall_class = "historical_backcast_no_eligible_rows"
        verdict = "step57b_historical_backcast_no_eligible_rows_non_promoting"
        next_title = "Step90 Boundary Interrogation"
        next_purpose = "No bounded historical slice exists; interrogate the missing step90 support boundary."
    elif selected:
        overall_class = "historical_slice_contains_post90_material_recovery_candidates"
        verdict = "step57b_historical_slice_contains_post90_material_recovery_candidates_non_promoting"
        next_title = "Historical Candidate Integration Classifier"
        next_purpose = "Classify what older positive rows add to the naturalization question before adding new runs."
    elif material_only and recovery_only:
        overall_class = "historical_slice_separates_material_and_recovery_without_joint_class"
        verdict = "step57b_historical_slice_separates_material_and_recovery_without_joint_class_non_promoting"
        next_title = "Step90 Coupling Boundary Interrogation"
        next_purpose = "The old slice has both pieces separately; ask what couples material floor to post90 recovery."
    elif material_only:
        overall_class = "historical_slice_has_material_floor_without_post90_recovery"
        verdict = "step57b_historical_slice_has_material_floor_without_post90_recovery_non_promoting"
        next_title = "Post90 Recovery Boundary Interrogation"
        next_purpose = "The old slice has material but not recovery; ask what turns retained material into recovery."
    elif recovery_only:
        overall_class = "historical_slice_has_recovery_without_material_floor"
        verdict = "step57b_historical_slice_has_recovery_without_material_floor_non_promoting"
        next_title = "Step90 Material Floor Interrogation"
        next_purpose = "The old slice has recovery but not material floor; ask what creates retained step90 material."
    else:
        overall_class = "historical_slice_contains_no_post90_recovery_object"
        verdict = "step57b_historical_slice_contains_no_post90_recovery_object_non_promoting"
        next_title = "Step90 Boundary Interrogation"
        next_purpose = "The old slice does not carry the object; interrogate the missing step90/post90 boundary directly."

    checks = {
        "source_57a_slice_available": (source_57a.get("post_result_classification") or {}).get("overall_class")
        == "bounded_historical_backcast_slice_available",
        "source_56j_reuse_grade_classifier": (source_56j.get("post_result_classification") or {}).get("overall_class")
        == "post90_material_recovery_reusable_local_phase_classifier",
        "material_floor_loaded": material_floor > 0.0,
        "all_eligible_rows_evaluated": len(rows) == len(eligible),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step57BTargetedHistoricalBackcastSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "material_floor": material_floor,
            "inner_radius": int(args.inner_radius),
            "background": float(args.background),
            "historical_backcast_rows": rows,
            "selected_rows": selected,
            "material_only_rows": material_only,
            "recovery_only_rows": recovery_only,
            "absent_rows": absent,
            "class_counts": class_counts,
            "interpretation": (
                "57B integrates older evidence through a reuse-grade classifier instead of scanning broadly. "
                "The backcast result decides whether history already contains the post90 recovery object or "
                "whether the next step should interrogate the missing generator boundary directly."
            ),
            "next_step": {
                "step_id": "57C",
                "title": next_title,
                "mode": "analysis_first",
                "purpose": next_purpose,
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
            "source_57a_summary": _rel(args.source_57a_summary),
            "source_56h_summary": _rel(args.source_56h_summary),
            "source_56j_summary": _rel(args.source_56j_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_historical_backcast_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 57B - Targeted Historical Backcast",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Historical rows: {len(rows)}",
                f"- Selected rows: {len(selected)}",
                f"- Class counts: {class_counts}",
                f"- Material floor: {material_floor:.9f}",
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
                "historical_rows": len(rows),
                "selected_count": len(selected),
                "class_counts": class_counts,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "57C",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
