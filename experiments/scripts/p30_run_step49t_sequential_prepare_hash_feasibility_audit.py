#!/usr/bin/env python3
"""P30 Step 49T: audit sequential prepare-hash feasibility in unchanged v22."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]

SOURCE_49R_ROOT = ROOT / "outputs/p30/step49r-reproduction-selector-availability-expansion-v1"
SOURCE_49S_ROOT = ROOT / "outputs/p30/step49s-recurrent-selector-availability-audit-v1"
OUT_ROOT = ROOT / "outputs/p30/step49t-sequential-prepare-hash-feasibility-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49t_sequential_prepare_hash_feasibility_audit_summary_v1.json"
V22_PATH = ROOT / "simulations/active/simulation-v22-cuda.py"
SPLIT_POLICY_PATH = ROOT / "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_execution_policy_v1.json"
FEEDBACK_POLICY_PATH = (
    ROOT / "experiments/policies/v22/appendix_c_split/p22_appendix_c_split_feedback_execution_policy_v1.json"
)


INTRO = """\
Step 49T follows from the Step 49S boundary.

49S showed that selected 49R feedback rows usually keep producing new
post-split seedable states. Those states carry new prepare hashes and are
therefore correctly blocked by the selected-hash execution policy. The natural
question is whether we should use those new post-split seedable states so that
second splits get executed with the new prepare hashes.

49T investigates that as an implementation-boundary question, not as a CUDA
search. The observation-first object is:

  what can unchanged v22 actually express about sequential split execution?

The critical distinction is:

  a single selected prepare hash can authorize one matching split event
  a post-split prepare hash can identify a later seedable state
  but a second-generation execute requires a policy that lets both be true in
  the same trajectory:

    first parent hash executes
    feedback changes the PDE state
    new post-split hash becomes eligible
    second split executes only after the first split

If unchanged v22 has only one expected prepare hash for the whole run, then
setting the expected hash to a post-split hash would block the first split that
created the post-split state. In that case 49T should not pretend that a rerun
with the new hash proves recurrence. It should classify the missing object as a
sequential split policy layer.

