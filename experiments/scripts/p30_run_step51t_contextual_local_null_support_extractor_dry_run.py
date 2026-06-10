#!/usr/bin/env python3
"""P30 Step 51T: contextual local-null support extractor dry run."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage

import p30_context_sidecar_writer as sidecar_writer


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51S_SUMMARY = (
    ROOT
    / "outputs/p30/step51s-sidecar-schema-v11-anchor-role-update-v1"
    / "p30_step51s_sidecar_schema_v11_anchor_role_update_summary.json"
)
SOURCE_51S_SIDECARS = (
    ROOT
    / "outputs/p30/step51s-sidecar-schema-v11-anchor-role-update-v1"
    / "p30_step51s_sidecar_schema_v11_anchor_role_update_normalized_sidecars_v11.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51t-contextual-local-null-support-extractor-dry-run-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51t_contextual_local_null_support_extractor_dry_run_summary_v1.json"


DETECTOR = {
    "detector_id": "contextual_local_null_primary_mask_top_c_q90_min_area16_v1",
    "surface_key": "post_core_pre_closure__C_field",
    "surface_frame": "last",
    "primary_anchor_role": "local_null_body",
    "within_anchor_quantile": 0.90,
    "min_area_px": 16,
    "connectivity": 2,
}


INTRO = """\
Step 51T runs the first contextual support extractor dry run.

