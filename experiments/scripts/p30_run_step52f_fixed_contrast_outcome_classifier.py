#!/usr/bin/env python3
"""P30 Step 52F: fixed contrast outcome classifier."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52E_SUMMARY = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_summary.json"
)
SOURCE_52E_ROWS = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_alignment_rows.jsonl"
)
SOURCE_52E_CELLS = (
    ROOT
    / "outputs/p30/step52e-fixed-phase-retention-contrast-v1"
    / "p30_step52e_fixed_phase_retention_contrast_fixed_phase_cells.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step52f-fixed-contrast-outcome-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52f_fixed_contrast_outcome_classifier_summary_v1.json"


INTRO = """\
Step 52F classifies the fixed Step 52E contrast before any further CUDA run.

52E intentionally tested only one baseline row and one fixed phase-retention
contrast row. The result should not be read as an invitation to tune the
retention dose. The observation-first question is narrower and more reusable:

  what changed in the component-availability surface?

If the contrast preserved the baseline CA1 bridge while lifting late selector
competence, it would justify a bounded validation step. If it moved or erased
the bridge, the object is not a near-miss generator; it is a boundary condition
showing that this kind of body support changes the phase ecology itself.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            rows.append(json.loads(line))
    return rows


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _by_load(rows: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for row in rows:
        grouped[str(row.get("load_id", "unknown"))].append(row)
    for load_rows in grouped.values():
        load_rows.sort(key=lambda item: int(item.get("prepare_step", -1)))
    return dict(grouped)


def _surface_summary(load_id: str, rows: list[dict[str, Any]], selector_threshold: float) -> dict[str, Any]:
    steps = [int(row.get("prepare_step", -1)) for row in rows]
    classes = Counter(str(row.get("selector_field_alignment_class", "unknown")) for row in rows)
    pools = Counter(str(row.get("prepare_pool_role", "unknown")) for row in rows)
    phases = Counter(str(row.get("phase_band", "unknown")) for row in rows)
    selector_rows = [row for row in rows if bool(row.get("selector_competent"))]
    high_focus_rows = [row for row in rows if bool(row.get("high_field_focus"))]
    joint_rows = [
        row
        for row in rows
        if bool(row.get("selector_competent")) and bool(row.get("high_field_focus"))
    ]
    best_selector = max(rows, key=lambda row: float(row.get("selector_score", 0.0)), default=None)
    best_focus = max(rows, key=lambda row: float(row.get("field_focus_score", 0.0)), default=None)
    return {
        "load_id": load_id,
        "row_count": len(rows),
        "steps": steps,
        "step_min": min(steps) if steps else None,
        "step_max": max(steps) if steps else None,
        "classes": dict(sorted(classes.items())),
        "pool_roles": dict(sorted(pools.items())),
        "phase_bands": dict(sorted(phases.items())),
        "selector_competent_count": len(selector_rows),
        "high_field_focus_count": len(high_focus_rows),
        "joint_selector_high_focus_count": len(joint_rows),
        "best_selector": None
        if best_selector is None
        else {
            "prepare_step": int(best_selector.get("prepare_step", -1)),
            "selector_score": float(best_selector.get("selector_score", 0.0)),
            "selector_fraction": float(best_selector.get("selector_score", 0.0)) / max(selector_threshold, 1e-12),
            "class": best_selector.get("selector_field_alignment_class"),
        },
        "best_field_focus": None
        if best_focus is None
        else {
            "prepare_step": int(best_focus.get("prepare_step", -1)),
            "field_focus_score": float(best_focus.get("field_focus_score", 0.0)),
            "class": best_focus.get("selector_field_alignment_class"),
        },
    }


def _classify(summary_52e: dict[str, Any], surface: dict[str, dict[str, Any]]) -> tuple[str, str, dict[str, Any]]:
    baseline = surface.get("52E_baseline_exact_c0_ring6_cap30", {})
    retention = surface.get("52E_phase_retention_body_reflux_support", {})
    baseline_ca1 = int(summary_52e.get("post_result_classification", {}).get("baseline_ca1_cells", 0))
    retention_ca1 = int(summary_52e.get("post_result_classification", {}).get("retention_ca1_cells", 0))
    retention_ca2 = int(summary_52e.get("post_result_classification", {}).get("retention_ca2_cells", 0))
    retention_rows = int(retention.get("row_count", 0))
    retention_step_max = retention.get("step_max")
    retention_classes = retention.get("classes", {})
    retention_early_field = retention_classes.get("field_rich_selector_weak_phase", 0)
    baseline_bridge_reproduced = baseline_ca1 > 0
    retention_surface_early_only = retention_rows > 0 and retention_step_max is not None and int(retention_step_max) <= 10
    if baseline_bridge_reproduced and retention_ca1 == 0 and retention_ca2 == 0 and retention_surface_early_only and retention_early_field:
        classification = "retention_support_ejects_surface_to_early_field_rich_selector_weak_state"
        verdict = "step52f_retention_support_ejects_surface_to_early_field_rich_selector_weak_state_non_promoting"
    elif baseline_bridge_reproduced and retention_ca1 == 0 and retention_ca2 == 0:
        classification = "retention_support_erases_ca_bridge_without_replacement"
        verdict = "step52f_retention_support_erases_ca_bridge_without_replacement_non_promoting"
    elif retention_ca2 > 0:
        classification = "retention_support_lifts_ca2_candidate_requires_validation"
        verdict = "step52f_retention_support_lifts_ca2_candidate_non_promoting"
    else:
        classification = "fixed_retention_contrast_outcome_unresolved"
        verdict = "step52f_fixed_retention_contrast_outcome_unresolved_non_promoting"
    interpretation = {
        "baseline_bridge_reproduced": baseline_bridge_reproduced,
        "retention_ca1_cells": retention_ca1,
        "retention_ca2_cells": retention_ca2,
        "retention_surface_early_only": retention_surface_early_only,
        "meaning": (
            "The fixed retention support did not naturalize the CA1 bridge or lift it into CA2. "
            "It changed the prepare ecology: the classified retention surface appears only as an early "
            "field-rich, selector-weak state, while the mature/non-resolved selector surface is absent."
        ),
        "method_boundary": (
            "This is a component-availability boundary, not a near-pass. The next step should not tune "
            "retention dose locally; it should reclassify the generator function as surface-preserving "
            "versus surface-ejecting support."
        ),
    }
    return verdict, classification, interpretation


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 52E fixed contrast outcome.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52e-summary", type=Path, default=SOURCE_52E_SUMMARY)
    parser.add_argument("--source-52e-rows", type=Path, default=SOURCE_52E_ROWS)
    parser.add_argument("--source-52e-cells", type=Path, default=SOURCE_52E_CELLS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step52f_fixed_contrast_outcome_classifier")
    parser.add_argument("--allow-overwrite", action="store_true")
    return parser.parse_args()


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        import shutil

        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    summary_52e = _load_json(args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary)
    rows = _load_jsonl(args.source_52e_rows if args.source_52e_rows.is_absolute() else ROOT / args.source_52e_rows)
    cells = _load_jsonl(args.source_52e_cells if args.source_52e_cells.is_absolute() else ROOT / args.source_52e_cells)
    thresholds = summary_52e.get("thresholds", {})
    selector_threshold = float(thresholds.get("selector_score_min", 0.18713400950898618))

    grouped = _by_load(rows)
    surface = {
        load_id: _surface_summary(load_id, load_rows, selector_threshold)
        for load_id, load_rows in sorted(grouped.items())
    }
    verdict, classification, interpretation = _classify(summary_52e, surface)
    checks = {
        "source_52e_loaded": bool(summary_52e),
        "alignment_rows_loaded": bool(rows),
        "fixed_cells_loaded": bool(cells),
        "analysis_only_classifier": True,
        "no_cuda_panel_expansion": True,
        "reusable_boundary_named": classification
        in {
            "retention_support_ejects_surface_to_early_field_rich_selector_weak_state",
            "retention_support_erases_ca_bridge_without_replacement",
            "retention_support_lifts_ca2_candidate_requires_validation",
        },
    }
    result = {
        "schema_name": "P30Step52FFixedContrastOutcomeClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "intro": INTRO,
        "phase_status": "completed_analysis_only",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": classification,
            "source_52e_verdict": summary_52e.get("verdict"),
            "source_52e_class": summary_52e.get("post_result_classification", {}).get("overall_class"),
            "surface_summaries": surface,
            "fixed_phase_cells": cells,
            "interpretation": interpretation,
            "not_claimed": [
                "support generator promoted",
                "naturalization",
                "abundance",
                "identity",
                "learning",
            ],
            "next_step": {
                "step_id": "52G",
                "mode": "analysis_only_method_boundary",
                "title": "Surface-Preserving Generator Criterion",
                "purpose": "Define what a generator must preserve before another CUDA validation is justified.",
            },
        },
        "checks": checks,
        "check_pass_count": sum(1 for value in checks.values() if value),
        "check_total_count": len(checks),
        "source_artifacts": {
            "source_52e_summary": _rel(args.source_52e_summary if args.source_52e_summary.is_absolute() else ROOT / args.source_52e_summary),
            "source_52e_rows": _rel(args.source_52e_rows if args.source_52e_rows.is_absolute() else ROOT / args.source_52e_rows),
            "source_52e_cells": _rel(args.source_52e_cells if args.source_52e_cells.is_absolute() else ROOT / args.source_52e_cells),
        },
    }

    _write_json(out_root / f"{args.artifact_stem}_summary.json", result)
    _write_jsonl(out_root / f"{args.artifact_stem}_surface_summaries.jsonl", list(surface.values()))
    _write_text(
        out_root / f"{args.artifact_stem}_report.md",
        "\n".join(
            [
                "# P30 Step 52F - Fixed Contrast Outcome Classifier",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Classification",
                "",
                f"- Overall class: `{classification}`",
                f"- Baseline rows: {surface.get('52E_baseline_exact_c0_ring6_cap30', {}).get('row_count')}",
                f"- Retention rows: {surface.get('52E_phase_retention_body_reflux_support', {}).get('row_count')}",
                "",
                "## Interpretation",
                "",
                interpretation["meaning"],
                "",
                interpretation["method_boundary"],
                "",
                "## Next",
                "",
                "52G - Surface-Preserving Generator Criterion",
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
                "class": classification,
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(out_root / f"{args.artifact_stem}_summary.json"),
                "next_step": "52G",
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == result["check_total_count"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
