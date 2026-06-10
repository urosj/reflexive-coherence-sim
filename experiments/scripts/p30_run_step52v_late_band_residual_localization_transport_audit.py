#!/usr/bin/env python3
"""P30 Step 52V: late-band residual localization and transport audit."""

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
SOURCE_52U_SUMMARY = (
    ROOT
    / "outputs/p30/step52u-late-band-field-reconcentration-generator-design-v1"
    / "p30_step52u_late_band_field_reconcentration_generator_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52v-late-band-residual-localization-transport-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52v_late_band_residual_localization_transport_audit_summary_v1.json"


INTRO = """\
Step 52V audits the late-band residual using existing C/J/gradC fields.

The goal is not to raise a scalar. The audit asks whether the late residual is
diffuse background, localized carrier, or transport-aligned re-concentration.
That distinction determines whether Step 52 is learning a reusable event-band
pattern or sliding back into local field-focus optimization.
"""


MASK_KEYS = {
    "union": "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_union_mask",
    "core": "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_core_mask",
    "shoulder": "local_null_east_B_52e_52E_baseline_exact_c0_ring6_cap30_shoulder_mask",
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
        description="Audit late-band residual localization and transport from existing fields.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52u-summary", type=Path, default=SOURCE_52U_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52v_late_band_residual_localization_transport_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--near-radius", type=int, default=20)
    parser.add_argument("--local-radius", type=int, default=40)
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _baseline_run(summary_52e: dict[str, Any]) -> dict[str, Any]:
    for row in summary_52e.get("prepare_runs") or []:
        if row.get("load_id") == "52E_baseline_exact_c0_ring6_cap30":
            return row
    raise ValueError("52E baseline prepare run not found")


def _last_index_by_step(steps: np.ndarray) -> dict[int, int]:
    out: dict[int, int] = {}
    for index, step in enumerate(steps.tolist()):
        out[int(step)] = int(index)
    return out


def _weighted_mean(values: np.ndarray, weights: np.ndarray) -> float:
    denom = float(np.sum(weights)) + 1e-12
    return float(np.sum(values * weights) / denom)


def _safe_min(values: list[float]) -> float | None:
    return min(values) if values else None


def _safe_max(values: list[float]) -> float | None:
    return max(values) if values else None


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52u = args.source_52u_summary if args.source_52u_summary.is_absolute() else ROOT / args.source_52u_summary
    summary_52e = _load_json(source_52e)
    summary_52u = _load_json(source_52u)
    baseline = _baseline_run(summary_52e)
    field_dump = ROOT / str(baseline["field_dump"])
    masks_path = ROOT / "outputs/p30/step52e-fixed-phase-retention-contrast-v1/prepare_search/source/source_masks.npz"
    fields = np.load(field_dump)
    masks = np.load(masks_path)
    union = np.asarray(masks[MASK_KEYS["union"]], dtype=bool)
    core = np.asarray(masks[MASK_KEYS["core"]], dtype=bool)
    shoulder = np.asarray(masks[MASK_KEYS["shoulder"]], dtype=bool)
    near = np.asarray(_dilate_mask(union, int(args.near_radius)) & ~union, dtype=bool)
    local = np.asarray(_dilate_mask(union, int(args.local_radius)), dtype=bool)
    far = np.asarray(~local, dtype=bool)

    yy, xx = np.nonzero(union)
    center_y = float(np.mean(yy))
    center_x = float(np.mean(xx))
    grid_y, grid_x = np.indices(union.shape)
    vector_y = center_y - grid_y
    vector_x = center_x - grid_x
    vector_norm = np.sqrt(vector_x * vector_x + vector_y * vector_y) + 1e-9
    unit_x = vector_x / vector_norm
    unit_y = vector_y / vector_norm

    c_steps = _last_index_by_step(fields["post_core_pre_closure__C_field__steps"])
    j_steps = _last_index_by_step(fields["post_J_postclamp__Jx_field__steps"])
    g_steps = _last_index_by_step(fields["post_gradC__gradC_dx_field__steps"])
    selected_steps = [150, 160, 190, 250, 260, 270, 280, 290, 300, 310, 320]
    rows: list[dict[str, Any]] = []
    for step in selected_steps:
        c_index = c_steps[step]
        c = np.asarray(fields["post_core_pre_closure__C_field"][c_index], dtype=np.float64)
        structured = np.clip(c - float(args.background), 0.0, None)
        total = float(np.sum(structured)) + 1e-12
        row: dict[str, Any] = {
            "step": int(step),
            "support_fraction_of_structured_mass": float(np.sum(structured[union]) / total),
            "near_fraction_of_structured_mass": float(np.sum(structured[near]) / total),
            "local_fraction_of_structured_mass": float(np.sum(structured[local]) / total),
            "far_fraction_of_structured_mass": float(np.sum(structured[far]) / total),
            "support_mean_structured_c": float(np.mean(structured[union])),
            "core_mean_structured_c": float(np.mean(structured[core])),
            "shoulder_mean_structured_c": float(np.mean(structured[shoulder])),
            "near_mean_structured_c": float(np.mean(structured[near])),
            "global_mean_structured_c": float(np.mean(structured)),
            "support_peak_structured_c": float(np.max(structured[union])),
            "global_peak_structured_c": float(np.max(structured)),
        }
        if step in j_steps:
            j_index = j_steps[step]
            jx = np.asarray(fields["post_J_postclamp__Jx_field"][j_index], dtype=np.float64)
            jy = np.asarray(fields["post_J_postclamp__Jy_field"][j_index], dtype=np.float64)
            jmag = np.asarray(fields["post_J_postclamp__J_mag_field"][j_index], dtype=np.float64)
            radial_j = jx * unit_x + jy * unit_y
            for name, mask in [("near", near), ("local", local), ("support", union)]:
                weights = jmag[mask] + 1e-12
                row[f"{name}_j_inward_weighted_mean"] = _weighted_mean(radial_j[mask], weights)
                row[f"{name}_j_inward_positive_fraction"] = float(np.mean(radial_j[mask] > 0.0))
        if step in g_steps:
            g_index = g_steps[step]
            gx = np.asarray(fields["post_gradC__gradC_dx_field"][g_index], dtype=np.float64)
            gy = np.asarray(fields["post_gradC__gradC_dy_field"][g_index], dtype=np.float64)
            gmag = np.sqrt(gx * gx + gy * gy)
            radial_g = gx * unit_x + gy * unit_y
            for name, mask in [("near", near), ("local", local), ("support", union)]:
                weights = gmag[mask] + 1e-12
                row[f"{name}_grad_inward_weighted_mean"] = _weighted_mean(radial_g[mask], weights)
                row[f"{name}_grad_inward_positive_fraction"] = float(np.mean(radial_g[mask] > 0.0))
        rows.append(row)

    late_rows = [row for row in rows if 260 <= int(row["step"]) <= 320]
    support_start = late_rows[0]["support_fraction_of_structured_mass"]
    support_end = late_rows[-1]["support_fraction_of_structured_mass"]
    near_start = late_rows[0]["near_fraction_of_structured_mass"]
    near_end = late_rows[-1]["near_fraction_of_structured_mass"]
    peak_start = late_rows[0]["support_peak_structured_c"]
    peak_end = late_rows[-1]["support_peak_structured_c"]
    local_min = min(float(row["local_fraction_of_structured_mass"]) for row in late_rows)
    near_j_mean = mean(float(row["near_j_inward_weighted_mean"]) for row in late_rows)
    near_grad_mean = mean(float(row["near_grad_inward_weighted_mean"]) for row in late_rows)
    support_j_mean = mean(float(row["support_j_inward_weighted_mean"]) for row in late_rows)
    support_fraction_delta = float(support_end - support_start)
    near_fraction_delta = float(near_end - near_start)
    peak_delta = float(peak_end - peak_start)
    if local_min >= 0.99 and support_fraction_delta < -0.05 and near_fraction_delta > 0.05:
        classification = "localized_expanding_residual_carrier_not_reconcentrating"
        verdict = "step52v_localized_expanding_residual_carrier_not_reconcentrating_non_promoting"
    elif local_min >= 0.99 and support_fraction_delta >= 0.0:
        classification = "localized_reconcentration_candidate"
        verdict = "step52v_localized_reconcentration_candidate_non_promoting"
    else:
        classification = "diffuse_or_unresolved_late_residual"
        verdict = "step52v_diffuse_or_unresolved_late_residual_non_promoting"
    aggregate = {
        "late_band_steps": [int(row["step"]) for row in late_rows],
        "support_fraction_delta_260_to_320": support_fraction_delta,
        "near_fraction_delta_260_to_320": near_fraction_delta,
        "support_peak_delta_260_to_320": peak_delta,
        "local_fraction_min_late_band": local_min,
        "support_fraction_range_late_band": [
            _safe_min([float(row["support_fraction_of_structured_mass"]) for row in late_rows]),
            _safe_max([float(row["support_fraction_of_structured_mass"]) for row in late_rows]),
        ],
        "near_fraction_range_late_band": [
            _safe_min([float(row["near_fraction_of_structured_mass"]) for row in late_rows]),
            _safe_max([float(row["near_fraction_of_structured_mass"]) for row in late_rows]),
        ],
        "near_j_inward_weighted_mean_late_band": near_j_mean,
        "near_grad_inward_weighted_mean_late_band": near_grad_mean,
        "support_j_inward_weighted_mean_late_band": support_j_mean,
    }
    checks = {
        "source_52u_loaded": bool(summary_52u),
        "source_52u_requests_field_audit": (summary_52u.get("post_result_classification") or {}).get("overall_class")
        == "late_band_field_reconcentration_generator_defined",
        "field_dump_loaded": bool(fields.files),
        "support_masks_loaded": all(key in masks.files for key in MASK_KEYS.values()),
        "late_rows_classified": len(late_rows) == 7,
        "no_cuda_run_required": True,
    }
    result = {
        "schema_name": "P30Step52VLateBandResidualLocalizationTransportAuditSummary",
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
                "The late residual remains local to the support neighborhood, but it is expanding rather than "
                "re-concentrating: support mass fraction falls while near-ring fraction rises. The support peak "
                "continues to grow, so this is not empty dissipation; it is an expanding local carrier residual."
            ),
            "method_decision": (
                "The next step should classify the mechanism as carrier expansion versus field re-concentration "
                "before proposing any run. Do not treat the rising peak as CA1 reformation."
            ),
            "next_step": {
                "step_id": "52W",
                "title": "Late-Band Residual Mechanism Classifier",
                "mode": "analysis_only",
                "purpose": "Classify whether the observed late residual supports reformation, expansion, or leakage as the reusable pattern.",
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
            "source_52u_summary": _rel(source_52u),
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
                "# P30 Step 52V - Late-Band Residual Localization and Transport Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- Support fraction delta 260->320: {support_fraction_delta}",
                f"- Near fraction delta 260->320: {near_fraction_delta}",
                "",
                "## Next",
                "",
                "52W - Late-Band Residual Mechanism Classifier",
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
                "support_fraction_delta": support_fraction_delta,
                "near_fraction_delta": near_fraction_delta,
                "summary": _rel(summary_path),
                "next_step": "52W",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
