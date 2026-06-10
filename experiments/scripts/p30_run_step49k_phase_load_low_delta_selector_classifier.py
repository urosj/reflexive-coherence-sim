#!/usr/bin/env python3
"""P30 Step 49K: classify phase/load/low-delta selectors after Step 49J."""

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


OUT_ROOT = ROOT / "outputs/p30/step49k-phase-load-low-delta-selector-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49k_phase_load_low_delta_selector_classifier_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49j-selector-only-split-neck-cohort-v1/"
    / "p30_step49j_classification_ladder_v28.json"
)
STEP49G_SUMMARY = (
    ROOT
    / "outputs/p30/step49g-phase-placement-selector-v1/"
    / "p30_step49g_phase_placement_selector_summary.json"
)
STEP49H_SUMMARY = (
    ROOT
    / "outputs/p30/step49h-compact-selector-enrichment-v1/"
    / "p30_step49h_compact_selector_enrichment_summary.json"
)
STEP49J_SUMMARY = (
    ROOT
    / "outputs/p30/step49j-selector-only-split-neck-cohort-v1/"
    / "p30_step49j_selector_only_split_neck_cohort_summary.json"
)


INTRO = """\
49K should be a classification step, not a new CUDA search yet.

Purpose:

  Given 49J showed that raw target-to-neck distance is not discriminative,
  classify which observed features actually separate pair-like post-split
  geometry from single-bipolar scar geometry.

Main question:

  When pair-like geometry appears, what class of selector produced it?

  Is it:
    late/low-delta timing,
    load-family phase,
    compact-body subclass,
    feedback delta amplitude,
    pre-split polarity structure,
    or some interaction among these?

Inputs:

  49G phase/placement selector rows
  49H compact selector enrichment
  49J selector-only split-neck outcome rows
  49B/49C-style polarity and component-pair classifications

No CUDA at first. 49K should be a classifier over existing rows.

Expected output classes:

  phase_load_low_delta_pair_like_selector_candidate
  early_high_delta_single_bipolar_scar_selector
  neck_proximity_non_discriminative_selector
  load_phase_interaction_required
  pair_like_geometry_without_resolved_multiplication
  no_recurrent_polarity_generation_yet

The key methodological shift:

  49J asked whether neck proximity selects pair-like geometry.
  It does not.

  49K asks what did select pair-like geometry across the observed rows.

If 49K finds a clean class, then 49L becomes the CUDA validation step: select
rows by that observed class, not by neck proximity.
"""


