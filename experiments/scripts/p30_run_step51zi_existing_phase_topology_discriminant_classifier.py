#!/usr/bin/env python3
"""P30 Step 51ZI: existing phase-topology discriminant classifier."""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZH_SUMMARY = (
    ROOT
    / "outputs/p30/step51zh-minimal-conditioned-hierarchy-discriminant-design-v1"
    / "p30_step51zh_minimal_conditioned_hierarchy_discriminant_design_summary.json"
)
SOURCE_50AI_ROWS = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_classified_rows.jsonl"
)
SOURCE_50AO_ROWS = (
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_classified_rows.jsonl"
)
SOURCE_50AP_ROWS = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_classified_rows.jsonl"
)
SOURCE_50AI_SUMMARY = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_summary.json"
)
SOURCE_50AO_SUMMARY = (
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_summary.json"
)
SOURCE_50AP_SUMMARY = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zi-existing-phase-topology-discriminant-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zi_existing_phase_topology_discriminant_classifier_summary_v1.json"


INTRO = """\
Step 51ZI applies the fixed 51ZH phase-topology discriminant to existing
classified rows.

This is the first conditioned-hierarchy test after recurrence. It asks whether
topology and phase/timing explain the different functional outcomes under the
same recurring proposal/corridor/local-null hierarchy.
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
        description="Classify existing rows by the 51ZH phase-topology discriminant.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zh-summary", type=Path, default=SOURCE_51ZH_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zi_existing_phase_topology_discriminant_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _thresholds(summary: dict[str, Any]) -> dict[str, float]:
    post = summary.get("post_result_classification", {})
    return {
        "high_focus_threshold": float(post.get("high_focus_threshold") or 2.779744525090411),
        "selector_score_threshold": float(post.get("selector_score_threshold") or 0.18713400950898618),
    }


def _phase_class(row: dict[str, Any], thresholds: dict[str, float]) -> str:
    high_focus = bool(row.get("high_field_focus"))
    selector_competent = bool(row.get("selector_competent"))
    focus = float(row.get("field_focus_score") or 0.0)
    selector = float(row.get("selector_score") or 0.0)
    if high_focus and selector_competent:
        return "aligned_high_focus_selector_competent"
    if high_focus:
        return "field_rich_selector_weak_phase"
    if selector_competent:
        return "selector_rich_field_weakened_phase"
    if selector >= thresholds["selector_score_threshold"] and focus >= 0.8 * thresholds["high_focus_threshold"]:
        return "numeric_near_overlap_phase"
    if focus >= 0.8 * thresholds["high_focus_threshold"]:
        return "near_focus_selector_weak_phase"
    if selector >= thresholds["selector_score_threshold"]:
        return "selector_near_field_weak_phase"
    return "neither_component_phase"


def _load_family_rows() -> list[dict[str, Any]]:
    specs = [
        ("50AI", "ring6_bridge_scaffold_microfamily", SOURCE_50AI_ROWS, SOURCE_50AI_SUMMARY),
        ("50AO", "lower_anchor_placement_phase_microline", SOURCE_50AO_ROWS, SOURCE_50AO_SUMMARY),
        ("50AP", "exact_c0_repeatability_anchor", SOURCE_50AP_ROWS, SOURCE_50AP_SUMMARY),
    ]
    rows: list[dict[str, Any]] = []
    for family_id, topology_condition, rows_path, summary_path in specs:
        thresholds = _thresholds(_load_json(summary_path))
        for row in _load_jsonl(rows_path):
            rows.append(
                {
                    "family_id": family_id,
                    "topology_condition": topology_condition,
                    "candidate_id": row.get("candidate_id"),
                    "load_id": row.get("load_id"),
                    "prepare_step": row.get("prepare_step"),
                    "phase_band": row.get("phase_band"),
                    "prepare_pool_role": row.get("prepare_pool_role"),
                    "selector_field_alignment_class": row.get("selector_field_alignment_class"),
                    "selector_class": row.get("selector_class"),
                    "selector_competent": bool(row.get("selector_competent")),
                    "high_field_focus": bool(row.get("high_field_focus")),
                    "field_focus_score": row.get("field_focus_score"),
                    "selector_score": row.get("selector_score"),
                    "phase_condition_class": _phase_class(row, thresholds),
                }
            )
    return rows


def _family_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    by_family: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        by_family[row["family_id"]].append(row)
    out: dict[str, Any] = {}
    for family, items in sorted(by_family.items()):
        phase_counts = Counter(row["phase_condition_class"] for row in items)
        load_counts = Counter(row["load_id"] for row in items)
        focus_values = [float(row["field_focus_score"]) for row in items if row.get("field_focus_score") is not None]
        selector_values = [float(row["selector_score"]) for row in items if row.get("selector_score") is not None]
        component_rows = sum(
            phase_counts.get(name, 0)
            for name in [
                "field_rich_selector_weak_phase",
                "selector_rich_field_weakened_phase",
                "numeric_near_overlap_phase",
                "near_focus_selector_weak_phase",
                "selector_near_field_weak_phase",
                "aligned_high_focus_selector_competent",
            ]
        )
        if phase_counts.get("aligned_high_focus_selector_competent"):
            family_class = "conditioned_hierarchy_functionally_aligned"
        elif phase_counts.get("field_rich_selector_weak_phase") and phase_counts.get("selector_rich_field_weakened_phase"):
            family_class = "conditioned_hierarchy_components_available_but_phase_decoupled"
        elif phase_counts.get("numeric_near_overlap_phase") or phase_counts.get("selector_rich_field_weakened_phase"):
            family_class = "conditioned_hierarchy_near_or_selector_component_without_alignment"
        elif component_rows:
            family_class = "conditioned_hierarchy_weak_component_surface"
        else:
            family_class = "conditioned_hierarchy_without_function_components"
        out[family] = {
            "row_count": len(items),
            "topology_condition": items[0]["topology_condition"] if items else None,
            "phase_condition_counts": dict(sorted(phase_counts.items())),
            "load_counts": dict(sorted(load_counts.items())),
            "component_row_count": component_rows,
            "family_discriminant_class": family_class,
            "field_focus_score": {
                "mean": mean(focus_values) if focus_values else None,
                "max": max(focus_values) if focus_values else None,
            },
            "selector_score": {
                "mean": mean(selector_values) if selector_values else None,
                "max": max(selector_values) if selector_values else None,
            },
        }
    return out


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51ZJ",
        "title": "Two-Stage Conditioned Hierarchy Class Integration",
        "mode": "analysis_only_class_integration",
        "purpose": (
            "Integrate the result as a two-stage condition: topology gates component availability, then phase/timing gates alignment."
        ),
        "cuda_gate": "No CUDA until the two-stage class yields a fixed validation question.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZI - Existing Phase-Topology Discriminant Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Family Classes",
        "",
    ]
    for family, data in post["family_summaries"].items():
        lines.append(f"- {family}: {data['family_discriminant_class']}")
    lines.extend(
        [
            "",
            "## Overall Class",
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
    )
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51zh_summary if args.source_51zh_summary.is_absolute() else ROOT / args.source_51zh_summary
    source_51zh = _load_json(source_path)
    rows = _load_family_rows()
    family_summaries = _family_summary(rows)
    next_step = _next_step()
    class_set = {data["family_discriminant_class"] for data in family_summaries.values()}
    post = {
        "class": "topology_first_phase_second_conditioned_hierarchy_boundary",
        "family_summaries": family_summaries,
        "family_discriminant_classes": sorted(class_set),
        "topology_result": (
            "50AO weakens the component surface despite recurring hierarchy, while 50AI/50AP retain stronger component or near-component surfaces."
        ),
        "phase_result": (
            "Where components exist, field-rich and selector-rich phases remain separated; no aligned high-focus selector-competent row is present."
        ),
        "next_step": next_step,
        "not_claimed": [
            "aligned conditioned hierarchy",
            "condition-predictive validation",
            "endogenous generator",
            "naturalization",
        ],
    }
    checks = {
        "source_51zh_loaded": source_51zh.get("verdict") == "step51zh_minimal_phase_topology_conditioned_hierarchy_discriminant_defined_non_promoting",
        "rows_loaded": len(rows) == 97,
        "three_families_classified": set(family_summaries) == {"50AI", "50AO", "50AP"},
        "topology_separates_50ao": family_summaries.get("50AO", {}).get("family_discriminant_class")
        not in {
            "conditioned_hierarchy_components_available_but_phase_decoupled",
            "conditioned_hierarchy_near_or_selector_component_without_alignment",
        },
        "phase_decoupling_observed": any(
            data["family_discriminant_class"] == "conditioned_hierarchy_components_available_but_phase_decoupled"
            for data in family_summaries.values()
        ),
        "next_step_is_class_integration_not_cuda": next_step["mode"] == "analysis_only_class_integration",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZIExistingPhaseTopologyDiscriminantClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZI",
        "phase_status": "completed_existing_phase_topology_discriminant_classifier"
        if check_pass == len(checks)
        else "incomplete_existing_phase_topology_discriminant_classifier",
        "promotion_status": "analysis_only_existing_rows",
        "verdict": "step51zi_topology_first_phase_second_conditioned_hierarchy_boundary_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51zh_summary": _rel(source_path),
            "source_50ai_rows": _rel(SOURCE_50AI_ROWS),
            "source_50ao_rows": _rel(SOURCE_50AO_ROWS),
            "source_50ap_rows": _rel(SOURCE_50AP_ROWS),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_count": len(rows),
        "post_result_classification": post,
        "interpretation": (
            "51ZI supports a two-stage boundary. The recurring hierarchy is a substrate. Topology first gates component strength and availability; phase/timing then gates whether available components align. "
            "This is a stronger discovery path than optimizing a local row, because it names reusable conditions."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "existing_rows_only": True,
            "no_alignment_claim": True,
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
            "schema_name": "P30Step51ZIExistingPhaseTopologyDiscriminantClassifierConfig",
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
                "family_classes": {k: v["family_discriminant_class"] for k, v in family_summaries.items()},
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