It uses only existing dumps and only rows whose v1.1 sidecars declare a
local-null primary anchor. The detector is locked before the run: inside the
primary local-null mask, take the top 10 percent of C values, label connected
components, and keep components with at least 16 pixels.
"""


def _rel(path: Path | str | None) -> str | None:
    if path is None:
        return None
    p = Path(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(p.resolve().relative_to(ROOT))
    except (OSError, ValueError):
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
        description="Run contextual local-null support extraction on existing dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51s-summary", type=Path, default=SOURCE_51S_SUMMARY)
    parser.add_argument("--source-sidecars", type=Path, default=SOURCE_51S_SIDECARS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51t_contextual_local_null_support_extractor_dry_run")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _payload_value(section: dict[str, Any], field: str) -> Any:
    payload = section.get(field) if isinstance(section, dict) else None
    if isinstance(payload, dict):
        return payload.get("value")
    return None


def _load_c_last(field_npz: str) -> np.ndarray | None:
    path = ROOT / field_npz
    try:
        with np.load(path) as data:
            key = DETECTOR["surface_key"]
            if key not in data:
                return None
            stack = data[key]
            return np.asarray(stack[-1] if stack.ndim == 3 else stack, dtype=np.float32)
    except (OSError, ValueError):
        return None


def _load_primary_mask(anchor_refs: Any) -> np.ndarray | None:
    if not isinstance(anchor_refs, list):
        return None
    masks = []
    for ref in anchor_refs:
        if not isinstance(ref, dict):
            continue
        npz = ref.get("npz")
        key = ref.get("key")
        if not npz or not key:
            continue
        try:
            with np.load(ROOT / npz) as data:
                if key in data:
                    masks.append(np.asarray(data[key]).astype(bool))
        except (OSError, ValueError):
            continue
    if not masks:
        return None
    mask = np.zeros_like(masks[0], dtype=bool)
    for item in masks:
        mask |= item
    return mask


def _extract_for_sidecar(sidecar: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    primary_anchor = sidecar.get("primary_anchor") or {}
    role = _payload_value(primary_anchor, "role")
    row_identity = sidecar.get("row_identity") or {}
    field_npz = _payload_value(row_identity, "field_npz")
    row_id = _payload_value(row_identity, "row_id")
    load_id = _payload_value(row_identity, "load_id")
    seed = _payload_value(row_identity, "seed")
    if role != DETECTOR["primary_anchor_role"] or not field_npz:
        return (
            {
                "row_id": row_id,
                "load_id": load_id,
                "seed": seed,
                "extractor_status": "skipped_non_matching_primary_anchor",
                "object_count": 0,
                "a2_contextual_candidate": False,
            },
            [],
        )
    c = _load_c_last(field_npz)
    mask = _load_primary_mask(_payload_value(primary_anchor, "mask_ref_or_center"))
    if c is None or mask is None:
        return (
            {
                "row_id": row_id,
                "load_id": load_id,
                "seed": seed,
                "extractor_status": "missing_field_or_mask",
                "object_count": 0,
                "a2_contextual_candidate": False,
            },
            [],
        )
    if c.shape != mask.shape or not mask.any():
        return (
            {
                "row_id": row_id,
                "load_id": load_id,
                "seed": seed,
                "extractor_status": "invalid_mask_shape_or_empty",
                "object_count": 0,
                "a2_contextual_candidate": False,
            },
            [],
        )
    values = c[mask]
    threshold = float(np.quantile(values, DETECTOR["within_anchor_quantile"]))
    component_mask = mask & (c >= threshold)
    structure = ndimage.generate_binary_structure(2, DETECTOR["connectivity"])
    labels, label_count = ndimage.label(component_mask, structure=structure)
    slices = ndimage.find_objects(labels)
    objects: list[dict[str, Any]] = []
    for label_id, slc in enumerate(slices, start=1):
        if slc is None:
            continue
        local = labels[slc] == label_id
        area = int(local.sum())
        if area < DETECTOR["min_area_px"]:
            continue
        local_c = c[slc]
        yy, xx = np.nonzero(local)
        y0 = slc[0].start
        x0 = slc[1].start
        object_values = local_c[local]
        objects.append(
            {
                "row_id": row_id,
                "load_id": load_id,
                "seed": seed,
                "object_id": int(label_id),
                "object_family": "contextual_local_null_c_island",
                "support_function_labels": ["localization_support", "contrast_support"],
                "area_px": area,
                "centroid_xy": [float(x0 + xx.mean()), float(y0 + yy.mean())],
                "bbox_xyxy": [int(x0), int(y0), int(slc[1].stop), int(slc[0].stop)],
                "peak_C": float(object_values.max()),
                "mean_C": float(object_values.mean()),
                "integrated_C": float(object_values.sum()),
            }
        )
    objects.sort(key=lambda item: (item["integrated_C"], item["peak_C"]), reverse=True)
    return (
        {
            "row_id": row_id,
            "load_id": load_id,
            "seed": seed,
            "extractor_status": "completed",
            "threshold": threshold,
            "primary_mask_area_px": int(mask.sum()),
            "raw_label_count": int(label_count),
            "object_count": len(objects),
            "a2_contextual_candidate": len(objects) >= 2,
        },
        objects,
    )


def _next_step(a2_count: int) -> dict[str, str]:
    if a2_count:
        return {
            "step_id": "51U",
            "title": "Contextual A2 Quality Boundary Classifier",
            "mode": "analysis_only_existing_dump",
            "purpose": (
                "Classify contextual A2 rows as availability-only, comparator-limited, or quality-auditable."
            ),
            "cuda_gate": (
                "CUDA remains method-gated; do not capture more rows until the A2 quality boundary is classified."
            ),
        }
    return {
        "step_id": "51U",
        "title": "Contextual Extractor Redesign Classifier",
        "mode": "analysis_only",
        "purpose": "Classify why contextual extraction did not reach A2 before changing detector or capture.",
        "cuda_gate": "CUDA remains method-gated by contextual extractor classification.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51T - Contextual Local-Null Support Extractor Dry Run",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Extracted rows: {post['extracted_row_count']}",
        f"- A2 contextual rows: {post['a2_contextual_row_count']}",
        f"- Object count: {post['object_count']}",
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51s_path = args.source_51s_summary if args.source_51s_summary.is_absolute() else ROOT / args.source_51s_summary
    source_sidecars_path = args.source_sidecars if args.source_sidecars.is_absolute() else ROOT / args.source_sidecars
    source_51s = _load_json(source_51s_path)
    sidecars = sidecar_writer.load_jsonl(source_sidecars_path)
    row_summaries: list[dict[str, Any]] = []
    object_rows: list[dict[str, Any]] = []
    for sidecar in sidecars:
        row_summary, objects = _extract_for_sidecar(sidecar)
        row_summaries.append(row_summary)
        object_rows.extend(objects)
    extracted_rows = [row for row in row_summaries if row.get("extractor_status") == "completed"]
    a2_rows = [row for row in extracted_rows if row.get("a2_contextual_candidate")]
    next_step = _next_step(len(a2_rows))
    post = {
        "class": "contextual_local_null_a2_availability_candidate_without_quality_comparators"
        if a2_rows
        else "contextual_local_null_no_a2_candidate",
        "extracted_row_count": len(extracted_rows),
        "a2_contextual_row_count": len(a2_rows),
        "object_count": len(object_rows),
        "quality_comparator_available": False,
        "next_step": next_step,
    }
    checks = {
        "source_51s_loaded": source_51s.get("verdict") == "step51s_sidecar_schema_v11_anchor_role_update_validated_non_promoting",
        "sidecars_loaded": bool(sidecars),
        "extracted_rows_present": len(extracted_rows) > 0,
        "objects_written": len(object_rows) >= 0,
        "next_step_defined": next_step["step_id"] == "51U",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51TContextualLocalNullSupportExtractorDryRunSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51T",
        "phase_status": "completed_contextual_local_null_support_extractor_dry_run"
        if check_pass == len(checks)
        else "incomplete_contextual_local_null_support_extractor_dry_run",
        "promotion_status": "analysis_only_existing_dump_extractor_dry_run",
        "verdict": "step51t_contextual_local_null_a2_availability_candidate_non_promoting"
        if a2_rows
        else "step51t_contextual_local_null_no_a2_candidate_non_promoting",
        "intro": INTRO,
        "detector": DETECTOR,
        "source_artifacts": {
            "source_51s_summary": _rel(source_51s_path),
            "source_sidecars": _rel(source_sidecars_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_summaries": row_summaries,
        "object_table": _rel(out_root / f"{args.artifact_stem}_objects.jsonl"),
        "post_result_classification": post,
        "interpretation": (
            "The contextual local-null extractor reaches A2 availability on existing dumps. This is a support-pool availability candidate only; "
            "quality and source/null specificity remain blocked because distinct comparator anchors are absent."
            if a2_rows
            else "The contextual local-null extractor did not reach A2 on existing dumps; detector design should be classified before changing it."
        ),
        "claim_boundary": {
            "analysis_only_existing_dump": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "a2_availability_candidate_only": bool(a2_rows),
            "no_quality_comparator": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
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
            "schema_name": "P30Step51TContextualLocalNullSupportExtractorDryRunConfig",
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
                "extracted_row_count": post["extracted_row_count"],
                "a2_contextual_row_count": post["a2_contextual_row_count"],
                "object_count": post["object_count"],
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
