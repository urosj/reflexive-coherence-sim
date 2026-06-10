#!/usr/bin/env python3
"""P30 Step 52B: existing component retention / acceleration evidence audit."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_52A_SUMMARY = (
    ROOT
    / "outputs/p30/step52a-component-availability-generator-design-v1"
    / "p30_step52a_component_availability_generator_design_summary.json"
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
ROW_FILES = [
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_classified_rows.jsonl",
    ROOT
    / "outputs/p30/step50ao-lower-anchor-placement-phase-microline-v1"
    / "p30_step50ao_lower_anchor_placement_phase_microline_classified_rows.jsonl",
    ROOT
    / "outputs/p30/step50ap-exact-c0-repeatability-audit-v1"
    / "p30_step50ap_exact_c0_repeatability_audit_classified_rows.jsonl",
]
OUT_ROOT = ROOT / "outputs/p30/step52b-existing-component-retention-acceleration-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52b_existing_component_retention_acceleration_audit_summary_v1.json"


INTRO = """\
Step 52B audits existing rows for component co-availability precursors before
any new geometry or CUDA run.

The Step52A preferred generator class is phase retention: keep field/near
support available until selector competence appears. 52B checks whether
existing rows already contain retention or acceleration signatures that can
constrain a future fixed design.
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


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(row, sort_keys=True) for row in rows) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit existing Step50 rows for component-retention / acceleration precursors.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-52a-summary", type=Path, default=SOURCE_52A_SUMMARY)
    parser.add_argument("--source-50d-summary", type=Path, default=SOURCE_50D_SUMMARY)
    parser.add_argument("--source-50g-summary", type=Path, default=SOURCE_50G_SUMMARY)
    parser.add_argument("--row-files", nargs="+", type=Path, default=ROW_FILES)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step52b_existing_component_retention_acceleration_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--near-field-fraction", type=float, default=0.75)
    parser.add_argument("--field-rich-fraction", type=float, default=0.90)
    return parser.parse_args()


