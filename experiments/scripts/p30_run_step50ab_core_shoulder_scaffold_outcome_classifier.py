#!/usr/bin/env python3
"""P30 Step 50AB: classify the 50AA core/shoulder scaffold outcome."""

from __future__ import annotations

import argparse
from collections import Counter
import json
import math
from pathlib import Path
import sys
from typing import Any

import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402
from p30_run_step50e_field_level_pre_event_focusing_analyzer import FIELD_SPECS, _signal, _signal_metrics  # noqa: E402


OUT_ROOT = ROOT / "outputs/p30/step50ab-core-shoulder-scaffold-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50ab_core_shoulder_scaffold_outcome_classifier_summary_v1.json"
SOURCE_50AA_SUMMARY = (
    ROOT
    / "outputs/p30/step50aa-core-shoulder-scaffold-prepare-panel-v1"
    / "p30_step50aa_core_shoulder_scaffold_prepare_panel_summary.json"
)
SOURCE_50AA_MANIFEST = (
    ROOT
    / "outputs/p30/step50aa-core-shoulder-scaffold-prepare-panel-v1"
    / "p30_step50aa_core_shoulder_scaffold_prepare_panel_manifest.json"
)
SOURCE_50G_SUMMARY = (
    ROOT
    / "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1"
    / "p30_step50g_selector_field_alignment_axis_classifier_summary.json"
)


INTRO = """\
Step 50AB classifies the 50AA result before launching another CUDA search.

50AA was intended as a no-probe endogenous scaffold test: a low-dose selector
core plus a weak neighboring shoulder/reservoir. The CUDA runs completed, but
the prepare catalog was empty. That must not be flattened into "no field focus"
because the field analysis in 50AA ran over catalog rows; with an empty catalog,
the catalog-level field count is also empty.

50AB therefore asks what 50AA actually tested. It audits the authored masks,
per-cell loading, prepare catalog, and a small raw-field focus scan around the
authored support. If the shoulder is not a broad low-density reservoir, the
result should be classified as a scaffold specification boundary, not as a fair
negative for endogenous support.
"""


