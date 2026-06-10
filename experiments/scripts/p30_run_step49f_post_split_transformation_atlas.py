#!/usr/bin/env python3
"""P30 Step 49F: post-split transformation atlas across prepare timing."""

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


OUT_ROOT = ROOT / "outputs/p30/step49f-post-split-transformation-atlas-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49f_post_split_transformation_atlas_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49e-prepare-timing-axis-v1/"
    / "p30_step49e_classification_ladder_v23.json"
)

FIRST_NO_FEEDBACK = (
    ROOT
    / "outputs/p30/step49e-prepare-timing-axis-v1/no_feedback_execute/"
    / "p30_step49e_no_feedback_first_prepare_summary.json"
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

MIDDLE_NO_FEEDBACK = OUT_ROOT / "middle_no_feedback_execute/p30_step49f_middle_no_feedback_execute_summary.json"
MIDDLE_POLARITY = OUT_ROOT / "middle_resolvable_polarity_probe/p30_step49f_middle_resolvable_polarity_probe_summary.json"
MIDDLE_PAIR = OUT_ROOT / "middle_component_pair_classifier/p30_step49f_middle_component_pair_classifier_summary.json"

LATEST_NO_FEEDBACK = (
    ROOT
    / "outputs/p30/step49b-resolvable-polarity-probe-v1/no_feedback_execute/"
    / "p30_step49b_no_feedback_execute_summary.json"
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
Step 49F corrects the Step 49 method back toward Classification of Becoming.

Instead of asking whether a run matches the predicted class "polarity
multiplication", 49F builds an observation atlas:

  run or reuse split-feedback conditions,
  observe the post-split geometry,
  classify what transformation class actually appears,
  then record how much each class resembles multiplication-like behavior.

The variable is prepare timing, not desired outcome. The atlas compares first,
middle, and latest prepare hashes on the same original Step 48B paired surface.
This turns "multiplication" into a resemblance/readiness rung in a broader
post-split transformation ladder.
"""


CLASSES = [
    {
        "class_id": "step49f_post_split_transformation_atlas",
        "definition": "Post-split geometry is classified across prepare timing without treating multiplication as the demanded endpoint.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
    {
        "class_id": "step49f_prepare_timing_phase_transition",
        "definition": "Different prepare timings on the same support surface express different post-split transformation classes.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
    {
        "class_id": "step49f_northcap30_pair_like_middle_latest_single_scar_first",
        "definition": "Northcap30 expresses single-bipolar scar at first prepare and pair-like multiplicity at middle/latest prepare.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
    {
        "class_id": "step49f_northcap40_mixed_timing_surface",
        "definition": "Northcap40 changes from unresolved scar to mixed pair texture/single-bipolar classes across timing.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
    {
        "class_id": "step49f_amplitude_not_transformation_class",
        "definition": "Higher feedback delta amplitude does not imply a more multiplication-like transformation class.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
    {
        "class_id": "step49f_no_recurrent_polarity_generation_yet",
        "definition": "49F is a timing atlas and does not test recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49F",
    },
]


TIMING_ORDER = ["first", "middle", "latest"]
LOADS = ["48B_y3180_northcap30", "48B_y3170_northcap40"]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize P30 Step 49F post-split transformation atlas.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49f_post_split_transformation_atlas")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--first-no-feedback", type=Path, default=FIRST_NO_FEEDBACK)
    parser.add_argument("--first-polarity", type=Path, default=FIRST_POLARITY)
    parser.add_argument("--first-pair", type=Path, default=FIRST_PAIR)
    parser.add_argument("--middle-no-feedback", type=Path, default=MIDDLE_NO_FEEDBACK)
    parser.add_argument("--middle-polarity", type=Path, default=MIDDLE_POLARITY)
    parser.add_argument("--middle-pair", type=Path, default=MIDDLE_PAIR)
    parser.add_argument("--latest-no-feedback", type=Path, default=LATEST_NO_FEEDBACK)
    parser.add_argument("--latest-polarity", type=Path, default=LATEST_POLARITY)
    parser.add_argument("--latest-pair", type=Path, default=LATEST_PAIR)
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


def _class_label(pair: dict[str, Any], polarity: dict[str, Any]) -> str:
    pair_rows = int(pair.get("local_pair_multiplicity_rows") or 0)
    resolved_pair = int(pair.get("resolved_local_pair_multiplicity_rows") or 0)
    single = int(pair.get("resolved_single_bipolar_rows") or 0)
    unresolved = int(pair.get("unresolved_scar_rows") or 0)
    bipolar = int(polarity.get("bipolar_transform_candidate_rows") or 0)
    if pair_rows >= 2 and resolved_pair >= 2:
        return "resolved_pair_multiplicity_like"
    if pair_rows >= 2:
        return "local_pair_multiplicity_like"
    if single >= 2:
        return "single_bipolar_scar"
    if unresolved >= 2:
        return "unresolved_polarity_scar"
    if bipolar:
        return "resolved_bipolar_mixed"
    if pair_rows:
        return "pair_texture_mixed"
    return "weak_or_unclassified_scar"


def _multiplication_resemblance(pair: dict[str, Any], polarity: dict[str, Any]) -> float:
    pair_rows = int(pair.get("local_pair_multiplicity_rows") or 0)
    resolved_pair = int(pair.get("resolved_local_pair_multiplicity_rows") or 0)
    mult = int(polarity.get("polarity_multiplication_candidate_rows") or 0)
    max_pairs = int(pair.get("local_pair_count_max") or 0)
    score = (
        0.35 * min(pair_rows / 3.0, 1.0)
        + 0.35 * min(resolved_pair / 3.0, 1.0)
        + 0.20 * min(mult / 3.0, 1.0)
        + 0.10 * min(max_pairs / 10.0, 1.0)
    )
    return round(float(score), 6)


def _timing_entry(timing: str, load_id: str, no_feedback: dict[str, Any], polarity: dict[str, Any], pair: dict[str, Any]) -> dict[str, Any]:
    exec_item = _exec(no_feedback, load_id)
    polarity_item = _agg(polarity, load_id)
    pair_item = _agg(pair, load_id)
    return {
        "timing": timing,
        "load_id": load_id,
        "selected_prepare_steps": exec_item.get("selected_prepare_steps"),
        "executed_seed_count": exec_item.get("executed_seed_count"),
        "bipolar_transform_candidate_rows": polarity_item.get("bipolar_transform_candidate_rows"),
        "polarity_multiplication_candidate_rows": polarity_item.get("polarity_multiplication_candidate_rows"),
        "still_unresolved_rows": polarity_item.get("still_unresolved_rows"),
        "local_pair_multiplicity_rows": pair_item.get("local_pair_multiplicity_rows"),
        "resolved_local_pair_multiplicity_rows": pair_item.get("resolved_local_pair_multiplicity_rows"),
        "component_pair_texture_without_resolved_transform_rows": pair_item.get(
            "component_pair_texture_without_resolved_transform_rows"
        ),
        "resolved_single_bipolar_rows": pair_item.get("resolved_single_bipolar_rows"),
        "unresolved_scar_rows": pair_item.get("unresolved_scar_rows"),
        "peak_delta_magnitude_max": pair_item.get("peak_delta_magnitude_max"),
        "local_pair_count_max": pair_item.get("local_pair_count_max"),
        "observed_class": _class_label(pair_item, polarity_item),
        "multiplication_resemblance_score": _multiplication_resemblance(pair_item, polarity_item),
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load(args.source_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49FPostSplitTransformationAtlasLadderV24"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49f_observation_atlas_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    first_no_feedback = _load(args.first_no_feedback)
    first_polarity = _load(args.first_polarity)
    first_pair = _load(args.first_pair)
    middle_no_feedback = _load(args.middle_no_feedback)
    middle_polarity = _load(args.middle_polarity)
    middle_pair = _load(args.middle_pair)
    latest_no_feedback = _load(args.latest_no_feedback)
    latest_polarity = _load(args.latest_polarity)
    latest_pair = _load(args.latest_pair)

    sources = {
        "first": (first_no_feedback, first_polarity, first_pair),
        "middle": (middle_no_feedback, middle_polarity, middle_pair),
        "latest": (latest_no_feedback, latest_polarity, latest_pair),
    }
    atlas: dict[str, list[dict[str, Any]]] = {}
    for load_id in LOADS:
        atlas[load_id] = [
            _timing_entry(timing, load_id, *sources[timing])
            for timing in TIMING_ORDER
        ]

    northcap30_classes = [item["observed_class"] for item in atlas["48B_y3180_northcap30"]]
    northcap40_classes = [item["observed_class"] for item in atlas["48B_y3170_northcap40"]]
    northcap30_first = atlas["48B_y3180_northcap30"][0]
    northcap30_middle = atlas["48B_y3180_northcap30"][1]
    northcap30_latest = atlas["48B_y3180_northcap30"][2]

    assigned = [
        "step49f_post_split_transformation_atlas",
        "step49f_prepare_timing_phase_transition",
        "step49f_no_recurrent_polarity_generation_yet",
    ]
    if northcap30_classes == [
        "single_bipolar_scar",
        "local_pair_multiplicity_like",
        "resolved_pair_multiplicity_like",
    ]:
        assigned.append("step49f_northcap30_pair_like_middle_latest_single_scar_first")
    if len(set(northcap40_classes)) > 1:
        assigned.append("step49f_northcap40_mixed_timing_surface")
    if float(northcap30_first["peak_delta_magnitude_max"] or 0.0) > float(
        northcap30_latest["peak_delta_magnitude_max"] or 0.0
    ) and float(northcap30_first["multiplication_resemblance_score"]) < float(
        northcap30_latest["multiplication_resemblance_score"]
    ):
        assigned.append("step49f_amplitude_not_transformation_class")

    verdict = "step49f_observation_atlas_reveals_prepare_timing_transformation_family_non_promoting"
    interpretation = (
        "49F turns the Step 49 branch back into observation-first classification. "
        "Northcap30 is not simply a multiplication candidate or failed multiplication candidate. "
        "Across the same shape/seed surface it expresses a timing-ordered transformation family: "
        "first prepare gives high-amplitude single-bipolar scar, middle prepare gives local "
        "pair-multiplicity-like texture, and latest prepare gives the more resolved pair-like "
        "subclass. Northcap40 follows a different timing surface: unresolved at first, mixed "
        "pair/single behavior at middle, mostly single-bipolar by latest. This means the next "
        "object is phase/placement selection in the evolving PDE state, not more amplitude and "
        "not binary prediction of multiplication."
    )

    summary = {
        "schema_name": "P30Step49FPostSplitTransformationAtlasSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_observation_atlas",
        "verdict": verdict,
        "intro": INTRO,
        "source_summaries": {
            "first_no_feedback": _rel(_repo(args.first_no_feedback)),
            "first_polarity": _rel(_repo(args.first_polarity)),
            "first_pair": _rel(_repo(args.first_pair)),
            "middle_no_feedback": _rel(_repo(args.middle_no_feedback)),
            "middle_polarity": _rel(_repo(args.middle_polarity)),
            "middle_pair": _rel(_repo(args.middle_pair)),
            "latest_no_feedback": _rel(_repo(args.latest_no_feedback)),
            "latest_polarity": _rel(_repo(args.latest_polarity)),
            "latest_pair": _rel(_repo(args.latest_pair)),
        },
        "method": {
            "mode": "observation_first_post_split_transformation_atlas",
            "timing_axis": TIMING_ORDER,
            "loads": LOADS,
            "new_cuda_for_49f": "middle timing only; first and latest reused prior native-resolution runs",
            "multiplication_role": "resemblance/readiness_rung_not_target_class",
        },
        "assigned_classes": assigned,
        "atlas_by_load": atlas,
        "classification": {
            "northcap30_timing_classes": northcap30_classes,
            "northcap40_timing_classes": northcap40_classes,
            "northcap30_first_to_latest_resemblance": [
                northcap30_first["multiplication_resemblance_score"],
                northcap30_middle["multiplication_resemblance_score"],
                northcap30_latest["multiplication_resemblance_score"],
            ],
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "observation_atlas_not_target_promotion": True,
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
            "Classify the phase/placement selector that distinguishes first, middle, and latest "
            "prepare states, or build explicit split-at-neck geometry as an observation condition. "
            "Do not make multiplication the predicted target."
        ),
    }
    return summary, _build_ladder(args)


def _write_markdown(summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    lines = [
        "# P30 Step 49F - Post-Split Transformation Atlas",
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
        "## Atlas",
        "",
        "| load | timing | prepare steps | observed class | resemblance | bipolar | pair mult | resolved pair | single bipolar | unresolved | peak delta max |",
        "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for load_id in LOADS:
        for item in summary["atlas_by_load"][load_id]:
            lines.append(
                f"| {load_id} | {item['timing']} | {item['selected_prepare_steps']} | "
                f"{item['observed_class']} | {_fmt(item['multiplication_resemblance_score'])} | "
                f"{item['bipolar_transform_candidate_rows']} | "
                f"{item['local_pair_multiplicity_rows']} | "
                f"{item['resolved_local_pair_multiplicity_rows']} | "
                f"{item['resolved_single_bipolar_rows']} | "
                f"{item['unresolved_scar_rows']} | "
                f"{_fmt(item['peak_delta_magnitude_max'])} |"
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
            "49F is an observation atlas over post-split transformation classes.",
            "Multiplication is treated as resemblance/readiness, not as the predicted target.",
            "No basin, identity, abundance, learning, collapse, or recurrent polarity-generation claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary, ladder = _summary(args)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49f_classification_ladder_v24.json", ladder)
    _write_markdown(summary, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
