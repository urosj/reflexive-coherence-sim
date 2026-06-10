#!/usr/bin/env python3
"""P30 Step 51Y: A1 singleton comparator-anchor availability audit."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51X_SUMMARY = (
    ROOT
    / "outputs/p30/step51x-recurrent-singleton-quality-comparator-design-v1"
    / "p30_step51x_recurrent_singleton_quality_comparator_design_summary.json"
)
SOURCE_50AI_MANIFEST = (
    ROOT
    / "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1"
    / "p30_step50ai_mature_focus_selector_lift_micro_panel_manifest.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51y-a1-singleton-comparator-anchor-availability-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51y_a1_singleton_comparator_anchor_availability_audit_summary_v1.json"


INTRO = """\
Step 51Y audits whether existing 50AI artifacts contain declared comparator
anchors for the A1r singleton quality comparison defined in Step 51X.

This is still not extraction and not CUDA. It asks only whether comparator
masks exist with enough authority to support a fixed offline comparison.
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
        description="Audit source-mask comparator-anchor availability for recurrent A1 singleton support.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51x-summary", type=Path, default=SOURCE_51X_SUMMARY)
    parser.add_argument("--source-50ai-manifest", type=Path, default=SOURCE_50AI_MANIFEST)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51y_a1_singleton_comparator_anchor_availability_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    parser.add_argument("--max-jaccard", type=float, default=0.25)
    parser.add_argument("--min-comparator-area", type=int, default=16)
    parser.add_argument("--min-comparator-roles", type=int, default=2)
    return parser.parse_args()


def _mask_role(key: str) -> str | None:
    if key.startswith("active_null_") and key.endswith("_mask"):
        return "active_null_body"
    if key == "local_null_west_A_mask":
        return "same_family_shifted_local_null_body"
    if key == "local_null_east_B_mask":
        return "local_null_base_body"
    if key.startswith("proposal_") and key.endswith("_body_mask"):
        return "proposal_body"
    if key.startswith("proposal_") and key.endswith("_peak_mask"):
        return "proposal_peak"
    if key.startswith("corridor_") and key.endswith("_mask"):
        return "corridor_support"
    if key == "shared_body_mask":
        return "shared_body"
    return None


def _jaccard(a: np.ndarray, b: np.ndarray) -> float:
    inter = int(np.logical_and(a, b).sum())
    union = int(np.logical_or(a, b).sum())
    return float(inter / union) if union else 0.0


def _load_masks(path: Path) -> dict[str, np.ndarray]:
    with np.load(path) as data:
        return {key: np.asarray(data[key]).astype(bool) for key in data.files}


def _candidate_rows(
    run: dict[str, Any],
    masks: dict[str, np.ndarray],
    *,
    max_jaccard: float,
    min_comparator_area: int,
) -> list[dict[str, Any]]:
    primary_key = run.get("loaded_mask_key")
    primary = masks.get(primary_key or "")
    if primary is None:
        return []
    candidates: list[dict[str, Any]] = []
    for key, mask in masks.items():
        if key == primary_key:
            continue
        if run.get("load_id") and str(run["load_id"]) in key:
            continue
        role = _mask_role(key)
        if role is None:
            continue
        area = int(mask.sum())
        jac = _jaccard(primary, mask)
        if area < min_comparator_area:
            status = "too_small"
        elif jac > max_jaccard:
            status = "overlaps_primary"
        else:
            status = "available"
        candidates.append(
            {
                "row_id": run.get("row_id"),
                "load_id": run.get("load_id"),
                "seed": run.get("seed"),
                "primary_mask_key": primary_key,
                "primary_area_px": int(primary.sum()),
                "comparator_key": key,
                "comparator_role": role,
                "comparator_area_px": area,
                "jaccard_with_primary": jac,
                "authority": "declared_source_mask_key_role_inferred_from_key",
                "status": status,
            }
        )
    candidates.sort(key=lambda item: (item["status"] != "available", item["comparator_role"], item["comparator_key"]))
    return candidates


