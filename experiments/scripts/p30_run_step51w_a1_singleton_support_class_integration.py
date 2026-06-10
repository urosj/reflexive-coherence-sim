#!/usr/bin/env python3
"""P30 Step 51W: A1 singleton support class integration."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51V_SUMMARY = (
    ROOT
    / "outputs/p30/step51v-existing-dump-local-null-singleton-recurrence-audit-v1"
    / "p30_step51v_existing_dump_local_null_singleton_recurrence_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51w-a1-singleton-support-class-integration-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51w_a1_singleton_support_class_integration_summary_v1.json"


INTRO = """\
Step 51W integrates the Step 51V result as a reusable class.

The observed property is not A2 abundance support. It is recurrent A1
contextual local-null singleton support. This matters because repeated
singletons across a regime may be a more basic generative support class than
multiple support objects inside one row.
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
        description="Integrate recurrent A1 singleton support as a Step 51 reusable class.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51v-summary", type=Path, default=SOURCE_51V_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51w_a1_singleton_support_class_integration")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _singleton_stats(row_summaries: list[dict[str, Any]]) -> dict[str, Any]:
    completed = [row for row in row_summaries if row.get("status") == "completed"]
    thresholds = [float(row["threshold"]) for row in completed if row.get("threshold") is not None]
    return {
        "completed_row_count": len(completed),
        "singleton_row_count": sum(1 for row in completed if int(row.get("object_count") or 0) == 1),
        "a2_row_count": sum(1 for row in completed if bool(row.get("a2_candidate"))),
        "mean_threshold": mean(thresholds) if thresholds else None,
        "threshold_min": min(thresholds) if thresholds else None,
        "threshold_max": max(thresholds) if thresholds else None,
        "load_ids": [row.get("load_id") for row in completed],
    }


def _class_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "A1r",
            "class": "recurrent_singleton_support",
            "meaning": "A declared contextual anchor repeatedly forms one support object across a regime family.",
        },
        {
            "rung": "A1q",
            "class": "quality_bounded_singleton_support",
            "meaning": "The singleton recurs and is separated from comparator anchors or controls.",
        },
        {
            "rung": "A1w",
            "class": "withdrawal_resilient_singleton_support",
            "meaning": "The singleton recurs after support weakening or removal.",
        },
        {
            "rung": "A1g",
            "class": "singleton_support_generator_candidate",
            "meaning": "The regime regenerates the singleton support object across seeds/sources without explicit probe support.",
        },
        {
            "rung": "A2",
            "class": "local_support_pool_candidate",
            "meaning": "Multiple spatially distinct support objects appear in a row or declared local family.",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51X",
        "title": "Recurrent Singleton Support Quality Comparator Design",
        "mode": "analysis_only_design",
        "purpose": (
            "Define comparator anchors and quality gates for recurrent A1 singleton support before any new capture."
        ),
        "cuda_gate": (
            "CUDA can be used only for fixed-row comparator-anchor capture after the A1 quality design is declared."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51W - A1 Singleton Support Class Integration",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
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

    source_path = args.source_51v_summary if args.source_51v_summary.is_absolute() else ROOT / args.source_51v_summary
    source_51v = _load_json(source_path)
    stats = _singleton_stats(source_51v.get("row_summaries") or [])
    ladder = _class_ladder()
    next_step = _next_step()
    post = {
        "class": "recurrent_contextual_local_null_singleton_support",
        "a_rung": "A1r_recurrent_singleton_support",
        "generative_value": (
            "shifts abundance_support from many-objects-in-one-row toward recurrent support-object generation across a declared regime family"
        ),
        "not_claimed": [
            "A2 support pool",
            "native abundance",
            "naturalization",
            "identity",
            "learning",
        ],
        "next_step": next_step,
    }
    checks = {
        "source_51v_loaded": source_51v.get("verdict") == "step51v_existing_50ai_local_null_singleton_recurrent_non_promoting",
        "singleton_recurrence_present": stats["completed_row_count"] > 0 and stats["singleton_row_count"] == stats["completed_row_count"],
        "a2_absent": stats["a2_row_count"] == 0,
        "ladder_preserves_a1_and_a2_distinction": ladder[0]["rung"] == "A1r" and ladder[-1]["rung"] == "A2",
        "next_step_quality_not_search": next_step["mode"] == "analysis_only_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51WA1SingletonSupportClassIntegrationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51W",
        "phase_status": "completed_a1_singleton_support_class_integration"
        if check_pass == len(checks)
        else "incomplete_a1_singleton_support_class_integration",
        "promotion_status": "analysis_only_class_integration",
        "verdict": "step51w_recurrent_contextual_local_null_singleton_support_class_integrated_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51v_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "singleton_stats": stats,
        "class_ladder": ladder,
        "post_result_classification": post,
        "interpretation": (
            "Step 51 now has a reusable generative class: recurrent contextual local-null singleton support. "
            "This does not satisfy A2 abundance, but it gives a better next path than searching for many-object pools."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "a1_recurrent_singleton_support": True,
            "no_a2_support_pool_evidence": True,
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
            "schema_name": "P30Step51WA1SingletonSupportClassIntegrationConfig",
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
                "completed_row_count": stats["completed_row_count"],
                "singleton_row_count": stats["singleton_row_count"],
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
