#!/usr/bin/env python3
"""Paper-20 Section-7A: directionality/spark/tension/history skeleton artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_guardrails as guardrails
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"

DIRECTIONALITY_TABLES_SCHEMA_ID = "directionality_tables_v0"
SPARK_FLOW_SCHEMA_ID = "spark_flow_v0"
PRE_SWITCH_TENSION_SCHEMA_ID = "pre_switch_tension_v0"
HISTORY_STRAT_REPORT_SCHEMA_ID = "gic_history_stratification_report_v1"
SECTION7A_SUMMARY_SCHEMA_ID = "section7a_skeleton_summary_v0"

DIRECTIONALITY_FAMILY_KEY = "directionality_materiality"
TENSION_FAMILY_CANDIDATES: tuple[str, ...] = (
    "tension_buildup_detection",
    "tension_build_up_detection",
)
TENSION_FAMILY_CANONICAL_KEY = TENSION_FAMILY_CANDIDATES[0]
HISTORY_FAMILY_KEY = "history_stratification_validity"
DEFAULT_HISTORY_MIN_SUPPORT = 10


def _normalize_directionality_missing_assets(
    *,
    missing_assets: Sequence[str],
    perturb_plan_payload: Mapping[str, Any],
) -> list[str]:
    """Align delta-type labels with Section-6A family naming (`delta_proxy_aligned`)."""
    requested = {
        str(item)
        for item in (perturb_plan_payload.get("perturb_families_requested") or [])
        if str(item).strip()
    }
    prefer_proxy = "delta_proxy_aligned" in requested
    out: list[str] = []
    for item in missing_assets:
        text = str(item)
        if prefer_proxy and text == "missing_delta_type:delta_grad_aligned":
            out.append("missing_delta_type:delta_proxy_aligned")
            continue
        out.append(text)
    return sorted(set(out))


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


def _directionality_contract(
    guardrail_a_payload: Mapping[str, Any],
) -> tuple[dict[tuple[str, str], dict[str, Any]], dict[str, Any], str]:
    contract = guardrail_a_payload.get("basin_card_directionality_contract")
    if not isinstance(contract, Mapping):
        raise ValueError("Guardrail-A payload missing basin_card_directionality_contract")
    default_record = contract.get("default_record")
    if not isinstance(default_record, Mapping):
        raise ValueError("Guardrail-A default_record missing")
    records = contract.get("records")
    if not isinstance(records, list):
        raise ValueError("Guardrail-A records missing")
    by_gic: dict[tuple[str, str], dict[str, Any]] = {}
    for record in records:
        if not isinstance(record, Mapping):
            continue
        key = _gic_key(landscape_id=str(record.get("landscape_id") or ""), gic_id=str(record.get("gic_id") or ""))
        by_gic[key] = dict(record)
    calibration_status = str(
        ((guardrail_a_payload.get("directionality_materiality") or {}).get("calibration_status")) or ""
    ).strip() or str(default_record.get("directionality_calibration_status") or "insufficient")
    return by_gic, dict(default_record), calibration_status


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
        return ("degenerate_metric", "history metric degenerate under pinned policy")
    return ("pending", "requires Section-7B perturb outputs for activity-controlled interaction")


def build_section7a_artifacts(
    *,
    feature_manifest_payload: Mapping[str, Any],
    feature_manifest_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    guardrail_a_payload: Mapping[str, Any],
    guardrail_a_path: Path,
    perturb_plan_payload: Mapping[str, Any],
    perturb_plan_path: Path,
    replay_evidence_payload: Mapping[str, Any],
    replay_evidence_path: Path,
    expected_threshold_policy_id: str | None = DEFAULT_THRESHOLD_POLICY_ID,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    guardrails.assert_threshold_policy_present(threshold_bundle_payload)
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    groups = _extract_gic_groups(assignments_payload)
    if not groups:
        raise ValueError("No GIC groups found in assignments payload")
    feature_rows = _feature_row_map(feature_manifest_payload)

    threshold_families = threshold_bundle_payload.get("threshold_families")
    threshold_families = threshold_families if isinstance(threshold_families, Mapping) else {}
    history_family = threshold_families.get(HISTORY_FAMILY_KEY)
    history_family = history_family if isinstance(history_family, Mapping) else {}
    history_n_min = int(history_family.get("n_min_stratification") or DEFAULT_HISTORY_MIN_SUPPORT)
    global_history_degenerate = bool((feature_manifest_payload.get("history_metric_validity") or {}).get("history_metric_degenerate"))

    directionality_by_gic, directionality_default, directionality_calibration_status = _directionality_contract(
        guardrail_a_payload
    )
    tension_family_key, tension_family = guardrails.resolve_threshold_family(
        threshold_bundle_payload,
        candidate_keys=TENSION_FAMILY_CANDIDATES,
    )
    tension_family_present = isinstance(tension_family, Mapping)
    tension_calibration_status = (
        str(tension_family.get("calibration_status") or "") if isinstance(tension_family, Mapping) else "absent"
    )
    tension_insufficient_reason = (
        str(tension_family.get("insufficient_reason") or "") if isinstance(tension_family, Mapping) else ""
    ) or "missing pre-switch tension calibration tranche artifacts in Section-2B packet"
    tension_missing_assets: list[str] = []
    if not tension_family_present:
        tension_missing_assets.append(guardrails.missing_threshold_family_token(canonical_key=TENSION_FAMILY_CANONICAL_KEY))
    elif tension_calibration_status != "calibrated":
        tension_missing_assets.append(f"uncalibrated_threshold_family:{tension_family_key}")

    directionality_rows: list[dict[str, Any]] = []
    spark_landscapes: list[dict[str, Any]] = []
    tension_records: list[dict[str, Any]] = []
    history_records: list[dict[str, Any]] = []

    for group in groups:
        landscape_id = str(group["landscape_id"])
        gic_id = str(group["gic_id"])
        key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
        row_ids = list(group["row_ids"])

        directionality_record = directionality_by_gic.get(key, directionality_default)
        verdict = str(directionality_record.get("directionality_confirmed") or "insufficient")
        if directionality_calibration_status != "calibrated":
            guardrails.assert_threshold_family_fail_closed_verdict(
                threshold_bundle_payload,
                family_key=DIRECTIONALITY_FAMILY_KEY,
                verdict_key="directionality_confirmed",
                verdict_value=verdict,
            )

        directionality_rows.append(
            {
                "landscape_id": landscape_id,
                "gic_id": gic_id,
                "cluster_index": int(group["cluster_index"]),
                "n_runs_in_gic": int(group["n_runs_in_gic"]),
                "directionality_verdict": verdict,
                "directionality_basis": str(directionality_record.get("directionality_basis") or "insufficient"),
                "directionality_calibration_status": directionality_calibration_status,
                "directionality_effect_size": {},
                "delta_type_tables": {},
                "missing_assets": [
                    "missing_artifact:perturb_results_v1",
                    "missing_artifact:directionality_delta_payload_v1",
                ],
            }
        )

        local_history_degenerate = any(
            bool((feature_rows.get(row_id, {}).get("history_depth") or {}).get("history_metric_degenerate_local"))
            for row_id in row_ids
        )
        history_metric_degenerate = bool(global_history_degenerate or local_history_degenerate)
        history_status, history_reason = _history_status(
            n_runs_in_gic=int(group["n_runs_in_gic"]),
            n_min_stratification=history_n_min,
            history_metric_degenerate=history_metric_degenerate,
        )

        history_records.append(
            {
                "landscape_id": landscape_id,
                "gic_id": gic_id,
                "cluster_index": int(group["cluster_index"]),
                "n_runs_in_gic": int(group["n_runs_in_gic"]),
                "min_stratification_threshold": history_n_min,
                "history_metric_degenerate": history_metric_degenerate,
                "history_stratification_status": history_status,
                "status_reason": history_reason,
                "condition_activity_history_cell_counts": {},
                "history_effect_by_condition": {},
                "delta_delta_interaction": None,
                "missing_assets": (
                    ["missing_artifact:perturb_results_v1", "missing_artifact:history_condition_interaction_cells_v1"]
                    if history_status == "pending"
                    else []
                ),
            }
        )

        tension_verdict = "insufficient"
        if tension_family_present and tension_calibration_status != "calibrated":
            guardrails.assert_threshold_family_fail_closed_verdict(
                threshold_bundle_payload,
                family_key=str(tension_family_key),
                verdict_key="tension_build_up_detected",
                verdict_value=tension_verdict,
            )
        tension_records.append(
            {
                "landscape_id": landscape_id,
                "gic_id": gic_id,
                "cluster_index": int(group["cluster_index"]),
                "pre_switch_tension_profile": [],
                "tension_build_up_detected": tension_verdict,
                "tension_calibration_status": tension_calibration_status,
                "insufficient_reason": tension_insufficient_reason,
                "missing_assets": [
                    "missing_artifact:pre_switch_tension_payload_v1",
                    "missing_artifact:perturb_results_v1",
                    *tension_missing_assets,
                ],
            }
        )

    by_landscape_nodes: dict[str, list[dict[str, Any]]] = {}
    for group in groups:
        lid = str(group["landscape_id"])
        by_landscape_nodes.setdefault(lid, []).append(
            {
                "gic_id": str(group["gic_id"]),
                "cluster_index": int(group["cluster_index"]),
                "n_runs_in_gic": int(group["n_runs_in_gic"]),
            }
        )
    for lid in sorted(by_landscape_nodes.keys()):
        nodes = sorted(by_landscape_nodes[lid], key=lambda row: (int(row["cluster_index"]), str(row["gic_id"])))
        spark_landscapes.append(
            {
                "landscape_id": lid,
                "nodes": nodes,
                "edges": [],
                "status": "insufficient",
                "missing_assets": ["missing_artifact:switch_event_payload_v1", "missing_artifact:perturb_results_v1"],
            }
        )

    directionality_rows.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    tension_records.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))
    history_records.sort(key=lambda row: (str(row["landscape_id"]), int(row["cluster_index"]), str(row["gic_id"])))

    quantile_degenerate_warn = any(bool(group.get("quantile_degenerate")) for group in groups)
    replay_state_binding = bool(replay_evidence_payload.get("replay_state_binding_evidence_present"))
    forward_replay = bool(replay_evidence_payload.get("forward_replay_determinism_evidence_present"))
    replay_scope = str(replay_evidence_payload.get("evidence_scope") or "state_binding_only")
    perturb_track_b_ready = bool((perturb_plan_payload.get("launch_gates") or {}).get("track_b_execution_ready"))
    directionality_missing_assets = _normalize_directionality_missing_assets(
        missing_assets=list(
            {
                "missing_artifact:perturb_results_v1",
                "missing_artifact:directionality_delta_payload_v1",
                *list(guardrail_a_payload.get("missing_assets") or []),
            }
        ),
        perturb_plan_payload=perturb_plan_payload,
    )

    directionality_payload: dict[str, Any] = {
        "schema_id": DIRECTIONALITY_TABLES_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7A directionality tables skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "directionality_calibration_status": directionality_calibration_status,
        "verdict": "insufficient",
        "n_evaluated": 0,
        "attempted_delta_types": [],
        "records": directionality_rows,
        "record_count": len(directionality_rows),
        "missing_assets": directionality_missing_assets,
        "replay_state_binding_evidence_present": replay_state_binding,
        "forward_replay_determinism_evidence_present": forward_replay,
        "replay_evidence_scope": replay_scope,
        "inputs": {
            "feature_manifest_path": str(feature_manifest_path),
            "feature_manifest_hash_sha256": f"sha256:{_sha256_path(feature_manifest_path)}",
            "assignments_path": str(assignments_path),
            "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
            "guardrail_a_path": str(guardrail_a_path),
            "guardrail_a_hash_sha256": f"sha256:{_sha256_path(guardrail_a_path)}",
            "perturb_plan_path": str(perturb_plan_path),
            "perturb_plan_hash_sha256": f"sha256:{_sha256_path(perturb_plan_path)}",
            "replay_evidence_path": str(replay_evidence_path),
            "replay_evidence_hash_sha256": f"sha256:{_sha256_path(replay_evidence_path)}",
        },
    }
    directionality_non_promoting = all(
        not guardrails.verdict_is_promoting(
            row.get("directionality_verdict"),
            calibration_status=str(row.get("directionality_calibration_status") or ""),
            require_calibrated=True,
        )
        for row in directionality_rows
    )
    directionality_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "directionality_fail_closed_hard_check_pass": bool(directionality_non_promoting),
        "record_count_hard_check_pass": int(directionality_payload["record_count"]) == len(directionality_rows),
        "explore_boundary_hard_check_pass": str(directionality_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    directionality_payload["section12_watchlist"] = {
        "missing_perturb_assets": "warn",
        "forward_replay_determinism_insufficient": "ok" if forward_replay else "warn",
        "narrative_overreach": "ok" if directionality_non_promoting else "warn",
        "quantile_degenerate": "warn" if quantile_degenerate_warn else "ok",
    }
    directionality_payload["directionality_tables_hash_sha256"] = f"sha256:{_canonical_hash(directionality_payload)}"

    spark_payload: dict[str, Any] = {
        "schema_id": SPARK_FLOW_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7A spark-flow skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "landscapes": spark_landscapes,
        "landscape_count": len(spark_landscapes),
        "edge_count": 0,
        "verdict": "insufficient",
        "missing_assets": ["missing_artifact:switch_event_payload_v1", "missing_artifact:perturb_results_v1"],
        "replay_state_binding_evidence_present": replay_state_binding,
        "forward_replay_determinism_evidence_present": forward_replay,
        "replay_evidence_scope": replay_scope,
        "perturb_track_b_execution_ready": perturb_track_b_ready,
    }
    spark_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "no_synthetic_edges_hard_check_pass": all(not item.get("edges") for item in spark_landscapes),
        "explore_boundary_hard_check_pass": str(spark_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    spark_payload["section12_watchlist"] = {
        "missing_switch_event_assets": "warn",
        "missing_perturb_assets": "warn",
        "quantile_degenerate": "warn" if quantile_degenerate_warn else "ok",
        "narrative_overreach": "ok",
    }
    spark_payload["spark_flow_hash_sha256"] = f"sha256:{_canonical_hash(spark_payload)}"

    tension_payload: dict[str, Any] = {
        "schema_id": PRE_SWITCH_TENSION_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7A pre-switch tension skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "tension_threshold_family_key": tension_family_key,
        "tension_threshold_family_present": bool(tension_family_present),
        "tension_calibration_status": tension_calibration_status,
        "records": tension_records,
        "record_count": len(tension_records),
        "verdict": "insufficient",
        "missing_assets": sorted(
            {
                "missing_artifact:pre_switch_tension_payload_v1",
                "missing_artifact:perturb_results_v1",
                *tension_missing_assets,
            }
        ),
    }
    tension_fail_closed = all(
        str(item.get("tension_build_up_detected") or "") == "insufficient" for item in tension_records
    ) and (tension_calibration_status != "calibrated")
    tension_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "tension_fail_closed_hard_check_pass": bool(tension_fail_closed),
        "record_count_hard_check_pass": int(tension_payload["record_count"]) == len(tension_records),
        "explore_boundary_hard_check_pass": str(tension_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    tension_payload["section12_watchlist"] = {
        "missing_tension_assets": "warn",
        "uncalibrated_tension_threshold_family": "warn" if tension_calibration_status != "calibrated" else "ok",
        "quantile_degenerate": "warn" if quantile_degenerate_warn else "ok",
        "narrative_overreach": "ok" if tension_fail_closed else "warn",
    }
    tension_payload["pre_switch_tension_hash_sha256"] = f"sha256:{_canonical_hash(tension_payload)}"

    history_status_counts = {
        status: len([r for r in history_records if str(r.get("history_stratification_status") or "") == status])
        for status in ("pending", "insufficient_data", "degenerate_metric", "complete")
    }
    history_payload: dict[str, Any] = {
        "schema_id": HISTORY_STRAT_REPORT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7A history stratification skeleton"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "history_metric_policy_id": str(feature_manifest_payload.get("basin_geom_accum_policy_id") or ""),
        "window_policy_id": str((feature_manifest_payload.get("window_policy") or {}).get("window_policy_id") or ""),
        "min_stratification_threshold": history_n_min,
        "records": history_records,
        "record_count": len(history_records),
        "status_counts": history_status_counts,
        "evaluated_cell_count": 0,
        "missing_assets": ["missing_artifact:perturb_results_v1", "missing_artifact:history_condition_interaction_cells_v1"],
    }
    history_support_rule_ok = all(
        (
            int(item.get("n_runs_in_gic") or 0) >= history_n_min
            or str(item.get("history_stratification_status") or "") == "insufficient_data"
            or str(item.get("history_stratification_status") or "") == "degenerate_metric"
        )
        for item in history_records
    )
    history_payload["section11_checks"] = {
        "threshold_policy_present_hard_check_pass": True,
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "history_support_rule_hard_check_pass": bool(history_support_rule_ok),
        "non_promoting_interaction_hard_check_pass": history_payload["evaluated_cell_count"] == 0,
        "explore_boundary_hard_check_pass": str(history_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
    }
    history_payload["section12_watchlist"] = {
        "missing_perturb_assets": "warn",
        "low_support_clusters": "warn" if history_status_counts["insufficient_data"] > 0 else "ok",
        "degenerate_history_metric": "warn" if history_status_counts["degenerate_metric"] > 0 else "ok",
        "quantile_degenerate": "warn" if quantile_degenerate_warn else "ok",
    }
    history_payload["history_stratification_hash_sha256"] = f"sha256:{_canonical_hash(history_payload)}"

    summary_payload: dict[str, Any] = {
        "schema_id": SECTION7A_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-7A skeleton package summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": str(threshold_bundle_payload.get("threshold_values_hash_sha256") or ""),
        "artifact_status": {
            "directionality_verdict": str(directionality_payload.get("verdict") or "insufficient"),
            "spark_flow_verdict": str(spark_payload.get("verdict") or "insufficient"),
            "pre_switch_tension_verdict": str(tension_payload.get("verdict") or "insufficient"),
            "history_status_counts": history_status_counts,
        },
        "replay_evidence_gate": {
            "replay_state_binding_evidence_present": replay_state_binding,
            "forward_replay_determinism_evidence_present": forward_replay,
            "evidence_scope": replay_scope,
        },
        "track_b_blockers": sorted(
            {
                "missing_artifact:perturb_results_v1",
                "missing_artifact:directionality_delta_payload_v1",
                "missing_artifact:switch_event_payload_v1",
                "missing_artifact:pre_switch_tension_payload_v1",
                "missing_artifact:history_condition_interaction_cells_v1",
                *tension_missing_assets,
            }
        ),
        "section11_checks": {
            "threshold_policy_present_hard_check_pass": True,
            "threshold_policy_expected_id_hard_check_pass": bool(
                not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
            ),
            "directionality_checks_pass": bool(directionality_payload["section11_checks"]["directionality_fail_closed_hard_check_pass"]),
            "spark_checks_pass": bool(spark_payload["section11_checks"]["no_synthetic_edges_hard_check_pass"]),
            "tension_checks_pass": bool(tension_payload["section11_checks"]["tension_fail_closed_hard_check_pass"]),
            "history_checks_pass": bool(history_payload["section11_checks"]["history_support_rule_hard_check_pass"]),
            "explore_boundary_hard_check_pass": str(hygiene.build_explore_only_header().get("schema_id") or "")
            == "v20_explore_output_header_v1",
        },
        "section12_watchlist": {
            "missing_perturb_assets": "warn",
            "quantile_degenerate": "warn" if quantile_degenerate_warn else "ok",
            "forward_replay_determinism_insufficient": "ok" if forward_replay else "warn",
            "narrative_overreach": "ok",
        },
    }
    summary_payload["section7a_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return directionality_payload, spark_payload, tension_payload, history_payload, summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("build-skeleton", help="Emit Section-7A skeleton artifacts.")
    p.add_argument("--feature-manifest", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--guardrail-a", type=Path, required=True)
    p.add_argument("--perturb-plan", type=Path, required=True)
    p.add_argument("--replay-evidence", type=Path, required=True)
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-skeleton":
        raise ValueError(f"Unsupported command: {args.cmd}")

    feature_manifest_path = _resolve(args.feature_manifest, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    guardrail_a_path = _resolve(args.guardrail_a, repo_root=ROOT)
    perturb_plan_path = _resolve(args.perturb_plan, repo_root=ROOT)
    replay_evidence_path = _resolve(args.replay_evidence, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    feature_manifest_payload = _load_json(feature_manifest_path)
    assignments_payload = _load_json(assignments_path)
    threshold_bundle_payload = _load_json(threshold_bundle_path)
    guardrail_a_payload = _load_json(guardrail_a_path)
    perturb_plan_payload = _load_json(perturb_plan_path)
    replay_evidence_payload = _load_json(replay_evidence_path)

    directionality_payload, spark_payload, tension_payload, history_payload, summary_payload = build_section7a_artifacts(
        feature_manifest_payload=feature_manifest_payload,
        feature_manifest_path=feature_manifest_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        guardrail_a_payload=guardrail_a_payload,
        guardrail_a_path=guardrail_a_path,
        perturb_plan_payload=perturb_plan_payload,
        perturb_plan_path=perturb_plan_path,
        replay_evidence_payload=replay_evidence_payload,
        replay_evidence_path=replay_evidence_path,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
    )

    reports = out_dir / "reports"
    directionality_path = reports / "directionality_tables_v0.json"
    spark_path = reports / "spark_flow_v0.json"
    tension_path = reports / "pre_switch_tension_v0.json"
    history_path = reports / "gic_history_stratification_report_v1.json"
    summary_path = reports / "section7a_skeleton_summary_v0.json"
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
                "history_pending_count": int((history_payload.get("status_counts") or {}).get("pending") or 0),
                "history_insufficient_data_count": int((history_payload.get("status_counts") or {}).get("insufficient_data") or 0),
                "forward_replay_determinism_evidence_present": bool(
                    summary_payload.get("replay_evidence_gate", {}).get("forward_replay_determinism_evidence_present")
                ),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
