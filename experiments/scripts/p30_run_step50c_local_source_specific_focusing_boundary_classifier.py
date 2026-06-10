#!/usr/bin/env python3
"""P30 Step 50C: classify the missing local source-specific focusing boundary."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50c-local-source-specific-focusing-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50c_local_source_specific_focusing_boundary_classifier_summary_v1.json"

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
SOURCE_49ZP_SUMMARY = (
    ROOT
    / "outputs/p30/step49zp-local-c-polarity-probe-validation-v1"
    / "p30_step49zp_local_c_polarity_probe_validation_summary.json"
)
SOURCE_49ZQ_SUMMARY = (
    ROOT
    / "outputs/p30/step49zq-probe-mechanism-readback-classifier-v1"
    / "p30_step49zq_probe_mechanism_readback_classifier_summary.json"
)
SOURCE_49ZZ_SUMMARY = (
    ROOT
    / "outputs/p30/step49zz-coupled-c-delta-geometry-classifier-v1"
    / "p30_step49zz_coupled_c_delta_geometry_classifier_summary.json"
)


INTRO = """\
Step 50C reframes the next naturalization question after 50B.

The idea is to stop treating the boundary as something we add, and start
treating it as a function the system may or may not learn to supply.

In Step 49, the probe supplied the boundary:

  local C/polarity support
  amplitude window
  spatial support footprint
  source/control contrast
  event-to-C consequence

Then we asked what the system did under that supplied condition. That was
interrogation.

For Step 50, the question becomes:

  Can the system generate an equivalent boundary before we supply it?

The evidence therefore has to shift from:

  we apply support Y -> property X appears

to:

  the field naturally forms precondition P
  P has the same function that support Y used to supply
  then X appears with Y removed, reduced, or demoted to diagnostic

