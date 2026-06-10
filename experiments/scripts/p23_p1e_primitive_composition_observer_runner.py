#!/usr/bin/env python3
"""P23/P1e primitive-composition observer runner.

Builds deterministic primitive-composition rows from P1 + P1b + P1c + P1d.
This is a non-certifying, explore-only sidecar layer.
"""

from __future__ import annotations

import argparse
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

SUMMARY_SCHEMA_ID = "p23_primitive_composition_observer_summary_v1"
ROWS_SCHEMA_ID = "p23_primitive_composition_observer_rows_v1"
RUNNER_POLICY_ID = "p23_p1e_primitive_composition_observer_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S059-p1e-primitive-composition-observer-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S048-p1-basin-observer-adapt3-s150-bothcells1000-2026-03-25-r1"
DEFAULT_P1B_ROOT = "outputs/p23/S049-p1b-topological-element-observer-adapt3-s150-bothcells1000-2026-03-25-r1"
DEFAULT_P1C_ROOT = "outputs/p23/S050-p1c-topology-relation-adapt3-s150-bothcells1000-2026-03-25-r1"
DEFAULT_P1D_ROOT = "outputs/p23/S051-p1d-taxonomy-readout-adapt3-s150-bothcells1000-2026-03-25-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_ELEMENT_STATUS = {"none", "candidate", "present"}
VALID_REL_STATUS = {"none", "candidate", "present", "complete"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p1b-root", default=DEFAULT_P1B_ROOT)
    ap.add_argument("--p1c-root", default=DEFAULT_P1C_ROOT)
    ap.add_argument("--p1d-root", default=DEFAULT_P1D_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_primitive_composition_observer_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1e Primitive-Composition Observer Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- cases_count: `{payload['counts']['case_count']}`",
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
        raise ValueError(f"Rows payload missing or empty: {path}")
    return rows


def _rows_index(rows: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    idx: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        k = (str(row.get("row_id") or ""), int(row.get("step") or 0))
        idx[k] = row
    return idx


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


def _slice_points(points: list[list[float]], n: int) -> list[list[float]]:
    if n <= 0 or not points:
        return []
    return points[: max(0, min(len(points), int(n)))]


def _element_status(count: int) -> str:
    return "present" if int(count) > 0 else "none"


def _compute_row(
    *,
    p1: dict[str, Any],
    p1b: dict[str, Any],
    p1c: dict[str, Any],
    p1d: dict[str, Any],
    pids: dict[str, Any],
) -> dict[str, Any]:
    basin_region_count = int(p1.get("basin_region_count") or 0)
    support_component_count = int(p1.get("support_component_count") or 0)
    subbasin_candidate_count = int(p1.get("subbasin_candidate_count") or 0)

    taxonomy_shape_class = str(p1d.get("taxonomy_shape_class") or "")
    nested_status = str(p1c.get("nested_containment_status") or "none")
    bridge_status = str(p1c.get("center_to_center_bridge_status") or "none")
    separator_status = str(p1c.get("separator_completeness_status") or "none")
    junction_status = str(p1c.get("junction_connectivity_status") or "none")

    basin_core_count = max(0, basin_region_count)
    if basin_core_count == 0 and support_component_count > 0:
        basin_core_count = 1

    subbasin_core_count = max(0, subbasin_candidate_count)
    if subbasin_core_count == 0 and taxonomy_shape_class == "subbasin_cluster_within_single_support":
        subbasin_core_count = 1

    ridge_wall_count = max(int(p1b.get("geom_wall_count") or 0), int(p1b.get("geom_enclosure_count") or 0))
    valley_channel_count = max(
        int(p1b.get("geom_bridge_count") or 0),
        1 if bridge_status in {"present", "candidate"} else 0,
    )
    saddle_pass_count = max(
        int(p1b.get("geom_neck_count") or 0),
        1 if str(p1c.get("neck_between_lobes_status") or "none") in {"present", "candidate"} else 0,
    )
    junction_node_count = int(p1b.get("geom_junction_count") or 0)
    enclosing_ring_count = int(p1b.get("geom_enclosure_count") or 0)

    basin_core_points = _point_list(p1b.get("geom_center_points"))
    if not basin_core_points:
        basin_core_points = _point_list(p1.get("representative_points"))

    subbasin_core_points = _slice_points(basin_core_points, subbasin_core_count)
    ridge_wall_points = _point_list(p1b.get("geom_wall_points"))
    if not ridge_wall_points:
        ridge_wall_points = _point_list(p1b.get("geom_enclosure_points"))

    valley_channel_points = _point_list(p1b.get("geom_bridge_points"))
    saddle_pass_points = _point_list(p1b.get("geom_neck_points"))
    junction_node_points = _point_list(p1b.get("geom_junction_points"))
    enclosing_ring_points = _point_list(p1b.get("geom_enclosure_points"))

    rel_encloses = "none"
    if nested_status == "present" and subbasin_core_count > 0 and enclosing_ring_count > 0:
        rel_encloses = "present"
    elif nested_status == "candidate" and subbasin_core_count > 0:
        rel_encloses = "candidate"

    rel_connects = "none"
    if bridge_status == "present" and valley_channel_count > 0 and basin_core_count >= 2:
        rel_connects = "present"
    elif bridge_status == "candidate" and valley_channel_count > 0:
        rel_connects = "candidate"

    rel_separates = "none"
    if separator_status == "complete" and ridge_wall_count > 0 and basin_region_count >= 2:
        rel_separates = "complete"
    elif separator_status == "candidate" and ridge_wall_count > 0:
        rel_separates = "candidate"

    rel_routes = "none"
    if junction_status == "present" and junction_node_count > 0 and valley_channel_count > 0:
        rel_routes = "present"
    elif (
        junction_status == "candidate"
        or (junction_node_count > 0 and valley_channel_count > 0)
    ):
        if valley_channel_count > 0:
            rel_routes = "candidate"

    relation_edge_count = sum(
        1
        for v in (rel_encloses, rel_connects, rel_separates, rel_routes)
        if v in {"present", "complete"}
    )

    return {
        "primitive_composition_policy_id": str(
            pids.get("p23_primitive_composition_policy_id") or RUNNER_POLICY_ID
        ),
        "primitive_basin_core_count": int(basin_core_count),
        "primitive_subbasin_core_count": int(subbasin_core_count),
        "primitive_ridge_wall_count": int(ridge_wall_count),
        "primitive_valley_channel_count": int(valley_channel_count),
        "primitive_saddle_pass_count": int(saddle_pass_count),
        "primitive_junction_node_count": int(junction_node_count),
        "primitive_enclosing_ring_count": int(enclosing_ring_count),
        "primitive_basin_core_status": _element_status(basin_core_count),
        "primitive_subbasin_core_status": _element_status(subbasin_core_count),
        "primitive_ridge_wall_status": _element_status(ridge_wall_count),
        "primitive_valley_channel_status": _element_status(valley_channel_count),
        "primitive_saddle_pass_status": _element_status(saddle_pass_count),
        "primitive_junction_node_status": _element_status(junction_node_count),
        "primitive_enclosing_ring_status": _element_status(enclosing_ring_count),
        "primitive_basin_core_points": basin_core_points,
        "primitive_subbasin_core_points": subbasin_core_points,
        "primitive_ridge_wall_points": ridge_wall_points,
        "primitive_valley_channel_points": valley_channel_points,
        "primitive_saddle_pass_points": saddle_pass_points,
        "primitive_junction_node_points": junction_node_points,
        "primitive_enclosing_ring_points": enclosing_ring_points,
        "relation_encloses_basin_subbasin": rel_encloses,
        "relation_connects_channel_basin_i_basin_j": rel_connects,
        "relation_separates_ridge_region_i_region_j": rel_separates,
        "relation_routes_via_junction_channel_a_channel_b": rel_routes,
        "primitive_composition_relation_edge_count": int(relation_edge_count),
    }


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    p1b_rows: list[dict[str, Any]],
    p1c_rows: list[dict[str, Any]],
    p1d_rows: list[dict[str, Any]],
    pids: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    p1_index = _rows_index(p1_rows)
    p1b_index = _rows_index(p1b_rows)
    p1c_index = _rows_index(p1c_rows)
    p1d_index = _rows_index(p1d_rows)

    keys = sorted(set(p1_index.keys()) & set(p1b_index.keys()) & set(p1c_index.keys()) & set(p1d_index.keys()))
    join_missing_count = (
        len(set(p1_index.keys()) - set(keys))
        + len(set(p1b_index.keys()) - set(keys))
        + len(set(p1c_index.keys()) - set(keys))
        + len(set(p1d_index.keys()) - set(keys))
    )

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    per_case: dict[str, list[tuple[int, dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]]] = {}
    for row_id, step in keys:
        per_case.setdefault(row_id, []).append(
            (step, p1_index[(row_id, step)], p1b_index[(row_id, step)], p1c_index[(row_id, step)], p1d_index[(row_id, step)])
        )

    for row_id in sorted(per_case.keys()):
        rows = sorted(per_case[row_id], key=lambda t: t[0])

        totals = {
            "basin_core": 0,
            "subbasin_core": 0,
            "ridge_wall": 0,
            "valley_channel": 0,
            "saddle_pass": 0,
            "junction_node": 0,
            "enclosing_ring": 0,
            "rel_encloses": 0,
            "rel_connects": 0,
            "rel_separates_complete": 0,
            "rel_routes": 0,
        }
        first_relation_separates_complete_step: int | None = None
        first_relation_encloses_step: int | None = None

        for step, p1, p1b, p1c, p1d in rows:
            comp = _compute_row(p1=p1, p1b=p1b, p1c=p1c, p1d=p1d, pids=pids)

            totals["basin_core"] += int(comp["primitive_basin_core_count"])
            totals["subbasin_core"] += int(comp["primitive_subbasin_core_count"])
            totals["ridge_wall"] += int(comp["primitive_ridge_wall_count"])
            totals["valley_channel"] += int(comp["primitive_valley_channel_count"])
            totals["saddle_pass"] += int(comp["primitive_saddle_pass_count"])
            totals["junction_node"] += int(comp["primitive_junction_node_count"])
            totals["enclosing_ring"] += int(comp["primitive_enclosing_ring_count"])
            if str(comp["relation_encloses_basin_subbasin"]) in {"present", "complete"}:
                totals["rel_encloses"] += 1
                if first_relation_encloses_step is None:
                    first_relation_encloses_step = step
            if str(comp["relation_connects_channel_basin_i_basin_j"]) in {"present", "complete"}:
                totals["rel_connects"] += 1
            if str(comp["relation_separates_ridge_region_i_region_j"]) == "complete":
                totals["rel_separates_complete"] += 1
                if first_relation_separates_complete_step is None:
                    first_relation_separates_complete_step = step
            if str(comp["relation_routes_via_junction_channel_a_channel_b"]) in {"present", "complete"}:
                totals["rel_routes"] += 1

            out_rows.append(
                {
                    "schema_id": "p23_primitive_composition_observer_row_v1",
                    "row_id": row_id,
                    "cell": str(p1.get("cell") or ""),
                    "mode": str(p1.get("mode") or ""),
                    "step": int(step),
                    "authoritative_case": bool(p1.get("authoritative_case")),
                    "non_authoritative_probe_case": bool(p1.get("non_authoritative_probe_case")),
                    "observation_envelope_class": str(p1.get("observation_envelope_class") or ""),
                    "domain_adapt_interval": p1.get("domain_adapt_interval"),
                    "analysis_surface_policy_id": str(
                        p1.get("analysis_surface_policy_id")
                        or pids.get("p23_analysis_surface_policy_id")
                        or ""
                    ),
                    "basin_detector_policy_id": str(
                        p1.get("basin_detector_policy_id")
                        or pids.get("p23_basin_detector_policy_id")
                        or ""
                    ),
                    "representative_point_policy_id": str(
                        p1.get("representative_point_policy_id")
                        or pids.get("p23_representative_point_policy_id")
                        or ""
                    ),
                    "primitive_composition_observer_policy_id": RUNNER_POLICY_ID,
                    "taxonomy_shape_class_from_p1d": str(p1d.get("taxonomy_shape_class") or ""),
                    "shape_class_from_p1": str(p1.get("shape_class") or ""),
                    "p1_basin_region_count": int(p1.get("basin_region_count") or 0),
                    **comp,
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )

        first = rows[0][1] if rows else {}
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(first.get("cell") or ""),
                "mode": str(first.get("mode") or ""),
                "authoritative_case": bool(first.get("authoritative_case")),
                "non_authoritative_probe_case": bool(first.get("non_authoritative_probe_case")),
                "observation_envelope_class": str(first.get("observation_envelope_class") or ""),
                "domain_adapt_interval": first.get("domain_adapt_interval"),
                "steps_total": int(len(rows)),
                "first_relation_encloses_step": first_relation_encloses_step,
                "first_relation_separates_complete_step": first_relation_separates_complete_step,
                "primitive_totals": {
                    "basin_core": int(totals["basin_core"]),
                    "subbasin_core": int(totals["subbasin_core"]),
                    "ridge_wall": int(totals["ridge_wall"]),
                    "valley_channel": int(totals["valley_channel"]),
                    "saddle_pass": int(totals["saddle_pass"]),
                    "junction_node": int(totals["junction_node"]),
                    "enclosing_ring": int(totals["enclosing_ring"]),
                },
                "relation_step_counts": {
                    "encloses": int(totals["rel_encloses"]),
                    "connects": int(totals["rel_connects"]),
                    "separates_complete": int(totals["rel_separates_complete"]),
                    "routes_via": int(totals["rel_routes"]),
                },
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))
    case_summaries.sort(key=lambda r: str(r["row_id"]))
    return out_rows, case_summaries, int(join_missing_count)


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
        bucket = summary[env]
        bucket["case_count"] += 1
        bucket["steps_total"] += int(case.get("steps_total") or 0)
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
        raise ValueError("Claim-lane execution is forbidden in P23/P1e")

    p1_root = resolve_from_root(args.p1_root)
    p1b_root = resolve_from_root(args.p1b_root)
    p1c_root = resolve_from_root(args.p1c_root)
    p1d_root = resolve_from_root(args.p1d_root)

    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p1b_summary_path = p1b_root / "reports" / "p23_topological_element_observer_summary_v1.json"
    p1b_rows_path = p1b_root / "reports" / "p23_topological_element_observer_rows_v1.json"
    p1c_summary_path = p1c_root / "reports" / "p23_topology_relation_summary_v1.json"
    p1c_rows_path = p1c_root / "reports" / "p23_topology_relation_rows_v1.json"
    p1d_summary_path = p1d_root / "reports" / "p23_taxonomy_readout_summary_v1.json"
    p1d_rows_path = p1d_root / "reports" / "p23_taxonomy_readout_rows_v1.json"

    required = [
        p1_summary_path,
        p1_rows_path,
        p1b_summary_path,
        p1b_rows_path,
        p1c_summary_path,
        p1c_rows_path,
        p1d_summary_path,
        p1d_rows_path,
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing input artifacts for P1e: {[str(p) for p in missing]}")

    p1_summary = read_json(p1_summary_path)
    p1b_summary = read_json(p1b_summary_path)
    p1c_summary = read_json(p1c_summary_path)
    p1d_summary = read_json(p1d_summary_path)

    for name, payload in (
        ("P1", p1_summary),
        ("P1b", p1b_summary),
        ("P1c", p1c_summary),
        ("P1d", p1d_summary),
    ):
        if bool((payload.get("checks") or {}).get("all_pass")) is not True:
            raise ValueError(f"{name} summary is not green; P1e cannot start")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1_rows = _load_rows_payload(p1_rows_path, "rows")
    p1b_rows = _load_rows_payload(p1b_rows_path, "rows")
    p1c_rows = _load_rows_payload(p1c_rows_path, "rows")
    p1d_rows = _load_rows_payload(p1d_rows_path, "rows")

    rows, case_summaries, join_missing_count = _build_rows(
        p1_rows=p1_rows,
        p1b_rows=p1b_rows,
        p1c_rows=p1c_rows,
        p1d_rows=p1d_rows,
        pids=pids,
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
                "primitive_basin_core_count": r["primitive_basin_core_count"],
                "primitive_subbasin_core_count": r["primitive_subbasin_core_count"],
                "primitive_ridge_wall_count": r["primitive_ridge_wall_count"],
                "primitive_valley_channel_count": r["primitive_valley_channel_count"],
                "primitive_saddle_pass_count": r["primitive_saddle_pass_count"],
                "primitive_junction_node_count": r["primitive_junction_node_count"],
                "primitive_enclosing_ring_count": r["primitive_enclosing_ring_count"],
                "relation_encloses_basin_subbasin": r["relation_encloses_basin_subbasin"],
                "relation_connects_channel_basin_i_basin_j": r["relation_connects_channel_basin_i_basin_j"],
                "relation_separates_ridge_region_i_region_j": r["relation_separates_ridge_region_i_region_j"],
                "relation_routes_via_junction_channel_a_channel_b": r["relation_routes_via_junction_channel_a_channel_b"],
            }
            for r in rows
        ]
    )
    case_digest = canonical_hash(case_summaries)

    compare_determinism_pass = None
    if args.compare_summary_path:
        prev = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(prev.get("rows_digest") or "") == rows_digest
            and str(prev.get("case_summaries_digest") or "") == case_digest
        )

    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p1b_all_pass": bool((p1b_summary.get("checks") or {}).get("all_pass")),
        "p1c_all_pass": bool((p1c_summary.get("checks") or {}).get("all_pass")),
        "p1d_all_pass": bool((p1d_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "join_missing_count_zero": int(join_missing_count) == 0,
        "all_element_status_values_valid": all(
            str(r.get(k) or "") in VALID_ELEMENT_STATUS
            for r in rows
            for k in (
                "primitive_basin_core_status",
                "primitive_subbasin_core_status",
                "primitive_ridge_wall_status",
                "primitive_valley_channel_status",
                "primitive_saddle_pass_status",
                "primitive_junction_node_status",
                "primitive_enclosing_ring_status",
            )
        ),
        "all_relation_status_values_valid": all(
            str(r.get(k) or "") in VALID_REL_STATUS
            for r in rows
            for k in (
                "relation_encloses_basin_subbasin",
                "relation_connects_channel_basin_i_basin_j",
                "relation_separates_ridge_region_i_region_j",
                "relation_routes_via_junction_channel_a_channel_b",
            )
        ),
        "all_counts_non_negative": all(
            int(r.get(k) or 0) >= 0
            for r in rows
            for k in (
                "primitive_basin_core_count",
                "primitive_subbasin_core_count",
                "primitive_ridge_wall_count",
                "primitive_valley_channel_count",
                "primitive_saddle_pass_count",
                "primitive_junction_node_count",
                "primitive_enclosing_ring_count",
                "primitive_composition_relation_edge_count",
            )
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
    if compare_determinism_pass is not None:
        checks["primitive_composition_rows_determinism_pass"] = bool(compare_determinism_pass)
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
            "phase": "p23_p1e_primitive_composition_observer",
        },
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1_rows_path": rel(p1_rows_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
            "p1b_root": rel(p1b_root),
            "p1b_summary_path": rel(p1b_summary_path),
            "p1b_summary_sha256": sha256_path(p1b_summary_path),
            "p1b_rows_path": rel(p1b_rows_path),
            "p1b_rows_sha256": sha256_path(p1b_rows_path),
            "p1c_root": rel(p1c_root),
            "p1c_summary_path": rel(p1c_summary_path),
            "p1c_summary_sha256": sha256_path(p1c_summary_path),
            "p1c_rows_path": rel(p1c_rows_path),
            "p1c_rows_sha256": sha256_path(p1c_rows_path),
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
            "rows_count": len(rows),
            "case_count": len(case_summaries),
        },
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "join_missing_count": int(join_missing_count),
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json_path = reports / "p23_primitive_composition_observer_summary_v1.json"
    summary_md_path = reports / "p23_primitive_composition_observer_summary_v1.md"
    rows_json_path = reports / "p23_primitive_composition_observer_rows_v1.json"
    rows_jsonl_path = reports / "p23_primitive_composition_observer_rows_v1.jsonl"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(rows_json_path, rows_payload)
    write_jsonl(rows_jsonl_path, rows)

    artifact_paths = [summary_json_path, summary_md_path, rows_json_path, rows_jsonl_path]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1e_primitive_composition_observer",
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
