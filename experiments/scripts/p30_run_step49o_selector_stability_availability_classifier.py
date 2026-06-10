#!/usr/bin/env python3
"""P30 Step 49O: classify remaining selector-stability availability."""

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


OUT_ROOT = ROOT / "outputs/p30/step49o-selector-stability-availability-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49o_selector_stability_availability_classifier_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49n-selector-axis-validation-v1/"
    / "p30_step49n_classification_ladder_v32.json"
)
STEP48B_MANIFEST = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_manifest.json"
)
STEP49J_SELECTION = (
    ROOT
    / "outputs/p30/step49j-selector-only-split-neck-cohort-v1/"
    / "p30_step49j_selector_only_split_neck_cohort_selector_catalog.json"
)
STEP49L_SELECTION = (
    ROOT
    / "outputs/p30/step49l-mature-low-delta-selector-validation-v1/"
    / "p30_step49l_mature_low_delta_selector_validation_selection_catalog.json"
)
STEP49N_SELECTION = (
    ROOT
    / "outputs/p30/step49n-selector-axis-validation-v1/"
    / "p30_step49n_selector_axis_validation_selection_catalog.json"
)
STEP49N_SUMMARY = (
    ROOT
    / "outputs/p30/step49n-selector-axis-validation-v1/"
    / "p30_step49n_selector_axis_validation_summary.json"
)


INTRO = """\
Step 49O is the selector-stability availability classifier.

49N validated the selector axis:

  mature/external mature + low delta + non-resolved-neck placement
    -> pair-like post-split geometry

But 49N did not establish that this is a stable family. It only showed that the
selector can select pair-like geometry again.

49O should therefore be classification-only.

Purpose:

  Given 49N validated the selector axis, determine whether the remaining
  available Step48B prepare pool can support a stability test without
  pretending adjacent hashes are independent evidence.

Inputs:

  Step48B prepare catalog
  49J selected rows
  49L selected rows
  49N selected rows
  49M/49N selector definitions

Classify remaining rows into:

  fresh_selector_candidate_same_source_adjacent
  fresh_selector_candidate_cross_seed
  fresh_selector_candidate_cross_load
  fresh_resolved_neck_scar_control
  fresh_pre_mature_unresolved_control
  insufficient_freshness_for_stability

Main question:

  Can 49P be a meaningful CUDA stability validation from existing rows,
  or do we need a new Step48B-style prepare-search batch first?

Decision rules:

  If remaining selector candidates are mostly adjacent steps from the same source:
    do not run 49P from current pool
    run a new prepare-search batch first

  If remaining selector candidates include cross-seed / cross-load cases:
    define 49P CUDA stability validation

  If scar controls are exhausted:
    49P can validate selector stability but not scar specificity

  If pre-mature controls remain mixed:
    keep them as unresolved controls, not expected scar controls

Expected 49O output:

  stability_pool_available
  or
  stability_pool_adjacent_only_requires_new_prepare_search
  or
  stability_pool_selector_available_but_scar_controls_exhausted

This keeps the naming clean:

  49O = can we test stability from what remains?
  49P = run the stability validation, or run the new prepare-search-backed
        stability validation

This is still P30 diagnostic work. No recurrent polarity generation, identity,
abundance, basin objecthood, learning, or collapse claim is promoted.
"""


