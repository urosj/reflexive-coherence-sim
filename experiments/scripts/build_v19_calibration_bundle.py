#!/usr/bin/env python3
"""Build and verify a frozen v19 calibration bundle from simulator-native run_summary files."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.scripts import p19_guardrails as guard


DEFAULT_BUNDLE_ID_PREFIX = "v19_claim_calibration_bundle_v"
CALIBRATION_METRICS = (
    "J_guard_severity_mean",
    "J_guard_severity_p95",
    "dt_adv_fallback_fraction",
    "C_emergency_fallback_frac",
    "v_guard_severity_mean",
    "v_guard_severity_p95",
)
OPTIONAL_DISABLED_BY_DEFAULT = {
    "v_guard_severity_mean",
    "v_guard_severity_p95",
}
REQUIRED_NATIVE_METRICS = (
    "J_guard_severity_mean",
    "J_guard_severity_p95",
    "dt_adv_fallback_fraction",
    "C_emergency_fallback_frac",
)
REQUIRED_RUN_SUMMARY_KEYS = (
    "run_id",
    "seed",
    "nx",
    "ny",
    "dx",
    "steps",
    "sim_family",
    "sim_version",
    "sim_script_name",
    "sim_script_hash",
    "sim_device",
    "guard_schema_version",
    "metric_reg_policy_id",
    "K_reg_policy_id",
    "J_guard_step_witness_stage",
    "metric_reg_step_witness_stage",
    "K_reg_step_witness_stage",
)
USED_NATIVE_METRIC_SET = set(CALIBRATION_METRICS)
UNIT_INTERVAL_CALIBRATION_METRICS = frozenset(CALIBRATION_METRICS)
SEMANTIC_PIN_KEYS = (
    "sim_family",
    "sim_version",
    "sim_script_name",
    "sim_script_hash",
    "sim_device",
    "guard_schema_version",
    "metric_reg_policy_id",
    "K_reg_policy_id",
    "v_guard_quantile_method",
    "J_guard_step_witness_stage",
    "v_guard_step_witness_stage",
    "metric_reg_step_witness_stage",
    "K_reg_step_witness_stage",
)


def _nearest_rank_quantile(values: Sequence[float], q: float) -> float:
    if not values:
        raise ValueError("quantile requires at least one value")
    q_clamped = min(max(float(q), 0.0), 1.0)
    ordered = sorted(float(v) for v in values)
    rank = int(math.ceil(q_clamped * len(ordered)))
    index = max(0, min(len(ordered) - 1, rank - 1))
    return float(ordered[index])


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _find_run_dirs(run_roots: Sequence[Path]) -> list[Path]:
    dirs: list[Path] = []
    for root in run_roots:
        root_resolved = root.resolve()
        if (root_resolved / "run_summary.json").exists():
            dirs.append(root_resolved)
            continue
        children = sorted(path for path in root_resolved.iterdir() if path.is_dir())
        for child in children:
            if (child / "run_summary.json").exists():
                dirs.append(child.resolve())
    unique_sorted = sorted({path for path in dirs}, key=lambda item: str(item))
    return unique_sorted


def validate_run_summary_contract(
    *,
    run_summary: Mapping[str, Any],
    run_summary_path: Path,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    for key in REQUIRED_RUN_SUMMARY_KEYS:
        value = run_summary.get(key)
        if value is None:
            errors.append(f"missing required run_summary key: {key}")
            continue
        if isinstance(value, str) and not value.strip():
            errors.append(f"required run_summary key must be non-empty string: {key}")
    if str(run_summary.get("sim_family") or "") != "v19":
        errors.append("sim_family must be 'v19' in calibration run_summary")
    sim_device = str(run_summary.get("sim_device") or "").strip().lower()
    if sim_device not in {"cuda", "cpu"}:
        errors.append("sim_device must be one of {'cuda','cpu'}")
    if str(run_summary.get("guard_schema_version") or "") != guard.V19_GUARD_SCHEMA_VERSION:
        errors.append(
            "guard_schema_version mismatch in calibration run_summary: "
            f"expected={guard.V19_GUARD_SCHEMA_VERSION!r} observed={str(run_summary.get('guard_schema_version') or '')!r}"
        )
    for key in REQUIRED_NATIVE_METRICS:
        value = run_summary.get(key)
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            errors.append(f"required native calibration metric must be numeric: {key}")
            continue
        if not math.isfinite(float(value)):
            errors.append(f"required native calibration metric must be finite: {key}")
    ignored_candidates: list[str] = []
    for key in sorted(run_summary.keys()):
        key_s = str(key)
        if key_s in USED_NATIVE_METRIC_SET:
            continue
        if (
            key_s.endswith("_severity_mean")
            or key_s.endswith("_severity_p95")
            or key_s.endswith("_fallback_fraction")
            or key_s.endswith("_fallback_frac")
        ):
            ignored_candidates.append(key_s)
    return errors, ignored_candidates


def validate_device_class_contract(
    records: Sequence[Mapping[str, Any]],
    *,
    expected_device_class: str = "cuda",
    allow_mixed_device_classes: bool = False,
) -> list[str]:
    observed_by_run: dict[str, str] = {}
    for record in records:
        run_id = str(record.get("run_id") or "")
        summary = record.get("run_summary")
        if not isinstance(summary, Mapping):
            continue
        observed = str(summary.get("sim_device") or "").strip().lower()
        if observed:
            observed_by_run[run_id] = observed
    observed_set = {value for value in observed_by_run.values()}
    errors: list[str] = []
    if not observed_set:
        errors.append("no sim_device values available in run summaries")
        return errors
    if not allow_mixed_device_classes and len(observed_set) > 1:
        errors.append(
            "mixed sim_device classes are not allowed: "
            + ", ".join(f"{run_id}={device}" for run_id, device in sorted(observed_by_run.items()))
        )
    expected = str(expected_device_class or "").strip().lower()
    if expected and expected not in observed_set:
        errors.append(
            f"expected sim_device={expected!r} but observed={sorted(observed_set)!r}"
        )
    return errors


def validate_semantic_pin_contract(
    records: Sequence[Mapping[str, Any]],
    *,
    pin_keys: Sequence[str] = SEMANTIC_PIN_KEYS,
) -> tuple[list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    mismatches: list[dict[str, Any]] = []
    if not records:
        errors.append("no records provided for semantic pin validation")
        return errors, mismatches
    first_summary = records[0].get("run_summary")
    if not isinstance(first_summary, Mapping):
        errors.append("first record missing run_summary for semantic pin validation")
        return errors, mismatches
    expected_by_key = {str(key): first_summary.get(str(key)) for key in pin_keys}
    for record in records:
        run_id = str(record.get("run_id") or "")
        summary = record.get("run_summary")
        if not isinstance(summary, Mapping):
            errors.append(f"run_id={run_id} missing run_summary for semantic pin validation")
            continue
        for key in pin_keys:
            key_s = str(key)
            observed = summary.get(key_s)
            expected = expected_by_key.get(key_s)
            if observed != expected:
                mismatches.append(
                    {
                        "run_id": run_id,
                        "key": key_s,
                        "expected": expected,
                        "observed": observed,
                    }
                )
    if mismatches:
        preview = "; ".join(
            f"run_id={item['run_id']} key={item['key']} expected={item['expected']!r} observed={item['observed']!r}"
            for item in mismatches[:8]
        )
        errors.append(f"semantic pin mismatch detected: {preview}")
    return errors, mismatches


def collect_run_records(run_roots: Sequence[Path]) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    for run_dir in _find_run_dirs(run_roots):
        run_summary_path = run_dir / "run_summary.json"
        run_summary = _load_json(run_summary_path)
        errors, ignored_candidates = validate_run_summary_contract(
            run_summary=run_summary,
            run_summary_path=run_summary_path,
        )
        if errors:
            rejected.append(
                {
                    "run_id": str(run_summary.get("run_id") or run_dir.name),
                    "run_summary_path": str(run_summary_path),
                    "errors": list(errors),
                }
            )
            continue
        run_id = str(run_summary.get("run_id") or run_dir.name)
        run_summary_hash = guard.calibration_bundle_hash(run_summary)
        sim_identity_hash = guard.calibration_bundle_hash(
            {
                "sim_family": str(run_summary.get("sim_family") or ""),
                "sim_version": str(run_summary.get("sim_version") or ""),
                "sim_script_name": str(run_summary.get("sim_script_name") or ""),
                "sim_script_hash": str(run_summary.get("sim_script_hash") or ""),
                "guard_schema_version": str(run_summary.get("guard_schema_version") or ""),
            }
        )
        records.append(
            {
                "run_id": run_id,
                "run_dir": str(run_dir),
                "run_summary_path": str(run_summary_path),
                "run_summary_hash": run_summary_hash,
                "sim_identity_hash": sim_identity_hash,
                "run_summary": run_summary,
                "ignored_calibration_candidates": ignored_candidates,
            }
        )
    if rejected:
        details = "; ".join(
            f"run_id={item['run_id']} errors={','.join(item['errors'])}" for item in rejected
        )
        raise ValueError(f"Rejected calibration run_summary rows: {details}")
    records.sort(key=lambda item: str(item["run_id"]))
    return records


def derive_thresholds(
    records: Sequence[Mapping[str, Any]],
    *,
    q_warn: float,
    q_invalid: float,
) -> dict[str, dict[str, Any]]:
    thresholds: dict[str, dict[str, Any]] = {}
    for metric_name in CALIBRATION_METRICS:
        values: list[float] = []
        for record in records:
            summary = record.get("run_summary")
            if not isinstance(summary, Mapping):
                continue
            raw_value = summary.get(metric_name)
            if isinstance(raw_value, bool):
                continue
            if isinstance(raw_value, (int, float)):
                value = float(raw_value)
                if math.isfinite(value):
                    values.append(value)
        if not values:
            continue
        warn = _nearest_rank_quantile(values, q_warn)
        invalid = max(warn, _nearest_rank_quantile(values, q_invalid))
        enabled = metric_name not in OPTIONAL_DISABLED_BY_DEFAULT
        thresholds[metric_name] = {
            "warn": float(warn),
            "invalid": float(invalid),
            "enabled": bool(enabled),
        }
    return thresholds


def validate_threshold_contract(thresholds: Mapping[str, Mapping[str, Any]]) -> list[str]:
    errors: list[str] = []
    for metric_name, payload in sorted(thresholds.items()):
        if not isinstance(payload, Mapping):
            errors.append(f"threshold payload must be an object: {metric_name}")
            continue
        warn_raw = payload.get("warn")
        invalid_raw = payload.get("invalid")
        enabled_raw = payload.get("enabled")
        if isinstance(warn_raw, bool) or not isinstance(warn_raw, (int, float)):
            errors.append(f"threshold warn must be numeric: {metric_name}")
            continue
        if isinstance(invalid_raw, bool) or not isinstance(invalid_raw, (int, float)):
            errors.append(f"threshold invalid must be numeric: {metric_name}")
            continue
        warn = float(warn_raw)
        invalid = float(invalid_raw)
        if not math.isfinite(warn) or not math.isfinite(invalid):
            errors.append(f"threshold warn/invalid must be finite: {metric_name}")
            continue
        if warn > invalid:
            errors.append(
                f"threshold monotonicity violation for {metric_name}: warn={warn} invalid={invalid}"
            )
        if metric_name in UNIT_INTERVAL_CALIBRATION_METRICS:
            if not (0.0 <= warn <= 1.0):
                errors.append(f"threshold warn out of [0,1]: {metric_name}={warn}")
            if not (0.0 <= invalid <= 1.0):
                errors.append(f"threshold invalid out of [0,1]: {metric_name}={invalid}")
        if not isinstance(enabled_raw, bool):
            errors.append(f"threshold enabled must be bool: {metric_name}")
    return errors


def infer_calibration_axes(envelopes: Sequence[Mapping[str, Any]]) -> tuple[list[str], str]:
    dx_to_lx: dict[float, set[float]] = {}
    lx_to_dx: dict[float, set[float]] = {}
    for item in envelopes:
        if not isinstance(item, Mapping):
            continue
        dx = round(float(item.get("dx") or 0.0), 12)
        lx = round(float(item.get("nx") or 0) * float(item.get("dx") or 0.0), 12)
        dx_to_lx.setdefault(dx, set()).add(lx)
        lx_to_dx.setdefault(lx, set()).add(dx)
    axes: list[str] = []
    if any(len(values) > 1 for values in dx_to_lx.values()):
        axes.append("fixed_dx_vary_L")
    if any(len(values) > 1 for values in lx_to_dx.values()):
        axes.append("fixed_L_vary_dx")
    confidence = "high" if len(axes) >= 2 else "partial"
    return axes, confidence


def build_bundle(
    *,
    records: Sequence[Mapping[str, Any]],
    bundle_id: str,
    policy_id: str,
    recipe_id: str,
    q_warn: float,
    q_invalid: float,
) -> dict[str, Any]:
    if not records:
        raise ValueError("cannot build calibration bundle from empty run set")
    thresholds = derive_thresholds(records, q_warn=q_warn, q_invalid=q_invalid)
    if not thresholds:
        raise ValueError("no calibration thresholds could be derived from run summaries")
    threshold_errors = validate_threshold_contract(thresholds)
    if threshold_errors:
        raise ValueError("derived threshold contract failed: " + "; ".join(threshold_errors))
    envelopes: list[dict[str, Any]] = []
    envelope_keys: set[tuple[int, int, float, int]] = set()
    seeds: set[int] = set()
    schema_versions: dict[str, Any] = {}
    created_from_runs: list[dict[str, Any]] = []
    for record in records:
        summary = record.get("run_summary") or {}
        if isinstance(summary.get("seed"), int):
            seeds.add(int(summary["seed"]))
        envelope = {
            "nx": int(summary.get("nx") or 0),
            "ny": int(summary.get("ny") or 0),
            "dx": float(summary.get("dx") or 0.0),
            "steps": int(summary.get("steps") or summary.get("headless_steps") or 0),
        }
        envelope_key = (envelope["nx"], envelope["ny"], envelope["dx"], envelope["steps"])
        if envelope_key not in envelope_keys:
            envelope_keys.add(envelope_key)
            envelopes.append(envelope)
        created_from_runs.append(
            {
                "run_id": str(record.get("run_id") or ""),
                "sim_identity_hash": str(record.get("sim_identity_hash") or ""),
                "run_summary_hash": str(record.get("run_summary_hash") or ""),
            }
        )
    first_summary = records[0].get("run_summary") or {}
    device_values = sorted(
        {
            str((record.get("run_summary") or {}).get("sim_device") or "").strip().lower()
            for record in records
        }
    )
    device_class = device_values[0] if len(device_values) == 1 else "mixed"
    schema_versions = {
        "guard_schema_version": str(first_summary.get("guard_schema_version") or ""),
        "metric_reg_policy_id": str(first_summary.get("metric_reg_policy_id") or ""),
        "K_reg_policy_id": str(first_summary.get("K_reg_policy_id") or ""),
        "v_guard_quantile_method": str(first_summary.get("v_guard_quantile_method") or ""),
        "J_guard_step_witness_stage": str(first_summary.get("J_guard_step_witness_stage") or ""),
        "v_guard_step_witness_stage": str(first_summary.get("v_guard_step_witness_stage") or ""),
        "metric_reg_step_witness_stage": str(first_summary.get("metric_reg_step_witness_stage") or ""),
        "K_reg_step_witness_stage": str(first_summary.get("K_reg_step_witness_stage") or ""),
        "device_class": str(first_summary.get("sim_device") or ""),
    }
    calibration_axes, calibration_confidence = infer_calibration_axes(envelopes)
    bundle = guard.build_v19_calibration_bundle(
        policy_id=policy_id,
        envelope_set=sorted(envelopes, key=lambda item: (item["nx"], item["ny"], item["dx"], item["steps"])),
        calibration_seeds=sorted(seeds),
        robust_stat_method={
            "method": "nearest_rank_quantiles",
            "warn_quantile": float(q_warn),
            "invalid_quantile": float(q_invalid),
        },
        resolved_thresholds={
            key: value["invalid"] for key, value in sorted(thresholds.items())
        },
        source_hashes={
            "run_set_hash": guard.calibration_bundle_hash(created_from_runs),
            "policy_id": policy_id,
            "recipe_id": recipe_id,
        },
        generated_at="derived_from_run_set",
        bundle_id=bundle_id,
    )
    bundle["recipe"] = {
        "id": str(recipe_id),
        "method": "nearest_rank_quantiles",
        "warn_quantile": float(q_warn),
        "invalid_quantile": float(q_invalid),
    }
    bundle["thresholds"] = dict(sorted(thresholds.items()))
    bundle["schema_versions"] = schema_versions
    bundle["device_class"] = device_class
    bundle["calibration_axes"] = list(calibration_axes)
    bundle["calibration_confidence"] = str(calibration_confidence)
    bundle["created_from_runs"] = created_from_runs
    bundle["n_runs_total"] = int(len(records))
    bundle["n_runs_used_for_thresholds"] = int(len(records))
    bundle["n_runs_ignored"] = 0
    bundle["calibration_metric_allowlist"] = sorted(USED_NATIVE_METRIC_SET)
    ignored_union: set[str] = set()
    for record in records:
        ignored_values = record.get("ignored_calibration_candidates")
        if not isinstance(ignored_values, Sequence) or isinstance(ignored_values, (str, bytes)):
            continue
        for item in ignored_values:
            ignored_union.add(str(item))
    bundle["ignored_calibration_candidates"] = sorted(ignored_union)
    return bundle


def validate_bundle_integrity(
    *,
    bundle: Mapping[str, Any],
    records: Sequence[Mapping[str, Any]],
) -> list[str]:
    errors: list[str] = []
    created = bundle.get("created_from_runs")
    if not isinstance(created, list) or not created:
        errors.append("bundle missing created_from_runs entries")
        return errors
    records_by_run_id: dict[str, Mapping[str, Any]] = {
        str(item.get("run_id") or ""): item for item in records
    }
    if len(records_by_run_id) != len(records):
        errors.append("input records contain duplicate run_id values")
    if len(created) != len(records_by_run_id):
        errors.append(
            f"bundle created_from_runs count mismatch: bundle={len(created)} records={len(records_by_run_id)}"
        )
    for item in created:
        if not isinstance(item, Mapping):
            errors.append("bundle created_from_runs contains non-object entry")
            continue
        run_id = str(item.get("run_id") or "")
        expected = records_by_run_id.get(run_id)
        if expected is None:
            errors.append(f"bundle references unknown run_id: {run_id}")
            continue
        expected_summary_hash = str(expected.get("run_summary_hash") or "")
        expected_identity_hash = str(expected.get("sim_identity_hash") or "")
        if str(item.get("run_summary_hash") or "") != expected_summary_hash:
            errors.append(f"run_id={run_id} run_summary_hash mismatch")
        if str(item.get("sim_identity_hash") or "") != expected_identity_hash:
            errors.append(f"run_id={run_id} sim_identity_hash mismatch")
    return errors


def build_calibration_table(records: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for record in records:
        summary = record["run_summary"]
        rows.append(
            {
                "run_id": record["run_id"],
                "seed": summary.get("seed"),
                "nx": summary.get("nx"),
                "ny": summary.get("ny"),
                "dx": summary.get("dx"),
                "run_summary_hash": record["run_summary_hash"],
                "sim_identity_hash": record["sim_identity_hash"],
                "sim_device": summary.get("sim_device"),
                "J_guard_severity_mean": summary.get("J_guard_severity_mean"),
                "J_guard_severity_p95": summary.get("J_guard_severity_p95"),
                "dt_adv_fallback_fraction": summary.get("dt_adv_fallback_fraction"),
                "C_emergency_fallback_frac": summary.get("C_emergency_fallback_frac"),
                "v_guard_severity_mean": summary.get("v_guard_severity_mean"),
                "v_guard_severity_p95": summary.get("v_guard_severity_p95"),
                "ignored_calibration_candidates": list(record.get("ignored_calibration_candidates") or []),
            }
        )
    rows.sort(
        key=lambda item: (
            int(item.get("nx") or 0),
            float(item.get("dx") or 0.0),
            int(item.get("seed") or 0),
            str(item.get("run_id") or ""),
        )
    )
    return rows


def _bundle_output_path(*, bundle_id: str) -> Path:
    return guard.V19_GOLDEN_CALIBRATION_DIR / f"{bundle_id}.json"


def _assert_bundle_write_allowed(*, bundle_path: Path, allow_overwrite: bool) -> None:
    if bundle_path.exists() and not allow_overwrite:
        raise FileExistsError(
            f"Refusing to overwrite existing golden bundle without --allow-overwrite: {bundle_path}"
        )


def suggest_next_bundle_id(
    *,
    golden_dir: Path = guard.V19_GOLDEN_CALIBRATION_DIR,
    prefix: str = DEFAULT_BUNDLE_ID_PREFIX,
) -> str:
    max_seen = 0
    if golden_dir.exists():
        for path in golden_dir.glob(f"{prefix}*.json"):
            stem = path.stem
            suffix = stem[len(prefix) :]
            if suffix.isdigit():
                max_seen = max(max_seen, int(suffix))
    return f"{prefix}{max_seen + 1}"


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run-root",
        action="append",
        type=Path,
        required=True,
        help="Run root containing run_summary.json or a directory of per-run subdirectories.",
    )
    parser.add_argument(
        "--bundle-id",
        type=str,
        default="",
        help="Bundle id to write. Default auto-selects next versioned id (vN+1).",
    )
    parser.add_argument(
        "--policy-id",
        type=str,
        default="p19_claim_calibration_policy_v1",
    )
    parser.add_argument(
        "--recipe-id",
        type=str,
        default="v1_percentile95",
    )
    parser.add_argument(
        "--out-root",
        type=Path,
        default=ROOT / "outputs" / "v19-calibration-s3" / "manual",
    )
    parser.add_argument(
        "--allow-overwrite",
        action="store_true",
        help="Allow overwriting an existing golden calibration bundle.",
    )
    parser.add_argument(
        "--expected-device-class",
        type=str,
        default="cuda",
        choices=("cuda", "cpu"),
        help="Required sim_device class for run summaries used in calibration bundle.",
    )
    parser.add_argument(
        "--allow-mixed-device-classes",
        action="store_true",
        help="Allow mixing run summaries from different sim_device classes.",
    )
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    bundle_id = str(args.bundle_id or "").strip() or suggest_next_bundle_id()
    records = collect_run_records(args.run_root)
    device_errors = validate_device_class_contract(
        records,
        expected_device_class=str(args.expected_device_class),
        allow_mixed_device_classes=bool(args.allow_mixed_device_classes),
    )
    if device_errors:
        raise ValueError("Device-class contract failed: " + "; ".join(device_errors))
    semantic_errors, _ = validate_semantic_pin_contract(records)
    if semantic_errors:
        raise ValueError("Semantic pin contract failed: " + "; ".join(semantic_errors))
    bundle = build_bundle(
        records=records,
        bundle_id=bundle_id,
        policy_id=str(args.policy_id),
        recipe_id=str(args.recipe_id),
        q_warn=0.95,
        q_invalid=0.99,
    )
    schema_errors = guard.validate_v19_calibration_bundle(bundle)
    if schema_errors:
        raise ValueError("Bundle failed schema validation: " + "; ".join(schema_errors))
    integrity_errors = validate_bundle_integrity(bundle=bundle, records=records)
    if integrity_errors:
        raise ValueError("Bundle integrity check failed: " + "; ".join(integrity_errors))
    calibration_rows = build_calibration_table(records)

    out_reports = args.out_root / "reports"
    _write_json(out_reports / "v19_calibration_table.json", {"rows": calibration_rows})
    bundle_path = _bundle_output_path(bundle_id=bundle_id)
    _assert_bundle_write_allowed(bundle_path=bundle_path, allow_overwrite=bool(args.allow_overwrite))
    bundle_path = guard.write_v19_calibration_bundle(bundle=bundle, bundle_id=bundle_id)
    record_payload = {
        "schema_id": "v19_calibration_bundle_build_record_v1",
        "bundle_id": bundle_id,
        "policy_id": str(args.policy_id),
        "recipe_id": str(args.recipe_id),
        "run_count": len(records),
        "n_runs_total": int(bundle.get("n_runs_total") or len(records)),
        "n_runs_used_for_thresholds": int(bundle.get("n_runs_used_for_thresholds") or len(records)),
        "n_runs_ignored": int(bundle.get("n_runs_ignored") or 0),
        "ignored_runs": [],
        "input_run_roots": [str(path.resolve()) for path in args.run_root],
        "device_class": str(bundle.get("device_class") or ""),
        "bundle_hash": guard.calibration_bundle_hash(bundle),
        "bundle_path": str(bundle_path),
        "calibration_table_path": str(out_reports / "v19_calibration_table.json"),
        "integrity_errors": [],
    }
    _write_json(out_reports / "v19_calibration_bundle_build_record.json", record_payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "bundle_id": bundle_id,
                "bundle_path": str(bundle_path),
                "run_count": len(records),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
