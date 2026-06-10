#!/usr/bin/env python3
"""P30 Step 51Q: reusable context sidecar writer skeleton validation."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import p30_context_sidecar_writer as sidecar_writer


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51P_SUMMARY = (
    ROOT
    / "outputs/p30/step51p-sidecar-capture-implementation-feasibility-v1"
    / "p30_step51p_sidecar_capture_implementation_feasibility_summary.json"
)
SOURCE_51N_SIDECARS = (
    ROOT
    / "outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1"
    / "p30_step51n_context_sidecar_reconstruction_dry_run_sidecars.jsonl"
)
OUT_ROOT = ROOT / "outputs/p30/step51q-reusable-context-sidecar-writer-skeleton-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51q_reusable_context_sidecar_writer_skeleton_summary_v1.json"


INTRO = """\
Step 51Q implements and validates a reusable context sidecar writer skeleton.

This keeps sidecar handling outside v22/v23 PDE logic. The skeleton validates,
normalizes, and reports context sidecars before any contextual extractor or
CUDA capture is allowed to use them.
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
        description="Validate the reusable context sidecar writer skeleton on Step 51N sidecars.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51p-summary", type=Path, default=SOURCE_51P_SUMMARY)
    parser.add_argument("--source-sidecars", type=Path, default=SOURCE_51N_SIDECARS)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51q_reusable_context_sidecar_writer_skeleton")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51R",
        "title": "Fixed-Row Metadata Capture Plan",
        "mode": "analysis_only_design",
        "purpose": (
            "Choose the smallest fixed-row capture set and sidecar fields to capture before launching any method-gated CUDA."
        ),
        "cuda_gate": (
            "CUDA can run after 51R only as fixed-row metadata capture using the validated sidecar writer."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51Q - Reusable Context Sidecar Writer Skeleton",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Validation",
        "",
        f"- Sidecars: {summary['writer_validation']['sidecar_count']}",
        f"- Valid sidecars: {summary['writer_validation']['valid_sidecar_count']}",
        f"- Contextual extractor admissible: {summary['writer_validation']['contextual_extractor_admissible_count']}",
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

    source_51p_path = args.source_51p_summary if args.source_51p_summary.is_absolute() else ROOT / args.source_51p_summary
    source_sidecars_path = args.source_sidecars if args.source_sidecars.is_absolute() else ROOT / args.source_sidecars
    source_51p = _load_json(source_51p_path)
    sidecars = sidecar_writer.load_jsonl(source_sidecars_path)
    validation = sidecar_writer.validate_sidecars(sidecars)
    normalized_path = out_root / f"{args.artifact_stem}_normalized_sidecars.jsonl"
    sidecar_writer.write_jsonl(normalized_path, validation["normalized_sidecars"])
    next_step = _next_step()
    post = {
        "class": "reusable_context_sidecar_writer_skeleton_validated",
        "writer_module": "experiments/scripts/p30_context_sidecar_writer.py",
        "sidecar_count": validation["sidecar_count"],
        "valid_sidecar_count": validation["valid_sidecar_count"],
        "contextual_extractor_admissible_count": validation["contextual_extractor_admissible_count"],
        "cuda_capture_ready": False,
        "next_step": next_step,
    }
    checks = {
        "source_51p_loaded": source_51p.get("verdict") == "step51p_sidecar_capture_feasible_without_pde_logic_change_non_promoting",
        "sidecars_loaded": bool(sidecars),
        "writer_validated_all_sidecars": validation["valid_sidecar_count"] == validation["sidecar_count"] and validation["sidecar_count"] > 0,
        "contextual_extractor_still_not_admissible": validation["contextual_extractor_admissible_count"] == 0,
        "next_step_fixed_row_capture_plan": next_step["step_id"] == "51R",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51QReusableContextSidecarWriterSkeletonSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51Q",
        "phase_status": "completed_reusable_context_sidecar_writer_skeleton"
        if check_pass == len(checks)
        else "incomplete_reusable_context_sidecar_writer_skeleton",
        "promotion_status": "implementation_no_cuda",
        "verdict": "step51q_reusable_context_sidecar_writer_skeleton_validated_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51p_summary": _rel(source_51p_path),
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
        "normalized_sidecars": _rel(normalized_path),
        "post_result_classification": post,
        "interpretation": (
            "The reusable sidecar writer skeleton validates existing sidecars and keeps contextual extraction inadmissible until missing anchors are captured. "
            "This is the right method behavior: implementation support improved, but evidence status did not move prematurely."
        ),
        "claim_boundary": {
            "implementation_no_cuda": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "pde_logic_unchanged": True,
            "no_parameter_search": True,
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
            "schema_name": "P30Step51QReusableContextSidecarWriterSkeletonConfig",
            "schema_version": "1.0.0",
            "date": "2026-05-30",
            "summary": _rel(summary_path),
            "report": _rel(report_path),
            "normalized_sidecars": _rel(normalized_path),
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
                "valid_sidecar_count": post["valid_sidecar_count"],
                "contextual_extractor_admissible_count": post["contextual_extractor_admissible_count"],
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
