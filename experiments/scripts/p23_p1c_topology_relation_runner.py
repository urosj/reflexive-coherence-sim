#!/usr/bin/env python3
"""P23/P1c topology relation graph runner.

Builds deterministic per-step topology-relation packets from P1b topological
 element rows. This remains an explore-only, non-certifying supporting layer.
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

SUMMARY_SCHEMA_ID = "p23_topology_relation_summary_v1"
ROWS_SCHEMA_ID = "p23_topology_relation_rows_v1"
RUNNER_POLICY_ID = "p23_p1c_topology_relation_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S035-p1c-topology-relation-2026-03-25-r1"
DEFAULT_P1B_ROOT = "outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_REL_STATUS = {"none", "candidate", "present", "ambiguous", "complete"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1b-root", default=DEFAULT_P1B_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_topology_relation_summary_v1.json for determinism compare.",
    )
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1b summary is non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1c Topology Relation Summary",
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


def _compute_relation_statuses(row: dict[str, Any]) -> tuple[dict[str, str], list[str]]:
    center_count = int(row.get("geom_center_count") or 0)
    enclosure_count = int(row.get("geom_enclosure_count") or 0)
    bridge_count = int(row.get("geom_bridge_count") or 0)
    junction_count = int(row.get("geom_junction_count") or 0)
    neck_status = str(row.get("geom_neck_status") or "none")
    sep_status = str(row.get("geom_separator_status") or "none")
    shape_class = str(row.get("shape_class_from_p1") or "")

    if center_count > 0 and enclosure_count > 0:
        center_within_enclosure = "present"
    elif center_count > 0 and enclosure_count == 0:
        center_within_enclosure = "none"
    else:
        center_within_enclosure = "none"

    if bridge_count > 0 and center_count >= 2:
        center_bridge = "present"
    elif center_count >= 2 and sep_status == "candidate":
        center_bridge = "candidate"
    else:
        center_bridge = "none"

    if neck_status == "present":
        neck_between_lobes = "present"
    elif neck_status == "candidate":
        neck_between_lobes = "candidate"
    else:
        neck_between_lobes = "none"

    if sep_status == "present":
        separator_completeness = "complete"
    elif sep_status == "candidate":
        separator_completeness = "candidate"
    else:
        separator_completeness = "none"

    if center_within_enclosure == "present" and separator_completeness != "complete":
        nested_containment = "present"
    elif shape_class in {
        "connected_multi_center_basin",
        "subbasin_cluster_within_single_support",
        "connected_two_lobe",
        "necked_preseparation",
    } and center_count >= 2:
        nested_containment = "candidate"
    else:
        nested_containment = "none"

    if junction_count > 0:
        junction_connectivity = "present"
    elif center_count >= 3 and bridge_count > 0:
        junction_connectivity = "candidate"
    else:
        junction_connectivity = "none"

    statuses = {
        "center_within_enclosure_status": center_within_enclosure,
        "center_to_center_bridge_status": center_bridge,
        "neck_between_lobes_status": neck_between_lobes,
        "separator_completeness_status": separator_completeness,
        "nested_containment_status": nested_containment,
        "junction_connectivity_status": junction_connectivity,
    }

    ambiguity_codes: list[str] = []
    for key, value in statuses.items():
        if value == "candidate":
            ambiguity_codes.append(f"candidate_{key}")
        elif value == "ambiguous":
            ambiguity_codes.append(f"ambiguous_{key}")

    # disagreement with completed separation should be explicit ambiguity note.
    if separator_completeness == "complete" and bool(row.get("observer_underrecognition_flag")):
        ambiguity_codes.append("underrecognition_with_separator_complete")

    return statuses, ambiguity_codes


def _build_rows(
    *,
    p1b_rows: list[dict[str, Any]],
    pids: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in p1b_rows:
        grouped.setdefault(str(row.get("row_id") or ""), []).append(row)
    for rows in grouped.values():
        rows.sort(key=lambda r: int(r.get("step") or 0))

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for row_id in sorted(grouped.keys()):
        rows = grouped[row_id]
        relation_lineage_id = f"{row_id}:topology_relation_graph:v1"
        prev_graph_id = ""

        status_counts = {
            "center_within_enclosure_present": 0,
            "center_to_center_bridge_present": 0,
            "neck_between_lobes_present": 0,
            "separator_complete": 0,
            "nested_containment_present": 0,
            "junction_connectivity_present": 0,
        }
        ambiguity_step_count = 0
        first_separator_complete_step: int | None = None
        first_neck_present_step: int | None = None
        first_nested_containment_step: int | None = None

        for row in rows:
            step = int(row.get("step") or 0)
            graph_id = f"{row_id}:toprel:{step}"
            statuses, ambiguity_codes = _compute_relation_statuses(row)
            ambiguous = len(ambiguity_codes) > 0
            if ambiguous:
                ambiguity_step_count += 1

            if statuses["separator_completeness_status"] == "complete":
                status_counts["separator_complete"] += 1
                if first_separator_complete_step is None:
                    first_separator_complete_step = step
            if statuses["neck_between_lobes_status"] == "present":
                status_counts["neck_between_lobes_present"] += 1
                if first_neck_present_step is None:
                    first_neck_present_step = step
            if statuses["nested_containment_status"] == "present":
                status_counts["nested_containment_present"] += 1
                if first_nested_containment_step is None:
                    first_nested_containment_step = step
            if statuses["center_within_enclosure_status"] == "present":
                status_counts["center_within_enclosure_present"] += 1
            if statuses["center_to_center_bridge_status"] == "present":
                status_counts["center_to_center_bridge_present"] += 1
            if statuses["junction_connectivity_status"] == "present":
                status_counts["junction_connectivity_present"] += 1

            relation_edge_count = sum(
                1
                for key in (
                    "center_within_enclosure_status",
                    "center_to_center_bridge_status",
                    "neck_between_lobes_status",
                    "separator_completeness_status",
                    "nested_containment_status",
                    "junction_connectivity_status",
                )
                if statuses[key] in {"present", "complete"}
            )

            out_rows.append(
                {
                    "schema_id": "p23_topology_relation_row_v1",
                    "row_id": row_id,
                    "cell": str(row.get("cell") or ""),
                    "mode": str(row.get("mode") or ""),
                    "step": step,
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
                    "component_lineage_match_policy_id": str(
                        pids.get("p23_component_lineage_match_policy_id") or ""
                    ),
                    "basin_region_lineage_match_policy_id": str(
                        pids.get("p23_basin_region_lineage_match_policy_id") or ""
                    ),
                    "topology_relation_policy_id": RUNNER_POLICY_ID,
                    "topology_relation_graph_id": graph_id,
                    "topology_relation_graph_prev_id": prev_graph_id,
                    "topology_relation_graph_lineage_id": relation_lineage_id,
                    "shape_class_from_p1": str(row.get("shape_class_from_p1") or ""),
                    "observer_vs_geom_structure_agreement": str(
                        row.get("observer_vs_geom_structure_agreement") or ""
                    ),
                    "observer_underrecognition_flag": bool(row.get("observer_underrecognition_flag")),
                    "observer_oversegmentation_flag": bool(row.get("observer_oversegmentation_flag")),
                    **statuses,
                    "topology_relation_edge_count": int(relation_edge_count),
                    "topology_relation_ambiguity_flag": bool(ambiguous),
                    "topology_relation_ambiguity_codes": ambiguity_codes,
                    "detector_contract_scope": "explore_only_non_certifying",
                }
            )
            prev_graph_id = graph_id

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
                "first_separator_complete_step": first_separator_complete_step,
                "first_neck_present_step": first_neck_present_step,
                "first_nested_containment_step": first_nested_containment_step,
                "ambiguity_step_count": int(ambiguity_step_count),
                "status_counts": status_counts,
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
            "ambiguity_step_count": 0,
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
                "ambiguity_step_count": 0,
            },
        )
        b = summary[env]
        b["case_count"] += 1
        b["steps_total"] += int(case.get("steps_total") or 0)
        b["ambiguity_step_count"] += int(case.get("ambiguity_step_count") or 0)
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
        raise ValueError("Claim-lane execution is forbidden in P23/P1c")

    p1b_root = resolve_from_root(args.p1b_root)
    p1b_summary_path = p1b_root / "reports" / "p23_topological_element_observer_summary_v1.json"
    p1b_rows_path = p1b_root / "reports" / "p23_topological_element_observer_rows_v1.json"
    if not p1b_rows_path.exists():
        legacy_rows_path = p1b_root / "reports" / "p23_topological_element_rows_v1.json"
        if legacy_rows_path.exists():
            p1b_rows_path = legacy_rows_path
    if not p1b_summary_path.exists() or not p1b_rows_path.exists():
        raise FileNotFoundError("Missing P1b summary/rows under --p1b-root")

    p1b_summary = read_json(p1b_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1b_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1b summary is not green; P1c cannot start")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1b_rows = (read_json(p1b_rows_path)).get("rows") or []
    if not isinstance(p1b_rows, list) or not p1b_rows:
        raise ValueError("P1b rows payload is empty")

    rows, case_summaries = _build_rows(p1b_rows=p1b_rows, pids=pids)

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
                "topology_relation_graph_id": r["topology_relation_graph_id"],
                "topology_relation_graph_prev_id": r["topology_relation_graph_prev_id"],
                "center_within_enclosure_status": r["center_within_enclosure_status"],
                "center_to_center_bridge_status": r["center_to_center_bridge_status"],
                "neck_between_lobes_status": r["neck_between_lobes_status"],
                "separator_completeness_status": r["separator_completeness_status"],
                "nested_containment_status": r["nested_containment_status"],
                "junction_connectivity_status": r["junction_connectivity_status"],
                "topology_relation_ambiguity_flag": r["topology_relation_ambiguity_flag"],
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

    # Check prev-id chain consistency per row_id
    by_row_id: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by_row_id.setdefault(str(r["row_id"]), []).append(r)
    prev_chain_ok = True
    unique_graph_ids: set[str] = set()
    for row_id, series in by_row_id.items():
        series.sort(key=lambda x: int(x["step"]))
        prev_expected = ""
        for item in series:
            gid = str(item.get("topology_relation_graph_id") or "")
            gprev = str(item.get("topology_relation_graph_prev_id") or "")
            if gprev != prev_expected:
                prev_chain_ok = False
            prev_expected = gid
            unique_graph_ids.add(gid)

    checks: dict[str, Any] = {
        "p1b_all_pass": bool((p1b_summary.get("checks") or {}).get("all_pass")),
        "relation_rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "relation_graph_ids_unique": len(unique_graph_ids) == len(rows),
        "relation_graph_prev_chain_consistent": bool(prev_chain_ok),
        "relation_graph_lineage_emitted": all(
            str(r.get("topology_relation_graph_lineage_id") or "") != "" for r in rows
        ),
        "relation_status_enums_valid": all(
            str(r.get(k) or "") in VALID_REL_STATUS
            for r in rows
            for k in (
                "center_within_enclosure_status",
                "center_to_center_bridge_status",
                "neck_between_lobes_status",
                "separator_completeness_status",
                "nested_containment_status",
                "junction_connectivity_status",
            )
        ),
        "ambiguity_fields_present": all(
            "topology_relation_ambiguity_flag" in r
            and "topology_relation_ambiguity_codes" in r
            for r in rows
        ),
        "detector_scope_non_certifying": all(
            str(r.get("detector_contract_scope") or "") == "explore_only_non_certifying"
            for r in rows
        ),
        "deterministic_row_order_stable": rows == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
        "policy_lineage_emitted": all(
            str(r.get("analysis_surface_policy_id") or "") != ""
            and str(r.get("basin_detector_policy_id") or "") != ""
            and str(r.get("component_lineage_match_policy_id") or "") != ""
            and str(r.get("basin_region_lineage_match_policy_id") or "") != ""
            for r in rows
        ),
    }
    if compare_determinism_pass is not None:
        checks["topology_relation_rows_determinism_pass"] = bool(compare_determinism_pass)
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
            "phase": "p23_p1c_topology_relation",
        },
        "inputs": {
            "p1b_root": rel(p1b_root),
            "p1b_summary_path": rel(p1b_summary_path),
            "p1b_summary_sha256": sha256_path(p1b_summary_path),
            "p1b_rows_path": rel(p1b_rows_path),
            "p1b_rows_sha256": sha256_path(p1b_rows_path),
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

    summary_json_path = reports / "p23_topology_relation_summary_v1.json"
    summary_md_path = reports / "p23_topology_relation_summary_v1.md"
    rows_json_path = reports / "p23_topology_relation_rows_v1.json"
    rows_jsonl_path = reports / "p23_topology_relation_rows_v1.jsonl"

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
            "phase": "p23_p1c_topology_relation",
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
