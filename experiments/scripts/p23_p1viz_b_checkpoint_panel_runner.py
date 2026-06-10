#!/usr/bin/env python3
"""P23/P1viz-b checkpoint topology panel renderer.

Renders static checkpoint panels for selected cases/steps using direct analysis
surfaces with topology primitive overlays and taxonomy comparison diagnostics.
"""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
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
    write_text,
)


ROOT = Path(__file__).resolve().parents[2]

SUMMARY_SCHEMA_ID = "p23_p1viz_b_checkpoint_panel_summary_v1"
POLICY_ID = "p23_p1viz_b_checkpoint_panel_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S212-p1viz-b-checkpoint-panel-adapt3-s202-execute-2026-03-30-r1"
DEFAULT_P0_ROOT = "outputs/p23/S203-p0-baseline-import-lock-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1_ROOT = "outputs/p23/S204-p1-basin-observer-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1D_ROOT = "outputs/p23/S207-p1d-taxonomy-readout-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1EV3_ROOT = "outputs/p23/S211-p1e-v3-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r6"
DEFAULT_ROW_IDS = "s202_cell1_execute_r1,s202_cell4_execute_r1"
DEFAULT_STEPS = "0,1,10,100,700,1000"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p0-root", default=DEFAULT_P0_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p1d-root", default=DEFAULT_P1D_ROOT)
    ap.add_argument("--p1ev3-root", default=DEFAULT_P1EV3_ROOT)
    ap.add_argument("--row-ids", default=DEFAULT_ROW_IDS)
    ap.add_argument("--steps", default=DEFAULT_STEPS)
    ap.add_argument("--allow-overwrite", action="store_true")

    # Overlay detection parameters (aligned to P1e-v3 defaults)
    ap.add_argument("--ridge-gaussian-sigma", type=float, default=2.0)
    ap.add_argument("--ridge-quantile", type=float, default=0.90)
    ap.add_argument("--min-ridge-area", type=int, default=24)
    ap.add_argument("--min-ring-hole-area", type=int, default=48)
    ap.add_argument("--channel-quantile", type=float, default=0.35)
    ap.add_argument("--min-channel-area", type=int, default=16)
    ap.add_argument("--junction-neighbor-threshold", type=int, default=3)
    ap.add_argument("--min-junction-area", type=int, default=3)
    ap.add_argument("--saddle-grad-quantile", type=float, default=0.30)
    ap.add_argument("--min-saddle-area", type=int, default=4)
    ap.add_argument("--support-quantile", type=float, default=0.40)
    ap.add_argument("--max-overlay-components", type=int, default=3)
    ap.add_argument("--max-overlay-points", type=int, default=6)
    return ap.parse_args()


def _parse_csv_ints(raw: str) -> list[int]:
    out: list[int] = []
    for tok in str(raw).split(","):
        tok = tok.strip()
        if not tok:
            continue
        out.append(int(tok))
    return sorted(set(out))


def _parse_csv_strs(raw: str) -> list[str]:
    return [x.strip() for x in str(raw).split(",") if x.strip()]


def _array2d(raw: Any) -> np.ndarray | None:
    if raw is None or not isinstance(raw, list):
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


def _points_outside_frame(points: list[list[float]], shape: tuple[int, int]) -> bool:
    if not points:
        return False
    h, w = shape
    for y, x in points:
        if y < -0.5 or y > (float(h) - 0.5) or x < -0.5 or x > (float(w) - 0.5):
            return True
    return False


def _normalize_points_to_frame(
    points: list[list[float]],
    shape: tuple[int, int],
    field_metric_downsample: int,
) -> list[list[float]]:
    if not points:
        return points
    if not _points_outside_frame(points, shape):
        return points
    ds = max(1, int(field_metric_downsample))
    if ds <= 1:
        return points
    return [[float(p[0]) / float(ds), float(p[1]) / float(ds)] for p in points]


def _read_json_obj(line: str) -> dict[str, Any]:
    import json

    obj = json.loads(line)
    if not isinstance(obj, dict):
        raise ValueError("JSONL row is not object")
    return obj