CLASSES = [
    {
        "class_id": "step49k_phase_load_low_delta_selector_classifier",
        "definition": "49K classifies observed Step 49 rows to identify which selector family maps to pair-like post-split geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_phase_load_low_delta_pair_like_selector_candidate",
        "definition": "A phase/load/low-delta selector family separates pair-like geometry better than raw neck proximity in the current observation atlas.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_mature_low_delta_pair_like_selector_candidate",
        "definition": "Observed rows with mature split phase and low feedback delta map cleanly to pair-like geometry in the current atlas.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_extended_pre_split_polarity_selector_confirmed",
        "definition": "The 49G extended pre-split polarity/neck class remains a clean pair-like selector in the combined audit.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_compact_late_low_delta_selector_confirmed",
        "definition": "The 49H compact late/low-delta subclass remains a clean compact pair-like selector in the combined audit.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_neck_proximity_non_discriminative_selector",
        "definition": "49J measured neck proximity is not discriminative because readable controls are pair-like at least as often as neck-proximal selected rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_load_phase_interaction_required",
        "definition": "Early/high-delta and compact rows include load/phase exceptions, so a single scalar selector is insufficient.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_early_low_delta_single_bipolar_selector",
        "definition": "Low delta before the mature phase does not imply pair-like geometry and maps to single-bipolar scars in the current rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_pair_like_geometry_without_resolved_multiplication",
        "definition": "Pair-like component geometry is observed without promoting resolved polarity multiplication or recurrent generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
    {
        "class_id": "step49k_no_recurrent_polarity_generation_yet",
        "definition": "49K is classification-only over existing rows and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49K",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49K phase/load/low-delta selectors.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49k_phase_load_low_delta_selector_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49g-summary", type=Path, default=STEP49G_SUMMARY)
    parser.add_argument("--step49h-summary", type=Path, default=STEP49H_SUMMARY)
    parser.add_argument("--step49j-summary", type=Path, default=STEP49J_SUMMARY)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--high-delta-threshold", type=float, default=1.0)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--late-step-threshold", type=int, default=350)
    parser.add_argument("--early-step-threshold", type=int, default=120)
    parser.add_argument("--neck-proximal-distance", type=float, default=4.0)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _safe(value: Any) -> float:
    if value is None:
        return 0.0
    try:
        out = float(value)
    except (TypeError, ValueError):
        return 0.0
    if not np.isfinite(out):
        return 0.0
    return out


def _pair_like_class(label: str) -> bool:
    return label in {
        "resolved_pair_multiplicity_like",
        "local_pair_multiplicity_like",
        "component_pair_texture_without_resolved_transform",
    }


def _single_bipolar_class(label: str) -> bool:
    return label in {"single_bipolar_scar", "resolved_single_bipolar_scar"}


def _phase_bucket(step: int, args: argparse.Namespace) -> str:
    if step < int(args.mature_step_threshold):
        return "pre_mature_phase"
    if step < int(args.late_step_threshold):
        return "mature_mid_phase"
    return "mature_late_phase"


def _delta_bucket(delta: float, args: argparse.Namespace) -> str:
    if delta < float(args.low_delta_threshold):
        return "low_delta"
    if delta < float(args.high_delta_threshold):
        return "moderate_delta"
    return "high_delta"


def _feature_class(row: dict[str, Any], args: argparse.Namespace) -> str:
    phase = row["phase_bucket"]
    delta = row["delta_bucket"]
    if phase in {"mature_mid_phase", "mature_late_phase"} and delta == "low_delta":
        return "mature_low_delta"
    if phase == "pre_mature_phase" and delta == "low_delta":
        return "pre_mature_low_delta"
    if phase == "pre_mature_phase" and delta == "high_delta":
        return "pre_mature_high_delta"
    if phase in {"mature_mid_phase", "mature_late_phase"} and delta != "low_delta":
        return "mature_non_low_delta"
    return f"{phase}_{delta}"


def _row_key(load_id: str, seed: int, split_step: int) -> str:
    return f"{load_id}::seed{int(seed)}::split{int(split_step)}"


def _compact_map(step49h: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in step49h.get("row_classifications", []):
        out[_row_key(str(row["load_id"]), int(row["seed"]), int(row["split_step"]))] = row
    return out


def _normalize_49g_row(row: dict[str, Any], compact: dict[str, dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    features = row.get("features") or {}
    post = row.get("post_metrics") or {}
    split_step = int(row["split_step"])
    key = _row_key(str(row["load_id"]), int(row["seed"]), split_step)
    compact_row = compact.get(key)
    observed = str(row["observed_post_split_class"])
    peak_delta = _safe(post.get("peak_delta_magnitude_max"))
    out = {
        "observation_id": f"49G::{row['load_id']}::{row['timing']}::seed{int(row['seed'])}::step{split_step}",
        "source_step": "49G",
        "load_id": str(row["load_id"]),
        "seed": int(row["seed"]),
        "timing": str(row["timing"]),
        "split_step": split_step,
        "phase_bucket": _phase_bucket(split_step, args),
        "delta_bucket": _delta_bucket(peak_delta, args),
        "selector_family": str(row["selector_class"]),
        "selection_role": "phase_timing_atlas",
        "compact_subclass": str(compact_row.get("compact_subclass")) if compact_row else None,
        "observed_post_split_class": observed,
        "pair_like_observed": bool(row.get("pair_like_observed")) or _pair_like_class(observed),
        "resolved_pair_like_observed": bool(row.get("resolved_pair_like_observed")),
        "single_bipolar_observed": bool(row.get("single_bipolar_observed")) or _single_bipolar_class(observed),
        "unresolved_observed": bool(row.get("unresolved_observed")) or observed == "unresolved_polarity_scar",
        "metrics": {
            "peak_delta_magnitude_max": peak_delta,
            "pre_max_lobe_separation_px": _safe(features.get("pre_max_lobe_separation_px")),
            "pre_max_balance": _safe(features.get("pre_max_balance")),
            "pre_total_component_count": int(features.get("pre_total_component_count") or 0),
            "local_pair_count_max": int(post.get("local_pair_count_max") or 0),
            "local_pair_paired_l1_fraction_max": _safe(post.get("local_pair_paired_l1_fraction_max")),
            "neck_distance_px": None,
            "selector_score": None,
        },
        "source_row": row,
    }
    out["feature_class"] = _feature_class(out, args)
    return out


def _normalize_49j_row(row: dict[str, Any], compact: dict[str, dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    pair_metrics = row.get("pair_metrics") or {}
    split_step = int(row["prepare_step"])
    key = _row_key(str(row["load_id"]), int(row["seed"]), split_step)
    compact_row = compact.get(key)
    observed = str(row["observed_post_split_class"])
    peak_delta = _safe(pair_metrics.get("peak_delta_magnitude_max"))
    out = {
        "observation_id": f"49J::{row['load_id']}::{row['selection_role']}::seed{int(row['seed'])}::step{split_step}",
        "source_step": "49J",
        "load_id": str(row["load_id"]),
        "seed": int(row["seed"]),
        "timing": "selector_only",
        "split_step": split_step,
        "phase_bucket": _phase_bucket(split_step, args),
        "delta_bucket": _delta_bucket(peak_delta, args),
        "selector_family": str(row["selector_class"]),
        "selection_role": str(row["selection_role"]),
        "compact_subclass": str(compact_row.get("compact_subclass")) if compact_row else None,
        "observed_post_split_class": observed,
        "pair_like_observed": _pair_like_class(observed),
        "resolved_pair_like_observed": observed == "resolved_pair_multiplicity_like",
        "single_bipolar_observed": _single_bipolar_class(observed),
        "unresolved_observed": observed == "unresolved_polarity_scar",
        "metrics": {
            "peak_delta_magnitude_max": peak_delta,
            "pre_max_lobe_separation_px": _safe(row.get("lobe_separation_px")),
            "pre_max_balance": None,
            "pre_total_component_count": None,
            "local_pair_count_max": int(pair_metrics.get("local_pair_count_max") or 0),
            "local_pair_paired_l1_fraction_max": _safe(pair_metrics.get("local_pair_paired_l1_fraction_max")),
            "neck_distance_px": row.get("neck_distance_px"),
            "selector_score": row.get("selector_score"),
        },
        "source_row": row,
    }
    out["feature_class"] = _feature_class(out, args)
    return out


def _normalize_rows(
    step49g: dict[str, Any],
    step49h: dict[str, Any],
    step49j: dict[str, Any],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    compact = _compact_map(step49h)
    rows = [
        _normalize_49g_row(row, compact, args)
        for row in step49g.get("row_selector_classifications", [])
    ]
    rows.extend(
        _normalize_49j_row(row, compact, args)
        for row in step49j.get("selector_outcome_rows", [])
    )
    return sorted(rows, key=lambda item: (item["source_step"], item["load_id"], item["seed"], item["split_step"], item["observation_id"]))


def _rule_stats(rows: list[dict[str, Any]], rule: str, predicate: Callable[[dict[str, Any]], bool]) -> dict[str, Any]:
    selected = [row for row in rows if predicate(row)]
    total_pair = sum(1 for row in rows if bool(row["pair_like_observed"]))
    pair = sum(1 for row in selected if bool(row["pair_like_observed"]))
    single = sum(1 for row in selected if bool(row["single_bipolar_observed"]))
    unresolved = sum(1 for row in selected if bool(row["unresolved_observed"]))
    precision = pair / len(selected) if selected else None
    recall = pair / total_pair if total_pair else None
    return {
        "rule": rule,
        "selected_rows": len(selected),
        "pair_like_rows": pair,
        "single_bipolar_rows": single,
        "unresolved_rows": unresolved,
        "precision_for_pair_like": None if precision is None else round(precision, 6),
        "recall_for_pair_like": None if recall is None else round(recall, 6),
        "selected_observation_ids": [row["observation_id"] for row in selected],
        "observed_post_split_class_counts": dict(
            sorted(Counter(str(row["observed_post_split_class"]) for row in selected).items())
        ),
    }


def _aggregate_by(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        value = row.get(key)
        grouped[str(value)] .append(row)
    out: dict[str, Any] = {}
    for value, items in sorted(grouped.items()):
        out[value] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "resolved_pair_like_rows": sum(1 for row in items if bool(row["resolved_pair_like_observed"])),
            "single_bipolar_rows": sum(1 for row in items if bool(row["single_bipolar_observed"])),
            "unresolved_rows": sum(1 for row in items if bool(row["unresolved_observed"])),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "median_peak_delta": float(np.median([_safe(row["metrics"].get("peak_delta_magnitude_max")) for row in items])),
            "median_split_step": float(np.median([int(row["split_step"]) for row in items])),
        }
    return out


def _selector_rules(rows: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    low = float(args.low_delta_threshold)
    high = float(args.high_delta_threshold)
    mature = int(args.mature_step_threshold)
    late = int(args.late_step_threshold)
    early = int(args.early_step_threshold)
    neck_distance = float(args.neck_proximal_distance)
    return [
        _rule_stats(
            rows,
            "mature_phase_and_low_delta",
            lambda row: int(row["split_step"]) >= mature and _safe(row["metrics"].get("peak_delta_magnitude_max")) < low,
        ),
        _rule_stats(
            rows,
            "late_phase_and_low_delta",
            lambda row: int(row["split_step"]) >= late and _safe(row["metrics"].get("peak_delta_magnitude_max")) < low,
        ),
        _rule_stats(
            rows,
            "extended_pre_split_polarity_neck_49g",
            lambda row: row["source_step"] == "49G" and row["selector_family"] == "extended_pre_split_polarity_neck",
        ),
        _rule_stats(
            rows,
            "compact_late_low_delta_49h",
            lambda row: row.get("compact_subclass") == "compact_late_low_delta_pair_like_surface",
        ),
        _rule_stats(
            rows,
            "pre_mature_low_delta",
            lambda row: int(row["split_step"]) < mature and _safe(row["metrics"].get("peak_delta_magnitude_max")) < low,
        ),
        _rule_stats(
            rows,
            "pre_mature_high_delta",
            lambda row: int(row["split_step"]) <= early and _safe(row["metrics"].get("peak_delta_magnitude_max")) >= high,
        ),
        _rule_stats(
            rows,
            "step49j_neck_proximal",
            lambda row: row["source_step"] == "49J" and row["selection_role"] == "neck_proximal_candidate",
        ),
        _rule_stats(
            rows,
            "step49j_neck_distant_control",
            lambda row: row["source_step"] == "49J" and row["selection_role"] == "neck_distant_control",
        ),
        _rule_stats(
            rows,
            "step49j_measured_neck_distance_le_threshold",
            lambda row: row["source_step"] == "49J"
            and row["metrics"].get("neck_distance_px") is not None
            and _safe(row["metrics"].get("neck_distance_px")) <= neck_distance,
        ),
        _rule_stats(
            rows,
            "northcap30_mature_low_delta",
            lambda row: row["load_id"] == "48B_y3180_northcap30"
            and int(row["split_step"]) >= mature
            and _safe(row["metrics"].get("peak_delta_magnitude_max")) < low,
        ),
        _rule_stats(
            rows,
            "northcap40_mature_low_delta",
            lambda row: row["load_id"] == "48B_y3170_northcap40"
            and int(row["split_step"]) >= mature
            and _safe(row["metrics"].get("peak_delta_magnitude_max")) < low,
        ),
    ]


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49KPhaseLoadLowDeltaSelectorLadderV29"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49k_phase_load_low_delta_selector_extension"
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
        "explicit_split_neck_observation_boundary",
        "selector_only_split_neck_condition",
        "selector_only_split_neck_cohort",
        "phase_load_low_delta_selector_candidate",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    step49g = _load_json(_repo(args.step49g_summary))
    step49h = _load_json(_repo(args.step49h_summary))
    step49j = _load_json(_repo(args.step49j_summary))
    rows = _normalize_rows(step49g, step49h, step49j, args)
    rules = _selector_rules(rows, args)
    rule_map = {str(item["rule"]): item for item in rules}
    total_pair = sum(1 for row in rows if bool(row["pair_like_observed"]))
    total_single = sum(1 for row in rows if bool(row["single_bipolar_observed"]))
    total_unresolved = sum(1 for row in rows if bool(row["unresolved_observed"]))

    mature_low = rule_map["mature_phase_and_low_delta"]
    neck_prox = rule_map["step49j_neck_proximal"]
    neck_dist = rule_map["step49j_neck_distant_control"]
    pre_mature_low = rule_map["pre_mature_low_delta"]
    extended = rule_map["extended_pre_split_polarity_neck_49g"]
    compact_late = rule_map["compact_late_low_delta_49h"]

    mature_precision = _safe(mature_low.get("precision_for_pair_like"))
    neck_precision = _safe(neck_prox.get("precision_for_pair_like"))
    distant_precision = _safe(neck_dist.get("precision_for_pair_like"))
    mature_clean = mature_low["selected_rows"] >= 3 and mature_precision == 1.0
    neck_non_discriminative = bool(
        neck_prox["selected_rows"]
        and neck_dist["selected_rows"]
        and neck_precision <= distant_precision
    )
    pre_mature_low_single = bool(
        pre_mature_low["selected_rows"]
        and int(pre_mature_low["pair_like_rows"]) == 0
        and int(pre_mature_low["single_bipolar_rows"]) > 0
    )

    assigned = [
        "step49k_phase_load_low_delta_selector_classifier",
        "step49k_pair_like_geometry_without_resolved_multiplication",
        "step49k_no_recurrent_polarity_generation_yet",
    ]
    if mature_clean:
        assigned.extend(
            [
                "step49k_phase_load_low_delta_pair_like_selector_candidate",
                "step49k_mature_low_delta_pair_like_selector_candidate",
            ]
        )
    if extended["selected_rows"] and _safe(extended.get("precision_for_pair_like")) == 1.0:
        assigned.append("step49k_extended_pre_split_polarity_selector_confirmed")
    if compact_late["selected_rows"] and _safe(compact_late.get("precision_for_pair_like")) == 1.0:
        assigned.append("step49k_compact_late_low_delta_selector_confirmed")
    if neck_non_discriminative:
        assigned.append("step49k_neck_proximity_non_discriminative_selector")
    if pre_mature_low_single:
        assigned.append("step49k_early_low_delta_single_bipolar_selector")
    if rule_map["pre_mature_high_delta"]["selected_rows"]:
        assigned.append("step49k_load_phase_interaction_required")

    if mature_clean and neck_non_discriminative:
        verdict = "step49k_mature_low_delta_selector_candidate_neck_proximity_rejected_non_promoting"
    elif mature_clean:
        verdict = "step49k_mature_low_delta_selector_candidate_non_promoting"
    elif neck_non_discriminative:
        verdict = "step49k_neck_proximity_rejected_selector_still_open_non_promoting"
    else:
        verdict = "step49k_selector_classifier_inconclusive_non_promoting"

    interpretation = (
        "49K classifies existing Step 49 observations rather than launching a new CUDA search. "
        f"Across {len(rows)} observation rows, pair-like geometry appears in {total_pair} rows, "
        f"single-bipolar geometry in {total_single} rows, and unresolved scars in {total_unresolved} rows. "
        f"The cleanest current selector is mature phase plus low feedback delta: "
        f"{mature_low['pair_like_rows']} / {mature_low['selected_rows']} selected rows are pair-like. "
        "This absorbs both the earlier extended-neck/compact-late observations and the 49J neck-distant controls. "
        f"By contrast, 49J neck-proximal selection gives {neck_prox['pair_like_rows']} / "
        f"{neck_prox['selected_rows']} pair-like rows, while neck-distant controls give "
        f"{neck_dist['pair_like_rows']} / {neck_dist['selected_rows']}. "
        "Therefore the next selector should be phase/load/low-delta, not raw target-to-neck distance. "
        "The rule remains non-promoting: observation rows are not independent replication, and no recurrent "
        "polarity generation, identity, abundance, or basin objecthood is claimed."
    )

    summary = {
        "schema_name": "P30Step49KPhaseLoadLowDeltaSelectorSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49g_summary": _rel(_repo(args.step49g_summary)),
        "source_step49h_summary": _rel(_repo(args.step49h_summary)),
        "source_step49j_summary": _rel(_repo(args.step49j_summary)),
        "method": {
            "mode": "classification_only_selector_rule_audit",
            "cuda_dispatched": False,
            "analysis_unit": "observation_rows_from_existing_step49_atlases_not_independent_replication",
            "low_delta_threshold": float(args.low_delta_threshold),
            "high_delta_threshold": float(args.high_delta_threshold),
            "mature_step_threshold": int(args.mature_step_threshold),
            "late_step_threshold": int(args.late_step_threshold),
            "neck_proximal_distance": float(args.neck_proximal_distance),
        },
        "assigned_classes": assigned,
        "row_count": len(rows),
        "pair_like_row_count": total_pair,
        "single_bipolar_row_count": total_single,
        "unresolved_row_count": total_unresolved,
        "aggregate": {
            "by_source_step": _aggregate_by(rows, "source_step"),
            "by_feature_class": _aggregate_by(rows, "feature_class"),
            "by_selector_family": _aggregate_by(rows, "selector_family"),
            "by_compact_subclass": _aggregate_by([row for row in rows if row.get("compact_subclass")], "compact_subclass"),
            "by_selection_role": _aggregate_by(rows, "selection_role"),
            "candidate_rule_stats": rules,
        },
        "row_classifications": rows,
        "classification": {
            "mature_low_delta_selector_candidate_observed": mature_clean,
            "mature_low_delta_pair_like_rows": mature_low["pair_like_rows"],
            "mature_low_delta_selected_rows": mature_low["selected_rows"],
            "extended_pre_split_polarity_selector_confirmed": bool(
                extended["selected_rows"] and _safe(extended.get("precision_for_pair_like")) == 1.0
            ),
            "compact_late_low_delta_selector_confirmed": bool(
                compact_late["selected_rows"] and _safe(compact_late.get("precision_for_pair_like")) == 1.0
            ),
            "neck_proximity_discriminative": not neck_non_discriminative,
            "neck_proximal_pair_like_rows": neck_prox["pair_like_rows"],
            "neck_proximal_selected_rows": neck_prox["selected_rows"],
            "neck_distant_pair_like_rows": neck_dist["pair_like_rows"],
            "neck_distant_selected_rows": neck_dist["selected_rows"],
            "pre_mature_low_delta_maps_to_single_bipolar": pre_mature_low_single,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "observation_rows_not_independent_replication": True,
            "no_direct_feedback_neck_placement": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Step 49L should validate mature-phase/low-delta selection with fresh CUDA rows, "
            "not continue target-to-neck-distance selection. Preserve matched controls that are "
            "low-delta but pre-mature, mature but non-low-delta, and direct neck-proximal without mature low-delta."
        ),
    }
    return summary, rows, _build_ladder(args)


def _write_outputs(summary: dict[str, Any], rows: list[dict[str, Any]], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49k_classification_ladder_v29.json", ladder)
    (out_root / f"{args.artifact_stem}_row_classifications.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49K - Phase/Load/Low-Delta Selector Classifier",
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
        "## Candidate Rules",
        "",
        "| rule | rows | pair-like | single bipolar | unresolved | precision | recall |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for item in summary["aggregate"]["candidate_rule_stats"]:
        lines.append(
            f"| {item['rule']} | {item['selected_rows']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {item['unresolved_rows']} | "
            f"{'' if item['precision_for_pair_like'] is None else _fmt(item['precision_for_pair_like'])} | "
            f"{'' if item['recall_for_pair_like'] is None else _fmt(item['recall_for_pair_like'])} |"
        )
    lines.extend(
        [
            "",
            "## Feature Classes",
            "",
            "| feature class | rows | pair-like | single bipolar | unresolved | median delta | median split |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for key, item in summary["aggregate"]["by_feature_class"].items():
        lines.append(
            f"| {key} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {item['unresolved_rows']} | "
            f"{_fmt(item['median_peak_delta'])} | {_fmt(item['median_split_step'])} |"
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
            "49K is classification-only over existing Step 49 observation rows.",
            "It identifies a selector candidate for the next validation step, not a promoted property.",
            "No recurrent polarity generation, identity, abundance, learning, collapse, or basin claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, rows, ladder = _summary(args)
    _write_outputs(summary, rows, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
