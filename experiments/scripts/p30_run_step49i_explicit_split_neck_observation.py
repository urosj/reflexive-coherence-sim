#!/usr/bin/env python3
"""P30 Step 49I: audit whether explicit split-neck observation is expressible in v22."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step49i-explicit-split-neck-observation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49i_explicit_split_neck_observation_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49h-compact-selector-enrichment-v1/"
    / "p30_step49h_classification_ladder_v26.json"
)
STEP49H_SUMMARY = (
    ROOT
    / "outputs/p30/step49h-compact-selector-enrichment-v1/"
    / "p30_step49h_compact_selector_enrichment_summary.json"
)
SIM_V22 = ROOT / "simulations/active/simulation-v22-cuda.py"


INTRO = """\
Step 49I uses the corrected step naming: this is 49I, not 49H-B.

49G/49H say the next useful object is an explicit split-neck observation
condition: place or select split events relative to a measured polarity neck,
then classify the post-split geometry. Before running CUDA, 49I checks whether
that condition is actually expressible by v22 as implemented.

The point is not to ask whether split-neck placement would be desirable. It is
to separate three implementation surfaces:

  event/action target coordinates,
  prepare-hash selection over existing field states,
  split-feedback coefficient geometry.

If v22 only supports selection over observed prepare states, 49I should say so.
If it supports direct feedback-neck placement, then the next run can use that
control. The audit keeps the P30 rule intact: prove what v22 actually does, not
what we wish the split layer meant.
"""


CLASSES = [
    {
        "class_id": "step49i_explicit_split_neck_observation_boundary",
        "definition": "49I audits whether explicit split-neck observation can be expressed with current v22 split-feedback machinery.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
    {
        "class_id": "step49i_event_action_targets_are_coordinate_aware",
        "definition": "Appendix-C action preview/seedable telemetry includes primary daughter target coordinates derived from normal-form candidate geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
    {
        "class_id": "step49i_prepare_hash_selection_is_available",
        "definition": "v22 execute_split can select a prepared state by expected prepare hash, so timing/state selection is available.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
    {
        "class_id": "step49i_feedback_neck_direct_placement_not_expressible_in_v22",
        "definition": "The current split-feedback coefficient map is not directly placed at measured target/neck coordinates.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
    {
        "class_id": "step49i_selector_only_split_neck_possible_in_v22",
        "definition": "Within unchanged v22, split-neck work can only select existing prepare states and classify their relation to measured necks; it cannot impose feedback-neck placement.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
    {
        "class_id": "step49i_no_cuda_dispatched_due_to_control_boundary",
        "definition": "49I does not dispatch CUDA because direct split-neck placement is not exposed as a current v22 control.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49I",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 49I explicit split-neck observation boundary.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49i_explicit_split_neck_observation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49h-summary", type=Path, default=STEP49H_SUMMARY)
    parser.add_argument("--sim-v22", type=Path, default=SIM_V22)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load(path: Path | str) -> dict[str, Any]:
    return _load_json(_repo(path))


def _line_of(text: str, pattern: str) -> int | None:
    for idx, line in enumerate(text.splitlines(), start=1):
        if pattern in line:
            return idx
    return None


def _block(text: str, start_pattern: str, end_pattern: str) -> str:
    start = text.find(start_pattern)
    if start < 0:
        return ""
    end = text.find(end_pattern, start)
    if end < 0:
        return text[start:]
    return text[start:end]


def _code_audit(sim_path: Path) -> dict[str, Any]:
    text = sim_path.read_text(encoding="utf-8")
    action_block = _block(text, "def _build_action_preview_payload", "def _build_action_seedable_payload")
    prepare_hash_block = _block(text, "def _split_prepare_hash_payload", "def _split_prepare_hash_value")
    feedback_map_block = _block(text, "def _build_split_feedback_maps", "def _split_feedback_core_state_for_step")
    feedback_resolve_block = _block(text, "def _resolve_appendix_c_split_feedback", "def _apply_appendix_c_semantic_layers")
    schedule_call = _block(text, "_schedule_split_feedback_latch(", "payload.update")
    coefficient_basis_match = re.search(
        r"coefficient_map_basis\s*=\s*\{(?P<body>.*?)\n\s*\}",
        feedback_resolve_block,
        flags=re.DOTALL,
    )
    coefficient_basis_body = coefficient_basis_match.group("body") if coefficient_basis_match else ""

    facts = {
        "action_preview_uses_normal_form_candidate_xy": all(
            token in action_block
            for token in [
                "normal_form_authoritative_best_candidate_x",
                "normal_form_authoritative_best_candidate_y",
                "normal_form_authoritative_daughter_distance_hat",
                "centroids = [[c0x, c0y], [c1x, c1y]]",
            ]
        ),
        "prepare_hash_includes_primary_daughter_targets": "primary_daughter_targets" in prepare_hash_block,
        "feedback_map_constructed_centered_from_digest": all(
            token in feedback_map_block
            for token in [
                "cx = 0.5 * float(nx - 1)",
                "cy = 0.5 * float(ny - 1)",
                "_digest_unit_interval(seed_digest, \"theta\")",
                "neck_overlap = torch.clamp(4.0 * w1 * w2",
            ]
        ),
        "coefficient_map_basis_includes_primary_targets": "primary_targets" in coefficient_basis_body,
        "coefficient_map_digest_has_priority_as_seed": (
            "seed_digest=(coefficient_map_digest or owner_mask_digest or daughter_footprint_digest or packet_id)"
            in schedule_call
        ),
        "owner_and_daughter_digests_include_primary_targets": (
            "primary_targets" in feedback_resolve_block
            and "owner_mask_basis" in feedback_resolve_block
            and "daughter_footprint_basis" in feedback_resolve_block
        ),
    }
    direct_feedback_neck_placement = bool(
        facts["action_preview_uses_normal_form_candidate_xy"]
        and facts["prepare_hash_includes_primary_daughter_targets"]
        and facts["feedback_map_constructed_centered_from_digest"]
        and facts["coefficient_map_basis_includes_primary_targets"]
        and not facts["coefficient_map_digest_has_priority_as_seed"]
    )
    selector_only_available = bool(
        facts["action_preview_uses_normal_form_candidate_xy"]
        and facts["prepare_hash_includes_primary_daughter_targets"]
        and facts["feedback_map_constructed_centered_from_digest"]
        and not direct_feedback_neck_placement
    )

    return {
        "sim_v22": _rel(sim_path),
        "facts": facts,
        "line_references": {
            "action_preview": _line_of(text, "def _build_action_preview_payload"),
            "prepare_hash_payload": _line_of(text, "def _split_prepare_hash_payload"),
            "feedback_map_builder": _line_of(text, "def _build_split_feedback_maps"),
            "feedback_resolver": _line_of(text, "def _resolve_appendix_c_split_feedback"),
            "coefficient_map_basis": _line_of(text, "coefficient_map_basis = {"),
            "feedback_latch_seed_priority": _line_of(
                text,
                "seed_digest=(coefficient_map_digest or owner_mask_digest or daughter_footprint_digest or packet_id)",
            ),
        },
        "direct_feedback_neck_placement_expressible": direct_feedback_neck_placement,
        "selector_only_split_neck_condition_available": selector_only_available,
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load(args.source_ladder)
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49IExplicitSplitNeckObservationLadderV27"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49i_explicit_split_neck_observation_boundary_extension"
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
        "direct_feedback_neck_placement",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _summary(args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    step49h = _load(args.step49h_summary)
    audit = _code_audit(_repo(args.sim_v22))
    facts = audit["facts"]
    direct = bool(audit["direct_feedback_neck_placement_expressible"])
    selector_only = bool(audit["selector_only_split_neck_condition_available"])

    assigned = [
        "step49i_explicit_split_neck_observation_boundary",
        "step49i_no_cuda_dispatched_due_to_control_boundary",
    ]
    if facts["action_preview_uses_normal_form_candidate_xy"]:
        assigned.append("step49i_event_action_targets_are_coordinate_aware")
    if facts["prepare_hash_includes_primary_daughter_targets"]:
        assigned.append("step49i_prepare_hash_selection_is_available")
    if not direct:
        assigned.append("step49i_feedback_neck_direct_placement_not_expressible_in_v22")
    if selector_only:
        assigned.append("step49i_selector_only_split_neck_possible_in_v22")

    verdict = "step49i_explicit_split_neck_observation_boundary_non_promoting"
    if selector_only and not direct:
        verdict = "step49i_direct_feedback_neck_placement_not_expressible_selector_only_boundary_non_promoting"
    elif direct:
        verdict = "step49i_direct_feedback_neck_placement_expressible_ready_for_cuda_observation"

    interpretation = (
        "49I finds an implementation boundary before running a new CUDA condition. "
        "v22 action/prepare telemetry is coordinate-aware: action preview derives "
        "daughter target coordinates from the normal-form candidate, and the prepare "
        "hash includes primary daughter targets. But the split-feedback coefficient "
        "map is not directly placed at those coordinates. The map builder creates a "
        "centered two-lobe coefficient field from a digest, and the digest used to "
        "seed that map is coefficient_map_digest first; that basis does not include "
        "primary_targets. Therefore unchanged v22 supports selector-only split-neck "
        "work, not direct feedback-neck placement. The next v22-safe experiment can "
        "select prepare hashes whose observed event/action target lies near a measured "
        "polarity neck, then classify the result. A true placement intervention would "
        "require an explicit new simulator/policy branch, not a hidden P30 edit."
    )

    summary = {
        "schema_name": "P30Step49IExplicitSplitNeckObservationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_implementation_boundary_audit_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49h_summary": _rel(_repo(args.step49h_summary)),
        "source_step49h_verdict": step49h.get("verdict"),
        "method": {
            "mode": "implementation_backed_observation_condition_audit",
            "cuda_dispatched": False,
            "simulator_modified": False,
            "simulator_source": _rel(_repo(args.sim_v22)),
        },
        "assigned_classes": assigned,
        "code_audit": audit,
        "classification": {
            "direct_feedback_neck_placement_expressible_in_v22": direct,
            "selector_only_split_neck_condition_available_in_v22": selector_only,
            "event_action_coordinates_available": bool(facts["action_preview_uses_normal_form_candidate_xy"]),
            "prepare_hash_can_select_targeted_state": bool(facts["prepare_hash_includes_primary_daughter_targets"]),
            "feedback_map_directly_uses_primary_targets": bool(
                facts["coefficient_map_basis_includes_primary_targets"]
            ),
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only_no_cuda": True,
            "simulator_v22_unchanged": True,
            "post_split_geometry_not_run_in_49i": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Within unchanged v22, run a selector-only split-neck cohort: select prepare hashes "
            "whose action target/primary daughter relation is nearest a measured polarity neck, "
            "then execute the existing feedback layer and classify outcomes. Do not describe it "
            "as direct feedback-neck placement unless v22 is explicitly branched."
        ),
    }
    return summary, _build_ladder(args)


def _write_markdown(summary: dict[str, Any], args: argparse.Namespace) -> None:
    out_root = _repo(args.out_root)
    audit = summary["code_audit"]
    facts = audit["facts"]
    lines = [
        "# P30 Step 49I - Explicit Split-Neck Observation Boundary",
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
        "## Implementation Read",
        "",
        "| fact | value |",
        "|---|---:|",
    ]
    for key, value in facts.items():
        lines.append(f"| {key} | {str(bool(value)).lower()} |")
    lines.extend(
        [
            "",
            "## Source Line References",
            "",
            "| item | line |",
            "|---|---:|",
        ]
    )
    for key, value in audit["line_references"].items():
        lines.append(f"| {key} | {'' if value is None else value} |")
    lines.extend(
        [
            "",
            "## Classification",
            "",
            "```text",
            summary["classification"]["result_interpretation"],
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "49I does not dispatch CUDA because direct feedback-neck placement is not exposed by unchanged v22.",
            "v22 supports selector-only split-neck work through prepare-hash/event-target selection.",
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
    _write_json(out_root / "p30_step49i_classification_ladder_v27.json", ladder)
    _write_markdown(summary, args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
