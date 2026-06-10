#!/usr/bin/env python3
"""Paper-20 Section-9B: predictive + LOO model diagnostics artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DEFAULT_THRESHOLD_POLICY_ID = "v20_thresholds_v20b_v1"
DEFAULT_MIN_SAMPLES_PER_GIC = 8

PREDICTIVE_SCHEMA_ID = "predictive_model_metrics_v1"
LOO_SCHEMA_ID = "loo_model_metrics_v1"
SECTION9B_SUMMARY_SCHEMA_ID = "section9b_model_diagnostics_summary_v1"

MODEL_ID = "v20_group_mean_return_distance_l1_v1"
TARGET_METRIC_ID = "return_distance_l1"
FEATURE_KEYS: tuple[str, ...] = ("delta_type", "lane", "epsilon_label")
PREDICTIVE_ORDERING_POLICY_ID = "v20_predictive_row_sort_delta_lane_epsilon_runid_v1"
PREDICTIVE_RANDOMNESS_POLICY_ID = "v20_predictive_no_rng_v1"
LOO_SPLIT_POLICY_ID = "v20_loo_leave_one_run_out_per_gic_v1"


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


def _as_list_str(value: Any) -> list[str]:
    if not isinstance(value, list):
        return []
    out: list[str] = []
    seen: set[str] = set()
    for item in value:
        text = str(item).strip()
        if not text or text in seen:
            continue
        seen.add(text)
        out.append(text)
    return out


def _to_float(value: Any) -> float | None:
    try:
        num = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(num):
        return None
    return num


def _gic_key(*, landscape_id: str, gic_id: str) -> tuple[str, str]:
    return (str(landscape_id), str(gic_id))


def _threshold_context(threshold_bundle_payload: Mapping[str, Any]) -> tuple[str, str, str, str]:
    threshold_policy_id = str(threshold_bundle_payload.get("threshold_policy_id") or "")
    if not threshold_policy_id:
        raise ValueError("threshold_bundle.threshold_policy_id is required")
    threshold_values_hash = str(threshold_bundle_payload.get("threshold_values_hash_sha256") or "")
    families_any = threshold_bundle_payload.get("threshold_families")
    families = families_any if isinstance(families_any, Mapping) else {}
    model_family_any = families.get("model_generalization_thresholds")
    model_family = model_family_any if isinstance(model_family_any, Mapping) else {}
    calibration_status = str(model_family.get("calibration_status") or "insufficient")
    insufficient_reason = str(model_family.get("insufficient_reason") or "model_generalization_thresholds_not_calibrated")
    return threshold_policy_id, threshold_values_hash, calibration_status, insufficient_reason


def _assignments_index(assignments_payload: Mapping[str, Any]) -> dict[tuple[str, str], dict[str, Any]]:
    landscapes_any = assignments_payload.get("landscapes")
    landscapes = landscapes_any if isinstance(landscapes_any, list) else []
    if not landscapes:
        raise ValueError("gic_assignments.landscapes must be non-empty")

    index: dict[tuple[str, str], dict[str, Any]] = {}
    for landscape_any in landscapes:
        if not isinstance(landscape_any, Mapping):
            continue
        landscape_id = str(landscape_any.get("landscape_id") or "")
        if not landscape_id:
            continue
        assignments_any = landscape_any.get("assignments")
        assignments = assignments_any if isinstance(assignments_any, list) else []
        for row_any in assignments:
            if not isinstance(row_any, Mapping):
                continue
            row = dict(row_any)
            gic_id = str(row.get("gic_id") or f"gic_{int(row.get('cluster_index', 0))}")
            key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
            cur = index.setdefault(
                key,
                {
                    "landscape_id": landscape_id,
                    "gic_id": gic_id,
                    "cluster_index": int(row.get("cluster_index") or 0),
                    "n_runs_in_gic": 0,
                },
            )
            cur["n_runs_in_gic"] = int(cur["n_runs_in_gic"]) + 1
    if not index:
        raise ValueError("No landscape/GIC rows found in assignments")
    return index


def _collect_return_rows(perturb_return_payloads: Sequence[Mapping[str, Any]]) -> dict[tuple[str, str], list[dict[str, Any]]]:
    by_gic: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    for payload in perturb_return_payloads:
        records_any = payload.get("records")
        records = records_any if isinstance(records_any, list) else []
        for rec_any in records:
            if not isinstance(rec_any, Mapping):
                continue
            rec = dict(rec_any)
            landscape_id = str(rec.get("landscape_id") or "")
            gic_id = str(rec.get("gic_id") or "")
            if not landscape_id or not gic_id:
                continue
            target = _to_float(rec.get(TARGET_METRIC_ID))
            if target is None:
                continue
            row = {
                "run_id": str(rec.get("run_id") or ""),
                "delta_type": str(rec.get("delta_type") or ""),
                "lane": str(rec.get("lane") or ""),
                "epsilon_label": str(rec.get("epsilon_label") or ""),
                "target": target,
            }
            if not row["delta_type"] or not row["lane"] or not row["epsilon_label"]:
                continue
            key = _gic_key(landscape_id=landscape_id, gic_id=gic_id)
            dedupe = by_gic.setdefault(key, {})
            run_id = row["run_id"] or f"{row['delta_type']}::{row['lane']}::{row['epsilon_label']}::{len(dedupe)}"
            dedupe[run_id] = row

    out: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for key, dedupe in by_gic.items():
        rows = sorted(
            dedupe.values(),
            key=lambda item: (str(item["delta_type"]), str(item["lane"]), str(item["epsilon_label"]), str(item["run_id"])),
        )
        out[key] = rows
    return out


def _group_key(row: Mapping[str, Any]) -> tuple[str, str, str]:
    return (str(row["delta_type"]), str(row["lane"]), str(row["epsilon_label"]))


def _compute_metrics(y_true: Sequence[float], y_pred: Sequence[float]) -> dict[str, float | None]:
    n = len(y_true)
    if n == 0:
        return {"mae": None, "rmse": None, "r2": None}
    abs_err = [abs(a - b) for a, b in zip(y_true, y_pred)]
    sq_err = [(a - b) ** 2 for a, b in zip(y_true, y_pred)]
    mae = sum(abs_err) / float(n)
    rmse = math.sqrt(sum(sq_err) / float(n))
    mean_y = sum(y_true) / float(n)
    sst = sum((y - mean_y) ** 2 for y in y_true)
    r2 = None if sst <= 0.0 else (1.0 - (sum(sq_err) / sst))
    return {"mae": mae, "rmse": rmse, "r2": r2}


def _predict_group_mean(rows: Sequence[Mapping[str, Any]]) -> list[float]:
    sums: dict[tuple[str, str, str], float] = {}
    counts: dict[tuple[str, str, str], int] = {}
    for row in rows:
        key = _group_key(row)
        sums[key] = sums.get(key, 0.0) + float(row["target"])
        counts[key] = counts.get(key, 0) + 1
    global_mean = sum(float(row["target"]) for row in rows) / float(len(rows)) if rows else 0.0
    preds: list[float] = []
    for row in rows:
        key = _group_key(row)
        c = counts.get(key, 0)
        if c <= 0:
            preds.append(global_mean)
        else:
            preds.append(sums[key] / float(c))
    return preds


def _predict_group_mean_loo(rows: Sequence[Mapping[str, Any]]) -> list[float]:
    n = len(rows)
    if n == 0:
        return []
    sums: dict[tuple[str, str, str], float] = {}
    counts: dict[tuple[str, str, str], int] = {}
    total_sum = 0.0
    for row in rows:
        key = _group_key(row)
        target = float(row["target"])
        total_sum += target
        sums[key] = sums.get(key, 0.0) + target
        counts[key] = counts.get(key, 0) + 1

    preds: list[float] = []
    for row in rows:
        key = _group_key(row)
        target = float(row["target"])
        train_count = n - 1
        if train_count <= 0:
            preds.append(target)
            continue
        group_count = counts.get(key, 0) - 1
        if group_count > 0:
            pred = (sums.get(key, 0.0) - target) / float(group_count)
        else:
            pred = (total_sum - target) / float(train_count)
        preds.append(pred)
    return preds


def _model_records(
    *,
    gic_index: Mapping[tuple[str, str], Mapping[str, Any]],
    perturb_by_gic: Mapping[tuple[str, str], Sequence[Mapping[str, Any]]],
    min_samples_per_gic: int,
    calibration_status: str,
    calibration_insufficient_reason: str,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    predictive_records: list[dict[str, Any]] = []
    loo_records: list[dict[str, Any]] = []
    sorted_keys = sorted(gic_index.keys(), key=lambda item: (item[0], gic_index[item]["cluster_index"], item[1]))

    for key in sorted_keys:
        gic = dict(gic_index[key])
        rows = list(perturb_by_gic.get(key) or [])
        n_samples = len(rows)
        fit_status = "computed"
        loo_status = "computed"
        insufficient_reason = ""
        model_metrics: dict[str, Any] = {"mae": None, "rmse": None, "r2": None, "sample_count": n_samples}
        loo_metrics: dict[str, Any] = {"mae": None, "rmse": None, "r2": None, "sample_count": n_samples, "n_folds": n_samples}

        if n_samples == 0:
            fit_status = "insufficient"
            loo_status = "insufficient"
            insufficient_reason = "no_perturb_return_samples_for_gic"
        elif n_samples < int(min_samples_per_gic):
            fit_status = "insufficient"
            loo_status = "insufficient"
            insufficient_reason = f"insufficient_samples_for_predictive_fit:min_samples={int(min_samples_per_gic)}"
        else:
            targets = [float(item["target"]) for item in rows]
            insample_pred = _predict_group_mean(rows)
            loo_pred = _predict_group_mean_loo(rows)
            model_metrics = {**_compute_metrics(targets, insample_pred), "sample_count": n_samples}
            loo_metrics = {**_compute_metrics(targets, loo_pred), "sample_count": n_samples, "n_folds": n_samples}

        model_generalization_ok = "insufficient"
        if calibration_status == "calibrated" and loo_status == "computed":
            model_generalization_ok = "pending"

        predictive_records.append(
            {
                "landscape_id": str(gic["landscape_id"]),
                "gic_id": str(gic["gic_id"]),
                "cluster_index": int(gic["cluster_index"]),
                "n_runs_in_gic": int(gic["n_runs_in_gic"]),
                "predictive_model": {
                    "model_id": MODEL_ID,
                    "target_metric_id": TARGET_METRIC_ID,
                    "feature_keys": list(FEATURE_KEYS),
                    "fit_status": fit_status,
                    "sample_count": n_samples,
                    "grouping_policy_id": "v20_predictive_group_mean_lane_delta_epsilon_v1",
                    "ordering_policy_id": PREDICTIVE_ORDERING_POLICY_ID,
                    "randomness_policy_id": PREDICTIVE_RANDOMNESS_POLICY_ID,
                },
                "model_metrics": model_metrics,
                "model_generalization_ok": model_generalization_ok,
                "calibration_status": calibration_status,
                "insufficient_reason": insufficient_reason if fit_status != "computed" else "",
                "calibration_insufficient_reason": calibration_insufficient_reason if calibration_status != "calibrated" else "",
            }
        )

        loo_records.append(
            {
                "landscape_id": str(gic["landscape_id"]),
                "gic_id": str(gic["gic_id"]),
                "cluster_index": int(gic["cluster_index"]),
                "n_runs_in_gic": int(gic["n_runs_in_gic"]),
                "loo_metrics": loo_metrics,
                "status": loo_status,
                "loo_split_policy_id": LOO_SPLIT_POLICY_ID,
                "ordering_policy_id": PREDICTIVE_ORDERING_POLICY_ID,
                "randomness_policy_id": PREDICTIVE_RANDOMNESS_POLICY_ID,
                "model_generalization_ok": model_generalization_ok,
                "calibration_status": calibration_status,
                "insufficient_reason": insufficient_reason if loo_status != "computed" else "",
                "calibration_insufficient_reason": calibration_insufficient_reason if calibration_status != "calibrated" else "",
            }
        )

    return predictive_records, loo_records


def build_section9b_model_artifacts(
    *,
    threshold_bundle_payload: Mapping[str, Any],
    threshold_bundle_path: Path,
    assignments_payload: Mapping[str, Any],
    assignments_path: Path,
    perturb_return_payloads: Sequence[Mapping[str, Any]],
    perturb_return_paths: Sequence[Path],
    expected_threshold_policy_id: str | None,
    min_samples_per_gic: int,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    threshold_policy_id, threshold_values_hash, calibration_status, calibration_insufficient_reason = _threshold_context(
        threshold_bundle_payload
    )
    if expected_threshold_policy_id and threshold_policy_id != str(expected_threshold_policy_id):
        raise ValueError(
            "Unexpected threshold_policy_id: "
            f"expected={expected_threshold_policy_id!r} observed={threshold_policy_id!r}"
        )

    gic_index = _assignments_index(assignments_payload)
    perturb_by_gic = _collect_return_rows(perturb_return_payloads)
    predictive_records, loo_records = _model_records(
        gic_index=gic_index,
        perturb_by_gic=perturb_by_gic,
        min_samples_per_gic=int(min_samples_per_gic),
        calibration_status=calibration_status,
        calibration_insufficient_reason=calibration_insufficient_reason,
    )

    inputs = {
        "threshold_bundle_path": str(threshold_bundle_path),
        "threshold_bundle_hash_sha256": f"sha256:{_sha256_path(threshold_bundle_path)}",
        "assignments_path": str(assignments_path),
        "assignments_hash_sha256": f"sha256:{_sha256_path(assignments_path)}",
        "perturb_return_metric_paths": [str(path) for path in perturb_return_paths],
        "perturb_return_metric_hashes_sha256": [f"sha256:{_sha256_path(path)}" for path in perturb_return_paths],
    }

    predictive_payload: dict[str, Any] = {
        "schema_id": PREDICTIVE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9B predictive model metrics"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash,
        "target_metric_id": TARGET_METRIC_ID,
        "model_id": MODEL_ID,
        "ordering_policy_id": PREDICTIVE_ORDERING_POLICY_ID,
        "randomness_policy_id": PREDICTIVE_RANDOMNESS_POLICY_ID,
        "record_count": len(predictive_records),
        "records": predictive_records,
        "inputs": dict(inputs),
    }
    predictive_payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(predictive_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "record_count_hard_check_pass": int(predictive_payload["record_count"]) == len(predictive_records),
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
    }
    predictive_payload["section12_watchlist"] = {
        "model_overfit_risk": "warn" if calibration_status != "calibrated" else "ok",
        "low_support_clusters": "warn"
        if any(str(rec.get("insufficient_reason") or "").startswith("insufficient_samples_for_predictive_fit") for rec in predictive_records)
        else "ok",
        "narrative_overreach": "ok",
    }
    predictive_payload["predictive_model_metrics_hash_sha256"] = f"sha256:{_canonical_hash(predictive_payload)}"

    loo_payload: dict[str, Any] = {
        "schema_id": LOO_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9B LOO model metrics"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash,
        "target_metric_id": TARGET_METRIC_ID,
        "model_id": MODEL_ID,
        "loo_split_policy_id": LOO_SPLIT_POLICY_ID,
        "ordering_policy_id": PREDICTIVE_ORDERING_POLICY_ID,
        "randomness_policy_id": PREDICTIVE_RANDOMNESS_POLICY_ID,
        "record_count": len(loo_records),
        "records": loo_records,
        "inputs": dict(inputs),
    }
    loo_payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(loo_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "record_count_hard_check_pass": int(loo_payload["record_count"]) == len(loo_records),
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
    }
    loo_payload["section12_watchlist"] = {
        "model_overfit_risk": "warn" if calibration_status != "calibrated" else "ok",
        "insufficient_loo_support": "warn" if any(str(rec.get("status") or "") != "computed" for rec in loo_records) else "ok",
        "narrative_overreach": "ok",
    }
    loo_payload["loo_model_metrics_hash_sha256"] = f"sha256:{_canonical_hash(loo_payload)}"

    computed_predictive = sum(1 for rec in predictive_records if str((rec.get("predictive_model") or {}).get("fit_status") or "") == "computed")
    computed_loo = sum(1 for rec in loo_records if str(rec.get("status") or "") == "computed")
    unresolved_blockers = []
    if calibration_status != "calibrated":
        unresolved_blockers.append("uncalibrated_threshold_family:model_generalization_thresholds")
    if computed_predictive == 0:
        unresolved_blockers.append("no_computed_predictive_rows")
    if computed_loo == 0:
        unresolved_blockers.append("no_computed_loo_rows")

    summary_payload: dict[str, Any] = {
        "schema_id": SECTION9B_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-9B predictive/LOO summary"),
        "threshold_policy_id": threshold_policy_id,
        "threshold_values_hash_sha256": threshold_values_hash,
        "calibration_status": calibration_status,
        "n_predictive_records": len(predictive_records),
        "n_predictive_rows_computed": computed_predictive,
        "n_loo_records": len(loo_records),
        "n_loo_rows_computed": computed_loo,
        "model_generalization_ok": "insufficient" if calibration_status != "calibrated" else "pending",
        "track_b_blockers": sorted(unresolved_blockers),
        "inputs": {
            **inputs,
            "predictive_model_metrics_schema_id": PREDICTIVE_SCHEMA_ID,
            "loo_model_metrics_schema_id": LOO_SCHEMA_ID,
            "loo_split_policy_id": LOO_SPLIT_POLICY_ID,
            "ordering_policy_id": PREDICTIVE_ORDERING_POLICY_ID,
            "randomness_policy_id": PREDICTIVE_RANDOMNESS_POLICY_ID,
        },
    }
    summary_payload["section11_checks"] = {
        "explore_boundary_hard_check_pass": str(summary_payload["explore_only_header"].get("schema_id") or "")
        == "v20_explore_output_header_v1",
        "threshold_policy_expected_id_hard_check_pass": bool(
            not expected_threshold_policy_id or threshold_policy_id == str(expected_threshold_policy_id)
        ),
        "loo_authoritative_guard_hard_check_pass": bool(computed_predictive == 0 or computed_loo > 0),
        "model_generalization_fail_closed_hard_check_pass": str(summary_payload["model_generalization_ok"] or "insufficient")
        in {"insufficient", "pending"},
    }
    summary_payload["section12_watchlist"] = {
        "model_overfit_risk": "warn" if calibration_status != "calibrated" else "ok",
        "narrative_overreach": "ok",
    }
    summary_payload["section9b_summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"

    return predictive_payload, loo_payload, summary_payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("build-model-artifacts", help="Emit Section-9B predictive/LOO artifacts.")
    p.add_argument("--threshold-bundle", type=Path, required=True)
    p.add_argument("--gic-assignments", type=Path, required=True)
    p.add_argument("--perturb-return-metrics", type=Path, required=True, action="append")
    p.add_argument("--out-dir", type=Path, required=True)
    p.add_argument("--expected-threshold-policy-id", type=str, default=DEFAULT_THRESHOLD_POLICY_ID)
    p.add_argument("--min-samples-per-gic", type=int, default=DEFAULT_MIN_SAMPLES_PER_GIC)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-model-artifacts":
        raise ValueError(f"Unsupported command: {args.cmd}")

    threshold_bundle_path = _resolve(args.threshold_bundle, repo_root=ROOT)
    assignments_path = _resolve(args.gic_assignments, repo_root=ROOT)
    perturb_return_paths = [_resolve(path, repo_root=ROOT) for path in args.perturb_return_metrics]
    out_dir = _resolve(args.out_dir, repo_root=ROOT)

    threshold_bundle_payload = _load_json(threshold_bundle_path)
    assignments_payload = _load_json(assignments_path)
    perturb_return_payloads = [_load_json(path) for path in perturb_return_paths]

    predictive_payload, loo_payload, summary_payload = build_section9b_model_artifacts(
        threshold_bundle_payload=threshold_bundle_payload,
        threshold_bundle_path=threshold_bundle_path,
        assignments_payload=assignments_payload,
        assignments_path=assignments_path,
        perturb_return_payloads=perturb_return_payloads,
        perturb_return_paths=perturb_return_paths,
        expected_threshold_policy_id=str(args.expected_threshold_policy_id),
        min_samples_per_gic=int(args.min_samples_per_gic),
    )

    reports = out_dir / "reports"
    predictive_path = reports / "predictive_model_metrics_v1.json"
    loo_path = reports / "loo_model_metrics_v1.json"
    summary_path = reports / "section9b_model_diagnostics_summary_v1.json"
    _write_json(predictive_path, predictive_payload)
    _write_json(loo_path, loo_payload)
    _write_json(summary_path, summary_payload)

    print(
        json.dumps(
            {
                "status": "ok",
                "artifacts": {
                    "predictive_model_metrics": str(predictive_path),
                    "loo_model_metrics": str(loo_path),
                    "summary": str(summary_path),
                },
                "threshold_policy_id": str(summary_payload.get("threshold_policy_id") or ""),
                "n_predictive_rows_computed": int(summary_payload.get("n_predictive_rows_computed") or 0),
                "n_loo_rows_computed": int(summary_payload.get("n_loo_rows_computed") or 0),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
