#!/usr/bin/env python3
"""P30 Step 49N: validate the 49M selector axis with fresh CUDA rows."""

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
from p30_run_step49l_mature_low_delta_selector_validation import (  # noqa: E402
    _args_with,
    _pair_like,
    _pair_row_class,
    _safe,
)


STEP48B_MANIFEST = (
    ROOT
    / "outputs/p30/step48b-stable-prepare-search-v1/"
    / "p30_step48b_stable_prepare_search_manifest.json"
)
STEP49M_SUMMARY = (
    ROOT
    / "outputs/p30/step49m-selector-axis-exception-classifier-v1/"
    / "p30_step49m_selector_axis_exception_classifier_summary.json"
)
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49m-selector-axis-exception-classifier-v1/"
    / "p30_step49m_classification_ladder_v31.json"
)
STEP49J_SELECTION = (
    ROOT
    / "outputs/p30/step49j-selector-only-split-neck-cohort-v1/"
    / "p30_step49j_selector_only_split_neck_cohort_selector_catalog.json"
)
STEP49L_SELECTION = (
    ROOT
    / "outputs/p30/step49l-mature-low-delta-selector-validation-v1/"
    / "p30_step49l_mature_low_delta_selector_validation_selection_catalog.json"
)
OUT_ROOT = ROOT / "outputs/p30/step49n-selector-axis-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49n_selector_axis_validation_summary_v1.json"


INTRO = """\
Step 49N validates the Step 49M selector axis with fresh CUDA rows.

49M did not promote recurrent polarity generation. It classified the missing
axis inside 49L:

  mature/external mature + low delta + non-resolved-neck pre-split placement
    -> pair-like post-split geometry

  resolved neck-proximal extended polarity
    -> resolved single-bipolar scar

49N therefore does not continue the naive split-at-neck search. It selects
fresh Step48B prepare hashes that were not used by 49J or 49L, runs matched
no-feedback/feedback execute rows, then classifies the actual post-split
geometry.

The validation question is:

  Does the 49M pre-split selector axis reproduce on fresh rows?

Controls are part of the object:

  resolved-neck extended-polarity scar control,
  pre-mature high-mass neck-distant controls.

The high-delta pre-mature compact exception is retained as a named historical
exception class, but there are no unused fresh Step48B rows in that class after
excluding 49J and 49L selections.
"""


