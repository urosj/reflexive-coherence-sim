#!/usr/bin/env python3
"""P23/P4 persistence and re-merge validation runner.

Tracks daughter-basin pair persistence over time with fixed window semantics,
transient-fragmentation filters, and explicit re-merge diagnostics.
"""

from __future__ import annotations

import argparse
from collections import deque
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

SUMMARY_SCHEMA_ID = "p23_persistence_remerge_summary_v1"
ROWS_SCHEMA_ID = "p23_persistence_remerge_rows_v1"
RUNNER_POLICY_ID = "p23_p4_persistence_remerge_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S006-p4-persistence-remerge-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_P2_ROOT = "outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2"
DEFAULT_P3_ROOT = "outputs/p23/S005-p3-daughter-localization-2026-03-25-r2"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_PERSISTENCE = {"none", "transient", "persistent", "persistent_with_remerge_late"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p2-root", default=DEFAULT_P2_ROOT)
    ap.add_argument("--p3-root", default=DEFAULT_P3_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_persistence_remerge_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--persistence-window-steps", type=int, default=30)
    ap.add_argument("--min-hold-steps", type=int, default=5)
    ap.add_argument("--min-duty-cycle", type=float, default=0.35)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P4 Persistence/Re-merge Summary",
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


def _join_rows(
    p1_rows: list[dict[str, Any]],
    p2_rows: list[dict[str, Any]],
    p3_rows: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], int]:
    p1_idx = {(str(r.get("row_id") or ""), int(r.get("step") or 0)): r for r in p1_rows}
    p2_idx = {(str(r.get("row_id") or ""), int(r.get("step") or 0)): r for r in p2_rows}
    joined: list[dict[str, Any]] = []
    miss = 0
    for p3 in p3_rows:
        key = (str(p3.get("row_id") or ""), int(p3.get("step") or 0))
        p1 = p1_idx.get(key)
        p2 = p2_idx.get(key)
        if p1 is None or p2 is None:
            miss += 1
            continue
        joined.append({"p1": p1, "p2": p2, "p3": p3})
    joined.sort(key=lambda x: (str(x["p3"].get("row_id") or ""), int(x["p3"].get("step") or 0)))
    return joined, miss


def _build_rows(
    *,
    joined_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    persistence_window_steps: int,
    min_hold_steps: int,
    min_duty_cycle: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for item in joined_rows:
        row_id = str(item["p3"].get("row_id") or "")
        grouped.setdefault(row_id, []).append(item)

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for row_id in sorted(grouped.keys()):
        series = grouped[row_id]
        series.sort(key=lambda x: int(x["p3"].get("step") or 0))

        active_window: deque[int] = deque(maxlen=max(1, persistence_window_steps))
        active_streak = 0
        had_persistent = False
        first_persistent_step: int | None = None
        first_remerge_step: int | None = None
        remerge_events = 0
        persistent_rows = 0
        transient_rows = 0
        persistent_with_remerge_late_rows = 0
        candidate_rows = 0
        separation_active_rows = 0
        prev_sep = False
        pair_id = f"{row_id}:pair:d1_d2"

        for item in series:
            p1 = item["p1"]
            p2 = item["p2"]
            p3 = item["p3"]
            step = int(p3.get("step") or 0)
            candidate = bool(p3.get("basin_birth_candidate"))
            sep_active = bool(p1.get("two_daughter_basin_candidate"))
            if candidate:
                candidate_rows += 1
            if sep_active:
                separation_active_rows += 1

            active_streak = (active_streak + 1) if sep_active else 0
            active_window.append(1 if sep_active else 0)
            duty = float(sum(active_window)) / float(len(active_window))
            hold_pass = active_streak >= max(1, min_hold_steps)
            duty_pass = duty >= float(min_duty_cycle)
            persistence_window_pass = bool(sep_active and hold_pass and duty_pass)

            if persistence_window_pass:
                had_persistent = True
                if first_persistent_step is None:
                    first_persistent_step = step

            remerge_event = bool(prev_sep and not sep_active and had_persistent)
            if remerge_event:
                remerge_events += 1
                if first_remerge_step is None:
                    first_remerge_step = step
            prev_sep = sep_active

            status = "none"
            if candidate:
                if persistence_window_pass:
                    status = "persistent"
                    persistent_rows += 1
                elif had_persistent and not sep_active:
                    status = "persistent_with_remerge_late"
                    persistent_with_remerge_late_rows += 1
                else:
                    status = "transient"
                    transient_rows += 1

            level_c_acceptance_blocked_by_persistence = status != "persistent"
            persistent_with_remerge_late_default_non_level_c = status == "persistent_with_remerge_late"
            time_to_remerge = None
            if first_persistent_step is not None and first_remerge_step is not None:
                time_to_remerge = int(first_remerge_step - first_persistent_step)

            out_rows.append(
                {
                    "schema_id": "p23_persistence_remerge_row_v1",
                    "row_id": row_id,
                    "cell": str(p3.get("cell") or ""),
                    "mode": str(p3.get("mode") or ""),
                    "step": step,
                    "authoritative_case": bool(p3.get("authoritative_case")),
                    "non_authoritative_probe_case": bool(p3.get("non_authoritative_probe_case")),
                    "observation_envelope_class": str(p3.get("observation_envelope_class") or ""),
                    "domain_adapt_interval": p3.get("domain_adapt_interval"),
                    "bridge_persistence_remerge_policy_id": str(
                        pids.get("p23_bridge_persistence_remerge_policy_id") or ""
                    ),
                    "component_lineage_match_policy_id": str(
                        pids.get("p23_component_lineage_match_policy_id") or ""
                    ),
                    "basin_region_lineage_match_policy_id": str(
                        pids.get("p23_basin_region_lineage_match_policy_id") or ""
                    ),
                    "persistence_window_steps": int(max(1, persistence_window_steps)),
                    "min_hold_steps": int(max(1, min_hold_steps)),
                    "min_duty_cycle": float(min_duty_cycle),
                    "candidate_pair_id": pair_id,
                    "basin_birth_candidate": bool(candidate),
                    "separation_active": bool(sep_active),
                    "separation_active_streak_steps": int(active_streak),
                    "rolling_active_fraction": float(duty),
                    "persistence_window_pass": bool(persistence_window_pass),
                    "transient_fragmentation_filtered": bool(candidate and not persistence_window_pass),
                    "persistence_status": status,
                    "remerge_event": bool(remerge_event),
                    "remerge_seen": bool(first_remerge_step is not None),
                    "first_persistent_step": first_persistent_step,
                    "first_remerge_step": first_remerge_step,
                    "time_to_remerge_steps": time_to_remerge,
                    "support_component_id_lineage": list(p1.get("support_component_id_lineage") or []),
                    "basin_region_id_lineage": list(p1.get("basin_region_id_lineage") or []),
                    "degeneracy_status": str(p2.get("degeneracy_status") or "none"),
                    "localization_bucket": str(p3.get("localization_bucket") or "none"),
                    "soft_axis_alignment_bucket": str(p3.get("soft_axis_alignment_bucket") or "none"),
                    "level_c_acceptance_blocked_by_persistence": bool(
                        level_c_acceptance_blocked_by_persistence
                    ),
                    "persistent_with_remerge_late_default_non_level_c": bool(
                        persistent_with_remerge_late_default_non_level_c
                    ),
                    "bridge_diagnostic_only": True,
                    "runtime_mutation_gate_forbidden": True,
                }
            )

        if had_persistent and first_remerge_step is not None:
            final_decision = "persistent_with_remerge_late"
        elif had_persistent:
            final_decision = "persistent"
        elif candidate_rows > 0:
            final_decision = "transient"
        else:
            final_decision = "none"

        time_to_remerge_first = None
        if first_persistent_step is not None and first_remerge_step is not None:
            time_to_remerge_first = int(first_remerge_step - first_persistent_step)
        remerge_rate = float(remerge_events) / float(max(1, persistent_rows))

        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(series[0]["p3"].get("cell") or ""),
                "mode": str(series[0]["p3"].get("mode") or ""),
                "authoritative_case": bool(series[0]["p3"].get("authoritative_case")),
                "non_authoritative_probe_case": bool(series[0]["p3"].get("non_authoritative_probe_case")),
                "observation_envelope_class": str(
                    series[0]["p3"].get("observation_envelope_class") or ""
                ),
                "domain_adapt_interval": series[0]["p3"].get("domain_adapt_interval"),
                "steps_total": len(series),
                "candidate_rows": int(candidate_rows),
                "separation_active_rows": int(separation_active_rows),
                "transient_rows": int(transient_rows),
                "persistent_rows": int(persistent_rows),
                "persistent_with_remerge_late_rows": int(persistent_with_remerge_late_rows),
                "remerge_events": int(remerge_events),
                "first_persistent_step": first_persistent_step,
                "first_remerge_step": first_remerge_step,
                "time_to_remerge_first_steps": time_to_remerge_first,
                "remerge_rate": float(remerge_rate),
                "persistence_decision": final_decision,
                "level_c_acceptance_blocked_by_persistence": final_decision != "persistent",
                "persistent_with_remerge_late_default_non_level_c": (
                    final_decision == "persistent_with_remerge_late"
                ),
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))
    case_summaries.sort(key=lambda c: str(c["row_id"]))
    return out_rows, case_summaries


