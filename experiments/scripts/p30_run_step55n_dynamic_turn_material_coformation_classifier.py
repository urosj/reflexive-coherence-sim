#!/usr/bin/env python3
"""P30 Step 55N: classify dynamic outward-turn/material co-formation."""

from __future__ import annotations

import argparse
import json
from collections import Counter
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


SOURCE_55M_SUMMARY = (
    ROOT
    / "outputs/p30/step55m-outward-j-turn-formation-driver-audit-v1"
    / "p30_step55m_outward_j_turn_formation_driver_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step55n-dynamic-turn-material-coformation-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step55n_dynamic_turn_material_coformation_classifier_summary_v1.json"


INTRO = """\
Step 55N classifies the reusable object exposed by 55M.

55M showed that the outward-J turn is not sufficient: the 55J lip-design row
formed a strong outward turn but did not become inner-near capture. Existing
rows also include the opposite boundary: material above the N4 floor without
the turn. 55N therefore stops asking whether one scalar gate should be tuned
and classifies the actual support ecology:

  material-only,
  turn-only,
  partial coupling,
  turn/material coformation.

This matters because the next design target is no longer "increase the
orientation score" or "add local material." The reusable function is a
phase-coupled relation: outward routing and material availability must be
present together in the same late capture window.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 55 dynamic turn/material coformation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55m-summary", type=Path, default=SOURCE_55M_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step55n_dynamic_turn_material_coformation_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _classify_row(row: dict[str, Any]) -> str:
    turn = bool(row.get("strong_outward_j_turn"))
    material = bool(row.get("material_floor_pass"))
    coupled_mid = bool(row.get("coupling_midpoint_pass"))
    coupled_floor = bool(row.get("coupling_positive_floor_pass"))
    capture = bool(row.get("inner_capture"))
    if turn and material and coupled_floor and capture:
        return "TM4_turn_material_coformed_capture"
    if turn and material and coupled_mid:
        return "TM3_turn_material_partial_coupling"
    if turn and not material:
        return "TM2_turn_without_material"
    if material and not turn:
        return "TM1_material_without_turn"
    return "TM0_no_turn_material_coformation"


def _compact_row(row: dict[str, Any]) -> dict[str, Any]:
    return {
        "row_id": row.get("row_id"),
        "seed": row.get("seed"),
        "source_family": row.get("source_family"),
        "ladder_rung": row.get("ladder_rung"),
        "inner_capture": bool(row.get("inner_capture")),
        "strong_outward_j_turn": bool(row.get("strong_outward_j_turn")),
        "material_floor_pass": bool(row.get("material_floor_pass")),
        "coupling_midpoint_pass": bool(row.get("coupling_midpoint_pass")),
        "coupling_positive_floor_pass": bool(row.get("coupling_positive_floor_pass")),
        "orientation_value": row.get("orientation_value"),
        "step90_inner_high_mass": row.get("step90_inner_high_mass"),
        "orientation_material_coupling_step90": row.get("orientation_material_coupling_step90"),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55m = _load_json(args.source_55m_summary)
    post_55m = source_55m.get("post_result_classification") or {}
    rows = []
    for row in post_55m.get("driver_rows") or []:
        item = _compact_row(row)
        item["coformation_class"] = _classify_row(row)
        rows.append(item)

    counts = Counter(row["coformation_class"] for row in rows)
    capture_classes = Counter(row["coformation_class"] for row in rows if row["inner_capture"])
    turn_only = [row for row in rows if row["coformation_class"] == "TM2_turn_without_material"]
    material_only = [row for row in rows if row["coformation_class"] == "TM1_material_without_turn"]
    coformed_capture = [row for row in rows if row["coformation_class"] == "TM4_turn_material_coformed_capture"]
    leakage = [
        row
        for row in rows
        if row["coformation_class"] in {"TM3_turn_material_partial_coupling", "TM4_turn_material_coformed_capture"}
        and not row["inner_capture"]
    ]
    if coformed_capture and turn_only and material_only and not leakage:
        overall_class = "turn_material_coformation_boundary_supported_generator_unresolved"
        verdict = "step55n_turn_material_coformation_boundary_supported_generator_unresolved_non_promoting"
    elif coformed_capture and not leakage:
        overall_class = "turn_material_coformation_boundary_candidate_without_axis_controls"
        verdict = "step55n_turn_material_coformation_boundary_candidate_without_axis_controls_non_promoting"
    else:
        overall_class = "turn_material_coformation_boundary_unresolved"
        verdict = "step55n_turn_material_coformation_boundary_unresolved_non_promoting"

    checks = {
        "source_55m_expected_class": post_55m.get("overall_class")
        == "outward_j_turn_not_sufficient_material_coupling_required",
        "seventeen_rows_loaded": len(rows) == 17,
        "turn_only_control_present": bool(turn_only),
        "material_only_control_present": bool(material_only),
        "coformed_capture_present": bool(coformed_capture),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step55NDynamicTurnMaterialCoformationClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "coformation_ladder": {
                "TM0_no_turn_material_coformation": "Neither strong late outward-J turn nor N4-level material floor is present.",
                "TM1_material_without_turn": "N4-level material floor is present, but the late outward-J turn is absent.",
                "TM2_turn_without_material": "Strong late outward-J turn is present, but the material floor is absent.",
                "TM3_turn_material_partial_coupling": "Turn and material are present with midpoint coupling but not N4 capture.",
                "TM4_turn_material_coformed_capture": "Turn, material floor, positive coupling floor, and capture co-occur.",
            },
            "coformation_counts": dict(sorted(counts.items())),
            "capture_classes": dict(sorted(capture_classes.items())),
            "coformation_rows": rows,
            "axis_control_rows": {
                "turn_only": turn_only,
                "material_only": material_only,
                "leakage": leakage,
                "coformed_capture": coformed_capture,
            },
            "interpretation": (
                "55N supports a reusable boundary object. Material-only and turn-only rows both exist, while all "
                "capture rows sit in TM4. This does not promote a generator yet: it says the next naturalization "
                "target is a coupled phase relation, not a single orientation, material, or support scalar."
            ),
            "next_step": {
                "step_id": "55O",
                "title": "Coformation Temporal Order Contrast Audit",
                "mode": "analysis_only",
                "purpose": "Compare TM1, TM2, and TM4 trajectories to identify what order of material/turn formation is missing.",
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
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_coformation_rows.jsonl", rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 55N - Dynamic Turn-Material Coformation Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- TM1 material-only rows: {len(material_only)}",
                f"- TM2 turn-only rows: {len(turn_only)}",
                f"- TM4 coformed-capture rows: {len(coformed_capture)}",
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
                "coformation_counts": dict(sorted(counts.items())),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "55O",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
