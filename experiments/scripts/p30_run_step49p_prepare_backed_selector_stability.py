#!/usr/bin/env python3
"""P30 Step 49P: prepare-backed selector stability validation."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
import shutil
import subprocess
import sys
import time
from pathlib import Path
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


OUT_ROOT = ROOT / "outputs/p30/step49p-prepare-backed-selector-stability-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49p_prepare_backed_selector_stability_summary_v1.json"
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49o-selector-stability-availability-classifier-v1/"
    / "p30_step49o_classification_ladder_v33.json"
)
STEP49O_SUMMARY = (
    ROOT
    / "outputs/p30/step49o-selector-stability-availability-classifier-v1/"
    / "p30_step49o_selector_stability_availability_classifier_summary.json"
)


INTRO = """\
Step 49P is the prepare-backed selector stability validation.

49O says the remaining Step48B pool should not be reused as a clean stability
pool:

  13 / 17 selector rows were adjacent same-source prepare hashes,
  only 4 selector rows were cross-source or non-adjacent,
  fresh resolved-neck scar controls were exhausted.

So 49P does not mine the old pool again. It first creates a fresh Step48B-style
prepare-search panel, then classifies that fresh prepare surface before
execute_split:

  selector candidates:
    mature/external mature + non-resolved-neck pre-split placement

  scar controls:
    resolved neck-proximal extended-polarity placement

  pre-mature controls:
    retained as unresolved/non-selector controls

Only after that observed prepare classification does 49P run matched
no-feedback/feedback execute rows and classify the post-split geometry with the
49B/49C polarity classifiers.

The success condition is stability of the observed selector, not promotion:

  selector candidates remain mostly pair-like and low-delta,
  resolved-neck controls remain scar-like when available,
  pre-mature controls do not become the selector family.

