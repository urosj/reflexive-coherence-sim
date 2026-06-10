#!/usr/bin/env python3
"""P23/P1e vs P1e-v2 topology comparison runner.

Compares legacy P1e readout rows against direct-surface P1e-v2 rows and emits:
- separator agreement
- P1e-v2 under-recognition flags
- coarse failure-reason buckets for relation/partition mismatches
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

SUMMARY_SCHEMA_ID = "p23_p1e_comparator_summary_v1"
ROWS_SCHEMA_ID = "p23_p1e_comparator_rows_v1"
RUNNER_POLICY_ID = "p23_p1e_comparator_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S210-p1e-comparator-adapt3-s202-2026-03-30-r1"
DEFAULT_P1E_ROOT = "outputs/p23/S209-p1e-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r1"
DEFAULT_P1EV2_ROOT = "outputs/p23/S208-p1e-v2-primitive-composition-observer-adapt3-s202-bothcells1000-2026-03-30-r1"

VALID_REASON = {
    "none",
    "separator_and_relation_absent",
    "routes_without_partition",
    "separator_candidate_only",
    "separator_not_completed",
}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1e-root", default=DEFAULT_P1E_ROOT)
    ap.add_argument("--p1ev2-root", default=DEFAULT_P1EV2_ROOT)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P1e vs P1e-v2 Comparator Summary",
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
    idx: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        idx[(str(row.get("row_id") or ""), int(row.get("step") or 0))] = row
    return idx


def _failure_reason(*, p1e_sep: str, v2_sep: str, v2_encloses: str, v2_connects: str, v2_routes: str) -> str:
    if p1e_sep == v2_sep:
        return "none"
    if p1e_sep == "complete" and v2_sep == "none":
        if v2_routes in {"candidate", "present", "complete"} and v2_encloses == "none" and v2_connects == "none":
            return "routes_without_partition"
        if v2_encloses == "none" and v2_connects == "none" and v2_routes == "none":
            return "separator_and_relation_absent"
        return "separator_not_completed"
    if p1e_sep == "complete" and v2_sep == "candidate":
        return "separator_candidate_only"
    return "separator_not_completed"


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23 comparator runs.")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1e_root = resolve_from_root(args.p1e_root)
    p1ev2_root = resolve_from_root(args.p1ev2_root)

    p1e_summary_path = p1e_root / "reports" / "p23_primitive_composition_observer_summary_v1.json"
    p1e_rows_path = p1e_root / "reports" / "p23_primitive_composition_observer_rows_v1.json"
    p1ev2_summary_path = p1ev2_root / "reports" / "p23_primitive_composition_observer_v2_summary_v1.json"
    p1ev2_rows_path = p1ev2_root / "reports" / "p23_primitive_composition_observer_v2_rows_v1.json"

    required = [p1e_summary_path, p1e_rows_path, p1ev2_summary_path, p1ev2_rows_path]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing comparator inputs: {missing}")

    p1e_summary = read_json(p1e_summary_path)
    p1ev2_summary = read_json(p1ev2_summary_path)
    if bool((p1e_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1e summary is not green; comparator aborted.")
    if bool((p1ev2_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1e-v2 summary is not green; comparator aborted.")

    p1e_rows = (read_json(p1e_rows_path).get("rows") or [])
    p1ev2_rows = (read_json(p1ev2_rows_path).get("rows") or [])
    if not isinstance(p1e_rows, list) or not isinstance(p1ev2_rows, list):
        raise ValueError("Rows payload missing list.")

    p1e_idx = _rows_index(p1e_rows)
    p1ev2_idx = _rows_index(p1ev2_rows)
    keys = sorted(set(p1e_idx.keys()) & set(p1ev2_idx.keys()))
    if not keys:
        raise ValueError("No shared (row_id,step) keys between P1e and P1e-v2.")

    rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []
    by_case: dict[str, list[dict[str, Any]]] = {}

    for row_id, step in keys:
        a = p1e_idx[(row_id, step)]
        b = p1ev2_idx[(row_id, step)]

        p1e_sep = str(a.get("relation_separates_ridge_region_i_region_j") or "none")
        v2_sep = str(b.get("relation_separates_ridge_region_i_region_j") or "none")
        v2_encloses = str(b.get("relation_encloses_basin_subbasin") or "none")
        v2_connects = str(b.get("relation_connects_channel_basin_i_basin_j") or "none")
        v2_routes = str(b.get("relation_routes_via_junction_channel_a_channel_b") or "none")

        separator_agreement = bool(p1e_sep == v2_sep)
        underrecognition = bool(p1e_sep == "complete" and v2_sep != "complete")
        reason = _failure_reason(
            p1e_sep=p1e_sep,
            v2_sep=v2_sep,
            v2_encloses=v2_encloses,
            v2_connects=v2_connects,
            v2_routes=v2_routes,
        )

        row = {
            "schema_id": "p23_p1e_comparator_row_v1",
            "row_id": row_id,
            "step": int(step),
            "cell": str(b.get("cell") or a.get("cell") or ""),
            "mode": str(b.get("mode") or a.get("mode") or ""),
            "authoritative_case": bool(b.get("authoritative_case")),
            "non_authoritative_probe_case": bool(b.get("non_authoritative_probe_case")),
            "observation_envelope_class": str(b.get("observation_envelope_class") or ""),
            "p1e_separator_status": p1e_sep,
            "p1ev2_separator_status": v2_sep,
            "p1e_vs_p1ev2_separator_agreement": separator_agreement,
            "p1ev2_underrecognition_flag": underrecognition,
            "p1ev2_relation_failure_reason": reason,
            "p1e_taxonomy_shape_class_from_p1d": str(a.get("taxonomy_shape_class_from_p1d") or ""),
            "p1ev2_taxonomy_shape_class_from_p1d": str(b.get("taxonomy_shape_class_from_p1d") or ""),
            "p1ev2_taxonomy_shape_class_v2_projection": str(b.get("taxonomy_shape_class_v2_projection") or ""),
            "p1ev2_taxonomy_compare_status": str(b.get("taxonomy_compare_status") or ""),
            "p1ev2_detection_mode": str(b.get("primitive_detection_mode") or ""),
            "p1ev2_surface_payload_source": str(b.get("primitive_surface_payload_source") or ""),
            "detector_scope_non_certifying": "explore_only_non_certifying",
        }
        rows.append(row)
        by_case.setdefault(row_id, []).append(row)

    rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))

    for row_id in sorted(by_case.keys()):
        case_rows = sorted(by_case[row_id], key=lambda r: int(r["step"]))
        first_under = next((int(r["step"]) for r in case_rows if bool(r["p1ev2_underrecognition_flag"])), None)
        reasons: dict[str, int] = {}
        for r in case_rows:
            key = str(r["p1ev2_relation_failure_reason"])
            reasons[key] = reasons.get(key, 0) + 1
        c0 = case_rows[0]
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": c0["cell"],
                "mode": c0["mode"],
                "authoritative_case": c0["authoritative_case"],
                "non_authoritative_probe_case": c0["non_authoritative_probe_case"],
                "observation_envelope_class": c0["observation_envelope_class"],
                "steps_total": int(len(case_rows)),
                "separator_agreement_count": int(sum(1 for r in case_rows if bool(r["p1e_vs_p1ev2_separator_agreement"]))),
                "p1ev2_underrecognition_count": int(sum(1 for r in case_rows if bool(r["p1ev2_underrecognition_flag"]))),
                "first_p1ev2_underrecognition_step": first_under,
                "p1ev2_relation_failure_reason_counts": reasons,
            }
        )

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "p1e_separator_status": r["p1e_separator_status"],
                "p1ev2_separator_status": r["p1ev2_separator_status"],
                "p1ev2_underrecognition_flag": r["p1ev2_underrecognition_flag"],
                "p1ev2_relation_failure_reason": r["p1ev2_relation_failure_reason"],
            }
            for r in rows
        ]
    )

    checks = {
        "p1e_all_pass": bool((p1e_summary.get("checks") or {}).get("all_pass")),
        "p1ev2_all_pass": bool((p1ev2_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "joined_keys_nonempty": len(keys) > 0,
        "deterministic_row_order_stable": rows == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "reason_enum_valid": all(str(r.get("p1ev2_relation_failure_reason") or "") in VALID_REASON for r in rows),
        "surface_direct_rows_present": any(str(r.get("p1ev2_detection_mode") or "") == "direct_surface_step" for r in rows),
    }
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1e_vs_p1ev2_comparator",
        },
        "inputs": {
            "p1e_root": rel(p1e_root),
            "p1e_summary_path": rel(p1e_summary_path),
            "p1e_summary_sha256": sha256_path(p1e_summary_path),
            "p1e_rows_path": rel(p1e_rows_path),
            "p1e_rows_sha256": sha256_path(p1e_rows_path),
            "p1ev2_root": rel(p1ev2_root),
            "p1ev2_summary_path": rel(p1ev2_summary_path),
            "p1ev2_summary_sha256": sha256_path(p1ev2_summary_path),
            "p1ev2_rows_path": rel(p1ev2_rows_path),
            "p1ev2_rows_sha256": sha256_path(p1ev2_rows_path),
        },
        "counts": {
            "rows_count": int(len(rows)),
            "case_count": int(len(case_summaries)),
        },
        "rows_digest": rows_digest,
        "case_summaries": case_summaries,
        "checks": checks,
    }

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": rows,
    }

    summary_json_path = reports / "p23_p1e_comparator_summary_v1.json"
    summary_md_path = reports / "p23_p1e_comparator_summary_v1.md"
    rows_json_path = reports / "p23_p1e_comparator_rows_v1.json"
    rows_jsonl_path = reports / "p23_p1e_comparator_rows_v1.jsonl"

    write_json(summary_json_path, summary_payload)
    write_text(summary_md_path, _summary_markdown(summary_payload))
    write_json(rows_json_path, rows_payload)
    write_jsonl(rows_jsonl_path, rows)

    artifacts = [summary_json_path, summary_md_path, rows_json_path, rows_jsonl_path]
    manifest = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p1e_vs_p1ev2_comparator",
        },
        "artifacts": [rel(p) for p in artifacts],
        "artifacts_sha256": {rel(p): sha256_path(p) for p in artifacts},
    }
    root_manifest_path = out_root / "p23_root_manifest_v1.json"
    write_json(root_manifest_path, manifest)

    hash_paths = artifacts + [root_manifest_path]
    hash_lines = [f"{sha256_path(p)}  {rel(p)}" for p in sorted(hash_paths)]
    write_text(out_root / "file_hashes.sha256", "\n".join(hash_lines) + "\n")

    print(rel(summary_json_path))


if __name__ == "__main__":
    main()

