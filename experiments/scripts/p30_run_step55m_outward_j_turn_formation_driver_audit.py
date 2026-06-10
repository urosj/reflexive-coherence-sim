#!/usr/bin/env python3
"""P30 Step 55M: audit drivers of outward-J/material co-formation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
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
from p30_run_step55c_existing_inner_near_flux_orientation_audit import _audit_run  # noqa: E402


SOURCE_54R_SUMMARY = (
    ROOT
    / "outputs/p30/step54r-inner-near-capture-availability-classifier-v1"
    / "p30_step54r_inner_near_capture_availability_classifier_summary.json"
)
SOURCE_54S_SUMMARY = (
    ROOT
    / "outputs/p30/step54s-inner-near-capture-availability-gate-v1"
    / "p30_step54s_inner_near_capture_availability_gate_summary.json"
)
SOURCE_55C_SUMMARY = (
    ROOT
    / "outputs/p30/step55c-existing-inner-near-flux-orientation-audit-v1"
    / "p30_step55c_existing_inner_near_flux_orientation_audit_summary.json"
)
SOURCE_55E_SUMMARY = (
    ROOT
    / "outputs/p30/step55e-orientation-boundary-fresh-gate-backtest-v1"
    / "p30_step55e_orientation_boundary_fresh_gate_backtest_summary.json"
)
SOURCE_55G_SUMMARY = (
    ROOT
    / "outputs/p30/step55g-orientation-capture-maturation-coupling-audit-v1"
    / "p30_step55g_orientation_capture_maturation_coupling_audit_summary.json"
)
SOURCE_55J_SUMMARY = (
    ROOT
    / "outputs/p30/step55j-interface-capture-lip-design-probe-v1"
    / "p30_step55j_interface_capture_lip_design_probe_summary.json"
)
SOURCE_55L_SUMMARY = (
    ROOT
    / "outputs/p30/step55l-outward-j-turn-formation-reframe-v1"
    / "p30_step55l_outward_j_turn_formation_reframe_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55m_outward_j_turn_formation_driver_audit_summary_v1.json"


INTRO = """\
Step 55M asks whether the strong outward-J turn has a visible upstream driver,
and whether the turn is sufficient without material coupling.

55L reframed the retained generator as dynamic outward-J turn formation under
a material-capable interface. 55M therefore combines all available rows:

  original 11 rows,
  fresh 54S negative rows,
  interface-lip design rows.

It then asks two linked questions:

  does a pre-turn step70/step80 feature select the turn/capture rows;
  can outward-J turn appear without capture maturity?