The difference from older parameter search is that the target is not "make pair
multiplication happen." The target is whether the field forms a local
source-specific focusing surface that makes later consequence possible without
explicit probe support.
"""


CLASSES = [
    {
        "class_id": "step50c_local_source_specific_focusing_boundary_classifier",
        "definition": "Classifies the missing self-generated boundary after 50A/50B.",
        "introduced_by": "P30 Step 50C",
        "promotion_allowed": False,
    },
    {
        "class_id": "event_to_C_coupling_without_local_source_specific_focusing",
        "definition": "Reduced-support/fixed-feedback rows produce C consequence but not split-local or source-specific focusing.",
        "introduced_by": "P30 Step 50C",
        "promotion_allowed": False,
    },
    {
        "class_id": "externally_supplied_boundary_reveals_capacity",
        "definition": "Step 49 probes revealed a capacity by supplying locality, support, amplitude, and source/control contrast externally.",
        "introduced_by": "P30 Step 50C",
        "promotion_allowed": False,
    },
    {
        "class_id": "endogenous_focusing_boundary_not_observed",
        "definition": "The system has not yet shown an internally generated surface that focuses consequence locally and rejects controls.",
        "introduced_by": "P30 Step 50C",
        "promotion_allowed": False,
    },
]


FOCUSING_LADDER = [
    {
        "rung": "F0_no_relevant_precondition",
        "definition": "No split-relevant or focusing-relevant precondition is observed.",
    },
    {
        "rung": "F1_event_telemetry_without_consequence",
        "definition": "The system reaches event/execute telemetry, but matched C consequence is absent.",
    },
    {
        "rung": "F2_event_to_C_consequence_without_focusing",
        "definition": "A reduced-support or fixed coupling creates C consequence, but it is broad, generic, or control-competitive.",
    },
    {
        "rung": "F3_externally_supplied_local_focusing",
        "definition": "A bounded probe supplies locality/support and reveals a source-specific local response.",
    },
    {
        "rung": "F4_endogenous_focusing_candidate",
        "definition": "A pre-event field surface predicts localized source-specific consequence while controls are rejected.",
    },
    {
        "rung": "F5_probe_weakened_or_diagnostic_only_focusing",
        "definition": "The property survives when the original probe is weakened or demoted to readout.",
    },
    {
        "rung": "F6_recurrent_native_focusing",
        "definition": "The regime repeatedly regenerates the focusing precondition without the original probe.",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50C local source-specific focusing boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step50c_local_source_specific_focusing_boundary_classifier")
    parser.add_argument("--source-50a-summary", type=Path, default=SOURCE_50A_SUMMARY)
    parser.add_argument("--source-50b-summary", type=Path, default=SOURCE_50B_SUMMARY)
    parser.add_argument("--source-49zp-summary", type=Path, default=SOURCE_49ZP_SUMMARY)
    parser.add_argument("--source-49zq-summary", type=Path, default=SOURCE_49ZQ_SUMMARY)
    parser.add_argument("--source-49zz-summary", type=Path, default=SOURCE_49ZZ_SUMMARY)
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


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out


def _range(values: list[float]) -> list[float | None]:
    return [min(values), max(values)] if values else [None, None]


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _mechanism(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("mechanism_readback") or {}


def _candidate_feature_audit(summary_50b: dict[str, Any]) -> dict[str, Any]:
    selected = summary_50b.get("selected_candidates") or []
    rows = summary_50b.get("classified_rows") or []
    outcomes_by_key = {
        (
            str(row.get("selection_role")),
            str(row.get("load_id")),
            int(row.get("seed") or 0),
            int(row.get("split_step") or 0),
        ): row
        for row in rows
    }
    records = []
    for candidate in selected:
        key = (
            str(candidate.get("selection_role")),
            str(candidate.get("load_id")),
            int(candidate.get("seed") or 0),
            int(candidate.get("prepare_step") or 0),
        )
        outcome = outcomes_by_key.get(key) or {}
        records.append(
            {
                "selection_role": candidate.get("selection_role"),
                "load_id": candidate.get("load_id"),
                "seed": int(candidate.get("seed") or 0),
                "prepare_step": int(candidate.get("prepare_step") or 0),
                "surface_score": _finite(candidate.get("step50b_surface_score")),
                "selector_score": _finite(candidate.get("selector_score")),
                "selector_class": candidate.get("selector_class"),
                "pre_polarity_max": _finite(
                    ((candidate.get("pre_polarity_digest") or {}).get("magnitude") or {}).get("max")
                ),
                "neck_distance_px": _finite((candidate.get("neck_metric") or {}).get("neck_distance_px")),
                "lobe_separation_px": _finite((candidate.get("neck_metric") or {}).get("lobe_separation_px")),
                "signed_balance": _finite((candidate.get("neck_metric") or {}).get("signed_balance")),
                "outcome_shape_class": outcome.get("shape_class"),
                "outcome_max_abs_delta_C": _finite(outcome.get("max_abs_delta_C")),
                "outcome_split_radius_l1_fraction": _finite(outcome.get("split_radius_l1_fraction")),
                "outcome_body_radius_l1_fraction": _finite(outcome.get("body_radius_l1_fraction")),
            }
        )
    grouped: dict[str, list[dict[str, Any]]] = {}
    for record in records:
        grouped.setdefault(str(record["selection_role"]), []).append(record)
    summary: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        summary[role] = {
            "row_count": len(items),
            "surface_score_range": _range([_finite(item.get("surface_score")) for item in items]),
            "pre_polarity_max_range": _range([_finite(item.get("pre_polarity_max")) for item in items]),
            "neck_distance_px_range": _range([_finite(item.get("neck_distance_px")) for item in items]),
            "lobe_separation_px_range": _range([_finite(item.get("lobe_separation_px")) for item in items]),
            "signed_balance_range": _range([_finite(item.get("signed_balance")) for item in items]),
            "outcome_max_abs_delta_C_range": _range([_finite(item.get("outcome_max_abs_delta_C")) for item in items]),
            "outcome_split_radius_l1_fraction_range": _range(
                [_finite(item.get("outcome_split_radius_l1_fraction")) for item in items]
            ),
            "outcome_shape_counts": dict(sorted(Counter(str(item.get("outcome_shape_class")) for item in items).items())),
        }
    return {"records": records, "summary_by_role": summary}


def _classification(
    *,
    summary_50a: dict[str, Any],
    summary_50b: dict[str, Any],
    summary_49zp: dict[str, Any],
    summary_49zq: dict[str, Any],
    summary_49zz: dict[str, Any],
) -> dict[str, Any]:
    post_50b = _post(summary_50b)
    post_49zp = _post(summary_49zp)
    mech_49zq = _mechanism(summary_49zq)
    post_49zz = _post(summary_49zz)
    source_split = int(post_50b.get("source_split_local_rows") or 0)
    control_split = int(post_50b.get("control_split_local_rows") or 0)
    source_delta = int(post_50b.get("source_field_delta_rows") or 0)
    control_delta = int(post_50b.get("control_field_delta_rows") or 0)
    source_rows = int(post_50b.get("source_rows") or 0)
    control_rows = int(post_50b.get("control_rows") or 0)
    controls_rejected = bool(post_50b.get("controls_rejected_or_clearly_weaker"))
    probe_source_pairs = int(post_49zp.get("source_local_pair_delta_rows") or 0)
    probe_control_pairs = int(post_49zp.get("control_local_pair_rows") or 0)

    current_internal = "event_to_C_coupling_without_local_source_specific_focusing"
    if source_split and controls_rejected:
        current_internal = "endogenous_focusing_boundary_candidate"
    elif source_delta or control_delta:
        current_internal = "event_to_C_coupling_without_local_source_specific_focusing"

    return {
        "verdict": "step50c_local_source_specific_focusing_boundary_absent_non_promoting"
        if current_internal == "event_to_C_coupling_without_local_source_specific_focusing"
        else "step50c_endogenous_focusing_boundary_candidate_non_promoting",
        "overall_class": current_internal,
        "native_boundary_status": "not_observed"
        if current_internal == "event_to_C_coupling_without_local_source_specific_focusing"
        else "candidate_observed",
        "highest_internal_focusing_rung": "F2_event_to_C_consequence_without_focusing"
        if current_internal == "event_to_C_coupling_without_local_source_specific_focusing"
        else "F4_endogenous_focusing_candidate",
        "highest_external_probe_rung": "F3_externally_supplied_local_focusing"
        if probe_source_pairs > 0
        else "F2_event_to_C_consequence_without_focusing",
        "step49_probe_boundary_class": "externally_supplied_boundary_reveals_capacity",
        "step50_boundary_class": current_internal,
        "source_field_delta_rows": source_delta,
        "source_rows": source_rows,
        "control_field_delta_rows": control_delta,
        "control_rows": control_rows,
        "source_split_local_rows": source_split,
        "control_split_local_rows": control_split,
        "controls_rejected_or_clearly_weaker": controls_rejected,
        "source_max_abs_delta_C": post_50b.get("source_max_abs_delta_C"),
        "control_max_abs_delta_C": post_50b.get("control_max_abs_delta_C"),
        "probe_source_local_pair_rows": probe_source_pairs,
        "probe_control_local_pair_rows": probe_control_pairs,
        "probe_mechanism_class": mech_49zq.get("mechanism_class"),
        "baseline_49zz_shape_class": post_49zz.get("overall_class"),
        "source_50a_missing_object": _post(summary_50a).get("missing_native_object"),
        "why_boundary_not_generated": [
            "50B produced matched C deltas in source and control rows, so event-to-C coupling is not the missing part.",
            "50B produced 0 source split-local rows and 0 control split-local rows, so consequence was not spatially focused.",
            "50B controls were not rejected; one control produced a much stronger broad C delta than all source rows.",
            "49ZP/49ZQ show local pair-like response only when locality/support/amplitude are externally supplied by the probe ladder.",
        ],
    }


def _naturalization_test_contract() -> dict[str, Any]:
    return {
        "method": [
            "Name the supplied function.",
            "Look for endogenous pre-event proxies of that function.",
            "Test whether those proxies select consequences.",
            "Withdraw or weaken the supplied layer.",
            "Demand active/local/premature controls.",
            "Demand recurrence or availability before any stronger claim.",
        ],
        "self_generated_boundary_requirements": [
            "pre-event surface exists before intervention",
            "surface is source-specific or control-weak",
            "surface predicts split-local C consequence",
            "consequence survives with probe removed, weakened, or demoted to diagnostic",
            "active/local/premature controls do not express the same consequence",
        ],
        "step49_difference": "Step 49 asked a bounded external question by supplying locality/support/amplitude. Step 50 asks whether the system forms the question-asking boundary internally.",
        "older_search_difference": "Older search tuned toward a final class. Step 50 decomposes the missing function and tests whether an observed precondition performs that function.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50C - Local Source-Specific Focusing Boundary Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Native boundary status: `{post['native_boundary_status']}`",
        f"- Highest internal focusing rung: `{post['highest_internal_focusing_rung']}`",
        f"- Highest external probe rung: `{post['highest_external_probe_rung']}`",
        "",
        "## Result",
        "",
        f"- Source field-delta rows: {post['source_field_delta_rows']} / {post['source_rows']}",
        f"- Control field-delta rows: {post['control_field_delta_rows']} / {post['control_rows']}",
        f"- Source split-local rows: {post['source_split_local_rows']} / {post['source_rows']}",
        f"- Control split-local rows: {post['control_split_local_rows']} / {post['control_rows']}",
        f"- Source max C delta: {post['source_max_abs_delta_C']}",
        f"- Control max C delta: {post['control_max_abs_delta_C']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
        "## Boundary",
        "",
        "50C is analysis-only. It promotes no native RC, reproduction, identity, abundance, basin, learning, collapse, or agency claim.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_50a = _load_json(args.source_50a_summary)
    summary_50b = _load_json(args.source_50b_summary)
    summary_49zp = _load_json(args.source_49zp_summary)
    summary_49zq = _load_json(args.source_49zq_summary)
    summary_49zz = _load_json(args.source_49zz_summary)

    feature_audit = _candidate_feature_audit(summary_50b)
    post = _classification(
        summary_50a=summary_50a,
        summary_50b=summary_50b,
        summary_49zp=summary_49zp,
        summary_49zq=summary_49zq,
        summary_49zz=summary_49zz,
    )
    checks = {
        "source_50a_loaded": summary_50a.get("verdict") == "step50a_probe_function_decomposition_completed_non_promoting",
        "source_50b_loaded": summary_50b.get("verdict") == "step50b_candidate_surface_broad_coupling_non_promoting",
        "source_49zp_probe_capacity_loaded": bool(_post(summary_49zp).get("source_local_pair_delta_rows")),
        "source_49zq_mechanism_loaded": bool(_mechanism(summary_49zq).get("mechanism_class")),
        "source_49zz_baseline_loaded": bool(_post(summary_49zz).get("overall_class")),
        "50b_event_to_C_consequence_present": int(post["source_field_delta_rows"]) + int(post["control_field_delta_rows"]) > 0,
        "50b_source_split_local_absent": int(post["source_split_local_rows"]) == 0,
        "50b_controls_not_rejected": not bool(post["controls_rejected_or_clearly_weaker"]),
        "analysis_only_no_cuda": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50C classifies the post-50B boundary. The system can reach event-to-C consequence when fixed existing "
        "split feedback supplies the coupling function, but the consequence is not locally focused and is not "
        "source-specific. Step 49 showed that local source-specific response can be revealed when the observer "
        "supplies locality, support, amplitude, and contrast. Step 50 has not yet shown that the field generates "
        "that focusing boundary for itself."
    )
    next_step = (
        "Step 50D should be a pre-event focusing-surface proxy inventory or design step. It should search for "
        "natural field features that are source-specific before coupling: bounded local amplitude, local polarity "
        "balance, split-neighborhood concentration, carrier/body contrast, and control rejection. Do not tune "
        "split-feedback strength until such a focusing proxy exists."
    )
    summary = {
        "schema_name": "P30Step50CLocalSourceSpecificFocusingBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50C",
        "phase_status": "completed_local_source_specific_focusing_boundary_classification"
        if check_pass == len(checks)
        else "incomplete_local_source_specific_focusing_boundary_classification",
        "promotion_status": "non_promoting_analysis_only_boundary_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50a_summary": _rel(args.source_50a_summary),
            "source_50b_summary": _rel(args.source_50b_summary),
            "source_49zp_summary": _rel(args.source_49zp_summary),
            "source_49zq_summary": _rel(args.source_49zq_summary),
            "source_49zz_summary": _rel(args.source_49zz_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "focusing_ladder": FOCUSING_LADDER,
        "candidate_feature_audit": feature_audit,
        "naturalization_test_contract": _naturalization_test_contract(),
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
    _write_json(ladder_path, {"schema_name": "P30Step50CFocusingBoundaryLadder", "classes": CLASSES, "rungs": FOCUSING_LADDER})
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "highest_internal_focusing_rung": post["highest_internal_focusing_rung"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
