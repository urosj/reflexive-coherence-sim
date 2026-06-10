#!/usr/bin/env python3
"""P30 Step 60I: minimal active-retention condition audit."""

from __future__ import annotations

import argparse
import json
import math
import shutil
from pathlib import Path
from statistics import mean, median
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step60i-minimal-active-retention-condition-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step60i_minimal_active_retention_condition_summary_v1.json"
SOURCE_60H = (
    ROOT
    / "outputs/p30/step60h-active-support-pattern-lesson-v1"
    / "p30_step60h_active_support_pattern_lesson_summary.json"
)
SOURCE_60G_ROWS = (
    ROOT
    / "outputs/p30/step60g-active-body-coupling-turning-margin-v1"
    / "p30_step60g_active_body_coupling_turning_margin_row_summaries.jsonl"
)
SOURCE_60G_SAMPLES = (
    ROOT
    / "outputs/p30/step60g-active-body-coupling-turning-margin-v1"
    / "p30_step60g_active_body_coupling_turning_margin_sample_metrics.jsonl"
)


INTRO = """\
Step 60I does the concrete version of the Step 60H lesson.

60H recorded that reproducible RC patterns should be treated as active carrier
relations, not endpoint shapes. 60I now asks the narrower diagnostic question:

  what minimal observed condition distinguishes the Step 60G rows that retained
  active distributed body support from the controlled Gaussian rows that became
  passive ghost/peak systems?

This remains analysis-only. It does not propose new geometry and does not run
CUDA. The result is an observed discriminant/condition, not a causal proof.
"""


