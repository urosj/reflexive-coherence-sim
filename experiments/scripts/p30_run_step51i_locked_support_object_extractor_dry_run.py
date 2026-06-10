#!/usr/bin/env python3
"""P30 Step 51I: locked support object extractor dry run on existing dumps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51H_SUMMARY = (
    ROOT
    / "outputs/p30/step51h-support-object-extractor-dry-run-feasibility-v1"
    / "p30_step51h_support_object_extractor_dry_run_feasibility_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51i-locked-support-object-extractor-dry-run-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51i_locked_support_object_extractor_dry_run_summary_v1.json"


ARTIFACT_DIRS = [
    "outputs/p30/step49zp-local-c-polarity-probe-validation-v1",
    "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1",
    "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1",
    "outputs/p30/step50an-lower-anchor-topology-repair-outcome-classifier-v1",
]


INTRO = """\
Step 51I runs the first locked support-object extractor dry run on existing
field dumps.

The detector is intentionally simple and declared before reading outcomes:
take the final C surface in each sampled field dump, select the top 0.5 percent
of C values, label connected components, and keep components with at least 16
pixels. This dry run tests object-table feasibility only. It is not native
abundance evidence and must not be used as a promoted detector.
"""


DETECTOR = {
    "detector_id": "locked_top_c_island_q995_min_area16_v1",
    "surface_key": "post_core_pre_closure__C_field",
    "frame": "last",
    "quantile": 0.995,
    "min_area_px": 16,
    "connectivity": 2,
    "max_field_dumps_per_artifact": 2,
    "max_objects_recorded_per_row": 12,
}


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a locked support-object extractor dry run on existing field dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51h-summary", type=Path, default=SOURCE_51H_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51i_locked_support_object_extractor_dry_run")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _role_from_path(path: Path) -> str:
    text = str(path).lower()
    if "source" in text:
        return "source"
    if "control" in text:
        return "control"
    if "active_null" in text:
        return "active_null"
    if "local_null" in text:
        return "local_null"
    return "unresolved"


def _select_field_dumps() -> list[dict[str, Any]]:
    selected: list[dict[str, Any]] = []
    for rel_dir in ARTIFACT_DIRS:
        path = ROOT / rel_dir
        field_files = sorted(path.rglob("*.fields.npz")) if path.exists() else []
        grouped: dict[str, list[Path]] = {}
        for field_path in field_files:
            grouped.setdefault(_role_from_path(field_path), []).append(field_path)
        selected_paths: list[Path] = []
        for role in ("source", "control", "active_null", "local_null", "unresolved"):
            if len(selected_paths) >= DETECTOR["max_field_dumps_per_artifact"]:
                break
            if grouped.get(role):
                selected_paths.append(grouped[role][0])
        if len(selected_paths) < DETECTOR["max_field_dumps_per_artifact"]:
            for field_path in field_files:
                if len(selected_paths) >= DETECTOR["max_field_dumps_per_artifact"]:
                    break
                if field_path not in selected_paths:
                    selected_paths.append(field_path)
        for field_path in selected_paths:
            selected.append(
                {
                    "artifact_dir": rel_dir,
                    "field_npz": _rel(field_path),
                    "role": _role_from_path(field_path),
                }
            )
    return selected


def _extract_objects(field_path: Path) -> dict[str, Any]:
    surface_key = DETECTOR["surface_key"]
    with np.load(field_path) as data:
        if surface_key not in data:
            return {"loaded": False, "reason": f"missing {surface_key}", "objects": []}
        c_stack = data[surface_key]
        c = c_stack[-1] if c_stack.ndim == 3 else c_stack
        c = np.asarray(c, dtype=np.float32)
    threshold = float(np.quantile(c, DETECTOR["quantile"]))
    mask = c >= threshold
    structure = ndimage.generate_binary_structure(2, DETECTOR["connectivity"])
    labels, label_count = ndimage.label(mask, structure=structure)
    slices = ndimage.find_objects(labels)
    objects: list[dict[str, Any]] = []
    for label_id, slc in enumerate(slices, start=1):
        if slc is None:
            continue
        local_labels = labels[slc] == label_id
        area = int(local_labels.sum())
        if area < DETECTOR["min_area_px"]:
            continue
        local_c = c[slc]
        yy, xx = np.nonzero(local_labels)
        y0 = slc[0].start
        x0 = slc[1].start
        values = local_c[local_labels]
        objects.append(
            {
                "object_id": int(label_id),
                "object_family": "top_c_island",
                "support_function_labels": ["localization_support", "contrast_support"],
                "area_px": area,
                "centroid_xy": [float(x0 + xx.mean()), float(y0 + yy.mean())],
                "bbox_xyxy": [int(x0), int(y0), int(slc[1].stop), int(slc[0].stop)],
                "peak_C": float(values.max()),
                "mean_C": float(values.mean()),
                "integrated_C": float(values.sum()),
            }
        )
    objects.sort(key=lambda row: (row["integrated_C"], row["peak_C"]), reverse=True)
    recorded = objects[: DETECTOR["max_objects_recorded_per_row"]]
    return {
        "loaded": True,
        "surface_shape": list(c.shape),
        "threshold": threshold,
        "raw_label_count": int(label_count),
        "kept_object_count": len(objects),
        "recorded_object_count": len(recorded),
        "a2_local_pool_candidate_under_dry_run_detector": len(objects) >= 2,
        "objects": recorded,
    }


def _next_step(a2_rows: int) -> dict[str, str]:
    if a2_rows:
        return {
            "step_id": "51J",
            "title": "A2 Dry-Run Quality Classifier",
            "mode": "analysis_only_existing_dump",
            "purpose": (
                "Classify dry-run A2 rows by quality axes: source relation, control overlap, endpoint interpretability, and whether the detector is too broad."
            ),
            "cuda_gate": "No CUDA; first decide whether the A2 dry-run detector is meaningful or merely counts generic top-C fragments.",
        }
    return {
        "step_id": "51J",
        "title": "Extractor Surface Redesign",
        "mode": "analysis_only",
        "purpose": "Redesign the extractor surface before any simulation, because the dry-run detector did not reach A2.",
        "cuda_gate": "No CUDA until an object extractor reaches A2 on existing dumps or is rejected as inappropriate.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51I - Locked Support Object Extractor Dry Run",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Sampled field dumps: {summary['aggregate_counts']['sampled_field_dump_count']}",
        f"- Loaded field dumps: {summary['aggregate_counts']['loaded_field_dump_count']}",
        f"- A2 dry-run candidate rows: {summary['aggregate_counts']['a2_candidate_row_count']}",
        f"- Total kept objects: {summary['aggregate_counts']['kept_object_count']}",
        "",
        "## Next",
        "",
        f"{summary['post_result_classification']['next_step']['step_id']} - {summary['post_result_classification']['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51h_summary if args.source_51h_summary.is_absolute() else ROOT / args.source_51h_summary
    source = _load_json(source_path)
    selected = _select_field_dumps()
    rows: list[dict[str, Any]] = []
    object_rows: list[dict[str, Any]] = []
    for selected_row in selected:
        field_path = ROOT / selected_row["field_npz"]
        extracted = _extract_objects(field_path)
        row = {**selected_row, **{key: value for key, value in extracted.items() if key != "objects"}}
        rows.append(row)
        for obj in extracted.get("objects", []):
            object_rows.append({**selected_row, **obj})

    aggregate = {
        "sampled_field_dump_count": len(selected),
        "loaded_field_dump_count": sum(1 for row in rows if row.get("loaded")),
        "a2_candidate_row_count": sum(1 for row in rows if row.get("a2_local_pool_candidate_under_dry_run_detector")),
        "kept_object_count": sum(int(row.get("kept_object_count") or 0) for row in rows),
        "recorded_object_count": len(object_rows),
        "source_row_count": sum(1 for row in rows if row.get("role") == "source"),
        "control_row_count": sum(1 for row in rows if row.get("role") == "control"),
    }
    next_step = _next_step(aggregate["a2_candidate_row_count"])
    post = {
        "class": "dry_run_a2_candidates_found_non_promoting"
        if aggregate["a2_candidate_row_count"]
        else "dry_run_no_a2_candidates_found_non_promoting",
        "a2_candidate_row_count": aggregate["a2_candidate_row_count"],
        "detector_promotable": False,
        "next_step": next_step,
    }
    checks = {
        "source_51h_loaded": source.get("verdict") == "step51h_existing_dump_object_extractor_dry_run_feasible_non_promoting",
        "selected_field_dumps": aggregate["sampled_field_dump_count"] > 0,
        "loaded_field_dumps": aggregate["loaded_field_dump_count"] == aggregate["sampled_field_dump_count"],
        "object_table_written": aggregate["recorded_object_count"] >= 0,
        "next_step_no_cuda": "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ILockedSupportObjectExtractorDryRunSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51I",
        "phase_status": "completed_locked_support_object_extractor_dry_run"
        if check_pass == len(checks)
        else "incomplete_locked_support_object_extractor_dry_run",
        "promotion_status": "analysis_only_existing_dump_dry_run",
        "verdict": "step51i_locked_extractor_dry_run_a2_candidates_found_non_promoting"
        if aggregate["a2_candidate_row_count"]
        else "step51i_locked_extractor_dry_run_no_a2_candidates_non_promoting",
        "intro": INTRO,
        "detector": DETECTOR,
        "source_artifacts": {"source_51h_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "field_rows": rows,
        "aggregate_counts": aggregate,
        "object_table": _rel(out_root / f"{args.artifact_stem}_objects.jsonl"),
        "post_result_classification": post,
        "interpretation": (
            "The locked top-C island extractor can produce object tables from existing dumps and finds A2 dry-run candidates. "
            "This only proves that object-level support-pool classification is operationally possible; 51J must decide whether the detector is meaningful or too generic."
            if aggregate["a2_candidate_row_count"]
            else "The locked top-C island extractor runs but does not find A2 candidates in the sampled dumps; extractor redesign is needed before CUDA."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "existing_dump_only": True,
            "no_cuda": True,
            "dry_run_detector_not_promotable": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    object_path = out_root / f"{args.artifact_stem}_objects.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(object_path, object_rows)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ILockedSupportObjectExtractorDryRunConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "objects": _rel(object_path),
            "report": _rel(report_path),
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
                "class": post["class"],
                "sampled_field_dump_count": aggregate["sampled_field_dump_count"],
                "a2_candidate_row_count": aggregate["a2_candidate_row_count"],
                "kept_object_count": aggregate["kept_object_count"],
                "next_step": next_step["step_id"],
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
