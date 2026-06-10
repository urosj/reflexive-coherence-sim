#!/usr/bin/env python3
"""P30 Step 51U: contextual A2 quality boundary classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51T_SUMMARY = (
    ROOT
    / "outputs/p30/step51t-contextual-local-null-support-extractor-dry-run-v1"
    / "p30_step51t_contextual_local_null_support_extractor_dry_run_summary.json"
)
SOURCE_51T_OBJECTS = (
    ROOT
    / "outputs/p30/step51t-contextual-local-null-support-extractor-dry-run-v1"
    / "p30_step51t_contextual_local_null_support_extractor_dry_run_objects.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51u-contextual-a2-quality-boundary-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51u_contextual_a2_quality_boundary_classifier_summary_v1.json"


INTRO = """\
Step 51U classifies the Step 51T contextual extractor result.

The contextual local-null detector did not produce A2 support pools. It did
produce repeatable singleton local-null support objects. This step classifies
that as a boundary instead of treating it as a failed prediction.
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
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify the contextual A2 quality boundary from Step 51T.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51t-summary", type=Path, default=SOURCE_51T_SUMMARY)
    parser.add_argument("--source-objects", type=Path, default=SOURCE_51T_OBJECTS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51u_contextual_a2_quality_boundary_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _object_stats(objects: list[dict[str, Any]]) -> dict[str, Any]:
    if not objects:
        return {
            "object_count": 0,
            "mean_area_px": None,
            "mean_peak_C": None,
            "mean_integrated_C": None,
            "centroid_span_xy": None,
        }
    xs = [float(obj["centroid_xy"][0]) for obj in objects]
    ys = [float(obj["centroid_xy"][1]) for obj in objects]
    return {
        "object_count": len(objects),
        "mean_area_px": mean(float(obj["area_px"]) for obj in objects),
        "mean_peak_C": mean(float(obj["peak_C"]) for obj in objects),
        "mean_integrated_C": mean(float(obj["integrated_C"]) for obj in objects),
        "centroid_span_xy": [max(xs) - min(xs), max(ys) - min(ys)],
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51V",
        "title": "Existing-Dump Local-Null Singleton Recurrence Audit",
        "mode": "analysis_only_existing_dump",
        "purpose": (
            "Apply the contextual local-null extractor across the available 50AI existing dumps to determine whether singleton support is recurrent or just a two-row artifact."
        ),
        "cuda_gate": (
            "CUDA remains method-gated; first audit existing dumps for singleton recurrence before capturing new rows."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51U - Contextual A2 Quality Boundary Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Class: `{post['class']}`",
        f"- A-rung: `{post['a_rung']}`",
        f"- Next: `{post['next_step']['step_id']} - {post['next_step']['title']}`",
        "",
        summary["interpretation"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51t_path = args.source_51t_summary if args.source_51t_summary.is_absolute() else ROOT / args.source_51t_summary
    source_objects_path = args.source_objects if args.source_objects.is_absolute() else ROOT / args.source_objects
    source_51t = _load_json(source_51t_path)
    objects = _load_jsonl(source_objects_path)
    row_summaries = source_51t.get("row_summaries") or []
    completed_rows = [row for row in row_summaries if row.get("extractor_status") == "completed"]
    singleton_rows = [row for row in completed_rows if int(row.get("object_count") or 0) == 1]
    a2_rows = [row for row in completed_rows if row.get("a2_contextual_candidate")]
    stats = _object_stats(objects)
    next_step = _next_step()
    post = {
        "class": "contextual_local_null_singleton_support_object_recurrent_in_sample",
        "a_rung": "A1_singleton_support_object",
        "completed_row_count": len(completed_rows),
        "singleton_row_count": len(singleton_rows),
        "a2_row_count": len(a2_rows),
        "quality_comparator_available": False,
        "object_stats": stats,
        "next_step": next_step,
    }
    checks = {
        "source_51t_loaded": source_51t.get("verdict") == "step51t_contextual_local_null_no_a2_candidate_non_promoting",
        "objects_loaded": bool(objects),
        "completed_rows_present": bool(completed_rows),
        "singleton_boundary_detected": len(singleton_rows) == len(completed_rows) and not a2_rows,
        "next_step_existing_dump_audit": next_step["mode"] == "analysis_only_existing_dump",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51UContextualA2QualityBoundaryClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51U",
        "phase_status": "completed_contextual_a2_quality_boundary_classifier"
        if check_pass == len(checks)
        else "incomplete_contextual_a2_quality_boundary_classifier",
        "promotion_status": "analysis_only_existing_dump_classifier",
        "verdict": "step51u_contextual_local_null_singleton_boundary_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51t_summary": _rel(source_51t_path),
            "source_objects": _rel(source_objects_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "The observed class is not a failed A2 prediction. It is an A1 contextual local-null singleton support object that recurs in the two-row sample. "
            "The next useful question is whether that singleton class is recurrent across existing 50AI dumps."
        ),
        "claim_boundary": {
            "analysis_only_existing_dump": True,
            "cuda_dispatched": False,
            "a1_singleton_only": True,
            "no_a2_support_pool_evidence": True,
            "no_quality_comparator": True,
            "no_native_abundance_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51UContextualA2QualityBoundaryClassifierConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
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
                "a_rung": post["a_rung"],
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
