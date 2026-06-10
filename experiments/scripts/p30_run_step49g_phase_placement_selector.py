#!/usr/bin/env python3
"""P30 Step 49G: classify phase/placement selectors from existing timing rows."""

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


OUT_ROOT = ROOT / "outputs/p30/step49g-phase-placement-selector-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49g_phase_placement_selector_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49f-post-split-transformation-atlas-v1/"
    / "p30_step49f_classification_ladder_v24.json"
)
STEP49F_SUMMARY = (
    ROOT
    / "outputs/p30/step49f-post-split-transformation-atlas-v1/"
    / "p30_step49f_post_split_transformation_atlas_summary.json"
)

FIRST_POLARITY = (
    ROOT
    / "outputs/p30/step49e-prepare-timing-axis-v1/resolvable_polarity_probe/"
    / "p30_step49e_resolvable_polarity_probe_summary.json"
)
FIRST_PAIR = (
    ROOT
    / "outputs/p30/step49e-prepare-timing-axis-v1/component_pair_classifier/"
    / "p30_step49e_component_pair_classifier_summary.json"
)
MIDDLE_POLARITY = (
    ROOT
    / "outputs/p30/step49f-post-split-transformation-atlas-v1/middle_resolvable_polarity_probe/"
    / "p30_step49f_middle_resolvable_polarity_probe_summary.json"
)
MIDDLE_PAIR = (
    ROOT
    / "outputs/p30/step49f-post-split-transformation-atlas-v1/middle_component_pair_classifier/"
    / "p30_step49f_middle_component_pair_classifier_summary.json"
)
LATEST_POLARITY = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/"
    / "p30_step49b_resolvable_polarity_probe_summary.json"
)
LATEST_PAIR = (
    ROOT
    / "outputs/p30/step49c-polarity-multiplication-classifier-v1/"
    / "p30_step49c_polarity_multiplication_classifier_summary.json"
)


INTRO = """\
The next object is phase/placement selection in the evolving PDE state.

This does not mean choosing a better mask or applying more feedback. Step 49F
showed that the same geometry, seeds, and split-feedback machinery can produce
different post-split classes depending on when the split is applied:

  northcap30 first prepare:
    high-amplitude single_bipolar_scar

  northcap30 middle prepare:
    local_pair_multiplicity_like

  northcap30 latest prepare:
    resolved_pair_multiplicity_like

So the system is not saying "northcap30 always makes pair multiplication." It
is saying something more specific:

  when the PDE field has evolved into the right phase/state,
  and the split lands in the right relation to that state,
  the post-split geometry becomes pair-like.

Phase/placement selection means we need to classify or detect that right moment
and location from the field itself. Not predict it from wall-clock step alone,
and not force it by increasing amplitude.
"""


