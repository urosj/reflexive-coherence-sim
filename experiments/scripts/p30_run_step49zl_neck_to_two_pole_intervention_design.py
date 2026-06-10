#!/usr/bin/env python3
"""P30 Step 49ZL: design the neck-to-two-pole intervention object."""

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


SOURCE_49ZK_ROOT = ROOT / "outputs/p30/step49zk-post-gate-geometry-consequence-classifier-v1"
SOURCE_49ZK_SUMMARY = SOURCE_49ZK_ROOT / "p30_step49zk_post_gate_geometry_consequence_classifier_summary.json"
SOURCE_49ZJ_POLICY = (
    ROOT
    / "outputs/p30/step49zj-min-component-pixels-validation-v1/policies/"
    / "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zj_minpix512_v1.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zl-neck-to-two-pole-intervention-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zl_neck_to_two_pole_intervention_design_summary_v1.json"


INTRO = """\
Step 49ZL binds two layers that should be done together but kept analytically
separate.

They are not competitive. They are different levels:

  target the neck-to-two-pole transform explicitly

is the declared property/class:

  desired observed class:
    split-local neck transforms into two local pair centers / two-pole geometry

while:

  alter the coefficient map so feedback creates two local pair centers

is the mechanism/intervention candidate:

  implementation lever:
    change feedback footprint from carrier-axis reweighting
    to split-local two-center coupling

For 49ZL, the layers are bound together as:

  Step 49ZL - Neck-to-Two-Pole Geometry Intervention Design

  Goal:
    stop treating "more scalar-pair feedback" as the target.
    Declare the intended post-gate geometry:
      neck-to-two-pole transform / local pair-center generation.

  Mechanism:
    design a coefficient-map variant that still uses the 49ZJ source-specific
    detector gate, but redistributes coupling into two split-local centers
    rather than one carrier-scale axis scar.

  First validation gate:
    controls still fail closed.

  Second validation gate:
    source rows produce split-local two-center geometry.

  Not yet:
    recurrent polarity generation
    reproduction
    identity
    basin claim

49ZL records these as two layers:

  declared property:
    neck_to_two_pole_transform

  candidate mechanism:
    split_local_two_center_feedback_map

This step is a design and feasibility classifier. It runs no CUDA and changes
neither v22 nor v23.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define P30 Step 49ZL neck-to-two-pole intervention design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zk-summary", type=Path, default=SOURCE_49ZK_SUMMARY)
    parser.add_argument("--source-49zj-policy", type=Path, default=SOURCE_49ZJ_POLICY)
    parser.add_argument("--sim-v23", type=Path, default=SIM_V23)
    parser.add_argument("--sim-v22", type=Path, default=SIM_V22)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zl_neck_to_two_pole_intervention_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _contains(path: Path, needle: str) -> bool:
    return needle in path.read_text(encoding="utf-8")


def _policy_value(policy: dict[str, Any], key: str, default: Any = None) -> Any:
    return ((policy.get("policy_contract") or {}).get("scalar_pair_feedback_contract") or {}).get(key, default)


def _build_design_contract(source_49zk: dict[str, Any], source_policy: dict[str, Any], support: dict[str, Any]) -> dict[str, Any]:
    agg = source_49zk.get("aggregate") or {}
    return {
        "schema_name": "P30Step49ZLNeckToTwoPoleInterventionDesignContract",
        "schema_version": "1.0.0",
        "step_id": "49ZL",
        "declared_property_layer": {
            "property_id": "neck_to_two_pole_transform",
            "definition": (
                "After a source-specific split-feedback detector gate, the split-local neck "
                "should transform into two local pair centers / two-pole geometry."
            ),
            "success_observation": {
                "controls_fail_closed": True,
                "source_rows_show_split_local_two_center_geometry": True,
                "local_pair_multiplication_or_two_center_proxy_positive": True,
                "carrier_axis_reweighting_alone_is_insufficient": True,
            },
        },
        "candidate_mechanism_layer": {
            "mechanism_id": "split_local_two_center_feedback_map",
            "definition": (
                "A coefficient-map option that keeps the 49ZJ source-specific scalar-pair detector "
                "gate but redistributes coupling around two split-local centers rather than around "
                "the carrier-scale detected pair axis."
            ),
            "inherits_from_49zj": {
                "source_surface": _policy_value(source_policy, "source_surface"),
                "anchor_surface": _policy_value(source_policy, "anchor_surface"),
                "threshold_quantile": _policy_value(source_policy, "threshold_quantile"),
                "min_component_pixels": _policy_value(source_policy, "min_component_pixels"),
                "max_components_considered": _policy_value(source_policy, "max_components_considered"),
                "detector_gate": "source_detected_control_rejected_before_pair_multiplication",
            },
            "must_change_from_49zj": {
                "current_target_action": _policy_value(source_policy, "target_action"),
                "current_map_class": "carrier_scale_pair_local_flux_coefficient_map",
                "new_target_action_candidate": "split_local_two_center_flux_coefficient_map",
                "new_map_class": "split_local_two_center_feedback_map",
            },
        },
        "why_needed_from_49zk": {
            "observed_49zk_class": agg.get("overall_consequence_class"),
            "source_pair_axis_reweighting_rows": agg.get("source_pair_axis_reweighting_rows"),
            "source_local_pair_multiplication_rows": agg.get("source_local_pair_multiplication_rows"),
            "control_fail_closed_no_delta_rows": agg.get("control_fail_closed_no_delta_rows"),
            "median_pair_separation_px": agg.get("median_pair_separation_px"),
            "median_carrier_pair_to_daughter_separation_ratio": agg.get(
                "median_carrier_pair_to_daughter_separation_ratio"
            ),
            "interpretation": (
                "49ZK shows that detector specificity is not the remaining blocker on the selected panel. "
                "The blocker is geometry: current coupling reweights a carrier-scale pair axis instead "
                "of producing two split-local pair centers."
            ),
        },
        "feasibility_boundary": {
            "policy_only_supported_now": bool(support["policy_only_two_center_supported"]),
            "v23_runtime_extension_required": not bool(support["policy_only_two_center_supported"]),
            "reason": support["feasibility_reason"],
            "backward_compatibility_requirement": (
                "Additive opt-in only. Existing target_action=pair_local_flux_coefficient_map must remain "
                "unchanged, and old policies must keep identical behavior."
            ),
        },
        "next_validation_contract": {
            "step": "49ZM",
            "type": "small_v23_validation_after_opt_in_map_exists",
            "rows": "same two source rows and two premature controls from 49ZJ/49ZK",
            "first_gate": "source_detected_control_rejected_before_pair_multiplication",
            "second_gate": "source_split_local_two_center_geometry_detected",
            "negative_gate": "premature_controls_fail_closed_no_delta",
            "claim_ceiling": "bounded P30 intervention consequence only",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    contract = summary["design_contract"]
    lines = [
        "# P30 Step 49ZL - Neck-To-Two-Pole Intervention Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Declared Property",
        "",
        f"`{contract['declared_property_layer']['property_id']}`",
        "",
        "## Candidate Mechanism",
        "",
        f"`{contract['candidate_mechanism_layer']['mechanism_id']}`",
        "",
        "## Feasibility",
        "",
        f"- Policy-only supported now: `{contract['feasibility_boundary']['policy_only_supported_now']}`",
        f"- v23 runtime extension required: `{contract['feasibility_boundary']['v23_runtime_extension_required']}`",
        f"- Reason: {contract['feasibility_boundary']['reason']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_recommended_step"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if args.allow_overwrite and out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_49zk = _load_json(args.source_49zk_summary)
    source_policy = _load_json(args.source_49zj_policy)
    sim_v23 = _repo(args.sim_v23)
    sim_v22 = _repo(args.sim_v22)

    current_target_action = _policy_value(source_policy, "target_action")
    support = {
        "current_policy_target_action": current_target_action,
        "current_v23_has_scalar_pair_mode": _contains(sim_v23, "APPENDIX_C_SPLIT_FEEDBACK_MODE_SCALAR_PAIR"),
        "current_v23_has_pair_local_flux_target": _contains(sim_v23, "pair_local_flux_coefficient_map"),
        "current_v23_has_two_center_target": _contains(sim_v23, "split_local_two_center"),
        "current_v23_restricts_target_action_to_pair_local_flux": _contains(
            sim_v23,
            'target_action must be pair_local_flux_coefficient_map in H4',
        ),
    }
    support["policy_only_two_center_supported"] = bool(
        support["current_v23_has_two_center_target"]
        and not support["current_v23_restricts_target_action_to_pair_local_flux"]
    )
    support["feasibility_reason"] = (
        "Current v23 accepts scalar_pair_feedback_v1, but H4 restricts target_action to "
        "pair_local_flux_coefficient_map and no split_local_two_center target is present. "
        "A neck-to-two-pole mechanism therefore needs a new backward-compatible opt-in "
        "coefficient-map option before CUDA validation."
    )

    design_contract = _build_design_contract(source_49zk, source_policy, support)
    checks = {
        "source_49zk_loaded": bool(source_49zk.get("verdict")),
        "source_49zk_axis_reweighting_class_loaded": (
            (source_49zk.get("aggregate") or {}).get("overall_consequence_class")
            == "source_specific_heterogeneous_pair_axis_reweighting_without_multiplication"
        ),
        "source_49zj_policy_loaded": bool(source_policy.get("policy_id")),
        "declared_property_recorded": (
            design_contract["declared_property_layer"]["property_id"] == "neck_to_two_pole_transform"
        ),
        "candidate_mechanism_recorded": (
            design_contract["candidate_mechanism_layer"]["mechanism_id"] == "split_local_two_center_feedback_map"
        ),
        "current_v23_scalar_pair_mode_present": bool(support["current_v23_has_scalar_pair_mode"]),
        "current_v23_pair_local_flux_target_present": bool(support["current_v23_has_pair_local_flux_target"]),
        "current_v23_two_center_target_absent": not bool(support["current_v23_has_two_center_target"]),
        "current_v23_restricts_target_action": bool(support["current_v23_restricts_target_action_to_pair_local_flux"]),
        "policy_only_validation_not_supported_for_two_center": not bool(support["policy_only_two_center_supported"]),
        "no_cuda_dispatched": True,
        "sim_v22_exists": sim_v22.exists(),
        "sim_v23_exists": sim_v23.exists(),
    }

    verdict = "step49zl_neck_to_two_pole_design_requires_new_v23_opt_in_map_non_promoting"
    interpretation = (
        "49ZL binds the property and mechanism layers together without conflating them. "
        "The declared property is neck_to_two_pole_transform: split-local neck geometry should "
        "become two local pair centers. The candidate mechanism is split_local_two_center_feedback_map: "
        "a coefficient-map option that preserves the 49ZJ source-specific detector gate but changes "
        "the feedback footprint from carrier-axis reweighting to split-local two-center coupling. "
        "Current v23 cannot validate this by policy alone because scalar_pair_feedback_v1 is restricted "
        "to target_action=pair_local_flux_coefficient_map and no split_local_two_center target exists."
    )
    next_step = (
        "Define 49ZM as a backward-compatible v23 opt-in implementation of split_local_two_center_feedback_map, "
        "then run the same 49ZJ selected source/control panel with gates: controls fail closed, source rows "
        "detect, and source geometry expresses split-local two-center structure rather than carrier-axis reweighting."
    )

    summary = {
        "schema_name": "P30Step49ZLNeckToTwoPoleInterventionDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZL",
        "phase_status": (
            "completed_neck_to_two_pole_design_feasibility_non_promoting"
            if all(checks.values())
            else "incomplete_neck_to_two_pole_design_feasibility"
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zk_verdict": source_49zk.get("verdict"),
        "source_artifacts": {
            "source_49zk_summary": _rel(args.source_49zk_summary),
            "source_49zj_policy": _rel(args.source_49zj_policy),
        },
        "files": {
            "sim_v22": _rel(sim_v22),
            "sim_v23": _rel(sim_v23),
        },
        "sha256": {
            "sim_v22": _sha256(sim_v22),
            "sim_v23": _sha256(sim_v23),
        },
        "support_scan": support,
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if bool(value)),
        "check_total_count": len(checks),
        "design_contract": design_contract,
        "interpretation": interpretation,
        "next_recommended_step": next_step,
        "claim_boundary": {
            "design_only": True,
            "classification_only": True,
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "simulator_v23_modified": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "summary": (
                "49ZL defines the intended geometry object and mechanism boundary. It does not "
                "modify runtime code and does not promote pair multiplication, recurrence, identity, "
                "reproduction, abundance, basin objecthood, learning, or collapse."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    contract_path = out_root / f"{args.artifact_stem}_design_contract.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(contract_path, design_contract)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{summary['check_pass_count']}/{summary['check_total_count']}",
                "verdict": verdict,
                "declared_property": design_contract["declared_property_layer"]["property_id"],
                "candidate_mechanism": design_contract["candidate_mechanism_layer"]["mechanism_id"],
                "policy_only_two_center_supported": support["policy_only_two_center_supported"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
