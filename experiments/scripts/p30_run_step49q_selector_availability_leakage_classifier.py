#!/usr/bin/env python3
"""P30 Step 49Q: classify the post-result meaning of Step 49P."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402
from p30_run_step49j_selector_only_split_neck_cohort import _candidate_catalog  # noqa: E402
from p30_run_step49p_prepare_backed_selector_stability import _classify_prepare_candidate  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step49q-selector-availability-leakage-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49q_selector_availability_leakage_classifier_summary_v1.json"
STEP49P_ROOT = ROOT / "outputs/p30/step49p-prepare-backed-selector-stability-v1"
STEP49P_SUMMARY = STEP49P_ROOT / "p30_step49p_prepare_backed_selector_stability_summary.json"
STEP49P_SELECTION = STEP49P_ROOT / "p30_step49p_prepare_backed_selector_stability_selection_catalog.json"
STEP49P_OUTCOMES = STEP49P_ROOT / "p30_step49p_prepare_backed_selector_stability_outcome_rows.jsonl"
STEP49P_PREPARE_MANIFEST = STEP49P_ROOT / "prepare_search/p30_step49p_prepare_search_manifest.json"
SOURCE_LADDER = STEP49P_ROOT / "p30_step49p_classification_ladder_v34.json"


INTRO = """\
Step 49Q is the explicit post-result classifier for Step 49P.

49P did the experimental work: it generated a fresh prepare-search panel, ran
matched no-feedback/feedback execute rows, and emitted observed post-split
classes.

49Q does not run CUDA and does not ask whether 49P "passed." It asks what 49P
revealed as separate properties:

  selector reproduction,
  selector availability,
  scar-control availability,
  pre-mature leakage,
  and the need to make this post-result classification phase automatic.

This is the methodological correction:

  run step N,
  observe result classes,
  classify what the result changed or revealed,
  then define step N+1.

