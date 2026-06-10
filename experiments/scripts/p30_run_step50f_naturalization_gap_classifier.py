#!/usr/bin/env python3
"""P30 Step 50F: classify the naturalization gap exposed by 50D/50E."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50f-naturalization-gap-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50f_naturalization_gap_classifier_summary_v1.json"

SOURCE_50A_SUMMARY = (
    ROOT
    / "outputs/p30/step50a-probe-function-decomposition-v1"
    / "p30_step50a_probe_function_decomposition_summary.json"
)
SOURCE_50B_SUMMARY = (
    ROOT
    / "outputs/p30/step50b-endogenous-coupling-surface-candidate-search-v1"
    / "p30_step50b_endogenous_coupling_surface_candidate_search_summary.json"
)
SOURCE_50C_SUMMARY = (
    ROOT
    / "outputs/p30/step50c-local-source-specific-focusing-boundary-classifier-v1"
    / "p30_step50c_local_source_specific_focusing_boundary_classifier_summary.json"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50E_SUMMARY = (
    ROOT
    / "outputs/p30/step50e-field-level-pre-event-focusing-analyzer-v1"
    / "p30_step50e_field_level_pre_event_focusing_analyzer_summary.json"
)


INTRO = """\
Step 50F is a classification step over 50A-50E.

50A decomposed what the probe supplied. 50B showed fixed non-probe split
feedback can create broad C consequence, but not source-specific local
consequence. 50C named the missing boundary as local source-specific focusing.
50D found a source-specific pre-event selector proxy. 50E then showed that the
measured C/M/gradC/J/readback field concentrations remain generic or
control-overlapping.

