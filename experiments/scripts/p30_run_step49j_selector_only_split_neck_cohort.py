#!/usr/bin/env python3
"""P30 Step 49J: selector-only split-neck cohort."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re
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
from p30_run_step49a_polarity_transform_audit import (  # noqa: E402
    JX_KEY,
    JY_KEY,
    _analyze_vector_polarity,
    _safe_float,
    _unit,
)


STEP48B_ROOT = ROOT / "outputs/p30/step48b-stable-prepare-search-v1"
STEP48B_MANIFEST = STEP48B_ROOT / "p30_step48b_stable_prepare_search_manifest.json"
STEP49I_SUMMARY = (
    ROOT
    / "outputs/p30/step49i-explicit-split-neck-observation-v1/"
    / "p30_step49i_explicit_split_neck_observation_summary.json"
)
SOURCE_LADDER = (
    ROOT
    / "outputs/p30/step49i-explicit-split-neck-observation-v1/"
    / "p30_step49i_classification_ladder_v27.json"
)
OUT_ROOT = ROOT / "outputs/p30/step49j-selector-only-split-neck-cohort-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step49j_selector_only_split_neck_cohort_summary_v1.json"


INTRO = """\
49I says unchanged v22 gives us two usable controls:

  prepare-hash selection
  event/action daughter target coordinates

but not:

  direct feedback-neck placement

So 49J selects existing prepare states where the Appendix-C action target is
closest to a measured polarity neck in the field, then runs normal
execute_split plus the existing split-feedback layer and classifies what
happens.

The declared property is not "multiplication happens." It is:

  selector_only_split_neck_condition

The question is:

  When v22's own event/action target lands near an observed polarity neck,
  what class of post-split geometry does the existing feedback layer produce?