For 49Q we keep this as a separate step. For future substantial P30 runners,
the same post-result classification layer should be integrated into the runner
itself so every result-bearing step emits both result metrics and the
second-pass classification of what those metrics mean.
"""


CLASSES = [
    {
        "class_id": "step49q_post_result_classifier",
        "definition": "49Q classifies what the 49P result changed or revealed after the result-bearing run completed.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_selector_reproduction_small_pool",
        "definition": "49P reproduced the selector outcome, but only in a small selected pool.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_selector_availability_sparse",
        "definition": "The fresh prepare surface contained selector candidates, but usable independent selector availability was sparse.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_scar_control_absent",
        "definition": "The fresh prepare surface did not regenerate resolved-neck extended-polarity scar controls.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_premature_high_delta_leakage",
        "definition": "A pre-mature control expressed pair-like geometry through a high-delta route, so pre-mature is not a clean non-selector boundary.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_automatic_result_classification_layer_needed",
        "definition": "Future result-bearing steps should integrate this second-pass classification automatically.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
    {
        "class_id": "step49q_no_recurrent_polarity_generation_yet",
        "definition": "49Q is classification-only and does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Q",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49P selector availability and leakage.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49q_selector_availability_leakage_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49p-summary", type=Path, default=STEP49P_SUMMARY)
    parser.add_argument("--step49p-selection", type=Path, default=STEP49P_SELECTION)
    parser.add_argument("--step49p-outcomes", type=Path, default=STEP49P_OUTCOMES)
    parser.add_argument("--step49p-prepare-manifest", type=Path, default=STEP49P_PREPARE_MANIFEST)
    parser.add_argument(
        "--load-ids",
        nargs="+",
        default=["48B_y3170_northcap40", "48B_y3180_northcap30", "48B_y3180_northcap50"],
    )
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--high-delta-threshold", type=float, default=0.25)
    parser.add_argument("--min-broad-selector-selected-rows", type=int, default=4)
    parser.add_argument("--min-broad-selector-sources", type=int, default=3)
    parser.add_argument("--min-broad-selector-loads", type=int, default=2)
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


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    p = _repo(path)
    with p.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _aggregate_rows(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get(key))].append(row)
    out: dict[str, Any] = {}
    for value, items in sorted(grouped.items()):
        out[value] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row.get("pair_like_observed"))),
            "single_bipolar_rows": sum(1 for row in items if bool(row.get("single_bipolar_observed"))),
            "low_delta_rows": sum(1 for row in items if bool(row.get("low_delta_observed"))),
            "high_delta_rows": sum(
                1 for row in items if _safe(row.get("peak_delta_magnitude_max")) >= 0.25
            ),
            "load_count": len({str(row.get("load_id")) for row in items}),
            "seed_count": len({int(row.get("seed")) for row in items if row.get("seed") is not None}),
            "class_counts": dict(sorted(Counter(str(row.get("observed_post_split_class")) for row in items).items())),
            "median_peak_delta": float(np.median([_safe(row.get("peak_delta_magnitude_max")) for row in items]))
            if items
            else 0.0,
        }
    return out


def _prepare_surface(manifest: dict[str, Any], args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    catalog = [_classify_prepare_candidate(row, args) for row in _candidate_catalog(manifest, args)]
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in catalog:
        grouped[str(row.get("prepare_pool_role"))].append(row)
    role_summary: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        role_summary[role] = {
            "row_count": len(items),
            "source_count": len({str(row.get("source_run_row_id")) for row in items}),
            "seed_count": len({int(row.get("seed")) for row in items if row.get("seed") is not None}),
            "load_count": len({str(row.get("load_id")) for row in items}),
            "axis_counts": dict(sorted(Counter(str(row.get("observed_pre_split_axis")) for row in items).items())),
            "selector_class_counts": dict(sorted(Counter(str(row.get("selector_class")) for row in items).items())),
            "source_counts": dict(sorted(Counter(str(row.get("source_run_row_id")) for row in items).items())),
            "load_counts": dict(sorted(Counter(str(row.get("load_id")) for row in items).items())),
        }
    return catalog, {
        "candidate_count": len(catalog),
        "source_run_count": len({str(row.get("source_run_row_id")) for row in catalog}),
        "role_summary": role_summary,
    }


def _classify(summary: dict[str, Any], selection: dict[str, Any], outcomes: list[dict[str, Any]], surface: dict[str, Any], args: argparse.Namespace) -> tuple[dict[str, Any], list[str], str]:
    classification = dict(summary.get("classification") or {})
    selected = selection.get("selected") or []
    selector_rows = [row for row in outcomes if str(row.get("selection_role")) == "non_resolved_neck_selector_candidate"]
    scar_rows = [row for row in outcomes if str(row.get("selection_role")) == "resolved_neck_extended_scar_control"]
    premature_rows = [row for row in outcomes if str(row.get("selection_role")) == "pre_mature_unresolved_control"]
    selector_pair = sum(1 for row in selector_rows if bool(row.get("pair_like_observed")))
    selector_low = sum(1 for row in selector_rows if bool(row.get("low_delta_observed")))
    selector_loads = len({str(row.get("load_id")) for row in selector_rows})
    selector_sources = len({str(row.get("candidate_id", "")).split("::")[0] for row in selector_rows})
    scar_single = sum(1 for row in scar_rows if bool(row.get("single_bipolar_observed")))
    premature_pair_rows = [row for row in premature_rows if bool(row.get("pair_like_observed"))]
    premature_high_delta_pair_rows = [
        row for row in premature_pair_rows if _safe(row.get("peak_delta_magnitude_max")) >= float(args.high_delta_threshold)
    ]

    selector_role = (surface.get("role_summary") or {}).get("non_resolved_neck_selector_pool") or {}
    scar_role = (surface.get("role_summary") or {}).get("resolved_neck_scar_control_pool") or {}
    selector_pool_sources = int(selector_role.get("source_count") or 0)
    selector_pool_loads = int(selector_role.get("load_count") or 0)
    selector_pool_rows = int(selector_role.get("row_count") or 0)
    scar_pool_rows = int(scar_role.get("row_count") or 0)

    selector_reproduced = bool(selector_rows and selector_pair == len(selector_rows) and selector_low == len(selector_rows))
    selected_pool_small = bool(len(selector_rows) < int(args.min_broad_selector_selected_rows))
    selector_availability_sparse = bool(
        selector_pool_rows > 0
        and (
            selector_pool_sources < int(args.min_broad_selector_sources)
            or selector_pool_loads < int(args.min_broad_selector_loads)
            or selected_pool_small
        )
    )
    scar_absent = scar_pool_rows == 0 and not scar_rows
    premature_leakage = bool(premature_high_delta_pair_rows)

    assigned = [
        "step49q_post_result_classifier",
        "step49q_automatic_result_classification_layer_needed",
        "step49q_no_recurrent_polarity_generation_yet",
    ]
    if selector_reproduced and selected_pool_small:
        assigned.append("step49q_selector_reproduction_small_pool")
    if selector_availability_sparse:
        assigned.append("step49q_selector_availability_sparse")
    if scar_absent:
        assigned.append("step49q_scar_control_absent")
    if premature_leakage:
        assigned.append("step49q_premature_high_delta_leakage")

    if selector_reproduced and (selector_availability_sparse or scar_absent or premature_leakage):
        verdict = "step49q_selector_reproduction_separated_from_availability_and_leakage_non_promoting"
    elif selector_reproduced:
        verdict = "step49q_selector_reproduction_classified_non_promoting"
    else:
        verdict = "step49q_selector_reproduction_not_confirmed_in_49p_non_promoting"

    result = {
        "selector_reproduction": {
            "class": "selector_axis_reproduced_in_small_fresh_pool"
            if selector_reproduced and selected_pool_small
            else "selector_axis_not_reproduced_or_not_small_pool",
            "selector_rows": len(selector_rows),
            "pair_like_rows": selector_pair,
            "low_delta_rows": selector_low,
            "selected_selector_load_count": selector_loads,
            "selected_selector_source_count": selector_sources,
            "broad_stability_observed": bool(
                selector_reproduced
                and len(selector_rows) >= int(args.min_broad_selector_selected_rows)
                and selector_loads >= int(args.min_broad_selector_loads)
            ),
        },
        "selector_availability": {
            "class": "selector_pool_present_but_independent_selection_sparse"
            if selector_availability_sparse
            else "selector_pool_broad_enough_for_next_stability_rung",
            "selector_pool_rows": selector_pool_rows,
            "selector_pool_sources": selector_pool_sources,
            "selector_pool_loads": selector_pool_loads,
            "selected_selector_rows": len(selector_rows),
        },
        "scar_control_availability": {
            "class": "scar_control_unavailable_in_fresh_prepare_search"
            if scar_absent
            else "scar_control_available",
            "scar_pool_rows": scar_pool_rows,
            "selected_scar_rows": len(scar_rows),
            "selected_scar_single_bipolar_rows": scar_single,
        },
        "premature_boundary": {
            "class": "pre_mature_high_delta_leakage_not_clean_boundary"
            if premature_leakage
            else "pre_mature_boundary_clean_in_selected_rows",
            "premature_rows": len(premature_rows),
            "premature_pair_like_rows": len(premature_pair_rows),
            "premature_high_delta_pair_like_rows": len(premature_high_delta_pair_rows),
            "leakage_rows": premature_high_delta_pair_rows,
        },
        "automatic_classification_layer": {
            "class": "future_steps_should_emit_post_result_classification_automatically",
            "rule": "run_step_then_classify_result_properties_before_defining_next_step",
            "integrate_into_future_runners": True,
            "49q_is_separate_only_because_49p_already_completed": True,
        },
        "source_49p_classification": classification,
        "selected_row_count": len(selected),
    }
    return result, assigned, verdict


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49QSelectorAvailabilityLeakageLadderV35"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49q_post_result_classification_extension"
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
        "fresh_selector_axis_validation",
        "selector_stability_availability",
        "prepare_backed_selector_stability_validation",
        "post_result_classification_layer",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _write_outputs(summary: dict[str, Any], ladder: dict[str, Any], catalog: list[dict[str, Any]], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49q_classification_ladder_v35.json", ladder)
    (out_root / f"{args.artifact_stem}_prepare_catalog.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in catalog) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49Q - Selector Availability and Leakage Classifier",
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
        "## Result Classes",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
        "```",
        "",
        "## Outcome Aggregate",
        "",
        "| role | rows | pair-like | single-bipolar | low delta | high delta | loads | classes |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for role, item in summary["outcome_aggregate_by_role"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {item['low_delta_rows']} | "
            f"{item['high_delta_rows']} | {item['load_count']} | "
            f"{json.dumps(item['class_counts'], sort_keys=True)} |"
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
            "49Q is classification-only and no CUDA is dispatched.",
            "It classifies what 49P revealed and defines the automatic result-classification layer for future steps.",
            "No recurrent polarity generation, identity, abundance, basin, learning, or collapse claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    step49p = _load_json(_repo(args.step49p_summary))
    selection = _load_json(_repo(args.step49p_selection))
    outcomes = _load_jsonl(_repo(args.step49p_outcomes))
    prepare_manifest = _load_json(_repo(args.step49p_prepare_manifest))
    catalog, surface = _prepare_surface(prepare_manifest, args)
    post_result, assigned, verdict = _classify(step49p, selection, outcomes, surface, args)
    outcome_aggregate = _aggregate_rows(outcomes, "selection_role")
    interpretation = (
        "49Q classifies the 49P result as a separation of properties rather than a single pass/fail. "
        "The selector was reproduced in the selected fresh pool, but only in two selected northcap50 rows; "
        "the fresh prepare surface did not regenerate resolved-neck scar controls; and one pre-mature control "
        "leaked into pair-like geometry by a high-delta route. Future substantial runners should emit this "
        "post-result classification automatically after the result metrics are written."
    )
    summary = {
        "schema_name": "P30Step49QSelectorAvailabilityLeakageClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49p_summary": _rel(_repo(args.step49p_summary)),
        "source_step49p_selection": _rel(_repo(args.step49p_selection)),
        "source_step49p_outcomes": _rel(_repo(args.step49p_outcomes)),
        "source_step49p_prepare_manifest": _rel(_repo(args.step49p_prepare_manifest)),
        "method": {
            "mode": "post_result_classification_after_result_bearing_step",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "future_runner_contract": "substantial P30 runners should emit this layer automatically after result metrics",
        },
        "assigned_classes": assigned,
        "prepare_surface": surface,
        "outcome_aggregate_by_role": outcome_aggregate,
        "post_result_classification": post_result,
        "classification": {
            "result_interpretation": interpretation,
            "run_step_then_classify_result_properties": True,
            "combine_with_future_steps": True,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "post_result_classifier_not_new_experiment": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "For the next result-bearing step, combine the run and post-result classifier in one runner. "
            "Design decisions should be based on the separated 49Q properties, not on the single 49P verdict."
        ),
    }
    _write_outputs(summary, _build_ladder(args), catalog, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
