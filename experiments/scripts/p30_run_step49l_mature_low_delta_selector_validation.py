#!/usr/bin/env python3
"""P30 Step 49L: validate mature-phase/low-delta selector with fresh CUDA rows."""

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
from p30_run_step49j_selector_only_split_neck_cohort import _candidate_catalog  # noqa: E402


STEP48B_MANIFEST = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_manifest.json"
)
STEP49K_SUMMARY = (
    ROOT
    / "outputs/p30/step49k-phase-load-low-delta-selector-classifier-v1/"
    / "p30_step49k_phase_load_low_delta_selector_classifier_summary.json"
)
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49k-phase-load-low-delta-selector-classifier-v1/"
    / "p30_step49k_classification_ladder_v29.json"
)
OUT_ROOT = ROOT / "outputs/p30/step49l-mature-low-delta-selector-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49l_mature_low_delta_selector_validation_summary_v1.json"


INTRO = """\
Step 49L validates the 49K selector candidate with fresh CUDA rows.

49K did not promote a property. It classified existing Step 49 observation rows
and found a cleaner selector than target-to-neck distance:

  mature phase + low feedback delta

The important negative control was also clear:

  low delta before the mature phase does not select pair-like geometry.

So 49L should not continue target-to-neck-distance selection. It should run a
fresh matched no-feedback/feedback panel over prepare hashes not used by the
49G/49J observation rows, then classify the actual post-split geometry.

The declared validation question is:

  Do fresh mature-phase selected rows fall into the low-delta/pair-like class
  more reliably than pre-mature or neck-proximal-without-mature controls?

The controls are part of the validation object:

  low-delta-but-pre-mature challenge rows,
  direct neck-proximal rows without mature phase,
  a northcap50 external shape member.

This remains P30 diagnostic work. A pass would validate a selector candidate
for the next rung, not recurrent polarity generation, identity, abundance, or
basin objecthood.
"""


PREFERRED_ROWS = [
    {
        "selection_role": "mature_phase_candidate",
        "load_id": "48B_y3170_northcap40",
        "seed": 2705,
        "prepare_step": 200,
        "reason": "fresh northcap40 mature mid-phase polarity-present row",
    },
    {
        "selection_role": "mature_phase_candidate",
        "load_id": "48B_y3170_northcap40",
        "seed": 2705,
        "prepare_step": 250,
        "reason": "fresh northcap40 mature mid-phase neck-compact row",
    },
    {
        "selection_role": "mature_phase_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2704,
        "prepare_step": 330,
        "reason": "fresh northcap30 mature late-phase compact row",
    },
    {
        "selection_role": "mature_phase_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2705,
        "prepare_step": 180,
        "reason": "fresh northcap30 mature neck-proximal row",
    },
    {
        "selection_role": "mature_phase_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2706,
        "prepare_step": 180,
        "reason": "fresh northcap30 mature neck-distant row",
    },
    {
        "selection_role": "external_shape_mature_control",
        "load_id": "48B_y3180_northcap50",
        "seed": 2706,
        "prepare_step": 170,
        "reason": "fresh northcap50 mature external shape member",
    },
    {
        "selection_role": "pre_mature_control",
        "load_id": "48B_y3170_northcap40",
        "seed": 2706,
        "prepare_step": 100,
        "reason": "fresh pre-mature northcap40 control",
    },
    {
        "selection_role": "pre_mature_control",
        "load_id": "48B_y3180_northcap30",
        "seed": 2704,
        "prepare_step": 100,
        "reason": "fresh pre-mature northcap30 control",
    },
    {
        "selection_role": "neck_proximal_pre_mature_control",
        "load_id": "48B_y3180_northcap30",
        "seed": 2705,
        "prepare_step": 160,
        "reason": "fresh neck-proximal row below mature threshold",
    },
    {
        "selection_role": "neck_proximal_pre_mature_control",
        "load_id": "48B_y3180_northcap30",
        "seed": 2706,
        "prepare_step": 90,
        "reason": "fresh neck-proximal compact row below mature threshold",
    },
]