50F therefore classifies the naturalization gap itself. It asks what function
has become partially native, what function remains external or absent, and
what the next cultivation object must be.
"""


NATURALIZATION_LADDER = [
    {
        "rung": "N0_probe_dependent_capacity",
        "definition": "The property appears only when explicit probe support supplies the missing function.",
    },
    {
        "rung": "N1_reduced_support_event_to_C_consequence",
        "definition": "A fixed non-probe coupling layer can create C consequence, but the result is broad or generic.",
    },
    {
        "rung": "N2_source_specific_precondition_proxy",
        "definition": "The natural regime forms a source-specific precondition proxy before coupling.",
    },
    {
        "rung": "N3_field_level_focusing_precondition",
        "definition": "The natural regime forms source-specific field concentration near the event/split neighborhood.",
    },
    {
        "rung": "N4_local_source_specific_consequence",
        "definition": "The precondition yields local source-specific post-event C consequence under reduced support.",
    },
    {
        "rung": "N5_recurrent_precondition_availability",
        "definition": "The precondition recurs or becomes available across seeds, placements, or histories.",
    },
    {
        "rung": "N6_native_recurrent_consequence",
        "definition": "The system repeatedly regenerates local source-specific consequence without the original probe.",
    },
]


CLASSES = [
    {
        "class_id": "step50f_naturalization_gap_classifier",
        "definition": "Classifies the current naturalization gap after 50D/50E.",
        "introduced_by": "P30 Step 50F",
        "promotion_allowed": False,
    },
    {
        "class_id": "selector_field_decoupled_naturalization_gap",
        "definition": "A source-specific selector/precondition proxy exists, but measured field focusing remains generic or control-overlapping.",
        "introduced_by": "P30 Step 50F",
        "promotion_allowed": False,
    },
    {
        "class_id": "partial_naturalization_of_selector_not_consequence",
        "definition": "The system has partially naturalized eligibility/selector structure, not the focusing boundary needed for local consequence.",
        "introduced_by": "P30 Step 50F",
        "promotion_allowed": False,
    },
    {
        "class_id": "cultivation_object_is_selector_field_alignment",
        "definition": "The next object is to cultivate alignment between source selector maturity and field-level concentration, not to amplify feedback.",
        "introduced_by": "P30 Step 50F",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50F naturalization gap.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50f_naturalization_gap_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-50a-summary", type=Path, default=SOURCE_50A_SUMMARY)
    parser.add_argument("--source-50b-summary", type=Path, default=SOURCE_50B_SUMMARY)
    parser.add_argument("--source-50c-summary", type=Path, default=SOURCE_50C_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50e-summary", type=Path, default=SOURCE_50E_SUMMARY)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _classify(summaries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    post_50d = _post(summaries["50D"])
    post_50e = _post(summaries["50E"])
    source_proxy = int(post_50d.get("source_joint_proxy_rows") or 0) > 0
    control_proxy = int(post_50d.get("control_joint_proxy_rows") or 0) > 0
    field_source_metrics = len(post_50e.get("source_specific_field_metrics") or [])
    field_concentration = bool(post_50e.get("field_split_concentration_present"))
    split_local = int(post_50e.get("tested_source_joint_proxy_split_local_rows") or 0) > 0

    if source_proxy and not control_proxy and field_concentration and field_source_metrics == 0 and not split_local:
        verdict = "step50f_selector_field_decoupled_gap_classified_non_promoting"
        overall = "selector_field_decoupled_naturalization_gap"
        rung = "N2_source_specific_precondition_proxy"
        naturalization_state = "partial_naturalization_of_selector_not_focusing_boundary"
    elif source_proxy and field_source_metrics > 0 and not split_local:
        verdict = "step50f_field_proxy_without_local_consequence_classified_non_promoting"
        overall = "field_level_source_specific_proxy_without_local_consequence"
        rung = "N3_field_level_focusing_precondition"
        naturalization_state = "partial_naturalization_of_field_proxy_not_local_consequence"
    elif split_local:
        verdict = "step50f_local_consequence_candidate_classified_non_promoting"
        overall = "local_source_specific_consequence_candidate"
        rung = "N4_local_source_specific_consequence"
        naturalization_state = "candidate_not_recurrent"
    else:
        verdict = "step50f_no_current_naturalization_progress_beyond_reduced_support_non_promoting"
        overall = "no_current_naturalization_progress_beyond_reduced_support"
        rung = "N1_reduced_support_event_to_C_consequence"
        naturalization_state = "reduced_support_only"

    return {
        "verdict": verdict,
        "overall_class": overall,
        "highest_naturalization_rung": rung,
        "naturalization_state": naturalization_state,
        "step50d_source_joint_proxy_rows": int(post_50d.get("source_joint_proxy_rows") or 0),
        "step50d_control_joint_proxy_rows": int(post_50d.get("control_joint_proxy_rows") or 0),
        "step50e_source_specific_field_metrics": post_50e.get("source_specific_field_metrics") or [],
        "step50e_control_specific_field_metrics": post_50e.get("control_specific_field_metrics") or [],
        "step50e_field_split_concentration_present": field_concentration,
        "step50e_highest_field_focusing_rung": post_50e.get("highest_field_focusing_rung"),
        "missing_native_functions": [
            "selector_to_field_concentration_alignment",
            "source_specific_field_level_focusing",
            "split_local_post_event_consequence",
            "recurrence_or_availability_of_focused_precondition",
        ],
        "cultivation_object": "selector_field_alignment_before_coupling",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50F - Naturalization Gap Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Highest naturalization rung: `{post['highest_naturalization_rung']}`",
        f"- Naturalization state: `{post['naturalization_state']}`",
        f"- Cultivation object: `{post['cultivation_object']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summaries = {
        "50A": _load_json(args.source_50a_summary),
        "50B": _load_json(args.source_50b_summary),
        "50C": _load_json(args.source_50c_summary),
        "50D": _load_json(args.source_50d_summary),
        "50E": _load_json(args.source_50e_summary),
    }
    post = _classify(summaries)
    checks = {
        "50a_loaded": summaries["50A"].get("verdict") == "step50a_probe_function_decomposition_completed_non_promoting",
        "50b_loaded": summaries["50B"].get("verdict") == "step50b_candidate_surface_broad_coupling_non_promoting",
        "50c_loaded": summaries["50C"].get("verdict")
        == "step50c_local_source_specific_focusing_boundary_absent_non_promoting",
        "50d_loaded": summaries["50D"].get("verdict")
        == "step50d_source_specific_proxy_present_but_not_focusing_sufficient_non_promoting",
        "50e_loaded": summaries["50E"].get("verdict") == "step50e_field_concentration_generic_or_control_overlapping_non_promoting",
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50F classifies the current Step 50 result as a selector-field decoupling gap. "
        "The natural branch has partially naturalized a source-specific selector/precondition proxy, but it has not naturalized the field-level focusing boundary that the Step 49 probe supplied. "
        "Measured pre-event field concentration exists, but it remains generic or control-overlapping. "
        "Therefore the next object is not stronger feedback and not another endpoint prediction. It is cultivation of selector-field alignment before coupling."
    )
    next_step = (
        "Step 50G should classify the selector-field alignment axes in the existing 50E records: which load/time/role families carry selector maturity, which carry field concentration, and whether any observed row already approximates their overlap. "
        "Only after that should a new CUDA step alter natural geometry or envelope conditions."
    )
    summary = {
        "schema_name": "P30Step50FNaturalizationGapClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50F",
        "phase_status": "completed_naturalization_gap_classifier"
        if check_pass == len(checks)
        else "incomplete_naturalization_gap_classifier",
        "promotion_status": "non_promoting_analysis_only_gap_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "50a": _rel(args.source_50a_summary),
            "50b": _rel(args.source_50b_summary),
            "50c": _rel(args.source_50c_summary),
            "50d": _rel(args.source_50d_summary),
            "50e": _rel(args.source_50e_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "naturalization_ladder": NATURALIZATION_LADDER,
        "classes": CLASSES,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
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
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50FNaturalizationGapLadder", "classes": CLASSES, "rungs": NATURALIZATION_LADDER})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "highest_naturalization_rung": post["highest_naturalization_rung"],
                "cultivation_object": post["cultivation_object"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
