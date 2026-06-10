#!/usr/bin/env python3
"""Build Paper-20 anchor-sensitivity dt-context comparison from packet roots."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from typing import Any

import v20_dt_collapse_lens as dt_lens
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_ID = "v20_anchor_sensitivity_dt_context_comparison_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _summ(values: list[float]) -> dict[str, Any]:
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    vals = [float(v) for v in values]
    return {
        "count": len(vals),
        "min": float(min(vals)),
        "median": float(median(vals)),
        "mean": float(sum(vals) / float(len(vals))),
        "max": float(max(vals)),
    }


def _parse_packet_arg(raw: str) -> tuple[str, Path]:
    if "=" not in raw:
        raise ValueError(f"Invalid --packet value {raw!r}; expected id=path")
    packet_id, path_text = raw.split("=", 1)
    packet_id = packet_id.strip()
    if not packet_id:
        raise ValueError(f"Invalid --packet value {raw!r}; empty id")
    return (packet_id, Path(path_text.strip()))


def _parse_pair_arg(raw: str) -> tuple[str, str, str]:
    parts = [p.strip() for p in raw.split(":")]
    if len(parts) != 3 or not all(parts):
        raise ValueError(f"Invalid --pair value {raw!r}; expected label:packet_a:packet_b")
    return (parts[0], parts[1], parts[2])


def _run_id_parts(run_dir_name: str) -> tuple[str, str, str, str, str]:
    parts = run_dir_name.split("__")
    if len(parts) < 6:
        raise ValueError(f"Unexpected run dir name: {run_dir_name}")
    landscape_id, gic_id, delta_type, lane, epsilon_label = parts[:5]
    return (landscape_id, gic_id, delta_type, lane, epsilon_label)


def _dip_intervals(rows: list[dict[str, Any]]) -> list[list[int]]:
    intervals: list[list[int]] = []
    start: int | None = None
    prev_step: int | None = None
    for row in rows:
        step = int(row["step"])
        dip = bool(row.get("dt_dip_flag"))
        if dip and start is None:
            start = step
            prev_step = step
            continue
        if dip and start is not None:
            prev_step = step
            continue
        if (not dip) and start is not None:
            intervals.append([int(start), int(prev_step if prev_step is not None else start)])
            start = None
            prev_step = None
    if start is not None:
        intervals.append([int(start), int(prev_step if prev_step is not None else start)])
    return intervals


def _interval_overlap_and_distance(
    *,
    intervals: list[list[int]],
    anchor_window_start_step: int,
    anchor_window_end_step: int,
    anchor_reference_step: int,
) -> tuple[int, float, float | None]:
    if not intervals:
        return (0, 0.0, None)
    overlap_steps = 0
    total_steps = 0
    centers: list[float] = []
    for a, b in intervals:
        lo = int(min(a, b))
        hi = int(max(a, b))
        total_steps += (hi - lo + 1)
        ov_lo = max(lo, anchor_window_start_step)
        ov_hi = min(hi, anchor_window_end_step)
        if ov_hi >= ov_lo:
            overlap_steps += (ov_hi - ov_lo + 1)
        centers.append((float(lo) + float(hi)) / 2.0)
    overlap_frac = float(overlap_steps / float(total_steps)) if total_steps > 0 else 0.0
    center_dist = median([abs(c - float(anchor_reference_step)) for c in centers]) if centers else None
    return (int(overlap_steps), overlap_frac, (float(center_dist) if center_dist is not None else None))


def _build_packet_summary(
    *,
    packet_root: Path,
    packet_id: str,
    repo_root: Path,
    s0: int,
    s1: int,
    w_pre: int,
    w_post: int,
    k_dt: float,
    k_geom: float,
    k_metric: float,
    detg_floor: float,
    anchor_reference_step: int,
    anchor_window_half_width_steps: int,
) -> dict[str, Any]:
    reports = packet_root / "reports"
    directionality = json.loads((reports / "directionality_delta_payload_v1.json").read_text(encoding="utf-8"))
    divergence = json.loads((reports / "divergence_sensitivity_report_v1.json").read_text(encoding="utf-8"))
    switch_payload = json.loads((reports / "switch_event_payload_v1.json").read_text(encoding="utf-8"))
    tranche = json.loads((reports / "section6c_perturb_tranche_summary_v1.json").read_text(encoding="utf-8"))

    directionality_by_eps = {
        str(rec.get("epsilon_label") or ""): rec
        for rec in directionality.get("records", [])
        if isinstance(rec, dict) and str(rec.get("epsilon_label") or "")
    }
    boundary_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for rec in divergence.get("records", []):
        if not isinstance(rec, dict):
            continue
        eps = str(rec.get("epsilon_label") or "")
        delta = str(rec.get("delta_type") or "")
        if eps and delta:
            boundary_by_key[(eps, delta)] = rec

    anchor_window_start = max(1, int(anchor_reference_step) - int(anchor_window_half_width_steps))
    anchor_window_end = int(anchor_reference_step) + int(anchor_window_half_width_steps)

    lane_delta_eps_runs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    epsilon_runs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    dt_source_counts: Counter[str] = Counter()
    interval_rows: list[dict[str, Any]] = []

    runs_root = packet_root / "inputs" / "per_delta"
    for run_log in sorted(runs_root.glob("*/runs/*/run.log")):
        run_dir_name = run_log.parent.name
        landscape_id, _, delta_type, lane, epsilon_label = _run_id_parts(run_dir_name)
        source_path, source_kind, source_run_log = dt_lens._choose_source(
            run_log_path=run_log,
            hook_stream_path=None,
            telemetry_jsonl_path=None,
            repo_root=repo_root,
        )
        rows_payload, summary_payload = dt_lens.build_dt_collapse_payloads(
            source_path=source_path,
            source_kind=source_kind,
            source_run_log_path=source_run_log,
            s0=int(s0),
            s1=int(s1),
            w_pre=int(w_pre),
            w_post=int(w_post),
            k_dt=float(k_dt),
            k_geom=float(k_geom),
            k_metric=float(k_metric),
            detg_floor=float(detg_floor),
        )
        selected = summary_payload["selected_range"]
        intervals = _dip_intervals(rows_payload["rows"])
        overlap_steps, overlap_frac, center_dist = _interval_overlap_and_distance(
            intervals=intervals,
            anchor_window_start_step=anchor_window_start,
            anchor_window_end_step=anchor_window_end,
            anchor_reference_step=anchor_reference_step,
        )
        run_row = {
            "run_dir_name": run_dir_name,
            "run_log_path": str(run_log),
            "delta_type": delta_type,
            "lane": lane,
            "epsilon_label": epsilon_label,
            "dt_source_kind": source_kind,
            "dt_source_authoritative": bool(source_kind.startswith("hook_stream")),
            "dt_collapse_ratio": float(selected["dt_collapse_ratio_baseline_over_min"] or 0.0),
            "dt_dip_duration_steps": int(selected["duration_below_threshold_steps"] or 0),
            "degraded_rows_count": int(selected["classification_degraded_rows_count"] or 0),
            "candidate_class_counts": dict(selected.get("candidate_class_counts") or {}),
        }
        lane_delta_eps_runs[f"{delta_type}|{epsilon_label}|{lane}"].append(run_row)
        epsilon_runs[epsilon_label].append(run_row)
        dt_source_counts[source_kind] += 1
        interval_rows.append(
            {
                "run_dir_name": run_dir_name,
                "run_log_path": str(run_log),
                "delta_type": delta_type,
                "lane": lane,
                "epsilon_label": epsilon_label,
                "dt_source_kind": source_kind,
                "dt_source_authoritative": bool(source_kind.startswith("hook_stream")),
                "dip_intervals": intervals,
                "dip_step_count": int(sum((b - a + 1) for a, b in intervals)),
                "anchor_window_start_step": int(anchor_window_start),
                "anchor_window_end_step": int(anchor_window_end),
                "anchor_overlap_step_count": int(overlap_steps),
                "anchor_overlap_fraction": float(overlap_frac),
                "band_center_distance_median_steps": center_dist,
            }
        )

    dt_by_delta_epsilon_lane: dict[str, Any] = {}
    for key in sorted(lane_delta_eps_runs.keys()):
        rows = lane_delta_eps_runs[key]
        ratios = [float(r["dt_collapse_ratio"]) for r in rows]
        durs = [float(r["dt_dip_duration_steps"]) for r in rows]
        degrades = [float(r["degraded_rows_count"]) for r in rows]
        dt_by_delta_epsilon_lane[key] = {
            "run_count": len(rows),
            "dt_collapse_ratio": _summ(ratios),
            "dt_dip_duration_steps": _summ(durs),
            "degraded_rows_count": _summ(degrades),
            "stiffness_run_fraction": float(
                sum(1 for r in rows if int((r.get("candidate_class_counts") or {}).get("stiffness_only", 0)) > 0)
                / float(len(rows))
            )
            if rows
            else 0.0,
            "spark_adjacent_run_fraction": float(
                sum(1 for r in rows if int((r.get("candidate_class_counts") or {}).get("spark_adjacent", 0)) > 0)
                / float(len(rows))
            )
            if rows
            else 0.0,
            "strong_run_fraction": float(
                sum(1 for r in rows if int((r.get("candidate_class_counts") or {}).get("strong", 0)) > 0) / float(len(rows))
            )
            if rows
            else 0.0,
        }

    dt_by_epsilon: dict[str, Any] = {}
    for eps in sorted(epsilon_runs.keys()):
        rows = epsilon_runs[eps]
        ratios = [float(r["dt_collapse_ratio"]) for r in rows]
        durs = [float(r["dt_dip_duration_steps"]) for r in rows]
        degraded_fraction = float(sum(1 for r in rows if int(r["degraded_rows_count"]) > 0) / float(len(rows)))
        drec = directionality_by_eps.get(eps, {})
        by_delta: dict[str, Any] = {}
        for delta in ("delta_random", "delta_proxy_aligned"):
            brec = boundary_by_key.get((eps, delta), {})
            by_delta[delta] = {
                "boundary_sensitive": str(brec.get("boundary_sensitive") or "insufficient"),
                "boundary_sensitive_status": str(brec.get("boundary_sensitive_status") or "insufficient"),
                "micro_variance": (float(brec["micro_variance"]) if isinstance(brec.get("micro_variance"), (int, float)) else None),
                "rb_contrast_abs": (float(brec["rb_contrast_abs"]) if isinstance(brec.get("rb_contrast_abs"), (int, float)) else None),
            }
        rb_vals = [v["rb_contrast_abs"] for v in by_delta.values() if isinstance(v.get("rb_contrast_abs"), float)]
        boundary_magnitude = {
            "status": "computed" if rb_vals else "insufficient",
            "basis": "derived_from_boundary_sensitive_by_delta.rb_contrast_abs",
            "primary_metric_id": "rb_contrast_abs_max_across_delta_types",
            "primary_magnitude": (float(max(rb_vals)) if rb_vals else None),
            "rb_contrast_abs_summary": _summ([float(v) for v in rb_vals]) if rb_vals else _summ([]),
            "micro_variance_summary": _summ(
                [float(v["micro_variance"]) for v in by_delta.values() if isinstance(v.get("micro_variance"), float)]
            ),
            "missing_fields": ([] if rb_vals else ["missing_rb_contrast_abs"]),
            "per_delta": by_delta,
        }
        interval_for_eps = [r for r in interval_rows if str(r.get("epsilon_label")) == eps]
        centers = [
            float(r["band_center_distance_median_steps"])
            for r in interval_for_eps
            if isinstance(r.get("band_center_distance_median_steps"), (int, float))
        ]
        overlaps = [float(r.get("anchor_overlap_fraction") or 0.0) for r in interval_for_eps]
        runs_with_dips = sum(1 for r in interval_for_eps if int(r.get("dip_step_count") or 0) > 0)
        total_intervals = sum(len(r.get("dip_intervals") or []) for r in interval_for_eps)
        dt_by_epsilon[eps] = {
            "run_count": len(rows),
            "dt_collapse_ratio": _summ(ratios),
            "dt_dip_duration_steps": _summ(durs),
            "degraded_run_fraction": degraded_fraction,
            "directionality": {
                "delta_delta_on_minus_off": (
                    float(drec["delta_delta_on_minus_off"])
                    if isinstance(drec.get("delta_delta_on_minus_off"), (int, float))
                    else None
                ),
                "rb_contrast_random_on_minus_off": (
                    float(((drec.get("delta_tables") or {}).get("delta_random") or {}).get("rb_contrast_on_minus_off"))
                    if isinstance((((drec.get("delta_tables") or {}).get("delta_random") or {}).get("rb_contrast_on_minus_off")), (int, float))
                    else None
                ),
                "rb_contrast_proxy_on_minus_off": (
                    float(((drec.get("delta_tables") or {}).get("delta_proxy_aligned") or {}).get("rb_contrast_on_minus_off"))
                    if isinstance((((drec.get("delta_tables") or {}).get("delta_proxy_aligned") or {}).get("rb_contrast_on_minus_off")), (int, float))
                    else None
                ),
            },
            "boundary_sensitive_by_delta": by_delta,
            "boundary_magnitude": boundary_magnitude,
            "anchor_locality": {
                "status": "computed",
                "basis": ("explicit_no_dip_intervals_observed" if runs_with_dips == 0 else "explicit_dip_intervals_from_dt_rows"),
                "anchor_reference_step": int(anchor_reference_step),
                "anchor_window_start_step": int(anchor_window_start),
                "anchor_window_end_step": int(anchor_window_end),
                "run_count_evaluated": len(interval_for_eps),
                "runs_with_dip_intervals": int(runs_with_dips),
                "runs_without_dip_intervals": int(len(interval_for_eps) - runs_with_dips),
                "total_dip_intervals": int(total_intervals),
                "overlap_fraction_summary": _summ(overlaps),
                "band_center_distance_steps_summary": _summ(centers),
            },
        }

    switch_events_total = int(
        sum(
            int(rec.get("switch_event_count") or 0)
            for rec in switch_payload.get("records", [])
            if isinstance(rec, dict)
        )
    )
    return {
        "packet_id": packet_id,
        "packet_root": str(packet_root),
        "run_count": int(sum(len(v) for v in lane_delta_eps_runs.values())),
        "expected_run_count_summary": int(tranche.get("run_count") or 0),
        "switch_events_total": switch_events_total,
        "threshold_policy_id": str(tranche.get("threshold_policy_id") or ""),
        "t_star_policy_id": str(tranche.get("t_star_policy_id") or ""),
        "t_star_selection_meta": tranche.get("t_star_selection_meta"),
        "anchor_locality_policy": {
            "locality_enrichment_policy_id": "v20_dt_collapse_band_interval_anchor_locality_v1",
            "anchor_reference_policy_id": "v20_anchor_locality_perturb_relative_reference_step_v1",
            "anchor_reference_step": int(anchor_reference_step),
            "anchor_window_half_width_steps": int(anchor_window_half_width_steps),
            "anchor_window_start_step": int(anchor_window_start),
            "anchor_window_end_step": int(anchor_window_end),
        },
        "directionality_computable": bool(directionality.get("directionality_computable")),
        "directionality_verdict": str(directionality.get("verdict") or "insufficient"),
        "replay_evidence_scope": str(tranche.get("replay_evidence_scope") or ""),
        "dt_source_kind_counts": dict(sorted(dt_source_counts.items())),
        "dt_by_delta_epsilon_lane": dt_by_delta_epsilon_lane,
        "dt_by_epsilon": dt_by_epsilon,
        "dt_collapse_band_intervals_by_run": interval_rows,
    }


def _pair_payload(*, label: str, packet_a: str, packet_b: str, packet_map: dict[str, Any]) -> dict[str, Any]:
    pa = packet_map[packet_a]
    pb = packet_map[packet_b]
    eps_keys = sorted(set((pa.get("dt_by_epsilon") or {}).keys()) & set((pb.get("dt_by_epsilon") or {}).keys()))
    per_eps: dict[str, Any] = {}
    for eps in eps_keys:
        ea = ((pa.get("dt_by_epsilon") or {}).get(eps) or {})
        eb = ((pb.get("dt_by_epsilon") or {}).get(eps) or {})
        dda = (((ea.get("directionality") or {}).get("delta_delta_on_minus_off")))
        ddb = (((eb.get("directionality") or {}).get("delta_delta_on_minus_off")))
        rda = (((ea.get("dt_collapse_ratio") or {}).get("median")))
        rdb = (((eb.get("dt_collapse_ratio") or {}).get("median")))
        per_eps[eps] = {
            "dt_collapse_ratio_median_a": rda,
            "dt_collapse_ratio_median_b": rdb,
            "dt_collapse_ratio_median_diff_b_minus_a": (
                (float(rdb) - float(rda))
                if isinstance(rda, (int, float)) and isinstance(rdb, (int, float))
                else None
            ),
            "directionality_delta_delta_a": dda,
            "directionality_delta_delta_b": ddb,
            "directionality_delta_delta_diff_b_minus_a": (
                (float(ddb) - float(dda))
                if isinstance(dda, (int, float)) and isinstance(ddb, (int, float))
                else None
            ),
            "boundary_sensitive_random_a": str(
                ((((ea.get("boundary_sensitive_by_delta") or {}).get("delta_random") or {}).get("boundary_sensitive")) or "")
            ),
            "boundary_sensitive_random_b": str(
                ((((eb.get("boundary_sensitive_by_delta") or {}).get("delta_random") or {}).get("boundary_sensitive")) or "")
            ),
            "boundary_sensitive_proxy_a": str(
                ((((ea.get("boundary_sensitive_by_delta") or {}).get("delta_proxy_aligned") or {}).get("boundary_sensitive")) or "")
            ),
            "boundary_sensitive_proxy_b": str(
                ((((eb.get("boundary_sensitive_by_delta") or {}).get("delta_proxy_aligned") or {}).get("boundary_sensitive")) or "")
            ),
        }
    return {"label": label, "packet_a": packet_a, "packet_b": packet_b, "per_epsilon": per_eps}


def _parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build-comparison")
    b.add_argument("--packet", action="append", required=True, help="packet mapping: id=packet_root")
    b.add_argument("--pair", action="append", required=True, help="pair mapping: label:packet_a:packet_b")
    b.add_argument("--repo-root", type=Path, default=ROOT)
    b.add_argument("--s0", type=int, default=1)
    b.add_argument("--s1", type=int, default=80)
    b.add_argument("--w-pre", type=int, default=20)
    b.add_argument("--w-post", type=int, default=10)
    b.add_argument("--k-dt", type=float, default=2.0)
    b.add_argument("--k-geom", type=float, default=2.0)
    b.add_argument("--k-metric", type=float, default=2.0)
    b.add_argument("--detg-floor", type=float, default=1e-30)
    b.add_argument("--anchor-reference-step", type=int, default=1)
    b.add_argument("--anchor-window-half-width-steps", type=int, default=20)
    b.add_argument("--out-dir", type=Path, required=True)
    return p.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "build-comparison":
        raise ValueError(f"Unsupported cmd: {args.cmd}")
    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)

    packet_defs = [_parse_packet_arg(raw) for raw in args.packet]
    packet_map: dict[str, Any] = {}
    for packet_id, packet_root_raw in packet_defs:
        packet_root = _resolve(packet_root_raw, repo_root=repo_root)
        packet_map[packet_id] = _build_packet_summary(
            packet_root=packet_root,
            packet_id=packet_id,
            repo_root=repo_root,
            s0=int(args.s0),
            s1=int(args.s1),
            w_pre=int(args.w_pre),
            w_post=int(args.w_post),
            k_dt=float(args.k_dt),
            k_geom=float(args.k_geom),
            k_metric=float(args.k_metric),
            detg_floor=float(args.detg_floor),
            anchor_reference_step=int(args.anchor_reference_step),
            anchor_window_half_width_steps=int(args.anchor_window_half_width_steps),
        )

    pair_payload = []
    for raw in args.pair:
        label, packet_a, packet_b = _parse_pair_arg(raw)
        if packet_a not in packet_map or packet_b not in packet_map:
            raise ValueError(f"Pair references unknown packet ids: {raw}")
        pair_payload.append(_pair_payload(label=label, packet_a=packet_a, packet_b=packet_b, packet_map=packet_map))

    payload: dict[str, Any] = {
        "schema_id": SCHEMA_ID,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 anchor sensitivity dt-context comparison (explore-only)"
        ),
        "dt_policy_id": dt_lens.DT_POLICY_ID,
        "dt_source_policy_id": dt_lens.DT_SOURCE_POLICY_ID,
        "analysis_parameters": {
            "s0": int(args.s0),
            "s1": int(args.s1),
            "w_pre": int(args.w_pre),
            "w_post": int(args.w_post),
            "k_dt": float(args.k_dt),
            "k_geom": float(args.k_geom),
            "k_metric": float(args.k_metric),
            "detg_floor": float(args.detg_floor),
        },
        "packet_comparisons": packet_map,
        "anchor_policy_sensitivity_pairs": pair_payload,
        "cell4_control_dt_context": {},
    }

    payload["comparison_hash_sha256"] = f"sha256:{_canonical_hash(payload)}"
    payload["section11_checks"] = {
        "schema_present_hard_check_pass": bool(payload["schema_id"] == SCHEMA_ID),
        "packet_map_nonempty_hard_check_pass": bool(len(packet_map) > 0),
        "pairs_nonempty_hard_check_pass": bool(len(pair_payload) > 0),
        "dt_source_authority_fields_present_hard_check_pass": bool(
            all("dt_source_kind_counts" in p for p in packet_map.values())
        ),
    }
    payload["section12_watchlist"] = {
        "no_switch_events_regime": (
            "warn" if all(int((p.get("switch_events_total") or 0)) == 0 for p in packet_map.values()) else "ok"
        ),
        "degraded_dt_source_fallback_present": (
            "warn"
            if any(("telemetry_jsonl_fallback" in (p.get("dt_source_kind_counts") or {})) for p in packet_map.values())
            else "ok"
        ),
    }

    reports = out_dir / "reports"
    reports.mkdir(parents=True, exist_ok=True)
    out_path = reports / "anchor_sensitivity_dt_context_comparison_v1.json"
    out_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "status": "ok",
                "artifact": "anchor_sensitivity_dt_context_comparison_v1",
                "out": str(out_path),
                "path_hash_sha256": f"sha256:{_sha256_path(out_path)}",
            },
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
