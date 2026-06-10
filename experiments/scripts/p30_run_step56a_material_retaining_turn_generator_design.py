#!/usr/bin/env python3
"""P30 Step 56A: select a bounded material-retaining turn design."""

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
from p30_run_step49ze_scalar_pair_feedback_probe import _write_text  # noqa: E402


SOURCE_55R_SUMMARY = (
    ROOT
    / "outputs/p30/step55r-material-retaining-turn-constraints-v1"
    / "p30_step55r_material_retaining_turn_constraints_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step56a-material-retaining-turn-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step56a_material_retaining_turn_generator_design_summary_v1.json"


INTRO = """\
Step 56A begins a new arc from the retained function, not from a proxy score.

55R retained material-retaining late relative outward-J turn formation. The
first bounded design should therefore test the smallest unresolved mechanism
from the 55P failure:

  did the lip fail because a lip cannot make synchrony,
  or because the lip was funded by the shoulder/material-feeding reservoir?

56A selects a donor-surface test. Keep the same lip geometry that produced
turn, but preserve the shoulder exactly and fund the lip from core mass
instead. This is a single mechanistic contrast, not a parameter sweep.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 56A material-retaining turn generator design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-55r-summary", type=Path, default=SOURCE_55R_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step56a_material_retaining_turn_generator_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_55r = _load_json(args.source_55r_summary)
    constraints = (source_55r.get("post_result_classification") or {}).get("constraints") or {}
    candidates = [
        {
            "candidate_id": "inner_lip_shoulder_transfer",
            "status": "demoted",
            "reason": "55P showed turn gain with material-floor depletion and N-rung regression.",
        },
        {
            "candidate_id": "support_mass_increase",
            "status": "rejected",
            "reason": "Would test added support, not material-retaining native geometry.",
        },
        {
            "candidate_id": "domain_cadence_reduction",
            "status": "rejected",
            "reason": "Changing domain cadence changes RC-like bifurcation handling rather than the retained source function.",
        },
        {
            "candidate_id": "core_funded_inner_lip_shoulder_preserved",
            "status": "selected",
            "reason": (
                "Reuses the lip that produced turn while preserving the shoulder reservoir. This directly tests "
                "whether the missing object is donor-surface compatibility rather than lip geometry."
            ),
        },
    ]
    selected = [row for row in candidates if row["status"] == "selected"][0]
    design_contract = {
        "design_id": selected["candidate_id"],
        "source_geometry": "same_inner_lip_as_55j_55p",
        "donor_surface": "core_mask_not_shoulder_mask",
        "preserve_shoulder_values": True,
        "total_mass_policy": "baseline_total_applied_mass_preserved",
        "transfer_fraction_reference": "same_fraction_as_55p_for_single-mechanism_contrast",
        "acceptance_function": {
            "must_preserve_material_floor": constraints.get("material_floor_retention"),
            "must_form_late_relative_turn": constraints.get("late_relative_turn_formation"),
            "must_reach_coupled_window_floor": constraints.get("coupled_window_floor"),
            "must_not_regress_ladder": constraints.get("ladder_non_regression"),
        },
        "claim_boundary": "bounded_source_geometry_design_probe_not_naturalization",
    }
    overall_class = "core_funded_lip_material_retention_design_selected"
    verdict = "step56a_core_funded_lip_material_retention_design_selected_non_promoting"
    checks = {
        "source_55r_expected_function": (source_55r.get("post_result_classification") or {}).get("retained_function")
        == "material_retaining_late_relative_outward_j_turn_formation",
        "selected_one_design": selected["candidate_id"] == "core_funded_inner_lip_shoulder_preserved",
        "constraints_loaded": bool(constraints),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step56AMaterialRetainingTurnGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "candidate_mechanisms": candidates,
            "selected_design_contract": design_contract,
            "interpretation": (
                "56A keeps the arc bounded by testing the donor surface, not scanning lip size or seed space. "
                "If core-funded lip preserves material and forms turn, shoulder depletion was the 55P failure. "
                "If it still fails, the lip geometry itself is demoted as a material-retaining turn generator."
            ),
            "next_step": {
                "step_id": "56B",
                "title": "Core-Funded Lip Synchrony Conversion Probe",
                "mode": "cuda_bounded_probe",
                "purpose": "Run the selected one-row donor-surface contrast on the material-only control seed.",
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
            "source_55r_summary": _rel(args.source_55r_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 56A - Material-Retaining Turn Generator Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Selected design: `{selected['candidate_id']}`",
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
                "selected_design": selected["candidate_id"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "56B",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
