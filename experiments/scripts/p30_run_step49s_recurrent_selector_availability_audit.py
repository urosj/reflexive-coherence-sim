#!/usr/bin/env python3
"""P30 Step 49S: audit recurrent selector availability after 49R feedback."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import statistics
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
OUT_ROOT = ROOT / "outputs/p30/step49s-recurrent-selector-availability-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49s_recurrent_selector_availability_audit_summary_v1.json"


INTRO = """\
Step 49S follows from the Step 49R availability result.

49R changed the state of the ladder: mature non-resolved-neck selector states
were no longer sparse. The fresh prepare surface produced 41 selector-pool rows
across 10 sources and 5 load families, and selected rows validated under
matched no-feedback/feedback execution.

That does not yet mean reproduction, abundance, or recurrent polarity
generation. It only gives us a larger parent-state pool.

49S asks the next observation-first question:

  after the first split-feedback event, does the continuing PDE state keep
  producing new eligible parent-like / seedable states?

This is not a request for a second executed split. In unchanged v22, the
Step 49R execute policy is intentionally selected-hash gated. A later
seedable state should not execute unless it has the selected prepare hash and
remaining policy budget. Therefore the useful 49S object is:

  post-split seedable recurrence
  plus policy/hash-blocked non-execution

If new post-split seedable prepare hashes appear, 49S classifies that as
recurrent selector availability, not recurrent polarity generation. If they do
not appear, 49R was only a larger one-generation parent pool.

