#!/usr/bin/env python3
"""P23/P5 integrated level decision-table runner.

Builds one integrated decision row per imported candidate lane by combining
P1/P2/P3/P4 summaries under an explicit explore-only decision contract.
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

TABLE_SCHEMA_ID = "p23_level_decision_table_v1"
SUMMARY_SCHEMA_ID = "p23_level_decision_summary_v1"
RUNNER_POLICY_ID = "p23_p5_level_decision_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S007-p5-level-decision-table-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_P2_ROOT = "outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2"
DEFAULT_P3_ROOT = "outputs/p23/S005-p3-daughter-localization-2026-03-25-r2"
DEFAULT_P4_ROOT = "outputs/p23/S006-p4-persistence-remerge-2026-03-25-r2"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_DECISIONS = {
    "level_b_only",
    "level_ij_only",
    "level_c_not_reached",
    "level_c_supported_explore_only",
}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p2-root", default=DEFAULT_P2_ROOT)
    ap.add_argument("--p3-root", default=DEFAULT_P3_ROOT)
    ap.add_argument("--p4-root", default=DEFAULT_P4_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_level_decision_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--weak-localization-min-fraction", type=float, default=0.20)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P5 Integrated Level Decision Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- all_pass: `{payload['checks']['all_pass']}`",
        "",
        "## Checks",
        "",
    ]
    for key, value in payload["checks"].items():
        lines.append(f"- `{key}`: `{value}`")
    return "\n".join(lines) + "\n"


def _index_case_summaries(summary_payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for c in summary_payload.get("case_summaries", []):
        if not isinstance(c, dict):
            continue
        row_id = str(c.get("row_id") or "")
        if row_id:
            out[row_id] = c
    return out


def _dominant_bucket(counts: dict[str, Any], ordered: list[str], default: str = "none") -> str:
    best = default
    best_n = -1
    for key in ordered:
        n = int(counts.get(key) or 0)
        if n > best_n:
            best_n = n
            best = key
    return best


def _build_rows(
    *,
    p1_cases: dict[str, dict[str, Any]],
    p2_cases: dict[str, dict[str, Any]],
    p3_cases: dict[str, dict[str, Any]],
    p4_cases: dict[str, dict[str, Any]],
    p4_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    weak_localization_min_fraction: float,
    classification_determinism_pass: bool,
    projection_determinism_pass: bool,
) -> list[dict[str, Any]]:
    row_ids = sorted(set(p1_cases) | set(p2_cases) | set(p3_cases) | set(p4_cases))
    p4_rows_by_row: dict[str, list[dict[str, Any]]] = {}
    for r in p4_rows:
        row_id = str(r.get("row_id") or "")
        if row_id:
            p4_rows_by_row.setdefault(row_id, []).append(r)
    for rows in p4_rows_by_row.values():
        rows.sort(key=lambda x: int(x.get("step") or 0))

    rows: list[dict[str, Any]] = []
    for row_id in row_ids:
        p1 = p1_cases.get(row_id, {})
        p2 = p2_cases.get(row_id, {})
        p3 = p3_cases.get(row_id, {})
        p4 = p4_cases.get(row_id, {})
        p4_series = p4_rows_by_row.get(row_id, [])
        rep_row = None
        # Prefer lineage from persistent daughter state when available.
        for r in p4_series:
            if str(r.get("persistence_status") or "") == "persistent":
                if len(list(r.get("basin_region_id_lineage") or [])) >= 2:
                    rep_row = r
                    break
        # Fallback: any separated daughter-lineage candidate row.
        if rep_row is None:
            for r in p4_series:
                if bool(r.get("basin_birth_candidate")) and len(
                    list(r.get("basin_region_id_lineage") or [])
                ) >= 2:
                    rep_row = r
                    break
        # Final fallback: first candidate, else first row.
        if rep_row is None:
            for r in p4_series:
                if bool(r.get("basin_birth_candidate")):
                    rep_row = r
                    break
        if rep_row is None and p4_series:
            rep_row = p4_series[0]
        rep_support_lineage = list((rep_row or {}).get("support_component_id_lineage") or [])
        rep_basin_lineage = list((rep_row or {}).get("basin_region_id_lineage") or [])

        authoritative_case = bool(p1.get("authoritative_case", p2.get("authoritative_case", False)))
        non_authoritative_probe_case = bool(
            p1.get("non_authoritative_probe_case", p2.get("non_authoritative_probe_case", False))
        )
        candidate_rows = int(p4.get("candidate_rows", p3.get("candidate_rows", p2.get("candidate_rows", 0))) or 0)

        parent_basin_identified = bool(int(p1.get("transition_up_count") or 0) > 0)
        degeneracy_counts = p2.get("degeneracy_status_counts") or {}
        degen_supported_n = int(degeneracy_counts.get("degeneracy_supported") or 0)
        degen_candidate_n = int(degeneracy_counts.get("candidate_degeneracy") or 0)
        degeneracy_status = (
            "degeneracy_supported"
            if degen_supported_n > 0
            else ("candidate_degeneracy" if degen_candidate_n > 0 else "none")
        )
        transverse_positivity_status = (
            "pass"
            if degen_supported_n > 0
            else ("fail" if candidate_rows > 0 else "not_applicable")
        )
        daughter_separator_status = (
            "pass"
            if parent_basin_identified and int(p4.get("separation_active_rows") or 0) > 0
            else ("fail" if candidate_rows > 0 else "not_applicable")
        )
        # Barrier depth is represented by a stable localization-support proxy in this wave.
        loc_counts = p3.get("localization_bucket_counts") or {}
        loc_app = int(p3.get("localization_applicable_rows") or 0)
        loc_aligned = int(loc_counts.get("aligned") or 0)
        loc_weak = int(loc_counts.get("weakly_aligned") or 0)
        loc_mismatch = int(loc_counts.get("mismatch") or 0)
        weak_frac = (float(loc_weak) / float(max(1, loc_app))) if loc_app > 0 else 0.0
        barrier_depth_status = (
            "pass"
            if (loc_app > 0 and ((loc_aligned > 0) or (weak_frac >= weak_localization_min_fraction)))
            else ("fail" if candidate_rows > 0 else "not_applicable")
        )
        persistence_status = str(p4.get("persistence_decision") or "none")
        remerge_status = (
            "remerge_late"
            if persistence_status == "persistent_with_remerge_late" or int(p4.get("remerge_events") or 0) > 0
            else ("no_remerge" if persistence_status == "persistent" else "not_applicable")
        )
        if loc_aligned > 0:
            localization_bucket = "aligned"
        elif loc_weak > 0:
            localization_bucket = "weakly_aligned"
        elif loc_mismatch > 0:
            localization_bucket = "mismatch"
        else:
            localization_bucket = "none"
        axis_counts = p3.get("soft_axis_alignment_bucket_counts") or {}
        soft_axis_alignment_bucket = _dominant_bucket(
            axis_counts,
            ordered=["aligned", "weakly_aligned", "mismatch", "none"],
            default="none",
        )

        primary_basin_pass = parent_basin_identified and (daughter_separator_status == "pass")
        primary_persistence_pass = persistence_status == "persistent"
        supporting_degeneracy_pass = degeneracy_status == "degeneracy_supported"
        supporting_localization_pass = localization_bucket in {"aligned", "weakly_aligned"}
        remerge_gate_pass = remerge_status != "remerge_late"
        authoritative_gate_pass = authoritative_case and (not non_authoritative_probe_case)

        level_c_supported = bool(
            authoritative_gate_pass
            and primary_basin_pass
            and primary_persistence_pass
            and supporting_degeneracy_pass
            and supporting_localization_pass
            and remerge_gate_pass
        )
        if level_c_supported:
            decision = "level_c_supported_explore_only"
        else:
            if candidate_rows <= 0:
                decision = "level_b_only"
            elif primary_basin_pass and primary_persistence_pass:
                decision = "level_c_not_reached"
            else:
                decision = "level_ij_only"

        rows.append(
            {
                "schema_id": "p23_level_decision_row_v1",
                "row_id": row_id,
                "cell": str(p1.get("cell") or p2.get("cell") or p3.get("cell") or p4.get("cell") or ""),
                "mode": str(p1.get("mode") or p2.get("mode") or p3.get("mode") or p4.get("mode") or ""),
                "authoritative_case": bool(authoritative_case),
                "non_authoritative_probe_case": bool(non_authoritative_probe_case),
                "observation_envelope_class": str(
                    p1.get("observation_envelope_class")
                    or p2.get("observation_envelope_class")
                    or p3.get("observation_envelope_class")
                    or p4.get("observation_envelope_class")
                    or ""
                ),
                "domain_adapt_interval": (
                    p1.get("domain_adapt_interval")
                    if "domain_adapt_interval" in p1
                    else p2.get("domain_adapt_interval")
                ),
                "decision_label_policy_id": str(pids.get("p23_decision_label_policy_id") or ""),
                "component_lineage_match_policy_id": str(
                    pids.get("p23_component_lineage_match_policy_id") or ""
                ),
                "basin_region_lineage_match_policy_id": str(
                    pids.get("p23_basin_region_lineage_match_policy_id") or ""
                ),
                "support_component_id_lineage": rep_support_lineage,
                "basin_region_id_lineage": rep_basin_lineage,
                "candidate_rows": int(candidate_rows),
                "parent_basin_identified": bool(parent_basin_identified),
                "degeneracy_status": degeneracy_status,
                "transverse_positivity_status": transverse_positivity_status,
                "daughter_separator_status": daughter_separator_status,
                "barrier_depth_status": barrier_depth_status,
                "persistence_status": persistence_status,
                "remerge_status": remerge_status,
                "localization_bucket": localization_bucket,
                "soft_axis_alignment_bucket": soft_axis_alignment_bucket,
                "classification_determinism_pass": bool(classification_determinism_pass),
                "projection_determinism_pass": bool(projection_determinism_pass),
                "decision": decision,
                "level_c_supported_gate_pass": bool(level_c_supported),
                "level_c_supported_explore_only_hard_rule_pass": bool(
                    (decision != "level_c_supported_explore_only") or level_c_supported
                ),
                "explore_only": True,
                "claim_lane_forbidden": True,
            }
        )
    rows.sort(key=lambda r: str(r["row_id"]))
    return rows


def _per_envelope(rows: list[dict[str, Any]], expected_envelopes: list[str]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {
        env: {
            "row_count": 0,
            "authoritative_row_count": 0,
            "probe_row_count": 0,
            "decision_counts": {
                "level_b_only": 0,
                "level_ij_only": 0,
                "level_c_not_reached": 0,
                "level_c_supported_explore_only": 0,
            },
        }
        for env in expected_envelopes
    }
    for r in rows:
        env = str(r.get("observation_envelope_class") or "unclassified")
        out.setdefault(
            env,
            {
                "row_count": 0,
                "authoritative_row_count": 0,
                "probe_row_count": 0,
                "decision_counts": {
                    "level_b_only": 0,
                    "level_ij_only": 0,
                    "level_c_not_reached": 0,
                    "level_c_supported_explore_only": 0,
                },
            },
        )
        b = out[env]
        b["row_count"] += 1
        if bool(r.get("authoritative_case")):
            b["authoritative_row_count"] += 1
        if bool(r.get("non_authoritative_probe_case")):
            b["probe_row_count"] += 1
        d = str(r.get("decision") or "")
        if d not in b["decision_counts"]:
            b["decision_counts"][d] = 0
        b["decision_counts"][d] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P5")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p2_root = resolve_from_root(args.p2_root)
    p3_root = resolve_from_root(args.p3_root)
    p4_root = resolve_from_root(args.p4_root)

    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p2_summary_path = p2_root / "reports" / "p23_degeneracy_witness_summary_v1.json"
    p3_summary_path = p3_root / "reports" / "p23_daughter_localization_summary_v1.json"
    p4_summary_path = p4_root / "reports" / "p23_persistence_remerge_summary_v1.json"
    p4_rows_path = p4_root / "reports" / "p23_persistence_remerge_rows_v1.json"
    for path in (p1_summary_path, p2_summary_path, p3_summary_path, p4_summary_path, p4_rows_path):
        if not path.exists():
            raise FileNotFoundError(f"Missing input artifact: {path}")

    p1_summary = read_json(p1_summary_path)
    p2_summary = read_json(p2_summary_path)
    p3_summary = read_json(p3_summary_path)
    p4_summary = read_json(p4_summary_path)
    p4_rows_payload = read_json(p4_rows_path)
    p4_rows = p4_rows_payload.get("rows") or []
    if not isinstance(p4_rows, list):
        raise ValueError("P4 rows payload must be a list")
    for src in (p1_summary, p2_summary, p3_summary, p4_summary):
        if bool((src.get("checks") or {}).get("all_pass")) is not True:
            raise ValueError("Upstream summary not green; P5 cannot run")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    pids = policy_ids.get("p23_policy_ids") or {}
    policy_bundle = read_json(policy_bundle_path)
    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    p1_cases = _index_case_summaries(p1_summary)
    p2_cases = _index_case_summaries(p2_summary)
    p3_cases = _index_case_summaries(p3_summary)
    p4_cases = _index_case_summaries(p4_summary)

    projection_determinism_pass = bool(
        (p2_summary.get("checks") or {}).get("degeneracy_classification_determinism_pass")
        and (p3_summary.get("checks") or {}).get("localization_bucket_determinism_pass")
    )
    classification_determinism_pass = bool(
        projection_determinism_pass
        and (p4_summary.get("checks") or {}).get("persistence_remerge_determinism_pass")
    )

    rows = _build_rows(
        p1_cases=p1_cases,
        p2_cases=p2_cases,
        p3_cases=p3_cases,
        p4_cases=p4_cases,
        p4_rows=p4_rows,
        pids=pids,
        weak_localization_min_fraction=float(args.weak_localization_min_fraction),
        classification_determinism_pass=classification_determinism_pass,
        projection_determinism_pass=projection_determinism_pass,
    )
    per_envelope = _per_envelope(rows, expected_envelopes)

    table_hash = canonical_hash(rows)
    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "decision": r["decision"],
                "parent_basin_identified": r["parent_basin_identified"],
                "degeneracy_status": r["degeneracy_status"],
                "transverse_positivity_status": r["transverse_positivity_status"],
                "daughter_separator_status": r["daughter_separator_status"],
                "barrier_depth_status": r["barrier_depth_status"],
                "persistence_status": r["persistence_status"],
                "remerge_status": r["remerge_status"],
                "localization_bucket": r["localization_bucket"],
                "soft_axis_alignment_bucket": r["soft_axis_alignment_bucket"],
                "authoritative_case": r["authoritative_case"],
                "non_authoritative_probe_case": r["non_authoritative_probe_case"],
            }
            for r in rows
        ]
    )

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(compare_summary.get("decision_table_hash") or "") == table_hash
            and str(compare_summary.get("rows_digest") or "") == rows_digest
        )

    checks: dict[str, Any] = {
        "rows_emitted": len(rows) > 0,
        "explicit_final_decision_emitted": all(str(r.get("decision") or "") in VALID_DECISIONS for r in rows),
        "hard_rule_no_level_c_without_all_channels": all(
            bool(r.get("level_c_supported_explore_only_hard_rule_pass")) for r in rows
        ),
        "authoritative_probe_separation_enforced": all(
            (not bool(r.get("non_authoritative_probe_case")))
            or str(r.get("decision") or "") != "level_c_supported_explore_only"
            for r in rows
        ),
        "lineage_fields_emitted": all(
            isinstance(r.get("support_component_id_lineage"), list)
            and isinstance(r.get("basin_region_id_lineage"), list)
            for r in rows
        ),
        "decision_table_hash_emitted": isinstance(table_hash, str) and len(table_hash) == 64,
        "proof_obligation_fields_present": all(
            "parent_basin_identified" in r
            and "degeneracy_status" in r
            and "transverse_positivity_status" in r
            and "daughter_separator_status" in r
            and "barrier_depth_status" in r
            and "persistence_status" in r
            and "remerge_status" in r
            and "localization_bucket" in r
            and "soft_axis_alignment_bucket" in r
            and "classification_determinism_pass" in r
            and "projection_determinism_pass" in r
            and "authoritative_case" in r
            and "non_authoritative_probe_case" in r
            for r in rows
        ),
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
        "explore_only_label_policy_enforced": all(
            bool(r.get("explore_only")) and bool(r.get("claim_lane_forbidden")) for r in rows
        ),
    }
    if compare_determinism_pass is not None:
        checks["integrated_table_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p5_integrated_level_decision",
        },
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p2_root": rel(p2_root),
            "p2_summary_path": rel(p2_summary_path),
            "p2_summary_sha256": sha256_path(p2_summary_path),
            "p3_root": rel(p3_root),
            "p3_summary_path": rel(p3_summary_path),
            "p3_summary_sha256": sha256_path(p3_summary_path),
            "p4_root": rel(p4_root),
            "p4_summary_path": rel(p4_summary_path),
            "p4_summary_sha256": sha256_path(p4_summary_path),
            "p4_rows_path": rel(p4_rows_path),
            "p4_rows_sha256": sha256_path(p4_rows_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "decision_contract": {
            "decision_label_policy_id": str(pids.get("p23_decision_label_policy_id") or ""),
            "allowed_decisions": sorted(VALID_DECISIONS),
            "weak_localization_min_fraction": float(args.weak_localization_min_fraction),
            "hard_rule_level_c_requires_all_channels": True,
            "probe_rows_never_authoritative_level_c": True,
            "persistent_with_remerge_late_non_level_c_default": True,
        },
        "counts": {
            "rows_count": len(rows),
            "authoritative_rows_count": sum(1 for r in rows if bool(r.get("authoritative_case"))),
            "probe_rows_count": sum(1 for r in rows if bool(r.get("non_authoritative_probe_case"))),
        },
        "expected_envelope_classes": expected_envelopes,
        "per_envelope_summary": per_envelope,
        "rows_digest": rows_digest,
        "decision_table_hash": table_hash,
        "checks": checks,
    }
    table_payload = {
        "schema_id": TABLE_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": rows,
    }

    summary_json_path = reports / "p23_level_decision_summary_v1.json"
    summary_md_path = reports / "p23_level_decision_summary_v1.md"
    table_json_path = reports / "p23_level_decision_table_v1.json"
    table_jsonl_path = reports / "p23_level_decision_table_v1.jsonl"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(table_json_path, table_payload)
    write_jsonl(table_jsonl_path, rows)

    artifact_paths = [summary_json_path, summary_md_path, table_json_path, table_jsonl_path]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p5_integrated_level_decision",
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
