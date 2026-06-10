#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np

from landscape_compiler_core import dump_meta_json, iso_utc_now


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lane-id", required=True)
    parser.add_argument("--hook-stream", type=Path, required=True)
    parser.add_argument("--field-dump", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--artifact-prefix", required=True)
    parser.add_argument("--matched-alternative-id", action="append", default=[])
    parser.add_argument("--tail-window-steps", type=int, default=100)
    parser.add_argument("--flux-threshold-floor", type=float, default=0.01)
    parser.add_argument("--flux-threshold-tail-multiplier", type=float, default=10.0)
    return parser.parse_args()


def _load_hook_rows(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{line_number} is not valid JSON: {exc}") from exc
    return rows


def _finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value_f = float(value)
    if not math.isfinite(value_f):
        return None
    return value_f


def _mean_by_step(rows: list[dict[str, Any]], *, stage: str, key: str) -> list[tuple[int, float]]:
    grouped: dict[int, list[float]] = defaultdict(list)
    for row in rows:
        if row.get("stage") != stage or not isinstance(row.get("step"), int):
            continue
        value = _finite_float(row.get(key))
        if value is not None:
            grouped[int(row["step"])].append(value)
    return [(step, statistics.fmean(values)) for step, values in sorted(grouped.items()) if values]


def _quantile(values: list[float], q: float) -> float:
    if not values:
        return 0.0
    if len(values) == 1:
        return float(values[0])
    idx = min(len(values) - 1, max(0, int(round(q * (len(values) - 1)))))
    return float(sorted(values)[idx])


def _summarize_series(series: list[tuple[int, float]], *, tail_window_steps: int) -> dict[str, Any]:
    if not series:
        return {
            "count": 0,
            "mean": None,
            "max": None,
            "min": None,
            "tail_p95": None,
        }
    values = [value for _, value in series]
    max_step = max(step for step, _ in series)
    tail = [value for step, value in series if step > max(0, max_step - tail_window_steps)]
    return {
        "count": len(values),
        "mean": statistics.fmean(values),
        "max": max(values),
        "min": min(values),
        "tail_p95": _quantile(tail, 0.95),
    }


def _detect_relaxation_window(
    flux_series: list[tuple[int, float]],
    *,
    tail_window_steps: int,
    floor: float,
    tail_multiplier: float,
) -> dict[str, Any]:
    if not flux_series:
        raise ValueError("hook stream does not contain post_divergence.dCdt_flux_rms rows")
    max_step = max(step for step, _ in flux_series)
    tail = [value for step, value in flux_series if step > max(0, max_step - tail_window_steps)]
    tail_p95 = _quantile(tail, 0.95)
    threshold = max(float(floor), float(tail_p95) * float(tail_multiplier))
    above = [step for step, value in flux_series if value > threshold]
    start_step = min(step for step, _ in flux_series)
    end_step = max(above) if above else start_step
    return {
        "window_name": "transition_window",
        "start_step": int(start_step),
        "end_step": int(end_step),
        "classification": "runtime_high_flux_relaxation_window",
        "threshold_policy": "max(flux_threshold_floor, tail_p95 * flux_threshold_tail_multiplier)",
        "flux_threshold_floor": float(floor),
        "flux_threshold_tail_multiplier": float(tail_multiplier),
        "tail_p95": float(tail_p95),
        "effective_flux_threshold": float(threshold),
    }


def _field_dump_summary(path: Path) -> dict[str, Any]:
    data = np.load(path, allow_pickle=False)
    fields: dict[str, Any] = {}
    step_arrays: dict[str, list[int]] = {}
    for key in data.files:
        arr = data[key]
        if key.endswith("__steps"):
            step_arrays[key] = [int(x) for x in arr.tolist()]
            continue
        entry: dict[str, Any] = {
            "shape": list(arr.shape),
            "dtype": str(arr.dtype),
        }
        if arr.size and np.issubdtype(arr.dtype, np.number):
            entry["min"] = float(np.nanmin(arr))
            entry["max"] = float(np.nanmax(arr))
            entry["mean"] = float(np.nanmean(arr))
        fields[key] = entry
    return {
        "field_dump_path": str(path),
        "field_keys": fields,
        "step_arrays": step_arrays,
    }


def _write_outputs(args: argparse.Namespace) -> dict[str, Path]:
    if args.tail_window_steps <= 0:
        raise ValueError("--tail-window-steps must be > 0")
    if args.flux_threshold_tail_multiplier <= 0:
        raise ValueError("--flux-threshold-tail-multiplier must be > 0")
    if args.flux_threshold_floor < 0:
        raise ValueError("--flux-threshold-floor must be >= 0")
    if not args.hook_stream.exists():
        raise FileNotFoundError(args.hook_stream)
    if not args.field_dump.exists():
        raise FileNotFoundError(args.field_dump)

    rows = _load_hook_rows(args.hook_stream)
    stage_counts = Counter(str(row.get("stage") or row.get("record_type") or "unknown") for row in rows)
    max_step = max((int(row["step"]) for row in rows if isinstance(row.get("step"), int)), default=0)
    flux_series = _mean_by_step(rows, stage="post_divergence", key="dCdt_flux_rms")
    j_rms_series = _mean_by_step(rows, stage="post_J_postclamp", key="J_rms")
    j_max_series = _mean_by_step(rows, stage="post_J_postclamp", key="J_max")
    transition = _detect_relaxation_window(
        flux_series,
        tail_window_steps=args.tail_window_steps,
        floor=args.flux_threshold_floor,
        tail_multiplier=args.flux_threshold_tail_multiplier,
    )
    post_start = min(int(transition["end_step"]) + 1, max_step)

    summary = {
        "schema_name": "P26RuntimeTelemetryEvidence",
        "schema_version": "1.0.0",
        "generated_at_utc": iso_utc_now(),
        "lane_id": args.lane_id,
        "hook_stream_path": str(args.hook_stream),
        "field_dump_path": str(args.field_dump),
        "record_count": len(rows),
        "max_step": max_step,
        "stage_counts": dict(sorted(stage_counts.items())),
        "readback_flux_summary": {
            "proxy_source": "simulation_v22_hook_stream_post_divergence_dCdt_flux_rms",
            "dCdt_flux_rms": _summarize_series(flux_series, tail_window_steps=args.tail_window_steps),
            "J_rms": _summarize_series(j_rms_series, tail_window_steps=args.tail_window_steps),
            "J_max": _summarize_series(j_max_series, tail_window_steps=args.tail_window_steps),
            "interpretation_boundary": "Runtime flux/readback telemetry demonstrates measurable flux activity; it is not by itself a semantic transfer or closure claim.",
        },
        "transition_window": transition,
        "field_dump_summary": _field_dump_summary(args.field_dump),
    }

    out_dir = args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = args.artifact_prefix
    summary_path = out_dir / f"{prefix}_runtime_telemetry_evidence_v1.json"
    transition_summary_path = out_dir / f"{prefix}_transition_window_summary_v1.json"
    field_manifest_path = out_dir / f"{prefix}_time_resolved_field_dump_manifest_v1.json"
    event_window_path = out_dir / f"{prefix}_event_window_bundle_v1.json"
    snapshot_sidecar_path = out_dir / f"{prefix}_structured_snapshot_sidecar_v1.json"

    transition_summary = {
        "measurement_source": f"{summary_path.as_posix()}#/transition_window",
        "window_count": 1,
    }
    field_manifest = {
        "schema_id": "p26_time_resolved_field_dump_manifest_v1",
        "schema_version": "1.0.0",
        "field_dump_format": "simulation_v22_readback_fields_npz",
        "snapshot_interval_steps": 10,
        "artifact_root": str(args.field_dump.parent),
        "declared_windows": [
            f"{event_window_path.as_posix()}#/pre_event_ambiguity",
            f"{event_window_path.as_posix()}#/transition_window",
            f"{event_window_path.as_posix()}#/post_event_persistence",
        ],
    }
    event_window = {
        "schema_id": "p26_event_window_bundle_v1",
        "schema_version": "1.0.0",
        "pre_event_ambiguity": {
            "window_name": "pre_event_ambiguity",
            "start_step": 1,
            "end_step": 1,
            "ambiguity_note": "Initial compiled field anchor before the measured high-flux relaxation window; matched-alternative comparison remains a claim-audit concern.",
        },
        "transition_window": {
            "window_name": "transition_window",
            "start_step": int(transition["start_step"]),
            "end_step": int(transition["end_step"]),
            "classification": str(transition["classification"]),
        },
        "post_event_persistence": {
            "window_name": "post_event_persistence",
            "start_step": int(post_start),
            "end_step": int(max_step),
            "persistence_note": "Low-flux tail after the measured high-flux relaxation window; this is runtime persistence evidence, not a semantic transfer claim.",
        },
    }
    snapshot_sidecar = {
        "schema_id": "p26_structured_snapshot_sidecar_v1",
        "schema_version": "1.0.0",
        "purpose": "simulation_v22_spindle_runtime_reconstruction",
        "snapshots": [
            {"label": "pre_event_anchor", "step": 1},
            {"label": "transition_end", "step": int(transition["end_step"])},
            {"label": "post_event_tail", "step": int(max_step)},
        ],
    }

    dump_meta_json(summary_path, summary)
    dump_meta_json(transition_summary_path, transition_summary)
    dump_meta_json(field_manifest_path, field_manifest)
    dump_meta_json(event_window_path, event_window)
    dump_meta_json(snapshot_sidecar_path, snapshot_sidecar)
    return {
        "summary": summary_path,
        "transition_summary": transition_summary_path,
        "field_manifest": field_manifest_path,
        "event_window": event_window_path,
        "snapshot_sidecar": snapshot_sidecar_path,
    }


def main() -> int:
    outputs = _write_outputs(_parse_args())
    for label, path in outputs.items():
        print(f"[OK] {label}: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