def _extract_case_map(p0_packets_path: Path) -> dict[str, dict[str, Any]]:
    case_map: dict[str, dict[str, Any]] = {}
    packets: list[dict[str, Any]] = []
    with p0_packets_path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            packets.append(_read_json_obj(line))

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
            "init_field_path": init_field_path,
            "init_field_key": init_field_key,
        }
    return case_map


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
                row = _read_json_obj(line)
            except Exception:
                continue
            if str(row.get("stage") or "") != "post_core_pre_closure":
                continue
            step = int(row.get("step") or 0)
            c_field = _array2d(row.get("C_field"))
            m_field = _array2d(row.get("M_field"))
            out[step] = {
                "c_field": c_field,
                "m_field": m_field,
                "surface_payload_source": "jsonl_row" if isinstance(c_field, np.ndarray) else "",
            }

    npz_path = tpath.with_suffix(".fields.npz")
    if npz_path.exists():
        key_map = {
            "post_core_pre_closure__C_field": "c_field",
            "post_core_pre_closure__M_field": "m_field",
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
                            "surface_payload_source": "",
                        },
                    )
                    if frame.get(target) is None:
                        frame[target] = arr
                    if target == "c_field":
                        src = str(frame.get("surface_payload_source") or "")
                        if src == "":
                            frame["surface_payload_source"] = "field_npz_sidecar"
                        elif src != "field_npz_sidecar":
                            frame["surface_payload_source"] = "jsonl_plus_field_npz"

    for frame in out.values():
        frame["m_field"] = _bool_mask(frame.get("m_field"))
    return out


