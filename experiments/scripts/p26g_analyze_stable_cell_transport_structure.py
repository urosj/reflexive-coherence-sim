#!/usr/bin/env python3
"""Analyze P26G stable-cell transport and structure over saved field dumps.

This is an analysis-only adapter for Paper-24-style structure/transport checks.
It does not run the simulator and does not promote event semantics.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np


JX_KEY = "post_J_postclamp__Jx_field"
JY_KEY = "post_J_postclamp__Jy_field"
JMAG_KEY = "post_J_postclamp__J_mag_field"
J_STEPS_KEY = "post_J_postclamp__Jx_field__steps"
C_KEY = "post_core_pre_closure__C_field"
C_STEPS_KEY = "post_core_pre_closure__C_field__steps"


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(payload, fh, indent=2, sort_keys=True)
        fh.write("\n")


def _basins(spec: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {
        p["name"]: p
        for p in spec.get("primitives", [])
        if p.get("type") == "basin" and "name" in p
    }


def _valleys(spec: dict[str, Any]) -> list[dict[str, Any]]:
    return [p for p in spec.get("primitives", []) if p.get("type") == "valley"]


def _grid(ny: int, nx: int) -> tuple[np.ndarray, np.ndarray]:
    xs = (np.arange(nx, dtype=np.float32) + 0.5) / float(nx)
    ys = (np.arange(ny, dtype=np.float32) + 0.5) / float(ny)
    return np.meshgrid(xs, ys)


def _bezier_points(
    start: list[float], controls: list[list[float]], end: list[float], count: int = 160
) -> tuple[np.ndarray, np.ndarray]:
    pts = np.asarray([start, *controls, end], dtype=np.float32)
    t = np.linspace(0.0, 1.0, count, dtype=np.float32)
    if len(pts) == 4:
        p0, p1, p2, p3 = pts
        one = 1.0 - t[:, None]
        points = one**3 * p0 + 3.0 * one**2 * t[:, None] * p1 + 3.0 * one * t[:, None] ** 2 * p2 + t[:, None] ** 3 * p3
        tangents = (
            3.0 * one**2 * (p1 - p0)
            + 6.0 * one * t[:, None] * (p2 - p1)
            + 3.0 * t[:, None] ** 2 * (p3 - p2)
        )
    elif len(pts) == 3:
        p0, p1, p2 = pts
        one = 1.0 - t[:, None]
        points = one**2 * p0 + 2.0 * one * t[:, None] * p1 + t[:, None] ** 2 * p2
        tangents = 2.0 * one * (p1 - p0) + 2.0 * t[:, None] * (p2 - p1)
    else:
        p0, p1 = pts[0], pts[-1]
        points = p0 + t[:, None] * (p1 - p0)
        tangents = np.repeat((p1 - p0)[None, :], count, axis=0)
    norms = np.linalg.norm(tangents, axis=1)
    norms[norms == 0.0] = 1.0
    tangents = tangents / norms[:, None]
    return points, tangents


def _path_mask_and_tangent(
    valley: dict[str, Any],
    basins: dict[str, dict[str, Any]],
    x: np.ndarray,
    y: np.ndarray,
) -> dict[str, Any]:
    start = basins[valley["from"]]["center"]
    end = basins[valley["to"]]["center"]
    points, tangents = _bezier_points(start, valley.get("control_points", []), end)
    px = x[..., None] - points[:, 0]
    py = y[..., None] - points[:, 1]
    d2 = px * px + py * py
    nearest = np.argmin(d2, axis=2)
    dist = np.sqrt(np.take_along_axis(d2, nearest[..., None], axis=2)[..., 0])
    tx = tangents[nearest, 0]
    ty = tangents[nearest, 1]
    pixel = 1.0 / max(x.shape)
    authored_width = float(valley.get("width", pixel))
    audit_width = max(authored_width, 1.5 * pixel)
    channel = dist <= audit_width
    collar = (dist > audit_width * 1.5) & (dist <= audit_width * 4.0)
    return {
        "name": valley["name"],
        "from": valley["from"],
        "to": valley["to"],
        "authored_width": authored_width,
        "audit_width": audit_width,
        "channel_mask": channel,
        "collar_mask": collar,
        "tx": tx,
        "ty": ty,
    }


def _circle_mask(center: list[float], radius: float, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return (x - float(center[0])) ** 2 + (y - float(center[1])) ** 2 <= float(radius) ** 2


def _step_window(steps: np.ndarray, name: str) -> np.ndarray:
    if name == "early":
        return steps <= 200
    if name == "mid":
        return (steps > 200) & (steps <= 400)
    if name == "tail":
        return steps > 400
    raise ValueError(name)


def _safe_mean(values: np.ndarray) -> float:
    if values.size == 0:
        return 0.0
    return float(np.nanmean(values))


def _safe_ratio(num: float, den: float) -> float:
    if abs(den) < 1e-12:
        return 0.0
    return float(num / den)


def _summarize_by_window(series: np.ndarray, steps: np.ndarray) -> dict[str, float]:
    out: dict[str, float] = {}
    for window in ("early", "mid", "tail"):
        mask = _step_window(steps, window)
        out[window] = _safe_mean(series[mask])
    out["tail_to_early_ratio"] = _safe_ratio(out["tail"], out["early"])
    return out


def _parse_run_summary(path: Path) -> dict[str, Any]:
    summary: dict[str, Any] = {}
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("stage") == "run_summary":
                summary = row
    return {
        "appendix_c_event_positive_fraction": float(summary.get("appendix_c_event_positive_fraction", 0.0) or 0.0),
        "appendix_c_action_positive_fraction": float(summary.get("appendix_c_action_positive_fraction", 0.0) or 0.0),
        "appendix_c_split_execution_eligible_fraction": float(summary.get("appendix_c_split_execution_eligible_fraction", 0.0) or 0.0),
        "appendix_c_split_prepare_action_fraction": float(summary.get("appendix_c_split_prepare_action_fraction", 0.0) or 0.0),
        "normal_form_authoritative_fit_ok_fraction": float(summary.get("normal_form_authoritative_fit_ok_fraction", 0.0) or 0.0),
        "normal_form_sigma080_mu_positive_fraction": float(summary.get("normal_form_sigma080_mu_positive_fraction", 0.0) or 0.0),
        "dt_min": float(summary.get("dt_min", 0.0) or 0.0),
        "dt_median": float(summary.get("dt_median", 0.0) or 0.0),
    }


def _analyze_run(
    run: dict[str, Any],
    path_infos: list[dict[str, Any]],
    component_masks: dict[str, np.ndarray],
) -> dict[str, Any]:
    field_path = Path(run["field_dump"])
    z = np.load(field_path)
    jx = z[JX_KEY].astype(np.float64)
    jy = z[JY_KEY].astype(np.float64)
    jmag = z[JMAG_KEY].astype(np.float64)
    jsteps = z[J_STEPS_KEY].astype(np.int64)
    c = z[C_KEY].astype(np.float64)
    csteps = z[C_STEPS_KEY].astype(np.int64)

    path_reports: list[dict[str, Any]] = []
    for info in path_infos:
        channel = info["channel_mask"]
        collar = info["collar_mask"]
        tx = info["tx"]
        ty = info["ty"]
        dot = jx * tx[None, :, :] + jy * ty[None, :, :]
        channel_mag = np.asarray([_safe_mean(frame[channel]) for frame in jmag], dtype=np.float64)
        collar_mag = np.asarray([_safe_mean(frame[collar]) for frame in jmag], dtype=np.float64)
        abs_tangent = np.asarray([_safe_mean(np.abs(frame[channel])) for frame in dot], dtype=np.float64)
        signed_tangent = np.asarray([_safe_mean(frame[channel]) for frame in dot], dtype=np.float64)
        alignment = np.asarray(
            [
                _safe_mean(np.abs(dot[i][channel]) / (jmag[i][channel] + 1e-12))
                for i in range(jmag.shape[0])
            ],
            dtype=np.float64,
        )
        path_reports.append(
            {
                "path_name": info["name"],
                "from": info["from"],
                "to": info["to"],
                "authored_width": info["authored_width"],
                "audit_width": info["audit_width"],
                "channel_pixel_count": int(np.count_nonzero(channel)),
                "collar_pixel_count": int(np.count_nonzero(collar)),
                "j_mag_channel": _summarize_by_window(channel_mag, jsteps),
                "j_mag_collar": _summarize_by_window(collar_mag, jsteps),
                "channel_preference_ratio_tail": _safe_ratio(
                    _safe_mean(channel_mag[_step_window(jsteps, "tail")]),
                    _safe_mean(collar_mag[_step_window(jsteps, "tail")]),
                ),
                "abs_tangent_flux": _summarize_by_window(abs_tangent, jsteps),
                "signed_tangent_flux": _summarize_by_window(signed_tangent, jsteps),
                "directional_consistency_tail": _safe_ratio(
                    abs(_safe_mean(signed_tangent[_step_window(jsteps, "tail")])),
                    _safe_mean(abs_tangent[_step_window(jsteps, "tail")]),
                ),
                "alignment_abs_cosine": _summarize_by_window(alignment, jsteps),
            }
        )

    component_reports: list[dict[str, Any]] = []
    for name, mask in component_masks.items():
        mass = np.asarray([float(np.nansum(frame[mask])) for frame in c], dtype=np.float64)
        mean = np.asarray([_safe_mean(frame[mask]) for frame in c], dtype=np.float64)
        tail = c[_step_window(csteps, "tail")]
        early = c[_step_window(csteps, "early")]
        component_reports.append(
            {
                "component_name": name,
                "pixel_count": int(np.count_nonzero(mask)),
                "c_mass": _summarize_by_window(mass, csteps),
                "c_mean": _summarize_by_window(mean, csteps),
                "tail_mean": _safe_mean(tail[:, mask]) if tail.size else 0.0,
                "early_mean": _safe_mean(early[:, mask]) if early.size else 0.0,
            }
        )

    carrier = component_masks.get("cell3_loop_cell_carrier")
    shape_report: dict[str, Any] = {}
    if carrier is not None:
        first = c[0][carrier]
        last = c[-1][carrier]
        if np.std(first) > 1e-12 and np.std(last) > 1e-12:
            corr = float(np.corrcoef(first, last)[0, 1])
        else:
            corr = 0.0
        shape_report = {
            "carrier_first_last_correlation": corr,
            "carrier_tail_mean": _safe_mean(c[_step_window(csteps, "tail")][:, carrier]),
            "carrier_early_mean": _safe_mean(c[_step_window(csteps, "early")][:, carrier]),
        }
        shape_report["carrier_tail_to_early_mean_ratio"] = _safe_ratio(
            shape_report["carrier_tail_mean"], shape_report["carrier_early_mean"]
        )

    hook_stream = Path(run["hook_stream"])
    return {
        "run_id": run["run_id"],
        "seed": run.get("seed"),
        "perturbation": run.get("perturbation"),
        "field_dump": str(field_path),
        "hook_stream": str(hook_stream),
        "runtime_summary": _parse_run_summary(hook_stream),
        "path_reports": path_reports,
        "component_reports": component_reports,
        "shape_report": shape_report,
    }


def _aggregate_path_reports(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_name: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        for report in run["path_reports"]:
            by_name.setdefault(report["path_name"], []).append(report)
    out = []
    for name, reports in sorted(by_name.items()):
        pref = [r["channel_preference_ratio_tail"] for r in reports]
        align = [r["alignment_abs_cosine"]["tail"] for r in reports]
        cons = [r["directional_consistency_tail"] for r in reports]
        out.append(
            {
                "path_name": name,
                "path_group": "hub_branch" if "_branch_" in name else "cell3_channel",
                "tail_channel_preference_ratio_mean": _safe_mean(np.asarray(pref)),
                "tail_alignment_abs_cosine_mean": _safe_mean(np.asarray(align)),
                "tail_directional_consistency_mean": _safe_mean(np.asarray(cons)),
                "tail_preference_min": float(np.min(pref)) if pref else 0.0,
                "tail_alignment_min": float(np.min(align)) if align else 0.0,
                "run_count": len(reports),
            }
        )
    return out


def _aggregate_component_reports(runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_name: dict[str, list[dict[str, Any]]] = {}
    for run in runs:
        for report in run["component_reports"]:
            by_name.setdefault(report["component_name"], []).append(report)
    out = []
    for name, reports in sorted(by_name.items()):
        ratios = [r["c_mass"]["tail_to_early_ratio"] for r in reports]
        means = [r["c_mean"]["tail"] for r in reports]
        out.append(
            {
                "component_name": name,
                "tail_to_early_c_mass_ratio_mean": _safe_mean(np.asarray(ratios)),
                "tail_to_early_c_mass_ratio_min": float(np.min(ratios)) if ratios else 0.0,
                "tail_c_mean_mean": _safe_mean(np.asarray(means)),
                "run_count": len(reports),
            }
        )
    return out


def analyze(spec_path: Path, manifest_path: Path, out_path: Path) -> dict[str, Any]:
    spec = _load_json(spec_path)
    manifest = _load_json(manifest_path)
    basins = _basins(spec)
    valleys = _valleys(spec)

    sample_field = Path(manifest["runs"][0]["field_dump"])
    with np.load(sample_field) as z:
        ny, nx = z[C_KEY].shape[1:]
    x, y = _grid(ny, nx)
    path_infos = [_path_mask_and_tangent(v, basins, x, y) for v in valleys]

    component_names = [
        "cell3_loop_cell_carrier",
        "central_30ac_nucleus",
        "west_organelle_pressure_baffle",
        "east_organelle_pressure_baffle",
        "south_organelle_pressure_baffle",
        "cell4_pressure_neutral_routing_hub",
    ]
    component_masks = {
        name: _circle_mask(basins[name]["center"], float(basins[name]["radius"]), x, y)
        for name in component_names
        if name in basins
    }

    run_reports = [_analyze_run(run, path_infos, component_masks) for run in manifest["runs"]]
    path_summary = _aggregate_path_reports(run_reports)
    component_summary = _aggregate_component_reports(run_reports)
    leakage = [
        r["runtime_summary"]["appendix_c_event_positive_fraction"]
        + r["runtime_summary"]["appendix_c_action_positive_fraction"]
        + r["runtime_summary"]["appendix_c_split_execution_eligible_fraction"]
        + r["runtime_summary"]["appendix_c_split_prepare_action_fraction"]
        for r in run_reports
    ]
    path_pref_values = [p["tail_channel_preference_ratio_mean"] for p in path_summary]
    path_align_values = [p["tail_alignment_abs_cosine_mean"] for p in path_summary]
    path_pref_min_values = [p["tail_preference_min"] for p in path_summary]
    path_dir_values = [p["tail_directional_consistency_mean"] for p in path_summary]
    carrier_corr = [r["shape_report"].get("carrier_first_last_correlation", 0.0) for r in run_reports]
    component_ratio_mins = [c["tail_to_early_c_mass_ratio_min"] for c in component_summary]

    transport_class = "transport_indeterminate"
    if path_pref_values and min(path_pref_min_values) >= 1.05 and min(path_align_values) >= 0.60:
        transport_class = "robust_transport_aligned_non_directed"
    elif path_pref_values and min(path_pref_values) >= 1.05 and min(path_align_values) >= 0.60:
        transport_class = "mean_transport_aligned_non_directed"
    elif path_pref_values and sum(1 for v in path_pref_values if v >= 1.05) >= max(1, math.ceil(0.70 * len(path_pref_values))):
        transport_class = "partial_transport_aligned_mixed_paths"
    elif path_pref_values and max(path_pref_values) < 1.05:
        transport_class = "no_preferential_channel_transport_detected"
    if transport_class.endswith("non_directed") and path_dir_values and max(path_dir_values) >= 0.45:
        transport_class = transport_class.replace("non_directed", "directionally_biased")

    structure_class = "structure_preservation_indeterminate"
    if leakage and max(leakage) == 0.0 and component_ratio_mins and min(component_ratio_mins) >= 0.55:
        structure_class = "stable_structure_preserved_under_relaxation"
    elif leakage and max(leakage) > 0.0:
        structure_class = "appendix_c_leakage_detected"

    report = {
        "schema_id": "p26g_stable_cell_transport_structure_audit_v1",
        "schema_version": "1.0.0",
        "paper_id": "P26G",
        "step_id": "33-E",
        "analysis_mode": "artifact_only_no_new_simulation",
        "empirical_authority": {
            "primary": [
                "24F RC system-properties exploration",
                "24A/24B canonical window/checkpoint discipline",
                "24H reuse-first discovery discipline",
            ],
            "claim_boundary": [
                "25C claim language reference",
                "25D authority order",
                "25E evidence-class mapping",
                "25G fixed-substrate projection caution",
                "25O counterexample preservation",
            ],
        },
        "source": {
            "landscape_spec": str(spec_path),
            "campaign_manifest": str(manifest_path),
            "campaign_id": manifest.get("campaign_id"),
            "runtime_code_surface": manifest.get("runtime_code_surface"),
            "run_count": len(run_reports),
            "field_resolution_used": [ny, nx],
        },
        "window_policy": {
            "early_window": "steps <= 200",
            "mid_window": "200 < steps <= 400",
            "tail_persistence_window": "steps > 400, aligned to P24 persistence-window minimum >=200 observed steps",
        },
        "path_summary": path_summary,
        "component_summary": component_summary,
        "run_reports": run_reports,
        "verdict": {
            "structure_class": structure_class,
            "transport_class": transport_class,
            "max_appendix_c_leakage_sum": float(max(leakage)) if leakage else 0.0,
            "min_carrier_first_last_correlation": float(min(carrier_corr)) if carrier_corr else 0.0,
            "min_component_tail_to_early_c_mass_ratio": float(min(component_ratio_mins)) if component_ratio_mins else 0.0,
            "max_path_directional_consistency": float(max(path_dir_values)) if path_dir_values else 0.0,
            "allowed_interpretation": "stable retained-control geometry; transport wording must preserve robust/mean/partial and directed/non-directed qualifiers from transport_class",
            "blocked_interpretation": "no semantic routing, transfer, spark, collapse, commitment, or graph-equivalent loop claim",
        },
    }
    _write_json(out_path, report)
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--landscape-spec", required=True, type=Path)
    parser.add_argument("--campaign-manifest", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    report = analyze(args.landscape_spec, args.campaign_manifest, args.out)
    verdict = report["verdict"]
    print(
        f"{report['source']['campaign_id']}: "
        f"structure={verdict['structure_class']} transport={verdict['transport_class']} "
        f"runs={report['source']['run_count']}"
    )


if __name__ == "__main__":
    main()
