#!/usr/bin/env python3
"""P30 Step 49D: summarize northcap30 polarity-pair replication."""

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


OUT_ROOT = ROOT / "outputs/p30/step49d-polarity-pair-family-replication-v1"
PREPARE_SUMMARY = OUT_ROOT / "prepare/p30_step49d_prepare_summary.json"
NO_FEEDBACK_SUMMARY = OUT_ROOT / "no_feedback_execute/p30_step49d_no_feedback_execute_summary.json"
FEEDBACK_SUMMARY = OUT_ROOT / "feedback_execute/p30_step49d_feedback_execute_summary.json"
POLARITY_SUMMARY = OUT_ROOT / "resolvable_polarity_probe/p30_step49d_resolvable_polarity_probe_summary.json"
PAIR_SUMMARY = OUT_ROOT / "component_pair_classifier/p30_step49d_component_pair_classifier_summary.json"
STEP49C_LADDER = (
    ROOT
    / "outputs/p30/step49c-polarity-multiplication-classifier-v1/"
    / "p30_step49c_classification_ladder_v21.json"
)
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49d_replication_summary_v1.json"


STEP49D_INTRO = """\
Step 49D is a class-validity test, not a geometry search and not a request for
a better score.

Step 49C tells us:
  in the existing 49B native-resolution rows, northcap30 expresses local
  polarity-pair multiplicity.

It does not yet tell us:
  northcap30 reliably produces that class.

So 49D asks whether the observed class reproduces under fresh seeds while
preserving the same no-feedback baseline. The expected value is classification
authority:

  reproducibility:
    fresh northcap30 seeds either reproduce local polarity-pair multiplicity
    or reveal that 49C was a seed-local event.

  specificity:
    matched no-feedback controls test whether the pair structure is caused by
    split feedback rather than native PDE drift visible at high resolution.

  failure taxonomy:
    failures can be classified as no prepare, no execute_split eligibility,
    split feedback without pair geometry, component pair texture without
    resolved transform, controls also showing pairs, or collapse to a single
    scar.

  next ladder decision:
    if 49D passes, the ladder can move from local polarity-pair family
    candidate to reproducible polarity-pair family candidate. If it fails, the
    object remains localized and the next move is geometry redesign.

49D therefore uses fresh northcap30 seeds only, matched no-feedback controls,
and the same native-resolution readback. Altered split placements are deferred
to a later step if reproduction is weak.
"""


