#!/usr/bin/env python3
"""P30 Step 52K: selector-resolution contrast classifier."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52F_SUMMARY = (
    ROOT
    / "outputs/p30/step52f-fixed-contrast-outcome-classifier-v1"
    / "p30_step52f_fixed_contrast_outcome_classifier_summary.json"
)
SOURCE_52I_SUMMARY = (
    ROOT
    / "outputs/p30/step52i-surface-preserving-selector-resolution-design-v1"
    / "p30_step52i_surface_preserving_selector_resolution_design_summary.json"
)
SOURCE_52J_SUMMARY = (
    ROOT
    / "outputs/p30/step52j-surface-preserving-selector-resolution-contrast-v1"
    / "p30_step52j_surface_preserving_selector_resolution_contrast_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52k-selector-resolution-contrast-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52k_selector_resolution_contrast_classifier_summary_v1.json"


INTRO = """\
Step 52K classifies the Step 52J selector-resolution contrast.

52J deliberately tested only one new CUDA row against the locked 52E baseline.
The contrast preserved the static support surface but shifted mass from core
into the already-existing shoulder. The result did not preserve CA1: no bridge
rows and no classified prepare candidates appeared.

52K records the methodological consequence: static support-surface preservation
is not the same thing as preserving the dynamic CA1 component surface.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 52J selector-resolution contrast outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52f-summary", type=Path, default=SOURCE_52F_SUMMARY)
    parser.add_argument("--source-52i-summary", type=Path, default=SOURCE_52I_SUMMARY)
    parser.add_argument("--source-52j-summary", type=Path, default=SOURCE_52J_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52k_selector_resolution_contrast_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def _hook_stream(summary_52j: dict[str, Any]) -> Path | None:
    runs = summary_52j.get("prepare_runs") or []
    if not runs:
        return None
    hook = runs[0].get("hook_stream")
    if not hook:
        return None
    path = Path(hook)
    return path if path.is_absolute() else ROOT / path


def _telemetry_counts(path: Path | None) -> dict[str, Any]:
    if path is None or not path.exists():
        return {"available": False}
    event_status = Counter()
    action_status = Counter()
    action_reason = Counter()
    split_status = Counter()
    split_reason = Counter()
    sampled = 0
    witness_positive = 0
    semantic_event = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if "appendix_c_event_status" not in row:
            continue
        sampled += 1
        event_status[str(row.get("appendix_c_event_status"))] += 1
        action_status[str(row.get("appendix_c_action_status"))] += 1
        action_reason[str(row.get("appendix_c_action_reason"))] += 1
        split_status[str(row.get("appendix_c_split_status"))] += 1
        split_reason[str(row.get("appendix_c_split_reason"))] += 1
        if bool(row.get("appendix_c_event_witness_positive")):
            witness_positive += 1
        if str(row.get("appendix_c_event_status")) == "semantic_event_report_only":
            semantic_event += 1
    return {
        "available": True,
        "sampled_rows": sampled,
        "witness_positive_rows": witness_positive,
        "semantic_event_rows": semantic_event,
        "event_status_counts": dict(sorted(event_status.items())),
        "action_status_counts": dict(sorted(action_status.items())),
        "action_reason_counts": dict(sorted(action_reason.items())),
        "split_status_counts": dict(sorted(split_status.items())),
        "split_reason_counts": dict(sorted(split_reason.items())),
    }


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_52e = args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary
    source_52f = args.source_52f_summary if args.source_52f_summary.is_absolute() else ROOT / args.source_52f_summary
    source_52i = args.source_52i_summary if args.source_52i_summary.is_absolute() else ROOT / args.source_52i_summary
    source_52j = args.source_52j_summary if args.source_52j_summary.is_absolute() else ROOT / args.source_52j_summary
    summary_52e = _load_json(source_52e)
    summary_52f = _load_json(source_52f)
    summary_52i = _load_json(source_52i)
    summary_52j = _load_json(source_52j)
    telemetry = _telemetry_counts(_hook_stream(summary_52j))

    candidate_count = int((summary_52j.get("prepare_surface") or {}).get("candidate_count") or 0)
    bridge_ca1 = int((summary_52j.get("post_result_classification") or {}).get("bridge_ca1_rows") or 0)
    bridge_ca2 = int((summary_52j.get("post_result_classification") or {}).get("bridge_ca2_rows") or 0)
    baseline_ca1 = int((summary_52e.get("post_result_classification") or {}).get("baseline_ca1_cells") or 0)
    retention_class = (summary_52f.get("post_result_classification") or {}).get("overall_class")
    if baseline_ca1 > 0 and candidate_count == 0 and bridge_ca1 == 0:
        overall = "static_surface_preservation_without_dynamic_ca1_preservation"
        verdict = "step52k_static_surface_preservation_without_dynamic_ca1_preservation_non_promoting"
    else:
        overall = "selector_resolution_contrast_outcome_unresolved"
        verdict = "step52k_selector_resolution_contrast_outcome_unresolved_non_promoting"

    checks = {
        "source_52e_loaded": bool(summary_52e),
        "source_52f_loaded": bool(summary_52f),
        "source_52i_loaded": bool(summary_52i),
        "source_52j_loaded": bool(summary_52j),
        "telemetry_summarized": bool(telemetry.get("available")),
        "boundary_class_named": overall == "static_surface_preservation_without_dynamic_ca1_preservation",
    }
    result = {
        "schema_name": "P30Step52KSelectorResolutionContrastClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall,
            "locked_baseline_ca1_cells": baseline_ca1,
            "step52e_retention_class": retention_class,
            "step52j_candidate_count": candidate_count,
            "step52j_bridge_ca1_rows": bridge_ca1,
            "step52j_bridge_ca2_rows": bridge_ca2,
            "telemetry_summary": telemetry,
            "interpretation": (
                "52E showed that adding broad support can eject the surface into an early field-rich state. "
                "52J shows that even static support-surface preservation is insufficient: internal mass reweighting "
                "can erase the dynamic CA1 prepare surface. CA1 is therefore a coupled support-surface, mass-distribution, "
                "and temporal-field relation, not merely a mask geometry."
            ),
            "method_decision": (
                "Do not run another support-reweighting CUDA variant. The next useful step is an analysis-only "
                "CA1 invariant decomposition over the locked baseline and the two rejected generator classes."
            ),
            "next_step": {
                "step_id": "52L",
                "title": "CA1 Dynamic Surface Invariant Decomposition",
                "mode": "analysis_only",
                "purpose": "Define what must remain invariant for CA1 before any further generator contrast.",
            },
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(source_52e),
            "source_52f_summary": _rel(source_52f),
            "source_52i_summary": _rel(source_52i),
            "source_52j_summary": _rel(source_52j),
        },
    }
    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52K - Selector-Resolution Contrast Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{overall}`",
                f"- 52J candidate count: {candidate_count}",
                f"- 52J bridge CA1 rows: {bridge_ca1}",
                "",
                "## Interpretation",
                "",
                result["post_result_classification"]["interpretation"],
                "",
                "## Next",
                "",
                "52L - CA1 Dynamic Surface Invariant Decomposition",
                "",
            ]
        ),
    )
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    print(
        json.dumps(
            {
                "phase_status": result["phase_status"],
                "verdict": verdict,
                "class": overall,
                "candidate_count": candidate_count,
                "bridge_ca1_rows": bridge_ca1,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52L",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
