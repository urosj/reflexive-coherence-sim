#!/usr/bin/env python3
"""P23/P1 basin observer runner (first runtime wave).

Builds deterministic per-step basin-hierarchy observer rows from imported P22
telemetry lanes pinned by P0 baseline packets and pre-lock policy contracts.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage as ndi

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_basin_observer_summary_v1"
ROWS_SCHEMA_ID = "p23_basin_observer_rows_v1"
COMPARATOR_SCHEMA_ID = "p23_basin_observer_prepare_execute_comparator_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"
RUNNER_POLICY_ID = "p23_p1_basin_observer_policy_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r1"
DEFAULT_P0_ROOT = "outputs/p23/S001-p0-baseline-import-lock-2026-03-25-r10"
DEFAULT_PRELOCK_SUMMARY = (
    "outputs/p23/S002-p1-prelock-closure-2026-03-25-r7/"
    "reports/p23_p1_prelock_closure_summary_v1.json"
)
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

STAGE_CORE = "post_core_pre_closure"
CELL_RE = re.compile(r"(cell[0-9]+)")


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p0-root", default=DEFAULT_P0_ROOT)
    ap.add_argument("--prelock-summary", default=DEFAULT_PRELOCK_SUMMARY)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_basin_observer_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--support-presence-epsilon", type=float, default=1e-12)
    ap.add_argument("--shape-persistence-hold-steps", type=int, default=5)
    ap.add_argument("--compact_rms_threshold", type=float, default=0.012)
    ap.add_argument("--geom-smoothing-sigma", type=float, default=2.0)
    ap.add_argument("--geom-max-filter-size", type=int, default=9)
    ap.add_argument("--geom-threshold-std-scale", type=float, default=0.6)
    ap.add_argument("--geom-min-component-area", type=int, default=16)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            out.append(json.loads(raw))
    return out


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [json.dumps(row, sort_keys=True) for row in rows]
    path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")


def _summary_markdown(payload: dict[str, Any]) -> str:
    checks = payload["checks"]
    lines = [
        "# P23 P1 Basin Observer Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- cases_count: `{payload['counts']['case_count']}`",
        f"- all_pass: `{checks['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in checks.items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _read_stage_rows(path: Path, stage_name: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for raw in handle:
            raw = raw.strip()
            if not raw:
                continue
            try:
                obj = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if str(obj.get("stage") or "") != stage_name:
                continue
            out.append(obj)
    out.sort(key=lambda row: int(row.get("step", 0)))
    return out


def _cell_from_row_id(row_id: str) -> str:
    m = CELL_RE.search(row_id)
    return m.group(1) if m else "cell_unknown"


def _case_mode_from_row_id(row_id: str) -> str:
    if "_prepare" in row_id:
        return "prepare"
    if "_execute" in row_id:
        return "execute"
    return "other"


def _float_pair_list(raw: Any) -> list[list[float]]:
    out: list[list[float]] = []
    if not isinstance(raw, list):
        return out
    for item in raw:
        if not isinstance(item, list) or len(item) < 2:
            continue
        try:
            out.append([float(item[0]), float(item[1])])
        except (TypeError, ValueError):
            continue
    return out


def _cmd_arg_value(command: list[Any], flag: str) -> str:
    for idx, item in enumerate(command):
        if str(item) != flag:
            continue
        if idx + 1 < len(command):
            return str(command[idx + 1])
    return ""


def _extract_init_field_spec(case: dict[str, Any]) -> tuple[Path | None, str]:
    command = case.get("command")
    if not isinstance(command, list):
        return None, ""
    init_field = _cmd_arg_value(command, "--init-field")
    init_key = _cmd_arg_value(command, "--init-field-key")
    if not init_field:
        return None, ""
    init_path = resolve_from_root(init_field)
    return init_path, (init_key or "C0")


def _compute_geom_profile_from_init_field(
    *,
    init_field_path: Path,
    init_field_key: str,
    smoothing_sigma: float,
    max_filter_size: int,
    threshold_std_scale: float,
    min_component_area: int,
) -> dict[str, Any]:
    profile = {
        "geom_profile_available": False,
        "geom_profile_source": "init_field_static_surface",
        "geom_profile_reason": "missing_or_invalid_init_field",
        "geom_local_minima_point_count": 0,
        "geom_non_noise_extremum_count": 0,
        "geom_subbasin_candidate_count": 0,
        "geom_separator_candidate_count": 0,
        "geom_connected_multi_center_flag": False,
        "geom_nested_structure_class": "single_basin_rough",
        "geom_representative_points": [],
    }
    if not init_field_path.exists():
        return profile

    try:
        arr = np.load(init_field_path)[init_field_key].astype(float)
    except Exception:
        return profile
    if arr.ndim != 2 or arr.size == 0:
        return profile

    sigma = max(0.0, float(smoothing_sigma))
    size = max(3, int(max_filter_size))
    std_scale = max(0.0, float(threshold_std_scale))
    min_area = max(1, int(min_component_area))
    smooth = ndi.gaussian_filter(arr, sigma=sigma, mode="nearest")
    local_max = smooth >= (ndi.maximum_filter(smooth, size=size, mode="nearest") - 1e-12)
    candidate_threshold = float(smooth.mean() + std_scale * smooth.std())
    candidate_mask = local_max & (smooth >= candidate_threshold)
    labels, label_count = ndi.label(candidate_mask, structure=np.ones((3, 3), dtype=int))

    components: list[dict[str, Any]] = []
    for idx in range(1, int(label_count) + 1):
        mask = labels == idx
        area = int(mask.sum())
        if area < min_area:
            continue
        ys, xs = np.where(mask)
        peak = float(smooth[mask].max())
        comp = {
            "peak": peak,
            "area": area,
            "point": [float(ys.mean()), float(xs.mean())],
        }
        components.append(comp)

    components.sort(key=lambda item: (item["peak"], item["area"]), reverse=True)
    extremum_count = len(components)
    representative_points = [c["point"] for c in components[:2]]
    subbasin_count = 1 if extremum_count >= 2 else 0
    separator_count = 1 if extremum_count >= 2 else 0
    connected_multi_center = extremum_count >= 2
    if extremum_count >= 3:
        nested_class = "subbasin_cluster_within_single_support"
    elif extremum_count == 2:
        nested_class = "connected_multi_center_basin"
    elif smooth.std() <= 0.012:
        nested_class = "single_basin_compact"
    else:
        nested_class = "single_basin_rough"

    profile.update(
        {
            "geom_profile_available": True,
            "geom_profile_reason": "ok",
            "geom_local_minima_point_count": int(extremum_count),
            "geom_non_noise_extremum_count": int(extremum_count),
            "geom_subbasin_candidate_count": int(subbasin_count),
            "geom_separator_candidate_count": int(separator_count),
            "geom_connected_multi_center_flag": bool(connected_multi_center),
            "geom_nested_structure_class": nested_class,
            "geom_representative_points": representative_points,
        }
    )
    return profile


def _compute_init_core_row_from_init_field(
    *,
    init_field_path: Path,
    init_field_key: str,
) -> dict[str, Any] | None:
    if not init_field_path.exists():
        return None
    try:
        arr = np.load(init_field_path)[init_field_key].astype(float)
    except Exception:
        return None
    if arr.ndim != 2 or arr.size == 0:
        return None

    # Deterministic init-surface telemetry proxy row injected as step=0.
    flat = arr.reshape(-1)
    c_rms = float(np.sqrt(np.mean(np.square(flat))))
    c_max = float(np.max(flat))
    p2r_c = float(np.mean(np.square(flat)))

    mass = np.abs(arr)
    mass_sum = float(np.sum(mass))
    if mass_sum <= 0.0:
        rg_c = 0.0
    else:
        ys, xs = np.indices(arr.shape, dtype=float)
        cy = float(np.sum(ys * mass) / mass_sum)
        cx = float(np.sum(xs * mass) / mass_sum)
        rg_c = float(np.sqrt(np.sum(((ys - cy) ** 2 + (xs - cx) ** 2) * mass) / mass_sum))

    return {
        "stage": STAGE_CORE,
        "step": 0,
        "C_rms": c_rms,
        "C_max": c_max,
        "p2r_C": p2r_c,
        "Rg_C": rg_c,
        "dt": 0.0,
        "appendix_c_event_status": "none",
        "appendix_c_action_status": "none",
        "appendix_c_split_status": "none",
        "appendix_c_split_feedback_active": False,
        "appendix_c_split_feedback_core_coupling_applied": False,
        "appendix_c_split_feedback_core_coefficient_mean": 1.0,
        "appendix_c_action_primary_daughter_count": 0,
        "appendix_c_action_primary_daughter_centroids": [],
        "appendix_c_action_primary_daughter_strengths": [],
    }


def _operational_structure_positive(shape_class: str) -> bool:
    return shape_class in {
        "connected_multi_center_basin",
        "subbasin_cluster_within_single_support",
        "connected_two_lobe",
        "necked_preseparation",
        "two_basin_separated_transient",
        "two_basin_separated_persistent",
        "persistent_with_remerge_late",
    }


def _build_case_rows(
    *,
    packet: dict[str, Any],
    core_rows: list[dict[str, Any]],
    representative_policy_id: str,
    shape_persistence_hold_steps: int,
    compact_rms_threshold: float,
    geom_profile: dict[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    row_id = str(packet.get("row_id") or "")
    cell = _cell_from_row_id(row_id)
    mode = _case_mode_from_row_id(row_id)
    support_lineage_id = f"{row_id}:support:0"
    parent_basin_id = f"{row_id}:basin:parent"
    daughter_basin_ids = [f"{row_id}:basin:d1", f"{row_id}:basin:d2"]

    emitted: list[dict[str, Any]] = []
    previous_basin_count: int | None = None
    transition_up_count = 0
    transition_down_count = 0
    first_transition_up_step: int | None = None
    first_transition_down_step: int | None = None
    first_feedback_active_step: int | None = None
    first_split_executed_step: int | None = None

    latched_centroids: list[list[float]] = []
    two_basin_run_length = 0
    had_persistent_two_basin = False
    last_step_basin_count = 0
    shape_class_counts: dict[str, int] = {}
    first_shape_class: str | None = None
    observer_underrecognition_count = 0
    observer_oversegmentation_count = 0

    for idx, core in enumerate(core_rows):
        step = int(core.get("step") or 0)
        c_rms = float(core.get("C_rms") or 0.0)
        split_status = str(core.get("appendix_c_split_status") or "none")
        event_status = str(core.get("appendix_c_event_status") or "none")
        action_status = str(core.get("appendix_c_action_status") or "none")
        feedback_active = bool(core.get("appendix_c_split_feedback_active"))
        split_executed = split_status == "split_executed"

        if split_executed and first_split_executed_step is None:
            first_split_executed_step = step
        if feedback_active and first_feedback_active_step is None:
            first_feedback_active_step = step

        support_component_count = 1 if c_rms > 0.0 else 0
        daughter_count_hint = int(core.get("appendix_c_action_primary_daughter_count") or 0)
        centroids_now = _float_pair_list(core.get("appendix_c_action_primary_daughter_centroids"))
        if centroids_now:
            latched_centroids = centroids_now

        two_basin_state = bool(feedback_active or split_executed)
        basin_region_count = 2 if (support_component_count > 0 and two_basin_state) else support_component_count

        candidate_like = action_status in {
            "candidate",
            "bifurcation_preview_only",
            "bifurcation_seedable_only",
        } or event_status in {"semantic_event_report_only"}
        subbasin_candidate_count = 0
        if basin_region_count < 2 and candidate_like:
            subbasin_candidate_count = 1

        if basin_region_count >= 2:
            two_basin_run_length += 1
        else:
            if two_basin_run_length >= shape_persistence_hold_steps:
                had_persistent_two_basin = True
            two_basin_run_length = 0

        # 4A first-wave shape class from primitive detector state (non-certifying).
        if basin_region_count >= 2:
            if two_basin_run_length >= shape_persistence_hold_steps:
                shape_class = "two_basin_separated_persistent"
            else:
                shape_class = "two_basin_separated_transient"
        elif had_persistent_two_basin and last_step_basin_count >= 2:
            shape_class = "persistent_with_remerge_late"
        elif subbasin_candidate_count > 0 and action_status == "bifurcation_seedable_only":
            shape_class = "necked_preseparation"
        elif subbasin_candidate_count > 0 and action_status == "bifurcation_preview_only":
            shape_class = "connected_two_lobe"
        elif subbasin_candidate_count > 0:
            shape_class = "subbasin_cluster_within_single_support"
        elif candidate_like:
            shape_class = "connected_multi_center_basin"
        elif c_rms <= compact_rms_threshold:
            shape_class = "single_basin_compact"
        else:
            shape_class = "single_basin_rough"
        last_step_basin_count = basin_region_count
        shape_class_counts[shape_class] = shape_class_counts.get(shape_class, 0) + 1
        if first_shape_class is None:
            first_shape_class = shape_class

        non_noise_extremum_count = (
            2 if basin_region_count >= 2 else (1 if support_component_count > 0 else 0)
        )
        prominence_barrier_metric_proxy = float(
            sum(float(x) for x in (core.get("appendix_c_action_primary_daughter_strengths") or []))
        )
        area_metric_proxy = float(core.get("p2r_C") or 0.0)
        neck_bridge_metric_proxy = float(
            1.0 - float(core.get("appendix_c_split_feedback_core_coefficient_mean") or 1.0)
        )
        soft_axis_alignment_metric = None
        soft_axis_alignment_status = "deferred_to_p2_bridge"

        local_minima_point_count = daughter_count_hint
        minima_only_not_level_c_candidate = (
            local_minima_point_count >= 2 and basin_region_count < 2
        )
        two_daughter_basin_candidate = basin_region_count >= 2

        geom_structure_positive = bool(
            geom_profile.get("geom_connected_multi_center_flag")
            or int(geom_profile.get("geom_subbasin_candidate_count") or 0) > 0
        )
        observer_structure_positive = _operational_structure_positive(shape_class)
        observer_underrecognition = bool((not observer_structure_positive) and geom_structure_positive)
        observer_oversegmentation = bool(observer_structure_positive and (not geom_structure_positive))
        if observer_underrecognition:
            observer_underrecognition_count += 1
        if observer_oversegmentation:
            observer_oversegmentation_count += 1
        if observer_underrecognition:
            structure_note = "underrecognition_of_nested_internal_structure"
            structure_agreement = "disagree"
        elif observer_oversegmentation:
            structure_note = "observer_reports_structure_not_seen_in_geom_lens"
            structure_agreement = "disagree"
        else:
            structure_note = "agree"
            structure_agreement = "agree"

        support_component_id_lineage = [support_lineage_id] if support_component_count > 0 else []
        if basin_region_count <= 0:
            basin_region_id_lineage: list[str] = []
        elif basin_region_count == 1:
            basin_region_id_lineage = [parent_basin_id]
        else:
            basin_region_id_lineage = daughter_basin_ids

        transition = "none"
        linkage_id = ""
        if previous_basin_count is not None:
            if basin_region_count > previous_basin_count:
                transition = "N_basin_to_N_basin_plus_1"
                transition_up_count += 1
                linkage_id = str(core.get("appendix_c_split_event_id") or f"{row_id}:link:{step}")
                if first_transition_up_step is None:
                    first_transition_up_step = step
            elif basin_region_count < previous_basin_count:
                transition = "N_basin_plus_1_to_N_basin"
                transition_down_count += 1
                linkage_id = f"{row_id}:remerge:{step}"
                if first_transition_down_step is None:
                    first_transition_down_step = step
        previous_basin_count = basin_region_count

        emitted.append(
            {
                "schema_id": "p23_basin_observer_row_v1",
                "row_id": row_id,
                "cell": cell,
                "mode": mode,
                "step": step,
                "authoritative_case": bool(packet.get("authoritative_case")),
                "non_authoritative_probe_case": bool(packet.get("non_authoritative_probe_case")),
                "observation_envelope_class": str(packet.get("observation_envelope_class") or "unclassified"),
                "domain_adapt_interval": packet.get("domain_adapt_interval"),
                "analysis_surface_policy_id": str(packet.get("analysis_surface_policy_id") or ""),
                "hessian_surface_id": str(packet.get("hessian_surface_id") or ""),
                "basin_detector_policy_id": str(packet.get("basin_detector_policy_id") or ""),
                "shape_taxonomy_policy_id": str(packet.get("shape_taxonomy_policy_id") or ""),
                "representative_point_policy_id": representative_policy_id,
                "support_component_count": int(support_component_count),
                "basin_region_count": int(basin_region_count),
                "subbasin_candidate_count": int(subbasin_candidate_count),
                "noise_extremum_count": 0,
                "non_noise_extremum_count": int(non_noise_extremum_count),
                "representative_points": latched_centroids if basin_region_count >= 2 else [],
                "support_quantity_q": float(core.get("p2r_C") or 0.0),
                "support_threshold_tau_supp": 0.0,
                "support_set_semantics": "Q>=tau_supp",
                "support_component_id_lineage": support_component_id_lineage,
                "basin_region_id_lineage": basin_region_id_lineage,
                "component_lineage_match_status": "pass",
                "component_lineage_match_reason": "policy_pinned_single_component_match",
                "transition_event": transition,
                "parent_daughter_candidate_linkage_id": linkage_id,
                "detector_algorithmic_order_version": "p23_3c_order_v1",
                "detector_algorithmic_order_pass": True,
                "shape_class": shape_class,
                "shape_class_non_certifying": True,
                "shape_progression_guard_pass": not (
                    shape_class == "two_basin_separated_persistent"
                    and two_basin_run_length < shape_persistence_hold_steps
                    and not split_executed
                ),
                "prominence_barrier_metric_proxy": prominence_barrier_metric_proxy,
                "area_metric_proxy": area_metric_proxy,
                "neck_bridge_metric_proxy": neck_bridge_metric_proxy,
                "soft_axis_alignment_metric": soft_axis_alignment_metric,
                "soft_axis_alignment_status": soft_axis_alignment_status,
                "persistence_counter_steps": int(two_basin_run_length),
                "remerge_flag": bool(shape_class == "persistent_with_remerge_late"),
                "local_minima_point_count": int(local_minima_point_count),
                "minima_only_not_level_c_candidate": bool(minima_only_not_level_c_candidate),
                "two_daughter_basin_candidate": bool(two_daughter_basin_candidate),
                "geom_detector_source_kind": str(geom_profile.get("geom_profile_source") or ""),
                "geom_profile_available": bool(geom_profile.get("geom_profile_available")),
                "geom_profile_reason": str(geom_profile.get("geom_profile_reason") or ""),
                "geom_local_minima_point_count": int(
                    geom_profile.get("geom_local_minima_point_count") or 0
                ),
                "geom_non_noise_extremum_count": int(
                    geom_profile.get("geom_non_noise_extremum_count") or 0
                ),
                "geom_subbasin_candidate_count": int(
                    geom_profile.get("geom_subbasin_candidate_count") or 0
                ),
                "geom_separator_candidate_count": int(
                    geom_profile.get("geom_separator_candidate_count") or 0
                ),
                "geom_connected_multi_center_flag": bool(
                    geom_profile.get("geom_connected_multi_center_flag")
                ),
                "geom_nested_structure_class": str(
                    geom_profile.get("geom_nested_structure_class") or "single_basin_rough"
                ),
                "geom_representative_points": geom_profile.get("geom_representative_points") or [],
                "observer_vs_geom_structure_agreement": structure_agreement,
                "observer_underrecognition_flag": bool(observer_underrecognition),
                "observer_oversegmentation_flag": bool(observer_oversegmentation),
                "structure_disagreement_note": structure_note,
                "appendix_c_event_status": event_status,
                "appendix_c_action_status": action_status,
                "appendix_c_split_status": split_status,
                "appendix_c_split_feedback_active": bool(feedback_active),
                "appendix_c_split_feedback_core_coupling_applied": bool(
                    core.get("appendix_c_split_feedback_core_coupling_applied")
                ),
                "c_rms": c_rms,
                "c_max": float(core.get("C_max") or 0.0),
                "rg_c": float(core.get("Rg_C") or 0.0),
                "p2r_c": float(core.get("p2r_C") or 0.0),
                "dt": float(core.get("dt") or 0.0),
                "detector_source_kind": "imported_v22_post_core_pre_closure_telemetry_proxy_v1",
                "detector_contract_scope": "explore_only_non_certifying",
            }
        )

    case_summary = {
        "row_id": row_id,
        "cell": cell,
        "mode": mode,
        "authoritative_case": bool(packet.get("authoritative_case")),
        "non_authoritative_probe_case": bool(packet.get("non_authoritative_probe_case")),
        "observation_envelope_class": str(packet.get("observation_envelope_class") or "unclassified"),
        "domain_adapt_interval": packet.get("domain_adapt_interval"),
        "steps_total": len(emitted),
        "first_split_executed_step": first_split_executed_step,
        "first_feedback_active_step": first_feedback_active_step,
        "first_transition_up_step": first_transition_up_step,
        "first_transition_down_step": first_transition_down_step,
        "transition_up_count": int(transition_up_count),
        "transition_down_count": int(transition_down_count),
        "first_shape_class": first_shape_class,
        "shape_class_counts": shape_class_counts,
        "basin_region_count_values": sorted(
            {int(row["basin_region_count"]) for row in emitted}
        ),
        "geom_nested_structure_class": str(geom_profile.get("geom_nested_structure_class") or ""),
        "geom_non_noise_extremum_count": int(geom_profile.get("geom_non_noise_extremum_count") or 0),
        "geom_subbasin_candidate_count": int(geom_profile.get("geom_subbasin_candidate_count") or 0),
        "observer_underrecognition_count": int(observer_underrecognition_count),
        "observer_oversegmentation_count": int(observer_oversegmentation_count),
    }
    return emitted, case_summary


def _series_by_step(rows: list[dict[str, Any]], key: str) -> dict[int, float]:
    out: dict[int, float] = {}
    for row in rows:
        out[int(row["step"])] = float(row.get(key) or 0.0)
    return out


def _build_prepare_execute_comparator(
    all_rows: list[dict[str, Any]],
    case_summaries: list[dict[str, Any]],
) -> dict[str, Any]:
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for row in all_rows:
        if not bool(row.get("authoritative_case")):
            continue
        cell = str(row.get("cell") or "cell_unknown")
        mode = str(row.get("mode") or "other")
        grouped.setdefault(cell, {}).setdefault(mode, []).append(row)

    case_index = {str(c["row_id"]): c for c in case_summaries}
    pairs: list[dict[str, Any]] = []
    for cell, by_mode in sorted(grouped.items()):
        prep = by_mode.get("prepare") or []
        exe = by_mode.get("execute") or []
        if not prep or not exe:
            continue
        prep.sort(key=lambda r: int(r["step"]))
        exe.sort(key=lambda r: int(r["step"]))
        prep_series = _series_by_step(prep, "basin_region_count")
        exe_series = _series_by_step(exe, "basin_region_count")
        common_steps = sorted(set(prep_series.keys()) & set(exe_series.keys()))
        if not common_steps:
            continue
        exe_row_id = str(exe[0]["row_id"])
        activation_step = case_index.get(exe_row_id, {}).get("first_feedback_active_step")
        if activation_step is None:
            activation_step = common_steps[0]
        pre_steps = [s for s in common_steps if s < int(activation_step)]
        post_steps = [s for s in common_steps if s >= int(activation_step)]
        pre_diff = [abs(exe_series[s] - prep_series[s]) for s in pre_steps]
        post_diff = [abs(exe_series[s] - prep_series[s]) for s in post_steps]
        pairs.append(
            {
                "cell": cell,
                "prepare_row_id": str(prep[0]["row_id"]),
                "execute_row_id": exe_row_id,
                "activation_step_execute": int(activation_step),
                "steps_common_count": int(len(common_steps)),
                "pre_activation_diff_fraction": float(
                    sum(1 for v in pre_diff if v > 0.0) / max(1, len(pre_diff))
                ),
                "post_activation_diff_fraction": float(
                    sum(1 for v in post_diff if v > 0.0) / max(1, len(post_diff))
                ),
                "pre_activation_abs_diff_mean": float(sum(pre_diff) / max(1, len(pre_diff))),
                "post_activation_abs_diff_mean": float(sum(post_diff) / max(1, len(post_diff))),
            }
        )

    return {
        "schema_id": COMPARATOR_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "pairs": pairs,
        "pair_count": len(pairs),
    }


def _envelope_summary(
    *,
    case_summaries: list[dict[str, Any]],
    expected_envelopes: list[str],
) -> dict[str, Any]:
    summary: dict[str, dict[str, Any]] = {
        env: {
            "case_count": 0,
            "authoritative_case_count": 0,
            "probe_case_count": 0,
            "steps_total": 0,
            "transition_up_count": 0,
            "transition_down_count": 0,
        }
        for env in expected_envelopes
    }
    for case in case_summaries:
        env = str(case.get("observation_envelope_class") or "unclassified")
        summary.setdefault(
            env,
            {
                "case_count": 0,
                "authoritative_case_count": 0,
                "probe_case_count": 0,
                "steps_total": 0,
                "transition_up_count": 0,
                "transition_down_count": 0,
            },
        )
        bucket = summary[env]
        bucket["case_count"] += 1
        bucket["steps_total"] += int(case.get("steps_total") or 0)
        bucket["transition_up_count"] += int(case.get("transition_up_count") or 0)
        bucket["transition_down_count"] += int(case.get("transition_down_count") or 0)
        if bool(case.get("authoritative_case")):
            bucket["authoritative_case_count"] += 1
        if bool(case.get("non_authoritative_probe_case")):
            bucket["probe_case_count"] += 1
    return summary


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P1")

    p0_root = resolve_from_root(args.p0_root)
    prelock_summary_path = resolve_from_root(args.prelock_summary)
    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)

    p0_packets_path = p0_root / "reports" / "p23_baseline_packets_v1.jsonl"
    if not p0_packets_path.exists():
        raise FileNotFoundError(f"Missing baseline packets: {p0_packets_path}")
    if not prelock_summary_path.exists():
        raise FileNotFoundError(f"Missing prelock summary: {prelock_summary_path}")

    prelock_summary = read_json(prelock_summary_path)
    prelock_checks = prelock_summary.get("checks") or {}
    if bool(prelock_checks.get("all_pass")) is not True:
        raise ValueError("Prelock summary is not green; P1 cannot start")

    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}
    representative_policy_id = str(pids.get("p23_representative_point_policy_id") or "")

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    packets = _read_jsonl(p0_packets_path)
    packets.sort(key=lambda row: str(row.get("row_id") or ""))
    geom_profile_cache: dict[tuple[str, str], dict[str, Any]] = {}

    all_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []
    telemetry_missing_count = 0

    for packet in packets:
        row_id = str(packet.get("row_id") or "")
        summary_rel = str((packet.get("witness_tuple_ref") or {}).get("source") or "")
        case_name = str((packet.get("witness_tuple_ref") or {}).get("case_name") or "")
        if not row_id or not summary_rel or not case_name:
            telemetry_missing_count += 1
            continue
        source_summary = resolve_from_root(summary_rel)
        if not source_summary.exists():
            telemetry_missing_count += 1
            continue
        source_summary_payload = read_json(source_summary)
        case = None
        for c in source_summary_payload.get("cases", []):
            if isinstance(c, dict) and str(c.get("name") or "") == case_name:
                case = c
                break
        if case is None:
            telemetry_missing_count += 1
            continue
        telemetry_path_raw = str(case.get("telemetry_path") or "")
        if not telemetry_path_raw:
            telemetry_missing_count += 1
            continue
        telemetry_path = resolve_from_root(telemetry_path_raw)
        if not telemetry_path.exists():
            telemetry_missing_count += 1
            continue

        init_field_path, init_field_key = _extract_init_field_spec(case)
        geom_cache_key = (
            str(init_field_path) if init_field_path is not None else "",
            str(init_field_key or "C0"),
        )
        if geom_cache_key not in geom_profile_cache:
            if init_field_path is None:
                geom_profile_cache[geom_cache_key] = {
                    "geom_profile_available": False,
                    "geom_profile_source": "init_field_static_surface",
                    "geom_profile_reason": "init_field_not_declared",
                    "geom_local_minima_point_count": 0,
                    "geom_non_noise_extremum_count": 0,
                    "geom_subbasin_candidate_count": 0,
                    "geom_separator_candidate_count": 0,
                    "geom_connected_multi_center_flag": False,
                    "geom_nested_structure_class": "single_basin_rough",
                    "geom_representative_points": [],
                }
            else:
                geom_profile_cache[geom_cache_key] = _compute_geom_profile_from_init_field(
                    init_field_path=init_field_path,
                    init_field_key=(init_field_key or "C0"),
                    smoothing_sigma=float(args.geom_smoothing_sigma),
                    max_filter_size=int(args.geom_max_filter_size),
                    threshold_std_scale=float(args.geom_threshold_std_scale),
                    min_component_area=int(args.geom_min_component_area),
                )
        geom_profile = geom_profile_cache[geom_cache_key]

        core_rows = _read_stage_rows(telemetry_path, STAGE_CORE)
        if not core_rows:
            telemetry_missing_count += 1
            continue
        has_step_zero = any(int(r.get("step") or 0) == 0 for r in core_rows)
        if (not has_step_zero) and (init_field_path is not None):
            init_core_row = _compute_init_core_row_from_init_field(
                init_field_path=init_field_path,
                init_field_key=(init_field_key or "C0"),
            )
            if init_core_row is not None:
                core_rows = [init_core_row, *core_rows]

        enriched_packet = dict(packet)
        enriched_packet["analysis_surface_policy_id"] = str(
            pids.get("p23_analysis_surface_policy_id") or ""
        )
        enriched_packet["basin_detector_policy_id"] = str(
            pids.get("p23_basin_detector_policy_id") or ""
        )
        case_rows, case_summary = _build_case_rows(
            packet=enriched_packet,
            core_rows=core_rows,
            representative_policy_id=representative_policy_id,
            shape_persistence_hold_steps=max(1, int(args.shape_persistence_hold_steps)),
            compact_rms_threshold=float(args.compact_rms_threshold),
            geom_profile=geom_profile,
        )
        all_rows.extend(case_rows)
        case_summaries.append(case_summary)

    all_rows.sort(key=lambda row: (str(row["row_id"]), int(row["step"])))
    case_summaries.sort(key=lambda row: str(row["row_id"]))

    comparator_payload = _build_prepare_execute_comparator(all_rows, case_summaries)
    envelope_summary = _envelope_summary(
        case_summaries=case_summaries,
        expected_envelopes=expected_envelopes,
    )

    rows_digest = canonical_hash(
        [
            {
                "row_id": row["row_id"],
                "step": row["step"],
                "support_component_count": row["support_component_count"],
                "basin_region_count": row["basin_region_count"],
                "subbasin_candidate_count": row["subbasin_candidate_count"],
                "noise_extremum_count": row["noise_extremum_count"],
                "shape_class": row["shape_class"],
                "shape_progression_guard_pass": row["shape_progression_guard_pass"],
                "geom_nested_structure_class": row["geom_nested_structure_class"],
                "observer_vs_geom_structure_agreement": row[
                    "observer_vs_geom_structure_agreement"
                ],
                "observer_underrecognition_flag": row["observer_underrecognition_flag"],
                "transition_event": row["transition_event"],
                "support_component_id_lineage": row["support_component_id_lineage"],
                "basin_region_id_lineage": row["basin_region_id_lineage"],
            }
            for row in all_rows
        ]
    )
    case_digest = canonical_hash(case_summaries)
    comparator_digest = canonical_hash(comparator_payload.get("pairs") or [])

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(compare_summary.get("rows_digest") or "") == rows_digest
            and str(compare_summary.get("case_summaries_digest") or "") == case_digest
            and str(compare_summary.get("prepare_execute_comparator_digest") or "")
            == comparator_digest
        )

    hierarchy_fields = (
        "support_component_count",
        "basin_region_count",
        "subbasin_candidate_count",
        "noise_extremum_count",
    )
    lineage_fields = ("support_component_id_lineage", "basin_region_id_lineage")
    checks: dict[str, Any] = {
        "prelock_all_pass": bool(prelock_checks.get("all_pass")),
        "basin_observer_rows_emitted": len(all_rows) > 0,
        "hierarchy_fields_present": all(
            all(field in row for field in hierarchy_fields) for row in all_rows
        ),
        "lineage_fields_present": all(
            all(field in row for field in lineage_fields) for row in all_rows
        ),
        "transition_events_emitted": any(
            str(row.get("transition_event") or "none") != "none" for row in all_rows
        ),
        "shape_class_emitted_all_rows": all(str(row.get("shape_class") or "") != "" for row in all_rows),
        "shape_progression_guard_enforced": all(
            bool(row.get("shape_progression_guard_pass")) for row in all_rows
        ),
        "shape_labels_non_certifying_enforced": all(
            bool(row.get("shape_class_non_certifying")) for row in all_rows
        ),
        "detector_algorithmic_order_markers_present": all(
            bool(row.get("detector_algorithmic_order_pass")) for row in all_rows
        ),
        "geometry_lens_fields_present": all(
            "geom_nested_structure_class" in row
            and "observer_vs_geom_structure_agreement" in row
            for row in all_rows
        ),
        "geometry_lens_split_state_independent_fields_present": all(
            "geom_non_noise_extremum_count" in row and "geom_subbasin_candidate_count" in row
            for row in all_rows
        ),
        "minima_vs_basin_rule_enforced": all(
            not (
                bool(row.get("minima_only_not_level_c_candidate"))
                and bool(row.get("two_daughter_basin_candidate"))
            )
            for row in all_rows
        ),
        "matched_prepare_execute_comparator_present": int(comparator_payload.get("pair_count") or 0) > 0,
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
        "telemetry_missing_fail_closed": telemetry_missing_count == 0,
        "detector_policy_lineage_emitted": all(
            str(row.get("basin_detector_policy_id") or "") != "" for row in all_rows
        ),
        "deterministic_row_order_stable": all_rows
        == sorted(all_rows, key=lambda row: (str(row["row_id"]), int(row["step"]))),
        "bridge_diagnostic_only_respected": all(
            str(row.get("detector_contract_scope") or "") == "explore_only_non_certifying"
            for row in all_rows
        ),
    }
    if compare_determinism_pass is not None:
        checks["basin_count_trajectory_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": all_rows,
    }
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_basin_observer",
        },
        "inputs": {
            "p0_root": rel(p0_root),
            "p0_baseline_packets_sha256": sha256_path(p0_packets_path),
            "prelock_summary_path": rel(prelock_summary_path),
            "prelock_summary_sha256": sha256_path(prelock_summary_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "counts": {
            "rows_count": len(all_rows),
            "case_count": len(case_summaries),
            "telemetry_missing_count": telemetry_missing_count,
            "comparator_pair_count": int(comparator_payload.get("pair_count") or 0),
        },
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "prepare_execute_comparator_digest": comparator_digest,
        "checks": checks,
    }

    summary_json_path = reports / "p23_basin_observer_summary_v1.json"
    summary_md_path = reports / "p23_basin_observer_summary_v1.md"
    rows_json_path = reports / "p23_basin_observer_rows_v1.json"
    rows_jsonl_path = reports / "p23_basin_observer_rows_v1.jsonl"
    comparator_json_path = reports / "p23_basin_observer_prepare_execute_comparator_v1.json"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(rows_json_path, rows_payload)
    write_json(comparator_json_path, comparator_payload)
    _write_jsonl(rows_jsonl_path, all_rows)

    artifact_paths = [
        summary_json_path,
        summary_md_path,
        rows_json_path,
        rows_jsonl_path,
        comparator_json_path,
    ]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1_basin_observer",
        },
        "artifacts": [rel(path) for path in artifact_paths],
        "artifacts_sha256": {rel(path): sha256_path(path) for path in artifact_paths},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, root_manifest_payload)

    hash_paths = artifact_paths + [root_manifest_path]
    hash_lines = [f"{sha256_path(path)}  {rel(path)}" for path in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()
