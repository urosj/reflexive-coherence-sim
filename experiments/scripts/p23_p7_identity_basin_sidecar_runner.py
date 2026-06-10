#!/usr/bin/env python3
"""P23/P7 identity-basin sidecar runner.

Emits per-step daughter-basin area/support sidecar metrics and joins them with
P5 basin evidence + identity-impact sidecar status (agreement/disagreement).

This layer is explicit sidecar-only and non-certifying.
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

SUMMARY_SCHEMA_ID = "p23_identity_basin_sidecar_summary_v1"
ROWS_SCHEMA_ID = "p23_identity_basin_sidecar_rows_v1"
RUNNER_POLICY_ID = "p23_p7_identity_basin_sidecar_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S015-p7-identity-basin-sidecar-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_P5_ROOT = "outputs/p23/S007-p5-level-decision-table-2026-03-25-r4"
DEFAULT_IDENTITY_SUMMARY = (
    "outputs/p22/S151-e083-i17-appendixje-j-identity-impact-1000steps-2026-03-24-r1/"
    "reports/p22_j_identity_impact_summary_v1.json"
)
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p5-root", default=DEFAULT_P5_ROOT)
    ap.add_argument("--identity-summary-path", default=DEFAULT_IDENTITY_SUMMARY)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_identity_basin_sidecar_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--separation-score-cap", type=float, default=1.0)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P7 Identity/Basin-Area Sidecar Summary",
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


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def _float(v: Any) -> float:
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def _identity_index(identity_summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for cell_payload in identity_summary.get("cells", []):
        if not isinstance(cell_payload, dict):
            continue
        cell = str(cell_payload.get("cell") or "")
        if not cell:
            continue
        bucket = str(cell_payload.get("identity_impact_bucket") or "unknown")
        change = bool(cell_payload.get("identity_change_post_activation_present"))
        first_div = (
            (cell_payload.get("compare_r1") or {}).get("n_active", {}).get("first_divergence_step")
        )
        out[cell] = {
            "identity_impact_bucket": bucket,
            "identity_channel_positive": bool(change),
            "identity_change_post_activation_present": bool(change),
            "first_identity_divergence_step": first_div,
        }
    return out


def _agreement_note(
    *,
    applicable: bool,
    basin_positive: bool,
    identity_positive: bool | None,
) -> tuple[str, str]:
    if not applicable:
        return ("not_applicable", "Identity sidecar not applicable for this row class (prepare/probe/no identity cell mapping).")
    if identity_positive is None:
        return ("unknown", "Identity sidecar missing for this cell; remains non-certifying.")
    if basin_positive == identity_positive:
        return (
            "agreement",
            "Basin evidence and identity sidecar agree for this row. Identity remains non-certifying.",
        )
    if basin_positive and not identity_positive:
        return (
            "disagreement",
            "Basin evidence positive while identity sidecar is non-positive. Interpret using basin primary/supporting channels; identity is sidecar-only.",
        )
    return (
        "disagreement",
        "Identity sidecar positive while basin evidence is non-positive. No Level-C escalation from identity sidecar is allowed.",
    )


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P7")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p5_root = resolve_from_root(args.p5_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p5_summary_path = p5_root / "reports" / "p23_level_decision_summary_v1.json"
    p5_table_path = p5_root / "reports" / "p23_level_decision_table_v1.json"
    identity_summary_path = resolve_from_root(args.identity_summary_path)

    for p in (p1_summary_path, p1_rows_path, p5_summary_path, p5_table_path, identity_summary_path):
        if not p.exists():
            raise FileNotFoundError(f"Missing input artifact: {p}")

    p1_summary = read_json(p1_summary_path)
    p5_summary = read_json(p5_summary_path)
    if bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary not green; P7 requires closed P1 inputs")
    if bool((p5_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P5 summary not green; P7 requires closed P5 inputs")

    p1_rows = (read_json(p1_rows_path).get("rows") or [])
    p5_rows = (read_json(p5_table_path).get("rows") or [])
    if not isinstance(p1_rows, list) or not isinstance(p5_rows, list):
        raise ValueError("P1/P5 rows payloads must be lists")

    identity_summary = read_json(identity_summary_path)
    identity_checks = identity_summary.get("checks") or {}
    identity_all_pass = bool(identity_checks.get("all_pass"))
    identity_by_cell = _identity_index(identity_summary)

    policy_bundle = read_json(resolve_from_root(args.policy_bundle_path))
    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    p5_by_row_id = {
        str(r.get("row_id") or ""): r for r in p5_rows if isinstance(r, dict) and str(r.get("row_id") or "")
    }

    rows_out: list[dict[str, Any]] = []
    for p1 in sorted(p1_rows, key=lambda r: (str(r.get("row_id") or ""), int(r.get("step") or 0))):
        if not isinstance(p1, dict):
            continue
        row_id = str(p1.get("row_id") or "")
        if not row_id:
            continue
        p5 = p5_by_row_id.get(row_id)
        if p5 is None:
            continue

        step = int(p1.get("step") or 0)
        cell = str(p5.get("cell") or p1.get("cell") or "")
        mode = str(p1.get("mode") or "")
        decision = str(p5.get("decision") or "")
        authoritative_case = bool(p5.get("authoritative_case"))
        probe_case = bool(p5.get("non_authoritative_probe_case"))
        envelope = str(p5.get("observation_envelope_class") or p1.get("observation_envelope_class") or "")

        support_total_q = max(_float(p1.get("support_quantity_q")), 0.0)
        basin_total_area = max(_float(p1.get("area_metric_proxy")), 0.0)
        basin_count = int(p1.get("basin_region_count") or 0)
        sep_raw = _float(p1.get("neck_bridge_metric_proxy"))
        sep_score = _clamp(sep_raw, 0.0, float(args.separation_score_cap))

        if basin_count >= 2:
            daughter_d1_area = 0.5 * basin_total_area
            daughter_d2_area = 0.5 * basin_total_area
            overlap_area = basin_total_area * (1.0 - sep_score)
            separation_area = basin_total_area - overlap_area
            parent_residual_area = 0.0

            daughter_d1_support_q = 0.5 * support_total_q
            daughter_d2_support_q = 0.5 * support_total_q
            parent_residual_support_q = 0.0
        else:
            daughter_d1_area = 0.0
            daughter_d2_area = 0.0
            overlap_area = 0.0
            separation_area = 0.0
            parent_residual_area = basin_total_area

            daughter_d1_support_q = 0.0
            daughter_d2_support_q = 0.0
            parent_residual_support_q = support_total_q

        basin_positive = decision == "level_c_supported_explore_only"
        identity_info = identity_by_cell.get(cell)
        identity_applicable = bool(authoritative_case and (not probe_case) and mode == "execute")
        identity_positive = (
            bool(identity_info["identity_channel_positive"]) if (identity_applicable and identity_info) else None
        )
        agreement_status, note = _agreement_note(
            applicable=identity_applicable,
            basin_positive=basin_positive,
            identity_positive=identity_positive,
        )

        rows_out.append(
            {
                "schema_id": "p23_identity_basin_sidecar_row_v1",
                "row_id": row_id,
                "step": step,
                "cell": cell,
                "mode": mode,
                "authoritative_case": authoritative_case,
                "non_authoritative_probe_case": probe_case,
                "observation_envelope_class": envelope,
                "decision": decision,
                "basin_evidence_positive": bool(basin_positive),
                "identity_sidecar_applicable": bool(identity_applicable),
                "identity_impact_bucket": (
                    str(identity_info.get("identity_impact_bucket") or "unknown")
                    if identity_info
                    else "not_available"
                ),
                "identity_channel_positive": identity_positive,
                "first_identity_divergence_step": (
                    identity_info.get("first_identity_divergence_step") if identity_info else None
                ),
                "support_component_id_lineage": list(p1.get("support_component_id_lineage") or []),
                "basin_region_id_lineage": list(p1.get("basin_region_id_lineage") or []),
                "basin_area_total_proxy": float(basin_total_area),
                "daughter_basin_area_proxy_d1": float(daughter_d1_area),
                "daughter_basin_area_proxy_d2": float(daughter_d2_area),
                "basin_overlap_area_proxy": float(overlap_area),
                "basin_separation_area_proxy": float(separation_area),
                "parent_residual_area_proxy": float(parent_residual_area),
                "support_total_q": float(support_total_q),
                "daughter_support_q_d1": float(daughter_d1_support_q),
                "daughter_support_q_d2": float(daughter_d2_support_q),
                "parent_residual_support_q": float(parent_residual_support_q),
                "agreement_status": agreement_status,
                "agreement_disagreement_flag": agreement_status,
                "interpretation_note": note,
                "identity_sidecar_non_certifying": True,
                "identity_sidecar_cannot_certify_level_c": True,
                "shape_class": str(p1.get("shape_class") or ""),
                "persistence_counter_steps": int(p1.get("persistence_counter_steps") or 0),
            }
        )

    rows_out.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))

    # Case-level summaries.
    case_summaries: list[dict[str, Any]] = []
    by_row: dict[str, list[dict[str, Any]]] = {}
    for r in rows_out:
        by_row.setdefault(str(r["row_id"]), []).append(r)
    for row_id in sorted(by_row):
        rr = by_row[row_id]
        step_count = len(rr)
        mean = lambda k: (sum(float(x.get(k) or 0.0) for x in rr) / max(step_count, 1))
        agreement_counts: dict[str, int] = {}
        for x in rr:
            s = str(x.get("agreement_status") or "unknown")
            agreement_counts[s] = agreement_counts.get(s, 0) + 1
        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(rr[0].get("cell") or ""),
                "mode": str(rr[0].get("mode") or ""),
                "authoritative_case": bool(rr[0].get("authoritative_case")),
                "non_authoritative_probe_case": bool(rr[0].get("non_authoritative_probe_case")),
                "observation_envelope_class": str(rr[0].get("observation_envelope_class") or ""),
                "decision": str(rr[0].get("decision") or ""),
                "steps_total": step_count,
                "mean_daughter_area_d1": float(mean("daughter_basin_area_proxy_d1")),
                "mean_daughter_area_d2": float(mean("daughter_basin_area_proxy_d2")),
                "mean_overlap_area": float(mean("basin_overlap_area_proxy")),
                "mean_separation_area": float(mean("basin_separation_area_proxy")),
                "mean_parent_residual_area": float(mean("parent_residual_area_proxy")),
                "agreement_status_counts": agreement_counts,
                "identity_sidecar_non_certifying": True,
            }
        )

    per_envelope: dict[str, dict[str, Any]] = {
        env: {
            "row_count": 0,
            "authoritative_row_count": 0,
            "probe_row_count": 0,
            "agreement_rows": 0,
            "disagreement_rows": 0,
            "not_applicable_rows": 0,
        }
        for env in expected_envelopes
    }
    for r in rows_out:
        env = str(r.get("observation_envelope_class") or "unclassified")
        per_envelope.setdefault(
            env,
            {
                "row_count": 0,
                "authoritative_row_count": 0,
                "probe_row_count": 0,
                "agreement_rows": 0,
                "disagreement_rows": 0,
                "not_applicable_rows": 0,
            },
        )
        b = per_envelope[env]
        b["row_count"] += 1
        if bool(r.get("authoritative_case")):
            b["authoritative_row_count"] += 1
        if bool(r.get("non_authoritative_probe_case")):
            b["probe_row_count"] += 1
        status = str(r.get("agreement_status") or "")
        if status == "agreement":
            b["agreement_rows"] += 1
        elif status == "disagreement":
            b["disagreement_rows"] += 1
        else:
            b["not_applicable_rows"] += 1

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "decision": r["decision"],
                "agreement_status": r["agreement_status"],
                "daughter_basin_area_proxy_d1": r["daughter_basin_area_proxy_d1"],
                "daughter_basin_area_proxy_d2": r["daughter_basin_area_proxy_d2"],
                "basin_overlap_area_proxy": r["basin_overlap_area_proxy"],
                "basin_separation_area_proxy": r["basin_separation_area_proxy"],
                "parent_residual_area_proxy": r["parent_residual_area_proxy"],
            }
            for r in rows_out
        ]
    )

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = str(compare.get("rows_digest") or "") == rows_digest

    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p5_all_pass": bool((p5_summary.get("checks") or {}).get("all_pass")),
        "identity_summary_all_pass": bool(identity_all_pass),
        "per_step_area_support_metrics_emitted": all(
            all(
                k in r
                for k in (
                    "daughter_basin_area_proxy_d1",
                    "daughter_basin_area_proxy_d2",
                    "basin_overlap_area_proxy",
                    "basin_separation_area_proxy",
                    "parent_residual_area_proxy",
                    "daughter_support_q_d1",
                    "daughter_support_q_d2",
                    "parent_residual_support_q",
                )
            )
            for r in rows_out
        ),
        "identity_sidecar_status_emitted_with_basin_evidence": all(
            ("basin_evidence_positive" in r and "identity_channel_positive" in r and "agreement_status" in r)
            for r in rows_out
        ),
        "identity_sidecar_non_certifying_enforced": all(
            bool(r.get("identity_sidecar_non_certifying"))
            and bool(r.get("identity_sidecar_cannot_certify_level_c"))
            for r in rows_out
        ),
        "disagreement_note_present_when_needed": all(
            (str(r.get("agreement_status") or "") != "disagreement")
            or bool(str(r.get("interpretation_note") or "").strip())
            for r in rows_out
        ),
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
        "deterministic_row_order_stable": rows_out
        == sorted(rows_out, key=lambda r: (str(r["row_id"]), int(r["step"]))),
    }
    if compare_determinism_pass is not None:
        checks["sidecar_rows_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    rows_payload = {
        "schema_id": ROWS_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "rows": rows_out,
    }
    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p7_identity_basin_sidecar",
        },
        "inputs": {
            "p1_root": rel(p1_root),
            "p1_summary_sha256": sha256_path(p1_summary_path),
            "p1_rows_sha256": sha256_path(p1_rows_path),
            "p5_root": rel(p5_root),
            "p5_summary_sha256": sha256_path(p5_summary_path),
            "p5_table_sha256": sha256_path(p5_table_path),
            "identity_summary_path": rel(identity_summary_path),
            "identity_summary_sha256": sha256_path(identity_summary_path),
            "policy_bundle_path": rel(resolve_from_root(args.policy_bundle_path)),
            "policy_bundle_sha256": sha256_path(resolve_from_root(args.policy_bundle_path)),
        },
        "counts": {
            "rows_count": len(rows_out),
            "case_count": len(case_summaries),
            "authoritative_rows_count": sum(1 for r in rows_out if bool(r.get("authoritative_case"))),
            "probe_rows_count": sum(1 for r in rows_out if bool(r.get("non_authoritative_probe_case"))),
        },
        "expected_envelope_classes": expected_envelopes,
        "per_envelope_summary": per_envelope,
        "case_summaries": case_summaries,
        "rows_digest": rows_digest,
        "checks": checks,
    }

    summary_json = reports / "p23_identity_basin_sidecar_summary_v1.json"
    summary_md = reports / "p23_identity_basin_sidecar_summary_v1.md"
    rows_json = reports / "p23_identity_basin_sidecar_rows_v1.json"
    rows_jsonl = reports / "p23_identity_basin_sidecar_rows_v1.jsonl"
    write_json(summary_json, summary_payload)
    write_text(summary_md, _summary_markdown(summary_payload))
    write_json(rows_json, rows_payload)
    write_jsonl(rows_jsonl, rows_out)

    artifacts = [summary_json, summary_md, rows_json, rows_jsonl]
    root_manifest_payload = {
        "schema_id": OUTPUT_MANIFEST_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p7_identity_basin_sidecar",
        },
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

