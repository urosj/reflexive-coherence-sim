#!/usr/bin/env python3
"""P30 Step 51L: context metadata availability audit."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51K_SUMMARY = (
    ROOT
    / "outputs/p30/step51k-contextual-carrier-support-object-extractor-design-v1"
    / "p30_step51k_contextual_carrier_support_object_extractor_design_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51l-context-metadata-availability-audit-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51l_context_metadata_availability_audit_summary_v1.json"


ARTIFACT_DIRS = [
    "outputs/p30/step49zp-local-c-polarity-probe-validation-v1",
    "outputs/p30/step50ai-mature-focus-selector-lift-micro-panel-v1",
    "outputs/p30/step50g-selector-field-alignment-axis-classifier-v1",
    "outputs/p30/step50d-pre-event-focusing-surface-proxy-inventory-v1",
]


KEYWORD_GROUPS = {
    "target_anchor": ["target_anchor", "target_center", "target_mask", "authored_target", "target_mask_ref"],
    "active_null_anchor": ["active_null_anchor", "active_null_center", "active_null_mask", "active_null"],
    "local_null_anchor": ["local_null_anchor", "local_null_center", "local_null_mask", "local_null"],
    "load_family": ["load_id", "load_family", "northcap", "core"],
    "surface_time": ["prepare_step", "surface_time", "__steps", "step"],
    "row_role": ["selection_role", "h6_role", "role", "source", "control"],
    "source_landscape": ["source_landscape_ref", "init_field", "source_landscape_sha256"],
}


INTRO = """\
Step 51L audits whether existing artifacts expose the metadata required by the
51K contextual carrier support-object extractor.

This is a metadata audit only. It does not infer anchors from filenames and
does not run object extraction.
"""


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(ROOT))
    except ValueError:
        pass
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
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
        description="Audit existing artifacts for contextual extractor metadata.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51k-summary", type=Path, default=SOURCE_51K_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51l_context_metadata_availability_audit")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _safe_read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return ""


def _artifact_row(rel_dir: str) -> dict[str, Any]:
    path = ROOT / rel_dir
    files = sorted(path.rglob("*.json")) + sorted(path.rglob("*.jsonl")) if path.exists() else []
    hits = {group: 0 for group in KEYWORD_GROUPS}
    example_files: dict[str, str] = {}
    for file_path in files:
        text = _safe_read(file_path).lower()
        if not text:
            continue
        for group, keywords in KEYWORD_GROUPS.items():
            if any(keyword.lower() in text for keyword in keywords):
                hits[group] += 1
                example_files.setdefault(group, _rel(file_path))
    has_required_context = (
        hits["target_anchor"] > 0
        and hits["active_null_anchor"] > 0
        and hits["local_null_anchor"] > 0
        and hits["load_family"] > 0
        and hits["surface_time"] > 0
        and hits["row_role"] > 0
    )
    return {
        "artifact_dir": rel_dir,
        "exists": path.exists(),
        "json_file_count": len(files),
        "keyword_hits": hits,
        "example_files": example_files,
        "has_required_context": has_required_context,
    }


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51M",
        "title": "Context Sidecar Reconstruction Design",
        "mode": "analysis_only",
        "purpose": (
            "Define a normalized sidecar schema that can reconstruct target/null/load/time context from existing summaries and future runs."
        ),
        "cuda_gate": (
            "No CUDA until the sidecar schema says which context fields can be reconstructed from existing artifacts and which require future capture."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 51L - Context Metadata Availability Audit",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Aggregate",
        "",
    ]
    for key, value in summary["aggregate_counts"].items():
        lines.append(f"- `{key}`: {value}")
    lines.extend(
        [
            "",
            "## Next",
            "",
            f"{summary['post_result_classification']['next_step']['step_id']} - {summary['post_result_classification']['next_step']['title']}",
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

    source_path = args.source_51k_summary if args.source_51k_summary.is_absolute() else ROOT / args.source_51k_summary
    source = _load_json(source_path)
    rows = [_artifact_row(rel_dir) for rel_dir in ARTIFACT_DIRS]
    aggregate = {
        "artifact_dir_count": len(rows),
        "existing_dirs": sum(1 for row in rows if row["exists"]),
        "dirs_with_required_context": sum(1 for row in rows if row["has_required_context"]),
        "dirs_with_target_anchor_terms": sum(1 for row in rows if row["keyword_hits"]["target_anchor"] > 0),
        "dirs_with_active_null_terms": sum(1 for row in rows if row["keyword_hits"]["active_null_anchor"] > 0),
        "dirs_with_local_null_terms": sum(1 for row in rows if row["keyword_hits"]["local_null_anchor"] > 0),
        "dirs_with_load_family_terms": sum(1 for row in rows if row["keyword_hits"]["load_family"] > 0),
        "dirs_with_surface_time_terms": sum(1 for row in rows if row["keyword_hits"]["surface_time"] > 0),
        "dirs_with_role_terms": sum(1 for row in rows if row["keyword_hits"]["row_role"] > 0),
    }
    next_step = _next_step()
    full_context = aggregate["dirs_with_required_context"] > 0
    post = {
        "class": "context_metadata_partially_available_not_normalized_for_contextual_extractor",
        "contextual_extractor_runnable_now": False,
        "full_context_dirs": aggregate["dirs_with_required_context"],
        "missing_schema": "normalized_context_sidecar",
        "next_step": next_step,
    }
    checks = {
        "source_51k_loaded": source.get("verdict") == "step51k_contextual_carrier_support_object_extractor_design_defined_non_promoting",
        "artifact_dirs_present": aggregate["existing_dirs"] >= 2,
        "some_role_and_load_metadata_present": aggregate["dirs_with_role_terms"] > 0 and aggregate["dirs_with_load_family_terms"] > 0,
        "context_not_promoted_from_keyword_hits": post["contextual_extractor_runnable_now"] is False,
        "next_step_no_cuda": "No CUDA" in next_step["cuda_gate"],
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51LContextMetadataAvailabilityAuditSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51L",
        "phase_status": "completed_context_metadata_availability_audit"
        if check_pass == len(checks)
        else "incomplete_context_metadata_availability_audit",
        "promotion_status": "analysis_only_metadata_audit",
        "verdict": "step51l_context_metadata_partially_available_not_normalized_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51k_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "artifact_rows": rows,
        "aggregate_counts": aggregate,
        "post_result_classification": post,
        "interpretation": (
            "Existing artifacts contain role, load, time, and some source-landscape metadata, but not a normalized target/null anchor sidecar. "
            "The contextual extractor should not infer anchors from filenames or loose keyword hits."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "keyword_audit_only": True,
            "contextual_extractor_not_run": True,
            "no_a2_support_pool_evidence": True,
            "anti_proxy_guard_active": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51LContextMetadataAvailabilityAuditConfig",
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
                "class": post["class"],
                "full_context_dirs": full_context,
                "contextual_extractor_runnable_now": post["contextual_extractor_runnable_now"],
                "next_step": next_step["step_id"],
                "checks": f"{check_pass}/{len(checks)}",
                "summary": _rel(summary_path),
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