The claim ceiling remains P30 diagnostic only. No recurrent polarity
generation, identity, abundance, basin objecthood, learning, or collapse claim
is promoted.
"""


CLASSES = [
    {
        "class_id": "step49s_recurrent_selector_availability_audit",
        "definition": "Classifies whether selected 49R feedback rows produce new post-split seedable states.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_post_split_seedable_recurrence_present",
        "definition": "New post-split seedable action states appear after the selected split-feedback event.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_policy_hash_blocked_recurrent_execute_candidate",
        "definition": "Post-split seedable states carry new prepare hashes and are blocked from execution by selected-hash policy.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_one_generation_parent_pool_only",
        "definition": "Selected rows do not produce post-split seedable recurrence.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_selector_recurrence_available_not_executed",
        "definition": "Selector rows show recurrent seedable availability, but no recurrent split execution is promoted.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_premature_post_split_seedable_leakage",
        "definition": "A pre-mature control row also produces post-split seedable states and remains a boundary/leakage concern.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
    {
        "class_id": "step49s_no_recurrent_polarity_generation_yet",
        "definition": "49S observes recurrent eligibility only; it does not observe recurrent split execution or daughter-regime propagation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49S",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify recurrent selector availability from 49R feedback telemetry.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-step49r-root", type=Path, default=SOURCE_49R_ROOT)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49s_recurrent_selector_availability_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--min-recurrent-selector-rows", type=int, default=4)
    parser.add_argument("--min-recurrent-selector-loads", type=int, default=2)
    parser.add_argument("--min-pair-like-recurrent-selector-rows", type=int, default=4)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> Any:
    with _repo(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _safe_int(value: Any, default: int = -1) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _steps_stats(steps: list[int], split_step: int) -> dict[str, Any]:
    if not steps:
        return {
            "count": 0,
            "first_step": None,
            "last_step": None,
            "first_delta_after_split": None,
            "median_delta_after_split": None,
        }
    deltas = [step - split_step for step in steps]
    return {
        "count": len(steps),
        "first_step": min(steps),
        "last_step": max(steps),
        "first_delta_after_split": min(deltas),
        "median_delta_after_split": statistics.median(deltas),
    }


def _classify_feedback_row(run: dict[str, Any], outcome: dict[str, Any] | None) -> dict[str, Any]:
    split_step = _safe_int(run.get("selected_prepare_step") or run.get("split_step"))
    selected_hash = str(run.get("selected_prepare_hash") or "")
    counters: Counter[str] = Counter()
    event_positive_steps: list[int] = []
    event_admissible_steps: list[int] = []
    seedable_steps: list[int] = []
    packet_admissible_steps: list[int] = []
    new_hash_steps: list[int] = []
    hash_mismatch_steps: list[int] = []
    post_execute_steps: list[int] = []
    feedback_core_steps: list[int] = []
    new_hashes: list[str] = []
    sampled_post_split_steps: set[int] = set()

    hook_stream = _repo(run["hook_stream"])
    for line in hook_stream.read_text(encoding="utf-8").splitlines():
        rec = json.loads(line)
        step = rec.get("step")
        if not isinstance(step, int) or step <= split_step:
            continue
        if "appendix_c_action_status" not in rec:
            continue
        sampled_post_split_steps.add(step)
        if rec.get("appendix_c_event_witness_positive"):
            counters["event_witness_positive"] += 1
            event_positive_steps.append(step)
        if rec.get("appendix_c_event_admissibility_pass"):
            counters["event_admissibility_pass"] += 1
            event_admissible_steps.append(step)
        if rec.get("appendix_c_action_status") == "bifurcation_seedable_only":
            counters["action_seedable"] += 1
            seedable_steps.append(step)
        if rec.get("appendix_c_action_packet_admissible"):
            counters["packet_admissible"] += 1
            packet_admissible_steps.append(step)
        prepare_hash = str(rec.get("appendix_c_split_prepare_hash") or "")
        if prepare_hash and prepare_hash != selected_hash:
            counters["new_prepare_hash"] += 1
            new_hash_steps.append(step)
            new_hashes.append(prepare_hash)
        if rec.get("appendix_c_split_reason") == "prepare_hash_mismatch_execute":
            counters["prepare_hash_mismatch_execute"] += 1
            hash_mismatch_steps.append(step)
        if rec.get("appendix_c_split_status") == "split_executed":
            counters["post_split_execute"] += 1
            post_execute_steps.append(step)
        if rec.get("appendix_c_split_feedback_core_coupling_applied"):
            counters["feedback_core"] += 1
            feedback_core_steps.append(step)

    row_classes = ["step49s_recurrent_selector_availability_audit"]
    if counters["action_seedable"] > 0:
        row_classes.append("step49s_post_split_seedable_recurrence_present")
    else:
        row_classes.append("step49s_one_generation_parent_pool_only")
    if counters["action_seedable"] > 0 and counters["prepare_hash_mismatch_execute"] > 0:
        row_classes.append("step49s_policy_hash_blocked_recurrent_execute_candidate")
    if counters["post_split_execute"] > 0:
        row_classes.append("step49s_post_split_execute_recurrence_observed_unexpected")
    else:
        row_classes.append("step49s_no_recurrent_execute_observed")

    role = str(run.get("row_role") or "")
    pair_like = bool((outcome or {}).get("pair_like_observed"))
    low_delta = bool((outcome or {}).get("low_delta_observed"))
    if role == "non_resolved_neck_selector_candidate" and counters["action_seedable"] > 0:
        row_classes.append("step49s_selector_recurrence_available_not_executed")
    if role == "non_resolved_neck_selector_candidate" and pair_like and counters["action_seedable"] > 0:
        row_classes.append("step49s_pair_like_transform_with_post_split_seedable_recurrence")
    if role == "pre_mature_unresolved_control" and counters["action_seedable"] > 0:
        row_classes.append("step49s_premature_post_split_seedable_leakage")
    row_classes.append("step49s_no_recurrent_polarity_generation_yet")

    return {
        "row_id": run["row_id"],
        "source_prepare_row_id": run.get("source_prepare_row_id"),
        "load_id": run.get("load_id"),
        "seed": _safe_int(run.get("seed")),
        "row_role": role,
        "selection_role": role,
        "split_step": split_step,
        "selected_prepare_hash": selected_hash,
        "observed_post_split_class": (outcome or {}).get("observed_post_split_class"),
        "pair_like_observed": pair_like,
        "low_delta_observed": low_delta,
        "high_delta_observed": bool((outcome or {}).get("high_delta_observed")),
        "sampled_post_split_steps": len(sampled_post_split_steps),
        "event_witness_positive": _steps_stats(event_positive_steps, split_step),
        "event_admissibility_pass": _steps_stats(event_admissible_steps, split_step),
        "action_seedable": _steps_stats(seedable_steps, split_step),
        "packet_admissible": _steps_stats(packet_admissible_steps, split_step),
        "new_prepare_hash": _steps_stats(new_hash_steps, split_step),
        "prepare_hash_mismatch_execute": _steps_stats(hash_mismatch_steps, split_step),
        "post_split_execute": _steps_stats(post_execute_steps, split_step),
        "feedback_core": _steps_stats(feedback_core_steps, split_step),
        "distinct_new_prepare_hash_count": len(set(new_hashes)),
        "new_prepare_hash_examples": sorted(set(new_hashes))[:8],
        "row_classes": row_classes,
    }


def _aggregate(rows: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    def has_seedable(row: dict[str, Any]) -> bool:
        return int(row["action_seedable"]["count"]) > 0

    def has_pair_seedable(row: dict[str, Any]) -> bool:
        return bool(row.get("pair_like_observed")) and has_seedable(row)

    selector_rows = [row for row in rows if row.get("row_role") == "non_resolved_neck_selector_candidate"]
    premature_rows = [row for row in rows if row.get("row_role") == "pre_mature_unresolved_control"]
    recurrent_selector_rows = [row for row in selector_rows if has_seedable(row)]
    pair_like_recurrent_selector_rows = [row for row in selector_rows if has_pair_seedable(row)]
    recurrent_selector_loads = {str(row["load_id"]) for row in recurrent_selector_rows}
    recurrent_selector_seeds = {int(row["seed"]) for row in recurrent_selector_rows}
    policy_hash_blocked_rows = [
        row for row in rows if int(row["prepare_hash_mismatch_execute"]["count"]) > 0
    ]
    post_execute_rows = [row for row in rows if int(row["post_split_execute"]["count"]) > 0]
    premature_seedable_rows = [row for row in premature_rows if has_seedable(row)]

    by_role: dict[str, Any] = {}
    for role, items in sorted(_group(rows, "row_role").items()):
        by_role[role] = _aggregate_group(items)
    by_load: dict[str, Any] = {}
    for load_id, items in sorted(_group(rows, "load_id").items()):
        by_load[load_id] = _aggregate_group(items)

    gate = {
        "passed": (
            len(recurrent_selector_rows) >= int(args.min_recurrent_selector_rows)
            and len(recurrent_selector_loads) >= int(args.min_recurrent_selector_loads)
            and len(pair_like_recurrent_selector_rows) >= int(args.min_pair_like_recurrent_selector_rows)
        ),
        "recurrent_selector_rows": len(recurrent_selector_rows),
        "required_recurrent_selector_rows": int(args.min_recurrent_selector_rows),
        "recurrent_selector_loads": len(recurrent_selector_loads),
        "required_recurrent_selector_loads": int(args.min_recurrent_selector_loads),
        "pair_like_recurrent_selector_rows": len(pair_like_recurrent_selector_rows),
        "required_pair_like_recurrent_selector_rows": int(args.min_pair_like_recurrent_selector_rows),
    }
    return {
        "row_count": len(rows),
        "selector_rows": len(selector_rows),
        "premature_rows": len(premature_rows),
        "recurrent_selector_rows": len(recurrent_selector_rows),
        "pair_like_recurrent_selector_rows": len(pair_like_recurrent_selector_rows),
        "recurrent_selector_loads": sorted(recurrent_selector_loads),
        "recurrent_selector_seeds": sorted(recurrent_selector_seeds),
        "policy_hash_blocked_rows": len(policy_hash_blocked_rows),
        "post_split_execute_rows": len(post_execute_rows),
        "premature_seedable_rows": len(premature_seedable_rows),
        "distinct_new_prepare_hashes_total": sum(int(row["distinct_new_prepare_hash_count"]) for row in rows),
        "gate": gate,
        "by_role": by_role,
        "by_load": by_load,
    }


def _group(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get(key))].append(row)
    return grouped


def _aggregate_group(items: list[dict[str, Any]]) -> dict[str, Any]:
    seedable_rows = [row for row in items if int(row["action_seedable"]["count"]) > 0]
    pair_seedable_rows = [
        row for row in items if bool(row.get("pair_like_observed")) and int(row["action_seedable"]["count"]) > 0
    ]
    return {
        "rows": len(items),
        "seedable_recurrence_rows": len(seedable_rows),
        "pair_like_seedable_recurrence_rows": len(pair_seedable_rows),
        "policy_hash_blocked_rows": sum(1 for row in items if int(row["prepare_hash_mismatch_execute"]["count"]) > 0),
        "post_split_execute_rows": sum(1 for row in items if int(row["post_split_execute"]["count"]) > 0),
        "distinct_new_prepare_hashes": sum(int(row["distinct_new_prepare_hash_count"]) for row in items),
        "row_class_counts": dict(sorted(Counter(cls for row in items for cls in row["row_classes"]).items())),
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49SRecurrentSelectorAvailabilityLadderV37"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49s_recurrent_selector_availability_audit"
    out["classes"] = classes
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "resolved_bipolar_transform_candidate",
        "local_polarity_pair_multiplicity_candidate",
        "prepare_timing_sensitive_transformation_family",
        "phase_placement_selector_candidate",
        "selector_stability_availability",
        "prepare_backed_selector_stability_validation",
        "reproduction_relevant_selector_availability_expansion",
        "post_split_seedable_recurrence",
        "policy_enabled_recurrent_execute",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _post_result_classification(aggregate: dict[str, Any]) -> dict[str, Any]:
    gate = aggregate["gate"]
    classes: dict[str, Any] = {
        "automatic_classification_layer": {
            "class": "post_result_classification_integrated_in_runner",
            "integrated": True,
        },
        "recurrent_selector_availability": {
            "class": (
                "recurrent_selector_availability_candidate_observed_policy_blocked"
                if gate["passed"]
                else "recurrent_selector_availability_not_established"
            ),
            "gate": gate,
            "selector_rows": aggregate["selector_rows"],
            "recurrent_selector_rows": aggregate["recurrent_selector_rows"],
            "pair_like_recurrent_selector_rows": aggregate["pair_like_recurrent_selector_rows"],
            "recurrent_selector_loads": aggregate["recurrent_selector_loads"],
            "recurrent_selector_seeds": aggregate["recurrent_selector_seeds"],
        },
        "execution_boundary": {
            "class": (
                "post_split_seedable_states_policy_hash_blocked_no_recurrent_execute"
                if aggregate["policy_hash_blocked_rows"] and not aggregate["post_split_execute_rows"]
                else "post_split_execute_recurrence_observed"
                if aggregate["post_split_execute_rows"]
                else "no_post_split_seedable_execute_pressure_observed"
            ),
            "policy_hash_blocked_rows": aggregate["policy_hash_blocked_rows"],
            "post_split_execute_rows": aggregate["post_split_execute_rows"],
        },
        "premature_boundary": {
            "class": (
                "premature_post_split_seedable_leakage_present"
                if aggregate["premature_seedable_rows"]
                else "premature_post_split_seedable_leakage_not_observed"
            ),
            "premature_seedable_rows": aggregate["premature_seedable_rows"],
        },
        "claim_boundary": {
            "class": "recurrent_availability_not_recurrent_polarity_generation",
            "recurrent_polarity_generation_promoted": False,
        },
    }
    return classes


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49S - Recurrent Selector Availability Audit",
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
        summary["verdict"],
        "```",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(summary["aggregate"], indent=2, sort_keys=True),
        "```",
        "",
        "## Post-Result Classification",
        "",
        "```json",
        json.dumps(summary["post_result_classification"], indent=2, sort_keys=True),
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
        "49S audits recurrent selector availability only.",
        "It observes post-split seedable recurrence and selected-hash policy blocking.",
        "It does not promote recurrent polarity generation, identity, abundance, basin, learning, or collapse.",
        "```",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    args = _parse_args()
    source_root = _repo(args.source_step49r_root)
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    feedback_manifest = _load_json(source_root / "feedback_execute/p30_step49r_feedback_execute_manifest.json")
    source_summary = _load_json(source_root / "p30_step49r_reproduction_selector_availability_expansion_summary.json")
    source_ladder = _load_json(source_root / "p30_step49r_classification_ladder_v36.json")
    outcomes = _load_jsonl(source_root / "p30_step49r_reproduction_selector_availability_expansion_outcome_rows.jsonl")
    outcome_by_feedback_id = {str(row["feedback_row_id"]): row for row in outcomes}

    rows = [
        _classify_feedback_row(run, outcome_by_feedback_id.get(str(run["row_id"])))
        for run in feedback_manifest.get("runs", [])
        if str(run.get("status")) == "pass"
    ]
    aggregate = _aggregate(rows, args)
    post = _post_result_classification(aggregate)
    gate = aggregate["gate"]
    verdict = (
        "step49s_recurrent_selector_availability_candidate_policy_hash_blocked_non_promoting"
        if gate["passed"]
        else "step49s_recurrent_selector_availability_not_established_non_promoting"
    )
    interpretation = (
        "49S rejects the strict one-generation-parent-pool reading for the selected 49R selector rows. "
        f"{aggregate['recurrent_selector_rows']} / {aggregate['selector_rows']} selected selector rows produced "
        f"post-split seedable recurrence, spanning {len(aggregate['recurrent_selector_loads'])} load families and "
        f"{len(aggregate['recurrent_selector_seeds'])} seeds. "
        f"{aggregate['pair_like_recurrent_selector_rows']} of those were also pair-like in the 49R transform classifier. "
        "The recurrence is policy/hash blocked rather than executed: new prepare hashes appear after the first split, "
        "but unchanged v22 only executes the selected prepare hash. This is recurrent selector availability, not "
        "recurrent polarity generation."
        if gate["passed"]
        else "49S does not find enough post-split seedable recurrence to move beyond the one-generation parent-pool reading."
    )
    assigned_classes = [
        "step49s_recurrent_selector_availability_audit",
        "step49s_no_recurrent_polarity_generation_yet",
    ]
    if gate["passed"]:
        assigned_classes.extend(
            [
                "step49s_post_split_seedable_recurrence_present",
                "step49s_policy_hash_blocked_recurrent_execute_candidate",
                "step49s_selector_recurrence_available_not_executed",
            ]
        )
    else:
        assigned_classes.append("step49s_one_generation_parent_pool_only")
    if aggregate["premature_seedable_rows"]:
        assigned_classes.append("step49s_premature_post_split_seedable_leakage")

    summary = {
        "schema_name": "P30Step49SRecurrentSelectorAvailabilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49r_root": _rel(source_root),
        "source_step49r_verdict": source_summary.get("verdict"),
        "method": {
            "mode": "classification_over_existing_49r_feedback_hook_streams",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "second_execute_required": False,
            "observed_object": "post_split_seedable_recurrence_with_policy_hash_blocking",
        },
        "assigned_classes": assigned_classes,
        "aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "recurrent_selector_availability_candidate": bool(gate["passed"]),
            "recurrent_execute_observed": bool(aggregate["post_split_execute_rows"]),
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Define a policy-enabled recurrent execute probe only after choosing whether the next object is "
            "second-generation execution, daughter-local transform quality, or comparator/null recurrence."
        ),
    }
    ladder = _build_ladder(source_ladder)

    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(args.summary_config, summary)
    _write_json(out_root / "p30_step49s_classification_ladder_v37.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_row_classifications.jsonl", rows)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    print(json.dumps({"verdict": verdict, "aggregate": aggregate, "out_root": _rel(out_root)}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
