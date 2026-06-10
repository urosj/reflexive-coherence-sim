#!/usr/bin/env python3
"""Paper-20 Section-2B: threshold calibration and freeze protocol."""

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

TRANCHE_SCHEMA_ID = "v20_threshold_calibration_tranche_v1"
REPORT_SCHEMA_ID = "v20_threshold_calibration_report_v1"
BUNDLE_SCHEMA_ID = "v20_threshold_policy_bundle_v1"

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
DEFAULT_TRANCHE_POLICY_ID = "v20_threshold_calibration_tranche_s49a_s49b_v1"
DEFAULT_BOUNDARY_BUMP_POLICY_ID = "v20_thresholds_v20b_v2"
DEFAULT_BOUNDARY_BUMP_TRANCHE_POLICY_ID = "v20_threshold_calibration_tranche_s40_boundary_v1"
DEFAULT_DIRECTIONALITY_BUMP_POLICY_ID = "v20_thresholds_v20b_v3"
DEFAULT_DIRECTIONALITY_BUMP_TRANCHE_POLICY_ID = "v20_threshold_calibration_tranche_s44_directionality_v1"
DEFAULT_NOISE_FLOOR_BUMP_POLICY_ID = "v20_thresholds_v20b_v4"
DEFAULT_NOISE_FLOOR_BUMP_TRANCHE_POLICY_ID = "v20_threshold_calibration_tranche_s46_noise_floor_v1"
DEFAULT_STABILITY_GAIN_BUMP_POLICY_ID = "v20_thresholds_v20b_v5"
DEFAULT_STABILITY_GAIN_BUMP_TRANCHE_POLICY_ID = "v20_threshold_calibration_tranche_s49_stability_gain_v1"

HISTORY_STRAT_POLICY_ID = "v20_history_stratification_validity_thresholds_v1"
ACTIVITY_BUCKET_POLICY_ID = "v20_activity_bucket_quantile_thresholds_v1"
DIRECTIONALITY_POLICY_ID = "v20_directionality_materiality_thresholds_v1"
TENSION_POLICY_ID = "v20_tension_buildup_thresholds_v1"
LOW_SUPPORT_POLICY_ID = "v20_low_support_cluster_thresholds_v1"
MODEL_GENERALIZATION_POLICY_ID = "v20_model_generalization_thresholds_v1"
BOUNDARY_SENSITIVITY_POLICY_ID = "v20_boundary_sensitivity_thresholds_v1"
NOISE_FLOOR_POLICY_ID = "v20_noise_floor_classification_thresholds_v1"
STABILITY_GAIN_POLICY_ID = "v20_stability_gain_policy_v1"

BOUNDARY_TRANCHE_SCHEMA_ID = "v20_boundary_sensitivity_calibration_tranche_v1"
BOUNDARY_REPORT_SCHEMA_ID = "v20_boundary_sensitivity_calibration_report_v1"
DIR_TRANCHE_SCHEMA_ID = "v20_directionality_materiality_calibration_tranche_v1"
DIR_REPORT_SCHEMA_ID = "v20_directionality_materiality_calibration_report_v1"
NOISE_TRANCHE_SCHEMA_ID = "v20_noise_floor_classification_calibration_tranche_v1"
NOISE_REPORT_SCHEMA_ID = "v20_noise_floor_classification_calibration_report_v1"
STABILITY_GAIN_TRANCHE_SCHEMA_ID = "v20_stability_gain_calibration_tranche_v1"
STABILITY_GAIN_REPORT_SCHEMA_ID = "v20_stability_gain_calibration_report_v1"
DISCOVERY_SCHEMA_ID = "budget_proxy_discovery_status_v1"
PERTURB_RESULTS_SCHEMA_ID = "perturb_results_v1"
PERTURB_RETURN_SCHEMA_ID = "perturb_return_metrics_v1"
DIRECTIONALITY_TABLES_SCHEMA_ID = "directionality_tables_v1"
DEFAULT_REQUIRED_DELTA_TYPES: tuple[str, ...] = ("delta_random", "delta_proxy_aligned")
DEFAULT_DIRECTIONALITY_EFFECT_REFERENCE_QUANTILE = 0.75

QUANTILE_METHOD = "nearest_rank"
HISTORY_VALIDITY_EPS = 1e-12
ACTIVITY_DEGENERATE_EPS = 1e-12
HISTORY_NEAR_ZERO_MAJORITY_THRESHOLD = 0.9
DEFAULT_MIN_PER_BIN = 2
DEFAULT_N_MIN_STRATIFICATION_FLOOR = 10
DEFAULT_ACTIVITY_Q_LOW = 1.0 / 3.0
DEFAULT_ACTIVITY_Q_HIGH = 2.0 / 3.0
DEFAULT_DEGENERATE_FALLBACK_POLICY_ID = "v20_quantile_degenerate_rank_bucket_v1"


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


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f"{label}: expected numeric, got bool")
    if not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected numeric, got {type(value).__name__}")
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
    n = len(vals)
    rank = int(math.ceil(max(1.0, q * n)))
    idx = max(0, min(n - 1, rank - 1))
    return float(vals[idx])


def _as_positive_float(value: Any, *, label: str) -> float:
    out = _as_finite_float(value, label=label)
    if out <= 0.0:
        raise ValueError(f"{label}: expected positive numeric, got {out}")
    return out