CLASSES = [
    {
        "class_id": "step49l_mature_low_delta_selector_validation",
        "definition": "49L validates the Step 49K mature-phase/low-delta selector with fresh matched no-feedback/feedback CUDA rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_fresh_mature_phase_pair_like_candidate",
        "definition": "Fresh mature-phase rows express pair-like post-split geometry under matched feedback classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_fresh_mature_phase_low_delta_candidate",
        "definition": "Fresh mature-phase rows express low feedback delta under matched no-feedback/feedback comparison.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_pre_mature_control_not_pair_like",
        "definition": "Pre-mature controls do not express pair-like post-split geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_neck_proximity_not_sufficient_control",
        "definition": "Neck-proximal rows without mature phase do not validate target-to-neck proximity as a sufficient selector.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_external_shape_member_audited",
        "definition": "49L includes a northcap50 external shape member to test whether mature-phase behavior generalizes outside the 49K primary loads.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
    {
        "class_id": "step49l_no_recurrent_polarity_generation_yet",
        "definition": "49L validates a selector candidate only and does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49L",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49L mature-low-delta selector validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step49k-summary", type=Path, default=STEP49K_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49l_mature_low_delta_selector_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument(
        "--load-ids",
        nargs="+",
        default=["48B_y3170_northcap40", "48B_y3180_northcap30", "48B_y3180_northcap50"],
    )
    parser.add_argument("--grid-nx", type=int, default=512)
    parser.add_argument("--grid-ny", type=int, default=512)
    parser.add_argument("--selector-roi-radius", type=int, default=20)
    parser.add_argument("--selector-sign-threshold-frac", type=float, default=0.25)
    parser.add_argument("--selector-balance-threshold", type=float, default=0.20)
    parser.add_argument("--selector-resolved-separation-threshold", type=float, default=4.0)
    parser.add_argument("--selector-axis-alignment-threshold", type=float, default=0.35)
    parser.add_argument("--selector-min-component-pixels", type=int, default=3)
    parser.add_argument("--selector-neck-distance-threshold", type=float, default=4.0)
    parser.add_argument("--classification-roi-radius", type=int, default=80)
    parser.add_argument("--classification-min-component-pixels", type=int, default=12)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--low-delta-threshold", type=float, default=0.05)
    parser.add_argument("--mature-step-threshold", type=int, default=170)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _args_with(args: argparse.Namespace, **updates: Any) -> SimpleNamespace:
    payload = dict(vars(args))
    payload.update(updates)
    return SimpleNamespace(**payload)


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


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value).strip("_")


def _load_id_tag(load_id: str) -> str:
    return _sanitize(load_id.replace("48B_", ""))


def _select_candidates(source_manifest: dict[str, Any], args: argparse.Namespace) -> list[dict[str, Any]]:
    catalog = _candidate_catalog(source_manifest, args)
    by_key = {
        (str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])): row
        for row in catalog
    }
    selected: list[dict[str, Any]] = []
    for spec in PREFERRED_ROWS:
        key = (str(spec["load_id"]), int(spec["seed"]), int(spec["prepare_step"]))
        if key not in by_key:
            raise KeyError(f"Missing 49L preferred prepare row: {key}")
        row = dict(by_key[key])
        row["selection_role"] = spec["selection_role"]
        row["selection_reason"] = spec["reason"]
        selected.append(row)
    return selected


