#!/usr/bin/env python3
"""P23/P1b topological element observer runner.

Builds deterministic element-map rows from P1 basin observer rows.
This is a non-certifying geometry-topology sidecar layer that stays parallel
with operational split-era observer outputs.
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

SUMMARY_SCHEMA_ID = "p23_topological_element_observer_summary_v1"
ROWS_SCHEMA_ID = "p23_topological_element_observer_rows_v1"
RUNNER_POLICY_ID = "p23_p1b_topological_element_observer_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S032-p1-basin-observer-geom-lens-2026-03-25-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_ELEMENT_STATUS = {"none", "candidate", "present"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_topological_element_observer_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--neck-bridge-present-threshold", type=float, default=0.08)
    ap.add_argument("--neck-bridge-candidate-threshold", type=float, default=0.03)
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1 summary is non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1b Topological Element Observer Summary",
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


def _centroid(points: list[list[float]]) -> list[float]:
    if not points:
        return []
    sx = sum(float(p[0]) for p in points)
    sy = sum(float(p[1]) for p in points)
    n = float(len(points))
    return [sx / n, sy / n]


def _midpoint(a: list[float], b: list[float]) -> list[float]:
    if len(a) < 2 or len(b) < 2:
        return []
    return [0.5 * (float(a[0]) + float(b[0])), 0.5 * (float(a[1]) + float(b[1]))]


def _compute_element_row(
    row: dict[str, Any],
    neck_present_thr: float,
    neck_candidate_thr: float,
) -> dict[str, Any]:
    shape_class = str(row.get("shape_class") or "")
    support_component_count = int(row.get("support_component_count") or 0)
    basin_region_count = int(row.get("basin_region_count") or 0)
    non_noise = int(row.get("non_noise_extremum_count") or 0)
    geom_non_noise = int(row.get("geom_non_noise_extremum_count") or 0)
    geom_subbasin = int(row.get("geom_subbasin_candidate_count") or 0)
    geom_separator = int(row.get("geom_separator_candidate_count") or 0)
    geom_nested_class = str(row.get("geom_nested_structure_class") or "single_basin_rough")

    op_points = _point_list(row.get("representative_points"))
    geom_points = _point_list(row.get("geom_representative_points"))
    center_points = geom_points if geom_points else op_points

    center_count = max(int(geom_non_noise), int(non_noise))
    if center_count <= 0 and support_component_count > 0:
        center_count = 1

    neck_metric = float(row.get("neck_bridge_metric_proxy") or 0.0)

    wall_count = 1 if support_component_count > 0 else 0
    enclosure_count = 1 if geom_nested_class in {"connected_multi_center_basin", "subbasin_cluster_within_single_support"} else 0

    neck_count = 0
    if neck_metric >= neck_present_thr or shape_class == "necked_preseparation":
        neck_count = 1
    elif neck_metric >= neck_candidate_thr or shape_class in {"connected_two_lobe"}:
        neck_count = 1

    separator_count = max(int(geom_separator), 1 if basin_region_count >= 2 else 0)

    bridge_count = 0
    if center_count >= 2 and basin_region_count <= 1:
        bridge_count = 1
    if shape_class in {"connected_two_lobe", "connected_multi_center_basin", "subbasin_cluster_within_single_support"}:
        bridge_count = max(bridge_count, 1)

    junction_count = max(0, center_count - 2)

    # representative points by element family
    if len(center_points) >= 2:
        neck_point = _midpoint(center_points[0], center_points[1])
        separator_point = neck_point
        bridge_point = neck_point
    else:
        neck_point = []
        separator_point = []
        bridge_point = []

    enclosure_point = _centroid(center_points)
    wall_point = enclosure_point

    center_status = "present" if center_count > 0 else "none"
    wall_status = "present" if wall_count > 0 else "none"
    enclosure_status = "present" if enclosure_count > 0 else "none"

    if neck_count > 0:
        neck_status = "present" if neck_metric >= neck_present_thr or shape_class == "necked_preseparation" else "candidate"
    else:
        neck_status = "none"

    if separator_count > 0:
        separator_status = "present" if basin_region_count >= 2 else "candidate"
    else:
        separator_status = "none"

    bridge_status = "present" if bridge_count > 0 else "none"
    junction_status = "present" if junction_count > 0 else "none"

    center_conf = min(1.0, 0.2 + 0.2 * float(center_count)) if center_count > 0 else 0.0
    neck_conf = min(1.0, abs(neck_metric) / max(neck_present_thr, 1e-9)) if neck_count > 0 else 0.0
    sep_conf = 1.0 if basin_region_count >= 2 else (0.6 if separator_count > 0 else 0.0)
    bridge_conf = 0.7 if bridge_count > 0 else 0.0
    wall_conf = 0.8 if wall_count > 0 else 0.0
    enclosure_conf = 0.8 if enclosure_count > 0 else 0.0
    junction_conf = min(1.0, 0.5 + 0.1 * float(junction_count)) if junction_count > 0 else 0.0

    return {
        "geom_center_count": int(center_count),
        "geom_wall_count": int(wall_count),
        "geom_neck_count": int(neck_count),
        "geom_separator_candidate_count": int(separator_count),
        "geom_bridge_count": int(bridge_count),
        "geom_enclosure_count": int(enclosure_count),
        "geom_junction_count": int(junction_count),
        "geom_center_status": center_status,
        "geom_wall_status": wall_status,
        "geom_neck_status": neck_status,
        "geom_separator_status": separator_status,
        "geom_bridge_status": bridge_status,
        "geom_enclosure_status": enclosure_status,
        "geom_junction_status": junction_status,
        "geom_center_confidence": float(center_conf),
        "geom_wall_confidence": float(wall_conf),
        "geom_neck_confidence": float(neck_conf),
        "geom_separator_confidence": float(sep_conf),
        "geom_bridge_confidence": float(bridge_conf),
        "geom_enclosure_confidence": float(enclosure_conf),
        "geom_junction_confidence": float(junction_conf),
        "geom_center_points": center_points,
        "geom_wall_points": [wall_point] if wall_point else [],
        "geom_neck_points": [neck_point] if neck_point else [],
        "geom_separator_points": [separator_point] if separator_point else [],
        "geom_bridge_points": [bridge_point] if bridge_point else [],
        "geom_enclosure_points": [enclosure_point] if enclosure_point else [],
        "geom_junction_points": [],
    }


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    neck_present_thr: float,
    neck_candidate_thr: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in p1_rows:
        grouped.setdefault(str(row.get("row_id") or ""), []).append(row)
    for rows in grouped.values():
        rows.sort(key=lambda r: int(r.get("step") or 0))

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for row_id in sorted(grouped.keys()):
        rows = grouped[row_id]
        counts = {
            "center_total": 0,
            "wall_total": 0,
            "neck_total": 0,
            "separator_total": 0,
            "bridge_total": 0,
            "enclosure_total": 0,
            "junction_total": 0,
            "underrecognition_steps": 0,
            "oversegmentation_steps": 0,
        }

        for row in rows:
            elems = _compute_element_row(
                row=row,
                neck_present_thr=neck_present_thr,
                neck_candidate_thr=neck_candidate_thr,
            )
            counts["center_total"] += int(elems["geom_center_count"])
            counts["wall_total"] += int(elems["geom_wall_count"])
            counts["neck_total"] += int(elems["geom_neck_count"])
            counts["separator_total"] += int(elems["geom_separator_candidate_count"])
            counts["bridge_total"] += int(elems["geom_bridge_count"])
            counts["enclosure_total"] += int(elems["geom_enclosure_count"])
            counts["junction_total"] += int(elems["geom_junction_count"])
            if bool(row.get("observer_underrecognition_flag")):
                counts["underrecognition_steps"] += 1
            if bool(row.get("observer_oversegmentation_flag")):
                counts["oversegmentation_steps"] += 1

            out_rows.append(
                {
                    "schema_id": "p23_topological_element_observer_row_v1",
                    "row_id": row_id,
                    "cell": str(row.get("cell") or ""),
                    "mode": str(row.get("mode") or ""),
                    "step": int(row.get("step") or 0),
                    "authoritative_case": bool(row.get("authoritative_case")),
                    "non_authoritative_probe_case": bool(row.get("non_authoritative_probe_case")),
                    "observation_envelope_class": str(row.get("observation_envelope_class") or ""),
                    "domain_adapt_interval": row.get("domain_adapt_interval"),
                    "analysis_surface_policy_id": str(
                        row.get("analysis_surface_policy_id")
                        or pids.get("p23_analysis_surface_policy_id")
                        or ""
                    ),
                    "basin_detector_policy_id": str(
                        row.get("basin_detector_policy_id")
                        or pids.get("p23_basin_detector_policy_id")
                        or ""
                    ),
                    "representative_point_policy_id": str(
                        row.get("representative_point_policy_id")
                        or pids.get("p23_representative_point_policy_id")
                        or ""
                    ),
                    "topological_element_observer_policy_id": RUNNER_POLICY_ID,
                    "shape_class_from_p1": str(row.get("shape_class") or ""),
                    "observer_vs_geom_structure_agreement": str(
                        row.get("observer_vs_geom_structure_agreement") or ""
                    ),
                    "observer_underrecognition_flag": bool(row.get("observer_underrecognition_flag")),
                    "observer_oversegmentation_flag": bool(row.get("observer_oversegmentation_flag")),
                    "structure_disagreement_note": str(row.get("structure_disagreement_note") or ""),
                    **elems,
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )

        first = rows[0] if rows else {}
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
                "geom_center_count_total": int(counts["center_total"]),
                "geom_wall_count_total": int(counts["wall_total"]),
                "geom_neck_count_total": int(counts["neck_total"]),
                "geom_separator_candidate_count_total": int(counts["separator_total"]),
                "geom_bridge_count_total": int(counts["bridge_total"]),
                "geom_enclosure_count_total": int(counts["enclosure_total"]),
                "geom_junction_count_total": int(counts["junction_total"]),
                "observer_underrecognition_steps": int(counts["underrecognition_steps"]),
                "observer_oversegmentation_steps": int(counts["oversegmentation_steps"]),
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))
    case_summaries.sort(key=lambda r: str(r["row_id"]))
    return out_rows, case_summaries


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
        raise ValueError("Claim-lane execution is forbidden in P23/P1b")

    p1_root = resolve_from_root(args.p1_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    if not p1_summary_path.exists() or not p1_rows_path.exists():
        raise FileNotFoundError("Missing P1 summary/rows under --p1-root")

    p1_summary = read_json(p1_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary is not green; P1b cannot start")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1_rows = (read_json(p1_rows_path)).get("rows") or []
    if not isinstance(p1_rows, list) or not p1_rows:
        raise ValueError("P1 rows payload is empty")

    rows, case_summaries = _build_rows(
        p1_rows=p1_rows,
        pids=pids,
        neck_present_thr=float(args.neck_bridge_present_threshold),
        neck_candidate_thr=float(args.neck_bridge_candidate_threshold),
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
                "geom_center_count": r["geom_center_count"],
                "geom_wall_count": r["geom_wall_count"],
                "geom_neck_count": r["geom_neck_count"],
                "geom_separator_candidate_count": r["geom_separator_candidate_count"],
                "geom_bridge_count": r["geom_bridge_count"],
                "geom_enclosure_count": r["geom_enclosure_count"],
                "geom_junction_count": r["geom_junction_count"],
                "observer_vs_geom_structure_agreement": r["observer_vs_geom_structure_agreement"],
                "observer_underrecognition_flag": r["observer_underrecognition_flag"],
                "observer_oversegmentation_flag": r["observer_oversegmentation_flag"],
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
        "element_rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "all_element_status_values_valid": all(
            str(r.get(k) or "") in VALID_ELEMENT_STATUS
            for r in rows
            for k in (
                "geom_center_status",
                "geom_wall_status",
                "geom_neck_status",
                "geom_separator_status",
                "geom_bridge_status",
                "geom_enclosure_status",
                "geom_junction_status",
            )
        ),
        "all_counts_non_negative": all(
            int(r.get(k) or 0) >= 0
            for r in rows
            for k in (
                "geom_center_count",
                "geom_wall_count",
                "geom_neck_count",
                "geom_separator_candidate_count",
                "geom_bridge_count",
                "geom_enclosure_count",
                "geom_junction_count",
            )
        ),
        "agreement_fields_present": all(
            "observer_vs_geom_structure_agreement" in r
            and "observer_underrecognition_flag" in r
            and "observer_oversegmentation_flag" in r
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
        checks["element_rows_determinism_pass"] = bool(compare_determinism_pass)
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
            "phase": "p23_p1b_topological_element_observer",
        },
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1_rows_path": rel(p1_rows_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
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
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json_path = reports / "p23_topological_element_observer_summary_v1.json"
    summary_md_path = reports / "p23_topological_element_observer_summary_v1.md"
    rows_json_path = reports / "p23_topological_element_observer_rows_v1.json"
    rows_jsonl_path = reports / "p23_topological_element_observer_rows_v1.jsonl"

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
            "phase": "p23_p1b_topological_element_observer",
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
