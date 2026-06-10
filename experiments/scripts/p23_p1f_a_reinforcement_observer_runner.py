#!/usr/bin/env python3
"""P23/P1f-a basin reinforcement observer (observable emission).

Diagnostic-only, explore-only observer that emits per-step reinforcement
observables attached to detector-valid basin/topology objects.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Any

from p23_lib import (
    canonical_hash,
    ensure_output_root,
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

SUMMARY_SCHEMA_ID = "p23_p1f_reinforcement_observer_summary_v1"
ROWS_SCHEMA_ID = "p23_p1f_reinforcement_observer_rows_v1"
RUNNER_POLICY_ID = "p23_p1f_reinforcement_observer_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S224-p1f-a-reinforcement-observer-adapt50-s213-bothcells1000-2026-03-30-r1"
DEFAULT_P1_ROOT = "outputs/p23/S215-p1-basin-observer-adapt50-s213-bothcells1000-2026-03-30-r1"
DEFAULT_P1D_ROOT = "outputs/p23/S221-p1d-taxonomy-readout-adapt50-s213-bothcells1000-2026-03-30-r3"
DEFAULT_P1E_ROOT = "outputs/p23/S222-p1e-v3-primitive-composition-observer-adapt50-s213-bothcells1000-2026-03-30-r4"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

OBSERVABLE_FIELDS = [
    "reinforce_barrier_depth_obs",
    "reinforce_separator_depth_obs",
    "reinforce_escape_cost_obs",
    "reinforce_curvature_obs",
    "reinforce_softmode_margin_obs",
    "reinforce_basin_sharpness_obs",
    "reinforce_basin_area_obs",
    "reinforce_support_area_obs",
    "reinforce_subbasin_area_obs",
    "reinforce_area_ratio_obs",
    "reinforce_outside_depletion_obs",
    "reinforce_neighbor_contrast_obs",
    "reinforce_flux_supply_margin_obs",
    "reinforce_topology_complexity_obs",
    "reinforce_channel_routing_obs",
    "reinforce_enclosure_strength_obs",
]


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p1d-root", default=DEFAULT_P1D_ROOT)
    ap.add_argument("--p1e-root", default=DEFAULT_P1E_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument("--compare-summary-path", default="")
    ap.add_argument("--early-window-end", type=int, default=100)
    ap.add_argument("--post-activation-span", type=int, default=100)
    ap.add_argument("--dt-drop-threshold-ratio", type=float, default=0.85)
    ap.add_argument("--dt-drop-baseline-steps", type=int, default=30)
    ap.add_argument("--dt-drop-max-span", type=int, default=80)
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1/P1d/P1e summaries are non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1f-a Reinforcement Observer Summary",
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


def _load_rows_payload(path: Path, key: str) -> list[dict[str, Any]]:
    payload = read_json(path)
    rows = payload.get(key)
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"Rows payload missing/empty: {path}")
    return rows


def _rows_index(rows: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        out[(str(row.get("row_id") or ""), int(row.get("step") or 0))] = row
    return out


def _safe_float(v: Any, default: float = 0.0) -> float:
    try:
        if v is None:
            return float(default)
        return float(v)
    except (TypeError, ValueError):
        return float(default)


def _window_for_case(
    case_rows: list[tuple[int, dict[str, Any]]],
    *,
    early_window_end: int,
    post_activation_span: int,
    dt_drop_threshold_ratio: float,
    dt_drop_baseline_steps: int,
    dt_drop_max_span: int,
) -> dict[str, int | None]:
    steps = [int(s) for s, _ in case_rows]
    if not steps:
        return {
            "early_start": None,
            "early_end": None,
            "dt_drop_start": None,
            "dt_drop_end": None,
            "post_activation_start": None,
            "post_activation_end": None,
            "checkpoint_700": 700,
            "checkpoint_1000": 1000,
        }

    step_to_row = {int(s): r for s, r in case_rows}
    first = int(min(steps))
    last = int(max(steps))
    early_start = first
    early_end = int(min(last, max(first, int(early_window_end))))

    dt_samples = [(_safe_float(step_to_row[s].get("dt")), s) for s in steps]
    baseline = [v for v, s in dt_samples if s <= first + max(1, int(dt_drop_baseline_steps))]
    baseline_mean = float(sum(baseline) / len(baseline)) if baseline else 0.0
    dt_drop_start = None
    dt_drop_end = None
    if baseline_mean > 0.0:
        thr = baseline_mean * float(dt_drop_threshold_ratio)
        for v, s in dt_samples:
            if v <= thr:
                dt_drop_start = int(s)
                break
        if dt_drop_start is not None:
            dt_drop_end = int(min(last, dt_drop_start + max(1, int(dt_drop_max_span))))
            for v, s in dt_samples:
                if s <= dt_drop_start:
                    continue
                if v >= thr:
                    dt_drop_end = int(s)
                    break

    activation_step = None
    for s in steps:
        st = str(step_to_row[s].get("appendix_c_split_status") or "none")
        if st == "split_executed":
            activation_step = int(s) + 1
            break
    if activation_step is None:
        for s in steps:
            ev = str(step_to_row[s].get("transition_event") or "none")
            if ev == "N_basin_to_N_basin_plus_1":
                activation_step = int(s) + 1
                break

    post_start = activation_step
    post_end = None
    if activation_step is not None:
        post_end = int(min(last, activation_step + max(1, int(post_activation_span))))

    return {
        "early_start": int(early_start),
        "early_end": int(early_end),
        "dt_drop_start": dt_drop_start,
        "dt_drop_end": dt_drop_end,
        "post_activation_start": post_start,
        "post_activation_end": post_end,
        "checkpoint_700": 700,
        "checkpoint_1000": 1000,
    }


def _window_flag(step: int, lo: int | None, hi: int | None) -> bool:
    if lo is None or hi is None:
        return False
    return int(lo) <= int(step) <= int(hi)


def _observable_payload(p1: dict[str, Any], p1d: dict[str, Any], p1e: dict[str, Any]) -> tuple[dict[str, float], dict[str, bool]]:
    basin_count = int(p1.get("basin_region_count") or 0)
    sub_count = int(p1.get("subbasin_candidate_count") or 0)
    support_count = int(p1.get("support_component_count") or 0)
    area_metric = _safe_float(p1.get("area_metric_proxy"), 0.0)
    support_q = _safe_float(p1.get("support_quantity_q"), 0.0)
    barrier = _safe_float(p1.get("prominence_barrier_metric_proxy"), 0.0)
    neck_bridge = _safe_float(p1.get("neck_bridge_metric_proxy"), 0.0)
    c_max = _safe_float(p1.get("c_max"), 0.0)
    c_rms = _safe_float(p1.get("c_rms"), 0.0)
    p2r = _safe_float(p1.get("p2r_c"), 0.0)
    sep = str(p1d.get("separator_completeness_status") or "none")
    junction_status = str(p1d.get("junction_connectivity_status") or "none")
    rel_edges = _safe_float(p1d.get("topology_relation_edge_count"), 0.0)
    route_rel = str(p1e.get("relation_routes_via_junction_channel_a_channel_b") or "none")
    rel_sep = str(p1e.get("relation_separates_ridge_region_i_region_j") or "none")
    jn = _safe_float(p1e.get("primitive_junction_node_count"), 0.0)
    valleys = _safe_float(p1e.get("primitive_valley_channel_count"), 0.0)
    rings = _safe_float(p1e.get("primitive_enclosing_ring_count"), 0.0)
    walls = _safe_float(p1e.get("primitive_ridge_wall_count"), 0.0)
    topo_edges = _safe_float(p1e.get("primitive_composition_relation_edge_count"), 0.0)
    plateau_flat = _safe_float(p1e.get("plateau_gradient_flatness_score"), 0.0)

    sep_depth = 1.0 if sep == "complete" else (0.5 if sep == "candidate" else 0.0)
    if rel_sep == "complete":
        sep_depth = max(sep_depth, 1.0)
    elif rel_sep == "candidate":
        sep_depth = max(sep_depth, 0.5)

    basin_area = max(area_metric, float(basin_count))
    support_area = max(support_q, float(support_count))
    sub_area = float(sub_count)
    area_ratio = basin_area / max(support_area, 1e-12)
    curvature = max(0.0, p2r)
    softmode_margin = max(0.0, abs(c_max - c_rms))
    sharpness = max(0.0, c_max / max(c_rms, 1e-12))
    outside_depletion = max(0.0, support_area - basin_area)
    neighbor_contrast = max(0.0, barrier - neck_bridge)
    flux_supply_margin = max(0.0, c_max - plateau_flat)
    topology_complexity = max(0.0, topo_edges + jn + 0.5 * valleys + 0.5 * rings)
    channel_routing = max(
        0.0,
        valleys + jn + (1.0 if route_rel in {"candidate", "present"} else 0.0),
    )
    enclosure_strength = max(0.0, rings + walls + (0.5 if junction_status in {"candidate", "present"} else 0.0))
    escape_cost = max(0.0, barrier * (1.0 + sep_depth))

    obs = {
        "reinforce_barrier_depth_obs": float(barrier),
        "reinforce_separator_depth_obs": float(sep_depth),
        "reinforce_escape_cost_obs": float(escape_cost),
        "reinforce_curvature_obs": float(curvature),
        "reinforce_softmode_margin_obs": float(softmode_margin),
        "reinforce_basin_sharpness_obs": float(sharpness),
        "reinforce_basin_area_obs": float(basin_area),
        "reinforce_support_area_obs": float(support_area),
        "reinforce_subbasin_area_obs": float(sub_area),
        "reinforce_area_ratio_obs": float(area_ratio),
        "reinforce_outside_depletion_obs": float(outside_depletion),
        "reinforce_neighbor_contrast_obs": float(neighbor_contrast),
        "reinforce_flux_supply_margin_obs": float(flux_supply_margin),
        "reinforce_topology_complexity_obs": float(topology_complexity),
        "reinforce_channel_routing_obs": float(channel_routing),
        "reinforce_enclosure_strength_obs": float(enclosure_strength),
    }
    valid = {f"{k}_valid": bool(math.isfinite(v)) for k, v in obs.items()}
    return obs, valid


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    p1d_rows: list[dict[str, Any]],
    p1e_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    args: argparse.Namespace,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    p1_idx = _rows_index(p1_rows)
    p1d_idx = _rows_index(p1d_rows)
    p1e_idx = _rows_index(p1e_rows)
    keys = sorted(set(p1_idx.keys()) & set(p1d_idx.keys()) & set(p1e_idx.keys()))
    join_missing_count = len(set(p1_idx.keys()) - set(keys)) + len(set(p1d_idx.keys()) - set(keys)) + len(set(p1e_idx.keys()) - set(keys))

    per_case: dict[str, list[tuple[int, dict[str, Any], dict[str, Any], dict[str, Any]]]] = {}
    for row_id, step in keys:
        per_case.setdefault(row_id, []).append((step, p1_idx[(row_id, step)], p1d_idx[(row_id, step)], p1e_idx[(row_id, step)]))

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for row_id in sorted(per_case):
        rows = sorted(per_case[row_id], key=lambda t: t[0])
        p1_case_rows = [(s, p1) for s, p1, _, _ in rows]
        window = _window_for_case(
            p1_case_rows,
            early_window_end=int(args.early_window_end),
            post_activation_span=int(args.post_activation_span),
            dt_drop_threshold_ratio=float(args.dt_drop_threshold_ratio),
            dt_drop_baseline_steps=int(args.dt_drop_baseline_steps),
            dt_drop_max_span=int(args.dt_drop_max_span),
        )

        valid_obs_count = 0
        for step, p1, p1d, p1e in rows:
            step_i = int(step)
            support_lineage = p1.get("support_component_id_lineage") or []
            basin_lineage = p1.get("basin_region_id_lineage") or []
            support_id = str(support_lineage[0]) if support_lineage else f"{row_id}::support:0"
            basin_id = str(basin_lineage[0]) if basin_lineage else ""
            basin_count = int(p1.get("basin_region_count") or 0)
            sub_count = int(p1.get("subbasin_candidate_count") or 0)
            sep = str(p1d.get("separator_completeness_status") or "none")

            object_kind = "support_component"
            object_id = support_id
            if basin_count >= 2 and sep in {"candidate", "complete"}:
                object_kind = "daughter_pair"
                object_id = f"{row_id}::daughter_pair"
            elif sub_count >= 1:
                object_kind = "subbasin_candidate"
                object_id = basin_id or f"{row_id}::subbasin"
            elif basin_id:
                object_kind = "basin_region"
                object_id = basin_id
            elif sep in {"candidate", "complete"}:
                object_kind = "separator_candidate"
                object_id = f"{row_id}::separator"

            obs, valid = _observable_payload(p1, p1d, p1e)
            valid_obs_count += sum(1 for k in valid if valid[k])

            out_rows.append(
                {
                    "schema_id": "p23_p1f_reinforcement_observer_row_v1",
                    "row_id": row_id,
                    "cell": str(p1.get("cell") or ""),
                    "mode": str(p1.get("mode") or ""),
                    "step": step_i,
                    "adapt_interval": p1.get("domain_adapt_interval"),
                    "authoritative_case": bool(p1.get("authoritative_case")),
                    "probe_case": bool(p1.get("non_authoritative_probe_case")),
                    "support_component_id": support_id,
                    "basin_region_id": basin_id,
                    "taxonomy_shape_class": str(p1d.get("taxonomy_shape_class") or ""),
                    "reinforcement_object_kind": object_kind,
                    "reinforcement_object_id": object_id,
                    "window_early_flag": _window_flag(step_i, window["early_start"], window["early_end"]),
                    "window_dt_drop_flag": _window_flag(step_i, window["dt_drop_start"], window["dt_drop_end"]),
                    "window_post_activation_flag": _window_flag(step_i, window["post_activation_start"], window["post_activation_end"]),
                    "window_checkpoint_700_flag": step_i == 700,
                    "window_checkpoint_1000_flag": step_i == 1000,
                    "appendix_c_split_status": str(p1.get("appendix_c_split_status") or "none"),
                    "lineage_ref": {
                        "support_component_id_lineage": support_lineage,
                        "basin_region_id_lineage": basin_lineage,
                    },
                    "policy_ids": {
                        "p23_reinforcement_observer_policy_id": RUNNER_POLICY_ID,
                        "p23_reinforcement_observable_panel_policy_id": str(
                            pids.get("p23_reinforcement_observable_panel_policy_id")
                            or "p23_reinforcement_observable_panel_policy_v1"
                        ),
                        "p23_reinforcement_smoothing_policy_id": str(
                            pids.get("p23_reinforcement_smoothing_policy_id")
                            or "p23_reinforcement_smoothing_policy_v1"
                        ),
                        "p23_reinforcement_derivative_policy_id": str(
                            pids.get("p23_reinforcement_derivative_policy_id")
                            or "p23_reinforcement_derivative_policy_v1"
                        ),
                        "p23_reinforcement_window_policy_id": str(
                            pids.get("p23_reinforcement_window_policy_id")
                            or "p23_reinforcement_window_policy_v1"
                        ),
                        "p23_reinforcement_object_attachment_policy_id": str(
                            pids.get("p23_reinforcement_object_attachment_policy_id")
                            or "p23_reinforcement_object_attachment_policy_v1"
                        ),
                        "analysis_surface_policy_id": str(
                            p1.get("analysis_surface_policy_id")
                            or pids.get("p23_analysis_surface_policy_id")
                            or ""
                        ),
                        "hessian_surface_id": str(pids.get("p23_hessian_surface_id") or ""),
                        "representative_point_policy_id": str(
                            p1.get("representative_point_policy_id")
                            or pids.get("p23_representative_point_policy_id")
                            or ""
                        ),
                        "component_lineage_match_policy_id": str(
                            pids.get("p23_component_lineage_match_policy_id") or ""
                        ),
                        "basin_region_lineage_match_policy_id": str(
                            pids.get("p23_basin_region_lineage_match_policy_id") or ""
                        ),
                        "primitive_composition_policy_id": str(
                            p1e.get("primitive_composition_observer_policy_id")
                            or pids.get("p23_primitive_composition_v2_policy_id")
                            or pids.get("p23_primitive_composition_policy_id")
                            or ""
                        ),
                    },
                    **obs,
                    "observable_validity_flags": valid,
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )

        first = rows[0][1]
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(first.get("cell") or ""),
                "mode": str(first.get("mode") or ""),
                "authoritative_case": bool(first.get("authoritative_case")),
                "probe_case": bool(first.get("non_authoritative_probe_case")),
                "adapt_interval": first.get("domain_adapt_interval"),
                "steps_total": len(rows),
                "window_contract": window,
                "observable_valid_entries": int(valid_obs_count),
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"]), str(r["reinforcement_object_id"])))
    case_summaries.sort(key=lambda r: str(r["row_id"]))
    return out_rows, case_summaries, int(join_missing_count)


def _window_stats(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    windows = [
        ("early", "window_early_flag"),
        ("dt_drop", "window_dt_drop_flag"),
        ("post_activation", "window_post_activation_flag"),
        ("checkpoint_700", "window_checkpoint_700_flag"),
        ("checkpoint_1000", "window_checkpoint_1000_flag"),
    ]
    for name, flag_key in windows:
        ws = [r for r in rows if bool(r.get(flag_key))]
        out[name] = {
            "count": len(ws),
            "means": {
                f: (sum(_safe_float(r.get(f), 0.0) for r in ws) / len(ws) if ws else 0.0)
                for f in (
                    "reinforce_barrier_depth_obs",
                    "reinforce_curvature_obs",
                    "reinforce_support_area_obs",
                    "reinforce_topology_complexity_obs",
                    "reinforce_outside_depletion_obs",
                )
            },
        }
    return out


def _envelope_summary(case_summaries: list[dict[str, Any]], expected_envelopes: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {
        env: {"case_count": 0, "authoritative_case_count": 0, "probe_case_count": 0, "steps_total": 0}
        for env in expected_envelopes
    }
    for case in case_summaries:
        env = "domain_adapt_interval_3" if int(case.get("adapt_interval") or 0) == 3 else "domain_adapt_interval_50"
        out.setdefault(env, {"case_count": 0, "authoritative_case_count": 0, "probe_case_count": 0, "steps_total": 0})
        bucket = out[env]
        bucket["case_count"] += 1
        bucket["steps_total"] += int(case.get("steps_total") or 0)
        if bool(case.get("authoritative_case")):
            bucket["authoritative_case_count"] += 1
        if bool(case.get("probe_case")):
            bucket["probe_case_count"] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P1f-a")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p1d_root = resolve_from_root(args.p1d_root)
    p1e_root = resolve_from_root(args.p1e_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p1d_summary_path = p1d_root / "reports" / "p23_taxonomy_readout_summary_v1.json"
    p1d_rows_path = p1d_root / "reports" / "p23_taxonomy_readout_rows_v1.json"
    p1e_summary_path = p1e_root / "reports" / "p23_primitive_composition_observer_v3_summary_v1.json"
    p1e_rows_path = p1e_root / "reports" / "p23_primitive_composition_observer_v3_rows_v1.json"

    required = [
        p1_summary_path,
        p1_rows_path,
        p1d_summary_path,
        p1d_rows_path,
        p1e_summary_path,
        p1e_rows_path,
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing required inputs: {missing}")

    p1_summary = read_json(p1_summary_path)
    p1d_summary = read_json(p1d_summary_path)
    p1e_summary = read_json(p1e_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary not green")
    if (not bool(args.allow_upstream_nongreen)) and bool((p1d_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1d summary not green")
    if (not bool(args.allow_upstream_nongreen)) and bool((p1e_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1e summary not green")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    pids = (read_json(policy_ids_path).get("p23_policy_ids") or {})
    policy_bundle = read_json(policy_bundle_path)

    p1_rows = _load_rows_payload(p1_rows_path, "rows")
    p1d_rows = _load_rows_payload(p1d_rows_path, "rows")
    p1e_rows = _load_rows_payload(p1e_rows_path, "rows")
    rows, case_summaries, join_missing_count = _build_rows(
        p1_rows=p1_rows,
        p1d_rows=p1d_rows,
        p1e_rows=p1e_rows,
        pids=pids,
        args=args,
    )

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]
    envelope_summary = _envelope_summary(case_summaries, expected_envelopes)

    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        grouped.setdefault(str(row.get("row_id") or ""), []).append(row)
    case_window_summaries = [
        {
            "row_id": rid,
            "window_stats": _window_stats(sorted(gr, key=lambda r: int(r["step"]))),
        }
        for rid, gr in sorted(grouped.items())
    ]

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "reinforcement_object_id": r["reinforcement_object_id"],
                "taxonomy_shape_class": r["taxonomy_shape_class"],
                "observables": {k: r[k] for k in OBSERVABLE_FIELDS},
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
        "p1e_all_pass": bool((p1e_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "row_join_complete": int(join_missing_count) == 0,
        "all_observable_fields_emitted": all(all(k in r for k in OBSERVABLE_FIELDS) for r in rows),
        "observable_validity_flags_emitted": all(isinstance(r.get("observable_validity_flags"), dict) for r in rows),
        "policy_lineage_emitted": all(
            isinstance(r.get("policy_ids"), dict)
            and str((r.get("policy_ids") or {}).get("analysis_surface_policy_id") or "") != ""
            and str((r.get("policy_ids") or {}).get("representative_point_policy_id") or "") != ""
            and str((r.get("policy_ids") or {}).get("component_lineage_match_policy_id") or "") != ""
            and str((r.get("policy_ids") or {}).get("basin_region_lineage_match_policy_id") or "") != ""
            and str((r.get("policy_ids") or {}).get("primitive_composition_policy_id") or "") != ""
            for r in rows
        ),
        "deterministic_row_order_stable": rows == sorted(
            rows,
            key=lambda r: (str(r["row_id"]), int(r["step"]), str(r["reinforcement_object_id"])),
        ),
        "non_certifying_scope_enforced": all(
            str(r.get("detector_contract_scope") or "") == "explore_only_non_certifying" for r in rows
        ),
        "window_summaries_present": len(case_window_summaries) == len(case_summaries),
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
    }
    if compare_pass is not None:
        checks["reinforcement_rows_determinism_pass"] = bool(compare_pass)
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
        "scope": {"lane": "explore_only", "non_promotion": True, "phase": "p23_p1f_a_reinforcement_observer"},
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_rows_path": rel(p1_rows_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1d_root": rel(p1d_root),
            "p1d_rows_path": rel(p1d_rows_path),
            "p1d_rows_sha256": sha256_path(p1d_rows_path),
            "p1d_summary_path": rel(p1d_summary_path),
            "p1d_summary_sha256": sha256_path(p1d_summary_path),
            "p1e_root": rel(p1e_root),
            "p1e_rows_path": rel(p1e_rows_path),
            "p1e_rows_sha256": sha256_path(p1e_rows_path),
            "p1e_summary_path": rel(p1e_summary_path),
            "p1e_summary_sha256": sha256_path(p1e_summary_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "window_policy": {
            "early_window_end": int(args.early_window_end),
            "post_activation_span": int(args.post_activation_span),
            "dt_drop_threshold_ratio": float(args.dt_drop_threshold_ratio),
            "dt_drop_baseline_steps": int(args.dt_drop_baseline_steps),
            "dt_drop_max_span": int(args.dt_drop_max_span),
        },
        "counts": {
            "rows_count": len(rows),
            "case_count": len(case_summaries),
            "join_missing_count": int(join_missing_count),
        },
        "observable_panel_fields": OBSERVABLE_FIELDS,
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "case_window_summaries": case_window_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json = reports / "p23_p1f_reinforcement_observer_summary_v1.json"
    summary_md = reports / "p23_p1f_reinforcement_observer_summary_v1.md"
    rows_json = reports / "p23_p1f_reinforcement_observer_rows_v1.json"
    rows_jsonl = reports / "p23_p1f_reinforcement_observer_rows_v1.jsonl"
    schema_json = reports / "p23_p1f_reinforcement_observer_schema_v1.json"

    schema_payload = {
        "schema_id": "p23_p1f_reinforcement_observer_schema_v1",
        "policy_id": RUNNER_POLICY_ID,
        "row_schema_id": "p23_p1f_reinforcement_observer_row_v1",
        "observable_panel_fields": OBSERVABLE_FIELDS,
        "notes": "Diagnostic-only, non-certifying reinforcement observable panel.",
    }

    write_json(summary_json, summary_payload)
    write_text(summary_md, _summary_markdown(summary_payload))
    write_json(rows_json, rows_payload)
    write_jsonl(rows_jsonl, rows)
    write_json(schema_json, schema_payload)

    artifacts = [summary_json, summary_md, rows_json, rows_jsonl, schema_json]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {"lane": "explore_only", "non_promotion": True, "phase": "p23_p1f_a_reinforcement_observer"},
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts},
    }
    root_manifest = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest, root_manifest_payload)

    hash_paths = artifacts + [root_manifest]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json))


if __name__ == "__main__":
    main()
