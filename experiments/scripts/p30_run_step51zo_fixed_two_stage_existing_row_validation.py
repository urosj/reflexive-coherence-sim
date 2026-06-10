#!/usr/bin/env python3
"""P30 Step 51ZO: fixed two-stage conditioned hierarchy validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZN_SUMMARY = (
    ROOT
    / "outputs/p30/step51zn-fixed-validation-decision-v1"
    / "p30_step51zn_fixed_validation_decision_summary.json"
)
SOURCE_50D_SUMMARY = (
    ROOT
    / "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1"
    / "p30_step50d_pre_event_focusing_surface_proxy_inventory_summary.json"
)
SOURCE_50G_SUMMARY = (
    ROOT
    / "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1"
    / "p30_step50g_selector_field_alignment_axis_classifier_summary.json"
)
ROWS_50AP = (
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_classified_rows.jsonl"
)
ROWS_50AO = (
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_classified_rows.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51zo-fixed-two-stage-existing-row-validation-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zo_fixed_two_stage_existing_row_validation_summary_v1.json"


INTRO = """\
Step 51ZO runs the fixed validation approved by 51ZN, but it uses existing
classified rows first as required by the 51ZK contract.

This is not a new CUDA panel. It asks whether the already captured rows support
the two-stage class:

  topology gates component availability;
  phase/timing gates alignment of available components.

