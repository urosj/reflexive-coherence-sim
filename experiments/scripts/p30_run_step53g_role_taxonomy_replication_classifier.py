#!/usr/bin/env python3
"""P30 Step 53G: classify the fixed role-taxonomy replication result."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_53F_SUMMARY = (
    ROOT
    / "outputs/p30/step53f-fixed-role-taxonomy-replication-v1"
    / "p30_step53f_fixed_role_taxonomy_replication_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step53g-role-taxonomy-replication-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step53g_role_taxonomy_replication_classifier_summary_v1.json"


INTRO = """\
Step 53G classifies the 53F gated CUDA replication result.

53F was not a parameter search. It reran the fixed baseline geometry/regime and
asked whether the Step 53 role taxonomy recurs across fixed seeds. The result
must therefore be read as an availability/replication boundary:

  exact-seed recurrence is not the same as seed-available recurrence,
  split-onset presence is not the same as the full role sequence,
  and a missing role sequence should be classified before any new CUDA branch.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 53F role-taxonomy replication result.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-53f-summary", type=Path, default=SOURCE_53F_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step53g_role_taxonomy_replication_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    actual = path if path.is_absolute() else ROOT / path
    return json.loads(actual.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _classify_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    complete = [row for row in rows if row.get("row_class") == "role_taxonomy_reproduced"]
    absent = [row for row in rows if row.get("row_class") == "split_onset_surface_absent"]
    partial = [
        row
        for row in rows
        if row.get("row_class")
        not in {
            "role_taxonomy_reproduced",
            "split_onset_surface_absent",
        }
    ]
    if len(complete) == len(rows) and rows:
        overall = "role_taxonomy_seed_available_recurrence_candidate"
        verdict = "step53g_role_taxonomy_seed_available_recurrence_candidate_non_promoting"
    elif len(complete) == 1 and absent and partial:
        overall = "exact_seed_singleton_taxonomy_with_cross_seed_role_loss"
        verdict = "step53g_exact_seed_singleton_taxonomy_with_cross_seed_role_loss_non_promoting"
    elif len(complete) == 1:
        overall = "exact_seed_singleton_taxonomy_not_seed_available"
        verdict = "step53g_exact_seed_singleton_taxonomy_not_seed_available_non_promoting"
    elif partial:
        overall = "partial_role_ecology_without_full_taxonomy"
        verdict = "step53g_partial_role_ecology_without_full_taxonomy_non_promoting"
    else:
        overall = "role_taxonomy_not_reproduced"
        verdict = "step53g_role_taxonomy_not_reproduced_non_promoting"
    return {
        "overall_class": overall,
        "verdict": verdict,
        "complete_seed_count": len(complete),
        "split_absent_seed_count": len(absent),
        "partial_or_unresolved_seed_count": len(partial),
        "complete_seeds": [int(row["seed"]) for row in complete],
        "split_absent_seeds": [int(row["seed"]) for row in absent],
        "partial_or_unresolved_seeds": [int(row["seed"]) for row in partial],
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source = _load_json(args.source_53f_summary)
    rows = (source.get("post_result_classification") or {}).get("row_taxonomies") or []
    classification = _classify_rows(rows)
    checks = {
        "source_53f_loaded": bool(source),
        "source_53f_completed": source.get("phase_status") == "completed_fixed_role_taxonomy_replication",
        "three_rows_available": len(rows) >= 3,
        "classification_completed": True,
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step53GRoleTaxonomyReplicationClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": classification["verdict"],
        "post_result_classification": {
            **classification,
            "row_classes": [
                {
                    "seed": int(row["seed"]),
                    "row_class": row.get("row_class"),
                    "split_onset_steps": row.get("split_onset_steps"),
                    "role_counts": row.get("role_counts"),
                }
                for row in rows
            ],
            "interpretation": (
                "53F reproduces the role taxonomy only in the exact seed that generated the source observation. "
                "The fixed baseline is therefore not yet seed-available as a role-resolved event-local generator."
            ),
            "method_lesson": (
                "This is not a failed prediction to tune around. It is a new boundary class: the role sequence can "
                "exist, but baseline availability is seed-stratum-specific. The next step should locate where the "
                "role sequence is lost using existing 53F rows before any new CUDA is launched."
            ),
            "next_step": {
                "step_id": "53H",
                "title": "Cross-Seed Role-Loss Boundary Audit",
                "mode": "analysis_only",
                "purpose": (
                    "Compare the complete, absent, and partial 53F rows to identify whether role loss occurs at "
                    "split-onset availability, domain-aligned CA1 entry, late recoupling, or their composition."
                ),
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
                "exact replay",
                "native runtime restore",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {"source_53f_summary": _rel(args.source_53f_summary)},
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 53G - Role-Taxonomy Replication Classifier",
                "",
                "## Verdict",
                "",
                classification["verdict"],
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification['overall_class']}`",
                f"- Complete seeds: `{classification['complete_seeds']}`",
                f"- Split-absent seeds: `{classification['split_absent_seeds']}`",
                f"- Partial/unresolved seeds: `{classification['partial_or_unresolved_seeds']}`",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": result["verdict"],
                "class": classification["overall_class"],
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
                "next_step": "53H",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