def _per_envelope_summary(
    case_summaries: list[dict[str, Any]],
    expected_envelopes: list[str],
) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {
        env: {
            "case_count": 0,
            "authoritative_case_count": 0,
            "probe_case_count": 0,
            "candidate_rows": 0,
            "persistent_rows": 0,
            "transient_rows": 0,
            "persistent_with_remerge_late_rows": 0,
            "remerge_events": 0,
            "decision_counts": {
                "none": 0,
                "transient": 0,
                "persistent": 0,
                "persistent_with_remerge_late": 0,
            },
        }
        for env in expected_envelopes
    }
    for c in case_summaries:
        env = str(c.get("observation_envelope_class") or "unclassified")
        out.setdefault(
            env,
            {
                "case_count": 0,
                "authoritative_case_count": 0,
                "probe_case_count": 0,
                "candidate_rows": 0,
                "persistent_rows": 0,
                "transient_rows": 0,
                "persistent_with_remerge_late_rows": 0,
                "remerge_events": 0,
                "decision_counts": {
                    "none": 0,
                    "transient": 0,
                    "persistent": 0,
                    "persistent_with_remerge_late": 0,
                },
            },
        )
        b = out[env]
        b["case_count"] += 1
        b["candidate_rows"] += int(c.get("candidate_rows") or 0)
        b["persistent_rows"] += int(c.get("persistent_rows") or 0)
        b["transient_rows"] += int(c.get("transient_rows") or 0)
        b["persistent_with_remerge_late_rows"] += int(c.get("persistent_with_remerge_late_rows") or 0)
        b["remerge_events"] += int(c.get("remerge_events") or 0)
        dec = str(c.get("persistence_decision") or "none")
        if dec not in b["decision_counts"]:
            b["decision_counts"][dec] = 0
        b["decision_counts"][dec] += 1
        if bool(c.get("authoritative_case")):
            b["authoritative_case_count"] += 1
        if bool(c.get("non_authoritative_probe_case")):
            b["probe_case_count"] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P4")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p2_root = resolve_from_root(args.p2_root)
    p3_root = resolve_from_root(args.p3_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p2_summary_path = p2_root / "reports" / "p23_degeneracy_witness_summary_v1.json"
    p3_summary_path = p3_root / "reports" / "p23_daughter_localization_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p2_rows_path = p2_root / "reports" / "p23_degeneracy_witness_rows_v1.json"
    p3_rows_path = p3_root / "reports" / "p23_daughter_localization_rows_v1.json"
    for path in (
        p1_summary_path,
        p2_summary_path,
        p3_summary_path,
        p1_rows_path,
        p2_rows_path,
        p3_rows_path,
    ):
        if not path.exists():
            raise FileNotFoundError(f"Missing input artifact: {path}")

    p1_summary = read_json(p1_summary_path)
    p2_summary = read_json(p2_summary_path)
    p3_summary = read_json(p3_summary_path)
    if bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary not green; P4 cannot run")
    if bool((p2_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P2 summary not green; P4 cannot run")
    if bool((p3_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P3 summary not green; P4 cannot run")

    p1_rows = (read_json(p1_rows_path).get("rows") or [])
    p2_rows = (read_json(p2_rows_path).get("rows") or [])
    p3_rows = (read_json(p3_rows_path).get("rows") or [])
    if not (isinstance(p1_rows, list) and isinstance(p2_rows, list) and isinstance(p3_rows, list)):
        raise ValueError("P1/P2/P3 rows payloads must be arrays")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    pids_payload = read_json(policy_ids_path)
    pids = pids_payload.get("p23_policy_ids") or {}
    policy_bundle = read_json(policy_bundle_path)
    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    joined_rows, join_missing_count = _join_rows(
        p1_rows=p1_rows,
        p2_rows=p2_rows,
        p3_rows=p3_rows,
    )
    rows, case_summaries = _build_rows(
        joined_rows=joined_rows,
        pids=pids,
        persistence_window_steps=int(max(1, args.persistence_window_steps)),
        min_hold_steps=int(max(1, args.min_hold_steps)),
        min_duty_cycle=float(args.min_duty_cycle),
    )
    per_envelope = _per_envelope_summary(case_summaries, expected_envelopes)

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "candidate_pair_id": r["candidate_pair_id"],
                "separation_active": r["separation_active"],
                "rolling_active_fraction": r["rolling_active_fraction"],
                "persistence_window_pass": r["persistence_window_pass"],
                "persistence_status": r["persistence_status"],
                "remerge_event": r["remerge_event"],
                "support_component_id_lineage": r["support_component_id_lineage"],
                "basin_region_id_lineage": r["basin_region_id_lineage"],
            }
            for r in rows
        ]
    )
    case_digest = canonical_hash(case_summaries)

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(compare_summary.get("rows_digest") or "") == rows_digest
            and str(compare_summary.get("case_summaries_digest") or "") == case_digest
        )

    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p2_all_pass": bool((p2_summary.get("checks") or {}).get("all_pass")),
        "p3_all_pass": bool((p3_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "declare_persistence_window_policy_locked": all(
            int(r.get("persistence_window_steps") or 0) == int(max(1, args.persistence_window_steps))
            and int(r.get("min_hold_steps") or 0) == int(max(1, args.min_hold_steps))
            and abs(float(r.get("min_duty_cycle") or 0.0) - float(args.min_duty_cycle)) <= 1e-12
            for r in rows
        ),
        "track_lifetime_and_remerge_emitted": all(
            "remerge_event" in r and "first_remerge_step" in r and "time_to_remerge_steps" in r
            for r in rows
        ),
        "persistence_status_enum_valid": all(
            str(r.get("persistence_status") or "") in VALID_PERSISTENCE for r in rows
        ),
        "remerge_rate_time_distributions_emitted": all(
            "remerge_rate" in c and "time_to_remerge_first_steps" in c for c in case_summaries
        ),
        "lineage_payloads_emitted": all(
            isinstance(r.get("support_component_id_lineage"), list)
            and isinstance(r.get("basin_region_id_lineage"), list)
            for r in rows
        ),
        "transient_fragmentation_filter_present": all(
            "transient_fragmentation_filtered" in r for r in rows
        ),
        "forbid_level_c_if_persistence_fails": all(
            bool(r.get("level_c_acceptance_blocked_by_persistence"))
            == (str(r.get("persistence_status") or "") != "persistent")
            for r in rows
        ),
        "persistent_with_remerge_late_default_non_level_c": all(
            (str(r.get("persistence_status") or "") != "persistent_with_remerge_late")
            or bool(r.get("persistent_with_remerge_late_default_non_level_c"))
            for r in rows
        ),
        "deterministic_row_order_stable": rows
        == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
        "join_fail_closed_pass": int(join_missing_count) == 0,
        "bridge_diagnostic_only_non_mutating_enforced": all(
            bool(r.get("bridge_diagnostic_only")) and bool(r.get("runtime_mutation_gate_forbidden"))
            for r in rows
        ),
    }
    if compare_determinism_pass is not None:
        checks["persistence_remerge_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p4_persistence_remerge",
        },
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_summary_path": rel(p1_summary_path),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1_rows_path": rel(p1_rows_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
            "p2_root": rel(p2_root),
            "p2_summary_path": rel(p2_summary_path),
            "p2_summary_sha256": sha256_path(p2_summary_path),
            "p2_rows_path": rel(p2_rows_path),
            "p2_rows_sha256": sha256_path(p2_rows_path),
            "p3_root": rel(p3_root),
            "p3_summary_path": rel(p3_summary_path),
            "p3_summary_sha256": sha256_path(p3_summary_path),
            "p3_rows_path": rel(p3_rows_path),
            "p3_rows_sha256": sha256_path(p3_rows_path),
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "persistence_contract": {
            "bridge_persistence_remerge_policy_id": str(
                pids.get("p23_bridge_persistence_remerge_policy_id") or ""
            ),
            "persistence_window_steps": int(max(1, args.persistence_window_steps)),
            "min_hold_steps": int(max(1, args.min_hold_steps)),
            "min_duty_cycle": float(args.min_duty_cycle),
        },
        "counts": {
            "rows_count": len(rows),
            "case_count": len(case_summaries),
            "join_missing_count": int(join_missing_count),
        },
        "expected_envelope_classes": expected_envelopes,
        "per_envelope_summary": per_envelope,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "case_summaries_digest": case_digest,
        "checks": checks,
    }
    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": rows,
    }

    summary_json_path = reports / "p23_persistence_remerge_summary_v1.json"
    summary_md_path = reports / "p23_persistence_remerge_summary_v1.md"
    rows_json_path = reports / "p23_persistence_remerge_rows_v1.json"
    rows_jsonl_path = reports / "p23_persistence_remerge_rows_v1.jsonl"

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
            "phase": "p23_p4_persistence_remerge",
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
