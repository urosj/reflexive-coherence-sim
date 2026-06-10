#!/usr/bin/env python3
"""P30 Step 49ZV: close the probe ladder as an evidence-sufficiency classifier."""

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
    _write_jsonl,
    _write_text,
)


SOURCE_49ZP_SUMMARY = (
    ROOT
    / "outputs/p30/step49zp-local-c-polarity-probe-validation-v1/"
    / "p30_step49zp_local_c_polarity_probe_validation_summary.json"
)
SOURCE_49ZQ_SUMMARY = (
    ROOT
    / "outputs/p30/step49zq-probe-mechanism-readback-classifier-v1/"
    / "p30_step49zq_probe_mechanism_readback_classifier_summary.json"
)
SOURCE_49ZR_SUMMARY = (
    ROOT
    / "outputs/p30/step49zr-probe-withdrawal-ladder-v1/"
    / "p30_step49zr_probe_withdrawal_ladder_summary.json"
)
SOURCE_49ZS_SUMMARY = (
    ROOT
    / "outputs/p30/step49zs-amplitude-threshold-ablation-v1/"
    / "p30_step49zs_amplitude_threshold_ablation_summary.json"
)
SOURCE_49ZT_SUMMARY = (
    ROOT
    / "outputs/p30/step49zt-support-withdrawal-at-threshold-v1/"
    / "p30_step49zt_support_withdrawal_at_threshold_summary.json"
)
SOURCE_49ZU_SUMMARY = (
    ROOT
    / "outputs/p30/step49zu-trace-probe-at-radius8-v1/"
    / "p30_step49zu_trace_probe_at_radius8_summary.json"
)
SOURCE_49ZU_LADDER = (
    ROOT
    / "outputs/p30/step49zu-trace-probe-at-radius8-v1/"
    / "p30_step49zu_trace_probe_at_radius8_classification_ladder.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zv-probe-ladder-closure-evidence-sufficiency-v1"
SUMMARY_CONFIG = (
    ROOT
    / "experiments/configs/p30_step49zv_probe_ladder_closure_evidence_sufficiency_summary_v1.json"
)


INTRO = """\
Step 49ZV closes the 49ZP-ZU probe ladder as an evidence-sufficiency
classifier, not as another CUDA pivot.

The reason is methodological. Another amplitude/support pivot would only refine
the numerical edge of the local C/polarity probe. The already observed sequence
is sufficient for the current P30 claim:

  49ZP: the probe can elicit source local-pair-like geometry.
  49ZQ: the mechanism is checkpoint-pair source susceptibility with control
        scar/no-pair response, not a generic support template.
  49ZR/49ZS: the class has amplitude conditions.
  49ZT: the class has support conditions.
  49ZU: the 49ZS amplitude threshold is support-conditioned, because radius 8 /
        sigma 2.4 survives lower trace amplitudes down to 0.0030.

49ZV therefore asks:

  What class has actually been established?
  Is more numeric pivoting required for that class?
  What claims remain blocked?

It does not promote native recurrent polarity generation, no-probe
naturalization, reproduction, identity, abundance, basin objecthood, learning,
collapse, or agency.
"""


CLASSES = [
    {
        "class_id": "step49zv_probe_ladder_closure_evidence_sufficiency_classifier",
        "definition": "Classifies whether 49ZP-ZU provide enough evidence to close the current probe ladder.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "support_coupled_source_susceptibility_trace_probe_survivability",
        "definition": "Checkpoint-pair source susceptibility survives trace probes in a support-coupled way while premature controls remain no-pair/scar.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "amplitude_support_axes_coupled_not_global_threshold",
        "definition": "The observed amplitude threshold changes with support footprint, so amplitude and support are coupled axes.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "numeric_pivots_now_calibration_only",
        "definition": "Further local C/polarity amplitude/support pivots would refine calibration but are not required for the current P30 classification.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "probe_ladder_sufficient_for_current_p30_property",
        "definition": "49ZP-ZU are sufficient for a probe-exposed property class, not for a native RC proof claim.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "naturalization_or_detector_only_branch_required_for_higher_rung",
        "definition": "A higher rung now requires reducing probe authority qualitatively, not merely adding another numeric pivot.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
    {
        "class_id": "no_native_recurrent_polarity_generation_claim",
        "definition": "The closed probe ladder remains non-admissible for native recurrent polarity generation claims.",
        "introduced_by": "P30 Step 49ZV",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49ZV probe-ladder evidence sufficiency.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49zp-summary", type=Path, default=SOURCE_49ZP_SUMMARY)
    parser.add_argument("--source-49zq-summary", type=Path, default=SOURCE_49ZQ_SUMMARY)
    parser.add_argument("--source-49zr-summary", type=Path, default=SOURCE_49ZR_SUMMARY)
    parser.add_argument("--source-49zs-summary", type=Path, default=SOURCE_49ZS_SUMMARY)
    parser.add_argument("--source-49zt-summary", type=Path, default=SOURCE_49ZT_SUMMARY)
    parser.add_argument("--source-49zu-summary", type=Path, default=SOURCE_49ZU_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZU_LADDER)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zv_probe_ladder_closure_evidence_sufficiency")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _weakest(summary: dict[str, Any]) -> dict[str, Any]:
    return _post(summary).get("weakest_surviving_variant") or {}


def _non_promoting(summary: dict[str, Any]) -> bool:
    if "non_promoting" in str(summary.get("promotion_status") or ""):
        return True
    boundary = summary.get("claim_boundary") or {}
    return boundary.get("native_rc_evidence") is False


def _evidence_nodes(summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    zq_mech = summaries["49ZQ"].get("mechanism_readback") or {}
    zr_post = _post(summaries["49ZR"])
    zs_post = _post(summaries["49ZS"])
    zt_post = _post(summaries["49ZT"])
    zu_post = _post(summaries["49ZU"])
    return [
        {
            "step_id": "49ZP",
            "observation_class": "probe_only_local_pair_candidate_observed",
            "key_result": summaries["49ZP"].get("verdict"),
            "closure_role": "existence_of_probe_elicited_source_pair_like_geometry",
            "implication": "The local C/polarity probe can expose the target geometry, but only under explicit probe authority.",
        },
        {
            "step_id": "49ZQ",
            "observation_class": zq_mech.get("mechanism_class"),
            "key_result": zq_mech.get("verdict"),
            "closure_role": "mechanism_readback",
            "implication": "The response is source susceptibility with control scar/no-pair behavior, not a generic support-template effect.",
        },
        {
            "step_id": "49ZR",
            "observation_class": zr_post.get("overall_class"),
            "key_result": zr_post.get("verdict"),
            "weakest_surviving_variant": zr_post.get("weakest_surviving_variant"),
            "closure_role": "first_amplitude_withdrawal_boundary",
            "implication": "The class has amplitude conditions and cannot be promoted as support-independent native expression.",
        },
        {
            "step_id": "49ZS",
            "observation_class": zs_post.get("overall_class"),
            "key_result": zs_post.get("verdict"),
            "weakest_surviving_variant": zs_post.get("weakest_surviving_variant"),
            "closure_role": "amplitude_threshold_bracket",
            "implication": "The broad-support full-panel survival threshold is localized to max_delta_C = 0.0040.",
        },
        {
            "step_id": "49ZT",
            "observation_class": zt_post.get("overall_class"),
            "key_result": zt_post.get("verdict"),
            "weakest_surviving_variant": zt_post.get("weakest_surviving_variant"),
            "closure_role": "support_withdrawal_boundary",
            "implication": "The class survives radius 8 / sigma 2.4 but collapses by radius 6 / sigma 1.8 at max_delta_C = 0.0040.",
        },
        {
            "step_id": "49ZU",
            "observation_class": zu_post.get("overall_class"),
            "key_result": zu_post.get("verdict"),
            "weakest_surviving_variant": zu_post.get("weakest_surviving_variant"),
            "closure_role": "support_conditioned_trace_probe_survival",
            "implication": "The 49ZS amplitude threshold is support-conditioned: radius 8 / sigma 2.4 survives trace amplitudes down to 0.0030.",
        },
    ]


def _closure_classification(summaries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    zq_mech = summaries["49ZQ"].get("mechanism_readback") or {}
    zr_post = _post(summaries["49ZR"])
    zs_post = _post(summaries["49ZS"])
    zt_post = _post(summaries["49ZT"])
    zu_post = _post(summaries["49ZU"])
    zu_weakest = zu_post.get("weakest_surviving_variant") or {}

    evidence_conditions = {
        "49zp_probe_candidate_observed": summaries["49ZP"].get("verdict")
        == "step49zp_probe_only_local_pair_candidate_observed_non_promoting",
        "49zq_source_susceptibility_mechanism": zq_mech.get("mechanism_class")
        == "probe_exposes_checkpoint_pair_susceptibility_with_control_scar_response",
        "49zr_amplitude_threshold_observed": zr_post.get("overall_class")
        == "source_pair_class_has_probe_amplitude_threshold",
        "49zs_threshold_bracketed": zs_post.get("overall_class")
        == "source_pair_class_has_probe_amplitude_threshold"
        and abs(float((_weakest(summaries["49ZS"]).get("max_delta_C") or 0.0)) - 0.004) < 1e-12,
        "49zt_support_threshold_observed": zt_post.get("overall_class")
        == "source_pair_class_has_support_threshold"
        and abs(float((_weakest(summaries["49ZT"]).get("support_radius_px") or 0.0)) - 8.0) < 1e-12,
        "49zu_trace_survival_observed": zu_post.get("overall_class")
        == "source_pair_class_survives_all_tested_trace_probe"
        and abs(float(zu_weakest.get("max_delta_C") or 0.0) - 0.003) < 1e-12,
        "all_source_summaries_non_promoting": all(_non_promoting(summary) for summary in summaries.values()),
    }
    sufficient = all(evidence_conditions.values())

    if sufficient:
        overall_class = "support_coupled_source_susceptibility_trace_probe_survivability"
        verdict = "step49zv_probe_ladder_sufficient_for_current_p30_property_non_promoting"
        evidence_sufficiency = "sufficient_for_probe_exposed_property_closure"
        further_pivot_value = "calibration_only_not_required_for_current_class"
        closure_decision = "close_49zp_to_49zu_numeric_probe_pivot_ladder"
    else:
        overall_class = "probe_ladder_closure_incomplete"
        verdict = "step49zv_probe_ladder_evidence_incomplete_non_promoting"
        evidence_sufficiency = "insufficient_for_probe_ladder_closure"
        further_pivot_value = "diagnostic_required_to_resolve_missing_condition"
        closure_decision = "do_not_close_ladder"

    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "evidence_sufficiency": evidence_sufficiency,
        "closure_decision": closure_decision,
        "further_numeric_pivot_value": further_pivot_value,
        "evidence_conditions": evidence_conditions,
        "enough_evidence_for": [
            "probe_exposed_checkpoint_pair_source_susceptibility",
            "control_separated_scar_or_no_pair_response_under_probe_ladder",
            "support_coupled_trace_probe_survivability_class",
            "stopping_numeric_pivots_for_current_p30_classification",
        ]
        if sufficient
        else [],
        "not_enough_evidence_for": [
            "native_recurrent_polarity_generation",
            "no_probe_naturalization",
            "detector_only_expression",
            "one_shot_probe_naturalization",
            "reproduction",
            "identity_persistence",
            "abundance",
            "basin_objecthood",
            "learning_or_aftereffect",
            "collapse_or_agency_claim",
        ],
        "higher_rung_options": [
            "detector_only_validation",
            "one_shot_probe_validation",
            "geometry_or_regime_design_for_natural_susceptibility_without_probe",
        ],
        "recommended_next_move": (
            "Stop numeric amplitude/support pivoting for the current local C/polarity probe ladder. "
            "Choose a qualitatively higher-rung branch only if the next question is naturalization or "
            "detector-only expression."
        )
        if sufficient
        else "Resolve the failed evidence condition before closing the ladder.",
    }


def _build_ladder(source_ladder_path: Path, closure: dict[str, Any]) -> dict[str, Any]:
    path = _repo(source_ladder_path)
    payload = _load_json(path) if path.exists() else {}
    out = dict(payload) if isinstance(payload, dict) else {}
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49ZVProbeLadderClosureEvidenceSufficiencyLadder"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49zv_probe_ladder_closed"
    out["classes"] = classes
    out["step49zv_overall_class"] = closure["overall_class"]
    out["step49zv_evidence_sufficiency"] = closure["evidence_sufficiency"]
    out["policy_ladder_position"] = [
        "49zp_probe_only_candidate_observed",
        "49zq_mechanism_readback",
        "49zr_amplitude_withdrawal",
        "49zs_amplitude_threshold_ablation",
        "49zt_support_withdrawal",
        "49zu_trace_probe_at_radius8",
        "49zv_probe_ladder_closure",
        "future_detector_only_or_naturalization_branch",
    ]
    return out


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    closure = summary["closure_classification"]
    lines = [
        "# P30 Step 49ZV - Probe Ladder Closure and Evidence Sufficiency",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{closure['overall_class']}`",
        "",
        "## Evidence Sufficiency",
        "",
        f"`{closure['evidence_sufficiency']}`",
        "",
        "## Closure Decision",
        "",
        closure["closure_decision"],
        "",
        "## Why Another Pivot Is Not Needed",
        "",
        summary["interpretation"],
        "",
        "## Evidence Nodes",
        "",
    ]
    for node in summary["evidence_nodes"]:
        lines.extend(
            [
                f"- `{node['step_id']}`: {node['observation_class']}",
                f"  {node['implication']}",
            ]
        )
    lines.extend(
        [
            "",
            "## Next",
            "",
            closure["recommended_next_move"],
            "",
            "## Boundary",
            "",
            "49ZV is classification-only and promotes no native RC claim.",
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

    summaries = {
        "49ZP": _load_json(args.source_49zp_summary),
        "49ZQ": _load_json(args.source_49zq_summary),
        "49ZR": _load_json(args.source_49zr_summary),
        "49ZS": _load_json(args.source_49zs_summary),
        "49ZT": _load_json(args.source_49zt_summary),
        "49ZU": _load_json(args.source_49zu_summary),
    }
    evidence_nodes = _evidence_nodes(summaries)
    closure = _closure_classification(summaries)
    checks = {
        "source_49zp_loaded": bool(summaries["49ZP"].get("verdict")),
        "source_49zq_loaded": bool(summaries["49ZQ"].get("verdict")),
        "source_49zr_loaded": bool(summaries["49ZR"].get("verdict")),
        "source_49zs_loaded": bool(summaries["49ZS"].get("verdict")),
        "source_49zt_loaded": bool(summaries["49ZT"].get("verdict")),
        "source_49zu_loaded": bool(summaries["49ZU"].get("verdict")),
        "49zq_mechanism_supports_susceptibility": closure["evidence_conditions"][
            "49zq_source_susceptibility_mechanism"
        ],
        "49zr_amplitude_threshold_loaded": closure["evidence_conditions"][
            "49zr_amplitude_threshold_observed"
        ],
        "49zs_threshold_bracket_loaded": closure["evidence_conditions"]["49zs_threshold_bracketed"],
        "49zt_support_threshold_loaded": closure["evidence_conditions"]["49zt_support_threshold_observed"],
        "49zu_trace_survival_loaded": closure["evidence_conditions"]["49zu_trace_survival_observed"],
        "all_sources_non_promoting": closure["evidence_conditions"]["all_source_summaries_non_promoting"],
        "v22_exists": SIM_V22.exists(),
        "v23_exists": SIM_V23.exists(),
    }
    check_pass_count = sum(1 for value in checks.values() if bool(value))
    verdict = str(closure["verdict"])
    interpretation = (
        "Another amplitude/support pivot would only calibrate the edge of a probe-dependent class. "
        "49ZP-ZU already establish the current P30 object: a support-coupled source susceptibility "
        "that survives trace local C/polarity probing at radius 8 while controls remain scar/no-pair. "
        "The ladder is sufficient for that classification, and insufficient for native recurrent "
        "polarity generation. The next scientifically meaningful change is qualitative: reduce probe "
        "authority through detector-only, one-shot, or no-probe naturalization design, or stop this "
        "branch and record the probe class as closed."
    )

    summary = {
        "schema_name": "P30Step49ZVProbeLadderClosureEvidenceSufficiencySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZV",
        "phase_status": (
            "completed_probe_ladder_closure_evidence_sufficiency_classification"
            if check_pass_count == len(checks)
            else "incomplete_probe_ladder_closure_evidence_sufficiency_classification"
        ),
        "promotion_status": "non_promoting_classification_only_probe_ladder_closure",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": {
            "source_49zp_summary": _rel(args.source_49zp_summary),
            "source_49zq_summary": _rel(args.source_49zq_summary),
            "source_49zr_summary": _rel(args.source_49zr_summary),
            "source_49zs_summary": _rel(args.source_49zs_summary),
            "source_49zt_summary": _rel(args.source_49zt_summary),
            "source_49zu_summary": _rel(args.source_49zu_summary),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
        },
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "closure_classification": closure,
        "evidence_nodes": evidence_nodes,
        "interpretation": interpretation,
        "claim_boundary": {
            "classification_only": True,
            "probe_only_lineage": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_no_probe_naturalization_claim": True,
            "no_detector_only_expression_claim": True,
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
    evidence_path = out_root / f"{args.artifact_stem}_evidence_nodes.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_jsonl(evidence_path, evidence_nodes)
    _write_json(ladder_path, _build_ladder(args.source_ladder, closure))
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "overall_class": closure["overall_class"],
                "evidence_sufficiency": closure["evidence_sufficiency"],
                "further_numeric_pivot_value": closure["further_numeric_pivot_value"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass_count == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