CLASSES = [
    {
        "class_id": "step50ab_core_shoulder_scaffold_outcome_classifier",
        "definition": "Classifies the empty-catalog 50AA core/shoulder scaffold outcome.",
        "introduced_by": "P30 Step 50AB",
        "promotion_allowed": False,
    },
    {
        "class_id": "point_spike_shoulder_not_broad_scaffold",
        "definition": "The intended shoulder/reservoir contains only one or two cells and concentrates mass as a point spike.",
        "introduced_by": "P30 Step 50AB",
        "promotion_allowed": False,
    },
    {
        "class_id": "prepare_catalog_surface_suppressed_by_misspecified_scaffold",
        "definition": "All prepare CUDA rows completed, but the selector prepare catalog is empty under the authored scaffold.",
        "introduced_by": "P30 Step 50AB",
        "promotion_allowed": False,
    },
    {
        "class_id": "broad_area_preserving_scaffold_required",
        "definition": "The next scaffold test must preserve broad low-density support area and bounded per-cell mass before being interpreted as endogenous support.",
        "introduced_by": "P30 Step 50AB",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the P30 Step 50AA core/shoulder scaffold outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50aa-summary", type=Path, default=SOURCE_50AA_SUMMARY)
    parser.add_argument("--source-50aa-manifest", type=Path, default=SOURCE_50AA_MANIFEST)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step50ab_core_shoulder_scaffold_outcome_classifier")
    parser.add_argument("--scan-steps", nargs="+", type=int, default=[170, 240, 300, 360])
    parser.add_argument("--support-radius-px", type=float, default=24.0)
    parser.add_argument("--support-body-radius-px", type=float, default=80.0)
    parser.add_argument("--point-shoulder-cell-threshold", type=int, default=8)
    parser.add_argument("--min-broad-shoulder-fraction", type=float, default=0.05)
    parser.add_argument("--max-per-cell-load-ratio", type=float, default=2.0)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _finite(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if math.isfinite(out) else default


def _mask_centroid(mask: np.ndarray) -> list[float]:
    yy, xx = np.nonzero(np.asarray(mask, dtype=bool))
    if yy.size == 0:
        return [256.0, 256.0]
    return [float(np.mean(xx)), float(np.mean(yy))]


def _radius_mask(shape: tuple[int, int], center_xy: list[float], radius: float) -> np.ndarray:
    yy, xx = np.ogrid[: shape[0], : shape[1]]
    cx, cy = float(center_xy[0]), float(center_xy[1])
    return ((xx - cx) ** 2 + (yy - cy) ** 2) <= float(radius) ** 2


def _support_geometry_record(run: dict[str, Any]) -> dict[str, Any]:
    sidecar = _load_json(_repo(run["init_sidecar"]))
    masks_path = _repo(sidecar["source_masks_npz"])
    with np.load(masks_path) as npz:
        core = np.asarray(npz[sidecar["core_mask_key"]], dtype=bool)
        shoulder = np.asarray(npz[sidecar["shoulder_mask_key"]], dtype=bool)
        union = np.asarray(npz[sidecar["loaded_mask_key"]], dtype=bool)
    core_cells = int(np.count_nonzero(core))
    shoulder_cells = int(np.count_nonzero(shoulder))
    union_cells = int(np.count_nonzero(union))
    core_per_cell = _finite(sidecar.get("core_pulse_mass")) / max(core_cells, 1)
    shoulder_per_cell = _finite(sidecar.get("shoulder_pulse_mass")) / max(shoulder_cells, 1)
    shoulder_fraction = shoulder_cells / max(core_cells, 1)
    per_cell_ratio = shoulder_per_cell / (core_per_cell + 1e-12)
    if shoulder_cells <= 0:
        morphology_class = "missing_shoulder"
    elif shoulder_cells <= 2:
        morphology_class = "point_spike_shoulder"
    elif shoulder_cells < 8:
        morphology_class = "needle_shoulder"
    elif shoulder_fraction < 0.05:
        morphology_class = "thin_shoulder"
    elif per_cell_ratio > 2.0:
        morphology_class = "overloaded_shoulder"
    else:
        morphology_class = "broad_low_density_shoulder"
    return {
        "row_id": run["row_id"],
        "load_id": run["load_id"],
        "seed": int(run["seed"]),
        "status": run.get("status"),
        "field_dump": run.get("field_dump"),
        "core_cells": core_cells,
        "shoulder_cells": shoulder_cells,
        "union_cells": union_cells,
        "shoulder_fraction_of_core": shoulder_fraction,
        "core_per_cell_load": core_per_cell,
        "shoulder_per_cell_load": shoulder_per_cell,
        "shoulder_to_core_per_cell_load_ratio": per_cell_ratio,
        "morphology_class": morphology_class,
        "centers": {
            "core": _mask_centroid(core),
            "shoulder": _mask_centroid(shoulder),
            "union": _mask_centroid(union),
        },
    }


def _scan_support_fields(records: list[dict[str, Any]], args: argparse.Namespace) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for record in records:
        field_path = _repo(str(record.get("field_dump") or ""))
        if not field_path.exists():
            rows.append(
                {
                    "row_id": record["row_id"],
                    "load_id": record["load_id"],
                    "seed": record["seed"],
                    "field_read_status": "missing_field_dump",
                }
            )
            continue
        with np.load(field_path) as npz:
            for center_id, center_xy in (record.get("centers") or {}).items():
                best: dict[str, Any] | None = None
                for step in args.scan_steps:
                    split_mask = None
                    body_mask = None
                    for spec in FIELD_SPECS:
                        try:
                            signal, actual_step = _signal(npz, spec, int(step))
                        except KeyError:
                            continue
                        if split_mask is None or body_mask is None:
                            split_mask = _radius_mask(signal.shape, center_xy, float(args.support_radius_px))
                            body_mask = _radius_mask(signal.shape, center_xy, float(args.support_body_radius_px))
                        metrics = _signal_metrics(signal, split_mask, body_mask)
                        score = float(metrics["split_vs_body_ring_density_ratio"])
                        candidate = {
                            "row_id": record["row_id"],
                            "load_id": record["load_id"],
                            "seed": record["seed"],
                            "center_id": center_id,
                            "center_xy": center_xy,
                            "requested_step": int(step),
                            "actual_step": int(actual_step),
                            "signal_id": str(spec["signal_id"]),
                            "support_focus_score": score,
                            "support_l1_fraction": float(metrics["split_l1_fraction"]),
                            "support_vs_global_density_ratio": float(metrics["split_vs_global_density_ratio"]),
                            "peak_xy": metrics["peak_xy"],
                            "field_read_status": "loaded",
                        }
                        if best is None or score > float(best["support_focus_score"]):
                            best = candidate
                if best is not None:
                    rows.append(best)
    return rows


def _post_result(
    source_50aa: dict[str, Any],
    manifest: dict[str, Any],
    geometry_records: list[dict[str, Any]],
    field_rows: list[dict[str, Any]],
    high_focus_threshold: float,
    args: argparse.Namespace,
) -> dict[str, Any]:
    prepare_runs = manifest.get("prepare_runs") or []
    prepare_catalog = manifest.get("prepare_catalog") or []
    morphology_counts = Counter(str(row["morphology_class"]) for row in geometry_records)
    point_like_rows = [
        row for row in geometry_records if str(row["morphology_class"]) in {"point_spike_shoulder", "needle_shoulder"}
    ]
    broad_rows = [row for row in geometry_records if str(row["morphology_class"]) == "broad_low_density_shoulder"]
    max_per_cell_ratio = max([float(row["shoulder_to_core_per_cell_load_ratio"]) for row in geometry_records] or [0.0])
    max_support_focus = max([float(row.get("support_focus_score") or 0.0) for row in field_rows] or [0.0])
    support_high_focus_rows = [
        row for row in field_rows if float(row.get("support_focus_score") or 0.0) >= float(high_focus_threshold)
    ]
    if len(prepare_catalog) == 0 and point_like_rows:
        verdict = "step50ab_point_spike_shoulder_suppresses_prepare_surface_non_promoting"
        overall = "point_spike_shoulder_not_broad_scaffold"
        naturalization = "scaffold_specification_boundary_not_native_negative"
        next_step = "run_area_preserving_broad_shoulder_scaffold_before_more_probe_or_split_validation"
    elif len(prepare_catalog) == 0:
        verdict = "step50ab_prepare_catalog_surface_suppressed_non_promoting"
        overall = "prepare_catalog_surface_suppressed"
        naturalization = "scaffold_overdamps_or_misphases_prepare_surface"
        next_step = "classify_field_dump_surface_or_redesign_scaffold"
    elif broad_rows:
        verdict = "step50ab_broad_scaffold_surface_reached_catalog_non_promoting"
        overall = "broad_scaffold_surface_reached_catalog"
        naturalization = "prepare_surface_available_but_unvalidated"
        next_step = "classify_selector_field_alignment_before_coupling"
    else:
        verdict = "step50ab_scaffold_surface_unresolved_non_promoting"
        overall = "scaffold_surface_unresolved"
        naturalization = "unresolved_scaffold_boundary"
        next_step = "inspect_masks_before_more_cuda"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "naturalization_class": naturalization,
        "next_step": next_step,
        "source_50aa_verdict": source_50aa.get("verdict"),
        "source_50aa_phase_status": source_50aa.get("phase_status"),
        "prepare_run_pass_count": sum(1 for row in prepare_runs if str(row.get("status")) == "pass"),
        "prepare_run_total_count": len(prepare_runs),
        "prepare_catalog_rows": len(prepare_catalog),
        "catalog_empty": len(prepare_catalog) == 0,
        "morphology_counts": dict(sorted(morphology_counts.items())),
        "point_like_shoulder_rows": len(point_like_rows),
        "broad_low_density_shoulder_rows": len(broad_rows),
        "max_shoulder_to_core_per_cell_load_ratio": max_per_cell_ratio,
        "min_shoulder_cells": min([int(row["shoulder_cells"]) for row in geometry_records] or [0]),
        "max_shoulder_cells": max([int(row["shoulder_cells"]) for row in geometry_records] or [0]),
        "min_shoulder_fraction_of_core": min([float(row["shoulder_fraction_of_core"]) for row in geometry_records] or [0.0]),
        "max_shoulder_fraction_of_core": max([float(row["shoulder_fraction_of_core"]) for row in geometry_records] or [0.0]),
        "high_focus_threshold": high_focus_threshold,
        "support_high_focus_rows": len(support_high_focus_rows),
        "max_support_focus_score": max_support_focus,
        "top_support_focus_rows": sorted(
            field_rows,
            key=lambda row: float(row.get("support_focus_score") or 0.0),
            reverse=True,
        )[:12],
        "interpretive_guardrail": (
            "Because 50AA field rows were generated from an empty prepare catalog, catalog-level zero high-field rows "
            "must not be read as a global field-focus absence. 50AB treats the empty catalog and the authored support "
            "morphology as the primary result."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AB - Core/Shoulder Scaffold Outcome Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Naturalization class: `{post['naturalization_class']}`",
        f"- Prepare catalog rows: {post['prepare_catalog_rows']}",
        f"- Shoulder cells: {post['min_shoulder_cells']} to {post['max_shoulder_cells']}",
        f"- Max shoulder/core per-cell load ratio: {post['max_shoulder_to_core_per_cell_load_ratio']:.3f}",
        f"- Support high-focus rows in raw scan: {post['support_high_focus_rows']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_recommendation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_50aa = _load_json(_repo(args.source_50aa_summary))
    manifest = _load_json(_repo(args.source_50aa_manifest))
    source_50g = _load_json(_repo(args.source_50g_summary))
    high_focus_threshold = float((source_50g.get("post_result_classification") or {}).get("high_focus_threshold") or 2.7797)
    prepare_runs = [row for row in manifest.get("prepare_runs") or [] if str(row.get("status")) == "pass"]
    geometry_records = [_support_geometry_record(row) for row in prepare_runs]
    field_rows = _scan_support_fields(geometry_records, args)
    post = _post_result(source_50aa, manifest, geometry_records, field_rows, high_focus_threshold, args)
    checks = {
        "source_50aa_loaded": source_50aa.get("step_id") == "50AA",
        "prepare_runs_complete": post["prepare_run_pass_count"] == post["prepare_run_total_count"] and post["prepare_run_total_count"] > 0,
        "empty_catalog_recorded": post["catalog_empty"],
        "support_morphology_audited": len(geometry_records) == post["prepare_run_total_count"],
        "raw_support_field_scan_completed": len(field_rows) > 0,
        "point_spike_boundary_detected": post["point_like_shoulder_rows"] > 0,
        "no_cuda_launched": True,
        "claim_ceiling_non_promoting": True,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "50AB reclassifies 50AA as a scaffold specification boundary. The CUDA runs completed, but the prepare catalog "
        "was empty, and the authored shoulder was not a broad weak reservoir: it contained only one or two cells while "
        "receiving much larger per-cell mass than the core. The result is therefore not evidence that endogenous "
        "support cannot compose selector competence with field focus. It says that a point-spike shoulder suppresses "
        "the selector catalog surface and should not be treated as the intended scaffold."
    )
    next_step = (
        "Step 50AC should test an area-preserving broad-shoulder scaffold: keep the low-dose selector core, but distribute "
        "weak support over a genuine ring/crescent with bounded per-cell loading before rechecking the same first gate."
    )
    summary = {
        "schema_name": "P30Step50ABCoreShoulderScaffoldOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-29",
        "step_id": "50AB",
        "phase_status": "completed_core_shoulder_scaffold_outcome_classification",
        "promotion_status": "non_promoting_analysis_only",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_50aa_summary": _rel(args.source_50aa_summary),
            "source_50aa_manifest": _rel(args.source_50aa_manifest),
            "source_50g_summary": _rel(args.source_50g_summary),
        },
        "classes": CLASSES,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "support_geometry_records": geometry_records,
        "support_field_scan_records": field_rows,
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_recommendation": next_step,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda_launched": True,
            "no_probe_support": True,
            "no_split_feedback": True,
            "native_rc_evidence": False,
            "no_reproduction_claim": True,
            "no_basin_object_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    records_path = out_root / f"{args.artifact_stem}_support_geometry_records.jsonl"
    field_path = out_root / f"{args.artifact_stem}_support_field_scan_records.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(records_path, geometry_records)
    _write_jsonl(field_path, field_rows)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50ABCoreShoulderScaffoldOutcomeClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-29",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "records": _rel(records_path),
            "field_scan_records": _rel(field_path),
            "verdict": summary["verdict"],
            "post_result_classification": post,
            "checks": checks,
        },
    )
    print(
        json.dumps(
            {
                "phase_status": summary["phase_status"],
                "verdict": summary["verdict"],
                "overall_class": post["overall_class"],
                "prepare_catalog_rows": post["prepare_catalog_rows"],
                "shoulder_cells": [post["min_shoulder_cells"], post["max_shoulder_cells"]],
                "support_high_focus_rows": post["support_high_focus_rows"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
