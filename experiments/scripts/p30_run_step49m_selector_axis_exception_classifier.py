#!/usr/bin/env python3
"""P30 Step 49M: classify the missing selector axis inside Step 49L."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from typing import Any, Callable

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step49m-selector-axis-exception-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49m_selector_axis_exception_classifier_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49l-mature-low-delta-selector-validation-v1/"
    / "p30_step49l_classification_ladder_v30.json"
)
STEP49L_ROOT = ROOT / "outputs/p30/step49l-mature-low-delta-selector-validation-v1"
STEP49L_SUMMARY = STEP49L_ROOT / "p30_step49l_mature_low_delta_selector_validation_summary.json"
STEP49L_SELECTION = STEP49L_ROOT / "p30_step49l_mature_low_delta_selector_validation_selection_catalog.json"
STEP49L_POLARITY = (
    STEP49L_ROOT
    / "resolvable_polarity_probe/"
    / "p30_step49l_resolvable_polarity_probe_summary.json"
)
STEP49L_PAIR = (
    STEP49L_ROOT
    / "component_pair_classifier/"
    / "p30_step49l_component_pair_classifier_summary.json"
)


INTRO = """\
Step 49M is the first classifier after 49L's partial validation.

49K found a broad observed selector:

  mature phase + low feedback delta

49L validated that this selector is useful but incomplete:

  mature/low-delta rows were mostly pair-like
  one mature/low-delta row remained a resolved single-bipolar scar
  one high-delta pre-mature neck-proximal row became pair-like

49M does not ask whether 49L "failed." It asks what additional observed axis
splits the partial class. The classifier therefore compares:

  mature/low-delta pair-like rows
  the mature/low-delta single-bipolar exception
  the high-delta pre-mature pair-like exception
  ordinary pre-mature single-bipolar controls
  the external northcap50 mature pair-like member

The candidate axis is pre-split placement/geometry, especially whether the
split target is in a resolved neck-proximal extended polarity field or in a
non-resolved-neck mature low-delta field.