def _next_step(all_rows_available: bool) -> dict[str, str]:
    if all_rows_available:
        return {
            "step_id": "51Z",
            "title": "A1 Singleton Quality Comparator Offline Extraction",
            "mode": "analysis_only_existing_dumps",
            "purpose": (
                "Use existing 50AI field dumps and source-mask comparator anchors to classify primary-vs-comparator singleton quality."
            ),
            "cuda_gate": "No CUDA needed unless later fixed-row context capture is required.",
        }
    return {
        "step_id": "51Z",
        "title": "A1 Comparator Capture Minimal Row Design",
        "mode": "analysis_only_design",
        "purpose": "Define the smallest fixed-row capture needed to make comparator anchors available.",
        "cuda_gate": "CUDA only for fixed-row context capture, not search.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51Y - A1 Singleton Comparator Anchor Availability Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Runs audited: {post['runs_audited']}",
        f"- Rows with enough comparators: {post['rows_with_enough_comparator_roles']}",
        f"- Unique available comparator roles: {', '.join(post['available_comparator_roles'])}",
        "",
        "## Class",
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
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_51x_path = args.source_51x_summary if args.source_51x_summary.is_absolute() else ROOT / args.source_51x_summary
    source_50ai_path = args.source_50ai_manifest if args.source_50ai_manifest.is_absolute() else ROOT / args.source_50ai_manifest
    source_51x = _load_json(source_51x_path)
    manifest = _load_json(source_50ai_path)
    runs = [run for run in manifest.get("runs", []) if run.get("status") == "pass"]

    mask_cache: dict[str, dict[str, np.ndarray]] = {}
    candidate_rows: list[dict[str, Any]] = []
    row_summaries: list[dict[str, Any]] = []
    for run in runs:
        source_masks = run.get("source_masks_npz")
        source_masks_path = ROOT / source_masks if source_masks else None
        if source_masks_path is None or not source_masks_path.exists():
            row_summaries.append(
                {
                    "row_id": run.get("row_id"),
                    "load_id": run.get("load_id"),
                    "status": "missing_source_masks",
                    "available_comparator_role_count": 0,
                    "available_comparator_roles": [],
                }
            )
            continue
        if source_masks not in mask_cache:
            mask_cache[source_masks] = _load_masks(source_masks_path)
        candidates = _candidate_rows(
            run,
            mask_cache[source_masks],
            max_jaccard=args.max_jaccard,
            min_comparator_area=args.min_comparator_area,
        )
        candidate_rows.extend(candidates)
        available = [item for item in candidates if item["status"] == "available"]
        roles = sorted(set(item["comparator_role"] for item in available))
        row_summaries.append(
            {
                "row_id": run.get("row_id"),
                "load_id": run.get("load_id"),
                "seed": run.get("seed"),
                "status": "completed",
                "primary_mask_key": run.get("loaded_mask_key"),
                "source_masks_npz": source_masks,
                "available_comparator_count": len(available),
                "available_comparator_role_count": len(roles),
                "available_comparator_roles": roles,
                "has_enough_comparator_roles": len(roles) >= args.min_comparator_roles,
            }
        )

    role_counts = Counter(
        item["comparator_role"] for item in candidate_rows if item.get("status") == "available"
    )
    rows_with_enough = sum(1 for row in row_summaries if row.get("has_enough_comparator_roles"))
    all_rows_available = bool(row_summaries) and rows_with_enough == len(row_summaries)
    next_step = _next_step(all_rows_available)
    post = {
        "class": (
            "source_mask_comparator_anchors_available_for_offline_a1_quality_audit"
            if all_rows_available
            else "source_mask_comparator_anchors_incomplete_for_a1_quality_audit"
        ),
        "authority_class": "declared_source_mask_key_role_inferred_from_key",
        "runs_audited": len(row_summaries),
        "rows_with_enough_comparator_roles": rows_with_enough,
        "available_comparator_roles": sorted(role_counts),
        "available_comparator_role_counts": dict(sorted(role_counts.items())),
        "next_step": next_step,
        "not_claimed": [
            "quality-separated singleton support",
            "native abundance",
            "naturalization",
        ],
    }
    checks = {
        "source_51x_loaded": source_51x.get("verdict") == "step51x_recurrent_singleton_quality_comparator_design_defined_non_promoting",
        "manifest_runs_loaded": len(runs) > 0,
        "primary_masks_available": all(row.get("primary_mask_key") for row in row_summaries),
        "comparator_roles_found": len(role_counts) >= args.min_comparator_roles,
        "all_rows_have_enough_comparator_roles": all_rows_available,
        "next_step_is_offline_extraction_if_available": next_step["step_id"] == "51Z",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))

    summary = {
        "schema_name": "P30Step51YA1SingletonComparatorAnchorAvailabilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51Y",
        "phase_status": "completed_a1_singleton_comparator_anchor_availability_audit"
        if check_pass == len(checks)
        else "incomplete_a1_singleton_comparator_anchor_availability_audit",
        "promotion_status": "analysis_only_availability_audit",
        "verdict": "step51y_source_mask_comparator_anchors_available_for_offline_a1_quality_audit_non_promoting"
        if all_rows_available
        else "step51y_source_mask_comparator_anchors_incomplete_for_a1_quality_audit_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51x_summary": _rel(source_51x_path),
            "source_50ai_manifest": _rel(source_50ai_path),
        },
        "audit_policy": {
            "max_jaccard": args.max_jaccard,
            "min_comparator_area": args.min_comparator_area,
            "min_comparator_roles": args.min_comparator_roles,
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "row_summaries": row_summaries,
        "candidate_row_count": len(candidate_rows),
        "post_result_classification": post,
        "interpretation": (
            "Existing 50AI source masks contain enough non-overlapping comparator anchors for an offline A1 singleton quality audit. "
            "The anchors are not yet normalized into v1.1 sidecars, so 51Z should use them as declared source-mask comparators and report that authority explicitly."
            if all_rows_available
            else "Existing source masks do not contain enough comparator anchors; a minimal capture design is needed before quality extraction."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "availability_audit_only": True,
            "quality_extraction_not_yet_run": True,
            "no_native_abundance_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    candidates_path = out_root / f"{args.artifact_stem}_candidate_comparators.jsonl"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_jsonl(candidates_path, candidate_rows)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51YA1SingletonComparatorAnchorAvailabilityAuditConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "candidate_comparators": _rel(candidates_path),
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
                "rows_with_enough_comparator_roles": rows_with_enough,
                "runs_audited": len(row_summaries),
                "next_step": next_step["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
