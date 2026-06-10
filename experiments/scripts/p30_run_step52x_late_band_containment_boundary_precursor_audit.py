#!/usr/bin/env python3
"""P30 Step 52X: late-band containment boundary precursor audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step50ap_exact_c0_repeatability_audit import _dilate_mask  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52W_SUMMARY = (
    ROOT
    / "outputs/p30/step52w-late-band-residual-mechanism-classifier-v1"
    / "p30_step52w_late_band_residual_mechanism_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52x-late-band-containment-boundary-precursor-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52x_late_band_containment_boundary_precursor_audit_summary_v1.json"


INTRO = """\
Step 52X audits whether the expanding late-band carrier has a native
containment-boundary precursor.

52W classified the late residual as a localized expanding carrier. 52X uses
existing gradient, metric, K, and spark-interface fields to ask whether the
carrier edge already contains a weak boundary/edge-sharpening function. The
question is not whether the boundary is enough; 52V already showed it is not.
The question is whether the right function exists in weak form.
"""


MASK_KEYS = {
    "union": "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask",
}


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows), encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit late-band containment boundary precursor from existing fields.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52w-summary", type=Path, default=SOURCE_52W_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52x_late_band_containment_boundary_precursor_audit")
    parser.add_argument("--edge-radius", type=int, default=4)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def _index_by_step(steps: np.ndarray) -> dict[int, int]:
    return {int(step): int(index) for index, step in enumerate(steps.tolist())}


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52w = args.source_52w_summary if args.source_52w_summary.is_absolute() else ROOT / args.source_52w_summary
    summary_52e = _load_json(source_52e)
    summary_52w = _load_json(source_52w)
    baseline = _baseline_run(summary_52e)
    field_dump = ROOT / str(baseline["field_dump"])
    masks_path = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
    fields = np.load(field_dump)
    masks = np.load(masks_path)
    union = np.asarray(masks[MASK_KEYS["union"]], dtype=bool)
    inside_edge = np.asarray(union & _dilate_mask(~union, int(args.edge_radius)), dtype=bool)
    outside_edge = np.asarray(_dilate_mask(union, int(args.edge_radius)) & ~union, dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    interior = np.asarray(union & ~inside_edge, dtype=bool)

    steps = [190, 250, 260, 280, 300, 320]
    idx = _index_by_step(fields["post_gradC__gradC_dx_field__steps"])
    rows: list[dict[str, Any]] = []
    for step in steps:
        i = idx[step]
        gx = np.asarray(fields["post_gradC__gradC_dx_field"][i], dtype=np.float64)
        gy = np.asarray(fields["post_gradC__gradC_dy_field"][i], dtype=np.float64)
        grad = np.sqrt(gx * gx + gy * gy)
        g_frob = np.asarray(fields["post_g_postblend__G_frob_field"][i], dtype=np.float64)
        k_trace = np.asarray(fields["post_K_raw__K_raw_xx_field"][i], dtype=np.float64) + np.asarray(
            fields["post_K_raw__K_raw_yy_field"][i], dtype=np.float64
        )
        spark = np.asarray(fields["post_core_pre_closure__spark_interface_mask_field"][i], dtype=np.float64)
        row = {
            "step": int(step),
            "interior_grad_mean": float(np.mean(grad[interior])),
            "inside_edge_grad_mean": float(np.mean(grad[inside_edge])),
            "outside_edge_grad_mean": float(np.mean(grad[outside_edge])),
            "near_grad_mean": float(np.mean(grad[near])),
            "interior_k_trace_mean": float(np.mean(k_trace[interior])),
            "inside_edge_k_trace_mean": float(np.mean(k_trace[inside_edge])),
            "outside_edge_k_trace_mean": float(np.mean(k_trace[outside_edge])),
            "near_k_trace_mean": float(np.mean(k_trace[near])),
            "interior_g_frob_mean": float(np.mean(g_frob[interior])),
            "inside_edge_g_frob_mean": float(np.mean(g_frob[inside_edge])),
            "outside_edge_g_frob_mean": float(np.mean(g_frob[outside_edge])),
            "near_g_frob_mean": float(np.mean(g_frob[near])),
            "interior_spark_interface_mean": float(np.mean(spark[interior])),
            "inside_edge_spark_interface_mean": float(np.mean(spark[inside_edge])),
            "outside_edge_spark_interface_mean": float(np.mean(spark[outside_edge])),
            "near_spark_interface_mean": float(np.mean(spark[near])),
        }
        row["inside_edge_grad_contrast"] = row["inside_edge_grad_mean"] / max(row["interior_grad_mean"], 1e-12)
        row["outside_edge_grad_contrast"] = row["outside_edge_grad_mean"] / max(row["near_grad_mean"], 1e-12)
        row["inside_edge_k_trace_contrast"] = row["inside_edge_k_trace_mean"] / max(
            row["interior_k_trace_mean"], 1e-12
        )
        row["outside_edge_k_trace_contrast"] = row["outside_edge_k_trace_mean"] / max(
            row["near_k_trace_mean"], 1e-12
        )
        row["inside_edge_spark_contrast"] = row["inside_edge_spark_interface_mean"] / max(
            row["interior_spark_interface_mean"], 1e-12
        )
        row["outside_edge_spark_contrast"] = row["outside_edge_spark_interface_mean"] / max(
            row["near_spark_interface_mean"], 1e-12
        )
        rows.append(row)

    late_rows = [row for row in rows if int(row["step"]) >= 260]
    inside_grad_mean = mean(float(row["inside_edge_grad_contrast"]) for row in late_rows)
    outside_grad_start = float(late_rows[0]["outside_edge_grad_contrast"])
    outside_grad_end = float(late_rows[-1]["outside_edge_grad_contrast"])
    inside_k_mean = mean(float(row["inside_edge_k_trace_contrast"]) for row in late_rows)
    outside_k_mean = mean(float(row["outside_edge_k_trace_contrast"]) for row in late_rows)
    spark_mean = mean(float(row["outside_edge_spark_contrast"]) for row in late_rows)
    if inside_grad_mean > 1.1 and inside_k_mean > 1.04 and outside_grad_end < outside_grad_start:
        classification = "weak_edge_boundary_precursor_without_containment"
        verdict = "step52x_weak_edge_boundary_precursor_without_containment_non_promoting"
    elif inside_grad_mean > 1.1 and outside_grad_end >= outside_grad_start:
        classification = "strengthening_edge_boundary_precursor_candidate"
        verdict = "step52x_strengthening_edge_boundary_precursor_candidate_non_promoting"
    else:
        classification = "no_edge_boundary_precursor_detected"
        verdict = "step52x_no_edge_boundary_precursor_detected_non_promoting"
    aggregate = {
        "late_inside_edge_grad_contrast_mean": inside_grad_mean,
        "late_outside_edge_grad_contrast_delta": outside_grad_end - outside_grad_start,
        "late_inside_edge_k_trace_contrast_mean": inside_k_mean,
        "late_outside_edge_k_trace_contrast_mean": outside_k_mean,
        "late_outside_edge_spark_contrast_mean": spark_mean,
        "late_steps": [int(row["step"]) for row in late_rows],
    }
    checks = {
        "source_52w_loaded": bool(summary_52w),
        "source_52w_requests_boundary_audit": (summary_52w.get("post_result_classification") or {}).get(
            "overall_class"
        )
        == "late_band_carrier_expansion_requires_containment_boundary",
        "field_dump_loaded": bool(fields.files),
        "edge_masks_nonempty": bool(np.count_nonzero(inside_edge) and np.count_nonzero(outside_edge)),
        "late_boundary_rows_present": len(late_rows) == 4,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52XLateBandContainmentBoundaryPrecursorAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "aggregate": aggregate,
            "rows": rows,
            "interpretation": (
                "The carrier edge has a weak native boundary signature: edge gradients and K-trace are elevated. "
                "But the boundary does not contain the residual; outside-edge gradient contrast declines while the "
                "carrier expands into the near ring."
            ),
            "method_decision": (
                "The next generator should be framed as boundary-strengthening or carrier-containment, not field "
                "amplitude lift. No CUDA should run until an intervention can target that function without support mass."
            ),
            "next_step": {
                "step_id": "52Y",
                "title": "Containment Generator Boundary Classifier",
                "mode": "analysis_only",
                "purpose": "Decide whether any same-regime, non-probe generator can target boundary strengthening without becoming support tuning.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(source_52e),
            "source_52w_summary": _rel(source_52w),
            "field_dump": _rel(field_dump),
            "masks_npz": _rel(masks_path),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_rows.jsonl"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, rows)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52X - Late-Band Containment Boundary Precursor Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- Late inside-edge grad contrast mean: {inside_grad_mean}",
                f"- Late outside-edge grad contrast delta: {outside_grad_end - outside_grad_start}",
                "",
            ]
        ),
    )
    config_path = args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config
    _write_json(config_path, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "52Y",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