PREFERRED_ROWS = [
    {
        "selection_role": "non_resolved_neck_selector_candidate",
        "load_id": "48B_y3170_northcap40",
        "seed": 2705,
        "prepare_step": 280,
        "expected_axis": "mature_low_delta_compact_or_unresolved_neck_axis",
        "expected_class": "pair_like",
        "reason": "fresh mature compact/unresolved-neck selector candidate",
    },
    {
        "selection_role": "non_resolved_neck_selector_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2704,
        "prepare_step": 340,
        "expected_axis": "mature_low_delta_compact_or_unresolved_neck_axis",
        "expected_class": "pair_like",
        "reason": "fresh mature northcap30 compact/unresolved-neck selector candidate",
    },
    {
        "selection_role": "non_resolved_neck_selector_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2704,
        "prepare_step": 400,
        "expected_axis": "mature_low_delta_compact_or_unresolved_neck_axis",
        "expected_class": "pair_like",
        "reason": "fresh later compact/unresolved-neck selector candidate",
    },
    {
        "selection_role": "non_resolved_neck_selector_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2705,
        "prepare_step": 200,
        "expected_axis": "mature_low_delta_neck_distant_or_edge_axis",
        "expected_class": "pair_like",
        "reason": "fresh mature neck-distant/edge selector candidate",
    },
    {
        "selection_role": "non_resolved_neck_selector_candidate",
        "load_id": "48B_y3180_northcap30",
        "seed": 2706,
        "prepare_step": 190,
        "expected_axis": "mature_low_delta_neck_distant_or_edge_axis",
        "expected_class": "pair_like",
        "reason": "fresh mature neck-distant/edge selector candidate",
    },
    {
        "selection_role": "resolved_neck_extended_scar_control",
        "load_id": "48B_y3180_northcap30",
        "seed": 2705,
        "prepare_step": 170,
        "expected_axis": "resolved_neck_proximal_extended_polarity_axis",
        "expected_class": "single_bipolar_scar",
        "reason": "fresh resolved-neck extended-polarity scar control",
    },
    {
        "selection_role": "pre_mature_high_mass_neck_distant_control",
        "load_id": "48B_y3170_northcap40",
        "seed": 2706,
        "prepare_step": 50,
        "expected_axis": "pre_mature_high_mass_neck_distant_axis",
        "expected_class": "single_bipolar_scar",
        "reason": "fresh pre-mature high-mass neck-distant control",
    },
    {
        "selection_role": "pre_mature_high_mass_neck_distant_control",
        "load_id": "48B_y3180_northcap30",
        "seed": 2705,
        "prepare_step": 140,
        "expected_axis": "pre_mature_high_mass_neck_distant_axis",
        "expected_class": "single_bipolar_scar",
        "reason": "fresh pre-mature high-mass neck-distant control",
    },
    {
        "selection_role": "pre_mature_high_mass_neck_distant_control",
        "load_id": "48B_y3180_northcap50",
        "seed": 2704,
        "prepare_step": 60,
        "expected_axis": "pre_mature_high_mass_neck_distant_axis",
        "expected_class": "single_bipolar_scar",
        "reason": "fresh external-shape pre-mature high-mass neck-distant control",
    },
]


CLASSES = [
    {
        "class_id": "step49n_selector_axis_validation",
        "definition": "49N validates the 49M selector axis with fresh matched no-feedback/feedback CUDA rows.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49N",
    },
    {
        "class_id": "step49n_non_resolved_neck_selector_reproduced",
        "definition": "Fresh mature non-resolved-neck selector candidates reproduce pair-like post-split geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49N",
    },
    {
        "class_id": "step49n_resolved_neck_extended_scar_control_reproduced",
        "definition": "Fresh resolved-neck extended-polarity control reproduces resolved single-bipolar scar geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49N",
    },
    {
        "class_id": "step49n_pre_mature_high_mass_control_reproduced",
        "definition": "Fresh pre-mature high-mass neck-distant controls map to resolved single-bipolar scars.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49N",
    },
    {
        "class_id": "step49n_no_recurrent_polarity_generation_yet",
        "definition": "49N validates a selector axis only and does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49N",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49N selector-axis validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step49m-summary", type=Path, default=STEP49M_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49j-selection", type=Path, default=STEP49J_SELECTION)
    parser.add_argument("--step49l-selection", type=Path, default=STEP49L_SELECTION)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49n_selector_axis_validation")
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
    parser.add_argument("--extended-lobe-separation", type=float, default=20.0)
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


def _sanitize(value: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in value).strip("_")


def _load_id_tag(load_id: str) -> str:
    return _sanitize(load_id.replace("48B_", ""))


def _load_used_candidate_ids(paths: list[Path]) -> set[str]:
    used: set[str] = set()
    for path in paths:
        p = _repo(path)
        if not p.exists():
            continue
        payload = _load_json(p)
        for key in ("selected", "selected_rows", "selected_candidates"):
            for row in payload.get(key, []) or []:
                if "candidate_id" in row:
                    used.add(str(row["candidate_id"]))
        for candidate_id in payload.get("selected_candidate_ids", []) or []:
            used.add(str(candidate_id))
    return used


def _observed_axis(candidate: dict[str, Any], args: argparse.Namespace) -> str:
    step = int(candidate["prepare_step"])
    neck = candidate.get("neck_metric") or {}
    dist = _safe(neck.get("neck_distance_px"))
    if dist == 0.0 and neck.get("neck_distance_px") is None:
        dist = 999.0
    sep = _safe(neck.get("lobe_separation_px"))
    if dist <= float(args.selector_neck_distance_threshold) and sep >= float(args.extended_lobe_separation):
        return "resolved_neck_proximal_extended_polarity_axis"
    if step >= int(args.mature_step_threshold):
        if dist <= float(args.selector_neck_distance_threshold):
            return "mature_low_delta_compact_or_unresolved_neck_axis"
        return "mature_low_delta_neck_distant_or_edge_axis"
    return "pre_mature_high_mass_neck_distant_axis"


def _select_candidates(source_manifest: dict[str, Any], args: argparse.Namespace) -> list[dict[str, Any]]:
    catalog = _candidate_catalog(source_manifest, args)
    by_key = {
        (str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])): row
        for row in catalog
    }
    used = _load_used_candidate_ids([args.step49j_selection, args.step49l_selection])
    selected: list[dict[str, Any]] = []
    for spec in PREFERRED_ROWS:
        key = (str(spec["load_id"]), int(spec["seed"]), int(spec["prepare_step"]))
        if key not in by_key:
            raise KeyError(f"Missing 49N preferred prepare row: {key}")
        row = dict(by_key[key])
        if str(row["candidate_id"]) in used:
            raise ValueError(f"49N preferred row is not fresh relative to 49J/49L: {row['candidate_id']}")
        row["selection_role"] = spec["selection_role"]
        row["selection_reason"] = spec["reason"]
        row["expected_axis"] = spec["expected_axis"]
        row["expected_class"] = spec["expected_class"]
        row["observed_pre_split_axis"] = _observed_axis(row, args)
        selected.append(row)
    return selected


