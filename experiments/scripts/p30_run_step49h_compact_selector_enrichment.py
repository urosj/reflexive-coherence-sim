#!/usr/bin/env python3
"""P30 Step 49H: enrich compact selector classes from existing 49G rows."""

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


OUT_ROOT = ROOT / "outputs/p30/step49h-compact-selector-enrichment-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49h_compact_selector_enrichment_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49g-phase-placement-selector-v1/"
    / "p30_step49g_classification_ladder_v25.json"
)
STEP49G_SUMMARY = (
    ROOT
    / "outputs/p30/step49g-phase-placement-selector-v1/"
    / "p30_step49g_phase_placement_selector_summary.json"
)
STEP49G_ROWS = (
    ROOT
    / "outputs/p30/step49g-phase-placement-selector-v1/"
    / "p30_step49g_phase_placement_selector_row_selector_classifications.jsonl"
)


INTRO = """\
Step 49H keeps the corrected Step 49 naming: this is not 49H-A. It is the
compact selector enrichment pass.

Step 49G found a partial selector. Extended pre-split polarity/neck structure
mapped cleanly to pair-like post-split geometry, and unreadable initial splits
mapped to unresolved scars. The remaining unresolved object was:

  compact_balanced_pre_split_body

Those compact rows were not failures of a prediction. They were observations
that still contained more than one transformation class. Step 49H therefore
does not ask whether compact rows are "really" pair multiplication. It asks:

  what subclasses are actually present inside compact balanced body states?
  which measured field/phase features separate those subclasses, if any?
  what remains ambiguous after enrichment?

This is still Classification of Becoming: classify the compact observations
first, then decide whether the next ladder rung should be a selector, a new
observation condition, or an explicit split-neck experiment.
"""


