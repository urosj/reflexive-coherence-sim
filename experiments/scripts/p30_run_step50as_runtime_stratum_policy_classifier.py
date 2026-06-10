#!/usr/bin/env python3
"""P30 Step 50AS: classify runtime-stratum policy after 50AR."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step50as-runtime-stratum-policy-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step50as_runtime_stratum_policy_classifier_summary_v1.json"
SOURCE_50AR_SUMMARY = (
    ROOT
    / "outputs/p30/step50ar-device-stratified-exact-c0-repeatability-audit-v1"
    / "p30_step50ar_device_stratified_exact_c0_repeatability_audit_summary.json"
)


INTRO = """\
Step 50AS classifies what 50AR means for the Step 50 naturalization arc.

50AR tightened the repeatability question: one copied C0 anchor file, one seed,
one fixed Appendix-C packet id, no probe, no split feedback, and no coupling.
The near selector branch still appeared on the RTX 5060 Ti stratum and remained
absent on the RTX 3060 stratum. That means the lower-anchor surface is not
ready to function as a native precondition in the P30I sense. It is a
runtime-stratum-sensitive near-critical expression.

The policy question is not whether to call the branch a failure. It is what
class it belongs to and what it may be used for. Under the Classification of
Becoming method, 50AS names the observed boundary before any new geometry
search is launched.
"""


CLASSES = [
    {
        "class_id": "runtime_stratum_policy_classifier",
        "definition": "Classifies whether a post-audit surface may be used for naturalization continuation.",
        "introduced_by": "P30 Step 50AS",
        "promotion_allowed": False,
    },
    {
        "class_id": "implementation_stratum_sensitive_near_critical_precondition",
        "definition": "A precondition-like surface exists under fixed C0 and packet identity, but its expression follows GPU/runtime stratum.",
        "introduced_by": "P30 Step 50AS",
        "promotion_allowed": False,
    },
    {
        "class_id": "device_pinned_probe_surface_not_native_precondition",
        "definition": "A surface may be used as a diagnostic probe only when the device stratum is declared and pinned.",
        "introduced_by": "P30 Step 50AS",
        "promotion_allowed": False,
    },
    {
        "class_id": "cross_device_robustness_required_for_naturalization",
        "definition": "A candidate native precondition must survive declared runtime strata or explicitly scope itself to one implementation stratum.",
        "introduced_by": "P30 Step 50AS",
        "promotion_allowed": False,
    },
]


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Classify P30 Step 50AR runtime-stratum policy.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-50ar-summary", type=Path, default=SOURCE_50AR_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step50as_runtime_stratum_policy_classifier")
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


def _classify(source: dict[str, Any]) -> dict[str, Any]:
    post = source.get("post_result_classification") or {}
    overall = str(post.get("overall_class"))
    by_model = post.get("by_model") or {}
    by_device = post.get("by_device") or {}
    reproduced_models = [
        model
        for model, item in by_model.items()
        if str(item.get("branch_class")) in {"near_selector_branch_reproduced", "aligned_selector_branch_reproduced"}
    ]
    absent_models = [
        model
        for model, item in by_model.items()
        if str(item.get("branch_class")) == "near_selector_branch_absent"
    ]
    all_devices_stable = all(
        str(item.get("branch_class")) != "mixed_branch_repeatability" for item in by_device.values()
    )

    if overall == "gpu_model_stratified_fixed_c0_near_surface":
        policy_class = "implementation_stratum_sensitive_near_critical_precondition"
        verdict = "step50as_runtime_stratum_sensitive_near_critical_precondition_non_promoting"
        permitted_use = "device_pinned_probe_surface_only"
        blocked_use = "native_precondition_or_naturalization_evidence"
        next_step = "step50at_cross_device_robust_margin_design_defined_not_run"
        recommendation = (
            "Do not continue naturalization from the lower-anchor near surface as if it were native. "
            "Either use it only as a device-pinned diagnostic probe, or redesign for a robust-margin "
            "precondition whose expression is not sitting on a hidden implementation boundary."
        )
    elif overall == "fixed_c0_near_surface_reproducible_across_devices":
        policy_class = "fixed_contract_repeatable_precondition_candidate"
        verdict = "step50as_fixed_contract_repeatable_precondition_candidate_non_promoting"
        permitted_use = "fixed_contract_prepare_continuation_after_specificity_gate"
        blocked_use = "unqualified_native_or_recurrent_claim"
        next_step = "step50at_source_specificity_before_coupling_defined_not_run"
        recommendation = (
            "Treat the surface as repeatable under the fixed contract, but still require source/control "
            "specificity before coupling or naturalization continuation."
        )
    elif overall == "fixed_c0_near_surface_absent_across_devices":
        policy_class = "fixed_contract_surface_disappeared"
        verdict = "step50as_fixed_contract_surface_disappeared_non_promoting"
        permitted_use = "negative_boundary_evidence"
        blocked_use = "geometry_continuation"
        next_step = "step50at_return_to_precondition_design_defined_not_run"
        recommendation = (
            "Do not continue this surface. Treat disappearance as evidence that the prior near branch was "
            "not a stable native precondition."
        )
    else:
        policy_class = "unresolved_runtime_stratum_boundary"
        verdict = "step50as_unresolved_runtime_stratum_boundary_non_promoting"
        permitted_use = "runtime_diagnostic_only"
        blocked_use = "geometry_or_coupling_continuation"
        next_step = "step50at_serial_runtime_order_audit_defined_not_run"
        recommendation = (
            "Do not continue geometry or coupling until the runtime boundary is resolved or a different "
            "precondition is selected."
        )

    return {
        "verdict": verdict,
        "overall_class": policy_class,
        "source_50ar_class": overall,
        "source_50ar_verdict": source.get("verdict"),
        "permitted_use": permitted_use,
        "blocked_use": blocked_use,
        "next_step": next_step,
        "recommendation": recommendation,
        "reproduced_models": reproduced_models,
        "absent_models": absent_models,
        "all_devices_stable_within_model": all_devices_stable,
        "policy_boundary": {
            "device_stratum_is_declared_regime_parameter": bool(reproduced_models and absent_models),
            "naturalization_claim_blocked": True,
            "geometry_continuation_requires_new_contract": True,
            "device_pinned_continuation_is_probe_not_proof": True,
            "cross_device_robustness_is_new_gate": True,
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 50AS - Runtime-Stratum Policy Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Overall class: `{post['overall_class']}`",
        f"- Source 50AR class: `{post['source_50ar_class']}`",
        f"- Permitted use: `{post['permitted_use']}`",
        f"- Blocked use: `{post['blocked_use']}`",
        f"- Reproduced models: `{post['reproduced_models']}`",
        f"- Absent models: `{post['absent_models']}`",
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
    source = _load_json(args.source_50ar_summary)
    post = _classify(source)
    interpretation = (
        "50AS classifies 50AR as a policy boundary, not a geometry result. The lower-anchor near surface is "
        "real under the fixed-C0/fixed-packet audit, but it is not implementation-agnostic: it follows the GPU "
        "model stratum. In P30I terms, this blocks native-precondition and naturalization claims. A capacity "
        "whose precondition appears only on one hidden implementation stratum is still probe/implementation "
        "dependent. It can be used as a sensitive diagnostic surface, but not as evidence that the RC regime "
        "has learned to generate the boundary for itself."
    )
    next_step_definition = (
        "Step 50AT should be defined but not launched here as a new design boundary: cross-device robust-margin "
        "precondition design. The next CUDA work should not merely pin RTX 5060 Ti and continue. It should either "
        "declare a device-pinned probe branch explicitly, or redesign the native precondition so the observed "
        "selector/focus relation has enough margin to survive the declared runtime strata."
    )
    checks = {
        "source_50ar_loaded": source.get("verdict")
        == "step50ar_gpu_model_stratified_fixed_c0_near_surface_non_promoting",
        "source_checks_passed": source.get("check_pass_count") == source.get("check_total_count"),
        "runtime_policy_classified": bool(post.get("overall_class")),
        "naturalization_blocked": bool((post.get("policy_boundary") or {}).get("naturalization_claim_blocked")),
        "cross_device_gate_declared": bool((post.get("policy_boundary") or {}).get("cross_device_robustness_is_new_gate")),
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step50ASRuntimeStratumPolicyClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "50AS",
        "phase_status": "completed_runtime_stratum_policy_classifier"
        if check_pass == len(checks)
        else "incomplete_runtime_stratum_policy_classifier",
        "promotion_status": "non_promoting_analysis_classifier",
        "verdict": post["verdict"],
        "intro": INTRO,
        "classes": CLASSES,
        "source_artifacts": {"source_50ar_summary": _rel(args.source_50ar_summary)},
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
            "runtime_stratum_control_required": True,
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
            "schema_name": "P30Step50ASRuntimeStratumPolicyClassifierConfig",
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
                "permitted_use": post["permitted_use"],
                "blocked_use": post["blocked_use"],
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