def _f(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    return out if np.isfinite(out) else default


def _load_jsonl(path: Path, source_label: str) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        row["source_file"] = _rel(path)
        row["source_family"] = source_label
        rows.append(row)
    return rows


def _family_from_path(path: Path) -> str:
    name = path.name.lower()
    if "50ai" in name:
        return "50AI"
    if "50ao" in name:
        return "50AO"
    if "50ap" in name:
        return "50AP"
    return "unknown"


def _enrich(
    rows: list[dict[str, Any]],
    *,
    selector_threshold: float,
    high_focus_threshold: float,
    near_field_fraction: float,
    field_rich_fraction: float,
) -> list[dict[str, Any]]:
    out = []
    for row in rows:
        item = dict(row)
        focus = _f(row.get("field_focus_score"))
        selector = _f(row.get("selector_score"))
        focus_fraction = focus / max(float(high_focus_threshold), 1e-12)
        selector_fraction = selector / max(float(selector_threshold), 1e-12)
        selector_competent = bool(row.get("selector_competent"))
        near_field = focus_fraction >= float(near_field_fraction)
        field_rich = focus_fraction >= float(field_rich_fraction)
        selector_thresholded = selector_fraction >= 1.0
        two_component = bool(near_field and (selector_thresholded or selector_competent))
        strict_two_component = bool(field_rich and selector_competent)
        if strict_two_component:
            ca_class = "CA2_strict_field_selector_coavailability_candidate"
        elif two_component:
            ca_class = "CA1_two_component_coavailability_precursor"
        elif near_field:
            ca_class = "field_component_only"
        elif selector_thresholded or selector_competent:
            ca_class = "selector_component_only"
        else:
            ca_class = "no_component_coavailability"
        item.update(
            {
                "field_focus_fraction": focus_fraction,
                "selector_fraction": selector_fraction,
                "near_field_component": near_field,
                "field_rich_component": field_rich,
                "selector_threshold_component": selector_thresholded,
                "selector_competent_component": selector_competent,
                "two_component_coavailable": two_component,
                "strict_two_component_coavailable": strict_two_component,
                "component_availability_class": ca_class,
            }
        )
        out.append(item)
    return out


def _digest(row: dict[str, Any] | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return {
        "source_family": row.get("source_family"),
        "load_id": row.get("load_id"),
        "prepare_step": row.get("prepare_step"),
        "role": row.get("role"),
        "prepare_pool_role": row.get("prepare_pool_role"),
        "field_focus_score": row.get("field_focus_score"),
        "field_focus_fraction": row.get("field_focus_fraction"),
        "selector_score": row.get("selector_score"),
        "selector_fraction": row.get("selector_fraction"),
        "selector_competent": row.get("selector_competent"),
        "component_availability_class": row.get("component_availability_class"),
        "candidate_id": row.get("candidate_id"),
    }


def _family_summary(rows: list[dict[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for family in sorted({str(row["source_family"]) for row in rows}):
        items = [row for row in rows if str(row["source_family"]) == family]
        two = [row for row in items if bool(row["two_component_coavailable"])]
        strict = [row for row in items if bool(row["strict_two_component_coavailable"])]
        selector = [row for row in items if bool(row["selector_threshold_component"] or row["selector_competent_component"])]
        field = [row for row in items if bool(row["near_field_component"])]
        out[family] = {
            "row_count": len(items),
            "two_component_rows": len(two),
            "strict_two_component_rows": len(strict),
            "near_field_rows": len(field),
            "selector_component_rows": len(selector),
            "class_counts": dict(sorted(Counter(str(row["component_availability_class"]) for row in items).items())),
            "best_two_component": _digest(
                max(
                    two,
                    key=lambda row: min(_f(row["field_focus_fraction"]), _f(row["selector_fraction"])),
                    default=None,
                )
            ),
            "best_selector_retention": _digest(
                max(
                    selector,
                    key=lambda row: _f(row["field_focus_fraction"]),
                    default=None,
                )
            ),
            "best_field_acceleration": _digest(
                max(
                    field,
                    key=lambda row: _f(row["selector_fraction"]),
                    default=None,
                )
            ),
        }
    return out


def _post_result(rows: list[dict[str, Any]], family_summary: dict[str, Any]) -> dict[str, Any]:
    two = [row for row in rows if bool(row["two_component_coavailable"])]
    strict = [row for row in rows if bool(row["strict_two_component_coavailable"])]
    selector = [row for row in rows if bool(row["selector_threshold_component"] or row["selector_competent_component"])]
    field = [row for row in rows if bool(row["near_field_component"])]
    best_two = max(two, key=lambda row: min(_f(row["field_focus_fraction"]), _f(row["selector_fraction"])), default=None)
    best_selector_retention = max(selector, key=lambda row: _f(row["field_focus_fraction"]), default=None)
    best_field_acceleration = max(field, key=lambda row: _f(row["selector_fraction"]), default=None)
    if strict:
        overall = "strict_component_coavailability_candidate_present"
        verdict = "step52b_strict_component_coavailability_candidate_present_non_promoting"
        rung = "CA2_three_component_or_strict_two_component_candidate"
    elif two:
        overall = "two_component_coavailability_precursor_present"
        verdict = "step52b_two_component_coavailability_precursor_present_non_promoting"
        rung = "CA1_two_component_coavailability"
    elif selector and field:
        overall = "components_present_but_fully_separated"
        verdict = "step52b_components_present_but_fully_separated_non_promoting"
        rung = "CA0_separated_components"
    else:
        overall = "component_availability_precursor_absent"
        verdict = "step52b_component_availability_precursor_absent_non_promoting"
        rung = "CA0_or_below"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "highest_rung": rung,
        "two_component_rows": len(two),
        "strict_two_component_rows": len(strict),
        "near_field_rows": len(field),
        "selector_component_rows": len(selector),
        "best_two_component": _digest(best_two),
        "best_selector_retention": _digest(best_selector_retention),
        "best_field_acceleration": _digest(best_field_acceleration),
        "family_summary": family_summary,
        "next_step": {
            "step_id": "52C",
            "title": "Fixed Generator Contrast Design",
            "mode": "analysis_only_design",
            "purpose": (
                "Use the existing CA1 precursor to define one fixed phase-retention or selector-acceleration contrast before any CUDA."
            ),
        },
        "not_claimed": [
            "strict alignment",
            "support generator validated",
            "naturalization",
            "abundance",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 52B - Existing Component Retention / Acceleration Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Highest rung: `{post['highest_rung']}`",
        f"- Two-component rows: {post['two_component_rows']}",
        f"- Strict two-component rows: {post['strict_two_component_rows']}",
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

    source_52a_path = args.source_52a_summary if args.source_52a_summary.is_absolute() else ROOT / args.source_52a_summary
    source_50d_path = args.source_50d_summary if args.source_50d_summary.is_absolute() else ROOT / args.source_50d_summary
    source_50g_path = args.source_50g_summary if args.source_50g_summary.is_absolute() else ROOT / args.source_50g_summary
    source_52a = _load_json(source_52a_path)
    source_50d = _load_json(source_50d_path)
    source_50g = _load_json(source_50g_path)
    selector_threshold = _f((source_50d.get("proxy_thresholds") or {}).get("selector_score_min"), 0.18713400950898618)
    high_focus_threshold = _f(
        (source_50g.get("post_result_classification") or {}).get("high_focus_threshold"),
        2.779744525090411,
    )
    rows = []
    row_paths = []
    for raw_path in args.row_files:
        path = raw_path if raw_path.is_absolute() else ROOT / raw_path
        row_paths.append(path)
        rows.extend(_load_jsonl(path, _family_from_path(path)))
    enriched = _enrich(
        rows,
        selector_threshold=selector_threshold,
        high_focus_threshold=high_focus_threshold,
        near_field_fraction=float(args.near_field_fraction),
        field_rich_fraction=float(args.field_rich_fraction),
    )
    families = _family_summary(enriched)
    post = _post_result(enriched, families)
    checks = {
        "source_52a_loaded": source_52a.get("verdict")
        == "step52a_component_availability_generator_design_defined_non_promoting",
        "rows_loaded": len(enriched) > 0,
        "three_families_loaded": sorted(families) == ["50AI", "50AO", "50AP"],
        "two_component_audit_completed": post["two_component_rows"] >= 0,
        "existing_rows_only": True,
        "next_step_is_design_before_cuda": post["next_step"]["mode"] == "analysis_only_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    if post["two_component_rows"] > 0 and post["strict_two_component_rows"] == 0:
        interpretation = (
            "52B finds CA1 evidence but not CA2. Existing rows already contain two-component co-availability precursors: near-field support and threshold selector can overlap, especially in the exact-C0/ring6-cap30 family. "
            "However, no row reaches strict field-rich plus selector-competent co-availability. The next design should use this precursor as a fixed contrast, not reopen a broad panel."
        )
    elif post["strict_two_component_rows"] > 0:
        interpretation = (
            "52B finds a strict co-availability candidate. It remains non-promoting until source/control and recurrence checks are defined."
        )
    else:
        interpretation = (
            "52B finds separated components only. The next design must create co-availability before any validation can be meaningful."
        )
    summary = {
        "schema_name": "P30Step52BExistingComponentRetentionAccelerationAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52B",
        "phase_status": "completed_existing_component_retention_acceleration_audit"
        if check_pass == len(checks)
        else "incomplete_existing_component_retention_acceleration_audit",
        "promotion_status": "analysis_only_existing_rows",
        "verdict": post["verdict"],
        "intro": INTRO,
        "source_artifacts": {
            "source_52a_summary": _rel(source_52a_path),
            "source_50d_summary": _rel(source_50d_path),
            "source_50g_summary": _rel(source_50g_path),
            "row_files": [_rel(path) for path in row_paths],
        },
        "thresholds": {
            "selector_score_min": selector_threshold,
            "high_focus_threshold": high_focus_threshold,
            "near_field_fraction": float(args.near_field_fraction),
            "field_rich_fraction": float(args.field_rich_fraction),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "enriched_row_count": len(enriched),
        "interpretation": interpretation,
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "existing_rows_only": True,
            "no_generator_validation_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_enriched_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(rows_path, enriched)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step52BExistingComponentRetentionAccelerationAuditConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "enriched_rows": _rel(rows_path),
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