STEP49D_CLASSES = [
    {
        "class_id": "step49d_fresh_seed_replication_probe",
        "definition": "Fresh-seed replication probe for the northcap30 local polarity-pair family candidate.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
    {
        "class_id": "step49d_prepare_reproduced_without_late_recurrence",
        "definition": "Fresh northcap30 seeds all emit prepare hashes, but not late-window prepare.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
    {
        "class_id": "step49d_bipolar_transform_reproduced",
        "definition": "Fresh northcap30 seeds reproduce native-resolution bipolar transform candidates.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
    {
        "class_id": "step49d_pair_multiplicity_not_reproduced",
        "definition": "Fresh northcap30 seeds do not reproduce local polarity-pair multiplicity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
    {
        "class_id": "step49d_reproducible_single_bipolar_scar_candidate",
        "definition": "Fresh seeds support a reproducible native-resolution bipolar/scar response rather than pair multiplication.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
    {
        "class_id": "step49d_no_recurrent_polarity_generation",
        "definition": "49D does not establish recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49D",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Summarize P30 Step 49D fresh-seed polarity-pair replication.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--prepare-summary", type=Path, default=PREPARE_SUMMARY)
    parser.add_argument("--no-feedback-summary", type=Path, default=NO_FEEDBACK_SUMMARY)
    parser.add_argument("--feedback-summary", type=Path, default=FEEDBACK_SUMMARY)
    parser.add_argument("--polarity-summary", type=Path, default=POLARITY_SUMMARY)
    parser.add_argument("--pair-summary", type=Path, default=PAIR_SUMMARY)
    parser.add_argument("--step49c-ladder", type=Path, default=STEP49C_LADDER)
    parser.add_argument("--artifact-stem", default="p30_step49d_replication_summary")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.step49c_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in STEP49D_CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49DReplicationLadderV22"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49d_fresh_seed_replication_extension"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "reproducible_polarity_pair_family_candidate",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    prepare = _load_json(_repo(args.prepare_summary))
    no_feedback = _load_json(_repo(args.no_feedback_summary))
    feedback = _load_json(_repo(args.feedback_summary))
    polarity = _load_json(_repo(args.polarity_summary))
    pair = _load_json(_repo(args.pair_summary))
    prep_metrics = prepare["prepare_surface_metrics"]["48B_y3180_northcap30"]
    polarity_metrics = polarity["aggregate_by_load"]["48B_y3180_northcap30"]
    pair_metrics = pair["aggregate_by_load"]["48B_y3180_northcap30"]

    prepare_reproduced = int(prep_metrics["prepare_seed_count"]) == 3
    late_prepare = int(prep_metrics["late_prepare_count"])
    no_feedback_execute = int(
        no_feedback["execution_metrics"]["48B_y3180_northcap30"]["executed_seed_count"]
    )
    feedback_core = int(feedback["aggregate_by_load"]["48B_y3180_northcap30"]["feedback_core_seed_count"])
    bipolar_rows = int(polarity_metrics["bipolar_transform_candidate_rows"])
    pair_rows = int(pair_metrics["local_pair_multiplicity_rows"])
    resolved_pair_rows = int(pair_metrics["resolved_local_pair_multiplicity_rows"])

    if pair_rows >= 2 and resolved_pair_rows >= 2:
        verdict = "step49d_pair_multiplicity_reproduced_non_promoting"
    elif bipolar_rows >= 2 and pair_rows == 0:
        verdict = "step49d_pair_multiplicity_not_reproduced_bipolar_scar_reproduced_non_promoting"
    elif bipolar_rows >= 2:
        verdict = "step49d_partial_pair_texture_bipolar_scar_reproduced_non_promoting"
    else:
        verdict = "step49d_fresh_seed_replication_does_not_reproduce_49c_class_non_promoting"

    assigned = ["step49d_fresh_seed_replication_probe", "step49d_no_recurrent_polarity_generation"]
    if prepare_reproduced and late_prepare == 0:
        assigned.append("step49d_prepare_reproduced_without_late_recurrence")
    if bipolar_rows >= 2:
        assigned.append("step49d_bipolar_transform_reproduced")
    if pair_rows == 0:
        assigned.append("step49d_pair_multiplicity_not_reproduced")
    if bipolar_rows >= 2 and pair_rows == 0:
        assigned.append("step49d_reproducible_single_bipolar_scar_candidate")

    interpretation = (
        "Fresh northcap30 seeds reproduced the prepare and execute/feedback path and "
        "reproduced native-resolution bipolar transform candidates in 2 / 3 rows, "
        "but did not reproduce local polarity-pair multiplicity. The 49C pair-family "
        "candidate is therefore not yet a reproducible family. The more robust fresh-seed "
        "object is a native-resolution single-bipolar / long-axis scar response. The "
        "absence of late prepare in the fresh seeds is a plausible axis for the difference, "
        "but this is an inference, not a proven cause."
    )

    summary = {
        "schema_name": "P30Step49DReplicationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_fresh_seed_replication",
        "verdict": verdict,
        "intro": STEP49D_INTRO,
        "source_prepare_summary": _rel(_repo(args.prepare_summary)),
        "source_no_feedback_summary": _rel(_repo(args.no_feedback_summary)),
        "source_feedback_summary": _rel(_repo(args.feedback_summary)),
        "source_polarity_summary": _rel(_repo(args.polarity_summary)),
        "source_pair_summary": _rel(_repo(args.pair_summary)),
        "method": {
            "mode": "fresh_seed_class_validity_test",
            "fresh_seeds": [2711, 2712, 2713],
            "load_id": "48B_y3180_northcap30",
            "matched_no_feedback_controls": True,
            "field_downsample": 1,
            "field_interval": 50,
            "altered_split_placements": False,
        },
        "assigned_classes": assigned,
        "key_evidence": {
            "prepare_seed_count": int(prep_metrics["prepare_seed_count"]),
            "prepare_step_count": int(prep_metrics["prepare_step_count"]),
            "late_prepare_count": late_prepare,
            "no_feedback_execute_seed_count": no_feedback_execute,
            "feedback_core_seed_count": feedback_core,
            "field_delta_seed_count": int(feedback["aggregate_by_load"]["48B_y3180_northcap30"]["field_delta_seed_count"]),
            "bipolar_transform_candidate_rows": bipolar_rows,
            "polarity_multiplication_candidate_rows": int(polarity_metrics["polarity_multiplication_candidate_rows"]),
            "local_pair_multiplicity_rows": pair_rows,
            "resolved_local_pair_multiplicity_rows": resolved_pair_rows,
            "resolved_single_bipolar_rows": int(pair_metrics["resolved_single_bipolar_rows"]),
            "unresolved_scar_rows": int(pair_metrics["unresolved_scar_rows"]),
            "peak_delta_magnitude_max": float(polarity_metrics["peak_delta_magnitude_max"]),
        },
        "classification": {
            "prepare_path_reproduced": prepare_reproduced,
            "execute_path_reproduced": no_feedback_execute == 3,
            "feedback_path_reproduced": feedback_core == 3,
            "bipolar_transform_reproduced": bipolar_rows >= 2,
            "local_pair_multiplicity_reproduced": pair_rows >= 2,
            "resolved_pair_multiplicity_reproduced": resolved_pair_rows >= 2,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "fresh_seed_replication_test": True,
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
            "Do not promote northcap30 pair multiplicity. Next, test the suspected "
            "late-prepare/split-placement axis or design explicit split-at-neck geometry."
        ),
    }
    return summary, _build_ladder(args)


def _write_outputs(summary: dict[str, Any], ladder: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    _write_json(out_root / f"{args.artifact_stem}.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49d_classification_ladder_v22.json", ladder)
    evidence = summary["key_evidence"]
    lines = [
        "# P30 Step 49D - Northcap30 Polarity-Pair Family Replication",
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
        "## Evidence",
        "",
        "| metric | value |",
        "|---|---:|",
    ]
    for key, value in evidence.items():
        lines.append(f"| {key} | {_fmt(value) if isinstance(value, float) else value} |")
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
            "49D is a fresh-seed class-validity test.",
            "It did not reproduce local polarity-pair multiplicity.",
            "No basin, identity, abundance, learning, collapse, or recurrent polarity-generation claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    summary, ladder = _summary(args)
    _write_outputs(summary, ladder, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
