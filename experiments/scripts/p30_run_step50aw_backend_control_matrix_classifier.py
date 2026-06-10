#!/usr/bin/env python3
"""P30 Step 50AW: classify backend-control matrix after 50AR/50AT/50AV."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50aw-backend-control-matrix-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50aw_backend_control_matrix_classifier_summary_v1.json"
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
SOURCE_50AV_SUMMARY = (
    ROOT
    / "outputs/p30/step50av-deterministic-jit-off-device-stratified-audit-v1"
    / "p30_step50av_deterministic_jit_off_device_stratified_audit_summary.json"
)
SOURCE_50AU_SUMMARY = (
    ROOT
    / "outputs/p30/step50au-tf32-control-classifier-v1"
    / "p30_step50au_tf32_control_classifier_summary.json"
)


INTRO = """\
Step 50AW classifies the backend-control matrix created by 50AR, 50AT, 50AU,
and 50AV.

50AR established the runtime-stratum boundary under fixed C0, fixed seed, and
fixed Appendix-C packet id. 50AT tested the TF32 hypothesis by disabling
matmul TF32 and cuDNN TF32 before v22 loaded. 50AV tested a second backend axis
by enabling deterministic algorithms and disabling Torch JIT profiling before
v22 loaded.

50AW performs no CUDA. It asks whether either backend control collapsed,
weakened, or inverted the GPU-model branch split, and what that means for the
naturalization arc.
"""


CLASSES = [
    {
        "class_id": "backend_control_matrix_classifier",
        "definition": "Classifies whether backend controls resolve a runtime-stratified near-critical RC surface.",
        "introduced_by": "P30 Step 50AW",
        "promotion_allowed": False,
    },
    {
        "class_id": "backend_controls_do_not_resolve_gpu_model_stratum",
        "definition": "TF32-off and deterministic/JIT-off controls both preserve the same GPU-model branch split.",
        "introduced_by": "P30 Step 50AW",
        "promotion_allowed": False,
    },
    {
        "class_id": "near_critical_runtime_amplification_surface",
        "definition": "A fixed-C0 surface whose qualitative class is robustly sensitive to implementation stratum across backend controls.",
        "introduced_by": "P30 Step 50AW",
        "promotion_allowed": False,
    },
    {
        "class_id": "robust_margin_design_precedes_naturalization",
        "definition": "For naturalization, the next useful object is not another narrow backend suspect but a precondition with enough margin to survive declared runtime strata.",
        "introduced_by": "P30 Step 50AW",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50 backend-control matrix.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ar-summary", type=Path, default=SOURCE_50AR_SUMMARY)
    parser.add_argument("--source-50at-summary", type=Path, default=SOURCE_50AT_SUMMARY)
    parser.add_argument("--source-50av-summary", type=Path, default=SOURCE_50AV_SUMMARY)
    parser.add_argument("--source-50au-summary", type=Path, default=SOURCE_50AU_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50aw_backend_control_matrix_classifier")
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


def _model_summary(summary: dict[str, Any]) -> dict[str, Any]:
    post = summary.get("post_result_classification") or {}
    by_model = post.get("by_model") or {}
    return {
        "step_id": summary.get("step_id"),
        "verdict": summary.get("verdict"),
        "overall_class": post.get("overall_class"),
        "runtime_control": summary.get("runtime_control") or {},
        "check_pass_count": summary.get("check_pass_count"),
        "check_total_count": summary.get("check_total_count"),
        "models": {
            str(model): {
                "branch_class": item.get("branch_class"),
                "row_count": item.get("row_count"),
                "selector_pool_rows": item.get("selector_pool_rows"),
                "strict_selector_rows": item.get("strict_selector_rows"),
                "numeric_near_rows": item.get("numeric_near_rows"),
                "best_selector_score": item.get("best_selector_score"),
                "best_focus_score": item.get("best_focus_score"),
            }
            for model, item in by_model.items()
        },
    }


def _branch_map(model_summary: dict[str, Any]) -> dict[str, str]:
    return {model: str(item.get("branch_class")) for model, item in (model_summary.get("models") or {}).items()}


def _classify(source_50ar: dict[str, Any], source_50at: dict[str, Any], source_50av: dict[str, Any]) -> dict[str, Any]:
    controls = {
        "default_backend": _model_summary(source_50ar),
        "tf32_off": _model_summary(source_50at),
        "deterministic_jit_off": _model_summary(source_50av),
    }
    branch_maps = {name: _branch_map(payload) for name, payload in controls.items()}
    same_branch_map = len({json.dumps(value, sort_keys=True) for value in branch_maps.values()}) == 1
    all_gpu_model_stratified = all(
        str(payload.get("overall_class")) == "gpu_model_stratified_fixed_c0_near_surface"
        for payload in controls.values()
    )
    if same_branch_map and all_gpu_model_stratified:
        verdict = "step50aw_backend_controls_do_not_resolve_gpu_model_stratum_non_promoting"
        overall = "backend_controls_do_not_resolve_gpu_model_stratum"
        next_step = "step50ax_robust_margin_precondition_design_defined_not_run"
        next_action = "stop_backend_chasing_unless_a_specific_kernel_axis_is_declared"
    else:
        verdict = "step50aw_backend_control_matrix_changed_branch_surface_non_promoting"
        overall = "backend_control_matrix_changed_branch_surface"
        next_step = "step50ax_isolate_changed_backend_axis_defined_not_run"
        next_action = "isolate_backend_axis_before_geometry_design"
    return {
        "verdict": verdict,
        "overall_class": overall,
        "next_step": next_step,
        "next_action": next_action,
        "controls": controls,
        "branch_maps": branch_maps,
        "same_branch_map_across_controls": same_branch_map,
        "all_controls_gpu_model_stratified": all_gpu_model_stratified,
        "policy_boundary": {
            "tf32_not_sufficient": True,
            "deterministic_jit_not_sufficient": overall == "backend_controls_do_not_resolve_gpu_model_stratum",
            "runtime_stratum_remains_declared_regime_parameter": True,
            "device_pinned_probe_surface_only": True,
            "naturalization_claim_blocked": True,
            "robust_margin_design_recommended": overall == "backend_controls_do_not_resolve_gpu_model_stratum",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AW - Backend-Control Matrix Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Same branch map across controls: `{post['same_branch_map_across_controls']}`",
        f"- All controls GPU-model stratified: `{post['all_controls_gpu_model_stratified']}`",
        f"- Next action: `{post['next_action']}`",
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
    source_50av = _load_json(args.source_50av_summary)
    source_50au = _load_json(args.source_50au_summary)
    post = _classify(source_50ar, source_50at, source_50av)
    interpretation = (
        "50AW classifies the backend-control matrix as stable under the controls tested so far. "
        "The same fixed-C0/fixed-packet branch map persisted in default backend mode, TF32-off mode, "
        "and deterministic/JIT-off mode: RTX 5060 Ti expresses the near selector branch, RTX 3060 does not. "
        "This does not identify the low-level mechanism, but it does narrow the useful experimental path. "
        "For P30I naturalization, the central issue is no longer a single obvious backend flag. The surface is "
        "near-critical enough that implementation stratum remains part of the declared regime, so a native "
        "precondition claim requires robust margin or explicit device-pinned probe status."
    )
    next_step_definition = (
        "Step 50AX should be defined, not launched here, as robust-margin precondition design. It should stop treating the "
        "lower-anchor near row as a candidate native precondition and instead ask what geometry/regime changes make the "
        "selector/focus relation appear with enough margin to survive both GPU strata. Backend forensics can continue only "
        "if a specific kernel-level suspect is declared; otherwise it risks explaining implementation sensitivity rather "
        "than naturalizing a capacity."
    )
    checks = {
        "source_50ar_loaded": source_50ar.get("verdict")
        == "step50ar_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_50at_loaded": source_50at.get("verdict")
        == "step50at_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_50av_loaded": source_50av.get("verdict")
        == "step50av_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_50au_loaded": source_50au.get("verdict")
        == "step50au_tf32_off_does_not_resolve_runtime_stratum_non_promoting",
        "branch_map_stable": bool(post.get("same_branch_map_across_controls")),
        "matrix_classified": bool(post.get("overall_class")),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50AWBackendControlMatrixClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50AW",
        "phase_status": "completed_backend_control_matrix_classifier"
        if check_pass == len(checks)
        else "incomplete_backend_control_matrix_classifier",
        "promotion_status": "non_promoting_analysis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "classes": CLASSES,
        "source_artifacts": {
            "source_50ar_summary": _rel(args.source_50ar_summary),
            "source_50at_summary": _rel(args.source_50at_summary),
            "source_50av_summary": _rel(args.source_50av_summary),
            "source_50au_summary": _rel(args.source_50au_summary),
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
            "native_precondition_claim_blocked": True,
            "naturalization_claim_blocked": True,
            "robust_margin_design_recommended": post["overall_class"]
            == "backend_controls_do_not_resolve_gpu_model_stratum",
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        _repo(args.summary_config),
        {
            "schema_name": "P30Step50AWBackendControlMatrixClassifierConfig",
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
                "same_branch_map_across_controls": post["same_branch_map_across_controls"],
                "next_step": post["next_step"],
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
