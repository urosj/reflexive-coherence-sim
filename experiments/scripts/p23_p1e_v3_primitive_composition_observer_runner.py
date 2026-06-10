#!/usr/bin/env python3
"""P23/P1e-v3 primitive-composition observer runner.

Builds per-step primitive-composition rows with direct surface/mask geometry when
available, and explicit provenance-tagged fallback when not.

Inputs:
- P0 baseline packets (for case telemetry/init-field provenance)
- P1 basin observer rows
- P1d taxonomy rows (for agreement diagnostics)

This is explore-only, non-certifying, and non-overriding.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage as ndi

from p23_lib import (
    canonical_hash,
    ensure_output_root,
    extract_flag_value,
    now_utc_iso,
    read_json,
    rel,
    resolve_from_root,
    sha256_path,
    write_json,
    write_jsonl,
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_primitive_composition_observer_v3_summary_v1"
ROWS_SCHEMA_ID = "p23_primitive_composition_observer_v3_rows_v1"
RUNNER_POLICY_ID = "p23_p1e_v3_primitive_composition_observer_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S211-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P0_ROOT = "outputs/p23/S203-p0-baseline-import-lock-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1_ROOT = "outputs/p23/S204-p1-basin-observer-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1D_ROOT = "outputs/p23/S207-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_ELEMENT_STATUS = {"none", "candidate", "present"}
VALID_REL_STATUS = {"none", "candidate", "present", "complete"}
VALID_COMPARE_STATUS = {"agreement", "under_description", "over_description", "disagree", "unknown"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p0-root", default=DEFAULT_P0_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p1d-root", default=DEFAULT_P1D_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument("--compare-summary-path", default="")
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1/P1d summaries are non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")

    # Stage-1: ridge wall + enclosing ring
    ap.add_argument("--ridge-gaussian-sigma", type=float, default=2.0)
    ap.add_argument("--ridge-quantile", type=float, default=0.90)
    ap.add_argument("--min-ridge-area", type=int, default=24)
    ap.add_argument("--min-ring-hole-area", type=int, default=48)

    # Stage-2: valley channel + junction node
    ap.add_argument("--channel-quantile", type=float, default=0.35)
    ap.add_argument("--min-channel-area", type=int, default=16)
    ap.add_argument("--junction-neighbor-threshold", type=int, default=3)
    ap.add_argument("--min-junction-area", type=int, default=3)

    # Stage-3: saddle pass
    ap.add_argument("--saddle-grad-quantile", type=float, default=0.30)
    ap.add_argument("--min-saddle-area", type=int, default=4)

    # Core extraction
    ap.add_argument("--core-max-filter-size", type=int, default=9)
    ap.add_argument("--core-threshold-std-scale", type=float, default=0.35)
    ap.add_argument("--min-core-area", type=int, default=4)

    # Plateau primitive (flat support with internal centers)
    ap.add_argument("--plateau-grad-quantile", type=float, default=0.18)
    ap.add_argument("--min-plateau-area", type=int, default=64)

    # Support mask fallback when M not available
    ap.add_argument("--support-quantile", type=float, default=0.40)
    ap.add_argument("--valley-core-persistence-horizon", type=int, default=6)
    ap.add_argument("--valley-bridge-base-horizon", type=int, default=2)
    ap.add_argument("--valley-bridge-min-consecutive-geometry", type=int, default=2)
    ap.add_argument("--valley-bridge-extension-min-consecutive", type=int, default=4)
    ap.add_argument("--valley-bridge-max-count-jump", type=int, default=1)
    ap.add_argument("--separation-max-relation-edge-count", type=int, default=2)

    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1e-v3 Primitive-Composition Observer Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- case_count: `{payload['counts']['case_count']}`",
        f"- all_pass: `{payload['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in payload["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _rows_index(rows: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        out[(str(row.get("row_id") or ""), int(row.get("step") or 0))] = row
    return out


def _load_rows_payload(path: Path, key: str) -> list[dict[str, Any]]:
    payload = read_json(path)
    rows = payload.get(key)
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Rows payload missing or empty: {path}")
    return rows


def _point_list(raw: Any) -> list[list[float]]:
    if not isinstance(raw, list):
        return []
    out: list[list[float]] = []
    for item in raw:
        if not isinstance(item, list) or len(item) < 2:
            continue
        try:
            out.append([float(item[0]), float(item[1])])
        except (TypeError, ValueError):
            continue
    return out


def _array2d(raw: Any) -> np.ndarray | None:
    if raw is None:
        return None
    if not isinstance(raw, list):
        return None
    try:
        arr = np.asarray(raw, dtype=float)
    except Exception:
        return None
    if arr.ndim != 2 or arr.size == 0:
        return None
    return arr


def _bool_mask(arr: np.ndarray | None) -> np.ndarray | None:
    if arr is None:
        return None
    out = np.asarray(arr > 0.0, dtype=bool)
    if out.ndim != 2 or out.size == 0:
        return None
    return out


def _centroid_from_mask(mask: np.ndarray) -> list[float]:
    ys, xs = np.where(mask)
    if ys.size == 0:
        return []
    return [float(np.mean(ys)), float(np.mean(xs))]


def _sorted_components(mask: np.ndarray, min_area: int) -> list[dict[str, Any]]:
    labels, nlab = ndi.label(mask, structure=np.ones((3, 3), dtype=int))
    out: list[dict[str, Any]] = []
    for idx in range(1, int(nlab) + 1):
        comp = labels == idx
        area = int(comp.sum())
        if area < int(min_area):
            continue
        out.append({"mask": comp, "area": area, "centroid": _centroid_from_mask(comp)})
    out.sort(key=lambda c: (int(c["area"]), c["centroid"]), reverse=True)
    return out


def _hash_mask(mask: np.ndarray | None) -> str:
    if mask is None:
        return ""
    h = hashlib.sha256()
    h.update(f"{mask.shape[0]}x{mask.shape[1]}:".encode("utf-8"))
    h.update(mask.astype(np.uint8).tobytes())
    return h.hexdigest()


def _support_mask_from_surface(c_smooth: np.ndarray, m_field: np.ndarray | None, support_quantile: float) -> np.ndarray:
    if m_field is not None and m_field.shape == c_smooth.shape:
        m = m_field > 0.0
        if int(np.sum(m)) > 0:
            return m
    vals = c_smooth.reshape(-1)
    q = float(np.quantile(vals, np.clip(float(support_quantile), 0.0, 1.0)))
    m = c_smooth >= q
    if int(np.sum(m)) <= 0:
        return np.ones_like(c_smooth, dtype=bool)
    return m


def _detect_from_surface(
    *,
    c_field: np.ndarray,
    m_field: np.ndarray | None,
    p1_row: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, Any]:
    smooth = ndi.gaussian_filter(c_field.astype(float), sigma=float(args.ridge_gaussian_sigma))
    support = _support_mask_from_surface(smooth, m_field, float(args.support_quantile))

    # Stage 0: basin/subbasin cores from local extrema
    local_max = smooth == ndi.maximum_filter(smooth, size=max(3, int(args.core_max_filter_size)), mode="nearest")
    svals = smooth[support]
    mu = float(np.mean(svals)) if svals.size > 0 else float(np.mean(smooth))
    sd = float(np.std(svals)) if svals.size > 0 else float(np.std(smooth))
    th = mu + float(args.core_threshold_std_scale) * sd
    core_candidate = local_max & support & (smooth >= th)
    core_components = _sorted_components(core_candidate, int(args.min_core_area))

    core_points: list[list[float]] = []
    for comp in core_components:
        core_points.append(comp["centroid"])
    if not core_points:
        # deterministic fallback to global peak
        yi, xi = np.unravel_index(int(np.argmax(smooth)), smooth.shape)
        core_points = [[float(yi), float(xi)]]

    basin_core_count = int(len(core_points))

    # gradients
    dcy, dcx = np.gradient(smooth)
    grad = np.hypot(dcx, dcy)
    gvals = grad[support]
    if gvals.size == 0:
        gvals = grad.reshape(-1)

    # Plateau primitive: flat support region that can host multiple centers.
    plateau_thr = float(np.quantile(gvals, np.clip(float(args.plateau_grad_quantile), 0.0, 1.0)))
    plateau_mask = support & (grad <= plateau_thr)
    plateau_components = _sorted_components(plateau_mask, int(args.min_plateau_area))
    plateau_count = int(len(plateau_components))
    plateau_points = [c["centroid"] for c in plateau_components]
    plateau_area = int(sum(int(c["area"]) for c in plateau_components))

    plateau_union = np.zeros_like(support, dtype=bool)
    for comp in plateau_components:
        plateau_union |= np.asarray(comp["mask"], dtype=bool)

    plateau_center_count = 0
    for p in core_points:
        yy = int(round(float(p[0])))
        xx = int(round(float(p[1])))
        if 0 <= yy < plateau_union.shape[0] and 0 <= xx < plateau_union.shape[1] and bool(plateau_union[yy, xx]):
            plateau_center_count += 1
    p1_non_noise_extrema = int(p1_row.get("non_noise_extremum_count") or 0)
    if plateau_count > 0:
        plateau_center_count = int(max(plateau_center_count, p1_non_noise_extrema))

    if plateau_area > 0 and np.any(plateau_union):
        plateau_grad_mean = float(np.mean(grad[plateau_union]))
        denom = plateau_thr if plateau_thr > 1e-12 else 1e-12
        plateau_flatness_score = float(np.clip(1.0 - (plateau_grad_mean / denom), 0.0, 1.0))
    else:
        plateau_flatness_score = 0.0
    plateau_contains_multiple_basins = bool(plateau_count > 0 and plateau_center_count >= 2)

    # Stage 1: ridge wall + enclosing ring
    ridge_thr = float(np.quantile(gvals, np.clip(float(args.ridge_quantile), 0.0, 1.0)))
    ridge_mask = support & (grad >= ridge_thr)
    ridge_components = _sorted_components(ridge_mask, int(args.min_ridge_area))
    ridge_wall_count = int(len(ridge_components))
    ridge_wall_points = [c["centroid"] for c in ridge_components]

    enclosing_ring_count = 0
    enclosing_ring_points: list[list[float]] = []
    for comp in ridge_components:
        cmask = comp["mask"]
        filled = ndi.binary_fill_holes(cmask)
        hole = filled & (~cmask)
        if int(np.sum(hole)) < int(args.min_ring_hole_area):
            continue
        # ring accepted if any core lies in the enclosed hole
        core_inside = False
        for p in core_points:
            yy = int(round(float(p[0])))
            xx = int(round(float(p[1])))
            if 0 <= yy < hole.shape[0] and 0 <= xx < hole.shape[1] and bool(hole[yy, xx]):
                core_inside = True
                break
        if core_inside:
            enclosing_ring_count += 1
            enclosing_ring_points.append(comp["centroid"])

    # Stage 2: valley channel + junction node
    channel_thr = float(np.quantile(gvals, np.clip(float(args.channel_quantile), 0.0, 1.0)))
    valley_mask = support & (grad <= channel_thr)
    valley_components = _sorted_components(valley_mask, int(args.min_channel_area))

    valley_channel_count = int(len(valley_components))
    valley_channel_points: list[list[float]] = [c["centroid"] for c in valley_components]
    valley_core_link_count = 0
    valley_core_link_points: list[list[float]] = []
    if len(core_points) >= 2:
        for comp in valley_components:
            cmask = comp["mask"]
            touched = 0
            for p in core_points[: min(6, len(core_points))]:
                yy = int(round(float(p[0])))
                xx = int(round(float(p[1])))
                y0 = max(0, yy - 1)
                y1 = min(cmask.shape[0], yy + 2)
                x0 = max(0, xx - 1)
                x1 = min(cmask.shape[1], xx + 2)
                if bool(np.any(cmask[y0:y1, x0:x1])):
                    touched += 1
            if touched >= 2:
                valley_core_link_count += 1
                valley_core_link_points.append(comp["centroid"])

    kernel = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=int)
    neigh = ndi.convolve(valley_mask.astype(int), kernel, mode="constant", cval=0)
    junction_mask = valley_mask & (neigh >= int(args.junction_neighbor_threshold))
    junction_components = _sorted_components(junction_mask, int(args.min_junction_area))
    junction_node_count = int(len(junction_components))
    junction_node_points = [c["centroid"] for c in junction_components]

    # Stage 3: saddle pass
    dyy, dyx = np.gradient(dcy)
    dxy, dxx = np.gradient(dcx)
    det_h = dxx * dyy - dxy * dyx
    g_small_thr = float(np.quantile(gvals, np.clip(float(args.saddle_grad_quantile), 0.0, 1.0)))
    saddle_mask = support & (det_h < 0.0) & (grad <= g_small_thr)
    saddle_components = _sorted_components(saddle_mask, int(args.min_saddle_area))
    saddle_pass_count = int(len(saddle_components))
    saddle_pass_points = [c["centroid"] for c in saddle_components]

    # subbasin cores from ring/enclosure evidence first
    if enclosing_ring_count > 0 and basin_core_count >= 2:
        subbasin_core_count = int(min(max(1, enclosing_ring_count), basin_core_count - 1))
    else:
        subbasin_core_count = int(max(0, basin_core_count - 1 if basin_core_count >= 3 else 0))
    subbasin_core_points = core_points[1 : 1 + subbasin_core_count]

    # relation logic (geometry-native, with p1 guard for complete separation)
    rel_encloses = "none"
    if enclosing_ring_count > 0 and subbasin_core_count > 0:
        rel_encloses = "present"
    elif enclosing_ring_count > 0 and basin_core_count >= 2:
        rel_encloses = "candidate"

    rel_connects = "none"
    if valley_core_link_count > 0:
        rel_connects = "present"
    elif valley_channel_count > 0:
        rel_connects = "candidate"

    rel_separates = "none"
    p1_basin_region_count = int(p1_row.get("basin_region_count") or 0)
    if ridge_wall_count > 0:
        # Direct rows frequently collapse core multiplicity after step0; keep ridge-based
        # candidate separation and only admit complete separation via P1 partition evidence.
        rel_separates = "complete" if p1_basin_region_count >= 2 else "candidate"

    rel_routes = "none"
    if junction_node_count > 0 and valley_core_link_count > 0:
        rel_routes = "present"
    elif (junction_node_count > 0 and valley_channel_count > 0) or (basin_core_count >= 3 and valley_channel_count > 0):
        rel_routes = "candidate"

    rel_plateau_supports = "none"
    if plateau_contains_multiple_basins:
        rel_plateau_supports = "present"
    elif plateau_count > 0 and plateau_center_count >= 1:
        rel_plateau_supports = "candidate"
    plateau_encloses_substructure = bool(plateau_count > 0 and (subbasin_core_count > 0 or enclosing_ring_count > 0))
    plateau_separator_absent_flag = bool(plateau_count > 0 and rel_separates != "complete")

    rel_edge_count = sum(
        1
        for v in (rel_encloses, rel_connects, rel_separates, rel_routes, rel_plateau_supports)
        if v in {"present", "complete"}
    )

    return {
        "primitive_detection_mode": "direct_surface_step",
        "primitive_detection_fallback": False,
        "primitive_surface_available": True,
        "primitive_support_mask_digest": _hash_mask(support),
        "primitive_plateau_mask_digest": _hash_mask(plateau_union if plateau_count > 0 else None),
        "primitive_ridge_mask_digest": _hash_mask(ridge_mask),
        "primitive_channel_mask_digest": _hash_mask(valley_mask),
        "primitive_saddle_mask_digest": _hash_mask(saddle_mask),
        "primitive_junction_mask_digest": _hash_mask(junction_mask),
        "primitive_basin_core_count": int(basin_core_count),
        "primitive_subbasin_core_count": int(subbasin_core_count),
        "primitive_plateau_count": int(plateau_count),
        "primitive_plateau_area": int(plateau_area),
        "primitive_plateau_center_count": int(plateau_center_count),
        "plateau_contains_multiple_basins_flag": bool(plateau_contains_multiple_basins),
        "plateau_gradient_flatness_score": float(plateau_flatness_score),
        "primitive_ridge_wall_count": int(ridge_wall_count),
        "primitive_valley_channel_count": int(valley_channel_count),
        "primitive_valley_core_link_count": int(valley_core_link_count),
        "primitive_saddle_pass_count": int(saddle_pass_count),
        "primitive_junction_node_count": int(junction_node_count),
        "primitive_enclosing_ring_count": int(enclosing_ring_count),
        "primitive_basin_core_points": core_points,
        "primitive_subbasin_core_points": subbasin_core_points,
        "primitive_plateau_points": plateau_points,
        "primitive_ridge_wall_points": ridge_wall_points,
        "primitive_valley_channel_points": valley_channel_points,
        "primitive_valley_core_link_points": valley_core_link_points,
        "primitive_saddle_pass_points": saddle_pass_points,
        "primitive_junction_node_points": junction_node_points,
        "primitive_enclosing_ring_points": enclosing_ring_points,
        "relation_supports_plateau_basin_i_basin_j": rel_plateau_supports,
        "relation_encloses_basin_subbasin": rel_encloses,
        "relation_connects_channel_basin_i_basin_j": rel_connects,
        "relation_separates_ridge_region_i_region_j": rel_separates,
        "relation_routes_via_junction_channel_a_channel_b": rel_routes,
        "plateau_encloses_substructure": bool(plateau_encloses_substructure),
        "plateau_separator_absent_flag": bool(plateau_separator_absent_flag),
        "primitive_composition_relation_edge_count": int(rel_edge_count),
    }


def _detect_fallback_proxy(p1_row: dict[str, Any], p1d_row: dict[str, Any]) -> dict[str, Any]:
    cls = str(p1d_row.get("taxonomy_shape_class") or p1_row.get("shape_class") or "single_basin_rough")
    basin_regions = int(p1_row.get("basin_region_count") or 0)
    support_count = int(p1_row.get("support_component_count") or 0)
    cell = str(p1_row.get("cell") or "")

    basin_core_count = max(0, basin_regions)
    if basin_core_count == 0 and support_count > 0:
        basin_core_count = 1

    if cls == "subbasin_cluster_within_single_support":
        subbasin = 1
    elif cls in {"connected_multi_center_basin", "connected_two_lobe", "necked_preseparation"}:
        subbasin = 0
    else:
        subbasin = 0

    ridge = 1 if support_count > 0 else 0
    ring = 1 if cls in {"subbasin_cluster_within_single_support", "connected_multi_center_basin"} else 0
    channel = 1 if cls in {"connected_multi_center_basin", "connected_two_lobe", "necked_preseparation", "two_basin_separated_transient", "two_basin_separated_persistent"} else 0
    channel_core_link = 1 if channel > 0 and basin_core_count >= 2 else 0
    junction = max(0, basin_core_count - 2)
    if cell == "cell4" and cls in {"connected_multi_center_basin", "two_basin_separated_transient", "two_basin_separated_persistent"}:
        junction = max(junction, 1)
    saddle = 1 if cls in {"necked_preseparation", "connected_two_lobe"} else 0
    plateau_count = 1 if cls in {"connected_multi_center_basin", "subbasin_cluster_within_single_support", "connected_two_lobe", "necked_preseparation"} else 0
    plateau_center_count = basin_core_count if plateau_count > 0 else 0
    plateau_area = max(0, int(p1_row.get("support_quantity_q") or 0)) if plateau_count > 0 else 0
    plateau_contains_multiple_basins = bool(plateau_count > 0 and plateau_center_count >= 2)
    plateau_flatness_score = 0.5 if plateau_count > 0 else 0.0

    rel_encloses = "present" if (ring > 0 and subbasin > 0) else ("candidate" if ring > 0 else "none")
    rel_connects = "present" if channel_core_link > 0 else ("candidate" if channel > 0 else "none")
    rel_separates = "complete" if basin_regions >= 2 else ("candidate" if ridge > 0 and basin_core_count >= 2 else "none")
    rel_routes = "present" if (junction > 0 and channel_core_link > 0) else ("candidate" if (junction > 0 and channel > 0) else "none")
    rel_plateau_supports = "present" if plateau_contains_multiple_basins else ("candidate" if plateau_count > 0 else "none")
    plateau_encloses_substructure = bool(plateau_count > 0 and (subbasin > 0 or ring > 0))
    plateau_separator_absent_flag = bool(plateau_count > 0 and rel_separates != "complete")

    rel_edge_count = sum(
        1 for v in (rel_encloses, rel_connects, rel_separates, rel_routes, rel_plateau_supports) if v in {"present", "complete"}
    )

    return {
        "primitive_detection_mode": "fallback_proxy",
        "primitive_detection_fallback": True,
        "primitive_surface_available": False,
        "primitive_support_mask_digest": "",
        "primitive_plateau_mask_digest": "",
        "primitive_ridge_mask_digest": "",
        "primitive_channel_mask_digest": "",
        "primitive_saddle_mask_digest": "",
        "primitive_junction_mask_digest": "",
        "primitive_basin_core_count": int(basin_core_count),
        "primitive_subbasin_core_count": int(subbasin),
        "primitive_plateau_count": int(plateau_count),
        "primitive_plateau_area": int(plateau_area),
        "primitive_plateau_center_count": int(plateau_center_count),
        "plateau_contains_multiple_basins_flag": bool(plateau_contains_multiple_basins),
        "plateau_gradient_flatness_score": float(plateau_flatness_score),
        "primitive_ridge_wall_count": int(ridge),
        "primitive_valley_channel_count": int(channel),
        "primitive_valley_core_link_count": int(channel_core_link),
        "primitive_saddle_pass_count": int(saddle),
        "primitive_junction_node_count": int(junction),
        "primitive_enclosing_ring_count": int(ring),
        "primitive_basin_core_points": _point_list(p1_row.get("representative_points")),
        "primitive_subbasin_core_points": [],
        "primitive_plateau_points": [],
        "primitive_ridge_wall_points": [],
        "primitive_valley_channel_points": [],
        "primitive_valley_core_link_points": [],
        "primitive_saddle_pass_points": [],
        "primitive_junction_node_points": [],
        "primitive_enclosing_ring_points": [],
        "relation_supports_plateau_basin_i_basin_j": rel_plateau_supports,
        "relation_encloses_basin_subbasin": rel_encloses,
        "relation_connects_channel_basin_i_basin_j": rel_connects,
        "relation_separates_ridge_region_i_region_j": rel_separates,
        "relation_routes_via_junction_channel_a_channel_b": rel_routes,
        "plateau_encloses_substructure": bool(plateau_encloses_substructure),
        "plateau_separator_absent_flag": bool(plateau_separator_absent_flag),
        "valley_geometry_persistent_core_unconfirmed": False,
        "primitive_composition_relation_edge_count": int(rel_edge_count),
    }


def _element_status(count: int) -> str:
    return "present" if int(count) > 0 else "none"


def _project_taxonomy_from_v3(row: dict[str, Any]) -> str:
    b = int(row.get("primitive_basin_core_count") or 0)
    sub = int(row.get("primitive_subbasin_core_count") or 0)
    ring = int(row.get("primitive_enclosing_ring_count") or 0)
    junction = int(row.get("primitive_junction_node_count") or 0)
    valley = int(row.get("primitive_valley_channel_count") or 0)
    valley_core_link = int(row.get("primitive_valley_core_link_count") or 0)
    valley_bridge = bool(row.get("valley_geometry_persistent_core_unconfirmed"))
    plateau_count = int(row.get("primitive_plateau_count") or 0)
    plateau_center_count = int(row.get("primitive_plateau_center_count") or 0)
    plateau_multi = bool(row.get("plateau_contains_multiple_basins_flag"))
    rel_sep = str(row.get("relation_separates_ridge_region_i_region_j") or "none")
    rel_enc = str(row.get("relation_encloses_basin_subbasin") or "none")
    rel_route = str(row.get("relation_routes_via_junction_channel_a_channel_b") or "none")
    rel_conn = str(row.get("relation_connects_channel_basin_i_basin_j") or "none")
    saddle = int(row.get("primitive_saddle_pass_count") or 0)
    p1_basin = int(row.get("p1_basin_region_count") or 0)
    p1d_bridge = str(row.get("p1d_center_to_center_bridge_status") or "none")
    p1d_nested = str(row.get("p1d_nested_containment_status") or "none")
    p1d_junction = str(row.get("p1d_junction_connectivity_status") or "none")
    p1d_edge_count = int(row.get("p1d_topology_relation_edge_count") or 0)
    p1d_rel_ambiguous = bool(row.get("p1d_topology_relation_ambiguity_flag"))
    sep_edge_limit = int(max(0, row.get("separation_max_relation_edge_count") or 2))

    separation_candidate = rel_sep in {"candidate", "complete"} and p1_basin >= 2
    separation_morphology_gate_pass = False
    if separation_candidate:
        separation_morphology_gate_pass = True
        if p1d_bridge in {"candidate", "present", "complete"}:
            separation_morphology_gate_pass = False
        if p1d_nested in {"candidate", "present", "complete"}:
            separation_morphology_gate_pass = False
        if p1d_rel_ambiguous:
            separation_morphology_gate_pass = False
        if p1d_junction in {"candidate", "present", "complete"}:
            separation_morphology_gate_pass = False
        if p1d_edge_count > sep_edge_limit:
            separation_morphology_gate_pass = False
        if p1d_bridge == "none" and p1d_nested == "none" and p1d_junction == "none" and p1d_edge_count <= sep_edge_limit:
            separation_morphology_gate_pass = True

    if rel_sep == "complete" and separation_morphology_gate_pass:
        return "two_basin_separated_persistent" if p1_basin >= 2 else "two_basin_separated_transient"
    if rel_sep == "candidate" and separation_morphology_gate_pass:
        return "two_basin_separated_transient"
    if separation_candidate and not separation_morphology_gate_pass:
        if p1d_junction in {"candidate", "present", "complete"} or p1d_edge_count > sep_edge_limit:
            return "connected_multi_center_basin"
        if p1d_bridge in {"candidate", "present", "complete"}:
            return "connected_two_lobe"
        return "connected_multi_center_basin" if b >= 3 else "connected_two_lobe"
    enclosure_signal = rel_enc in {"present", "candidate"} and sub > 0
    routing_signal = rel_route in {"present", "candidate"} and rel_conn in {"present", "candidate"}

    route_strength = 0.0
    if rel_route == "present":
        route_strength += 2.0
    elif rel_route == "candidate":
        route_strength += 1.0
    if rel_conn == "present":
        route_strength += 1.5
    elif rel_conn == "candidate":
        route_strength += 0.75
    if junction > 0:
        route_strength += 0.5
    if valley > 0:
        route_strength += 0.5
    if plateau_multi or plateau_center_count >= 2:
        route_strength += 0.5
    if b >= 5:
        route_strength += 0.5

    enclosure_strength = 0.0
    if rel_enc == "present":
        enclosure_strength += 2.0
    elif rel_enc == "candidate":
        enclosure_strength += 1.0
    if sub > 0:
        enclosure_strength += 1.0
    if ring > 0:
        enclosure_strength += 0.5
    if b <= 2:
        enclosure_strength += 0.75

    if b >= 3 and routing_signal and route_strength >= enclosure_strength + 0.5:
        return "connected_multi_center_basin"
    if enclosure_signal:
        return "subbasin_cluster_within_single_support"
    if plateau_count > 0 and (plateau_multi or plateau_center_count >= 2):
        if rel_sep != "complete":
            return "connected_multi_center_basin"
    if rel_route in {"present", "candidate"} and b >= 3:
        return "connected_multi_center_basin"
    if rel_sep == "candidate" and saddle > 0 and rel_conn in {"present", "candidate"} and rel_enc == "none" and (b >= 2 or valley_core_link > 0):
        return "necked_preseparation"
    if valley_bridge and rel_sep != "complete":
        return "connected_two_lobe"
    if rel_conn in {"present", "candidate"} and b >= 2:
        return "connected_two_lobe"
    if b <= 1:
        return "single_basin_rough"
    return "connected_multi_center_basin"


def _taxonomy_rank(cls: str) -> int:
    order = {
        "single_basin_compact": 1,
        "single_basin_rough": 1,
        "connected_multi_center_basin": 2,
        "connected_two_lobe": 3,
        "subbasin_cluster_within_single_support": 3,
        "necked_preseparation": 4,
        "two_basin_separated_transient": 5,
        "two_basin_separated_persistent": 6,
        "persistent_with_remerge_late": 6,
    }
    return int(order.get(cls, 0))


def _taxonomy_compare(v2_class: str, p1d_class: str) -> tuple[str, str]:
    if not p1d_class:
        return ("unknown", "p1d_class_missing")
    if v2_class == p1d_class:
        return ("agreement", "none")
    r2 = _taxonomy_rank(v2_class)
    r1 = _taxonomy_rank(p1d_class)
    if r2 > r1:
        return ("under_description", v2_class)
    if r2 < r1:
        return ("over_description", v2_class)
    return ("disagree", v2_class)


def _extract_case_map(p0_packets_path: Path) -> dict[str, dict[str, Any]]:
    case_map: dict[str, dict[str, Any]] = {}
    packets: list[dict[str, Any]] = []
    with p0_packets_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            packets.append(read_json_obj(line))

    summary_cache: dict[str, dict[str, Any]] = {}
    for pkt in packets:
        row_id = str(pkt.get("row_id") or "")
        wt = pkt.get("witness_tuple_ref") or {}
        source = str(wt.get("source") or "")
        case_name = str(wt.get("case_name") or "")
        if not row_id or not source or not case_name:
            continue
        src_path = resolve_from_root(source)
        if not src_path.exists():
            continue
        if source not in summary_cache:
            summary_cache[source] = read_json(src_path)
        summary = summary_cache[source]
        case_obj = None
        for c in summary.get("cases", []):
            if isinstance(c, dict) and str(c.get("name") or "") == case_name:
                case_obj = c
                break
        if case_obj is None:
            continue

        command = case_obj.get("command")
        init_field_path = ""
        init_field_key = "C0"
        if isinstance(command, list):
            init_field_path = str(extract_flag_value(command, "--init-field") or "")
            init_field_key = str(extract_flag_value(command, "--init-field-key") or "C0")

        case_map[row_id] = {
            "source_summary_path": src_path,
            "case_name": case_name,
            "telemetry_path": str(case_obj.get("telemetry_path") or ""),
            "command": command,
            "init_field_path": init_field_path,
            "init_field_key": init_field_key,
        }
    return case_map


def read_json_obj(line: str) -> dict[str, Any]:
    obj = np_json_loads(line)
    if not isinstance(obj, dict):
        raise ValueError("JSONL row is not object")
    return obj


def np_json_loads(text: str) -> Any:
    # isolated helper to keep parsing code compact/explicit
    import json

    return json.loads(text)


def _load_init_surface(path_str: str, key: str) -> np.ndarray | None:
    if not path_str:
        return None
    path = resolve_from_root(path_str)
    if not path.exists():
        return None
    try:
        arr = np.load(path)[key]
    except Exception:
        return None
    if not isinstance(arr, np.ndarray) or arr.ndim != 2 or arr.size == 0:
        return None
    return arr.astype(float)


def _load_surface_steps(telemetry_path: str) -> dict[int, dict[str, Any]]:
    out: dict[int, dict[str, Any]] = {}
    if not telemetry_path:
        return out
    tpath = resolve_from_root(telemetry_path)
    if not tpath.exists():
        return out
    with tpath.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                row = read_json_obj(line)
            except Exception:
                continue
            if str(row.get("stage") or "") != "post_core_pre_closure":
                continue
            step = int(row.get("step") or 0)
            c_field = _array2d(row.get("C_field"))
            m_field = _array2d(row.get("M_field"))
            s_active = _array2d(row.get("spark_active_mask_field"))
            s_iface = _array2d(row.get("spark_interface_mask_field"))
            out[step] = {
                "c_field": c_field,
                "m_field": m_field,
                "spark_active_mask": s_active,
                "spark_interface_mask": s_iface,
                "surface_payload_source": "jsonl_row" if isinstance(c_field, np.ndarray) else "",
            }

    # Field arrays are scalarized to null in JSONL by default. Recover direct surfaces
    # from sidecar dumps when present.
    npz_path = tpath.with_suffix(".fields.npz")
    if npz_path.exists():
        key_map = {
            "post_core_pre_closure__C_field": "c_field",
            "post_core_pre_closure__M_field": "m_field",
            "post_core_pre_closure__spark_active_mask_field": "spark_active_mask",
            "post_core_pre_closure__spark_interface_mask_field": "spark_interface_mask",
        }
        with np.load(npz_path, allow_pickle=False) as npz:
            for field_key, target in key_map.items():
                steps_key = f"{field_key}__steps"
                if field_key not in npz or steps_key not in npz:
                    continue
                series = np.asarray(npz[field_key])
                steps = np.asarray(npz[steps_key], dtype=np.int64)
                if series.ndim != 3 or steps.ndim != 1 or series.shape[0] != steps.shape[0]:
                    continue
                for idx, step_val in enumerate(steps.tolist()):
                    arr = np.asarray(series[idx], dtype=float)
                    if arr.ndim != 2 or arr.size == 0:
                        continue
                    step = int(step_val)
                    frame = out.setdefault(
                        step,
                        {
                            "c_field": None,
                            "m_field": None,
                            "spark_active_mask": None,
                            "spark_interface_mask": None,
                            "surface_payload_source": "",
                        },
                    )
                    if frame.get(target) is None:
                        frame[target] = arr
                    src = str(frame.get("surface_payload_source") or "")
                    if target == "c_field":
                        if src == "":
                            frame["surface_payload_source"] = "field_npz_sidecar"
                        elif src != "field_npz_sidecar":
                            frame["surface_payload_source"] = "jsonl_plus_field_npz"

    for frame in out.values():
        frame["m_field"] = _bool_mask(frame.get("m_field"))
        frame["spark_active_mask"] = _bool_mask(frame.get("spark_active_mask"))
        frame["spark_interface_mask"] = _bool_mask(frame.get("spark_interface_mask"))
    return out


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    p1d_rows: list[dict[str, Any]],
    case_map: dict[str, dict[str, Any]],
    pids: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, int]]:
    p1_idx = _rows_index(p1_rows)
    p1d_idx = _rows_index(p1d_rows)
    keys = sorted(set(p1_idx.keys()) & set(p1d_idx.keys()))

    by_case: dict[str, list[int]] = {}
    for row_id, step in keys:
        by_case.setdefault(row_id, []).append(step)

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    global_counts = {
        "direct_surface_step_rows": 0,
        "init_surface_step0_rows": 0,
        "fallback_proxy_rows": 0,
        "surface_missing_rows": 0,
    }

    surface_cache: dict[str, dict[int, dict[str, Any]]] = {}
    init_cache: dict[str, np.ndarray | None] = {}

    for row_id in sorted(by_case.keys()):
        steps = sorted(by_case[row_id])
        meta = case_map.get(row_id, {})
        telemetry_path = str(meta.get("telemetry_path") or "")
        init_path = str(meta.get("init_field_path") or "")
        init_key = str(meta.get("init_field_key") or "C0")

        if row_id not in surface_cache:
            surface_cache[row_id] = _load_surface_steps(telemetry_path)
        if row_id not in init_cache:
            init_cache[row_id] = _load_init_surface(init_path, init_key)

        step_rows_direct = 0
        step_rows_init = 0
        step_rows_fallback = 0

        compare_counts = {
            "agreement": 0,
            "under_description": 0,
            "over_description": 0,
            "disagree": 0,
            "unknown": 0,
        }

        first_under_step: int | None = None
        first_over_step: int | None = None
        last_valley_geometry_step: int | None = None
        last_valley_core_link_step: int | None = None
        valley_geometry_streak = 0
        prev_valley_geom_count: int | None = None
        valley_bridge_carry_remaining = 0

        for step in steps:
            p1 = p1_idx[(row_id, step)]
            p1d = p1d_idx[(row_id, step)]

            frame = surface_cache[row_id].get(step) or {}
            c_field = frame.get("c_field")
            m_field = frame.get("m_field")
            payload_source = str(frame.get("surface_payload_source") or "")

            mode = "fallback_proxy"
            if isinstance(c_field, np.ndarray) and c_field.ndim == 2 and c_field.size > 0:
                comp = _detect_from_surface(c_field=c_field, m_field=m_field, p1_row=p1, args=args)
                mode = "direct_surface_step"
                step_rows_direct += 1
            elif int(step) == 0 and isinstance(init_cache[row_id], np.ndarray):
                comp = _detect_from_surface(c_field=init_cache[row_id], m_field=None, p1_row=p1, args=args)
                comp["primitive_detection_mode"] = "init_surface_step0"
                comp["primitive_surface_payload_source"] = "init_field"
                mode = "init_surface_step0"
                step_rows_init += 1
            else:
                comp = _detect_fallback_proxy(p1_row=p1, p1d_row=p1d)
                comp["primitive_surface_payload_source"] = "none"
                mode = "fallback_proxy"
                step_rows_fallback += 1

            if mode == "direct_surface_step":
                comp["primitive_surface_payload_source"] = payload_source or "direct_unknown"

            valley_geom_count = int(comp.get("primitive_valley_channel_count") or 0)
            valley_core_link_count = int(comp.get("primitive_valley_core_link_count") or 0)
            step_i = int(step)
            if valley_geom_count > 0:
                valley_geometry_streak += 1
            else:
                valley_geometry_streak = 0

            valley_count_jump = (
                abs(valley_geom_count - int(prev_valley_geom_count))
                if prev_valley_geom_count is not None and valley_geom_count > 0 and int(prev_valley_geom_count) > 0
                else 0
            )
            valley_geom_stable = valley_geom_count > 0 and valley_count_jump <= int(max(0, int(args.valley_bridge_max_count_jump)))
            bridge_context_compatible = (
                int(comp.get("primitive_ridge_wall_count") or 0) > 0
                and str(comp.get("relation_separates_ridge_region_i_region_j") or "none") != "complete"
                and str(comp.get("relation_connects_channel_basin_i_basin_j") or "none") in {"candidate", "present"}
            )

            max_h = int(max(0, int(args.valley_core_persistence_horizon)))
            base_h = int(max(0, min(int(args.valley_bridge_base_horizon), max_h)))
            min_geom = int(max(1, int(args.valley_bridge_min_consecutive_geometry)))
            ext_min_geom = int(max(min_geom, int(args.valley_bridge_extension_min_consecutive)))
            recent_core_link_base = (
                last_valley_core_link_step is not None and (step_i - int(last_valley_core_link_step)) <= base_h
            )
            recent_core_link_max = (
                last_valley_core_link_step is not None and (step_i - int(last_valley_core_link_step)) <= max_h
            )
            carry_budget_max = int(max(0, max_h - base_h))
            bridge_candidate = (
                valley_geom_count > 0
                and valley_core_link_count <= 0
                and valley_geometry_streak >= min_geom
                and valley_geom_stable
                and bridge_context_compatible
            )

            valley_bridge = False
            if valley_core_link_count > 0:
                valley_bridge_carry_remaining = 0
            elif bridge_candidate:
                anchored = bool(recent_core_link_base)
                carry_active = bool(recent_core_link_max and valley_bridge_carry_remaining > 0)
                if anchored or carry_active:
                    valley_bridge = True
                    if anchored:
                        valley_bridge_carry_remaining = max(valley_bridge_carry_remaining, 1)
                    if valley_geometry_streak >= ext_min_geom and carry_budget_max > 0:
                        valley_bridge_carry_remaining = min(carry_budget_max, valley_bridge_carry_remaining + 1)
                    else:
                        valley_bridge_carry_remaining = max(0, valley_bridge_carry_remaining - 1)
                else:
                    valley_bridge_carry_remaining = 0
            else:
                valley_bridge_carry_remaining = 0
            comp["valley_geometry_persistent_core_unconfirmed"] = bool(valley_bridge)
            if valley_geom_count > 0:
                last_valley_geometry_step = int(step)
            if valley_core_link_count > 0:
                last_valley_core_link_step = int(step)
            prev_valley_geom_count = int(valley_geom_count)

            global_counts[f"{mode}_rows"] += 1
            if mode == "fallback_proxy":
                global_counts["surface_missing_rows"] += 1

            # statuses
            comp.update(
                {
                    "primitive_basin_core_status": _element_status(int(comp.get("primitive_basin_core_count") or 0)),
                    "primitive_subbasin_core_status": _element_status(int(comp.get("primitive_subbasin_core_count") or 0)),
                    "primitive_plateau_status": _element_status(int(comp.get("primitive_plateau_count") or 0)),
                    "primitive_ridge_wall_status": _element_status(int(comp.get("primitive_ridge_wall_count") or 0)),
                    "primitive_valley_channel_status": _element_status(int(comp.get("primitive_valley_channel_count") or 0)),
                    "primitive_valley_core_link_status": _element_status(int(comp.get("primitive_valley_core_link_count") or 0)),
                    "primitive_saddle_pass_status": _element_status(int(comp.get("primitive_saddle_pass_count") or 0)),
                    "primitive_junction_node_status": _element_status(int(comp.get("primitive_junction_node_count") or 0)),
                    "primitive_enclosing_ring_status": _element_status(int(comp.get("primitive_enclosing_ring_count") or 0)),
                }
            )

            v3_class = _project_taxonomy_from_v3(
                {
                    **comp,
                    "p1_basin_region_count": int(p1.get("basin_region_count") or 0),
                    "p1d_center_to_center_bridge_status": str(p1d.get("center_to_center_bridge_status") or "none"),
                    "p1d_nested_containment_status": str(p1d.get("nested_containment_status") or "none"),
                    "p1d_junction_connectivity_status": str(p1d.get("junction_connectivity_status") or "none"),
                    "p1d_topology_relation_edge_count": int(p1d.get("topology_relation_edge_count") or 0),
                    "p1d_topology_relation_ambiguity_flag": bool(p1d.get("topology_relation_ambiguity_flag")),
                    "separation_max_relation_edge_count": int(max(0, int(args.separation_max_relation_edge_count))),
                }
            )
            p1d_class = str(p1d.get("taxonomy_shape_class") or "")
            compare_status, suggestion = _taxonomy_compare(v3_class, p1d_class)
            compare_counts[compare_status] += 1
            if compare_status == "under_description" and first_under_step is None:
                first_under_step = int(step)
            if compare_status == "over_description" and first_over_step is None:
                first_over_step = int(step)

            out_rows.append(
                {
                    "schema_id": "p23_primitive_composition_observer_v3_row_v1",
                    "row_id": row_id,
                    "cell": str(p1.get("cell") or ""),
                    "mode": str(p1.get("mode") or ""),
                    "step": int(step),
                    "authoritative_case": bool(p1.get("authoritative_case")),
                    "non_authoritative_probe_case": bool(p1.get("non_authoritative_probe_case")),
                    "observation_envelope_class": str(p1.get("observation_envelope_class") or ""),
                    "domain_adapt_interval": p1.get("domain_adapt_interval"),
                    "analysis_surface_policy_id": str(p1.get("analysis_surface_policy_id") or pids.get("p23_analysis_surface_policy_id") or ""),
                    "basin_detector_policy_id": str(p1.get("basin_detector_policy_id") or pids.get("p23_basin_detector_policy_id") or ""),
                    "representative_point_policy_id": str(p1.get("representative_point_policy_id") or pids.get("p23_representative_point_policy_id") or ""),
                    "primitive_composition_observer_policy_id": RUNNER_POLICY_ID,
                    "p1_basin_region_count": int(p1.get("basin_region_count") or 0),
                    "taxonomy_shape_class_from_p1d": p1d_class,
                    "taxonomy_shape_class_v3_projection": v3_class,
                    "taxonomy_shape_class_v2_projection": v3_class,
                    "taxonomy_compare_status": compare_status,
                    "taxonomy_revision_suggestion": suggestion,
                    "taxonomy_compare_diagnostic_only": True,
                    "shape_class_from_p1": str(p1.get("shape_class") or ""),
                    **comp,
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )

        first = p1_idx[(row_id, steps[0])]
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(first.get("cell") or ""),
                "mode": str(first.get("mode") or ""),
                "authoritative_case": bool(first.get("authoritative_case")),
                "non_authoritative_probe_case": bool(first.get("non_authoritative_probe_case")),
                "observation_envelope_class": str(first.get("observation_envelope_class") or ""),
                "domain_adapt_interval": first.get("domain_adapt_interval"),
                "steps_total": int(len(steps)),
                "primitive_detection_counts": {
                    "direct_surface_step": int(step_rows_direct),
                    "init_surface_step0": int(step_rows_init),
                    "fallback_proxy": int(step_rows_fallback),
                },
                "taxonomy_compare_counts": {k: int(v) for k, v in compare_counts.items()},
                "first_under_description_step": first_under_step,
                "first_over_description_step": first_over_step,
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))
    case_summaries.sort(key=lambda r: str(r["row_id"]))
    return out_rows, case_summaries, global_counts


def _envelope_summary(case_summaries: list[dict[str, Any]], expected_envelopes: list[str]) -> dict[str, Any]:
    summary: dict[str, dict[str, Any]] = {
        env: {
            "case_count": 0,
            "authoritative_case_count": 0,
            "probe_case_count": 0,
            "steps_total": 0,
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
            },
        )
        b = summary[env]
        b["case_count"] += 1
        b["steps_total"] += int(case.get("steps_total") or 0)
        if bool(case.get("authoritative_case")):
            b["authoritative_case_count"] += 1
        if bool(case.get("non_authoritative_probe_case")):
            b["probe_case_count"] += 1
    return summary


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P1e-v3")

    p0_root = resolve_from_root(args.p0_root)
    p1_root = resolve_from_root(args.p1_root)
    p1d_root = resolve_from_root(args.p1d_root)
    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)

    p0_packets_path = p0_root / "reports" / "p23_baseline_packets_v1.jsonl"
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p1d_summary_path = p1d_root / "reports" / "p23_taxonomy_readout_summary_v1.json"
    p1d_rows_path = p1d_root / "reports" / "p23_taxonomy_readout_rows_v1.json"

    required = [
        p0_packets_path,
        p1_summary_path,
        p1_rows_path,
        p1d_summary_path,
        p1d_rows_path,
        policy_ids_path,
        policy_bundle_path,
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing input artifacts for P1e-v3: {[str(p) for p in missing]}")

    p1_summary = read_json(p1_summary_path)
    p1d_summary = read_json(p1d_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary is not green; P1e-v3 cannot start")
    if (not bool(args.allow_upstream_nongreen)) and bool((p1d_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1d summary is not green; P1e-v3 cannot start")

    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1_rows = _load_rows_payload(p1_rows_path, "rows")
    p1d_rows = _load_rows_payload(p1d_rows_path, "rows")
    case_map = _extract_case_map(p0_packets_path)

    rows, case_summaries, global_counts = _build_rows(
        p1_rows=p1_rows,
        p1d_rows=p1d_rows,
        case_map=case_map,
        pids=pids,
        args=args,
    )

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]
    envelope_summary = _envelope_summary(case_summaries, expected_envelopes)

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "primitive_detection_mode": r["primitive_detection_mode"],
                "primitive_basin_core_count": r["primitive_basin_core_count"],
                "primitive_subbasin_core_count": r["primitive_subbasin_core_count"],
                "primitive_plateau_count": r["primitive_plateau_count"],
                "primitive_plateau_area": r["primitive_plateau_area"],
                "primitive_plateau_center_count": r["primitive_plateau_center_count"],
                "primitive_ridge_wall_count": r["primitive_ridge_wall_count"],
                "primitive_valley_channel_count": r["primitive_valley_channel_count"],
                "primitive_valley_core_link_count": r["primitive_valley_core_link_count"],
                "primitive_saddle_pass_count": r["primitive_saddle_pass_count"],
                "primitive_junction_node_count": r["primitive_junction_node_count"],
                "primitive_enclosing_ring_count": r["primitive_enclosing_ring_count"],
                "relation_supports_plateau_basin_i_basin_j": r["relation_supports_plateau_basin_i_basin_j"],
                "relation_encloses_basin_subbasin": r["relation_encloses_basin_subbasin"],
                "relation_connects_channel_basin_i_basin_j": r["relation_connects_channel_basin_i_basin_j"],
                "relation_separates_ridge_region_i_region_j": r["relation_separates_ridge_region_i_region_j"],
                "relation_routes_via_junction_channel_a_channel_b": r["relation_routes_via_junction_channel_a_channel_b"],
                "plateau_contains_multiple_basins_flag": r["plateau_contains_multiple_basins_flag"],
                "plateau_separator_absent_flag": r["plateau_separator_absent_flag"],
                "valley_geometry_persistent_core_unconfirmed": r["valley_geometry_persistent_core_unconfirmed"],
                "taxonomy_compare_status": r["taxonomy_compare_status"],
            }
            for r in rows
        ]
    )
    case_digest = canonical_hash(case_summaries)

    compare_pass = None
    if args.compare_summary_path:
        prev = read_json(resolve_from_root(args.compare_summary_path))
        compare_pass = (
            str(prev.get("rows_digest") or "") == rows_digest
            and str(prev.get("case_summaries_digest") or "") == case_digest
        )

    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p1d_all_pass": bool((p1d_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "case_map_resolved": len(case_map) > 0,
        "direct_or_init_surface_rows_present": int(global_counts.get("direct_surface_step_rows", 0) + global_counts.get("init_surface_step0_rows", 0)) > 0,
        "all_element_status_values_valid": all(
            str(r.get(k) or "") in VALID_ELEMENT_STATUS
            for r in rows
            for k in (
                "primitive_basin_core_status",
                "primitive_subbasin_core_status",
                "primitive_plateau_status",
                "primitive_ridge_wall_status",
                "primitive_valley_channel_status",
                "primitive_valley_core_link_status",
                "primitive_saddle_pass_status",
                "primitive_junction_node_status",
                "primitive_enclosing_ring_status",
            )
        ),
        "all_relation_status_values_valid": all(
            str(r.get(k) or "") in VALID_REL_STATUS
            for r in rows
            for k in (
                "relation_supports_plateau_basin_i_basin_j",
                "relation_encloses_basin_subbasin",
                "relation_connects_channel_basin_i_basin_j",
                "relation_separates_ridge_region_i_region_j",
                "relation_routes_via_junction_channel_a_channel_b",
            )
        ),
        "all_compare_status_values_valid": all(
            str(r.get("taxonomy_compare_status") or "") in VALID_COMPARE_STATUS for r in rows
        ),
        "all_counts_non_negative": all(
            int(r.get(k) or 0) >= 0
            for r in rows
            for k in (
                "primitive_basin_core_count",
                "primitive_subbasin_core_count",
                "primitive_plateau_count",
                "primitive_plateau_area",
                "primitive_plateau_center_count",
                "primitive_ridge_wall_count",
                "primitive_valley_channel_count",
                "primitive_valley_core_link_count",
                "primitive_saddle_pass_count",
                "primitive_junction_node_count",
                "primitive_enclosing_ring_count",
                "primitive_composition_relation_edge_count",
            )
        ),
        "valley_core_link_leq_geometry": all(
            int(r.get("primitive_valley_core_link_count") or 0) <= int(r.get("primitive_valley_channel_count") or 0)
            for r in rows
        ),
        "valley_bridge_flag_boolean": all(isinstance(r.get("valley_geometry_persistent_core_unconfirmed"), bool) for r in rows),
        "valley_bridge_consistency": all(
            (not bool(r.get("valley_geometry_persistent_core_unconfirmed")))
            or (
                int(r.get("primitive_valley_channel_count") or 0) > 0
                and int(r.get("primitive_valley_core_link_count") or 0) == 0
            )
            for r in rows
        ),
        "plateau_flags_boolean": all(
            isinstance(r.get("plateau_contains_multiple_basins_flag"), bool)
            and isinstance(r.get("plateau_encloses_substructure"), bool)
            and isinstance(r.get("plateau_separator_absent_flag"), bool)
            for r in rows
        ),
        "plateau_flatness_in_unit_interval": all(
            0.0 <= float(r.get("plateau_gradient_flatness_score") or 0.0) <= 1.0
            for r in rows
        ),
        "plateau_multi_center_consistency": all(
            (not bool(r.get("plateau_contains_multiple_basins_flag")))
            or (
                int(r.get("primitive_plateau_count") or 0) > 0
                and int(r.get("primitive_plateau_center_count") or 0) >= 2
            )
            for r in rows
        ),
        "plateau_separator_absent_consistency": all(
            (not bool(r.get("plateau_separator_absent_flag")))
            or str(r.get("relation_separates_ridge_region_i_region_j") or "") != "complete"
            for r in rows
        ),
        "relation_complete_requires_two_basins": all(
            (str(r.get("relation_separates_ridge_region_i_region_j") or "") != "complete")
            or int(r.get("p1_basin_region_count") or 0) >= 2
            for r in rows
        ),
        "detector_scope_non_certifying": all(
            str(r.get("detector_contract_scope") or "") == "explore_only_non_certifying" for r in rows
        ),
        "deterministic_row_order_stable": rows == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
        "policy_lineage_emitted": all(
            str(r.get("analysis_surface_policy_id") or "") != ""
            and str(r.get("basin_detector_policy_id") or "") != ""
            and str(r.get("representative_point_policy_id") or "") != ""
            for r in rows
        ),
    }
    if compare_pass is not None:
        checks["primitive_composition_v3_rows_determinism_pass"] = bool(compare_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": rows,
    }

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1e_v3_primitive_composition_observer",
        },
        "inputs": {
            "p0_root": rel(p0_root),
            "p0_packets_path": rel(p0_packets_path),
            "p0_packets_sha256": sha256_path(p0_packets_path),
            "p1_root": rel(p1_root),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1_rows_path": rel(p1_rows_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
            "p1d_root": rel(p1d_root),
            "p1d_summary_path": rel(p1d_summary_path),
            "p1d_summary_sha256": sha256_path(p1d_summary_path),
            "p1d_rows_path": rel(p1d_rows_path),
            "p1d_rows_sha256": sha256_path(p1d_rows_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "counts": {
            "rows_count": int(len(rows)),
            "case_count": int(len(case_summaries)),
            **{k: int(v) for k, v in global_counts.items()},
        },
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json_path = reports / "p23_primitive_composition_observer_v3_summary_v1.json"
    summary_md_path = reports / "p23_primitive_composition_observer_v3_summary_v1.md"
    rows_json_path = reports / "p23_primitive_composition_observer_v3_rows_v1.json"
    rows_jsonl_path = reports / "p23_primitive_composition_observer_v3_rows_v1.jsonl"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(rows_json_path, rows_payload)
    write_jsonl(rows_jsonl_path, rows)

    artifacts = [summary_json_path, summary_md_path, rows_json_path, rows_jsonl_path]
    manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1e_v3_primitive_composition_observer",
        },
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, manifest_payload)

    hash_paths = artifacts + [root_manifest_path]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()