def _load_field_metric_downsample(telemetry_path: str) -> int:
    if not telemetry_path:
        return 1
    tpath = resolve_from_root(telemetry_path)
    if not tpath.exists():
        return 1
    try:
        with tpath.open("r", encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    row = _read_json_obj(line)
                except Exception:
                    continue
                raw = row.get("field_metric_downsample")
                if raw is None:
                    continue
                try:
                    ds = int(raw)
                except Exception:
                    continue
                if ds >= 1:
                    return ds
    except Exception:
        return 1
    return 1


def _rows_index(rows: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        out[(str(row.get("row_id") or ""), int(row.get("step") or 0))] = row
    return out


def _overlay_components(
    *,
    c_field: np.ndarray,
    m_field: np.ndarray | None,
    args: argparse.Namespace,
    row_core_points: list[list[float]],
) -> dict[str, Any]:
    smooth = ndi.gaussian_filter(c_field.astype(float), sigma=float(args.ridge_gaussian_sigma))
    support = _support_mask_from_surface(smooth, m_field, float(args.support_quantile))

    dcy, dcx = np.gradient(smooth)
    grad = np.hypot(dcx, dcy)
    gvals = grad[support]
    if gvals.size == 0:
        gvals = grad.reshape(-1)

    ridge_thr = float(np.quantile(gvals, np.clip(float(args.ridge_quantile), 0.0, 1.0)))
    ridge_mask = support & (grad >= ridge_thr)
    ridge_components = _sorted_components(ridge_mask, int(args.min_ridge_area))

    enclosing_ring_components: list[dict[str, Any]] = []
    for comp in ridge_components:
        cmask = comp["mask"]
        filled = ndi.binary_fill_holes(cmask)
        hole = filled & (~cmask)
        if int(np.sum(hole)) < int(args.min_ring_hole_area):
            continue
        core_inside = False
        for p in row_core_points:
            yy = int(round(float(p[0])))
            xx = int(round(float(p[1])))
            if 0 <= yy < hole.shape[0] and 0 <= xx < hole.shape[1] and bool(hole[yy, xx]):
                core_inside = True
                break
        if core_inside:
            enclosing_ring_components.append(comp)

    channel_thr = float(np.quantile(gvals, np.clip(float(args.channel_quantile), 0.0, 1.0)))
    valley_mask = support & (grad <= channel_thr)
    valley_components = _sorted_components(valley_mask, int(args.min_channel_area))

    valley_core_link_components: list[dict[str, Any]] = []
    if len(row_core_points) >= 2:
        for comp in valley_components:
            cmask = comp["mask"]
            touched = 0
            for p in row_core_points[: min(6, len(row_core_points))]:
                yy = int(round(float(p[0])))
                xx = int(round(float(p[1])))
                y0 = max(0, yy - 1)
                y1 = min(cmask.shape[0], yy + 2)
                x0 = max(0, xx - 1)
                x1 = min(cmask.shape[1], xx + 2)
                if bool(np.any(cmask[y0:y1, x0:x1])):
                    touched += 1
            if touched >= 2:
                valley_core_link_components.append(comp)

    kernel = np.array([[1, 1, 1], [1, 0, 1], [1, 1, 1]], dtype=int)
    neigh = ndi.convolve(valley_mask.astype(int), kernel, mode="constant", cval=0)
    junction_mask = valley_mask & (neigh >= int(args.junction_neighbor_threshold))
    junction_components = _sorted_components(junction_mask, int(args.min_junction_area))

    dyy, dyx = np.gradient(dcy)
    dxy, dxx = np.gradient(dcx)
    det_h = dxx * dyy - dxy * dyx
    g_small_thr = float(np.quantile(gvals, np.clip(float(args.saddle_grad_quantile), 0.0, 1.0)))
    saddle_mask = support & (det_h < 0.0) & (grad <= g_small_thr)
    saddle_components = _sorted_components(saddle_mask, int(args.min_saddle_area))

    return {
        "smooth": smooth,
        "support": support,
        "ridge_components": ridge_components,
        "valley_components": valley_components,
        "valley_core_link_components": valley_core_link_components,
        "junction_components": junction_components,
        "saddle_components": saddle_components,
        "enclosing_ring_components": enclosing_ring_components,
    }


def _partition_boundary_mask(shape: tuple[int, int], support: np.ndarray, core_points: list[list[float]]) -> np.ndarray | None:
    if len(core_points) < 2:
        return None
    yy, xx = np.indices(shape)
    dstack = []
    for p in core_points:
        d = (yy - float(p[0])) ** 2 + (xx - float(p[1])) ** 2
        dstack.append(d)
    dist = np.stack(dstack, axis=0)
    labels = np.argmin(dist, axis=0).astype(np.int32)
    labels[~support] = -1
    b = np.zeros(shape, dtype=bool)
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        shifted = np.roll(labels, shift=(dy, dx), axis=(0, 1))
        b |= (labels >= 0) & (shifted >= 0) & (labels != shifted)
    b &= support
    return b


def _draw_components(
    ax: Any,
    comps: list[dict[str, Any]],
    cmap_name: str,
    linewidth: float,
    alpha: float,
    zorder: int,
    max_items: int,
) -> None:
    if not comps:
        return
    cmap = plt.get_cmap(cmap_name)
    use = comps[: max(0, int(max_items))]
    if not use:
        return
    n = max(1, len(use))
    for idx, comp in enumerate(use):
        color = cmap((idx + 1) / (n + 1))
        ax.contour(
            np.asarray(comp["mask"], dtype=float),
            levels=[0.5],
            colors=[color],
            linewidths=linewidth,
            alpha=alpha,
            zorder=zorder,
        )


def _draw_points(
    ax: Any,
    points: list[list[float]],
    cmap_name: str,
    marker: str,
    size: float,
    edge: str,
    zorder: int,
    max_items: int,
) -> None:
    if not points:
        return
    cmap = plt.get_cmap(cmap_name)
    use = points[: max(0, int(max_items))]
    if not use:
        return
    n = max(1, len(use))
    for idx, p in enumerate(use):
        color = cmap((idx + 1) / (n + 1))
        kwargs: dict[str, Any] = {
            "s": float(size),
            "c": [color],
            "marker": marker,
            "linewidths": 0.7,
            "zorder": zorder,
        }
        # Unfilled markers (for example "x") ignore edgecolors and can raise warnings.
        if marker not in {"x", "+", "|", "_"}:
            kwargs["edgecolors"] = edge
        ax.scatter([float(p[1])], [float(p[0])], **kwargs)


def _reason_codes(raw: Any, limit: int = 2) -> str:
    if isinstance(raw, list):
        vals = [str(x) for x in raw if str(x)]
        if vals:
            return ", ".join(vals[: max(1, int(limit))])
    return "none"


def _panel_subtitle(p1: dict[str, Any], p1d: dict[str, Any], p1e: dict[str, Any]) -> str:
    p1d_cls = str(p1d.get("taxonomy_shape_class") or "na")
    p1e_cls = str(p1e.get("taxonomy_shape_class_v3_projection") or "na")
    cmp_status = "agreement" if p1d_cls == p1e_cls else "disagree"
    sep = str(p1e.get("relation_separates_ridge_region_i_region_j") or "na")
    reasons = _reason_codes(p1d.get("taxonomy_reason_codes"), limit=1)
    return f"cmp={cmp_status} sep={sep} reason={reasons}"


def _render_panel(
    *,
    out_path: Path,
    row_ids: list[str],
    steps: list[int],
    p1_idx: dict[tuple[str, int], dict[str, Any]],
    p1d_idx: dict[tuple[str, int], dict[str, Any]],
    p1e_idx: dict[tuple[str, int], dict[str, Any]],
    surface_cache: dict[str, dict[int, dict[str, Any]]],
    init_cache: dict[str, np.ndarray | None],
    downsample_cache: dict[str, int],
    args: argparse.Namespace,
) -> dict[str, Any]:
    nrows = len(row_ids)
    ncols = len(steps)
    one_panel = (nrows * ncols) == 1
    has_legend = True
    per_ax_w = 4.6 if one_panel else 3.8
    per_ax_h = 4.3 if one_panel else 3.7
    legend_space = 1.9 if has_legend else 0.0
    fig, axes = plt.subplots(
        nrows=nrows,
        ncols=ncols,
        figsize=(per_ax_w * ncols + legend_space, per_ax_h * nrows),
        squeeze=False,
        constrained_layout=False,
    )
    fig.subplots_adjust(left=0.03, right=(0.83 if has_legend else 0.98), top=0.90, bottom=0.06, wspace=0.06, hspace=0.08)

    rendered = 0
    missing = 0
    for r_i, row_id in enumerate(row_ids):
        for c_i, step in enumerate(steps):
            ax = axes[r_i][c_i]
            key = (row_id, int(step))
            p1 = p1_idx.get(key)
            p1d = p1d_idx.get(key)
            p1e = p1e_idx.get(key)
            if not p1 or not p1d or not p1e:
                ax.text(0.5, 0.5, "missing rows", ha="center", va="center", transform=ax.transAxes)
                ax.set_axis_off()
                missing += 1
                continue

            frame = surface_cache.get(row_id, {}).get(int(step)) or {}
            c_field = frame.get("c_field")
            m_field = frame.get("m_field")
            if not isinstance(c_field, np.ndarray) and int(step) == 0:
                c_field = init_cache.get(row_id)
                m_field = None
            if not isinstance(c_field, np.ndarray):
                ax.text(0.5, 0.5, "missing surface", ha="center", va="center", transform=ax.transAxes)
                ax.set_axis_off()
                missing += 1
                continue

            field_ds = max(1, int(downsample_cache.get(row_id, 1)))
            core_points = _normalize_points_to_frame(
                _point_list(p1e.get("primitive_basin_core_points")),
                c_field.shape,
                field_ds,
            )
            sub_points = _normalize_points_to_frame(
                _point_list(p1e.get("primitive_subbasin_core_points")),
                c_field.shape,
                field_ds,
            )
            rep_points = _normalize_points_to_frame(
                _point_list(p1.get("representative_points")),
                c_field.shape,
                field_ds,
            )
            valley_core_points = _normalize_points_to_frame(
                _point_list(p1e.get("primitive_valley_core_link_points")),
                c_field.shape,
                field_ds,
            )
            junction_points = _normalize_points_to_frame(
                _point_list(p1e.get("primitive_junction_node_points")),
                c_field.shape,
                field_ds,
            )

            det = _overlay_components(c_field=c_field, m_field=m_field, args=args, row_core_points=core_points)

            ax.imshow(det["smooth"], cmap="magma", origin="lower", interpolation="nearest")
            ax.contour(det["support"].astype(float), levels=[0.5], colors=["#00E5FF"], linewidths=0.9, zorder=3)
            maxc = int(args.max_overlay_components)
            _draw_components(ax, det["ridge_components"], "Reds", linewidth=1.05, alpha=0.95, zorder=4, max_items=maxc)
            _draw_components(ax, det["valley_components"], "Blues", linewidth=0.85, alpha=0.90, zorder=4, max_items=maxc)
            _draw_components(ax, det["valley_core_link_components"], "winter", linewidth=1.5, alpha=0.95, zorder=5, max_items=maxc)
            _draw_components(ax, det["saddle_components"], "Greens", linewidth=0.9, alpha=0.90, zorder=4, max_items=maxc)
            _draw_components(ax, det["junction_components"], "cividis", linewidth=0.9, alpha=0.85, zorder=4, max_items=maxc)
            _draw_components(ax, det["enclosing_ring_components"], "Purples", linewidth=1.2, alpha=0.95, zorder=5, max_items=maxc)

            p_boundary = _partition_boundary_mask(det["smooth"].shape, det["support"], core_points)
            if p_boundary is not None and int(np.sum(p_boundary)) > 0:
                ax.contour(p_boundary.astype(float), levels=[0.5], colors=["#FFFFFF"], linewidths=0.9, linestyles="--", zorder=5)

            maxp = int(args.max_overlay_points)
            _draw_points(ax, core_points, "tab10", marker="o", size=26, edge="#111111", zorder=8, max_items=maxp)
            _draw_points(ax, sub_points, "Oranges", marker="x", size=24, edge="#111111", zorder=8, max_items=maxp)
            _draw_points(ax, valley_core_points, "winter", marker="D", size=20, edge="#111111", zorder=8, max_items=maxp)
            _draw_points(ax, junction_points, "cividis", marker="P", size=20, edge="#111111", zorder=8, max_items=maxp)
            _draw_points(ax, rep_points, "Greys", marker="*", size=36, edge="#111111", zorder=8, max_items=maxp)

            if one_panel:
                ax.set_title(
                    (
                        f"{str(p1.get('cell') or '?')} {str(p1.get('mode') or '?')} s={step}\n"
                        f"P1d={str(p1d.get('taxonomy_shape_class') or 'na')} | "
                        f"P1e-v3={str(p1e.get('taxonomy_shape_class_v3_projection') or 'na')}\n"
                        f"{_panel_subtitle(p1, p1d, p1e)}"
                    ),
                    fontsize=8,
                )
            else:
                ax.set_title(
                    (
                        f"{str(p1.get('cell') or '?')} {str(p1.get('mode') or '?')} s={step}\n"
                        f"P1d={str(p1d.get('taxonomy_shape_class') or 'na')} | "
                        f"P1e-v3={str(p1e.get('taxonomy_shape_class_v3_projection') or 'na')}"
                    ),
                    fontsize=8,
                )
            # Keep all panels on the same surface frame even when some overlay points
            # are emitted in a wider coordinate system.
            h, w = det["smooth"].shape
            ax.set_xlim(-0.5, float(w) - 0.5)
            ax.set_ylim(-0.5, float(h) - 0.5)
            ax.set_aspect("equal")
            ax.set_xticks([])
            ax.set_yticks([])
            rendered += 1

    legend_handles = [
        Line2D([0], [0], color="#00E5FF", lw=1.6, label="Support"),
        Line2D([0], [0], color=plt.get_cmap("Reds")(0.7), lw=1.6, label="Ridge"),
        Line2D([0], [0], color=plt.get_cmap("Blues")(0.7), lw=1.4, label="Valley"),
        Line2D([0], [0], color=plt.get_cmap("winter")(0.6), lw=1.8, label="Valley core-link"),
        Line2D([0], [0], color=plt.get_cmap("Greens")(0.7), lw=1.4, label="Saddle"),
        Line2D([0], [0], color=plt.get_cmap("cividis")(0.75), lw=1.4, label="Junction"),
        Line2D([0], [0], color=plt.get_cmap("Purples")(0.7), lw=1.6, label="Enclosing ring"),
        Line2D([0], [0], color="#FFFFFF", lw=1.2, ls="--", label="Partition proxy"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor=plt.get_cmap("tab10")(0.2), markeredgecolor="#111111", markersize=6, lw=0, label="Basin core"),
        Line2D([0], [0], marker="x", color=plt.get_cmap("Oranges")(0.75), markersize=6, lw=0, label="Subbasin core"),
        Line2D([0], [0], marker="*", color=plt.get_cmap("Greys")(0.6), markeredgecolor="#111111", markersize=7, lw=0, label="Representative"),
    ]
    if has_legend:
        fig.legend(
            handles=legend_handles,
            loc="center left",
            bbox_to_anchor=(0.835, 0.50),
            ncol=1,
            fontsize=8,
            title="Legend",
            title_fontsize=9,
            frameon=True,
            borderpad=0.6,
            labelspacing=0.5,
            handlelength=1.6,
            handletextpad=0.6,
        )
    fig.suptitle("P23 P1viz-b Topology Checkpoint Panel (P1/P1d/P1e-v3 overlays)", fontsize=12)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180)
    plt.close(fig)

    return {
        "rendered_panels": int(rendered),
        "missing_panels": int(missing),
        "panel_count_expected": int(nrows * ncols),
        "figure_path": str(out_path),
    }


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1viz-b Checkpoint Panel Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- all_pass: `{payload['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for k, v in payload["checks"].items():
        lines.append(f"- `{k}`: `{v}`")
    return "\n".join(lines) + "\n"


def main() -> None:
    args = parse_args()
    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"
    figures = reports / "figures"

    p0_root = resolve_from_root(args.p0_root)
    p1_root = resolve_from_root(args.p1_root)
    p1d_root = resolve_from_root(args.p1d_root)
    p1ev3_root = resolve_from_root(args.p1ev3_root)

    p0_packets_path = p0_root / "reports" / "p23_baseline_packets_v1.jsonl"
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p1d_summary_path = p1d_root / "reports" / "p23_taxonomy_readout_summary_v1.json"
    p1d_rows_path = p1d_root / "reports" / "p23_taxonomy_readout_rows_v1.json"
    p1e_summary_path = p1ev3_root / "reports" / "p23_primitive_composition_observer_v3_summary_v1.json"
    p1e_rows_path = p1ev3_root / "reports" / "p23_primitive_composition_observer_v3_rows_v1.json"

    required = [p0_packets_path, p1_summary_path, p1_rows_path, p1d_summary_path, p1d_rows_path, p1e_summary_path, p1e_rows_path]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing P1viz-b inputs: {[str(p) for p in missing]}")

    row_ids = _parse_csv_strs(args.row_ids)
    steps = _parse_csv_ints(args.steps)
    if not row_ids or not steps:
        raise ValueError("P1viz-b requires non-empty --row-ids and --steps")

    p1_summary = read_json(p1_summary_path)
    p1d_summary = read_json(p1d_summary_path)
    p1e_summary = read_json(p1e_summary_path)
    p1_rows = (read_json(p1_rows_path).get("rows") or [])
    p1d_rows = (read_json(p1d_rows_path).get("rows") or [])
    p1e_rows = (read_json(p1e_rows_path).get("rows") or [])
    if not isinstance(p1_rows, list) or not p1_rows:
        raise ValueError("P1 rows payload missing/empty")
    if not isinstance(p1d_rows, list) or not p1d_rows:
        raise ValueError("P1d rows payload missing/empty")
    if not isinstance(p1e_rows, list) or not p1e_rows:
        raise ValueError("P1e-v3 rows payload missing/empty")

    p1_idx = _rows_index(p1_rows)
    p1d_idx = _rows_index(p1d_rows)
    p1e_idx = _rows_index(p1e_rows)
    case_map = _extract_case_map(p0_packets_path)

    surface_cache: dict[str, dict[int, dict[str, Any]]] = {}
    init_cache: dict[str, np.ndarray | None] = {}
    downsample_cache: dict[str, int] = {}
    for row_id in row_ids:
        meta = case_map.get(row_id) or {}
        telemetry_path = str(meta.get("telemetry_path") or "")
        surface_cache[row_id] = _load_surface_steps(telemetry_path)
        init_cache[row_id] = _load_init_surface(str(meta.get("init_field_path") or ""), str(meta.get("init_field_key") or "C0"))
        downsample_cache[row_id] = _load_field_metric_downsample(telemetry_path)

    figure_paths: list[Path] = []
    all_panel_path = figures / "p23_p1viz_b_checkpoint_panel_execute_cell1_cell4.png"
    panel_info = _render_panel(
        out_path=all_panel_path,
        row_ids=row_ids,
        steps=steps,
        p1_idx=p1_idx,
        p1d_idx=p1d_idx,
        p1e_idx=p1e_idx,
        surface_cache=surface_cache,
        init_cache=init_cache,
        downsample_cache=downsample_cache,
        args=args,
    )
    figure_paths.append(all_panel_path)

    for row_id in row_ids:
        per_case_path = figures / f"p23_p1viz_b_checkpoint_panel_{row_id}.png"
        _render_panel(
            out_path=per_case_path,
            row_ids=[row_id],
            steps=steps,
            p1_idx=p1_idx,
            p1d_idx=p1d_idx,
            p1e_idx=p1e_idx,
            surface_cache=surface_cache,
            init_cache=init_cache,
            downsample_cache=downsample_cache,
            args=args,
        )
        figure_paths.append(per_case_path)

    # P1viz-a: single-step topology plates from the same pre-run artifacts.
    single_step_paths: list[Path] = []
    for row_id in row_ids:
        for step in steps:
            plate_path = figures / "p1viz_a" / f"p23_p1viz_a_plate_{row_id}_s{int(step):04d}.png"
            _render_panel(
                out_path=plate_path,
                row_ids=[row_id],
                steps=[int(step)],
                p1_idx=p1_idx,
                p1d_idx=p1d_idx,
                p1e_idx=p1e_idx,
                surface_cache=surface_cache,
                init_cache=init_cache,
                downsample_cache=downsample_cache,
                args=args,
            )
            single_step_paths.append(plate_path)
            figure_paths.append(plate_path)

    checks = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p1d_all_pass": bool((p1d_summary.get("checks") or {}).get("all_pass")),
        "p1ev3_all_pass": bool((p1e_summary.get("checks") or {}).get("all_pass")),
        "case_map_resolved": all(row_id in case_map for row_id in row_ids),
        "requested_rows_present": all((row_id, int(step)) in p1_idx and (row_id, int(step)) in p1d_idx and (row_id, int(step)) in p1e_idx for row_id in row_ids for step in steps),
        "panels_rendered_complete": int(panel_info["rendered_panels"]) == int(panel_info["panel_count_expected"]),
        "single_step_plates_written": all(p.exists() for p in single_step_paths) and len(single_step_paths) == (len(row_ids) * len(steps)),
        "figures_written": all(p.exists() for p in figure_paths),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    panel_specs = [
        {"row_id": row_id, "steps": [int(s) for s in steps]}
        for row_id in row_ids
    ]
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "phase": "p23_p1viz_b_checkpoint_panel",
            "non_promotion": True,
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
            "p1ev3_root": rel(p1ev3_root),
            "p1ev3_summary_path": rel(p1e_summary_path),
            "p1ev3_summary_sha256": sha256_path(p1e_summary_path),
            "p1ev3_rows_path": rel(p1e_rows_path),
            "p1ev3_rows_sha256": sha256_path(p1e_rows_path),
            "field_metric_downsample_by_row_id": {
                str(k): int(v) for k, v in sorted(downsample_cache.items())
            },
        },
        "panel_specs": panel_specs,
        "counts": {
            "row_id_count": int(len(row_ids)),
            "step_count": int(len(steps)),
            "panel_count_expected": int(panel_info["panel_count_expected"]),
            "rendered_panels": int(panel_info["rendered_panels"]),
            "missing_panels": int(panel_info["missing_panels"]),
            "single_step_plate_count": int(len(single_step_paths)),
            "figure_count": int(len(figure_paths)),
        },
        "figures": [rel(p) for p in figure_paths],
        "figures_sha256": {rel(p): sha256_path(p) for p in figure_paths if p.exists()},
        "panel_spec_digest": canonical_hash(panel_specs),
        "checks": checks,
    }

    summary_json_path = reports / "p23_p1viz_b_checkpoint_panel_summary_v1.json"
    summary_md_path = reports / "p23_p1viz_b_checkpoint_panel_summary_v1.md"
    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))

    artifacts = [summary_json_path, summary_md_path] + figure_paths
    manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "phase": "p23_p1viz_b_checkpoint_panel",
            "non_promotion": True,
        },
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts if p.exists()},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, manifest_payload)

    hash_paths = artifacts + [root_manifest_path]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths) if p.exists()]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()
