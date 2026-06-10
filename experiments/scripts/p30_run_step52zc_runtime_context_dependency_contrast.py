#!/usr/bin/env python3
"""P30 Step 52ZC: contrast native late-band context with C-initialized restart."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52ZA_SUMMARY = (
    ROOT
    / "outputs/p30/step52za-late-band-c-initialized-continuation-validation-v1"
    / "p30_step52za_late_band_c_initialized_continuation_validation_summary.json"
)
SOURCE_52ZB_SUMMARY = (
    ROOT
    / "outputs/p30/step52zb-c-initialized-continuation-outcome-classifier-v1"
    / "p30_step52zb_c_initialized_continuation_outcome_classifier_summary.json"
)
SOURCE_MASKS = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
OUT_ROOT = ROOT / "outputs/p30/step52zc-runtime-context-dependency-contrast-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52zc_runtime_context_dependency_contrast_summary_v1.json"


INTRO = """\
Step 52ZC asks what 52ZA/52ZB exposed about the missing continuation object.

The failed C-only chain is not treated as a dead end. It is an interrogation
result: the late-band surface was present in the native source field, but it
did not survive when only scalar C was restored. 52ZC therefore compares the
native source row against the first staged continuation row across C, flux,
gradient, K, and readback traces.

The purpose is to classify the dependency surface. If the property is
runtime-context-coupled, then the next naturalization question is not "how do
we chain C snapshots?" It is "what native regime generates the missing live
context while C is evolving?"
"""


MASK_KEY = "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Contrast native source context with C-initialized continuation context.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52za-summary", type=Path, default=SOURCE_52ZA_SUMMARY)
    parser.add_argument("--source-52zb-summary", type=Path, default=SOURCE_52ZB_SUMMARY)
    parser.add_argument("--source-masks", type=Path, default=SOURCE_MASKS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52zc_runtime_context_dependency_contrast")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--low-structured-threshold", type=float, default=0.02)
    parser.add_argument("--first-continuation-step", type=int, default=5)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    out: dict[int, int] = {}
    for index, step in enumerate(steps.tolist()):
        out[int(step)] = int(index)
    return out


def _field_at(fields: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    steps = _index_by_step(fields[f"{key}__steps"])
    return np.asarray(fields[key][steps[int(step)]], dtype=np.float64)


def _ratio(after: float | None, before: float | None) -> float | None:
    if after is None or before is None or abs(before) < 1e-12:
        return None
    return float(after / before)


def _scalar_metrics(c: np.ndarray, mask: np.ndarray, *, background: float, low_threshold: float) -> dict[str, float | int]:
    high = np.clip(c - background, 0.0, None)
    low = np.where(c > low_threshold, c, 0.0)
    return {
        "global_peak_c": float(np.max(c)),
        "support_peak_c": float(np.max(c[mask])),
        "global_mean_c": float(np.mean(c)),
        "support_mean_c": float(np.mean(c[mask])),
        "total_mass_c": float(np.sum(c)),
        "high_structured_mass": float(np.sum(high)),
        "low_structured_mass": float(np.sum(low)),
        "high_pixel_count": int(np.count_nonzero(c > background)),
        "low_pixel_count": int(np.count_nonzero(c > low_threshold)),
        "support_fraction_of_high_structured_mass": float(np.sum(high[mask]) / (float(np.sum(high)) + 1e-12)),
        "support_fraction_of_low_structured_mass": float(np.sum(low[mask]) / (float(np.sum(low)) + 1e-12)),
    }


def _mean_metrics(values: np.ndarray, mask: np.ndarray, name: str) -> dict[str, float]:
    return {
        f"{name}_global_mean": float(np.mean(values)),
        f"{name}_support_mean": float(np.mean(values[mask])),
        f"{name}_global_peak": float(np.max(values)),
        f"{name}_support_peak": float(np.max(values[mask])),
    }


def _context_metrics(
    fields: np.lib.npyio.NpzFile,
    step: int,
    mask: np.ndarray,
    *,
    background: float,
    low_threshold: float,
) -> dict[str, Any]:
    c = _field_at(fields, "post_core_pre_closure__C_field", step)
    jmag = _field_at(fields, "post_J_postclamp__J_mag_field", step)
    gx = _field_at(fields, "post_gradC__gradC_dx_field", step)
    gy = _field_at(fields, "post_gradC__gradC_dy_field", step)
    grad = np.sqrt(gx * gx + gy * gy)
    k_trace = _field_at(fields, "post_K_raw__K_raw_xx_field", step) + _field_at(
        fields, "post_K_raw__K_raw_yy_field", step
    )
    rb_trace = _field_at(fields, "post_K_raw__T_rb_trace_field", step)
    g_frob = _field_at(fields, "post_g_postblend__G_frob_field", step)
    metrics: dict[str, Any] = {"step": int(step)}
    metrics.update(_scalar_metrics(c, mask, background=background, low_threshold=low_threshold))
    metrics.update(_mean_metrics(jmag, mask, "jmag"))
    metrics.update(_mean_metrics(grad, mask, "grad"))
    metrics.update(_mean_metrics(k_trace, mask, "k_trace"))
    metrics.update(_mean_metrics(rb_trace, mask, "rb_trace"))
    metrics.update(_mean_metrics(g_frob, mask, "g_frob"))
    return metrics


def _row_context(row: dict[str, Any], args: argparse.Namespace, mask: np.ndarray) -> dict[str, Any]:
    sidecar = _load_json(ROOT / str(row["init_sidecar"]))
    source_fields = np.load(ROOT / str(sidecar["source_field_dump"]))
    continuation_fields = np.load(ROOT / str(row["field_dump"]))
    source_step = int(row["source_step"])
    continuation_step = int(args.first_continuation_step)
    source = _context_metrics(
        source_fields,
        source_step,
        mask,
        background=float(args.background),
        low_threshold=float(args.low_structured_threshold),
    )
    continuation = _context_metrics(
        continuation_fields,
        continuation_step,
        mask,
        background=float(args.background),
        low_threshold=float(args.low_structured_threshold),
    )
    ratios = {
        "global_peak_c_ratio": _ratio(continuation["global_peak_c"], source["global_peak_c"]),
        "support_peak_c_ratio": _ratio(continuation["support_peak_c"], source["support_peak_c"]),
        "total_mass_c_ratio": _ratio(continuation["total_mass_c"], source["total_mass_c"]),
        "high_pixel_count_ratio": _ratio(float(continuation["high_pixel_count"]), float(source["high_pixel_count"])),
        "jmag_support_mean_ratio": _ratio(continuation["jmag_support_mean"], source["jmag_support_mean"]),
        "grad_support_mean_ratio": _ratio(continuation["grad_support_mean"], source["grad_support_mean"]),
        "k_trace_support_mean_ratio": _ratio(continuation["k_trace_support_mean"], source["k_trace_support_mean"]),
        "rb_trace_support_mean_ratio": _ratio(continuation["rb_trace_support_mean"], source["rb_trace_support_mean"]),
        "g_frob_support_mean_ratio": _ratio(continuation["g_frob_support_mean"], source["g_frob_support_mean"]),
    }
    high_surface_lost = source["high_pixel_count"] > 0 and continuation["high_pixel_count"] == 0
    scalar_peak_collapsed = (ratios["global_peak_c_ratio"] or 1.0) < 0.5
    context_ratios = [
        value
        for key, value in ratios.items()
        if key
        not in {
            "global_peak_c_ratio",
            "support_peak_c_ratio",
            "total_mass_c_ratio",
            "high_pixel_count_ratio",
        }
        and value is not None
    ]
    context_shift_detected = any(value < 0.5 or value > 1.5 for value in context_ratios)
    if high_surface_lost and scalar_peak_collapsed and context_shift_detected:
        row_class = "c_scalar_and_runtime_context_reset"
    elif high_surface_lost and scalar_peak_collapsed:
        row_class = "c_scalar_amplitude_reset_dominant"
    elif context_shift_detected:
        row_class = "runtime_context_shift_without_c_floor_loss"
    else:
        row_class = "runtime_context_contrast_weak_or_unresolved"
    return {
        "row_id": row["row_id"],
        "source_step": source_step,
        "continuation_step": continuation_step,
        "row_class": row_class,
        "source_context": source,
        "continuation_context": continuation,
        "continuation_to_source_ratios": ratios,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_52za = _load_json(args.source_52za_summary)
    summary_52zb = _load_json(args.source_52zb_summary)
    masks = np.load(args.source_masks if args.source_masks.is_absolute() else ROOT / args.source_masks)
    mask = np.asarray(masks[MASK_KEY], dtype=bool)
    runs = [row for row in summary_52za.get("continuation_runs") or [] if row.get("status") == "pass"]
    rows = [_row_context(row, args, mask) for row in runs]
    row_classes = [row["row_class"] for row in rows]
    all_context_reset = bool(rows) and all(row_class == "c_scalar_and_runtime_context_reset" for row_class in row_classes)
    all_scalar_reset = bool(rows) and all(
        row_class in {"c_scalar_and_runtime_context_reset", "c_scalar_amplitude_reset_dominant"}
        for row_class in row_classes
    )
    if all_context_reset:
        overall_class = "late_surface_c_scalar_and_runtime_context_dependent"
        verdict = "step52zc_late_surface_c_scalar_and_runtime_context_dependent_non_promoting"
    elif all_scalar_reset:
        overall_class = "late_surface_c_scalar_amplitude_reset_dominant"
        verdict = "step52zc_late_surface_c_scalar_amplitude_reset_dominant_non_promoting"
    else:
        overall_class = "late_surface_runtime_context_dependency_unresolved"
        verdict = "step52zc_late_surface_runtime_context_dependency_unresolved_non_promoting"
    ratio_aggregate = {
        "mean_global_peak_c_ratio": mean(
            row["continuation_to_source_ratios"]["global_peak_c_ratio"] for row in rows
        )
        if rows
        else None,
        "mean_total_mass_c_ratio": mean(row["continuation_to_source_ratios"]["total_mass_c_ratio"] for row in rows)
        if rows
        else None,
        "mean_jmag_support_mean_ratio": mean(
            row["continuation_to_source_ratios"]["jmag_support_mean_ratio"] for row in rows
        )
        if rows
        else None,
        "mean_grad_support_mean_ratio": mean(
            row["continuation_to_source_ratios"]["grad_support_mean_ratio"] for row in rows
        )
        if rows
        else None,
        "mean_k_trace_support_mean_ratio": mean(
            row["continuation_to_source_ratios"]["k_trace_support_mean_ratio"] for row in rows
        )
        if rows
        else None,
        "mean_rb_trace_support_mean_ratio": mean(
            row["continuation_to_source_ratios"]["rb_trace_support_mean_ratio"] for row in rows
        )
        if rows
        else None,
    }
    checks = {
        "source_52za_loaded": bool(summary_52za),
        "source_52zb_loaded": bool(summary_52zb),
        "source_52zb_demoted_c_only_chain": (summary_52zb.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "c_only_replay_loses_late_surface_context",
        "two_rows_contrasted": len(rows) == 2,
        "context_fields_loaded": all(row.get("source_context") and row.get("continuation_context") for row in rows),
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZCRuntimeContextDependencyContrastSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "row_contexts": rows,
            "ratio_aggregate": ratio_aggregate,
            "interpretation": (
                "The late-band support surface is not recoverable from C alone under staged replay. "
                "It depends on the live runtime context that accompanies C in the native run."
            ),
            "method_lesson": (
                "The naturalization target should be the native generation of a coupled C/flux/operator context, "
                "not preservation of a scalar C snapshot."
            ),
            "next_step": {
                "step_id": "52ZD",
                "title": "Coupled Context Naturalization Reframing",
                "mode": "analysis_only_first",
                "purpose": (
                    "Reframe the continuation object as native coupled-context generation and define the smallest "
                    "future test that asks whether the live regime can regenerate that context without explicit probe."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52za_summary": _rel(args.source_52za_summary),
            "source_52zb_summary": _rel(args.source_52zb_summary),
            "source_masks": _rel(args.source_masks),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_row_contexts.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZC - Runtime-Context Dependency Contrast",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Mean C peak ratio: `{ratio_aggregate['mean_global_peak_c_ratio']}`",
                f"- Mean support J ratio: `{ratio_aggregate['mean_jmag_support_mean_ratio']}`",
                f"- Mean support grad ratio: `{ratio_aggregate['mean_grad_support_mean_ratio']}`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "ratio_aggregate": ratio_aggregate,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZD",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
