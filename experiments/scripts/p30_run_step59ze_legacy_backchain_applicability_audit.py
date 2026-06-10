#!/usr/bin/env python3
"""P30 Step 59ZE: test the 59ZD backchain against eligible legacy runs."""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path
from typing import Any


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from p30_run_step59r_cm4_edge_trajectory_timing_audit import _threshold_from_58j  # noqa: E402
from p30_run_step59zd_gate_time_mass_arrival_generator_backchain import (  # noqa: E402
    _apply_backchain_condition,
    _row_backchain,
)


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step59ze-legacy-backchain-applicability-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step59ze_legacy_backchain_applicability_audit_summary_v1.json"
SOURCE_58J = (
    ROOT
    / "outputs/p30/step58j-subregion-balance-route-classifier-v1"
    / "p30_step58j_subregion_balance_route_classifier_summary.json"
)
SOURCE_59ZD = (
    ROOT
    / "outputs/p30/step59zd-gate-time-mass-arrival-generator-backchain-v1"
    / "p30_step59zd_gate_time_mass_arrival_generator_backchain_summary.json"
)


INTRO = """\
Step 59ZE tests whether the 59ZD backchain can be applied to legacy runs.

The fixed 59ZD condition is:

  preloaded band at step80
  + sufficient 80->85 material arrival
  + retained edge margin
  + gate opposition

This step scans eligible existing outputs under outputs/p30. A row is eligible
only if its summary provides:

  field_dump
  source_masks_npz
  loaded_mask_key

The test uses unique field-dump instances, fixed 59ZD thresholds, and no CUDA.
The purpose is to see whether the backchain is a reusable historical class or
only a narrow restatement of the rows that created it.
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Audit eligible legacy rows against the 59ZD backchain.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-58j", type=Path, default=SOURCE_58J)
    parser.add_argument("--source-59zd", type=Path, default=SOURCE_59ZD)
    parser.add_argument("--scan-root", type=Path, default=ROOT / "outputs/p30")
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--artifact-stem", default="p30_step59ze_legacy_backchain_applicability_audit")
    parser.add_argument("--background", type=float, default=0.45)
    parser.add_argument("--inner-radius", type=int, default=10)
    parser.add_argument("--outer-radius", type=int, default=20)
    parser.add_argument("--mass-floor-threshold", type=float, default=6.0)
    parser.add_argument("--edge-margin-threshold", type=float, default=-1.0e-8)
    parser.add_argument("--pre-step", type=int, default=80)
    parser.add_argument("--gate-step", type=int, default=85)
    parser.add_argument("--start-step", type=int, default=65)
    parser.add_argument("--step-stride", type=int, default=5)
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


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, sort_keys=True) + "\n")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _post(summary: dict[str, Any]) -> dict[str, Any]:
    return summary.get("post_result_classification") or {}


def _summary_rows(summary: dict[str, Any]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    post = _post(summary)
    for key in ("prepare_runs", "runs", "rows"):
        items = summary.get(key) or post.get(key) or []
        if isinstance(items, list):
            rows.extend(row for row in items if isinstance(row, dict))
    return rows


def _infer_step_id(summary_path: Path) -> str:
    for part in summary_path.parts:
        if part.startswith("step"):
            return part
    return "unknown_step"


def _collect_candidates(scan_root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    candidates: dict[str, dict[str, Any]] = {}
    excluded: list[dict[str, Any]] = []
    for summary_path in sorted(scan_root.glob("step*/**/*summary.json")):
        try:
            summary = _load_json(summary_path)
        except Exception as exc:  # noqa: BLE001
            excluded.append({"summary_path": _rel(summary_path), "reason": f"summary_load_failed:{exc}"})
            continue
        for row in _summary_rows(summary):
            required = ["field_dump", "source_masks_npz", "loaded_mask_key"]
            if not all(row.get(key) for key in required):
                continue
            field_dump = _repo(str(row["field_dump"]))
            masks = _repo(str(row["source_masks_npz"]))
            if not field_dump.exists() or not masks.exists():
                excluded.append(
                    {
                        "summary_path": _rel(summary_path),
                        "row_id": row.get("row_id"),
                        "reason": "missing_field_dump_or_masks",
                        "field_dump": _rel(field_dump),
                        "source_masks_npz": _rel(masks),
                    }
                )
                continue
            key = _rel(field_dump)
            if key in candidates:
                candidates[key]["duplicate_summaries"].append(_rel(summary_path))
                continue
            candidates[key] = {
                **row,
                "row_id": row.get("row_id") or key,
                "field_dump": key,
                "source_masks_npz": _rel(masks),
                "loaded_mask_key": row["loaded_mask_key"],
                "source_summary": _rel(summary_path),
                "source_step": _infer_step_id(summary_path),
                "duplicate_summaries": [],
            }
    return list(candidates.values()), excluded


def _class_from_row(row: dict[str, Any]) -> str:
    if row.get("backchain_class") == "backchain_condition_pass":
        return "legacy_backchain_pass"
    if row.get("backchain_class") == "near_backchain_condition":
        return "legacy_near_backchain"
    parts = row.get("backchain_parts") or {}
    if parts.get("preloaded_band") and not parts.get("sufficient_gate_arrival"):
        return "legacy_preload_without_sufficient_arrival"
    if parts.get("sufficient_gate_arrival") and not parts.get("preloaded_band"):
        return "legacy_arrival_without_preload"
    if parts.get("margin_retained") and parts.get("gate_opposition"):
        return "legacy_relation_scaffold_without_material_condition"
    return "legacy_backchain_absent"


def _pass_surface_class(row: dict[str, Any], original_positive_ids: set[str]) -> str:
    row_id = str(row.get("row_id"))
    if row_id in original_positive_ids:
        return "original_positive_or_reproduction"
    if "baseline_exact_c0_ring6_cap30" in row_id:
        return "baseline_antecedent_positive_surface"
    return "new_legacy_pass_surface"


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    if out_root.exists() and args.allow_overwrite:
        shutil.rmtree(out_root)
    out_root.mkdir(parents=True, exist_ok=True)

    source_58j = _load_json(args.source_58j)
    source_59zd = _load_json(args.source_59zd)
    p58j = _post(source_58j)
    p59zd = _post(source_59zd)
    turning_threshold = _threshold_from_58j(p58j)
    thresholds = dict((p59zd.get("backchain_condition") or {}).get("thresholds") or {})
    original_positive_ids = {str(row.get("row_id")) for row in p59zd.get("historical_rows") or []}
    candidates, excluded = _collect_candidates(args.scan_root if args.scan_root.is_absolute() else ROOT / args.scan_root)
    audited: list[dict[str, Any]] = []
    failed: list[dict[str, Any]] = []
    for candidate in candidates:
        try:
            row = _row_backchain(candidate, args=args, turning_threshold=turning_threshold, cohort="legacy")
            row = _apply_backchain_condition(row, thresholds)
            row.update(
                {
                    "source_summary": candidate.get("source_summary"),
                    "source_step": candidate.get("source_step"),
                    "duplicate_summaries": candidate.get("duplicate_summaries") or [],
                    "legacy_backchain_class": _class_from_row(row),
                }
            )
            audited.append(row)
        except Exception as exc:  # noqa: BLE001
            failed.append(
                {
                    "row_id": candidate.get("row_id"),
                    "source_summary": candidate.get("source_summary"),
                    "field_dump": candidate.get("field_dump"),
                    "reason": repr(exc),
                }
            )
    class_counts: dict[str, int] = {}
    source_step_counts: dict[str, dict[str, int]] = {}
    for row in audited:
        klass = row["legacy_backchain_class"]
        class_counts[klass] = class_counts.get(klass, 0) + 1
        step = str(row.get("source_step"))
        if step not in source_step_counts:
            source_step_counts[step] = {"total": 0, "pass": 0, "near": 0}
        source_step_counts[step]["total"] += 1
        if klass == "legacy_backchain_pass":
            source_step_counts[step]["pass"] += 1
        if klass == "legacy_near_backchain":
            source_step_counts[step]["near"] += 1

    pass_rows = [row for row in audited if row["legacy_backchain_class"] == "legacy_backchain_pass"]
    near_rows = [row for row in audited if row["legacy_backchain_class"] == "legacy_near_backchain"]
    for row in pass_rows:
        row["pass_surface_class"] = _pass_surface_class(row, original_positive_ids)
    pass_surface_counts: dict[str, int] = {}
    for row in pass_rows:
        klass = row["pass_surface_class"]
        pass_surface_counts[klass] = pass_surface_counts.get(klass, 0) + 1
    novel_pass_rows = [row for row in pass_rows if row.get("pass_surface_class") == "new_legacy_pass_surface"]
    if novel_pass_rows:
        overall_class = "legacy_backchain_generalizes_to_new_pass_surfaces"
        verdict = "step59ze_legacy_backchain_generalizes_to_new_pass_surfaces_non_promoting"
    elif pass_rows and near_rows:
        overall_class = "legacy_backchain_reproduces_known_positive_surface_with_near_component_families"
        verdict = "step59ze_legacy_backchain_reproduces_known_positive_surface_with_near_component_families_non_promoting"
    elif pass_rows:
        overall_class = "legacy_backchain_reproduces_known_positive_surface_only"
        verdict = "step59ze_legacy_backchain_reproduces_known_positive_surface_only_non_promoting"
    else:
        overall_class = "legacy_backchain_not_observed"
        verdict = "step59ze_legacy_backchain_not_observed_non_promoting"

    checks = {
        "analysis_only": True,
        "source_59zd_expected_class": p59zd.get("overall_class")
        == "backchain_condition_refined_by_fresh_near_drain_row",
        "thresholds_loaded": all(
            key in thresholds
            for key in [
                "historical_min_band_mass80",
                "historical_min_mass_delta_80_85",
            ]
        ),
        "eligible_candidates_found": len(candidates) > 0,
        "audited_rows_found": len(audited) > 0,
        "no_cuda": True,
    }
    result = {
        "schema_name": "P30Step59ZELegacyBackchainApplicabilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-06-01",
        "intro": INTRO,
        "phase_status": "completed_analysis_only_legacy_backchain_audit",
        "verdict": verdict,
        "post_result_classification": {
            "overall_class": overall_class,
            "backchain_condition": p59zd.get("backchain_condition"),
            "candidate_count": len(candidates),
            "audited_count": len(audited),
            "failed_count": len(failed),
            "excluded_count": len(excluded),
            "class_counts": class_counts,
            "source_step_counts": source_step_counts,
            "original_positive_ids": sorted(original_positive_ids),
            "pass_surface_counts": pass_surface_counts,
            "pass_rows": pass_rows,
            "novel_pass_rows": novel_pass_rows,
            "near_rows": near_rows,
            "audited_rows": audited,
            "failed_rows": failed,
            "excluded_rows": excluded[:100],
            "interpretation": (
                "59ZE applies the fixed 59ZD backchain to eligible existing field dumps. It tests reuse, "
                "not promotion. Pass rows are separated into original/reproduction, antecedent positive "
                "surface, and genuinely new pass surfaces so repeated evidence is not mistaken for broad "
                "generalization."
            ),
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
            "source_58j": _rel(args.source_58j),
            "source_59zd": _rel(args.source_59zd),
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    rows_path = out_root / f"{args.artifact_stem}_audited_rows.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, result)
    _write_jsonl(rows_path, audited)
    _write_json(args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config, result)
    _write_text(
        report_path,
        "\n".join(
            [
                "# P30 Step 59ZE - Legacy Backchain Applicability Audit",
                "",
                "## Verdict",
                "",
                verdict,
                "",
                "## Class",
                "",
                overall_class,
                "",
                "## Counts",
                "",
                f"- Candidates: {len(candidates)}",
                f"- Audited: {len(audited)}",
                f"- Failed: {len(failed)}",
                f"- Pass rows: {len(pass_rows)}",
                f"- Near rows: {len(near_rows)}",
                f"- Checks: {result['check_pass_count']} / {result['check_total_count']}",
                "",
                "CUDA: none; analysis-only over existing field dumps.",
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
                "candidate_count": len(candidates),
                "audited_count": len(audited),
                "pass_count": len(pass_rows),
                "near_count": len(near_rows),
                "check_pass_count": result["check_pass_count"],
                "check_total_count": result["check_total_count"],
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if result["check_pass_count"] == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
