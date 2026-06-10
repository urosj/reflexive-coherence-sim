#!/usr/bin/env python3
"""P30 Step 51S: sidecar schema v1.1 anchor-role update."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import p30_context_sidecar_writer as sidecar_writer


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51R_SUMMARY = (
    ROOT
    / "outputs/p30/step51r-anchor-semantics-correction-classifier-v1"
    / "p30_step51r_anchor_semantics_correction_classifier_summary.json"
)
SOURCE_51N_SIDECARS = (
    ROOT
    / "outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1"
    / "p30_step51n_context_sidecar_reconstruction_dry_run_sidecars.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51s-sidecar-schema-v11-anchor-role-update-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51s_sidecar_schema_v11_anchor_role_update_summary_v1.json"


INTRO = """\
Step 51S updates the reusable sidecar writer to sidecar schema v1.1.

The v1.1 schema uses declared primary anchors and comparator anchor sets. It no
longer requires authored-target anchors for every row before contextual
extraction can be attempted.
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
        description="Validate sidecar schema v1.1 anchor-role update.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51r-summary", type=Path, default=SOURCE_51R_SUMMARY)
    parser.add_argument("--source-sidecars", type=Path, default=SOURCE_51N_SIDECARS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51s_sidecar_schema_v11_anchor_role_update")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _primary_anchor_counts(sidecars: list[dict[str, Any]]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for sidecar in sidecars:
        anchor = sidecar.get("primary_anchor") or {}
        role = None
        if isinstance(anchor, dict) and isinstance(anchor.get("role"), dict):
            role = anchor["role"].get("value")
        role = str(role or "missing")
        counts[role] = counts.get(role, 0) + 1
    return counts


def _next_step(contextual_count: int) -> dict[str, str]:
    if contextual_count:
        return {
            "step_id": "51T",
            "title": "Contextual Local-Null Support Extractor Dry Run",
            "mode": "analysis_only_existing_dump",
            "purpose": (
                "Run the contextual extractor only on v1.1 sidecars with declared local-null primary anchors."
            ),
            "cuda_gate": (
                "No CUDA needed for 51T; use existing dumps and v1.1 sidecars first."
            ),
        }
    return {
        "step_id": "51T",
        "title": "Primary Anchor Capture Plan",
        "mode": "analysis_only_design",
        "purpose": "Plan fixed-row primary-anchor capture because v1.1 sidecars found no admissible rows.",
        "cuda_gate": "CUDA capture is method-gated by the primary-anchor capture plan.",
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51S - Sidecar Schema V1.1 Anchor-Role Update",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Counts",
        "",
        f"- Valid sidecars: {post['valid_sidecar_count']}",
        f"- Contextual extractor admissible: {post['contextual_extractor_admissible_count']}",
        f"- Quality comparator admissible: {post['quality_comparator_admissible_count']}",
        f"- Primary anchor counts: `{post['primary_anchor_counts']}`",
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

    source_51r_path = args.source_51r_summary if args.source_51r_summary.is_absolute() else ROOT / args.source_51r_summary
    source_sidecars_path = args.source_sidecars if args.source_sidecars.is_absolute() else ROOT / args.source_sidecars
    source_51r = _load_json(source_51r_path)
    sidecars = sidecar_writer.load_jsonl(source_sidecars_path)
    validation = sidecar_writer.validate_sidecars(sidecars)
    normalized = validation["normalized_sidecars"]
    normalized_path = out_root / f"{args.artifact_stem}_normalized_sidecars_v11.jsonl"
    sidecar_writer.write_jsonl(normalized_path, normalized)
    contextual_count = validation["contextual_extractor_admissible_count"]
    quality_count = validation["quality_comparator_admissible_count"]
    next_step = _next_step(contextual_count)
    post = {
        "class": "sidecar_schema_v11_anchor_role_update_validated",
        "valid_sidecar_count": validation["valid_sidecar_count"],
        "sidecar_count": validation["sidecar_count"],
        "contextual_extractor_admissible_count": contextual_count,
        "quality_comparator_admissible_count": quality_count,
        "primary_anchor_counts": _primary_anchor_counts(normalized),
        "cuda_capture_ready": False,
        "next_step": next_step,
    }
    checks = {
        "source_51r_loaded": source_51r.get("verdict") == "step51r_authored_target_anchor_overconstraint_corrected_non_promoting",
        "sidecars_loaded": bool(sidecars),
        "writer_validated_all_sidecars": validation["valid_sidecar_count"] == validation["sidecar_count"] and validation["sidecar_count"] > 0,
        "contextual_count_improved_over_v1": contextual_count > 0,
        "next_step_existing_dump_if_contextual_rows": next_step["mode"] == "analysis_only_existing_dump",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51SSidecarSchemaV11AnchorRoleUpdateSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51S",
        "phase_status": "completed_sidecar_schema_v11_anchor_role_update"
        if check_pass == len(checks)
        else "incomplete_sidecar_schema_v11_anchor_role_update",
        "promotion_status": "implementation_no_cuda",
        "verdict": "step51s_sidecar_schema_v11_anchor_role_update_validated_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51r_summary": _rel(source_51r_path),
            "source_sidecars": _rel(source_sidecars_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "writer_validation": {
            key: value
            for key, value in validation.items()
            if key != "normalized_sidecars"
        },
        "normalized_sidecars_v11": _rel(normalized_path),
        "post_result_classification": post,
        "interpretation": (
            "Schema v1.1 fixes the authored-target overconstraint. Existing 50AI rows now have declared local-null primary anchors and can be used for "
            "contextual extraction dry runs. Comparator quality remains blocked because active-null/comparator anchors are still absent."
        ),
        "claim_boundary": {
            "implementation_no_cuda": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "pde_logic_unchanged": True,
            "contextual_extraction_not_yet_run": True,
            "no_support_pool_evidence": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51SSidecarSchemaV11AnchorRoleUpdateConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "normalized_sidecars_v11": _rel(normalized_path),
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
                "contextual_extractor_admissible_count": contextual_count,
                "quality_comparator_admissible_count": quality_count,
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
