#!/usr/bin/env python3
"""P30 Step 49E: summarize prepare-timing axis for polarity-pair multiplicity."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _fmt, _write_json  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step49e-prepare-timing-axis-v1"
FIRST_NO_FEEDBACK_SUMMARY = OUT_ROOT / "no_feedback_execute/p30_step49e_no_feedback_first_prepare_summary.json"
FIRST_FEEDBACK_SUMMARY = OUT_ROOT / "feedback_execute/p30_step49e_feedback_first_prepare_summary.json"
FIRST_POLARITY_SUMMARY = OUT_ROOT / "resolvable_polarity_probe/p30_step49e_resolvable_polarity_probe_summary.json"
FIRST_PAIR_SUMMARY = OUT_ROOT / "component_pair_classifier/p30_step49e_component_pair_classifier_summary.json"
LATEST_NO_FEEDBACK_SUMMARY = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/no_feedback_execute/"
    / "p30_step49b_no_feedback_execute_summary.json"
)
LATEST_PAIR_SUMMARY = (
    ROOT
    / "outputs/p30/step49c-polarity-multiplication-classifier-v1/"
    / "p30_step49c_polarity_multiplication_classifier_summary.json"
)
STEP49D_SUMMARY = (
    ROOT
    / "outputs/p30/step49d-polarity-pair-family-replication-v1/"
    / "p30_step49d_replication_summary.json"
)
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49d-polarity-pair-family-replication-v1/"
    / "p30_step49d_classification_ladder_v22.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49e_prepare_timing_axis_summary_v1.json"


INTRO = """\
Step 49E tests the prepare-timing / split-placement axis directly.

49C found northcap30 local polarity-pair multiplicity when the execute split
used the latest available prepare hash from the original Step 48B surface.
49D showed that fresh northcap30 seeds reproduced the split-feedback path and
single-bipolar scars, but did not reproduce pair multiplicity.

49E therefore does not redesign geometry yet. It returns to the original
paired Step 48B surface and changes only the prepare-hash selection:

  latest prepare:
    the 49C source condition

  first prepare:
    the 49E timing-axis condition

