#!/usr/bin/env python3
"""Paper-20 dt-collapse coupling derived report (explore-only)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

COUPLING_REPORT_SCHEMA_ID = "anchor_sensitivity_dt_coupling_report_v1"
INPUT_SCHEMA_ID = "v20_anchor_sensitivity_dt_context_comparison_v1"

DT_COLLAPSE_POLICY_ID = "v20_dt_collapse_candidate_lens_v1"
DT_SOURCE_POLICY_ID = "v20_dt_source_post_core_pre_closure_hook_stream_authoritative_v1"
COUPLING_POLICY_ID = "v20_dt_coupling_spearman_over_eps_v1"
QUALIFIER_POLICY_ID = "v20_dt_collapse_rc_qualifier_states_v1"
ANCHOR_LOCALITY_POLICY_ID = "v20_anchor_locality_window_overlap_v1"
SPARK_TERMINOLOGY_POLICY_ID = "v20_spark_semantics_three_level_lock_v1"
BOUNDARY_MAGNITUDE_POLICY_ID = "v20_boundary_sensitivity_magnitude_sidecar_v1"

EPS_ORDER = {"eps_small": 1, "eps_mid": 2, "eps_large": 3}


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _to_float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        return f if math.isfinite(f) else None
    return None


def _safe_bool_text(value: Any) -> str | None:
    if isinstance(value, bool):
        return "true" if value else "false"
    text = str(value or "").strip().lower()
    if text in {"true", "false"}:
        return text
    return None


def _is_authoritative_dt_source_kind(kind: str | None) -> bool:
    text = str(kind or "").strip().lower()
    return text in {
        "hook_stream",
        "hook_stream_from_run_log",
        "hook_stream_direct",
    }


def _packet_source_authority(packet: Mapping[str, Any]) -> tuple[str, bool, str]:
    counts = packet.get("dt_source_kind_counts")
    if not isinstance(counts, Mapping) or not counts:
        return ("unknown", False, "missing_dt_source_kind_counts")
    kinds = sorted(str(k) for k in counts.keys())
    total = 0
    authoritative = 0
    for k in kinds:
        c = counts.get(k)
        n = int(c) if isinstance(c, int) else int(_to_float(c) or 0.0)
        total += n
        if _is_authoritative_dt_source_kind(k):
            authoritative += n
    selected_kind = kinds[0] if len(kinds) == 1 else "mixed"
    if total <= 0:
        return (selected_kind, False, "empty_dt_source_kind_counts")
    if authoritative == total:
        return (selected_kind, True, "authoritative_hook_stream_source")
    return (selected_kind, False, "degraded_non_authoritative_dt_source")


def _rank_average(values: list[float]) -> list[float]:
    order = sorted(range(len(values)), key=lambda i: values[i])
    ranks = [0.0 for _ in values]
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        avg_rank = (float(i + 1) + float(j + 1)) / 2.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    return ranks


def _pearson(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    dx = [v - mx for v in x]
    dy = [v - my for v in y]
    num = sum(a * b for a, b in zip(dx, dy))
    denx = math.sqrt(sum(a * a for a in dx))
    deny = math.sqrt(sum(b * b for b in dy))
    if denx <= 0.0 or deny <= 0.0:
        return None
    return float(num / (denx * deny))


def _spearman_rho(x: list[float], y: list[float]) -> float | None:
    if len(x) != len(y) or len(x) < 2:
        return None
    return _pearson(_rank_average(x), _rank_average(y))


def _iter_eps_sorted(keys: Iterable[str]) -> list[str]:
    return sorted((str(k) for k in keys), key=lambda k: (EPS_ORDER.get(k, 999), k))


def _summarize(values: list[float]) -> dict[str, float | None]:
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    vals = sorted(values)
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[(n // 2) - 1] + vals[n // 2]) / 2.0
    return {
        "count": int(n),
        "min": float(vals[0]),
        "median": float(med),
        "mean": float(sum(vals) / n),
        "max": float(vals[-1]),
    }


def _boundary_state(
    *,
    boundary_by_delta: Mapping[str, Any],
    boundary_magnitude: float | None = None,
) -> tuple[str, bool, str]:
    values = []
    for delta in ("delta_random", "delta_proxy_aligned"):
        row = boundary_by_delta.get(delta) if isinstance(boundary_by_delta, Mapping) else None
        text = _safe_bool_text((row or {}).get("boundary_sensitive") if isinstance(row, Mapping) else None)
        if text is not None:
            values.append(text)
    if not values:
        return ("unknown", True, "missing_boundary_sensitive_labels")
    if boundary_magnitude is not None:
        return ("present_resolved", False, "boundary_sensitive_labels_plus_numeric_magnitude")
    if all(v == "false" for v in values):
        return ("absent", True, "boundary_sensitive_false_without_numeric_magnitude")
    return ("present_saturated", True, "boundary_sensitive_boolean_present_without_numeric_magnitude")


def _curvature_state(*, packet: Mapping[str, Any], epsilon_label: str) -> tuple[str, str]:
    dt_cells = packet.get("dt_by_delta_epsilon_lane")
    if not isinstance(dt_cells, Mapping):
        return ("missing", "missing_dt_by_delta_epsilon_lane")
    matched = []
    for key, row in dt_cells.items():
        parts = str(key).split("|")
        if len(parts) != 3:
            continue
        if parts[1] != epsilon_label:
            continue
        if not isinstance(row, Mapping):
            continue
        spark_adj = _to_float(row.get("spark_adjacent_run_fraction"))
        strong = _to_float(row.get("strong_run_fraction"))
        matched.append((spark_adj if spark_adj is not None else 0.0, strong if strong is not None else 0.0))
    if not matched:
        return ("missing", "no_dt_cells_for_epsilon")
    max_spark_adj = max(item[0] for item in matched)
    max_strong = max(item[1] for item in matched)
    if (max_spark_adj > 0.0) or (max_strong > 0.0):
        return (
            "available_and_aligned",
            f"max_spark_adjacent_run_fraction={max_spark_adj:.6f};max_strong_run_fraction={max_strong:.6f}",
        )
    return (
        "available_not_aligned",
        f"max_spark_adjacent_run_fraction={max_spark_adj:.6f};max_strong_run_fraction={max_strong:.6f}",
    )


def _anchor_quality_state(packet: Mapping[str, Any], epsilon_row: Mapping[str, Any]) -> tuple[str, str]:
    _ = packet
    _ = epsilon_row
    return ("unknown", "missing_anchor_basin_quality_surface")


def _extract_boundary_magnitude(epsilon_row: Mapping[str, Any]) -> tuple[float | None, str | None, str, bool]:
    explicit = epsilon_row.get("boundary_magnitude")
    if isinstance(explicit, Mapping):
        status = str(explicit.get("status") or "")
        primary = _to_float(explicit.get("primary_magnitude"))
        metric_id = str(explicit.get("primary_metric_id") or "")
        basis = str(explicit.get("basis") or "")
        if status == "computed" and primary is not None:
            return (primary, metric_id or "boundary_magnitude.primary_magnitude", basis or "explicit_boundary_magnitude", False)
    boundary_by_delta = epsilon_row.get("boundary_sensitive_by_delta")
    if not isinstance(boundary_by_delta, Mapping):
        return (None, None, "missing_boundary_sensitive_by_delta_for_magnitude", True)
    contrast_values: list[float] = []
    for delta in ("delta_random", "delta_proxy_aligned"):
        row = boundary_by_delta.get(delta)
        if not isinstance(row, Mapping):
            continue
        val = _to_float(row.get("rb_contrast_abs"))
        if val is not None:
            contrast_values.append(abs(float(val)))
    if contrast_values:
        return (
            float(max(contrast_values)),
            "rb_contrast_abs_max_across_delta_types",
            "derived_from_boundary_sensitive_by_delta.rb_contrast_abs",
            False,
        )
    return (None, None, "missing_rb_contrast_abs_for_boundary_magnitude", True)


def _extract_anchor_locality(epsilon_row: Mapping[str, Any]) -> tuple[float | None, float | None, str, str, bool]:
    locality = epsilon_row.get("anchor_locality")
    if not isinstance(locality, Mapping):
        return (None, None, "missing", "missing_anchor_locality_block", True)
    status = str(locality.get("status") or "missing")
    overlap = locality.get("overlap_fraction_summary")
    center = locality.get("band_center_distance_steps_summary")
    overlap_median = _to_float((overlap or {}).get("median")) if isinstance(overlap, Mapping) else None
    center_median = _to_float((center or {}).get("median")) if isinstance(center, Mapping) else None
    if status != "computed":
        return (overlap_median, center_median, status, f"anchor_locality_status_{status}", True)
    # Computed locality is considered explicit even when there are no dip intervals (center median can remain null).
    return (overlap_median, center_median, status, "anchor_locality_computed", False)


def build_coupling_report(
    *,
    comparison_payload: Mapping[str, Any],
    comparison_path: Path,
    anchor_window_half_width_steps: int,
) -> dict[str, Any]:
    if str(comparison_payload.get("schema_id") or "") != INPUT_SCHEMA_ID:
        raise ValueError(
            f"Unexpected comparison schema: {comparison_payload.get('schema_id')!r}; expected {INPUT_SCHEMA_ID!r}"
        )

    packet_rows: list[dict[str, Any]] = []
    packet_summaries: list[dict[str, Any]] = []

    packet_map = comparison_payload.get("packet_comparisons")
    if not isinstance(packet_map, Mapping):
        raise ValueError("comparison payload missing packet_comparisons mapping")

    for packet_id in sorted(packet_map.keys()):
        packet = packet_map[packet_id]
        if not isinstance(packet, Mapping):
            continue
        packet_dt_source_kind, packet_dt_source_authoritative, packet_dt_source_basis = _packet_source_authority(packet)
        dt_by_eps = packet.get("dt_by_epsilon")
        if not isinstance(dt_by_eps, Mapping):
            continue
        rows_for_packet: list[dict[str, Any]] = []
        eps_ordered = _iter_eps_sorted(dt_by_eps.keys())
        for eps in eps_ordered:
            eps_row = dt_by_eps.get(eps)
            if not isinstance(eps_row, Mapping):
                continue
            directionality = eps_row.get("directionality")
            directionality_delta = (
                _to_float(directionality.get("delta_delta_on_minus_off")) if isinstance(directionality, Mapping) else None
            )
            dt_ratio = _to_float((eps_row.get("dt_collapse_ratio") or {}).get("median"))

            boundary_by_delta = eps_row.get("boundary_sensitive_by_delta")
            boundary_magnitude, boundary_magnitude_metric, boundary_magnitude_basis, boundary_magnitude_missing = (
                _extract_boundary_magnitude(eps_row)
            )
            boundary_state, boundary_magnitude_missing, boundary_basis = _boundary_state(
                boundary_by_delta=boundary_by_delta if isinstance(boundary_by_delta, Mapping) else {},
                boundary_magnitude=boundary_magnitude,
            )
            curvature_state, curvature_basis = _curvature_state(packet=packet, epsilon_label=eps)
            anchor_state, anchor_basis = _anchor_quality_state(packet, eps_row)
            locality_overlap, locality_center, locality_status, locality_basis, locality_missing = _extract_anchor_locality(
                eps_row
            )

            missing_fields: list[str] = []
            if directionality_delta is None:
                missing_fields.append("missing_directionality_delta_delta")
            if dt_ratio is None:
                missing_fields.append("missing_dt_collapse_ratio_median")
            if boundary_magnitude_missing:
                missing_fields.append("missing_boundary_magnitude")
            if locality_missing:
                missing_fields.append("missing_anchor_locality_band_intervals")
            if not packet_dt_source_authoritative:
                missing_fields.append("degraded_dt_source_fallback")

            row = {
                "packet_id": str(packet_id),
                "packet_root": str(packet.get("packet_root") or ""),
                "threshold_policy_id": str(packet.get("threshold_policy_id") or ""),
                "t_star_policy_id": str(packet.get("t_star_policy_id") or ""),
                "epsilon_label": str(eps),
                "dt_source_kind": packet_dt_source_kind,
                "dt_source_authoritative": bool(packet_dt_source_authoritative),
                "dt_source_basis": packet_dt_source_basis,
                "dt_collapse_ratio_median": dt_ratio,
                "directionality_delta_delta": directionality_delta,
                "boundary_sensitive_random": _safe_bool_text(
                    (((boundary_by_delta or {}).get("delta_random") or {}).get("boundary_sensitive"))
                    if isinstance(boundary_by_delta, Mapping)
                    else None
                ),
                "boundary_sensitive_proxy": _safe_bool_text(
                    (((boundary_by_delta or {}).get("delta_proxy_aligned") or {}).get("boundary_sensitive"))
                    if isinstance(boundary_by_delta, Mapping)
                    else None
                ),
                "boundary_magnitude": boundary_magnitude,
                "boundary_magnitude_metric": boundary_magnitude_metric,
                "boundary_magnitude_basis": boundary_magnitude_basis,
                "boundary_state": boundary_state,
                "boundary_magnitude_missing": bool(boundary_magnitude_missing),
                "boundary_basis": boundary_basis,
                "curvature_support_state": curvature_state,
                "curvature_support_basis": curvature_basis,
                "anchor_basin_quality_state": anchor_state,
                "anchor_basin_quality_basis": anchor_basis,
                "anchor_locality_status": locality_status,
                "anchor_locality_basis": locality_basis,
                "anchor_locality_overlap_fraction": locality_overlap,
                "anchor_locality_band_center_distance_median": locality_center,
                "missing_fields": sorted(set(missing_fields)),
                "degraded_fallback_semantics_active": bool(not packet_dt_source_authoritative),
                "row_status": "computed" if (directionality_delta is not None and dt_ratio is not None) else "insufficient",
            }
            packet_rows.append(row)
            rows_for_packet.append(row)

        valid = [r for r in rows_for_packet if r["row_status"] == "computed"]
        x = [float(r["dt_collapse_ratio_median"]) for r in valid]
        y = [float(r["directionality_delta_delta"]) for r in valid]
        rho = _spearman_rho(x, y)
        diffs = []
        for i in range(1, len(valid)):
            ddt = float(valid[i]["dt_collapse_ratio_median"]) - float(valid[i - 1]["dt_collapse_ratio_median"])
            ddd = float(valid[i]["directionality_delta_delta"]) - float(valid[i - 1]["directionality_delta_delta"])
            if abs(ddt) < 1e-18 or abs(ddd) < 1e-18:
                continue
            diffs.append((math.copysign(1.0, ddt), math.copysign(1.0, ddd)))
        sign_consistency = (
            float(sum(1 for a, b in diffs if a == b) / len(diffs)) if diffs else None
        )
        packet_summary = {
            "packet_id": str(packet_id),
            "t_star_policy_id": str(packet.get("t_star_policy_id") or ""),
            "dt_source_kind": packet_dt_source_kind,
            "dt_source_authoritative": bool(packet_dt_source_authoritative),
            "dt_source_basis": packet_dt_source_basis,
            "run_count": int(packet.get("run_count") or 0),
            "switch_events_total": int(packet.get("switch_events_total") or 0),
            "rows_total": len(rows_for_packet),
            "rows_computed": len(valid),
            "dt_collapse_ratio_summary": _summarize(x),
            "directionality_delta_delta_summary": _summarize(y),
            "coupling_spearman_over_eps": rho,
            "slope_sign_consistency_over_eps": sign_consistency,
            "coupling_hypothesis_tag": (
                "coupled_candidate"
                if (rho is not None and abs(rho) >= 0.8 and (sign_consistency is None or sign_consistency >= 0.5))
                else ("weak_or_mixed" if rho is not None else "insufficient")
            ),
            "boundary_state_counts": dict(
                sorted(Counter(str(r["boundary_state"]) for r in rows_for_packet).items())
            ),
            "curvature_support_state_counts": dict(
                sorted(Counter(str(r["curvature_support_state"]) for r in rows_for_packet).items())
            ),
            "anchor_basin_quality_state_counts": dict(
                sorted(Counter(str(r["anchor_basin_quality_state"]) for r in rows_for_packet).items())
            ),
        }
        packet_summaries.append(packet_summary)

    pair_rows: list[dict[str, Any]] = []
    pair_list = comparison_payload.get("anchor_policy_sensitivity_pairs")
    if isinstance(pair_list, list):
        for pair in pair_list:
            if not isinstance(pair, Mapping):
                continue
            per_eps = pair.get("per_epsilon")
            if not isinstance(per_eps, Mapping):
                continue
            eps_keys = _iter_eps_sorted(per_eps.keys())
            x: list[float] = []
            y: list[float] = []
            for eps in eps_keys:
                row = per_eps.get(eps)
                if not isinstance(row, Mapping):
                    continue
                ddd = _to_float(row.get("directionality_delta_delta_diff_b_minus_a"))
                dtr = _to_float(row.get("dt_collapse_ratio_median_diff_b_minus_a"))
                if ddd is None or dtr is None:
                    continue
                x.append(dtr)
                y.append(ddd)
            pair_rows.append(
                {
                    "label": str(pair.get("label") or ""),
                    "packet_a": str(pair.get("packet_a") or ""),
                    "packet_b": str(pair.get("packet_b") or ""),
                    "epsilon_count": len(eps_keys),
                    "computed_epsilon_count": len(x),
                    "coupling_spearman_over_eps_diffs": _spearman_rho(x, y),
                    "dt_ratio_diff_summary": _summarize(x),
                    "directionality_delta_diff_summary": _summarize(y),
                    "missing_fields": ([] if len(x) == len(eps_keys) else ["missing_pairwise_eps_values"]),
                }
            )

    payload: dict[str, Any] = {
        "schema_id": COUPLING_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 adaptive dt-collapse coupling report (explore-only)"
        ),
        "input_comparison": {
            "schema_id_expected": INPUT_SCHEMA_ID,
            "path": str(comparison_path),
            "path_hash_sha256": f"sha256:{_sha256_path(comparison_path)}",
        },
        "policy_ids": {
            "dt_collapse_policy_id": DT_COLLAPSE_POLICY_ID,
            "dt_source_policy_id": DT_SOURCE_POLICY_ID,
            "coupling_policy_id": COUPLING_POLICY_ID,
            "qualifier_policy_id": QUALIFIER_POLICY_ID,
            "anchor_locality_policy_id": ANCHOR_LOCALITY_POLICY_ID,
            "spark_terminology_policy_id": SPARK_TERMINOLOGY_POLICY_ID,
            "boundary_magnitude_policy_id": BOUNDARY_MAGNITUDE_POLICY_ID,
        },
        "parameters": {
            "anchor_window_half_width_steps": int(anchor_window_half_width_steps),
            "correlation_method": "spearman",
            "epsilon_order_policy": dict(EPS_ORDER),
        },
        "non_promotion_contract": {
            "spark_or_tension_claim_requires_switch_edge_evidence": True,
            "dt_collapse_is_sidecar_only": True,
            "branch_scope": "explore_only",
        },
        "spark_semantics_lock": {
            "formal_paper_spark": "theorem-level bifurcation/attractor-structure event",
            "simulator_spark_proxy": "runtime instability proxy channel",
            "p20_phenomenology_spark_tension_language": "explore-only phenomenology labels gated by switch-edge evidence",
        },
        "packet_rows": packet_rows,
        "packet_summaries": packet_summaries,
        "anchor_pair_summaries": pair_rows,
    }
    source_kind_counts = Counter(str(row.get("dt_source_kind") or "unknown") for row in packet_rows)
    payload["dt_source_authority_summary"] = {
        "row_count": len(packet_rows),
        "authoritative_row_count": sum(1 for row in packet_rows if bool(row.get("dt_source_authoritative"))),
        "source_kind_counts": dict(sorted(source_kind_counts.items())),
    }
    payload["section11_checks"] = {
        "input_schema_match_hard_check_pass": True,
        "packet_rows_present_hard_check_pass": bool(len(packet_rows) > 0),
        "fail_closed_missing_fields_hard_check_pass": bool(
            all(isinstance(row.get("missing_fields"), list) for row in packet_rows)
        ),
        "dt_source_authority_fields_present_hard_check_pass": bool(
            all(("dt_source_kind" in row and "dt_source_authoritative" in row) for row in packet_rows)
        ),
        "three_level_spark_semantics_lock_present_hard_check_pass": bool(
            isinstance(payload.get("spark_semantics_lock"), Mapping)
            and all(
                key in payload["spark_semantics_lock"]
                for key in ("formal_paper_spark", "simulator_spark_proxy", "p20_phenomenology_spark_tension_language")
            )
        ),
        "non_promotion_contract_hard_check_pass": True,
    }
    payload["section12_watchlist"] = {
        "boundary_magnitude_saturated": (
            "warn"
            if any(bool(row.get("boundary_magnitude_missing")) for row in packet_rows)
            else "ok"
        ),
        "dt_source_fallback_used": (
            "warn" if any(not bool(row.get("dt_source_authoritative")) for row in packet_rows) else "ok"
        ),
        "anchor_locality_inputs_missing": (
            "warn"
            if any("missing_anchor_locality_band_intervals" in (row.get("missing_fields") or []) for row in packet_rows)
            else "ok"
        ),
        "no_switch_events_regime": (
            "warn"
            if all(int(summary.get("switch_events_total") or 0) == 0 for summary in packet_summaries)
            else "ok"
        ),
    }
    deterministic_core = dict(payload)
    deterministic_core.pop("generated_at_utc", None)
    deterministic_core.pop("report_hash_sha256", None)
    payload["deterministic_payload_hash_sha256"] = f"sha256:{_canonical_hash(deterministic_core)}"
    payload["report_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    return payload


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-report", help="Build dt-collapse coupling report from anchor-sensitivity comparison.")
    p.add_argument("--comparison-report", type=Path, required=True)
    p.add_argument("--anchor-window-half-width-steps", type=int, default=100)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-report":
        raise ValueError(f"Unsupported command: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    comparison_path = _resolve(args.comparison_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    comparison_payload = json.loads(comparison_path.read_text(encoding="utf-8"))
    report = build_coupling_report(
        comparison_payload=comparison_payload,
        comparison_path=comparison_path,
        anchor_window_half_width_steps=int(args.anchor_window_half_width_steps),
    )
    out_path = out_dir / "reports" / "anchor_sensitivity_dt_coupling_report_v1.json"
    _write_json(out_path, report)
    print(
        json.dumps(
            {"status": "ok", "artifact": "anchor_sensitivity_dt_coupling_report_v1", "out": str(out_path)},
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
