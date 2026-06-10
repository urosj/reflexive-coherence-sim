#!/usr/bin/env python3
"""P30 Step 51Z: A1 singleton quality comparator offline extraction."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np
from scipy import ndimage


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51Y_SUMMARY = (
    ROOT
    / "outputs/p30/step51y-a1-singleton-comparator-anchor-availability-audit-v1"
    / "p30_step51y_a1_singleton_comparator_anchor_availability_audit_summary.json"
)
SOURCE_51Y_CANDIDATES = (
    ROOT
    / "outputs/p30/step51y-a1-singleton-comparator-anchor-availability-audit-v1"
    / "p30_step51y_a1_singleton_comparator_anchor_availability_audit_candidate_comparators.jsonl"
)
SOURCE_50AI_MANIFEST = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51z-a1-singleton-quality-comparator-offline-extraction-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51z_a1_singleton_quality_comparator_offline_extraction_summary_v1.json"


DETECTOR = {
    "detector_id": "contextual_anchor_top_c_q90_min_area16_v1",
    "surface_key": "post_core_pre_closure__C_field",
    "surface_frame": "last",
    "within_anchor_quantile": 0.90,
    "min_area_px": 16,
    "connectivity": 2,
}


INTRO = """\
Step 51Z applies the Step 51X quality-comparator design to existing 50AI dumps.

It uses one locked contextual detector for the primary local-null anchor and
the source-mask comparator anchors identified in Step 51Y. The purpose is not
to make the primary pass. The purpose is to classify what kind of recurrent
A1 singleton support we actually have.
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


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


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
        description="Extract primary/comparator A1 singleton quality from existing 50AI dumps.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51y-summary", type=Path, default=SOURCE_51Y_SUMMARY)
    parser.add_argument("--source-51y-candidates", type=Path, default=SOURCE_51Y_CANDIDATES)
    parser.add_argument("--source-50ai-manifest", type=Path, default=SOURCE_50AI_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51z_a1_singleton_quality_comparator_offline_extraction")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--near-margin", type=float, default=0.02)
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


def _load_masks(source_masks: str, cache: dict[str, dict[str, np.ndarray]]) -> dict[str, np.ndarray]:
    if source_masks not in cache:
        with np.load(ROOT / source_masks) as data:
            cache[source_masks] = {key: np.asarray(data[key]).astype(bool) for key in data.files}
    return cache[source_masks]


def _extract_anchor(
    *,
    c: np.ndarray | None,
    mask: np.ndarray | None,
    row_id: str | None,
    load_id: str | None,
    anchor_role: str,
    anchor_key: str | None,
) -> dict[str, Any]:
    base = {
        "row_id": row_id,
        "load_id": load_id,
        "anchor_role": anchor_role,
        "anchor_key": anchor_key,
    }
    if c is None or mask is None:
        return {
            **base,
            "status": "missing_field_or_mask",
            "object_count": 0,
            "top_object": None,
            "quality_score": None,
        }
    values = c[mask]
    if values.size == 0:
        return {
            **base,
            "status": "empty_anchor",
            "object_count": 0,
            "top_object": None,
            "quality_score": None,
        }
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
        obj_values = c[slc][local]
        integrated_c = float(obj_values.sum())
        mean_c = float(obj_values.mean())
        peak_c = float(obj_values.max())
        objects.append(
            {
                "object_id": int(label_id),
                "area_px": area,
                "centroid_xy": [float(x0 + xx.mean()), float(y0 + yy.mean())],
                "bbox_xyxy": [int(x0), int(y0), int(slc[1].stop), int(slc[0].stop)],
                "peak_C": peak_c,
                "mean_C": mean_c,
                "integrated_C": integrated_c,
                "integrated_C_per_anchor_px": integrated_c / float(mask.sum()),
            }
        )
    objects.sort(key=lambda item: (item["mean_C"], item["peak_C"], item["integrated_C"]), reverse=True)
    top = objects[0] if objects else None
    return {
        **base,
        "status": "completed",
        "threshold": threshold,
        "anchor_area_px": int(mask.sum()),
        "raw_label_count": int(label_count),
        "object_count": len(objects),
        "object_count_class": "singleton" if len(objects) == 1 else ("absent" if len(objects) == 0 else "pool"),
        "top_object": top,
        "quality_score": top["mean_C"] if top else None,
    }