This is still P30 diagnostic work. It does not claim recurrent polarity
generation, identity, abundance, basin objecthood, learning, or collapse.
"""


CLASSES = [
    {
        "class_id": "step49p_prepare_backed_selector_stability_validation",
        "definition": "49P validates selector stability only after generating a fresh prepare-search pool.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_fresh_prepare_search_panel",
        "definition": "The stability panel is selected from a new Step48B-style prepare search rather than the exhausted old pool.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_selector_stability_reproduced",
        "definition": "Fresh mature non-resolved-neck selector candidates mostly reproduce low-delta pair-like post-split geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_resolved_neck_scar_control_reproduced",
        "definition": "Fresh resolved-neck extended-polarity controls reproduce resolved single-bipolar scar geometry.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_scar_control_missing_partial",
        "definition": "Fresh prepare search did not provide enough resolved-neck scar controls, so selector stability is partial.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_premature_controls_remain_non_selector",
        "definition": "Fresh pre-mature controls do not express the pair-like selector family.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
    {
        "class_id": "step49p_no_recurrent_polarity_generation_yet",
        "definition": "49P validates selector stability only and does not test recurrent polarity generation.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49P",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49P prepare-backed selector stability validation.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--step49o-summary", type=Path, default=STEP49O_SUMMARY)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49p_prepare_backed_selector_stability")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--prepare-artifact-stem", default="p30_step49p_prepare_search")
    parser.add_argument("--prepare-search-manifest", type=Path, default=None)
    parser.add_argument("--skip-prepare-search", action="store_true")
    parser.add_argument("--steps", type=int, default=None)
    parser.add_argument("--prepare-steps", type=int, default=None)
    parser.add_argument("--prepare-seeds", nargs="+", type=int, default=[2721, 2722, 2723, 2724])
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=None)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--prepare-field-interval", type=int, default=None)
    parser.add_argument("--prepare-field-downsample", type=int, default=None)
    parser.add_argument(
        "--load-ids",
        nargs="+",
        default=["48B_y3170_northcap40", "48B_y3180_northcap30", "48B_y3180_northcap50"],
    )
    parser.add_argument("--selector-count", type=int, default=6)
    parser.add_argument("--scar-control-count", type=int, default=3)
    parser.add_argument("--premature-control-count", type=int, default=3)
    parser.add_argument("--max-selected-per-source", type=int, default=1)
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
    parser.add_argument("--selector-pass-fraction", type=float, default=0.75)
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


def _finite(value: Any, default: float = 0.0) -> float:
    if value is None:
        return default
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    if not np.isfinite(out):
        return default
    return out


def _ceil_fraction(count: int, fraction: float) -> int:
    if count <= 0:
        return 0
    return int(math.ceil(float(count) * float(fraction)))


def _run_prepare_search(args: argparse.Namespace, out_root: Path) -> Path:
    if args.prepare_search_manifest:
        return _repo(args.prepare_search_manifest)
    prepare_root = out_root / "prepare_search"
    manifest = prepare_root / f"{args.prepare_artifact_stem}_manifest.json"
    if args.skip_prepare_search:
        return manifest
    cmd = [
        str(PYTHON),
        str(ROOT / "experiments/scripts/p30_run_step48b_stable_prepare_search.py"),
        "--out-root",
        str(prepare_root),
        "--artifact-stem",
        str(args.prepare_artifact_stem),
        "--summary-config",
        str(ROOT / "experiments/configs/p30_step49p_prepare_search_summary_v1.json"),
        "--seeds",
        *[str(seed) for seed in args.prepare_seeds],
        "--cuda-devices",
        *[str(device) for device in args.cuda_devices],
        "--max-workers",
        str(int(args.max_workers)),
        "--allow-overwrite",
    ]
    if args.prepare_steps is not None:
        cmd.extend(["--steps", str(int(args.prepare_steps))])
    if args.prepare_field_interval is not None:
        cmd.extend(["--field-interval", str(int(args.prepare_field_interval))])
    if args.prepare_field_downsample is not None:
        cmd.extend(["--field-downsample", str(int(args.prepare_field_downsample))])
    if args.dry_run:
        cmd.append("--dry-run")
    subprocess.run(cmd, cwd=ROOT, text=True, check=True)
    return manifest


def _observed_axis(candidate: dict[str, Any], args: argparse.Namespace) -> str:
    step = int(candidate["prepare_step"])
    neck = candidate.get("neck_metric") or {}
    dist = _finite(neck.get("neck_distance_px"), default=999.0)
    sep = _finite(neck.get("lobe_separation_px"))
    if dist <= float(args.selector_neck_distance_threshold) and sep >= float(args.extended_lobe_separation):
        return "resolved_neck_proximal_extended_polarity_axis"
    if step >= int(args.mature_step_threshold):
        if dist <= float(args.selector_neck_distance_threshold):
            return "mature_compact_or_unresolved_non_resolved_neck_axis"
        return "mature_neck_distant_or_edge_non_resolved_neck_axis"
    if dist <= float(args.selector_neck_distance_threshold):
        return "pre_mature_compact_or_unresolved_control_axis"
    return "pre_mature_neck_distant_control_axis"


def _classify_prepare_candidate(candidate: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    row = dict(candidate)
    axis = _observed_axis(row, args)
    row["observed_pre_split_axis"] = axis
    step = int(row["prepare_step"])
    readable = bool(row.get("pre_field_available"))
    score = _finite(row.get("selector_score"))
    if not readable or score <= 0.0:
        role = "unreadable_or_zero_score_prepare_row"
    elif axis == "resolved_neck_proximal_extended_polarity_axis":
        role = "resolved_neck_scar_control_pool"
    elif step >= int(args.mature_step_threshold):
        role = "non_resolved_neck_selector_pool"
    else:
        role = "pre_mature_unresolved_control_pool"
    row["prepare_pool_role"] = role
    return row


def _source_key(row: dict[str, Any]) -> str:
    return str(row["source_run_row_id"])


def _balanced_pick(
    pool: list[dict[str, Any]],
    *,
    count: int,
    role: str,
    expected_class: str,
    reason: str,
    used_ids: set[str],
    per_source: Counter[str],
    args: argparse.Namespace,
    prefer_high_score: bool = True,
) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    load_counts: Counter[str] = Counter()
    seed_counts: Counter[int] = Counter()
    remaining = [row for row in pool if str(row["candidate_id"]) not in used_ids]
    while len(selected) < int(count):
        eligible = [
            row
            for row in remaining
            if str(row["candidate_id"]) not in used_ids
            and per_source[_source_key(row)] < int(args.max_selected_per_source)
        ]
        if not eligible:
            break

        def sort_key(row: dict[str, Any]) -> tuple[Any, ...]:
            score = _finite(row.get("selector_score"))
            score_key = -score if prefer_high_score else score
            return (
                load_counts[str(row["load_id"])],
                seed_counts[int(row["seed"])],
                score_key,
                str(row["load_id"]),
                int(row["seed"]),
                int(row["prepare_step"]),
            )

        chosen = sorted(eligible, key=sort_key)[0]
        item = dict(chosen)
        item["selection_role"] = role
        item["selection_reason"] = reason
        item["expected_class"] = expected_class
        selected.append(item)
        used_ids.add(str(item["candidate_id"]))
        per_source[_source_key(item)] += 1
        load_counts[str(item["load_id"])] += 1
        seed_counts[int(item["seed"])] += 1
    return selected


def _select_panel(source_manifest: dict[str, Any], args: argparse.Namespace) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    catalog = [_classify_prepare_candidate(row, args) for row in _candidate_catalog(source_manifest, args)]
    selector_pool = [
        row for row in catalog if str(row.get("prepare_pool_role")) == "non_resolved_neck_selector_pool"
    ]
    scar_pool = [
        row for row in catalog if str(row.get("prepare_pool_role")) == "resolved_neck_scar_control_pool"
    ]
    premature_pool = [
        row for row in catalog if str(row.get("prepare_pool_role")) == "pre_mature_unresolved_control_pool"
    ]
    selector_pool = sorted(
        selector_pool,
        key=lambda row: (
            str(row["load_id"]) == "48B_y3180_northcap50",
            -_finite(row.get("selector_score")),
            int(row["prepare_step"]),
        ),
    )
    scar_pool = sorted(scar_pool, key=lambda row: (-_finite(row.get("selector_score")), int(row["prepare_step"])))
    premature_pool = sorted(
        premature_pool,
        key=lambda row: (
            str(row.get("selector_class")) != "selector_weak_or_no_polarity",
            _finite(row.get("selector_score")),
            int(row["prepare_step"]),
        ),
    )
    used_ids: set[str] = set()
    per_source: Counter[str] = Counter()
    selected: list[dict[str, Any]] = []
    selected.extend(
        _balanced_pick(
            selector_pool,
            count=int(args.selector_count),
            role="non_resolved_neck_selector_candidate",
            expected_class="pair_like_low_delta",
            reason="fresh mature/external-mature non-resolved-neck selector candidate",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            scar_pool,
            count=int(args.scar_control_count),
            role="resolved_neck_extended_scar_control",
            expected_class="resolved_single_bipolar_scar",
            reason="fresh resolved neck-proximal extended-polarity scar control",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
        )
    )
    selected.extend(
        _balanced_pick(
            premature_pool,
            count=int(args.premature_control_count),
            role="pre_mature_unresolved_control",
            expected_class="not_pair_like_selector_family",
            reason="fresh pre-mature unresolved/non-selector control",
            used_ids=used_ids,
            per_source=per_source,
            args=args,
            prefer_high_score=False,
        )
    )
    selected = sorted(
        selected,
        key=lambda row: (str(row["selection_role"]), str(row["load_id"]), int(row["seed"]), int(row["prepare_step"])),
    )
    pool_summary = {
        "candidate_count": len(catalog),
        "source_run_count": len({str(row["source_run_row_id"]) for row in catalog}),
        "pool_role_counts": dict(sorted(Counter(str(row["prepare_pool_role"]) for row in catalog).items())),
        "selector_pool_count": len(selector_pool),
        "scar_pool_count": len(scar_pool),
        "premature_pool_count": len(premature_pool),
        "selected_count": len(selected),
        "selected_role_counts": dict(sorted(Counter(str(row["selection_role"]) for row in selected).items())),
        "selected_source_count": len({str(row["source_run_row_id"]) for row in selected}),
        "selected_load_count": len({str(row["load_id"]) for row in selected}),
        "selected_seed_count": len({int(row["seed"]) for row in selected}),
    }
    return selected, {"pool_summary": pool_summary, "catalog": catalog}


def _write_selection_catalog(
    *,
    out_root: Path,
    selected: list[dict[str, Any]],
    prepare_payload: dict[str, Any],
    prepare_manifest_path: Path,
    args: argparse.Namespace,
) -> None:
    payload = {
        "schema_name": "P30Step49PSelectionCatalog",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "intro": INTRO,
        "source_prepare_search_manifest": _rel(prepare_manifest_path),
        "source_step49o_summary": _rel(_repo(args.step49o_summary)),
        "selection_contract": {
            "fresh_prepare_search_required": not bool(args.skip_prepare_search),
            "max_selected_per_source": int(args.max_selected_per_source),
            "selector_count_requested": int(args.selector_count),
            "scar_control_count_requested": int(args.scar_control_count),
            "premature_control_count_requested": int(args.premature_control_count),
            "mature_step_threshold": int(args.mature_step_threshold),
            "selector_neck_distance_threshold": float(args.selector_neck_distance_threshold),
            "extended_lobe_separation": float(args.extended_lobe_separation),
        },
        "prepare_pool_summary": prepare_payload["pool_summary"],
        "selected_count": len(selected),
        "selected": selected,
    }
    _write_json(out_root / f"{args.artifact_stem}_selection_catalog.json", payload)
    (out_root / f"{args.artifact_stem}_selection_catalog.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in selected) + "\n",
        encoding="utf-8",
    )


def _row_from_candidate(candidate: dict[str, Any], source_rows: dict[str, dict[str, Any]], *, feedback: bool) -> dict[str, Any]:
    source = dict(source_rows[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _load_id_tag(str(candidate["load_id"]))
    row_prefix = "49p_feedback" if feedback else "49p_execute"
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
            "row_family": "49P_prepare_backed_selector_stability",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "fresh_prepare_search_selector_stability",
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
            "expected_class": str(candidate["expected_class"]),
            "observed_pre_split_axis": str(candidate["observed_pre_split_axis"]),
            "prepare_pool_role": str(candidate["prepare_pool_role"]),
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
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49p_v1"
    policy["namespace"] = "p30_prepare_backed_selector_stability"
    policy["scope"]["purpose"] = "P30 Step 49P prepare-backed selector-stability feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49P selected packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49p_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _execute_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    verdict = (
        "step49p_selected_prepare_hashes_execute_reached_non_promoting"
        if rows and executed_rows == len(rows)
        else "step49p_selected_prepare_hashes_partial_execute_reached_non_promoting"
    )
    return {
        "schema_name": "P30Step49PNoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_no_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "method": {
            "mode": "prepare_backed_selector_stability_no_feedback_execute",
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
    no_feedback_manifest = _load_json(_repo(args.step49p_no_feedback_manifest))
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
        "step49p_split_feedback_couples_into_geometry_non_promoting"
        if feedback_core and delta_rows
        else "step49p_split_feedback_no_detected_geometry_non_promoting"
    )
    return {
        "schema_name": "P30Step49PFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "source_no_feedback_manifest": _rel(_repo(args.step49p_no_feedback_manifest)),
        "method": {
            "mode": "prepare_backed_selector_stability_feedback_execute",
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
    feedback_manifest = out_root / "feedback_execute/p30_step49p_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49p_feedback_execute_summary.json"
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
            "p30_step49p_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49p_resolvable_polarity_probe_summary_v1.json"),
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
            str(polarity_root / "p30_step49p_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49p_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49p_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49p_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49p_component_pair_classifier_summary.json"),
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
        pair_like = _pair_like(label)
        single_bipolar = label == "resolved_single_bipolar_scar"
        role = str(selected_row["selection_role"])
        if role == "non_resolved_neck_selector_candidate":
            expectation_met = bool(pair_like and low_delta)
        elif role == "resolved_neck_extended_scar_control":
            expectation_met = bool(single_bipolar)
        else:
            expectation_met = bool(not pair_like)
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step": int(selected_row["prepare_step"]),
                "selection_role": role,
                "selection_reason": selected_row["selection_reason"],
                "expected_class": selected_row["expected_class"],
                "observed_pre_split_axis": selected_row["observed_pre_split_axis"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "neck_distance_px": selected_row["neck_metric"].get("neck_distance_px"),
                "neck_lobe_separation_px": selected_row["neck_metric"].get("lobe_separation_px"),
                "low_delta_observed": low_delta,
                "peak_delta_magnitude_max": peak_delta,
                "observed_post_split_class": label,
                "pair_like_observed": pair_like,
                "single_bipolar_observed": single_bipolar,
                "expectation_met": expectation_met,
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
            "median_peak_delta": float(np.median([_safe(row["peak_delta_magnitude_max"]) for row in items]))
            if items
            else 0.0,
            "median_prepare_step": float(np.median([int(row["prepare_step"]) for row in items])) if items else 0.0,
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
    out["schema_name"] = "P30Step49PPrepareBackedSelectorStabilityLadderV34"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49p_prepare_backed_selector_stability_extension"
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
        "selector_stability_availability",
        "prepare_backed_selector_stability_validation",
        "recurrent_polarity_generating_regime",
    ]
    out["classes"] = classes
    return out


def _no_panel_summary(
    *,
    out_root: Path,
    prepare_manifest_path: Path,
    prepare_payload: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[dict[str, Any], dict[str, Any]]:
    verdict = "step49p_prepare_search_did_not_yield_selector_panel_non_promoting"
    interpretation = (
        "49P ran or inspected the fresh prepare search, but the observed prepare surface did not yield "
        "a selectable mature non-resolved-neck selector panel. No execute_split stability rows were dispatched."
    )
    summary = {
        "schema_name": "P30Step49PPrepareBackedSelectorStabilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_prepare_classification_no_execute_panel",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49o_summary": _rel(_repo(args.step49o_summary)),
        "source_prepare_search_manifest": _rel(prepare_manifest_path),
        "method": {
            "mode": "fresh_prepare_search_classification_only",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "matched_no_feedback_feedback_pairs": 0,
        },
        "assigned_classes": [
            "step49p_prepare_backed_selector_stability_validation",
            "step49p_fresh_prepare_search_panel",
            "step49p_no_recurrent_polarity_generation_yet",
        ],
        "prepare_pool_summary": prepare_payload["pool_summary"],
        "classification": {
            "result_interpretation": interpretation,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "prepare_classification_only": True,
            "simulator_v22_unchanged": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
        "next_recommended_step": "Classify why the fresh prepare search lost selector availability before another execute run.",
    }
    return summary, _build_ladder(args)


def _final_summary(
    *,
    out_root: Path,
    selected: list[dict[str, Any]],
    prepare_payload: dict[str, Any],
    prepare_manifest_path: Path,
    execute_summary: dict[str, Any],
    feedback_summary: dict[str, Any],
    polarity_summary: dict[str, Any],
    pair_summary: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    feedback_manifest = _load_json(out_root / "feedback_execute/p30_step49p_feedback_execute_manifest.json")
    outcome_rows = _outcome_rows(selected, feedback_manifest, pair_summary, args)
    aggregate = _aggregate_by_role(outcome_rows)
    selectors = [row for row in outcome_rows if row["selection_role"] == "non_resolved_neck_selector_candidate"]
    scar_controls = [row for row in outcome_rows if row["selection_role"] == "resolved_neck_extended_scar_control"]
    premature_controls = [row for row in outcome_rows if row["selection_role"] == "pre_mature_unresolved_control"]
    selector_pair = sum(1 for row in selectors if row["pair_like_observed"])
    selector_low = sum(1 for row in selectors if row["low_delta_observed"])
    selector_both = sum(1 for row in selectors if row["pair_like_observed"] and row["low_delta_observed"])
    scar_single = sum(1 for row in scar_controls if row["single_bipolar_observed"])
    premature_pair = sum(1 for row in premature_controls if row["pair_like_observed"])
    selector_required = _ceil_fraction(len(selectors), float(args.selector_pass_fraction))
    selector_stable = bool(selectors and selector_pair >= selector_required and selector_low >= selector_required)
    scar_specific = bool(scar_controls and scar_single == len(scar_controls))
    premature_specific = bool(not premature_controls or premature_pair == 0)
    assigned = [
        "step49p_prepare_backed_selector_stability_validation",
        "step49p_fresh_prepare_search_panel",
        "step49p_no_recurrent_polarity_generation_yet",
    ]
    if selector_stable:
        assigned.append("step49p_selector_stability_reproduced")
    if scar_specific:
        assigned.append("step49p_resolved_neck_scar_control_reproduced")
    elif not scar_controls:
        assigned.append("step49p_scar_control_missing_partial")
    if premature_specific:
        assigned.append("step49p_premature_controls_remain_non_selector")
    if selector_stable and scar_specific and premature_specific:
        verdict = "step49p_prepare_backed_selector_stability_validated_non_promoting"
    elif selector_stable and not scar_controls:
        verdict = "step49p_selector_stability_partial_scar_controls_missing_non_promoting"
    elif selector_stable:
        verdict = "step49p_selector_stability_partial_control_specificity_non_promoting"
    elif selector_pair:
        verdict = "step49p_selector_stability_partial_non_promoting"
    else:
        verdict = "step49p_selector_stability_not_reproduced_non_promoting"
    interpretation = (
        "49P generated a fresh prepare-search panel before execute_split. "
        f"Selector candidates produced pair-like geometry in {selector_pair} / {len(selectors)} rows, "
        f"low-delta feedback in {selector_low} / {len(selectors)} rows, and both in {selector_both} / {len(selectors)} rows. "
        f"Resolved-neck scar controls produced single-bipolar scars in {scar_single} / {len(scar_controls)} rows. "
        f"Pre-mature controls produced pair-like geometry in {premature_pair} / {len(premature_controls)} rows. "
        "This validates or rejects selector stability only; it does not test recurrent polarity generation."
    )
    summary = {
        "schema_name": "P30Step49PPrepareBackedSelectorStabilitySummary",
        "schema_version": "1.0.0",
        "date": "2026-05-26",
        "status": "completed_cuda_prepare_backed_selector_stability_validation",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49o_summary": _rel(_repo(args.step49o_summary)),
        "source_prepare_search_manifest": _rel(prepare_manifest_path),
        "method": {
            "mode": "fresh_prepare_search_then_matched_no_feedback_feedback_stability_validation",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "fresh_prepare_search": not bool(args.skip_prepare_search),
            "prepare_seeds": [int(seed) for seed in args.prepare_seeds],
            "selected_prepare_hash_count": len(selected),
            "matched_no_feedback_feedback_pairs": len(selected),
            "field_downsample": int(args.field_downsample),
            "selector_pass_fraction": float(args.selector_pass_fraction),
            "selector_required_rows": selector_required,
        },
        "assigned_classes": assigned,
        "prepare_pool_summary": prepare_payload["pool_summary"],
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
            "selector_pair_like_rows": selector_pair,
            "selector_low_delta_rows": selector_low,
            "selector_pair_like_low_delta_rows": selector_both,
            "selector_rows": len(selectors),
            "selector_required_rows": selector_required,
            "selector_stability_observed": selector_stable,
            "resolved_neck_scar_single_bipolar_rows": scar_single,
            "resolved_neck_scar_rows": len(scar_controls),
            "resolved_neck_scar_specificity_observed": scar_specific,
            "premature_pair_like_rows": premature_pair,
            "premature_control_rows": len(premature_controls),
            "premature_controls_remain_non_selector": premature_specific,
            "result_interpretation": interpretation,
            "recurrent_polarity_generation_observed": False,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "fresh_cuda_stability_validation_not_final_replication": True,
            "selector_stability_validation_only": True,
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
            "If 49P validates selector stability, the next step should ask whether pair-like geometry can be composed "
            "into a stronger transform ladder. If 49P fails or is partial, classify which axis broke: prepare availability, "
            "low-delta coupling, scar-control specificity, or pre-mature leakage."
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
    _write_json(out_root / "p30_step49p_classification_ladder_v34.json", ladder)
    if outcome_rows:
        (out_root / f"{args.artifact_stem}_outcome_rows.jsonl").write_text(
            "\n".join(json.dumps(row, sort_keys=True) for row in outcome_rows) + "\n",
            encoding="utf-8",
        )
    lines = [
        "# P30 Step 49P - Prepare-Backed Selector Stability Validation",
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
        "## Prepare Pool",
        "",
        "```json",
        json.dumps(summary.get("prepare_pool_summary") or {}, indent=2, sort_keys=True),
        "```",
    ]
    if "aggregate_by_role" in summary:
        lines.extend(
            [
                "",
                "## Role Aggregate",
                "",
                "| role | rows | pair-like | single-bipolar | low delta | expectation met | median delta | classes |",
                "|---|---:|---:|---:|---:|---:|---:|---|",
            ]
        )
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
            "49P validates selector stability from a fresh prepare-search panel.",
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
    no_feedback_stem = "p30_step49p_no_feedback_execute"
    feedback_stem = "p30_step49p_feedback_execute"
    no_feedback_manifest_path = no_feedback_root / f"{no_feedback_stem}_manifest.json"
    feedback_manifest_path = feedback_root / f"{feedback_stem}_manifest.json"

    if args.analyze_only:
        selection = _load_json(out_root / f"{args.artifact_stem}_selection_catalog.json")
        selected = selection["selected"]
        prepare_payload = {"pool_summary": selection["prepare_pool_summary"]}
        prepare_manifest_path = _repo(selection["source_prepare_search_manifest"])
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path, args)
        feedback_args = _args_with(args, step49p_no_feedback_manifest=no_feedback_manifest_path)
        feedback_summary = _feedback_summary(_load_json(feedback_manifest_path), feedback_manifest_path, feedback_args)
        _write_execute_summary(no_feedback_root, execute_summary, no_feedback_stem)
        _write_feedback_summary(feedback_root, feedback_summary, feedback_stem)
        polarity_summary, pair_summary = _run_classifiers(out_root, args)
        final_summary, outcome_rows, ladder = _final_summary(
            out_root=out_root,
            selected=selected,
            prepare_payload=prepare_payload,
            prepare_manifest_path=prepare_manifest_path,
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

    prepare_manifest_path = _run_prepare_search(args, out_root)
    source_manifest = _load_json(prepare_manifest_path)
    selected, prepare_payload = _select_panel(source_manifest, args)
    _write_selection_catalog(
        out_root=out_root,
        selected=selected,
        prepare_payload=prepare_payload,
        prepare_manifest_path=prepare_manifest_path,
        args=args,
    )
    if not any(row["selection_role"] == "non_resolved_neck_selector_candidate" for row in selected):
        summary, ladder = _no_panel_summary(
            out_root=out_root,
            prepare_manifest_path=prepare_manifest_path,
            prepare_payload=prepare_payload,
            args=args,
        )
        _write_final_outputs(summary, [], ladder, args)
        return 0
    if args.dry_run:
        return 0

    contract = _load_json(_repo(args.contract))
    plan = _load_json(_repo(args.plan))
    step49o = _load_json(_repo(args.step49o_summary))
    source_rows = {str(row["row_id"]): row for row in source_manifest.get("runs", [])}
    policies = dict(source_manifest["policies"])
    no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
    feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]

    no_feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49PNoFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run prepare-backed selector-stability rows without split feedback.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_prepare_search_manifest": _rel(prepare_manifest_path),
        "source_step49o_summary": _rel(_repo(args.step49o_summary)),
        "source_step49o_verdict": step49o.get("verdict"),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": policies,
        "claim_boundary": {
            "prepare_backed_selector_stability_validation": True,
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
    no_feedback_manifest["phase_status"] = "runs_complete"
    no_feedback_manifest["wall_seconds"] = round(time.time() - start, 3)
    _write_json(no_feedback_manifest_path, no_feedback_manifest)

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
        "schema_name": "P30Step49PFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run prepare-backed selector-stability rows with existing split feedback enabled.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_prepare_search_manifest": _rel(prepare_manifest_path),
        "source_step49o_summary": _rel(_repo(args.step49o_summary)),
        "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
        "selection_catalog": _rel(out_root / f"{args.artifact_stem}_selection_catalog.json"),
        "policies": feedback_policies,
        "claim_boundary": {
            "prepare_backed_selector_stability_validation": True,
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
        step49p_no_feedback_manifest=no_feedback_manifest_path,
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
        prepare_payload=prepare_payload,
        prepare_manifest_path=prepare_manifest_path,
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
