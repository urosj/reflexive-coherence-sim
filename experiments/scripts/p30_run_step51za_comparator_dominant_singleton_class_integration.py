#!/usr/bin/env python3
"""P30 Step 51ZA: comparator-dominant singleton class integration."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51Z_SUMMARY = (
    ROOT
    / "outputs/p30/step51z-a1-singleton-quality-comparator-offline-extraction-v1"
    / "p30_step51z_a1_singleton_quality_comparator_offline_extraction_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51za-comparator-dominant-singleton-class-integration-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51za_comparator_dominant_singleton_class_integration_summary_v1.json"


INTRO = """\
Step 51ZA integrates the Step 51Z observation as a class.

The observed recurrent local-null singleton is real, but it is not the
quality-dominant support object in the available comparator field. In every
audited 50AI row, a proposal-peak comparator is stronger under the locked
quality score. This means Step 51 should not promote the local-null singleton
as a quality-bounded support generator. It should classify the support ecology.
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


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Integrate comparator-dominant recurrent singleton support as a Step 51 class.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51z-summary", type=Path, default=SOURCE_51Z_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51za_comparator_dominant_singleton_class_integration")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZB",
        "title": "Role-Resolved Support Hierarchy Classifier",
        "mode": "analysis_only_existing_objects",
        "purpose": (
            "Use the 51Z object table to classify the support hierarchy by role instead of optimizing the local-null singleton."
        ),
        "cuda_gate": "No CUDA; classify existing object hierarchy first.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZA - Comparator-Dominant Singleton Class Integration",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        f"{post['next_step']['step_id']} - {post['next_step']['title']}",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51z_summary if args.source_51z_summary.is_absolute() else ROOT / args.source_51z_summary
    source = _load_json(source_path)
    rows = source.get("row_summaries") or []
    class_counts = Counter(row.get("row_quality_class") for row in rows)
    best_role_counts = Counter(row.get("best_comparator_role") for row in rows)
    best_key_counts = Counter(row.get("best_comparator_key") for row in rows)
    margins = [
        float(row["primary_minus_best_comparator"])
        for row in rows
        if row.get("primary_minus_best_comparator") is not None
    ]
    next_step = _next_step()
    post = {
        "class": "proposal_peak_dominant_over_recurrent_local_null_singleton_support",
        "a_rung": "A1q_comparator_dominant_singleton_family",
        "source_class": source.get("post_result_classification", {}).get("dominant_quality_class"),
        "row_quality_class_counts": dict(sorted(class_counts.items())),
        "best_comparator_role_counts": dict(sorted(best_role_counts.items())),
        "best_comparator_key_counts": dict(sorted(best_key_counts.items())),
        "primary_minus_best_comparator": {
            "min": min(margins) if margins else None,
            "max": max(margins) if margins else None,
            "mean": mean(margins) if margins else None,
        },
        "next_step": next_step,
        "not_claimed": [
            "quality-bounded local-null support generator",
            "native abundance",
            "naturalization",
        ],
    }
    checks = {
        "source_51z_loaded": source.get("verdict") == "step51z_a1_singleton_quality_comparator_offline_extraction_completed_non_promoting",
        "all_rows_comparator_dominant": bool(rows)
        and class_counts.get("comparator_dominant_singleton_family", 0) == len(rows),
        "proposal_peak_is_dominant_role": bool(rows) and best_role_counts.get("proposal_peak", 0) == len(rows),
        "margins_are_negative": bool(margins) and all(value < 0 for value in margins),
        "next_step_is_hierarchy_classification": next_step["mode"] == "analysis_only_existing_objects",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZAComparatorDominantSingletonClassIntegrationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZA",
        "phase_status": "completed_comparator_dominant_singleton_class_integration"
        if check_pass == len(checks)
        else "incomplete_comparator_dominant_singleton_class_integration",
        "promotion_status": "analysis_only_class_integration",
        "verdict": "step51za_proposal_peak_dominant_over_recurrent_local_null_singleton_support_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51z_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "Step 51ZA preserves the recurrent local-null singleton as a real observed support object, but demotes it as a quality-bounded generator candidate. "
            "The observed ecology is proposal-peak dominant with a recurrent local-null singleton as secondary context."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "class_integration_only": True,
            "local_null_singleton_recurrence_real": True,
            "local_null_quality_dominance_not_supported": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZAComparatorDominantSingletonClassIntegrationConfig",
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": post["class"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