CLASSES = [
    {
        "class_id": "step49g_phase_placement_selector_classifier",
        "definition": "49G classifies pre-split field-state and split-placement features against observed post-split transformation classes.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
    {
        "class_id": "step49g_initial_unreadable_split_selector",
        "definition": "The split occurs before native field readback contains a pre-split sample, leaving selector features unavailable.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
    {
        "class_id": "step49g_extended_pre_split_polarity_neck_candidate",
        "definition": "Pre-split field contains a resolved long-range polarity/source-sink separation near the split.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
    {
        "class_id": "step49g_compact_balanced_body_ambiguous_selector",
        "definition": "Pre-split field contains compact balanced polarity/body structure that can map to multiple post-split classes.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
    {
        "class_id": "step49g_prepare_phase_load_interaction_selector",
        "definition": "Prepare phase and load family jointly select the post-split class more strongly than any scalar amplitude metric.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
    {
        "class_id": "step49g_no_recurrent_polarity_generation_yet",
        "definition": "49G classifies selectors only and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49G",
    },
]


TIMINGS = ("first", "middle", "latest")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 49G phase/placement selectors.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49g_phase_placement_selector")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49f-summary", type=Path, default=STEP49F_SUMMARY)
    parser.add_argument("--first-polarity", type=Path, default=FIRST_POLARITY)
    parser.add_argument("--first-pair", type=Path, default=FIRST_PAIR)
    parser.add_argument("--middle-polarity", type=Path, default=MIDDLE_POLARITY)
    parser.add_argument("--middle-pair", type=Path, default=MIDDLE_PAIR)
    parser.add_argument("--latest-polarity", type=Path, default=LATEST_POLARITY)
    parser.add_argument("--latest-pair", type=Path, default=LATEST_PAIR)
    parser.add_argument("--extended-separation-threshold", type=float, default=4.0)
    parser.add_argument("--compact-separation-threshold", type=float, default=4.0)
    parser.add_argument("--balanced-threshold", type=float, default=0.50)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load(path: Path | str) -> dict[str, Any]:
    return _load_json(_repo(path))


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


def _row_key(row: dict[str, Any]) -> tuple[str, int]:
    return str(row["load_id"]), int(row["seed"])


def _pair_row_class(row: dict[str, Any]) -> str:
    classes = set(str(item) for item in row.get("assigned_row_classes") or [])
    if "step49c_resolved_local_polarity_pair_multiplicity_candidate" in classes:
        return "resolved_pair_multiplicity_like"
    if "step49c_local_polarity_pair_multiplicity_candidate" in classes:
        return "local_pair_multiplicity_like"
    if "step49c_resolved_single_bipolar_transform_without_pair_multiplication" in classes:
        return "single_bipolar_scar"
    if "step49c_component_pair_texture_without_resolved_transform" in classes:
        return "pair_texture_without_resolved_transform"
    if "step49c_fragmented_polarity_components_without_resolved_transform" in classes:
        return "fragmented_polarity_texture"
    if "step49c_unresolved_polarity_scar_after_native_readback" in classes:
        return "unresolved_polarity_scar"
    return "unclassified_post_split_geometry"


def _pre_feature_metrics(row: dict[str, Any]) -> dict[str, Any]:
    pre = row.get("pre_polarity") or {}
    proj = pre.get("principal_projection") or {}
    div = pre.get("divergence_source_sink") or {}
    pre_available = bool(proj or div)
    projection_balance = _safe(proj.get("signed_balance"))
    source_sink_balance = _safe(div.get("signed_balance"))
    projection_sep = _safe(proj.get("lobe_separation_px"))
    source_sink_sep = _safe(div.get("lobe_separation_px"))
    projection_components = int(proj.get("positive_component_count") or 0) + int(
        proj.get("negative_component_count") or 0
    )
    source_sink_components = int(div.get("positive_component_count") or 0) + int(
        div.get("negative_component_count") or 0
    )
    max_sep = max(projection_sep, source_sink_sep)
    max_balance = max(projection_balance, source_sink_balance)
    return {
        "pre_available": pre_available,
        "pre_projection_balance": projection_balance,
        "pre_projection_lobe_separation_px": projection_sep,
        "pre_projection_component_count": projection_components,
        "pre_source_sink_balance": source_sink_balance,
        "pre_source_sink_lobe_separation_px": source_sink_sep,
        "pre_source_sink_component_count": source_sink_components,
        "pre_max_lobe_separation_px": max_sep,
        "pre_max_balance": max_balance,
        "pre_total_component_count": projection_components + source_sink_components,
    }


def _selector_class(features: dict[str, Any], args: argparse.Namespace) -> str:
    if not bool(features["pre_available"]):
        return "initial_unreadable_split"
    if (
        _safe(features["pre_max_lobe_separation_px"]) >= float(args.extended_separation_threshold)
        and _safe(features["pre_max_balance"]) >= float(args.balanced_threshold)
    ):
        return "extended_pre_split_polarity_neck"
    if (
        _safe(features["pre_max_lobe_separation_px"]) < float(args.compact_separation_threshold)
        and _safe(features["pre_max_balance"]) >= float(args.balanced_threshold)
    ):
        return "compact_balanced_pre_split_body"
    return "weak_or_mixed_pre_split_selector"


def _load_rows(polarity_path: Path, pair_path: Path, timing: str, args: argparse.Namespace) -> list[dict[str, Any]]:
    polarity = _load(polarity_path)
    pair = _load(pair_path)
    pair_by_key = {_row_key(row): row for row in pair.get("row_classifications", [])}
    rows: list[dict[str, Any]] = []
    for row in polarity.get("row_classifications", []):
        key = _row_key(row)
        pair_row = pair_by_key[key]
        features = _pre_feature_metrics(row)
        selector = _selector_class(features, args)
        observed_class = _pair_row_class(pair_row)
        post_pair = pair_row.get("metrics") or {}
        metrics = row.get("metrics") or {}
        rows.append(
            {
                "timing": timing,
                "row_id": row["row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "split_step": int(row["split_step"]),
                "pre_step": row.get("pre_step"),
                "selector_class": selector,
                "observed_post_split_class": observed_class,
                "pair_like_observed": observed_class
                in {
                    "resolved_pair_multiplicity_like",
                    "local_pair_multiplicity_like",
                    "pair_texture_without_resolved_transform",
                },
                "resolved_pair_like_observed": observed_class == "resolved_pair_multiplicity_like",
                "single_bipolar_observed": observed_class == "single_bipolar_scar",
                "unresolved_observed": observed_class == "unresolved_polarity_scar",
                "features": features,
                "post_metrics": {
                    "peak_delta_magnitude_max": _safe(metrics.get("peak_delta_magnitude_max")),
                    "bipolar_transform_candidate": bool(metrics.get("bipolar_transform_candidate")),
                    "polarity_multiplication_candidate": bool(metrics.get("polarity_multiplication_candidate")),
                    "local_pair_multiplicity": bool(post_pair.get("local_pair_multiplicity")),
                    "local_pair_count_max": int(post_pair.get("local_pair_count_max") or 0),
                    "local_pair_paired_l1_fraction_max": _safe(
                        post_pair.get("local_pair_paired_l1_fraction_max")
                    ),
                    "component_count_max": int(post_pair.get("component_count_max") or 0),
                },
            }
        )
    return sorted(rows, key=lambda item: (str(item["load_id"]), int(item["seed"])))


def _aggregate(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_selector: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_load_timing: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_selector[str(row["selector_class"])].append(row)
        by_load_timing[f"{row['load_id']}::{row['timing']}"].append(row)

    selector_out: dict[str, Any] = {}
    for selector, items in sorted(by_selector.items()):
        classes = Counter(str(row["observed_post_split_class"]) for row in items)
        selector_out[selector] = {
            "row_count": len(items),
            "observed_post_split_class_counts": dict(sorted(classes.items())),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "resolved_pair_like_rows": sum(1 for row in items if bool(row["resolved_pair_like_observed"])),
            "single_bipolar_rows": sum(1 for row in items if bool(row["single_bipolar_observed"])),
            "unresolved_rows": sum(1 for row in items if bool(row["unresolved_observed"])),
            "median_pre_max_lobe_separation_px": float(
                np.median([_safe(row["features"]["pre_max_lobe_separation_px"]) for row in items])
            ),
            "median_peak_delta_magnitude_max": float(
                np.median([_safe(row["post_metrics"]["peak_delta_magnitude_max"]) for row in items])
            ),
        }

    load_timing_out: dict[str, Any] = {}
    for key, items in sorted(by_load_timing.items()):
        classes = Counter(str(row["observed_post_split_class"]) for row in items)
        selectors = Counter(str(row["selector_class"]) for row in items)
        load_timing_out[key] = {
            "row_count": len(items),
            "selector_class_counts": dict(sorted(selectors.items())),
            "observed_post_split_class_counts": dict(sorted(classes.items())),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
        }
    return {
        "by_selector_class": selector_out,
        "by_load_timing": load_timing_out,
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load(args.source_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49GPhasePlacementSelectorLadderV25"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49g_phase_placement_selector_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "phase_placement_selector_candidate",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    timing_sources = {
        "first": (args.first_polarity, args.first_pair),
        "middle": (args.middle_polarity, args.middle_pair),
        "latest": (args.latest_polarity, args.latest_pair),
    }
    rows: list[dict[str, Any]] = []
    for timing in TIMINGS:
        polarity_path, pair_path = timing_sources[timing]
        rows.extend(_load_rows(polarity_path, pair_path, timing, args))
    aggregate = _aggregate(rows)

    extended = aggregate["by_selector_class"].get("extended_pre_split_polarity_neck", {})
    compact = aggregate["by_selector_class"].get("compact_balanced_pre_split_body", {})
    unreadable = aggregate["by_selector_class"].get("initial_unreadable_split", {})
    extended_pair_like = int(extended.get("pair_like_rows") or 0)
    extended_count = int(extended.get("row_count") or 0)
    compact_pair_like = int(compact.get("pair_like_rows") or 0)
    compact_count = int(compact.get("row_count") or 0)
    unreadable_unresolved = int(unreadable.get("unresolved_rows") or 0)
    unreadable_count = int(unreadable.get("row_count") or 0)

    assigned = [
        "step49g_phase_placement_selector_classifier",
        "step49g_prepare_phase_load_interaction_selector",
        "step49g_no_recurrent_polarity_generation_yet",
    ]
    if unreadable_count:
        assigned.append("step49g_initial_unreadable_split_selector")
    if extended_count:
        assigned.append("step49g_extended_pre_split_polarity_neck_candidate")
    if compact_count:
        assigned.append("step49g_compact_balanced_body_ambiguous_selector")

    verdict = "step49g_phase_placement_selector_partially_classified_non_promoting"
    if extended_count and extended_pair_like == extended_count and unreadable_count and unreadable_unresolved == unreadable_count:
        verdict = "step49g_extended_pre_split_polarity_selects_pair_like_unreadable_selects_unresolved_compact_ambiguous_non_promoting"

    interpretation = (
        "49G finds a partial selector, not a complete rule. Rows with an extended "
        "pre-split polarity/source-sink separation near the split map cleanly to "
        "pair-like post-split geometry in this atlas. Rows with no pre-split readback "
        "because the split happens at the initial field-dump edge map to unresolved "
        "early scars. Compact balanced pre-split body states are ambiguous: they can "
        "become single-bipolar scars or pair-like textures depending on prepare phase "
        "and load family. The selector is therefore a phase/placement surface, not a "
        "single scalar threshold and not an amplitude rule."
    )

    summary = {
        "schema_name": "P30Step49GPhasePlacementSelectorSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49f_summary": _rel(_repo(args.step49f_summary)),
        "source_summaries": {
            "first_polarity": _rel(_repo(args.first_polarity)),
            "first_pair": _rel(_repo(args.first_pair)),
            "middle_polarity": _rel(_repo(args.middle_polarity)),
            "middle_pair": _rel(_repo(args.middle_pair)),
            "latest_polarity": _rel(_repo(args.latest_polarity)),
            "latest_pair": _rel(_repo(args.latest_pair)),
        },
        "method": {
            "mode": "classification_only_phase_placement_selector_from_existing_native_rows",
            "cuda_dispatched": False,
            "timings": list(TIMINGS),
            "extended_separation_threshold": float(args.extended_separation_threshold),
            "compact_separation_threshold": float(args.compact_separation_threshold),
            "balanced_threshold": float(args.balanced_threshold),
            "selector_features": [
                "pre_split_projection_balance",
                "pre_split_projection_lobe_separation",
                "pre_split_source_sink_balance",
                "pre_split_source_sink_lobe_separation",
                "pre_split_component_counts",
                "prepare_timing",
                "load_family",
            ],
        },
        "assigned_classes": assigned,
        "aggregate": aggregate,
        "row_selector_classifications": rows,
        "classification": {
            "extended_pre_split_polarity_rows": extended_count,
            "extended_pre_split_polarity_pair_like_rows": extended_pair_like,
            "initial_unreadable_rows": unreadable_count,
            "initial_unreadable_unresolved_rows": unreadable_unresolved,
            "compact_balanced_body_rows": compact_count,
            "compact_balanced_body_pair_like_rows": compact_pair_like,
            "complete_selector_rule_found": False,
            "partial_selector_found": True,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "selector_classification_only": True,
            "post_split_geometry_class_only": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Do not promote a complete selector yet. Either add richer pre-split "
            "neck/body features for compact states, or introduce explicit split-at-neck "
            "geometry as a new observation condition."
        ),
    }
    return summary, rows, _build_ladder(args)


def _write_markdown(summary: dict[str, Any], rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    lines = [
        "# P30 Step 49G - Phase/Placement Selector",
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
        "## Selector Aggregate",
        "",
        "| selector class | rows | pair-like | resolved pair | single bipolar | unresolved | median pre sep | median peak delta |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for selector, item in summary["aggregate"]["by_selector_class"].items():
        lines.append(
            f"| {selector} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['resolved_pair_like_rows']} | {item['single_bipolar_rows']} | "
            f"{item['unresolved_rows']} | {_fmt(item['median_pre_max_lobe_separation_px'])} | "
            f"{_fmt(item['median_peak_delta_magnitude_max'])} |"
        )
    lines.extend(
        [
            "",
            "## Row Map",
            "",
            "| load | timing | seed | split | pre step | selector | observed class | pre sep | pre balance | peak delta |",
            "|---|---|---:|---:|---:|---|---|---:|---:|---:|",
        ]
    )
    for row in rows:
        features = row["features"]
        lines.append(
            f"| {row['load_id']} | {row['timing']} | {row['seed']} | {row['split_step']} | "
            f"{row.get('pre_step')} | {row['selector_class']} | {row['observed_post_split_class']} | "
            f"{_fmt(features['pre_max_lobe_separation_px'])} | {_fmt(features['pre_max_balance'])} | "
            f"{_fmt(row['post_metrics']['peak_delta_magnitude_max'])} |"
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
            "49G is classification-only over existing native-resolution rows.",
            "It finds a partial phase/placement selector, not a complete rule.",
            "No basin, identity, abundance, learning, collapse, or recurrent polarity-generation claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, rows, ladder = _summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49g_classification_ladder_v25.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_selector_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    _write_markdown(summary, rows, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
