#!/usr/bin/env python3
"""P23/P3 daughter localization comparator runner.

Compares normal-form predicted daughter loci (from P2 bridge rows) against
observed daughter loci (from P1 basin observer rows) on candidate steps.
Emits deterministic per-step localization rows and per-case/cell/envelope
summaries under explore-only, non-certifying discipline.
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

SUMMARY_SCHEMA_ID = "p23_daughter_localization_summary_v1"
ROWS_SCHEMA_ID = "p23_daughter_localization_rows_v1"
RUNNER_POLICY_ID = "p23_p3_daughter_localization_policy_v1"
OUTPUT_MANIFEST_SCHEMA_ID = "p23_output_manifest_v1"

DEFAULT_OUT_ROOT = "outputs/p23/S005-p3-daughter-localization-2026-03-25-r1"
DEFAULT_P1_ROOT = "outputs/p23/S003-p1-basin-observer-2026-03-25-r4"
DEFAULT_P2_ROOT = "outputs/p23/S004-p2-degeneracy-witness-2026-03-25-r2"
DEFAULT_POLICY_IDS_PATH = "experiments/policies/p23/basin_split/p23_policy_ids_v1.json"
DEFAULT_POLICY_BUNDLE_PATH = "experiments/policies/p23/basin_split/p23_policy_bundle_v1.json"

VALID_BUCKETS = {"none", "aligned", "weakly_aligned", "mismatch"}
VALID_AXIS_BUCKETS = {"none", "aligned", "weakly_aligned", "mismatch"}


def parse_args() -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out-root", default=DEFAULT_OUT_ROOT)
    ap.add_argument("--p1-root", default=DEFAULT_P1_ROOT)
    ap.add_argument("--p2-root", default=DEFAULT_P2_ROOT)
    ap.add_argument("--policy-ids-path", default=DEFAULT_POLICY_IDS_PATH)
    ap.add_argument("--policy-bundle-path", default=DEFAULT_POLICY_BUNDLE_PATH)
    ap.add_argument(
        "--compare-summary-path",
        default="",
        help="Optional prior p23_daughter_localization_summary_v1.json for determinism compare.",
    )
    ap.add_argument("--axis-aligned-cos-min", type=float, default=0.85)
    ap.add_argument("--axis-weak-cos-min", type=float, default=0.50)
    ap.add_argument("--localization-aligned-norm-max", type=float, default=0.35)
    ap.add_argument("--localization-weak-norm-max", type=float, default=0.90)
    ap.add_argument("--claim-lane", action="store_true")
    ap.add_argument("--allow-overwrite", action="store_true")
    return ap.parse_args()


def _summary_markdown(payload: dict[str, Any]) -> str:
    lines = [
        "# P23 P3 Daughter Localization Summary",
        "",
        f"- schema_id: `{payload['schema_id']}`",
        f"- policy_id: `{payload['policy_id']}`",
        f"- generated_at_utc: `{payload['generated_at_utc']}`",
        f"- rows_count: `{payload['counts']['rows_count']}`",
        f"- candidate_rows_count: `{payload['counts']['candidate_rows_count']}`",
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


def _vec_norm(x: float, y: float) -> float:
    return math.sqrt((x * x) + (y * y))


def _normalize(x: float, y: float) -> tuple[float, float]:
    n = _vec_norm(x, y)
    if n <= 1e-12:
        return 1.0, 0.0
    return x / n, y / n


def _soft_axis_from_hessian(hessian_2x2: Any) -> tuple[float, float]:
    if (
        not isinstance(hessian_2x2, list)
        or len(hessian_2x2) < 2
        or not isinstance(hessian_2x2[0], list)
        or not isinstance(hessian_2x2[1], list)
        or len(hessian_2x2[0]) < 2
        or len(hessian_2x2[1]) < 2
    ):
        return 1.0, 0.0
    a = _float(hessian_2x2[0][0])
    b = _float(hessian_2x2[0][1])
    c = _float(hessian_2x2[1][1])
    trace = a + c
    det = (a * c) - (b * b)
    disc = max((trace * trace) - (4.0 * det), 0.0)
    root = math.sqrt(disc)
    lam_soft = 0.5 * (trace - root)
    # Eigenvector for lam_soft: (b, lam-a) or (lam-c, b)
    vx = b
    vy = lam_soft - a
    if abs(vx) <= 1e-12 and abs(vy) <= 1e-12:
        vx = lam_soft - c
        vy = b
    return _normalize(vx, vy)


def _predict_daughters(
    x_s: list[float],
    e1: tuple[float, float],
    mu: float,
    sigma: float,
) -> tuple[list[list[float]], float]:
    if len(x_s) != 2 or sigma <= 0.0 or mu <= 0.0:
        return [], 0.0
    delta = math.sqrt(max(mu, 0.0) / max(2.0 * sigma, 1e-12))
    px = float(x_s[0])
    py = float(x_s[1])
    ex, ey = e1
    p1 = [px + (delta * ex), py + (delta * ey)]
    p2 = [px - (delta * ex), py - (delta * ey)]
    return [p1, p2], delta


def _dist(a: list[float], b: list[float]) -> float:
    return _vec_norm(float(a[0]) - float(b[0]), float(a[1]) - float(b[1]))


def _pair_errors(pred: list[list[float]], obs: list[list[float]]) -> tuple[float, float]:
    # Return (mean_abs, max_abs) with minimal 2-point assignment.
    d00 = _dist(pred[0], obs[0])
    d01 = _dist(pred[0], obs[1])
    d10 = _dist(pred[1], obs[0])
    d11 = _dist(pred[1], obs[1])
    sum_a = d00 + d11
    sum_b = d01 + d10
    if sum_a <= sum_b:
        vals = [d00, d11]
    else:
        vals = [d01, d10]
    return (sum(vals) / 2.0, max(vals))


def _axis_alignment_cos_abs(obs: list[list[float]], e1: tuple[float, float]) -> float:
    if len(obs) < 2:
        return 0.0
    vx = float(obs[1][0]) - float(obs[0][0])
    vy = float(obs[1][1]) - float(obs[0][1])
    ovx, ovy = _normalize(vx, vy)
    return abs((ovx * e1[0]) + (ovy * e1[1]))


def _axis_bucket(cos_abs: float, aligned_min: float, weak_min: float) -> str:
    if cos_abs >= aligned_min:
        return "aligned"
    if cos_abs >= weak_min:
        return "weakly_aligned"
    return "mismatch"


def _loc_bucket(
    *,
    norm_mean: float,
    axis_bucket: str,
    aligned_norm_max: float,
    weak_norm_max: float,
) -> str:
    if axis_bucket == "aligned" and norm_mean <= aligned_norm_max:
        return "aligned"
    if axis_bucket in {"aligned", "weakly_aligned"} and norm_mean <= weak_norm_max:
        return "weakly_aligned"
    return "mismatch"


def _build_rows(
    *,
    p1_rows: list[dict[str, Any]],
    p2_rows: list[dict[str, Any]],
    pids: dict[str, Any],
    axis_aligned_cos_min: float,
    axis_weak_cos_min: float,
    loc_aligned_norm_max: float,
    loc_weak_norm_max: float,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    p1_index: dict[tuple[str, int], dict[str, Any]] = {}
    for row in p1_rows:
        key = (str(row.get("row_id") or ""), int(row.get("step") or 0))
        p1_index[key] = row

    grouped: dict[str, list[dict[str, Any]]] = {}
    out_rows: list[dict[str, Any]] = []
    join_missing_count = 0

    for p2 in p2_rows:
        row_id = str(p2.get("row_id") or "")
        step = int(p2.get("step") or 0)
        p1 = p1_index.get((row_id, step))
        if p1 is None:
            join_missing_count += 1
            continue
        grouped.setdefault(row_id, []).append(p2)

        candidate = bool(p2.get("basin_birth_candidate"))
        x_s = _point_list([p2.get("x_s")])[0] if isinstance(p2.get("x_s"), list) and len(p2.get("x_s")) >= 2 else []
        mu = _float(p2.get("mu_estimate_proxy"))
        sigma = _float(p2.get("sigma_estimate_proxy"))
        e1 = _soft_axis_from_hessian(p2.get("hessian_2x2_proxy"))
        predicted, local_scale = _predict_daughters(x_s, e1, mu, sigma)
        observed = _point_list(p1.get("representative_points"))
        if len(observed) > 2:
            observed = observed[:2]

        loc_applicable = bool(candidate and len(predicted) == 2 and len(observed) == 2)
        abs_mean = 0.0
        abs_max = 0.0
        norm_mean = 0.0
        axis_cos = 0.0
        axis_bucket = "none"
        bucket = "none"
        reason = "not_candidate"

        if candidate:
            if len(predicted) != 2:
                bucket = "mismatch"
                axis_bucket = "none"
                reason = "prediction_unavailable_fail_closed"
            elif len(observed) != 2:
                bucket = "mismatch"
                axis_bucket = "none"
                reason = "observed_daughter_points_missing_fail_closed"
            else:
                abs_mean, abs_max = _pair_errors(predicted, observed)
                # Normalize against a policy-pinned local geometric scale that is
                # robust to underfit delta while preserving split-local geometry.
                obs_sep = _dist(observed[0], observed[1])
                local_scale = max(local_scale, 0.5 * obs_sep, 1e-6)
                norm_mean = abs_mean / local_scale
                axis_cos = _axis_alignment_cos_abs(observed, e1)
                axis_bucket = _axis_bucket(axis_cos, axis_aligned_cos_min, axis_weak_cos_min)
                bucket = _loc_bucket(
                    norm_mean=norm_mean,
                    axis_bucket=axis_bucket,
                    aligned_norm_max=loc_aligned_norm_max,
                    weak_norm_max=loc_weak_norm_max,
                )
                reason = "predicted_vs_observed_comparison"

        out_rows.append(
            {
                "schema_id": "p23_daughter_localization_row_v1",
                "row_id": row_id,
                "cell": str(p2.get("cell") or ""),
                "mode": str(p2.get("mode") or ""),
                "step": step,
                "authoritative_case": bool(p2.get("authoritative_case")),
                "non_authoritative_probe_case": bool(p2.get("non_authoritative_probe_case")),
                "observation_envelope_class": str(p2.get("observation_envelope_class") or ""),
                "domain_adapt_interval": p2.get("domain_adapt_interval"),
                "analysis_surface_policy_id": str(
                    p2.get("analysis_surface_policy_id")
                    or pids.get("p23_analysis_surface_policy_id")
                    or ""
                ),
                "hessian_surface_id": str(
                    p2.get("hessian_surface_id") or pids.get("p23_hessian_surface_id") or ""
                ),
                "x_s_selector_policy_id": str(p2.get("x_s_selector_policy_id") or ""),
                "soft_direction_estimator_policy_id": str(
                    p2.get("soft_direction_estimator_policy_id") or ""
                ),
                "normal_form_fit_policy_id": str(p2.get("normal_form_fit_policy_id") or ""),
                "daughter_prediction_policy_id": str(pids.get("p23_daughter_prediction_policy_id") or ""),
                "observed_daughter_representative_policy_id": str(
                    pids.get("p23_observed_daughter_representative_policy_id") or ""
                ),
                "localization_error_policy_id": str(pids.get("p23_localization_error_policy_id") or ""),
                "basin_birth_candidate": bool(candidate),
                "degeneracy_status": str(p2.get("degeneracy_status") or "none"),
                "x_s": x_s,
                "e1_soft_axis_unit": [float(e1[0]), float(e1[1])],
                "mu_estimate_proxy": float(mu),
                "sigma_estimate_proxy": float(sigma),
                "predicted_daughter_loci": predicted,
                "observed_daughter_loci": observed,
                "localization_applicable": bool(loc_applicable),
                "localization_error_abs_mean": float(abs_mean),
                "localization_error_abs_max": float(abs_max),
                "localization_local_scale": float(local_scale),
                "localization_error_normalized_mean": float(norm_mean),
                "soft_axis_alignment_cosine_abs": float(axis_cos),
                "soft_axis_alignment_bucket": axis_bucket,
                "localization_bucket": bucket,
                "localization_reason": reason,
                "bridge_diagnostic_only": True,
                "level_c_auto_certification_forbidden": True,
            }
        )

    out_rows.sort(key=lambda r: (str(r["row_id"]), int(r["step"])))
    case_summaries: list[dict[str, Any]] = []
    for row_id in sorted(grouped.keys()):
        rows = [r for r in out_rows if str(r.get("row_id") or "") == row_id]
        bucket_counts = {"none": 0, "aligned": 0, "weakly_aligned": 0, "mismatch": 0}
        axis_counts = {"none": 0, "aligned": 0, "weakly_aligned": 0, "mismatch": 0}
        first_aligned_step: int | None = None
        first_weak_step: int | None = None
        for r in rows:
            b = str(r.get("localization_bucket") or "none")
            a = str(r.get("soft_axis_alignment_bucket") or "none")
            if b in bucket_counts:
                bucket_counts[b] += 1
            if a in axis_counts:
                axis_counts[a] += 1
            if b == "aligned" and first_aligned_step is None:
                first_aligned_step = int(r.get("step") or 0)
            if b == "weakly_aligned" and first_weak_step is None:
                first_weak_step = int(r.get("step") or 0)
        applicable = [r for r in rows if bool(r.get("localization_applicable"))]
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
                "candidate_rows": sum(1 for r in rows if bool(r.get("basin_birth_candidate"))),
                "localization_applicable_rows": len(applicable),
                "localization_bucket_counts": bucket_counts,
                "soft_axis_alignment_bucket_counts": axis_counts,
                "localization_error_abs_mean_mean": float(
                    sum(float(r.get("localization_error_abs_mean") or 0.0) for r in applicable)
                    / max(1, len(applicable))
                ),
                "localization_error_norm_mean_mean": float(
                    sum(float(r.get("localization_error_normalized_mean") or 0.0) for r in applicable)
                    / max(1, len(applicable))
                ),
                "soft_axis_alignment_cosine_abs_mean": float(
                    sum(float(r.get("soft_axis_alignment_cosine_abs") or 0.0) for r in applicable)
                    / max(1, len(applicable))
                ),
                "first_aligned_step": first_aligned_step,
                "first_weakly_aligned_step": first_weak_step,
            }
        )

    case_summaries.sort(key=lambda c: str(c["row_id"]))
    return out_rows, case_summaries, join_missing_count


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
            "localization_applicable_rows": 0,
            "aligned_rows": 0,
            "weakly_aligned_rows": 0,
            "mismatch_rows": 0,
            "none_rows": 0,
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
                "localization_applicable_rows": 0,
                "aligned_rows": 0,
                "weakly_aligned_rows": 0,
                "mismatch_rows": 0,
                "none_rows": 0,
            },
        )
        b = out[env]
        b["case_count"] += 1
        b["candidate_rows"] += int(c.get("candidate_rows") or 0)
        b["localization_applicable_rows"] += int(c.get("localization_applicable_rows") or 0)
        bc = c.get("localization_bucket_counts") or {}
        b["none_rows"] += int(bc.get("none") or 0)
        b["aligned_rows"] += int(bc.get("aligned") or 0)
        b["weakly_aligned_rows"] += int(bc.get("weakly_aligned") or 0)
        b["mismatch_rows"] += int(bc.get("mismatch") or 0)
        if bool(c.get("authoritative_case")):
            b["authoritative_case_count"] += 1
        if bool(c.get("non_authoritative_probe_case")):
            b["probe_case_count"] += 1
    return out


def _per_cell_summary(rows: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for r in rows:
        cell = str(r.get("cell") or "cell_unknown")
        b = out.setdefault(
            cell,
            {
                "rows": 0,
                "candidate_rows": 0,
                "localization_applicable_rows": 0,
                "aligned_rows": 0,
                "weakly_aligned_rows": 0,
                "mismatch_rows": 0,
                "none_rows": 0,
            },
        )
        b["rows"] += 1
        if bool(r.get("basin_birth_candidate")):
            b["candidate_rows"] += 1
        if bool(r.get("localization_applicable")):
            b["localization_applicable_rows"] += 1
        lb = str(r.get("localization_bucket") or "none")
        if lb == "aligned":
            b["aligned_rows"] += 1
        elif lb == "weakly_aligned":
            b["weakly_aligned_rows"] += 1
        elif lb == "mismatch":
            b["mismatch_rows"] += 1
        else:
            b["none_rows"] += 1
    return out


def main() -> None:
    args = parse_args()
    if args.claim_lane:
        raise ValueError("Claim-lane execution is forbidden in P23/P3")

    out_root = resolve_from_root(args.out_root)
    ensure_output_root(out_root, allow_overwrite=bool(args.allow_overwrite))
    reports = out_root / "reports"

    p1_root = resolve_from_root(args.p1_root)
    p2_root = resolve_from_root(args.p2_root)
    p1_summary_path = p1_root / "reports" / "p23_basin_observer_summary_v1.json"
    p1_rows_path = p1_root / "reports" / "p23_basin_observer_rows_v1.json"
    p2_summary_path = p2_root / "reports" / "p23_degeneracy_witness_summary_v1.json"
    p2_rows_path = p2_root / "reports" / "p23_degeneracy_witness_rows_v1.json"
    for path in (p1_summary_path, p1_rows_path, p2_summary_path, p2_rows_path):
        if not path.exists():
            raise FileNotFoundError(f"Missing input artifact: {path}")

    policy_ids_path = resolve_from_root(args.policy_ids_path)
    policy_bundle_path = resolve_from_root(args.policy_bundle_path)
    policy_ids = read_json(policy_ids_path)
    policy_bundle = read_json(policy_bundle_path)
    pids = policy_ids.get("p23_policy_ids") or {}

    p1_summary = read_json(p1_summary_path)
    p2_summary = read_json(p2_summary_path)
    if bool((p1_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P1 summary not green; P3 cannot run")
    if bool((p2_summary.get("checks") or {}).get("all_pass")) is not True:
        raise ValueError("P2 summary not green; P3 cannot run")

    p1_rows = (read_json(p1_rows_path).get("rows") or [])
    p2_rows = (read_json(p2_rows_path).get("rows") or [])
    if not isinstance(p1_rows, list) or not isinstance(p2_rows, list):
        raise ValueError("P1/P2 rows payloads must be arrays")

    expected_envelopes = [
        str(p.get("id") or "")
        for p in (policy_bundle.get("observation_envelope_contract") or {}).get("profiles", [])
        if str(p.get("id") or "")
    ]

    rows, case_summaries, join_missing_count = _build_rows(
        p1_rows=p1_rows,
        p2_rows=p2_rows,
        pids=pids,
        axis_aligned_cos_min=float(args.axis_aligned_cos_min),
        axis_weak_cos_min=float(args.axis_weak_cos_min),
        loc_aligned_norm_max=float(args.localization_aligned_norm_max),
        loc_weak_norm_max=float(args.localization_weak_norm_max),
    )

    rows_digest = canonical_hash(
        [
            {
                "row_id": r["row_id"],
                "step": r["step"],
                "basin_birth_candidate": r["basin_birth_candidate"],
                "predicted_daughter_loci": r["predicted_daughter_loci"],
                "observed_daughter_loci": r["observed_daughter_loci"],
                "localization_error_abs_mean": r["localization_error_abs_mean"],
                "localization_error_normalized_mean": r["localization_error_normalized_mean"],
                "soft_axis_alignment_cosine_abs": r["soft_axis_alignment_cosine_abs"],
                "localization_bucket": r["localization_bucket"],
            }
            for r in rows
        ]
    )
    case_digest = canonical_hash(case_summaries)
    per_envelope = _per_envelope_summary(case_summaries, expected_envelopes)
    per_cell = _per_cell_summary(rows)

    compare_determinism_pass = None
    if args.compare_summary_path:
        compare_summary = read_json(resolve_from_root(args.compare_summary_path))
        compare_determinism_pass = (
            str(compare_summary.get("rows_digest") or "") == rows_digest
            and str(compare_summary.get("case_summaries_digest") or "") == case_digest
        )

    candidate_rows = [r for r in rows if bool(r.get("basin_birth_candidate"))]
    applicable_rows = [r for r in rows if bool(r.get("localization_applicable"))]
    checks: dict[str, Any] = {
        "p1_all_pass": bool((p1_summary.get("checks") or {}).get("all_pass")),
        "p2_all_pass": bool((p2_summary.get("checks") or {}).get("all_pass")),
        "rows_emitted": len(rows) > 0,
        "candidate_rows_present": len(candidate_rows) > 0,
        "predicted_loci_emitted_on_applicable_rows": all(
            isinstance(r.get("predicted_daughter_loci"), list)
            and len(r.get("predicted_daughter_loci")) == 2
            for r in applicable_rows
        ),
        "observed_loci_emitted_on_applicable_rows": all(
            isinstance(r.get("observed_daughter_loci"), list)
            and len(r.get("observed_daughter_loci")) == 2
            for r in applicable_rows
        ),
        "localization_error_fields_emitted_on_applicable_rows": all(
            "localization_error_abs_mean" in r
            and "localization_error_normalized_mean" in r
            and "localization_local_scale" in r
            for r in applicable_rows
        ),
        "localization_bucket_enum_valid": all(
            str(r.get("localization_bucket") or "") in VALID_BUCKETS for r in rows
        ),
        "soft_axis_alignment_bucket_enum_valid": all(
            str(r.get("soft_axis_alignment_bucket") or "") in VALID_AXIS_BUCKETS for r in rows
        ),
        "diagnostic_only_non_certifying_enforced": all(
            bool(r.get("bridge_diagnostic_only"))
            and bool(r.get("level_c_auto_certification_forbidden"))
            for r in rows
        ),
        "per_cell_summary_present": len(per_cell) > 0,
        "per_envelope_summary_present": all(env in per_envelope for env in expected_envelopes),
        "join_fail_closed_pass": int(join_missing_count) == 0,
        "deterministic_row_order_stable": rows
        == sorted(rows, key=lambda r: (str(r["row_id"]), int(r["step"]))),
    }
    if compare_determinism_pass is not None:
        checks["localization_bucket_determinism_pass"] = bool(compare_determinism_pass)
    checks["all_pass"] = all(bool(v) for v in checks.values())

    summary_payload = {
        "schema_id": SUMMARY_SCHEMA_ID,
        "policy_id": RUNNER_POLICY_ID,
        "generated_at_utc": now_utc_iso(),
        "scope": {
            "lane": "explore_only",
            "non_promotion": True,
            "phase": "p23_p3_daughter_localization",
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
            "policy_ids_path": rel(policy_ids_path),
            "policy_ids_sha256": sha256_path(policy_ids_path),
            "policy_bundle_path": rel(policy_bundle_path),
            "policy_bundle_sha256": sha256_path(policy_bundle_path),
        },
        "threshold_contract": {
            "axis_aligned_cos_min": float(args.axis_aligned_cos_min),
            "axis_weak_cos_min": float(args.axis_weak_cos_min),
            "localization_aligned_norm_max": float(args.localization_aligned_norm_max),
            "localization_weak_norm_max": float(args.localization_weak_norm_max),
        },
        "counts": {
            "rows_count": len(rows),
            "case_count": len(case_summaries),
            "candidate_rows_count": len(candidate_rows),
            "localization_applicable_rows_count": len(applicable_rows),
            "join_missing_count": int(join_missing_count),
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

    summary_json_path = reports / "p23_daughter_localization_summary_v1.json"
    summary_md_path = reports / "p23_daughter_localization_summary_v1.md"
    rows_json_path = reports / "p23_daughter_localization_rows_v1.json"
    rows_jsonl_path = reports / "p23_daughter_localization_rows_v1.jsonl"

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
            "phase": "p23_p3_daughter_localization",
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
