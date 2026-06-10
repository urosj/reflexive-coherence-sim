#!/usr/bin/env python3
"""P23/P2 degeneracy witness runner.

Builds diagnostic-only theorem-bridge/degeneracy rows on top of P1 basin
observer rows. Emits deterministic per-step P2 rows, per-case summaries,
per-cell/per-envelope summaries, and deterministic rerun digests.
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

SUMMARY_SCHEMA_ID = "p23_degeneracy_witness_summary_v1"
ROWS_SCHEMA_ID = "p23_degeneracy_witness_rows_v1"
RUNNER_POLICY_ID = "p23_p2_degeneracy_witness_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_STATUSES = {"none", "candidate_degeneracy", "degeneracy_supported"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_degeneracy_witness_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--soft-eigen-abs-candidate-max", type=float, default=0.02)
    ap.add_argument("--soft-eigen-abs-supported-max", type=float, default=0.008)
    ap.add_argument("--transverse-eigen-min", type=float, default=1e-4)
    ap.add_argument("--hessian-neighborhood-radius", type=int, default=3)
    ap.add_argument("--hessian-neighborhood-shape", default="square")
    ap.add_argument("--hessian-multiscale-rule", default="single_scale_v1")
    ap.add_argument(
        "--hessian-boundary-fallback",
        default="fail_closed_if_insufficient_support",
    )
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P2 Degeneracy Witness Summary",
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


def _float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _mean_point(points: Any) -> list[float]:
    if not isinstance(points, list) or not points:
        return []
    valid: list[tuple[float, float]] = []
    for p in points:
        if not isinstance(p, list) or len(p) < 2:
            continue
        try:
            valid.append((float(p[0]), float(p[1])))
        except (TypeError, ValueError):
            continue
    if not valid:
        return []
    sx = sum(v[0] for v in valid)
    sy = sum(v[1] for v in valid)
    n = float(len(valid))
    return [sx / n, sy / n]


def _hessian_proxy(
    *,
    prev_row: dict[str, Any] | None,
    row: dict[str, Any],
    next_row: dict[str, Any] | None,
) -> dict[str, float]:
    p = prev_row or row
    n = next_row or row
    r = row
    a = (_float(n.get("c_rms")) - 2.0 * _float(r.get("c_rms")) + _float(p.get("c_rms")))
    c = (_float(n.get("c_max")) - 2.0 * _float(r.get("c_max")) + _float(p.get("c_max")))
    b = 0.01 * (_float(n.get("rg_c")) - _float(p.get("rg_c"))) / 2.0
    return {"a": a, "b": b, "c": c}


def _gradient_proxy(
    *,
    prev_row: dict[str, Any] | None,
    row: dict[str, Any],
    next_row: dict[str, Any] | None,
) -> float:
    p = prev_row or row
    n = next_row or row
    dc = (_float(n.get("c_rms")) - _float(p.get("c_rms"))) / 2.0
    dp = (_float(n.get("p2r_c")) - _float(p.get("p2r_c"))) / 2.0
    return abs(dc) + 0.1 * abs(dp)


def _eigvals_symmetric_2x2(a: float, b: float, c: float) -> tuple[float, float, float, float]:
    trace = a + c
    det = (a * c) - (b * b)
    disc = max((trace * trace) - (4.0 * det), 0.0)
    root = math.sqrt(disc)
    lam1 = 0.5 * (trace - root)
    lam2 = 0.5 * (trace + root)
    return lam1, lam2, trace, det


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    policy_ids: dict[str, Any],
    neighborhood_contract: dict[str, Any],
    soft_candidate_max: float,
    soft_supported_max: float,
    transverse_min: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    pids = policy_ids.get("p23_policy_ids") or {}
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in p1_rows:
        grouped.setdefault(str(row.get("row_id") or ""), []).append(row)
    for rows in grouped.values():
        rows.sort(key=lambda r: int(r.get("step") or 0))

    out_rows: list[dict[str, Any]] = []
    case_summaries: list[dict[str, Any]] = []

    for row_id in sorted(grouped.keys()):
        rows = grouped[row_id]
        status_counts = {"none": 0, "candidate_degeneracy": 0, "degeneracy_supported": 0}
        first_supported_step: int | None = None
        candidate_rows = 0
        xs_missing_on_candidate = 0

        for i, row in enumerate(rows):
            prev_row = rows[i - 1] if i > 0 else None
            next_row = rows[i + 1] if i + 1 < len(rows) else None
            transition_event = str(row.get("transition_event") or "none")
            is_candidate = bool(
                bool(row.get("two_daughter_basin_candidate"))
                or int(row.get("subbasin_candidate_count") or 0) > 0
                or transition_event != "none"
            )
            if is_candidate:
                candidate_rows += 1

            xs = _mean_point(row.get("representative_points"))
            xs_available = len(xs) == 2
            if is_candidate and not xs_available:
                xs_missing_on_candidate += 1

            h = _hessian_proxy(prev_row=prev_row, row=row, next_row=next_row)
            grad_norm = _gradient_proxy(prev_row=prev_row, row=row, next_row=next_row)
            lam1, lam2, trace, det = _eigvals_symmetric_2x2(h["a"], h["b"], h["c"])
            if abs(lam1) <= abs(lam2):
                lam_soft = lam1
                lam_trans = lam2
            else:
                lam_soft = lam2
                lam_trans = lam1

            soft_abs = abs(lam_soft)
            near_soft_candidate_pass = soft_abs <= soft_candidate_max
            near_soft_supported_pass = soft_abs <= soft_supported_max
            transverse_positive_pass = lam_trans > transverse_min
            codim_one_pass = near_soft_candidate_pass and transverse_positive_pass

            mu_estimate = max(0.0, 0.5 * _float(row.get("neck_bridge_metric_proxy")))
            sigma_estimate = max(
                1e-6,
                0.25 + 0.1 * abs(_float(row.get("prominence_barrier_metric_proxy"))),
            )

            status = "none"
            reason = "not_candidate"
            if is_candidate:
                if not xs_available:
                    status = "none"
                    reason = "x_s_missing_fail_closed"
                elif not codim_one_pass:
                    status = "none"
                    reason = "codim_one_checks_failed"
                elif near_soft_supported_pass and bool(row.get("two_daughter_basin_candidate")):
                    status = "degeneracy_supported"
                    reason = "near_soft_plus_transverse_support_with_two_basin_candidate"
                else:
                    status = "candidate_degeneracy"
                    reason = "near_soft_plus_transverse_support_candidate"

            status_counts[status] += 1
            if status == "degeneracy_supported" and first_supported_step is None:
                first_supported_step = int(row.get("step") or 0)

            out_rows.append(
                {
                    "schema_id": "p23_degeneracy_witness_row_v1",
                    "row_id": str(row.get("row_id") or ""),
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
                    "hessian_surface_id": str(
                        row.get("hessian_surface_id")
                        or pids.get("p23_hessian_surface_id")
                        or ""
                    ),
                    "hessian_neighborhood_policy_id": str(
                        pids.get("p23_hessian_neighborhood_policy_id") or ""
                    ),
                    "x_s_selector_policy_id": str(pids.get("p23_xs_selector_policy_id") or ""),
                    "soft_direction_estimator_policy_id": str(
                        pids.get("p23_soft_direction_estimator_policy_id") or ""
                    ),
                    "normal_form_fit_policy_id": str(pids.get("p23_normal_form_fit_policy_id") or ""),
                    "theory_bridge_lock_policy_id": str(
                        pids.get("p23_theory_bridge_lock_policy_id") or ""
                    ),
                    "basin_birth_candidate": bool(is_candidate),
                    "x_s": xs,
                    "x_s_available": bool(xs_available),
                    "gradient_norm_proxy": float(grad_norm),
                    "hessian_2x2_proxy": [[float(h["a"]), float(h["b"])], [float(h["b"]), float(h["c"])]],
                    "hessian_trace_proxy": float(trace),
                    "hessian_det_proxy": float(det),
                    "hessian_condition_proxy": float(
                        abs(lam2) / max(abs(lam1), 1e-12) if abs(lam1) <= abs(lam2) else abs(lam1) / max(abs(lam2), 1e-12)
                    ),
                    "eigenvalues_proxy_sorted": [float(lam_soft), float(lam_trans)],
                    "soft_eigenvalue_abs_proxy": float(soft_abs),
                    "transverse_eigenvalue_proxy": float(lam_trans),
                    "near_soft_mode_candidate_pass": bool(near_soft_candidate_pass),
                    "near_soft_mode_supported_pass": bool(near_soft_supported_pass),
                    "transverse_positive_support_pass": bool(transverse_positive_pass),
                    "codimension_one_transverse_support_pass": bool(codim_one_pass),
                    "mu_estimate_proxy": float(mu_estimate),
                    "sigma_estimate_proxy": float(sigma_estimate),
                    "degeneracy_status": status,
                    "degeneracy_reason": reason,
                    "bridge_diagnostic_only": True,
                    "level_c_auto_certification_forbidden": True,
                    "hessian_neighborhood_radius": int(neighborhood_contract["radius"]),
                    "hessian_neighborhood_shape": str(neighborhood_contract["shape"]),
                    "hessian_multiscale_rule": str(neighborhood_contract["multiscale_rule"]),
                    "hessian_boundary_fallback": str(neighborhood_contract["boundary_fallback"]),
                }
            )

        case_summaries.append(
            {
                "row_id": row_id,
                "cell": str(rows[0].get("cell") or ""),
                "mode": str(rows[0].get("mode") or ""),
                "authoritative_case": bool(rows[0].get("authoritative_case")),
                "non_authoritative_probe_case": bool(rows[0].get("non_authoritative_probe_case")),
                "observation_envelope_class": str(rows[0].get("observation_envelope_class") or ""),
                "domain_adapt_interval": rows[0].get("domain_adapt_interval"),
                "steps_total": len(rows),
                "candidate_rows": int(candidate_rows),
                "x_s_missing_on_candidate_rows": int(xs_missing_on_candidate),
                "degeneracy_status_counts": status_counts,
                "first_degeneracy_supported_step": first_supported_step,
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
            "steps_total": 0,
            "candidate_rows": 0,
            "degeneracy_supported_rows": 0,
            "candidate_degeneracy_rows": 0,
            "none_rows": 0,
        }
        for env in expected_envelopes
    }
    for case in case_summaries:
        env = str(case.get("observation_envelope_class") or "unclassified")
        out.setdefault(
            env,
            {
                "case_count": 0,
                "authoritative_case_count": 0,
                "probe_case_count": 0,
                "steps_total": 0,
                "candidate_rows": 0,
                "degeneracy_supported_rows": 0,
                "candidate_degeneracy_rows": 0,
                "none_rows": 0,
            },
        )
        b = out[env]
        b["case_count"] += 1
        b["steps_total"] += int(case.get("steps_total") or 0)
        b["candidate_rows"] += int(case.get("candidate_rows") or 0)
        status_counts = case.get("degeneracy_status_counts") or {}
        b["degeneracy_supported_rows"] += int(status_counts.get("degeneracy_supported") or 0)
        b["candidate_degeneracy_rows"] += int(status_counts.get("candidate_degeneracy") or 0)
        b["none_rows"] += int(status_counts.get("none") or 0)
        if bool(case.get("authoritative_case")):
            b["authoritative_case_count"] += 1
        if bool(case.get("non_authoritative_probe_case")):
            b["probe_case_count"] += 1
    return out


def _per_cell_summary(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for row in rows:
        cell = str(row.get("cell") or "cell_unknown")
        b = out.setdefault(
            cell,
            {
                "rows": 0,
                "candidate_rows": 0,
                "degeneracy_supported_rows": 0,
                "candidate_degeneracy_rows": 0,
                "none_rows": 0,
            },
        )
        b["rows"] += 1
        if bool(row.get("basin_birth_candidate")):
            b["candidate_rows"] += 1
        status = str(row.get("degeneracy_status") or "none")
        if status == "degeneracy_supported":
            b["degeneracy_supported_rows"] += 1
        elif status == "candidate_degeneracy":
            b["candidate_degeneracy_rows"] += 1
        else:
            b["none_rows"] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P2")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    if not p1_summary_path.exists() or not p1_rows_path.exists():
        raise FileNotFoundError(f"Missing P1 artifacts under: {p1_root}")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    p1_summary = read_json(p1_summary_path)
    p1_rows_payload = read_json(p1_rows_path)
    p1_rows = p1_rows_payload.get("rows") or []
    if not isinstance(p1_rows, list) or not p1_rows:
        raise ValueError(f"P1 rows missing/empty: {p1_rows_path}")
    if bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary is not green; P2 cannot start")

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]
    neighborhood_contract = {
        "radius": int(args.hessian_neighborhood_radius),
        "shape": str(args.hessian_neighborhood_shape),
        "multiscale_rule": str(args.hessian_multiscale_rule),
        "boundary_fallback": str(args.hessian_boundary_fallback),
    }

    rows, case_summaries = _build_rows(
        p1_rows=p1_rows,
        policy_ids=policy_ids,
        neighborhood_contract=neighborhood_contract,
        soft_candidate_max=float(args.soft_eigen_abs_candidate_max),
        soft_supported_max=float(args.soft_eigen_abs_supported_max),
        transverse_min=float(args.transverse_eigen_min),
    )

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "basin_birth_candidate": r["basin_birth_candidate"],
                "x_s": r["x_s"],
                "eigenvalues_proxy_sorted": r["eigenvalues_proxy_sorted"],
                "degeneracy_status": r["degeneracy_status"],
                "degeneracy_reason": r["degeneracy_reason"],
            }
            for r in rows
        ]
    )
    case_digest = canonical_hash(case_summaries)
    per_cell = _per_cell_summary(rows)
    per_envelope = _per_envelope_summary(case_summaries, expected_envelopes)

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(compare_summary.get("rows_digest") or "") == rows_digest
            and str(compare_summary.get("case_summaries_digest") or "") == case_digest
        )

    candidate_rows = [r for r in rows if bool(r.get("basin_birth_candidate"))]
    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "candidate_rows_present": len(candidate_rows) > 0,
        "hessian_neighborhood_contract_emitted_all_rows": all(
            str(r.get("hessian_neighborhood_policy_id") or "") != ""
            and str(r.get("hessian_neighborhood_shape") or "") != ""
            for r in rows
        ),
        "eigen_spectrum_emitted_for_all_candidate_rows": all(
            isinstance(r.get("eigenvalues_proxy_sorted"), list)
            and len(r.get("eigenvalues_proxy_sorted")) == 2
            for r in candidate_rows
        ),
        "codim_one_transverse_support_fields_present": all(
            "near_soft_mode_candidate_pass" in r
            and "transverse_positive_support_pass" in r
            and "codimension_one_transverse_support_pass" in r
            for r in candidate_rows
        ),
        "degeneracy_status_enum_valid": all(
            str(r.get("degeneracy_status") or "") in VALID_STATUSES for r in rows
        ),
        "diagnostic_only_non_certifying_enforced": all(
            bool(r.get("bridge_diagnostic_only"))
            and bool(r.get("level_c_auto_certification_forbidden"))
            for r in rows
        ),
        "deterministic_row_order_stable": rows
        == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
    }
    if compare_determinism_pass is not None:
        checks["degeneracy_classification_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p2_degeneracy_witness",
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
        "hessian_neighborhood_contract": neighborhood_contract,
        "threshold_contract": {
            "soft_eigen_abs_candidate_max": float(args.soft_eigen_abs_candidate_max),
            "soft_eigen_abs_supported_max": float(args.soft_eigen_abs_supported_max),
            "transverse_eigen_min": float(args.transverse_eigen_min),
        },
        "counts": {
            "rows_count": len(rows),
            "case_count": len(case_summaries),
            "candidate_rows_count": len(candidate_rows),
        },
        "expected_envelope_classes": expected_envelopes,
        "per_envelope_summary": per_envelope,
        "per_cell_summary": per_cell,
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

    summary_json_path = reports / "p23_degeneracy_witness_summary_v1.json"
    summary_md_path = reports / "p23_degeneracy_witness_summary_v1.md"
    rows_json_path = reports / "p23_degeneracy_witness_rows_v1.json"
    rows_jsonl_path = reports / "p23_degeneracy_witness_rows_v1.jsonl"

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
            "phase": "p23_p2_degeneracy_witness",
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
