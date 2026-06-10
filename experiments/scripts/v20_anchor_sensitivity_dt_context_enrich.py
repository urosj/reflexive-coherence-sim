#!/usr/bin/env python3
"""Enrich anchor-sensitivity dt-context artifact with explicit collapse-band locality surfaces."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable, Mapping

import v20_dt_collapse_lens as lens
import v20_output_hygiene as hygiene

ROOT = Path(__file__).resolve().parents[2]
INPUT_SCHEMA_ID = "v20_anchor_sensitivity_dt_context_comparison_v1"

LOCALITY_ENRICHMENT_POLICY_ID = "v20_dt_collapse_band_interval_anchor_locality_v1"
LOCALITY_REFERENCE_POLICY_ID = "v20_anchor_locality_perturb_relative_reference_step_v1"
BOUNDARY_MAGNITUDE_POLICY_ID = "v20_boundary_sensitivity_magnitude_sidecar_v1"


def _resolve(path: Path, *, repo_root: Path) -> Path:
    return path if path.is_absolute() else (repo_root / path).resolve()


def _sha256_path(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _canonical_hash(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _to_float(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _iter_run_logs(packet_root: Path) -> list[Path]:
    base = packet_root / "inputs" / "per_delta"
    return sorted(base.glob("*/runs/*/run.log"))


def _parse_run_tokens(run_dir_name: str) -> tuple[str | None, str | None, str | None]:
    parts = run_dir_name.split("__")
    if len(parts) < 6:
        return (None, None, None)
    return (parts[2], parts[3], parts[4])


def _contiguous_intervals(steps: Iterable[int]) -> list[dict[str, int]]:
    vals = sorted(set(int(s) for s in steps))
    if not vals:
        return []
    intervals: list[dict[str, int]] = []
    start = vals[0]
    prev = vals[0]
    for step in vals[1:]:
        if step == prev + 1:
            prev = step
            continue
        intervals.append({"start_step": int(start), "end_step": int(prev), "length_steps": int(prev - start + 1)})
        start = step
        prev = step
    intervals.append({"start_step": int(start), "end_step": int(prev), "length_steps": int(prev - start + 1)})
    return intervals


def _summarize(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "min": None, "median": None, "mean": None, "max": None}
    vals = sorted(values)
    n = len(vals)
    med = vals[n // 2] if n % 2 else (vals[(n // 2) - 1] + vals[n // 2]) / 2.0
    return {
        "count": int(n),
        "min": float(vals[0]),
        "median": float(med),
        "mean": float(sum(vals) / n),
        "max": float(vals[-1]),
    }


def _derive_boundary_magnitude(eps_payload: Mapping[str, Any]) -> dict[str, Any]:
    boundary_by_delta = eps_payload.get("boundary_sensitive_by_delta")
    if not isinstance(boundary_by_delta, Mapping):
        return {
            "status": "insufficient",
            "primary_metric_id": None,
            "primary_magnitude": None,
            "basis": "missing_boundary_sensitive_by_delta",
            "missing_fields": ["missing_boundary_sensitive_by_delta"],
        }
    per_delta: dict[str, dict[str, float | None]] = {}
    contrasts: list[float] = []
    variances: list[float] = []
    for delta in ("delta_random", "delta_proxy_aligned"):
        row = boundary_by_delta.get(delta)
        if not isinstance(row, Mapping):
            per_delta[delta] = {"rb_contrast_abs": None, "micro_variance": None}
            continue
        contrast = _to_float(row.get("rb_contrast_abs"))
        variance = _to_float(row.get("micro_variance"))
        per_delta[delta] = {
            "rb_contrast_abs": float(contrast) if contrast is not None else None,
            "micro_variance": float(variance) if variance is not None else None,
        }
        if contrast is not None:
            contrasts.append(abs(float(contrast)))
        if variance is not None:
            variances.append(abs(float(variance)))
    if contrasts:
        return {
            "status": "computed",
            "primary_metric_id": "rb_contrast_abs_max_across_delta_types",
            "primary_magnitude": float(max(contrasts)),
            "basis": "derived_from_boundary_sensitive_by_delta.rb_contrast_abs",
            "rb_contrast_abs_summary": _summarize(contrasts),
            "micro_variance_summary": _summarize(variances),
            "per_delta": per_delta,
            "missing_fields": [],
        }
    return {
        "status": "insufficient",
        "primary_metric_id": None,
        "primary_magnitude": None,
        "basis": "missing_rb_contrast_abs",
        "rb_contrast_abs_summary": _summarize(contrasts),
        "micro_variance_summary": _summarize(variances),
        "per_delta": per_delta,
        "missing_fields": ["missing_rb_contrast_abs"],
    }


def enrich_context_report(
    *,
    comparison_payload: Mapping[str, Any],
    comparison_path: Path,
    repo_root: Path,
    anchor_reference_step: int,
    anchor_window_half_width_steps: int,
) -> dict[str, Any]:
    if str(comparison_payload.get("schema_id") or "") != INPUT_SCHEMA_ID:
        raise ValueError(
            f"Unexpected comparison schema: {comparison_payload.get('schema_id')!r}; expected {INPUT_SCHEMA_ID!r}"
        )
    params = comparison_payload.get("analysis_parameters")
    if not isinstance(params, Mapping):
        raise ValueError("comparison payload missing analysis_parameters")
    s0 = int(params.get("s0") or 1)
    s1 = int(params.get("s1") or 80)
    w_pre = int(params.get("w_pre") or 20)
    w_post = int(params.get("w_post") or 10)
    k_dt = float(params.get("k_dt") or 2.0)
    k_geom = float(params.get("k_geom") or 2.0)
    k_metric = float(params.get("k_metric") or 2.0)
    detg_floor = float(params.get("detg_floor") or 1e-30)

    enriched = json.loads(json.dumps(comparison_payload))
    packet_map = enriched.get("packet_comparisons")
    if not isinstance(packet_map, dict):
        raise ValueError("comparison payload missing packet_comparisons")

    window_start = max(s0, int(anchor_reference_step - anchor_window_half_width_steps))
    window_end = min(s1, int(anchor_reference_step + anchor_window_half_width_steps))

    summary_rows: list[dict[str, Any]] = []
    for packet_id in sorted(packet_map.keys()):
        packet = packet_map.get(packet_id)
        if not isinstance(packet, dict):
            continue
        packet_root_raw = packet.get("packet_root")
        packet_root = _resolve(Path(str(packet_root_raw)), repo_root=repo_root)
        run_logs = _iter_run_logs(packet_root)
        dt_by_eps = packet.get("dt_by_epsilon")
        if not isinstance(dt_by_eps, dict):
            continue

        by_eps_records: dict[str, list[dict[str, Any]]] = {str(eps): [] for eps in dt_by_eps.keys()}
        run_records: list[dict[str, Any]] = []
        source_kind_counts: dict[str, int] = {}

        for run_log in run_logs:
            delta_type, lane, eps = _parse_run_tokens(run_log.parent.name)
            if eps is None or eps not in by_eps_records:
                continue
            source_path, source_kind, source_run_log = lens._choose_source(
                run_log_path=run_log,
                hook_stream_path=None,
                telemetry_jsonl_path=None,
                repo_root=repo_root,
            )
            rows_payload, _ = lens.build_dt_collapse_payloads(
                source_path=source_path,
                source_kind=source_kind,
                source_run_log_path=source_run_log,
                s0=s0,
                s1=s1,
                w_pre=w_pre,
                w_post=w_post,
                k_dt=k_dt,
                k_geom=k_geom,
                k_metric=k_metric,
                detg_floor=detg_floor,
            )
            rows = rows_payload.get("rows")
            if not isinstance(rows, list):
                continue
            dip_steps = [int(r.get("step")) for r in rows if bool(r.get("dt_dip_flag"))]
            dip_intervals = _contiguous_intervals(dip_steps)
            dip_total = sum(int(iv["length_steps"]) for iv in dip_intervals)
            overlap_steps = 0
            centers: list[float] = []
            for iv in dip_intervals:
                start = int(iv["start_step"])
                end = int(iv["end_step"])
                inter_start = max(start, window_start)
                inter_end = min(end, window_end)
                if inter_end >= inter_start:
                    overlap_steps += int(inter_end - inter_start + 1)
                centers.append((float(start) + float(end)) / 2.0)
            overlap_fraction = (float(overlap_steps) / float(dip_total)) if dip_total > 0 else 0.0
            center_distance_median = None
            if centers:
                sorted_centers = sorted(abs(c - float(anchor_reference_step)) for c in centers)
                n = len(sorted_centers)
                center_distance_median = (
                    sorted_centers[n // 2]
                    if n % 2
                    else (sorted_centers[(n // 2) - 1] + sorted_centers[n // 2]) / 2.0
                )

            source_kind_counts[source_kind] = source_kind_counts.get(source_kind, 0) + 1
            run_record = {
                "run_dir_name": run_log.parent.name,
                "run_log_path": str(run_log.resolve()),
                "delta_type": str(delta_type or ""),
                "lane": str(lane or ""),
                "epsilon_label": str(eps),
                "dt_source_kind": source_kind,
                "dt_source_authoritative": bool(source_kind in {"hook_stream", "hook_stream_from_run_log"}),
                "dip_intervals": dip_intervals,
                "dip_step_count": int(dip_total),
                "anchor_window_start_step": int(window_start),
                "anchor_window_end_step": int(window_end),
                "anchor_overlap_step_count": int(overlap_steps),
                "anchor_overlap_fraction": float(overlap_fraction),
                "band_center_distance_median_steps": (
                    float(center_distance_median) if center_distance_median is not None else None
                ),
            }
            by_eps_records[str(eps)].append(run_record)
            run_records.append(run_record)

        packet["dt_collapse_band_intervals_by_run"] = run_records
        packet["dt_source_kind_counts"] = dict(sorted(source_kind_counts.items()))
        packet["anchor_locality_policy"] = {
            "locality_enrichment_policy_id": LOCALITY_ENRICHMENT_POLICY_ID,
            "anchor_reference_policy_id": LOCALITY_REFERENCE_POLICY_ID,
            "anchor_reference_step": int(anchor_reference_step),
            "anchor_window_half_width_steps": int(anchor_window_half_width_steps),
            "anchor_window_start_step": int(window_start),
            "anchor_window_end_step": int(window_end),
        }

        for eps, eps_payload in dt_by_eps.items():
            if not isinstance(eps_payload, dict):
                continue
            records = by_eps_records.get(str(eps), [])
            overlap_values = [float(r["anchor_overlap_fraction"]) for r in records]
            center_values = [
                float(r["band_center_distance_median_steps"])
                for r in records
                if r.get("band_center_distance_median_steps") is not None
            ]
            runs_with_dips = sum(1 for r in records if int(r.get("dip_step_count") or 0) > 0)
            total_intervals = sum(len(r.get("dip_intervals") or []) for r in records)
            eps_payload["anchor_locality"] = {
                "status": "computed",
                "anchor_reference_step": int(anchor_reference_step),
                "anchor_window_start_step": int(window_start),
                "anchor_window_end_step": int(window_end),
                "run_count_evaluated": int(len(records)),
                "runs_with_dip_intervals": int(runs_with_dips),
                "runs_without_dip_intervals": int(len(records) - runs_with_dips),
                "total_dip_intervals": int(total_intervals),
                "overlap_fraction_summary": _summarize(overlap_values),
                "band_center_distance_steps_summary": _summarize(center_values),
                "basis": (
                    "explicit_run_interval_overlap"
                    if runs_with_dips > 0
                    else "explicit_no_dip_intervals_observed"
                ),
            }
            eps_payload["boundary_magnitude"] = _derive_boundary_magnitude(eps_payload)
            summary_rows.append(
                {
                    "packet_id": str(packet_id),
                    "epsilon_label": str(eps),
                    "run_count_evaluated": int(len(records)),
                    "runs_with_dip_intervals": int(runs_with_dips),
                    "total_dip_intervals": int(total_intervals),
                    "overlap_fraction_median": _to_float(eps_payload["anchor_locality"]["overlap_fraction_summary"]["median"]),
                    "band_center_distance_median_steps": _to_float(
                        eps_payload["anchor_locality"]["band_center_distance_steps_summary"]["median"]
                    ),
                    "boundary_primary_magnitude": _to_float((eps_payload["boundary_magnitude"] or {}).get("primary_magnitude")),
                    "boundary_primary_metric_id": str((eps_payload["boundary_magnitude"] or {}).get("primary_metric_id") or ""),
                }
            )

    enriched["locality_enrichment"] = {
        "schema_id": "v20_anchor_sensitivity_dt_context_locality_enrichment_v1",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "explore_only_header": hygiene.build_explore_only_header(
            note="Paper-20 anchor-sensitivity dt-context locality enrichment"
        ),
        "input_report_path": str(comparison_path),
        "input_report_hash_sha256": f"sha256:{_sha256_path(comparison_path)}",
        "locality_enrichment_policy_id": LOCALITY_ENRICHMENT_POLICY_ID,
        "boundary_magnitude_policy_id": BOUNDARY_MAGNITUDE_POLICY_ID,
        "anchor_reference_policy_id": LOCALITY_REFERENCE_POLICY_ID,
        "anchor_reference_step": int(anchor_reference_step),
        "anchor_window_half_width_steps": int(anchor_window_half_width_steps),
        "anchor_window_start_step": int(window_start),
        "anchor_window_end_step": int(window_end),
        "rows": summary_rows,
    }
    enriched["locality_enrichment"]["rows_hash_sha256"] = f"sha256:{_canonical_hash(summary_rows)}"
    return enriched


def _write_json(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("enrich-context", help="Enrich dt-context comparison with explicit collapse-band interval locality.")
    p.add_argument("--comparison-report", type=Path, required=True)
    p.add_argument("--anchor-reference-step", type=int, default=1)
    p.add_argument("--anchor-window-half-width-steps", type=int, default=None)
    p.add_argument("--repo-root", type=Path, default=ROOT)
    p.add_argument("--out-dir", type=Path, required=True)
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    if args.cmd != "enrich-context":
        raise ValueError(f"Unsupported command: {args.cmd}")

    repo_root = _resolve(args.repo_root, repo_root=ROOT)
    comparison_path = _resolve(args.comparison_report, repo_root=repo_root)
    out_dir = _resolve(args.out_dir, repo_root=repo_root)
    comparison_payload = json.loads(comparison_path.read_text(encoding="utf-8"))
    params = comparison_payload.get("analysis_parameters")
    default_half_width = int((params or {}).get("w_pre") or 20) if isinstance(params, Mapping) else 20
    half_width = int(args.anchor_window_half_width_steps) if args.anchor_window_half_width_steps is not None else default_half_width

    enriched = enrich_context_report(
        comparison_payload=comparison_payload,
        comparison_path=comparison_path,
        repo_root=repo_root,
        anchor_reference_step=int(args.anchor_reference_step),
        anchor_window_half_width_steps=half_width,
    )
    out_path = out_dir / "reports" / "anchor_sensitivity_dt_context_comparison_v1.json"
    _write_json(out_path, enriched)
    print(
        json.dumps(
            {"status": "ok", "artifact": "anchor_sensitivity_dt_context_comparison_v1", "out": str(out_path)},
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