FEATURES = [
    "turning_point_step",
    "pre_turn_sample_count",
    "early_active_support_score",
    "last_active_support_score",
    "post_turn_active_support_score_mean",
    "post_turn_body_c_mass_share_mean",
    "post_turn_body_j_authority_share_mean",
    "post_turn_metric_active_body_overlap_mean",
    "post_turn_metric_ghost_fraction_mean",
    "post_turn_readback_ghost_fraction_mean",
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Define minimal observed active-retention condition from Step 60G rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-60h", type=Path, default=SOURCE_60H)
    parser.add_argument("--source-60g-rows", type=Path, default=SOURCE_60G_ROWS)
    parser.add_argument("--source-60g-samples", type=Path, default=SOURCE_60G_SAMPLES)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step60i_minimal_active_retention_condition")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = Path(path)
    if p.is_absolute():
        try:
            return str(p.relative_to(ROOT))
        except ValueError:
            return str(p)
    return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _load_jsonl(path: Path | str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with _repo(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _finite(value: Any) -> float | None:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def _stats(rows: list[dict[str, Any]], feature: str) -> dict[str, float | None]:
    vals = [_finite(row.get(feature)) for row in rows]
    nums = [v for v in vals if v is not None]
    if not nums:
        return {"min": None, "median": None, "mean": None, "max": None}
    return {
        "min": min(nums),
        "median": median(nums),
        "mean": mean(nums),
        "max": max(nums),
    }


def _separator_candidates(active: list[dict[str, Any]], ghost: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for feature in FEATURES:
        active_vals = [_finite(row.get(feature)) for row in active]
        ghost_vals = [_finite(row.get(feature)) for row in ghost]
        active_nums = [v for v in active_vals if v is not None]
        ghost_nums = [v for v in ghost_vals if v is not None]
        if not active_nums or not ghost_nums:
            continue
        a_min = min(active_nums)
        a_max = max(active_nums)
        g_min = min(ghost_nums)
        g_max = max(ghost_nums)
        if a_min > g_max:
            out.append(
                {
                    "feature": feature,
                    "direction": "active_higher",
                    "active_min": a_min,
                    "ghost_max": g_max,
                    "midpoint_threshold": (a_min + g_max) / 2.0,
                    "interpretation": f"{feature} cleanly separates active-retained rows above ghost rows.",
                }
            )
        elif a_max < g_min:
            out.append(
                {
                    "feature": feature,
                    "direction": "active_lower",
                    "active_max": a_max,
                    "ghost_min": g_min,
                    "midpoint_threshold": (a_max + g_min) / 2.0,
                    "interpretation": f"{feature} cleanly separates active-retained rows below ghost rows.",
                }
            )
    return out


def _condition_parts(row: dict[str, Any]) -> dict[str, bool]:
    def value(key: str, default: float = 0.0) -> float:
        out = _finite(row.get(key))
        return default if out is None else out

    return {
        "delayed_turn_window": int(value("pre_turn_sample_count")) >= 24
        and value("turning_point_step") >= 250.0,
        "post_turn_active_body_authority": value("post_turn_active_support_score_mean") >= 0.50
        and value("post_turn_body_c_mass_share_mean") >= 0.50
        and value("post_turn_body_j_authority_share_mean") >= 0.60,
        "active_geometry_overlap": value("post_turn_metric_active_body_overlap_mean") >= 0.20,
        "ghost_not_dominant": value("post_turn_metric_ghost_fraction_mean", default=1.0) <= 0.60
        and value("post_turn_readback_ghost_fraction_mean", default=1.0) <= 0.20,
    }


def _condition_pass(row: dict[str, Any]) -> bool:
    parts = _condition_parts(row)
    return all(parts.values())


def _sample_phase_summary(samples: list[dict[str, Any]]) -> dict[str, Any]:
    by_source: dict[str, list[dict[str, Any]]] = {}
    for row in samples:
        by_source.setdefault(str(row.get("source_id")), []).append(row)
    out: dict[str, Any] = {}
    for source, rows in sorted(by_source.items()):
        ordered = sorted(rows, key=lambda r: (str(r.get("row_id")), int(r.get("step") or 0)))
        first_samples: list[dict[str, Any]] = []
        last_samples: list[dict[str, Any]] = []
        by_row: dict[str, list[dict[str, Any]]] = {}
        for sample in ordered:
            by_row.setdefault(str(sample.get("row_id")), []).append(sample)
        for row_samples in by_row.values():
            row_samples = sorted(row_samples, key=lambda r: int(r.get("step") or 0))
            if row_samples:
                first_samples.append(row_samples[0])
                last_samples.append(row_samples[-1])
        out[source] = {
            "first_active_support_score": _stats(first_samples, "active_support_score"),
            "last_active_support_score": _stats(last_samples, "active_support_score"),
            "first_metric_ghost_fraction": _stats(first_samples, "metric_top_low_c_fraction"),
            "last_metric_ghost_fraction": _stats(last_samples, "metric_top_low_c_fraction"),
            "first_body_c_mass_share": _stats(first_samples, "body_c_mass_share"),
            "last_body_c_mass_share": _stats(last_samples, "body_c_mass_share"),
            "first_body_j_authority_share": _stats(first_samples, "body_j_authority_share"),
            "last_body_j_authority_share": _stats(last_samples, "body_j_authority_share"),
        }
    return out


def _markdown_report(summary: dict[str, Any]) -> str:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 60I - Minimal Active-Retention Condition",
        "",
        INTRO.rstrip(),
        "",
        "## Verdict",
        "",
        f"`{summary['verdict']}`",
        "",
        "## Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Minimal Observed Condition",
        "",
    ]
    for item in post["minimal_observed_condition"]:
        lines.append(f"- `{item['id']}`: {item['condition']}")
    lines.extend(
        [
            "",
            "## Separation",
            "",
            f"- Active rows passing condition: {post['condition_test']['active_rows_passing']} / {post['condition_test']['active_rows']}",
            f"- Ghost/control rows passing condition: {post['condition_test']['ghost_rows_passing']} / {post['condition_test']['ghost_rows']}",
            "",
            "## Interpretation",
            "",
            post["interpretation"],
            "",
            "## Next",
            "",
            f"`{post['next_step']['step_id']}` - {post['next_step']['title']}",
            "",
            post["next_step"]["purpose"],
            "",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    s60h = _load_json(args.source_60h)
    p60h = _post(s60h)
    rows = _load_jsonl(args.source_60g_rows)
    samples = _load_jsonl(args.source_60g_samples)
    active = [row for row in rows if row.get("active_body_class") == "active_distributed_body_retained_after_turn"]
    ghost = [row for row in rows if row.get("active_body_class") != "active_distributed_body_retained_after_turn"]
    separators = _separator_candidates(active, ghost)
    rows_with_condition = []
    for row in rows:
        parts = _condition_parts(row)
        rows_with_condition.append(
            {
                "row_id": row.get("row_id"),
                "source_id": row.get("source_id"),
                "active_body_class": row.get("active_body_class"),
                "condition_parts": parts,
                "condition_pass": all(parts.values()),
            }
        )
    active_pass = sum(1 for row in rows_with_condition if row["condition_pass"] and row["active_body_class"] == "active_distributed_body_retained_after_turn")
    ghost_pass = sum(1 for row in rows_with_condition if row["condition_pass"] and row["active_body_class"] != "active_distributed_body_retained_after_turn")

    minimal_condition = [
        {
            "id": "M1_delayed_turn_window",
            "condition": (
                "The body has a pre-turn window: concentration is not already terminal at the first sampled step, "
                "and active support persists before the turning point."
            ),
            "operational_threshold": "pre_turn_sample_count >= 24 and turning_point_step >= 250",
        },
        {
            "id": "M2_post_turn_body_cj_authority",
            "condition": (
                "After the turning point, the non-peak body retains both C mass and J/flux authority."
            ),
            "operational_threshold": (
                "post_turn_active_support_score >= 0.50, body_C_mass_share >= 0.50, "
                "body_J_authority_share >= 0.60"
            ),
        },
        {
            "id": "M3_active_geometry_overlap",
            "condition": "High metric support overlaps the active non-peak body, not only the peak or low-C footprint.",
            "operational_threshold": "post_turn_metric_active_body_overlap >= 0.20",
        },
        {
            "id": "M4_ghost_not_dominant",
            "condition": "Metric/readback ghost footprint does not dominate the post-turn support surface.",
            "operational_threshold": "post_turn_metric_ghost_fraction <= 0.60 and readback_ghost_fraction <= 0.20",
        },
    ]

    overall_class = "minimal_active_retention_condition_is_delayed_turn_body_cj_authority_with_active_geometry_overlap"
    verdict = "step60i_minimal_active_retention_condition_defined_non_promoting"
    checks = {
        "analysis_only": True,
        "source_60h_expected": p60h.get("overall_class")
        == "reproducible_rc_pattern_requires_active_carrier_relation_not_endpoint_shape",
        "rows_loaded": len(rows) == 9,
        "samples_loaded": len(samples) > 0,
        "active_and_ghost_groups_present": bool(active) and bool(ghost),
        "separator_candidates_found": len(separators) > 0,
        "condition_separates_current_rows": active_pass == len(active) and ghost_pass == 0,
        "no_geometry_or_cuda": True,
    }
    result = {
        "schema_name": "P30Step60IMinimalActiveRetentionConditionSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_minimal_active_retention_condition",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "central_answer": (
                "The minimal observed condition for active body retention is not broad mass. It is a delayed "
                "turning-point window plus post-turn non-peak C/J authority and active metric overlap, with "
                "metric/readback ghost kept non-dominant."
            ),
            "minimal_observed_condition": minimal_condition,
            "condition_test": {
                "active_rows": len(active),
                "active_rows_passing": active_pass,
                "ghost_rows": len(ghost),
                "ghost_rows_passing": ghost_pass,
                "rows": rows_with_condition,
            },
            "clean_separator_candidates": separators,
            "source_group_phase_summary": _sample_phase_summary(samples),
            "interpretation": (
                "This is an observed discriminant, not a causal proof. In the current Step 60E/60G rows, the "
                "legacy blob path differs from controlled P30 Gaussian fields by preserving a long active body "
                "window and retaining non-peak C/J authority through the delayed concentration turn. The controlled "
                "Gaussian fields either become terminally concentrated almost immediately or transition into "
                "metric/readback ghost dominance."
            ),
            "why_this_answers_the_step60h_question": (
                "60H said reproducible RC patterns require active carrier relations. 60I gives the first minimal "
                "observed carrier-relation condition for this branch, before geometry or CUDA search."
            ),
            "not_claimed": [
                "causal proof",
                "new geometry",
                "legacy blob promotion",
                "source-mode independence",
                "naturalization",
                "abundance",
                "semantic basin identity",
            ],
            "next_step": {
                "step_id": "60J",
                "title": "Historical Active-Retention Reclassification",
                "mode": "analysis_first",
                "purpose": (
                    "Apply the 60I minimal condition to accessible historical field dumps before new CUDA, to test "
                    "whether active-retention candidates exist beyond the Step 60E legacy blob source mode."
                ),
            },
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_60h": _rel(args.source_60h),
            "source_60g_rows": _rel(args.source_60g_rows),
            "source_60g_samples": _rel(args.source_60g_samples),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(out_root / f"{args.artifact_stem}_report.md", _markdown_report(result))
    _write_json(_repo(args.summary_config), result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