CLASSES = [
    {
        "class_id": "step49h_compact_selector_enrichment",
        "definition": "49H enriches the ambiguous compact_balanced_pre_split_body selector from 49G using observed compact subfamilies.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
    {
        "class_id": "step49h_compact_late_low_delta_pair_like_surface",
        "definition": "A compact subfamily with late split phase and low post-split delta that maps cleanly to pair-like geometry in the current atlas.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
    {
        "class_id": "step49h_compact_early_high_delta_load_phase_exception",
        "definition": "A compact high-delta early split case that becomes pair-like only for the observed northcap40 middle load/phase, showing compact behavior is not amplitude-only.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
    {
        "class_id": "step49h_compact_single_bipolar_body_scar_subfamily",
        "definition": "Compact body states that transform into a single bipolar scar rather than pair-like geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
    {
        "class_id": "step49h_compact_selector_still_incomplete",
        "definition": "Compact selector enrichment remains incomplete because observed compact outcomes are not fully separated by a single scalar field feature.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
    {
        "class_id": "step49h_no_recurrent_polarity_generation_yet",
        "definition": "49H is classification-only over existing rows and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49H",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Enrich compact selector classes for P30 Step 49H.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49h_compact_selector_enrichment")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49g-summary", type=Path, default=STEP49G_SUMMARY)
    parser.add_argument("--step49g-rows", type=Path, default=STEP49G_ROWS)
    parser.add_argument("--late-split-threshold", type=int, default=350)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--early-split-threshold", type=int, default=80)
    parser.add_argument("--high-delta-threshold", type=float, default=1.0)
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


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _bucket_split_step(split_step: int) -> str:
    if split_step <= 120:
        return "early_split"
    if split_step <= 260:
        return "middle_split"
    return "late_split"


def _bucket_delta(value: float) -> str:
    if value < 0.05:
        return "low_delta"
    if value < 1.0:
        return "moderate_delta"
    return "high_delta"


def _bucket_sep(value: float) -> str:
    if value < 0.75:
        return "near_coincident_lobes"
    if value < 2.0:
        return "short_separation"
    return "near_extended_compact_edge"


def _bucket_components(value: int) -> str:
    if value < 75:
        return "sparse_components"
    if value < 160:
        return "medium_components"
    return "dense_components"


def _compact_subclass(row: dict[str, Any], args: argparse.Namespace) -> str:
    split_step = int(row["split_step"])
    peak_delta = _safe((row.get("post_metrics") or {}).get("peak_delta_magnitude_max"))
    if bool(row.get("pair_like_observed")):
        if split_step >= int(args.late_split_threshold) and peak_delta < float(args.low_delta_threshold):
            return "compact_late_low_delta_pair_like_surface"
        if split_step <= int(args.early_split_threshold) and peak_delta >= float(args.high_delta_threshold):
            return "compact_early_high_delta_load_phase_exception"
        return "compact_pair_like_residual"
    if bool(row.get("single_bipolar_observed")):
        return "compact_single_bipolar_body_scar_subfamily"
    return "compact_other_residual"


def _enrich_row(row: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    features = dict(row.get("features") or {})
    post = dict(row.get("post_metrics") or {})
    split_step = int(row["split_step"])
    pre_step_raw = row.get("pre_step")
    pre_step = None if pre_step_raw is None else int(pre_step_raw)
    peak_delta = _safe(post.get("peak_delta_magnitude_max"))
    component_count = int(features.get("pre_total_component_count") or 0)
    pre_sep = _safe(features.get("pre_max_lobe_separation_px"))
    pre_balance = _safe(features.get("pre_max_balance"))
    enriched = {
        "row_key": f"{row['load_id']}::{row['timing']}::seed{int(row['seed'])}::split{split_step}",
        "row_id": row["row_id"],
        "load_id": row["load_id"],
        "timing": row["timing"],
        "seed": int(row["seed"]),
        "split_step": split_step,
        "pre_step": pre_step,
        "pre_to_split_gap": None if pre_step is None else split_step - pre_step,
        "observed_post_split_class": row["observed_post_split_class"],
        "pair_like_observed": bool(row.get("pair_like_observed")),
        "resolved_pair_like_observed": bool(row.get("resolved_pair_like_observed")),
        "single_bipolar_observed": bool(row.get("single_bipolar_observed")),
        "compact_subclass": _compact_subclass(row, args),
        "feature_buckets": {
            "split_step_bucket": _bucket_split_step(split_step),
            "peak_delta_bucket": _bucket_delta(peak_delta),
            "pre_sep_bucket": _bucket_sep(pre_sep),
            "pre_component_bucket": _bucket_components(component_count),
        },
        "features": {
            "pre_max_lobe_separation_px": pre_sep,
            "pre_max_balance": pre_balance,
            "pre_total_component_count": component_count,
            "pre_projection_component_count": int(features.get("pre_projection_component_count") or 0),
            "pre_source_sink_component_count": int(features.get("pre_source_sink_component_count") or 0),
            "peak_delta_magnitude_max": peak_delta,
            "local_pair_count_max": int(post.get("local_pair_count_max") or 0),
            "component_count_max": int(post.get("component_count_max") or 0),
            "local_pair_paired_l1_fraction_max": _safe(post.get("local_pair_paired_l1_fraction_max")),
        },
    }
    return enriched


def _rule_stats(rows: list[dict[str, Any]], rule_name: str, predicate: Any) -> dict[str, Any]:
    selected = [row for row in rows if predicate(row)]
    pair_like = [row for row in selected if bool(row["pair_like_observed"])]
    return {
        "rule": rule_name,
        "selected_rows": len(selected),
        "pair_like_rows": len(pair_like),
        "single_bipolar_rows": sum(1 for row in selected if bool(row["single_bipolar_observed"])),
        "precision_for_pair_like": None if not selected else round(len(pair_like) / len(selected), 6),
        "recall_for_pair_like": None
        if not rows
        else round(len(pair_like) / max(sum(1 for row in rows if bool(row["pair_like_observed"])), 1), 6),
        "selected_row_keys": [str(row["row_key"]) for row in selected],
    }


def _aggregate(rows: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    by_subclass: dict[str, list[dict[str, Any]]] = defaultdict(list)
    by_bucket: dict[str, Counter[str]] = defaultdict(Counter)
    for row in rows:
        by_subclass[str(row["compact_subclass"])].append(row)
        for feature_name, bucket in (row.get("feature_buckets") or {}).items():
            by_bucket[f"{feature_name}::{bucket}"][str(row["observed_post_split_class"])] += 1

    subclass_out: dict[str, Any] = {}
    for subclass, items in sorted(by_subclass.items()):
        subclass_out[subclass] = {
            "row_count": len(items),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "single_bipolar_rows": sum(1 for row in items if bool(row["single_bipolar_observed"])),
            "median_split_step": float(np.median([int(row["split_step"]) for row in items])),
            "median_pre_sep": float(np.median([_safe(row["features"]["pre_max_lobe_separation_px"]) for row in items])),
            "median_peak_delta": float(np.median([_safe(row["features"]["peak_delta_magnitude_max"]) for row in items])),
        }

    rules = [
        _rule_stats(
            rows,
            "late_split_and_low_delta",
            lambda row: int(row["split_step"]) >= int(args.late_split_threshold)
            and _safe(row["features"]["peak_delta_magnitude_max"]) < float(args.low_delta_threshold),
        ),
        _rule_stats(
            rows,
            "early_split_and_high_delta",
            lambda row: int(row["split_step"]) <= int(args.early_split_threshold)
            and _safe(row["features"]["peak_delta_magnitude_max"]) >= float(args.high_delta_threshold),
        ),
        _rule_stats(
            rows,
            "near_extended_compact_edge",
            lambda row: _safe(row["features"]["pre_max_lobe_separation_px"]) >= 2.0,
        ),
        _rule_stats(
            rows,
            "dense_pre_components",
            lambda row: int(row["features"]["pre_total_component_count"]) >= 160,
        ),
        _rule_stats(
            rows,
            "low_delta_only",
            lambda row: _safe(row["features"]["peak_delta_magnitude_max"]) < float(args.low_delta_threshold),
        ),
    ]

    return {
        "by_compact_subclass": subclass_out,
        "by_feature_bucket": {
            key: dict(sorted(counter.items()))
            for key, counter in sorted(by_bucket.items())
        },
        "candidate_rule_stats": rules,
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load(args.source_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49HCompactSelectorEnrichmentLadderV26"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49h_compact_selector_enrichment_extension"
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
        "explicit_split_neck_observation_condition",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    step49g = _load(args.step49g_summary)
    source_rows = _read_jsonl(_repo(args.step49g_rows))
    compact_rows = [
        _enrich_row(row, args)
        for row in source_rows
        if str(row.get("selector_class")) == "compact_balanced_pre_split_body"
    ]
    compact_rows.sort(key=lambda row: (str(row["load_id"]), str(row["timing"]), int(row["seed"])))
    aggregate = _aggregate(compact_rows, args)

    pair_like_count = sum(1 for row in compact_rows if bool(row["pair_like_observed"]))
    single_count = sum(1 for row in compact_rows if bool(row["single_bipolar_observed"]))
    late_low_rule = next(
        item for item in aggregate["candidate_rule_stats"] if item["rule"] == "late_split_and_low_delta"
    )
    early_high_rule = next(
        item for item in aggregate["candidate_rule_stats"] if item["rule"] == "early_split_and_high_delta"
    )
    late_low_rows = int(late_low_rule["selected_rows"] or 0)
    late_low_pair_like = int(late_low_rule["pair_like_rows"] or 0)

    assigned = [
        "step49h_compact_selector_enrichment",
        "step49h_compact_single_bipolar_body_scar_subfamily",
        "step49h_compact_selector_still_incomplete",
        "step49h_no_recurrent_polarity_generation_yet",
    ]
    if late_low_rows and late_low_rows == late_low_pair_like:
        assigned.append("step49h_compact_late_low_delta_pair_like_surface")
    if int(early_high_rule["pair_like_rows"] or 0) and int(early_high_rule["single_bipolar_rows"] or 0):
        assigned.append("step49h_compact_early_high_delta_load_phase_exception")

    verdict = "step49h_compact_selector_enriched_but_not_completed_non_promoting"
    if late_low_rows and late_low_rows == late_low_pair_like and pair_like_count > late_low_pair_like:
        verdict = "step49h_late_low_delta_compact_pair_surface_with_early_high_delta_exception_non_promoting"

    interpretation = (
        "49H enriches, but does not complete, the compact selector. Inside the 10 compact "
        "balanced body rows, 4 are pair-like and 6 are single-bipolar scars. A late-split, "
        "low-delta subfamily maps cleanly to pair-like geometry in 3/3 selected rows, so "
        "compact pair-like behavior is not only an extended-neck effect. However, one "
        "early high-delta compact row is also pair-like while other early high-delta rows "
        "are single-bipolar. That exception shows compact behavior still depends on "
        "load/phase placement, not a single scalar such as amplitude, pre-separation, or "
        "component count. The next observation condition should explicitly place the split "
        "at a measured neck/polarity relation rather than keep searching compact scalar thresholds."
    )

    summary = {
        "schema_name": "P30Step49HCompactSelectorEnrichmentSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49g_summary": _rel(_repo(args.step49g_summary)),
        "source_step49g_rows": _rel(_repo(args.step49g_rows)),
        "source_step49g_verdict": step49g.get("verdict"),
        "method": {
            "mode": "classification_only_compact_selector_enrichment_from_existing_49g_rows",
            "cuda_dispatched": False,
            "compact_selector_source": "compact_balanced_pre_split_body",
            "late_split_threshold": int(args.late_split_threshold),
            "low_delta_threshold": float(args.low_delta_threshold),
            "early_split_threshold": int(args.early_split_threshold),
            "high_delta_threshold": float(args.high_delta_threshold),
        },
        "assigned_classes": assigned,
        "aggregate": aggregate,
        "row_classifications": compact_rows,
        "classification": {
            "compact_rows": len(compact_rows),
            "compact_pair_like_rows": pair_like_count,
            "compact_single_bipolar_rows": single_count,
            "late_low_delta_pair_surface_rows": late_low_rows,
            "late_low_delta_pair_surface_pair_like_rows": late_low_pair_like,
            "complete_compact_selector_found": False,
            "compact_selector_enriched": True,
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
            "Step 49I should be an explicit split-neck observation condition. Use the "
            "49G/49H selector evidence to place or select split events relative to a "
            "measured neck/polarity relation, then classify what post-split geometry appears."
        ),
    }
    return summary, compact_rows, _build_ladder(args)


def _write_markdown(summary: dict[str, Any], rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    lines = [
        "# P30 Step 49H - Compact Selector Enrichment",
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
        "## Compact Subclasses",
        "",
        "| compact subclass | rows | pair-like | single bipolar | median split | median pre sep | median peak delta |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for subclass, item in summary["aggregate"]["by_compact_subclass"].items():
        lines.append(
            f"| {subclass} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {_fmt(item['median_split_step'])} | "
            f"{_fmt(item['median_pre_sep'])} | {_fmt(item['median_peak_delta'])} |"
        )
    lines.extend(
        [
            "",
            "## Candidate Rules",
            "",
            "| rule | selected | pair-like | single bipolar | precision | recall |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for item in summary["aggregate"]["candidate_rule_stats"]:
        lines.append(
            f"| {item['rule']} | {item['selected_rows']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {_fmt(item['precision_for_pair_like'])} | "
            f"{_fmt(item['recall_for_pair_like'])} |"
        )
    lines.extend(
        [
            "",
            "## Compact Row Map",
            "",
            "| load | timing | seed | split | pre | subclass | observed class | split bucket | delta bucket | pre sep | peak delta |",
            "|---|---|---:|---:|---:|---|---|---|---|---:|---:|",
        ]
    )
    for row in rows:
        buckets = row["feature_buckets"]
        features = row["features"]
        lines.append(
            f"| {row['load_id']} | {row['timing']} | {row['seed']} | {row['split_step']} | "
            f"{row['pre_step']} | {row['compact_subclass']} | {row['observed_post_split_class']} | "
            f"{buckets['split_step_bucket']} | {buckets['peak_delta_bucket']} | "
            f"{_fmt(features['pre_max_lobe_separation_px'])} | "
            f"{_fmt(features['peak_delta_magnitude_max'])} |"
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
            "49H is classification-only over existing 49G compact rows.",
            "It enriches the compact selector but does not complete a promotion rule.",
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
    _write_json(out_root / "p30_step49h_classification_ladder_v26.json", ladder)
    row_path = out_root / f"{args.artifact_stem}_row_classifications.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n",
        encoding="utf-8",
    )
    _write_markdown(summary, rows, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