def _write_selection_catalog(out_root: Path, catalog_rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    payload = {
        "schema_name": "P30Step49LSelectionCatalog",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "intro": INTRO,
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49k_summary": _rel(_repo(args.step49k_summary)),
        "selection_contract": {
            "fresh_prepare_hash_panel": True,
            "simulator_v22_unchanged": True,
            "mature_step_threshold": int(args.mature_step_threshold),
            "low_delta_threshold": float(args.low_delta_threshold),
            "preferred_rows": PREFERRED_ROWS,
        },
        "selected_count": len(catalog_rows),
        "selected": catalog_rows,
    }
    _write_json(out_root / f"{args.artifact_stem}_selection_catalog.json", payload)
    (out_root / f"{args.artifact_stem}_selection_catalog.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in catalog_rows) + "\n",
        encoding="utf-8",
    )


def _row_from_candidate(candidate: dict[str, Any], source_rows: dict[str, dict[str, Any]], *, feedback: bool) -> dict[str, Any]:
    source = dict(source_rows[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _load_id_tag(str(candidate["load_id"]))
    row_prefix = "49l_feedback" if feedback else "49l_execute"
    row = dict(source)
    source_prepare_row_id = (
        f"{candidate['source_run_row_id']}::step{int(candidate['prepare_step'])}::"
        f"{str(candidate['prepare_hash'])[:12]}"
    )
    row.update(
        {
            "source_prepare_row_id": source_prepare_row_id,
            "source_run_row_id": candidate["source_run_row_id"],
            "row_id": (
                f"{row_prefix}_{load_tag}_seed{int(candidate['seed'])}_"
                f"step{int(candidate['prepare_step'])}_{role_tag}_{str(candidate['prepare_hash'])[:8]}"
            ),
            "row_family": "49L_mature_low_delta_selector_validation",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "fresh_mature_low_delta_selector_validation",
            "available_prepare_steps": [],
            "selected_prepare_record": candidate["record"],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate["selector_class"],
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "selector_neck_metric": candidate["neck_metric"],
            "selector_pre_field_step": candidate.get("pre_field_step"),
            "selector_pre_field_available": bool(candidate.get("pre_field_available")),
            "selector_selection_role": str(candidate["selection_role"]),
            "selection_reason": str(candidate["selection_reason"]),
        }
    )
    return row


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
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49l_v1"
    policy["namespace"] = "p30_mature_low_delta_selector_validation"
    policy["scope"]["purpose"] = "P30 Step 49L mature/low-delta selector validation feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49L selected packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49l_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _execute_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    verdict = (
        "step49l_selected_prepare_hashes_execute_reached_non_promoting"
        if rows and executed_rows == len(rows)
        else "step49l_selected_prepare_hashes_partial_execute_reached_non_promoting"
    )
    return {
        "schema_name": "P30Step49LNoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_no_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "method": {
            "mode": "fresh_mature_low_delta_validation_no_feedback_execute",
            "split_feedback_enabled": False,
            "cuda_dispatched": not bool(args.dry_run),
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
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
    }


def _feedback_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    no_feedback_manifest = _load_json(_repo(args.step49l_no_feedback_manifest))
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
        "step49l_split_feedback_couples_into_geometry_non_promoting"
        if feedback_core and delta_rows
        else "step49l_split_feedback_no_detected_geometry_non_promoting"
    )
    return {
        "schema_name": "P30Step49LFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "source_no_feedback_manifest": _rel(_repo(args.step49l_no_feedback_manifest)),
        "method": {
            "mode": "fresh_mature_low_delta_validation_feedback_execute",
            "split_feedback_enabled": True,
            "feedback_policy_id": manifest["policies"]["feedback_policy_id"],
            "field_delta_tolerance": float(args.field_delta_tolerance),
            "cuda_dispatched": not bool(args.dry_run),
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
    (out_root / f"{stem}_row_execute_audit.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_execute_audit"]) + "\n",
        encoding="utf-8",
    )


def _write_feedback_summary(out_root: Path, summary: dict[str, Any], stem: str) -> None:
    _write_json(out_root / f"{stem}_summary.json", summary)
    (out_root / f"{stem}_row_feedback_audit.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_feedback_audit"]) + "\n",
        encoding="utf-8",
    )


def _run_classifier(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, text=True, check=True)


def _run_classifiers(out_root: Path, args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    feedback_manifest = out_root / "feedback_execute/p30_step49l_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49l_feedback_execute_summary.json"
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
            "p30_step49l_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49l_resolvable_polarity_probe_summary_v1.json"),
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
            str(polarity_root / "p30_step49l_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49l_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49l_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49l_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49l_component_pair_classifier_summary.json"),
    )


def _pair_row_class(row: dict[str, Any]) -> str:
    classes = set(str(item) for item in row.get("assigned_row_classes") or [])
    if "step49c_resolved_local_polarity_pair_multiplicity_candidate" in classes:
        return "resolved_local_pair_multiplicity_like"
    if "step49c_local_polarity_pair_multiplicity_candidate" in classes:
        return "local_pair_multiplicity_like"
    if "step49c_resolved_single_bipolar_transform_without_pair_multiplication" in classes:
        return "resolved_single_bipolar_scar"
    if "step49c_component_pair_texture_without_resolved_transform" in classes:
        return "component_pair_texture_without_resolved_transform"
    if "step49c_fragmented_polarity_components_without_resolved_transform" in classes:
        return "fragmented_polarity_texture"
    if "step49c_unresolved_polarity_scar_after_native_readback" in classes:
        return "unresolved_polarity_scar"
    return "unclassified_post_split_geometry"


