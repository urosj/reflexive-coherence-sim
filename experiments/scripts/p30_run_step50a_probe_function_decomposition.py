#!/usr/bin/env python3
"""P30 Step 50A: decompose the functions supplied by Step 49 probes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
ACTIVE_P30_ROOT = ROOT / "outputs/p30"
OUT_ROOT = ROOT / "outputs/p30/step50a-probe-function-decomposition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50a_probe_function_decomposition_summary_v1.json"


SOURCES = {
    "49ZP": {
        "step_dir": "step49zp-local-c-polarity-probe-validation-v1",
        "summary_name": "p30_step49zp_local_c_polarity_probe_validation_summary.json",
        "role": "probe_only_local_C_polarity_expressivity",
    },
    "49ZQ": {
        "step_dir": "step49zq-probe-mechanism-readback-classifier-v1",
        "summary_name": "p30_step49zq_probe_mechanism_readback_classifier_summary.json",
        "role": "probe_mechanism_readback",
    },
    "49ZR": {
        "step_dir": "step49zr-probe-withdrawal-ladder-v1",
        "summary_name": "p30_step49zr_probe_withdrawal_ladder_summary.json",
        "role": "probe_amplitude_withdrawal",
    },
    "49ZS": {
        "step_dir": "step49zs-amplitude-threshold-ablation-v1",
        "summary_name": "p30_step49zs_amplitude_threshold_ablation_summary.json",
        "role": "probe_amplitude_threshold_ablation",
    },
    "49ZT": {
        "step_dir": "step49zt-support-withdrawal-at-threshold-v1",
        "summary_name": "p30_step49zt_support_withdrawal_at_threshold_summary.json",
        "role": "probe_support_withdrawal",
    },
    "49ZU": {
        "step_dir": "step49zu-trace-probe-at-radius8-v1",
        "summary_name": "p30_step49zu_trace_probe_at_radius8_summary.json",
        "role": "trace_probe_survivability",
    },
    "49ZV": {
        "step_dir": "step49zv-probe-ladder-closure-evidence-sufficiency-v1",
        "summary_name": "p30_step49zv_probe_ladder_closure_evidence_sufficiency_summary.json",
        "role": "probe_ladder_closure",
    },
    "49ZX": {
        "step_dir": "step49zx-no-probe-natural-susceptibility-geometry-pilot-v1",
        "summary_name": "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_summary.json",
        "role": "no_probe_natural_precondition_boundary",
    },
    "49ZY": {
        "step_dir": "step49zy-non-probe-pde-coupled-consequence-test-v1",
        "summary_name": "p30_step49zy_non_probe_pde_coupled_consequence_test_summary.json",
        "role": "existing_non_probe_split_feedback_consequence",
    },
    "49ZZ": {
        "step_dir": "step49zz-coupled-c-delta-geometry-classifier-v1",
        "summary_name": "p30_step49zz_coupled_c_delta_geometry_classifier_summary.json",
        "role": "coupled_C_delta_shape_classifier",
    },
}


INTRO = """\
Step 50A starts the Naturalization of Probed Capacity arc.

Step 49 showed that the local C/polarity probe can reveal a real substrate
susceptibility, while 49ZX/49ZY/49ZZ showed the naturalization boundary:
no-probe split telemetry can occur without C-field consequence; existing
non-probe split feedback can create consequence, but the result is broad and
control-competitive.

