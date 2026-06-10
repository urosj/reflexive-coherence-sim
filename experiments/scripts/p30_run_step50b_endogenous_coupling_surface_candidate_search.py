#!/usr/bin/env python3
"""P30 Step 50B: search for endogenous coupling-surface candidates."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import shutil
import sys
import time
from types import SimpleNamespace
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import CONTRACT, PLAN, _repo_path, _write_json  # noqa: E402
from p30_run_step48d_paired_anchor_execute_eligibility_probe import (  # noqa: E402
    _parse_execute_row,
    _run_rows as _run_no_feedback_rows,
)
from p30_run_step48f_split_feedback_intervention import (  # noqa: E402
    BASE_FEEDBACK_POLICY,
    _run_rows as _run_feedback_rows,
)
from p30_run_step49ze_scalar_pair_feedback_probe import (  # noqa: E402
    EXPECTED_V22_SHA256,
    SIM_V22,
    _sha256,
    _write_text,
)


SOURCE_49ZX_ROOT = ROOT / "outputs/p30/step49zx-no-probe-natural-susceptibility-geometry-pilot-v1"
SOURCE_49ZX_MANIFEST = SOURCE_49ZX_ROOT / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_manifest.json"
SOURCE_49ZX_SUMMARY = SOURCE_49ZX_ROOT / "p30_step49zx_no_probe_natural_susceptibility_geometry_pilot_summary.json"
SOURCE_49ZZ_SUMMARY = (
    ROOT
    / "outputs/p30/step49zz-coupled-c-delta-geometry-classifier-v1"
    / "p30_step49zz_coupled_c_delta_geometry_classifier_summary.json"
)
SOURCE_50A_SUMMARY = (
    ROOT
    / "outputs/p30/step50a-probe-function-decomposition-v1"
    / "p30_step50a_probe_function_decomposition_summary.json"
)

OUT_ROOT = ROOT / "outputs/p30/step50b-endogenous-coupling-surface-candidate-search-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50b_endogenous_coupling_surface_candidate_search_summary_v1.json"


INTRO = """\
Step 50B is the first CUDA step in the Naturalization of Probed Capacity arc.

50A decomposed the Step 49 probe lineage and identified the missing object as
an endogenous coupling surface. The narrow 50B question is therefore:

  Can the natural 49ZX prepare/precondition pool contain surfaces that, under a
  fixed existing non-probe split-feedback coupling layer, produce a more
  split-local and source-specific C consequence than the 49ZZ baseline?

