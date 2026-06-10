#!/usr/bin/env python3
"""Paper-20 Section-5A: basin card skeleton generator (fail-closed)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_dt_collapse_context as dt_context
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

BASIN_CARDS_SCHEMA_ID = "v20_basin_cards_v0"
BASIN_CARD_SCHEMA_ID = "v20_basin_card_v0"
BASIN_CARD_SUMMARY_SCHEMA_ID = "v20_basin_cards_summary_v0"
BASIN_CARDS_ENABLED_SCHEMA_ID = "v20_basin_cards_v1"
BASIN_CARD_ENABLED_SCHEMA_ID = "v20_basin_card_v1"
BASIN_CARD_SUMMARY_ENABLED_SCHEMA_ID = "v20_basin_cards_summary_v1"

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
HISTORY_STRAT_DEFAULT_MIN_SUPPORT = 10

HISTORY_INTERPRETATION_WARNING = (
    "History measures cumulative geometric deformation, not necessarily stability; "
    "interpret only under activity-controlled History x Condition analysis when assets exist."
)

SCI_NON_OPTIMIZATION_NOTE = "SCI is descriptive coupling, not an optimization objective."
SCI_FORMULA = "SCI = StabilityGain / (abs(Cost)+epsilon)"
SCI_EPSILON_POLICY_ID = "v20_sci_epsilon_policy_v1"
SCI_EPSILON_VALUE = 1.0e-9

REQUIRED_BASIN_BLOCKS: tuple[str, ...] = (
    "directionality",
    "redistribution_noise_floor",
    "history_stratification",
    "perturb_and_return",
    "pre_switch_tension",
    "SCI",
    "quality_flags",
)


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


def _as_finite_float(value: Any) -> float:
    if isinstance(value, bool):
        raise ValueError("numeric field cannot be bool")
    if not isinstance(value, (int, float)):
        raise ValueError(f"expected numeric, got {type(value).__name__}")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError("numeric field must be finite")
    return out


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return ordered[0]
    rank = int(math.ceil(max(0.0, min(1.0, float(q))) * len(ordered)))
    rank = max(1, rank)
    return ordered[rank - 1]


def _summary_stats(values: Sequence[float]) -> dict[str, Any]:
    vals = [float(v) for v in values]
    if not vals:
        return {"count": 0, "median": None, "q25": None, "q75": None, "mean": None, "min": None, "max": None}
    return {
        "count": len(vals),
        "median": _nearest_rank_quantile(vals, 0.5),
        "q25": _nearest_rank_quantile(vals, 0.25),
        "q75": _nearest_rank_quantile(vals, 0.75),
        "mean": float(sum(vals) / len(vals)),
        "min": float(min(vals)),
        "max": float(max(vals)),
    }


def _row_set_hash(row_ids: Sequence[str]) -> str:
    canon = json.dumps(sorted(str(v) for v in row_ids), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()


def _gic_key(*, landscape_id: str, gic_id: str) -> tuple[str, str]:
    return (str(landscape_id), str(gic_id))


def _extract_assignments_groups(assignments_payload: Mapping[str, Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for landscape in assignments_payload.get("landscapes") or []:
        landscape_id = str(landscape.get("landscape_id") or "")
        selected_k = int(landscape.get("selected_k") or 0)
        quantile_guardrail = landscape.get("quantile_guardrail") if isinstance(landscape.get("quantile_guardrail"), Mapping) else {}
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
                    "selected_k": selected_k,
                    "row_ids": [],
                    "seeds": [],
                    "envelope_hashes": [],
                    "typology_tags": set(),
                    "fallback_bucket_counts": {},
                    "quantile_degenerate": bool(quantile_guardrail.get("quantile_degenerate")),
                },
            )
            row_id = str(row.get("row_id") or "")
            if row_id:
                cur["row_ids"].append(row_id)
            pairing = row.get("pairing_key") if isinstance(row.get("pairing_key"), Mapping) else {}
            seed = pairing.get("seed")
            env = str(pairing.get("envelope_hash") or "")
            if seed is not None:
                cur["seeds"].append(int(seed))
            if env:
                cur["envelope_hashes"].append(env)
            for tag in row.get("typology_tags") or []:
                tag_s = str(tag).strip()
                if tag_s:
                    cur["typology_tags"].add(tag_s)
            fb = str(row.get("fallback_bucket") or "").strip()
            if fb:
                fb_counts = cur["fallback_bucket_counts"]
                fb_counts[fb] = int(fb_counts.get(fb, 0)) + 1
        for cur in by_gic.values():
            cur["row_ids"] = sorted(set(cur["row_ids"]))
            cur["n_runs_in_gic"] = len(cur["row_ids"])
            cur["seeds"] = sorted(set(cur["seeds"]))
            cur["envelope_hashes"] = sorted(set(cur["envelope_hashes"]))
            cur["typology_tags"] = sorted(cur["typology_tags"])
            out.append(cur)
    out.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    return out


def _records_by_gic(rows: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str], dict[str, Any]]:
    out: dict[tuple[str, str], dict[str, Any]] = {}
    for row in rows:
        key = _gic_key(landscape_id=str(row.get("landscape_id") or ""), gic_id=str(row.get("gic_id") or ""))
        out[key] = dict(row)
    return out


def _coerce_missing_assets(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    out = sorted({str(item) for item in value if str(item).strip()})
    return out


def _assert_policy_match(
    payload: Mapping[str, Any],
    *,
    threshold_policy_id: str,
    label: str,
) -> None:
    observed = str(payload.get("threshold_policy_id") or "").strip()
    if not observed:
        raise ValueError(f"{label}: missing threshold_policy_id")
    if observed != threshold_policy_id:
        raise ValueError(
            f"{label}: threshold_policy_id mismatch: expected={threshold_policy_id!r} observed={observed!r}"
        )


def _stability_gain_by_gic(stability_gain_payload: Mapping[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    rows = stability_gain_payload.get("stability_gain_records")
    if not isinstance(rows, list):
        raise ValueError("stability_gain_summary.stability_gain_records must be list")
    return _records_by_gic([dict(row) for row in rows if isinstance(row, Mapping)])


def _perturb_rows_by_gic(
    perturb_payload: Mapping[str, Any],
) -> dict[tuple[str, str], list[dict[str, Any]]]:
    rows = perturb_payload.get("records")
    if not isinstance(rows, list):
        raise ValueError("perturb_return_metrics.records must be list")
    out: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for idx, row_any in enumerate(rows):
        if not isinstance(row_any, Mapping):
            raise ValueError(f"perturb_return_metrics.records[{idx}] must be object")
        row = dict(row_any)
        key = _gic_key(landscape_id=str(row.get("landscape_id") or ""), gic_id=str(row.get("gic_id") or ""))
        out.setdefault(key, []).append(row)
    for key in out:
        out[key].sort(key=lambda row: str(row.get("run_id") or ""))
    return out


def _spark_status_by_landscape(spark_payload: Mapping[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for row in spark_payload.get("landscapes") or []:
        if not isinstance(row, Mapping):
            continue
        out[str(row.get("landscape_id") or "")] = str(row.get("status") or "insufficient")
    return out


def _stability_by_landscape(stability_payload: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for landscape in stability_payload.get("landscapes") or []:
        lid = str(landscape.get("landscape_id") or "")
        out[lid] = dict(landscape)
    return out


def _dominant_bucket(counts: Mapping[str, Any]) -> str:
    if not counts:
        return "insufficient"
    items = [(str(k), int(v)) for k, v in counts.items()]
    items.sort(key=lambda kv: (-int(kv[1]), str(kv[0])))
    return str(items[0][0])


def _directionality_records(payload: Mapping[str, Any]) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, Any]]:
    contract = payload.get("basin_card_directionality_contract")
    if not isinstance(contract, Mapping):
        raise ValueError("Guardrail-A payload missing basin_card_directionality_contract")
    records = contract.get("records")
    if not isinstance(records, list):
        raise ValueError("Guardrail-A basin_card_directionality_contract.records must be list")
    default_record = contract.get("default_record")
    if not isinstance(default_record, Mapping):
        raise ValueError("Guardrail-A basin_card_directionality_contract.default_record must be object")
    return _records_by_gic([dict(r) for r in records if isinstance(r, Mapping)]), dict(default_record)


def _history_status(
    *,
    n_runs_in_gic: int,
    n_min_stratification: int,
    history_metric_degenerate: bool,
) -> tuple[str, str]:
    if int(n_runs_in_gic) < int(n_min_stratification):
        return (
            "insufficient_data",
            f"n_runs_in_gic={n_runs_in_gic} below min_stratification_threshold={n_min_stratification}",
        )
    if bool(history_metric_degenerate):
        return ("degenerate_metric", "history metric degenerate under current policy; stratification blocked")
    return ("pending", "requires Section-7B activity-controlled History x Condition interaction")


def _feature_series(rows: Sequence[Mapping[str, Any]], *, block: str, key: str) -> list[float]:
    out: list[float] = []
    for row in rows:
        blk = row.get(block)
        if not isinstance(blk, Mapping):
            raise ValueError(f"Feature row missing {block} block")
        if key not in blk:
            raise ValueError(f"Feature row missing {block}.{key}")
        out.append(_as_finite_float(blk[key]))
    return out


def _feature_row_map(feature_manifest_payload: Mapping[str, Any]) -> dict[str, dict[str, Any]]:
    rows = feature_manifest_payload.get("feature_rows")
    if not isinstance(rows, list):
        raise ValueError("feature_manifest.feature_rows must be list")
    out: dict[str, dict[str, Any]] = {}
    for idx, row in enumerate(rows):
        if not isinstance(row, Mapping):
            raise ValueError(f"feature_rows[{idx}] must be object")
        row_id = str(row.get("row_id") or "")
        if not row_id:
            raise ValueError(f"feature_rows[{idx}] missing row_id")
        out[row_id] = dict(row)
    return out


def _clustering_config_hash(assignments_payload: Mapping[str, Any], stability_payload: Mapping[str, Any]) -> str:
    payload = {
        "assignments": {
            "schema_id": assignments_payload.get("schema_id"),
            "clustering_algo_id": assignments_payload.get("clustering_algo_id"),
            "section2_cluster_policy_id": assignments_payload.get("section2_cluster_policy_id"),
            "cluster_support_policy_id": assignments_payload.get("cluster_support_policy_id"),
            "feature_vector_columns": assignments_payload.get("feature_vector_columns"),
            "typology_tag_policy_id": assignments_payload.get("typology_tag_policy_id"),
            "min_cluster_support": assignments_payload.get("min_cluster_support"),
        },
        "stability": {
            "schema_id": stability_payload.get("schema_id"),
            "stability_hash_sha256": stability_payload.get("stability_hash_sha256"),
        },
    }
    return f"sha256:{_canonical_hash(payload)}"


def build_basin_card_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    stability_payload: Mapping[str, Any],
    stability_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    guardrail_a_payload: Mapping[str, Any],
    guardrail_a_path: Path,
    guardrail_b_payload: Mapping[str, Any],
    guardrail_b_path: Path,
    guardrail_c_payload: Mapping[str, Any],
    guardrail_c_path: Path,
    redistribution_payload: Mapping[str, Any],
    redistribution_path: Path,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    history_family = (
        threshold_bundle_payload.get("threshold_families", {}).get("history_stratification_validity")
        if isinstance(threshold_bundle_payload.get("threshold_families"), Mapping)
        else {}
    )
    if not isinstance(history_family, Mapping):
        history_family = {}
    n_min_stratification = int(history_family.get("n_min_stratification") or HISTORY_STRAT_DEFAULT_MIN_SUPPORT)

    feature_row_map = _feature_row_map(feature_manifest_payload)
    groups = _extract_assignments_groups(assignments_payload)
    if not groups:
        raise ValueError("No GIC groups found in assignments payload")

    stability_by_landscape = _stability_by_landscape(stability_payload)
    directionality_by_gic, directionality_default = _directionality_records(guardrail_a_payload)
    terminology_by_gic = _records_by_gic(
        [dict(r) for r in (guardrail_b_payload.get("per_gic_defaults") or []) if isinstance(r, Mapping)]
    )
    terminology_defaults = guardrail_b_payload.get("defaults") if isinstance(guardrail_b_payload.get("defaults"), Mapping) else {}
    leakage_rows_any = guardrail_c_payload.get("evaluated_redistribution_records")
    leakage_rows_source = (
        [dict(r) for r in leakage_rows_any if isinstance(r, Mapping)]
        if isinstance(leakage_rows_any, list) and leakage_rows_any
        else [dict(r) for r in (guardrail_c_payload.get("per_gic_defaults") or []) if isinstance(r, Mapping)]
    )
    leakage_by_gic = _records_by_gic(leakage_rows_source)
    ledger_by_gic = _records_by_gic(
        [dict(r) for r in (redistribution_payload.get("records") or []) if isinstance(r, Mapping)]
    )

    pre_defaults = threshold_bundle_payload.get("pre_calibration_safe_defaults")
    pre_defaults = pre_defaults if isinstance(pre_defaults, Mapping) else {}
    model_generalization_default = str(pre_defaults.get("model_generalization_ok") or "insufficient")

    clustering_config_hash = _clustering_config_hash(assignments_payload, stability_payload)

    cards: list[dict[str, Any]] = []
    for group in groups:
        landscape_id = str(group["landscape_id"])
        gic_id = str(group["gic_id"])
        key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)

        row_ids = list(group["row_ids"])
        rows = []
        for row_id in row_ids:
            if row_id not in feature_row_map:
                raise ValueError(f"row_id from assignments missing in feature manifest: {row_id}")
            rows.append(feature_row_map[row_id])
        n_runs = int(group["n_runs_in_gic"])

        # Feature/geometry/history signatures.
        a_vals = _feature_series(rows, block="features", key="A_rb_injection_witness")
        b_vals = _feature_series(rows, block="features", key="B_rb_alignment_axis")
        c_vals = _feature_series(rows, block="features", key="C_geometry_proxy")
        d_vals = _feature_series(rows, block="features", key="D_activity_proxy")
        e_vals = _feature_series(rows, block="features", key="E_volatility_proxy")
        a_s_vals = _feature_series(rows, block="scaled_features", key="A_rb_injection_witness")
        b_s_vals = _feature_series(rows, block="scaled_features", key="B_rb_alignment_axis")
        c_s_vals = _feature_series(rows, block="scaled_features", key="C_geometry_proxy")
        d_s_vals = _feature_series(rows, block="scaled_features", key="D_activity_proxy")
        e_s_vals = _feature_series(rows, block="scaled_features", key="E_volatility_proxy")

        geom_on_vals = _feature_series(rows, block="history_depth", key="basin_geom_accum_tail200_norm_rb_on")
        geom_off_vals = _feature_series(rows, block="history_depth", key="basin_geom_accum_tail200_norm_rb_off")
        geom_delta_vals = _feature_series(rows, block="history_depth", key="basin_geom_accum_tail200_norm_delta_on_minus_off")
        rb_inj_vals = _feature_series(rows, block="history_depth", key="rb_injection_accum_tail200_norm_delta_on_minus_off")

        local_history_deg = any(bool((row.get("history_depth") or {}).get("history_metric_degenerate_local")) for row in rows)
        global_history_deg = bool(
            (feature_manifest_payload.get("history_metric_validity") or {}).get("history_metric_degenerate")
        )
        history_metric_degenerate = bool(local_history_deg or global_history_deg)
        history_status, history_reason = _history_status(
            n_runs_in_gic=n_runs,
            n_min_stratification=n_min_stratification,
            history_metric_degenerate=history_metric_degenerate,
        )

        # Guardrail records.
        directionality = directionality_by_gic.get(key, {})
        if not directionality:
            directionality = {
                "directionality_confirmed": str(directionality_default.get("directionality_confirmed") or "insufficient"),
                "directionality_basis": str(directionality_default.get("directionality_basis") or "insufficient"),
                "directionality_threshold_policy_id": threshold_policy_id,
                "directionality_effect_size": dict(directionality_default.get("directionality_effect_size") or {}),
                "directionality_calibration_status": str(
                    directionality_default.get("directionality_calibration_status") or "insufficient"
                ),
                "insufficient_reason": str(directionality_default.get("insufficient_reason") or "missing_guardrailA_record"),
            }

        terminology = terminology_by_gic.get(key, {})
        basin_type = str(terminology.get("basin_type") or terminology_defaults.get("basin_type") or "geometric_identity_cluster")
        spatial_basin_evidence = str(
            terminology.get("spatial_basin_evidence") or terminology_defaults.get("spatial_basin_evidence") or "none"
        )

        leakage = leakage_by_gic.get(key, {})
        ledger = ledger_by_gic.get(key, {})
        budget_proxy_name = str(ledger.get("budget_proxy_name") or leakage.get("budget_proxy_name") or "insufficient_missing_noise_floor")
        rb_off_noise_band = leakage.get("rb_off_noise_band")
        if not isinstance(rb_off_noise_band, Mapping):
            rb_off_noise_band = {"lower": None, "upper": None}

        stability = stability_by_landscape.get(landscape_id, {})
        low_support_clusters = stability.get("low_support_clusters") if isinstance(stability.get("low_support_clusters"), list) else []
        low_support_this = any(str(item.get("gic_id") or "") == gic_id for item in low_support_clusters if isinstance(item, Mapping))

        card: dict[str, Any] = {
            "schema_id": BASIN_CARD_SCHEMA_ID,
            "generated_at_utc": datetime.now(timezone.utc).isoformat(),
            "explore_only_header": hygiene.build_explore_only_header(note="Section-5A basin card skeleton"),
            "landscape_id": landscape_id,
            "gic_id": gic_id,
            "cluster_index": int(group["cluster_index"]),
            "n_runs_in_gic": n_runs,
            "identity_signature": {
                "row_ids": sorted(row_ids),
                "seed_set": list(group["seeds"]),
                "envelope_hashes": list(group["envelope_hashes"]),
                "row_set_hash_sha256": f"sha256:{_row_set_hash(row_ids)}",
            },
            "geometry_signature": {
                "C_geometry_proxy": _summary_stats(c_vals),
                "E_volatility_proxy": _summary_stats(e_vals),
                "geometry_drift_proxy": _summary_stats(geom_delta_vals),
                "geometry_stability_proxy": _summary_stats(e_vals),
            },
            "history_depth": {
                "basin_geom_accum_policy_id": str(feature_manifest_payload.get("basin_geom_accum_policy_id") or ""),
                "rb_injection_accum_policy_id": str(feature_manifest_payload.get("rb_injection_accum_policy_id") or ""),
                "basin_geom_accum_tail200_norm_rb_on": _summary_stats(geom_on_vals),
                "basin_geom_accum_tail200_norm_rb_off": _summary_stats(geom_off_vals),
                "basin_geom_accum_tail200_norm_delta_on_minus_off": _summary_stats(geom_delta_vals),
                "rb_injection_accum_tail200_norm_delta_on_minus_off": _summary_stats(rb_inj_vals),
            },
            "activity_regime": {
                "activity_metric": "D_activity_proxy",
                "fallback_bucket_counts": dict(group["fallback_bucket_counts"]),
                "dominant_bucket": _dominant_bucket(group["fallback_bucket_counts"]),
                "quantile_degenerate": bool(group["quantile_degenerate"]),
            },
            "rb_causal_deltas": {
                "raw_feature_stats": {
                    "A_rb_injection_witness": _summary_stats(a_vals),
                    "B_rb_alignment_axis": _summary_stats(b_vals),
                    "C_geometry_proxy": _summary_stats(c_vals),
                    "D_activity_proxy": _summary_stats(d_vals),
                    "E_volatility_proxy": _summary_stats(e_vals),
                },
                "scaled_feature_stats": {
                    "A_rb_injection_witness": _summary_stats(a_s_vals),
                    "B_rb_alignment_axis": _summary_stats(b_s_vals),
                    "C_geometry_proxy": _summary_stats(c_s_vals),
                    "D_activity_proxy": _summary_stats(d_s_vals),
                    "E_volatility_proxy": _summary_stats(e_s_vals),
                },
            },
            "redistribution_noise_floor": {
                "noise_floor_calibration_status": str(redistribution_payload.get("noise_floor_calibration_status") or "insufficient"),
                "occupancy_shift_status": str(redistribution_payload.get("occupancy_shift_status") or "insufficient"),
                "ledger_row": dict(ledger) if isinstance(ledger, Mapping) else None,
                "guardrail_c_row": dict(leakage) if isinstance(leakage, Mapping) else None,
                "insufficient_reason": (
                    str(ledger.get("insufficient_reason") or "")
                    or str(leakage.get("insufficient_reason") or "")
                    or "section5a_skeleton_no_noise_floor_band"
                ),
            },
            "perturb_and_return": {
                "status": "insufficient",
                "missing_assets": list(guardrail_a_payload.get("missing_assets") or []),
                "insufficient_reason": "section5a_skeleton_no_perturb_assets",
            },
            "pre_switch_tension": {
                "tension_build_up_detected": "insufficient",
                "status": "insufficient",
                "insufficient_reason": str(
                    (
                        (threshold_bundle_payload.get("threshold_families") or {})
                        .get("tension_buildup_detection", {})
                        .get("insufficient_reason")
                    )
                    or "missing pre-switch tension calibration tranche artifacts in Section-2B packet"
                ),
            },
            "SCI": {
                "value": "insufficient",
                "status": "insufficient",
                "missing_assets": [
                    "missing_stability_gain_artifact",
                    "missing_budget_cost_artifact",
                    "missing_noise_floor_calibration",
                ],
                "non_optimization_note": SCI_NON_OPTIMIZATION_NOTE,
            },
            "typology_tags": list(group["typology_tags"]),
            "guardrail_status": {
                "guardrailA_verdict": str(guardrail_a_payload.get("verdict") or "insufficient"),
                "guardrailB_defaults_applied": True,
                "guardrailC_force_insufficient": bool(
                    guardrail_c_payload.get("force_insufficient_due_missing_noise_floor_assets")
                ),
            },
            "directionality_confirmed": str(directionality.get("directionality_confirmed") or "insufficient"),
            "directionality_basis": str(directionality.get("directionality_basis") or "insufficient"),
            "directionality_calibration_status": str(directionality.get("directionality_calibration_status") or "insufficient"),
            "directionality_threshold_policy_id": str(
                directionality.get("directionality_threshold_policy_id") or threshold_policy_id
            ),
            "directionality_effect_size": dict(directionality.get("directionality_effect_size") or {}),
            "basin_type": basin_type,
            "spatial_basin_evidence": spatial_basin_evidence,
            "budget_proxy_name": budget_proxy_name,
            "rb_off_noise_band": {
                "lower": rb_off_noise_band.get("lower"),
                "upper": rb_off_noise_band.get("upper"),
            },
            "redistribution_above_noise": leakage.get("redistribution_above_noise", "insufficient"),
            "leakage_classification": str(leakage.get("leakage_classification") or "insufficient"),
            "spark_cooccurs": bool(leakage.get("spark_cooccurs", False)),
            "geometry_destabilization_cooccurs": bool(leakage.get("geometry_destabilization_cooccurs", False)),
            "frozen_regime_cooccurs": bool(leakage.get("frozen_regime_cooccurs", False)),
            "quantile_degenerate": bool(group["quantile_degenerate"]),
            "frozen_regime_flag": False,
            "frozen_regime_flag_basis": "section5a_skeleton_no_frozen_regime_assay",
            "model_generalization_ok": model_generalization_default,
            "history_metric_degenerate": bool(history_metric_degenerate),
            "history_stratification_status": history_status,
            "history_interpretation_warning": HISTORY_INTERPRETATION_WARNING,
            "history_activity_confound_check": {
                "status": "pending",
                "required_for_promotion": True,
                "reason": "Section-7B activity-controlled stratification not yet executed.",
            },
            "history_stratification_min_support_threshold": int(n_min_stratification),
            "history_stratification_reason": history_reason,
            "low_support_cluster": bool(low_support_this),
            "provenance": {
                "feature_manifest_path": str(feature_manifest_path),
                "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
                "feature_vector_version_id": str(feature_manifest_payload.get("feature_vector_version_id") or ""),
                "feature_contract_version_id": str(feature_manifest_payload.get("feature_contract_version_id") or ""),
                "feature_vector_columns": list(feature_manifest_payload.get("feature_vector_columns") or []),
                "window_policy_id": str((feature_manifest_payload.get("window_policy") or {}).get("window_policy_id") or ""),
                "assignments_path": str(assignments_path),
                "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
                "stability_path": str(stability_path),
                "stability_hash_sha256": f"sha256:{_sha256_path(stability_path)}",
                "threshold_bundle_path": str(threshold_bundle_path),
                "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
                "threshold_policy_id": threshold_policy_id,
                "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
                "clustering_configuration_hash_sha256": clustering_config_hash,
                "guardrail_a_path": str(guardrail_a_path),
                "guardrail_a_hash_sha256": f"sha256:{_sha256_path(guardrail_a_path)}",
                "guardrail_b_path": str(guardrail_b_path),
                "guardrail_b_hash_sha256": f"sha256:{_sha256_path(guardrail_b_path)}",
                "guardrail_c_path": str(guardrail_c_path),
                "guardrail_c_hash_sha256": f"sha256:{_sha256_path(guardrail_c_path)}",
                "redistribution_path": str(redistribution_path),
                "redistribution_hash_sha256": f"sha256:{_sha256_path(redistribution_path)}",
            },
        }
        guardrails.assert_basin_card_guardrail_fields(card)
        cards.append(card)

    cards.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))

    history_support_rule_ok = all(
        (
            int(card["n_runs_in_gic"]) >= n_min_stratification
            or str(card["history_stratification_status"]) == "insufficient_data"
        )
        for card in cards
    )
    directionality_non_promoting = all(
        not guardrails.verdict_is_promoting(
            card.get("directionality_confirmed"),
            calibration_status=str(card.get("directionality_calibration_status") or ""),
            require_calibrated=True,
        )
        for card in cards
    )
    summary: dict[str, Any] = {
        "schema_id": BASIN_CARD_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-5A basin card skeleton summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "card_count": len(cards),
        "cards_by_landscape": {
            lid: len([card for card in cards if str(card["landscape_id"]) == lid])
            for lid in sorted({str(card["landscape_id"]) for card in cards})
        },
        "history_status_counts": {
            status: len([card for card in cards if str(card["history_stratification_status"]) == status])
            for status in ("pending", "insufficient_data", "degenerate_metric", "complete")
        },
        "directionality_status_counts": {
            status: len([card for card in cards if str(card["directionality_confirmed"]) == status])
            for status in ("insufficient", "false", "true")
        },
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "required_guardrail_fields_hard_check_pass": True,
            "history_support_rule_hard_check_pass": bool(history_support_rule_ok),
            "directionality_fail_closed_hard_check_pass": bool(directionality_non_promoting),
            "explore_boundary_hard_check_pass": str(hygiene.build_explore_only_header().get("schema_id"))
            == "v20_explore_output_header_v1",
        },
        "section12_watchlist": {
            "low_support_clusters": "warn" if any(bool(card.get("low_support_cluster")) for card in cards) else "ok",
            "quantile_degenerate": "warn" if any(bool(card.get("quantile_degenerate")) for card in cards) else "ok",
            "missing_track_b_assets": "warn",
            "narrative_overreach": "ok" if directionality_non_promoting else "warn",
        },
    }
    summary["summary_hash_sha256"] = f"sha256:{_canonical_hash(summary)}"
    return cards, summary


def build_basin_card_enabled_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    stability_payload: Mapping[str, Any],
    stability_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    guardrail_a_payload: Mapping[str, Any],
    guardrail_a_path: Path,
    guardrail_b_payload: Mapping[str, Any],
    guardrail_b_path: Path,
    guardrail_c_payload: Mapping[str, Any],
    guardrail_c_path: Path,
    redistribution_payload: Mapping[str, Any],
    redistribution_path: Path,
    directionality_payload: Mapping[str, Any],
    directionality_path: Path,
    spark_payload: Mapping[str, Any],
    spark_path: Path,
    pre_switch_tension_payload: Mapping[str, Any],
    pre_switch_tension_path: Path,
    history_strat_payload: Mapping[str, Any],
    history_strat_path: Path,
    perturb_return_payload: Mapping[str, Any],
    perturb_return_path: Path,
    sci_payload: Mapping[str, Any],
    sci_path: Path,
    stability_gain_payload: Mapping[str, Any],
    stability_gain_path: Path,
    dt_meta_synthesis_payload: Mapping[str, Any] | None = None,
    dt_meta_synthesis_path: Path | None = None,
    dt_confidence_payload: Mapping[str, Any] | None = None,
    dt_confidence_path: Path | None = None,
    dt_hypothesis_payload: Mapping[str, Any] | None = None,
    dt_hypothesis_path: Path | None = None,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    base_cards, _ = build_basin_card_artifacts(
        feature_manifest_payload=feature_manifest_payload,
        feature_manifest_path=feature_manifest_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        stability_payload=stability_payload,
        stability_path=stability_path,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        guardrail_a_payload=guardrail_a_payload,
        guardrail_a_path=guardrail_a_path,
        guardrail_b_payload=guardrail_b_payload,
        guardrail_b_path=guardrail_b_path,
        guardrail_c_payload=guardrail_c_payload,
        guardrail_c_path=guardrail_c_path,
        redistribution_payload=redistribution_payload,
        redistribution_path=redistribution_path,
        expected_threshold_policy_id=expected_threshold_policy_id,
    )
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    threshold_values_hash = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")

    def _assert_policy_and_hash(payload: Mapping[str, Any], *, label: str) -> None:
        _assert_policy_match(payload, threshold_policy_id=threshold_policy_id, label=label)
        observed_hash = str(payload.get("threshold_values_hash_sha256") or "").strip()
        if observed_hash and threshold_values_hash and observed_hash != threshold_values_hash:
            raise ValueError(
                f"{label}: threshold_values_hash mismatch: "
                f"expected={threshold_values_hash!r} observed={observed_hash!r}"
            )

    for label, payload in (
        ("directionality_tables", directionality_payload),
        ("spark_flow", spark_payload),
        ("pre_switch_tension", pre_switch_tension_payload),
        ("history_stratification", history_strat_payload),
        ("redistribution_ledger", redistribution_payload),
        ("sci_v1", sci_payload),
        ("perturb_return_metrics", perturb_return_payload),
        ("stability_gain_summary", stability_gain_payload),
    ):
        _assert_policy_and_hash(payload, label=label)

    directionality_by_gic = _records_by_gic(
        [dict(row) for row in (directionality_payload.get("records") or []) if isinstance(row, Mapping)]
    )
    tension_by_gic = _records_by_gic(
        [dict(row) for row in (pre_switch_tension_payload.get("records") or []) if isinstance(row, Mapping)]
    )
    history_by_gic = _records_by_gic(
        [dict(row) for row in (history_strat_payload.get("records") or []) if isinstance(row, Mapping)]
    )
    ledger_by_gic = _records_by_gic(
        [dict(row) for row in (redistribution_payload.get("records") or []) if isinstance(row, Mapping)]
    )
    sci_by_gic = _records_by_gic([dict(row) for row in (sci_payload.get("records") or []) if isinstance(row, Mapping)])
    stability_gain_by_gic = _stability_gain_by_gic(stability_gain_payload)
    perturb_rows_by_gic = _perturb_rows_by_gic(perturb_return_payload)
    spark_status_by_landscape = _spark_status_by_landscape(spark_payload)
    dt_context_by_cell, dt_context_branch_summary, dt_context_inputs = dt_context.build_context_index(
        meta_synthesis_payload=dt_meta_synthesis_payload,
        meta_synthesis_path=dt_meta_synthesis_path,
        confidence_layer_payload=dt_confidence_payload,
        confidence_layer_path=dt_confidence_path,
        hypothesis_payload=dt_hypothesis_payload,
        hypothesis_path=dt_hypothesis_path,
    )

    threshold_families = threshold_bundle_payload.get("threshold_families")
    threshold_families = threshold_families if isinstance(threshold_families, Mapping) else {}
    directionality_family = threshold_families.get("directionality_materiality")
    directionality_family = directionality_family if isinstance(directionality_family, Mapping) else {}
    directionality_calibrated = str(directionality_family.get("calibration_status") or "") == "calibrated"
    noise_family = threshold_families.get("noise_floor_classification")
    noise_family = noise_family if isinstance(noise_family, Mapping) else {}
    noise_floor_calibrated = str(noise_family.get("calibration_status") or "") == "calibrated"
    stability_gain_family = threshold_families.get("stability_gain_policy")
    stability_gain_family = stability_gain_family if isinstance(stability_gain_family, Mapping) else {}
    stability_gain_calibrated = str(stability_gain_family.get("calibration_status") or "") == "calibrated"
    tension_key, tension_family = guardrails.resolve_threshold_family(
        threshold_bundle_payload, candidate_keys=("tension_buildup_detection", "tension_build_up_detection")
    )
    tension_family = tension_family if isinstance(tension_family, Mapping) else {}
    tension_calibrated = str(tension_family.get("calibration_status") or "") == "calibrated"
    model_family = threshold_families.get("model_generalization_thresholds")
    model_family = model_family if isinstance(model_family, Mapping) else {}
    model_calibrated = str(model_family.get("calibration_status") or "") == "calibrated"

    cards: list[dict[str, Any]] = []
    for base in base_cards:
        card = dict(base)
        card["schema_id"] = BASIN_CARD_ENABLED_SCHEMA_ID
        card["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
        key = _gic_key(landscape_id=str(card.get("landscape_id") or ""), gic_id=str(card.get("gic_id") or ""))

        directionality_row = directionality_by_gic.get(key, {})
        directionality_verdict = str(directionality_row.get("directionality_verdict") or card.get("directionality_confirmed") or "insufficient")
        directionality_basis = str(directionality_row.get("directionality_basis") or card.get("directionality_basis") or "insufficient")
        directionality_cal_status = str(
            directionality_row.get("directionality_calibration_status")
            or card.get("directionality_calibration_status")
            or "insufficient"
        )
        directionality_effect = dict(directionality_row.get("directionality_effect_summary") or {})
        directionality_computable = bool(directionality_row.get("directionality_computable"))
        directionality_status = (
            "computed"
            if directionality_verdict in {"true", "false"} and directionality_cal_status == "calibrated" and directionality_computable
            else "insufficient"
        )
        directionality_missing_assets = _coerce_missing_assets(directionality_row.get("missing_assets"))
        card["directionality_confirmed"] = directionality_verdict
        card["directionality_basis"] = directionality_basis
        card["directionality_calibration_status"] = directionality_cal_status
        card["directionality_threshold_policy_id"] = str(directionality_payload.get("threshold_policy_id") or threshold_policy_id)
        card["directionality_effect_size"] = directionality_effect
        card["directionality"] = {
            "status": directionality_status,
            "directionality_computable": directionality_computable,
            "basis": directionality_basis,
            "effect_summary": directionality_effect,
            "missing_assets": directionality_missing_assets,
            "source_ref": f"{directionality_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(directionality_path)}",
        }

        ledger_row = dict(ledger_by_gic.get(key) or {})
        rb_off_noise_band = ledger_row.get("rb_off_noise_band")
        if not isinstance(rb_off_noise_band, Mapping):
            rb_off_noise_band = {"lower": None, "upper": None}
        redistribution_status = (
            "computed"
            if str(redistribution_payload.get("noise_floor_calibration_status") or "") == "calibrated" and bool(ledger_row)
            else "insufficient"
        )
        card["budget_proxy_name"] = str(ledger_row.get("budget_proxy_name") or card.get("budget_proxy_name") or "insufficient")
        card["rb_off_noise_band"] = {"lower": rb_off_noise_band.get("lower"), "upper": rb_off_noise_band.get("upper")}
        card["redistribution_above_noise"] = ledger_row.get("redistribution_above_noise", card.get("redistribution_above_noise"))
        card["leakage_classification"] = str(ledger_row.get("leakage_classification") or card.get("leakage_classification") or "insufficient")
        card["spark_cooccurs"] = bool(ledger_row.get("spark_cooccurs", card.get("spark_cooccurs", False)))
        card["geometry_destabilization_cooccurs"] = bool(
            ledger_row.get("geometry_destabilization_cooccurs", card.get("geometry_destabilization_cooccurs", False))
        )
        card["frozen_regime_cooccurs"] = bool(
            ledger_row.get("frozen_regime_cooccurs", card.get("frozen_regime_cooccurs", False))
        )
        card["redistribution_noise_floor"] = {
            "status": redistribution_status,
            "noise_floor_calibration_status": str(redistribution_payload.get("noise_floor_calibration_status") or "insufficient"),
            "occupancy_shift_status": str(redistribution_payload.get("occupancy_shift_status") or "insufficient"),
            "ledger_row": ledger_row or None,
            "insufficient_reason": (
                str(ledger_row.get("insufficient_reason") or "")
                if redistribution_status != "computed"
                else ""
            ),
            "missing_assets": (
                _coerce_missing_assets(redistribution_payload.get("missing_assets"))
                if redistribution_status != "computed"
                else []
            ),
            "source_ref": f"{redistribution_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(redistribution_path)}",
        }

        history_row = dict(history_by_gic.get(key) or {})
        history_status = str(history_row.get("history_stratification_status") or card.get("history_stratification_status") or "insufficient")
        history_reason = str(history_row.get("status_reason") or card.get("history_stratification_reason") or "")
        card["history_stratification_status"] = history_status
        card["history_metric_degenerate"] = bool(history_row.get("history_metric_degenerate", card.get("history_metric_degenerate", False)))
        card["history_stratification_reason"] = history_reason
        card["history_activity_confound_check"] = {
            "status": "computed" if history_status in {"complete", "insufficient_data", "degenerate_metric"} else "pending",
            "required_for_promotion": True,
            "reason": history_reason or "section7b_history_status_missing",
        }
        card["history_stratification"] = {
            "status": (
                "computed"
                if history_status == "complete"
                else "insufficient"
                if history_status in {"insufficient_data", "degenerate_metric"}
                else "pending"
            ),
            "history_stratification_status": history_status,
            "interaction_verdict": str(history_row.get("interaction_verdict") or "insufficient"),
            "condition_epsilon_history_cells": list(history_row.get("condition_epsilon_history_cells") or []),
            "delta_delta_interaction": history_row.get("delta_delta_interaction"),
            "missing_assets": _coerce_missing_assets(history_row.get("missing_assets")),
            "source_ref": f"{history_strat_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(history_strat_path)}",
        }

        tension_row = dict(tension_by_gic.get(key) or {})
        tension_verdict = str(tension_row.get("tension_build_up_detected") or "insufficient")
        tension_cal_status = str(tension_row.get("tension_calibration_status") or "insufficient")
        tension_status = "computed" if tension_verdict in {"true", "false"} and tension_cal_status == "calibrated" else "insufficient"
        card["pre_switch_tension"] = {
            "status": tension_status,
            "tension_build_up_detected": tension_verdict,
            "tension_calibration_status": tension_cal_status,
            "pre_switch_tension_profile": list(tension_row.get("pre_switch_tension_profile") or []),
            "insufficient_reason": str(tension_row.get("insufficient_reason") or ""),
            "missing_assets": _coerce_missing_assets(tension_row.get("missing_assets")),
            "source_ref": f"{pre_switch_tension_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(pre_switch_tension_path)}",
            "tension_threshold_family_key": str(tension_key or "tension_buildup_detection"),
        }

        gic_perturb_rows = perturb_rows_by_gic.get(key, [])
        cell_by_key: dict[tuple[str, str, str], list[float]] = {}
        all_devices: set[str] = set()
        for row in gic_perturb_rows:
            delta = str(row.get("delta_type") or "")
            eps = str(row.get("epsilon_label") or "")
            lane = str(row.get("lane") or "")
            if not delta or not eps or not lane:
                continue
            val = _as_finite_float(row.get("return_distance_l1"))
            cell_by_key.setdefault((delta, eps, lane), []).append(val)
            all_devices.add(str(row.get("device_class") or "insufficient"))
        perturb_cells: list[dict[str, Any]] = []
        for (delta, eps, lane), vals in sorted(cell_by_key.items(), key=lambda item: (item[0][0], item[0][1], item[0][2])):
            perturb_cells.append(
                {
                    "delta_type": delta,
                    "epsilon_label": eps,
                    "lane": lane,
                    "sample_count": len(vals),
                    "mean_return_distance_l1": float(sum(vals) / len(vals)),
                }
            )
        mixed_device_rejected = len({item for item in all_devices if item and item != "insufficient"}) > 1
        stability_row = dict(stability_gain_by_gic.get(key) or {})
        stability_status = str(stability_row.get("status") or "insufficient")
        perturb_missing_assets: set[str] = set()
        if not gic_perturb_rows:
            perturb_missing_assets.add("missing_artifact:perturb_return_metrics_v1")
        if stability_status != "computed":
            perturb_missing_assets.add("missing_stability_gain_artifact")
        if mixed_device_rejected:
            perturb_missing_assets.add("mixed_device_dataset_rejected")
        perturb_status = "computed" if gic_perturb_rows and not mixed_device_rejected else "insufficient"
        card["perturb_and_return"] = {
            "status": perturb_status,
            "spark_flow_status": spark_status_by_landscape.get(str(card["landscape_id"]), "insufficient"),
            "cells": perturb_cells,
            "sample_count": len(gic_perturb_rows),
            "device_classes": sorted(all_devices),
            "mixed_device_rejected": mixed_device_rejected,
            "stability_gain": {
                "status": stability_status,
                "stability_gain_over_eps_median": stability_row.get("stability_gain_over_eps_median"),
                "stability_gain_over_eps_mean": stability_row.get("stability_gain_over_eps_mean"),
                "n_eligible_cells": stability_row.get("n_eligible_cells"),
                "insufficient_reason": str(stability_row.get("insufficient_reason") or ""),
                "source_ref": f"{stability_gain_path}#stability_gain_records[{card['landscape_id']}/{card['gic_id']}]",
                "source_hash_sha256": f"sha256:{_sha256_path(stability_gain_path)}",
            },
            "missing_assets": sorted(perturb_missing_assets),
            "source_ref": f"{perturb_return_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(perturb_return_path)}",
        }

        sci_row = dict(sci_by_gic.get(key) or {})
        sci_status = str(sci_row.get("sci_status") or "insufficient")
        if sci_status == "complete":
            sci_status = "computed"
        sci_value = sci_row.get("sci_value") if sci_status == "computed" else None
        card["SCI"] = {
            "status": sci_status,
            "value": sci_value,
            "missing_assets": _coerce_missing_assets(sci_row.get("missing_assets")),
            "non_optimization_note": str(sci_row.get("sci_non_optimization_note") or SCI_NON_OPTIMIZATION_NOTE),
            "sci_definition_id": str(sci_row.get("sci_definition_id") or ""),
            "formula": str(sci_row.get("sci_formula") or SCI_FORMULA),
            "epsilon_policy_id": str(sci_row.get("epsilon_policy_id") or SCI_EPSILON_POLICY_ID),
            "epsilon_value": sci_row.get("epsilon_value", SCI_EPSILON_VALUE),
            "stability_gain_source_ref": sci_row.get("stability_gain_source_ref"),
            "cost_source_ref": sci_row.get("cost_source_ref"),
            "stability_gain_source_hash_sha256": sci_row.get("stability_gain_source_hash_sha256"),
            "cost_source_hash_sha256": sci_row.get("cost_source_hash_sha256"),
            "cost_noise_qualification": str(sci_row.get("cost_noise_qualification") or "insufficient"),
            "sci_low_confidence_reason": str(sci_row.get("sci_low_confidence_reason") or ""),
            "threshold_policy_id": str(sci_payload.get("threshold_policy_id") or threshold_policy_id),
            "source_ref": f"{sci_path}#records[{card['landscape_id']}/{card['gic_id']}]",
            "source_hash_sha256": f"sha256:{_sha256_path(sci_path)}",
        }

        card["quality_flags"] = {
            "status": "computed",
            "low_support_cluster": bool(card.get("low_support_cluster")),
            "quantile_degenerate": bool(card.get("quantile_degenerate")),
            "mixed_device_dataset_rejected": mixed_device_rejected,
            "sim_device_class": str(ledger_row.get("sim_device_class") or "insufficient"),
            "spark_flow_status": spark_status_by_landscape.get(str(card["landscape_id"]), "insufficient"),
        }
        landscape_cell_key = dt_context.normalize_cell_key(str(card.get("landscape_id") or ""))
        dt_row = dict(dt_context_by_cell.get(landscape_cell_key) or {})
        if not dt_row:
            dt_row = {
                "cell_key": landscape_cell_key,
                "status": "insufficient",
                "routeb_informative": None,
                "dip_positive_stable": None,
                "control_negative_stable": None,
                "shift_negative_stable": None,
                "confidence_labels": [],
                "confidence_pair_labels": [],
                "indeterminate_confidence_present": False,
                "hypothesis_tags": [],
                "hypothesis_pair_labels": [],
                "window_policy_dependency_confirmed": dt_context_branch_summary.get("window_policy_dependency_confirmed"),
                "regime_dependency_confirmed": dt_context_branch_summary.get("regime_dependency_confirmed"),
                "no_switch_events_regime": str(dt_context_branch_summary.get("no_switch_events_regime") or "insufficient"),
                "non_promoting": True,
                "context_scope_level": "cell_level_shared_across_gics",
                "context_scope_note": (
                    "dt-collapse context is shared at landscape/cell level and reused across GIC rows; "
                    "it is non-gating interpretive context, not GIC-specific evidence."
                ),
                "missing_assets": _coerce_missing_assets(dt_context_branch_summary.get("missing_assets")),
            }
        dt_row["source_inputs"] = dict(dt_context_inputs)
        dt_row["context_scope"] = "explore_only_non_promoting"
        card["dt_collapse_context"] = dt_row
        provenance = card.get("provenance")
        if isinstance(provenance, dict):
            provenance["dt_collapse_context_inputs"] = dict(dt_context_inputs)

        guardrails.assert_basin_card_guardrail_fields(card)
        cards.append(card)

    cards.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))

    def _block_status(card: Mapping[str, Any], key: str) -> str:
        block = card.get(key)
        if not isinstance(block, Mapping):
            return "missing"
        return str(block.get("status") or "missing")

    block_status_counts: dict[str, dict[str, int]] = {}
    for block in REQUIRED_BASIN_BLOCKS:
        counts: dict[str, int] = {}
        for card in cards:
            status = _block_status(card, block)
            counts[status] = int(counts.get(status, 0) + 1)
        block_status_counts[block] = dict(sorted(counts.items(), key=lambda kv: kv[0]))

    no_promote_without_calibration = True
    for card in cards:
        if guardrails.verdict_is_promoting(card.get("directionality_confirmed")) and not directionality_calibrated:
            no_promote_without_calibration = False
        tension_detected = (
            ((card.get("pre_switch_tension") or {}).get("tension_build_up_detected"))
            if isinstance(card.get("pre_switch_tension"), Mapping)
            else "insufficient"
        )
        if guardrails.verdict_is_promoting(tension_detected) and not tension_calibrated:
            no_promote_without_calibration = False
        if guardrails.verdict_is_promoting(card.get("model_generalization_ok")) and not model_calibrated:
            no_promote_without_calibration = False
        sci_status = _block_status(card, "SCI")
        if sci_status == "computed" and not (stability_gain_calibrated and noise_floor_calibrated):
            no_promote_without_calibration = False

    no_silent_skip = True
    for card in cards:
        for block in REQUIRED_BASIN_BLOCKS:
            status = _block_status(card, block)
            if status == "missing":
                no_silent_skip = False
                continue
            block_payload = card.get(block)
            if not isinstance(block_payload, Mapping):
                no_silent_skip = False
                continue
            if status == "insufficient":
                has_reason = bool(str(block_payload.get("insufficient_reason") or "").strip())
                has_missing = bool(_coerce_missing_assets(block_payload.get("missing_assets")))
                if not (has_reason or has_missing):
                    no_silent_skip = False

    summary: dict[str, Any] = {
        "schema_id": BASIN_CARD_SUMMARY_ENABLED_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-5B basin card enabled summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash,
        "card_count": len(cards),
        "cards_by_landscape": {
            lid: len([card for card in cards if str(card["landscape_id"]) == lid])
            for lid in sorted({str(card["landscape_id"]) for card in cards})
        },
        "block_status_counts": block_status_counts,
        "dt_collapse_context_status_counts": {
            status: len([card for card in cards if str((card.get("dt_collapse_context") or {}).get("status") or "insufficient") == status])
            for status in ("computed", "insufficient")
        },
        "dt_collapse_context_branch": dict(dt_context_branch_summary),
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "required_guardrail_fields_hard_check_pass": True,
            "no_promote_without_calibrated_family_hard_check_pass": bool(no_promote_without_calibration),
            "no_silent_skip_hard_check_pass": bool(no_silent_skip),
            "dt_context_presence_hard_check_pass": all(
                isinstance(card.get("dt_collapse_context"), Mapping) for card in cards
            ),
            "policy_mismatch_fail_hard_check_pass": True,
            "explore_boundary_hard_check_pass": str(hygiene.build_explore_only_header().get("schema_id"))
            == "v20_explore_output_header_v1",
        },
        "section12_watchlist": {
            "low_support_clusters": "warn" if any(bool(card.get("low_support_cluster")) for card in cards) else "ok",
            "quantile_degenerate": "warn" if any(bool(card.get("quantile_degenerate")) for card in cards) else "ok",
            "mixed_device_rejected": "warn"
            if any(bool(((card.get("quality_flags") or {}).get("mixed_device_dataset_rejected"))) for card in cards)
            else "ok",
            "insufficient_blocks_present": "warn"
            if any(
                any(_block_status(card, block) != "computed" for block in REQUIRED_BASIN_BLOCKS)
                for card in cards
            )
            else "ok",
            "dt_context_missing": "warn" if str(dt_context_branch_summary.get("status") or "insufficient") != "computed" else "ok",
            "narrative_overreach": "ok" if no_promote_without_calibration else "warn",
        },
    }
    summary["summary_hash_sha256"] = f"sha256:{_canonical_hash(summary)}"
    return cards, summary


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-skeleton", help="Emit Section-5A basin card skeleton artifacts.")
    p.add_argument("--feature-manifest", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--gic-stability", type=Path, required=True)
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--guardrail-a", type=Path, required=True)
    p.add_argument("--guardrail-b", type=Path, required=True)
    p.add_argument("--guardrail-c", type=Path, required=True)
    p.add_argument("--redistribution-ledger", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)

    p2 = sub.add_parser("build-enabled", help="Emit Section-5B enabled basin card artifacts.")
    p2.add_argument("--feature-manifest", type=Path, required=True)
    p2.add_argument("--gic-assignments", type=Path, required=True)
    p2.add_argument("--gic-stability", type=Path, required=True)
    p2.add_argument("--threshold-bundle", type=Path, required=True)
    p2.add_argument("--guardrail-a", type=Path, required=True)
    p2.add_argument("--guardrail-b", type=Path, required=True)
    p2.add_argument("--guardrail-c", type=Path, required=True)
    p2.add_argument("--redistribution-ledger", type=Path, required=True)
    p2.add_argument("--directionality-tables", type=Path, required=True)
    p2.add_argument("--spark-flow", type=Path, required=True)
    p2.add_argument("--pre-switch-tension", type=Path, required=True)
    p2.add_argument("--history-stratification", type=Path, required=True)
    p2.add_argument("--perturb-return-metrics", type=Path, required=True)
    p2.add_argument("--sci", type=Path, required=True)
    p2.add_argument("--stability-gain-summary", type=Path, required=True)
    p2.add_argument("--dt-meta-synthesis", type=Path, default=None)
    p2.add_argument("--dt-confidence-layer", type=Path, default=None)
    p2.add_argument("--dt-hypothesis-assessment", type=Path, default=None)
    p2.add_argument("--out-dir", type=Path, required=True)
    p2.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()

    feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    stability_path = _resolve(args.gic_stability, repo_root=ROOT)
    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    guardrail_a_path = _resolve(args.guardrail_a, repo_root=ROOT)
    guardrail_b_path = _resolve(args.guardrail_b, repo_root=ROOT)
    guardrail_c_path = _resolve(args.guardrail_c, repo_root=ROOT)
    redistribution_path = _resolve(args.redistribution_ledger, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    feature_manifest_payload = _load_json(feature_manifest_path)
    assignments_payload = _load_json(assignments_path)
    stability_payload = _load_json(stability_path)
    threshold_bundle_payload = _load_json(threshold_bundle_path)
    guardrail_a_payload = _load_json(guardrail_a_path)
    guardrail_b_payload = _load_json(guardrail_b_path)
    guardrail_c_payload = _load_json(guardrail_c_path)
    redistribution_payload = _load_json(redistribution_path)
    if args.cmd == "build-skeleton":
        cards, summary = build_basin_card_artifacts(
            feature_manifest_payload=feature_manifest_payload,
            feature_manifest_path=feature_manifest_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            stability_payload=stability_payload,
            stability_path=stability_path,
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            guardrail_a_payload=guardrail_a_payload,
            guardrail_a_path=guardrail_a_path,
            guardrail_b_payload=guardrail_b_payload,
            guardrail_b_path=guardrail_b_path,
            guardrail_c_payload=guardrail_c_payload,
            guardrail_c_path=guardrail_c_path,
            redistribution_payload=redistribution_payload,
            redistribution_path=redistribution_path,
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )
        cards_schema_id = BASIN_CARDS_SCHEMA_ID
        cards_filename = "basin_cards_v0.json"
        summary_filename = "basin_cards_summary_v0.json"
    elif args.cmd == "build-enabled":
        directionality_path = _resolve(args.directionality_tables, repo_root=ROOT)
        spark_path = _resolve(args.spark_flow, repo_root=ROOT)
        pre_switch_tension_path = _resolve(args.pre_switch_tension, repo_root=ROOT)
        history_strat_path = _resolve(args.history_stratification, repo_root=ROOT)
        perturb_return_path = _resolve(args.perturb_return_metrics, repo_root=ROOT)
        sci_path = _resolve(args.sci, repo_root=ROOT)
        stability_gain_path = _resolve(args.stability_gain_summary, repo_root=ROOT)
        dt_meta_synthesis_path = _resolve(args.dt_meta_synthesis, repo_root=ROOT) if args.dt_meta_synthesis else None
        dt_confidence_path = _resolve(args.dt_confidence_layer, repo_root=ROOT) if args.dt_confidence_layer else None
        dt_hypothesis_path = _resolve(args.dt_hypothesis_assessment, repo_root=ROOT) if args.dt_hypothesis_assessment else None

        directionality_payload = _load_json(directionality_path)
        spark_payload = _load_json(spark_path)
        pre_switch_tension_payload = _load_json(pre_switch_tension_path)
        history_strat_payload = _load_json(history_strat_path)
        perturb_return_payload = _load_json(perturb_return_path)
        sci_payload = _load_json(sci_path)
        stability_gain_payload = _load_json(stability_gain_path)
        dt_meta_synthesis_payload = _load_json(dt_meta_synthesis_path) if dt_meta_synthesis_path else None
        dt_confidence_payload = _load_json(dt_confidence_path) if dt_confidence_path else None
        dt_hypothesis_payload = _load_json(dt_hypothesis_path) if dt_hypothesis_path else None

        cards, summary = build_basin_card_enabled_artifacts(
            feature_manifest_payload=feature_manifest_payload,
            feature_manifest_path=feature_manifest_path,
            assignments_payload=assignments_payload,
            assignments_path=assignments_path,
            stability_payload=stability_payload,
            stability_path=stability_path,
            threshold_bundle_payload=threshold_bundle_payload,
            threshold_bundle_path=threshold_bundle_path,
            guardrail_a_payload=guardrail_a_payload,
            guardrail_a_path=guardrail_a_path,
            guardrail_b_payload=guardrail_b_payload,
            guardrail_b_path=guardrail_b_path,
            guardrail_c_payload=guardrail_c_payload,
            guardrail_c_path=guardrail_c_path,
            redistribution_payload=redistribution_payload,
            redistribution_path=redistribution_path,
            directionality_payload=directionality_payload,
            directionality_path=directionality_path,
            spark_payload=spark_payload,
            spark_path=spark_path,
            pre_switch_tension_payload=pre_switch_tension_payload,
            pre_switch_tension_path=pre_switch_tension_path,
            history_strat_payload=history_strat_payload,
            history_strat_path=history_strat_path,
            perturb_return_payload=perturb_return_payload,
            perturb_return_path=perturb_return_path,
            sci_payload=sci_payload,
            sci_path=sci_path,
            stability_gain_payload=stability_gain_payload,
            stability_gain_path=stability_gain_path,
            dt_meta_synthesis_payload=dt_meta_synthesis_payload,
            dt_meta_synthesis_path=dt_meta_synthesis_path,
            dt_confidence_payload=dt_confidence_payload,
            dt_confidence_path=dt_confidence_path,
            dt_hypothesis_payload=dt_hypothesis_payload,
            dt_hypothesis_path=dt_hypothesis_path,
            expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        )
        cards_schema_id = BASIN_CARDS_ENABLED_SCHEMA_ID
        cards_filename = "basin_cards_v1.json"
        summary_filename = "basin_cards_summary_v1.json"
    else:
        raise ValueError(f"Unsupported command: {args.cmd}")

    reports = out_dir / "reports"
    cards_dir = reports / "cards"
    card_paths: list[str] = []
    for card in cards:
        filename = f"{card['landscape_id']}__{card['gic_id']}.json"
        path = cards_dir / filename
        _write_json(path, card)
        card_paths.append(str(path))

    cards_payload = {
        "schema_id": cards_schema_id,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note=f"Section-5{'B' if args.cmd == 'build-enabled' else 'A'} basin card package"),
        "cards": cards,
        "card_count": len(cards),
        "card_paths": sorted(card_paths),
        "summary_schema_id": summary["schema_id"],
    }
    cards_payload["cards_hash_sha256"] = f"sha256:{_canonical_hash(cards_payload)}"

    cards_path = reports / cards_filename
    summary_path = reports / summary_filename
    _write_json(cards_path, cards_payload)
    _write_json(summary_path, summary)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "basin_cards": str(cards_path),
                    "basin_cards_summary": str(summary_path),
                    "cards_dir": str(cards_dir),
                },
                "card_count": len(cards),
                "threshold_policy_id": summary["threshold_policy_id"],
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
