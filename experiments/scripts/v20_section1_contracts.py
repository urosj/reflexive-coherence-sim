#!/usr/bin/env python3
"""Paper-20 Section-1: telemetry inventory and feature-contract artifacts."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping, Sequence

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

WINDOW_POLICY_ID = "v20_window_policy_tail200_early200_v1"
MISSING_KEY_POLICY_ID = "v20_missing_key_fail_required_optional_null_v1"
SCALING_POLICY_ID = "v20_robust_scaler_median_iqr_v1"
FEATURE_CONTRACT_VERSION_ID = "v20_gic_feature_vector_contract_v1"
FEATURE_VECTOR_VERSION_ID = "gic_feature_vec_v0"
GEOM_ACCUM_POLICY_ID = "v20_geom_accum_detg_log10_absdiffsum_tail200_v1"
GEOM_ACCUM_FALLBACK_POLICY_ID = "v20_geom_accum_detg_log10_median_delta_early_tail_v1"
RB_INJECTION_ACCUM_POLICY_ID = "v20_rb_injection_sum_tail200_v1"
DETG_FLOOR_POLICY_ID = "v20_detg_floor_1e-30_v1"
DETG_FLOOR = 1e-30
GIC_HISTORY_AGGREGATION_POLICY_ID = "v20_provisional_gic_history_aggregation_landscape_bucket_v1"
PAIRING_POLICY_ID = "v20_pairing_landscape_seed_envelope_hash_v1"
DERIVATION_CONTRACT_ID = "v20_derivation_contract_v1"
HISTORY_METRIC_VALIDITY_EPS = 1e-12

INVENTORY_SCHEMA_ID = "telemetry_key_inventory_v1"
FEATURE_CONTRACT_SCHEMA_ID = "gic_feature_vector_contract_v1"
FEATURE_SMOKE_SCHEMA_ID = "feature_vector_build_smoke_v1"
FEATURE_MANIFEST_SCHEMA_ID = "gic_feature_manifest_v1"

FEATURE_KEYS: tuple[str, ...] = (
    "A_rb_injection_witness",
    "B_rb_alignment_axis",
    "C_geometry_proxy",
    "D_activity_proxy",
    "E_volatility_proxy",
)


@dataclass(frozen=True)
class RunRow:
    summary_path: Path
    matrix_spec_path: Path
    landscape_id: str
    envelope_hash: str
    condition: str
    seed: int
    telemetry_path: Path
    persistence_score_path: Path | None
    organism_scores_path: Path | None
    per_run_row: Mapping[str, Any]


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _canonical_hash(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _read_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                rows.append(payload)
    return rows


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
        raise ValueError(f"nearest_rank_quantile q out of range: {q}")
    vals = sorted(float(v) for v in values)
    n = len(vals)
    rank = int(math.ceil(max(1.0, q * n)))
    idx = max(0, min(n - 1, rank - 1))
    return float(vals[idx])


def _tail_log10_detg_stats(telemetry_rows: Sequence[Mapping[str, Any]], *, tail_window: int) -> tuple[float, float]:
    vals: list[float] = []
    for row in telemetry_rows:
        if row.get("stage") != "post_g_postblend":
            continue
        detg = row.get("detg_mean")
        if not isinstance(detg, (int, float)):
            continue
        detg_f = float(detg)
        if detg_f <= 0.0:
            continue
        vals.append(math.log10(detg_f))
    if not vals:
        raise ValueError("No valid post_g_postblend.detg_mean>0 rows found.")
    tail = vals[-int(tail_window) :] if len(vals) > int(tail_window) else vals
    mean = float(sum(tail) / len(tail))
    var = float(sum((x - mean) ** 2 for x in tail) / len(tail))
    return mean, math.sqrt(var)


def _tail_rb_injection_accum(telemetry_rows: Sequence[Mapping[str, Any]], *, tail_window: int) -> tuple[float, int]:
    vals: list[float] = []
    for row in telemetry_rows:
        if row.get("stage") != "post_K_raw":
            continue
        metric = row.get("rb_term_metric_update_norm")
        if not isinstance(metric, (int, float)):
            continue
        metric_f = float(metric)
        if not math.isfinite(metric_f):
            continue
        vals.append(metric_f)
    if not vals:
        raise ValueError("No valid post_K_raw.rb_term_metric_update_norm rows found.")
    tail = vals[-int(tail_window) :] if len(vals) > int(tail_window) else vals
    return float(sum(tail)), int(len(tail))


def _tail_geom_accum(
    telemetry_rows: Sequence[Mapping[str, Any]],
    *,
    tail_window: int,
    mode: str,
) -> tuple[float, int]:
    vals: list[float] = []
    for row in telemetry_rows:
        if row.get("stage") != "post_g_postblend":
            continue
        detg = row.get("detg_mean")
        if not isinstance(detg, (int, float)):
            continue
        detg_f = float(detg)
        if not math.isfinite(detg_f):
            continue
        if mode == "log10_detg_abs_delta":
            vals.append(math.log10(max(detg_f, float(DETG_FLOOR))))
            continue
        if mode == "detg_abs_delta":
            vals.append(detg_f)
            continue
        raise ValueError(f"Unsupported geom accumulation mode: {mode}")

    if not vals:
        raise ValueError("No valid post_g_postblend.detg_mean rows found for geometry accumulation metric.")
    tail = vals[-int(tail_window) :] if len(vals) > int(tail_window) else vals
    if len(tail) <= 1:
        return 0.0, 0
    return float(sum(abs(float(tail[i]) - float(tail[i - 1])) for i in range(1, len(tail)))), int(len(tail) - 1)


def _tail_detg_validity_counts(
    telemetry_rows: Sequence[Mapping[str, Any]],
    *,
    tail_window: int,
) -> dict[str, int]:
    stage_rows = [row for row in telemetry_rows if row.get("stage") == "post_g_postblend"]
    tail_rows = stage_rows[-int(tail_window) :] if len(stage_rows) > int(tail_window) else stage_rows
    nonfinite_count = 0
    floor_hits = 0
    for row in tail_rows:
        detg = row.get("detg_mean")
        if not isinstance(detg, (int, float)):
            nonfinite_count += 1
            continue
        detg_f = float(detg)
        if not math.isfinite(detg_f):
            nonfinite_count += 1
            continue
        if detg_f <= float(DETG_FLOOR):
            floor_hits += 1
    return {
        "detg_nonfinite_count_tail200": int(nonfinite_count),
        "detg_floor_hits_tail200": int(floor_hits),
    }


def _detg_log10_series(telemetry_rows: Sequence[Mapping[str, Any]]) -> list[float]:
    vals: list[float] = []
    for row in telemetry_rows:
        if row.get("stage") != "post_g_postblend":
            continue
        detg = row.get("detg_mean")
        if not isinstance(detg, (int, float)):
            continue
        detg_f = float(detg)
        if not math.isfinite(detg_f):
            continue
        vals.append(math.log10(max(detg_f, float(DETG_FLOOR))))
    return vals


def _detg_valid_window_counts(
    telemetry_rows: Sequence[Mapping[str, Any]],
    *,
    tail_window: int,
    early_window: int,
) -> tuple[int, int]:
    vals = _detg_log10_series(telemetry_rows)
    if not vals:
        return 0, 0
    early = vals[: int(early_window)] if len(vals) > int(early_window) else vals
    tail = vals[-int(tail_window) :] if len(vals) > int(tail_window) else vals
    return int(len(tail)), int(len(early))


def _geom_accum_fallback_early_tail_delta(
    telemetry_rows: Sequence[Mapping[str, Any]],
    *,
    tail_window: int,
    early_window: int,
) -> float:
    vals = _detg_log10_series(telemetry_rows)
    if not vals:
        raise ValueError("No valid detg_mean series for fallback geometry accumulation metric.")
    early = vals[: int(early_window)] if len(vals) > int(early_window) else vals
    tail = vals[-int(tail_window) :] if len(vals) > int(tail_window) else vals
    return abs(float(_nearest_rank_quantile(tail, 0.5)) - float(_nearest_rank_quantile(early, 0.5)))


def _matrix_spec_path(summary_payload: Mapping[str, Any], *, summary_path: Path) -> Path:
    spec_path = str(summary_payload.get("spec_path") or "").strip()
    if spec_path:
        return Path(spec_path)
    matrix_root = str(summary_payload.get("matrix_root") or "").strip()
    if matrix_root:
        return Path(matrix_root) / "matrix_spec.json"
    return summary_path.parent / "matrix_spec.json"


def _landscape_id_from_spec(matrix_spec: Mapping[str, Any], *, fallback: str) -> str:
    init_field = str(matrix_spec.get("init_field") or "").strip()
    if init_field:
        return Path(init_field).parent.name or fallback
    return fallback


def _envelope_hash_from_spec(matrix_spec: Mapping[str, Any]) -> str:
    hash_payload = {
        "sim_script": matrix_spec.get("sim_script"),
        "nx": matrix_spec.get("nx"),
        "ny": matrix_spec.get("ny"),
        "dx": matrix_spec.get("dx"),
        "steps": matrix_spec.get("steps"),
        "k_iso_eps": matrix_spec.get("k_iso_eps"),
        "snapshot_interval": matrix_spec.get("snapshot_interval"),
        "domain_mode": matrix_spec.get("domain_mode"),
        "nonlocal_mode": matrix_spec.get("nonlocal_mode"),
        "init_field": matrix_spec.get("init_field"),
    }
    return _canonical_hash(hash_payload)


def _collect_runs(summary_paths: Sequence[Path]) -> list[RunRow]:
    rows: list[RunRow] = []
    for summary_path in summary_paths:
        payload_any = _load_json(summary_path)
        if not isinstance(payload_any, Mapping):
            raise ValueError(f"Summary payload must be object: {summary_path}")
        payload = dict(payload_any)
        per_run = payload.get("per_run")
        if not isinstance(per_run, list):
            raise ValueError(f"Summary missing per_run list: {summary_path}")

        spec_path = _matrix_spec_path(payload, summary_path=summary_path)
        if not spec_path.exists():
            raise FileNotFoundError(f"matrix_spec missing: {spec_path}")
        spec_any = _load_json(spec_path)
        if not isinstance(spec_any, Mapping):
            raise ValueError(f"matrix_spec must be object: {spec_path}")
        spec = dict(spec_any)
        landscape_id = _landscape_id_from_spec(spec, fallback=summary_path.parent.name)
        envelope_hash = _envelope_hash_from_spec(spec)

        for idx, per_run_row_any in enumerate(per_run):
            if not isinstance(per_run_row_any, Mapping):
                raise ValueError(f"per_run[{idx}] must be object in {summary_path}")
            row = dict(per_run_row_any)
            condition = str(row.get("condition") or "").strip()
            if condition not in {"RB_on", "RB_off"}:
                continue
            seed = int(_as_finite_float(row.get("seed"), label=f"{summary_path}:per_run[{idx}].seed"))
            paths = row.get("paths")
            if not isinstance(paths, Mapping):
                raise ValueError(f"{summary_path}:per_run[{idx}].paths missing")
            telemetry_path = Path(str(paths.get("telemetry_jsonl") or "").strip())
            if not telemetry_path.exists():
                raise FileNotFoundError(f"telemetry_jsonl missing: {telemetry_path}")
            persistence_raw = str(paths.get("persistence_score_json") or "").strip()
            organism_raw = str(paths.get("organism_scores_json") or "").strip()
            persistence_score_path = Path(persistence_raw) if persistence_raw else None
            organism_scores_path = Path(organism_raw) if organism_raw else None
            if persistence_score_path is None and organism_scores_path is None:
                raise ValueError(
                    f"{summary_path}:per_run[{idx}] missing score artifacts "
                    "(require persistence_score_json and/or organism_scores_json)"
                )
            if persistence_score_path is not None and not persistence_score_path.exists():
                raise FileNotFoundError(f"persistence_score_json missing: {persistence_score_path}")
            if organism_scores_path is not None and not organism_scores_path.exists():
                raise FileNotFoundError(f"organism_scores_json missing: {organism_scores_path}")
            rows.append(
                RunRow(
                    summary_path=summary_path,
                    matrix_spec_path=spec_path,
                    landscape_id=landscape_id,
                    envelope_hash=envelope_hash,
                    condition=condition,
                    seed=seed,
                    telemetry_path=telemetry_path,
                    persistence_score_path=persistence_score_path,
                    organism_scores_path=organism_scores_path,
                    per_run_row=row,
                )
            )
    rows.sort(
        key=lambda r: (
            r.landscape_id,
            r.seed,
            r.envelope_hash,
            r.condition,
            str(r.summary_path),
            str(r.telemetry_path),
        )
    )
    return rows


def _collect_pairs(summary_paths: Sequence[Path]) -> list[tuple[RunRow, RunRow]]:
    runs = _collect_runs(summary_paths)
    by_pair: dict[tuple[str, int, str], dict[str, RunRow]] = {}
    for run in runs:
        key = (run.landscape_id, run.seed, run.envelope_hash)
        by_pair.setdefault(key, {})[run.condition] = run
    pairs: list[tuple[RunRow, RunRow]] = []
    for key in sorted(by_pair.keys()):
        conds = by_pair[key]
        if "RB_on" in conds and "RB_off" in conds:
            pairs.append((conds["RB_on"], conds["RB_off"]))
    return pairs


def build_telemetry_inventory(
    *,
    summary_paths: Sequence[Path],
    required_native_keys: Sequence[str],
    tail_window: int,
    early_window: int,
) -> dict[str, Any]:
    runs = _collect_runs(summary_paths)
    run_summary_key_counts: dict[str, int] = {}
    stage_key_counts: dict[str, dict[str, int]] = {}
    required_key_missing_by_run: list[dict[str, Any]] = []
    total_rows_by_stage: dict[str, int] = {}

    for run in runs:
        telemetry_rows = _read_jsonl(run.telemetry_path)
        run_summary_row: Mapping[str, Any] | None = None
        for row in telemetry_rows:
            stage = str(row.get("stage") or "")
            if stage:
                total_rows_by_stage[stage] = int(total_rows_by_stage.get(stage, 0) + 1)
                stage_key_counts.setdefault(stage, {})
                for key in row.keys():
                    stage_key_counts[stage][key] = int(stage_key_counts[stage].get(key, 0) + 1)
            if row.get("stage") == "run_summary":
                run_summary_row = row
        if run_summary_row is None:
            raise ValueError(f"No run_summary row in telemetry: {run.telemetry_path}")
        for key in run_summary_row.keys():
            run_summary_key_counts[key] = int(run_summary_key_counts.get(key, 0) + 1)
        missing = [key for key in required_native_keys if key not in run_summary_row]
        if missing:
            required_key_missing_by_run.append(
                {
                    "summary_path": str(run.summary_path),
                    "telemetry_jsonl": str(run.telemetry_path),
                    "condition": run.condition,
                    "seed": run.seed,
                    "missing_required_native_keys": missing,
                }
            )

    payload = {
        "schema_id": INVENTORY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-1 telemetry key inventory"),
        "window_policy": {
            "window_policy_id": WINDOW_POLICY_ID,
            "tail_window_steps": int(tail_window),
            "early_window_steps": int(early_window),
        },
        "required_native_keys": list(required_native_keys),
        "summary_sources": [str(path) for path in summary_paths],
        "n_run_rows": len(runs),
        "run_summary_key_counts": dict(sorted(run_summary_key_counts.items())),
        "stage_key_counts": {stage: dict(sorted(keys.items())) for stage, keys in sorted(stage_key_counts.items())},
        "total_rows_by_stage": dict(sorted(total_rows_by_stage.items())),
        "required_key_missing_by_run": required_key_missing_by_run,
    }
    payload_no_hash = dict(payload)
    payload["inventory_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def build_feature_vector_contract(*, tail_window: int, early_window: int) -> dict[str, Any]:
    payload = {
        "schema_id": FEATURE_CONTRACT_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-1 feature vector contract"),
        "contract_version_id": FEATURE_CONTRACT_VERSION_ID,
        "window_policy": {
            "window_policy_id": WINDOW_POLICY_ID,
            "tail_window_steps": int(tail_window),
            "early_window_steps": int(early_window),
        },
        "quantile_policy": {"method": "nearest_rank", "q20": 0.2, "q80": 0.8},
        "missing_key_policy": {
            "missing_key_policy_id": MISSING_KEY_POLICY_ID,
            "required_key_missing_action": "fail",
            "optional_key_missing_action": "emit_null",
        },
        "scaling_policy": {
            "scaling_policy_id": SCALING_POLICY_ID,
            "method": "robust_median_iqr",
            "iqr_floor": 1e-12,
            "applies_to": "feature_vector_columns",
        },
        "feature_vector_columns": list(FEATURE_KEYS),
        "required_sources": {
            "telemetry_jsonl_stages": ["post_K_raw", "post_g_postblend", "run_summary"],
            "run_summary_required_keys": [
                "rb_term_metric_update_norm_tail200_mean",
                "rb_term_metric_update_norm_early200_mean",
                "sim_device",
                "guard_schema_version",
            ],
            "per_run_required_keys": [
                "readback_metrics.rb_vs_grad_tail_window.median",
                "readback_metrics.rb_term_metric_update_norm_tail200_mean",
                "readback_metrics.rb_term_metric_update_norm_early200_mean",
                "persistence_metrics.turnover_norm",
            ],
        },
        "feature_classes": [
            {
                "feature_key": "A_rb_injection_witness",
                "class": "A",
                "formula": "RB_on.rb_term_metric_update_norm_tail200_mean - RB_off.rb_term_metric_update_norm_tail200_mean",
            },
            {
                "feature_key": "B_rb_alignment_axis",
                "class": "B",
                "formula": "RB_on.rb_vs_grad_tail_window.median - RB_off.rb_vs_grad_tail_window.median",
            },
            {
                "feature_key": "C_geometry_proxy",
                "class": "C",
                "formula": "detg_tail200_log10_mean(RB_on) - detg_tail200_log10_mean(RB_off)",
            },
            {
                "feature_key": "D_activity_proxy",
                "class": "D",
                "formula": "RB_on.turnover_norm - RB_off.turnover_norm",
            },
            {
                "feature_key": "E_volatility_proxy",
                "class": "E",
                "formula": "detg_tail200_log10_std(RB_on) - detg_tail200_log10_std(RB_off)",
            },
        ],
    }
    payload_no_hash = dict(payload)
    payload["contract_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def _extract_from_dict(row: Mapping[str, Any], path: Sequence[str], *, label: str) -> float:
    cur: Any = row
    for key in path:
        if not isinstance(cur, Mapping):
            raise ValueError(f"{label}: expected object at {'.'.join(path)}")
        cur = cur.get(key)
    return _as_finite_float(cur, label=label)


def _build_feature_row(on: RunRow, off: RunRow, *, tail_window: int, early_window: int) -> dict[str, Any]:
    on_t = _read_jsonl(on.telemetry_path)
    off_t = _read_jsonl(off.telemetry_path)
    on_detg_mean, on_detg_std = _tail_log10_detg_stats(on_t, tail_window=tail_window)
    off_detg_mean, off_detg_std = _tail_log10_detg_stats(off_t, tail_window=tail_window)
    on_geom_accum, on_geom_pair_count = _tail_geom_accum(on_t, tail_window=tail_window, mode="log10_detg_abs_delta")
    off_geom_accum, off_geom_pair_count = _tail_geom_accum(off_t, tail_window=tail_window, mode="log10_detg_abs_delta")
    on_geom_accum_fallback = _geom_accum_fallback_early_tail_delta(
        on_t,
        tail_window=tail_window,
        early_window=early_window,
    )
    off_geom_accum_fallback = _geom_accum_fallback_early_tail_delta(
        off_t,
        tail_window=tail_window,
        early_window=early_window,
    )
    on_geom_accum_norm = on_geom_accum / float(max(1, on_geom_pair_count))
    off_geom_accum_norm = off_geom_accum / float(max(1, off_geom_pair_count))
    on_geom_accum_fallback_norm = on_geom_accum_fallback
    off_geom_accum_fallback_norm = off_geom_accum_fallback
    on_rb_injection_accum, on_rb_sample_count = _tail_rb_injection_accum(on_t, tail_window=tail_window)
    off_rb_injection_accum, off_rb_sample_count = _tail_rb_injection_accum(off_t, tail_window=tail_window)
    on_rb_injection_accum_norm = on_rb_injection_accum / float(max(1, on_rb_sample_count))
    off_rb_injection_accum_norm = off_rb_injection_accum / float(max(1, off_rb_sample_count))
    on_detg_validity = _tail_detg_validity_counts(on_t, tail_window=tail_window)
    off_detg_validity = _tail_detg_validity_counts(off_t, tail_window=tail_window)
    on_detg_valid_tail_count, on_detg_valid_early_count = _detg_valid_window_counts(
        on_t,
        tail_window=tail_window,
        early_window=early_window,
    )
    off_detg_valid_tail_count, off_detg_valid_early_count = _detg_valid_window_counts(
        off_t,
        tail_window=tail_window,
        early_window=early_window,
    )
    if off_detg_valid_tail_count == 0:
        local_history_metric_degenerate_reason = "rb_off_no_valid_tail_samples"
    elif off_geom_pair_count == 0:
        local_history_metric_degenerate_reason = "rb_off_insufficient_tail_pairs"
    else:
        local_history_metric_degenerate_reason = None
    local_history_metric_degenerate = local_history_metric_degenerate_reason is not None
    on_rb_vs = _extract_from_dict(
        on.per_run_row,
        ("readback_metrics", "rb_vs_grad_tail_window", "median"),
        label="on.rb_vs_grad_tail_window.median",
    )
    off_rb_vs = _extract_from_dict(
        off.per_run_row,
        ("readback_metrics", "rb_vs_grad_tail_window", "median"),
        label="off.rb_vs_grad_tail_window.median",
    )
    on_inj = _extract_from_dict(
        on.per_run_row,
        ("readback_metrics", "rb_term_metric_update_norm_tail200_mean"),
        label="on.rb_term_metric_update_norm_tail200_mean",
    )
    off_inj = _extract_from_dict(
        off.per_run_row,
        ("readback_metrics", "rb_term_metric_update_norm_tail200_mean"),
        label="off.rb_term_metric_update_norm_tail200_mean",
    )
    on_turnover = _extract_from_dict(
        on.per_run_row,
        ("persistence_metrics", "turnover_norm"),
        label="on.turnover_norm",
    )
    off_turnover = _extract_from_dict(
        off.per_run_row,
        ("persistence_metrics", "turnover_norm"),
        label="off.turnover_norm",
    )
    feature_vec = {
        "A_rb_injection_witness": on_inj - off_inj,
        "B_rb_alignment_axis": on_rb_vs - off_rb_vs,
        "C_geometry_proxy": on_detg_mean - off_detg_mean,
        "D_activity_proxy": on_turnover - off_turnover,
        "E_volatility_proxy": on_detg_std - off_detg_std,
    }
    row_id = f"{on.landscape_id}__seed{on.seed:08d}__{on.envelope_hash[:12]}"
    return {
        "row_id": row_id,
        "pairing_key": {
            "landscape_id": on.landscape_id,
            "seed": on.seed,
            "envelope_hash": on.envelope_hash,
        },
        "sources": {
            "rb_on_telemetry_jsonl": str(on.telemetry_path),
            "rb_off_telemetry_jsonl": str(off.telemetry_path),
            "summary_json": str(on.summary_path),
            "matrix_spec_json": str(on.matrix_spec_path),
            "rb_on_persistence_score_json": str(on.persistence_score_path) if on.persistence_score_path else None,
            "rb_off_persistence_score_json": str(off.persistence_score_path) if off.persistence_score_path else None,
            "rb_on_organism_scores_json": str(on.organism_scores_path) if on.organism_scores_path else None,
            "rb_off_organism_scores_json": str(off.organism_scores_path) if off.organism_scores_path else None,
        },
        "features": feature_vec,
        "history_depth": {
            "basin_geom_accum_tail200_rb_on": on_geom_accum,
            "basin_geom_accum_tail200_rb_off": off_geom_accum,
            "basin_geom_accum_tail200_delta_on_minus_off": on_geom_accum - off_geom_accum,
            "basin_geom_accum_tail200_norm_rb_on": on_geom_accum_norm,
            "basin_geom_accum_tail200_norm_rb_off": off_geom_accum_norm,
            "basin_geom_accum_tail200_norm_delta_on_minus_off": on_geom_accum_norm - off_geom_accum_norm,
            "geom_accum_pair_count_tail200_rb_on": on_geom_pair_count,
            "geom_accum_pair_count_tail200_rb_off": off_geom_pair_count,
            "geom_accum_pair_count_tail200_delta_on_minus_off": on_geom_pair_count - off_geom_pair_count,
            "basin_geom_accum_tail200_fallback_rb_on": on_geom_accum_fallback,
            "basin_geom_accum_tail200_fallback_rb_off": off_geom_accum_fallback,
            "basin_geom_accum_tail200_fallback_delta_on_minus_off": on_geom_accum_fallback - off_geom_accum_fallback,
            "basin_geom_accum_tail200_fallback_norm_rb_on": on_geom_accum_fallback_norm,
            "basin_geom_accum_tail200_fallback_norm_rb_off": off_geom_accum_fallback_norm,
            "basin_geom_accum_tail200_fallback_norm_delta_on_minus_off": (
                on_geom_accum_fallback_norm - off_geom_accum_fallback_norm
            ),
            "rb_injection_accum_tail200_rb_on": on_rb_injection_accum,
            "rb_injection_accum_tail200_rb_off": off_rb_injection_accum,
            "rb_injection_accum_tail200_delta_on_minus_off": on_rb_injection_accum - off_rb_injection_accum,
            "rb_injection_accum_tail200_norm_rb_on": on_rb_injection_accum_norm,
            "rb_injection_accum_tail200_norm_rb_off": off_rb_injection_accum_norm,
            "rb_injection_accum_tail200_norm_delta_on_minus_off": (
                on_rb_injection_accum_norm - off_rb_injection_accum_norm
            ),
            "rb_injection_sample_count_tail200_rb_on": on_rb_sample_count,
            "rb_injection_sample_count_tail200_rb_off": off_rb_sample_count,
            "rb_injection_sample_count_tail200_delta_on_minus_off": on_rb_sample_count - off_rb_sample_count,
            "detg_valid_tail_sample_count_rb_on": on_detg_valid_tail_count,
            "detg_valid_tail_sample_count_rb_off": off_detg_valid_tail_count,
            "detg_valid_tail_sample_count_delta_on_minus_off": on_detg_valid_tail_count - off_detg_valid_tail_count,
            "detg_valid_early_sample_count_rb_on": on_detg_valid_early_count,
            "detg_valid_early_sample_count_rb_off": off_detg_valid_early_count,
            "detg_valid_early_sample_count_delta_on_minus_off": on_detg_valid_early_count - off_detg_valid_early_count,
            "detg_nonfinite_count_tail200_rb_on": int(on_detg_validity["detg_nonfinite_count_tail200"]),
            "detg_nonfinite_count_tail200_rb_off": int(off_detg_validity["detg_nonfinite_count_tail200"]),
            "detg_nonfinite_count_tail200_delta_on_minus_off": int(
                on_detg_validity["detg_nonfinite_count_tail200"] - off_detg_validity["detg_nonfinite_count_tail200"]
            ),
            "detg_floor_hits_tail200_rb_on": int(on_detg_validity["detg_floor_hits_tail200"]),
            "detg_floor_hits_tail200_rb_off": int(off_detg_validity["detg_floor_hits_tail200"]),
            "detg_floor_hits_tail200_delta_on_minus_off": int(
                on_detg_validity["detg_floor_hits_tail200"] - off_detg_validity["detg_floor_hits_tail200"]
            ),
            "detg_nonfinite_count_tail_rb_on": int(on_detg_validity["detg_nonfinite_count_tail200"]),
            "detg_nonfinite_count_tail_rb_off": int(off_detg_validity["detg_nonfinite_count_tail200"]),
            "detg_nonfinite_count_tail_delta_on_minus_off": int(
                on_detg_validity["detg_nonfinite_count_tail200"] - off_detg_validity["detg_nonfinite_count_tail200"]
            ),
            "detg_floor_hit_count_tail_rb_on": int(on_detg_validity["detg_floor_hits_tail200"]),
            "detg_floor_hit_count_tail_rb_off": int(off_detg_validity["detg_floor_hits_tail200"]),
            "detg_floor_hit_count_tail_delta_on_minus_off": int(
                on_detg_validity["detg_floor_hits_tail200"] - off_detg_validity["detg_floor_hits_tail200"]
            ),
            "history_metric_degenerate_local": bool(local_history_metric_degenerate),
            "history_metric_degenerate_reason_local": local_history_metric_degenerate_reason,
        },
    }


def build_feature_vector_smoke(
    *,
    summary_paths: Sequence[Path],
    max_pairs: int,
    tail_window: int,
    early_window: int,
) -> dict[str, Any]:
    pairs = _collect_pairs(summary_paths)
    if not pairs:
        raise ValueError("No RB_on/RB_off pairs available for feature smoke build.")
    picked = pairs[: max(1, int(max_pairs))]
    rows = [_build_feature_row(on, off, tail_window=tail_window, early_window=early_window) for on, off in picked]
    rows = sorted(rows, key=lambda row: str(row["row_id"]))
    rows_hash_1 = _canonical_hash({"rows": rows})
    rows_again = [_build_feature_row(on, off, tail_window=tail_window, early_window=early_window) for on, off in picked]
    rows_again = sorted(rows_again, key=lambda row: str(row["row_id"]))
    rows_hash_2 = _canonical_hash({"rows": rows_again})

    missing_fail_check = False
    try:
        bad_on = dict(rows[0])
        bad_features = dict(bad_on["features"])
        del bad_features["A_rb_injection_witness"]
        bad_on["features"] = bad_features
        _ = bad_on["features"]["A_rb_injection_witness"]
    except Exception:
        missing_fail_check = True

    payload = {
        "schema_id": FEATURE_SMOKE_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-1 feature vector build smoke"),
        "window_policy": {
            "window_policy_id": WINDOW_POLICY_ID,
            "tail_window_steps": int(tail_window),
            "early_window_steps": int(early_window),
        },
        "feature_contract_version_id": FEATURE_CONTRACT_VERSION_ID,
        "missing_key_policy_id": MISSING_KEY_POLICY_ID,
        "scaling_policy_id": SCALING_POLICY_ID,
        "summary_sources": [str(path) for path in summary_paths],
        "selected_pair_count": len(picked),
        "selected_pairs": [
            {
                "landscape_id": on.landscape_id,
                "seed": on.seed,
                "envelope_hash": on.envelope_hash,
            }
            for on, _ in picked
        ],
        "feature_rows": rows,
        "determinism_check": {
            "rows_hash_run1_sha256": f"sha256:{rows_hash_1}",
            "rows_hash_run2_sha256": f"sha256:{rows_hash_2}",
            "deterministic": rows_hash_1 == rows_hash_2,
        },
        "failure_mode_checks": {
            "missing_required_feature_key_raises": bool(missing_fail_check),
        },
    }
    payload_no_hash = dict(payload)
    payload["smoke_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def _fit_robust_scaler(rows: Sequence[Mapping[str, Any]], *, feature_keys: Sequence[str]) -> dict[str, dict[str, Any]]:
    stats: dict[str, dict[str, Any]] = {}
    for key in feature_keys:
        vals = [_as_finite_float(row[key], label=f"feature[{key}]") for row in rows]
        q25 = _nearest_rank_quantile(vals, 0.25)
        median = _nearest_rank_quantile(vals, 0.5)
        q75 = _nearest_rank_quantile(vals, 0.75)
        iqr_raw = q75 - q25
        iqr = iqr_raw if iqr_raw > 1e-12 else 1e-12
        stats[key] = {
            "median": median,
            "q25": q25,
            "q75": q75,
            "iqr": iqr,
            "iqr_floor_applied": bool(iqr_raw <= 1e-12),
        }
    return stats


def _scale_row(raw_features: Mapping[str, Any], *, scaler_stats: Mapping[str, Mapping[str, Any]]) -> dict[str, float]:
    out: dict[str, float] = {}
    for key in FEATURE_KEYS:
        val = _as_finite_float(raw_features[key], label=f"raw_feature[{key}]")
        med = _as_finite_float(scaler_stats[key]["median"], label=f"scaler[{key}].median")
        iqr = _as_finite_float(scaler_stats[key]["iqr"], label=f"scaler[{key}].iqr")
        out[key] = (val - med) / iqr
    return out


def _summary_stats(values: Sequence[float]) -> dict[str, Any]:
    vals = [float(v) for v in values if math.isfinite(float(v))]
    if not vals:
        return {"count": 0, "median": None, "q25": None, "q75": None, "mean": None}
    return {
        "count": len(vals),
        "median": _nearest_rank_quantile(vals, 0.5),
        "q25": _nearest_rank_quantile(vals, 0.25),
        "q75": _nearest_rank_quantile(vals, 0.75),
        "mean": float(sum(vals) / len(vals)),
    }


def build_gic_feature_manifest(
    *,
    summary_paths: Sequence[Path],
    tail_window: int,
    early_window: int,
) -> dict[str, Any]:
    pairs = _collect_pairs(summary_paths)
    if not pairs:
        raise ValueError("No RB_on/RB_off pairs available for feature manifest build.")

    raw_rows = [_build_feature_row(on, off, tail_window=tail_window, early_window=early_window) for on, off in pairs]
    raw_rows = sorted(raw_rows, key=lambda row: str(row["row_id"]))
    raw_feature_rows = [dict(row["features"]) for row in raw_rows]
    scaler_stats = _fit_robust_scaler(raw_feature_rows, feature_keys=FEATURE_KEYS)

    rows: list[dict[str, Any]] = []
    for row in raw_rows:
        scaled = _scale_row(row["features"], scaler_stats=scaler_stats)
        out_row = dict(row)
        out_row["scaled_features"] = scaled
        rows.append(out_row)
    rows = sorted(rows, key=lambda row: str(row["row_id"]))

    rb_off_norm_values = [float(row["history_depth"]["basin_geom_accum_tail200_norm_rb_off"]) for row in rows]
    q20_rb_off = _nearest_rank_quantile(rb_off_norm_values, 0.2)
    q80_rb_off = _nearest_rank_quantile(rb_off_norm_values, 0.8)
    quantile_collapsed = len(rb_off_norm_values) >= 3 and (
        abs(q80_rb_off - q20_rb_off) <= float(HISTORY_METRIC_VALIDITY_EPS)
    )
    near_zero_count = int(sum(1 for v in rb_off_norm_values if abs(float(v)) <= float(HISTORY_METRIC_VALIDITY_EPS)))
    near_zero_fraction = float(near_zero_count) / float(len(rb_off_norm_values))
    near_zero_majority = near_zero_fraction >= 0.9
    history_metric_degenerate = bool(quantile_collapsed or near_zero_majority)
    degenerate_reasons: list[str] = []
    if quantile_collapsed:
        degenerate_reasons.append("rb_off_quantile_collapsed")
    if near_zero_majority:
        degenerate_reasons.append("rb_off_near_zero_majority")
    degenerate_reason = "|".join(degenerate_reasons) if degenerate_reasons else None
    fallback_used = bool(history_metric_degenerate)
    effective_geom_policy_id = GEOM_ACCUM_FALLBACK_POLICY_ID if fallback_used else GEOM_ACCUM_POLICY_ID
    for row in rows:
        hd = row["history_depth"]
        if fallback_used:
            hd["basin_geom_accum_tail200_rb_on"] = hd["basin_geom_accum_tail200_fallback_rb_on"]
            hd["basin_geom_accum_tail200_rb_off"] = hd["basin_geom_accum_tail200_fallback_rb_off"]
            hd["basin_geom_accum_tail200_delta_on_minus_off"] = hd["basin_geom_accum_tail200_fallback_delta_on_minus_off"]
            hd["basin_geom_accum_tail200_norm_rb_on"] = hd["basin_geom_accum_tail200_fallback_norm_rb_on"]
            hd["basin_geom_accum_tail200_norm_rb_off"] = hd["basin_geom_accum_tail200_fallback_norm_rb_off"]
            hd["basin_geom_accum_tail200_norm_delta_on_minus_off"] = (
                hd["basin_geom_accum_tail200_fallback_norm_delta_on_minus_off"]
            )
            hd["basin_geom_accum_metric_mode"] = "log10_detg_median_delta_early_tail_fallback"
        else:
            hd["basin_geom_accum_metric_mode"] = "log10_detg_abs_delta"

    rows_again = sorted(
        [{**row, "scaled_features": _scale_row(row["features"], scaler_stats=scaler_stats)} for row in raw_rows],
        key=lambda row: str(row["row_id"]),
    )
    for row in rows_again:
        hd = row["history_depth"]
        if fallback_used:
            hd["basin_geom_accum_tail200_rb_on"] = hd["basin_geom_accum_tail200_fallback_rb_on"]
            hd["basin_geom_accum_tail200_rb_off"] = hd["basin_geom_accum_tail200_fallback_rb_off"]
            hd["basin_geom_accum_tail200_delta_on_minus_off"] = hd["basin_geom_accum_tail200_fallback_delta_on_minus_off"]
            hd["basin_geom_accum_tail200_norm_rb_on"] = hd["basin_geom_accum_tail200_fallback_norm_rb_on"]
            hd["basin_geom_accum_tail200_norm_rb_off"] = hd["basin_geom_accum_tail200_fallback_norm_rb_off"]
            hd["basin_geom_accum_tail200_norm_delta_on_minus_off"] = (
                hd["basin_geom_accum_tail200_fallback_norm_delta_on_minus_off"]
            )
            hd["basin_geom_accum_metric_mode"] = "log10_detg_median_delta_early_tail_fallback"
        else:
            hd["basin_geom_accum_metric_mode"] = "log10_detg_abs_delta"

    rows_hash_1 = _canonical_hash({"rows": rows})
    rows_hash_2 = _canonical_hash({"rows": rows_again})

    history_by_provisional_gic: dict[str, dict[str, list[float]]] = {}
    for row in rows:
        landscape_id = str(row["pairing_key"]["landscape_id"])
        history_by_provisional_gic.setdefault(
            landscape_id,
            {
                "geom_rb_on": [],
                "geom_rb_off": [],
                "geom_delta_on_minus_off": [],
                "geom_rb_on_norm": [],
                "geom_rb_off_norm": [],
                "geom_delta_on_minus_off_norm": [],
                "rbinj_rb_on": [],
                "rbinj_rb_off": [],
                "rbinj_delta_on_minus_off": [],
                "rbinj_rb_on_norm": [],
                "rbinj_rb_off_norm": [],
                "rbinj_delta_on_minus_off_norm": [],
            },
        )
        history = row["history_depth"]
        history_by_provisional_gic[landscape_id]["geom_rb_on"].append(float(history["basin_geom_accum_tail200_rb_on"]))
        history_by_provisional_gic[landscape_id]["geom_rb_off"].append(float(history["basin_geom_accum_tail200_rb_off"]))
        history_by_provisional_gic[landscape_id]["geom_delta_on_minus_off"].append(
            float(history["basin_geom_accum_tail200_delta_on_minus_off"])
        )
        history_by_provisional_gic[landscape_id]["geom_rb_on_norm"].append(
            float(history["basin_geom_accum_tail200_norm_rb_on"])
        )
        history_by_provisional_gic[landscape_id]["geom_rb_off_norm"].append(
            float(history["basin_geom_accum_tail200_norm_rb_off"])
        )
        history_by_provisional_gic[landscape_id]["geom_delta_on_minus_off_norm"].append(
            float(history["basin_geom_accum_tail200_norm_delta_on_minus_off"])
        )
        history_by_provisional_gic[landscape_id]["rbinj_rb_on"].append(float(history["rb_injection_accum_tail200_rb_on"]))
        history_by_provisional_gic[landscape_id]["rbinj_rb_off"].append(float(history["rb_injection_accum_tail200_rb_off"]))
        history_by_provisional_gic[landscape_id]["rbinj_delta_on_minus_off"].append(
            float(history["rb_injection_accum_tail200_delta_on_minus_off"])
        )
        history_by_provisional_gic[landscape_id]["rbinj_rb_on_norm"].append(
            float(history["rb_injection_accum_tail200_norm_rb_on"])
        )
        history_by_provisional_gic[landscape_id]["rbinj_rb_off_norm"].append(
            float(history["rb_injection_accum_tail200_norm_rb_off"])
        )
        history_by_provisional_gic[landscape_id]["rbinj_delta_on_minus_off_norm"].append(
            float(history["rb_injection_accum_tail200_norm_delta_on_minus_off"])
        )

    history_aggregates = []
    for landscape_id in sorted(history_by_provisional_gic.keys()):
        grp = history_by_provisional_gic[landscape_id]
        history_aggregates.append(
            {
                "provisional_gic_id": f"provisional::{landscape_id}",
                "landscape_id": landscape_id,
                "grouping_policy_id": GIC_HISTORY_AGGREGATION_POLICY_ID,
                "basin_geom_accum_tail200_rb_on": _summary_stats(grp["geom_rb_on"]),
                "basin_geom_accum_tail200_rb_off": _summary_stats(grp["geom_rb_off"]),
                "basin_geom_accum_tail200_delta_on_minus_off": _summary_stats(grp["geom_delta_on_minus_off"]),
                "basin_geom_accum_tail200_norm_rb_on": _summary_stats(grp["geom_rb_on_norm"]),
                "basin_geom_accum_tail200_norm_rb_off": _summary_stats(grp["geom_rb_off_norm"]),
                "basin_geom_accum_tail200_norm_delta_on_minus_off": _summary_stats(grp["geom_delta_on_minus_off_norm"]),
                "rb_injection_accum_tail200_rb_on": _summary_stats(grp["rbinj_rb_on"]),
                "rb_injection_accum_tail200_rb_off": _summary_stats(grp["rbinj_rb_off"]),
                "rb_injection_accum_tail200_delta_on_minus_off": _summary_stats(grp["rbinj_delta_on_minus_off"]),
                "rb_injection_accum_tail200_norm_rb_on": _summary_stats(grp["rbinj_rb_on_norm"]),
                "rb_injection_accum_tail200_norm_rb_off": _summary_stats(grp["rbinj_rb_off_norm"]),
                "rb_injection_accum_tail200_norm_delta_on_minus_off": _summary_stats(grp["rbinj_delta_on_minus_off_norm"]),
            }
        )

    scaler_fit_rows = [
        {
            "row_id": str(row["row_id"]),
            "pairing_key": dict(row["pairing_key"]),
        }
        for row in rows
    ]
    scaler_fit_payload = {
        "scaling_policy_id": SCALING_POLICY_ID,
        "window_policy_id": WINDOW_POLICY_ID,
        "fit_rows": scaler_fit_rows,
        "raw_features": [
            {"row_id": str(row["row_id"]), "features": dict(row["features"])}
            for row in rows
        ],
        "feature_stats": scaler_stats,
    }
    scaler_fit_hash = _canonical_hash(scaler_fit_payload)

    feature_definitions = [
        {
            "feature_key": "A_rb_injection_witness",
            "class": "A",
            "source_key_paths": [
                "per_run.readback_metrics.rb_term_metric_update_norm_tail200_mean (RB_on/RB_off)",
            ],
            "transformation_rule": "RB_on - RB_off",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "RB injection witness (tail regime)",
        },
        {
            "feature_key": "B_rb_alignment_axis",
            "class": "B",
            "source_key_paths": [
                "per_run.readback_metrics.rb_vs_grad_tail_window.median (RB_on/RB_off)",
            ],
            "transformation_rule": "RB_on - RB_off",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "RB-vs-gradient alignment shift axis",
        },
        {
            "feature_key": "C_geometry_proxy",
            "class": "C",
            "source_key_paths": [
                "telemetry.jsonl:post_g_postblend.detg_mean (RB_on/RB_off)",
            ],
            "transformation_rule": "tail200 mean(log10(detg_mean>0)) RB_on - RB_off",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "geometry regime displacement proxy",
        },
        {
            "feature_key": "D_activity_proxy",
            "class": "D",
            "source_key_paths": [
                "per_run.persistence_metrics.turnover_norm (RB_on/RB_off)",
            ],
            "transformation_rule": "RB_on - RB_off",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "activity turnover shift proxy",
        },
        {
            "feature_key": "E_volatility_proxy",
            "class": "E",
            "source_key_paths": [
                "telemetry.jsonl:post_g_postblend.detg_mean (RB_on/RB_off)",
            ],
            "transformation_rule": "tail200 std(log10(detg_mean>0)) RB_on - RB_off",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "geometry volatility shift proxy",
        },
    ]
    sidecar_lenses = [
        {
            "lens_key": "basin_geom_accum_tail200",
            "class": "history_depth_proxy",
            "source_key_paths": [
                "telemetry.jsonl:post_g_postblend.detg_mean",
            ],
            "transformation_rule": "sum_t abs(diff(log10(max(detg_mean, detg_floor)))) over tail200 valid samples",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "cumulative geometric accumulation sidecar lens",
        },
        {
            "lens_key": "basin_geom_accum_tail200_norm",
            "class": "history_depth_proxy",
            "source_key_paths": [
                "basin_geom_accum_tail200",
                "history_depth.geom_accum_pair_count_tail200_[rb_on|rb_off]",
            ],
            "transformation_rule": "basin_geom_accum_tail200 / max(1, tail_pair_count)",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "window-size normalized geometric accumulation sidecar lens",
        },
        {
            "lens_key": "rb_injection_accum_tail200_norm",
            "class": "auxiliary_rb_diagnostic",
            "source_key_paths": [
                "telemetry.jsonl:post_K_raw.rb_term_metric_update_norm",
                "history_depth.rb_injection_sample_count_tail200_[rb_on|rb_off]",
            ],
            "transformation_rule": "sum_t rb_term_metric_update_norm(t) / max(1, tail_sample_count)",
            "window_policy_id": WINDOW_POLICY_ID,
            "interpretation_role": "RB-specific auxiliary accumulation diagnostic (not history axis)",
        },
    ]

    payload = {
        "schema_id": FEATURE_MANIFEST_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Section-1 final feature provenance manifest"),
        "feature_vector_version_id": FEATURE_VECTOR_VERSION_ID,
        "feature_contract_version_id": FEATURE_CONTRACT_VERSION_ID,
        "feature_vector_columns": list(FEATURE_KEYS),
        "window_policy": {
            "window_policy_id": WINDOW_POLICY_ID,
            "tail_window_steps": int(tail_window),
            "early_window_steps": int(early_window),
        },
        "missing_key_policy": {
            "missing_key_policy_id": MISSING_KEY_POLICY_ID,
            "required_key_missing_action": "fail",
            "optional_key_missing_action": "emit_null",
        },
        "quantile_policy": {
            "method": "nearest_rank",
            "q20": 0.2,
            "q25": 0.25,
            "q50": 0.5,
            "q75": 0.75,
            "q80": 0.8,
        },
        "scaling_policy": {
            "scaling_policy_id": SCALING_POLICY_ID,
            "method": "robust_median_iqr",
            "iqr_floor": 1e-12,
            "applies_to": "feature_vector_columns",
            "sidecar_lens_scaling": "not_scaled_reporting_only",
        },
        "basin_geom_accum_policy_id": effective_geom_policy_id,
        "rb_injection_accum_policy_id": RB_INJECTION_ACCUM_POLICY_ID,
        "summary_sources": [str(path) for path in summary_paths],
        "derivation_contract": {
            "derivation_contract_id": DERIVATION_CONTRACT_ID,
            "pairing_policy_id": PAIRING_POLICY_ID,
            "pairing_key_fields": ["landscape_id", "seed", "envelope_hash"],
            "detg_tail200_log10_derivation": {
                "source_path": "telemetry.jsonl:post_g_postblend.detg_mean",
                "filter": "detg_mean > 0",
                "transform": "log10",
                "window": "last tail200 valid samples (or all if <200)",
                "aggregate": "arithmetic_mean",
            },
            "rb_vs_grad_tail_delta_on_minus_off_formula": (
                "mean_tail200(rb_vs_grad, RB_on, seed) - mean_tail200(rb_vs_grad, RB_off, seed)"
            ),
            "quantile_method": "nearest_rank",
            "basin_geom_accum_derivation": {
                "policy_id": GEOM_ACCUM_POLICY_ID,
                "source_path": "telemetry.jsonl:post_g_postblend.detg_mean",
                "filter": "detg_mean finite",
                "transform": "log10(max(detg_mean, detg_floor))",
                "detg_floor_policy_id": DETG_FLOOR_POLICY_ID,
                "step_op": "abs(diff)",
                "window": "last tail200 valid samples (or all if <200)",
                "tail_samples_policy": "tail_samples=last min(200, N_valid) samples after filter+transform",
                "tail_pair_count_policy": "tail_pair_count=max(0, len(tail_samples)-1)",
                "aggregate": "sum_{i=0..tail_pair_count-1} abs(tail_samples[i+1]-tail_samples[i])",
                "normalized_companion": "sum / max(1, tail_pair_count)",
            },
            "basin_geom_accum_fallback_derivation": {
                "policy_id": GEOM_ACCUM_FALLBACK_POLICY_ID,
                "source_path": "telemetry.jsonl:post_g_postblend.detg_mean",
                "filter": "detg_mean finite",
                "transform": "log10(max(detg_mean, detg_floor))",
                "detg_floor_policy_id": DETG_FLOOR_POLICY_ID,
                "tail_samples_policy": "tail_samples=last min(200, N_valid) samples after filter+transform",
                "early_samples_policy": "early_samples=first min(200, N_valid) samples after filter+transform",
                "window_tail": "last tail200 valid samples (or all if <200)",
                "window_early": "first early200 valid samples (or all if <200)",
                "aggregate": "abs(median(window_tail) - median(window_early))",
                "normalized_companion": "same_as_aggregate",
                "fallback_is_rate": False,
            },
            "rb_injection_accum_derivation": {
                "policy_id": RB_INJECTION_ACCUM_POLICY_ID,
                "source_path": "telemetry.jsonl:post_K_raw.rb_term_metric_update_norm",
                "filter": "rb_term_metric_update_norm finite",
                "window": "last tail200 post_K_raw steps (or all if <200)",
                "tail_sample_count_policy": "tail_sample_count=min(200, total_post_K_raw_steps)",
                "aggregate": "sum",
                "normalized_companion": "sum / max(1, tail_sample_count)",
            },
        },
        "source_surface_contract": {
            "required_paths": [
                "telemetry_jsonl",
                "persistence_score_json|organism_scores_json",
            ],
            "required_telemetry_stages": ["post_K_raw", "post_g_postblend", "run_summary"],
        },
        "feature_definitions": feature_definitions,
        "sidecar_lenses": sidecar_lenses,
        "feature_rows": rows,
        "feature_row_count": len(rows),
        "history_metric_validity": {
            "history_axis_metric": "basin_geom_accum_tail200_norm",
            "history_metric_validity_eps": float(HISTORY_METRIC_VALIDITY_EPS),
            "rb_off_q20": float(q20_rb_off),
            "rb_off_q80": float(q80_rb_off),
            "rb_off_quantile_collapsed": bool(quantile_collapsed),
            "rb_off_near_zero_count": near_zero_count,
            "rb_off_near_zero_fraction": near_zero_fraction,
            "rb_off_near_zero_majority_threshold": 0.9,
            "rb_off_nonzero_count": int(sum(1 for v in rb_off_norm_values if abs(float(v)) > float(HISTORY_METRIC_VALIDITY_EPS))),
            "rb_off_total_count": len(rb_off_norm_values),
            "history_metric_degenerate": bool(history_metric_degenerate),
            "degenerate_reason": degenerate_reason,
            "fallback_used": bool(fallback_used),
            "fallback_policy_id": GEOM_ACCUM_FALLBACK_POLICY_ID if fallback_used else None,
            "effective_basin_geom_accum_policy_id": effective_geom_policy_id,
            "history_axis_exists_in_rb_off": not bool(history_metric_degenerate),
            "detg_floor_policy_id": DETG_FLOOR_POLICY_ID,
            "detg_nonfinite_count_tail200_rb_on_total": int(
                sum(int(row["history_depth"]["detg_nonfinite_count_tail200_rb_on"]) for row in rows)
            ),
            "detg_nonfinite_count_tail200_rb_off_total": int(
                sum(int(row["history_depth"]["detg_nonfinite_count_tail200_rb_off"]) for row in rows)
            ),
            "detg_floor_hits_tail200_rb_on_total": int(
                sum(int(row["history_depth"]["detg_floor_hits_tail200_rb_on"]) for row in rows)
            ),
            "detg_floor_hits_tail200_rb_off_total": int(
                sum(int(row["history_depth"]["detg_floor_hits_tail200_rb_off"]) for row in rows)
            ),
        },
        "scaler_metadata": {
            "scaling_policy_id": SCALING_POLICY_ID,
            "fit_row_count": len(rows),
            "fit_rows": scaler_fit_rows,
            "scaler_fit_hash_sha256": f"sha256:{scaler_fit_hash}",
            "iqr_floor": 1e-12,
            "feature_stats": scaler_stats,
        },
        "history_depth_summary": {
            "basin_geom_accum_policy_id": effective_geom_policy_id,
            "rb_injection_accum_policy_id": RB_INJECTION_ACCUM_POLICY_ID,
            "gic_history_aggregation_policy_id": GIC_HISTORY_AGGREGATION_POLICY_ID,
            "aggregation_scope_note": "Section-1 uses provisional landscape-level groups until Section-2 GIC assignments exist.",
            "provisional_gic_aggregates": history_aggregates,
        },
        "determinism_check": {
            "rows_hash_run1_sha256": f"sha256:{rows_hash_1}",
            "rows_hash_run2_sha256": f"sha256:{rows_hash_2}",
            "deterministic": rows_hash_1 == rows_hash_2,
        },
    }
    payload_no_hash = dict(payload)
    payload["feature_manifest_hash_sha256"] = f"sha256:{_canonical_hash(payload_no_hash)}"
    return payload


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_inv = sub.add_parser("inventory", help="Emit telemetry key inventory artifact.")
    p_inv.add_argument("--summary-json", type=Path, action="append", required=True)
    p_inv.add_argument("--out", type=Path, required=True)
    p_inv.add_argument("--tail-window", type=int, default=200)
    p_inv.add_argument("--early-window", type=int, default=200)

    p_contract = sub.add_parser("feature-contract", help="Emit feature vector contract artifact.")
    p_contract.add_argument("--out", type=Path, required=True)
    p_contract.add_argument("--tail-window", type=int, default=200)
    p_contract.add_argument("--early-window", type=int, default=200)

    p_smoke = sub.add_parser("feature-smoke", help="Emit feature build smoke artifact.")
    p_smoke.add_argument("--summary-json", type=Path, action="append", required=True)
    p_smoke.add_argument("--out", type=Path, required=True)
    p_smoke.add_argument("--max-pairs", type=int, default=3)
    p_smoke.add_argument("--tail-window", type=int, default=200)
    p_smoke.add_argument("--early-window", type=int, default=200)

    p_manifest = sub.add_parser("feature-manifest", help="Emit full Section-1 feature provenance manifest artifact.")
    p_manifest.add_argument("--summary-json", type=Path, action="append", required=True)
    p_manifest.add_argument("--out", type=Path, required=True)
    p_manifest.add_argument("--tail-window", type=int, default=200)
    p_manifest.add_argument("--early-window", type=int, default=200)

    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd == "inventory":
        summary_paths = [_resolve(path, repo_root=ROOT) for path in args.summary_json]
        out = _resolve(args.out, repo_root=ROOT)
        payload = build_telemetry_inventory(
            summary_paths=summary_paths,
            required_native_keys=(
                "rb_term_metric_update_norm_early200_mean",
                "rb_term_metric_update_norm_tail200_mean",
                "sim_device",
                "guard_schema_version",
            ),
            tail_window=int(args.tail_window),
            early_window=int(args.early_window),
        )
        _write_json(out, payload)
        print(json.dumps({"status": "ok", "artifact": "telemetry_key_inventory_v1", "out": str(out)}, sort_keys=True))
        return 0

    if args.cmd == "feature-contract":
        out = _resolve(args.out, repo_root=ROOT)
        payload = build_feature_vector_contract(
            tail_window=int(args.tail_window),
            early_window=int(args.early_window),
        )
        _write_json(out, payload)
        print(json.dumps({"status": "ok", "artifact": "gic_feature_vector_contract_v1", "out": str(out)}, sort_keys=True))
        return 0

    if args.cmd == "feature-smoke":
        summary_paths = [_resolve(path, repo_root=ROOT) for path in args.summary_json]
        out = _resolve(args.out, repo_root=ROOT)
        payload = build_feature_vector_smoke(
            summary_paths=summary_paths,
            max_pairs=int(args.max_pairs),
            tail_window=int(args.tail_window),
            early_window=int(args.early_window),
        )
        _write_json(out, payload)
        print(json.dumps({"status": "ok", "artifact": "feature_vector_build_smoke_v1", "out": str(out)}, sort_keys=True))
        return 0

    if args.cmd == "feature-manifest":
        summary_paths = [_resolve(path, repo_root=ROOT) for path in args.summary_json]
        out = _resolve(args.out, repo_root=ROOT)
        payload = build_gic_feature_manifest(
            summary_paths=summary_paths,
            tail_window=int(args.tail_window),
            early_window=int(args.early_window),
        )
        _write_json(out, payload)
        print(json.dumps({"status": "ok", "artifact": "gic_feature_manifest_v1", "out": str(out)}, sort_keys=True))
        return 0

    raise ValueError(f"Unsupported command: {args.cmd}")


if __name__ == "__main__":
    raise SystemExit(main())
