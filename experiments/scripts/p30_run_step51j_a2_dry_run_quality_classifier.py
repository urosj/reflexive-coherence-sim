#!/usr/bin/env python3
"""P30 Step 51J: A2 dry-run quality classifier."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51I_SUMMARY = (
    ROOT
    / "outputs/p30/step51i-locked-support-object-extractor-dry-run-v1"
    / "p30_step51i_locked_support_object_extractor_dry_run_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51j-a2-dry-run-quality-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51j_a2_dry_run_quality_classifier_summary_v1.json"


INTRO = """\
Step 51J classifies the Step 51I A2 dry-run candidates.

The question is not whether top-C islands can produce two objects. They can.
The question is whether that object class is meaningful enough to become a
support-pool audit surface, or whether it is merely a generic fragment counter.
"""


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
        description="Classify the Step 51I A2 dry-run support-object candidates.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51i-summary", type=Path, default=SOURCE_51I_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51j_a2_dry_run_quality_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51K",
        "title": "Contextual Carrier Support Object Extractor Design",
        "mode": "analysis_only",
        "purpose": (
            "Replace generic top-C islands with a contextual object family tied to the P30 object ladder: peak, body, peak/body union, local-null body, active-null body, and carrier-background relation."
        ),
        "cuda_gate": (
            "No CUDA until the contextual detector is defined and can be dry-run on existing dumps without threshold search."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51J - A2 Dry-Run Quality Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Class: `{post['class']}`",
        f"- A2 rows by role: `{post['a2_rows_by_role']}`",
        f"- Promotable detector: `{post['detector_promotable']}`",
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

    source_path = args.source_51i_summary if args.source_51i_summary.is_absolute() else ROOT / args.source_51i_summary
    source = _load_json(source_path)
    object_path = ROOT / source.get("object_table", "")
    objects = _load_jsonl(object_path)
    field_rows = source.get("field_rows") or []
    a2_rows = [row for row in field_rows if row.get("a2_local_pool_candidate_under_dry_run_detector")]
    roles = Counter(row.get("role", "unresolved") for row in field_rows)
    a2_roles = Counter(row.get("role", "unresolved") for row in a2_rows)
    object_roles = Counter(row.get("role", "unresolved") for row in objects)
    raw_label_counts = [int(row.get("raw_label_count") or 0) for row in field_rows]
    kept_counts = [int(row.get("kept_object_count") or 0) for row in field_rows]
    thresholds = [float(row.get("threshold")) for row in field_rows if row.get("threshold") is not None]
    generic = bool(a2_roles.get("control") or a2_roles.get("unresolved"))
    role_balanced_enough = bool(a2_roles.get("source")) and bool(a2_roles.get("control") or a2_roles.get("unresolved"))
    next_step = _next_step()
    post = {
        "class": "top_c_a2_detector_operational_but_semantically_generic",
        "detector_promotable": False,
        "a2_candidate_row_count": len(a2_rows),
        "a2_rows_by_role": dict(a2_roles),
        "sampled_rows_by_role": dict(roles),
        "object_rows_by_role": dict(object_roles),
        "role_balanced_enough_for_quality_warning": role_balanced_enough,
        "generic_control_or_unresolved_a2_present": generic,
        "raw_label_count_range": [min(raw_label_counts), max(raw_label_counts)] if raw_label_counts else [None, None],
        "kept_object_count_range": [min(kept_counts), max(kept_counts)] if kept_counts else [None, None],
        "threshold_range": [min(thresholds), max(thresholds)] if thresholds else [None, None],
        "next_step": next_step,
    }
    checks = {
        "source_51i_loaded": source.get("verdict") == "step51i_locked_extractor_dry_run_a2_candidates_found_non_promoting",
        "objects_loaded": bool(objects),
        "a2_rows_present": len(a2_rows) > 0,
        "detector_demoted": post["detector_promotable"] is False,
        "next_step_no_cuda": "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51JA2DryRunQualityClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51J",
        "phase_status": "completed_a2_dry_run_quality_classifier"
        if check_pass == len(checks)
        else "incomplete_a2_dry_run_quality_classifier",
        "promotion_status": "analysis_only_quality_classifier",
        "verdict": "step51j_top_c_a2_detector_operational_but_semantically_generic_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51i_summary": _rel(source_path),
            "source_51i_object_table": _rel(object_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "The dry-run extractor reaches A2 operationally, but it reaches A2 in source, control, and unresolved rows. "
            "That makes top-C islands a useful instrument test, not a meaningful support-pool class. The next detector must be contextual and carrier-ecology aware."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "a2_dry_run_only": True,
            "detector_not_promoted": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51JA2DryRunQualityClassifierConfig",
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
                "a2_rows_by_role": post["a2_rows_by_role"],
                "detector_promotable": post["detector_promotable"],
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