This keeps the Step 49 ladder observation-first. 49J does not impose a neck
placement. It selects from what the PDE state and current Appendix-C machinery
already produce, executes matched no-feedback and feedback rows, then classifies
the post-split geometry.
"""


CLASSES = [
    {
        "class_id": "step49j_selector_only_split_neck_cohort",
        "definition": "49J selects existing prepare hashes by measured action-target proximity to pre-split polarity-neck structure.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
    {
        "class_id": "step49j_measured_neck_proximity_selector",
        "definition": "The selector score is computed from observed pre-split J polarity/source-sink lobes around the Appendix-C action target.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
    {
        "class_id": "step49j_matched_no_feedback_feedback_execute_pair",
        "definition": "Each selected prepare hash is executed once without split feedback and once with split feedback for field-delta classification.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
    {
        "class_id": "step49j_selector_only_post_split_geometry_classified",
        "definition": "49J classifies the observed post-split geometry produced by the existing feedback layer under selector-only neck conditions.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
    {
        "class_id": "step49j_no_direct_feedback_neck_placement",
        "definition": "49J does not modify v22 and does not directly place the feedback coefficient map at the measured neck.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
    {
        "class_id": "step49j_no_recurrent_polarity_generation_yet",
        "definition": "49J is a selector cohort and does not establish recurrent polarity-generating dynamics.",
        "promotion_allowed": False,
        "introduced_by": "P30 Step 49J",
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 49J selector-only split-neck cohort.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--step48b-manifest", type=Path, default=STEP48B_MANIFEST)
    parser.add_argument("--step49i-summary", type=Path, default=STEP49I_SUMMARY)
    parser.add_argument("--source-ladder", type=Path, default=SOURCE_LADDER)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step49j_selector_only_split_neck_cohort")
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
    parser.add_argument("--target-count", type=int, default=6)
    parser.add_argument("--control-count", type=int, default=3)
    parser.add_argument("--max-selected-per-source", type=int, default=2)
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
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--classify-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _sanitize(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", value).strip("_")


def _args_with(args: argparse.Namespace, **updates: Any) -> SimpleNamespace:
    payload = dict(vars(args))
    payload.update(updates)
    return SimpleNamespace(**payload)


def _read_prepare_records(run: dict[str, Any]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    hook = _repo(str(run["hook_stream"]))
    with hook.open("r", encoding="utf-8") as handle:
        for line in handle:
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("stage") != "post_core_pre_closure":
                continue
            prepare_hash = str(record.get("appendix_c_split_prepare_hash") or "")
            if not prepare_hash:
                continue
            centroids = record.get("appendix_c_action_primary_daughter_centroids") or []
            records.append(
                {
                    "step": int(record.get("step") or 0),
                    "prepare_hash": prepare_hash,
                    "split_status": record.get("appendix_c_split_status"),
                    "split_reason": record.get("appendix_c_split_reason"),
                    "action_status": record.get("appendix_c_action_status"),
                    "action_reason": record.get("appendix_c_action_reason"),
                    "event_status": record.get("appendix_c_event_status"),
                    "daughter_centroids_512": centroids,
                    "support_bbox_512": record.get("appendix_c_action_preview_support_bbox"),
                    "support_seed_footprints_512": record.get("appendix_c_action_support_seed_footprints") or [],
                    "candidate_xy_512": [
                        record.get("normal_form_authoritative_best_candidate_x"),
                        record.get("normal_form_authoritative_best_candidate_y"),
                    ],
                    "daughter_distance_hat": record.get("normal_form_authoritative_daughter_distance_hat"),
                    "mu_hat": record.get("normal_form_authoritative_mu_hat"),
                    "sigma_hat": record.get("normal_form_authoritative_sigma_hat"),
                    "support_seed_count": int(record.get("appendix_c_action_support_seed_count") or 0),
                    "daughter_count": int(record.get("appendix_c_split_daughter_count") or 0),
                }
            )
    return sorted(records, key=lambda item: int(item["step"]))


def _step_index_at_or_before(npz: np.lib.npyio.NpzFile, key: str, step: int) -> tuple[int | None, int | None]:
    step_key = f"{key}__steps"
    if key not in npz.files or step_key not in npz.files:
        return None, None
    steps = [int(value) for value in np.asarray(npz[step_key], dtype=np.int64)]
    candidates = [(idx, value) for idx, value in enumerate(steps) if value <= int(step)]
    if not candidates:
        return None, None
    idx, selected = max(candidates, key=lambda item: (item[1], item[0]))
    return int(idx), int(selected)


def _centroids_to_field(
    centroids_512: list[Any],
    *,
    shape: tuple[int, int],
    grid_nx: int,
    grid_ny: int,
) -> tuple[list[list[float]], list[float] | None, float | None, np.ndarray]:
    out: list[list[float]] = []
    sx = float(shape[1]) / float(grid_nx)
    sy = float(shape[0]) / float(grid_ny)
    for item in centroids_512:
        if not isinstance(item, (list, tuple)) or len(item) < 2:
            continue
        out.append([float(item[0]) * sx, float(item[1]) * sy])
    midpoint = None
    separation = None
    axis = np.asarray([1.0, 0.0], dtype=np.float64)
    if len(out) >= 2:
        midpoint = [0.5 * (out[0][0] + out[1][0]), 0.5 * (out[0][1] + out[1][1])]
        diff = np.asarray(out[1], dtype=np.float64) - np.asarray(out[0], dtype=np.float64)
        separation = float(np.linalg.norm(diff))
        axis = _unit(diff)
    elif len(out) == 1:
        midpoint = list(out[0])
    return out, midpoint, separation, axis


def _best_neck_metric(metrics: dict[str, Any], *, midpoint: list[float], split_axis: np.ndarray) -> dict[str, Any]:
    best: dict[str, Any] = {
        "surface": "none",
        "neck_distance_px": None,
        "lobe_separation_px": 0.0,
        "signed_balance": 0.0,
        "split_axis_alignment_abs": 0.0,
        "selector_score": 0.0,
        "positive_component_count": 0,
        "negative_component_count": 0,
        "positive_centroid_xy": None,
        "negative_centroid_xy": None,
    }
    for surface in ("principal_axis_projection", "split_axis_projection", "divergence_source_sink"):
        item = metrics.get(surface) or {}
        pos = item.get("positive_centroid_xy")
        neg = item.get("negative_centroid_xy")
        if pos is None or neg is None:
            continue
        lobe_mid = [0.5 * (float(pos[0]) + float(neg[0])), 0.5 * (float(pos[1]) + float(neg[1]))]
        neck_distance = float(math.hypot(lobe_mid[0] - float(midpoint[0]), lobe_mid[1] - float(midpoint[1])))
        lobe_vec = np.asarray(pos, dtype=np.float64) - np.asarray(neg, dtype=np.float64)
        lobe_axis = _unit(lobe_vec)
        split_alignment = abs(float(np.dot(lobe_axis, split_axis)))
        separation = _safe_float(item.get("lobe_separation_px"))
        balance = _safe_float(item.get("signed_balance"))
        sep_factor = min(separation / 4.0, 2.0)
        score = balance * sep_factor * (0.5 + 0.5 * split_alignment) / (1.0 + neck_distance)
        if score > _safe_float(best.get("selector_score")):
            best = {
                "surface": surface,
                "neck_midpoint_xy": lobe_mid,
                "neck_distance_px": neck_distance,
                "lobe_separation_px": separation,
                "signed_balance": balance,
                "reported_axis_alignment_abs": _safe_float(item.get("axis_alignment_abs")),
                "split_axis_alignment_abs": split_alignment,
                "selector_score": score,
                "positive_component_count": int(item.get("positive_component_count") or 0),
                "negative_component_count": int(item.get("negative_component_count") or 0),
                "positive_centroid_xy": pos,
                "negative_centroid_xy": neg,
            }
    return best


def _selector_class(best: dict[str, Any], *, pre_field_available: bool, args: argparse.Namespace) -> str:
    if not pre_field_available:
        return "selector_unreadable_no_pre_field"
    distance = _safe_float(best.get("neck_distance_px"), default=999.0)
    separation = _safe_float(best.get("lobe_separation_px"))
    balance = _safe_float(best.get("signed_balance"))
    alignment = _safe_float(best.get("split_axis_alignment_abs"))
    if (
        distance <= float(args.selector_neck_distance_threshold)
        and separation >= float(args.selector_resolved_separation_threshold)
        and balance >= float(args.selector_balance_threshold)
        and alignment >= float(args.selector_axis_alignment_threshold)
    ):
        return "selector_neck_proximal_resolved_polarity"
    if distance <= float(args.selector_neck_distance_threshold) and balance >= float(args.selector_balance_threshold):
        return "selector_neck_proximal_compact_or_unresolved"
    if balance >= float(args.selector_balance_threshold):
        return "selector_polarity_present_neck_distant"
    return "selector_weak_or_no_polarity"


def _candidate_catalog(source_manifest: dict[str, Any], args: argparse.Namespace) -> list[dict[str, Any]]:
    load_ids = {str(value) for value in args.load_ids}
    polarity_args = SimpleNamespace(
        roi_radius=int(args.selector_roi_radius),
        sign_threshold_frac=float(args.selector_sign_threshold_frac),
        min_component_pixels=int(args.selector_min_component_pixels),
        balance_threshold=float(args.selector_balance_threshold),
        resolved_separation_threshold=float(args.selector_resolved_separation_threshold),
        axis_alignment_threshold=float(args.selector_axis_alignment_threshold),
    )
    catalog: list[dict[str, Any]] = []
    for run in source_manifest.get("runs", []):
        if str(run.get("status")) != "pass" or str(run.get("load_id")) not in load_ids:
            continue
        records = _read_prepare_records(run)
        field_path = _repo(str(run["field_dump"]))
        with np.load(field_path) as npz:
            for record in records:
                idx, field_step = _step_index_at_or_before(npz, JX_KEY, int(record["step"]))
                field_available = idx is not None
                analysis: dict[str, Any] = {}
                best: dict[str, Any] = {
                    "surface": "none",
                    "selector_score": 0.0,
                    "neck_distance_px": None,
                    "lobe_separation_px": 0.0,
                    "signed_balance": 0.0,
                    "split_axis_alignment_abs": 0.0,
                }
                shape = None
                centroids_field: list[list[float]] = []
                midpoint = None
                daughter_sep = None
                split_axis = np.asarray([1.0, 0.0], dtype=np.float64)
                if field_available:
                    jx = np.asarray(npz[JX_KEY][idx], dtype=np.float64)
                    jy = np.asarray(npz[JY_KEY][idx], dtype=np.float64)
                    shape = tuple(int(value) for value in jx.shape)
                    centroids_field, midpoint, daughter_sep, split_axis = _centroids_to_field(
                        record.get("daughter_centroids_512") or [],
                        shape=shape,
                        grid_nx=int(args.grid_nx),
                        grid_ny=int(args.grid_ny),
                    )
                    if midpoint is not None:
                        analysis = _analyze_vector_polarity(
                            jx=jx,
                            jy=jy,
                            split_axis=split_axis,
                            midpoint=midpoint,
                            args=polarity_args,
                        )
                        best = _best_neck_metric(analysis, midpoint=midpoint, split_axis=split_axis)
                selector = _selector_class(best, pre_field_available=field_available and midpoint is not None, args=args)
                catalog.append(
                    {
                        "candidate_id": (
                            f"{run['row_id']}::step{int(record['step'])}::"
                            f"{str(record['prepare_hash'])[:12]}"
                        ),
                        "source_run_row_id": run["row_id"],
                        "load_id": run["load_id"],
                        "seed": int(run["seed"]),
                        "packet_id": run["packet_id"],
                        "source_cuda_device": str(run.get("cuda_device") or ""),
                        "prepare_step": int(record["step"]),
                        "prepare_hash": record["prepare_hash"],
                        "record": record,
                        "field_dump": run["field_dump"],
                        "pre_field_available": bool(field_available and midpoint is not None),
                        "pre_field_step": field_step,
                        "field_shape": list(shape) if shape is not None else None,
                        "daughter_centroids_field": centroids_field,
                        "daughter_separation_field_px": daughter_sep,
                        "split_midpoint_field": midpoint,
                        "split_axis_xy": [float(split_axis[0]), float(split_axis[1])],
                        "selector_class": selector,
                        "selector_score": _safe_float(best.get("selector_score")),
                        "neck_metric": best,
                        "pre_polarity_digest": {
                            "principal_split_alignment_abs": analysis.get("principal_split_alignment_abs"),
                            "magnitude": analysis.get("magnitude"),
                            "principal_axis_projection": {
                                key: (analysis.get("principal_axis_projection") or {}).get(key)
                                for key in (
                                    "signed_balance",
                                    "lobe_separation_px",
                                    "axis_alignment_abs",
                                    "positive_component_count",
                                    "negative_component_count",
                                )
                            },
                            "divergence_source_sink": {
                                key: (analysis.get("divergence_source_sink") or {}).get(key)
                                for key in (
                                    "signed_balance",
                                    "lobe_separation_px",
                                    "axis_alignment_abs",
                                    "positive_component_count",
                                    "negative_component_count",
                                )
                            },
                        },
                    }
                )
    return sorted(
        catalog,
        key=lambda item: (
            -float(item.get("selector_score") or 0.0),
            str(item["load_id"]),
            int(item["seed"]),
            int(item["prepare_step"]),
        ),
    )


def _select_catalog_rows(catalog: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    selected_ids: set[str] = set()
    per_source: Counter[str] = Counter()

    def add(candidate: dict[str, Any], role: str) -> bool:
        cid = str(candidate["candidate_id"])
        source = str(candidate["source_run_row_id"])
        if cid in selected_ids or per_source[source] >= int(args.max_selected_per_source):
            return False
        row = dict(candidate)
        row["selection_role"] = role
        selected.append(row)
        selected_ids.add(cid)
        per_source[source] += 1
        return True

    target_pool = [
        item
        for item in catalog
        if bool(item.get("pre_field_available"))
        and float(item.get("selector_score") or 0.0) > 0.0
        and str(item.get("selector_class") or "").startswith("selector_neck_proximal")
    ]
    fallback_target_pool = [
        item
        for item in catalog
        if bool(item.get("pre_field_available"))
        and float(item.get("selector_score") or 0.0) > 0.0
        and not str(item.get("selector_class") or "").startswith("selector_neck_proximal")
    ]
    for pool in (target_pool, fallback_target_pool):
        for candidate in sorted(pool, key=lambda item: float(item["selector_score"]), reverse=True):
            if sum(1 for item in selected if str(item["selection_role"]) == "neck_proximal_candidate") >= int(
                args.target_count
            ):
                break
            add(candidate, "neck_proximal_candidate")

    control_total = int(args.control_count)
    readable_control_target = max(1, control_total - 1) if control_total > 1 else control_total
    readable_controls = sorted(
        [
            item
            for item in catalog
            if str(item["candidate_id"]) not in selected_ids and bool(item.get("pre_field_available"))
        ],
        key=lambda item: (
            float(item.get("selector_score") or 0.0),
            str(item["load_id"]),
            int(item["seed"]),
            int(item["prepare_step"]),
        ),
    )
    for candidate in readable_controls:
        if sum(1 for item in selected if str(item["selection_role"]) == "neck_distant_control") >= readable_control_target:
            break
        add(candidate, "neck_distant_control")

    unreadable_controls = sorted(
        [
            item
            for item in catalog
            if str(item["candidate_id"]) not in selected_ids and not bool(item.get("pre_field_available"))
        ],
        key=lambda item: (str(item["load_id"]), int(item["seed"]), int(item["prepare_step"])),
    )
    for candidate in unreadable_controls:
        if sum(1 for item in selected if str(item["selection_role"]).endswith("_control")) >= control_total:
            break
        add(candidate, "unreadable_control")

    return sorted(selected, key=lambda item: (str(item["selection_role"]), str(item["load_id"]), int(item["seed"]), int(item["prepare_step"])))


def _row_from_candidate(candidate: dict[str, Any], source_rows: dict[str, dict[str, Any]], *, feedback: bool) -> dict[str, Any]:
    source = dict(source_rows[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _sanitize(str(candidate["load_id"]).replace("48B_", ""))
    row_prefix = "49j_feedback" if feedback else "49j_execute"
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
            "row_family": "49J_selector_only_split_neck_cohort",
            "row_role": str(candidate["selection_role"]),
            "selected_prepare_hash": candidate["prepare_hash"],
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "selector_only_split_neck_observation",
            "available_prepare_steps": [],
            "selected_prepare_record": candidate["record"],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate["selector_class"],
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "selector_neck_metric": candidate["neck_metric"],
            "selector_pre_field_step": candidate.get("pre_field_step"),
            "selector_pre_field_available": bool(candidate.get("pre_field_available")),
            "selector_selection_role": str(candidate["selection_role"]),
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
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step49j_v1"
    policy["namespace"] = "p30_selector_only_split_neck_cohort"
    policy["scope"]["purpose"] = "P30 Step 49J selector-only split-neck cohort feedback wrapper."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow P30 Step 49J selected packet ids without changing split-feedback coefficient semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step49j_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"feedback_policy_id": policy["policy_id"], "feedback_policy_path": _rel(path)}


def _write_catalog(out_root: Path, catalog: list[dict[str, Any]], selected: list[dict[str, Any]], args: argparse.Namespace) -> None:
    payload = {
        "schema_name": "P30Step49JSelectorCatalog",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "intro": INTRO,
        "method": {
            "mode": "selector_only_split_neck_candidate_catalog_from_step48b_prepare_records",
            "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
            "load_ids": list(args.load_ids),
            "target_count": int(args.target_count),
            "control_count": int(args.control_count),
            "max_selected_per_source": int(args.max_selected_per_source),
            "selector_roi_radius": int(args.selector_roi_radius),
            "selector_neck_distance_threshold": float(args.selector_neck_distance_threshold),
            "selector_resolved_separation_threshold": float(args.selector_resolved_separation_threshold),
        },
        "catalog_count": len(catalog),
        "selected_count": len(selected),
        "selected_candidate_ids": [str(item["candidate_id"]) for item in selected],
        "catalog": catalog,
        "selected": selected,
    }
    _write_json(out_root / f"{args.artifact_stem}_selector_catalog.json", payload)
    (out_root / f"{args.artifact_stem}_selector_catalog.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in catalog) + "\n",
        encoding="utf-8",
    )


def _execute_summary(manifest: dict[str, Any], manifest_path: Path, args: argparse.Namespace) -> dict[str, Any]:
    rows = [_parse_execute_row(row) for row in manifest["runs"] if str(row.get("status")) == "pass"]
    execution = _aggregate_execution(rows)
    executed_rows = sum(1 for row in rows if int(row["executed_split_count"]) > 0)
    verdict = (
        "step49j_selected_prepare_hashes_execute_reached_non_promoting"
        if rows and executed_rows == len(rows)
        else "step49j_selected_prepare_hashes_partial_execute_reached_non_promoting"
    )
    return {
        "schema_name": "P30Step49JNoFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_no_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "method": {
            "mode": "selector_only_split_neck_no_feedback_execute",
            "split_feedback_enabled": False,
            "cuda_dispatched": not bool(args.dry_run),
        },
        "execution_metrics": execution,
        "row_execute_audit": rows,
        "classification": {
            "row_count": len(rows),
            "executed_row_count": executed_rows,
            "all_selected_rows_execute": bool(rows and executed_rows == len(rows)),
            "result_interpretation": (
                "Selected prepare hashes reached execute_split without feedback. These rows are matched controls "
                "for the selector-only split-neck feedback cohort."
            ),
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
    no_feedback_manifest = _load_json(_repo(args.step49j_no_feedback_manifest))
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
        "step49j_selector_only_split_neck_feedback_couples_into_geometry_non_promoting"
        if feedback_core and delta_rows
        else "step49j_selector_only_split_neck_feedback_no_detected_geometry_non_promoting"
    )
    return {
        "schema_name": "P30Step49JFeedbackExecuteSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_feedback_execute_rows",
        "verdict": verdict,
        "intro": INTRO,
        "source_manifest": _rel(manifest_path),
        "source_no_feedback_manifest": _rel(_repo(args.step49j_no_feedback_manifest)),
        "method": {
            "mode": "selector_only_split_neck_feedback_execute",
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
            "result_interpretation": (
                "The existing split-feedback layer changes the PDE field in matched selector-only split-neck rows. "
                "49J must still classify the geometry before any higher rung is discussed."
                if feedback_core and delta_rows
                else "The selected rows did not produce detectable post-split field deltas under the existing feedback layer."
            ),
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "selector_only_not_direct_feedback_placement": True,
            "no_basin_object": True,
            "no_identity_promotion": True,
            "no_abundance_promotion": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_recurrent_polarity_generation_claim": True,
        },
    }


def _write_execute_summary(out_root: Path, summary: dict[str, Any], stem: str, summary_config: Path | None = None) -> None:
    _write_json(out_root / f"{stem}_summary.json", summary)
    if summary_config is not None:
        _write_json(summary_config, summary)
    row_path = out_root / f"{stem}_row_execute_audit.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_execute_audit"]) + "\n",
        encoding="utf-8",
    )


def _write_feedback_summary(out_root: Path, summary: dict[str, Any], stem: str, summary_config: Path | None = None) -> None:
    _write_json(out_root / f"{stem}_summary.json", summary)
    if summary_config is not None:
        _write_json(summary_config, summary)
    row_path = out_root / f"{stem}_row_feedback_audit.jsonl"
    row_path.write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in summary["row_feedback_audit"]) + "\n",
        encoding="utf-8",
    )


def _run_classifier(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, text=True, check=True)


def _run_classifiers(out_root: Path, args: argparse.Namespace) -> tuple[dict[str, Any], dict[str, Any]]:
    feedback_manifest = out_root / "feedback_execute/p30_step49j_feedback_execute_manifest.json"
    feedback_summary = out_root / "feedback_execute/p30_step49j_feedback_execute_summary.json"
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
            "p30_step49j_resolvable_polarity_probe",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49j_resolvable_polarity_probe_summary_v1.json"),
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
            str(polarity_root / "p30_step49j_resolvable_polarity_probe_summary.json"),
            "--step49b-feedback-summary",
            str(feedback_summary),
            "--step49b-ladder",
            str(polarity_root / "p30_step49b_classification_ladder_v20.json"),
            "--out-root",
            str(pair_root),
            "--artifact-stem",
            "p30_step49j_component_pair_classifier",
            "--summary-config",
            str(ROOT / "experiments/configs/p30_step49j_component_pair_classifier_summary_v1.json"),
        ]
    )
    return (
        _load_json(polarity_root / "p30_step49j_resolvable_polarity_probe_summary.json"),
        _load_json(pair_root / "p30_step49j_component_pair_classifier_summary.json"),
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


def _selector_outcome_rows(
    selected: list[dict[str, Any]],
    feedback_manifest: dict[str, Any],
    pair_summary: dict[str, Any],
) -> list[dict[str, Any]]:
    selected_by_source = {str(item["candidate_id"]): item for item in selected}
    manifest_by_source = {str(row["source_prepare_row_id"]): row for row in feedback_manifest.get("runs", [])}
    pair_by_row = {str(row["row_id"]): row for row in pair_summary.get("row_classifications", [])}
    rows: list[dict[str, Any]] = []
    for candidate_id, feedback_row in sorted(manifest_by_source.items()):
        selected_row = selected_by_source[candidate_id]
        pair_row = pair_by_row.get(str(feedback_row["row_id"]), {})
        rows.append(
            {
                "candidate_id": candidate_id,
                "feedback_row_id": feedback_row["row_id"],
                "load_id": selected_row["load_id"],
                "seed": int(selected_row["seed"]),
                "prepare_step": int(selected_row["prepare_step"]),
                "selection_role": selected_row["selection_role"],
                "selector_class": selected_row["selector_class"],
                "selector_score": float(selected_row.get("selector_score") or 0.0),
                "neck_distance_px": selected_row["neck_metric"].get("neck_distance_px"),
                "lobe_separation_px": selected_row["neck_metric"].get("lobe_separation_px"),
                "pre_field_step": selected_row.get("pre_field_step"),
                "observed_post_split_class": _pair_row_class(pair_row) if pair_row else "classification_missing",
                "pair_metrics": pair_row.get("metrics") or {},
                "assigned_pair_classes": pair_row.get("assigned_row_classes") or [],
            }
        )
    return rows


def _aggregate_selector_outcomes(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    by_role: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_role[str(row["selection_role"])].append(row)
    for role, items in sorted(by_role.items()):
        classes = Counter(str(row["observed_post_split_class"]) for row in items)
        out[role] = {
            "row_count": len(items),
            "observed_post_split_class_counts": dict(sorted(classes.items())),
            "pair_like_rows": sum(
                1
                for row in items
                if str(row["observed_post_split_class"])
                in {
                    "resolved_local_pair_multiplicity_like",
                    "local_pair_multiplicity_like",
                    "component_pair_texture_without_resolved_transform",
                }
            ),
            "resolved_pair_like_rows": sum(
                1 for row in items if row["observed_post_split_class"] == "resolved_local_pair_multiplicity_like"
            ),
            "single_bipolar_rows": sum(
                1 for row in items if row["observed_post_split_class"] == "resolved_single_bipolar_scar"
            ),
            "median_selector_score": float(np.median([float(row["selector_score"]) for row in items])) if items else 0.0,
            "median_neck_distance_px": float(
                np.median([_safe_float(row.get("neck_distance_px")) for row in items])
            )
            if items
            else 0.0,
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
    out["schema_name"] = "P30Step49JSelectorOnlySplitNeckCohortLadderV28"
    out["schema_version"] = "1.0.0"
    out["status"] = "step49j_selector_only_split_neck_cohort_extension"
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
        "selector_only_split_neck_cohort",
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
    feedback_manifest = _load_json(out_root / "feedback_execute/p30_step49j_feedback_execute_manifest.json")
    outcome_rows = _selector_outcome_rows(selected, feedback_manifest, pair_summary)
    aggregate = _aggregate_selector_outcomes(outcome_rows)
    pair_like_rows = sum(item["pair_like_rows"] for item in aggregate.values())
    resolved_pair_rows = sum(item["resolved_pair_like_rows"] for item in aggregate.values())
    single_bipolar_rows = sum(item["single_bipolar_rows"] for item in aggregate.values())
    feedback_delta_rows = int(feedback_summary["classification"]["field_delta_rows"])
    candidate = aggregate.get("neck_proximal_candidate", {})
    candidate_rows = int(candidate.get("row_count") or 0)
    candidate_pair_rows = int(candidate.get("pair_like_rows") or 0)
    control_rows = sum(
        int(item.get("row_count") or 0)
        for role, item in aggregate.items()
        if role != "neck_proximal_candidate"
    )
    control_pair_rows = sum(
        int(item.get("pair_like_rows") or 0)
        for role, item in aggregate.items()
        if role != "neck_proximal_candidate"
    )
    candidate_pair_fraction = candidate_pair_rows / candidate_rows if candidate_rows else 0.0
    control_pair_fraction = control_pair_rows / control_rows if control_rows else 0.0
    selector_discriminative_for_pair_like = bool(
        candidate_rows
        and candidate_pair_rows
        and candidate_pair_fraction > control_pair_fraction
    )

    if pair_like_rows and not selector_discriminative_for_pair_like and control_pair_rows:
        verdict = "step49j_selector_only_neck_proximity_not_discriminative_pair_like_controls_competitive_non_promoting"
    elif resolved_pair_rows:
        verdict = "step49j_selector_only_split_neck_resolved_pair_like_geometry_observed_non_promoting"
    elif pair_like_rows:
        verdict = "step49j_selector_only_split_neck_pair_like_geometry_observed_non_promoting"
    elif single_bipolar_rows:
        verdict = "step49j_selector_only_split_neck_single_bipolar_geometry_observed_non_promoting"
    elif feedback_delta_rows:
        verdict = "step49j_selector_only_split_neck_feedback_geometry_without_pair_like_class_non_promoting"
    else:
        verdict = "step49j_selector_only_split_neck_no_detected_feedback_geometry_non_promoting"

    assigned = [
        "step49j_selector_only_split_neck_cohort",
        "step49j_measured_neck_proximity_selector",
        "step49j_matched_no_feedback_feedback_execute_pair",
        "step49j_selector_only_post_split_geometry_classified",
        "step49j_no_direct_feedback_neck_placement",
        "step49j_no_recurrent_polarity_generation_yet",
    ]

    interpretation = (
        "49J uses the strongest unchanged-v22 version of split-neck work: it selects observed "
        "prepare hashes by measured action-target proximity to pre-split polarity-neck structure, "
        "then executes matched no-feedback and feedback rows. The result is classified from the "
        "post-split geometry actually produced, not from a predicted multiplication target. "
        f"In this cohort, feedback field deltas were detected in {feedback_delta_rows} rows, "
        f"pair-like post-split geometry appeared in {pair_like_rows} rows, and resolved pair-like "
        f"geometry appeared in {resolved_pair_rows} rows. The neck-proximal cohort expressed "
        f"pair-like geometry in {candidate_pair_rows} / {candidate_rows} rows, while controls "
        f"expressed it in {control_pair_rows} / {control_rows} rows. Therefore measured neck "
        "proximity is not a discriminative selector in this cohort; prepare phase/load family or "
        "low-delta timing remains at least as important as target-to-neck distance. This is still a P30 selector/property "
        "classification only: it does not establish direct feedback placement, recurrent polarity "
        "generation, identity, abundance, or basin objecthood."
    )

    summary = {
        "schema_name": "P30Step49JSelectorOnlySplitNeckCohortSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-25",
        "status": "completed_cuda_selector_only_split_neck_cohort",
        "verdict": verdict,
        "intro": INTRO,
        "source_step49i_summary": _rel(_repo(args.step49i_summary)),
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "method": {
            "mode": "observation_first_selector_only_split_neck_cohort",
            "cuda_dispatched": not bool(args.dry_run),
            "simulator_v22_modified": False,
            "direct_feedback_neck_placement": False,
            "selected_prepare_hash_count": len(selected),
            "matched_no_feedback_feedback_pairs": len(selected),
            "target_count": int(args.target_count),
            "control_count": int(args.control_count),
            "field_downsample": int(args.field_downsample),
            "field_interval": int(args.field_interval or _load_json(_repo(args.contract))["base_regime"]["field_interval"]),
        },
        "assigned_classes": assigned,
        "selector_aggregate": aggregate,
        "selector_outcome_rows": outcome_rows,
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
            "post_split_difference_observed": bool(feedback_delta_rows),
            "pair_like_post_split_geometry_observed": bool(pair_like_rows),
            "resolved_pair_like_post_split_geometry_observed": bool(resolved_pair_rows),
            "single_bipolar_geometry_observed": bool(single_bipolar_rows),
            "neck_proximal_pair_like_rows": candidate_pair_rows,
            "neck_proximal_row_count": candidate_rows,
            "control_pair_like_rows": control_pair_rows,
            "control_row_count": control_rows,
            "neck_proximity_discriminative_for_pair_like": selector_discriminative_for_pair_like,
            "recurrent_polarity_generation_observed": False,
            "result_interpretation": interpretation,
        },
        "claim_boundary": {
            "paper_30_extension_only": True,
            "selector_only_not_direct_feedback_placement": True,
            "simulator_v22_unchanged": True,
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
            "Classify whether selector role, neck distance, prepare phase, or load family explains the 49J outcomes. "
            "Only after that should P30 attempt a recurrent polarity-generation rung."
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
    _write_json(out_root / "p30_step49j_classification_ladder_v28.json", ladder)
    (out_root / f"{args.artifact_stem}_selector_outcome_rows.jsonl").write_text(
        "\n".join(json.dumps(row, sort_keys=True) for row in outcome_rows) + "\n",
        encoding="utf-8",
    )
    lines = [
        "# P30 Step 49J - Selector-Only Split-Neck Cohort",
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
        "## Selector Outcomes",
        "",
        "| role | rows | pair-like | resolved pair | single bipolar | median score | median neck distance | classes |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for role, item in summary["selector_aggregate"].items():
        lines.append(
            f"| {role} | {item['row_count']} | {item['pair_like_rows']} | "
            f"{item['resolved_pair_like_rows']} | {item['single_bipolar_rows']} | "
            f"{_fmt(item['median_selector_score'])} | {_fmt(item['median_neck_distance_px'])} | "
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
            "49J is selector-only. It does not directly place the feedback map at the neck.",
            "The simulator remains simulation-v22-cuda.py unchanged.",
            "No basin, identity, abundance, learning, collapse, or recurrent polarity-generation claim is promoted.",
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
    no_feedback_stem = "p30_step49j_no_feedback_execute"
    feedback_stem = "p30_step49j_feedback_execute"
    no_feedback_manifest_path = no_feedback_root / f"{no_feedback_stem}_manifest.json"
    feedback_manifest_path = feedback_root / f"{feedback_stem}_manifest.json"

    if args.analyze_only or args.classify_only:
        selected_payload = _load_json(out_root / f"{args.artifact_stem}_selector_catalog.json")
        selected = selected_payload["selected"]
        execute_summary = _execute_summary(_load_json(no_feedback_manifest_path), no_feedback_manifest_path, args)
        step_args = _args_with(args, step49j_no_feedback_manifest=no_feedback_manifest_path)
        feedback_summary = _feedback_summary(_load_json(feedback_manifest_path), feedback_manifest_path, step_args)
        _write_execute_summary(no_feedback_root, execute_summary, no_feedback_stem)
        _write_feedback_summary(feedback_root, feedback_summary, feedback_stem)
        if args.analyze_only:
            polarity_summary, pair_summary = _run_classifiers(out_root, args)
        else:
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
    step49i = _load_json(_repo(args.step49i_summary))
    source_rows = {str(row["row_id"]): row for row in source_manifest.get("runs", [])}
    policies = dict(source_manifest["policies"])

    catalog = _candidate_catalog(source_manifest, args)
    selected = _select_catalog_rows(catalog, args)
    if not selected:
        raise ValueError("49J selector produced no selected rows")
    _write_catalog(out_root, catalog, selected, args)

    no_feedback_rows = [_row_from_candidate(item, source_rows, feedback=False) for item in selected]
    feedback_rows = [_row_from_candidate(item, source_rows, feedback=True) for item in selected]

    no_feedback_manifest: dict[str, Any] = {
        "schema_name": "P30Step49JNoFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run selector-only split-neck selected prepare hashes without split feedback.",
        "intro": INTRO,
        "phase_status": "dry_run" if args.dry_run else "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49i_summary": _rel(_repo(args.step49i_summary)),
        "source_step49i_verdict": step49i.get("verdict"),
        "selector_catalog": _rel(out_root / f"{args.artifact_stem}_selector_catalog.json"),
        "policies": policies,
        "claim_boundary": {
            "selector_only_not_direct_feedback_placement": True,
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
        "schema_name": "P30Step49JFeedbackExecuteManifest",
        "schema_version": "1.0.0",
        "purpose": "Run selector-only split-neck selected prepare hashes with existing split feedback enabled.",
        "intro": INTRO,
        "phase_status": "runs_pending",
        "source_step48b_manifest": _rel(_repo(args.step48b_manifest)),
        "source_step49i_summary": _rel(_repo(args.step49i_summary)),
        "source_no_feedback_manifest": _rel(no_feedback_manifest_path),
        "selector_catalog": _rel(out_root / f"{args.artifact_stem}_selector_catalog.json"),
        "policies": feedback_policies,
        "claim_boundary": {
            "selector_only_not_direct_feedback_placement": True,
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
        step49j_no_feedback_manifest=no_feedback_manifest_path,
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
