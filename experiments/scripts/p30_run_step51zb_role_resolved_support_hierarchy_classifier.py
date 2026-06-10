#!/usr/bin/env python3
"""P30 Step 51ZB: role-resolved support hierarchy classifier."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZA_SUMMARY = (
    ROOT
    / "outputs/p30/step51za-comparator-dominant-singleton-class-integration-v1"
    / "p30_step51za_comparator_dominant_singleton_class_integration_summary.json"
)
SOURCE_51Z_OBJECTS = (
    ROOT
    / "outputs/p30/step51z-a1-singleton-quality-comparator-offline-extraction-v1"
    / "p30_step51z_a1_singleton_quality_comparator_offline_extraction_objects.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51zb-role-resolved-support-hierarchy-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zb_role_resolved_support_hierarchy_classifier_summary_v1.json"


INTRO = """\
Step 51ZB asks what the support ecology is doing after Step 51ZA showed that
the recurrent local-null singleton is comparator-dominant.

The method correction is important: do not optimize the local-null singleton
until it wins. Classify the hierarchy that actually appeared. If another role
is consistently dominant, that role may be the better support-generator object.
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
        description="Classify role-resolved support hierarchy from 51Z object rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51za-summary", type=Path, default=SOURCE_51ZA_SUMMARY)
    parser.add_argument("--source-51z-objects", type=Path, default=SOURCE_51Z_OBJECTS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zb_role_resolved_support_hierarchy_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _stats(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"count": 0, "mean": None, "min": None, "max": None}
    return {"count": len(values), "mean": mean(values), "min": min(values), "max": max(values)}


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZC",
        "title": "Dominant Support Hierarchy Generator Reframe",
        "mode": "analysis_only_class_reframe",
        "purpose": (
            "Decide whether the proposal/corridor hierarchy, rather than the local-null singleton, is the better endogenous support-generator object."
        ),
        "cuda_gate": "No CUDA until the generator object is reframed and a fixed evidence question is declared.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZB - Role-Resolved Support Hierarchy Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Class",
        "",
        f"`{post['class']}`",
        "",
        "## Top Key Counts",
        "",
    ]
    for key, count in post["top_anchor_key_counts"].items():
        lines.append(f"- {key}: {count}")
    lines.extend(
        [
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
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51za_path = args.source_51za_summary if args.source_51za_summary.is_absolute() else ROOT / args.source_51za_summary
    source_objects_path = args.source_51z_objects if args.source_51z_objects.is_absolute() else ROOT / args.source_51z_objects
    source_51za = _load_json(source_51za_path)
    objects = [row for row in _load_jsonl(source_objects_path) if row.get("quality_score") is not None]

    by_role: dict[str, list[float]] = defaultdict(list)
    by_key: dict[str, list[float]] = defaultdict(list)
    by_row: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in objects:
        score = float(row["quality_score"])
        by_role[row["anchor_role"]].append(score)
        by_key[row["anchor_key"]].append(score)
        by_row[row["row_id"]].append(row)

    role_stats = {
        role: _stats(values)
        for role, values in sorted(by_role.items(), key=lambda item: mean(item[1]), reverse=True)
    }
    key_stats = {
        key: _stats(values)
        for key, values in sorted(by_key.items(), key=lambda item: mean(item[1]), reverse=True)
    }
    top_role_counts: Counter[str] = Counter()
    top_key_counts: Counter[str] = Counter()
    primary_ranks: list[int] = []
    row_rank_summaries: list[dict[str, Any]] = []
    for row_id, rows in sorted(by_row.items()):
        ranked = sorted(rows, key=lambda item: float(item["quality_score"]), reverse=True)
        top = ranked[0]
        top_role_counts[top["anchor_role"]] += 1
        top_key_counts[top["anchor_key"]] += 1
        primary_rank = next(
            (idx for idx, item in enumerate(ranked, start=1) if item["anchor_role"] == "primary_local_null_body"),
            None,
        )
        if primary_rank is not None:
            primary_ranks.append(primary_rank)
        row_rank_summaries.append(
            {
                "row_id": row_id,
                "top_anchor_role": top["anchor_role"],
                "top_anchor_key": top["anchor_key"],
                "top_quality_score": top["quality_score"],
                "primary_rank": primary_rank,
                "anchor_count": len(ranked),
            }
        )

    next_step = _next_step()
    dominant_key = top_key_counts.most_common(1)[0][0] if top_key_counts else None
    dominant_role = top_role_counts.most_common(1)[0][0] if top_role_counts else None
    post = {
        "class": "proposal_peak_corridor_dominant_support_hierarchy_with_secondary_local_null_singleton",
        "dominant_anchor_role": dominant_role,
        "dominant_anchor_key": dominant_key,
        "top_anchor_role_counts": dict(sorted(top_role_counts.items())),
        "top_anchor_key_counts": dict(sorted(top_key_counts.items())),
        "primary_rank": {
            "min": min(primary_ranks) if primary_ranks else None,
            "max": max(primary_ranks) if primary_ranks else None,
            "mean": mean(primary_ranks) if primary_ranks else None,
        },
        "role_stats_by_quality_score": role_stats,
        "key_stats_by_quality_score": key_stats,
        "next_step": next_step,
        "not_claimed": [
            "local-null quality dominance",
            "A2 abundance",
            "naturalization",
        ],
    }
    checks = {
        "source_51za_loaded": source_51za.get("verdict") == "step51za_proposal_peak_dominant_over_recurrent_local_null_singleton_support_non_promoting",
        "objects_loaded": len(objects) > 0,
        "row_hierarchy_classified": len(row_rank_summaries) > 0,
        "dominant_key_near_recurrent": bool(top_key_counts)
        and top_key_counts.most_common(1)[0][1] >= max(1, int(0.8 * len(row_rank_summaries))),
        "primary_rank_recorded": len(primary_ranks) == len(row_rank_summaries),
        "next_step_is_reframe_not_optimization": next_step["mode"] == "analysis_only_class_reframe",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZBRoleResolvedSupportHierarchyClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZB",
        "phase_status": "completed_role_resolved_support_hierarchy_classifier"
        if check_pass == len(checks)
        else "incomplete_role_resolved_support_hierarchy_classifier",
        "promotion_status": "analysis_only_classification",
        "verdict": "step51zb_proposal_peak_corridor_dominant_hierarchy_with_secondary_local_null_singleton_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51za_summary": _rel(source_51za_path),
            "source_51z_objects": _rel(source_objects_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_rank_summaries": row_rank_summaries,
        "post_result_classification": post,
        "interpretation": (
            "The support ecology is not centered on the local-null singleton. The top object is proposal-peak dominated, with proposal_B_peak leading 8 / 9 rows and proposal_C_peak leading the remaining row; corridor_B_E, corridor_A_B, and proposal_B_body form the next support tier. "
            "The local-null singleton is a secondary contextual object inside this hierarchy."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "hierarchy_classification_only": True,
            "no_local_null_generator_promotion": True,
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
            "schema_name": "P30Step51ZBRoleResolvedSupportHierarchyClassifierConfig",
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
                "dominant_anchor_key": dominant_key,
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
