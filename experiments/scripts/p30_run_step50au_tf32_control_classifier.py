#!/usr/bin/env python3
"""P30 Step 50AU: classify the TF32-off runtime control."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50au-tf32-control-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50au_tf32_control_classifier_summary_v1.json"
SOURCE_50AR_SUMMARY = (
    ROOT
    / "outputs/p30/step50ar-device-stratified-exact-c0-repeatability-audit-v1"
    / "p30_step50ar_device_stratified_exact_c0_repeatability_audit_summary.json"
)
SOURCE_50AT_SUMMARY = (
    ROOT
    / "outputs/p30/step50at-tf32-off-device-stratified-repeatability-audit-v1"
    / "p30_step50at_tf32_off_device_stratified_repeatability_audit_summary.json"
)


INTRO = """\
Step 50AU classifies the Step 50AT TF32-off control.

The hypothesis was that the 50AR model-stratified near surface might be caused
by TF32 backend behavior. External PyTorch already reported matmul TF32
disabled, but cuDNN TF32 enabled, so 50AT reran the fixed-C0/fixed-packet
device-stratified audit through a wrapper that disabled both matmul TF32 and
cuDNN TF32 before loading v22.

50AU performs no CUDA. It compares 50AR against 50AT and asks whether the
runtime-stratum split collapsed, weakened, inverted, or persisted.
"""


CLASSES = [
    {
        "class_id": "tf32_control_classifier",
        "definition": "Classifies whether disabling Torch TF32 backends changes a runtime-stratified RC surface.",
        "introduced_by": "P30 Step 50AU",
        "promotion_allowed": False,
    },
    {
        "class_id": "tf32_off_does_not_resolve_runtime_stratum",
        "definition": "The same GPU-model branch split persists when matmul and cuDNN TF32 are disabled before v22 loads.",
        "introduced_by": "P30 Step 50AU",
        "promotion_allowed": False,
    },
    {
        "class_id": "backend_precision_hypothesis_narrowed_not_closed",
        "definition": "TF32 is not sufficient to explain the split; other backend/runtime axes remain possible.",
        "introduced_by": "P30 Step 50AU",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AT TF32-off control.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ar-summary", type=Path, default=SOURCE_50AR_SUMMARY)
    parser.add_argument("--source-50at-summary", type=Path, default=SOURCE_50AT_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50au_tf32_control_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _repo(path: Path | str) -> Path:
    p = Path(path)
    return p if p.is_absolute() else ROOT / p


def _rel(path: Path | str) -> str:
    p = _repo(path)
    try:
        return str(p.relative_to(ROOT))
    except ValueError:
        return str(p)


def _load_json(path: Path | str) -> dict[str, Any]:
    return json.loads(_repo(path).read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def _model_branches(summary: dict[str, Any]) -> dict[str, str]:
    by_model = (summary.get("post_result_classification") or {}).get("by_model") or {}
    return {str(model): str(item.get("branch_class")) for model, item in by_model.items()}


def _model_counts(summary: dict[str, Any]) -> dict[str, dict[str, Any]]:
    by_model = (summary.get("post_result_classification") or {}).get("by_model") or {}
    out: dict[str, dict[str, Any]] = {}
    for model, item in by_model.items():
        out[str(model)] = {
            "branch_class": item.get("branch_class"),
            "row_count": item.get("row_count"),
            "selector_pool_rows": item.get("selector_pool_rows"),
            "strict_selector_rows": item.get("strict_selector_rows"),
            "numeric_near_rows": item.get("numeric_near_rows"),
            "best_selector_score": item.get("best_selector_score"),
            "best_focus_score": item.get("best_focus_score"),
        }
    return out


def _classify(source_50ar: dict[str, Any], source_50at: dict[str, Any]) -> dict[str, Any]:
    ar_branches = _model_branches(source_50ar)
    at_branches = _model_branches(source_50at)
    same_model_branch_map = ar_branches == at_branches and bool(ar_branches)
    at_overall = str((source_50at.get("post_result_classification") or {}).get("overall_class"))
    runtime_control = source_50at.get("runtime_control") or {}
    if same_model_branch_map and at_overall == "gpu_model_stratified_fixed_c0_near_surface":
        verdict = "step50au_tf32_off_does_not_resolve_runtime_stratum_non_promoting"
        overall = "tf32_off_does_not_resolve_runtime_stratum"
        next_step = "step50av_backend_axis_or_margin_design_decision_defined_not_run"
        interpretation_class = "TF32 was not sufficient to explain the branch split."
    elif at_overall == "fixed_c0_near_surface_reproducible_across_devices":
        verdict = "step50au_tf32_off_collapses_runtime_stratum_non_promoting"
        overall = "tf32_off_collapses_runtime_stratum"
        next_step = "step50av_replicate_tf32_off_and_reclassify_precondition_defined_not_run"
        interpretation_class = "TF32 control collapsed the split and should be replicated."
    elif at_overall == "fixed_c0_near_surface_absent_across_devices":
        verdict = "step50au_tf32_off_suppresses_near_surface_non_promoting"
        overall = "tf32_off_suppresses_near_surface"
        next_step = "step50av_precision_sensitive_surface_classifier_defined_not_run"
        interpretation_class = "TF32 control suppressed the near branch."
    else:
        verdict = "step50au_tf32_control_unresolved_non_promoting"
        overall = "tf32_control_unresolved"
        next_step = "step50av_runtime_axis_classifier_defined_not_run"
        interpretation_class = "TF32 control did not produce a clean comparison class."
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "interpretation_class": interpretation_class,
        "source_50ar_verdict": source_50ar.get("verdict"),
        "source_50at_verdict": source_50at.get("verdict"),
        "source_50ar_model_counts": _model_counts(source_50ar),
        "source_50at_model_counts": _model_counts(source_50at),
        "same_model_branch_map": same_model_branch_map,
        "runtime_control": runtime_control,
        "policy_boundary": {
            "tf32_hypothesis_sufficient": overall == "tf32_off_collapses_runtime_stratum",
            "tf32_hypothesis_rejected_as_sufficient": overall == "tf32_off_does_not_resolve_runtime_stratum",
            "backend_precision_hypothesis_narrowed_not_closed": overall == "tf32_off_does_not_resolve_runtime_stratum",
            "naturalization_claim_blocked": True,
            "device_pinned_probe_surface_only": True,
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AU - TF32 Control Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Same model branch map: `{post['same_model_branch_map']}`",
        f"- Runtime control: `{post['runtime_control']}`",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next",
        "",
        summary["next_step_definition"],
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = _repo(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    source_50ar = _load_json(args.source_50ar_summary)
    source_50at = _load_json(args.source_50at_summary)
    post = _classify(source_50ar, source_50at)
    interpretation = (
        "50AU rejects TF32 as a sufficient explanation for the 50AR branch split. With matmul TF32 and cuDNN TF32 disabled "
        "before v22 loaded, the same fixed-C0/fixed-packet surface still reproduced the near selector branch on the RTX 5060 Ti "
        "stratum and stayed absent on the RTX 3060 stratum. The result does not prove backend precision is irrelevant; it narrows "
        "the suspect set. The runtime boundary may involve architecture-specific FFT/grid-sample/atomic/reduction behavior, driver "
        "or kernel selection, or simply a near-critical PDE surface whose small numerical differences are amplified into a class split."
    )
    next_step_definition = (
        "Step 50AV should be a decision/classification step before any new CUDA search. The arc can either audit another backend axis "
        "determinism switch, or stop chasing backend causes and redesign the natural precondition for wider margin so it is not balanced "
        "on an implementation-stratum boundary. For naturalization, the more meaningful path is likely robust-margin design."
    )
    checks = {
        "source_50ar_loaded": source_50ar.get("verdict")
        == "step50ar_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_50at_loaded": source_50at.get("verdict")
        == "step50at_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_50at_checks_passed": source_50at.get("check_pass_count") == source_50at.get("check_total_count"),
        "runtime_control_logged": bool((source_50at.get("checks") or {}).get("runtime_control_logged")),
        "tf32_control_classified": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50AUTF32ControlClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50AU",
        "phase_status": "completed_tf32_control_classifier"
        if check_pass == len(checks)
        else "incomplete_tf32_control_classifier",
        "promotion_status": "non_promoting_analysis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "classes": CLASSES,
        "source_artifacts": {
            "source_50ar_summary": _rel(args.source_50ar_summary),
            "source_50at_summary": _rel(args.source_50at_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "next_step_definition": next_step_definition,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "no_new_geometry": True,
            "no_probe": True,
            "no_feedback": True,
            "coupling_validation_deferred": True,
            "tf32_not_sufficient_explanation": post["overall_class"] == "tf32_off_does_not_resolve_runtime_stratum",
            "native_precondition_claim_blocked": True,
            "naturalization_claim_blocked": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50AUTF32ControlClassifierConfig",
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
                "overall_class": post["overall_class"],
                "same_model_branch_map": post["same_model_branch_map"],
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
