#!/usr/bin/env python3
"""Paper-20 dt-collapse sidecar lens (hook-stream authoritative)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]

DT_ROWS_SCHEMA_ID = "v20_dt_collapse_rows_v1"
DT_SUMMARY_SCHEMA_ID = "v20_dt_collapse_summary_v1"
DT_POLICY_ID = "v20_dt_collapse_candidate_lens_v1"
DT_SOURCE_POLICY_ID = "v20_dt_source_post_core_pre_closure_hook_stream_authoritative_v1"
GEOM_CHURN_POLICY_ID = "v20_geom_churn_detg_log10_absdiff_v1"
METRIC_SPIKE_POLICY_ID = "v20_metric_spike_rb_term_update_norm_iqr_v1"
HOOK_STREAM_RE = re.compile(r"^\[TELEMETRY\]\s+hook_stream=(?P<path>.+)$", re.MULTILINE)


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _nearest_rank(values: list[float], q: float) -> float:
    vals = sorted(float(v) for v in values)
    if not vals:
        raise ValueError("nearest-rank requires non-empty values")
    q_eff = min(max(float(q), 0.0), 1.0)
    idx = int(math.ceil(q_eff * len(vals))) - 1
    idx = max(0, min(idx, len(vals) - 1))
    return float(vals[idx])


def _median_iqr(values: list[float]) -> tuple[float, float]:
    med = _nearest_rank(values, 0.5)
    q1 = _nearest_rank(values, 0.25)
    q3 = _nearest_rank(values, 0.75)
    return (med, float(q3 - q1))


def _parse_hook_stream_from_run_log(run_log: Path, *, repo_root: Path) -> Path:
    text = run_log.read_text(encoding="utf-8")
    matches = list(HOOK_STREAM_RE.finditer(text))
    if not matches:
        raise ValueError(f"No hook_stream path found in run log: {run_log}")
    hook_text = str(matches[-1].group("path")).strip()
    path = Path(hook_text)
    if path.is_absolute():
        return path
    candidate_repo = (repo_root / path).resolve()
    if candidate_repo.exists():
        return candidate_repo
    return (run_log.parent / path).resolve()


def _choose_source(
    *,
    run_log_path: Path | None,
    hook_stream_path: Path | None,
    telemetry_jsonl_path: Path | None,
    repo_root: Path,
) -> tuple[Path, str, Path | None]:
    if hook_stream_path is not None:
        selected = _resolve(hook_stream_path, repo_root=repo_root)
        return (selected, "hook_stream", run_log_path)
    if run_log_path is not None:
        run_log = _resolve(run_log_path, repo_root=repo_root)
        selected = _parse_hook_stream_from_run_log(run_log, repo_root=repo_root)
        return (selected, "hook_stream_from_run_log", run_log)
    if telemetry_jsonl_path is not None:
        selected = _resolve(telemetry_jsonl_path, repo_root=repo_root)
        return (selected, "telemetry_jsonl_fallback", None)
    raise ValueError("Provide one source: --hook-stream, --run-log, or --telemetry-jsonl.")


def _load_step_surfaces(path: Path) -> tuple[list[int], dict[int, float], dict[int, float], dict[int, float]]:
    dt_by_step: dict[int, float] = {}
    detg_by_step: dict[int, float] = {}
    metric_by_step: dict[int, float] = {}
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            text = line.strip()
            if not text:
                continue
            row = json.loads(text)
            if not isinstance(row, dict):
                continue
            stage = str(row.get("stage") or "")
            step_raw = row.get("step")
            if isinstance(step_raw, bool) or not isinstance(step_raw, (int, float)):
                continue
            step = int(step_raw)
            if stage == "post_core_pre_closure":
                dt_raw = row.get("dt")
                if isinstance(dt_raw, bool) or not isinstance(dt_raw, (int, float)):
                    continue
                dt = float(dt_raw)
                if math.isfinite(dt) and dt > 0.0:
                    dt_by_step[step] = dt
            elif stage == "post_g_postblend":
                detg_raw = row.get("detg_mean")
                if isinstance(detg_raw, bool) or not isinstance(detg_raw, (int, float)):
                    continue
                detg = float(detg_raw)
                if math.isfinite(detg) and detg > 0.0:
                    detg_by_step[step] = detg
            elif stage == "post_K_raw":
                metric_raw = row.get("rb_term_metric_update_norm")
                if isinstance(metric_raw, bool) or not isinstance(metric_raw, (int, float)):
                    continue
                metric = float(metric_raw)
                if math.isfinite(metric):
                    metric_by_step[step] = metric
    steps = sorted(dt_by_step.keys())
    if not steps:
        raise ValueError(f"No post_core_pre_closure.dt values found in source: {path}")
    return (steps, dt_by_step, detg_by_step, metric_by_step)


def _geom_churn_by_step(*, steps: list[int], detg_by_step: dict[int, float], detg_floor: float) -> dict[int, float | None]:
    churn: dict[int, float | None] = {}
    if not steps:
        return churn
    first = steps[0]
    churn[first] = 0.0
    for i in range(1, len(steps)):
        cur_step = steps[i]
        prev_step = steps[i - 1]
        d0 = detg_by_step.get(prev_step)
        d1 = detg_by_step.get(cur_step)
        if d0 is None or d1 is None:
            churn[cur_step] = None
            continue
        x0 = math.log10(max(float(d0), detg_floor))
        x1 = math.log10(max(float(d1), detg_floor))
        churn[cur_step] = float(abs(x1 - x0))
    return churn


def _range_filter(*, steps: list[int], s0: int, s1: int) -> list[int]:
    if s1 < s0:
        raise ValueError(f"Invalid range: s1({s1}) < s0({s0})")
    return [s for s in steps if s0 <= s <= s1]


def build_dt_collapse_payloads(
    *,
    source_path: Path,
    source_kind: str,
    source_run_log_path: Path | None,
    s0: int,
    s1: int,
    w_pre: int,
    w_post: int,
    k_dt: float,
    k_geom: float,
    k_metric: float,
    detg_floor: float,
) -> tuple[dict[str, Any], dict[str, Any]]:
    if w_pre < 4:
        raise ValueError("w_pre must be >= 4")
    if w_post < 1:
        raise ValueError("w_post must be >= 1")

    steps, dt_by_step, detg_by_step, metric_by_step = _load_step_surfaces(source_path)
    selected_steps = _range_filter(steps=steps, s0=s0, s1=s1)
    if not selected_steps:
        raise ValueError(f"No dt samples in requested step range [{s0}, {s1}]")
    log_dt_by_step = {s: math.log10(max(float(dt_by_step[s]), 1e-30)) for s in steps}
    geom_by_step = _geom_churn_by_step(steps=steps, detg_by_step=detg_by_step, detg_floor=detg_floor)

    rows: list[dict[str, Any]] = []
    for i, step in enumerate(steps):
        dt = float(dt_by_step[step])
        log_dt = float(log_dt_by_step[step])
        geom_churn = geom_by_step.get(step)
        metric_value = metric_by_step.get(step)
        row: dict[str, Any] = {
            "step": int(step),
            "dt": dt,
            "log_dt": log_dt,
            "dt_drop_vs_pre_median": None,
            "detg_mean": float(detg_by_step[step]) if step in detg_by_step else None,
            "geom_churn": geom_churn,
            "rb_term_metric_update_norm": float(metric_value) if metric_value is not None else None,
            "dt_dip_flag": False,
            "geom_spike_flag": False,
            "geom_spike_evaluable": False,
            "metric_spike_flag": False,
            "metric_spike_evaluable": False,
            "classification_degraded_due_to_missing_surfaces": [],
            "candidate_class": "none",
            "baseline_available": False,
        }
        if i >= w_pre:
            pre_steps = steps[i - w_pre : i]
            pre_log = [log_dt_by_step[s] for s in pre_steps]
            med_dt, iqr_dt = _median_iqr(pre_log)
            threshold_dt = float(med_dt - (k_dt * iqr_dt))
            dt_dip = bool(log_dt < threshold_dt)
            row["baseline_available"] = True
            row["dt_drop_vs_pre_median"] = float(log_dt - med_dt)
            row["dt_dip_threshold"] = threshold_dt
            row["dt_iqr_pre"] = float(iqr_dt)
            row["dt_dip_flag"] = dt_dip

            pre_geom = [float(geom_by_step[s]) for s in pre_steps if geom_by_step.get(s) is not None]
            geom_spike = False
            geom_evaluable = bool(len(pre_geom) >= 4 and geom_churn is not None)
            if geom_evaluable:
                med_g, iqr_g = _median_iqr(pre_geom)
                thr_g = float(med_g + (k_geom * iqr_g))
                geom_spike = bool(float(geom_churn) > thr_g)
                row["geom_spike_threshold"] = thr_g
                row["geom_iqr_pre"] = float(iqr_g)
            row["geom_spike_flag"] = geom_spike
            row["geom_spike_evaluable"] = geom_evaluable

            pre_metric = [float(metric_by_step[s]) for s in pre_steps if s in metric_by_step]
            metric_spike = False
            metric_evaluable = bool(len(pre_metric) >= 4 and metric_value is not None)
            if metric_evaluable:
                med_m, iqr_m = _median_iqr(pre_metric)
                thr_m = float(med_m + (k_metric * iqr_m))
                metric_spike = bool(float(metric_value) > thr_m)
                row["metric_spike_threshold"] = thr_m
                row["metric_iqr_pre"] = float(iqr_m)
            row["metric_spike_flag"] = metric_spike
            row["metric_spike_evaluable"] = metric_evaluable

            degraded_reasons: list[str] = []
            if dt_dip and not geom_evaluable:
                degraded_reasons.append("missing_geom_churn_surface")
            if dt_dip and geom_spike and not metric_evaluable:
                degraded_reasons.append("missing_metric_spike_surface")
            row["classification_degraded_due_to_missing_surfaces"] = degraded_reasons

            if dt_dip and geom_spike and metric_spike:
                row["candidate_class"] = "strong"
            elif dt_dip and geom_spike:
                row["candidate_class"] = "spark_adjacent"
            elif dt_dip:
                row["candidate_class"] = "stiffness_only"
        rows.append(row)

    selected_rows = [row for row in rows if s0 <= int(row["step"]) <= s1]
    if not selected_rows:
        raise ValueError(f"No rows selected for range [{s0}, {s1}]")

    class_counts = Counter(str(row["candidate_class"]) for row in selected_rows)
    degraded_reason_counts = Counter(
        reason
        for row in selected_rows
        for reason in row.get("classification_degraded_due_to_missing_surfaces", [])
        if isinstance(reason, str) and reason
    )
    degraded_rows_count = sum(
        1 for row in selected_rows if bool(row.get("classification_degraded_due_to_missing_surfaces"))
    )
    dt_values = [float(row["dt"]) for row in selected_rows]
    dt_dip_steps = [int(row["step"]) for row in selected_rows if bool(row["dt_dip_flag"])]
    geom_overlap = sum(1 for row in selected_rows if bool(row["dt_dip_flag"]) and bool(row["geom_spike_flag"]))
    metric_overlap = sum(1 for row in selected_rows if bool(row["dt_dip_flag"]) and bool(row["metric_spike_flag"]))

    first_dip = dt_dip_steps[0] if dt_dip_steps else None
    dip_duration = len(dt_dip_steps)
    recovery_step: int | None = None
    if first_dip is not None:
        selected_by_step = {int(row["step"]): row for row in selected_rows}
        seq_steps = [int(row["step"]) for row in selected_rows if int(row["step"]) >= first_dip]
        for idx, step in enumerate(seq_steps):
            tail = seq_steps[idx : idx + w_post]
            if len(tail) < w_post:
                break
            if all(not bool(selected_by_step[s]["dt_dip_flag"]) for s in tail):
                recovery_step = int(step)
                break

    baseline_global = _nearest_rank([float(log_dt_by_step[s]) for s in steps], 0.5)
    baseline_dt = float(10 ** baseline_global)
    dt_min = min(dt_values)
    dt_collapse_ratio = float((baseline_dt / dt_min)) if dt_min > 0 else None
    below_0p8 = sum(1 for row in selected_rows if float(row["dt"]) < (0.8 * baseline_dt))

    rows_payload: dict[str, Any] = {
        "schema_id": DT_ROWS_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Paper-20 dt-collapse sidecar rows"),
        "dt_collapse_policy_id": DT_POLICY_ID,
        "dt_source_policy_id": DT_SOURCE_POLICY_ID,
        "geom_churn_policy_id": GEOM_CHURN_POLICY_ID,
        "metric_spike_policy_id": METRIC_SPIKE_POLICY_ID,
        "source_kind": source_kind,
        "source_path": str(source_path),
        "source_path_hash_sha256": f"sha256:{_sha256_path(source_path)}",
        "source_run_log_path": str(source_run_log_path) if source_run_log_path is not None else None,
        "parameters": {
            "s0": int(s0),
            "s1": int(s1),
            "w_pre": int(w_pre),
            "w_post": int(w_post),
            "k_dt": float(k_dt),
            "k_geom": float(k_geom),
            "k_metric": float(k_metric),
            "detg_floor": float(detg_floor),
        },
        "rows": selected_rows,
    }
    rows_payload["rows_hash_sha256"] = f"sha256:{_canonical_hash(rows_payload['rows'])}"
    rows_payload["payload_hash_sha256"] = f"sha256:{_canonical_hash(rows_payload)}"

    summary_payload: dict[str, Any] = {
        "schema_id": DT_SUMMARY_SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(note="Paper-20 dt-collapse sidecar summary"),
        "dt_collapse_policy_id": DT_POLICY_ID,
        "dt_source_policy_id": DT_SOURCE_POLICY_ID,
        "source_kind": source_kind,
        "source_path": str(source_path),
        "source_path_hash_sha256": f"sha256:{_sha256_path(source_path)}",
        "source_run_log_path": str(source_run_log_path) if source_run_log_path is not None else None,
        "parameters": rows_payload["parameters"],
        "selected_range": {
            "s0": int(s0),
            "s1": int(s1),
            "sample_count": len(selected_rows),
            "dt_min": float(dt_min),
            "dt_median": float(_nearest_rank(dt_values, 0.5)),
            "dt_max": float(max(dt_values)),
            "dt_baseline_median_global": baseline_dt,
            "dt_collapse_ratio_baseline_over_min": dt_collapse_ratio,
            "dt_fraction_below_0p8_baseline": float(below_0p8 / float(len(selected_rows))),
            "first_dip_step": int(first_dip) if first_dip is not None else None,
            "recovery_step": int(recovery_step) if recovery_step is not None else None,
            "duration_below_threshold_steps": int(dip_duration),
            "overlap_dt_dip_geom_spike_count": int(geom_overlap),
            "overlap_dt_dip_metric_spike_count": int(metric_overlap),
            "candidate_class_counts": dict(sorted(class_counts.items())),
            "classification_degraded_rows_count": int(degraded_rows_count),
            "classification_degraded_reason_counts": dict(sorted(degraded_reason_counts.items())),
        },
        "section11_checks": {
            "dt_source_present_hard_check_pass": bool(len(steps) > 0),
            "rows_nonempty_hard_check_pass": bool(len(selected_rows) > 0),
            "dt_policy_fail_closed_hard_check_pass": bool(sum(class_counts.values()) == len(selected_rows)),
        },
        "section12_watchlist": {
            "hook_stream_not_used": "warn" if source_kind == "telemetry_jsonl_fallback" else "ok",
            "dt_dip_detected": "warn" if dip_duration > 0 else "ok",
            "geom_spike_overlap_detected": "warn" if geom_overlap > 0 else "ok",
            "metric_spike_overlap_detected": "warn" if metric_overlap > 0 else "ok",
            "missing_spike_surface_for_dt_dips": "warn" if degraded_rows_count > 0 else "ok",
        },
        "rows_schema_id": DT_ROWS_SCHEMA_ID,
    }
    summary_payload["summary_hash_sha256"] = f"sha256:{_canonical_hash(summary_payload)}"
    return (rows_payload, summary_payload)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("analyze-range", help="Emit dt-collapse rows and summary for a step range.")
    p.add_argument("--run-log", type=Path, default=None)
    p.add_argument("--hook-stream", type=Path, default=None)
    p.add_argument("--telemetry-jsonl", type=Path, default=None)
    p.add_argument("--s0", type=int, required=True)
    p.add_argument("--s1", type=int, required=True)
    p.add_argument("--w-pre", type=int, default=20)
    p.add_argument("--w-post", type=int, default=10)
    p.add_argument("--k-dt", type=float, default=2.0)
    p.add_argument("--k-geom", type=float, default=2.0)
    p.add_argument("--k-metric", type=float, default=2.0)
    p.add_argument("--detg-floor", type=float, default=1e-30)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "analyze-range":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    selected_path, source_kind, source_run_log = _choose_source(
        run_log_path=args.run_log,
        hook_stream_path=args.hook_stream,
        telemetry_jsonl_path=args.telemetry_jsonl,
        repo_root=repo_root,
    )
    rows_payload, summary_payload = build_dt_collapse_payloads(
        source_path=selected_path,
        source_kind=source_kind,
        source_run_log_path=source_run_log,
        s0=int(args.s0),
        s1=int(args.s1),
        w_pre=int(args.w_pre),
        w_post=int(args.w_post),
        k_dt=float(args.k_dt),
        k_geom=float(args.k_geom),
        k_metric=float(args.k_metric),
        detg_floor=float(args.detg_floor),
    )

    reports = out_dir / "reports"
    rows_path = reports / "dt_collapse_rows_v1.json"
    summary_path = reports / "dt_collapse_summary_v1.json"
    _write_json(rows_path, rows_payload)
    _write_json(summary_path, summary_payload)
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "dt_collapse_lens_v1",
                "source_kind": source_kind,
                "source_path": str(selected_path),
                "rows_out": str(rows_path),
                "summary_out": str(summary_path),
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
