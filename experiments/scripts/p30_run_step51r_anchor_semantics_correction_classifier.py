#!/usr/bin/env python3
"""P30 Step 51R: anchor semantics correction classifier."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51Q_SUMMARY = (
    ROOT
    / "outputs/p30/step51q-reusable-context-sidecar-writer-skeleton-v1"
    / "p30_step51q_reusable_context_sidecar_writer_skeleton_summary.json"
)
SOURCE_51N_SUMMARY = (
    ROOT
    / "outputs/p30/step51n-context-sidecar-reconstruction-dry-run-v1"
    / "p30_step51n_context_sidecar_reconstruction_dry_run_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51r-anchor-semantics-correction-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51r_anchor_semantics_correction_classifier_summary_v1.json"


INTRO = """\
Step 51R classifies an overconstraint in the first sidecar schema.

Step 51N/51Q correctly found that authored-target and active-null anchors were
missing. But for support-pool availability, requiring authored-target anchors
for every row can reintroduce the old target-specificity bias. A support-pool
audit needs declared primary anchors and comparator anchors, not always an
authored target.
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
        description="Classify and correct the Step 51 sidecar anchor semantics.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51q-summary", type=Path, default=SOURCE_51Q_SUMMARY)
    parser.add_argument("--source-51n-summary", type=Path, default=SOURCE_51N_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51r_anchor_semantics_correction_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _corrected_anchor_model() -> dict[str, Any]:
    return {
        "model_id": "contextual_support_anchor_model_v1",
        "primary_anchor_roles": [
            "authored_target",
            "local_null_body",
            "active_null_body",
            "carrier_peak",
            "carrier_body",
            "peak_body_union",
            "background_region",
            "unanchored_fragment",
        ],
        "comparator_anchor_roles": [
            "authored_target_comparator",
            "local_null_comparator",
            "active_null_comparator",
            "background_comparator",
            "matched_geometry_comparator",
        ],
        "required_for_contextual_extraction": [
            "primary_anchor.role",
            "primary_anchor.mask_ref_or_center",
            "primary_anchor.reconstruction_authority",
            "comparator_anchor_set",
            "object_family",
            "support_function",
        ],
        "not_required_for_every_row": [
            "authored_target_mask_ref",
            "authored_target_center_xy",
            "active_null_mask_refs",
        ],
    }


def _classification_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "S0",
            "class": "authored_target_anchor_overconstraint",
            "meaning": "The schema requires target anchors even when the declared property is local-support or carrier-pool availability.",
        },
        {
            "rung": "S1",
            "class": "declared_primary_anchor_required",
            "meaning": "Every row needs a declared primary anchor role, but that role need not be an authored target.",
        },
        {
            "rung": "S2",
            "class": "comparator_anchor_set_required",
            "meaning": "Quality requires comparator anchors appropriate to the declared primary anchor role.",
        },
        {
            "rung": "S3",
            "class": "contextual_extractor_admissible_by_declared_anchor",
            "meaning": "The contextual extractor may run when primary and comparator anchors are declared with authority.",
        },
    ]


def _next_step() -> dict[str, str]:
    return {
        "step_id": "51S",
        "title": "Sidecar Schema V1.1 Anchor-Role Update",
        "mode": "implementation_no_cuda",
        "purpose": (
            "Update the sidecar writer/validator to use primary_anchor and comparator_anchor_set instead of requiring authored-target anchors for every row."
        ),
        "cuda_gate": (
            "CUDA capture remains method-gated until the v1.1 sidecar writer validates existing rows under declared anchor roles."
        ),
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51R - Anchor Semantics Correction Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Class: `{post['class']}`",
        f"- Corrected model: `{summary['corrected_anchor_model']['model_id']}`",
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

    source_51q_path = args.source_51q_summary if args.source_51q_summary.is_absolute() else ROOT / args.source_51q_summary
    source_51n_path = args.source_51n_summary if args.source_51n_summary.is_absolute() else ROOT / args.source_51n_summary
    source_51q = _load_json(source_51q_path)
    source_51n = _load_json(source_51n_path)
    corrected_model = _corrected_anchor_model()
    ladder = _classification_ladder()
    next_step = _next_step()
    post = {
        "class": "authored_target_anchor_overconstraint_detected_corrected_to_declared_anchor_model",
        "old_schema_problem": "authored_target_required_for_all_contextual_extraction",
        "new_schema_object": "declared_primary_anchor_plus_comparator_anchor_set",
        "local_null_rows_should_not_require_authored_target": True,
        "cuda_capture_ready": False,
        "next_step": next_step,
    }
    checks = {
        "source_51q_loaded": source_51q.get("verdict") == "step51q_reusable_context_sidecar_writer_skeleton_validated_non_promoting",
        "source_51n_loaded": source_51n.get("verdict") == "step51n_context_sidecar_reconstruction_partial_future_capture_required_non_promoting",
        "corrected_model_has_local_null_anchor_role": "local_null_body" in corrected_model["primary_anchor_roles"],
        "corrected_model_demotes_authored_target_as_universal_requirement": "authored_target_mask_ref" in corrected_model["not_required_for_every_row"],
        "next_step_updates_writer_not_cuda": next_step["mode"] == "implementation_no_cuda",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51RAnchorSemanticsCorrectionClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51R",
        "phase_status": "completed_anchor_semantics_correction_classifier"
        if check_pass == len(checks)
        else "incomplete_anchor_semantics_correction_classifier",
        "promotion_status": "analysis_only_method_correction",
        "verdict": "step51r_authored_target_anchor_overconstraint_corrected_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "source_51q_summary": _rel(source_51q_path),
            "source_51n_summary": _rel(source_51n_path),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "corrected_anchor_model": corrected_model,
        "classification_ladder": ladder,
        "post_result_classification": post,
        "interpretation": (
            "Step 51R prevents the support-pool audit from collapsing back into authored-target specificity. "
            "The contextual extractor needs a declared primary anchor and comparator set, not an authored target in every row."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "cuda_method_gated": True,
            "schema_correction_only": True,
            "no_support_pool_evidence": True,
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
            "schema_name": "P30Step51RAnchorSemanticsCorrectionClassifierConfig",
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
                "new_schema_object": post["new_schema_object"],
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
