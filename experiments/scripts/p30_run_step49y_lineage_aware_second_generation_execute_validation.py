#!/usr/bin/env python3
"""P30 Step 49Y: lineage-aware second-generation execute validation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from types import SimpleNamespace
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import (  # noqa: E402
    CONTRACT,
    PLAN,
    PYTHON,
    _fmt,
    _repo_path,
    _write_json,
)
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _aggregate_execution,
    _parse_execute_row,
    _run_rows as _run_no_feedback_rows,
)
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _aggregate as _aggregate_feedback_rows,
    _parse_feedback_row,
    _run_rows as _run_feedback_rows,
)
from p30_run_step49l_mature_low_delta_selector_validation import (  # noqa: E402
    _args_with,
    _pair_like,
    _pair_row_class,
    _safe,
)


SOURCE_49V_ROOT = ROOT / "outputs/p30/step49v-candidate-time-c-staging-audit-v1"
SOURCE_49V_G2_MANIFEST = (
    SOURCE_49V_ROOT
    / "generation2_candidate_time_prepare"
    / "p30_step49v_generation2_candidate_time_prepare_manifest.json"
)
SOURCE_49X_ROOT = ROOT / "outputs/p30/step49x-early-polarity-c-restart-classifier-v1"
SOURCE_49X_SUMMARY = SOURCE_49X_ROOT / "p30_step49x_early_polarity_c_restart_classifier_summary.json"
SOURCE_49X_ROWS = SOURCE_49X_ROOT / "p30_step49x_early_polarity_c_restart_classifier_classified_rows.jsonl"
SOURCE_LADDER = SOURCE_49X_ROOT / "p30_step49x_classification_ladder_v42.json"
OUT_ROOT = ROOT / "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49y_lineage_aware_second_generation_execute_validation_summary_v1.json"


INTRO = """\
Step 49Y follows from 49X.

49X classified the candidate-time C restart surface before execution:

  inherited-selector-like early polarity:
    generation-local pre-mature rows inherited from mature low-delta pair-like
    source lineages and selector-like under inherited age.

  premature-lineage early polarity controls:
    polarity-bearing after restart, but inherited from a pre-mature source and
    pre-mature under both clocks.

49Y asks whether that classification has executable consequence. The
lineage-aware part is row selection only. v22 is not modified and does not gain
an inherited maturity clock. Each selected row is rerun from the same
candidate-time C checkpoint used by 49V, with the exact 49V generation-2
prepare hash, packet id, and Appendix-C policy ids needed to reproduce that
hash.

The execution panel is bounded:

  two inherited-selector-like early-polarity rows,
  two premature-lineage early-polarity controls,
  matched no-feedback execute rows,
  matched split-feedback execute rows,
  native-resolution post-split geometry classification.

