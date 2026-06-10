#!/usr/bin/env python3
"""Paper-20 Section-7B: populated directionality/spark/tension/history artifacts from perturb assets."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v3"

DIRECTIONALITY_TABLES_SCHEMA_ID = "directionality_tables_v1"
SPARK_FLOW_SCHEMA_ID = "spark_flow_v1"
PRE_SWITCH_TENSION_SCHEMA_ID = "pre_switch_tension_v1"
HISTORY_STRAT_REPORT_SCHEMA_ID = "gic_history_stratification_report_v1"
SECTION7B_SUMMARY_SCHEMA_ID = "section7b_populated_summary_v1"

DIRECTIONALITY_FAMILY_KEY = "directionality_materiality"
TENSION_FAMILY_CANDIDATES: tuple[str, ...] = (
    "tension_buildup_detection",
    "tension_build_up_detection",
)
TENSION_FAMILY_CANONICAL_KEY = TENSION_FAMILY_CANDIDATES[0]
HISTORY_FAMILY_KEY = "history_stratification_validity"
ACTIVITY_FAMILY_KEY = "activity_bucket_policy"

DEFAULT_REQUIRED_DELTA_TYPES: tuple[str, ...] = ("delta_random", "delta_proxy_aligned")
DEFAULT_MIN_SUPPORT = 10
DEFAULT_MIN_PER_BIN = 2


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _merge_payload_records(
    *,
    payloads: Sequence[Mapping[str, Any]],
    schema_id: str,
    records_key: str,
    count_key: str,
    label: str,
) -> dict[str, Any]:
    if not payloads:
        raise ValueError(f"{label}: at least one payload is required")
    merged = dict(payloads[0])
    all_records: list[dict[str, Any]] = []
    run_ids: set[str] = set()
    delta_types: set[str] = set()
    threshold_policy_ids: set[str] = set()
    threshold_hashes: set[str] = set()

    for idx, payload_any in enumerate(payloads):
        payload = dict(payload_any)
        observed_schema = str(payload.get("schema_id") or "")
        if observed_schema != schema_id:
            raise ValueError(f"{label}[{idx}] schema mismatch: expected={schema_id!r} observed={observed_schema!r}")
        threshold_policy_ids.add(str(payload.get("threshold_policy_id") or ""))
        threshold_hashes.add(str(payload.get("threshold_values_hash_sha256") or ""))
        records_any = payload.get(records_key)
        if not isinstance(records_any, list):
            raise ValueError(f"{label}[{idx}] missing list key {records_key!r}")
        for row_any in records_any:
            if not isinstance(row_any, Mapping):
                raise ValueError(f"{label}[{idx}] contains non-object row")
            row = dict(row_any)
            run_id = str(row.get("run_id") or "")
            if not run_id:
                raise ValueError(f"{label}[{idx}] row missing run_id")
            if run_id in run_ids:
                raise ValueError(f"{label} duplicate run_id across merged payloads: {run_id}")
            run_ids.add(run_id)
            all_records.append(row)
        for item in payload.get("delta_types_present") or []:
            text = str(item).strip()
            if text:
                delta_types.add(text)

    if len([item for item in threshold_policy_ids if item]) > 1:
        raise ValueError(f"{label}: threshold_policy_id mismatch across payloads: {sorted(threshold_policy_ids)}")
    if len([item for item in threshold_hashes if item]) > 1:
        raise ValueError(f"{label}: threshold_values_hash mismatch across payloads")

    all_records.sort(key=lambda row: str(row.get("run_id") or ""))
    merged[records_key] = all_records
    merged[count_key] = len(all_records)
    if "run_count" in merged:
        merged["run_count"] = len(all_records)
    if "delta_types_present" in merged:
        merged["delta_types_present"] = sorted(delta_types)
    return merged


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label}: bool is not numeric")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected numeric")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{label}: expected finite numeric")
    return out


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("nearest_rank_quantile requires non-empty values")
    if not (0.0 <= q <= 1.0):
        raise ValueError(f"q must be in [0, 1], got {q}")
    vals = sorted(float(v) for v in values)
    rank = int(math.ceil(max(1.0, q * len(vals))))
    idx = max(0, min(len(vals) - 1, rank - 1))
    return float(vals[idx])


def _gic_key(*, landscape_id: str, gic_id: str) -> tuple[str, str]:
    return (str(landscape_id), str(gic_id))


def _extract_gic_groups(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    groups: list[dict[str, Any]] = []
    for landscape in assignments_payload.get("landscapes") or []:
        landscape_id = str(landscape.get("landscape_id") or "")
        quantile_degenerate = bool((landscape.get("quantile_guardrail") or {}).get("quantile_degenerate"))
        by_gic: dict[tuple[str, str], dict[str, Any]] = {}
        for row in landscape.get("assignments") or []:
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
            cur = by_gic.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": int(row.get("cluster_index", 0)),
                    "row_ids": [],
                    "n_runs_in_gic": 0,
                    "quantile_degenerate": quantile_degenerate,
                },
            )
            row_id = str(row.get("row_id") or "")
            if row_id:
                cur["row_ids"].append(row_id)
            cur["n_runs_in_gic"] = int(cur["n_runs_in_gic"]) + 1
        for cur in by_gic.values():
            cur["row_ids"] = sorted(set(cur["row_ids"]))
            groups.append(cur)
    groups.sort(key=lambda item: (str(item["landscape_id"]), int(item["cluster_index"]), str(item["gic_id"])))
    return groups


def _feature_row_map(feature_manifest_payload: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    rows_any = feature_manifest_payload.get("feature_rows")
    if not isinstance(rows_any, list):
        raise ValueError("feature_manifest.feature_rows must be list")
    out: dict[str, dict[str, Any]] = {}
    for idx, row_any in enumerate(rows_any):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"feature_rows[{idx}] must be object")
        row = dict(row_any)
        row_id = str(row.get("row_id") or "")
        if not row_id:
            raise ValueError(f"feature_rows[{idx}] missing row_id")
        out[row_id] = row
    return out


def _history_metric_for_row(row: Mapping[str, Any], *, row_id: str) -> float:
    history = row.get("history_depth")
    if not isinstance(history, Mapping):
        raise ValueError(f"{row_id}: history_depth missing")
    if "basin_geom_accum_tail200_norm_rb_off" in history:
        return _as_finite_float(history.get("basin_geom_accum_tail200_norm_rb_off"), label=f"{row_id}.history_depth")
    if "basin_geom_accum_tail200_norm" in history:
        return _as_finite_float(history.get("basin_geom_accum_tail200_norm"), label=f"{row_id}.history_depth")
    raise ValueError(f"{row_id}: missing basin_geom_accum_tail200_norm_rb_off")


def _activity_metric_for_row(row: Mapping[str, Any], *, row_id: str) -> float:
    features = row.get("features")
    if not isinstance(features, Mapping):
        raise ValueError(f"{row_id}: features missing")
    return _as_finite_float(features.get("D_activity_proxy"), label=f"{row_id}.features.D_activity_proxy")


def _history_bucket_assignments(
    *,
    groups: Sequence[Mapping[str, Any]],
    feature_rows: Mapping[str, Mapping[str, Any]],
    history_eps: float,
) -> tuple[dict[str, str], dict[tuple[str, str], dict[str, Any]]]:
    row_to_bucket: dict[str, str] = {}
    gic_meta: dict[tuple[str, str], dict[str, Any]] = {}
    for group in groups:
        key = _gic_key(landscape_id=str(group["landscape_id"]), gic_id=str(group["gic_id"]))
        vals: list[tuple[str, float]] = []
        local_degenerate = False
        for row_id in group.get("row_ids") or []:
            if row_id not in feature_rows:
                continue
            row = feature_rows[row_id]
            history = row.get("history_depth")
            if isinstance(history, Mapping) and bool(history.get("history_metric_degenerate_local")):
                local_degenerate = True
            vals.append((str(row_id), _history_metric_for_row(row, row_id=str(row_id))))
        if not vals:
            continue
        numbers = [v for _, v in vals]
        q33 = _nearest_rank_quantile(numbers, 1.0 / 3.0)
        q67 = _nearest_rank_quantile(numbers, 2.0 / 3.0)
        quantile_collapsed = abs(q67 - q33) <= float(history_eps)
        gic_meta[key] = {
            "q33": q33,
            "q67": q67,
            "quantile_collapsed": quantile_collapsed,
            "local_degenerate": bool(local_degenerate),
        }
        for row_id, value in vals:
            if value <= q33:
                row_to_bucket[row_id] = "low"
            elif value <= q67:
                row_to_bucket[row_id] = "mid"
            else:
                row_to_bucket[row_id] = "high"
    return row_to_bucket, gic_meta


def _activity_bucket_assignments(
    *,
    feature_rows: Mapping[str, Mapping[str, Any]],
    q_low: float,
    q_high: float,
    degenerate_eps: float,
) -> tuple[dict[str, str], dict[str, dict[str, Any]]]:
    by_landscape: dict[str, list[tuple[str, float]]] = {}
    for row_id, row in feature_rows.items():
        pairing = row.get("pairing_key")
        if not isinstance(pairing, Mapping):
            continue
        landscape_id = str(pairing.get("landscape_id") or "")
        by_landscape.setdefault(landscape_id, []).append((row_id, _activity_metric_for_row(row, row_id=row_id)))

    row_to_bucket: dict[str, str] = {}
    meta: dict[str, dict[str, Any]] = {}
    for landscape_id in sorted(by_landscape.keys()):
        rows = sorted(by_landscape[landscape_id], key=lambda item: item[0])
        vals = [v for _, v in rows]
        low_t = _nearest_rank_quantile(vals, q_low)
        high_t = _nearest_rank_quantile(vals, q_high)
        degenerate = abs(high_t - low_t) <= float(degenerate_eps)
        for idx, (row_id, value) in enumerate(rows):
            if not degenerate:
                if value <= low_t:
                    bucket = "low"
                elif value <= high_t:
                    bucket = "mid"
                else:
                    bucket = "high"
            else:
                n = len(rows)
                rank = idx + 1
                low_cut = max(1, int(math.ceil(n / 3.0)))
                high_cut = max(low_cut + 1, int(math.ceil((2.0 * n) / 3.0)))
                if rank <= low_cut:
                    bucket = "low"
                elif rank <= high_cut:
                    bucket = "mid"
                else:
                    bucket = "high"
            row_to_bucket[row_id] = bucket
        meta[landscape_id] = {
            "q_low_threshold": low_t,
            "q_high_threshold": high_t,
            "degenerate": degenerate,
        }
    return row_to_bucket, meta


def _extract_required_delta_types(guardrail_a_payload: Mapping[str, Any]) -> list[str]:
    inputs = guardrail_a_payload.get("inputs")
    if isinstance(inputs, Mapping):
        keys = inputs.get("required_delta_types")
        if isinstance(keys, list):
            out = []
            for key in keys:
                text = str(key).strip()
                if not text:
                    continue
                if text == "delta_grad_aligned":
                    text = "delta_proxy_aligned"
                out.append(text)
            out = sorted(set(out))
            if out:
                return out
    return list(DEFAULT_REQUIRED_DELTA_TYPES)


def _anchor_source_rows(anchors_payload: Mapping[str, Any]) -> dict[str, str]:
    anchors = anchors_payload.get("anchors")
    if not isinstance(anchors, list):
        raise ValueError("anchors payload missing anchors list")
    out: dict[str, str] = {}
    for item in anchors:
        if not isinstance(item, Mapping):
            continue
        anchor_id = str(item.get("anchor_id") or "")
        source_row_id = str(item.get("source_row_id") or "")
        if anchor_id and source_row_id:
            out[anchor_id] = source_row_id
    return out


def _run_anchor_lookup(perturb_results_payload: Mapping[str, Any]) -> dict[str, str]:
    rows_any = perturb_results_payload.get("records")
    if not isinstance(rows_any, list):
        raise ValueError("perturb_results payload missing records")
    out: dict[str, str] = {}
    for row in rows_any:
        if not isinstance(row, Mapping):
            continue
        run_id = str(row.get("run_id") or "")
        anchor_id = str(row.get("source_anchor_id") or "")
        if run_id and anchor_id:
            out[run_id] = anchor_id
    return out


def _build_spark_edges(switch_payload: Mapping[str, Any]) -> tuple[list[dict[str, Any]], dict[str, int]]:
    records = switch_payload.get("records")
    if not isinstance(records, list):
        raise ValueError("switch_event payload missing records")
    counts: dict[tuple[str, str, str, str], int] = {}
    for row in records:
        if not isinstance(row, Mapping):
            continue
        landscape_id = str(row.get("landscape_id") or "")
        epsilon = str(row.get("epsilon_label") or "")
        lane = str(row.get("lane") or "")
        events = row.get("switch_events")
        if not isinstance(events, list):
            continue
        for event in events:
            if not isinstance(event, Mapping):
                continue
            src = str(
                event.get("from_gic_id")
                or event.get("src_gic_id")
                or event.get("source_gic_id")
                or event.get("gic_from")
                or ""
            )
            dst = str(
                event.get("to_gic_id")
                or event.get("dst_gic_id")
                or event.get("target_gic_id")
                or event.get("gic_to")
                or ""
            )
            if not src or not dst:
                continue
            key = (landscape_id, src, dst, f"{epsilon}:{lane}")
            counts[key] = int(counts.get(key, 0) + 1)
    edges: list[dict[str, Any]] = []
    by_landscape_counts: dict[str, int] = {}
    for (landscape_id, src, dst, eps_lane), count in sorted(counts.items()):
        epsilon, lane = eps_lane.split(":", 1)
        edges.append(
            {
                "landscape_id": landscape_id,
                "from_gic_id": src,
                "to_gic_id": dst,
                "epsilon_label": epsilon,
                "lane": lane,
                "event_count": int(count),
            }
        )
        by_landscape_counts[landscape_id] = int(by_landscape_counts.get(landscape_id, 0) + count)
    return edges, by_landscape_counts


def _populate_section7b_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    guardrail_a_payload: Mapping[str, Any],
    guardrail_a_path: Path,
    anchors_payload: Mapping[str, Any],
    anchors_path: Path,
    perturb_results_payload: Mapping[str, Any],
    perturb_results_path: Path,
    perturb_return_payload: Mapping[str, Any],
    perturb_return_path: Path,
    switch_payload: Mapping[str, Any],
    switch_path: Path,
    replay_evidence_payload: Mapping[str, Any],
    replay_evidence_path: Path,
    expected_threshold_policy_id: str | None,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    feature_rows = _feature_row_map(feature_manifest_payload)
    groups = _extract_gic_groups(assignments_payload)
    if not groups:
        raise ValueError("No GIC groups found in assignments payload")

    threshold_families = threshold_bundle_payload.get("threshold_families")
    threshold_families = threshold_families if isinstance(threshold_families, Mapping) else {}
    directionality_family = threshold_families.get(DIRECTIONALITY_FAMILY_KEY)
    directionality_family = directionality_family if isinstance(directionality_family, Mapping) else {}
    directionality_calibration_status = str(directionality_family.get("calibration_status") or "insufficient")
    directionality_default_verdict = (
        str(directionality_family.get("verdict_before_calibration") or "").strip()
        or str((threshold_bundle_payload.get("pre_calibration_safe_defaults") or {}).get("directionality_confirmed") or "").strip()
        or "insufficient"
    )
    directionality_effect_threshold = (
        _as_finite_float(directionality_family.get("effect_size_threshold_abs"), label="directionality.effect_size_threshold_abs")
        if isinstance(directionality_family.get("effect_size_threshold_abs"), (int, float))
        else None
    )
    directionality_min_samples = int(directionality_family.get("min_samples_per_lane_per_epsilon_per_delta") or 1)

    history_family = threshold_families.get(HISTORY_FAMILY_KEY)
    history_family = history_family if isinstance(history_family, Mapping) else {}
    history_min_support = int(history_family.get("n_min_stratification") or DEFAULT_MIN_SUPPORT)
    history_min_per_bin = int(history_family.get("min_per_bin") or DEFAULT_MIN_PER_BIN)
    history_eps = float(history_family.get("history_metric_validity_eps") or 1.0e-12)

    activity_family = threshold_families.get(ACTIVITY_FAMILY_KEY)
    activity_family = activity_family if isinstance(activity_family, Mapping) else {}
    activity_q_low = float(activity_family.get("q_low") or (1.0 / 3.0))
    activity_q_high = float(activity_family.get("q_high") or (2.0 / 3.0))
    activity_degenerate_eps = float(activity_family.get("degenerate_eps") or 1.0e-12)

    tension_key, tension_family = guardrails.resolve_threshold_family(
        threshold_bundle_payload, candidate_keys=TENSION_FAMILY_CANDIDATES
    )
    tension_present = isinstance(tension_family, Mapping)
    tension_calibration_status = (
        str(tension_family.get("calibration_status") or "insufficient") if tension_present else "absent"
    )
    tension_insufficient_reason = (
        str(tension_family.get("insufficient_reason") or "") if tension_present else ""
    ) or "missing pre-switch tension calibration tranche artifacts in Section-2B packet"

    required_delta_types = _extract_required_delta_types(guardrail_a_payload)
    anchor_to_row = _anchor_source_rows(anchors_payload)
    run_to_anchor = _run_anchor_lookup(perturb_results_payload)
    row_to_history_bucket, gic_history_meta = _history_bucket_assignments(
        groups=groups, feature_rows=feature_rows, history_eps=history_eps
    )
    row_to_activity_bucket, activity_meta = _activity_bucket_assignments(
        feature_rows=feature_rows,
        q_low=activity_q_low,
        q_high=activity_q_high,
        degenerate_eps=activity_degenerate_eps,
    )

    perturb_rows_any = perturb_return_payload.get("records")
    if not isinstance(perturb_rows_any, list):
        raise ValueError("perturb_return_metrics payload missing records")
    perturb_rows: list[dict[str, Any]] = []
    for idx, row_any in enumerate(perturb_rows_any):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"perturb_return_metrics.records[{idx}] must be object")
        row = dict(row_any)
        run_id = str(row.get("run_id") or "")
        anchor_id = run_to_anchor.get(run_id, "")
        source_row_id = anchor_to_row.get(anchor_id, "")
        row["source_anchor_id"] = anchor_id or None
        row["source_row_id"] = source_row_id or None
        row["history_bucket"] = row_to_history_bucket.get(source_row_id, "unknown")
        row["activity_bucket"] = row_to_activity_bucket.get(source_row_id, "unknown")
        row["return_distance_l1"] = _as_finite_float(row.get("return_distance_l1"), label=f"{run_id}.return_distance_l1")
        perturb_rows.append(row)

    attempted_delta_types = sorted(
        {
            str(item)
            for item in (
                list(perturb_results_payload.get("delta_types_present") or [])
                + list(guardrail_a_payload.get("attempted_delta_types") or [])
            )
            if str(item).strip()
        }
    )
    missing_delta_types = [dtype for dtype in required_delta_types if dtype not in attempted_delta_types]

    groups_by_key = {
        _gic_key(landscape_id=str(g["landscape_id"]), gic_id=str(g["gic_id"])): dict(g)
        for g in groups
    }
    rows_by_gic: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in perturb_rows:
        key = _gic_key(landscape_id=str(row.get("landscape_id") or ""), gic_id=str(row.get("gic_id") or ""))
        rows_by_gic.setdefault(key, []).append(row)

    directionality_records: list[dict[str, Any]] = []
    history_records: list[dict[str, Any]] = []
    tension_records: list[dict[str, Any]] = []

    history_cell_rows: list[dict[str, Any]] = []
    evaluated_cell_count = 0

    for key, group in sorted(groups_by_key.items(), key=lambda item: (item[1]["landscape_id"], item[1]["cluster_index"], item[1]["gic_id"])):
        gic_rows = sorted(rows_by_gic.get(key, []), key=lambda r: str(r.get("run_id")))
        epsilon_labels = sorted({str(r.get("epsilon_label") or "") for r in gic_rows if str(r.get("epsilon_label") or "")})
        delta_types_in_rows = sorted({str(r.get("delta_type") or "") for r in gic_rows if str(r.get("delta_type") or "")})

        directionality_delta_tables: dict[str, list[dict[str, Any]]] = {}
        for delta_type in delta_types_in_rows:
            directionality_delta_rows: list[dict[str, Any]] = []
            for eps in epsilon_labels:
                vals_on = [
                    float(r["return_distance_l1"])
                    for r in gic_rows
                    if str(r.get("delta_type")) == delta_type
                    and str(r.get("epsilon_label")) == eps
                    and str(r.get("lane")) == "RB_on"
                ]
                vals_off = [
                    float(r["return_distance_l1"])
                    for r in gic_rows
                    if str(r.get("delta_type")) == delta_type
                    and str(r.get("epsilon_label")) == eps
                    and str(r.get("lane")) == "RB_off"
                ]
                mean_on = float(sum(vals_on) / len(vals_on)) if vals_on else None
                mean_off = float(sum(vals_off) / len(vals_off)) if vals_off else None
                directionality_delta_rows.append(
                    {
                        "epsilon_label": eps,
                        "sample_count_rb_on": len(vals_on),
                        "sample_count_rb_off": len(vals_off),
                        "rb_on_mean_return_distance_l1": mean_on,
                        "rb_off_mean_return_distance_l1": mean_off,
                        "rb_contrast_on_minus_off": (
                            float(mean_on - mean_off) if mean_on is not None and mean_off is not None else None
                        ),
                    }
                )
            directionality_delta_tables[delta_type] = directionality_delta_rows
        any_directionality_rows = any(len(rows) > 0 for rows in directionality_delta_tables.values())
        directionality_missing_assets = [f"missing_delta_type:{item}" for item in missing_delta_types]
        directionality_verdict = directionality_default_verdict
        directionality_basis = "insufficient: directionality calibration not enabled"
        directionality_effect_summary: dict[str, Any] = {}
        directionality_computable = False

        if directionality_calibration_status != "calibrated":
            guardrails.assert_threshold_family_fail_closed_verdict(
                threshold_bundle_payload,
                family_key=DIRECTIONALITY_FAMILY_KEY,
                verdict_key="directionality_confirmed",
                verdict_value=directionality_verdict,
            )
        else:
            if directionality_effect_threshold is None:
                directionality_missing_assets.append("missing_directionality_effect_threshold")
                directionality_verdict = "insufficient"
                directionality_basis = "insufficient: calibrated directionality family missing effect_size_threshold_abs"
            elif missing_delta_types:
                directionality_verdict = "insufficient"
                directionality_basis = "insufficient: required delta families missing"
            else:
                per_eps_delta_delta: list[dict[str, Any]] = []
                support_ok = True
                for eps in epsilon_labels:
                    rand_row = next(
                        (
                            item
                            for item in directionality_delta_tables.get("delta_random", [])
                            if str(item.get("epsilon_label") or "") == eps
                        ),
                        None,
                    )
                    proxy_row = next(
                        (
                            item
                            for item in directionality_delta_tables.get("delta_proxy_aligned", [])
                            if str(item.get("epsilon_label") or "") == eps
                        ),
                        None,
                    )
                    if not isinstance(rand_row, Mapping) or not isinstance(proxy_row, Mapping):
                        support_ok = False
                        continue
                    sample_floor = min(
                        int(rand_row.get("sample_count_rb_on") or 0),
                        int(rand_row.get("sample_count_rb_off") or 0),
                        int(proxy_row.get("sample_count_rb_on") or 0),
                        int(proxy_row.get("sample_count_rb_off") or 0),
                    )
                    if sample_floor < directionality_min_samples:
                        support_ok = False
                    rand_contrast = rand_row.get("rb_contrast_on_minus_off")
                    proxy_contrast = proxy_row.get("rb_contrast_on_minus_off")
                    if rand_contrast is None or proxy_contrast is None:
                        support_ok = False
                        continue
                    delta_delta = float(float(proxy_contrast) - float(rand_contrast))
                    per_eps_delta_delta.append(
                        {
                            "epsilon_label": eps,
                            "delta_delta_on_minus_off": delta_delta,
                            "abs_delta_delta_on_minus_off": abs(delta_delta),
                            "sample_floor": int(sample_floor),
                        }
                    )
                if not per_eps_delta_delta:
                    directionality_missing_assets.append("no_directionality_delta_delta_rows")
                    directionality_verdict = "insufficient"
                    directionality_basis = "insufficient: no comparable dual-delta rows for directionality effect"
                elif not support_ok:
                    directionality_missing_assets.append("insufficient_directionality_sample_support")
                    directionality_verdict = "insufficient"
                    directionality_basis = (
                        "insufficient: sample support below min_samples_per_lane_per_epsilon_per_delta"
                    )
                else:
                    max_abs = max(float(item["abs_delta_delta_on_minus_off"]) for item in per_eps_delta_delta)
                    directionality_verdict = "true" if max_abs >= float(directionality_effect_threshold) else "false"
                    directionality_basis = (
                        "calibrated: max|delta_delta_on_minus_off|="
                        f"{max_abs:.6g} threshold={float(directionality_effect_threshold):.6g}"
                    )
                    directionality_computable = True
                directionality_effect_summary = {
                    "metric_id": "return_distance_l1",
                    "effect_axis": "abs(delta_delta_on_minus_off)",
                    "effect_size_threshold_abs": directionality_effect_threshold,
                    "min_samples_per_lane_per_epsilon_per_delta": int(directionality_min_samples),
                    "per_epsilon_delta_delta": per_eps_delta_delta,
                }
        directionality_records.append(
            {
                "landscape_id": str(group["landscape_id"]),
                "gic_id": str(group["gic_id"]),
                "cluster_index": int(group["cluster_index"]),
                "n_runs_in_gic": int(group["n_runs_in_gic"]),
                "attempted_delta_types": attempted_delta_types,
                "directionality_verdict": directionality_verdict,
                "directionality_basis": directionality_basis,
                "directionality_calibration_status": directionality_calibration_status,
                "directionality_computable": bool(directionality_computable and any_directionality_rows),
                "delta_type_tables": directionality_delta_tables,
                "directionality_effect_summary": directionality_effect_summary,
                "missing_assets": sorted(set(directionality_missing_assets)),
            }
        )

        tension_verdict = "insufficient"
        if tension_present and tension_calibration_status != "calibrated":
            guardrails.assert_threshold_family_fail_closed_verdict(
                threshold_bundle_payload,
                family_key=str(tension_key),
                verdict_key="tension_build_up_detected",
                verdict_value=tension_verdict,
            )
        tension_records.append(
            {
                "landscape_id": str(group["landscape_id"]),
                "gic_id": str(group["gic_id"]),
                "cluster_index": int(group["cluster_index"]),
                "tension_build_up_detected": tension_verdict,
                "tension_calibration_status": tension_calibration_status,
                "pre_switch_tension_profile": [],
                "insufficient_reason": tension_insufficient_reason,
                "missing_assets": sorted(
                    {
                        "missing_artifact:pre_switch_tension_payload_v1",
                        *(
                            []
                            if tension_present
                            else [guardrails.missing_threshold_family_token(canonical_key=TENSION_FAMILY_CANONICAL_KEY)]
                        ),
                        *(
                            []
                            if tension_calibration_status == "calibrated"
                            else [f"uncalibrated_threshold_family:{str(tension_key or TENSION_FAMILY_CANONICAL_KEY)}"]
                        ),
                    }
                ),
            }
        )

        history_meta = gic_history_meta.get(key, {})
        local_hist_degenerate = bool(history_meta.get("quantile_collapsed")) or bool(history_meta.get("local_degenerate"))
        global_hist_degenerate = bool((feature_manifest_payload.get("history_metric_validity") or {}).get("history_metric_degenerate"))
        history_degenerate = bool(local_hist_degenerate or global_hist_degenerate)

        # condition × epsilon × history-bucket table (starter pass, no activity split yet)
        buckets = ["low", "mid", "high"]
        lanes = ["RB_on", "RB_off"]
        support_ok = True
        per_cell: list[dict[str, Any]] = []
        for eps in epsilon_labels:
            for lane in lanes:
                for bucket in buckets:
                    vals = [
                        float(r["return_distance_l1"])
                        for r in gic_rows
                        if str(r.get("epsilon_label")) == eps
                        and str(r.get("lane")) == lane
                        and str(r.get("history_bucket")) == bucket
                    ]
                    count = len(vals)
                    if count < history_min_per_bin:
                        support_ok = False
                    if count > 0:
                        evaluated_cell_count += 1
                    cell = {
                        "landscape_id": str(group["landscape_id"]),
                        "gic_id": str(group["gic_id"]),
                        "cluster_index": int(group["cluster_index"]),
                        "epsilon_label": eps,
                        "condition": lane,
                        "history_bucket": bucket,
                        "count": int(count),
                        "mean_return_distance_l1": (float(sum(vals) / count) if count > 0 else None),
                    }
                    per_cell.append(cell)
                    history_cell_rows.append(dict(cell))

        status = "complete"
        reason = "eligible"
        if int(group["n_runs_in_gic"]) < history_min_support:
            status = "insufficient_data"
            reason = f"n_runs_in_gic={group['n_runs_in_gic']} below n_min_stratification={history_min_support}"
        elif history_degenerate:
            status = "degenerate_metric"
            reason = "history metric degenerate under pinned policy"
        elif not support_ok:
            status = "insufficient_data"
            reason = (
                "condition x epsilon x history_bucket support below min_per_bin; "
                "interaction remains insufficient"
            )

        history_records.append(
            {
                "landscape_id": str(group["landscape_id"]),
                "gic_id": str(group["gic_id"]),
                "cluster_index": int(group["cluster_index"]),
                "n_runs_in_gic": int(group["n_runs_in_gic"]),
                "history_stratification_status": status,
                "status_reason": reason,
                "min_stratification_threshold": int(history_min_support),
                "min_per_bin": int(history_min_per_bin),
                "history_metric_degenerate": bool(history_degenerate),
                "history_bucket_thresholds": {
                    "q33": history_meta.get("q33"),
                    "q67": history_meta.get("q67"),
                },
                "condition_epsilon_history_cells": per_cell,
                "delta_delta_interaction": (
                    {
                        "metric_id": "return_distance_l1",
                        "per_epsilon": [
                            {
                                "epsilon_label": str(eps),
                                "delta_history_effect_rb_on": (
                                    next(
                                        (
                                            float(c["mean_return_distance_l1"])
                                            for c in per_cell
                                            if str(c["epsilon_label"]) == str(eps)
                                            and str(c["condition"]) == "RB_on"
                                            and str(c["history_bucket"]) == "high"
                                        ),
                                        0.0,
                                    )
                                    - next(
                                        (
                                            float(c["mean_return_distance_l1"])
                                            for c in per_cell
                                            if str(c["epsilon_label"]) == str(eps)
                                            and str(c["condition"]) == "RB_on"
                                            and str(c["history_bucket"]) == "low"
                                        ),
                                        0.0,
                                    )
                                ),
                                "delta_history_effect_rb_off": (
                                    next(
                                        (
                                            float(c["mean_return_distance_l1"])
                                            for c in per_cell
                                            if str(c["epsilon_label"]) == str(eps)
                                            and str(c["condition"]) == "RB_off"
                                            and str(c["history_bucket"]) == "high"
                                        ),
                                        0.0,
                                    )
                                    - next(
                                        (
                                            float(c["mean_return_distance_l1"])
                                            for c in per_cell
                                            if str(c["epsilon_label"]) == str(eps)
                                            and str(c["condition"]) == "RB_off"
                                            and str(c["history_bucket"]) == "low"
                                        ),
                                        0.0,
                                    )
                                ),
                            }
                            for eps in epsilon_labels
                        ],
                    }
                    if status == "complete"
                    else None
                ),
                "interaction_verdict": "computed" if status == "complete" else "insufficient",
                "missing_assets": ([] if status == "complete" else ["insufficient_bin_support_for_condition_epsilon_history_interaction"]),
            }
        )

    directionality_records.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    tension_records.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    history_records.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    history_cell_rows.sort(
        key=lambda row: (
            str(row["landscape_id"]),
            str(row["gic_id"]),
            str(row["epsilon_label"]),
            str(row["condition"]),
            str(row["history_bucket"]),
        )
    )

    replay_state_binding = bool(replay_evidence_payload.get("replay_state_binding_evidence_present"))
    forward_replay = bool(replay_evidence_payload.get("forward_replay_determinism_evidence_present"))
    replay_scope = str(replay_evidence_payload.get("evidence_scope") or "state_binding_only")

    directionality_non_promoting = all(
        not guardrails.verdict_is_promoting(
            row.get("directionality_verdict"),
            calibration_status=str(row.get("directionality_calibration_status") or ""),
            require_calibrated=True,
        )
        for row in directionality_records
    )
    directionality_calibrated_contract_ok = all(
        str(row.get("directionality_verdict") or "") in {"true", "false", "insufficient"}
        for row in directionality_records
    )
    any_directionality_computable = any(bool(row.get("directionality_computable")) for row in directionality_records)
    directionality_guardrail_ok = (
        directionality_non_promoting if directionality_calibration_status != "calibrated" else directionality_calibrated_contract_ok
    )
    directionality_payload: dict[str, Any] = {
        "schema_id": DIRECTIONALITY_TABLES_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7B directionality tables populated"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "directionality_calibration_status": directionality_calibration_status,
        "attempted_delta_types": attempted_delta_types,
        "required_delta_types": required_delta_types,
        "missing_delta_types": missing_delta_types,
        "records": directionality_records,
        "record_count": len(directionality_records),
        "verdict": (
            "insufficient"
            if directionality_calibration_status != "calibrated"
            else ("computed" if any_directionality_computable else "insufficient")
        ),
        "replay_state_binding_evidence_present": replay_state_binding,
        "forward_replay_determinism_evidence_present": forward_replay,
        "replay_evidence_scope": replay_scope,
        "inputs": {
            "feature_manifest_path": str(feature_manifest_path),
            "assignments_path": str(assignments_path),
            "threshold_bundle_path": str(threshold_bundle_path),
            "guardrail_a_path": str(guardrail_a_path),
            "anchors_path": str(anchors_path),
            "perturb_results_path": str(perturb_results_path),
            "perturb_return_metrics_path": str(perturb_return_path),
            "replay_evidence_path": str(replay_evidence_path),
            "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
            "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
            "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
            "guardrail_a_hash_sha256": f"sha256:{_sha256_path(guardrail_a_path)}",
            "anchors_hash_sha256": f"sha256:{_sha256_path(anchors_path)}",
            "perturb_results_hash_sha256": f"sha256:{_sha256_path(perturb_results_path)}",
            "perturb_return_metrics_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
            "replay_evidence_hash_sha256": f"sha256:{_sha256_path(replay_evidence_path)}",
        },
    }
    directionality_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "directionality_fail_closed_hard_check_pass": bool(directionality_guardrail_ok),
        "directionality_contract_hard_check_pass": bool(directionality_guardrail_ok),
        "tables_populated_hard_check_pass": int(directionality_payload["record_count"]) > 0,
        "explore_boundary_hard_check_pass": str(directionality_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    directionality_payload["section12_watchlist"] = {
        "missing_delta_types": "warn" if missing_delta_types else "ok",
        "forward_replay_determinism_insufficient": "warn" if not forward_replay else "ok",
        "narrative_overreach": "ok" if directionality_guardrail_ok else "warn",
        "guardrail_a_threshold_policy_mismatch": (
            "warn"
            if str(guardrail_a_payload.get("threshold_policy_id") or "") not in {"", threshold_policy_id}
            else "ok"
        ),
    }
    directionality_payload["directionality_tables_hash_sha256"] = f"sha256:{_canonical_hash(directionality_payload)}"

    spark_edges, spark_edge_counts = _build_spark_edges(switch_payload)
    nodes_by_landscape: dict[str, list[dict[str, Any]]] = {}
    for g in groups:
        lid = str(g["landscape_id"])
        nodes_by_landscape.setdefault(lid, []).append(
            {
                "gic_id": str(g["gic_id"]),
                "cluster_index": int(g["cluster_index"]),
                "n_runs_in_gic": int(g["n_runs_in_gic"]),
            }
        )
    landscapes = []
    for lid in sorted(nodes_by_landscape.keys()):
        nodes = sorted(nodes_by_landscape[lid], key=lambda r: (int(r["cluster_index"]), str(r["gic_id"])))
        edges = [edge for edge in spark_edges if str(edge["landscape_id"]) == lid]
        landscapes.append(
            {
                "landscape_id": lid,
                "nodes": nodes,
                "edges": edges,
                "edge_count": len(edges),
                "status": "complete_with_edges" if edges else "complete_no_switch_events",
            }
        )
    spark_payload: dict[str, Any] = {
        "schema_id": SPARK_FLOW_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7B spark-flow populated"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "landscapes": landscapes,
        "landscape_count": len(landscapes),
        "edge_count": len(spark_edges),
        "edge_event_count_total": int(sum(int(v) for v in spark_edge_counts.values())),
        "spark_flow_status": "complete_with_edges" if len(spark_edges) > 0 else "complete_no_switch_events",
        "no_switch_reason": "no_switch_events_observed" if len(spark_edges) == 0 else None,
        "switch_payload_schema_id": str(switch_payload.get("schema_id") or ""),
        "replay_evidence_scope": replay_scope,
    }
    spark_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "switch_payload_present_hard_check_pass": str(switch_payload.get("schema_id") or "") == "switch_event_payload_v1",
        "explore_boundary_hard_check_pass": str(spark_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    spark_payload["section12_watchlist"] = {
        "no_switch_events_observed": "warn" if len(spark_edges) == 0 else "ok",
        "forward_replay_determinism_insufficient": "warn" if not forward_replay else "ok",
        "narrative_overreach": "ok",
    }
    spark_payload["spark_flow_hash_sha256"] = f"sha256:{_canonical_hash(spark_payload)}"

    tension_payload: dict[str, Any] = {
        "schema_id": PRE_SWITCH_TENSION_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7B pre-switch tension populated"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "tension_threshold_family_key": str(tension_key or TENSION_FAMILY_CANONICAL_KEY),
        "tension_threshold_family_present": bool(tension_present),
        "tension_calibration_status": tension_calibration_status,
        "records": tension_records,
        "record_count": len(tension_records),
        "verdict": "insufficient",
        "switch_payload_record_count": int(switch_payload.get("record_count") or 0),
    }
    tension_fail_closed = all(str(item.get("tension_build_up_detected") or "") == "insufficient" for item in tension_records)
    tension_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "tension_fail_closed_hard_check_pass": bool(tension_fail_closed),
        "explore_boundary_hard_check_pass": str(tension_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    tension_payload["section12_watchlist"] = {
        "uncalibrated_tension_threshold_family": "warn" if tension_calibration_status != "calibrated" else "ok",
        "no_switch_events_observed": "warn" if len(spark_edges) == 0 else "ok",
        "narrative_overreach": "ok" if tension_fail_closed else "warn",
    }
    tension_payload["pre_switch_tension_hash_sha256"] = f"sha256:{_canonical_hash(tension_payload)}"

    history_status_counts = {
        status: len([r for r in history_records if str(r.get("history_stratification_status") or "") == status])
        for status in ("pending", "insufficient_data", "degenerate_metric", "complete")
    }
    history_any_computed = any(str(r.get("interaction_verdict") or "") == "computed" for r in history_records)
    history_payload: dict[str, Any] = {
        "schema_id": HISTORY_STRAT_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7B history stratification populated"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "history_metric_policy_id": str(feature_manifest_payload.get("basin_geom_accum_policy_id") or ""),
        "window_policy_id": str((feature_manifest_payload.get("window_policy") or {}).get("window_policy_id") or ""),
        "activity_bucket_policy_id": str(activity_family.get("family_policy_id") or ""),
        "records": history_records,
        "record_count": len(history_records),
        "status_counts": history_status_counts,
        "condition_epsilon_history_cells": history_cell_rows,
        "cell_count": len(history_cell_rows),
        "evaluated_cell_count": int(evaluated_cell_count),
        "min_stratification_threshold": int(history_min_support),
        "min_per_bin": int(history_min_per_bin),
        "activity_bucket_thresholds_by_landscape": activity_meta,
        "interaction_verdict": "computed" if history_any_computed else "insufficient",
    }
    history_support_ok = all(
        (
            int(r.get("n_runs_in_gic") or 0) >= history_min_support
            or str(r.get("history_stratification_status") or "") in {"insufficient_data", "degenerate_metric"}
        )
        for r in history_records
    )
    history_interaction_contract_ok = all(
        (
            str(r.get("interaction_verdict") or "") == "computed"
            and str(r.get("history_stratification_status") or "") == "complete"
            and isinstance(r.get("delta_delta_interaction"), Mapping)
        )
        or (
            str(r.get("interaction_verdict") or "") == "insufficient"
            and str(r.get("history_stratification_status") or "") != "complete"
            and r.get("delta_delta_interaction") is None
        )
        for r in history_records
    )
    history_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "history_tables_populated_hard_check_pass": len(history_cell_rows) > 0,
        "history_support_rule_hard_check_pass": bool(history_support_ok),
        "history_interaction_contract_hard_check_pass": bool(history_interaction_contract_ok),
        "explore_boundary_hard_check_pass": str(history_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    history_payload["section12_watchlist"] = {
        "insufficient_bin_support": "warn" if history_status_counts["insufficient_data"] > 0 else "ok",
        "degenerate_history_metric": "warn" if history_status_counts["degenerate_metric"] > 0 else "ok",
        "forward_replay_determinism_insufficient": "warn" if not forward_replay else "ok",
        "narrative_overreach": "ok",
    }
    history_payload["history_stratification_hash_sha256"] = f"sha256:{_canonical_hash(history_payload)}"

    directionality_block_status = "computed" if str(directionality_payload.get("verdict") or "") == "computed" else "blocked"
    if directionality_block_status == "computed":
        directionality_block_reason = "calibrated_dual_delta_directionality_evaluated"
    elif directionality_calibration_status != "calibrated":
        directionality_block_reason = "directionality_materiality_uncalibrated"
    elif missing_delta_types:
        directionality_block_reason = "missing_required_delta_family"
    else:
        directionality_block_reason = "insufficient_directionality_sample_support"

    spark_block_status = "computed" if len(spark_edges) > 0 else "complete_no_switch_events"
    spark_block_reason = "switch_edges_observed" if len(spark_edges) > 0 else "no_switch_events_observed"

    tension_block_status = "computed" if str(tension_payload.get("verdict") or "") == "computed" else "blocked"
    if tension_block_status == "computed":
        tension_block_reason = "switch_events_present_and_tension_calibrated"
    elif len(spark_edges) == 0:
        tension_block_reason = "blocked_by_no_switch_events"
    elif tension_calibration_status != "calibrated":
        tension_block_reason = "tension_family_uncalibrated"
    else:
        tension_block_reason = "insufficient_tension_signal_support"

    history_block_status = "computed" if history_any_computed else "blocked"
    if history_block_status == "computed":
        history_block_reason = "interaction_computed_for_supported_gics"
    elif history_status_counts.get("insufficient_data", 0) > 0:
        history_block_reason = "insufficient_bin_support_for_condition_epsilon_history_interaction"
    elif history_status_counts.get("degenerate_metric", 0) > 0:
        history_block_reason = "history_metric_degenerate"
    else:
        history_block_reason = "no_eligible_history_interaction_cells"

    block_status_reasons = {
        "directionality": directionality_block_reason,
        "spark_flow": spark_block_reason,
        "pre_switch_tension": tension_block_reason,
        "history_interaction": history_block_reason,
    }

    summary_payload: dict[str, Any] = {
        "schema_id": SECTION7B_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7B populated package summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "artifact_status": {
            "directionality_tables_status": directionality_block_status,
            "spark_flow_status": spark_block_status,
            "pre_switch_tension_status": tension_block_status,
            "history_interaction_status": history_block_status,
            "history_interaction_status_counts": history_status_counts,
        },
        "block_status_reasons": block_status_reasons,
        "replay_evidence_gate": {
            "replay_state_binding_evidence_present": replay_state_binding,
            "forward_replay_determinism_evidence_present": forward_replay,
            "evidence_scope": replay_scope,
        },
        "track_b_blockers_remaining": sorted(
            {
                *([f"missing_delta_type:{item}" for item in missing_delta_types] if missing_delta_types else []),
                *(
                    []
                    if tension_calibration_status == "calibrated"
                    else [f"uncalibrated_threshold_family:{str(tension_key or TENSION_FAMILY_CANONICAL_KEY)}"]
                ),
                *([] if directionality_calibration_status == "calibrated" else ["directionality_materiality_uncalibrated"]),
                *(
                    []
                    if history_status_counts.get("insufficient_data", 0) == 0
                    else ["insufficient_bin_support_for_condition_epsilon_history_interaction"]
                ),
            }
        ),
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "directionality_checks_pass": bool(directionality_payload["section11_checks"]["directionality_fail_closed_hard_check_pass"]),
            "spark_checks_pass": bool(spark_payload["section11_checks"]["switch_payload_present_hard_check_pass"]),
            "tension_checks_pass": bool(tension_payload["section11_checks"]["tension_fail_closed_hard_check_pass"]),
            "history_checks_pass": bool(history_payload["section11_checks"]["history_tables_populated_hard_check_pass"]),
            "block_status_reason_fields_present_hard_check_pass": all(
                isinstance(block_status_reasons.get(name), str) and str(block_status_reasons.get(name)).strip()
                for name in ("directionality", "spark_flow", "pre_switch_tension", "history_interaction")
            ),
            "explore_boundary_hard_check_pass": str(hygiene.build_explore_only_header().get("schema_id") or "")
            == "v20_explore_output_header_v1",
        },
        "section12_watchlist": {
            "missing_delta_types": "warn" if missing_delta_types else "ok",
            "forward_replay_determinism_insufficient": "warn" if not forward_replay else "ok",
            "insufficient_bin_support": "warn" if history_status_counts.get("insufficient_data", 0) > 0 else "ok",
            "narrative_overreach": "ok",
        },
    }
    summary_payload["section7b_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"
    return directionality_payload, spark_payload, tension_payload, history_payload, summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-populated", help="Emit Section-7B populated artifacts from perturb tranche assets.")
    p.add_argument("--feature-manifest", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--guardrail-a", type=Path, required=True)
    p.add_argument("--anchors", type=Path, required=True)
    p.add_argument("--perturb-results", type=Path, action="append", required=True)
    p.add_argument("--perturb-return-metrics", type=Path, action="append", required=True)
    p.add_argument("--switch-event-payload", type=Path, action="append", required=True)
    p.add_argument("--replay-evidence", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-populated":
        raise ValueError(f"Unsupported command: {args.cmd}")

    feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    guardrail_a_path = _resolve(args.guardrail_a, repo_root=ROOT)
    anchors_path = _resolve(args.anchors, repo_root=ROOT)
    replay_path = _resolve(args.replay_evidence, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)
    perturb_results_paths = [_resolve(path, repo_root=ROOT) for path in (args.perturb_results or [])]
    perturb_return_paths = [_resolve(path, repo_root=ROOT) for path in (args.perturb_return_metrics or [])]
    switch_paths = [_resolve(path, repo_root=ROOT) for path in (args.switch_event_payload or [])]
    if not perturb_results_paths:
        raise ValueError("At least one --perturb-results path is required")
    if not perturb_return_paths:
        raise ValueError("At least one --perturb-return-metrics path is required")
    if not switch_paths:
        raise ValueError("At least one --switch-event-payload path is required")

    feature_manifest_payload = _load_json(feature_manifest_path)
    assignments_payload = _load_json(assignments_path)
    threshold_bundle_payload = _load_json(threshold_bundle_path)
    guardrail_a_payload = _load_json(guardrail_a_path)
    anchors_payload = _load_json(anchors_path)
    perturb_results_inputs = [_load_json(path) for path in perturb_results_paths]
    perturb_return_inputs = [_load_json(path) for path in perturb_return_paths]
    switch_inputs = [_load_json(path) for path in switch_paths]
    replay_payload = _load_json(replay_path)

    perturb_results_payload = _merge_payload_records(
        payloads=perturb_results_inputs,
        schema_id="perturb_results_v1",
        records_key="records",
        count_key="run_count",
        label="perturb_results",
    )
    perturb_return_payload = _merge_payload_records(
        payloads=perturb_return_inputs,
        schema_id="perturb_return_metrics_v1",
        records_key="records",
        count_key="record_count",
        label="perturb_return_metrics",
    )
    switch_payload = _merge_payload_records(
        payloads=switch_inputs,
        schema_id="switch_event_payload_v1",
        records_key="records",
        count_key="record_count",
        label="switch_event_payload",
    )

    merged_inputs_dir = out_dir / "inputs"
    merged_inputs_dir.mkdir(parents=True, exist_ok=True)
    perturb_results_path = merged_inputs_dir / "merged_perturb_results_v1.json"
    perturb_return_path = merged_inputs_dir / "merged_perturb_return_metrics_v1.json"
    switch_path = merged_inputs_dir / "merged_switch_event_payload_v1.json"
    _write_json(perturb_results_path, perturb_results_payload)
    _write_json(perturb_return_path, perturb_return_payload)
    _write_json(switch_path, switch_payload)

    directionality_payload, spark_payload, tension_payload, history_payload, summary_payload = _populate_section7b_artifacts(
        feature_manifest_payload=feature_manifest_payload,
        feature_manifest_path=feature_manifest_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        guardrail_a_payload=guardrail_a_payload,
        guardrail_a_path=guardrail_a_path,
        anchors_payload=anchors_payload,
        anchors_path=anchors_path,
        perturb_results_payload=perturb_results_payload,
        perturb_results_path=perturb_results_path,
        perturb_return_payload=perturb_return_payload,
        perturb_return_path=perturb_return_path,
        switch_payload=switch_payload,
        switch_path=switch_path,
        replay_evidence_payload=replay_payload,
        replay_evidence_path=replay_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    directionality_path = reports / "directionality_tables_v1.json"
    spark_path = reports / "spark_flow_v1.json"
    tension_path = reports / "pre_switch_tension_v1.json"
    history_path = reports / "gic_history_stratification_report_v1.json"
    summary_path = reports / "section7b_populated_summary_v1.json"
    _write_json(directionality_path, directionality_payload)
    _write_json(spark_path, spark_payload)
    _write_json(tension_path, tension_payload)
    _write_json(history_path, history_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "directionality_tables": str(directionality_path),
                    "spark_flow": str(spark_path),
                    "pre_switch_tension": str(tension_path),
                    "history_stratification": str(history_path),
                    "summary": str(summary_path),
                },
                "record_count": int(directionality_payload.get("record_count") or 0),
                "history_cell_count": int(history_payload.get("cell_count") or 0),
                "history_insufficient_data_count": int((history_payload.get("status_counts") or {}).get("insufficient_data") or 0),
                "spark_edge_count": int(spark_payload.get("edge_count") or 0),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