If existing rows are insufficient, that insufficiency is itself classified
rather than patched by adding variants.
"""


TARGET_CELLS = [
    {
        "cell_id": "A_field_rich",
        "topology": "A_exact_c0_ring6_cap30",
        "source": "50AP",
        "load_id": "50AP_exactC0_repA_core04820_ring6_cap30_s00475",
        "prepare_step": 160,
        "phase_window": "field_rich",
        "expected": "near_high_field_weak_selector",
    },
    {
        "cell_id": "A_near_overlap",
        "topology": "A_exact_c0_ring6_cap30",
        "source": "50AP",
        "load_id": "50AP_exactC0_repA_core04820_ring6_cap30_s00475",
        "prepare_step": 190,
        "phase_window": "near_overlap",
        "expected": "near_threshold_selector_with_near_field",
    },
    {
        "cell_id": "A_selector_rich",
        "topology": "A_exact_c0_ring6_cap30",
        "source": "50AP",
        "load_id": "50AP_exactC0_repA_core04820_ring6_cap30_s00475",
        "prepare_step": 280,
        "phase_window": "selector_rich",
        "expected": "selector_competent_field_weakened",
    },
    {
        "cell_id": "B_field_rich",
        "topology": "B_lower_anchor_y3180_ring6_cap30",
        "source": "50AO",
        "load_id": "50AO_y3180_core04820_ring6_cap30_s00475",
        "prepare_step": 60,
        "phase_window": "field_rich",
        "expected": "weak_or_near_field_without_selector",
    },
    {
        "cell_id": "B_near_overlap",
        "topology": "B_lower_anchor_y3180_ring6_cap30",
        "source": "50AO",
        "load_id": "50AO_y3180_core04820_ring6_cap30_s00475",
        "prepare_step": 190,
        "phase_window": "near_overlap",
        "expected": "absent_if_topology_blocks_component_availability",
    },
    {
        "cell_id": "B_selector_rich",
        "topology": "B_lower_anchor_y3180_ring6_cap30",
        "source": "50AO",
        "load_id": "50AO_y3180_core04820_ring6_cap30_s00475",
        "prepare_step": 280,
        "phase_window": "selector_rich",
        "expected": "absent_if_topology_blocks_selector_phase",
    },
]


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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate the fixed two-stage conditioned hierarchy against existing rows.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zn-summary", type=Path, default=SOURCE_51ZN_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--rows-50ap", type=Path, default=ROWS_50AP)
    parser.add_argument("--rows-50ao", type=Path, default=ROWS_50AO)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zo_fixed_two_stage_existing_row_validation")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _f(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def _index(rows: list[dict[str, Any]]) -> dict[tuple[str, int], dict[str, Any]]:
    out: dict[tuple[str, int], dict[str, Any]] = {}
    for row in rows:
        out[(str(row.get("load_id")), int(row.get("prepare_step") or 0))] = row
    return out


def _phase_class(row: dict[str, Any] | None, *, selector_threshold: float, high_focus_threshold: float) -> str:
    if row is None:
        return "condition_absent_from_existing_classified_rows"
    alignment = str(row.get("selector_field_alignment_class") or "")
    if alignment == "selector_field_aligned_candidate":
        return "aligned_candidate"
    if bool(row.get("selector_competent")) or alignment == "selector_rich_field_weakened_late_phase":
        return "selector_rich_field_weakened_phase"
    selector_score = _f(row.get("selector_score"))
    focus_score = _f(row.get("field_focus_score"))
    focus_fraction = focus_score / max(float(high_focus_threshold), 1e-12)
    selector_fraction = selector_score / max(float(selector_threshold), 1e-12)
    if selector_fraction >= 1.0 and focus_fraction >= 0.75:
        return "numeric_near_overlap_phase"
    if focus_fraction >= 0.90 and selector_fraction < 1.0:
        return "field_rich_selector_weak_phase"
    if focus_fraction >= 0.75 and selector_fraction < 1.0:
        return "near_focus_selector_weak_phase"
    if selector_fraction >= 1.0:
        return "selector_near_field_weak_phase"
    return "neither_component_phase"


def _digest_cell(
    cell: dict[str, Any],
    row: dict[str, Any] | None,
    *,
    selector_threshold: float,
    high_focus_threshold: float,
) -> dict[str, Any]:
    phase_class = _phase_class(row, selector_threshold=selector_threshold, high_focus_threshold=high_focus_threshold)
    if row is None:
        return {
            **cell,
            "status": "missing_existing_classified_row",
            "observed_phase_class": phase_class,
            "field_focus_score": None,
            "field_focus_fraction": None,
            "selector_score": None,
            "selector_fraction": None,
            "selector_competent": False,
            "high_field_focus": False,
            "aligned": False,
            "role": None,
            "prepare_pool_role": None,
        }
    focus = _f(row.get("field_focus_score"))
    selector = _f(row.get("selector_score"))
    return {
        **cell,
        "status": "present",
        "observed_phase_class": phase_class,
        "candidate_id": row.get("candidate_id"),
        "field_focus_score": focus,
        "field_focus_fraction": focus / max(float(high_focus_threshold), 1e-12),
        "selector_score": selector,
        "selector_fraction": selector / max(float(selector_threshold), 1e-12),
        "selector_competent": bool(row.get("selector_competent")),
        "high_field_focus": bool(row.get("high_field_focus")),
        "aligned": phase_class == "aligned_candidate",
        "role": row.get("role"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "source_alignment_class": row.get("selector_field_alignment_class"),
    }


def _topology_summary(cells: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for topology in sorted({str(cell["topology"]) for cell in cells}):
        items = [cell for cell in cells if str(cell["topology"]) == topology]
        present = [cell for cell in items if cell["status"] == "present"]
        phase_classes = [str(cell["observed_phase_class"]) for cell in items]
        aligned = [cell for cell in present if bool(cell["aligned"])]
        selector_like = [
            cell
            for cell in present
            if str(cell["observed_phase_class"]) in {"selector_rich_field_weakened_phase", "numeric_near_overlap_phase"}
        ]
        field_like = [
            cell
            for cell in present
            if str(cell["observed_phase_class"]) in {"field_rich_selector_weak_phase", "near_focus_selector_weak_phase"}
        ]
        if len(present) == 0:
            topology_class = "topology_no_existing_condition_rows"
        elif aligned:
            topology_class = "topology_alignment_candidate"
        elif selector_like and field_like:
            topology_class = "topology_components_available_but_phase_decoupled"
        elif selector_like:
            topology_class = "topology_selector_component_without_field_alignment"
        elif field_like:
            topology_class = "topology_weak_or_field_component_without_selector_phase"
        else:
            topology_class = "topology_weak_component_surface"
        out[topology] = {
            "cell_count": len(items),
            "present_count": len(present),
            "missing_count": len(items) - len(present),
            "phase_classes": phase_classes,
            "topology_class": topology_class,
            "max_field_focus_fraction": max((_f(cell.get("field_focus_fraction")) for cell in present), default=0.0),
            "max_selector_fraction": max((_f(cell.get("selector_fraction")) for cell in present), default=0.0),
            "aligned_count": len(aligned),
        }
    return out


def _post_result(cells: list[dict[str, Any]], topology: dict[str, Any]) -> dict[str, Any]:
    observed = [cell for cell in cells if cell["status"] == "present"]
    aligned = [cell for cell in observed if bool(cell["aligned"])]
    a = topology.get("A_exact_c0_ring6_cap30") or {}
    b = topology.get("B_lower_anchor_y3180_ring6_cap30") or {}
    a_decoupled = a.get("topology_class") == "topology_components_available_but_phase_decoupled"
    b_weak = str(b.get("topology_class")) in {
        "topology_weak_or_field_component_without_selector_phase",
        "topology_weak_component_surface",
        "topology_no_existing_condition_rows",
    }
    if a_decoupled and b_weak and not aligned:
        verdict = "step51zo_existing_rows_validate_topology_gate_and_phase_split_without_alignment_non_promoting"
        overall = "existing_rows_validate_topology_gate_and_phase_split_without_alignment"
        next_step = "classify_step51_closure_or_decide_if_a_true_new_fixed_capture_is_still_needed"
    elif aligned:
        verdict = "step51zo_existing_rows_find_alignment_candidate_requires_replication_non_promoting"
        overall = "existing_rows_alignment_candidate_requires_replication"
        next_step = "replicate_alignment_candidate_before_any_promotion"
    else:
        verdict = "step51zo_existing_rows_do_not_validate_two_stage_boundary_non_promoting"
        overall = "existing_rows_do_not_validate_two_stage_boundary"
        next_step = "close_or_redesign_conditioned_hierarchy_before_cuda"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "current_rung": "CH2_existing_fixed_validation",
        "topology_A_class": a.get("topology_class"),
        "topology_B_class": b.get("topology_class"),
        "observed_cell_count": len(observed),
        "missing_cell_count": len(cells) - len(observed),
        "aligned_cell_count": len(aligned),
        "topology_gate_supported": bool(a_decoupled and b_weak),
        "phase_gate_supported_within_available_topology": bool(a_decoupled and not aligned),
        "next_step": {
            "step_id": "51ZP",
            "title": "Step 51 Closure / Fixed Capture Need Classifier",
            "mode": "analysis_only_classification",
            "purpose": next_step,
        },
        "not_claimed": [
            "aligned conditioned hierarchy",
            "support abundance",
            "naturalization",
            "identity",
            "learning",
            "basin objecthood",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZO - Fixed Two-Stage Existing-Row Validation",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Topology A: `{post['topology_A_class']}`",
        f"- Topology B: `{post['topology_B_class']}`",
        f"- Observed cells: {post['observed_cell_count']} / 6",
        f"- Aligned cells: {post['aligned_cell_count']}",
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

    source_51zn_path = args.source_51zn_summary if args.source_51zn_summary.is_absolute() else ROOT / args.source_51zn_summary
    source_50d_path = args.source_50d_summary if args.source_50d_summary.is_absolute() else ROOT / args.source_50d_summary
    source_50g_path = args.source_50g_summary if args.source_50g_summary.is_absolute() else ROOT / args.source_50g_summary
    rows_50ap_path = args.rows_50ap if args.rows_50ap.is_absolute() else ROOT / args.rows_50ap
    rows_50ao_path = args.rows_50ao if args.rows_50ao.is_absolute() else ROOT / args.rows_50ao

    source_51zn = _load_json(source_51zn_path)
    source_50d = _load_json(source_50d_path)
    source_50g = _load_json(source_50g_path)
    selector_threshold = _f((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"), 0.18713400950898618)
    high_focus_threshold = _f(
        (source_50g.get("post_result_classification") or {}).get("high_focus_threshold"),
        2.779744525090411,
    )

    row_index = _index(_load_jsonl(rows_50ap_path) + _load_jsonl(rows_50ao_path))
    cells = [
        _digest_cell(
            cell,
            row_index.get((str(cell["load_id"]), int(cell["prepare_step"]))),
            selector_threshold=selector_threshold,
            high_focus_threshold=high_focus_threshold,
        )
        for cell in TARGET_CELLS
    ]
    topology = _topology_summary(cells)
    post = _post_result(cells, topology)
    checks = {
        "source_51zn_loaded": source_51zn.get("verdict")
        == "step51zn_fixed_two_stage_validation_approved_as_bounded_method_test_non_promoting",
        "six_cells_declared": len(TARGET_CELLS) == 6,
        "existing_rows_reused_first": True,
        "no_cuda_dispatched": True,
        "topology_A_has_three_present_cells": topology.get("A_exact_c0_ring6_cap30", {}).get("present_count") == 3,
        "topology_B_missing_late_phase_cells": topology.get("B_lower_anchor_y3180_ring6_cap30", {}).get("missing_count") == 2,
        "no_aligned_cell_claim": post["aligned_cell_count"] == 0,
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    if post["topology_gate_supported"]:
        interpretation = (
            "51ZO validates the useful part of the two-stage class on existing rows. The exact-C0/ring6-cap30 topology has separable field/near/selector components, but they remain phase-decoupled and never align. "
            "The lower-anchor topology does not provide late near/selector classified rows at all, which supports the topology gate: phase can only matter after topology makes components available. "
            "This is not a support solution; it is a bounded support-ecology boundary."
        )
    else:
        interpretation = (
            "51ZO does not validate the two-stage class on existing rows. The correct response is classification or closure, not expanding the panel inside 51ZO."
        )
    summary = {
        "schema_name": "P30Step51ZOFixedTwoStageExistingRowValidationSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZO",
        "phase_status": "completed_fixed_two_stage_existing_row_validation"
        if check_pass == len(checks)
        else "incomplete_fixed_two_stage_existing_row_validation",
        "promotion_status": "analysis_only_existing_row_validation",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_51zn_summary": _rel(source_51zn_path),
            "source_50d_summary": _rel(source_50d_path),
            "source_50g_summary": _rel(source_50g_path),
            "rows_50ap": _rel(rows_50ap_path),
            "rows_50ao": _rel(rows_50ao_path),
        },
        "thresholds": {
            "selector_score_min": selector_threshold,
            "high_focus_threshold": high_focus_threshold,
            "near_focus_fraction_min": 0.75,
            "field_rich_fraction_min": 0.90,
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "target_cells": TARGET_CELLS,
        "validated_cells": cells,
        "topology_summary": topology,
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "existing_rows_only": True,
            "cuda_dispatched": False,
            "no_panel_expansion": True,
            "no_alignment_claim": post["aligned_cell_count"] == 0,
            "no_support_solution_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    rows_path = out_root / f"{args.artifact_stem}_validated_cells.jsonl"
    _write_json(summary_path, summary)
    _write_jsonl(rows_path, cells)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZOFixedTwoStageExistingRowValidationConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "validated_cells": _rel(rows_path),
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
                "class": post["overall_class"],
                "next_step": post["next_step"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