50A does not run CUDA. It decomposes what the probe and coupling layers were
actually supplying, then translates those supplied functions into endogenous
preconditions for Step 50B. The goal is not to improve the probe. The goal is
to ask which missing functions would have to become native regime structure.
"""


CLASSES = [
    {
        "class_id": "step50a_probe_function_decomposition",
        "definition": "Analysis-only decomposition of Step 49 probe/coupling support functions.",
        "introduced_by": "P30 Step 50A",
        "promotion_allowed": False,
    },
    {
        "class_id": "probe_function_decomposition_identifies_missing_endogenous_coupling_surface",
        "definition": "The decomposition identifies event-to-C consequence, locality, polarity, support, and control-rejection functions that must be supplied endogenously for naturalization.",
        "introduced_by": "P30 Step 50A",
        "promotion_allowed": False,
    },
    {
        "class_id": "N1_probe_weakened_expression_without_native_consequence",
        "definition": "Probe-exposed expression survives weakened local C/polarity support, but removal or non-probe substitution does not yet yield native source-specific local consequence.",
        "introduced_by": "P30 Step 50A",
        "promotion_allowed": False,
    },
    {
        "class_id": "C1_no_probe_event_telemetry_only",
        "definition": "No-probe prepare/execute telemetry is reachable but matched post-event C-field consequence is absent.",
        "introduced_by": "P30 Step 50A",
        "promotion_allowed": False,
    },
    {
        "class_id": "C2_coupled_consequence_control_competitive",
        "definition": "A non-probe coupling layer creates post-event C consequence, but source/control specificity and split-local polarity are not established.",
        "introduced_by": "P30 Step 50A",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Decompose P30 Step 49 probe functions for Step 50 naturalization.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step50a_probe_function_decomposition")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _logical_path(step_id: str) -> str:
    source = SOURCES[step_id]
    return f"outputs/p30/{source['step_dir']}/{source['summary_name']}"


def _resolve_source(step_id: str) -> tuple[Path, dict[str, Any]]:
    source = SOURCES[step_id]
    active = ACTIVE_P30_ROOT / source["step_dir"] / source["summary_name"]
    if active.exists():
        return active, {
            "logical_path": _logical_path(step_id),
            "role": source["role"],
            "resolved_from": "active_outputs",
        }
    raise FileNotFoundError(f"Missing source summary for {step_id}: {_logical_path(step_id)}")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _closure(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("closure_classification") or {}


def _mechanism(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("mechanism_readback") or {}


def _weakest(summary: dict[str, Any]) -> dict[str, Any]:
    return _post(summary).get("weakest_surviving_variant") or {}


def _non_promoting(summary: dict[str, Any]) -> bool:
    return "non_promoting" in str(summary.get("promotion_status") or "")


def _source_capsules(summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    zq = _mechanism(summaries["49ZQ"])
    zv = _closure(summaries["49ZV"])
    capsules = [
        {
            "step_id": "49ZP",
            "observation_class": _post(summaries["49ZP"]).get("observed_geometry_class"),
            "key_counts": {
                "source_local_pair_delta_rows": _post(summaries["49ZP"]).get("source_local_pair_delta_rows"),
                "control_field_delta_rows": _post(summaries["49ZP"]).get("control_field_delta_rows"),
                "source_field_delta_rows": _post(summaries["49ZP"]).get("source_field_delta_rows"),
            },
            "decomposition_role": "explicit local C/polarity support can elicit local pair-like source response, but only with probe authority.",
        },
        {
            "step_id": "49ZQ",
            "observation_class": zq.get("mechanism_class"),
            "key_counts": {
                "source_checkpoint_proxy_rows": zq.get("source_checkpoint_proxy_rows"),
                "source_local_pair_rows": zq.get("source_local_pair_rows"),
                "control_local_pair_rows": zq.get("control_local_pair_rows"),
                "same_support_control_not_pair": zq.get("same_support_control_not_pair"),
            },
            "decomposition_role": "response depends on source-state susceptibility, not support placement alone.",
        },
        {
            "step_id": "49ZR",
            "observation_class": _post(summaries["49ZR"]).get("overall_class"),
            "key_counts": {
                "variant_count": _post(summaries["49ZR"]).get("variant_count"),
                "surviving_variant_count": _post(summaries["49ZR"]).get("surviving_variant_count"),
                "weakest_surviving_max_delta_C": _weakest(summaries["49ZR"]).get("max_delta_C"),
            },
            "decomposition_role": "local pair-like response has a probe-amplitude condition.",
        },
        {
            "step_id": "49ZS",
            "observation_class": _post(summaries["49ZS"]).get("overall_class"),
            "key_counts": {
                "surviving_variant_count": _post(summaries["49ZS"]).get("surviving_variant_count"),
                "weakest_full_survival_max_delta_C": _weakest(summaries["49ZS"]).get("max_delta_C"),
            },
            "decomposition_role": "amplitude threshold is bracketed near the lower live bridge under full support.",
        },
        {
            "step_id": "49ZT",
            "observation_class": _post(summaries["49ZT"]).get("overall_class"),
            "key_counts": {
                "surviving_variant_count": _post(summaries["49ZT"]).get("surviving_variant_count"),
                "weakest_surviving_support_radius_px": _weakest(summaries["49ZT"]).get("support_radius_px"),
                "weakest_surviving_sigma_px": _weakest(summaries["49ZT"]).get("sigma_px"),
            },
            "decomposition_role": "local pair-like response also has a spatial support footprint condition.",
        },
        {
            "step_id": "49ZU",
            "observation_class": _post(summaries["49ZU"]).get("overall_class"),
            "key_counts": {
                "surviving_variant_count": _post(summaries["49ZU"]).get("surviving_variant_count"),
                "weakest_trace_max_delta_C": _weakest(summaries["49ZU"]).get("max_delta_C"),
                "support_radius_px": _weakest(summaries["49ZU"]).get("support_radius_px"),
                "sigma_px": _weakest(summaries["49ZU"]).get("sigma_px"),
            },
            "decomposition_role": "support-conditioned trace probing survives weaker amplitude, so amplitude and support are coupled axes.",
        },
        {
            "step_id": "49ZV",
            "observation_class": zv.get("overall_class"),
            "key_counts": {
                "evidence_sufficiency": zv.get("evidence_sufficiency"),
                "closure_decision": zv.get("closure_decision"),
                "further_numeric_pivot_value": zv.get("further_numeric_pivot_value"),
            },
            "decomposition_role": "probe ladder is sufficient for a probe-exposed class, not for native expression.",
        },
        {
            "step_id": "49ZX",
            "observation_class": _post(summaries["49ZX"]).get("overall_class"),
            "key_counts": {
                "precondition_selector_rows": _post(summaries["49ZX"]).get("precondition_selector_rows"),
                "execute_reached_rows": _post(summaries["49ZX"]).get("execute_reached_rows"),
                "no_probe_field_delta_rows": _post(summaries["49ZX"]).get("no_probe_field_delta_rows"),
                "no_probe_field_delta_available_rows": _post(summaries["49ZX"]).get("no_probe_field_delta_available_rows"),
            },
            "decomposition_role": "natural prepare/execute telemetry is reachable, but no C consequence appears without coupling.",
        },
        {
            "step_id": "49ZY",
            "observation_class": _post(summaries["49ZY"]).get("overall_class"),
            "key_counts": {
                "feedback_core_rows": _post(summaries["49ZY"]).get("feedback_core_rows"),
                "field_delta_rows": _post(summaries["49ZY"]).get("field_delta_rows"),
                "source_field_delta_rows": _post(summaries["49ZY"]).get("source_field_delta_rows"),
                "control_field_delta_rows": _post(summaries["49ZY"]).get("control_field_delta_rows"),
                "specificity_class": _post(summaries["49ZY"]).get("specificity_class"),
            },
            "decomposition_role": "existing non-probe split feedback supplies event-to-C consequence, but not source specificity.",
        },
        {
            "step_id": "49ZZ",
            "observation_class": _post(summaries["49ZZ"]).get("overall_class"),
            "key_counts": {
                "shape_specificity_class": _post(summaries["49ZZ"]).get("shape_specificity_class"),
                "amplitude_specificity_class": _post(summaries["49ZZ"]).get("amplitude_specificity_class"),
                "source_max_abs_delta_C": _post(summaries["49ZZ"]).get("source_max_abs_delta_C"),
                "control_max_abs_delta_C": _post(summaries["49ZZ"]).get("control_max_abs_delta_C"),
            },
            "decomposition_role": "the non-probe coupled C delta is broad signed body/distributed response, not split-local source-specific polarity.",
        },
    ]
    return capsules


def _function_decomposition(summaries: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "function_class": "event_to_C_consequence_coupling",
            "supplied_by": ["existing_non_probe_split_feedback_layer_49ZY"],
            "not_supplied_by": ["no_probe_execute_49ZX"],
            "evidence": {
                "49ZX_no_probe_field_delta_rows": _post(summaries["49ZX"]).get("no_probe_field_delta_rows"),
                "49ZX_no_probe_field_delta_available_rows": _post(summaries["49ZX"]).get("no_probe_field_delta_available_rows"),
                "49ZY_field_delta_rows": _post(summaries["49ZY"]).get("field_delta_rows"),
                "49ZY_feedback_core_rows": _post(summaries["49ZY"]).get("feedback_core_rows"),
            },
            "status": "externally_or_policy_supplied_not_native",
            "endogenous_precondition_needed": "a pre-event field surface where ordinary or declared non-probe dynamics turn the event into measurable local C consequence without explicit local probe support.",
        },
        {
            "function_class": "split_neighborhood_localization",
            "supplied_by": ["local_C_polarity_probe_49ZP_to_49ZU"],
            "not_supplied_by": ["existing_split_feedback_49ZZ"],
            "evidence": {
                "49ZP_source_local_pair_delta_rows": _post(summaries["49ZP"]).get("source_local_pair_delta_rows"),
                "49ZZ_source_shape_counts": _post(summaries["49ZZ"]).get("source_shape_class_counts"),
                "49ZZ_control_shape_counts": _post(summaries["49ZZ"]).get("control_shape_class_counts"),
            },
            "status": "probe_supplied_or_absent_in_non_probe_feedback",
            "endogenous_precondition_needed": "split-local field tension or support geometry that concentrates post-event C change near the event surface rather than at body scale.",
        },
        {
            "function_class": "signed_polarity_balance",
            "supplied_by": ["local_C_polarity_probe_49ZP_to_49ZU", "generic_split_feedback_49ZZ"],
            "not_supplied_by": ["no_probe_execute_49ZX"],
            "evidence": {
                "49ZZ_source_sign_counts": (
                    (_post(summaries["49ZZ"]).get("role_summary") or {})
                    .get("non_resolved_neck_selector_candidate", {})
                    .get("sign_class_counts")
                ),
                "49ZZ_control_sign_counts": (
                    (_post(summaries["49ZZ"]).get("role_summary") or {})
                    .get("pre_mature_unresolved_control", {})
                    .get("sign_class_counts")
                ),
                "49ZQ_mechanism_class": _mechanism(summaries["49ZQ"]).get("mechanism_class"),
            },
            "status": "available_under_probe_or_generic_broad_coupling",
            "endogenous_precondition_needed": "a signed local polarity relation already present in the selected source state, not merely a broad signed body response after feedback.",
        },
        {
            "function_class": "source_specific_support_contrast",
            "supplied_by": ["probe_ladder_49ZQ_to_49ZU"],
            "not_supplied_by": ["existing_split_feedback_49ZY_49ZZ"],
            "evidence": {
                "49ZQ_source_pair_rate": _mechanism(summaries["49ZQ"]).get("source_pair_rate"),
                "49ZQ_control_pair_rate": _mechanism(summaries["49ZQ"]).get("control_pair_rate"),
                "49ZY_specificity_class": _post(summaries["49ZY"]).get("specificity_class"),
                "49ZZ_amplitude_specificity_class": _post(summaries["49ZZ"]).get("amplitude_specificity_class"),
            },
            "status": "probe_ladder_supported_not_native",
            "endogenous_precondition_needed": "source/control contrast in the natural field before intervention, so active or premature controls do not express the same consequence.",
        },
        {
            "function_class": "amplitude_windowing",
            "supplied_by": ["explicit_probe_delta_bounds_49ZR_49ZS_49ZU"],
            "not_supplied_by": ["no_probe_execute_49ZX"],
            "evidence": {
                "49ZR_weakest_surviving_max_delta_C": _weakest(summaries["49ZR"]).get("max_delta_C"),
                "49ZS_weakest_surviving_max_delta_C": _weakest(summaries["49ZS"]).get("max_delta_C"),
                "49ZU_weakest_trace_max_delta_C": _weakest(summaries["49ZU"]).get("max_delta_C"),
            },
            "status": "probe_threshold_function",
            "endogenous_precondition_needed": "ordinary field amplitudes or gradients that naturally fall into the response window without observer-specified C injection.",
        },
        {
            "function_class": "phase_or_timing_selection",
            "supplied_by": ["no_probe_prepare_selection_49ZX", "probe_source_susceptibility_readback_49ZQ"],
            "not_supplied_by": ["premature_controls_as_pair_response"],
            "evidence": {
                "49ZX_precondition_selector_rows": _post(summaries["49ZX"]).get("precondition_selector_rows"),
                "49ZX_execute_reached_rows": _post(summaries["49ZX"]).get("execute_reached_rows"),
                "49ZQ_source_checkpoint_rate": _mechanism(summaries["49ZQ"]).get("source_checkpoint_rate"),
                "49ZQ_control_checkpoint_rate": _mechanism(summaries["49ZQ"]).get("control_checkpoint_rate"),
            },
            "status": "precondition_selector_available_without_consequence",
            "endogenous_precondition_needed": "mature source phases that are not only split-eligible, but also consequence-eligible under no-probe or reduced-support dynamics.",
        },
        {
            "function_class": "carrier_body_coupling",
            "supplied_by": ["existing_split_feedback_49ZZ"],
            "not_supplied_by": ["local_split_specific_consequence"],
            "evidence": {
                "49ZZ_source_shape_counts": _post(summaries["49ZZ"]).get("source_shape_class_counts"),
                "49ZZ_control_shape_counts": _post(summaries["49ZZ"]).get("control_shape_class_counts"),
                "49ZZ_source_min_body_radius_l1_fraction": _post(summaries["49ZZ"]).get("source_min_body_radius_l1_fraction"),
                "49ZZ_control_min_body_radius_l1_fraction": _post(summaries["49ZZ"]).get("control_min_body_radius_l1_fraction"),
            },
            "status": "generic_body_scale_coupling_not_source_specific",
            "endogenous_precondition_needed": "carrier-body coupling that remains useful only if it can be constrained into a source-specific local consequence rather than generic body-scale modulation.",
        },
        {
            "function_class": "control_rejection",
            "supplied_by": ["trace_probe_source_susceptibility_ladder_49ZQ_to_49ZU"],
            "not_supplied_by": ["existing_split_feedback_49ZY_49ZZ"],
            "evidence": {
                "49ZQ_same_support_control_not_pair": _mechanism(summaries["49ZQ"]).get("same_support_control_not_pair"),
                "49ZU_weakest_control_local_pair_rows": _weakest(summaries["49ZU"]).get("control_local_pair_rows"),
                "49ZY_control_field_delta_rows": _post(summaries["49ZY"]).get("control_field_delta_rows"),
                "49ZZ_control_max_abs_delta_C": _post(summaries["49ZZ"]).get("control_max_abs_delta_C"),
            },
            "status": "achieved_only_inside_probe_ladder",
            "endogenous_precondition_needed": "a natural source-specific selector that rejects premature and active controls before consequence is counted.",
        },
    ]


def _naturalization_classification(summaries: dict[str, dict[str, Any]]) -> dict[str, Any]:
    zx = _post(summaries["49ZX"])
    zy = _post(summaries["49ZY"])
    zz = _post(summaries["49ZZ"])
    zv = _closure(summaries["49ZV"])
    return {
        "overall_class": "probe_function_decomposition_identifies_missing_endogenous_coupling_surface",
        "naturalization_ladder_class": "N1_probe_weakened_expression_without_native_consequence",
        "local_consequence_boundary": "C1_no_probe_event_telemetry_only",
        "coupled_consequence_boundary": "C2_coupled_consequence_control_competitive",
        "evidence_sufficiency": zv.get("evidence_sufficiency"),
        "probe_ladder_closure_class": zv.get("overall_class"),
        "no_probe_boundary_class": zx.get("overall_class"),
        "non_probe_coupled_boundary_class": zy.get("overall_class"),
        "coupled_delta_shape_class": zz.get("overall_class"),
        "missing_native_object": "endogenous_coupling_surface",
        "why_not_native": [
            "no-probe execute telemetry produced zero matched C-field delta in 49ZX",
            "existing split feedback produced C deltas but controls were competitive in 49ZY",
            "49ZZ classified the non-probe C delta as broad body/distributed response with source/control overlap",
            "49ZP-49ZU source local-pair response required explicit probe authority and supplied amplitude/support functions from outside the regime",
        ],
        "step50b_target": "search for natural or reduced-support regimes where the pre-event field supplies event-to-C consequence, split-localization, source/control contrast, and control rejection without using the local C/polarity probe as proof evidence.",
    }


def _checks(
    summaries: dict[str, dict[str, Any]],
    source_meta: dict[str, dict[str, Any]],
    summary_text_preview: str,
) -> dict[str, bool]:
    zx = _post(summaries["49ZX"])
    zy = _post(summaries["49ZY"])
    zz = _post(summaries["49ZZ"])
    zv = _closure(summaries["49ZV"])
    return {
        "all_required_sources_loaded": set(summaries) == set(SOURCES),
        "all_sources_resolved_through_outputs_contract": all(
            meta.get("resolved_from") == "active_outputs"
            and str(meta.get("logical_path", "")).startswith("outputs/p30/")
            for meta in source_meta.values()
        ),
        "probe_ladder_closure_available": zv.get("verdict")
        == "step49zv_probe_ladder_sufficient_for_current_p30_property_non_promoting",
        "49zx_no_probe_zero_delta_boundary_confirmed": zx.get("no_probe_field_delta_rows") == 0
        and int(zx.get("no_probe_field_delta_available_rows") or 0) > 0,
        "49zy_coupled_delta_present_confirmed": int(zy.get("field_delta_rows") or 0) > 0,
        "49zy_controls_competitive_confirmed": zy.get("specificity_class") == "control_competitive_coupled_difference",
        "49zz_control_competitive_shape_confirmed": zz.get("overall_class")
        == "control_competitive_coupled_C_delta_geometry",
        "all_source_steps_non_promoting": all(_non_promoting(summary) for summary in summaries.values()),
        "no_cuda_for_step50a": True,
        "source_metadata_uses_logical_paths_only": "outputs/p30/" in summary_text_preview,
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50A - Probe Function Decomposition",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Naturalization ladder class: `{post['naturalization_ladder_class']}`",
        f"- No-probe boundary: `{post['local_consequence_boundary']}`",
        f"- Coupled boundary: `{post['coupled_consequence_boundary']}`",
        "",
        "## Decomposition",
        "",
    ]
    for item in summary["function_decomposition"]:
        lines.extend(
            [
                f"### {item['function_class']}",
                "",
                f"- Status: `{item['status']}`",
                f"- Supplied by: {', '.join(item['supplied_by'])}",
                f"- Not supplied by: {', '.join(item['not_supplied_by'])}",
                f"- Endogenous precondition needed: {item['endogenous_precondition_needed']}",
                "",
            ]
        )
    lines.extend(
        [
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
            "50A is analysis-only. It promotes no native RC, recurrent polarity generation, reproduction, identity, abundance, basin objecthood, learning, collapse, or agency claim.",
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    if out_root.exists() and not args.allow_overwrite:
        raise FileExistsError(f"{out_root} exists; pass --allow-overwrite to replace Step 50A artifacts")
    if out_root.exists():
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summaries: dict[str, dict[str, Any]] = {}
    source_meta: dict[str, dict[str, Any]] = {}
    for step_id in SOURCES:
        path, meta = _resolve_source(step_id)
        summaries[step_id] = _load_json(path)
        source_meta[step_id] = meta

    capsules = _source_capsules(summaries)
    decomposition = _function_decomposition(summaries)
    post = _naturalization_classification(summaries)
    interpretation = (
        "50A decomposes the Step 49 result into supplied functions instead of treating the probe as a failed prediction. "
        "The local C/polarity probe supplied localization, signed polarity, amplitude windowing, support footprint, and control-rejection conditions. "
        "The existing split-feedback layer supplied event-to-C consequence, but only as a broad, source/control-overlapping response. "
        "No-probe execution supplied mature event telemetry without C consequence. "
        "Therefore the naturalization target is an endogenous coupling surface: a regime condition that supplies event-to-C consequence and source-specific local structure without explicit probe support."
    )
    next_step = (
        "Step 50B should search or classify candidate endogenous coupling surfaces without using local_c_polarity_probe_v1 as proof evidence. "
        "The minimum useful gate is: no-probe or reduced-support precondition present; matched post-event C delta nonzero; delta more split-local/source-specific than 49ZZ; controls rejected or clearly weaker."
    )
    preview_payload = {
        "source_artifacts": source_meta,
        "post_result_classification": post,
        "function_decomposition": decomposition,
    }
    checks = _checks(summaries, source_meta, json.dumps(preview_payload, sort_keys=True))
    check_pass = sum(1 for value in checks.values() if value)
    verdict = (
        "step50a_probe_function_decomposition_completed_non_promoting"
        if check_pass == len(checks)
        else "step50a_probe_function_decomposition_incomplete_non_promoting"
    )
    phase_status = (
        "completed_probe_function_decomposition_analysis_only"
        if check_pass == len(checks)
        else "incomplete_probe_function_decomposition_analysis_only"
    )
    summary = {
        "schema_name": "P30Step50AProbeFunctionDecompositionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50A",
        "phase_status": phase_status,
        "promotion_status": "non_promoting_analysis_only_naturalization_bridge",
        "verdict": verdict,
        "intro": INTRO,
        "source_artifacts": source_meta,
        "source_evidence_capsules": capsules,
        "function_decomposition": decomposition,
        "post_result_classification": post,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "uses_outputs_contract_only": True,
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
    output_preview = json.dumps(summary, sort_keys=True)
    artifact_stem = args.artifact_stem
    summary_path = out_root / f"{artifact_stem}_summary.json"
    report_path = out_root / f"{artifact_stem}_summary.md"
    ladder_path = out_root / f"{artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_text(report_path, "")
    _write_report(report_path, summary)
    _write_json(ladder_path, {"schema_name": "P30Step50AClassificationLadder", "classes": CLASSES})
    _write_json(_repo(args.summary_config), summary)

    print(
        json.dumps(
            {
                "phase_status": phase_status,
                "checks": f"{check_pass}/{len(checks)}",
                "verdict": verdict,
                "overall_class": post["overall_class"],
                "naturalization_ladder_class": post["naturalization_ladder_class"],
                "summary": str(summary_path.relative_to(ROOT)),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