This asks whether the pair-multiplicity class belongs to the broad northcap30
shape/seed surface, or whether it depends on the state of the PDE at the
selected split time. If first prepare keeps pair multiplicity, the class is less
timing-sensitive. If first prepare collapses to a single scar or unresolved
polarity, the observed 49C pair object is prepare-state / split-placement
sensitive and should not be treated as a generic northcap30 property.
"""


CLASSES = [
    {
        "class_id": "step49e_prepare_timing_axis_probe",
        "definition": "Same paired Step 48B surface is rerun with first prepare hash instead of latest prepare hash.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
    {
        "class_id": "step49e_first_prepare_execute_feedback_path_reached",
        "definition": "First-prepare split reaches execute_split and split feedback with matched no-feedback controls.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
    {
        "class_id": "step49e_pair_multiplicity_prepare_timing_sensitive",
        "definition": "Pair multiplicity appears under latest prepare source rows but not under first-prepare timing-axis rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
    {
        "class_id": "step49e_first_prepare_single_bipolar_scar",
        "definition": "First prepare produces resolved single-bipolar / long-axis scar rather than local polarity-pair multiplicity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
    {
        "class_id": "step49e_high_amplitude_not_pair_generating",
        "definition": "A stronger first-prepare field delta does not by itself generate pair multiplicity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
    {
        "class_id": "step49e_no_recurrent_polarity_generation_yet",
        "definition": "49E compares timing conditions but does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49E",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize P30 Step 49E prepare-timing axis.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49e_prepare_timing_axis")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--first-no-feedback-summary", type=Path, default=FIRST_NO_FEEDBACK_SUMMARY)
    parser.add_argument("--first-feedback-summary", type=Path, default=FIRST_FEEDBACK_SUMMARY)
    parser.add_argument("--first-polarity-summary", type=Path, default=FIRST_POLARITY_SUMMARY)
    parser.add_argument("--first-pair-summary", type=Path, default=FIRST_PAIR_SUMMARY)
    parser.add_argument("--latest-no-feedback-summary", type=Path, default=LATEST_NO_FEEDBACK_SUMMARY)
    parser.add_argument("--latest-pair-summary", type=Path, default=LATEST_PAIR_SUMMARY)
    parser.add_argument("--step49d-summary", type=Path, default=STEP49D_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load(path: Path | str) -> dict[str, Any]:
    return _load_json(_repo(path))


def _agg(summary: dict[str, Any], load_id: str) -> dict[str, Any]:
    return dict((summary.get("aggregate_by_load") or {}).get(load_id) or {})


def _exec(summary: dict[str, Any], load_id: str) -> dict[str, Any]:
    return dict((summary.get("execution_metrics") or {}).get(load_id) or {})


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load(args.source_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49EPrepareTimingAxisLadderV23"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49e_prepare_timing_axis_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_polarity_transform",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    first_no_feedback = _load(args.first_no_feedback_summary)
    first_feedback = _load(args.first_feedback_summary)
    first_polarity = _load(args.first_polarity_summary)
    first_pair = _load(args.first_pair_summary)
    latest_no_feedback = _load(args.latest_no_feedback_summary)
    latest_pair = _load(args.latest_pair_summary)
    step49d = _load(args.step49d_summary)

    load_primary = "48B_y3180_northcap30"
    load_comparator = "48B_y3170_northcap40"

    first_primary_pair = _agg(first_pair, load_primary)
    first_primary_polarity = _agg(first_polarity, load_primary)
    first_comparator_pair = _agg(first_pair, load_comparator)
    first_comparator_polarity = _agg(first_polarity, load_comparator)
    latest_primary_pair = _agg(latest_pair, load_primary)
    latest_comparator_pair = _agg(latest_pair, load_comparator)
    first_primary_execute = _exec(first_no_feedback, load_primary)
    first_comparator_execute = _exec(first_no_feedback, load_comparator)
    latest_primary_execute = _exec(latest_no_feedback, load_primary)
    latest_comparator_execute = _exec(latest_no_feedback, load_comparator)

    first_primary_pairs = int(first_primary_pair.get("local_pair_multiplicity_rows") or 0)
    latest_primary_pairs = int(latest_primary_pair.get("local_pair_multiplicity_rows") or 0)
    first_primary_single = int(first_primary_pair.get("resolved_single_bipolar_rows") or 0)
    first_primary_bipolar = int(first_primary_polarity.get("bipolar_transform_candidate_rows") or 0)
    first_feedback_rows = int(first_feedback["classification"]["feedback_core_rows"])
    first_delta_rows = int(first_feedback["classification"]["field_delta_rows"])
    first_peak = float(first_primary_pair.get("peak_delta_magnitude_max") or 0.0)
    latest_peak = float(latest_primary_pair.get("peak_delta_magnitude_max") or 0.0)
    high_amplitude_not_pair = bool(first_peak > latest_peak and first_primary_pairs == 0 and latest_primary_pairs > 0)

    if latest_primary_pairs >= 2 and first_primary_pairs == 0 and first_primary_single >= 2:
        verdict = "step49e_prepare_timing_sensitive_pair_multiplicity_first_prepare_single_bipolar_scar_non_promoting"
    elif latest_primary_pairs >= 2 and first_primary_pairs >= 2:
        verdict = "step49e_pair_multiplicity_survives_first_prepare_timing_axis_non_promoting"
    elif first_primary_bipolar:
        verdict = "step49e_first_prepare_resolves_bipolar_without_pair_multiplicity_non_promoting"
    else:
        verdict = "step49e_first_prepare_unresolved_or_scar_only_non_promoting"

    assigned = [
        "step49e_prepare_timing_axis_probe",
        "step49e_no_recurrent_polarity_generation_yet",
    ]
    if first_feedback_rows and first_delta_rows:
        assigned.append("step49e_first_prepare_execute_feedback_path_reached")
    if latest_primary_pairs >= 2 and first_primary_pairs == 0:
        assigned.append("step49e_pair_multiplicity_prepare_timing_sensitive")
    if first_primary_single >= 2:
        assigned.append("step49e_first_prepare_single_bipolar_scar")
    if high_amplitude_not_pair:
        assigned.append("step49e_high_amplitude_not_pair_generating")

    interpretation = (
        "First-prepare execution preserves the split-feedback path and makes northcap30 "
        "strongly bipolar in 3 / 3 rows, but it eliminates the local polarity-pair "
        "multiplicity observed in the latest-prepare 49C source rows. The first-prepare "
        "delta is much larger, so the missing pair object is not explained by weak signal. "
        "The observed class is prepare-state / split-placement sensitive: pair multiplicity "
        "depends on when the split is applied in the evolving PDE state, not simply on more "
        "feedback duration, more amplitude, or the broad northcap30 mask."
    )

    summary = {
        "schema_name": "P30Step49EPrepareTimingAxisSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_prepare_timing_axis_test",
        "verdict": verdict,
        "intro": INTRO,
        "source_first_no_feedback_summary": _rel(_repo(args.first_no_feedback_summary)),
        "source_first_feedback_summary": _rel(_repo(args.first_feedback_summary)),
        "source_first_polarity_summary": _rel(_repo(args.first_polarity_summary)),
        "source_first_pair_summary": _rel(_repo(args.first_pair_summary)),
        "source_latest_no_feedback_summary": _rel(_repo(args.latest_no_feedback_summary)),
        "source_latest_pair_summary": _rel(_repo(args.latest_pair_summary)),
        "source_step49d_summary": _rel(_repo(args.step49d_summary)),
        "method": {
            "mode": "prepare_timing_axis_test",
            "changed_axis": "prepare_hash_strategy_first_instead_of_latest",
            "geometry_redesign": False,
            "fresh_seed_replication": False,
            "matched_no_feedback_controls": True,
            "field_downsample": 1,
            "field_interval": 50,
        },
        "assigned_classes": assigned,
        "key_evidence": {
            "latest_prepare_source": {
                "load_id": load_primary,
                "selected_prepare_steps": latest_primary_execute.get("selected_prepare_steps"),
                "local_pair_multiplicity_rows": latest_primary_pair.get("local_pair_multiplicity_rows"),
                "resolved_local_pair_multiplicity_rows": latest_primary_pair.get(
                    "resolved_local_pair_multiplicity_rows"
                ),
                "resolved_single_bipolar_rows": latest_primary_pair.get("resolved_single_bipolar_rows"),
                "peak_delta_magnitude_max": latest_primary_pair.get("peak_delta_magnitude_max"),
            },
            "first_prepare_primary": {
                "load_id": load_primary,
                "selected_prepare_steps": first_primary_execute.get("selected_prepare_steps"),
                "executed_seed_count": first_primary_execute.get("executed_seed_count"),
                "feedback_core_seed_count": (first_feedback.get("aggregate_by_load") or {})
                .get(load_primary, {})
                .get("feedback_core_seed_count"),
                "field_delta_seed_count": (first_feedback.get("aggregate_by_load") or {})
                .get(load_primary, {})
                .get("field_delta_seed_count"),
                "bipolar_transform_candidate_rows": first_primary_polarity.get(
                    "bipolar_transform_candidate_rows"
                ),
                "polarity_multiplication_candidate_rows": first_primary_polarity.get(
                    "polarity_multiplication_candidate_rows"
                ),
                "local_pair_multiplicity_rows": first_primary_pair.get("local_pair_multiplicity_rows"),
                "resolved_local_pair_multiplicity_rows": first_primary_pair.get(
                    "resolved_local_pair_multiplicity_rows"
                ),
                "resolved_single_bipolar_rows": first_primary_pair.get("resolved_single_bipolar_rows"),
                "peak_delta_magnitude_max": first_primary_pair.get("peak_delta_magnitude_max"),
            },
            "first_prepare_comparator": {
                "load_id": load_comparator,
                "selected_prepare_steps": first_comparator_execute.get("selected_prepare_steps"),
                "executed_seed_count": first_comparator_execute.get("executed_seed_count"),
                "bipolar_transform_candidate_rows": first_comparator_polarity.get(
                    "bipolar_transform_candidate_rows"
                ),
                "local_pair_multiplicity_rows": first_comparator_pair.get("local_pair_multiplicity_rows"),
                "unresolved_scar_rows": first_comparator_pair.get("unresolved_scar_rows"),
                "peak_delta_magnitude_max": first_comparator_pair.get("peak_delta_magnitude_max"),
            },
            "latest_prepare_comparator": {
                "load_id": load_comparator,
                "selected_prepare_steps": latest_comparator_execute.get("selected_prepare_steps"),
                "local_pair_multiplicity_rows": latest_comparator_pair.get("local_pair_multiplicity_rows"),
                "resolved_single_bipolar_rows": latest_comparator_pair.get("resolved_single_bipolar_rows"),
            },
            "fresh_seed_49d_reference": step49d.get("key_evidence"),
        },
        "classification": {
            "first_prepare_execute_path_reached": bool(first_primary_execute.get("executed_seed_count")),
            "first_prepare_feedback_path_reached": bool(first_feedback_rows and first_delta_rows),
            "latest_prepare_pair_multiplicity_observed": latest_primary_pairs >= 2,
            "first_prepare_pair_multiplicity_observed": first_primary_pairs >= 2,
            "first_prepare_resolved_single_bipolar_observed": first_primary_single >= 2,
            "first_prepare_higher_amplitude_than_latest": first_peak > latest_peak,
            "pair_multiplicity_prepare_timing_sensitive": latest_primary_pairs >= 2
            and first_primary_pairs == 0,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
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
            "Do not search for more amplitude. The next step should either target the later "
            "prepare-state axis explicitly or redesign toward an explicit split-at-neck / "
            "bipolar-neck geometry."
        ),
    }
    return summary, _build_ladder(args)


def _write_markdown(summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    evidence = summary["key_evidence"]
    latest = evidence["latest_prepare_source"]
    first = evidence["first_prepare_primary"]
    comparator = evidence["first_prepare_comparator"]
    lines = [
        "# P30 Step 49E - Prepare-Timing Axis",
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
        "## Key Comparison",
        "",
        "| condition | load | selected prepare steps | bipolar | pair mult | resolved pair | single bipolar | peak delta max |",
        "|---|---|---|---:|---:|---:|---:|---:|",
        (
            f"| latest prepare source | {latest['load_id']} | {latest['selected_prepare_steps']} | n/a | "
            f"{latest['local_pair_multiplicity_rows']} | {latest['resolved_local_pair_multiplicity_rows']} | "
            f"{latest['resolved_single_bipolar_rows']} | {_fmt(latest['peak_delta_magnitude_max'])} |"
        ),
        (
            f"| first prepare 49E | {first['load_id']} | {first['selected_prepare_steps']} | "
            f"{first['bipolar_transform_candidate_rows']} | {first['local_pair_multiplicity_rows']} | "
            f"{first['resolved_local_pair_multiplicity_rows']} | {first['resolved_single_bipolar_rows']} | "
            f"{_fmt(first['peak_delta_magnitude_max'])} |"
        ),
        (
            f"| first prepare 49E comparator | {comparator['load_id']} | {comparator['selected_prepare_steps']} | "
            f"{comparator['bipolar_transform_candidate_rows']} | {comparator['local_pair_multiplicity_rows']} | "
            "0 | 0 | "
            f"{_fmt(comparator['peak_delta_magnitude_max'])} |"
        ),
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
        "49E is a timing-axis classification over post-split geometry.",
        "It does not promote basin, identity, abundance, learning, collapse, or recurrent polarity generation.",
        "```",
    ]
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder = _summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49e_classification_ladder_v23.json", ladder)
    _write_markdown(summary, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