The claim ceiling remains P30 diagnostic only. 49T cannot promote recurrent
polarity generation, identity, abundance, basin objecthood, learning, collapse,
or reproduction.
"""


CLASSES = [
    {
        "class_id": "step49t_sequential_prepare_hash_feasibility_audit",
        "definition": "Audits whether unchanged v22 can express first-hash then post-split-hash execution in one trajectory.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
    {
        "class_id": "step49t_single_expected_hash_boundary_confirmed",
        "definition": "v22 exposes and applies one run-level expected prepare hash for execute_split matching.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
    {
        "class_id": "step49t_post_split_second_hash_panel_available",
        "definition": "49S/49R telemetry contains post-split seedable prepare hashes suitable for a later policy-enabled second-generation panel.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
    {
        "class_id": "step49t_unchanged_v22_cannot_sequence_parent_and_post_split_hash",
        "definition": "Current v22 cannot authorize a parent prepare hash and then switch to selected post-split prepare hashes in the same run.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
    {
        "class_id": "step49t_policy_layer_required_for_recurrent_execute",
        "definition": "Policy-enabled recurrent execute requires explicit sequential hash/generation semantics rather than geometry search alone.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
    {
        "class_id": "step49t_no_recurrent_polarity_generation_yet",
        "definition": "49T audits the execution boundary only; it does not run or promote second-generation geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49T",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit whether unchanged v22 can execute post-split prepare hashes sequentially.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-step49r-root", type=Path, default=SOURCE_49R_ROOT)
    parser.add_argument("--source-step49s-root", type=Path, default=SOURCE_49S_ROOT)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49t_sequential_prepare_hash_feasibility_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--v22-path", type=Path, default=V22_PATH)
    parser.add_argument("--split-policy-path", type=Path, default=SPLIT_POLICY_PATH)
    parser.add_argument("--feedback-policy-path", type=Path, default=FEEDBACK_POLICY_PATH)
    parser.add_argument("--recommended-panel-size", type=int, default=6)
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


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path | str, payload: Any) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path | str, rows: list[dict[str, Any]]) -> None:
    p = _repo(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _line_hits(text: str, needle: str) -> list[int]:
    return [idx for idx, line in enumerate(text.splitlines(), start=1) if needle in line]


def _code_boundary(v22_path: Path, split_policy_path: Path, feedback_policy_path: Path) -> dict[str, Any]:
    v22_text = _repo(v22_path).read_text(encoding="utf-8")
    split_policy = _load_json(split_policy_path)
    feedback_policy = _load_json(feedback_policy_path)

    sequence_tokens = [
        "appendix_c_split_expected_prepare_hashes",
        "appendix_c_split_expected_prepare_hash_sequence",
        "APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH_SEQUENCE",
        "split_generation_index",
        "appendix_c_split_generation",
        "second_generation_prepare_hash",
    ]
    sequence_token_hits = {
        token: _line_hits(v22_text, token)
        for token in sequence_tokens
        if _line_hits(v22_text, token)
    }

    split_contract = split_policy.get("policy_contract", split_policy)
    two_phase = split_contract.get("two_phase_commit_contract", {})

    feedback_contract = feedback_policy.get("policy_contract", feedback_policy)
    prereq = feedback_contract.get("feedback_prerequisite_contract", {})

    cli_lines = _line_hits(v22_text, "--appendix-c-split-expected-prepare-hash")
    global_lines = _line_hits(
        v22_text,
        "APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH = str(ARGS.appendix_c_split_expected_prepare_hash).strip()",
    )
    equality_lines = _line_hits(
        v22_text,
        "APPENDIX_C_SPLIT_EXPECTED_PREPARE_HASH == str(prepare_hash)",
    )
    mismatch_lines = _line_hits(v22_text, "prepare_hash_mismatch_execute")
    executed_lines = _line_hits(v22_text, 'payload["appendix_c_split_status"] = "split_executed"')
    feedback_schedule_lines = _line_hits(v22_text, "_schedule_split_feedback_latch(")

    single_expected_hash = bool(cli_lines and global_lines and equality_lines)
    no_sequence_interface = not bool(sequence_token_hits)
    execute_requires_match = bool(two_phase.get("execute_requires_prepare_hash_match"))
    feedback_requires_match = bool(prereq.get("prepare_hash_match_pass_required"))

    return {
        "source_files": {
            "v22": _rel(v22_path),
            "split_policy": _rel(split_policy_path),
            "feedback_policy": _rel(feedback_policy_path),
        },
        "line_evidence": {
            "expected_prepare_hash_cli_arg": cli_lines,
            "expected_prepare_hash_global_assignment": global_lines,
            "single_hash_equality_check": equality_lines,
            "prepare_hash_mismatch_execute": mismatch_lines[:8],
            "split_executed_status": executed_lines,
            "split_feedback_latch_scheduler": feedback_schedule_lines[:8],
        },
        "policy_evidence": {
            "split_execute_requires_prepare_hash_match": execute_requires_match,
            "feedback_prepare_hash_match_required": feedback_requires_match,
        },
        "sequence_token_hits": sequence_token_hits,
        "classification": {
            "single_expected_hash_boundary_confirmed": single_expected_hash,
            "sequence_interface_present": not no_sequence_interface,
            "execute_requires_prepare_hash_match": execute_requires_match,
            "feedback_requires_prepare_hash_match": feedback_requires_match,
            "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run": (
                False if single_expected_hash and no_sequence_interface and execute_requires_match else None
            ),
        },
    }


def _extract_second_hash_candidates(
    *,
    feedback_manifest: dict[str, Any],
    outcomes_by_feedback_id: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    candidates: list[dict[str, Any]] = []
    for run in feedback_manifest.get("runs", []):
        if str(run.get("status")) != "pass":
            continue
        hook_stream = _repo(run.get("hook_stream", ""))
        if not hook_stream.exists():
            continue
        selected_hash = str(run.get("selected_prepare_hash") or "")
        split_step = int(run.get("selected_prepare_step") or run.get("split_step") or -1)
        outcome = outcomes_by_feedback_id.get(str(run.get("row_id")), {})
        seen_hashes: dict[str, dict[str, Any]] = {}
        for line in hook_stream.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            step = rec.get("step")
            if not isinstance(step, int) or step <= split_step:
                continue
            if rec.get("appendix_c_action_status") != "bifurcation_seedable_only":
                continue
            prepare_hash = str(rec.get("appendix_c_split_prepare_hash") or "")
            if not prepare_hash or prepare_hash == selected_hash:
                continue
            if prepare_hash in seen_hashes:
                continue
            row_role = str(run.get("row_role") or "")
            pair_like = bool(outcome.get("pair_like_observed"))
            low_delta = bool(outcome.get("low_delta_observed"))
            if row_role == "non_resolved_neck_selector_candidate" and pair_like and low_delta:
                candidate_class = "selected_low_delta_pair_like_second_hash_candidate"
            elif row_role == "non_resolved_neck_selector_candidate":
                candidate_class = "selected_selector_second_hash_candidate"
            elif row_role == "pre_mature_unresolved_control":
                candidate_class = "premature_leakage_second_hash_candidate"
            else:
                candidate_class = "other_second_hash_candidate"
            seen_hashes[prepare_hash] = {
                "source_feedback_row_id": run.get("row_id"),
                "source_prepare_row_id": run.get("source_prepare_row_id"),
                "load_id": run.get("load_id"),
                "seed": int(run.get("seed")),
                "row_role": row_role,
                "observed_post_split_class": outcome.get("observed_post_split_class"),
                "pair_like_observed": pair_like,
                "low_delta_observed": low_delta,
                "high_delta_observed": bool(outcome.get("high_delta_observed")),
                "first_split_step": split_step,
                "first_generation_prepare_hash": selected_hash,
                "second_candidate_step": step,
                "second_candidate_delta_after_first_split": int(step - split_step),
                "second_generation_prepare_hash": prepare_hash,
                "source_split_reason": rec.get("appendix_c_split_reason"),
                "source_split_status": rec.get("appendix_c_split_status"),
                "source_action_packet_admissible": bool(rec.get("appendix_c_action_packet_admissible")),
                "candidate_class": candidate_class,
                "would_match_parent_expected_hash": bool(prepare_hash == selected_hash),
                "requires_expected_hash_switch_after_first_split": True,
            }
        candidates.extend(seen_hashes.values())
    return sorted(
        candidates,
        key=lambda row: (
            0 if row["candidate_class"] == "selected_low_delta_pair_like_second_hash_candidate" else 1,
            str(row.get("load_id")),
            int(row.get("seed") or 0),
            int(row.get("second_candidate_delta_after_first_split") or 999999),
            str(row.get("second_generation_prepare_hash")),
        ),
    )


def _aggregate_candidates(candidates: list[dict[str, Any]], recommended_panel_size: int) -> dict[str, Any]:
    by_class = Counter(str(row.get("candidate_class")) for row in candidates)
    by_load = Counter(str(row.get("load_id")) for row in candidates)
    by_role = Counter(str(row.get("row_role")) for row in candidates)
    rows_by_source: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in candidates:
        rows_by_source[str(row.get("source_feedback_row_id"))].append(row)

    selected_pair_like = [
        row for row in candidates
        if row.get("candidate_class") == "selected_low_delta_pair_like_second_hash_candidate"
    ]
    recommended = selected_pair_like[:recommended_panel_size]

    return {
        "candidate_hash_records": len(candidates),
        "distinct_candidate_hashes": len({str(row.get("second_generation_prepare_hash")) for row in candidates}),
        "source_feedback_rows_with_candidates": len(rows_by_source),
        "selected_selector_candidate_hash_records": sum(
            1 for row in candidates if row.get("row_role") == "non_resolved_neck_selector_candidate"
        ),
        "selected_low_delta_pair_like_candidate_hash_records": len(selected_pair_like),
        "premature_leakage_candidate_hash_records": sum(
            1 for row in candidates if row.get("row_role") == "pre_mature_unresolved_control"
        ),
        "candidate_load_families": sorted({str(row.get("load_id")) for row in candidates}),
        "candidate_seeds": sorted({int(row.get("seed")) for row in candidates}),
        "by_candidate_class": dict(sorted(by_class.items())),
        "by_load": dict(sorted(by_load.items())),
        "by_role": dict(sorted(by_role.items())),
        "recommended_second_generation_panel_size": len(recommended),
        "recommended_second_generation_panel": recommended,
    }


def _build_ladder(source_ladder: dict[str, Any]) -> dict[str, Any]:
    out = dict(source_ladder)
    classes = list(out.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out["schema_name"] = "P30Step49TSequentialPrepareHashFeasibilityLadderV38"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49t_sequential_prepare_hash_feasibility_audit"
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
        "sequential_prepare_hash_feasibility_boundary",
        "policy_enabled_recurrent_execute",
        "second_generation_transform_quality",
        "recurrent_polarity_generating_regime",
    ]
    return out


def _post_result_classification(code_boundary: dict[str, Any], aggregate: dict[str, Any]) -> dict[str, Any]:
    single_hash = bool(code_boundary["classification"]["single_expected_hash_boundary_confirmed"])
    no_sequence = not bool(code_boundary["classification"]["sequence_interface_present"])
    execute_requires_match = bool(code_boundary["classification"]["execute_requires_prepare_hash_match"])
    feedback_requires_match = bool(code_boundary["classification"]["feedback_requires_prepare_hash_match"])
    panel_available = aggregate["selected_low_delta_pair_like_candidate_hash_records"] > 0
    unchanged_can_sequence = bool(
        not (single_hash and no_sequence and execute_requires_match and feedback_requires_match)
    )
    return {
        "automatic_classification_layer": {
            "class": "post_result_classification_integrated_in_runner",
            "integrated": True,
        },
        "implementation_boundary": {
            "class": (
                "single_expected_hash_boundary_confirmed"
                if single_hash and no_sequence
                else "sequential_hash_interface_detected_or_ambiguous"
            ),
            "single_expected_hash": single_hash,
            "sequence_interface_present": not no_sequence,
            "execute_requires_prepare_hash_match": execute_requires_match,
            "feedback_requires_prepare_hash_match": feedback_requires_match,
        },
        "second_generation_panel": {
            "class": (
                "post_split_second_hash_panel_available"
                if panel_available
                else "post_split_second_hash_panel_not_available"
            ),
            "selected_low_delta_pair_like_candidate_hash_records": aggregate[
                "selected_low_delta_pair_like_candidate_hash_records"
            ],
            "recommended_second_generation_panel_size": aggregate["recommended_second_generation_panel_size"],
        },
        "sequential_execute_feasibility": {
            "class": (
                "unchanged_v22_cannot_sequence_parent_and_post_split_hash"
                if not unchanged_can_sequence
                else "unchanged_v22_sequential_hash_feasibility_ambiguous_or_present"
            ),
            "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run": unchanged_can_sequence,
            "reason": (
                "v22 has one run-level expected prepare hash and no detected generation/sequence interface; "
                "a post-split hash cannot be selected without blocking the parent split that creates it."
                if not unchanged_can_sequence
                else "Current evidence did not prove the boundary closed."
            ),
        },
        "next_object": {
            "class": (
                "policy_layer_required_for_recurrent_execute"
                if panel_available and not unchanged_can_sequence
                else "recurrent_execute_not_ready"
            ),
            "minimal_policy_requirements": [
                "ordered expected prepare hash sequence",
                "second hash eligible only after first split_executed",
                "generation index and parent event lineage recorded",
                "per-generation support budget semantics",
                "matched no-second-hash and premature leakage controls",
            ],
        },
        "claim_boundary": {
            "class": "sequential_execute_boundary_not_recurrent_polarity_generation",
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _summary_md(summary: dict[str, Any]) -> str:
    lines = [
        "# P30 Step 49T - Sequential Prepare-Hash Feasibility Audit",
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
        "## Code Boundary",
        "",
        "```json",
        json.dumps(summary["code_boundary"], indent=2, sort_keys=True),
        "```",
        "",
        "## Candidate Panel Aggregate",
        "",
        "```json",
        json.dumps(summary["candidate_aggregate"], indent=2, sort_keys=True),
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
        "49T is classification-only and non-promoting.",
        "It confirms the sequential execute boundary in unchanged v22 and extracts a second-generation hash panel.",
        "It does not run CUDA, change v22, or promote recurrent polarity generation, identity, abundance, basin, learning, or collapse.",
        "```",
    ]
    return "\n".join(lines) + "\n"


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49T"
    manifest["latest_p30_extension_result"] = {
        "step": "49T",
        "name": "Sequential Prepare-Hash Feasibility Audit",
        "runner": "experiments/scripts/p30_run_step49t_sequential_prepare_hash_feasibility_audit.py",
        "output_root": "outputs/p30/step49t-sequential-prepare-hash-feasibility-audit-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "classification_only": True,
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_candidate_hash_records": summary["candidate_aggregate"]["candidate_hash_records"],
        },
        "classification": {
            "single_expected_hash_boundary_confirmed": summary["post_result_classification"][
                "implementation_boundary"
            ]["single_expected_hash"],
            "sequence_interface_present": summary["post_result_classification"]["implementation_boundary"][
                "sequence_interface_present"
            ],
            "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run": summary[
                "post_result_classification"
            ]["sequential_execute_feasibility"][
                "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run"
            ],
            "candidate_hash_records": summary["candidate_aggregate"]["candidate_hash_records"],
            "selected_low_delta_pair_like_candidate_hash_records": summary["candidate_aggregate"][
                "selected_low_delta_pair_like_candidate_hash_records"
            ],
            "premature_leakage_candidate_hash_records": summary["candidate_aggregate"][
                "premature_leakage_candidate_hash_records"
            ],
            "recurrent_polarity_generation_promoted": False,
        },
        "interpretation": summary["classification"]["result_interpretation"],
        "practical_interpretation": (
            "49T says the new post-split seedable hashes are valid second-generation candidates, "
            "but unchanged v22 cannot sequence parent-hash execution followed by post-split-hash execution "
            "inside one run. The next executable object is a minimal policy-gated sequential hash layer."
        ),
        "claim_boundary": summary["claim_boundary"]["summary"],
    }
    manifest["next_recommended_executable_step"] = (
        "Define Step 49U as a minimal policy-enabled recurrent execute design, or first implement "
        "a small v22 sequential expected-prepare-hash policy layer."
    )
    manifest["next_recommended_executable_output_root"] = (
        "outputs/p30/step49u-policy-enabled-recurrent-execute-design-or-probe-v1/"
    )
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    source_49r_root = _repo(args.source_step49r_root)
    source_49s_root = _repo(args.source_step49s_root)
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    feedback_manifest = _load_json(source_49r_root / "feedback_execute/p30_step49r_feedback_execute_manifest.json")
    source_49s_summary = _load_json(source_49s_root / "p30_step49s_recurrent_selector_availability_audit_summary.json")
    source_ladder = _load_json(source_49s_root / "p30_step49s_classification_ladder_v37.json")
    outcome_rows = _load_jsonl(source_49r_root / "p30_step49r_reproduction_selector_availability_expansion_outcome_rows.jsonl")
    outcomes_by_feedback_id = {str(row["feedback_row_id"]): row for row in outcome_rows}

    code_boundary = _code_boundary(
        _repo(args.v22_path),
        _repo(args.split_policy_path),
        _repo(args.feedback_policy_path),
    )
    candidates = _extract_second_hash_candidates(
        feedback_manifest=feedback_manifest,
        outcomes_by_feedback_id=outcomes_by_feedback_id,
    )
    aggregate = _aggregate_candidates(candidates, int(args.recommended_panel_size))
    post = _post_result_classification(code_boundary, aggregate)

    unchanged_can_sequence = bool(
        post["sequential_execute_feasibility"][
            "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run"
        ]
    )
    panel_available = bool(aggregate["selected_low_delta_pair_like_candidate_hash_records"])
    verdict = (
        "step49t_second_hash_panel_available_but_unchanged_v22_sequence_blocked_non_promoting"
        if panel_available and not unchanged_can_sequence
        else "step49t_sequential_prepare_hash_feasibility_ambiguous_non_promoting"
    )
    interpretation = (
        "49T confirms that the new post-split prepare hashes from 49S are real second-generation candidates, "
        f"with {aggregate['candidate_hash_records']} candidate hash records and "
        f"{aggregate['selected_low_delta_pair_like_candidate_hash_records']} selected low-delta pair-like records. "
        "However, unchanged v22 exposes one run-level expected prepare hash and applies a direct equality check "
        "for execute_split. Because the first split must execute before the post-split hash exists, replacing "
        "the expected hash with a post-split hash would block the parent split that creates the candidate state. "
        "The next object is therefore not another geometry search. It is a minimal sequential split policy layer "
        "that records generation/lineage and authorizes a parent hash followed by selected post-split hashes."
        if panel_available and not unchanged_can_sequence
        else "49T did not find enough evidence to close the sequential prepare-hash boundary."
    )

    assigned_classes = [
        "step49t_sequential_prepare_hash_feasibility_audit",
        "step49t_no_recurrent_polarity_generation_yet",
    ]
    if post["implementation_boundary"]["single_expected_hash"]:
        assigned_classes.append("step49t_single_expected_hash_boundary_confirmed")
    if panel_available:
        assigned_classes.append("step49t_post_split_second_hash_panel_available")
    if not unchanged_can_sequence:
        assigned_classes.extend(
            [
                "step49t_unchanged_v22_cannot_sequence_parent_and_post_split_hash",
                "step49t_policy_layer_required_for_recurrent_execute",
            ]
        )

    summary = {
        "schema_name": "P30Step49TSequentialPrepareHashFeasibilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_classification_only_no_cuda",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49r_root": _rel(source_49r_root),
        "source_step49s_root": _rel(source_49s_root),
        "source_step49s_verdict": source_49s_summary.get("verdict"),
        "method": {
            "mode": "code_and_telemetry_boundary_audit",
            "cuda_dispatched": False,
            "simulator_v22_modified": False,
            "source_feedback_rows_audited": len(feedback_manifest.get("runs", [])),
            "observed_object": "sequential_prepare_hash_feasibility_boundary",
        },
        "assigned_classes": assigned_classes,
        "code_boundary": code_boundary,
        "candidate_aggregate": aggregate,
        "post_result_classification": post,
        "classification": {
            "result_interpretation": interpretation,
            "post_split_second_hash_panel_available": panel_available,
            "unchanged_v22_can_authorize_parent_then_post_split_hash_in_one_run": unchanged_can_sequence,
            "policy_layer_required_for_recurrent_execute": bool(panel_available and not unchanged_can_sequence),
            "recurrent_polarity_generation_promoted": False,
        },
        "claim_boundary": {
            "summary": (
                "P30 diagnostic only; no recurrent polarity generation, identity, abundance, basin, learning, "
                "collapse, or reproduction claim is promoted."
            ),
            "paper_30_extension_only": True,
            "classification_only": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
        },
        "next_recommended_step": (
            "Define Step 49U as a minimal policy-enabled recurrent execute design/probe. The required object is "
            "an ordered parent_hash -> post_split_hash policy with generation lineage, not a new geometry tweak."
        ),
    }
    ladder = _build_ladder(source_ladder)

    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(args.summary_config, summary)
    _write_json(out_root / "p30_step49t_classification_ladder_v38.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_candidate_second_hash_panel.jsonl", candidates)
    (out_root / f"{args.artifact_stem}_summary.md").write_text(_summary_md(summary), encoding="utf-8")
    _update_manifest(summary)

    print(
        json.dumps(
            {
                "verdict": verdict,
                "candidate_aggregate": {
                    key: value
                    for key, value in aggregate.items()
                    if key != "recommended_second_generation_panel"
                },
                "sequential_execute_feasibility": post["sequential_execute_feasibility"],
                "out_root": _rel(out_root),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
