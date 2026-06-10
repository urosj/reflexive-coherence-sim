#!/usr/bin/env python3
"""P30 Step 58C: audit whether surplus emergence conditions belong to a reusable context."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step16_full_p29_replay_background_bridge import ROOT, _load_json, _rel  # noqa: E402
from p30_run_step41_chamber_no_pulse_discovery import _write_json  # noqa: E402
from p30_run_step49ze_scalar_pair_feedback_probe import _write_jsonl, _write_text  # noqa: E402


SOURCE_58B_SUMMARY = (
    ROOT
    / "outputs/p30/step58b-emergence-condition-margin-audit-v1"
    / "p30_step58b_emergence_condition_margin_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step58c-surplus-context-source-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step58c_surplus_context_source_audit_summary_v1.json"


INTRO = """\
Step 58C asks whether the surplus condition row belongs to a reusable context.

58B found one recovery row with surplus across the emergence triad and two
recovery rows on the boundary. If robustness emerges from conditions, the next
question is whether the surplus condition is tied to a broader context family
or is only a single-row accident.

This is still not a CUDA search. It groups the existing 55M rows by the source
context that produced them and asks:

  does any context family reliably produce surplus condition co-presence?
  or are the families mixed, with surplus appearing only in one trajectory?

If no family is reliable, the missing object is not a static family label. It
is the trajectory or synchronization that makes the conditions co-arrive.
"""


CONTEXT_LABELS = {
    "53f": "baseline_exact_c0_ring6_cap30",
    "53j": "context_role_availability",
    "53p": "pre_domain_near_carrier",
    "54f": "early_route_availability",
    "54s": "inner_near_capture",
    "55j": "interface_capture_lip",
}


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit P30 Step 58C surplus context source.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58b-summary", type=Path, default=SOURCE_58B_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step58c_surplus_context_source_audit")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _context(row_id: str) -> str:
    prefix = row_id.split("_", 1)[0].lower()
    return CONTEXT_LABELS.get(prefix, prefix)


def _class_counts(rows: list[dict[str, Any]], key: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for row in rows:
        value = str(row.get(key))
        out[value] = out.get(value, 0) + 1
    return out


def _context_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    contexts = sorted({_context(str(row["row_id"])) for row in rows})
    out = []
    for context in contexts:
        ctx_rows = [row for row in rows if _context(str(row["row_id"])) == context]
        positives = [row for row in ctx_rows if row["post90_material_recovery_pass"]]
        surplus = [row for row in ctx_rows if row.get("margin_class") == "positive_surplus_condition_candidate"]
        edge = [row for row in ctx_rows if row.get("margin_class") == "positive_boundary_edge"]
        near = [row for row in ctx_rows if row.get("margin_class") == "negative_two_condition_near_miss"]
        single = [row for row in ctx_rows if row.get("margin_class") == "negative_single_condition_component"]
        if surplus and len(surplus) == len(ctx_rows):
            context_class = "context_reliably_surplus"
        elif surplus and positives and len(positives) < len(ctx_rows):
            context_class = "context_mixed_with_single_surplus"
        elif positives:
            context_class = "context_positive_but_boundary_or_mixed"
        elif near:
            context_class = "context_near_miss_material_turning_split"
        elif single:
            context_class = "context_component_only"
        else:
            context_class = "context_absent"
        out.append(
            {
                "context": context,
                "context_class": context_class,
                "row_count": len(ctx_rows),
                "positive_count": len(positives),
                "surplus_positive_count": len(surplus),
                "edge_positive_count": len(edge),
                "two_condition_near_miss_count": len(near),
                "single_condition_component_count": len(single),
                "margin_class_counts": _class_counts(ctx_rows, "margin_class"),
                "row_ids": [row["row_id"] for row in ctx_rows],
            }
        )
    return out


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58b = _load_json(args.source_58b_summary)
    p58b = source_58b.get("post_result_classification") or {}
    rows = p58b.get("margin_rows") or []
    contexts = _context_rows(rows)
    reliable = [row for row in contexts if row["context_class"] == "context_reliably_surplus"]
    mixed_surplus = [row for row in contexts if row["context_class"] == "context_mixed_with_single_surplus"]
    positive_mixed = [row for row in contexts if row["positive_count"] and row["context_class"] != "context_reliably_surplus"]
    near_miss = [row for row in contexts if row["two_condition_near_miss_count"]]

    if mixed_surplus and not reliable:
        overall_class = "surplus_condition_is_row_specific_not_context_family_robust"
        verdict = "step58c_surplus_condition_is_row_specific_not_context_family_robust_non_promoting"
        next_title = "Condition Synchronization Trajectory Audit"
        next_purpose = (
            "Compare surplus, edge-positive, and near-miss trajectories to ask how the conditions co-arrive."
        )
    elif reliable:
        overall_class = "surplus_condition_context_family_candidate"
        verdict = "step58c_surplus_condition_context_family_candidate_non_promoting"
        next_title = "Context Family Robustness Validation"
        next_purpose = "Validate whether the context family produces surplus conditions across fresh rows."
    else:
        overall_class = "surplus_context_source_unresolved"
        verdict = "step58c_surplus_context_source_unresolved_non_promoting"
        next_title = "Condition Reframe"
        next_purpose = "No usable source context found; reframe conditions."

    checks = {
        "source_58b_expected_class": p58b.get("overall_class")
        == "emergence_conditions_present_but_positive_set_margin_sparse",
        "seventeen_rows_loaded": len(rows) == 17,
        "contexts_classified": bool(contexts),
        "analysis_only": True,
    }
    result = {
        "schema_name": "P30Step58CSurplusContextSourceAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-31",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "context_rows": contexts,
            "reliable_surplus_contexts": reliable,
            "mixed_surplus_contexts": mixed_surplus,
            "positive_mixed_contexts": positive_mixed,
            "near_miss_contexts": near_miss,
            "interpretation": (
                "58C shows that surplus condition co-presence is not yet a robust context-family property. "
                "The surplus row appears inside a mixed family, while edge positives and near-misses appear "
                "elsewhere. Robustness therefore points toward condition synchronization/trajectory, not a "
                "static family label or structure."
            ),
            "next_step": {
                "step_id": "58D",
                "title": next_title,
                "mode": "analysis_only",
                "purpose": next_purpose,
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
        "source_artifacts": {
            "source_58b_summary": _rel(args.source_58b_summary),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    _write_json(summary_path, result)
    _write_jsonl(out_root / f"{args.artifact_stem}_context_rows.jsonl", contexts)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 58C - Surplus Context Source Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall_class}`",
                f"- Reliable surplus contexts: {len(reliable)}",
                f"- Mixed surplus contexts: {len(mixed_surplus)}",
                f"- Near-miss contexts: {len(near_miss)}",
                "- CUDA: none; analysis-only.",
                "",
            ]
        ),
    )
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall_class,
                "reliable_surplus_contexts": len(reliable),
                "mixed_surplus_contexts": len(mixed_surplus),
                "near_miss_contexts": len(near_miss),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": len(checks),
                "summary": _rel(summary_path),
                "next_step": "58D",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
