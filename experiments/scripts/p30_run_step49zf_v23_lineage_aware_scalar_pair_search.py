#!/usr/bin/env python3
"""P30 Step 49ZF: rerun the Step 49Y search surface with fixed v23."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import sys
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    BASE_SCALAR_POLICY,
    EXPECTED_V22_SHA256,
    SIM_V22,
    SIM_V23,
    _aggregate,
    _classify_runs,
    _load_json,
    _load_jsonl,
    _rel,
    _rewrite_command_for_v23,
    _run_rows,
    _sanitize,
    _set_arg_value,
    _sha256,
    _write_json,
    _write_jsonl,
    _write_text,
)


SOURCE_49Y_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SOURCE_49Y_SELECTION = (
    SOURCE_49Y_ROOT / "p30_step49y_lineage_aware_second_generation_execute_validation_selection_catalog.jsonl"
)
SOURCE_49Y_SUMMARY = SOURCE_49Y_ROOT / "p30_step49y_lineage_aware_second_generation_execute_validation_summary.json"
SOURCE_49Y_NO_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "no_feedback_execute/p30_step49y_no_feedback_execute_manifest.json"
SOURCE_49Y_FEEDBACK_MANIFEST = SOURCE_49Y_ROOT / "feedback_execute/p30_step49y_feedback_execute_manifest.json"
SOURCE_49ZC_ROWS = (
    ROOT
    / "outputs/p30/step49zc-dual-boundary-complementarity-classifier-v1/"
    / "p30_step49zc_dual_boundary_complementarity_classifier_classified_rows.jsonl"
)
SOURCE_49ZD_SUMMARY = (
    ROOT
    / "outputs/p30/step49zd-paired-operator-surface-mechanism-audit-v1/"
    / "p30_step49zd_paired_operator_surface_mechanism_audit_summary.json"
)
SOURCE_49ZE_LADDER = (
    ROOT
    / "outputs/p30/step49ze-v23-scalar-pair-feedback-probe-v1/"
    / "p30_step49ze_scalar_pair_feedback_probe_classification_ladder.json"
)

OUT_ROOT = ROOT / "outputs/p30/step49zf-v23-lineage-aware-scalar-pair-search-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49zf_v23_lineage_aware_scalar_pair_search_summary_v1.json"


INTRO = """\
Step 49ZF returns to the Step 49ZD boundary, but does not change v23.

49ZD showed that unchanged v22 does not target the scalar-pair object: staged
C-initialized restart restores scalar C only and recomputes operator state,
while split feedback acts through the old hashed flux-coefficient surface.

After 30H/H1-H6, v23 now has an opt-in scalar_pair_feedback_v1 branch. The next
move is therefore not another v23 implementation change. It is to repeat the
existing Step 49Y search surface with v23 instead of v22:

  same four 49Y lineage-aware selected staged C-initialized rows;
  same candidate-time C checkpoints, packet ids, prepare hashes, and policies;
  matched v23 no-feedback rows;
  matched v23 scalar_pair_feedback_v1 rows;
  post-run classification of what the search actually produces.

