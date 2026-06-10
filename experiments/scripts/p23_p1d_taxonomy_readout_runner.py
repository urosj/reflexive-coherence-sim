#!/usr/bin/env python3
"""P23/P1d taxonomy readout runner.

Builds deterministic, read-only taxonomy labels from P1 + P1b + P1c evidence.
This layer is non-certifying and may not mutate or override upstream detector rows.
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

SUMMARY_SCHEMA_ID = "p23_taxonomy_readout_summary_v1"
ROWS_SCHEMA_ID = "p23_taxonomy_readout_rows_v1"
RUNNER_POLICY_ID = "p23_p1d_taxonomy_readout_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S040-p1d-taxonomy-readout-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S032-p1-basin-observer-geom-lens-2026-03-25-r1"
DEFAULT_P1B_ROOT = "outputs/p23/S033-p1b-topological-element-observer-2026-03-25-r1"
DEFAULT_P1C_ROOT = "outputs/p23/S035-p1c-topology-relation-2026-03-25-r1"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_TAXONOMY_CLASSES = {
    "single_basin_compact",
    "single_basin_rough",
    "connected_multi_center_basin",
    "subbasin_cluster_within_single_support",
    "connected_two_lobe",
    "necked_preseparation",
    "two_basin_separated_transient",
    "two_basin_separated_persistent",
    "persistent_with_remerge_late",
}

VALID_DIVISION_LIKE_AUDIT_STATUS = {
    "division_like_separation_supported",
    "internal_dualization_only",
    "connected_body_with_dual_centers",
    "topology_insufficient_for_division_like_claim",
}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p1b-root", default=DEFAULT_P1B_ROOT)
    ap.add_argument("--p1c-root", default=DEFAULT_P1C_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_taxonomy_readout_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--compact-rms-threshold", type=float, default=0.012)
    ap.add_argument("--shape-persistence-hold-steps", type=int, default=5)
    ap.add_argument("--separation-max-relation-edge-count", type=int, default=2)
    ap.add_argument(
        "--allow-upstream-nongreen",
        action="store_true",
        help="Allow execution when upstream P1/P1b/P1c summaries are non-green (diagnostic mode).",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1d Taxonomy Readout Summary",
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


def _classify_row(
    *,
    p1: dict[str, Any],
    p1b: dict[str, Any],
    p1c: dict[str, Any],
    compact_rms_threshold: float,
    separation_max_relation_edge_count: int,
) -> tuple[str, list[str], bool, list[str], bool, list[str], str]:
    reasons: list[str] = []
    ambiguity_codes: list[str] = []

    support_count = int(p1.get("support_component_count") or 0)
    basin_count = int(p1.get("basin_region_count") or 0)
    c_rms = float(p1.get("c_rms") or 0.0)
    remerge_flag = bool(p1.get("remerge_flag"))

    center_count = int(p1b.get("geom_center_count") or 0)
    neck_status = str(p1b.get("geom_neck_status") or "none")
    bridge_status = str(p1b.get("geom_bridge_status") or "none")

    center_enclosure = str(p1c.get("center_within_enclosure_status") or "none")
    center_bridge = str(p1c.get("center_to_center_bridge_status") or "none")
    neck_relation = str(p1c.get("neck_between_lobes_status") or "none")
    separator = str(p1c.get("separator_completeness_status") or "none")
    nested = str(p1c.get("nested_containment_status") or "none")
    junction_connectivity = str(p1c.get("junction_connectivity_status") or "none")
    relation_ambiguous = bool(p1c.get("topology_relation_ambiguity_flag"))
    relation_edge_count = int(p1c.get("topology_relation_edge_count") or 0)
    geom_separator_status = str(p1b.get("geom_separator_status") or "none")
    geom_bridge_count = int(p1b.get("geom_bridge_count") or 0)

    relation_support = any(
        s in {"candidate", "present", "complete"}
        for s in (center_enclosure, center_bridge, neck_relation, separator, nested)
    )

    separation_candidate = separator in {"candidate", "complete"} and basin_count >= 2
    separation_morphology_fail_codes: list[str] = []
    if separation_candidate:
        if center_bridge in {"candidate", "present"} or geom_bridge_count > 0:
            separation_morphology_fail_codes.append("bridge_relation_still_present")
        if nested in {"candidate", "present"}:
            separation_morphology_fail_codes.append("nested_relation_still_present")
        if relation_ambiguous:
            separation_morphology_fail_codes.append("relation_graph_ambiguous")
        if junction_connectivity in {"candidate", "present", "complete"}:
            separation_morphology_fail_codes.append("junction_connectivity_still_present")
        if relation_edge_count > max(0, int(separation_max_relation_edge_count)):
            separation_morphology_fail_codes.append("relation_edge_count_above_division_like_limit")
        if geom_separator_status not in {"present", "complete"}:
            separation_morphology_fail_codes.append("geom_separator_not_promoted")
    separation_morphology_gate_pass = separation_candidate and len(separation_morphology_fail_codes) == 0

    # Non-override discipline: P1 remains source of truth; P1d emits a readout label only.
    if remerge_flag:
        reasons.append("p1_remerge_flag")
        cls = "persistent_with_remerge_late"
    elif separator == "complete" and basin_count >= 2 and separation_morphology_gate_pass:
        reasons.append("separator_complete_with_two_basin")
        cls = "two_basin_separated_persistent"
    elif separator in {"candidate"} and basin_count >= 2 and separation_morphology_gate_pass:
        reasons.append("separator_candidate_with_two_basin")
        cls = "two_basin_separated_transient"
    # Topology-rich connected structures should be classified before coarse lobe catch-all.
    elif (
        center_count >= 3
        and junction_connectivity in {"present", "candidate"}
        and nested in {"present", "candidate"}
    ):
        reasons.append("routed_multi_center_topology_detected")
        cls = "connected_multi_center_basin"
    elif nested in {"present", "candidate"} and center_count >= 2:
        reasons.append("nested_containment_detected")
        cls = "subbasin_cluster_within_single_support"
    elif neck_relation == "present" or neck_status == "present":
        reasons.append("neck_relation_present")
        cls = "necked_preseparation"
    elif (
        neck_relation == "candidate"
        or neck_status == "candidate"
        or (
            center_count == 2
            and nested == "none"
            and junction_connectivity == "none"
            and (
                center_bridge in {"present", "candidate"}
                or bridge_status in {"present", "candidate"}
            )
        )
    ):
        reasons.append("connected_lobe_bridge_or_neck_candidate")
        cls = "connected_two_lobe"
    elif center_count >= 2 and relation_support:
        reasons.append("multi_center_with_relation_support")
        cls = "connected_multi_center_basin"
    elif support_count > 0 and c_rms <= float(compact_rms_threshold):
        reasons.append("single_support_low_rms")
        cls = "single_basin_compact"
    else:
        reasons.append("single_support_or_no_relation_structure")
        cls = "single_basin_rough"

    if center_count >= 2 and not relation_support and cls in {
        "connected_multi_center_basin",
        "subbasin_cluster_within_single_support",
        "connected_two_lobe",
        "necked_preseparation",
    }:
        ambiguity_codes.append("raw_extremum_without_relation_support")

    if relation_ambiguous:
        ambiguity_codes.append("relation_graph_ambiguous")

    if separation_candidate and not separation_morphology_gate_pass:
        reasons.append("separation_morphology_gate_blocked")

    if separation_morphology_gate_pass:
        division_like_audit_status = "division_like_separation_supported"
    elif separation_candidate and (
        center_bridge in {"candidate", "present"}
        or geom_bridge_count > 0
        or junction_connectivity in {"candidate", "present", "complete"}
    ):
        division_like_audit_status = "connected_body_with_dual_centers"
    elif separation_candidate and center_count >= 2:
        division_like_audit_status = "internal_dualization_only"
    else:
        division_like_audit_status = "topology_insufficient_for_division_like_claim"

    taxonomy_ambiguity = len(ambiguity_codes) > 0
    return (
        cls,
        reasons,
        taxonomy_ambiguity,
        ambiguity_codes,
        separation_morphology_gate_pass,
        separation_morphology_fail_codes,
        division_like_audit_status,
    )


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    p1b_rows: list[dict[str, Any]],
    p1c_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    compact_rms_threshold: float,
    shape_persistence_hold_steps: int,
    separation_max_relation_edge_count: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], int]:
    p1_index = _rows_index(p1_rows)
    p1b_index = _rows_index(p1b_rows)
    p1c_index = _rows_index(p1c_rows)

    keys = sorted(set(p1_index.keys()) & set(p1b_index.keys()) & set(p1c_index.keys()))
    join_missing_count = len(set(p1_index.keys()) - set(keys)) + len(set(p1b_index.keys()) - set(keys)) + len(set(p1c_index.keys()) - set(keys))

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    per_case: dict[str, list[tuple[int, dict[str, Any], dict[str, Any], dict[str, Any]]]] = {}
    for row_id, step in keys:
        per_case.setdefault(row_id, []).append((step, p1_index[(row_id, step)], p1b_index[(row_id, step)], p1c_index[(row_id, step)]))

    for row_id in sorted(per_case.keys()):
        rows = sorted(per_case[row_id], key=lambda t: t[0])

        had_transient = False
        class_counts: dict[str, int] = {}
        first_class: str | None = None
        first_refine_step: int | None = None
        ambiguity_step_count = 0
        progression_guard_triggered_count = 0
        no_raw_jump_violation_count = 0
        division_like_supported_count = 0
        division_like_connected_body_count = 0
        division_like_internal_dualization_count = 0
        division_like_insufficient_count = 0

        for step, p1, p1b, p1c in rows:
            (
                taxonomy_class,
                reason_codes,
                taxonomy_ambiguity,
                ambiguity_codes,
                separation_morphology_gate_pass,
                separation_morphology_fail_codes,
                division_like_audit_status,
            ) = _classify_row(
                p1=p1,
                p1b=p1b,
                p1c=p1c,
                compact_rms_threshold=compact_rms_threshold,
                separation_max_relation_edge_count=separation_max_relation_edge_count,
            )

            p1_shape = str(p1.get("shape_class") or "")
            readout_mode = "confirm" if taxonomy_class == p1_shape else "refine"
            if readout_mode == "refine" and first_refine_step is None:
                first_refine_step = step

            transition_event = str(p1.get("transition_event") or "none")
            direct_event = transition_event == "N_basin_to_N_basin_plus_1"
            progression_guard_pass = True
            progression_guard_triggered = False
            if taxonomy_class == "two_basin_separated_persistent":
                persistence_steps = int(p1.get("persistence_counter_steps") or 0)
                if persistence_steps < max(1, int(shape_persistence_hold_steps)) and not direct_event:
                    taxonomy_class = "two_basin_separated_transient"
                    reason_codes.append("persistent_downgraded_by_progression_guard")
                    progression_guard_triggered = True
                    progression_guard_triggered_count += 1

            if taxonomy_class == "two_basin_separated_transient":
                had_transient = True
            if taxonomy_class == "two_basin_separated_persistent" and not (had_transient or direct_event):
                taxonomy_class = "two_basin_separated_transient"
                reason_codes.append("no_transient_or_direct_event_for_persistent")
                progression_guard_triggered = True
                progression_guard_triggered_count += 1

            relation_support = any(
                str(p1c.get(k) or "none") in {"candidate", "present", "complete"}
                for k in (
                    "center_within_enclosure_status",
                    "center_to_center_bridge_status",
                    "neck_between_lobes_status",
                    "separator_completeness_status",
                    "nested_containment_status",
                )
            )
            no_raw_jump_violation = not (
                int(p1b.get("geom_center_count") or 0) >= 2
                and taxonomy_class in {
                    "connected_multi_center_basin",
                    "subbasin_cluster_within_single_support",
                    "connected_two_lobe",
                    "necked_preseparation",
                }
                and not relation_support
            )
            if not no_raw_jump_violation:
                no_raw_jump_violation_count += 1
                ambiguity_codes.append("raw_count_jump_without_relation_support")
                taxonomy_ambiguity = True

            class_counts[taxonomy_class] = class_counts.get(taxonomy_class, 0) + 1
            if first_class is None:
                first_class = taxonomy_class
            if taxonomy_ambiguity:
                ambiguity_step_count += 1
            if division_like_audit_status == "division_like_separation_supported":
                division_like_supported_count += 1
            elif division_like_audit_status == "connected_body_with_dual_centers":
                division_like_connected_body_count += 1
            elif division_like_audit_status == "internal_dualization_only":
                division_like_internal_dualization_count += 1
            else:
                division_like_insufficient_count += 1

            out_rows.append(
                {
                    "schema_id": "p23_taxonomy_readout_row_v1",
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
                    "shape_taxonomy_policy_id": str(pids.get("p23_shape_taxonomy_policy_id") or ""),
                    "shape_taxonomy_lock_policy_id": str(pids.get("p23_shape_taxonomy_lock_policy_id") or ""),
                    "taxonomy_readout_policy_id": RUNNER_POLICY_ID,
                    "shape_class_from_p1": p1_shape,
                    "taxonomy_shape_class": taxonomy_class,
                    "taxonomy_readout_mode": readout_mode,
                    "taxonomy_reason_codes": reason_codes,
                    "taxonomy_ambiguity_flag": bool(taxonomy_ambiguity),
                    "taxonomy_ambiguity_codes": ambiguity_codes,
                    "taxonomy_progression_guard_pass": bool(progression_guard_pass),
                    "taxonomy_progression_guard_triggered": bool(progression_guard_triggered),
                    "taxonomy_no_raw_count_jump_pass": bool(no_raw_jump_violation),
                    "separation_morphology_gate_pass": bool(separation_morphology_gate_pass),
                    "separation_morphology_fail_codes": separation_morphology_fail_codes,
                    "division_like_separation_audit_status": division_like_audit_status,
                    "support_component_count": int(p1.get("support_component_count") or 0),
                    "basin_region_count": int(p1.get("basin_region_count") or 0),
                    "subbasin_candidate_count": int(p1.get("subbasin_candidate_count") or 0),
                    "non_noise_extremum_count": int(p1.get("non_noise_extremum_count") or 0),
                    "geom_center_count": int(p1b.get("geom_center_count") or 0),
                    "geom_bridge_count": int(p1b.get("geom_bridge_count") or 0),
                    "geom_neck_status": str(p1b.get("geom_neck_status") or "none"),
                    "separator_completeness_status": str(
                        p1c.get("separator_completeness_status") or "none"
                    ),
                    "nested_containment_status": str(
                        p1c.get("nested_containment_status") or "none"
                    ),
                    "center_to_center_bridge_status": str(
                        p1c.get("center_to_center_bridge_status") or "none"
                    ),
                    "center_within_enclosure_status": str(
                        p1c.get("center_within_enclosure_status") or "none"
                    ),
                    "neck_between_lobes_status": str(
                        p1c.get("neck_between_lobes_status") or "none"
                    ),
                    "junction_connectivity_status": str(
                        p1c.get("junction_connectivity_status") or "none"
                    ),
                    "topology_relation_edge_count": int(
                        p1c.get("topology_relation_edge_count") or 0
                    ),
                    "topology_relation_ambiguity_flag": bool(
                        p1c.get("topology_relation_ambiguity_flag")
                    ),
                    "support_component_id_lineage": p1.get("support_component_id_lineage") or [],
                    "basin_region_id_lineage": p1.get("basin_region_id_lineage") or [],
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
                "first_taxonomy_shape_class": first_class,
                "first_refine_step": first_refine_step,
                "taxonomy_class_counts": class_counts,
                "ambiguity_step_count": int(ambiguity_step_count),
                "progression_guard_triggered_count": int(progression_guard_triggered_count),
                "no_raw_jump_violation_count": int(no_raw_jump_violation_count),
                "division_like_supported_count": int(division_like_supported_count),
                "division_like_connected_body_count": int(division_like_connected_body_count),
                "division_like_internal_dualization_count": int(division_like_internal_dualization_count),
                "division_like_insufficient_count": int(division_like_insufficient_count),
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
        raise ValueError("Claim-lane execution is forbidden in P23/P1d")

    p1_root = resolve_from_root(args.p1_root)
    p1b_root = resolve_from_root(args.p1b_root)
    p1c_root = resolve_from_root(args.p1c_root)

    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p1b_summary_path = p1b_root / "reports" / "p23_topological_element_observer_summary_v1.json"
    p1b_rows_path = p1b_root / "reports" / "p23_topological_element_observer_rows_v1.json"
    p1c_summary_path = p1c_root / "reports" / "p23_topology_relation_summary_v1.json"
    p1c_rows_path = p1c_root / "reports" / "p23_topology_relation_rows_v1.json"

    required = [
        p1_summary_path,
        p1_rows_path,
        p1b_summary_path,
        p1b_rows_path,
        p1c_summary_path,
        p1c_rows_path,
    ]
    missing = [p for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing P1/P1b/P1c inputs: {missing}")

    p1_summary = read_json(p1_summary_path)
    p1b_summary = read_json(p1b_summary_path)
    p1c_summary = read_json(p1c_summary_path)
    if (not bool(args.allow_upstream_nongreen)) and bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary is not green; P1d cannot start")
    if (not bool(args.allow_upstream_nongreen)) and bool((p1b_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1b summary is not green; P1d cannot start")
    if (not bool(args.allow_upstream_nongreen)) and bool((p1c_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1c summary is not green; P1d cannot start")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1_rows = _load_rows_payload(p1_rows_path, "rows")
    p1b_rows = _load_rows_payload(p1b_rows_path, "rows")
    p1c_rows = _load_rows_payload(p1c_rows_path, "rows")

    rows, case_summaries, join_missing_count = _build_rows(
        p1_rows=p1_rows,
        p1b_rows=p1b_rows,
        p1c_rows=p1c_rows,
        pids=pids,
        compact_rms_threshold=float(args.compact_rms_threshold),
        shape_persistence_hold_steps=max(1, int(args.shape_persistence_hold_steps)),
        separation_max_relation_edge_count=max(0, int(args.separation_max_relation_edge_count)),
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
                "shape_class_from_p1": r["shape_class_from_p1"],
                "taxonomy_shape_class": r["taxonomy_shape_class"],
                "taxonomy_readout_mode": r["taxonomy_readout_mode"],
                "taxonomy_ambiguity_flag": r["taxonomy_ambiguity_flag"],
                "taxonomy_progression_guard_pass": r["taxonomy_progression_guard_pass"],
                "taxonomy_no_raw_count_jump_pass": r["taxonomy_no_raw_count_jump_pass"],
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
        "taxonomy_rows_emitted": len(rows) > 0,
        "case_summaries_emitted": len(case_summaries) > 0,
        "row_join_complete": int(join_missing_count) == 0,
        "taxonomy_class_values_valid": all(
            str(r.get("taxonomy_shape_class") or "") in VALID_TAXONOMY_CLASSES for r in rows
        ),
        "taxonomy_reason_codes_present": all(
            isinstance(r.get("taxonomy_reason_codes"), list) and len(r.get("taxonomy_reason_codes") or []) > 0
            for r in rows
        ),
        "division_like_audit_values_valid": all(
            str(r.get("division_like_separation_audit_status") or "") in VALID_DIVISION_LIKE_AUDIT_STATUS
            for r in rows
        ),
        "separation_morphology_fail_codes_valid": all(
            isinstance(r.get("separation_morphology_fail_codes"), list) for r in rows
        ),
        "taxonomy_no_raw_count_jump_enforced": all(
            bool(r.get("taxonomy_no_raw_count_jump_pass")) for r in rows
        ),
        "taxonomy_progression_guard_enforced": all(
            bool(r.get("taxonomy_progression_guard_pass")) for r in rows
        ),
        "non_certifying_scope_enforced": all(
            str(r.get("detector_contract_scope") or "") == "explore_only_non_certifying"
            for r in rows
        ),
        "deterministic_row_order_stable": rows == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "per_envelope_summary_present": all(env in envelope_summary for env in expected_envelopes),
        "policy_lineage_emitted": all(
            str(r.get("analysis_surface_policy_id") or "") != ""
            and str(r.get("basin_detector_policy_id") or "") != ""
            and str(r.get("shape_taxonomy_policy_id") or "") != ""
            and str(r.get("shape_taxonomy_lock_policy_id") or "") != ""
            for r in rows
        ),
    }
    if compare_determinism_pass is not None:
        checks["taxonomy_rows_determinism_pass"] = bool(compare_determinism_pass)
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
            "phase": "p23_p1d_taxonomy_readout",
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
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "counts": {
            "rows_count": len(rows),
            "case_count": len(case_summaries),
            "join_missing_count": int(join_missing_count),
        },
        "expected_envelope_classes": expected_envelopes,
        "envelope_summary": envelope_summary,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }

    summary_json_path = reports / "p23_taxonomy_readout_summary_v1.json"
    summary_md_path = reports / "p23_taxonomy_readout_summary_v1.md"
    rows_json_path = reports / "p23_taxonomy_readout_rows_v1.json"
    rows_jsonl_path = reports / "p23_taxonomy_readout_rows_v1.jsonl"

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
            "phase": "p23_p1d_taxonomy_readout",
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