def _pair_like(label: str) -> bool:
    return label in {
        "resolved_local_pair_multiplicity_like",
        "local_pair_multiplicity_like",
        "component_pair_texture_without_resolved_transform",
    }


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
        mature = int(selected_row["prepare_step"]) >= int(args.mature_step_threshold)
        low_delta = peak_delta < float(args.low_delta_threshold)
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step": int(selected_row["prepare_step"]),
                "selection_role": selected_row["selection_role"],
                "selection_reason": selected_row["selection_reason"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "neck_distance_px": selected_row["neck_metric"].get("neck_distance_px"),
                "mature_phase": mature,
                "low_delta_observed": low_delta,
                "mature_low_delta_observed": bool(mature and low_delta),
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
        out[role] = {
            "row_count": len(items),
            "pair_like_rows": sum(1 for row in items if bool(row["pair_like_observed"])),
            "low_delta_rows": sum(1 for row in items if bool(row["low_delta_observed"])),
            "mature_low_delta_rows": sum(1 for row in items if bool(row["mature_low_delta_observed"])),
            "observed_post_split_class_counts": dict(
                sorted(Counter(str(row["observed_post_split_class"]) for row in items).items())
            ),
            "median_peak_delta": float(np.median([_safe(row["peak_delta_magnitude_max"]) for row in items])),
            "median_prepare_step": float(np.median([int(row["prepare_step"]) for row in items])),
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
    out["schema_name"] = "P30Step49LMatureLowDeltaSelectorValidationLadderV30"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49l_mature_low_delta_selector_validation_extension"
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
        "selector_only_split_neck_condition",
        "phase_load_low_delta_selector_candidate",
        "fresh_mature_low_delta_selector_validation",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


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
    feedback_manifest = _load_json(out_root / "feedback_execute/p30_step49l_feedback_execute_manifest.json")
    outcome_rows = _outcome_rows(selected, feedback_manifest, pair_summary, args)
    aggregate = _aggregate_by_role(outcome_rows)
    mature_rows = [row for row in outcome_rows if row["selection_role"] == "mature_phase_candidate"]
    mature_pair = sum(1 for row in mature_rows if row["pair_like_observed"])
    mature_low = sum(1 for row in mature_rows if row["low_delta_observed"])
    mature_both = sum(1 for row in mature_rows if row["mature_low_delta_observed"] and row["pair_like_observed"])
    pre_rows = [row for row in outcome_rows if row["selection_role"] == "pre_mature_control"]
    neck_pre_rows = [row for row in outcome_rows if row["selection_role"] == "neck_proximal_pre_mature_control"]
    external_rows = [row for row in outcome_rows if row["selection_role"] == "external_shape_mature_control"]
    pre_pair = sum(1 for row in pre_rows if row["pair_like_observed"])
    neck_pre_pair = sum(1 for row in neck_pre_rows if row["pair_like_observed"])
    external_pair = sum(1 for row in external_rows if row["pair_like_observed"])

    assigned = [
        "step49l_mature_low_delta_selector_validation",
        "step49l_external_shape_member_audited",
        "step49l_no_recurrent_polarity_generation_yet",
    ]
    if mature_rows and mature_pair == len(mature_rows):
        assigned.append("step49l_fresh_mature_phase_pair_like_candidate")
    if mature_rows and mature_low == len(mature_rows):
        assigned.append("step49l_fresh_mature_phase_low_delta_candidate")
    if pre_rows and pre_pair == 0:
        assigned.append("step49l_pre_mature_control_not_pair_like")
    if neck_pre_rows and neck_pre_pair < len(neck_pre_rows):
        assigned.append("step49l_neck_proximity_not_sufficient_control")

    if mature_rows and mature_pair == len(mature_rows) and mature_low == len(mature_rows):
        verdict = "step49l_fresh_mature_low_delta_selector_validated_non_promoting"
    elif mature_rows and mature_pair == len(mature_rows):
        verdict = "step49l_fresh_mature_phase_pair_like_validated_low_delta_partial_non_promoting"
    elif mature_pair:
        verdict = "step49l_fresh_mature_phase_selector_partial_non_promoting"
    else:
        verdict = "step49l_fresh_mature_phase_selector_not_validated_non_promoting"

    interpretation = (
        "49L validates the 49K selector candidate with fresh matched CUDA rows. "
        f"Mature-phase candidates produced pair-like geometry in {mature_pair} / {len(mature_rows)} rows "
        f"and low-delta feedback in {mature_low} / {len(mature_rows)} rows. "
        f"Pre-mature controls produced pair-like geometry in {pre_pair} / {len(pre_rows)} rows, "
        f"and neck-proximal pre-mature controls produced pair-like geometry in {neck_pre_pair} / {len(neck_pre_rows)} rows. "
        f"The external northcap50 mature member produced pair-like geometry in {external_pair} / {len(external_rows)} rows. "
        "This remains a selector validation, not recurrent polarity generation or basin objecthood."
    )
    summary = {
        "schema_name": "P30Step49LMatureLowDeltaSelectorValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_mature_low_delta_selector_validation",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49k_summary": _rel(_repo(args.step49k_summary)),
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "method": {
            "mode": "fresh_cuda_matched_no_feedback_feedback_selector_validation",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "selected_prepare_hash_count": len(selected),
            "matched_no_feedback_feedback_pairs": len(selected),
            "mature_step_threshold": int(args.mature_step_threshold),
            "low_delta_threshold": float(args.low_delta_threshold),
            "field_downsample": int(args.field_downsample),
        },
        "assigned_classes": assigned,
        "aggregate_by_role": aggregate,
        "outcome_rows": outcome_rows,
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
            "fresh_mature_phase_pair_like_rows": mature_pair,
            "fresh_mature_phase_rows": len(mature_rows),
            "fresh_mature_low_delta_rows": mature_low,
            "fresh_mature_low_delta_pair_like_rows": mature_both,
            "pre_mature_control_pair_like_rows": pre_pair,
            "pre_mature_control_rows": len(pre_rows),
            "neck_proximal_pre_mature_pair_like_rows": neck_pre_pair,
            "neck_proximal_pre_mature_rows": len(neck_pre_rows),
            "external_shape_mature_pair_like_rows": external_pair,
            "external_shape_mature_rows": len(external_rows),
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "fresh_cuda_validation_not_final_replication": True,
            "selector_validation_only": True,
            "simulator_v22_unchanged": True,
            "no_direct_feedback_neck_placement": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_commitment_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": (
            "Classify whether the fresh 49L validation supports a promoted selector-validation class. "
            "Only if mature low-delta remains clean should the next rung test recurrent polarity-generation behavior."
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
    _write_json(out_root / "p30_step49l_classification_ladder_v30.json", ladder)
    (out_root / f"{args.artifact_stem}_outcome_rows.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in outcome_rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49L - Mature Low-Delta Selector Validation",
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
        "| role | rows | pair-like | low delta | mature+low delta | median delta | classes |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for role, item in summary["aggregate_by_role"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['low_delta_rows']} | {item['mature_low_delta_rows']} | "
            f"{_fmt(item['median_peak_delta'])} | "
            f"{json.dumps(item['observed_post_split_class_counts'], sort_keys=True)} |"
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
            "49L validates a selector candidate with fresh CUDA rows.",
            "It does not modify simulation-v22-cuda.py and does not directly place feedback at a neck.",
            "No recurrent polarity generation, identity, abundance, learning, collapse, or basin claim is promoted.",
            "```",
        ]
    )
    (out_root / f"{args.artifact_stem}_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo(args.out_root)
    no_feedback_root = out_root / "no_feedback_execute"
    feedback_root = out_root / "feedback_execute"
    no_feedback_stem = "p30_step49l_no_feedback_execute"
    feedback_stem = "p30_step49l_feedback_execute"
    no_feedback_manifest_path = no_feedback_root / f"{no_feedback_stem}_manifest.json"
    feedback_manifest_path = feedback_root / f"{feedback_stem}_manifest.json"

    if args.analyze_only:
        selection = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selection["selected"]
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path, args)
        feedback_args = _args_with(args, step49l_no_feedback_manifest=no_feedback_manifest_path)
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
    source_manifest = _load_json(_repo(args.step48b_manifest))
    step49k = _load_json(_repo(args.step49k_summary))
    source_rows = {str(row["row_id"]): row for row in source_manifest.get("runs", [])}
    policies = dict(source_manifest["policies"])
    selected = _select_candidates(source_manifest, args)
    _write_selection_catalog(out_root, selected, args)

    no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
    feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]
    no_feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49LNoFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run fresh mature/low-delta selector validation rows without split feedback.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49k_summary": _rel(_repo(args.step49k_summary)),
        "source_step49k_verdict": step49k.get("verdict"),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": policies,
        "claim_boundary": {
            "fresh_selector_validation": True,
            "split_feedback_enabled": False,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "planned_rows": [
            {
                "row_id": row["row_id"],
                "source_prepare_row_id": row["source_prepare_row_id"],
                "source_run_row_id": row["source_run_row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "row_role": row["row_role"],
                "selector_class": row["selector_class"],
                "selector_score": row["selector_score"],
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
        "schema_name": "P30Step49LFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run fresh mature/low-delta selector validation rows with existing split feedback enabled.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49k_summary": _rel(_repo(args.step49k_summary)),
        "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": feedback_policies,
        "claim_boundary": {
            "fresh_selector_validation": True,
            "split_feedback_enabled": True,
            "direct_feedback_neck_placement": False,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
        },
        "planned_rows": [
            {
                "row_id": row["row_id"],
                "source_prepare_row_id": row["source_prepare_row_id"],
                "source_run_row_id": row["source_run_row_id"],
                "load_id": row["load_id"],
                "seed": int(row["seed"]),
                "row_role": row["row_role"],
                "selector_class": row["selector_class"],
                "selector_score": row["selector_score"],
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
        step49l_no_feedback_manifest=no_feedback_manifest_path,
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