This is not a local C/polarity probe run. It does not use local_c_polarity_probe_v1,
post-split explicit C-delta injection, or probe-only telemetry as proof
evidence. Existing split feedback is held fixed as a reduced-support coupling
test; it is not promoted as native no-feedback expression.
"""


CLASSES = [
    {
        "class_id": "step50b_endogenous_coupling_surface_candidate_search",
        "definition": "Runs a fixed-coupling candidate search over the natural 49ZX prepare/precondition pool.",
        "introduced_by": "P30 Step 50B",
        "promotion_allowed": False,
    },
    {
        "class_id": "candidate_surface_control_competitive_broad_coupling",
        "definition": "Candidate surfaces produce coupled C deltas, but the result remains broad or control-competitive.",
        "introduced_by": "P30 Step 50B",
        "promotion_allowed": False,
    },
    {
        "class_id": "endogenous_coupling_surface_candidate",
        "definition": "Candidate surfaces show nonzero matched C delta, improved split-localization over 49ZZ, and control rejection under fixed non-probe coupling.",
        "introduced_by": "P30 Step 50B",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run P30 Step 50B endogenous coupling-surface candidate search.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--contract", type=Path, default=CONTRACT)
    parser.add_argument("--plan", type=Path, default=PLAN)
    parser.add_argument("--source-49zx-manifest", type=Path, default=SOURCE_49ZX_MANIFEST)
    parser.add_argument("--source-49zx-summary", type=Path, default=SOURCE_49ZX_SUMMARY)
    parser.add_argument("--source-49zz-summary", type=Path, default=SOURCE_49ZZ_SUMMARY)
    parser.add_argument("--source-50a-summary", type=Path, default=SOURCE_50A_SUMMARY)
    parser.add_argument("--base-feedback-policy", type=Path, default=BASE_FEEDBACK_POLICY)
    parser.add_argument("--artifact-stem", default="p30_step50b_endogenous_coupling_surface_candidate_search")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--steps", type=int, default=360)
    parser.add_argument("--cuda-devices", nargs="+", default=["0", "1", "2", "3"])
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--field-interval", type=int, default=10)
    parser.add_argument("--field-downsample", type=int, default=1)
    parser.add_argument("--source-count", type=int, default=3)
    parser.add_argument("--control-count", type=int, default=3)
    parser.add_argument("--max-selected-per-source-run", type=int, default=2)
    parser.add_argument("--target-probe-amplitude", type=float, default=0.003)
    parser.add_argument("--split-radius-px", type=float, default=24.0)
    parser.add_argument("--body-radius-px", type=float, default=80.0)
    parser.add_argument("--field-delta-tolerance", type=float, default=1e-9)
    parser.add_argument("--baseline-split-margin", type=float, default=0.03)
    parser.add_argument("--min-split-l1-fraction", type=float, default=0.15)
    parser.add_argument("--source-control-max-ratio", type=float, default=1.25)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--analyze-only", action="store_true")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _sanitize(text: str) -> str:
    return "".join(ch if ch.isalnum() else "_" for ch in text).strip("_")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _amplitude_window_score(candidate: dict[str, Any], target: float) -> float:
    mag = _finite(((candidate.get("pre_polarity_digest") or {}).get("magnitude") or {}).get("max"))
    if mag <= 0.0 or target <= 0.0:
        return 0.0
    ratio = abs(math.log(mag / target))
    return max(0.0, 1.0 - ratio / math.log(8.0))


def _surface_score(candidate: dict[str, Any], args: argparse.Namespace) -> float:
    metric = candidate.get("neck_metric") or {}
    selector = _finite(candidate.get("selector_score"))
    balance = _finite(metric.get("signed_balance"))
    locality = max(0.0, 1.0 - _finite(metric.get("neck_distance_px"), 99.0) / 8.0)
    separation = min(_finite(metric.get("lobe_separation_px")) / 6.0, 1.0)
    alignment = _finite(metric.get("split_axis_alignment_abs") or metric.get("reported_axis_alignment_abs"))
    amplitude = _amplitude_window_score(candidate, float(args.target_probe_amplitude))
    return (
        0.25 * selector
        + 0.20 * balance
        + 0.20 * locality
        + 0.15 * separation
        + 0.10 * alignment
        + 0.10 * amplitude
    )


def _select_candidates(source_manifest: dict[str, Any], args: argparse.Namespace) -> list[dict[str, Any]]:
    catalog = [dict(row) for row in source_manifest.get("prepare_catalog", [])]
    for row in catalog:
        row["step50b_surface_score"] = _surface_score(row, args)

    def pick(pool: list[dict[str, Any]], count: int, role: str) -> list[dict[str, Any]]:
        selected: list[dict[str, Any]] = []
        per_source: Counter[str] = Counter()
        for candidate in sorted(
            pool,
            key=lambda row: (
                -_finite(row.get("step50b_surface_score")),
                str(row.get("load_id")),
                int(row.get("seed") or 0),
                int(row.get("prepare_step") or 0),
            ),
        ):
            source_id = str(candidate.get("source_run_row_id"))
            if per_source[source_id] >= int(args.max_selected_per_source_run):
                continue
            item = dict(candidate)
            item["selection_role"] = role
            item["selection_reason"] = "50A missing-function candidate selected from natural 49ZX prepare pool"
            item["expected_class"] = "endogenous_coupling_surface_candidate_or_control_comparator"
            selected.append(item)
            per_source[source_id] += 1
            if len(selected) >= count:
                break
        return selected

    source_pool = [row for row in catalog if row.get("prepare_pool_role") == "non_resolved_neck_selector_pool"]
    control_pool = [row for row in catalog if row.get("prepare_pool_role") != "non_resolved_neck_selector_pool"]
    selected = []
    selected.extend(pick(source_pool, int(args.source_count), "endogenous_surface_source_candidate"))
    selected.extend(pick(control_pool, int(args.control_count), "endogenous_surface_control_comparator"))
    return sorted(
        selected,
        key=lambda row: (
            str(row["selection_role"]),
            str(row["load_id"]),
            int(row["seed"]),
            int(row["prepare_step"]),
        ),
    )


def _row_from_candidate(candidate: dict[str, Any], source_runs: dict[str, dict[str, Any]], prefix: str) -> dict[str, Any]:
    source = dict(source_runs[str(candidate["source_run_row_id"])])
    role_tag = _sanitize(str(candidate["selection_role"]))
    load_tag = _sanitize(str(candidate["load_id"]))
    prepare_hash = str(candidate["prepare_hash"])
    source_prepare_row_id = (
        f"{candidate['source_run_row_id']}::step{int(candidate['prepare_step'])}::{prepare_hash[:12]}"
    )
    row = dict(source)
    row.update(
        {
            "source_prepare_row_id": source_prepare_row_id,
            "source_run_row_id": candidate["source_run_row_id"],
            "row_id": (
                f"{prefix}_{load_tag}_seed{int(candidate['seed'])}_"
                f"step{int(candidate['prepare_step'])}_{role_tag}_{prepare_hash[:8]}"
            ),
            "row_family": "50B_endogenous_coupling_surface_candidate_search",
            "row_role": str(candidate["selection_role"]),
            "selection_role": str(candidate["selection_role"]),
            "selected_prepare_hash": prepare_hash,
            "selected_prepare_step": int(candidate["prepare_step"]),
            "selected_prepare_strategy": "50b_natural_prepare_pool_fixed_coupling_candidate_search",
            "available_prepare_steps": [],
            "selected_prepare_record": candidate["record"],
            "selector_candidate_id": candidate["candidate_id"],
            "selector_class": candidate["selector_class"],
            "selector_score": float(candidate.get("selector_score") or 0.0),
            "step50b_surface_score": float(candidate.get("step50b_surface_score") or 0.0),
            "selector_neck_metric": candidate["neck_metric"],
            "selector_pre_field_step": candidate.get("pre_field_step"),
            "selector_pre_field_available": bool(candidate.get("pre_field_available")),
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
    policy = _load_json(base_policy_path)
    policy["policy_id"] = "p22_appendix_c_split_feedback_execution_policy_p30_step50b_v1"
    policy["namespace"] = "p30_step50b_endogenous_coupling_surface_candidate_search"
    policy["scope"]["purpose"] = "P30 Step 50B fixed non-probe split-feedback candidate search."
    lineage = policy["lineage"]
    lineage["required_split_execution_policy_ids"] = [source_policies["split_policy_id"]]
    lineage["required_seedable_action_policy_ids"] = [source_policies["action_policy_id"]]
    lineage["required_instrumentation_policy_ids"] = [source_policies["instrumentation_policy_id"]]
    lineage["wrapped_policy_id"] = "p22_appendix_c_split_feedback_execution_policy_v1"
    lineage["wrapper_reason"] = (
        "Allow 50B selected natural 49ZX prepare-pool packet ids while preserving existing masked-flux split-feedback semantics."
    )
    contract = policy["policy_contract"]
    contract["execution_tranche"]["stable_trusted_anchors_only"] = False
    contract["execution_tranche"]["allowed_packet_ids"] = sorted(set(packet_ids))
    contract["baseline_packet_shape_contract"]["seed"] = "per_row"
    contract["baseline_packet_shape_contract"]["headless_steps"] = "per_regime"
    path = policy_dir / "p22_appendix_c_split_feedback_execution_policy_p30_step50b_v1.json"
    path.write_text(json.dumps(policy, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {
        "feedback_policy_id": policy["policy_id"],
        "feedback_policy_path": _rel(path),
    }


def _load_c_delta(feedback_path: str, no_feedback_path: str, split_step: int) -> tuple[np.ndarray | None, dict[str, Any]]:
    key = "post_core_pre_closure__C_field"
    step_key = f"{key}__steps"
    fb_path = _repo(feedback_path)
    nf_path = _repo(no_feedback_path)
    if not fb_path.exists() or not nf_path.exists():
        return None, {"field_compare_available": False, "reason": "missing_field_dump"}
    with np.load(fb_path) as fb, np.load(nf_path) as nf:
        if key not in fb.files or key not in nf.files or step_key not in fb.files or step_key not in nf.files:
            return None, {"field_compare_available": False, "reason": "missing_C_field_surface"}
        fb_steps = np.asarray(fb[step_key], dtype=np.int64)
        nf_steps = np.asarray(nf[step_key], dtype=np.int64)
        common = sorted(set(int(step) for step in fb_steps).intersection(int(step) for step in nf_steps))
        post_steps = [step for step in common if step > int(split_step)]
        fb_idx = {int(step): index for index, step in enumerate(fb_steps)}
        nf_idx = {int(step): index for index, step in enumerate(nf_steps)}
        best_step = None
        best_delta = None
        best_max = -1.0
        for step in post_steps:
            delta = (
                np.asarray(fb[key][fb_idx[step]], dtype=np.float64)
                - np.asarray(nf[key][nf_idx[step]], dtype=np.float64)
            )
            max_abs = float(np.nanmax(np.abs(delta))) if delta.size else 0.0
            if max_abs >= best_max:
                best_step = int(step)
                best_delta = delta
                best_max = max_abs
    if best_delta is None:
        return None, {"field_compare_available": False, "reason": "no_post_split_common_steps"}
    return best_delta, {
        "field_compare_available": True,
        "post_activation_common_steps": post_steps,
        "peak_delta_step": best_step,
        "max_abs_delta_post_activation_C": best_max,
        "max_abs_delta_post_activation_all_keys": best_max,
    }


def _radius_mask(shape: tuple[int, int], center_xy: list[float], radius: float) -> np.ndarray:
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    cx, cy = float(center_xy[0]), float(center_xy[1])
    return ((xx - cx) ** 2 + (yy - cy) ** 2) <= float(radius) ** 2


def _row_geometry(
    *,
    feedback_run: dict[str, Any],
    no_feedback_run: dict[str, Any],
    planned: dict[str, Any],
    split_threshold: float,
    args: argparse.Namespace,
) -> dict[str, Any]:
    split_step = int(planned["selected_prepare_step"])
    delta, meta = _load_c_delta(str(feedback_run.get("field_dump")), str(no_feedback_run.get("field_dump")), split_step)
    record = planned.get("selected_prepare_record") or {}
    midpoint = record.get("candidate_xy_512") or planned.get("split_midpoint_field") or [256.0, 256.0]
    row = {
        "row_id": feedback_run["row_id"],
        "no_feedback_row_id": no_feedback_run["row_id"],
        "source_prepare_row_id": planned["source_prepare_row_id"],
        "selection_role": planned["selection_role"],
        "load_id": planned["load_id"],
        "seed": int(planned["seed"]),
        "split_step": split_step,
        "split_midpoint_xy": [float(midpoint[0]), float(midpoint[1])],
        "field_delta": meta,
        "field_delta_present": False,
        "split_radius_px": float(args.split_radius_px),
        "body_radius_px": float(args.body_radius_px),
        "split_local_threshold": float(split_threshold),
        "shape_class": "field_delta_unavailable",
        "sign_class": "not_applicable",
        "assigned_row_classes": ["step50b_endogenous_coupling_surface_candidate_search"],
    }
    if delta is None:
        row["assigned_row_classes"].append("field_delta_unavailable")
        return row
    abs_delta = np.abs(delta)
    global_l1 = float(np.sum(abs_delta))
    pos_l1 = float(np.sum(np.clip(delta, 0.0, None)))
    neg_l1 = float(np.sum(np.clip(-delta, 0.0, None)))
    total_signed = pos_l1 + neg_l1
    split_mask = _radius_mask(delta.shape, row["split_midpoint_xy"], float(args.split_radius_px))
    body_mask = _radius_mask(delta.shape, row["split_midpoint_xy"], float(args.body_radius_px))
    peak_y, peak_x = np.unravel_index(int(np.nanargmax(abs_delta)), delta.shape)
    split_l1_fraction = float(np.sum(abs_delta[split_mask]) / global_l1) if global_l1 > 0.0 else 0.0
    body_l1_fraction = float(np.sum(abs_delta[body_mask]) / global_l1) if global_l1 > 0.0 else 0.0
    max_abs = float(np.max(abs_delta)) if abs_delta.size else 0.0
    present = max_abs > float(args.field_delta_tolerance)
    if not present:
        shape_class = "no_matched_C_delta"
    elif split_l1_fraction >= split_threshold:
        shape_class = "split_local_coupling_candidate"
    elif body_l1_fraction >= 0.50:
        shape_class = "body_scale_coupled_C_delta"
    else:
        shape_class = "distributed_coupled_C_delta"
    signed_balance = min(pos_l1, neg_l1) / max(pos_l1, neg_l1) if max(pos_l1, neg_l1) > 0 else 0.0
    sign_class = "signed_balanced_coupled_C_delta" if signed_balance >= 0.20 else "weak_signed_balance_coupled_C_delta"
    row.update(
        {
            "field_delta_present": present,
            "max_abs_delta_C": max_abs,
            "mean_abs_delta_C": float(np.mean(abs_delta)),
            "rms_delta_C": float(np.sqrt(np.mean(delta * delta))),
            "global_l1_abs_delta_C": global_l1,
            "positive_l1_fraction": pos_l1 / total_signed if total_signed > 0.0 else 0.0,
            "negative_l1_fraction": neg_l1 / total_signed if total_signed > 0.0 else 0.0,
            "signed_balance": signed_balance,
            "split_radius_l1_fraction": split_l1_fraction,
            "body_radius_l1_fraction": body_l1_fraction,
            "peak_xy": [int(peak_x), int(peak_y)],
            "peak_distance_to_split_midpoint_px": float(
                math.hypot(float(peak_x) - row["split_midpoint_xy"][0], float(peak_y) - row["split_midpoint_xy"][1])
            ),
            "shape_class": shape_class,
            "sign_class": sign_class,
            "assigned_row_classes": [
                "step50b_endogenous_coupling_surface_candidate_search",
                shape_class,
                sign_class,
            ],
        }
    )
    return row


def _baseline_threshold(source_49zz: dict[str, Any], args: argparse.Namespace) -> tuple[float, dict[str, Any]]:
    role_summary = ((source_49zz.get("post_result_classification") or {}).get("role_summary") or {})
    source_range = (
        role_summary.get("non_resolved_neck_selector_candidate", {}).get("split_radius_l1_fraction_range")
        or [0.0, 0.0]
    )
    control_range = (
        role_summary.get("pre_mature_unresolved_control", {}).get("split_radius_l1_fraction_range")
        or [0.0, 0.0]
    )
    source_max = max(float(item) for item in source_range)
    control_max = max(float(item) for item in control_range)
    threshold = max(float(args.min_split_l1_fraction), source_max + float(args.baseline_split_margin))
    return threshold, {
        "source_split_radius_l1_fraction_range": source_range,
        "control_split_radius_l1_fraction_range": control_range,
        "source_split_radius_l1_fraction_max": source_max,
        "control_split_radius_l1_fraction_max": control_max,
        "step50b_split_local_threshold": threshold,
    }


def _post_result(rows: list[dict[str, Any]], baseline: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    source = [row for row in rows if row["selection_role"] == "endogenous_surface_source_candidate"]
    controls = [row for row in rows if row["selection_role"] != "endogenous_surface_source_candidate"]
    source_delta = [row for row in source if bool(row.get("field_delta_present"))]
    control_delta = [row for row in controls if bool(row.get("field_delta_present"))]
    source_split = [row for row in source_delta if row.get("shape_class") == "split_local_coupling_candidate"]
    control_split = [row for row in control_delta if row.get("shape_class") == "split_local_coupling_candidate"]
    source_max = max((_finite(row.get("max_abs_delta_C")) for row in source_delta), default=0.0)
    control_max = max((_finite(row.get("max_abs_delta_C")) for row in control_delta), default=0.0)
    controls_weaker = bool(control_max == 0.0 or source_max >= control_max * float(args.source_control_max_ratio))
    controls_rejected = bool(len(control_split) == 0 and controls_weaker)
    improves_split = bool(len(source_split) > 0)
    if not source_delta:
        overall_class = "candidate_surfaces_without_source_C_consequence"
        verdict = "step50b_no_source_coupled_consequence_non_promoting"
    elif not improves_split:
        overall_class = "candidate_surface_coupled_consequence_without_split_localization"
        verdict = "step50b_candidate_surface_broad_coupling_non_promoting"
    elif not controls_rejected:
        overall_class = "candidate_surface_split_local_but_control_competitive"
        verdict = "step50b_split_local_candidate_control_competitive_non_promoting"
    else:
        overall_class = "endogenous_coupling_surface_candidate"
        verdict = "step50b_endogenous_coupling_surface_candidate_non_promoting"
    return {
        "verdict": verdict,
        "overall_class": overall_class,
        "naturalization_ladder_relation": "N2_reduced_support_fixed_coupling_candidate_search",
        "source_rows": len(source),
        "control_rows": len(controls),
        "field_delta_rows": sum(1 for row in rows if bool(row.get("field_delta_present"))),
        "source_field_delta_rows": len(source_delta),
        "control_field_delta_rows": len(control_delta),
        "source_split_local_rows": len(source_split),
        "control_split_local_rows": len(control_split),
        "source_max_abs_delta_C": source_max,
        "control_max_abs_delta_C": control_max,
        "controls_rejected_or_clearly_weaker": controls_rejected,
        "split_localization_improves_over_49zz": improves_split,
        "baseline": baseline,
        "shape_class_counts": dict(sorted(Counter(str(row.get("shape_class")) for row in rows).items())),
        "source_shape_class_counts": dict(sorted(Counter(str(row.get("shape_class")) for row in source).items())),
        "control_shape_class_counts": dict(sorted(Counter(str(row.get("shape_class")) for row in controls).items())),
        "claim_boundary_class": "reduced_support_fixed_coupling_search_not_native_no_feedback_expression",
    }


def _summary_from_manifest(manifest: dict[str, Any], args: argparse.Namespace) -> dict[str, Any]:
    source_49zx = _load_json(_repo(args.source_49zx_summary))
    source_49zz = _load_json(_repo(args.source_49zz_summary))
    source_50a = _load_json(_repo(args.source_50a_summary))
    split_threshold, baseline = _baseline_threshold(source_49zz, args)
    planned = {str(row["row_id"]): row for row in manifest["planned_feedback_rows"]}
    no_feedback = {str(row["source_prepare_row_id"]): row for row in manifest["no_feedback_runs"] if row.get("status") == "pass"}
    rows = []
    for run in sorted(manifest["feedback_runs"], key=lambda item: item["row_id"]):
        if run.get("status") != "pass":
            continue
        planned_row = planned[str(run["row_id"])]
        no_fb = no_feedback[str(planned_row["source_prepare_row_id"])]
        rows.append(
            _row_geometry(
                feedback_run=run,
                no_feedback_run=no_fb,
                planned=planned_row,
                split_threshold=split_threshold,
                args=args,
            )
        )
    post = _post_result(rows, baseline, args)
    no_feedback_audit = [_parse_execute_row(row) for row in manifest["no_feedback_runs"] if row.get("status") == "pass"]
    command_text = " ".join(
        str(item)
        for run in list(manifest.get("no_feedback_runs") or []) + list(manifest.get("feedback_runs") or [])
        for item in run.get("command", [])
    )
    checks = {
        "source_50a_loaded": source_50a.get("verdict") == "step50a_probe_function_decomposition_completed_non_promoting",
        "source_49zx_loaded": bool(source_49zx.get("verdict")),
        "source_49zz_baseline_loaded": bool(source_49zz.get("verdict")),
        "candidate_rows_selected": len(manifest.get("selected_candidates") or []) > 0,
        "no_feedback_runs_passed": len(manifest.get("no_feedback_runs") or []) > 0
        and all(row.get("status") == "pass" for row in manifest["no_feedback_runs"]),
        "feedback_runs_passed": len(manifest.get("feedback_runs") or []) > 0
        and all(row.get("status") == "pass" for row in manifest["feedback_runs"]),
        "no_local_c_polarity_probe": "local_c_polarity_probe" not in command_text,
        "fixed_split_feedback_enabled": "--appendix-c-split-feedback-enabled" in command_text,
        "matched_rows_classified": len(rows) == len(manifest.get("feedback_runs") or []),
        "v22_unchanged": _sha256(SIM_V22) == EXPECTED_V22_SHA256,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50B holds the existing non-probe split-feedback coupling fixed and tests whether the natural 49ZX "
        "prepare/precondition pool contains a surface that selects a better event-to-C consequence than 49ZZ. "
        f"Observed source split-local rows: {post['source_split_local_rows']} / {post['source_rows']}; "
        f"control split-local rows: {post['control_split_local_rows']} / {post['control_rows']}. "
        f"Source max C delta: {post['source_max_abs_delta_C']:.9g}; control max C delta: {post['control_max_abs_delta_C']:.9g}. "
        "The result remains non-promoting unless split-localization improves over the 49ZZ threshold and controls are rejected or clearly weaker."
    )
    return {
        "schema_name": "P30Step50BEndogenousCouplingSurfaceCandidateSearchSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50B",
        "phase_status": (
            "completed_endogenous_coupling_surface_candidate_search"
            if check_pass == len(checks)
            else "incomplete_endogenous_coupling_surface_candidate_search"
        ),
        "promotion_status": "non_promoting_reduced_support_candidate_search",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50a_summary": _rel(args.source_50a_summary),
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_49zx_summary": _rel(args.source_49zx_summary),
            "source_49zz_summary": _rel(args.source_49zz_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "selected_candidates": manifest.get("selected_candidates") or [],
        "no_feedback_execute_audit": no_feedback_audit,
        "classified_rows": rows,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": (
            "If 50B remains broad/control-competitive, classify it as a failed fixed-coupling naturalization candidate "
            "and move 50C toward natural geometry or coupling-surface design rather than more split-feedback strength tuning."
        ),
        "claim_boundary": {
            "no_local_c_polarity_probe": True,
            "no_post_split_explicit_C_delta_probe": True,
            "fixed_existing_split_feedback_layer_enabled": True,
            "split_feedback_not_counted_as_native_expression": True,
            "native_rc_evidence": False,
            "no_recurrent_polarity_generation_claim": True,
            "no_reproduction_claim": True,
            "no_identity_claim": True,
            "no_abundance_claim": True,
            "no_basin_object_claim": True,
            "no_learning_claim": True,
            "no_collapse_claim": True,
            "no_agency_claim": True,
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50B - Endogenous Coupling Surface Candidate Search",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Overall Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Result",
        "",
        f"- Checks: {summary['check_pass_count']} / {summary['check_total_count']}",
        f"- Source field-delta rows: {post['source_field_delta_rows']} / {post['source_rows']}",
        f"- Control field-delta rows: {post['control_field_delta_rows']} / {post['control_rows']}",
        f"- Source split-local rows: {post['source_split_local_rows']} / {post['source_rows']}",
        f"- Control split-local rows: {post['control_split_local_rows']} / {post['control_rows']}",
        f"- Source max C delta: {post['source_max_abs_delta_C']:.9g}",
        f"- Control max C delta: {post['control_max_abs_delta_C']:.9g}",
        f"- Split-local threshold: {post['baseline']['step50b_split_local_threshold']:.6g}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Boundary",
        "",
        "50B uses fixed existing non-probe split feedback as a reduced-support test. It is not native no-feedback expression.",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    if not args.cuda_devices:
        raise ValueError("--cuda-devices must not be empty")
    out_root = _repo_path(args.out_root)
    manifest_path = out_root / f"{args.artifact_stem}_manifest.json"
    if args.analyze_only:
        manifest = _load_json(manifest_path)
    else:
        if args.allow_overwrite and out_root.exists():
            shutil.rmtree(out_root)
        elif out_root.exists() and any(out_root.iterdir()):
            raise FileExistsError(f"{out_root} is not empty; pass --allow-overwrite")
        out_root.mkdir(parents=True, exist_ok=True)
        contract = _load_json(_repo(args.contract))
        plan = _load_json(_repo(args.plan))
        source_manifest = _load_json(_repo(args.source_49zx_manifest))
        source_runs = {str(row["row_id"]): row for row in source_manifest["prepare_runs"] if row.get("status") == "pass"}
        selected = _select_candidates(source_manifest, args)
        no_feedback_rows = [
            _row_from_candidate(candidate, source_runs, "50b_no_feedback_execute") for candidate in selected
        ]
        feedback_rows = [_row_from_candidate(candidate, source_runs, "50b_feedback_execute") for candidate in selected]
        source_policies = dict(source_manifest["policies"])
        feedback_policies = dict(source_policies)
        feedback_policies.update(
            _write_feedback_policy_wrapper(
                out_root=out_root,
                base_policy_path=_repo(args.base_feedback_policy),
                source_policies=source_policies,
                packet_ids=[str(row["packet_id"]) for row in feedback_rows],
            )
        )
        manifest = {
            "schema_name": "P30Step50BEndogenousCouplingSurfaceCandidateSearchManifest",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "phase_status": "dry_run" if args.dry_run else "runs_pending",
            "intro": INTRO,
            "source_50a_summary": _rel(args.source_50a_summary),
            "source_49zx_manifest": _rel(args.source_49zx_manifest),
            "source_49zz_summary": _rel(args.source_49zz_summary),
            "policies": {
                "no_feedback": source_policies,
                "feedback": feedback_policies,
            },
            "selected_candidates": selected,
            "planned_no_feedback_rows": no_feedback_rows,
            "planned_feedback_rows": feedback_rows,
            "no_feedback_runs": [],
            "feedback_runs": [],
            "claim_boundary": {
                "no_local_c_polarity_probe": True,
                "fixed_existing_split_feedback_layer_enabled": True,
                "split_feedback_not_counted_as_native_expression": True,
            },
        }
        _write_json(manifest_path, manifest)
        start = time.time()
        nf_args = SimpleNamespace(**vars(args))
        nf_args.out_root = out_root / "no_feedback_execute"
        nf_args.artifact_stem = "p30_step50b_no_feedback_execute"
        nf_manifest = {
            "schema_name": "P30Step50BNoFeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "planned_rows": no_feedback_rows,
            "runs": [],
        }
        no_feedback_runs = _run_no_feedback_rows(no_feedback_rows, nf_args, contract, plan, source_policies, nf_manifest)
        manifest["no_feedback_runs"] = sorted(no_feedback_runs, key=lambda row: row["row_id"])
        _write_json(manifest_path, manifest)
        fb_args = SimpleNamespace(**vars(args))
        fb_args.out_root = out_root / "feedback_execute"
        fb_args.artifact_stem = "p30_step50b_feedback_execute"
        fb_manifest = {
            "schema_name": "P30Step50BFeedbackExecuteManifest",
            "schema_version": "1.0.0",
            "planned_rows": feedback_rows,
            "runs": [],
        }
        feedback_runs = _run_feedback_rows(feedback_rows, fb_args, contract, plan, feedback_policies, fb_manifest)
        manifest["feedback_runs"] = sorted(feedback_runs, key=lambda row: row["row_id"])
        manifest["phase_status"] = "dry_run_complete" if args.dry_run else "runs_complete"
        manifest["wall_seconds"] = round(time.time() - start, 3)
        _write_json(manifest_path, manifest)
        if args.dry_run:
            print(json.dumps({"phase_status": "dry_run", "planned_rows": len(selected)}, indent=2))
            return 0

    summary = _summary_from_manifest(manifest, args)
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_summary.md"
    ladder_path = out_root / f"{args.artifact_stem}_classification_ladder.json"
    _write_json(summary_path, summary)
    _write_json(_repo(args.summary_config), summary)
    _write_json(ladder_path, {"schema_name": "P30Step50BClassificationLadder", "classes": CLASSES})
    _write_jsonl(out_root / f"{args.artifact_stem}_classified_rows.jsonl", summary["classified_rows"])
    _write_report(report_path, summary)
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "checks": f"{summary['check_pass_count']}/{summary['check_total_count']}",
                "verdict": summary["verdict"],
                "overall_class": summary["post_result_classification"]["overall_class"],
                "source_split_local_rows": summary["post_result_classification"]["source_split_local_rows"],
                "control_split_local_rows": summary["post_result_classification"]["control_split_local_rows"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if summary["check_pass_count"] == summary["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