This cannot promote native v22 recurrent execution. It only tests whether the
lineage-aware early-polarity class behaves differently from the premature
early-polarity controls when executed as ordinary v22 expected-hash rows.
"""


CLASSES = [
    {
        "class_id": "step49y_lineage_aware_second_generation_execute_validation",
        "definition": "Executes 49X inherited-selector-like early-polarity rows and premature-lineage controls by row selection only.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
    {
        "class_id": "step49y_lineage_aware_selection_not_v22_policy_change",
        "definition": "Lineage awareness is external row selection; v22 execution still uses ordinary expected prepare-hash semantics.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
    {
        "class_id": "step49y_inherited_selector_like_execute_candidate",
        "definition": "An inherited-selector-like early-polarity row was selected for second-generation execute validation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
    {
        "class_id": "step49y_premature_lineage_execute_control",
        "definition": "A premature-lineage early-polarity row was selected as matched execution control.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
    {
        "class_id": "step49y_post_split_geometry_classified",
        "definition": "Matched no-feedback/feedback execution rows were classified by native-resolution post-split polarity geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
    {
        "class_id": "step49y_no_native_recurrent_execution_claim",
        "definition": "49Y executes staged C-restart rows separately and does not establish continuous in-run recurrent split execution.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49Y",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49Y lineage-aware second-generation execute validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49v-g2-manifest", type=Path, default=SOURCE_49V_G2_MANIFEST)
    parser.add_argument("--source-49x-summary", type=Path, default=SOURCE_49X_SUMMARY)
    parser.add_argument("--source-49x-rows", type=Path, default=SOURCE_49X_ROWS)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49y_lineage_aware_second_generation_execute_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=120)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--classification-roi-radius", type=int, default=80)
    parser.add_argument("--classification-min-component-pixels", type=int, default=12)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--high-delta-threshold", type=float, default=0.25)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    p = _repo(path)
    if not p.exists():
        return []
    return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + ("\n" if rows else ""), encoding="utf-8")


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value).strip("_")


def _selection_role(row: dict[str, Any]) -> str:
    cls = str(row.get("early_c_restart_class") or "")
    if cls == "inherited_selector_like_early_polarity_seed":
        return "lineage_aware_inherited_selector_like_candidate"
    if cls.startswith("premature_lineage_"):
        return "premature_lineage_early_polarity_control"
    return "unselected_early_polarity_row"


def _selected_rows(args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    source_manifest = _load_json(_repo(args.source_49v_g2_manifest))
    source_runs = {str(row["row_id"]): row for row in source_manifest.get("runs", [])}
    rows: list[dict[str, Any]] = []
    for row in _load_jsonl(args.source_49x_rows):
        role = _selection_role(row)
        if role == "unselected_early_polarity_row":
            continue
        source = source_runs[str(row["source_run_row_id"])]
        out = dict(row)
        out["selection_role"] = role
        out["selection_reason"] = (
            "49X inherited-selector-like early-polarity branch"
            if role == "lineage_aware_inherited_selector_like_candidate"
            else "49X premature-lineage early-polarity control branch"
        )
        out["source_run"] = source
        out["packet_id"] = source["packet_id"]
        out["envelope_id"] = source["envelope_id"]
        out["init_field"] = source["init_field"]
        out["source_cuda_device"] = source.get("cuda_device")
        rows.append(out)
    order = {
        "lineage_aware_inherited_selector_like_candidate": 0,
        "premature_lineage_early_polarity_control": 1,
    }
    rows.sort(key=lambda item: (order.get(str(item["selection_role"]), 9), str(item["candidate_id"])))
    return rows, source_manifest


def _row_from_candidate(candidate: dict[str, Any], *, feedback: bool) -> dict[str, Any]:
    source = dict(candidate["source_run"])
    role_tag = _sanitize(str(candidate["selection_role"]))
    source_tag = _sanitize(str(candidate["source_run_row_id"]))[:80]
    hash_prefix = str(candidate["prepare_hash"])[:8]
    prefix = "49y_feedback" if feedback else "49y_execute"
    row = dict(source)
    row.update(
        {
            "source_prepare_row_id": candidate["candidate_id"],
            "source_run_row_id": candidate["source_run_row_id"],
            "row_id": (
                f"{prefix}_{source_tag}_step{int(candidate['prepare_step_generation_local'])}_"
                f"{role_tag}_{hash_prefix}"
            ),
            "row_family": "49Y_lineage_aware_second_generation_execute_validation",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": str(candidate["prepare_hash"]),
            "selected_prepare_step": int(candidate["prepare_step_generation_local"]),
            "selected_prepare_strategy": "49x_lineage_aware_early_polarity_row_selection",
            "available_prepare_steps": [int(candidate["prepare_step_generation_local"])],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate.get("selector_class"),
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "selector_neck_metric": candidate.get("neck_metric") or {},
            "early_c_restart_class": candidate.get("early_c_restart_class"),
            "effective_inherited_lineage_age": candidate.get("effective_inherited_lineage_age"),
            "source_generation1_candidate_step": candidate.get("source_generation1_candidate_step"),
            "source_candidate_class": candidate.get("source_candidate_class"),
            "source_observed_post_split_class": candidate.get("source_observed_post_split_class"),
            "source_pair_like_observed": bool(candidate.get("source_pair_like_observed")),
            "source_low_delta_observed": bool(candidate.get("source_low_delta_observed")),
            "selection_reason": candidate["selection_reason"],
        }
    )
    return row


def _write_selection_catalog(out_root: Path, selected: list[dict[str, Any]], args: argparse.Namespace) -> None:
    serializable = []
    for item in selected:
        slim = dict(item)
        slim.pop("source_run", None)
        serializable.append(slim)
    payload = {
        "schema_name": "P30Step49YSelectionCatalog",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "intro": INTRO,
        "source_49x_summary": _rel(_repo(args.source_49x_summary)),
        "source_49x_rows": _rel(_repo(args.source_49x_rows)),
        "selection_contract": {
            "lineage_aware_row_selection_only": True,
            "simulator_v22_unchanged": True,
            "uses_original_49v_packet_ids_and_policy_ids": True,
            "reason": (
                "49V prepare hashes must be rerun with the original packet/policy context; "
                "lineage awareness is not injected into v22."
            ),
        },
        "selected_count": len(serializable),
        "selected": serializable,
    }
    _write_json(out_root / f"{args.artifact_stem}_selection_catalog.json", payload)
    _write_jsonl(out_root / f"{args.artifact_stem}_selection_catalog.jsonl", serializable)


def _write_feedback_policy_wrapper(
    *,
    out_root: Path,
    base_policy_path: Path,
    source_policies: dict[str, Any],
    packet_ids: list[str],
) -> dict[str, str]:
    policy_dir = out_root / "policies"
    policy_dir.mkdir(parents=True, exist_ok=True)
    policy = _load_json(_repo(base_policy_path))
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49y_v1"
    policy["namespace"] = "p30_lineage_aware_second_generation_execute_validation"
    policy["scope"]["purpose"] = "P30 Step 49Y lineage-aware row-selection feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow 49Y selected 49V packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49y_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _execute_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    verdict = (
        "step49y_selected_early_polarity_hashes_execute_reached_non_promoting"
        if rows and executed_rows == len(rows)
        else "step49y_selected_early_polarity_hashes_partial_execute_reached_non_promoting"
    )
    return {
        "schema_name": "P30Step49YNoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_no_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "method": {
            "mode": "lineage_aware_selection_no_feedback_execute",
            "split_feedback_enabled": False,
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
        },
        "execution_metrics": execution,
        "row_execute_audit": rows,
        "classification": {
            "row_count": len(rows),
            "executed_row_count": executed_rows,
            "all_selected_rows_execute": bool(rows and executed_rows == len(rows)),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "no_split_feedback": True,
            "no_native_recurrent_execute_claim": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
    }


def _feedback_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    no_feedback_manifest = _load_json(_repo(args.step49y_no_feedback_manifest))
    no_feedback = {str(row["source_prepare_row_id"]): row for row in no_feedback_manifest["runs"]}
    rows = [
        _parse_feedback_row(row, no_feedback[str(row["source_prepare_row_id"])], args)
        for row in manifest["runs"]
        if str(row.get("status")) == "pass"
    ]
    aggregate = _aggregate_feedback_rows(rows)
    feedback_core = sum(1 for row in rows if bool(row["feedback_core_after_split"]))
    delta_rows = sum(1 for row in rows if bool(row["field_delta_present"]))
    verdict = (
        "step49y_split_feedback_couples_into_geometry_non_promoting"
        if feedback_core and delta_rows
        else "step49y_split_feedback_no_detected_geometry_non_promoting"
    )
    return {
        "schema_name": "P30Step49YFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "source_no_feedback_manifest": _rel(_repo(args.step49y_no_feedback_manifest)),
        "method": {
            "mode": "lineage_aware_selection_feedback_execute",
            "split_feedback_enabled": True,
            "feedback_policy_id": manifest["policies"]["feedback_policy_id"],
            "field_delta_tolerance": float(args.field_delta_tolerance),
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
        },
        "aggregate_by_load": aggregate,
        "row_feedback_audit": rows,
        "classification": {
            "feedback_core_rows": feedback_core,
            "field_delta_rows": delta_rows,
            "post_split_geometric_consequence_observed": bool(feedback_core and delta_rows),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "no_native_recurrent_execute_claim": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
    }


def _write_execute_summary(out_root: Path, summary: dict[str, Any], stem: str) -> None:
    _write_json(out_root / f"{stem}_summary.json", summary)
    _write_jsonl(out_root / f"{stem}_row_execute_audit.jsonl", summary["row_execute_audit"])


def _write_feedback_summary(out_root: Path, summary: dict[str, Any], stem: str) -> None:
    _write_json(out_root / f"{stem}_summary.json", summary)
    _write_jsonl(out_root / f"{stem}_row_feedback_audit.jsonl", summary["row_feedback_audit"])


def _run_classifier(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, text=True, check=True)


def _run_classifiers(out_root: Path, args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    feedback_manifest = out_root / "feedback_execute/p30_step49y_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49y_feedback_execute_summary.json"
    polarity_root = out_root / "resolvable_polarity_probe"
    pair_root = out_root / "component_pair_classifier"
    _run_classifier(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49b_resolvable_polarity_probe.py"),
            "--feedback-manifest",
            str(feedback_manifest),
            "--feedback-summary",
            str(feedback_summary),
            "--source-ladder",
            str(_repo(args.source_ladder)),
            "--out-root",
            str(polarity_root),
            "--artifact-stem",
            "p30_step49y_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49y_resolvable_polarity_probe_summary_v1.json"),
            "--roi-radius",
            str(int(args.classification_roi_radius)),
            "--min-component-pixels",
            str(int(args.classification_min_component_pixels)),
        ]
    )
    _run_classifier(
        [
            str(PYTHON),
            str(ROOT / "experiments/scripts/p30_run_step49c_polarity_multiplication_classifier.py"),
            "--step49b-summary",
            str(polarity_root / "p30_step49y_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49y_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49y_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49y_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49y_component_pair_classifier_summary.json"),
    )


def _outcome_rows(
    selected: list[dict[str, Any]],
    feedback_manifest: dict[str, Any],
    pair_summary: dict[str, Any],
    args: argparse.Namespace,
) -> list[dict[str, Any]]:
    selected_by_id = {str(item["candidate_id"]): item for item in selected}
    manifest_by_id = {str(row["source_prepare_row_id"]): row for row in feedback_manifest.get("runs", [])}
    pair_by_row = {str(row["row_id"]): row for row in pair_summary.get("row_classifications", [])}
    rows: list[dict[str, Any]] = []
    for candidate_id, feedback_row in sorted(manifest_by_id.items()):
        selected_row = selected_by_id[candidate_id]
        pair_row = pair_by_row.get(str(feedback_row["row_id"]), {})
        label = _pair_row_class(pair_row) if pair_row else "classification_missing"
        peak_delta = _safe((pair_row.get("metrics") or {}).get("peak_delta_magnitude_max")) if pair_row else 0.0
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step_generation_local": int(selected_row["prepare_step_generation_local"]),
                "effective_inherited_lineage_age": selected_row.get("effective_inherited_lineage_age"),
                "selection_role": selected_row["selection_role"],
                "selection_reason": selected_row["selection_reason"],
                "early_c_restart_class": selected_row.get("early_c_restart_class"),
                "selector_class": selected_row.get("selector_class"),
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "source_candidate_class": selected_row.get("source_candidate_class"),
                "source_observed_post_split_class": selected_row.get("source_observed_post_split_class"),
                "source_pair_like_observed": bool(selected_row.get("source_pair_like_observed")),
                "source_low_delta_observed": bool(selected_row.get("source_low_delta_observed")),
                "low_delta_observed": peak_delta < float(args.low_delta_threshold),
                "high_delta_observed": peak_delta >= float(args.high_delta_threshold),
                "peak_delta_magnitude_max": peak_delta,
                "observed_post_split_class": label,
                "pair_like_observed": _pair_like(label),
                "pair_metrics": pair_row.get("metrics") or {},
                "assigned_pair_classes": pair_row.get("assigned_row_classes") or [],
            }
        )
    return rows


def _aggregate_by_role(rows: list[dict[str, Any]]) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row["selection_role"])].append(row)
    out: dict[str, Any] = {}
    for role, items in sorted(grouped.items()):
        deltas = [_safe(row["peak_delta_magnitude_max"]) for row in items]
        out[role] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "low_delta_rows": sum(1 for row in items if bool(row["low_delta_observed"])),
            "high_delta_rows": sum(1 for row in items if bool(row["high_delta_observed"])),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "median_peak_delta": float(np.median(deltas)) if deltas else 0.0,
        }
    return out


def _build_ladder(args: argparse.Namespace) -> dict[str, Any]:
    ladder = _load_json(_repo(args.source_ladder))
    classes = list(ladder.get("classes") or [])
    existing = {str(item.get("class_id")) for item in classes}
    for item in CLASSES:
        if item["class_id"] not in existing:
            classes.append(item)
    out = dict(ladder)
    out["schema_name"] = "P30Step49YLineageAwareSecondGenerationExecuteValidationLadderV43"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49y_lineage_aware_second_generation_execute_validation"
    out["step49_ladder"] = [
        "execute_split_event",
        "post_split_difference",
        "localized_post_split_geometry",
        "polarity_bearing_difference",
        "phase_placement_selector_candidate",
        "selector_stability_availability",
        "post_split_seedable_recurrence",
        "staged_c_initialized_recurrent_split_chain",
        "candidate_time_c_staging",
        "generation_boundary_selector_preservation",
        "generation_local_vs_inherited_lineage_maturity",
        "early_c_restart_polarity_classification",
        "lineage_aware_second_generation_execute_validation",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _post_result_classification(
    *,
    outcome_rows: list[dict[str, Any]],
    execute_summary: dict[str, Any],
    feedback_summary: dict[str, Any],
) -> dict[str, Any]:
    inherited = [
        row for row in outcome_rows
        if row["selection_role"] == "lineage_aware_inherited_selector_like_candidate"
    ]
    controls = [
        row for row in outcome_rows
        if row["selection_role"] == "premature_lineage_early_polarity_control"
    ]
    inherited_pair = sum(1 for row in inherited if bool(row["pair_like_observed"]))
    control_pair = sum(1 for row in controls if bool(row["pair_like_observed"]))
    executed = int(execute_summary["classification"]["executed_row_count"])
    feedback_core = int(feedback_summary["classification"]["feedback_core_rows"])
    field_delta = int(feedback_summary["classification"]["field_delta_rows"])
    return {
        "automatic_classification_layer": {
            "class": "automatic_post_result_classification_layer",
            "integrated": True,
        },
        "execute_reached": {
            "class": (
                "lineage_selected_rows_execute_reached"
                if executed == len(outcome_rows)
                else "lineage_selected_rows_execute_partial"
            ),
            "executed_rows": executed,
            "row_count": len(outcome_rows),
        },
        "feedback_geometry": {
            "class": (
                "split_feedback_geometry_observed"
                if feedback_core and field_delta
                else "split_feedback_geometry_not_observed"
            ),
            "feedback_core_rows": feedback_core,
            "field_delta_rows": field_delta,
        },
        "inherited_selector_like_branch": {
            "class": (
                "inherited_selector_like_execution_pair_like_observed"
                if inherited_pair
                else "inherited_selector_like_execution_no_pair_like_observed"
            ),
            "pair_like_rows": inherited_pair,
            "row_count": len(inherited),
        },
        "premature_control_branch": {
            "class": (
                "premature_lineage_controls_competitive_pair_like"
                if control_pair
                else "premature_lineage_controls_not_pair_like"
            ),
            "pair_like_rows": control_pair,
            "row_count": len(controls),
        },
        "lineage_discrimination": {
            "class": (
                "lineage_aware_selection_discriminates_pair_like_outcome"
                if inherited_pair > control_pair
                else "lineage_aware_selection_not_discriminative_or_controls_competitive"
            )
        },
        "claim_boundary": {
            "class": "lineage_aware_execute_validation_not_native_recurrence",
            "native_v22_recurrent_execute_promoted": False,
            "recurrent_polarity_generation_promoted": False,
        },
    }


def _final_summary(
    *,
    out_root: Path,
    selected: list[dict[str, Any]],
    execute_summary: dict[str, Any],
    feedback_summary: dict[str, Any],
    polarity_summary: dict[str, Any],
    pair_summary: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    feedback_manifest = _load_json(out_root / "feedback_execute/p30_step49y_feedback_execute_manifest.json")
    outcome_rows = _outcome_rows(selected, feedback_manifest, pair_summary, args)
    aggregate = _aggregate_by_role(outcome_rows)
    post = _post_result_classification(
        outcome_rows=outcome_rows,
        execute_summary=execute_summary,
        feedback_summary=feedback_summary,
    )
    inherited = aggregate.get("lineage_aware_inherited_selector_like_candidate", {})
    controls = aggregate.get("premature_lineage_early_polarity_control", {})
    inherited_pair = int(inherited.get("pair_like_rows") or 0)
    control_pair = int(controls.get("pair_like_rows") or 0)
    inherited_rows = int(inherited.get("row_count") or 0)
    control_rows = int(controls.get("row_count") or 0)
    feedback_delta = int(feedback_summary["classification"]["field_delta_rows"])

    assigned = [
        "step49y_lineage_aware_second_generation_execute_validation",
        "step49y_lineage_aware_selection_not_v22_policy_change",
        "step49y_inherited_selector_like_execute_candidate",
        "step49y_premature_lineage_execute_control",
        "step49y_post_split_geometry_classified",
        "step49y_no_native_recurrent_execution_claim",
    ]
    if inherited_pair > control_pair:
        verdict = "step49y_lineage_aware_execute_candidate_pair_like_controls_separated_non_promoting"
    elif inherited_pair and control_pair:
        verdict = "step49y_lineage_aware_execute_pair_like_controls_competitive_non_promoting"
    elif feedback_delta:
        verdict = "step49y_lineage_aware_execute_geometry_observed_no_pair_like_discrimination_non_promoting"
    else:
        verdict = "step49y_lineage_aware_execute_no_detected_feedback_geometry_non_promoting"

    interpretation = (
        "49Y executes the 49X early C-restart classes by lineage-aware row selection only. "
        f"Inherited-selector-like rows produced pair-like post-split geometry in {inherited_pair} / {inherited_rows} rows. "
        f"Premature-lineage early-polarity controls produced pair-like post-split geometry in {control_pair} / {control_rows} rows. "
        f"Feedback field deltas were detected in {feedback_delta} / {len(outcome_rows)} feedback rows. "
        "The run uses original 49V packet ids and Appendix-C policy ids to reproduce the prepared hashes, so this is an "
        "execution validation of a staged classifier selection, not native v22 lineage maturity or continuous recurrent execution."
    )
    summary = {
        "schema_name": "P30Step49YLineageAwareSecondGenerationExecuteValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_cuda_lineage_aware_second_generation_execute_validation",
        "verdict": verdict,
        "intro": INTRO,
        "source_49x_summary": _rel(_repo(args.source_49x_summary)),
        "source_49v_g2_manifest": _rel(_repo(args.source_49v_g2_manifest)),
        "method": {
            "mode": "lineage_aware_row_selection_matched_no_feedback_feedback_execute",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "lineage_aware_row_selection_only": True,
            "uses_original_49v_packet_ids_and_policy_ids": True,
            "selected_row_count": len(selected),
            "matched_no_feedback_feedback_pairs": len(selected),
            "steps": int(args.steps),
            "field_interval": int(args.field_interval),
            "field_downsample": int(args.field_downsample),
            "low_delta_threshold": float(args.low_delta_threshold),
        },
        "assigned_classes": assigned,
        "aggregate_by_role": aggregate,
        "outcome_rows": outcome_rows,
        "post_result_classification": post,
        "execute_summary": {
            "verdict": execute_summary.get("verdict"),
            "executed_row_count": execute_summary["classification"]["executed_row_count"],
            "row_count": execute_summary["classification"]["row_count"],
        },
        "feedback_summary": {
            "verdict": feedback_summary.get("verdict"),
            "feedback_core_rows": feedback_summary["classification"]["feedback_core_rows"],
            "field_delta_rows": feedback_summary["classification"]["field_delta_rows"],
        },
        "polarity_summary": {
            "verdict": polarity_summary.get("verdict"),
            "row_count": polarity_summary.get("row_count"),
            "bipolar_transform_candidate_row_count": polarity_summary.get("bipolar_transform_candidate_row_count"),
            "polarity_multiplication_candidate_row_count": polarity_summary.get(
                "polarity_multiplication_candidate_row_count"
            ),
        },
        "pair_summary": {
            "verdict": pair_summary.get("verdict"),
            "row_count": pair_summary.get("row_count"),
            "local_pair_multiplicity_row_count": pair_summary.get("local_pair_multiplicity_row_count"),
        },
        "classification": {
            "inherited_selector_like_pair_like_rows": inherited_pair,
            "inherited_selector_like_rows": inherited_rows,
            "premature_control_pair_like_rows": control_pair,
            "premature_control_rows": control_rows,
            "lineage_aware_selection_pair_like_discriminative": inherited_pair > control_pair,
            "native_v22_recurrent_execute_observed": False,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "lineage_aware_selection_only": True,
            "simulator_v22_unchanged": True,
            "staged_c_initialized_rows_not_continuous_in_run_recurrence": True,
            "post_split_geometry_class_only": True,
            "no_native_v22_lineage_maturity_policy": True,
            "no_native_recurrent_execute_claim": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Classify 49Y's outcome before adding any new policy layer. If inherited-selector-like rows separate from "
            "premature controls, the next object is a small replication or a declared sequential policy design. If controls "
            "are competitive, keep early C-restart polarity as a broader transform class and redesign controls/selectors."
        ),
    }
    return summary, outcome_rows, _build_ladder(args)


def _write_final_outputs(
    summary: dict[str, Any],
    outcome_rows: list[dict[str, Any]],
    ladder: dict[str, Any],
    args: argparse.Namespace,
) -> None:
    out_root = _repo(args.out_root)
    _write_json(out_root / f"{args.artifact_stem}_summary.json", summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(out_root / "p30_step49y_classification_ladder_v43.json", ladder)
    _write_jsonl(out_root / f"{args.artifact_stem}_outcome_rows.jsonl", outcome_rows)
    lines = [
        "# P30 Step 49Y - Lineage-Aware Second-Generation Execute Validation",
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
        "## Role Aggregate",
        "",
        "| role | rows | pair-like | low delta | high delta | median delta | classes |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for role, item in summary["aggregate_by_role"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['low_delta_rows']} | {item['high_delta_rows']} | "
            f"{_fmt(item['median_peak_delta'])} | "
            f"{json.dumps(item['observed_post_split_class_counts'], sort_keys=True)} |"
        )
    lines.extend(
        [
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
            "49Y is lineage-aware row-selection execution validation only.",
            "It does not modify simulation-v22-cuda.py and does not implement native lineage maturity.",
            "No native recurrent execution, recurrent polarity generation, identity, abundance, learning, collapse, or basin claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def _update_manifest(summary: dict[str, Any]) -> None:
    manifest_path = ROOT / "outputs/p30/cross-paper-rc-property-audit-v1/manifest.json"
    if not manifest_path.exists():
        return
    manifest = _load_json(manifest_path)
    manifest["date"] = "2026-05-26"
    manifest["latest_p30_extension_step"] = "49Y"
    manifest["latest_p30_extension_result"] = {
        "step": "49Y",
        "name": "Lineage-Aware Second-Generation Execute Validation",
        "runner": "experiments/scripts/p30_run_step49y_lineage_aware_second_generation_execute_validation.py",
        "output_root": "outputs/p30/step49y-lineage-aware-second-generation-execute-validation-v1/",
        "verdict": summary["verdict"],
        "execution": {
            "cuda_dispatched": True,
            "simulator_v22_modified": False,
            "lineage_aware_row_selection_only": True,
            "second_generation_execute_rows": summary["execute_summary"]["executed_row_count"],
        },
        "classification": summary["post_result_classification"],
        "interpretation": summary["classification"]["result_interpretation"],
        "claim_boundary": summary["claim_boundary"],
    }
    manifest["next_recommended_executable_step"] = summary["next_recommended_step"]
    manifest["next_recommended_executable_output_root"] = "to_be_defined_after_step49y"
    manifest["next_recommended_experiment_shape"] = "post-49Y classification before any new policy layer"
    _write_json(manifest_path, manifest)


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")

    out_root = _repo(args.out_root)
    no_feedback_root = out_root / "no_feedback_execute"
    feedback_root = out_root / "feedback_execute"
    no_feedback_stem = "p30_step49y_no_feedback_execute"
    feedback_stem = "p30_step49y_feedback_execute"
    no_feedback_manifest_path = no_feedback_root / f"{no_feedback_stem}_manifest.json"
    feedback_manifest_path = feedback_root / f"{feedback_stem}_manifest.json"

    if args.analyze_only:
        selection = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selection["selected"]
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path, args)
        feedback_args = _args_with(args, step49y_no_feedback_manifest=no_feedback_manifest_path)
        feedback_summary = _feedback_summary(_load_json(feedback_manifest_path), feedback_manifest_path, feedback_args)
        _write_execute_summary(no_feedback_root, execute_summary, no_feedback_stem)
        _write_feedback_summary(feedback_root, feedback_summary, feedback_stem)
        polarity_summary, pair_summary = _run_classifiers(out_root, args)
        final_summary, outcome_rows, ladder = _final_summary(
            out_root=out_root,
            selected=selected,
            execute_summary=execute_summary,
            feedback_summary=feedback_summary,
            polarity_summary=polarity_summary,
            pair_summary=pair_summary,
            args=args,
        )
        _write_final_outputs(final_summary, outcome_rows, ladder, args)
        _update_manifest(final_summary)
        return 0

    if out_root.exists() and any(out_root.iterdir()):
        if not args.allow_overwrite:
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    no_feedback_root.mkdir(parents=True, exist_ok=True)
    feedback_root.mkdir(parents=True, exist_ok=True)

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    selected, source_manifest = _selected_rows(args)
    policies = dict(source_manifest["policies"])
    _write_selection_catalog(out_root, selected, args)

    no_feedback_rows = [_row_from_candidate(item, feedback=False) for item in selected]
    feedback_rows = [_row_from_candidate(item, feedback=True) for item in selected]
    common_claim_boundary = {
        "lineage_aware_row_selection_only": True,
        "uses_original_49v_packet_ids_and_policy_ids": True,
        "simulator_v22_unchanged": True,
        "no_native_recurrent_execute_claim": True,
        "no_recurrent_polarity_generation_claim": True,
    }

    no_feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49YNoFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run 49X selected early C-restart rows without split feedback.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_49v_g2_manifest": _rel(_repo(args.source_49v_g2_manifest)),
        "source_49x_summary": _rel(_repo(args.source_49x_summary)),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": policies,
        "claim_boundary": dict(common_claim_boundary, split_feedback_enabled=False),
        "planned_rows": [
            {
                "row_id": row["row_id"],
                "source_prepare_row_id": row["source_prepare_row_id"],
                "source_run_row_id": row["source_run_row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "row_role": row["row_role"],
                "early_c_restart_class": row["early_c_restart_class"],
                "packet_id": row["packet_id"],
                "selected_prepare_step": int(row["selected_prepare_step"]),
                "selected_prepare_hash": row["selected_prepare_hash"],
            }
            for row in no_feedback_rows
        ],
        "runs": [],
    }
    _write_json(no_feedback_manifest_path, no_feedback_manifest)
    no_feedback_args = _args_with(args, out_root=no_feedback_root, artifact_stem=no_feedback_stem)
    start = time.time()
    no_feedback_results = _run_no_feedback_rows(
        no_feedback_rows, no_feedback_args, contract, plan, policies, no_feedback_manifest
    )
    no_feedback_manifest["runs"] = sorted(no_feedback_results, key=lambda item: item["row_id"])
    no_feedback_manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
    no_feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(no_feedback_manifest_path, no_feedback_manifest)
    if args.dry_run:
        return 0

    execute_summary = _execute_summary(no_feedback_manifest, no_feedback_manifest_path, args)
    _write_execute_summary(no_feedback_root, execute_summary, no_feedback_stem)

    feedback_policies = dict(policies)
    feedback_policies.update(
        _write_feedback_policy_wrapper(
            out_root=out_root,
            base_policy_path=_repo(args.base_feedback_policy),
            source_policies=policies,
            packet_ids=[str(row["packet_id"]) for row in feedback_rows],
        )
    )
    feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49YFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run 49X selected early C-restart rows with existing split feedback enabled.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_49v_g2_manifest": _rel(_repo(args.source_49v_g2_manifest)),
        "source_49x_summary": _rel(_repo(args.source_49x_summary)),
        "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": feedback_policies,
        "claim_boundary": dict(common_claim_boundary, split_feedback_enabled=True),
        "planned_rows": [
            {
                "row_id": row["row_id"],
                "source_prepare_row_id": row["source_prepare_row_id"],
                "source_run_row_id": row["source_run_row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "row_role": row["row_role"],
                "early_c_restart_class": row["early_c_restart_class"],
                "packet_id": row["packet_id"],
                "selected_prepare_step": int(row["selected_prepare_step"]),
                "selected_prepare_hash": row["selected_prepare_hash"],
            }
            for row in feedback_rows
        ],
        "runs": [],
    }
    _write_json(feedback_manifest_path, feedback_manifest)
    feedback_args = _args_with(
        args,
        out_root=feedback_root,
        artifact_stem=feedback_stem,
        step49y_no_feedback_manifest=no_feedback_manifest_path,
    )
    start = time.time()
    feedback_results = _run_feedback_rows(feedback_rows, feedback_args, contract, plan, feedback_policies, feedback_manifest)
    feedback_manifest["runs"] = sorted(feedback_results, key=lambda item: item["row_id"])
    feedback_manifest["phase_status"] = "runs_complete"
    feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(feedback_manifest_path, feedback_manifest)

    feedback_summary = _feedback_summary(feedback_manifest, feedback_manifest_path, feedback_args)
    _write_feedback_summary(feedback_root, feedback_summary, feedback_stem)
    failed = [row for row in no_feedback_manifest["runs"] + feedback_manifest["runs"] if row.get("status") == "fail"]
    if failed:
        return int(failed[0].get("returncode") or 1)

    polarity_summary, pair_summary = _run_classifiers(out_root, args)
    final_summary, outcome_rows, ladder = _final_summary(
        out_root=out_root,
        selected=selected,
        execute_summary=execute_summary,
        feedback_summary=feedback_summary,
        polarity_summary=polarity_summary,
        pair_summary=pair_summary,
        args=args,
    )
    _write_final_outputs(final_summary, outcome_rows, ladder, args)
    _update_manifest(final_summary)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