This remains Classification of Becoming. A useful result defines the next
selector class; it does not promote recurrent polarity generation, identity,
abundance, or basin objecthood.
"""


CLASSES = [
    {
        "class_id": "step49m_selector_axis_exception_classifier",
        "definition": "49M classifies the missing selector axis inside 49L's partial mature/low-delta selector validation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_mature_low_delta_non_resolved_neck_pair_selector_candidate",
        "definition": "Mature or external mature low-delta rows that are not resolved neck-proximal extended-polarity cases map to pair-like post-split geometry in 49L.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_resolved_neck_proximal_extended_polarity_scar_axis",
        "definition": "Rows with resolved neck-proximal extended pre-split polarity map to resolved single-bipolar scars rather than pair-like geometry in 49L.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_numeric_maturity_not_geometric_maturity",
        "definition": "Prepare step maturity alone is not enough because some numerically mature rows are observed through a pre-mature field slice or incompatible pre-split geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_pre_mature_high_delta_pair_texture_exception",
        "definition": "49L contains a high-delta pre-mature neck-proximal compact/unresolved row that becomes pair-like texture, so pair-like geometry is not exclusively mature/low-delta.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_pre_mature_high_mass_neck_distant_single_bipolar_default",
        "definition": "Ordinary pre-mature high-mass neck-distant controls map to resolved single-bipolar scars in 49L.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
    {
        "class_id": "step49m_no_recurrent_polarity_generation_yet",
        "definition": "49M is classification-only and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49M",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49M selector-axis exceptions after Step 49L.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49m_selector_axis_exception_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49l-summary", type=Path, default=STEP49L_SUMMARY)
    parser.add_argument("--step49l-selection", type=Path, default=STEP49L_SELECTION)
    parser.add_argument("--step49l-polarity-summary", type=Path, default=STEP49L_POLARITY)
    parser.add_argument("--step49l-pair-summary", type=Path, default=STEP49L_PAIR)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--neck-proximal-distance", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--compact-lobe-separation", type=float, default=2.0)
    parser.add_argument("--high-pre-field-max", type=float, default=1.0)
    parser.add_argument("--high-delta-threshold", type=float, default=1.0)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _safe(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    if not np.isfinite(out):
        return default
    return out


def _is_pair_like(label: str) -> bool:
    return label in {
        "resolved_local_pair_multiplicity_like",
        "local_pair_multiplicity_like",
        "component_pair_texture_without_resolved_transform",
    }


def _is_single_bipolar(label: str) -> bool:
    return label == "resolved_single_bipolar_scar"


def _delta_bucket(delta: float, args: argparse.Namespace) -> str:
    if delta < float(args.low_delta_threshold):
        return "low_delta"
    if delta >= float(args.high_delta_threshold):
        return "high_delta"
    return "moderate_delta"


def _phase_bucket(prepare_step: int, args: argparse.Namespace) -> str:
    return "mature_phase" if int(prepare_step) >= int(args.mature_step_threshold) else "pre_mature_phase"


def _field_phase_bucket(pre_field_step: int | None, args: argparse.Namespace) -> str:
    if pre_field_step is None:
        return "pre_field_unavailable"
    return "mature_pre_field" if int(pre_field_step) >= int(args.mature_step_threshold) else "pre_mature_pre_field"


def _load_role(role: str) -> str:
    if role == "external_shape_mature_control":
        return "external_mature"
    if "pre_mature" in role:
        return "pre_mature"
    return "mature_candidate"


def _row_key(load_id: str, seed: int, prepare_step: int) -> str:
    return f"{load_id}::seed{int(seed)}::step{int(prepare_step)}"


def _pair_by_row_id(pair_summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in pair_summary.get("row_classifications", [])}


def _polarity_by_row_id(polarity_summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {str(row["row_id"]): row for row in polarity_summary.get("row_classifications", [])}


def _resolved_neck_proximal_extended(row: dict[str, Any], args: argparse.Namespace) -> bool:
    return bool(
        row["neck_distance_px"] <= float(args.neck_proximal_distance)
        and row["neck_lobe_separation_px"] >= float(args.extended_lobe_separation)
    )


def _compact_or_unresolved_neck(row: dict[str, Any], args: argparse.Namespace) -> bool:
    return bool(
        row["neck_distance_px"] <= float(args.neck_proximal_distance)
        and row["neck_lobe_separation_px"] < float(args.extended_lobe_separation)
    )


def _neck_distant_or_edge(row: dict[str, Any], args: argparse.Namespace) -> bool:
    return bool(row["neck_distance_px"] > float(args.neck_proximal_distance))


def _observed_axis(row: dict[str, Any], args: argparse.Namespace) -> str:
    if _resolved_neck_proximal_extended(row, args):
        return "resolved_neck_proximal_extended_polarity_axis"
    if row["mature_or_external_mature"] and row["low_delta_observed"]:
        if _compact_or_unresolved_neck(row, args):
            return "mature_low_delta_compact_or_unresolved_neck_axis"
        if _neck_distant_or_edge(row, args):
            return "mature_low_delta_neck_distant_or_edge_axis"
    if row["numeric_phase_bucket"] == "pre_mature_phase":
        if row["peak_delta_magnitude_max"] >= float(args.high_delta_threshold) and _compact_or_unresolved_neck(row, args):
            return "pre_mature_high_delta_compact_pair_texture_exception_axis"
        if row["pre_magnitude_max"] >= float(args.high_pre_field_max) and _neck_distant_or_edge(row, args):
            return "pre_mature_high_mass_neck_distant_axis"
    return "selector_axis_unresolved"


def _load_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any], dict[str, Any]]:
    step49l = _load_json(_repo(args.step49l_summary))
    selection = _load_json(_repo(args.step49l_selection))
    polarity = _load_json(_repo(args.step49l_polarity_summary))
    pair = _load_json(_repo(args.step49l_pair_summary))
    selected_by_id = {str(row["candidate_id"]): row for row in selection["selected"]}
    polarity_rows = _polarity_by_row_id(polarity)
    pair_rows = _pair_by_row_id(pair)
    rows: list[dict[str, Any]] = []
    for outcome in step49l.get("outcome_rows", []):
        selected = selected_by_id[str(outcome["candidate_id"])]
        neck = selected.get("neck_metric") or {}
        pre = selected.get("pre_polarity_digest") or {}
        pre_mag = pre.get("magnitude") or {}
        principal = pre.get("principal_axis_projection") or {}
        source_sink = pre.get("divergence_source_sink") or {}
        record = selected.get("record") or {}
        polarity_row = polarity_rows.get(str(outcome["feedback_row_id"]), {})
        pair_row = pair_rows.get(str(outcome["feedback_row_id"]), {})
        label = str(outcome["observed_post_split_class"])
        prepare_step = int(outcome["prepare_step"])
        pre_field_step = selected.get("pre_field_step")
        pre_field_step_int = None if pre_field_step is None else int(pre_field_step)
        row = {
            "row_key": _row_key(str(outcome["load_id"]), int(outcome["seed"]), prepare_step),
            "candidate_id": outcome["candidate_id"],
            "feedback_row_id": outcome["feedback_row_id"],
            "load_id": outcome["load_id"],
            "seed": int(outcome["seed"]),
            "prepare_step": prepare_step,
            "pre_field_step": pre_field_step_int,
            "prepare_minus_pre_field_step": None if pre_field_step_int is None else prepare_step - pre_field_step_int,
            "selection_role": outcome["selection_role"],
            "load_role": _load_role(str(outcome["selection_role"])),
            "selection_reason": outcome["selection_reason"],
            "selector_class": selected.get("selector_class"),
            "selector_score": _safe(selected.get("selector_score")),
            "numeric_phase_bucket": _phase_bucket(prepare_step, args),
            "pre_field_phase_bucket": _field_phase_bucket(pre_field_step_int, args),
            "mature_or_external_mature": bool(
                prepare_step >= int(args.mature_step_threshold)
                or outcome["selection_role"] == "external_shape_mature_control"
            ),
            "low_delta_observed": bool(outcome["low_delta_observed"]),
            "delta_bucket": _delta_bucket(_safe(outcome["peak_delta_magnitude_max"]), args),
            "peak_delta_magnitude_max": _safe(outcome["peak_delta_magnitude_max"]),
            "observed_post_split_class": label,
            "pair_like_observed": bool(outcome["pair_like_observed"]),
            "single_bipolar_observed": _is_single_bipolar(label),
            "neck_distance_px": _safe(neck.get("neck_distance_px"), default=999.0),
            "neck_lobe_separation_px": _safe(neck.get("lobe_separation_px")),
            "neck_signed_balance": _safe(neck.get("signed_balance")),
            "neck_split_axis_alignment_abs": _safe(neck.get("split_axis_alignment_abs")),
            "neck_surface": neck.get("surface"),
            "pre_magnitude_max": _safe(pre_mag.get("max")),
            "pre_magnitude_mean": _safe(pre_mag.get("mean")),
            "pre_magnitude_l1": _safe(pre_mag.get("l1")),
            "pre_principal_split_alignment_abs": _safe(pre.get("principal_split_alignment_abs")),
            "pre_principal_lobe_separation_px": _safe(principal.get("lobe_separation_px")),
            "pre_principal_signed_balance": _safe(principal.get("signed_balance")),
            "pre_principal_positive_component_count": int(principal.get("positive_component_count") or 0),
            "pre_principal_negative_component_count": int(principal.get("negative_component_count") or 0),
            "pre_source_sink_lobe_separation_px": _safe(source_sink.get("lobe_separation_px")),
            "pre_source_sink_signed_balance": _safe(source_sink.get("signed_balance")),
            "pre_source_sink_positive_component_count": int(source_sink.get("positive_component_count") or 0),
            "pre_source_sink_negative_component_count": int(source_sink.get("negative_component_count") or 0),
            "daughter_separation_field_px": _safe(selected.get("daughter_separation_field_px")),
            "split_midpoint_field": selected.get("split_midpoint_field"),
            "candidate_xy_512": record.get("candidate_xy_512"),
            "support_bbox_512": record.get("support_bbox_512"),
            "mu_hat": _safe(record.get("mu_hat")),
            "sigma_hat": _safe(record.get("sigma_hat")),
            "daughter_distance_hat": _safe(record.get("daughter_distance_hat")),
            "step49b_polarity_metrics": polarity_row.get("metrics") or {},
            "step49c_pair_metrics": pair_row.get("metrics") or outcome.get("pair_metrics") or {},
            "assigned_pair_classes": outcome.get("assigned_pair_classes") or [],
        }
        row["resolved_neck_proximal_extended"] = _resolved_neck_proximal_extended(row, args)
        row["compact_or_unresolved_neck"] = _compact_or_unresolved_neck(row, args)
        row["neck_distant_or_edge"] = _neck_distant_or_edge(row, args)
        row["observed_selector_axis"] = _observed_axis(row, args)
        rows.append(row)
    rows.sort(key=lambda item: (str(item["load_id"]), int(item["seed"]), int(item["prepare_step"])))
    return rows, step49l, polarity, pair


def _evaluate_rule(
    rows: list[dict[str, Any]],
    *,
    rule_id: str,
    definition: str,
    predicate: Callable[[dict[str, Any]], bool],
) -> dict[str, Any]:
    selected = [row for row in rows if predicate(row)]
    pair = sum(1 for row in selected if row["pair_like_observed"])
    scar = sum(1 for row in selected if row["single_bipolar_observed"])
    total_pair = sum(1 for row in rows if row["pair_like_observed"])
    total_scar = sum(1 for row in rows if row["single_bipolar_observed"])
    return {
        "rule_id": rule_id,
        "definition": definition,
        "selected_rows": len(selected),
        "pair_like_rows": pair,
        "single_bipolar_rows": scar,
        "precision_for_pair_like": None if not selected else pair / len(selected),
        "precision_for_single_bipolar": None if not selected else scar / len(selected),
        "recall_over_pair_like_rows": None if total_pair == 0 else pair / total_pair,
        "recall_over_single_bipolar_rows": None if total_scar == 0 else scar / total_scar,
        "selected_row_keys": [row["row_key"] for row in selected],
    }


def _aggregate_by(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get(key))].append(row)
    out: dict[str, Any] = {}
    for value, items in sorted(grouped.items()):
        out[value] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if row["pair_like_observed"]),
            "single_bipolar_rows": sum(1 for row in items if row["single_bipolar_observed"]),
            "low_delta_rows": sum(1 for row in items if row["low_delta_observed"]),
            "mature_or_external_mature_rows": sum(1 for row in items if row["mature_or_external_mature"]),
            "median_peak_delta": float(np.median([row["peak_delta_magnitude_max"] for row in items])),
            "median_neck_distance": float(np.median([row["neck_distance_px"] for row in items])),
            "median_neck_lobe_separation": float(np.median([row["neck_lobe_separation_px"] for row in items])),
            "post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "row_keys": [row["row_key"] for row in items],
        }
    return out


def _rule_table(rows: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    return [
        _evaluate_rule(
            rows,
            rule_id="49l_numeric_mature_low_delta_candidate",
            definition="The broad 49L candidate: mature_phase_candidate rows with low feedback delta.",
            predicate=lambda row: row["selection_role"] == "mature_phase_candidate" and row["low_delta_observed"],
        ),
        _evaluate_rule(
            rows,
            rule_id="mature_or_external_low_delta_non_resolved_neck",
            definition="Mature or external-mature low-delta rows excluding resolved neck-proximal extended-polarity pre-split geometry.",
            predicate=lambda row: row["mature_or_external_mature"]
            and row["low_delta_observed"]
            and not row["resolved_neck_proximal_extended"],
        ),
        _evaluate_rule(
            rows,
            rule_id="mature_candidate_low_delta_non_resolved_neck",
            definition="Mature candidate rows excluding the resolved neck-proximal extended-polarity scar axis.",
            predicate=lambda row: row["selection_role"] == "mature_phase_candidate"
            and row["low_delta_observed"]
            and not row["resolved_neck_proximal_extended"],
        ),
        _evaluate_rule(
            rows,
            rule_id="resolved_neck_proximal_extended_polarity",
            definition="Rows whose split target is near a resolved, extended pre-split polarity neck.",
            predicate=lambda row: row["resolved_neck_proximal_extended"],
        ),
        _evaluate_rule(
            rows,
            rule_id="numeric_mature_but_pre_field_pre_mature",
            definition="Rows with mature prepare step but pre-field readback still below the mature threshold.",
            predicate=lambda row: row["numeric_phase_bucket"] == "mature_phase"
            and row["pre_field_phase_bucket"] == "pre_mature_pre_field",
        ),
        _evaluate_rule(
            rows,
            rule_id="pre_mature_high_mass_neck_distant",
            definition="Pre-mature high-mass rows whose target is not near the measured neck.",
            predicate=lambda row: row["numeric_phase_bucket"] == "pre_mature_phase"
            and row["pre_magnitude_max"] >= float(args.high_pre_field_max)
            and row["neck_distant_or_edge"],
        ),
        _evaluate_rule(
            rows,
            rule_id="pre_mature_high_delta_compact_exception",
            definition="Pre-mature high-delta compact/unresolved neck row.",
            predicate=lambda row: row["numeric_phase_bucket"] == "pre_mature_phase"
            and row["peak_delta_magnitude_max"] >= float(args.high_delta_threshold)
            and row["compact_or_unresolved_neck"],
        ),
    ]


def _classes_from_rules(rules: list[dict[str, Any]]) -> list[str]:
    by_id = {str(rule["rule_id"]): rule for rule in rules}
    assigned = [
        "step49m_selector_axis_exception_classifier",
        "step49m_no_recurrent_polarity_generation_yet",
    ]
    mature_axis = by_id["mature_or_external_low_delta_non_resolved_neck"]
    if mature_axis["selected_rows"] and mature_axis["pair_like_rows"] == mature_axis["selected_rows"]:
        assigned.append("step49m_mature_low_delta_non_resolved_neck_pair_selector_candidate")
    scar_axis = by_id["resolved_neck_proximal_extended_polarity"]
    if scar_axis["selected_rows"] and scar_axis["single_bipolar_rows"] == scar_axis["selected_rows"]:
        assigned.append("step49m_resolved_neck_proximal_extended_polarity_scar_axis")
    numeric_maturity = by_id["numeric_mature_but_pre_field_pre_mature"]
    if numeric_maturity["selected_rows"] and numeric_maturity["pair_like_rows"] < numeric_maturity["selected_rows"]:
        assigned.append("step49m_numeric_maturity_not_geometric_maturity")
    pre_exception = by_id["pre_mature_high_delta_compact_exception"]
    if pre_exception["pair_like_rows"]:
        assigned.append("step49m_pre_mature_high_delta_pair_texture_exception")
    pre_default = by_id["pre_mature_high_mass_neck_distant"]
    if pre_default["selected_rows"] and pre_default["single_bipolar_rows"] == pre_default["selected_rows"]:
        assigned.append("step49m_pre_mature_high_mass_neck_distant_single_bipolar_default")
    return assigned


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49MSelectorAxisExceptionClassifierLadderV31"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49m_selector_axis_exception_classifier_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "phase_placement_selector_candidate",
        "compact_selector_enrichment",
        "selector_only_split_neck_condition",
        "phase_load_low_delta_selector_candidate",
        "fresh_mature_low_delta_selector_validation",
        "selector_axis_exception_classification",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _make_summary(
    rows: list[dict[str, Any]],
    rules: list[dict[str, Any]],
    step49l: dict[str, Any],
    polarity: dict[str, Any],
    pair: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[dict[str, Any], dict[str, Any]]:
    assigned = _classes_from_rules(rules)
    by_rule = {str(rule["rule_id"]): rule for rule in rules}
    completed_axis = by_rule["mature_or_external_low_delta_non_resolved_neck"]
    scar_axis = by_rule["resolved_neck_proximal_extended_polarity"]
    broad = by_rule["49l_numeric_mature_low_delta_candidate"]
    if (
        completed_axis["selected_rows"]
        and completed_axis["pair_like_rows"] == completed_axis["selected_rows"]
        and scar_axis["selected_rows"]
        and scar_axis["single_bipolar_rows"] == scar_axis["selected_rows"]
    ):
        verdict = "step49m_non_resolved_neck_axis_completes_49l_selector_candidate_non_promoting"
    elif completed_axis["pair_like_rows"]:
        verdict = "step49m_selector_axis_partial_after_exception_classification_non_promoting"
    else:
        verdict = "step49m_selector_axis_unresolved_non_promoting"
    interpretation = (
        "49M classifies the missing axis inside 49L. The broad numeric mature/low-delta "
        f"candidate was {broad['pair_like_rows']} / {broad['selected_rows']} pair-like. "
        "After adding the observed pre-split neck axis, mature or external-mature low-delta "
        "rows that are not resolved neck-proximal extended-polarity cases are "
        f"{completed_axis['pair_like_rows']} / {completed_axis['selected_rows']} pair-like. "
        "The resolved neck-proximal extended-polarity axis is "
        f"{scar_axis['single_bipolar_rows']} / {scar_axis['selected_rows']} single-bipolar. "
        "So the 49L exception is not random and not just another radius/phase miss: it sits on "
        "a scar-producing pre-split placement class. Numeric maturity remains insufficient by "
        "itself, and the high-delta pre-mature pair-texture row remains an exception class. "
        "No recurrent polarity-generation, identity, abundance, or basin claim is promoted."
    )
    summary = {
        "schema_name": "P30Step49MSelectorAxisExceptionClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49l_summary": _rel(_repo(args.step49l_summary)),
        "source_step49l_selection": _rel(_repo(args.step49l_selection)),
        "method": {
            "mode": "classification_only_selector_axis_exception_audit",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "row_count": len(rows),
            "low_delta_threshold": float(args.low_delta_threshold),
            "mature_step_threshold": int(args.mature_step_threshold),
            "neck_proximal_distance": float(args.neck_proximal_distance),
            "extended_lobe_separation": float(args.extended_lobe_separation),
        },
        "assigned_classes": assigned,
        "rule_evaluations": rules,
        "aggregate_by_observed_selector_axis": _aggregate_by(rows, "observed_selector_axis"),
        "aggregate_by_selection_role": _aggregate_by(rows, "selection_role"),
        "aggregate_by_selector_class": _aggregate_by(rows, "selector_class"),
        "row_classifications": rows,
        "source_step49l": {
            "verdict": step49l.get("verdict"),
            "classification": step49l.get("classification"),
        },
        "source_polarity": {
            "verdict": polarity.get("verdict"),
            "row_count": polarity.get("row_count"),
            "polarity_present_row_count": polarity.get("polarity_present_row_count"),
            "bipolar_transform_candidate_row_count": polarity.get("bipolar_transform_candidate_row_count"),
            "polarity_multiplication_candidate_row_count": polarity.get("polarity_multiplication_candidate_row_count"),
        },
        "source_pair": {
            "verdict": pair.get("verdict"),
            "row_count": pair.get("row_count"),
            "local_pair_multiplicity_row_count": pair.get("local_pair_multiplicity_row_count"),
        },
        "classification": {
            "broad_49l_numeric_mature_low_delta_pair_like": f"{broad['pair_like_rows']}/{broad['selected_rows']}",
            "completed_axis_pair_like": f"{completed_axis['pair_like_rows']}/{completed_axis['selected_rows']}",
            "resolved_neck_proximal_extended_single_bipolar": f"{scar_axis['single_bipolar_rows']}/{scar_axis['selected_rows']}",
            "result_interpretation": interpretation,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "selector_axis_not_promotion": True,
            "simulator_v22_unchanged": True,
            "no_direct_feedback_neck_placement": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Validate the completed selector axis with fresh rows: mature/low-delta non-resolved-neck candidates "
            "against resolved-neck-proximal extended-polarity scar controls and pre-mature/high-delta exceptions."
        ),
    }
    return summary, _build_ladder(args)


def _write_outputs(
    *,
    rows: list[dict[str, Any]],
    summary: dict[str, Any],
    ladder: dict[str, Any],
    args: argparse.Namespace,
) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49m_classification_ladder_v31.json", ladder)
    (out_root / f"{args.artifact_stem}_row_classifications.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49M - Selector Axis Exception Classifier",
        "",
        "## Intro",
        "",
        "```text",
        summary["intro"].strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        str(summary["verdict"]),
        "```",
        "",
        "## Rule Read",
        "",
        "| rule | rows | pair-like | single-bipolar | pair precision | scar precision |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for rule in summary["rule_evaluations"]:
        pair_precision = "" if rule["precision_for_pair_like"] is None else _fmt(rule["precision_for_pair_like"])
        scar_precision = "" if rule["precision_for_single_bipolar"] is None else _fmt(
            rule["precision_for_single_bipolar"]
        )
        lines.append(
            f"| {rule['rule_id']} | {rule['selected_rows']} | {rule['pair_like_rows']} | "
            f"{rule['single_bipolar_rows']} | {pair_precision} | {scar_precision} |"
        )
    lines.extend(
        [
            "",
            "## Axis Aggregate",
            "",
            "| axis | rows | pair-like | single-bipolar | median delta | median neck distance | median neck separation | classes |",
            "|---|---:|---:|---:|---:|---:|---:|---|",
        ]
    )
    for axis, item in summary["aggregate_by_observed_selector_axis"].items():
        lines.append(
            f"| {axis} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {_fmt(item['median_peak_delta'])} | "
            f"{_fmt(item['median_neck_distance'])} | {_fmt(item['median_neck_lobe_separation'])} | "
            f"{json.dumps(item['post_split_class_counts'], sort_keys=True)} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "49M is classification-only over Step 49L artifacts.",
            "It defines a selector-axis candidate and scar axis; it does not promote recurrent polarity generation.",
            "No identity, abundance, learning, collapse, or basin claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    rows, step49l, polarity, pair = _load_rows(args)
    rules = _rule_table(rows, args)
    summary, ladder = _make_summary(rows, rules, step49l, polarity, pair, args)
    _write_outputs(rows=rows, summary=summary, ladder=ladder, args=args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