CLASSES = [
    {
        "class_id": "step49o_selector_stability_availability_classifier",
        "definition": "49O classifies whether the remaining Step48B prepare pool can support a meaningful 49P stability validation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
    {
        "class_id": "step49o_stability_pool_available",
        "definition": "The remaining pool includes enough cross-seed/cross-load selector candidates to support 49P from existing rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
    {
        "class_id": "step49o_stability_pool_adjacent_only_requires_new_prepare_search",
        "definition": "The remaining selector candidates are dominated by adjacent prepare hashes and should not be treated as independent stability evidence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
    {
        "class_id": "step49o_selector_available_but_scar_controls_exhausted",
        "definition": "Selector stability can be tested from remaining rows, but resolved-neck scar specificity cannot be audited because fresh scar controls are exhausted.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
    {
        "class_id": "step49o_premature_controls_unresolved_family",
        "definition": "Remaining pre-mature controls should be treated as unresolved controls, not expected scar controls.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
    {
        "class_id": "step49o_no_recurrent_polarity_generation_yet",
        "definition": "49O is classification-only and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49O",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49O selector-stability availability.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49o_selector_stability_availability_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step49j-selection", type=Path, default=STEP49J_SELECTION)
    parser.add_argument("--step49l-selection", type=Path, default=STEP49L_SELECTION)
    parser.add_argument("--step49n-selection", type=Path, default=STEP49N_SELECTION)
    parser.add_argument("--step49n-summary", type=Path, default=STEP49N_SUMMARY)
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
    parser.add_argument("--adjacent-step-gap", type=int, default=20)
    parser.add_argument("--min-cross-source-selector-sources", type=int, default=3)
    parser.add_argument("--min-cross-load-selector-loads", type=int, default=2)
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


def _load_used(paths: list[Path]) -> tuple[set[str], dict[str, list[int]]]:
    used_ids: set[str] = set()
    used_steps_by_source: dict[str, list[int]] = defaultdict(list)
    for path in paths:
        p = _repo(path)
        if not p.exists():
            continue
        payload = _load_json(p)
        for key in ("selected", "selected_rows", "selected_candidates"):
            for row in payload.get(key, []) or []:
                if "candidate_id" in row:
                    used_ids.add(str(row["candidate_id"]))
                source = row.get("source_run_row_id")
                step = row.get("prepare_step")
                if source is not None and step is not None:
                    used_steps_by_source[str(source)].append(int(step))
        for candidate_id in payload.get("selected_candidate_ids", []) or []:
            used_ids.add(str(candidate_id))
    return used_ids, {key: sorted(values) for key, values in used_steps_by_source.items()}


def _axis(candidate: dict[str, Any], args: argparse.Namespace) -> str:
    step = int(candidate["prepare_step"])
    neck = candidate.get("neck_metric") or {}
    dist = _safe(neck.get("neck_distance_px"), default=999.0)
    sep = _safe(neck.get("lobe_separation_px"))
    if dist <= float(args.selector_neck_distance_threshold) and sep >= float(args.extended_lobe_separation):
        return "resolved_neck_proximal_extended_polarity_axis"
    if step >= int(args.mature_step_threshold):
        if dist <= float(args.selector_neck_distance_threshold):
            return "mature_low_delta_compact_or_unresolved_neck_axis"
        return "mature_low_delta_neck_distant_or_edge_axis"
    if dist <= float(args.selector_neck_distance_threshold):
        return "pre_mature_compact_or_unresolved_control_axis"
    return "pre_mature_high_mass_neck_distant_axis"


def _role_for_axis(axis: str) -> str:
    if axis in {
        "mature_low_delta_compact_or_unresolved_neck_axis",
        "mature_low_delta_neck_distant_or_edge_axis",
    }:
        return "fresh_selector_candidate"
    if axis == "resolved_neck_proximal_extended_polarity_axis":
        return "fresh_resolved_neck_scar_control"
    if axis.startswith("pre_mature"):
        return "fresh_pre_mature_unresolved_control"
    return "other_remaining_prepare"


def _freshness(candidate: dict[str, Any], used_steps_by_source: dict[str, list[int]], args: argparse.Namespace) -> str:
    source = str(candidate["source_run_row_id"])
    step = int(candidate["prepare_step"])
    used_steps = used_steps_by_source.get(source, [])
    if not used_steps:
        return "fresh_selector_candidate_cross_seed_or_load"
    min_gap = min(abs(step - used) for used in used_steps)
    if min_gap <= int(args.adjacent_step_gap):
        return "fresh_selector_candidate_same_source_adjacent"
    return "fresh_selector_candidate_same_source_non_adjacent"


def _candidate_row(candidate: dict[str, Any], used_steps_by_source: dict[str, list[int]], args: argparse.Namespace) -> dict[str, Any]:
    axis = _axis(candidate, args)
    role = _role_for_axis(axis)
    neck = candidate.get("neck_metric") or {}
    pre = candidate.get("pre_polarity_digest") or {}
    pre_mag = pre.get("magnitude") or {}
    row = {
        "candidate_id": candidate["candidate_id"],
        "source_run_row_id": candidate["source_run_row_id"],
        "load_id": candidate["load_id"],
        "seed": int(candidate["seed"]),
        "prepare_step": int(candidate["prepare_step"]),
        "prepare_hash": candidate["prepare_hash"],
        "packet_id": candidate["packet_id"],
        "role": role,
        "observed_pre_split_axis": axis,
        "freshness_class": _freshness(candidate, used_steps_by_source, args),
        "selector_class": candidate.get("selector_class"),
        "selector_score": _safe(candidate.get("selector_score")),
        "neck_distance_px": _safe(neck.get("neck_distance_px"), default=999.0),
        "neck_lobe_separation_px": _safe(neck.get("lobe_separation_px")),
        "neck_signed_balance": _safe(neck.get("signed_balance")),
        "neck_split_axis_alignment_abs": _safe(neck.get("split_axis_alignment_abs")),
        "pre_magnitude_max": _safe(pre_mag.get("max")),
        "pre_magnitude_mean": _safe(pre_mag.get("mean")),
        "pre_magnitude_l1": _safe(pre_mag.get("l1")),
        "pre_field_step": candidate.get("pre_field_step"),
    }
    return row


def _load_remaining(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any], set[str], dict[str, list[int]]]:
    source_manifest = _load_json(_repo(args.step48b_manifest))
    used_ids, used_steps_by_source = _load_used(
        [args.step49j_selection, args.step49l_selection, args.step49n_selection]
    )
    catalog = _candidate_catalog(source_manifest, args)
    remaining = [
        _candidate_row(candidate, used_steps_by_source, args)
        for candidate in catalog
        if str(candidate["candidate_id"]) not in used_ids
    ]
    remaining.sort(key=lambda row: (str(row["role"]), str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])))
    return remaining, source_manifest, used_ids, used_steps_by_source


def _aggregate(rows: list[dict[str, Any]], key: str) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get(key))].append(row)
    out: dict[str, Any] = {}
    for value, items in sorted(grouped.items()):
        loads = sorted({str(row["load_id"]) for row in items})
        sources = sorted({str(row["source_run_row_id"]) for row in items})
        seeds = sorted({int(row["seed"]) for row in items})
        out[value] = {
            "row_count": len(items),
            "load_count": len(loads),
            "source_count": len(sources),
            "seed_count": len(seeds),
            "loads": loads,
            "seeds": seeds,
            "source_run_row_ids": sources,
            "median_prepare_step": float(np.median([int(row["prepare_step"]) for row in items])) if items else None,
            "median_neck_distance": float(np.median([row["neck_distance_px"] for row in items])) if items else None,
            "median_neck_lobe_separation": float(np.median([row["neck_lobe_separation_px"] for row in items])) if items else None,
            "freshness_counts": dict(sorted(Counter(str(row["freshness_class"]) for row in items).items())),
            "axis_counts": dict(sorted(Counter(str(row["observed_pre_split_axis"]) for row in items).items())),
        }
    return out


def _selector_sources(rows: list[dict[str, Any]]) -> dict[str, Any]:
    selectors = [row for row in rows if row["role"] == "fresh_selector_candidate"]
    cross_source = [row for row in selectors if row["freshness_class"] != "fresh_selector_candidate_same_source_adjacent"]
    return {
        "selector_candidate_rows": len(selectors),
        "selector_candidate_source_count": len({str(row["source_run_row_id"]) for row in selectors}),
        "selector_candidate_load_count": len({str(row["load_id"]) for row in selectors}),
        "selector_candidate_seed_count": len({int(row["seed"]) for row in selectors}),
        "cross_source_or_non_adjacent_selector_rows": len(cross_source),
        "cross_source_or_non_adjacent_source_count": len({str(row["source_run_row_id"]) for row in cross_source}),
        "cross_source_or_non_adjacent_load_count": len({str(row["load_id"]) for row in cross_source}),
        "same_source_adjacent_selector_rows": sum(
            1 for row in selectors if row["freshness_class"] == "fresh_selector_candidate_same_source_adjacent"
        ),
    }


def _select_recommended_49p_rows(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    selectors = [row for row in rows if row["role"] == "fresh_selector_candidate"]
    scar = [row for row in rows if row["role"] == "fresh_resolved_neck_scar_control"]
    controls = [row for row in rows if row["role"] == "fresh_pre_mature_unresolved_control"]

    def diverse(items: list[dict[str, Any]], limit: int) -> list[dict[str, Any]]:
        selected: list[dict[str, Any]] = []
        used_sources: set[str] = set()
        for row in sorted(
            items,
            key=lambda item: (
                item["freshness_class"] == "fresh_selector_candidate_same_source_adjacent",
                str(item["load_id"]),
                int(item["seed"]),
                int(item["prepare_step"]),
            ),
        ):
            if len(selected) >= limit:
                break
            source = str(row["source_run_row_id"])
            if source in used_sources and len(used_sources) < limit:
                continue
            selected.append(row)
            used_sources.add(source)
        for row in sorted(items, key=lambda item: (str(item["load_id"]), int(item["seed"]), int(item["prepare_step"]))):
            if len(selected) >= limit:
                break
            if row not in selected:
                selected.append(row)
        return selected

    return {
        "selector_candidates": diverse(selectors, 6),
        "scar_controls": diverse(scar, 2),
        "premature_unresolved_controls": diverse(controls, 2),
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49OSelectorStabilityAvailabilityLadderV33"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49o_selector_stability_availability_extension"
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
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _make_summary(rows: list[dict[str, Any]], used_ids: set[str], used_steps: dict[str, list[int]], args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    role_agg = _aggregate(rows, "role")
    axis_agg = _aggregate(rows, "observed_pre_split_axis")
    freshness_agg = _aggregate(rows, "freshness_class")
    selector_stats = _selector_sources(rows)
    scar_rows = role_agg.get("fresh_resolved_neck_scar_control", {}).get("row_count", 0)
    enough_sources = selector_stats["cross_source_or_non_adjacent_source_count"] >= int(args.min_cross_source_selector_sources)
    enough_loads = selector_stats["selector_candidate_load_count"] >= int(args.min_cross_load_selector_loads)
    assigned = [
        "step49o_selector_stability_availability_classifier",
        "step49o_premature_controls_unresolved_family",
        "step49o_no_recurrent_polarity_generation_yet",
    ]
    if enough_sources and enough_loads:
        verdict = "step49o_stability_pool_available_non_promoting"
        assigned.append("step49o_stability_pool_available")
    else:
        verdict = "step49o_stability_pool_adjacent_only_requires_new_prepare_search_non_promoting"
        assigned.append("step49o_stability_pool_adjacent_only_requires_new_prepare_search")
    if int(scar_rows) == 0:
        assigned.append("step49o_selector_available_but_scar_controls_exhausted")
        if verdict == "step49o_stability_pool_available_non_promoting":
            verdict = "step49o_stability_pool_selector_available_but_scar_controls_exhausted_non_promoting"
    recommended = _select_recommended_49p_rows(rows)
    interpretation = (
        "49O classifies remaining Step48B prepare rows after excluding 49J, 49L, and 49N selections. "
        f"The remaining selector pool has {selector_stats['selector_candidate_rows']} candidate rows across "
        f"{selector_stats['selector_candidate_source_count']} sources, {selector_stats['selector_candidate_seed_count']} seeds, "
        f"and {selector_stats['selector_candidate_load_count']} loads. "
        f"Cross-source or non-adjacent selector evidence includes {selector_stats['cross_source_or_non_adjacent_selector_rows']} rows "
        f"across {selector_stats['cross_source_or_non_adjacent_source_count']} sources. "
        f"Fresh resolved-neck scar controls remaining: {scar_rows}. "
        "This decides whether 49P can be a meaningful stability validation from the current pool. "
        "No recurrence or promotion claim is made."
    )
    summary = {
        "schema_name": "P30Step49OSelectorStabilityAvailabilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49n_summary": _rel(_repo(args.step49n_summary)),
        "method": {
            "mode": "classification_only_remaining_prepare_pool_availability",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "excluded_selection_files": [
                _rel(_repo(args.step49j_selection)),
                _rel(_repo(args.step49l_selection)),
                _rel(_repo(args.step49n_selection)),
            ],
            "used_candidate_id_count": len(used_ids),
            "remaining_candidate_count": len(rows),
            "adjacent_step_gap": int(args.adjacent_step_gap),
        },
        "assigned_classes": assigned,
        "selector_pool_stats": selector_stats,
        "aggregate_by_role": role_agg,
        "aggregate_by_axis": axis_agg,
        "aggregate_by_freshness": freshness_agg,
        "recommended_49p_panel": recommended,
        "remaining_rows": rows,
        "classification": {
            "stability_pool_available": verdict.startswith("step49o_stability_pool_available"),
            "scar_controls_remaining": int(scar_rows),
            "premature_controls_are_unresolved": True,
            "result_interpretation": interpretation,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "availability_not_stability_result": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Run Step 49P as CUDA stability validation from the recommended current-pool panel "
            "if selector diversity is accepted; otherwise run a new prepare-search batch first."
        ),
    }
    return summary, _build_ladder(args)


def _write_outputs(rows: list[dict[str, Any]], summary: dict[str, Any], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49o_classification_ladder_v33.json", ladder)
    (out_root / f"{args.artifact_stem}_remaining_rows.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49O - Selector Stability Availability Classifier",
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
        "## Selector Pool",
        "",
        "```text",
        json.dumps(summary["selector_pool_stats"], indent=2, sort_keys=True),
        "```",
        "",
        "## Role Aggregate",
        "",
        "| role | rows | sources | seeds | loads | median step | freshness | axes |",
        "|---|---:|---:|---:|---:|---:|---|---|",
    ]
    for role, item in summary["aggregate_by_role"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['source_count']} | {item['seed_count']} | "
            f"{item['load_count']} | {_fmt(item['median_prepare_step'])} | "
            f"{json.dumps(item['freshness_counts'], sort_keys=True)} | "
            f"{json.dumps(item['axis_counts'], sort_keys=True)} |"
        )
    lines.extend(
        [
            "",
            "## Recommended 49P Panel",
            "",
            "```text",
        ]
    )
    for group, items in summary["recommended_49p_panel"].items():
        lines.append(f"{group}:")
        for row in items:
            lines.append(
                f"  {row['load_id']} seed{row['seed']} step{row['prepare_step']} "
                f"{row['observed_pre_split_axis']} {row['freshness_class']}"
            )
    lines.extend(
        [
            "```",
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
            "49O is classification-only over remaining prepare rows.",
            "It decides whether 49P can be a meaningful stability validation from the current pool.",
            "No recurrent polarity generation, identity, abundance, learning, collapse, or basin claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    rows, _source_manifest, used_ids, used_steps = _load_remaining(args)
    summary, ladder = _make_summary(rows, used_ids, used_steps, args)
    _write_outputs(rows, summary, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
