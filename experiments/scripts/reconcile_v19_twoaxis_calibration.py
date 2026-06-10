#!/usr/bin/env python3
"""Section-4C two-axis reconciliation for v19 calibration bundles."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.scripts import build_v19_calibration_bundle as builder
from experiments.scripts import p19_guardrails as guard


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("quantile requires a non-empty value list")
    ordered = sorted(float(v) for v in values)
    q_clamped = min(max(float(q), 0.0), 1.0)
    rank = int(math.ceil(q_clamped * len(ordered)))
    idx = max(0, min(len(ordered) - 1, rank - 1))
    return float(ordered[idx])


def _as_finite_float(value: Any, *, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label}: expected finite numeric value")
    out = float(value)
    if not math.isfinite(out):
        raise ValueError(f"{label}: expected finite numeric value")
    return out


def _prefixed_records(
    *,
    records: Sequence[Mapping[str, Any]],
    axis_label: str,
) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in records:
        run_id = str(item.get("run_id") or "").strip()
        if not run_id:
            raise ValueError(f"{axis_label}: missing run_id in record")
        prefixed = f"{axis_label}__{run_id}"
        if prefixed in seen:
            raise ValueError(f"{axis_label}: duplicate prefixed run_id detected: {prefixed}")
        seen.add(prefixed)
        row = dict(item)
        row["run_id"] = prefixed
        row["axis_label"] = axis_label
        row["original_run_id"] = run_id
        out.append(row)
    return out


def _bundle_pin_payload(bundle: Mapping[str, Any]) -> dict[str, Any]:
    schema_versions = bundle.get("schema_versions")
    if not isinstance(schema_versions, Mapping):
        schema_versions = {}
    return {
        "sim_family": str(bundle.get("sim_family") or ""),
        "device_class": str(bundle.get("device_class") or ""),
        "guard_schema_version": str(schema_versions.get("guard_schema_version") or ""),
        "metric_reg_policy_id": str(schema_versions.get("metric_reg_policy_id") or ""),
        "K_reg_policy_id": str(schema_versions.get("K_reg_policy_id") or ""),
        "v_guard_quantile_method": str(schema_versions.get("v_guard_quantile_method") or ""),
        "J_guard_step_witness_stage": str(schema_versions.get("J_guard_step_witness_stage") or ""),
        "v_guard_step_witness_stage": str(schema_versions.get("v_guard_step_witness_stage") or ""),
        "metric_reg_step_witness_stage": str(schema_versions.get("metric_reg_step_witness_stage") or ""),
        "K_reg_step_witness_stage": str(schema_versions.get("K_reg_step_witness_stage") or ""),
    }


def _compare_bundle_pins(
    *,
    bundle_a: Mapping[str, Any],
    bundle_b: Mapping[str, Any],
) -> list[dict[str, Any]]:
    mismatches: list[dict[str, Any]] = []
    pins_a = _bundle_pin_payload(bundle_a)
    pins_b = _bundle_pin_payload(bundle_b)
    for key in sorted(set(pins_a.keys()) | set(pins_b.keys())):
        a_val = pins_a.get(key)
        b_val = pins_b.get(key)
        if a_val != b_val:
            mismatches.append({"key": key, "bundle_a": a_val, "bundle_b": b_val})
    return mismatches


def _metric_stats(rows: Sequence[Mapping[str, Any]], metric: str) -> dict[str, float]:
    values: list[float] = []
    for idx, row in enumerate(rows):
        values.append(_as_finite_float(row.get(metric), label=f"rows[{idx}].{metric}"))
    return {
        "count": float(len(values)),
        "p95": _nearest_rank_quantile(values, 0.95),
        "p99": _nearest_rank_quantile(values, 0.99),
        "max": max(values),
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root-a", action="append", type=Path, required=True)
    parser.add_argument("--run-root-b", action="append", type=Path, required=True)
    parser.add_argument("--bundle-a", type=Path, required=True)
    parser.add_argument("--bundle-b", type=Path, required=True)
    parser.add_argument("--axis-a-label", type=str, default="fixed_dx_vary_L")
    parser.add_argument("--axis-b-label", type=str, default="fixed_L_vary_dx")
    parser.add_argument("--policy-id", type=str, default="p19_claim_calibration_policy_v3")
    parser.add_argument("--recipe-id", type=str, default="v1_percentile95")
    parser.add_argument("--bundle-id", type=str, default="")
    parser.add_argument(
        "--out-root",
        type=Path,
        default=ROOT / "outputs" / "v19-calibration-s4c" / "s4c-twoaxis-merged",
    )
    parser.add_argument("--allow-overwrite", action="store_true")
    parser.add_argument("--expected-device-class", choices=("cuda", "cpu"), default="cuda")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_reports = args.out_root / "reports"
    out_reports.mkdir(parents=True, exist_ok=True)

    bundle_a = _load_json(args.bundle_a)
    bundle_b = _load_json(args.bundle_b)
    bundle_pin_mismatches = _compare_bundle_pins(bundle_a=bundle_a, bundle_b=bundle_b)

    records_a_raw = builder.collect_run_records(args.run_root_a)
    records_b_raw = builder.collect_run_records(args.run_root_b)

    device_errors_a = builder.validate_device_class_contract(
        records_a_raw,
        expected_device_class=str(args.expected_device_class),
        allow_mixed_device_classes=False,
    )
    device_errors_b = builder.validate_device_class_contract(
        records_b_raw,
        expected_device_class=str(args.expected_device_class),
        allow_mixed_device_classes=False,
    )

    semantic_errors_a, semantic_mismatches_a = builder.validate_semantic_pin_contract(records_a_raw)
    semantic_errors_b, semantic_mismatches_b = builder.validate_semantic_pin_contract(records_b_raw)

    records_a = _prefixed_records(records=records_a_raw, axis_label=str(args.axis_a_label))
    records_b = _prefixed_records(records=records_b_raw, axis_label=str(args.axis_b_label))
    merged_records = sorted(
        [*records_a, *records_b],
        key=lambda item: (
            int((item.get("run_summary") or {}).get("nx") or 0),
            float((item.get("run_summary") or {}).get("dx") or 0.0),
            int((item.get("run_summary") or {}).get("seed") or 0),
            str(item.get("run_id") or ""),
        ),
    )
    merged_device_errors = builder.validate_device_class_contract(
        merged_records,
        expected_device_class=str(args.expected_device_class),
        allow_mixed_device_classes=False,
    )
    merged_semantic_errors, merged_semantic_mismatches = builder.validate_semantic_pin_contract(merged_records)

    preflight_errors = [
        *device_errors_a,
        *device_errors_b,
        *semantic_errors_a,
        *semantic_errors_b,
        *merged_device_errors,
        *merged_semantic_errors,
    ]
    if bundle_pin_mismatches:
        preflight_errors.append("bundle semantic pin mismatch detected between axis bundles")

    preflight_payload = {
        "schema_id": "v19_twoaxis_reconciliation_preflight_v1",
        "bundle_a_path": str(args.bundle_a),
        "bundle_b_path": str(args.bundle_b),
        "run_roots_a": [str(path.resolve()) for path in args.run_root_a],
        "run_roots_b": [str(path.resolve()) for path in args.run_root_b],
        "bundle_pin_mismatches": bundle_pin_mismatches,
        "semantic_mismatches_a": semantic_mismatches_a,
        "semantic_mismatches_b": semantic_mismatches_b,
        "merged_semantic_mismatches": merged_semantic_mismatches,
        "errors": preflight_errors,
    }
    _write_json(out_reports / "v19_twoaxis_preflight.json", preflight_payload)
    if preflight_errors:
        raise ValueError("Section-4C preflight failed: " + "; ".join(preflight_errors))

    bundle_id = str(args.bundle_id or "").strip() or builder.suggest_next_bundle_id()
    bundle = builder.build_bundle(
        records=merged_records,
        bundle_id=bundle_id,
        policy_id=str(args.policy_id),
        recipe_id=str(args.recipe_id),
        q_warn=0.95,
        q_invalid=0.99,
    )
    schema_errors = guard.validate_v19_calibration_bundle(bundle)
    if schema_errors:
        raise ValueError("merged bundle failed schema validation: " + "; ".join(schema_errors))
    integrity_errors = builder.validate_bundle_integrity(bundle=bundle, records=merged_records)
    if integrity_errors:
        raise ValueError("merged bundle integrity failed: " + "; ".join(integrity_errors))

    expected_axes = {"fixed_dx_vary_L", "fixed_L_vary_dx"}
    observed_axes = {str(item) for item in (bundle.get("calibration_axes") or [])}
    if observed_axes != expected_axes:
        raise ValueError(
            "merged bundle axis inference mismatch: "
            f"expected={sorted(expected_axes)} observed={sorted(observed_axes)}"
        )
    if str(bundle.get("calibration_confidence") or "") != "high":
        raise ValueError(
            "merged bundle confidence must be 'high' for two-axis reconciliation: "
            f"observed={bundle.get('calibration_confidence')!r}"
        )

    rows = builder.build_calibration_table(merged_records)
    meta_by_prefixed_id = {
        str(item.get("run_id") or ""): {
            "axis_label": str(item.get("axis_label") or ""),
            "original_run_id": str(item.get("original_run_id") or ""),
        }
        for item in merged_records
    }
    for row in rows:
        run_id = str(row.get("run_id") or "")
        meta = meta_by_prefixed_id.get(run_id) or {}
        row["axis_label"] = str(meta.get("axis_label") or "")
        row["original_run_id"] = str(meta.get("original_run_id") or "")
    _write_json(out_reports / "v19_calibration_table.json", {"rows": rows})

    thresholds_a = bundle_a.get("thresholds")
    thresholds_b = bundle_b.get("thresholds")
    thresholds_merged = bundle.get("thresholds")
    if not isinstance(thresholds_a, Mapping) or not isinstance(thresholds_b, Mapping) or not isinstance(
        thresholds_merged, Mapping
    ):
        raise ValueError("threshold payload missing in one of the reconciliation bundles")
    rows_a = [row for row in rows if str(row.get("axis_label") or "") == str(args.axis_a_label)]
    rows_b = [row for row in rows if str(row.get("axis_label") or "") == str(args.axis_b_label)]
    metric_comparison: list[dict[str, Any]] = []
    for metric in builder.CALIBRATION_METRICS:
        payload_a = thresholds_a.get(metric) or {}
        payload_b = thresholds_b.get(metric) or {}
        payload_m = thresholds_merged.get(metric) or {}
        warn_a = float(payload_a.get("warn") or 0.0)
        warn_b = float(payload_b.get("warn") or 0.0)
        invalid_a = float(payload_a.get("invalid") or 0.0)
        invalid_b = float(payload_b.get("invalid") or 0.0)
        warn_m = float(payload_m.get("warn") or 0.0)
        invalid_m = float(payload_m.get("invalid") or 0.0)
        axis_warn_max = max(warn_a, warn_b)
        axis_invalid_max = max(invalid_a, invalid_b)
        eps = 1e-12
        if bool(payload_m.get("enabled", False)):
            if (warn_m + eps) < axis_warn_max or (invalid_m + eps) < axis_invalid_max:
                recommendation = "review_tighter_than_axis_max"
            elif warn_m > (axis_warn_max + eps) or invalid_m > (axis_invalid_max + eps):
                recommendation = "merged_threshold_relaxed_vs_axis_max"
            else:
                recommendation = "merged_threshold_matches_axis_max"
        else:
            recommendation = "keep_disabled_pending_velocity_gate_decision"
        metric_comparison.append(
            {
                "metric": metric,
                "axis_a": {
                    "p95": _metric_stats(rows_a, metric)["p95"],
                    "p99": _metric_stats(rows_a, metric)["p99"],
                    "max": _metric_stats(rows_a, metric)["max"],
                    "warn": warn_a,
                    "invalid": invalid_a,
                    "enabled": bool(payload_a.get("enabled", False)),
                },
                "axis_b": {
                    "p95": _metric_stats(rows_b, metric)["p95"],
                    "p99": _metric_stats(rows_b, metric)["p99"],
                    "max": _metric_stats(rows_b, metric)["max"],
                    "warn": warn_b,
                    "invalid": invalid_b,
                    "enabled": bool(payload_b.get("enabled", False)),
                },
                "merged": {
                    "p95": _metric_stats(rows, metric)["p95"],
                    "p99": _metric_stats(rows, metric)["p99"],
                    "max": _metric_stats(rows, metric)["max"],
                    "warn": warn_m,
                    "invalid": invalid_m,
                    "enabled": bool(payload_m.get("enabled", False)),
                },
                "axis_warn_max": axis_warn_max,
                "axis_invalid_max": axis_invalid_max,
                "recommendation": recommendation,
            }
        )
    reconciliation_payload = {
        "schema_id": "v19_twoaxis_reconciliation_report_v1",
        "bundle_a": {
            "bundle_id": str(bundle_a.get("bundle_id") or ""),
            "policy_id": str(bundle_a.get("policy_id") or ""),
            "path": str(args.bundle_a),
            "sha256": _sha256_path(args.bundle_a),
            "run_count": int(bundle_a.get("n_runs_total") or len(rows_a)),
        },
        "bundle_b": {
            "bundle_id": str(bundle_b.get("bundle_id") or ""),
            "policy_id": str(bundle_b.get("policy_id") or ""),
            "path": str(args.bundle_b),
            "sha256": _sha256_path(args.bundle_b),
            "run_count": int(bundle_b.get("n_runs_total") or len(rows_b)),
        },
        "merged_bundle_id": str(bundle.get("bundle_id") or ""),
        "merged_policy_id": str(bundle.get("policy_id") or ""),
        "merged_run_count": int(len(rows)),
        "metric_comparison": metric_comparison,
    }
    _write_json(out_reports / "v19_twoaxis_reconciliation_report.json", reconciliation_payload)

    bundle_path = guard.V19_GOLDEN_CALIBRATION_DIR / f"{bundle_id}.json"
    builder._assert_bundle_write_allowed(bundle_path=bundle_path, allow_overwrite=bool(args.allow_overwrite))
    bundle_path = guard.write_v19_calibration_bundle(bundle=bundle, bundle_id=bundle_id)
    record_payload = {
        "schema_id": "v19_twoaxis_bundle_build_record_v1",
        "bundle_id": str(bundle_id),
        "policy_id": str(args.policy_id),
        "recipe_id": str(args.recipe_id),
        "run_count_axis_a": int(len(rows_a)),
        "run_count_axis_b": int(len(rows_b)),
        "run_count_total": int(len(rows)),
        "bundle_path": str(bundle_path),
        "bundle_hash": guard.calibration_bundle_hash(bundle),
        "calibration_table_path": str(out_reports / "v19_calibration_table.json"),
        "preflight_path": str(out_reports / "v19_twoaxis_preflight.json"),
        "reconciliation_report_path": str(out_reports / "v19_twoaxis_reconciliation_report.json"),
        "source_bundles": {
            "bundle_a_id": str(bundle_a.get("bundle_id") or ""),
            "bundle_b_id": str(bundle_b.get("bundle_id") or ""),
            "bundle_a_sha256": _sha256_path(args.bundle_a),
            "bundle_b_sha256": _sha256_path(args.bundle_b),
        },
    }
    _write_json(out_reports / "v19_calibration_bundle_build_record.json", record_payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "bundle_id": bundle_id,
                "bundle_path": str(bundle_path),
                "run_count": int(len(rows)),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