def _row_class(primary: dict[str, Any], comparators: list[dict[str, Any]], near_margin: float) -> dict[str, Any]:
    valid_comparators = [item for item in comparators if item.get("quality_score") is not None]
    primary_score = primary.get("quality_score")
    if primary_score is None:
        return {
            "row_quality_class": "primary_absent_or_unextractable",
            "primary_quality_score": None,
            "best_comparator_quality_score": None,
            "primary_minus_best_comparator": None,
            "best_comparator_role": None,
            "best_comparator_key": None,
        }
    if not valid_comparators:
        return {
            "row_quality_class": "primary_singleton_no_comparator_object",
            "primary_quality_score": primary_score,
            "best_comparator_quality_score": None,
            "primary_minus_best_comparator": None,
            "best_comparator_role": None,
            "best_comparator_key": None,
        }
    best = max(valid_comparators, key=lambda item: item["quality_score"])
    margin = float(primary_score - best["quality_score"])
    if margin >= near_margin:
        row_quality_class = "primary_quality_separated_singleton_support"
    elif margin <= -near_margin:
        row_quality_class = "comparator_dominant_singleton_family"
    else:
        row_quality_class = "comparator_equivalent_singleton_family"
    return {
        "row_quality_class": row_quality_class,
        "primary_quality_score": primary_score,
        "best_comparator_quality_score": best["quality_score"],
        "primary_minus_best_comparator": margin,
        "best_comparator_role": best.get("anchor_role"),
        "best_comparator_key": best.get("anchor_key"),
    }


