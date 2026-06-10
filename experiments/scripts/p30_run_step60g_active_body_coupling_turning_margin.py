#!/usr/bin/env python3
"""P30 Step 60G: active-body coupling and turning-point margin diagnostic."""

from __future__ import annotations

import argparse
import json
import math
import shutil
from pathlib import Path
from statistics import mean, median
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60g-active-body-coupling-turning-margin-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60g_active_body_coupling_turning_margin_summary_v1.json"
SOURCE_60F = (
    ROOT
    / "outputs/p30/step60f-theory-code-concentration-synthesis-v1"
    / "p30_step60f_theory_code_concentration_synthesis_summary.json"
)
SOURCE_60E_ROWS = (
    ROOT
    / "outputs/p30/step60e-long-gaussian-relaxation-turning-point-v1"
    / "p30_step60e_long_gaussian_relaxation_turning_point_rows.json"
)


INTRO = """\
Step 60G is the analysis gate before proposing new geometry.

Step 60F showed that spread-area coherence/mass is expected to be
concentration-prone in the current RC PDE implementation. The next question is
therefore not "how do we make a broader shape," but:

  when is broad support still active distributed C/transport support,
  and when is it only passive metric/readback ghost around a peak?

This diagnostic uses the Step 60E field dumps only. It does not run CUDA and it
does not propose a new geometry. It classifies whether the non-peak body keeps
C mass, J/flux authority, and metric/readback overlap after the concentration
turning point.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify active-body coupling versus passive ghost support in Step 60E fields.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60f", type=Path, default=SOURCE_60F)
    parser.add_argument("--source-60e-rows", type=Path, default=SOURCE_60E_ROWS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60g_active_body_coupling_turning_margin")
    parser.add_argument("--top-frac", type=float, default=0.01)
    parser.add_argument("--metric-top-frac", type=float, default=0.05)
    parser.add_argument("--readback-top-frac", type=float, default=0.05)
    parser.add_argument("--baseline-quantile", type=float, default=0.05)
    parser.add_argument("--low-c-threshold", type=float, default=0.02)
    parser.add_argument("--active-score-threshold", type=float, default=0.20)
    parser.add_argument("--weak-active-score-threshold", type=float, default=0.10)
    parser.add_argument("--ghost-threshold", type=float, default=0.60)
    parser.add_argument("--metric-overlap-threshold", type=float, default=0.15)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_json_sanitize(payload), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(_json_sanitize(row), sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _json_sanitize(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _json_sanitize(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_sanitize(v) for v in value]
    if isinstance(value, np.integer):
        return int(value)
    if isinstance(value, np.floating):
        value = float(value)
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    return value


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    out: dict[int, int] = {}
    for idx, step in enumerate(steps.tolist()):
        out.setdefault(int(step), int(idx))
    return out


def _top_mask(values: np.ndarray, frac: float) -> np.ndarray:
    flat = np.asarray(values, dtype=np.float32).reshape(-1)
    n = int(flat.size)
    k = max(1, int(round(float(frac) * n)))
    if k >= n:
        threshold = float(np.nanmin(flat))
    else:
        threshold = float(np.partition(np.nan_to_num(flat, nan=0.0), n - k)[n - k])
    return np.asarray(values) >= threshold


def _centered_support(values: np.ndarray | None, frac: float) -> np.ndarray | None:
    if values is None:
        return None
    arr = np.asarray(values, dtype=np.float32)
    centered = np.abs(arr - np.nanmedian(arr))
    if float(np.nanmax(centered)) <= 1.0e-12:
        return np.zeros(arr.shape, dtype=bool)
    return _top_mask(np.nan_to_num(centered, nan=0.0), frac)


def _optional_series(z: np.lib.npyio.NpzFile, key: str) -> tuple[np.ndarray, dict[int, int]] | None:
    step_key = f"{key}__steps"
    if key not in z.files or step_key not in z.files:
        return None
    return np.asarray(z[key], dtype=np.float32), _index_by_step(z[step_key])


def _select(series: tuple[np.ndarray, dict[int, int]] | None, step: int) -> np.ndarray | None:
    if series is None:
        return None
    arr, index = series
    idx = index.get(int(step))
    if idx is None:
        return None
    return np.asarray(arr[idx], dtype=np.float32)


def _baseline(C: np.ndarray, row: dict[str, Any], args: argparse.Namespace) -> float:
    if row.get("baseline_mode") == "fixed_background" and row.get("baseline_value") is not None:
        return float(row["baseline_value"])
    return float(np.quantile(C, float(args.baseline_quantile)))


def _field_sample_metrics(
    *,
    row: dict[str, Any],
    step: int,
    C: np.ndarray,
    J: np.ndarray | None,
    G: np.ndarray | None,
    RB: np.ndarray | None,
    args: argparse.Namespace,
) -> dict[str, Any]:
    values = np.asarray(C, dtype=np.float32)
    baseline = _baseline(values, row, args)
    excess = np.clip(values - baseline, 0.0, None)
    total_c = float(np.sum(excess, dtype=np.float64))
    n = int(excess.size)
    peak = _top_mask(excess, float(args.top_frac)) if total_c > 1.0e-12 else np.zeros(excess.shape, dtype=bool)
    c_support = excess > float(args.low_c_threshold)
    body = c_support & (~peak)

    Jv = np.asarray(J, dtype=np.float32) if J is not None else np.zeros(excess.shape, dtype=np.float32)
    j_support_sum = float(np.sum(Jv[c_support], dtype=np.float64))
    metric_top = _centered_support(G, float(args.metric_top_frac))
    readback_top = _centered_support(RB, float(args.readback_top_frac))

    body_c_mass = float(np.sum(excess[body], dtype=np.float64))
    peak_c_mass = float(np.sum(excess[peak], dtype=np.float64))
    body_j_sum = float(np.sum(Jv[body], dtype=np.float64))
    peak_j_sum = float(np.sum(Jv[peak], dtype=np.float64))
    body_c_mass_share = float(body_c_mass / (total_c + 1.0e-12)) if total_c > 0.0 else 0.0
    peak_c_mass_share = float(peak_c_mass / (total_c + 1.0e-12)) if total_c > 0.0 else 0.0
    body_j_authority_share = float(body_j_sum / (j_support_sum + 1.0e-12)) if j_support_sum > 0.0 else 0.0
    peak_j_authority_share = float(peak_j_sum / (j_support_sum + 1.0e-12)) if j_support_sum > 0.0 else 0.0
    active_support_score = math.sqrt(max(body_c_mass_share, 0.0) * max(body_j_authority_share, 0.0))

    def support_fractions(mask: np.ndarray | None) -> dict[str, float | None]:
        if mask is None:
            return {
                "top_low_c_fraction": None,
                "top_low_c_low_j_fraction": None,
                "top_active_body_fraction": None,
                "top_peak_fraction": None,
            }
        count = max(int(np.count_nonzero(mask)), 1)
        if np.any(c_support):
            low_j_threshold = float(np.quantile(Jv[c_support], 0.25))
        else:
            low_j_threshold = float(np.quantile(Jv.reshape(-1), 0.25))
        low_c = ~c_support
        low_c_low_j = low_c & (Jv <= low_j_threshold)
        return {
            "top_low_c_fraction": float(np.count_nonzero(mask & low_c) / count),
            "top_low_c_low_j_fraction": float(np.count_nonzero(mask & low_c_low_j) / count),
            "top_active_body_fraction": float(np.count_nonzero(mask & body) / count),
            "top_peak_fraction": float(np.count_nonzero(mask & peak) / count),
        }

    metric_fracs = support_fractions(metric_top)
    readback_fracs = support_fractions(readback_top)
    metric_active_overlap = metric_fracs["top_active_body_fraction"]
    metric_ghost = metric_fracs["top_low_c_fraction"]
    readback_ghost = readback_fracs["top_low_c_fraction"]
    coupled_active_score = (
        active_support_score * float(metric_active_overlap)
        if metric_active_overlap is not None
        else None
    )
    sum_sq = float(np.sum(excess * excess, dtype=np.float64))
    effective_area_fraction = (
        float((total_c * total_c) / ((sum_sq + 1.0e-12) * float(n))) if total_c > 0.0 else 0.0
    )
    return {
        "row_id": row.get("row_id"),
        "source_id": row.get("source_id"),
        "seed": row.get("seed"),
        "step": int(step),
        "baseline": baseline,
        "structured_mass": total_c,
        "effective_area_fraction": effective_area_fraction,
        "c_support_area_fraction": float(np.count_nonzero(c_support) / max(n, 1)),
        "body_area_fraction": float(np.count_nonzero(body) / max(n, 1)),
        "peak_c_mass_share": peak_c_mass_share,
        "body_c_mass_share": body_c_mass_share,
        "peak_j_authority_share": peak_j_authority_share,
        "body_j_authority_share": body_j_authority_share,
        "active_support_score": active_support_score,
        "metric_top_low_c_fraction": metric_fracs["top_low_c_fraction"],
        "metric_top_low_c_low_j_fraction": metric_fracs["top_low_c_low_j_fraction"],
        "metric_top_active_body_fraction": metric_fracs["top_active_body_fraction"],
        "metric_top_peak_fraction": metric_fracs["top_peak_fraction"],
        "readback_top_low_c_fraction": readback_fracs["top_low_c_fraction"],
        "readback_top_low_c_low_j_fraction": readback_fracs["top_low_c_low_j_fraction"],
        "readback_top_active_body_fraction": readback_fracs["top_active_body_fraction"],
        "readback_top_peak_fraction": readback_fracs["top_peak_fraction"],
        "coupled_active_score": coupled_active_score,
    }


def _classify_row(row: dict[str, Any], samples: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    if not samples:
        return {
            **{k: row.get(k) for k in ("row_id", "source_id", "seed", "relaxation_class", "turning_point_step")},
            "analysis_status": "no_samples",
            "active_body_class": "no_samples",
        }
    turn = row.get("turning_point_step") or samples[0]["step"]
    post = [s for s in samples if int(s["step"]) >= int(turn)]
    pre = [s for s in samples if int(s["step"]) < int(turn)]
    early = samples[0]
    last = samples[-1]

    def avg(key: str, rows: list[dict[str, Any]]) -> float | None:
        vals = [float(r[key]) for r in rows if r.get(key) is not None and np.isfinite(float(r[key]))]
        return float(sum(vals) / len(vals)) if vals else None

    post_active = avg("active_support_score", post)
    post_coupled = avg("coupled_active_score", post)
    post_metric_ghost = avg("metric_top_low_c_fraction", post)
    post_readback_ghost = avg("readback_top_low_c_fraction", post)
    post_body_mass = avg("body_c_mass_share", post)
    post_body_j = avg("body_j_authority_share", post)
    post_metric_overlap = avg("metric_top_active_body_fraction", post)
    early_active = float(early.get("active_support_score") or 0.0)
    last_active = float(last.get("active_support_score") or 0.0)
    last_ghost = float(last.get("metric_top_low_c_fraction") or 0.0)

    active_threshold = float(args.active_score_threshold)
    weak_threshold = float(args.weak_active_score_threshold)
    ghost_threshold = float(args.ghost_threshold)
    overlap_threshold = float(args.metric_overlap_threshold)

    if (
        post_active is not None
        and post_active >= active_threshold
        and (post_metric_ghost or 0.0) < ghost_threshold
        and (post_metric_overlap or 0.0) >= overlap_threshold
    ):
        class_id = "active_distributed_body_retained_after_turn"
    elif early_active >= active_threshold and last_active < weak_threshold and last_ghost >= ghost_threshold:
        class_id = "active_to_passive_metric_ghost_transition"
    elif (post_metric_ghost or 0.0) >= ghost_threshold and (post_active or 0.0) < active_threshold:
        class_id = "passive_metric_ghost_dominant_after_turn"
    elif (post_readback_ghost or 0.0) >= ghost_threshold and (post_active or 0.0) < active_threshold:
        class_id = "passive_readback_ghost_dominant_after_turn"
    elif (post_active or 0.0) >= active_threshold and (post_metric_overlap or 0.0) < overlap_threshold:
        class_id = "transport_active_metric_decoupled_body"
    elif (post_body_mass or 0.0) < 0.10 and (post_body_j or 0.0) < 0.10:
        class_id = "peak_dominant_no_distributed_body_authority"
    else:
        class_id = "mixed_or_weak_active_body_boundary"

    return {
        **{k: row.get(k) for k in ("row_id", "source_id", "seed", "relaxation_class", "turning_point_step")},
        "analysis_status": "classified",
        "active_body_class": class_id,
        "first_step": int(early["step"]),
        "last_step": int(last["step"]),
        "post_turn_sample_count": len(post),
        "pre_turn_sample_count": len(pre),
        "early_active_support_score": early_active,
        "last_active_support_score": last_active,
        "last_metric_ghost_fraction": last_ghost,
        "post_turn_active_support_score_mean": post_active,
        "post_turn_coupled_active_score_mean": post_coupled,
        "post_turn_body_c_mass_share_mean": post_body_mass,
        "post_turn_body_j_authority_share_mean": post_body_j,
        "post_turn_metric_active_body_overlap_mean": post_metric_overlap,
        "post_turn_metric_ghost_fraction_mean": post_metric_ghost,
        "post_turn_readback_ghost_fraction_mean": post_readback_ghost,
    }


def _analyze_row(row: dict[str, Any], args: argparse.Namespace) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    path_ref = row.get("field_dump")
    if not path_ref:
        return (
            {
                **{k: row.get(k) for k in ("row_id", "source_id", "seed", "relaxation_class", "turning_point_step")},
                "analysis_status": "missing_field_dump",
                "active_body_class": "missing_field_dump",
            },
            [],
        )
    path = ROOT / str(path_ref)
    if not path.exists():
        return (
            {
                **{k: row.get(k) for k in ("row_id", "source_id", "seed", "relaxation_class", "turning_point_step")},
                "analysis_status": "field_dump_not_found",
                "active_body_class": "field_dump_not_found",
            },
            [],
        )
    c_key = "post_core_pre_closure__C_field"
    with np.load(path) as z:
        c_series_pair = _optional_series(z, c_key)
        if c_series_pair is None:
            return (
                {
                    **{
                        k: row.get(k)
                        for k in ("row_id", "source_id", "seed", "relaxation_class", "turning_point_step")
                    },
                    "analysis_status": "missing_C_field",
                    "active_body_class": "missing_C_field",
                },
                [],
            )
        c_series, c_index = c_series_pair
        j_series = _optional_series(z, "post_J_postclamp__J_mag_field")
        g_series = _optional_series(z, "post_g_postblend__G_frob_field")
        rb_series = _optional_series(z, "post_K_raw__T_rb_trace_field")
        samples = []
        for step in sorted(c_index):
            C = np.asarray(c_series[c_index[step]], dtype=np.float32)
            samples.append(
                _field_sample_metrics(
                    row=row,
                    step=int(step),
                    C=C,
                    J=_select(j_series, int(step)),
                    G=_select(g_series, int(step)),
                    RB=_select(rb_series, int(step)),
                    args=args,
                )
            )
    return _classify_row(row, samples, args), samples


def _counter(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return dict(sorted(out.items()))


def _stats(values: list[float | None]) -> dict[str, float | None]:
    vals = [float(v) for v in values if v is not None and np.isfinite(float(v))]
    if not vals:
        return {"min": None, "median": None, "mean": None, "max": None}
    return {"min": min(vals), "median": median(vals), "mean": mean(vals), "max": max(vals)}


def _group_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_source: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_source.setdefault(str(row.get("source_id")), []).append(row)
    out: dict[str, Any] = {}
    for source_id, group in sorted(by_source.items()):
        out[source_id] = {
            "row_count": len(group),
            "class_counts": _counter(group, "active_body_class"),
            "post_turn_active_support_score": _stats(
                [row.get("post_turn_active_support_score_mean") for row in group]
            ),
            "post_turn_metric_ghost_fraction": _stats(
                [row.get("post_turn_metric_ghost_fraction_mean") for row in group]
            ),
            "post_turn_metric_active_body_overlap": _stats(
                [row.get("post_turn_metric_active_body_overlap_mean") for row in group]
            ),
        }
    return out


def _markdown_report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 60G - Active Body Coupling and Turning-Point Margin",
        "",
        INTRO.rstrip(),
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']}`",
        "",
        "## Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Counts",
        "",
        f"- Rows classified: {post['classified_row_count']}",
        f"- Active retained rows: {post['active_retained_row_count']}",
        f"- Passive ghost rows: {post['passive_ghost_row_count']}",
        "",
        "## Interpretation",
        "",
        post["interpretation"],
        "",
        "## Next",
        "",
        f"`{post['next_step']['step_id']}` - {post['next_step']['title']}",
        "",
        post["next_step"]["purpose"],
        "",
    ]
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    s60f = _load_json(args.source_60f)
    p60f = _post(s60f)
    rows_payload = _load_json(args.source_60e_rows)
    source_rows = list(rows_payload.get("rows") or [])
    row_summaries: list[dict[str, Any]] = []
    sample_rows: list[dict[str, Any]] = []
    for row in source_rows:
        summary, samples = _analyze_row(row, args)
        row_summaries.append(summary)
        sample_rows.extend(samples)

    classified = [row for row in row_summaries if row.get("analysis_status") == "classified"]
    active_retained = [
        row for row in classified if row.get("active_body_class") == "active_distributed_body_retained_after_turn"
    ]
    passive_ghost = [
        row
        for row in classified
        if str(row.get("active_body_class")) in {
            "active_to_passive_metric_ghost_transition",
            "passive_metric_ghost_dominant_after_turn",
            "passive_readback_ghost_dominant_after_turn",
            "peak_dominant_no_distributed_body_authority",
        }
    ]
    class_counts = _counter(classified, "active_body_class")
    if classified and not active_retained and len(passive_ghost) == len(classified):
        overall_class = "step60e_rows_are_passive_ghost_or_peak_dominant_not_active_body_support"
        verdict = "step60g_active_body_support_not_found_passive_ghost_boundary_supported_non_promoting"
    elif classified and passive_ghost and not active_retained:
        overall_class = "step60e_rows_show_mixed_weak_support_with_passive_ghost_dominance"
        verdict = "step60g_passive_ghost_boundary_supported_active_body_not_retained_non_promoting"
    elif classified and active_retained:
        overall_class = "step60e_contains_active_body_retention_candidates"
        verdict = "step60g_active_body_retention_candidates_found_non_promoting"
    elif classified:
        overall_class = "step60e_active_body_boundary_mixed_or_ambiguous"
        verdict = "step60g_active_body_boundary_ambiguous_non_promoting"
    else:
        overall_class = "step60g_no_classified_rows"
        verdict = "step60g_no_classified_rows_non_promoting"

    interpretation = (
        "The diagnostic separates broad footprint from active support. Active support requires non-peak C mass "
        "and non-peak J authority after the turning point, plus overlap between high metric/readback support and "
        "that active body. Passive ghost support is high metric/readback footprint over low-C or low-authority "
        "cells. This is a pre-geometry boundary, not a design proposal."
    )
    checks = {
        "analysis_only": True,
        "source_60f_expected_class": p60f.get("overall_class")
        == "spread_coherence_concentration_is_theory_code_consistent_fixed_substrate_projection",
        "source_rows_loaded": len(source_rows) > 0,
        "rows_classified": len(classified) == len(source_rows) and len(classified) > 0,
        "sample_rows_written": len(sample_rows) > 0,
        "pre_geometry_boundary_recorded": True,
    }
    result = {
        "schema_name": "P30Step60GActiveBodyCouplingTurningMarginSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_active_body_coupling_turning_margin",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "classified_row_count": len(classified),
            "active_retained_row_count": len(active_retained),
            "passive_ghost_row_count": len(passive_ghost),
            "active_body_class_counts": class_counts,
            "group_summary": _group_summary(classified),
            "thresholds": {
                "top_frac": float(args.top_frac),
                "metric_top_frac": float(args.metric_top_frac),
                "readback_top_frac": float(args.readback_top_frac),
                "low_c_threshold": float(args.low_c_threshold),
                "active_score_threshold": float(args.active_score_threshold),
                "weak_active_score_threshold": float(args.weak_active_score_threshold),
                "ghost_threshold": float(args.ghost_threshold),
                "metric_overlap_threshold": float(args.metric_overlap_threshold),
            },
            "interpretation": interpretation,
            "proposal_check": {
                "do_not_propose_geometry_yet": True,
                "why": (
                    "The active-body support boundary must be measured before designing a counter-geometry; "
                    "otherwise a new design can accidentally optimize broad ghost footprint rather than active "
                    "distributed transport authority."
                ),
            },
            "not_claimed": [
                "new geometry",
                "basin identity",
                "naturalization",
                "abundance",
                "semantic durability",
                "that metric footprint alone is support",
            ],
            "next_step": {
                "step_id": "60H",
                "title": "Active-Support Condition Definition Before Geometry",
                "mode": "analysis_only_unless_user_redirects",
                "purpose": (
                    "Use the 60G boundary to define minimal natural geometry requirements only after confirming "
                    "which rows, if any, retain active distributed support rather than passive ghost support."
                ),
            },
        },
        "row_summaries": row_summaries,
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60f": _rel(args.source_60f),
            "source_60e_rows": _rel(args.source_60e_rows),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_jsonl(out_root / f"{args.artifact_stem}_row_summaries.jsonl", row_summaries)
    _write_jsonl(out_root / f"{args.artifact_stem}_sample_metrics.jsonl", sample_rows)
    _write_text(out_root / f"{args.artifact_stem}_report.md", _markdown_report(result))
    _write_json(_repo(args.summary_config), result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
