#!/usr/bin/env python3
"""P30 Step 52I: surface-preserving selector-resolution contrast design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52E_MANIFEST = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_manifest.json"
)
SOURCE_52H_SUMMARY = (
    ROOT
    / "outputs/p30/step52h-ca1-preserving-generator-reframing-v1"
    / "p30_step52h_ca1_preserving_generator_reframing_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52i-surface-preserving-selector-resolution-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52i_surface_preserving_selector_resolution_design_summary_v1.json"


INTRO = """\
Step 52I is an analysis-only design checkpoint before any selector-resolution
CUDA run.

Step 52E/52F rejected broad body retention because it ejected the CA1 surface
into early field-rich, selector-weak rows. Step 52H therefore reframed the next
generator as surface-preserving selector-resolution advance:

  can selector competence become available while the CA1 bridge still exists,
  without ejecting the surface?

52I decomposes the CA1 bridge failure and defines one fixed contrast that does
not add support cells beyond the baseline CA1 topology.
"""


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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Design P30 Step 52I surface-preserving selector-resolution contrast.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52e-manifest", type=Path, default=SOURCE_52E_MANIFEST)
    parser.add_argument("--source-52h-summary", type=Path, default=SOURCE_52H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52i_surface_preserving_selector_resolution_design")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _candidate(manifest: dict[str, Any], load_id: str, step: int) -> dict[str, Any]:
    for row in manifest.get("prepare_catalog") or []:
        if row.get("load_id") == load_id and int(row.get("prepare_step", -1)) == int(step):
            return row
    return {}


def _fixed_cell(summary_52e: dict[str, Any], load_id: str, step: int) -> dict[str, Any]:
    for cell in summary_52e.get("fixed_phase_cells") or []:
        if cell.get("load_id") == load_id and int(cell.get("prepare_step", -1)) == int(step):
            return cell
    return {}


def _metric_snapshot(row: dict[str, Any], thresholds: dict[str, Any]) -> dict[str, Any]:
    metric = row.get("neck_metric") or {}
    mag = (row.get("pre_polarity_digest") or {}).get("magnitude") or {}
    values = {
        "pre_polarity_max": float(mag.get("max") or 0.0),
        "lobe_separation_px": float(metric.get("lobe_separation_px") or 0.0),
        "neck_distance_px": float(metric.get("neck_distance_px") or 0.0),
        "signed_balance": float(metric.get("signed_balance") or 0.0),
        "selector_score": float(row.get("selector_score") or metric.get("selector_score") or 0.0),
    }
    checks = {
        "bounded_amplitude": values["pre_polarity_max"] <= float(thresholds["bounded_amplitude_max"]),
        "lobe_separation": values["lobe_separation_px"] >= float(thresholds["split_lobe_separation_min"]),
        "neck_distance": values["neck_distance_px"] <= float(thresholds["neck_distance_max"]),
        "signed_balance": values["signed_balance"] >= float(thresholds["signed_balance_min"]),
        "selector_score": values["selector_score"] >= float(thresholds["selector_score_min"]),
    }
    ratios = {
        "pre_polarity_max_vs_allowed": values["pre_polarity_max"] / max(float(thresholds["bounded_amplitude_max"]), 1e-12),
        "lobe_separation_vs_required": values["lobe_separation_px"] / max(float(thresholds["split_lobe_separation_min"]), 1e-12),
        "neck_distance_vs_allowed": values["neck_distance_px"] / max(float(thresholds["neck_distance_max"]), 1e-12),
        "signed_balance_vs_required": values["signed_balance"] / max(float(thresholds["signed_balance_min"]), 1e-12),
        "selector_score_vs_required": values["selector_score"] / max(float(thresholds["selector_score_min"]), 1e-12),
    }
    missing = [key for key, passed in checks.items() if not passed]
    return {
        "values": values,
        "threshold_checks": checks,
        "threshold_ratios": ratios,
        "missing_selector_competence_axes": missing,
        "joint_selector_competent": not missing,
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_50d = args.source_50d_summary if args.source_50d_summary.is_absolute() else ROOT / args.source_50d_summary
    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52e_manifest = args.source_52e_manifest if args.source_52e_manifest.is_absolute() else ROOT / args.source_52e_manifest
    source_52h = args.source_52h_summary if args.source_52h_summary.is_absolute() else ROOT / args.source_52h_summary
    summary_50d = _load_json(source_50d)
    summary_52e = _load_json(source_52e)
    manifest_52e = _load_json(source_52e_manifest)
    summary_52h = _load_json(source_52h)

    thresholds = summary_50d.get("proxy_thresholds") or {}
    baseline_load = "52E_baseline_exact_c0_ring6_cap30"
    ca1_row = _candidate(manifest_52e, baseline_load, 190)
    late_row = _candidate(manifest_52e, baseline_load, 280)
    ca1_cell = _fixed_cell(summary_52e, baseline_load, 190)
    late_cell = _fixed_cell(summary_52e, baseline_load, 280)
    ca1_metrics = _metric_snapshot(ca1_row, thresholds)
    late_metrics = _metric_snapshot(late_row, thresholds)

    contrast = {
        "contrast_id": "52J_existing_shoulder_selector_resolution_shift",
        "generator_function": "surface_preserving_selector_resolution_advance",
        "description": (
            "Keep the exact-C0/ring6-cap30 support surface, remove the broad retention ring, "
            "and shift a small fixed dose from the core into the already-existing shoulder."
        ),
        "load_spec": {
            "base_y": 0.318405,
            "core_fraction": 0.505,
            "ring_radius_px": 6,
            "north_cap_percentile": 30.0,
            "core_dose_scale": 0.4700,
            "shoulder_dose_scale": 0.0595,
            "retention_dose_scale": 0.0,
            "total_dose_scale": 0.5295,
            "baseline_total_dose_scale": 0.5295,
        },
        "static_surface_preservation_contract": {
            "same_core_mask_as_baseline": True,
            "same_shoulder_mask_as_baseline": True,
            "no_retention_mask": True,
            "no_added_support_cells_beyond_baseline_union": True,
            "mass_balanced_against_baseline": True,
            "support_surface_change_expected": "none",
        },
        "not_a_probe": {
            "no_local_c_polarity_probe": True,
            "no_split_feedback": True,
            "no_post_split_explicit_c_delta": True,
            "no_v22_pde_change": True,
        },
    }
    guard = {
        "ca1_failure_decomposed": bool(ca1_metrics["missing_selector_competence_axes"]),
        "ca1_bridge_anchor_present": ca1_cell.get("component_class") == "CA1_bridge_reproduced_without_CA2",
        "late_selector_competence_reference_present": bool(late_cell.get("selector_competent")),
        "contrast_preserves_support_surface_statically": all(contrast["static_surface_preservation_contract"].values())
        if all(isinstance(value, bool) for value in contrast["static_surface_preservation_contract"].values())
        else (
            contrast["static_surface_preservation_contract"]["same_core_mask_as_baseline"]
            and contrast["static_surface_preservation_contract"]["same_shoulder_mask_as_baseline"]
            and contrast["static_surface_preservation_contract"]["no_retention_mask"]
            and contrast["static_surface_preservation_contract"]["no_added_support_cells_beyond_baseline_union"]
            and contrast["static_surface_preservation_contract"]["mass_balanced_against_baseline"]
        ),
        "not_broad_body_retention": contrast["load_spec"]["retention_dose_scale"] == 0.0,
        "single_fixed_contrast_only": True,
    }
    guard["cuda_allowed_next"] = all(bool(value) for value in guard.values())
    verdict = (
        "step52i_surface_preserving_selector_resolution_contrast_defined_non_promoting"
        if guard["cuda_allowed_next"]
        else "step52i_surface_preserving_selector_resolution_contrast_blocked_non_promoting"
    )
    classification = (
        "surface_preserving_selector_resolution_contrast_defined"
        if guard["cuda_allowed_next"]
        else "surface_preserving_selector_resolution_contrast_blocked"
    )
    result = {
        "schema_name": "P30Step52ISurfacePreservingSelectorResolutionDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "ca1_bridge_state": {
                "load_id": baseline_load,
                "prepare_step": 190,
                "component_class": ca1_cell.get("component_class"),
                "field_focus_fraction": ca1_cell.get("field_focus_fraction"),
                "selector_fraction": ca1_cell.get("selector_fraction"),
                "selector_competent": ca1_cell.get("selector_competent"),
                "selector_competence_decomposition": ca1_metrics,
            },
            "late_selector_reference": {
                "load_id": baseline_load,
                "prepare_step": 280,
                "component_class": late_cell.get("component_class"),
                "field_focus_fraction": late_cell.get("field_focus_fraction"),
                "selector_fraction": late_cell.get("selector_fraction"),
                "selector_competent": late_cell.get("selector_competent"),
                "selector_competence_decomposition": late_metrics,
            },
            "contrast": contrast,
            "design_guard": guard,
            "method_decision": (
                "The next CUDA step may run exactly one new contrast row against the locked 52E baseline. "
                "It must classify dynamic surface preservation before treating any selector lift as progress."
            ),
            "next_step": {
                "step_id": "52J",
                "title": "Single-Row Surface-Preserving Selector-Resolution Contrast",
                "mode": "one_new_cuda_row_against_locked_52e_baseline",
                "purpose": "Test whether a core-to-existing-shoulder dose shift preserves CA1 and advances selector competence.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": guard,
        "check_pass_count": sum(1 for value in guard.values() if value),
        "check_total_count": len(guard),
        "source_artifacts": {
            "source_50d_summary": _rel(source_50d),
            "source_52e_summary": _rel(source_52e),
            "source_52e_manifest": _rel(source_52e_manifest),
            "source_52h_summary": _rel(source_52h),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52I - Surface-Preserving Selector-Resolution Design",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## CA1 Failure Axes",
                "",
                ", ".join(ca1_metrics["missing_selector_competence_axes"]),
                "",
                "## Contrast",
                "",
                contrast["contrast_id"],
                "",
                "## Next",
                "",
                "52J - Single-Row Surface-Preserving Selector-Resolution Contrast",
                "",
            ]
        ),
    )
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": classification,
                "ca1_missing_axes": ca1_metrics["missing_selector_competence_axes"],
                "cuda_allowed_next": guard["cuda_allowed_next"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52J",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if guard["cuda_allowed_next"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