def _next_step(class_counts: Counter[str]) -> dict[str, str]:
    if class_counts.get("primary_quality_separated_singleton_support"):
        title = "A1 Quality-Separated Singleton Support Classifier"
    elif class_counts.get("comparator_equivalent_singleton_family"):
        title = "A1 Comparator-Equivalent Singleton Support Classifier"
    else:
        title = "A1 Comparator-Dominant Singleton Support Classifier"
    return {
        "step_id": "51ZA",
        "title": title,
        "mode": "analysis_only_class_integration",
        "purpose": "Integrate the observed primary/comparator relation as the next reusable A1 quality class.",
        "cuda_gate": "No CUDA until the class integration identifies a fixed evidence object that cannot be audited from existing dumps.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51Z - A1 Singleton Quality Comparator Offline Extraction",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Distribution",
        "",
    ]
    for key, value in post["row_quality_class_counts"].items():
        lines.append(f"- {key}: {value}")
    lines.extend(
        [
            "",
            "## Dominant Class",
            "",
            f"`{post['dominant_quality_class']}`",
            "",
            "## Next",
            "",
            f"{post['next_step']['step_id']} - {post['next_step']['title']}",
            "",
            summary["interpretation"],
            "",
        ]
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51y_path = args.source_51y_summary if args.source_51y_summary.is_absolute() else ROOT / args.source_51y_summary
    source_51y_candidates_path = (
        args.source_51y_candidates if args.source_51y_candidates.is_absolute() else ROOT / args.source_51y_candidates
    )
    source_50ai_path = args.source_50ai_manifest if args.source_50ai_manifest.is_absolute() else ROOT / args.source_50ai_manifest
    source_51y = _load_json(source_51y_path)
    candidate_rows = [
        row for row in _load_jsonl(source_51y_candidates_path) if row.get("status") == "available"
    ]
    manifest = _load_json(source_50ai_path)
    runs_by_row = {
        run.get("row_id"): run
        for run in manifest.get("runs", [])
        if run.get("status") == "pass" and run.get("row_id")
    }
    candidates_by_row: dict[str, list[dict[str, Any]]] = {}
    for row in candidate_rows:
        candidates_by_row.setdefault(row["row_id"], []).append(row)

    c_cache: dict[str, np.ndarray] = {}
    mask_cache: dict[str, dict[str, np.ndarray]] = {}
    object_rows: list[dict[str, Any]] = []
    row_summaries: list[dict[str, Any]] = []
    for row_id, run in sorted(runs_by_row.items()):
        c = _load_c_last(run.get("field_dump"), c_cache) if run.get("field_dump") else None
        masks = _load_masks(run["source_masks_npz"], mask_cache) if run.get("source_masks_npz") else {}
        primary_key = run.get("loaded_mask_key")
        primary = _extract_anchor(
            c=c,
            mask=masks.get(primary_key or ""),
            row_id=row_id,
            load_id=run.get("load_id"),
            anchor_role="primary_local_null_body",
            anchor_key=primary_key,
        )
        comparators: list[dict[str, Any]] = []
        for candidate in candidates_by_row.get(row_id, []):
            extracted = _extract_anchor(
                c=c,
                mask=masks.get(candidate["comparator_key"]),
                row_id=row_id,
                load_id=run.get("load_id"),
                anchor_role=candidate["comparator_role"],
                anchor_key=candidate["comparator_key"],
            )
            comparators.append(extracted)
        object_rows.append(primary)
        object_rows.extend(comparators)
        relation = _row_class(primary, comparators, args.near_margin)
        row_summaries.append(
            {
                "row_id": row_id,
                "load_id": run.get("load_id"),
                "seed": run.get("seed"),
                "primary_object_count": primary.get("object_count"),
                "primary_object_count_class": primary.get("object_count_class"),
                "comparator_count": len(comparators),
                "comparator_singleton_count": sum(1 for item in comparators if item.get("object_count_class") == "singleton"),
                "comparator_pool_count": sum(1 for item in comparators if item.get("object_count_class") == "pool"),
                **relation,
            }
        )

    class_counts = Counter(row["row_quality_class"] for row in row_summaries)
    dominant_quality_class = class_counts.most_common(1)[0][0] if class_counts else "none"
    next_step = _next_step(class_counts)
    post = {
        "class": "a1_singleton_quality_comparator_offline_extraction_completed",
        "dominant_quality_class": dominant_quality_class,
        "row_quality_class_counts": dict(sorted(class_counts.items())),
        "runs_audited": len(row_summaries),
        "primary_singleton_rows": sum(1 for row in row_summaries if row.get("primary_object_count_class") == "singleton"),
        "next_step": next_step,
        "not_claimed": [
            "A1q class integration",
            "native abundance",
            "naturalization",
        ],
    }
    checks = {
        "source_51y_loaded": source_51y.get("verdict") == "step51y_source_mask_comparator_anchors_available_for_offline_a1_quality_audit_non_promoting",
        "runs_loaded": len(row_summaries) > 0,
        "primary_rows_extractable": post["primary_singleton_rows"] == len(row_summaries),
        "comparators_extractable": all(row.get("comparator_count", 0) > 0 for row in row_summaries),
        "quality_distribution_classified": bool(class_counts),
        "next_step_is_class_integration_not_cuda_search": next_step["mode"] == "analysis_only_class_integration",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZA1SingletonQualityComparatorOfflineExtractionSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51Z",
        "phase_status": "completed_a1_singleton_quality_comparator_offline_extraction"
        if check_pass == len(checks)
        else "incomplete_a1_singleton_quality_comparator_offline_extraction",
        "promotion_status": "analysis_only_existing_dump_extraction",
        "verdict": "step51z_a1_singleton_quality_comparator_offline_extraction_completed_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51y_summary": _rel(source_51y_path),
            "source_51y_candidates": _rel(source_51y_candidates_path),
            "source_50ai_manifest": _rel(source_50ai_path),
        },
        "detector": DETECTOR,
        "near_margin": args.near_margin,
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_summaries": row_summaries,
        "post_result_classification": post,
        "interpretation": (
            "Step 51Z converts recurrent singleton support into a comparable relation. "
            f"The dominant observed relation is {dominant_quality_class}; this should be integrated as a class before any new run."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "existing_dump_extraction_only": True,
            "quality_class_not_integrated_yet": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    object_rows_path = out_root / f"{args.artifact_stem}_objects.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(object_rows_path, object_rows)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZA1SingletonQualityComparatorOfflineExtractionConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "objects": _rel(object_rows_path),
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "dominant_quality_class": dominant_quality_class,
                "row_quality_class_counts": post["row_quality_class_counts"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
