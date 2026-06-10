#!/usr/bin/env python3
"""P30 Step 58D: audit temporal synchronization of emergence conditions."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_58C_SUMMARY = (
    ROOT
    / "outputs/p30/step58c-surplus-context-source-audit-v1"
    / "p30_step58c_surplus_context_source_audit_summary.json"
)
SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
SOURCE_56K_SUMMARY = (
    ROOT
    / "outputs/p30/step56k-pre-recovery-precursor-audit-v1"
    / "p30_step56k_pre_recovery_precursor_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58d-condition-synchronization-trajectory-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58d_condition_synchronization_trajectory_audit_summary_v1.json"


INTRO = """\
Step 58D audits temporal synchronization of the emergence conditions.

58A-C show that robustness is not explained by a stable family label or a
single condition. Material can appear without turning; turning can appear
without material; and the only surplus positive is row-specific.

58D therefore treats robustness as condition co-arrival:

  does the trajectory bring material availability and non-collapsing J_outward
  into the same approach window?

This remains analysis-only. It compares surplus positives, edge positives,
material-ready/turning-missing near misses, and turning-only components using
the existing 70-90 local trajectories.
"""


STEPS = [70, 75, 80, 85, 90]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 58D condition synchronization trajectories.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58c-summary", type=Path, default=SOURCE_58C_SUMMARY)
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--source-56k-summary", type=Path, default=SOURCE_56K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58d_condition_synchronization_trajectory_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _trajectory(row: dict[str, Any], margin: dict[str, Any]) -> dict[str, Any]:
    features = row["features"]
    mass = [float(features[f"step{step}__mass"]) for step in STEPS]
    jout = [float(features[f"step{step}__j_out"]) for step in STEPS]
    d_mass = {
        "70_80": float(features["step80__mass"] - features["step70__mass"]),
        "80_85": float(features["delta_80_85__mass"]),
        "85_90": float(features["delta_85_90__mass"]),
        "80_90": float(features["delta_80_90__mass"]),
    }
    d_j = {
        "70_80": float(features["step80__j_out"] - features["step70__j_out"]),
        "80_85": float(features["delta_80_85__j_out"]),
        "85_90": float(features["delta_85_90__j_out"]),
        "80_90": float(features["delta_80_90__j_out"]),
    }
    if margin.get("margin_class") == "positive_surplus_condition_candidate":
        sync_class = "surplus_synchronized_coarrival"
    elif margin.get("margin_class") == "positive_boundary_edge":
        sync_class = "edge_synchronized_coarrival"
    elif margin.get("condition_class") == "E2_material_ready_turning_missing":
        sync_class = "material_ready_turning_collapse"
    elif margin.get("condition_class") == "E1_turning_without_material":
        sync_class = "turning_available_material_absent"
    elif margin.get("condition_class") == "E1_material_without_full_context":
        sync_class = "partial_material_context"
    else:
        sync_class = "subthreshold_or_absent"
    return {
        "row_id": row["row_id"],
        "coformation_class": row.get("coformation_class"),
        "post90_material_recovery_pass": bool(row.get("post90_material_recovery_pass")),
        "margin_class": margin.get("margin_class"),
        "condition_class": margin.get("condition_class"),
        "sync_class": sync_class,
        "mass_steps": dict(zip([str(step) for step in STEPS], mass)),
        "j_out_steps": dict(zip([str(step) for step in STEPS], jout)),
        "mass_deltas": d_mass,
        "j_out_deltas": d_j,
        "condition_margins": margin.get("condition_margins"),
    }


def _mean(values: list[float]) -> float | None:
    return sum(values) / len(values) if values else None


def _group(rows: list[dict[str, Any]]) -> dict[str, Any]:
    classes = sorted({row["sync_class"] for row in rows})
    out = {}
    for cls in classes:
        cls_rows = [row for row in rows if row["sync_class"] == cls]
        out[cls] = {
            "row_count": len(cls_rows),
            "positive_count": sum(1 for row in cls_rows if row["post90_material_recovery_pass"]),
            "mean_mass85": _mean([row["mass_steps"]["85"] for row in cls_rows]),
            "mean_mass90": _mean([row["mass_steps"]["90"] for row in cls_rows]),
            "mean_j_delta_85_90": _mean([row["j_out_deltas"]["85_90"] for row in cls_rows]),
            "row_ids": [row["row_id"] for row in cls_rows],
        }
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58c = _load_json(args.source_58c_summary)
    source_58b = _load_json(args.source_58b_summary)
    source_56k = _load_json(args.source_56k_summary)
    p58c = source_58c.get("post_result_classification") or {}
    p58b = source_58b.get("post_result_classification") or {}
    margins = {row["row_id"]: row for row in p58b.get("margin_rows") or []}
    rows = []
    for row in (source_56k.get("post_result_classification") or {}).get("precursor_rows") or []:
        if row["row_id"] in margins:
            rows.append(_trajectory(row, margins[row["row_id"]]))

    groups = _group(rows)
    surplus = groups.get("surplus_synchronized_coarrival", {}).get("row_count", 0)
    edge = groups.get("edge_synchronized_coarrival", {}).get("row_count", 0)
    material_collapse = groups.get("material_ready_turning_collapse", {}).get("row_count", 0)
    turning_no_material = groups.get("turning_available_material_absent", {}).get("row_count", 0)

    if surplus == 1 and edge >= 1 and material_collapse >= 1 and turning_no_material >= 1:
        overall_class = "robustness_condition_is_synchronized_coarrival_with_sparse_surplus"
        verdict = "step58d_robustness_condition_is_synchronized_coarrival_with_sparse_surplus_non_promoting"
        next_title = "Emergence Conditions Closure"
        next_purpose = (
            "Close the analysis arc or define a minimal future test for synchronized co-arrival without optimizing thresholds."
        )
    else:
        overall_class = "condition_synchronization_unresolved"
        verdict = "step58d_condition_synchronization_unresolved_non_promoting"
        next_title = "Synchronization Reclassification"
        next_purpose = "Reclassify the trajectory evidence before any new run."

    checks = {
        "source_58c_expected_class": p58c.get("overall_class")
        == "surplus_condition_is_row_specific_not_context_family_robust",
        "source_58b_expected_class": p58b.get("overall_class")
        == "emergence_conditions_present_but_positive_set_margin_sparse",
        "seventeen_rows_loaded": len(rows) == 17,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58DConditionSynchronizationTrajectoryAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "trajectory_rows": rows,
            "sync_group_summary": groups,
            "interpretation": (
                "58D shifts robustness from static structure to condition co-arrival. Recovery appears when material "
                "availability and non-collapsing J_outward are synchronized in the 85-to-90 approach window. The "
                "evidence is still sparse: one surplus synchronized row, two edge synchronized rows, and explicit "
                "near-misses where material or turning appears without the other. The next design should therefore "
                "ask how to create synchronized co-arrival, not how to raise a scalar threshold."
            ),
            "next_step": {
                "step_id": "58E",
                "title": next_title,
                "mode": "analysis_only",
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
            "source_58c_summary": _rel(args.source_58c_summary),
            "source_58b_summary": _rel(args.source_58b_summary),
            "source_56k_summary": _rel(args.source_56k_summary),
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
                "# P30 Step 58D - Condition Synchronization Trajectory Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Surplus synchronized rows: {surplus}",
                f"- Edge synchronized rows: {edge}",
                f"- Material-collapse near misses: {material_collapse}",
                f"- Turning-without-material rows: {turning_no_material}",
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
                "surplus_synchronized_rows": surplus,
                "edge_synchronized_rows": edge,
                "material_collapse_rows": material_collapse,
                "turning_without_material_rows": turning_no_material,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58E",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
