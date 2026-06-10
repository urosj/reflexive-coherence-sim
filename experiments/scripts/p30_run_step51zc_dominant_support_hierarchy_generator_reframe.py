#!/usr/bin/env python3
"""P30 Step 51ZC: dominant support hierarchy generator reframe."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZB_SUMMARY = (
    ROOT
    / "outputs/p30/step51zb-role-resolved-support-hierarchy-classifier-v1"
    / "p30_step51zb_role_resolved_support_hierarchy_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zc-dominant-support-hierarchy-generator-reframe-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zc_dominant_support_hierarchy_generator_reframe_summary_v1.json"


INTRO = """\
Step 51ZC is the method correction after 51ZB.

If the local-null singleton is recurrent but secondary, the next move should
not be to tune it until it becomes dominant. That would repeat the Step 50
proxy-localization trap. The observation-first move is to reframe the support
generator object around the hierarchy that actually appeared.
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
        description="Reframe Step 51 around the observed role-resolved support hierarchy.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zb-summary", type=Path, default=SOURCE_51ZB_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zc_dominant_support_hierarchy_generator_reframe")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _hierarchy_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "H0",
            "class": "unranked_support_objects",
            "meaning": "Support objects are detected but not related by role or quality.",
        },
        {
            "rung": "H1",
            "class": "recurrent_singleton_support",
            "meaning": "One declared support object recurs across a regime family.",
        },
        {
            "rung": "H2",
            "class": "comparator_dominant_support_hierarchy",
            "meaning": "The recurrent singleton is embedded in a stronger role-resolved hierarchy.",
        },
        {
            "rung": "H3",
            "class": "role_stable_support_hierarchy",
            "meaning": "The same role ordering recurs across seeds, sources, or adjacent regimes.",
        },
        {
            "rung": "H4",
            "class": "function_relevant_support_hierarchy",
            "meaning": "The role ordering predicts or explains a declared support function better than a single anchor.",
        },
        {
            "rung": "H5",
            "class": "endogenous_support_hierarchy_generator_candidate",
            "meaning": "The regime generates the hierarchy without explicit probe support.",
        },
        {
            "rung": "H6",
            "class": "naturalized_support_hierarchy",
            "meaning": "The hierarchy recurs under withdrawal or independently reappears as a native regime structure.",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZD",
        "title": "Existing Role-Hierarchy Recurrence Audit",
        "mode": "analysis_only_existing_artifacts",
        "purpose": (
            "Audit whether the proposal/corridor/local-null hierarchy is a one-family artifact or a reusable support-ecology class across existing P30 evidence."
        ),
        "cuda_gate": "No CUDA until existing hierarchy recurrence is classified.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZC - Dominant Support Hierarchy Generator Reframe",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Reframed Object",
        "",
        f"`{post['reframed_generator_object']}`",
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

    source_path = args.source_51zb_summary if args.source_51zb_summary.is_absolute() else ROOT / args.source_51zb_summary
    source = _load_json(source_path)
    hierarchy_ladder = _hierarchy_ladder()
    next_step = _next_step()
    post = {
        "class": "dominant_support_hierarchy_generator_reframe_defined",
        "input_class": source.get("post_result_classification", {}).get("class"),
        "reframed_generator_object": "role_resolved_support_hierarchy_generator_candidate",
        "current_h_rung": "H2_comparator_dominant_support_hierarchy",
        "method_correction": (
            "Do not optimize the secondary local-null singleton; classify the hierarchy that made it secondary."
        ),
        "next_step": next_step,
        "not_claimed": [
            "H3 role-stable hierarchy beyond 50AI",
            "H4 function relevance",
            "H5 endogenous hierarchy generator",
            "H6 naturalization",
        ],
    }
    checks = {
        "source_51zb_loaded": source.get("verdict") == "step51zb_proposal_peak_corridor_dominant_hierarchy_with_secondary_local_null_singleton_non_promoting",
        "input_is_hierarchy_not_single_proxy": "hierarchy" in str(post["input_class"]),
        "ladder_preserves_current_and_future_rungs": hierarchy_ladder[2]["rung"] == "H2" and hierarchy_ladder[-1]["rung"] == "H6",
        "method_correction_blocks_local_proxy_tuning": "Do not optimize" in post["method_correction"],
        "next_step_is_existing_artifact_audit": next_step["mode"] == "analysis_only_existing_artifacts",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZCDominantSupportHierarchyGeneratorReframeSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZC",
        "phase_status": "completed_dominant_support_hierarchy_generator_reframe"
        if check_pass == len(checks)
        else "incomplete_dominant_support_hierarchy_generator_reframe",
        "promotion_status": "analysis_only_reframe",
        "verdict": "step51zc_dominant_support_hierarchy_generator_reframe_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zb_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "hierarchy_ladder": hierarchy_ladder,
        "post_result_classification": post,
        "interpretation": (
            "Step 51 now has a stronger general object than the local-null singleton: a role-resolved support hierarchy. "
            "The observed 50AI hierarchy is proposal-peak/corridor dominant with the local-null singleton as secondary context. "
            "The next question is whether that hierarchy recurs beyond this family."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "reframe_only": True,
            "no_h3_recurrence_claim_beyond_50ai": True,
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
            "schema_name": "P30Step51ZCDominantSupportHierarchyGeneratorReframeConfig",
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
                "reframed_generator_object": post["reframed_generator_object"],
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
