#!/usr/bin/env python3
"""P30 Step 49ZW: define natural geometry/regime design without probe support."""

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

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    SIM_V22,
    SIM_V23,
    _load_json,
    _rel,
    _sha256,
    _write_json,
    _write_text,
)


SOURCE_49ZV_SUMMARY = (
    ROOT
    / "outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1/"
    / "p30_step49zv_probe_ladder_closure_evidence_sufficiency_summary.json"
)
SOURCE_49ZV_LADDER = (
    ROOT
    / "outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1/"
    / "p30_step49zv_probe_ladder_closure_evidence_sufficiency_classification_ladder.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zw-natural-geometry-regime-design-without-probe-support-v1"
SUMMARY_CONFIG = (
    ROOT
    / "experiments/configs/"
    / "p30_step49zw_natural_geometry_regime_design_without_probe_support_summary_v1.json"
)


INTRO = """\
Step 49ZW follows the 49ZV closure by changing the kind of question.

49ZV says the local C/polarity probe ladder is complete enough for its current
P30 class. More amplitude/support pivots would calibrate the probe edge, not
add much understanding.

The next understanding-bearing question is therefore not:

  Can another probe setting still work?

It is:

  Can the PDE regime naturally create the geometric preconditions that the
  probe exposed, without explicit local C/polarity probe support?

49ZW is a design-only step. It defines the next branch and its admissibility
rules before any CUDA is run. The branch may use authored initial geometry,
ordinary PDE evolution, checkpoint export/readback, and classification. It may
not use the local_c_polarity_probe_v1 surface or any post-split explicit C
delta as evidence for natural geometry.
"""


CLASSES = [
    {
        "class_id": "step49zw_natural_geometry_regime_design_without_probe_support",
        "definition": "Defines a no-explicit-probe branch after 49ZV probe ladder closure.",
        "introduced_by": "P30 Step 49ZW",
        "promotion_allowed": False,
    },
    {
        "class_id": "natural_geometry_regime_design_branch_defined",
        "definition": "The next branch targets naturally produced susceptibility geometry rather than further probe calibration.",
        "introduced_by": "P30 Step 49ZW",
        "promotion_allowed": False,
    },
    {
        "class_id": "probe_support_disallowed_for_naturalization_evidence",
        "definition": "local_c_polarity_probe_v1 and post-split explicit C deltas are disallowed as evidence for this branch.",
        "introduced_by": "P30 Step 49ZW",
        "promotion_allowed": False,
    },
    {
        "class_id": "source_susceptibility_recast_as_design_target",
        "definition": "The 49ZV susceptibility class becomes a precondition to cultivate with geometry/regime design, not an intervention to inject.",
        "introduced_by": "P30 Step 49ZW",
        "promotion_allowed": False,
    },
    {
        "class_id": "higher_rung_requires_no_probe_precondition_and_expression",
        "definition": "A higher rung requires both no-probe generation of the precondition and no-probe post-split expression.",
        "introduced_by": "P30 Step 49ZW",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 49ZW natural geometry/regime design without explicit probe support.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zv-summary", type=Path, default=SOURCE_49ZV_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZV_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument(
        "--artifact-stem",
        default="p30_step49zw_natural_geometry_regime_design_without_probe_support",
    )
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _design_contract() -> dict[str, Any]:
    return {
        "branch_id": "natural_geometry_regime_design_without_explicit_probe_support",
        "branch_decision": "start_natural_geometry_regime_design_branch",
        "allowed_surfaces": [
            "authored_initial_geometry_or_load",
            "ordinary_pde_evolution",
            "native_C_checkpoint_export_readback",
            "operator_flux_geometry_diagnostics",
            "post_run_classification",
        ],
        "disallowed_as_naturalization_evidence": [
            "local_c_polarity_probe_v1",
            "post_split_explicit_C_delta",
            "probe_only_support_lobes",
            "scalar_pair_feedback_target_action_as_proof_of_natural_geometry",
            "any intervention whose telemetry authority is probe_only",
        ],
        "first_design_axes": [
            {
                "axis": "pre_split_geometry",
                "question": "Can authored initial geometry cultivate a checkpoint scalar-pair susceptibility without post-split probe support?",
                "parameters_to_vary": [
                    "two_pole_spacing",
                    "neck_width",
                    "carrier_body_radius",
                    "pole_balance",
                    "saddle_depth_or_neck_contrast",
                ],
            },
            {
                "axis": "regime",
                "question": "Which PDE operating regime lets the susceptibility survive as a self-organized geometry rather than injected support?",
                "parameters_to_vary": [
                    "background_coherence",
                    "foreground_delta",
                    "adaptive_envelope_speed",
                    "support_mass",
                    "resolution",
                ],
            },
            {
                "axis": "timing",
                "question": "At what maturity window does a no-probe geometry become eligible for post-split expression?",
                "parameters_to_vary": [
                    "checkpoint_step",
                    "split_prepare_step",
                    "low_delta_maturity_window",
                    "carrier_body_peak_phase",
                ],
            },
            {
                "axis": "controls",
                "question": "Do local nulls and premature controls fail in the same no-probe regime?",
                "parameters_to_vary": [
                    "east_shifted_same_shape_null",
                    "active_null_body",
                    "premature_prepare_control",
                    "same_mass_scrambled_geometry",
                ],
            },
        ],
        "classification_ladder": [
            {
                "rung": "N0",
                "name": "no_probe_precondition_absent",
                "definition": "No checkpoint-local scalar-pair susceptibility emerges without probe support.",
            },
            {
                "rung": "N1",
                "name": "no_probe_precondition_present",
                "definition": "A checkpoint-local scalar-pair susceptibility emerges before any split/probe feedback.",
            },
            {
                "rung": "N2",
                "name": "no_probe_post_split_difference",
                "definition": "Post-split geometry changes without explicit local C/polarity probe support.",
            },
            {
                "rung": "N3",
                "name": "no_probe_pair_like_expression",
                "definition": "The post-split no-probe difference classifies as local-pair-like rather than scar/no-pair.",
            },
            {
                "rung": "N4",
                "name": "no_probe_null_competitive_specificity",
                "definition": "The no-probe expression beats local, active, and premature controls.",
            },
            {
                "rung": "N5",
                "name": "no_probe_seed_or_regime_reproducibility",
                "definition": "The class repeats across seeds or nearby geometry/regime variants.",
            },
            {
                "rung": "N6",
                "name": "natural_recurrent_polarity_candidate",
                "definition": "The regime creates repeated independent susceptibility/expression events without explicit probe support.",
            },
        ],
        "first_cuda_step_candidate": {
            "step_id": "49ZX",
            "name": "No-Probe Natural Susceptibility Geometry Pilot",
            "purpose": "Run a small no-probe panel that cultivates pre-split two-pole/neck carrier geometry and classifies what actually emerges.",
            "must_not_use": [
                "local_c_polarity_probe_v1",
                "post_split_explicit_C_delta",
                "probe_only authority",
            ],
            "success_floor": [
                "checkpoint scalar-pair susceptibility appears without probe",
                "post-split geometry has a non-scar difference class",
                "controls remain no-pair/scar",
            ],
            "claim_ceiling": "P30 diagnostic only until no-probe specificity and reproducibility are shown.",
        },
    }


def _build_ladder(source_ladder_path: Path) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    out = dict(payload) if isinstance(payload, dict) else {}
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZWNaturalGeometryRegimeDesignLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zw_natural_geometry_branch_defined"
    out["classes"] = classes
    out["step49zw_branch_decision"] = "start_natural_geometry_regime_design_branch"
    out["policy_ladder_position"] = [
        "49zv_probe_ladder_closed",
        "49zw_natural_geometry_regime_design",
        "future_no_probe_natural_susceptibility_pilot",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    contract = summary["design_contract"]
    lines = [
        "# P30 Step 49ZW - Natural Geometry/Regime Design Without Probe Support",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Branch Decision",
        "",
        contract["branch_decision"],
        "",
        "## Why This Is The Next Step",
        "",
        summary["interpretation"],
        "",
        "## Disallowed As Naturalization Evidence",
        "",
    ]
    for item in contract["disallowed_as_naturalization_evidence"]:
        lines.append(f"- `{item}`")
    lines.extend(["", "## Classification Ladder", ""])
    for rung in contract["classification_ladder"]:
        lines.append(f"- `{rung['rung']}` `{rung['name']}`: {rung['definition']}")
    lines.extend(
        [
            "",
            "## First CUDA Candidate",
            "",
            f"`{contract['first_cuda_step_candidate']['step_id']}` - {contract['first_cuda_step_candidate']['name']}",
            "",
            contract["first_cuda_step_candidate"]["purpose"],
            "",
            "## Boundary",
            "",
            "49ZW is design-only and promotes no native RC claim.",
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if args.allow_overwrite and out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_49zv = _load_json(args.source_49zv_summary)
    closure = source_49zv.get("closure_classification") or {}
    contract = _design_contract()
    checks = {
        "source_49zv_loaded": bool(source_49zv.get("verdict")),
        "source_49zv_closed_probe_ladder": closure.get("closure_decision")
        == "close_49zp_to_49zu_numeric_probe_pivot_ladder",
        "source_49zv_further_pivots_calibration_only": closure.get("further_numeric_pivot_value")
        == "calibration_only_not_required_for_current_class",
        "local_c_probe_disallowed": "local_c_polarity_probe_v1"
        in contract["disallowed_as_naturalization_evidence"],
        "post_split_explicit_c_delta_disallowed": "post_split_explicit_C_delta"
        in contract["disallowed_as_naturalization_evidence"],
        "first_cuda_candidate_no_probe": "local_c_polarity_probe_v1"
        in contract["first_cuda_step_candidate"]["must_not_use"],
        "v22_exists": SIM_V22.exists(),
        "v23_exists": SIM_V23.exists(),
    }
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    verdict = "step49zw_natural_geometry_regime_design_branch_defined_non_promoting"
    interpretation = (
        "49ZW accepts the 49ZV closure and moves away from more detection/probe "
        "calibration. The next understanding-bearing branch is to cultivate, by "
        "geometry and PDE regime alone, the precondition that the probe exposed: "
        "a checkpoint-local source susceptibility capable of post-split pair-like "
        "expression. This branch must distinguish authored pre-split geometry from "
        "post-split probe support. Authored geometry is allowed; explicit local "
        "C/polarity probe support is not evidence for naturalization."
    )
    summary = {
        "schema_name": "P30Step49ZWNaturalGeometryRegimeDesignWithoutProbeSupportSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZW",
        "phase_status": (
            "completed_natural_geometry_regime_design_without_probe_support"
            if check_pass_count == len(checks)
            else "incomplete_natural_geometry_regime_design_without_probe_support"
        ),
        "promotion_status": "non_promoting_design_only",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {
            "source_49zv_summary": _rel(args.source_49zv_summary),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "design_contract": contract,
        "interpretation": interpretation,
        "claim_boundary": {
            "design_only": True,
            "cuda_run": False,
            "probe_support_disallowed_for_naturalization_evidence": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_no_probe_naturalization_claim_yet": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, _build_ladder(args.source_ladder))
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "branch_decision": contract["branch_decision"],
                "first_cuda_step_candidate": contract["first_cuda_step_candidate"]["step_id"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass_count == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
