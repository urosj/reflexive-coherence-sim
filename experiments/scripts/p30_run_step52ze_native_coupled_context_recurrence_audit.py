#!/usr/bin/env python3
"""P30 Step 52ZE: audit native recurrence of the coupled context signature."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52ZD_SUMMARY = (
    ROOT
    / "outputs/p30/step52zd-coupled-context-naturalization-reframing-v1"
    / "p30_step52zd_coupled_context_naturalization_reframing_summary.json"
)
SOURCE_MASKS = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
OUT_ROOT = ROOT / "outputs/p30/step52ze-native-coupled-context-recurrence-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52ze_native_coupled_context_recurrence_audit_summary_v1.json"


INTRO = """\
Step 52ZE asks whether the coupled runtime context identified in 52ZC/52ZD
recurs natively inside the existing live trajectory.

This is not a new search and not another C-initialized chain. The audit uses
the original 52E native field dump and treats the late selector band as a
reference coupled-context expression. It then asks whether a similar
C/flux/operator/readback signature appears elsewhere in the same live run, or
whether it is only a sustained local phase band.

The result decides whether Step 52 has found a recurrence candidate or only a
single phase-local context expression.
"""


MASK_KEY = "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask"
SIGNATURE_KEYS = [
    "global_peak_c",
    "high_structured_mass",
    "support_fraction_of_high_structured_mass",
    "jmag_support_mean",
    "grad_support_mean",
    "k_trace_support_mean",
    "rb_trace_support_mean",
    "g_frob_support_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit recurrence of coupled context in existing native field dump.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52zd-summary", type=Path, default=SOURCE_52ZD_SUMMARY)
    parser.add_argument("--source-masks", type=Path, default=SOURCE_MASKS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52ze_native_coupled_context_recurrence_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--late-reference-steps", type=int, nargs="+", default=[280, 300, 320])
    parser.add_argument("--similarity-threshold", type=float, default=1.0)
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


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(index) for index, step in enumerate(steps.tolist())}


def _field_at(fields: np.lib.npyio.NpzFile, key: str, step: int) -> np.ndarray:
    idx = _index_by_step(fields[f"{key}__steps"])
    return np.asarray(fields[key][idx[int(step)]], dtype=np.float64)


def _mean(values: np.ndarray, mask: np.ndarray) -> float:
    return float(np.mean(values[mask]))


def _row(fields: np.lib.npyio.NpzFile, step: int, mask: np.ndarray, background: float) -> dict[str, Any]:
    c = _field_at(fields, "post_core_pre_closure__C_field", step)
    high = np.clip(c - background, 0.0, None)
    jmag = _field_at(fields, "post_J_postclamp__J_mag_field", step)
    gx = _field_at(fields, "post_gradC__gradC_dx_field", step)
    gy = _field_at(fields, "post_gradC__gradC_dy_field", step)
    grad = np.sqrt(gx * gx + gy * gy)
    k_trace = _field_at(fields, "post_K_raw__K_raw_xx_field", step) + _field_at(
        fields, "post_K_raw__K_raw_yy_field", step
    )
    rb_trace = _field_at(fields, "post_K_raw__T_rb_trace_field", step)
    g_frob = _field_at(fields, "post_g_postblend__G_frob_field", step)
    total_high = float(np.sum(high)) + 1e-12
    return {
        "step": int(step),
        "global_peak_c": float(np.max(c)),
        "support_peak_c": float(np.max(c[mask])),
        "global_mean_c": float(np.mean(c)),
        "support_mean_c": float(np.mean(c[mask])),
        "high_structured_mass": float(np.sum(high)),
        "high_pixel_count": int(np.count_nonzero(c > background)),
        "support_fraction_of_high_structured_mass": float(np.sum(high[mask]) / total_high),
        "jmag_support_mean": _mean(jmag, mask),
        "grad_support_mean": _mean(grad, mask),
        "k_trace_support_mean": _mean(k_trace, mask),
        "rb_trace_support_mean": _mean(rb_trace, mask),
        "g_frob_support_mean": _mean(g_frob, mask),
    }


def _signature_matrix(rows: list[dict[str, Any]]) -> np.ndarray:
    matrix = []
    for row in rows:
        matrix.append([np.log1p(max(float(row[key]), 0.0)) for key in SIGNATURE_KEYS])
    arr = np.asarray(matrix, dtype=np.float64)
    mean_vec = arr.mean(axis=0)
    std_vec = arr.std(axis=0) + 1e-9
    return (arr - mean_vec) / std_vec


def _contiguous_groups(steps: list[int]) -> list[list[int]]:
    if not steps:
        return []
    groups = [[steps[0]]]
    for step in steps[1:]:
        if step - groups[-1][-1] <= 5:
            groups[-1].append(step)
        else:
            groups.append([step])
    return groups


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_52e = _load_json(args.source_52e_summary)
    summary_52zd = _load_json(args.source_52zd_summary)
    baseline = _baseline_run(summary_52e)
    fields = np.load(ROOT / str(baseline["field_dump"]))
    masks = np.load(args.source_masks if args.source_masks.is_absolute() else ROOT / args.source_masks)
    mask = np.asarray(masks[MASK_KEY], dtype=bool)

    all_steps = sorted(set(int(step) for step in fields["post_core_pre_closure__C_field__steps"].tolist()))
    rows = [_row(fields, step, mask, float(args.background)) for step in all_steps]
    z = _signature_matrix(rows)
    step_to_index = {int(row["step"]): index for index, row in enumerate(rows)}
    reference_indices = [step_to_index[int(step)] for step in args.late_reference_steps if int(step) in step_to_index]
    if not reference_indices:
        raise ValueError("No late reference steps found in field dump")
    ref = z[reference_indices].mean(axis=0)
    distances = np.sqrt(np.mean((z - ref) ** 2, axis=1))
    for row, distance in zip(rows, distances.tolist()):
        row["late_context_signature_distance"] = float(distance)
        row["late_context_signature_match"] = bool(distance <= float(args.similarity_threshold))
    matched_steps = [int(row["step"]) for row in rows if row["late_context_signature_match"]]
    matched_groups = _contiguous_groups(matched_steps)
    outside_late_matches = [step for step in matched_steps if not (260 <= step <= 320)]
    ca1_band_rows = [row for row in rows if 150 <= int(row["step"]) <= 190]
    late_band_rows = [row for row in rows if 260 <= int(row["step"]) <= 320]
    aggregate = {
        "reference_steps": [int(step) for step in args.late_reference_steps],
        "similarity_threshold": float(args.similarity_threshold),
        "matched_steps": matched_steps,
        "matched_groups": matched_groups,
        "outside_late_matches": outside_late_matches,
        "match_fraction_all_steps": float(len(matched_steps) / max(len(rows), 1)),
        "ca1_band_mean_distance": mean(float(row["late_context_signature_distance"]) for row in ca1_band_rows),
        "late_band_mean_distance": mean(float(row["late_context_signature_distance"]) for row in late_band_rows),
        "late_band_match_fraction": float(
            sum(1 for row in late_band_rows if row["late_context_signature_match"]) / max(len(late_band_rows), 1)
        ),
        "outside_late_match_count": len(outside_late_matches),
    }
    if aggregate["match_fraction_all_steps"] > 0.5:
        overall_class = "coupled_context_signature_too_broad_not_recurrence_discriminant"
        verdict = "step52ze_coupled_context_signature_too_broad_not_recurrence_discriminant_non_promoting"
    elif outside_late_matches:
        overall_class = "native_coupled_context_recurrence_candidate"
        verdict = "step52ze_native_coupled_context_recurrence_candidate_non_promoting"
    elif aggregate["late_band_match_fraction"] >= 0.5:
        overall_class = "single_late_band_sustained_coupled_context_not_recurrent"
        verdict = "step52ze_single_late_band_sustained_coupled_context_not_recurrent_non_promoting"
    else:
        overall_class = "late_context_signature_not_stably_sustained"
        verdict = "step52ze_late_context_signature_not_stably_sustained_non_promoting"
    checks = {
        "source_52zd_loaded": bool(summary_52zd),
        "source_52zd_reframed_context_generation": (summary_52zd.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "naturalization_object_is_live_coupled_context_generation",
        "field_dump_loaded": bool(fields.files),
        "reference_steps_found": len(reference_indices) >= 2,
        "native_steps_scored": len(rows) > 20,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52ZENativeCoupledContextRecurrenceAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "aggregate": aggregate,
            "signature_keys": SIGNATURE_KEYS,
            "rows": rows,
            "interpretation": (
                "The late coupled context is scored as a full C/flux/operator/readback signature. "
                "Matches outside the late band would indicate native recurrence; matches only inside "
                "the late band indicate sustained phase-local expression."
            ),
            "next_step": {
                "step_id": "52ZF",
                "title": "Context-Generation Branch Decision",
                "mode": "analysis_only",
                "purpose": (
                    "Decide whether Step 52 should seek recurrence in a longer live run, classify the late band "
                    "as a single phase-local expression, or move to designing regimes that produce repeated "
                    "coupled-context bands without C snapshot chaining."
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
            "source_52e_summary": _rel(args.source_52e_summary),
            "source_52zd_summary": _rel(args.source_52zd_summary),
            "source_masks": _rel(args.source_masks),
            "field_dump": baseline.get("field_dump"),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52ZE - Native Coupled-Context Recurrence Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Matched steps: `{matched_steps}`",
                f"- Outside-late matches: `{outside_late_matches}`",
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
                "matched_steps": matched_steps,
                "outside_late_matches": outside_late_matches,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52ZF",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