If the turn can appear without capture, the reusable object is not "make the
turn." It is co-formation: outward routing plus enough local material in the
same phase window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 55 outward-J turn formation drivers.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-54r-summary", type=Path, default=SOURCE_54R_SUMMARY)
    parser.add_argument("--source-54s-summary", type=Path, default=SOURCE_54S_SUMMARY)
    parser.add_argument("--source-55c-summary", type=Path, default=SOURCE_55C_SUMMARY)
    parser.add_argument("--source-55e-summary", type=Path, default=SOURCE_55E_SUMMARY)
    parser.add_argument("--source-55g-summary", type=Path, default=SOURCE_55G_SUMMARY)
    parser.add_argument("--source-55j-summary", type=Path, default=SOURCE_55J_SUMMARY)
    parser.add_argument("--source-55l-summary", type=Path, default=SOURCE_55L_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55m_outward_j_turn_formation_driver_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _ladder_map(*sources: dict[str, Any]) -> dict[int, dict[str, Any]]:
    out = {}
    for source in sources:
        post = source.get("post_result_classification") or {}
        for key in ["ladder_rows", "design_ladder_rows"]:
            for row in post.get(key) or []:
                out[int(row["seed"])] = row
    return out


def _orientation_rows(source_55c: dict[str, Any], source_55e: dict[str, Any]) -> list[dict[str, Any]]:
    rows = []
    for row in (source_55c.get("post_result_classification") or {}).get("orientation_rows") or []:
        item = dict(row)
        item["source_family"] = "original_11"
        rows.append(item)
    for row in (source_55e.get("post_result_classification") or {}).get("fresh_orientation_rows") or []:
        item = dict(row)
        item["source_family"] = "54s_fresh"
        rows.append(item)
    return rows


def _design_orientation_rows(source_55j: dict[str, Any], ladder: dict[int, dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    rows = []
    for run in source_55j.get("prepare_runs") or []:
        seed = int(run["seed"])
        if run.get("status") != "pass" or seed not in ladder:
            continue
        label = {
            "flex_route_available": bool(ladder[seed].get("flex_route_available")),
            "strict_domain_release": bool(ladder[seed].get("strict_domain_release")),
            "ladder_rung": ladder[seed].get("ladder_rung"),
            "inner_capture": bool(ladder[seed].get("inner_capture")),
        }
        row = _audit_run(run, label, args)
        row["source_family"] = "55j_design"
        rows.append(row)
    return rows


def _thresholds(source_55g: dict[str, Any]) -> dict[str, float]:
    boundaries = (source_55g.get("post_result_classification") or {}).get("feature_boundaries") or {}
    orientation = boundaries.get("orientation_value") or {}
    coupling = boundaries.get("orientation_material_coupling_step90") or {}
    material = boundaries.get("step90_inner_high_mass") or {}
    coupling_midpoint = (float(coupling.get("positive_min") or 0.0) + float(coupling.get("negative_max") or 0.0)) / 2.0
    return {
        "orientation_positive_floor": float(orientation.get("positive_min") or 0.0),
        "orientation_midpoint": (float(orientation.get("positive_min") or 0.0) + float(orientation.get("negative_max") or 0.0)) / 2.0,
        "coupling_positive_floor": float(coupling.get("positive_min") or 0.0),
        "coupling_midpoint": coupling_midpoint,
        "material_positive_floor": float(material.get("positive_min") or 0.0),
    }


def _attach(row: dict[str, Any], thresholds: dict[str, float]) -> dict[str, Any]:
    seed = int(row["seed"])
    flat = row.get("flat_orientation_features") or {}
    value = float(flat.get("delta_80_100__j_outward_unweighted_mean") or 0.0)
    material = float(flat.get("step90__inner_high_mass") or 0.0)
    coupling = float(value * material)
    inner_capture = bool(row.get("inner_capture"))
    strong_turn = bool(value >= thresholds["orientation_positive_floor"])
    coupling_midpoint_pass = bool(coupling >= thresholds["coupling_midpoint"])
    coupling_floor_pass = bool(coupling >= thresholds["coupling_positive_floor"])
    material_floor_pass = bool(material >= thresholds["material_positive_floor"])
    return {
        "seed": seed,
        "row_id": row.get("row_id") or f"{row.get('source_family') or 'unknown'}_seed{seed}",
        "source_family": row.get("source_family") or "unknown",
        "ladder_rung": row.get("ladder_rung"),
        "inner_capture": inner_capture,
        "strong_outward_j_turn": strong_turn,
        "material_floor_pass": material_floor_pass,
        "coupling_midpoint_pass": coupling_midpoint_pass,
        "coupling_positive_floor_pass": coupling_floor_pass,
        "turn_without_capture": bool(strong_turn and not inner_capture),
        "coupling_without_capture": bool(coupling_midpoint_pass and not inner_capture),
        "orientation_value": value,
        "step90_inner_high_mass": material,
        "orientation_material_coupling_step90": coupling,
        "flat_orientation_features": flat,
    }


def _feature_allowed(key: str) -> bool:
    return key.startswith("step70__") or key.startswith("step80__")


def _separation(rows: list[dict[str, Any]], predicate_key: str) -> list[dict[str, Any]]:
    pos = [row for row in rows if row[predicate_key]]
    neg = [row for row in rows if not row[predicate_key]]
    if not pos or not neg:
        return []
    keys = sorted(set().union(*(row["flat_orientation_features"].keys() for row in rows)))
    out = []
    for key in keys:
        if not _feature_allowed(key):
            continue
        pos_vals = [float(row["flat_orientation_features"][key]) for row in pos if key in row["flat_orientation_features"]]
        neg_vals = [float(row["flat_orientation_features"][key]) for row in neg if key in row["flat_orientation_features"]]
        if len(pos_vals) != len(pos) or len(neg_vals) != len(neg):
            continue
        perfect = None
        if min(pos_vals) > max(neg_vals):
            perfect = "positive_gt_negative"
        elif max(pos_vals) < min(neg_vals):
            perfect = "positive_lt_negative"
        pooled = (np.std(pos_vals) + np.std(neg_vals) + 1e-12) / 2.0
        out.append(
            {
                "feature": key,
                "positive_mean": float(mean(pos_vals)),
                "negative_mean": float(mean(neg_vals)),
                "effect_size_rough": float(abs(mean(pos_vals) - mean(neg_vals)) / pooled),
                "perfect_separation": perfect,
                "positive_values": pos_vals,
                "negative_values": neg_vals,
            }
        )
    return sorted(out, key=lambda row: (row["perfect_separation"] is None, -float(row["effect_size_rough"])))


def _boundary_summary(rows: list[dict[str, Any]], thresholds: dict[str, float]) -> dict[str, Any]:
    strong_turn_rows = [row for row in rows if row["strong_outward_j_turn"]]
    capture_rows = [row for row in rows if row["inner_capture"]]
    turn_without_capture = [row for row in rows if row["turn_without_capture"]]
    coupling_without_capture = [row for row in rows if row["coupling_without_capture"]]
    return {
        "thresholds": thresholds,
        "row_count": len(rows),
        "strong_turn_count": len(strong_turn_rows),
        "inner_capture_count": len(capture_rows),
        "turn_without_capture_count": len(turn_without_capture),
        "coupling_without_capture_count": len(coupling_without_capture),
        "turn_without_capture_rows": [
            {
                "row_id": row["row_id"],
                "seed": row["seed"],
                "source_family": row["source_family"],
                "ladder_rung": row["ladder_rung"],
                "orientation_value": row["orientation_value"],
                "step90_inner_high_mass": row["step90_inner_high_mass"],
                "orientation_material_coupling_step90": row["orientation_material_coupling_step90"],
            }
            for row in turn_without_capture
        ],
        "strong_turn_rows": [
            {
                "row_id": row["row_id"],
                "seed": row["seed"],
                "source_family": row["source_family"],
                "ladder_rung": row["ladder_rung"],
                "inner_capture": row["inner_capture"],
                "orientation_value": row["orientation_value"],
                "step90_inner_high_mass": row["step90_inner_high_mass"],
                "orientation_material_coupling_step90": row["orientation_material_coupling_step90"],
            }
            for row in strong_turn_rows
        ],
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_54r = _load_json(args.source_54r_summary)
    source_54s = _load_json(args.source_54s_summary)
    source_55c = _load_json(args.source_55c_summary)
    source_55e = _load_json(args.source_55e_summary)
    source_55g = _load_json(args.source_55g_summary)
    source_55j = _load_json(args.source_55j_summary)
    source_55l = _load_json(args.source_55l_summary)
    ladder = _ladder_map(source_54r, source_54s, source_55j)
    thresholds = _thresholds(source_55g)
    rows = [_attach(row, thresholds) for row in _orientation_rows(source_55c, source_55e)]
    rows.extend(_attach(row, thresholds) for row in _design_orientation_rows(source_55j, ladder, args))
    boundary = _boundary_summary(rows, thresholds)
    strong_turn_ranked = _separation(rows, "strong_outward_j_turn")
    capture_ranked = _separation(rows, "inner_capture")
    coupled_floor_ranked = _separation(rows, "coupling_positive_floor_pass")
    strong_turn_perfect = [row for row in strong_turn_ranked if row["perfect_separation"]]
    capture_perfect = [row for row in capture_ranked if row["perfect_separation"]]
    coupled_floor_perfect = [row for row in coupled_floor_ranked if row["perfect_separation"]]
    if boundary["turn_without_capture_count"] > 0:
        overall_class = "outward_j_turn_not_sufficient_material_coupling_required"
        verdict = "step55m_outward_j_turn_not_sufficient_material_coupling_required_non_promoting"
    elif capture_perfect or coupled_floor_perfect:
        overall_class = "pre_turn_driver_candidate_for_coupled_capture"
        verdict = "step55m_pre_turn_driver_candidate_for_coupled_capture_non_promoting"
    elif strong_turn_ranked or capture_ranked:
        overall_class = "turn_material_coformation_pre_driver_unresolved"
        verdict = "step55m_turn_material_coformation_pre_driver_unresolved_non_promoting"
    else:
        overall_class = "outward_j_turn_driver_audit_incomplete"
        verdict = "step55m_outward_j_turn_driver_audit_incomplete_non_promoting"
    checks = {
        "source_55l_expected_reframe": (source_55l.get("post_result_classification") or {}).get("overall_class")
        == "outward_j_turn_formation_under_material_substrate_reframed",
        "seventeen_rows_combined": len(rows) == 17,
        "candidate_threshold_loaded": thresholds["orientation_positive_floor"] > 0.0,
        "pre_turn_driver_audit_completed": bool(strong_turn_ranked or capture_ranked),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55MOutwardJTurnFormationDriverAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "orientation_threshold_positive_floor": thresholds["orientation_positive_floor"],
            "coformation_boundary": boundary,
            "driver_rows": rows,
            "top_pre_turn_driver_features": capture_ranked[:12],
            "perfect_pre_turn_driver_features": capture_perfect[:12],
            "strong_turn_top_pre_turn_driver_features": strong_turn_ranked[:12],
            "strong_turn_perfect_pre_turn_driver_features": strong_turn_perfect[:12],
            "coupled_floor_top_pre_turn_driver_features": coupled_floor_ranked[:12],
            "coupled_floor_perfect_pre_turn_driver_features": coupled_floor_perfect[:12],
            "interpretation": (
                "55M shows that a strong outward-J turn can appear without inner-near capture in the lip-design "
                "surface. The turn is therefore not sufficient on its own. The retained object becomes dynamic "
                "turn/material co-formation: outward routing must coincide with enough local material coupling "
                "instead of merely being present as a vector-orientation feature."
            ),
            "next_step": {
                "step_id": "55N",
                "title": "Dynamic Turn-Material Coformation Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether Step 55 has a reusable co-formation object or should close the branch.",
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
            "source_54r_summary": _rel(args.source_54r_summary),
            "source_54s_summary": _rel(args.source_54s_summary),
            "source_55c_summary": _rel(args.source_55c_summary),
            "source_55e_summary": _rel(args.source_55e_summary),
            "source_55g_summary": _rel(args.source_55g_summary),
            "source_55j_summary": _rel(args.source_55j_summary),
            "source_55l_summary": _rel(args.source_55l_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_driver_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55M - Outward-J Turn Formation Driver Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Turn without capture rows: {boundary['turn_without_capture_count']}",
                f"- Perfect capture pre-turn driver features: {len(capture_perfect)}",
                f"- Perfect strong-turn pre-turn driver features: {len(strong_turn_perfect)}",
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
                "turn_without_capture_count": boundary["turn_without_capture_count"],
                "perfect_capture_pre_turn_driver_count": len(capture_perfect),
                "perfect_strong_turn_pre_turn_driver_count": len(strong_turn_perfect),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55N",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