def _cluster_size_rows(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for ls in assignments_payload.get("landscapes", []):
        assignments = ls.get("assignments") or []
        by_cluster: dict[int, int] = {}
        for row in assignments:
            c = int(row.get("cluster_index"))
            by_cluster[c] = int(by_cluster.get(c, 0) + 1)
        for cluster_index in sorted(by_cluster.keys()):
            out.append(
                {
                    "landscape_id": str(ls.get("landscape_id")),
                    "cluster_index": int(cluster_index),
                    "cluster_size": int(by_cluster[cluster_index]),
                }
            )
    return out


def _activity_stats(feature_manifest_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    by_landscape: dict[str, list[float]] = {}
    for row in feature_manifest_payload.get("feature_rows", []):
        landscape_id = str(row["pairing_key"]["landscape_id"])
        d_val = _as_finite_float(row["features"]["D_activity_proxy"], label=f"{row['row_id']}.D_activity_proxy")
        by_landscape.setdefault(landscape_id, []).append(d_val)
    stats: list[dict[str, Any]] = []
    for landscape_id in sorted(by_landscape.keys()):
        vals = by_landscape[landscape_id]
        q33 = _nearest_rank_quantile(vals, DEFAULT_ACTIVITY_Q_LOW)
        q67 = _nearest_rank_quantile(vals, DEFAULT_ACTIVITY_Q_HIGH)
        degenerate = abs(q67 - q33) <= ACTIVITY_DEGENERATE_EPS
        stats.append(
            {
                "landscape_id": landscape_id,
                "n_rows": len(vals),
                "p05": _nearest_rank_quantile(vals, 0.05),
                "p10": _nearest_rank_quantile(vals, 0.10),
                "p50": _nearest_rank_quantile(vals, 0.50),
                "p90": _nearest_rank_quantile(vals, 0.90),
                "p95": _nearest_rank_quantile(vals, 0.95),
                "q33": q33,
                "q67": q67,
                "degenerate": bool(degenerate),
            }
        )
    return stats


def _history_stats(feature_manifest_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    by_landscape: dict[str, list[float]] = {}
    for row in feature_manifest_payload.get("feature_rows", []):
        landscape_id = str(row["pairing_key"]["landscape_id"])
        h_val = _as_finite_float(
            row["history_depth"]["basin_geom_accum_tail200_norm_rb_off"],
            label=f"{row['row_id']}.basin_geom_accum_tail200_norm_rb_off",
        )
        by_landscape.setdefault(landscape_id, []).append(h_val)

    stats: list[dict[str, Any]] = []
    for landscape_id in sorted(by_landscape.keys()):
        vals = by_landscape[landscape_id]
        q20 = _nearest_rank_quantile(vals, 0.2)
        q80 = _nearest_rank_quantile(vals, 0.8)
        quantile_collapsed = abs(q80 - q20) <= HISTORY_VALIDITY_EPS
        near_zero_count = int(sum(1 for v in vals if abs(float(v)) <= HISTORY_VALIDITY_EPS))
        near_zero_fraction = float(near_zero_count) / float(len(vals))
        near_zero_majority = near_zero_fraction >= HISTORY_NEAR_ZERO_MAJORITY_THRESHOLD
        degenerate = bool(quantile_collapsed or near_zero_majority)
        reason_parts: list[str] = []
        if quantile_collapsed:
            reason_parts.append("rb_off_quantile_collapsed")
        if near_zero_majority:
            reason_parts.append("rb_off_near_zero_majority")
        stats.append(
            {
                "landscape_id": landscape_id,
                "n_rows": len(vals),
                "p05": _nearest_rank_quantile(vals, 0.05),
                "p10": _nearest_rank_quantile(vals, 0.10),
                "p50": _nearest_rank_quantile(vals, 0.50),
                "p90": _nearest_rank_quantile(vals, 0.90),
                "p95": _nearest_rank_quantile(vals, 0.95),
                "q20": q20,
                "q80": q80,
                "spread_q80_minus_q20": q80 - q20,
                "near_zero_count": near_zero_count,
                "near_zero_fraction": near_zero_fraction,
                "degenerate": degenerate,
                "degenerate_reason": "|".join(reason_parts) if reason_parts else None,
            }
        )
    return stats


def build_threshold_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    assignments_payload: Mapping[str, Any],
    stability_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_path: Path,
    stability_path: Path,
    threshold_policy_id: str,
    tranche_policy_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    rows = sorted(feature_manifest_payload.get("feature_rows", []), key=lambda row: str(row["row_id"]))
    tranche_rows = [
        {
            "row_id": str(row["row_id"]),
            "pairing_key": dict(row["pairing_key"]),
            "summary_json": str(row.get("sources", {}).get("summary_json") or ""),
        }
        for row in rows
    ]
    tranche_payload = {
        "schema_id": TRANCHE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2B calibration tranche"),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "feature_manifest_path": str(feature_manifest_path),
        "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
        "section2_assignments_path": str(assignments_path),
        "section2_assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "section2_stability_path": str(stability_path),
        "section2_stability_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
        "landscapes": sorted({str(row["pairing_key"]["landscape_id"]) for row in rows}),
        "tranche_rows": tranche_rows,
        "tranche_row_count": len(tranche_rows),
    }
    tranche_payload["tranche_hash_sha256"] = f"sha256:{_canonical_hash({'tranche_rows': tranche_rows})}"

    min_cluster_support_candidates = []
    for payload in (assignments_payload, stability_payload):
        val = payload.get("min_cluster_support")
        if isinstance(val, (int, float)) and math.isfinite(float(val)):
            min_cluster_support_candidates.append(int(val))
    min_cluster_support = max(min_cluster_support_candidates) if min_cluster_support_candidates else 3

    cluster_sizes = _cluster_size_rows(assignments_payload)
    eligible_cluster_sizes = sorted(
        int(row["cluster_size"]) for row in cluster_sizes if int(row["cluster_size"]) >= int(min_cluster_support)
    )
    median_eligible_cluster_size = (
        int(round(_nearest_rank_quantile([float(v) for v in eligible_cluster_sizes], 0.5)))
        if eligible_cluster_sizes
        else int(min_cluster_support)
    )
    n_min_stratification = max(DEFAULT_N_MIN_STRATIFICATION_FLOOR, median_eligible_cluster_size)
    min_per_bin = int(DEFAULT_MIN_PER_BIN)

    activity_stats = _activity_stats(feature_manifest_payload)
    history_stats = _history_stats(feature_manifest_payload)

    threshold_families = {
        "history_stratification_validity": {
            "family_policy_id": HISTORY_STRAT_POLICY_ID,
            "n_min_stratification": int(n_min_stratification),
            "min_per_bin": int(min_per_bin),
            "min_per_bin_enforcement_scope": "per (condition x activity_bucket x history_quantile) cell after activity bucketing",
            "history_metric_validity_eps": float(HISTORY_VALIDITY_EPS),
            "history_metric_domain": "basin_geom_accum_tail200_norm (per-step normalized abs(log10-detg) deformation accumulation)",
            "history_metric_quantile_method": QUANTILE_METHOD,
            "history_quantile_collapse_rule": "abs(q80 - q20) <= history_metric_validity_eps",
            "history_near_zero_majority_threshold": float(HISTORY_NEAR_ZERO_MAJORITY_THRESHOLD),
            "insufficient_data_rule": "n_runs_in_gic < n_min_stratification -> history_stratification_status=insufficient_data",
            "insufficient_bin_support_rule": "if any (condition x activity_bucket x history_quantile) cell count < min_per_bin -> history_stratification_status=insufficient_data",
            "degenerate_metric_rule": "quantile_collapse OR near_zero_majority -> history_stratification_status=degenerate_metric",
            "calibration_status": "calibrated",
            "calibration_rationale": "n_min_stratification=max(10, median eligible cluster size from Section-2 assignments); min_per_bin fixed at 2 to block singleton-bin claims",
        },
        "activity_bucket_policy": {
            "family_policy_id": ACTIVITY_BUCKET_POLICY_ID,
            "quantile_method": QUANTILE_METHOD,
            "q_low": float(DEFAULT_ACTIVITY_Q_LOW),
            "q_high": float(DEFAULT_ACTIVITY_Q_HIGH),
            "activity_metric_domain": "D_activity_proxy",
            "degenerate_eps": float(ACTIVITY_DEGENERATE_EPS),
            "degenerate_rule": "abs(q_high - q_low) <= degenerate_eps",
            "degenerate_fallback_policy_id": DEFAULT_DEGENERATE_FALLBACK_POLICY_ID,
            "bucket_labels": ["low", "mid", "high"],
            "calibration_status": "calibrated",
        },
        "directionality_materiality": {
            "family_policy_id": DIRECTIONALITY_POLICY_ID,
            "primary_metrics": ["ReturnProb", "SparkRate", "ReturnTime"],
            "effect_rule": "requires perturb-and-return artifacts; emit insufficient until calibrated",
            "effect_size_threshold_abs": None,
            "bootstrap_ci_non_overlap_required": True,
            "verdict_before_calibration": "insufficient",
            "calibration_status": "insufficient",
            "insufficient_reason": "missing perturb-and-return calibration tranche artifacts in Section-2B packet",
        },
        "tension_buildup_detection": {
            "family_policy_id": TENSION_POLICY_ID,
            "rule": "requires pre-switch vs matched non-switch baseline comparison",
            "spike_sigma_threshold": None,
            "verdict_before_calibration": "insufficient",
            "calibration_status": "insufficient",
            "insufficient_reason": "missing pre-switch tension calibration tranche artifacts in Section-2B packet",
        },
        "low_support_cluster_handling": {
            "family_policy_id": LOW_SUPPORT_POLICY_ID,
            "min_cluster_support": int(min_cluster_support),
            "rule": "cluster_size < min_cluster_support => insufficient_data for stratification/reporting",
            "calibration_status": "calibrated",
        },
        "model_generalization_thresholds": {
            "family_policy_id": MODEL_GENERALIZATION_POLICY_ID,
            "rule": "requires predictive outputs with LOO metrics; otherwise non-promoting default",
            "model_generalization_ok_before_calibration": "insufficient",
            "calibration_status": "insufficient",
            "insufficient_reason": "missing predictive calibration tranche artifacts in Section-2B packet",
        },
    }

    bundle_payload: dict[str, Any] = {
        "schema_id": BUNDLE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2B frozen threshold policy bundle"),
        "threshold_policy_id": str(threshold_policy_id),
        "threshold_policy_frozen": True,
        "threshold_policy_scope": "paper20_explore_only_sections3_to_7",
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "source_artifacts": {
            "feature_manifest_path": str(feature_manifest_path),
            "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
            "gic_assignments_path": str(assignments_path),
            "gic_assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
            "gic_stability_summary_path": str(stability_path),
            "gic_stability_summary_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
            "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        },
        "pre_calibration_safe_defaults": {
            "directionality_confirmed": "insufficient",
            "model_generalization_ok": "insufficient",
            "boundary_sensitive": "insufficient",
        },
        "post_freeze_mutation_rule": {
            "require_threshold_policy_id_bump_on_threshold_change": True,
            "require_20d_trace_entry_on_policy_bump": True,
            "trace_target": "experiments/papers/20D-Phenomenology-Basins-ExperimentationLog.md",
        },
        "threshold_families": threshold_families,
    }
    bundle_payload["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(bundle_payload)}"

    report_payload: dict[str, Any] = {
        "schema_id": REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2B threshold calibration report"),
        "threshold_policy_id": str(threshold_policy_id),
        "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        "tranche_row_count": int(tranche_payload["tranche_row_count"]),
        "calibration_inputs": {
            "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
            "gic_assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
            "gic_stability_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
        },
        "empirical_observations": {
            "cluster_sizes": cluster_sizes,
            "eligible_cluster_sizes": eligible_cluster_sizes,
            "activity_stats_by_landscape": activity_stats,
            "history_stats_by_landscape": history_stats,
            "history_metric_eps_domain_note": (
                "history_metric_validity_eps is evaluated in basin_geom_accum_tail200_norm units "
                "(per-step normalized abs(log10-detg) accumulation)."
            ),
        },
        "selected_thresholds": threshold_families,
        "insufficient_families": [
            {"family": key, "reason": value.get("insufficient_reason")}
            for key, value in threshold_families.items()
            if str(value.get("calibration_status")) == "insufficient"
        ],
    }
    report_payload["calibration_report_hash_sha256"] = f"sha256:{_canonical_hash(report_payload)}"

    return tranche_payload, report_payload, bundle_payload


def _return_rows(perturb_return_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows_any = perturb_return_payload.get("records")
    if not isinstance(rows_any, list) or not rows_any:
        raise ValueError("perturb_return_metrics payload missing records")
    rows: list[dict[str, Any]] = []
    for idx, row_any in enumerate(rows_any):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"perturb_return_metrics.records[{idx}] must be an object")
        row = dict(row_any)
        lane = str(row.get("lane") or "").strip()
        eps = str(row.get("epsilon_label") or "").strip()
        if lane not in {"RB_on", "RB_off"}:
            raise ValueError(f"perturb_return_metrics.records[{idx}] has invalid lane={lane!r}")
        if not eps:
            raise ValueError(f"perturb_return_metrics.records[{idx}] missing epsilon_label")
        row["return_distance_l1"] = _as_finite_float(
            row.get("return_distance_l1"), label=f"perturb_return_metrics.records[{idx}].return_distance_l1"
        )
        rows.append(row)
    return rows


def _normalize_delta_type(value: Any) -> str:
    text = str(value or "").strip()
    if text == "delta_grad_aligned":
        text = "delta_proxy_aligned"
    return text


def _result_rows(perturb_results_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    rows_any = perturb_results_payload.get("records")
    if not isinstance(rows_any, list) or not rows_any:
        raise ValueError("perturb_results payload missing records")
    rows: list[dict[str, Any]] = []
    for idx, row_any in enumerate(rows_any):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"perturb_results.records[{idx}] must be an object")
        row = dict(row_any)
        run_id = str(row.get("run_id") or "").strip()
        if not run_id:
            raise ValueError(f"perturb_results.records[{idx}] missing run_id")
        row["run_id"] = run_id
        row["delta_type"] = _normalize_delta_type(row.get("delta_type"))
        rows.append(row)
    return rows


def _directionality_rows(directionality_tables_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    if str(directionality_tables_payload.get("schema_id") or "") != DIRECTIONALITY_TABLES_SCHEMA_ID:
        raise ValueError(f"directionality tables payload must have schema_id={DIRECTIONALITY_TABLES_SCHEMA_ID!r}")
    rows_any = directionality_tables_payload.get("records")
    if not isinstance(rows_any, list) or not rows_any:
        raise ValueError("directionality tables payload missing records")
    rows: list[dict[str, Any]] = []
    for idx, row_any in enumerate(rows_any):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"directionality_tables.records[{idx}] must be an object")
        row = dict(row_any)
        landscape_id = str(row.get("landscape_id") or "").strip()
        gic_id = str(row.get("gic_id") or "").strip()
        if not landscape_id or not gic_id:
            raise ValueError(f"directionality_tables.records[{idx}] missing landscape_id/gic_id")
        row["landscape_id"] = landscape_id
        row["gic_id"] = gic_id
        rows.append(row)
    return rows


def _delta_table_eps_map(row: Mapping[str, Any], *, delta_type: str) -> dict[str, dict[str, Any]]:
    tables_any = row.get("delta_type_tables")
    tables = tables_any if isinstance(tables_any, Mapping) else {}
    items_any = tables.get(delta_type)
    items = items_any if isinstance(items_any, list) else []
    out: dict[str, dict[str, Any]] = {}
    for idx, cell_any in enumerate(items):
        if not isinstance(cell_any, Mapping):
            raise ValueError(f"delta_type_tables[{delta_type}][{idx}] must be an object")
        cell = dict(cell_any)
        eps = str(cell.get("epsilon_label") or "").strip()
        if not eps:
            raise ValueError(f"delta_type_tables[{delta_type}][{idx}] missing epsilon_label")
        cell["rb_on_mean_return_distance_l1"] = _as_finite_float(
            cell.get("rb_on_mean_return_distance_l1"),
            label=f"delta_type_tables[{delta_type}][{idx}].rb_on_mean_return_distance_l1",
        )
        cell["rb_off_mean_return_distance_l1"] = _as_finite_float(
            cell.get("rb_off_mean_return_distance_l1"),
            label=f"delta_type_tables[{delta_type}][{idx}].rb_off_mean_return_distance_l1",
        )
        cell["sample_count_rb_on"] = int(cell.get("sample_count_rb_on") or 0)
        cell["sample_count_rb_off"] = int(cell.get("sample_count_rb_off") or 0)
        out[eps] = cell
    return out


def _lane_eps_stats(rows: Sequence[Mapping[str, Any]]) -> tuple[list[dict[str, Any]], list[float], list[float]]:
    by_eps_lane: dict[tuple[str, str], list[float]] = {}
    for row in rows:
        key = (str(row.get("epsilon_label")), str(row.get("lane")))
        by_eps_lane.setdefault(key, []).append(float(row["return_distance_l1"]))

    eps_labels = sorted({str(row.get("epsilon_label")) for row in rows})
    per_eps: list[dict[str, Any]] = []
    rb_off_all: list[float] = []
    contrast_abs_all: list[float] = []
    for eps in eps_labels:
        vals_on = sorted(float(v) for v in by_eps_lane.get((eps, "RB_on"), []))
        vals_off = sorted(float(v) for v in by_eps_lane.get((eps, "RB_off"), []))
        rb_off_all.extend(vals_off)
        mean_on = float(sum(vals_on) / len(vals_on)) if vals_on else None
        mean_off = float(sum(vals_off) / len(vals_off)) if vals_off else None
        contrast = float(mean_on - mean_off) if mean_on is not None and mean_off is not None else None
        if contrast is not None:
            contrast_abs_all.append(abs(contrast))
        per_eps.append(
            {
                "epsilon_label": eps,
                "sample_count_rb_on": len(vals_on),
                "sample_count_rb_off": len(vals_off),
                "rb_on_mean_return_distance_l1": mean_on,
                "rb_off_mean_return_distance_l1": mean_off,
                "rb_contrast_on_minus_off": contrast,
                "rb_contrast_abs": abs(contrast) if contrast is not None else None,
            }
        )
    if not rb_off_all:
        raise ValueError("Boundary calibration requires RB_off return_distance_l1 samples")
    if not contrast_abs_all:
        raise ValueError("Boundary calibration requires at least one epsilon with RB_on and RB_off samples")
    return per_eps, rb_off_all, contrast_abs_all


def build_boundary_sensitivity_bump_artifacts(
    *,
    previous_bundle_payload: Mapping[str, Any],
    perturb_results_payload: Mapping[str, Any],
    perturb_return_payload: Mapping[str, Any],
    perturb_results_path: Path,
    perturb_return_path: Path,
    previous_bundle_path: Path,
    threshold_policy_id: str,
    tranche_policy_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(previous_bundle_payload)
    prev_policy_id = str(previous_bundle_payload.get("threshold_policy_id") or "")
    next_policy_id = str(threshold_policy_id)
    if next_policy_id == prev_policy_id:
        raise ValueError(
            "Boundary-sensitivity bump requires threshold_policy_id bump: "
            f"previous={prev_policy_id!r} candidate={next_policy_id!r}"
        )

    if str(perturb_results_payload.get("schema_id") or "") != PERTURB_RESULTS_SCHEMA_ID:
        raise ValueError(f"perturb_results payload must have schema_id={PERTURB_RESULTS_SCHEMA_ID!r}")
    run_count = int(perturb_results_payload.get("run_count") or 0)
    if run_count <= 0:
        raise ValueError("perturb_results payload has no runs; cannot calibrate boundary_sensitivity")

    rows = _return_rows(perturb_return_payload)
    per_eps_stats, rb_off_all, contrast_abs_all = _lane_eps_stats(rows)

    rb_off_p90 = _nearest_rank_quantile(rb_off_all, 0.90)
    contrast_abs_p75 = _nearest_rank_quantile(contrast_abs_all, 0.75)
    min_samples_per_lane_per_epsilon = min(
        min(int(item["sample_count_rb_on"]), int(item["sample_count_rb_off"])) for item in per_eps_stats
    )

    previous_families = previous_bundle_payload.get("threshold_families")
    if not isinstance(previous_families, Mapping):
        raise ValueError("previous threshold bundle missing threshold_families")

    threshold_families = dict(previous_families)
    threshold_families["boundary_sensitivity"] = {
        "family_policy_id": BOUNDARY_SENSITIVITY_POLICY_ID,
        "calibration_status": "calibrated",
        "calibration_source": "S40 delta_random perturb tranche",
        "input_schema_ids": [PERTURB_RESULTS_SCHEMA_ID, PERTURB_RETURN_SCHEMA_ID],
        "metric_id": "return_distance_l1",
        "quantile_method": QUANTILE_METHOD,
        "rb_off_reference_quantile": 0.90,
        "rb_contrast_reference_quantile": 0.75,
        "rb_off_return_distance_threshold": float(rb_off_p90),
        "rb_contrast_abs_threshold": float(contrast_abs_p75),
        "min_samples_per_lane_per_epsilon": int(min_samples_per_lane_per_epsilon),
        "verdict_rule": (
            "boundary_sensitive=true when abs(rb_contrast_on_minus_off) >= rb_contrast_abs_threshold "
            "and lane sample counts satisfy min_samples_per_lane_per_epsilon; otherwise false or insufficient."
        ),
        "insufficient_rule": (
            "if sample support per epsilon/lane falls below min_samples_per_lane_per_epsilon "
            "then boundary_sensitive=insufficient"
        ),
    }

    pre_defaults_any = previous_bundle_payload.get("pre_calibration_safe_defaults")
    pre_defaults = dict(pre_defaults_any) if isinstance(pre_defaults_any, Mapping) else {}
    pre_defaults["boundary_sensitive"] = "insufficient"

    source_artifacts_any = previous_bundle_payload.get("source_artifacts")
    source_artifacts = dict(source_artifacts_any) if isinstance(source_artifacts_any, Mapping) else {}
    source_artifacts["previous_threshold_bundle_path"] = str(previous_bundle_path)
    source_artifacts["previous_threshold_bundle_hash_sha256"] = f"sha256:{_sha256_path(previous_bundle_path)}"
    source_artifacts["boundary_calibration_perturb_results_path"] = str(perturb_results_path)
    source_artifacts["boundary_calibration_perturb_results_hash_sha256"] = f"sha256:{_sha256_path(perturb_results_path)}"
    source_artifacts["boundary_calibration_perturb_return_metrics_path"] = str(perturb_return_path)
    source_artifacts["boundary_calibration_perturb_return_metrics_hash_sha256"] = f"sha256:{_sha256_path(perturb_return_path)}"

    bundle_payload: dict[str, Any] = {
        "schema_id": BUNDLE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B threshold policy bump for boundary sensitivity"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_policy_frozen": True,
        "threshold_policy_scope": str(previous_bundle_payload.get("threshold_policy_scope") or "paper20_explore_only_sections3_to_7"),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "source_artifacts": source_artifacts,
        "pre_calibration_safe_defaults": pre_defaults,
        "post_freeze_mutation_rule": dict(previous_bundle_payload.get("post_freeze_mutation_rule") or {}),
        "threshold_families": threshold_families,
    }
    bundle_payload["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(bundle_payload)}"

    guardrails.assert_threshold_bundle_mutation_requires_bump(previous_bundle_payload, bundle_payload)

    tranche_payload: dict[str, Any] = {
        "schema_id": BOUNDARY_TRANCHE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-2B boundary sensitivity calibration tranche"),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "next_threshold_policy_id": next_policy_id,
        "perturb_results_path": str(perturb_results_path),
        "perturb_results_hash_sha256": f"sha256:{_sha256_path(perturb_results_path)}",
        "perturb_return_metrics_path": str(perturb_return_path),
        "perturb_return_metrics_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
        "return_record_count": len(rows),
        "perturb_run_count": run_count,
        "delta_types_present": sorted(
            {
                str(row.get("delta_type") or "")
                for row in rows
                if str(row.get("delta_type") or "").strip()
            }
        ),
        "epsilon_labels_present": sorted({str(row.get("epsilon_label")) for row in rows}),
        "per_epsilon_lane_stats": per_eps_stats,
    }
    tranche_payload["tranche_hash_sha256"] = f"sha256:{_canonical_hash({'per_epsilon_lane_stats': per_eps_stats})}"

    report_payload: dict[str, Any] = {
        "schema_id": BOUNDARY_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B boundary sensitivity calibration report"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "selected_threshold_family_key": "boundary_sensitivity",
        "selected_thresholds": dict(threshold_families["boundary_sensitivity"]),
        "empirical_observations": {
            "per_epsilon_lane_stats": per_eps_stats,
            "rb_off_return_distance_p90": float(rb_off_p90),
            "rb_contrast_abs_p75": float(contrast_abs_p75),
            "min_samples_per_lane_per_epsilon": int(min_samples_per_lane_per_epsilon),
        },
        "calibration_inputs": {
            "previous_threshold_bundle_hash_sha256": f"sha256:{_sha256_path(previous_bundle_path)}",
            "perturb_results_hash_sha256": f"sha256:{_sha256_path(perturb_results_path)}",
            "perturb_return_metrics_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
            "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        },
        "section11_checks": {
            "threshold_policy_bump_required_hard_check_pass": next_policy_id != prev_policy_id,
            "threshold_bundle_mutation_guard_hard_check_pass": True,
            "boundary_family_calibrated_hard_check_pass": str(
                threshold_families["boundary_sensitivity"]["calibration_status"]
            )
            == "calibrated",
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "single_delta_type_calibration": "warn",
            "forward_replay_determinism_insufficient": "warn",
            "narrative_overreach": "ok",
        },
    }
    report_payload["calibration_report_hash_sha256"] = f"sha256:{_canonical_hash(report_payload)}"
    return tranche_payload, report_payload, bundle_payload


def build_directionality_materiality_bump_artifacts(
    *,
    previous_bundle_payload: Mapping[str, Any],
    perturb_results_payload: Mapping[str, Any],
    perturb_return_payload: Mapping[str, Any],
    perturb_results_path: Path,
    perturb_return_path: Path,
    previous_bundle_path: Path,
    threshold_policy_id: str,
    tranche_policy_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(previous_bundle_payload)
    prev_policy_id = str(previous_bundle_payload.get("threshold_policy_id") or "")
    next_policy_id = str(threshold_policy_id)
    if next_policy_id == prev_policy_id:
        raise ValueError(
            "Directionality-materiality bump requires threshold_policy_id bump: "
            f"previous={prev_policy_id!r} candidate={next_policy_id!r}"
        )

    if str(perturb_results_payload.get("schema_id") or "") != PERTURB_RESULTS_SCHEMA_ID:
        raise ValueError(f"perturb_results payload must have schema_id={PERTURB_RESULTS_SCHEMA_ID!r}")
    if str(perturb_return_payload.get("schema_id") or "") != PERTURB_RETURN_SCHEMA_ID:
        raise ValueError(f"perturb_return_metrics payload must have schema_id={PERTURB_RETURN_SCHEMA_ID!r}")

    result_rows = _result_rows(perturb_results_payload)
    return_rows = _return_rows(perturb_return_payload)
    run_count = int(perturb_results_payload.get("run_count") or len(result_rows))
    if run_count <= 0:
        raise ValueError("perturb_results payload has no runs; cannot calibrate directionality_materiality")

    previous_families = previous_bundle_payload.get("threshold_families")
    if not isinstance(previous_families, Mapping):
        raise ValueError("previous threshold bundle missing threshold_families")
    previous_directionality = previous_families.get("directionality_materiality")
    previous_directionality = previous_directionality if isinstance(previous_directionality, Mapping) else {}

    required_delta_types = [
        _normalize_delta_type(item) for item in (previous_directionality.get("required_delta_types") or DEFAULT_REQUIRED_DELTA_TYPES)
    ]
    required_delta_types = sorted({item for item in required_delta_types if item})
    if not required_delta_types:
        raise ValueError("Directionality calibration requires non-empty required_delta_types")
    if "delta_random" not in required_delta_types or "delta_proxy_aligned" not in required_delta_types:
        raise ValueError("Directionality calibration requires both delta_random and delta_proxy_aligned in required_delta_types")

    run_to_result = {str(row["run_id"]): row for row in result_rows}
    for row in return_rows:
        run_id = str(row.get("run_id") or "")
        if run_id not in run_to_result:
            raise ValueError(f"perturb_return_metrics run_id missing in perturb_results: {run_id!r}")
        row["delta_type"] = _normalize_delta_type(row.get("delta_type") or run_to_result[run_id].get("delta_type"))
        if not str(row["delta_type"]).strip():
            raise ValueError(f"perturb_return_metrics row missing delta_type for run_id={run_id!r}")

    delta_types_present = sorted(
        {
            _normalize_delta_type(row.get("delta_type"))
            for row in return_rows
            if _normalize_delta_type(row.get("delta_type"))
        }
    )
    missing_required = [dtype for dtype in required_delta_types if dtype not in delta_types_present]
    if missing_required:
        raise ValueError(f"Directionality calibration requires both delta families; missing={missing_required}")

    by_eps_lane_delta: dict[tuple[str, str, str], list[float]] = {}
    for row in return_rows:
        eps = str(row.get("epsilon_label") or "")
        lane = str(row.get("lane") or "")
        delta_type = str(row.get("delta_type") or "")
        key = (eps, lane, delta_type)
        by_eps_lane_delta.setdefault(key, []).append(float(row["return_distance_l1"]))

    eps_labels = sorted({str(row.get("epsilon_label") or "") for row in return_rows if str(row.get("epsilon_label") or "")})
    per_eps_lane_delta_stats: list[dict[str, Any]] = []
    per_eps_delta_delta_stats: list[dict[str, Any]] = []
    abs_delta_delta_values: list[float] = []
    min_samples_per_lane_per_epsilon_per_delta = 10**9

    for eps in eps_labels:
        lane_delta_effect: dict[str, float] = {}
        for lane in ("RB_on", "RB_off"):
            means: dict[str, float] = {}
            for delta_type in required_delta_types:
                values = sorted(by_eps_lane_delta.get((eps, lane, delta_type), []))
                if not values:
                    raise ValueError(
                        "Directionality calibration missing support for "
                        f"(epsilon={eps!r}, lane={lane!r}, delta_type={delta_type!r})"
                    )
                means[delta_type] = float(sum(values) / len(values))
                min_samples_per_lane_per_epsilon_per_delta = min(
                    min_samples_per_lane_per_epsilon_per_delta, int(len(values))
                )
                per_eps_lane_delta_stats.append(
                    {
                        "epsilon_label": eps,
                        "lane": lane,
                        "delta_type": delta_type,
                        "sample_count": int(len(values)),
                        "mean_return_distance_l1": float(means[delta_type]),
                    }
                )
            lane_delta_effect[lane] = float(means["delta_proxy_aligned"] - means["delta_random"])
        delta_delta = float(lane_delta_effect["RB_on"] - lane_delta_effect["RB_off"])
        abs_delta_delta = abs(delta_delta)
        abs_delta_delta_values.append(abs_delta_delta)
        per_eps_delta_delta_stats.append(
            {
                "epsilon_label": eps,
                "delta_effect_rb_on": float(lane_delta_effect["RB_on"]),
                "delta_effect_rb_off": float(lane_delta_effect["RB_off"]),
                "delta_delta_on_minus_off": float(delta_delta),
                "abs_delta_delta_on_minus_off": float(abs_delta_delta),
            }
        )

    if min_samples_per_lane_per_epsilon_per_delta == 10**9:
        raise ValueError("Directionality calibration did not compute any lane/epsilon/delta support stats")
    effect_size_threshold_abs = _nearest_rank_quantile(abs_delta_delta_values, DEFAULT_DIRECTIONALITY_EFFECT_REFERENCE_QUANTILE)

    return_run_ids = {str(item.get("run_id") or "") for item in return_rows}
    proxy_runs = [
        row
        for row in result_rows
        if str(row.get("run_id") or "") in return_run_ids
        and _normalize_delta_type(row.get("delta_type")) == "delta_proxy_aligned"
    ]
    if not proxy_runs:
        raise ValueError("Directionality calibration requires proxy-aligned result rows for integrity checks")

    proxy_norm_values = []
    proxy_hashes = set()
    proxy_bases = set()
    proxy_notes = set()
    for row in proxy_runs:
        norm = row.get("proxy_vector_norm")
        if isinstance(norm, (int, float)) and math.isfinite(float(norm)) and float(norm) > 0.0:
            proxy_norm_values.append(float(norm))
        h = str(row.get("proxy_vector_hash_sha256") or "").strip()
        if h:
            proxy_hashes.add(h)
        basis = str(row.get("delta_proxy_alignment_basis") or "").strip()
        if basis:
            proxy_bases.add(basis)
        note = str(row.get("proxy_alignment_note") or "").strip()
        if note:
            proxy_notes.add(note)
    if not proxy_norm_values or not proxy_hashes or not proxy_bases:
        raise ValueError("Directionality calibration requires proxy integrity payload (norm/hash/basis) in perturb_results")

    threshold_families = dict(previous_families)
    threshold_families["directionality_materiality"] = {
        "family_policy_id": DIRECTIONALITY_POLICY_ID,
        "calibration_status": "calibrated",
        "calibration_source": "S44 dual-delta perturb tranche",
        "input_schema_ids": [PERTURB_RESULTS_SCHEMA_ID, PERTURB_RETURN_SCHEMA_ID],
        "required_delta_types": required_delta_types,
        "metric_id": "return_distance_l1",
        "quantile_method": QUANTILE_METHOD,
        "effect_axis": "abs(delta_delta_on_minus_off)",
        "delta_effect_definition": "delta_proxy_aligned_minus_delta_random within lane/epsilon",
        "interaction_definition": "delta_effect(RB_on) - delta_effect(RB_off)",
        "effect_reference_quantile": float(DEFAULT_DIRECTIONALITY_EFFECT_REFERENCE_QUANTILE),
        "effect_size_threshold_abs": float(effect_size_threshold_abs),
        "min_samples_per_lane_per_epsilon_per_delta": int(min_samples_per_lane_per_epsilon_per_delta),
        "primary_metrics": ["return_distance_l1"],
        "bootstrap_ci_non_overlap_required": False,
        "verdict_rule": (
            "directionality_confirmed=true when abs(delta_delta_on_minus_off) >= effect_size_threshold_abs "
            "and sample support meets min_samples_per_lane_per_epsilon_per_delta; otherwise false."
        ),
        "insufficient_rule": (
            "if required delta family is missing or support per (lane, epsilon, delta_type) is below "
            "min_samples_per_lane_per_epsilon_per_delta then directionality_confirmed=insufficient"
        ),
    }

    pre_defaults_any = previous_bundle_payload.get("pre_calibration_safe_defaults")
    pre_defaults = dict(pre_defaults_any) if isinstance(pre_defaults_any, Mapping) else {}
    pre_defaults["directionality_confirmed"] = "insufficient"

    source_artifacts_any = previous_bundle_payload.get("source_artifacts")
    source_artifacts = dict(source_artifacts_any) if isinstance(source_artifacts_any, Mapping) else {}
    source_artifacts["previous_threshold_bundle_path"] = str(previous_bundle_path)
    source_artifacts["previous_threshold_bundle_hash_sha256"] = f"sha256:{_sha256_path(previous_bundle_path)}"
    source_artifacts["directionality_calibration_perturb_results_path"] = str(perturb_results_path)
    source_artifacts["directionality_calibration_perturb_results_hash_sha256"] = f"sha256:{_sha256_path(perturb_results_path)}"
    source_artifacts["directionality_calibration_perturb_return_metrics_path"] = str(perturb_return_path)
    source_artifacts["directionality_calibration_perturb_return_metrics_hash_sha256"] = (
        f"sha256:{_sha256_path(perturb_return_path)}"
    )

    bundle_payload: dict[str, Any] = {
        "schema_id": BUNDLE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B threshold policy bump for directionality materiality"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_policy_frozen": True,
        "threshold_policy_scope": str(
            previous_bundle_payload.get("threshold_policy_scope") or "paper20_explore_only_sections3_to_7"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "source_artifacts": source_artifacts,
        "pre_calibration_safe_defaults": pre_defaults,
        "post_freeze_mutation_rule": dict(previous_bundle_payload.get("post_freeze_mutation_rule") or {}),
        "threshold_families": threshold_families,
    }
    bundle_payload["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(bundle_payload)}"

    guardrails.assert_threshold_bundle_mutation_requires_bump(previous_bundle_payload, bundle_payload)

    proxy_norm_values_sorted = sorted(proxy_norm_values)
    proxy_integrity_summary = {
        "proxy_run_count": len(proxy_runs),
        "proxy_vector_norm_p10": float(_nearest_rank_quantile(proxy_norm_values_sorted, 0.10)),
        "proxy_vector_norm_p50": float(_nearest_rank_quantile(proxy_norm_values_sorted, 0.50)),
        "proxy_vector_norm_p90": float(_nearest_rank_quantile(proxy_norm_values_sorted, 0.90)),
        "proxy_vector_hash_count": len(proxy_hashes),
        "proxy_vector_hash_examples": sorted(proxy_hashes)[:5],
        "proxy_alignment_basis_values": sorted(proxy_bases),
        "proxy_alignment_note_values": sorted(proxy_notes),
    }

    tranche_payload: dict[str, Any] = {
        "schema_id": DIR_TRANCHE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B directionality materiality calibration tranche"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "next_threshold_policy_id": next_policy_id,
        "perturb_results_path": str(perturb_results_path),
        "perturb_results_hash_sha256": f"sha256:{_sha256_path(perturb_results_path)}",
        "perturb_return_metrics_path": str(perturb_return_path),
        "perturb_return_metrics_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
        "perturb_run_count": int(run_count),
        "return_record_count": len(return_rows),
        "required_delta_types": required_delta_types,
        "delta_types_present": delta_types_present,
        "epsilon_labels_present": eps_labels,
        "min_samples_per_lane_per_epsilon_per_delta": int(min_samples_per_lane_per_epsilon_per_delta),
        "effect_reference_quantile": float(DEFAULT_DIRECTIONALITY_EFFECT_REFERENCE_QUANTILE),
        "effect_size_threshold_abs": float(effect_size_threshold_abs),
        "per_epsilon_lane_delta_stats": per_eps_lane_delta_stats,
        "per_epsilon_delta_delta_stats": per_eps_delta_delta_stats,
        "proxy_integrity_summary": proxy_integrity_summary,
    }
    tranche_payload["tranche_hash_sha256"] = f"sha256:{_canonical_hash({'per_epsilon_delta_delta_stats': per_eps_delta_delta_stats, 'proxy_integrity_summary': proxy_integrity_summary})}"

    report_payload: dict[str, Any] = {
        "schema_id": DIR_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B directionality materiality calibration report"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "selected_threshold_family_key": "directionality_materiality",
        "selected_thresholds": dict(threshold_families["directionality_materiality"]),
        "empirical_observations": {
            "per_epsilon_lane_delta_stats": per_eps_lane_delta_stats,
            "per_epsilon_delta_delta_stats": per_eps_delta_delta_stats,
            "effect_size_threshold_abs": float(effect_size_threshold_abs),
            "effect_reference_quantile": float(DEFAULT_DIRECTIONALITY_EFFECT_REFERENCE_QUANTILE),
            "min_samples_per_lane_per_epsilon_per_delta": int(min_samples_per_lane_per_epsilon_per_delta),
            "proxy_integrity_summary": proxy_integrity_summary,
        },
        "calibration_inputs": {
            "previous_threshold_bundle_hash_sha256": f"sha256:{_sha256_path(previous_bundle_path)}",
            "perturb_results_hash_sha256": f"sha256:{_sha256_path(perturb_results_path)}",
            "perturb_return_metrics_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
            "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        },
        "section11_checks": {
            "threshold_policy_bump_required_hard_check_pass": next_policy_id != prev_policy_id,
            "threshold_bundle_mutation_guard_hard_check_pass": True,
            "dual_delta_presence_hard_check_pass": all(dtype in delta_types_present for dtype in required_delta_types),
            "proxy_integrity_payload_hard_check_pass": bool(proxy_hashes and proxy_bases and proxy_norm_values),
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "forward_replay_determinism_insufficient": "warn",
            "single_landscape_gic_tranche": "warn",
            "narrative_overreach": "ok",
        },
    }
    report_payload["calibration_report_hash_sha256"] = f"sha256:{_canonical_hash(report_payload)}"
    return tranche_payload, report_payload, bundle_payload


def build_stability_gain_bump_artifacts(
    *,
    previous_bundle_payload: Mapping[str, Any],
    directionality_tables_payload: Mapping[str, Any],
    previous_bundle_path: Path,
    directionality_tables_path: Path,
    threshold_policy_id: str,
    tranche_policy_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(previous_bundle_payload)
    prev_policy_id = str(previous_bundle_payload.get("threshold_policy_id") or "")
    next_policy_id = str(threshold_policy_id)
    if next_policy_id == prev_policy_id:
        raise ValueError(
            "Stability-gain bump requires threshold_policy_id bump: "
            f"previous={prev_policy_id!r} candidate={next_policy_id!r}"
        )

    rows = _directionality_rows(directionality_tables_payload)
    previous_families = previous_bundle_payload.get("threshold_families")
    if not isinstance(previous_families, Mapping):
        raise ValueError("previous threshold bundle missing threshold_families")
    directionality_family_any = previous_families.get("directionality_materiality")
    directionality_family = directionality_family_any if isinstance(directionality_family_any, Mapping) else {}
    required_delta_types = [
        _normalize_delta_type(item)
        for item in (directionality_family.get("required_delta_types") or DEFAULT_REQUIRED_DELTA_TYPES)
    ]
    required_delta_types = sorted({item for item in required_delta_types if item})
    if not required_delta_types:
        raise ValueError("Stability-gain calibration requires non-empty required_delta_types")
    min_samples_per_lane_per_cell = int(directionality_family.get("min_samples_per_lane_per_epsilon_per_delta") or 1)
    min_cells_required = 1

    per_gic_rows: list[dict[str, Any]] = []
    global_gain_values: list[float] = []
    for row in rows:
        row_key = {"landscape_id": str(row["landscape_id"]), "gic_id": str(row["gic_id"])}
        directionality_computable = bool(row.get("directionality_computable"))
        delta_tables = row.get("delta_type_tables")
        delta_tables = delta_tables if isinstance(delta_tables, Mapping) else {}
        if not directionality_computable:
            per_gic_rows.append(
                {
                    **row_key,
                    "status": "insufficient",
                    "insufficient_reason": "directionality_tables_not_computable_for_gic",
                    "required_delta_types": required_delta_types,
                    "n_eligible_cells": 0,
                    "n_missing_cells": 0,
                    "stability_gain_over_eps_median": None,
                    "stability_gain_over_eps_mean": None,
                    "stability_gain_cells": [],
                }
            )
            continue
        if not all(dtype in delta_tables for dtype in required_delta_types):
            per_gic_rows.append(
                {
                    **row_key,
                    "status": "insufficient",
                    "insufficient_reason": "missing_required_delta_type_tables",
                    "required_delta_types": required_delta_types,
                    "n_eligible_cells": 0,
                    "n_missing_cells": 0,
                    "stability_gain_over_eps_median": None,
                    "stability_gain_over_eps_mean": None,
                    "stability_gain_cells": [],
                }
            )
            continue

        by_delta_eps: dict[str, dict[str, dict[str, Any]]] = {
            dtype: _delta_table_eps_map(row, delta_type=dtype) for dtype in required_delta_types
        }
        shared_eps = sorted(set.intersection(*(set(v.keys()) for v in by_delta_eps.values())))
        cell_rows: list[dict[str, Any]] = []
        missing_cells = 0
        for eps in shared_eps:
            cell_gains: dict[str, float] = {}
            support_ok = True
            for delta_type in required_delta_types:
                cell = by_delta_eps[delta_type][eps]
                sample_floor = min(int(cell["sample_count_rb_on"]), int(cell["sample_count_rb_off"]))
                if sample_floor < int(min_samples_per_lane_per_cell):
                    support_ok = False
                    break
                rb_gain = float(cell["rb_off_mean_return_distance_l1"] - cell["rb_on_mean_return_distance_l1"])
                cell_gains[delta_type] = rb_gain
            if not support_ok:
                missing_cells += 1
                continue
            gain_values = [float(cell_gains[dtype]) for dtype in required_delta_types]
            gain_mean = float(sum(gain_values) / len(gain_values))
            cell_rows.append(
                {
                    "epsilon_label": eps,
                    "stability_gain_by_delta_type": cell_gains,
                    "stability_gain_cell_mean": gain_mean,
                    "stability_gain_sign_convention": "positive = RB_on improvement (lower return_distance_l1)",
                }
            )
            global_gain_values.append(gain_mean)

        if len(cell_rows) < int(min_cells_required):
            per_gic_rows.append(
                {
                    **row_key,
                    "status": "insufficient",
                    "insufficient_reason": "insufficient_delta_epsilon_cells_for_stability_gain",
                    "required_delta_types": required_delta_types,
                    "n_eligible_cells": len(cell_rows),
                    "n_missing_cells": missing_cells,
                    "stability_gain_over_eps_median": None,
                    "stability_gain_over_eps_mean": None,
                    "stability_gain_cells": cell_rows,
                }
            )
            continue

        gain_means = sorted(float(item["stability_gain_cell_mean"]) for item in cell_rows)
        gain_median = float(_nearest_rank_quantile(gain_means, 0.50))
        gain_mean = float(sum(gain_means) / len(gain_means))
        per_gic_rows.append(
            {
                **row_key,
                "status": "computed",
                "insufficient_reason": None,
                "required_delta_types": required_delta_types,
                "n_eligible_cells": len(cell_rows),
                "n_missing_cells": missing_cells,
                "stability_gain_over_eps_median": gain_median,
                "stability_gain_over_eps_mean": gain_mean,
                "stability_gain_cells": cell_rows,
            }
        )

    computed_rows = [row for row in per_gic_rows if str(row.get("status") or "") == "computed"]
    if not computed_rows:
        raise ValueError("Stability-gain calibration requires at least one computed GIC row from directionality tables")
    effect_abs_p75 = float(_nearest_rank_quantile([abs(v) for v in global_gain_values], 0.75))

    threshold_families = dict(previous_families)
    threshold_families["stability_gain_policy"] = {
        "family_policy_id": STABILITY_GAIN_POLICY_ID,
        "calibration_status": "calibrated",
        "calibration_source": "S48 dual-delta directionality tables",
        "input_schema_ids": [DIRECTIONALITY_TABLES_SCHEMA_ID],
        "metric_id": "return_distance_l1",
        "required_delta_types": required_delta_types,
        "rb_gain_formula": "rb_off_mean_return_distance_l1 - rb_on_mean_return_distance_l1",
        "sign_convention": "positive = RB_on improvement (lower return_distance_l1)",
        "aggregation_over_delta_within_epsilon": "mean",
        "aggregation_over_epsilon": "median",
        "min_samples_per_lane_per_cell": int(min_samples_per_lane_per_cell),
        "min_cells_required": int(min_cells_required),
        "sci_cost_below_noise_behavior": "compute_with_flag",
        "reference_effect_abs_p75": float(effect_abs_p75),
        "status_rule": "computed when required delta cells satisfy support; otherwise insufficient",
    }

    pre_defaults_any = previous_bundle_payload.get("pre_calibration_safe_defaults")
    pre_defaults = dict(pre_defaults_any) if isinstance(pre_defaults_any, Mapping) else {}

    source_artifacts_any = previous_bundle_payload.get("source_artifacts")
    source_artifacts = dict(source_artifacts_any) if isinstance(source_artifacts_any, Mapping) else {}
    source_artifacts["previous_threshold_bundle_path"] = str(previous_bundle_path)
    source_artifacts["previous_threshold_bundle_hash_sha256"] = f"sha256:{_sha256_path(previous_bundle_path)}"
    source_artifacts["stability_gain_calibration_directionality_tables_path"] = str(directionality_tables_path)
    source_artifacts["stability_gain_calibration_directionality_tables_hash_sha256"] = (
        f"sha256:{_sha256_path(directionality_tables_path)}"
    )

    bundle_payload: dict[str, Any] = {
        "schema_id": BUNDLE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B threshold policy bump for stability-gain policy"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_policy_frozen": True,
        "threshold_policy_scope": str(
            previous_bundle_payload.get("threshold_policy_scope") or "paper20_explore_only_sections3_to_7"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "source_artifacts": source_artifacts,
        "pre_calibration_safe_defaults": pre_defaults,
        "post_freeze_mutation_rule": dict(previous_bundle_payload.get("post_freeze_mutation_rule") or {}),
        "threshold_families": threshold_families,
    }
    bundle_payload["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(bundle_payload)}"

    guardrails.assert_threshold_bundle_mutation_requires_bump(previous_bundle_payload, bundle_payload)

    tranche_payload: dict[str, Any] = {
        "schema_id": STABILITY_GAIN_TRANCHE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B stability-gain calibration tranche"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "next_threshold_policy_id": next_policy_id,
        "directionality_tables_path": str(directionality_tables_path),
        "directionality_tables_hash_sha256": f"sha256:{_sha256_path(directionality_tables_path)}",
        "required_delta_types": required_delta_types,
        "min_samples_per_lane_per_cell": int(min_samples_per_lane_per_cell),
        "min_cells_required": int(min_cells_required),
        "record_count": len(per_gic_rows),
        "computed_record_count": len(computed_rows),
        "stability_gain_records": per_gic_rows,
    }
    tranche_payload["tranche_hash_sha256"] = f"sha256:{_canonical_hash({'stability_gain_records': per_gic_rows})}"

    report_payload: dict[str, Any] = {
        "schema_id": STABILITY_GAIN_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B stability-gain calibration report"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "selected_threshold_family_key": "stability_gain_policy",
        "selected_thresholds": dict(threshold_families["stability_gain_policy"]),
        "stability_gain_records": per_gic_rows,
        "computed_record_count": len(computed_rows),
        "calibration_inputs": {
            "previous_threshold_bundle_hash_sha256": f"sha256:{_sha256_path(previous_bundle_path)}",
            "directionality_tables_hash_sha256": f"sha256:{_sha256_path(directionality_tables_path)}",
            "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        },
        "section11_checks": {
            "threshold_policy_bump_required_hard_check_pass": next_policy_id != prev_policy_id,
            "threshold_bundle_mutation_guard_hard_check_pass": True,
            "stability_gain_family_calibrated_hard_check_pass": str(
                threshold_families["stability_gain_policy"]["calibration_status"]
            )
            == "calibrated",
            "computed_record_presence_hard_check_pass": len(computed_rows) > 0,
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "single_landscape_gic_tranche": "warn",
            "narrative_overreach": "ok",
        },
    }
    report_payload["calibration_report_hash_sha256"] = f"sha256:{_canonical_hash(report_payload)}"
    return tranche_payload, report_payload, bundle_payload


def build_noise_floor_classification_bump_artifacts(
    *,
    previous_bundle_payload: Mapping[str, Any],
    discovery_payload: Mapping[str, Any],
    previous_bundle_path: Path,
    discovery_path: Path,
    threshold_policy_id: str,
    tranche_policy_id: str,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(previous_bundle_payload)
    prev_policy_id = str(previous_bundle_payload.get("threshold_policy_id") or "")
    next_policy_id = str(threshold_policy_id)
    if next_policy_id == prev_policy_id:
        raise ValueError(
            "Noise-floor bump requires threshold_policy_id bump: "
            f"previous={prev_policy_id!r} candidate={next_policy_id!r}"
        )

    if str(discovery_payload.get("schema_id") or "") != DISCOVERY_SCHEMA_ID:
        raise ValueError(f"discovery payload must have schema_id={DISCOVERY_SCHEMA_ID!r}")

    selected_status = str(discovery_payload.get("selected_budget_proxy_status") or "")
    if selected_status != "selected":
        raise ValueError(
            "Noise-floor calibration requires selected budget proxy in discovery payload: "
            f"selected_budget_proxy_status={selected_status!r}"
        )
    selected_any = discovery_payload.get("selected_budget_proxy")
    if not isinstance(selected_any, Mapping):
        raise ValueError("discovery payload missing selected_budget_proxy object")
    selected = dict(selected_any)

    diag_any = discovery_payload.get("provisional_budget_proxy_diagnostics_rb_off")
    if not isinstance(diag_any, Mapping):
        raise ValueError("discovery payload missing provisional_budget_proxy_diagnostics_rb_off object")
    diag = dict(diag_any)
    if str(diag.get("status") or "") != "ok":
        raise ValueError(
            "Noise-floor calibration requires discovery diagnostics status=ok: "
            f"observed={diag.get('status')!r}"
        )

    global_band_abs = _as_positive_float(
        diag.get("p95_tail_volatility_per_run"),
        label="provisional_budget_proxy_diagnostics_rb_off.p95_tail_volatility_per_run",
    )
    rb_off_run_count = int(diag.get("rb_off_run_count") or 0)
    evaluated_run_count = int(diag.get("evaluated_run_count") or 0)
    if rb_off_run_count <= 0 or evaluated_run_count <= 0:
        raise ValueError("Noise-floor calibration requires positive rb_off/evaluated run counts")

    landscape_rows = diag.get("rb_off_landscape_diagnostics")
    if not isinstance(landscape_rows, list):
        raise ValueError("provisional_budget_proxy_diagnostics_rb_off.rb_off_landscape_diagnostics must be a list")
    landscape_band_map: dict[str, dict[str, Any]] = {}
    landscape_evaluated_counts: list[int] = []
    for idx, row_any in enumerate(landscape_rows):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"rb_off_landscape_diagnostics[{idx}] must be an object")
        row = dict(row_any)
        landscape_id = str(row.get("landscape_id") or "").strip()
        if not landscape_id:
            raise ValueError(f"rb_off_landscape_diagnostics[{idx}] missing landscape_id")
        band_abs = _as_positive_float(
            row.get("p95_tail_volatility_per_run"),
            label=f"rb_off_landscape_diagnostics[{idx}].p95_tail_volatility_per_run",
        )
        evaluated_count = int(row.get("evaluated_run_count") or 0)
        landscape_evaluated_counts.append(evaluated_count)
        landscape_band_map[landscape_id] = {
            "lower": float(-band_abs),
            "upper": float(band_abs),
            "band_abs": float(band_abs),
            "rb_off_evaluated_run_count": evaluated_count,
        }

    previous_families = previous_bundle_payload.get("threshold_families")
    if not isinstance(previous_families, Mapping):
        raise ValueError("previous threshold bundle missing threshold_families")

    threshold_families = dict(previous_families)
    threshold_families["noise_floor_classification"] = {
        "family_policy_id": NOISE_FLOOR_POLICY_ID,
        "calibration_status": "calibrated",
        "calibration_source": "S46 RB_off budget-proxy diagnostics tranche",
        "input_schema_ids": [DISCOVERY_SCHEMA_ID],
        "budget_proxy_name": str(selected.get("proxy_name") or ""),
        "budget_proxy_source_surface": str(selected.get("source_surface") or ""),
        "budget_proxy_stage": str(selected.get("stage") or ""),
        "budget_proxy_key": str(selected.get("key") or ""),
        "noise_metric_id": "abs_tail_step_delta_proxy",
        "noise_reference_stat": "p95_tail_volatility_per_run",
        "quantile_method": QUANTILE_METHOD,
        "rb_off_noise_band": {
            "lower": float(-global_band_abs),
            "upper": float(global_band_abs),
            "band_abs": float(global_band_abs),
        },
        "rb_off_noise_band_by_landscape": landscape_band_map,
        "min_rb_off_run_count": int(rb_off_run_count),
        "min_rb_off_evaluated_run_count": int(min(landscape_evaluated_counts) if landscape_evaluated_counts else 0),
        "redistribution_rule": (
            "redistribution_above_noise=true when abs(budget_shift_proxy_delta_rb_on_minus_rb_off) > rb_off_noise_band.upper; "
            "otherwise false."
        ),
        "leakage_rule": (
            "leakage_classification=structural_leakage only when redistribution_above_noise=true and "
            "spark_cooccurs and geometry_destabilization_cooccurs and frozen_regime_cooccurs are all true; else drift."
        ),
        "insufficient_rule": (
            "if budget proxy unavailable or no calibrated noise-floor family then redistribution_above_noise=insufficient "
            "and leakage_classification=insufficient"
        ),
    }

    pre_defaults_any = previous_bundle_payload.get("pre_calibration_safe_defaults")
    pre_defaults = dict(pre_defaults_any) if isinstance(pre_defaults_any, Mapping) else {}

    source_artifacts_any = previous_bundle_payload.get("source_artifacts")
    source_artifacts = dict(source_artifacts_any) if isinstance(source_artifacts_any, Mapping) else {}
    source_artifacts["previous_threshold_bundle_path"] = str(previous_bundle_path)
    source_artifacts["previous_threshold_bundle_hash_sha256"] = f"sha256:{_sha256_path(previous_bundle_path)}"
    source_artifacts["noise_floor_calibration_discovery_path"] = str(discovery_path)
    source_artifacts["noise_floor_calibration_discovery_hash_sha256"] = f"sha256:{_sha256_path(discovery_path)}"

    bundle_payload: dict[str, Any] = {
        "schema_id": BUNDLE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B threshold policy bump for noise-floor classification"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_policy_frozen": True,
        "threshold_policy_scope": str(
            previous_bundle_payload.get("threshold_policy_scope") or "paper20_explore_only_sections3_to_7"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "source_artifacts": source_artifacts,
        "pre_calibration_safe_defaults": pre_defaults,
        "post_freeze_mutation_rule": dict(previous_bundle_payload.get("post_freeze_mutation_rule") or {}),
        "threshold_families": threshold_families,
    }
    bundle_payload["threshold_values_hash_sha256"] = f"sha256:{guardrails.threshold_values_hash(bundle_payload)}"

    guardrails.assert_threshold_bundle_mutation_requires_bump(previous_bundle_payload, bundle_payload)

    tranche_payload: dict[str, Any] = {
        "schema_id": NOISE_TRANCHE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B noise-floor classification calibration tranche"
        ),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "next_threshold_policy_id": next_policy_id,
        "budget_proxy_discovery_path": str(discovery_path),
        "budget_proxy_discovery_hash_sha256": f"sha256:{_sha256_path(discovery_path)}",
        "selected_budget_proxy": selected,
        "rb_off_run_count": int(rb_off_run_count),
        "rb_off_evaluated_run_count": int(evaluated_run_count),
        "global_rb_off_noise_band": {"lower": float(-global_band_abs), "upper": float(global_band_abs)},
        "rb_off_noise_band_by_landscape": landscape_band_map,
    }
    tranche_payload["tranche_hash_sha256"] = (
        f"sha256:{_canonical_hash({'global_rb_off_noise_band': tranche_payload['global_rb_off_noise_band'], 'rb_off_noise_band_by_landscape': landscape_band_map})}"
    )

    median_abs_drift = _as_finite_float(
        diag.get("median_tail_abs_drift_per_run"),
        label="provisional_budget_proxy_diagnostics_rb_off.median_tail_abs_drift_per_run",
    )
    report_payload: dict[str, Any] = {
        "schema_id": NOISE_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Section-2B noise-floor classification calibration report"
        ),
        "threshold_policy_id": next_policy_id,
        "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
        "threshold_calibration_tranche_policy_id": str(tranche_policy_id),
        "previous_threshold_policy_id": prev_policy_id,
        "selected_threshold_family_key": "noise_floor_classification",
        "selected_thresholds": dict(threshold_families["noise_floor_classification"]),
        "empirical_observations": {
            "selected_budget_proxy_status": selected_status,
            "selected_budget_proxy": selected,
            "rb_off_diagnostics": diag,
            "global_rb_off_noise_band": {"lower": float(-global_band_abs), "upper": float(global_band_abs)},
            "rb_off_noise_band_by_landscape": landscape_band_map,
            "median_tail_abs_drift_per_run": float(median_abs_drift),
        },
        "calibration_inputs": {
            "previous_threshold_bundle_hash_sha256": f"sha256:{_sha256_path(previous_bundle_path)}",
            "budget_proxy_discovery_hash_sha256": f"sha256:{_sha256_path(discovery_path)}",
            "tranche_hash_sha256": str(tranche_payload["tranche_hash_sha256"]),
        },
        "section11_checks": {
            "threshold_policy_bump_required_hard_check_pass": next_policy_id != prev_policy_id,
            "threshold_bundle_mutation_guard_hard_check_pass": True,
            "noise_floor_family_calibrated_hard_check_pass": str(
                threshold_families["noise_floor_classification"]["calibration_status"]
            )
            == "calibrated",
            "selected_budget_proxy_present_hard_check_pass": selected_status == "selected",
            "explore_boundary_hard_check_pass": True,
        },
        "section12_watchlist": {
            "single_proxy_source": "warn",
            "rb_off_drift_vs_volatility_gap": "warn" if median_abs_drift > (5.0 * global_band_abs) else "ok",
            "narrative_overreach": "ok",
        },
    }
    report_payload["calibration_report_hash_sha256"] = f"sha256:{_canonical_hash(report_payload)}"
    return tranche_payload, report_payload, bundle_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("calibrate-freeze", help="Calibrate + freeze Section-2B threshold bundle.")
    p.add_argument("--feature-manifest", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--gic-stability", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    p.add_argument("--tranche-policy-id", type=str, default=DEFAULT_TRANCHE_POLICY_ID)
    p.add_argument("--previous-policy-bundle", type=Path, default=None)

    p_bump = sub.add_parser(
        "bump-boundary-sensitivity",
        help="Calibrate boundary_sensitivity from perturb metrics and freeze a bumped threshold bundle.",
    )
    p_bump.add_argument("--previous-policy-bundle", type=Path, required=True)
    p_bump.add_argument("--perturb-results", type=Path, required=True)
    p_bump.add_argument("--perturb-return-metrics", type=Path, required=True)
    p_bump.add_argument("--out-dir", type=Path, required=True)
    p_bump.add_argument("--threshold-policy-id", type=str, default=DEFAULT_BOUNDARY_BUMP_POLICY_ID)
    p_bump.add_argument("--tranche-policy-id", type=str, default=DEFAULT_BOUNDARY_BUMP_TRANCHE_POLICY_ID)

    p_dir = sub.add_parser(
        "bump-directionality-materiality",
        help="Calibrate directionality_materiality from dual-delta perturb metrics and freeze a bumped threshold bundle.",
    )
    p_dir.add_argument("--previous-policy-bundle", type=Path, required=True)
    p_dir.add_argument("--perturb-results", type=Path, required=True)
    p_dir.add_argument("--perturb-return-metrics", type=Path, required=True)
    p_dir.add_argument("--out-dir", type=Path, required=True)
    p_dir.add_argument("--threshold-policy-id", type=str, default=DEFAULT_DIRECTIONALITY_BUMP_POLICY_ID)
    p_dir.add_argument("--tranche-policy-id", type=str, default=DEFAULT_DIRECTIONALITY_BUMP_TRANCHE_POLICY_ID)

    p_noise = sub.add_parser(
        "bump-noise-floor-classification",
        help="Calibrate noise_floor_classification from Section-4A proxy discovery diagnostics and freeze a bumped threshold bundle.",
    )
    p_noise.add_argument("--previous-policy-bundle", type=Path, required=True)
    p_noise.add_argument("--budget-proxy-discovery", type=Path, required=True)
    p_noise.add_argument("--out-dir", type=Path, required=True)
    p_noise.add_argument("--threshold-policy-id", type=str, default=DEFAULT_NOISE_FLOOR_BUMP_POLICY_ID)
    p_noise.add_argument("--tranche-policy-id", type=str, default=DEFAULT_NOISE_FLOOR_BUMP_TRANCHE_POLICY_ID)

    p_stability = sub.add_parser(
        "bump-stability-gain",
        help="Calibrate stability_gain_policy from directionality tables and freeze a bumped threshold bundle.",
    )
    p_stability.add_argument("--previous-policy-bundle", type=Path, required=True)
    p_stability.add_argument("--directionality-tables", type=Path, required=True)
    p_stability.add_argument("--out-dir", type=Path, required=True)
    p_stability.add_argument("--threshold-policy-id", type=str, default=DEFAULT_STABILITY_GAIN_BUMP_POLICY_ID)
    p_stability.add_argument("--tranche-policy-id", type=str, default=DEFAULT_STABILITY_GAIN_BUMP_TRANCHE_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd == "calibrate-freeze":
        feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
        assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
        stability_path = _resolve(args.gic_stability, repo_root=ROOT)
        out_dir = _resolve(args.out_dir, repo_root=ROOT)

        feature_manifest_payload = _load_json(feature_manifest_path)
        assignments_payload = _load_json(assignments_path)
        stability_payload = _load_json(stability_path)

        tranche_payload, report_payload, bundle_payload = build_threshold_artifacts(
            feature_manifest_payload=feature_manifest_payload,
            assignments_payload=assignments_payload,
            stability_payload=stability_payload,
            feature_manifest_path=feature_manifest_path,
            assignments_path=assignments_path,
            stability_path=stability_path,
            threshold_policy_id=str(args.threshold_policy_id),
            tranche_policy_id=str(args.tranche_policy_id),
        )

        if args.previous_policy_bundle is not None:
            previous_bundle_path = _resolve(args.previous_policy_bundle, repo_root=ROOT)
            previous_bundle = _load_json(previous_bundle_path)
            guardrails.assert_threshold_bundle_mutation_requires_bump(previous_bundle, bundle_payload)

        reports_dir = out_dir / "reports"
        tranche_path = reports_dir / "threshold_calibration_tranche_v1.json"
        report_path = reports_dir / "v20_threshold_calibration_report_v1.json"
        bundle_path = reports_dir / "v20_threshold_policy_bundle_v1.json"

        _write_json(tranche_path, tranche_payload)
        _write_json(bundle_path, bundle_payload)
        _write_json(report_path, report_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "tranche": str(tranche_path),
                        "calibration_report": str(report_path),
                        "threshold_bundle": str(bundle_path),
                    },
                    "threshold_policy_id": str(bundle_payload["threshold_policy_id"]),
                    "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
                },
                sort_keys=True,
            )
        )
        return 0

    if args.cmd == "bump-boundary-sensitivity":
        previous_bundle_path = _resolve(args.previous_policy_bundle, repo_root=ROOT)
        perturb_results_path = _resolve(args.perturb_results, repo_root=ROOT)
        perturb_return_path = _resolve(args.perturb_return_metrics, repo_root=ROOT)
        out_dir = _resolve(args.out_dir, repo_root=ROOT)

        previous_bundle_payload = _load_json(previous_bundle_path)
        perturb_results_payload = _load_json(perturb_results_path)
        perturb_return_payload = _load_json(perturb_return_path)

        tranche_payload, report_payload, bundle_payload = build_boundary_sensitivity_bump_artifacts(
            previous_bundle_payload=previous_bundle_payload,
            perturb_results_payload=perturb_results_payload,
            perturb_return_payload=perturb_return_payload,
            perturb_results_path=perturb_results_path,
            perturb_return_path=perturb_return_path,
            previous_bundle_path=previous_bundle_path,
            threshold_policy_id=str(args.threshold_policy_id),
            tranche_policy_id=str(args.tranche_policy_id),
        )

        reports_dir = out_dir / "reports"
        tranche_path = reports_dir / "v20_boundary_sensitivity_calibration_tranche_v1.json"
        report_path = reports_dir / "v20_boundary_sensitivity_calibration_report_v1.json"
        bundle_path = reports_dir / "v20_threshold_policy_bundle_v1.json"

        _write_json(tranche_path, tranche_payload)
        _write_json(bundle_path, bundle_payload)
        _write_json(report_path, report_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "tranche": str(tranche_path),
                        "calibration_report": str(report_path),
                        "threshold_bundle": str(bundle_path),
                    },
                    "threshold_policy_id": str(bundle_payload["threshold_policy_id"]),
                    "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
                },
                sort_keys=True,
            )
        )
        return 0

    if args.cmd == "bump-directionality-materiality":
        previous_bundle_path = _resolve(args.previous_policy_bundle, repo_root=ROOT)
        perturb_results_path = _resolve(args.perturb_results, repo_root=ROOT)
        perturb_return_path = _resolve(args.perturb_return_metrics, repo_root=ROOT)
        out_dir = _resolve(args.out_dir, repo_root=ROOT)

        previous_bundle_payload = _load_json(previous_bundle_path)
        perturb_results_payload = _load_json(perturb_results_path)
        perturb_return_payload = _load_json(perturb_return_path)

        tranche_payload, report_payload, bundle_payload = build_directionality_materiality_bump_artifacts(
            previous_bundle_payload=previous_bundle_payload,
            perturb_results_payload=perturb_results_payload,
            perturb_return_payload=perturb_return_payload,
            perturb_results_path=perturb_results_path,
            perturb_return_path=perturb_return_path,
            previous_bundle_path=previous_bundle_path,
            threshold_policy_id=str(args.threshold_policy_id),
            tranche_policy_id=str(args.tranche_policy_id),
        )

        reports_dir = out_dir / "reports"
        tranche_path = reports_dir / "v20_directionality_materiality_calibration_tranche_v1.json"
        report_path = reports_dir / "v20_directionality_materiality_calibration_report_v1.json"
        bundle_path = reports_dir / "v20_threshold_policy_bundle_v1.json"

        _write_json(tranche_path, tranche_payload)
        _write_json(bundle_path, bundle_payload)
        _write_json(report_path, report_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "tranche": str(tranche_path),
                        "calibration_report": str(report_path),
                        "threshold_bundle": str(bundle_path),
                    },
                    "threshold_policy_id": str(bundle_payload["threshold_policy_id"]),
                    "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
                },
                sort_keys=True,
            )
        )
        return 0

    if args.cmd == "bump-noise-floor-classification":
        previous_bundle_path = _resolve(args.previous_policy_bundle, repo_root=ROOT)
        discovery_path = _resolve(args.budget_proxy_discovery, repo_root=ROOT)
        out_dir = _resolve(args.out_dir, repo_root=ROOT)

        previous_bundle_payload = _load_json(previous_bundle_path)
        discovery_payload = _load_json(discovery_path)

        tranche_payload, report_payload, bundle_payload = build_noise_floor_classification_bump_artifacts(
            previous_bundle_payload=previous_bundle_payload,
            discovery_payload=discovery_payload,
            previous_bundle_path=previous_bundle_path,
            discovery_path=discovery_path,
            threshold_policy_id=str(args.threshold_policy_id),
            tranche_policy_id=str(args.tranche_policy_id),
        )

        reports_dir = out_dir / "reports"
        tranche_path = reports_dir / "v20_noise_floor_classification_calibration_tranche_v1.json"
        report_path = reports_dir / "v20_noise_floor_classification_calibration_report_v1.json"
        bundle_path = reports_dir / "v20_threshold_policy_bundle_v1.json"

        _write_json(tranche_path, tranche_payload)
        _write_json(bundle_path, bundle_payload)
        _write_json(report_path, report_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "tranche": str(tranche_path),
                        "calibration_report": str(report_path),
                        "threshold_bundle": str(bundle_path),
                    },
                    "threshold_policy_id": str(bundle_payload["threshold_policy_id"]),
                    "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
                },
                sort_keys=True,
            )
        )
        return 0

    if args.cmd == "bump-stability-gain":
        previous_bundle_path = _resolve(args.previous_policy_bundle, repo_root=ROOT)
        directionality_tables_path = _resolve(args.directionality_tables, repo_root=ROOT)
        out_dir = _resolve(args.out_dir, repo_root=ROOT)

        previous_bundle_payload = _load_json(previous_bundle_path)
        directionality_tables_payload = _load_json(directionality_tables_path)

        tranche_payload, report_payload, bundle_payload = build_stability_gain_bump_artifacts(
            previous_bundle_payload=previous_bundle_payload,
            directionality_tables_payload=directionality_tables_payload,
            previous_bundle_path=previous_bundle_path,
            directionality_tables_path=directionality_tables_path,
            threshold_policy_id=str(args.threshold_policy_id),
            tranche_policy_id=str(args.tranche_policy_id),
        )

        reports_dir = out_dir / "reports"
        tranche_path = reports_dir / "v20_stability_gain_calibration_tranche_v1.json"
        report_path = reports_dir / "v20_stability_gain_calibration_report_v1.json"
        bundle_path = reports_dir / "v20_threshold_policy_bundle_v1.json"

        _write_json(tranche_path, tranche_payload)
        _write_json(bundle_path, bundle_payload)
        _write_json(report_path, report_payload)

        print(
            json.dumps(
                {
                    "status": "ok",
                    "artifacts": {
                        "tranche": str(tranche_path),
                        "calibration_report": str(report_path),
                        "threshold_bundle": str(bundle_path),
                    },
                    "threshold_policy_id": str(bundle_payload["threshold_policy_id"]),
                    "threshold_values_hash_sha256": str(bundle_payload["threshold_values_hash_sha256"]),
                },
                sort_keys=True,
            )
        )
        return 0

    raise ValueError(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
