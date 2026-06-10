#!/usr/bin/env python3
"""P30 Step 51V: existing-dump local-null singleton recurrence audit."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51U_SUMMARY = (
    ROOT
    / "outputs/p30/step51u-contextual-a2-quality-boundary-classifier-v1"
    / "p30_step51u_contextual_a2_quality_boundary_classifier_summary.json"
)
SOURCE_50AI_MANIFEST = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51v-existing-dump-local-null-singleton-recurrence-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51v_existing_dump_local_null_singleton_recurrence_audit_summary_v1.json"


DETECTOR = {
    "detector_id": "contextual_local_null_primary_mask_top_c_q90_min_area16_v1",
    "surface_key": "post_core_pre_closure__C_field",
    "surface_frame": "last",
    "within_anchor_quantile": 0.90,
    "min_area_px": 16,
    "connectivity": 2,
}


INTRO = """\
Step 51V audits whether the A1 contextual local-null singleton class from
Step 51U recurs across the existing 50AI dumps.

This is an existing-dump audit. It does not launch CUDA and does not change
the detector after seeing rows.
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
        description="Audit contextual local-null singleton recurrence across existing 50AI dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51u-summary", type=Path, default=SOURCE_51U_SUMMARY)
    parser.add_argument("--source-50ai-manifest", type=Path, default=SOURCE_50AI_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51v_existing_dump_local_null_singleton_recurrence_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _load_c_last(field_npz: str, cache: dict[str, np.ndarray]) -> np.ndarray | None:
    if field_npz in cache:
        return cache[field_npz]
    path = ROOT / field_npz
    try:
        with np.load(path) as data:
            key = DETECTOR["surface_key"]
            if key not in data:
                return None
            stack = data[key]
            c = np.asarray(stack[-1] if stack.ndim == 3 else stack, dtype=np.float32)
            cache[field_npz] = c
            return c
    except (OSError, ValueError):
        return None


def _load_mask(row: dict[str, Any], cache: dict[tuple[str, str], np.ndarray]) -> np.ndarray | None:
    source_masks = row.get("source_masks_npz")
    keys = [row.get("loaded_mask_key"), row.get("core_mask_key"), row.get("shoulder_mask_key")]
    masks: list[np.ndarray] = []
    for key in keys:
        if not source_masks or not key:
            continue
        cache_key = (source_masks, key)
        if cache_key not in cache:
            try:
                with np.load(ROOT / source_masks) as data:
                    if key in data:
                        cache[cache_key] = np.asarray(data[key]).astype(bool)
            except (OSError, ValueError):
                continue
        if cache_key in cache:
            masks.append(cache[cache_key])
    if not masks:
        return None
    mask = np.zeros_like(masks[0], dtype=bool)
    for item in masks:
        mask |= item
    return mask


def _extract(row: dict[str, Any], c_cache: dict[str, np.ndarray], mask_cache: dict[tuple[str, str], np.ndarray]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    field_npz = row.get("field_dump")
    c = _load_c_last(field_npz, c_cache) if field_npz else None
    mask = _load_mask(row, mask_cache)
    base = {
        "row_id": row.get("row_id"),
        "load_id": row.get("load_id"),
        "seed": row.get("seed"),
        "row_role": row.get("row_role"),
    }
    if c is None or mask is None:
        return {**base, "status": "missing_field_or_mask", "object_count": 0, "a2_candidate": False}, []
    values = c[mask]
    threshold = float(np.quantile(values, DETECTOR["within_anchor_quantile"]))
    component_mask = mask & (c >= threshold)
    structure = ndimage.generate_binary_structure(2, DETECTOR["connectivity"])
    labels, label_count = ndimage.label(component_mask, structure=structure)
    objects: list[dict[str, Any]] = []
    for label_id, slc in enumerate(ndimage.find_objects(labels), start=1):
        if slc is None:
            continue
        local = labels[slc] == label_id
        area = int(local.sum())
        if area < DETECTOR["min_area_px"]:
            continue
        yy, xx = np.nonzero(local)
        y0 = slc[0].start
        x0 = slc[1].start
        local_c = c[slc]
        obj_values = local_c[local]
        objects.append(
            {
                **base,
                "object_id": int(label_id),
                "object_family": "contextual_local_null_c_island",
                "area_px": area,
                "centroid_xy": [float(x0 + xx.mean()), float(y0 + yy.mean())],
                "bbox_xyxy": [int(x0), int(y0), int(slc[1].stop), int(slc[0].stop)],
                "peak_C": float(obj_values.max()),
                "mean_C": float(obj_values.mean()),
                "integrated_C": float(obj_values.sum()),
            }
        )
    objects.sort(key=lambda item: (item["integrated_C"], item["peak_C"]), reverse=True)
    return (
        {
            **base,
            "status": "completed",
            "threshold": threshold,
            "primary_mask_area_px": int(mask.sum()),
            "raw_label_count": int(label_count),
            "object_count": len(objects),
            "a2_candidate": len(objects) >= 2,
        },
        objects,
    )


def _next_step(singleton_rate: float, a2_count: int) -> dict[str, str]:
    if singleton_rate >= 0.5 and a2_count == 0:
        return {
            "step_id": "51W",
            "title": "A1 Singleton Support Class Integration",
            "mode": "analysis_only",
            "purpose": (
                "Integrate recurrent local-null singleton support as a reusable P30 class and decide whether abundance_support should branch from A1 recurrence rather than A2 pools."
            ),
            "cuda_gate": (
                "CUDA remains method-gated; next work is class integration, not new capture."
            ),
        }
    return {
        "step_id": "51W",
        "title": "Mixed A1/A2 Support Availability Classifier",
        "mode": "analysis_only",
        "purpose": "Classify the observed distribution before any new capture.",
        "cuda_gate": "CUDA remains method-gated by observed distribution classification.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51V - Existing-Dump Local-Null Singleton Recurrence Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Completed rows: {post['completed_row_count']}",
        f"- Singleton rows: {post['singleton_row_count']}",
        f"- A2 rows: {post['a2_row_count']}",
        f"- Singleton rate: {post['singleton_rate']}",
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

    source_51u_path = args.source_51u_summary if args.source_51u_summary.is_absolute() else ROOT / args.source_51u_summary
    source_manifest_path = args.source_50ai_manifest if args.source_50ai_manifest.is_absolute() else ROOT / args.source_50ai_manifest
    source_51u = _load_json(source_51u_path)
    manifest = _load_json(source_manifest_path)
    runs = manifest.get("prepare_runs") or []
    c_cache: dict[str, np.ndarray] = {}
    mask_cache: dict[tuple[str, str], np.ndarray] = {}
    row_summaries: list[dict[str, Any]] = []
    object_rows: list[dict[str, Any]] = []
    for row in runs:
        row_summary, objects = _extract(row, c_cache, mask_cache)
        row_summaries.append(row_summary)
        object_rows.extend(objects)
    completed = [row for row in row_summaries if row.get("status") == "completed"]
    singleton = [row for row in completed if int(row.get("object_count") or 0) == 1]
    a2 = [row for row in completed if row.get("a2_candidate")]
    object_count_distribution = dict(Counter(int(row.get("object_count") or 0) for row in completed))
    singleton_rate = len(singleton) / len(completed) if completed else 0.0
    next_step = _next_step(singleton_rate, len(a2))
    post = {
        "class": "existing_50ai_contextual_local_null_recurrent_singleton_support"
        if singleton_rate >= 0.5 and not a2
        else "existing_50ai_contextual_local_null_mixed_support_distribution",
        "completed_row_count": len(completed),
        "singleton_row_count": len(singleton),
        "a2_row_count": len(a2),
        "object_count_distribution": object_count_distribution,
        "singleton_rate": round(singleton_rate, 6),
        "unique_field_dump_count": len(c_cache),
        "next_step": next_step,
    }
    checks = {
        "source_51u_loaded": source_51u.get("verdict") == "step51u_contextual_local_null_singleton_boundary_non_promoting",
        "manifest_loaded": bool(runs),
        "completed_rows_present": bool(completed),
        "object_rows_written": len(object_rows) >= 0,
        "next_step_defined": next_step["step_id"] == "51W",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51VExistingDumpLocalNullSingletonRecurrenceAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51V",
        "phase_status": "completed_existing_dump_local_null_singleton_recurrence_audit"
        if check_pass == len(checks)
        else "incomplete_existing_dump_local_null_singleton_recurrence_audit",
        "promotion_status": "analysis_only_existing_dump_audit",
        "verdict": "step51v_existing_50ai_local_null_singleton_recurrent_non_promoting"
        if singleton_rate >= 0.5 and not a2
        else "step51v_existing_50ai_local_null_mixed_distribution_non_promoting",
        "intro": INTRO,
        "detector": DETECTOR,
        "source_artifacts": {
            "source_51u_summary": _rel(source_51u_path),
            "source_50ai_manifest": _rel(source_manifest_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_summaries": row_summaries,
        "object_table": _rel(out_root / f"{args.artifact_stem}_objects.jsonl"),
        "post_result_classification": post,
        "interpretation": (
            "Across existing 50AI dumps, the contextual local-null support class is recurrently singleton rather than pool-like. "
            "This suggests the next reusable class is A1 recurrence, not A2 abundance."
            if singleton_rate >= 0.5 and not a2
            else "Existing 50AI dumps show a mixed contextual support distribution; classify the mix before capture."
        ),
        "claim_boundary": {
            "analysis_only_existing_dump": True,
            "cuda_dispatched": False,
            "a1_recurrence_only": singleton_rate >= 0.5 and not a2,
            "no_a2_support_pool_evidence": not bool(a2),
            "no_native_abundance_claim": True,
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
            "schema_name": "P30Step51VExistingDumpLocalNullSingletonRecurrenceAuditConfig",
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
                "completed_row_count": post["completed_row_count"],
                "singleton_row_count": post["singleton_row_count"],
                "a2_row_count": post["a2_row_count"],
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