This is still observation-first. It does not ask whether v23 satisfies a
predicted class. It asks what class the same search surface expresses when the
feedback operator is the scalar-pair branch rather than the v22 hashed
coefficient branch.
"""


CLASSES = [
    {
        "class_id": "step49zf_v23_lineage_aware_scalar_pair_search",
        "definition": "Repeats the 49Y lineage-aware second-generation search surface with fixed v23 scalar-pair feedback.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
    {
        "class_id": "step49zf_same_selection_surface_as_49y",
        "definition": "Uses the same four 49Y selected staged C-initialized rows and prepare hashes.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
    {
        "class_id": "step49zf_v23_scalar_pair_feedback_target_detected_and_coupled",
        "definition": "v23 scalar_pair_feedback_v1 detected an eligible scalar pair and coupled into the PDE substrate.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
    {
        "class_id": "step49zf_v23_scalar_pair_feedback_control_competitive_detection",
        "definition": "v23 scalar-pair detection also occurs in control rows, so source specificity is not established.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
    {
        "class_id": "step49zf_v23_search_geometry_observed_no_pair_multiplication",
        "definition": "The v23 repeat search creates field deltas but does not produce local pair multiplication under the classifier.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
    {
        "class_id": "step49zf_no_recurrent_polarity_generation_claim",
        "definition": "49ZF is a staged C-initialized repeat search and does not claim native recurrence or identity.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49ZF",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49ZF v23 repeat search over the 49Y selected surface.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-49y-selection", type=Path, default=SOURCE_49Y_SELECTION)
    parser.add_argument("--source-49y-summary", type=Path, default=SOURCE_49Y_SUMMARY)
    parser.add_argument("--source-49y-no-feedback-manifest", type=Path, default=SOURCE_49Y_NO_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49y-feedback-manifest", type=Path, default=SOURCE_49Y_FEEDBACK_MANIFEST)
    parser.add_argument("--source-49zc-rows", type=Path, default=SOURCE_49ZC_ROWS)
    parser.add_argument("--source-49zd-summary", type=Path, default=SOURCE_49ZD_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_49ZE_LADDER)
    parser.add_argument("--base-scalar-policy", type=Path, default=BASE_SCALAR_POLICY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step49zf_v23_lineage_aware_scalar_pair_search")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--endpoint-scalar-threshold-quantile", type=float, default=0.985)
    parser.add_argument("--endpoint-min-component-pixels", type=int, default=12)
    parser.add_argument("--endpoint-min-separation-px", type=float, default=4.0)
    parser.add_argument("--endpoint-max-separation-px", type=float, default=180.0)
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--roi-radius", type=int, default=80)
    parser.add_argument("--sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--balance-threshold", type=float, default=0.20)
    parser.add_argument("--resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--axis-alignment-threshold", type=float, default=0.50)
    parser.add_argument("--min-component-pixels", type=int, default=12)
    parser.add_argument("--min-local-pair-separation", type=float, default=0.75)
    parser.add_argument("--max-local-pair-separation", type=float, default=12.0)
    parser.add_argument("--min-pair-balance", type=float, default=0.15)
    parser.add_argument("--min-pair-center-spread", type=float, default=4.0)
    parser.add_argument("--min-paired-l1-fraction", type=float, default=0.12)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _role_from_zc(row: dict[str, Any]) -> str:
    if bool(row.get("checkpoint_scalar_pair_proxy")) and bool(row.get("source_pair_relation_observed")):
        return "source_scalar_checkpoint_pair_proxy"
    return "premature_control_no_scalar_checkpoint_pair_proxy"


def _selected_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    selection = _load_jsonl(args.source_49y_selection)
    no_feedback_manifest = _load_json(args.source_49y_no_feedback_manifest)
    feedback_manifest = _load_json(args.source_49y_feedback_manifest)
    zc_by_candidate = {str(row["candidate_id"]): row for row in _load_jsonl(args.source_49zc_rows)}
    no_feedback_by_candidate = {
        str(row["source_prepare_row_id"]): row
        for row in no_feedback_manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    }
    feedback_by_candidate = {
        str(row["source_prepare_row_id"]): row
        for row in feedback_manifest.get("runs", [])
        if str(row.get("status")) == "pass"
    }

    selected: list[dict[str, Any]] = []
    for item in selection:
        candidate_id = str(item["candidate_id"])
        if candidate_id not in no_feedback_by_candidate or candidate_id not in feedback_by_candidate:
            raise ValueError(f"49Y candidate {candidate_id} is missing matched no-feedback/feedback source rows.")
        zc = zc_by_candidate.get(candidate_id, {})
        selected.append(
            {
                "candidate_id": candidate_id,
                "selection_role": str(item.get("selection_role") or ""),
                "h6_role": _role_from_zc(zc),
                "load_id": str(item.get("load_id") or zc.get("load_id") or ""),
                "seed": int(item.get("seed") or zc.get("seed") or feedback_by_candidate[candidate_id].get("seed") or 0),
                "prepare_step_generation_local": int(item.get("prepare_step_generation_local") or 0),
                "checkpoint_scalar_pair_proxy": bool(zc.get("checkpoint_scalar_pair_proxy")),
                "checkpoint_scalar_component_count": int(zc.get("checkpoint_scalar_component_count") or 0),
                "checkpoint_scalar_component_spread_px": float(zc.get("checkpoint_scalar_component_spread_px") or 0.0),
                "source_pair_relation_observed": bool(zc.get("source_pair_relation_observed")),
                "source_candidate_class": str(item.get("source_candidate_class") or ""),
                "source_observed_post_split_class": str(item.get("source_observed_post_split_class") or ""),
                "source_pair_like_observed": bool(item.get("source_pair_like_observed")),
                "source_low_delta_observed": bool(item.get("source_low_delta_observed")),
                "early_c_restart_class": str(item.get("early_c_restart_class") or ""),
                "selector_class": str(item.get("selector_class") or ""),
                "selector_score": float(item.get("selector_score") or 0.0),
                "split_feedback_observed_post_split_class": str(
                    zc.get("split_feedback_observed_post_split_class") or ""
                ),
                "split_feedback_transform_class": str(zc.get("split_feedback_transform_class") or ""),
                "feedback_source_run": feedback_by_candidate[candidate_id],
                "no_feedback_source_run": no_feedback_by_candidate[candidate_id],
            }
        )
    return selected, feedback_manifest, no_feedback_manifest


def _write_scalar_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_feedback_manifest: dict[str, Any],
    selected_rows: list[dict[str, Any]],
) -> dict[str, str]:
    policy = _load_json(base_policy_path)
    policy_id = "p23_appendix_c_split_feedback_scalar_pair_policy_p30_step49zf_v1"
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)

    source_policies = source_feedback_manifest.get("policies") or {}
    packet_ids = sorted({str(row["feedback_source_run"]["packet_id"]) for row in selected_rows})

    policy["policy_id"] = policy_id
    policy["namespace"] = "p30_step49zf_v23_lineage_aware_scalar_pair_search"
    policy.setdefault("scope", {})["purpose"] = "P30 Step 49ZF v23 repeat search over the 49Y surface."
    policy.setdefault("scope", {})["split_feedback_mode"] = "scalar_pair_feedback_v1"

    lineage = policy.setdefault("lineage", {})
    lineage["required_split_execution_policy_ids"] = [str(source_policies["split_policy_id"])]
    lineage["required_seedable_action_policy_ids"] = [str(source_policies["action_policy_id"])]
    lineage["required_instrumentation_policy_ids"] = [str(source_policies["instrumentation_policy_id"])]
    lineage["wrapped_policy_id"] = str(policy.get("schema_id") or "p23_appendix_c_split_feedback_scalar_pair_policy_v1")
    lineage["wrapper_reason"] = (
        "Repeat the 49Y selected search surface with v23 scalar_pair_feedback_v1 without changing v23."
    )

    contract = policy.setdefault("policy_contract", {})
    execution = contract.setdefault("execution_tranche", {})
    execution["stable_trusted_anchors_only"] = False
    execution["allowed_packet_ids"] = packet_ids
    packet_shape = contract.setdefault("baseline_packet_shape_contract", {})
    packet_shape["seed"] = "per_row"
    packet_shape["headless_steps"] = "per_regime"

    mode_contract = contract.setdefault("feedback_mode_contract", {})
    mode_contract["selected_mode"] = "scalar_pair_feedback_v1"
    mode_contract["allowed_modes"] = ["scalar_pair_feedback_v1"]

    coeff_contract = contract.setdefault("feedback_coefficient_map_contract", {})
    coeff_contract["mode"] = "scalar_pair_feedback_v1"
    coeff_contract["coupling_beta"] = 0.15

    path = policy_dir / f"{policy_id}.json"
    _write_json(path, policy)
    return {
        "feedback_policy_id": policy_id,
        "feedback_policy_path": _rel(path),
        "feedback_policy_sha256": _sha256(path),
    }


def _search_rows(selected_rows: list[dict[str, Any]], scalar_policy: dict[str, str], out_root: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for selected in selected_rows:
        role = _sanitize(str(selected["h6_role"]))
        hash_prefix = str(selected["feedback_source_run"]["selected_prepare_hash"])[:8]
        source_tag = _sanitize(str(selected["feedback_source_run"]["row_id"]))[:64]
        for mode in ["no_feedback", "scalar_pair_feedback"]:
            source_run = selected["no_feedback_source_run"] if mode == "no_feedback" else selected["feedback_source_run"]
            row_id = f"49zf_{mode}_{role}_{source_tag}_{hash_prefix}"
            run_dir = out_root / mode / row_id
            cmd = _rewrite_command_for_v23([str(item) for item in source_run["command"]], run_dir)
            if mode == "scalar_pair_feedback":
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-id", scalar_policy["feedback_policy_id"])
                _set_arg_value(cmd, "--appendix-c-split-feedback-policy-path", scalar_policy["feedback_policy_path"])
            rows.append(
                {
                    "row_id": row_id,
                    "mode": mode,
                    "feedback_enabled": mode != "no_feedback",
                    "feedback_mode_expected": "disabled" if mode == "no_feedback" else "scalar_pair_feedback_v1",
                    "candidate_id": selected["candidate_id"],
                    "source_prepare_row_id": selected["candidate_id"],
                    "source_49y_row_id": source_run["row_id"],
                    "h6_role": selected["h6_role"],
                    "selection_role": selected["selection_role"],
                    "row_role": selected["selection_role"],
                    "load_id": selected["load_id"],
                    "seed": int(selected["seed"]),
                    "packet_id": str(source_run.get("packet_id") or ""),
                    "selected_prepare_hash": str(source_run.get("selected_prepare_hash") or ""),
                    "selected_prepare_step": int(source_run.get("selected_prepare_step") or 0),
                    "checkpoint_scalar_pair_proxy": bool(selected["checkpoint_scalar_pair_proxy"]),
                    "checkpoint_scalar_component_count": int(selected["checkpoint_scalar_component_count"]),
                    "checkpoint_scalar_component_spread_px": float(selected["checkpoint_scalar_component_spread_px"]),
                    "source_pair_relation_observed": bool(selected["source_pair_relation_observed"]),
                    "source_candidate_class": selected["source_candidate_class"],
                    "source_observed_post_split_class": selected["source_observed_post_split_class"],
                    "source_pair_like_observed": bool(selected["source_pair_like_observed"]),
                    "source_low_delta_observed": bool(selected["source_low_delta_observed"]),
                    "early_c_restart_class": selected["early_c_restart_class"],
                    "selector_class": selected["selector_class"],
                    "selector_score": float(selected["selector_score"]),
                    "source_49zc_split_feedback_class": selected["split_feedback_observed_post_split_class"],
                    "source_49zc_split_feedback_transform_class": selected["split_feedback_transform_class"],
                    "run_dir": _rel(run_dir),
                    "telemetry_dir": _rel(run_dir / "telemetry"),
                    "checkpoint_dir": _rel(run_dir / "native_c_checkpoints"),
                    "command": cmd,
                    "status": "pending",
                }
            )
    return rows


def _replace_step_prefix(obj: Any) -> Any:
    if isinstance(obj, str):
        return obj.replace("step49ze_", "step49zf_").replace("49ZE", "49ZF")
    if isinstance(obj, list):
        return [_replace_step_prefix(item) for item in obj]
    if isinstance(obj, dict):
        return {key: _replace_step_prefix(value) for key, value in obj.items()}
    return obj


def _count(rows: list[dict[str, Any]], *, role: str, key: str, value: Any | None = None) -> int:
    items = [row for row in rows if str(row.get("h6_role")) == role]
    if value is None:
        return sum(1 for row in items if bool(row.get(key)))
    return sum(1 for row in items if row.get(key) == value)


def _post_result_classification(
    *,
    classified: list[dict[str, Any]],
    source_49y_summary: dict[str, Any],
) -> dict[str, Any]:
    scalar = [row for row in classified if row["mode"] == "scalar_pair_feedback"]
    no_feedback = [row for row in classified if row["mode"] == "no_feedback"]
    source = [row for row in scalar if row["h6_role"] == "source_scalar_checkpoint_pair_proxy"]
    controls = [row for row in scalar if row["h6_role"] == "premature_control_no_scalar_checkpoint_pair_proxy"]
    source_detected = sum(1 for row in source if bool(row.get("scalar_pair_detected_steps")))
    control_detected = sum(1 for row in controls if bool(row.get("scalar_pair_detected_steps")))
    source_pair_delta = sum(
        1 for row in source if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    control_pair_delta = sum(
        1 for row in controls if str(row.get("delta_geometry_class")) == "local_polarity_pair_multiplicity_candidate"
    )
    source_bipolar = _count(
        scalar,
        role="source_scalar_checkpoint_pair_proxy",
        key="delta_geometry_class",
        value="resolved_single_bipolar_transform_without_pair_multiplication",
    )
    control_bipolar = _count(
        scalar,
        role="premature_control_no_scalar_checkpoint_pair_proxy",
        key="delta_geometry_class",
        value="resolved_single_bipolar_transform_without_pair_multiplication",
    )
    field_delta_rows = sum(1 for row in scalar if bool(row.get("field_delta_present")))
    no_feedback_execute = sum(1 for row in no_feedback if bool(row.get("execute_reached")))

    if source_detected and not control_detected:
        specificity_class = "step49zf_v23_scalar_pair_detection_source_specific_candidate"
    elif source_detected and control_detected:
        specificity_class = "step49zf_v23_scalar_pair_feedback_control_competitive_detection"
    elif not source_detected and control_detected:
        specificity_class = "step49zf_v23_scalar_pair_detection_control_only"
    else:
        specificity_class = "step49zf_v23_scalar_pair_detection_absent"

    if source_pair_delta > control_pair_delta and source_pair_delta:
        consequence_class = "step49zf_v23_source_pair_multiplication_candidate_requires_replication"
    elif source_bipolar and not source_pair_delta:
        consequence_class = "step49zf_v23_source_resolved_single_bipolar_transform_no_pair_multiplication"
    elif field_delta_rows:
        consequence_class = "step49zf_v23_field_consequence_without_resolved_pair_multiplication"
    else:
        consequence_class = "step49zf_v23_no_feedback_induced_field_consequence"

    lineage_discriminative = bool(source_pair_delta > control_pair_delta)
    if lineage_discriminative:
        verdict = "step49zf_v23_repeat_search_source_pairlike_delta_candidate_non_promoting"
    elif field_delta_rows:
        verdict = "step49zf_v23_repeat_search_geometry_observed_no_pairlike_discrimination_non_promoting"
    else:
        verdict = "step49zf_v23_repeat_search_no_detected_geometry_non_promoting"

    source_class_counts = dict(sorted(Counter(str(row["delta_geometry_class"]) for row in source).items()))
    control_class_counts = dict(sorted(Counter(str(row["delta_geometry_class"]) for row in controls).items()))
    old_49y = source_49y_summary.get("aggregate_by_role") or {}

    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "verdict": verdict,
        "specificity_class": specificity_class,
        "consequence_class": consequence_class,
        "same_selection_surface_as_49y": True,
        "v23_modified": False,
        "selected_rows": len({str(row["candidate_id"]) for row in classified}),
        "no_feedback_execute_rows": no_feedback_execute,
        "no_feedback_row_count": len(no_feedback),
        "scalar_feedback_field_delta_rows": field_delta_rows,
        "scalar_feedback_row_count": len(scalar),
        "source_scalar_detected_rows": source_detected,
        "source_scalar_rows": len(source),
        "control_scalar_detected_rows": control_detected,
        "control_scalar_rows": len(controls),
        "source_pair_delta_rows": source_pair_delta,
        "control_pair_delta_rows": control_pair_delta,
        "source_bipolar_transform_rows": source_bipolar,
        "control_bipolar_transform_rows": control_bipolar,
        "lineage_discriminative_pair_delta": lineage_discriminative,
        "source_delta_geometry_class_counts": source_class_counts,
        "control_delta_geometry_class_counts": control_class_counts,
        "v22_49y_reference": {
            "verdict": source_49y_summary.get("verdict"),
            "aggregate_by_role": old_49y,
        },
        "claim_boundary_class": "step49zf_staged_v23_repeat_search_not_recurrent_polarity_generation",
    }


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder_path = _repo(args.source_ladder)
    if ladder_path.exists():
        payload = _load_json(ladder_path)
        if isinstance(payload, list):
            classes = list(payload)
        elif isinstance(payload, dict):
            classes = list(payload.get("classes") or [])
        else:
            classes = []
    else:
        payload = {}
        classes = []
    existing = {str(item.get("class_id")) for item in classes if isinstance(item, dict)}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    return {
        "schema_name": "P30Step49ZFV23LineageAwareScalarPairSearchLadder",
        "schema_version": "1.0.0",
        "status": "step49zf_v23_repeat_search",
        "source_ladder": _rel(ladder_path),
        "classes": classes,
        "step49_ladder": [
            "execute_split_event",
            "post_split_difference",
            "localized_post_split_geometry",
            "polarity_bearing_difference",
            "phase_placement_selector_candidate",
            "selector_stability_availability",
            "staged_c_initialized_recurrent_split_chain",
            "paired_operator_surface_boundary",
            "v23_scalar_pair_feedback_repeat_search",
            "recurrent_polarity_generating_regime",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 49ZF - v23 Lineage-Aware Scalar-Pair Search",
        "",
        "## Intro",
        "",
        "```text",
        INTRO.strip(),
        "```",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Result",
        "",
        f"- Runs: {summary['run_pass_count']} / {summary['run_total_count']} passed",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']} passed",
        f"- Specificity class: `{post['specificity_class']}`",
        f"- Consequence class: `{post['consequence_class']}`",
        f"- Source scalar detections: {post['source_scalar_detected_rows']} / {post['source_scalar_rows']}",
        f"- Control scalar detections: {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}",
        f"- Source pair-delta rows: {post['source_pair_delta_rows']} / {post['source_scalar_rows']}",
        f"- Control pair-delta rows: {post['control_pair_delta_rows']} / {post['control_scalar_rows']}",
        "",
        "## Aggregate",
        "",
        "```json",
        json.dumps(summary["aggregate_by_role_mode"], indent=2, sort_keys=True),
        "```",
        "",
        "## Interpretation",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "## Boundary",
        "",
        "```text",
        summary["claim_boundary"]["summary"],
        "```",
    ]
    _write_text(path, "\n".join(lines) + "\n")


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"

    if args.allow_overwrite and out_root.exists() and not args.analyze_only:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    selected, feedback_manifest_source, no_feedback_manifest_source = _selected_rows(args)
    source_49y_summary = _load_json(args.source_49y_summary)
    source_49zd_summary = _load_json(args.source_49zd_summary)
    scalar_policy = _write_scalar_policy_wrapper(
        out_root=out_root,
        base_policy_path=_repo(args.base_scalar_policy),
        source_feedback_manifest=feedback_manifest_source,
        selected_rows=selected,
    )
    planned_rows = _search_rows(selected, scalar_policy, out_root)

    if args.analyze_only:
        manifest = _load_json(manifest_path)
        runs = manifest.get("runs") or []
    else:
        manifest = {
            "schema_name": "P30Step49ZFV23LineageAwareScalarPairSearchManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-27",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_artifacts": {
                "source_49y_selection": _rel(args.source_49y_selection),
                "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
                "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
                "source_49zc_rows": _rel(args.source_49zc_rows),
                "source_49zd_summary": _rel(args.source_49zd_summary),
            },
            "selected_rows": [
                {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
                for row in selected
            ],
            "scalar_pair_policy": scalar_policy,
            "planned_rows": planned_rows,
            "runs": [],
        }
        _write_json(manifest_path, manifest)
        runs = _run_rows(planned_rows, args, manifest_path)
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["runs"] = sorted(runs, key=lambda item: item["row_id"])
        _write_json(manifest_path, manifest)

    row_audits, classified = _classify_runs(runs, args) if not args.dry_run else ([], [])
    row_audits = _replace_step_prefix(row_audits)
    classified = _replace_step_prefix(classified)
    aggregate = _replace_step_prefix(_aggregate(classified))
    post = _post_result_classification(classified=classified, source_49y_summary=source_49y_summary)

    checks = {
        "v22_sha_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
        "v23_exists": SIM_V23.exists(),
        "source_49zd_boundary_loaded": bool(source_49zd_summary.get("verdict")),
        "selected_four_49y_rows": len(selected) == 4,
        "planned_eight_v23_rows": len(planned_rows) == 8,
        "scalar_wrapper_policy_written": _repo(scalar_policy["feedback_policy_path"]).exists(),
        "all_runs_passed": all(str(row.get("status")) in {"pass", "dry_run"} for row in runs),
        "classified_rows_emitted": bool(classified) or bool(args.dry_run),
        "v23_commands_used": all(
            any(str(part).endswith("simulation-v23-cuda.py") for part in row.get("command", []))
            for row in planned_rows
        ),
    }
    check_pass_count = sum(1 for item in checks.values() if bool(item))
    run_pass_count = sum(1 for row in runs if str(row.get("status")) in {"pass", "dry_run"})
    verdict = post["verdict"] if not args.dry_run else "step49zf_dry_run_not_classified"
    interpretation = (
        "49ZF repeats the 49Y staged C-initialized search surface with fixed v23. "
        f"Scalar-pair feedback detected source rows in {post['source_scalar_detected_rows']} / {post['source_scalar_rows']} "
        f"and controls in {post['control_scalar_detected_rows']} / {post['control_scalar_rows']}. "
        f"Source pair-delta rows were {post['source_pair_delta_rows']} / {post['source_scalar_rows']}; "
        f"control pair-delta rows were {post['control_pair_delta_rows']} / {post['control_scalar_rows']}. "
        f"The resulting class is {post['consequence_class']}. This is a v23 repeat-search classification, "
        "not a v23 implementation change and not a recurrence/identity claim."
    )

    summary = {
        "schema_name": "P30Step49ZFV23LineageAwareScalarPairSearchSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-27",
        "step_id": "49ZF",
        "phase_status": (
            "completed_v23_repeat_search_non_promoting"
            if all(checks.values()) and not args.dry_run
            else ("dry_run" if args.dry_run else "incomplete_v23_repeat_search")
        ),
        "promotion_status": "non_promoting_p30_diagnostic",
        "verdict": verdict,
        "intro": INTRO,
        "source_49zd_verdict": source_49zd_summary.get("verdict"),
        "source_49y_verdict": source_49y_summary.get("verdict"),
        "source_artifacts": {
            "source_49y_selection": _rel(args.source_49y_selection),
            "source_49y_summary": _rel(args.source_49y_summary),
            "source_49y_no_feedback_manifest": _rel(args.source_49y_no_feedback_manifest),
            "source_49y_feedback_manifest": _rel(args.source_49y_feedback_manifest),
            "source_49zc_rows": _rel(args.source_49zc_rows),
            "source_49zd_summary": _rel(args.source_49zd_summary),
        },
        "files": {
            "sim_v22": _rel(SIM_V22),
            "sim_v23": _rel(SIM_V23),
            "base_scalar_policy": _rel(args.base_scalar_policy),
            "manifest": _rel(manifest_path),
        },
        "sha256": {
            "sim_v22": _sha256(SIM_V22),
            "sim_v23": _sha256(SIM_V23),
            "scalar_wrapper_policy": scalar_policy["feedback_policy_sha256"],
        },
        "selected_rows": [
            {k: v for k, v in row.items() if k not in {"feedback_source_run", "no_feedback_source_run"}}
            for row in selected
        ],
        "scalar_pair_policy": scalar_policy,
        "checks": checks,
        "check_pass_count": check_pass_count,
        "check_total_count": len(checks),
        "run_pass_count": run_pass_count,
        "run_total_count": len(runs),
        "aggregate_by_role_mode": aggregate,
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "paper_30_extension_only": True,
            "simulator_v22_unchanged": True,
            "simulator_v23_unchanged_in_step": True,
            "same_selection_surface_as_49y": True,
            "staged_c_initialized_rows_not_continuous_in_run_recurrence": True,
            "no_recurrent_polarity_generation_claim": True,
            "no_identity_claim": True,
            "no_reproduction_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "summary": (
                "49ZF reruns an existing staged search surface with fixed v23 scalar-pair feedback. "
                "It does not modify v22 or v23 and does not promote recurrence, identity, abundance, "
                "basin objecthood, learning, collapse, or reproduction."
            ),
        },
    }

    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    audit_path = out_root / f"{args.artifact_stem}_row_audits.jsonl"
    classified_path = out_root / f"{args.artifact_stem}_classified_rows.jsonl"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(args.summary_config, summary)
    _write_json(ladder_path, _build_ladder(args))
    _write_jsonl(audit_path, row_audits)
    _write_jsonl(classified_path, classified)
    _write_report(report_path, summary)

    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "runs": f"{run_pass_count}/{len(runs)}",
                "checks": f"{check_pass_count}/{len(checks)}",
                "verdict": verdict,
                "specificity_class": post["specificity_class"],
                "consequence_class": post["consequence_class"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