def _write_selection_catalog(out_root: Path, catalog_rows: list[dict[str, Any]], args: argparse.Namespace) -> None:
    payload = {
        "schema_name": "P30Step49NSelectionCatalog",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "intro": INTRO,
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49m_summary": _rel(_repo(args.step49m_summary)),
        "freshness_exclusions": {
            "step49j_selection": _rel(_repo(args.step49j_selection)),
            "step49l_selection": _rel(_repo(args.step49l_selection)),
        },
        "selection_contract": {
            "fresh_relative_to_49j_and_49l": True,
            "simulator_v22_unchanged": True,
            "preferred_rows": PREFERRED_ROWS,
            "high_delta_compact_exception_fresh_rows_available": False,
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
    row_prefix = "49n_feedback" if feedback else "49n_execute"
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
            "row_family": "49N_selector_axis_validation",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "fresh_selector_axis_validation",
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
            "expected_axis": str(candidate["expected_axis"]),
            "expected_class": str(candidate["expected_class"]),
            "observed_pre_split_axis": str(candidate["observed_pre_split_axis"]),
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
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49n_v1"
    policy["namespace"] = "p30_selector_axis_validation"
    policy["scope"]["purpose"] = "P30 Step 49N selector-axis validation feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49N selected packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49n_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _execute_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    verdict = (
        "step49n_selected_prepare_hashes_execute_reached_non_promoting"
        if rows and executed_rows == len(rows)
        else "step49n_selected_prepare_hashes_partial_execute_reached_non_promoting"
    )
    return {
        "schema_name": "P30Step49NNoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_no_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "method": {
            "mode": "fresh_selector_axis_validation_no_feedback_execute",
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
    no_feedback_manifest = _load_json(_repo(args.step49n_no_feedback_manifest))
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
        "step49n_split_feedback_couples_into_geometry_non_promoting"
        if feedback_core and delta_rows
        else "step49n_split_feedback_no_detected_geometry_non_promoting"
    )
    return {
        "schema_name": "P30Step49NFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "source_no_feedback_manifest": _rel(_repo(args.step49n_no_feedback_manifest)),
        "method": {
            "mode": "fresh_selector_axis_validation_feedback_execute",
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
    feedback_manifest = out_root / "feedback_execute/p30_step49n_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49n_feedback_execute_summary.json"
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
            "p30_step49n_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49n_resolvable_polarity_probe_summary_v1.json"),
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
            str(polarity_root / "p30_step49n_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49n_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49n_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49n_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49n_component_pair_classifier_summary.json"),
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
                "expected_axis": selected_row["expected_axis"],
                "expected_class": selected_row["expected_class"],
                "observed_pre_split_axis": selected_row["observed_pre_split_axis"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "neck_distance_px": selected_row["neck_metric"].get("neck_distance_px"),
                "neck_lobe_separation_px": selected_row["neck_metric"].get("lobe_separation_px"),
                "low_delta_observed": low_delta,
                "peak_delta_magnitude_max": peak_delta,
                "observed_post_split_class": label,
                "pair_like_observed": _pair_like(label),
                "single_bipolar_observed": label == "resolved_single_bipolar_scar",
                "expectation_met": bool(
                    (selected_row["expected_class"] == "pair_like" and _pair_like(label))
                    or (selected_row["expected_class"] == "single_bipolar_scar" and label == "resolved_single_bipolar_scar")
                ),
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
            "single_bipolar_rows": sum(1 for row in items if bool(row["single_bipolar_observed"])),
            "low_delta_rows": sum(1 for row in items if bool(row["low_delta_observed"])),
            "expectation_met_rows": sum(1 for row in items if bool(row["expectation_met"])),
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
    out["schema_name"] = "P30Step49NSelectorAxisValidationLadderV32"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49n_selector_axis_validation_extension"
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
        "selector_axis_exception_classification",
        "fresh_selector_axis_validation",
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
    feedback_manifest = _load_json(out_root / "feedback_execute/p30_step49n_feedback_execute_manifest.json")
    outcome_rows = _outcome_rows(selected, feedback_manifest, pair_summary, args)
    aggregate = _aggregate_by_role(outcome_rows)
    candidates = [row for row in outcome_rows if row["selection_role"] == "non_resolved_neck_selector_candidate"]
    scar_controls = [row for row in outcome_rows if row["selection_role"] == "resolved_neck_extended_scar_control"]
    premat_controls = [row for row in outcome_rows if row["selection_role"] == "pre_mature_high_mass_neck_distant_control"]
    candidate_pair = sum(1 for row in candidates if row["pair_like_observed"])
    candidate_low = sum(1 for row in candidates if row["low_delta_observed"])
    scar_single = sum(1 for row in scar_controls if row["single_bipolar_observed"])
    premat_single = sum(1 for row in premat_controls if row["single_bipolar_observed"])
    assigned = [
        "step49n_selector_axis_validation",
        "step49n_no_recurrent_polarity_generation_yet",
    ]
    if candidates and candidate_pair == len(candidates):
        assigned.append("step49n_non_resolved_neck_selector_reproduced")
    if scar_controls and scar_single == len(scar_controls):
        assigned.append("step49n_resolved_neck_extended_scar_control_reproduced")
    if premat_controls and premat_single == len(premat_controls):
        assigned.append("step49n_pre_mature_high_mass_control_reproduced")
    if candidates and candidate_pair == len(candidates) and scar_controls and scar_single == len(scar_controls):
        verdict = "step49n_selector_axis_validated_non_promoting"
    elif candidate_pair:
        verdict = "step49n_selector_axis_partial_non_promoting"
    else:
        verdict = "step49n_selector_axis_not_validated_non_promoting"
    interpretation = (
        "49N validates the 49M selector axis with fresh matched CUDA rows. "
        f"Non-resolved-neck selector candidates produced pair-like geometry in {candidate_pair} / {len(candidates)} rows "
        f"and low-delta feedback in {candidate_low} / {len(candidates)} rows. "
        f"Resolved-neck extended-polarity controls produced single-bipolar scars in {scar_single} / {len(scar_controls)} rows. "
        f"Pre-mature high-mass neck-distant controls produced single-bipolar scars in {premat_single} / {len(premat_controls)} rows. "
        "This validates or rejects a selector axis only; it does not test recurrent polarity generation."
    )
    summary = {
        "schema_name": "P30Step49NSelectorAxisValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_selector_axis_validation",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49m_summary": _rel(_repo(args.step49m_summary)),
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "method": {
            "mode": "fresh_cuda_matched_no_feedback_feedback_selector_axis_validation",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "selected_prepare_hash_count": len(selected),
            "matched_no_feedback_feedback_pairs": len(selected),
            "field_downsample": int(args.field_downsample),
            "fresh_relative_to_49j_and_49l": True,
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
            "non_resolved_neck_selector_pair_like_rows": candidate_pair,
            "non_resolved_neck_selector_rows": len(candidates),
            "non_resolved_neck_selector_low_delta_rows": candidate_low,
            "resolved_neck_extended_single_bipolar_rows": scar_single,
            "resolved_neck_extended_rows": len(scar_controls),
            "pre_mature_high_mass_single_bipolar_rows": premat_single,
            "pre_mature_high_mass_rows": len(premat_controls),
            "high_delta_compact_exception_fresh_rows_available": False,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "fresh_cuda_validation_not_final_replication": True,
            "selector_axis_validation_only": True,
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
            "If 49N validates the selector axis, the next rung can test stability across fresh load/seed variants. "
            "If it fails, classify which part broke: low-delta, non-resolved-neck placement, load family, or control specificity."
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
    _write_json(out_root / "p30_step49n_classification_ladder_v32.json", ladder)
    (out_root / f"{args.artifact_stem}_outcome_rows.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in outcome_rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49N - Selector Axis Validation",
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
        "| role | rows | pair-like | single-bipolar | low delta | expectation met | median delta | classes |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for role, item in summary["aggregate_by_role"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['single_bipolar_rows']} | {item['low_delta_rows']} | "
            f"{item['expectation_met_rows']} | {_fmt(item['median_peak_delta'])} | "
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
            "49N validates a selector axis with fresh CUDA rows.",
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
    no_feedback_stem = "p30_step49n_no_feedback_execute"
    feedback_stem = "p30_step49n_feedback_execute"
    no_feedback_manifest_path = no_feedback_root / f"{no_feedback_stem}_manifest.json"
    feedback_manifest_path = feedback_root / f"{feedback_stem}_manifest.json"

    if args.analyze_only:
        selection = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selection["selected"]
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path, args)
        feedback_args = _args_with(args, step49n_no_feedback_manifest=no_feedback_manifest_path)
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
    step49m = _load_json(_repo(args.step49m_summary))
    source_rows = {str(row["row_id"]): row for row in source_manifest.get("runs", [])}
    policies = dict(source_manifest["policies"])
    selected = _select_candidates(source_manifest, args)
    _write_selection_catalog(out_root, selected, args)

    no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
    feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]
    no_feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49NNoFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run fresh selector-axis validation rows without split feedback.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49m_summary": _rel(_repo(args.step49m_summary)),
        "source_step49m_verdict": step49m.get("verdict"),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": policies,
        "claim_boundary": {
            "fresh_selector_axis_validation": True,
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
                "expected_axis": row["expected_axis"],
                "expected_class": row["expected_class"],
                "observed_pre_split_axis": row["observed_pre_split_axis"],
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
        "schema_name": "P30Step49NFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run fresh selector-axis validation rows with existing split feedback enabled.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49m_summary": _rel(_repo(args.step49m_summary)),
        "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": feedback_policies,
        "claim_boundary": {
            "fresh_selector_axis_validation": True,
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
                "expected_axis": row["expected_axis"],
                "expected_class": row["expected_class"],
                "observed_pre_split_axis": row["observed_pre_split_axis"],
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
        step49n_no_feedback_manifest=no_feedback_manifest_path,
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
