#!/usr/bin/env python3
"""P30 Step 51A: review Step 49/50 through the anti-proxy method gate."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_ROOT = ROOT / "outputs/p30/step51a-step49-50-foundational-gap-review-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51a_step49_50_foundational_gap_review_summary_v1.json"
P30I = ROOT / "experiments/papers/30I-NaturalizationOfProbedCapacityInPDE-RC.md"
P30G = ROOT / "experiments/papers/30G-ObservationDrivenClassificationsExperimentsLog.md"
CLOSURE_SUMMARY = (
    ROOT
    / "outputs/p30/step50-closure-methodological-evidence-v1"
    / "step50_closure_reusable_evidence_summary.json"
)


INTRO = """\
Step 51A begins after Step 50 is closed.

Step 51 does not continue the selector-window or focus-proxy neighborhood. It
starts from the updated method: classification is useful only when it adds
reusable or generative leverage, and naturalization must avoid the
proxy-localization trap.

The first question is therefore retrospective and foundational:

  What did Step 49 and Step 50 actually add to the audit questions, and where
  did the path stop answering the original naturalization question?

No CUDA should run in Step 51A.
"""


def _rel(path: Path) -> str:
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
        description="Review Step 49/50 through the Step 51 anti-proxy method gate.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51a_step49_50_foundational_gap_review")
    parser.add_argument("--p30i", type=Path, default=P30I)
    parser.add_argument("--p30g", type=Path, default=P30G)
    parser.add_argument("--closure-summary", type=Path, default=CLOSURE_SUMMARY)
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _review_payload(closure: dict[str, Any]) -> dict[str, Any]:
    step49 = {
        "what_it_added": [
            "bounded probes can expose PDE-RC capacities without proving native expression",
            "local C/polarity support can reveal source-susceptible, amplitude-conditioned response",
            "split execution, post-split difference, and meaningful post-split geometry are separate ladder rungs",
            "probe withdrawal matters because support-dependent expression is not native expression",
        ],
        "reusable_classes": [
            "bounded_probe_exposes_capacity_without_proof",
            "probe_supported_local_polarity_capacity",
            "split_event_is_not_geometry",
            "post_split_difference_requires_coupling",
        ],
        "audit_contribution": (
            "Step 49 supplies the interrogation side of the audit: what the system can express when the observer supplies "
            "locality, polarity, coupling, or support."
        ),
    }
    step50 = {
        "what_it_added": [
            "probe-exposed capacity did not become native under the tested no-probe regime",
            "support translation into hand-designed geometry did not naturalize the function",
            "near-critical runtime-amplification surfaces can change class across GPU strata",
            "classification can drift into local process optimization if proxy metrics become the target",
        ],
        "reusable_classes": [
            "probe_exposed_capacity_without_native_generator",
            "support_translation_does_not_naturalize_capacity",
            "near_critical_runtime_amplification_surface",
            "classification_drift_into_local_process_optimization",
            "proxy_localization_trap",
        ],
        "audit_contribution": (
            "Step 50 supplies the naturalization boundary: the missing object is not a better selector proxy, but an "
            "endogenous generator of the support function."
        ),
    }
    gap = {
        "original_audit_question": "Can the system generate, from its own regime, the boundary/support function that a probe supplied?",
        "where_step50_drifted": (
            "The endogenous function sought was operationalized as selector/focus/neck/source-specific proxy gates. "
            "Those gates became local optimization targets."
        ),
        "missing_foundational_object": "endogenous_generator_of_support",
        "why_it_matters": (
            "Without this object, the method can keep improving proxy passability while never showing that the system "
            "supplies the missing function for itself."
        ),
        "do_not_continue": [
            "do not continue selector-window tuning",
            "do not restart Step 50 CUDA",
            "do not treat proxy passability as naturalization",
            "do not promote local observation tags into becoming classes",
        ],
    }
    value_gate = {
        "classification_must_add": [
            "new contrast",
            "new boundary",
            "new question",
            "new ladder rung",
            "new operator",
            "new theory distinction",
        ],
        "anti_proxy_audit": [
            "original probe function",
            "endogenous function sought",
            "proxy metric",
            "local optimization target",
            "native regime expression",
        ],
        "audit_question": "Did the system become more native, or did the proxy merely become more passable?",
    }
    next_step = {
        "step_id": "51B",
        "title": "Endogenous Support Generator Taxonomy",
        "mode": "analysis_only",
        "purpose": (
            "Define reusable candidate classes for endogenous support generation before any new CUDA runner is allowed."
        ),
        "success_shape": [
            "candidate generator classes are not proxy metrics",
            "each candidate states the support function it would generate",
            "each candidate states what would count as native expression",
            "CUDA remains blocked until at least one candidate is generative and operationally testable",
        ],
    }
    return {
        "step49_review": step49,
        "step50_review": step50,
        "gap_classification": gap,
        "classification_value_gate": value_gate,
        "next_step": next_step,
        "closure_summary_classes": {
            "final_class": closure.get("final_class"),
            "method_warning": closure.get("method_warning"),
            "method_update": closure.get("method_update"),
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    gap = post["gap_classification"]
    lines = [
        "# P30 Step 51A - Step 49/50 Foundational Gap Review",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Final Class",
        "",
        f"`{post['overall_class']}`",
        "",
        "## Gap",
        "",
        gap["original_audit_question"],
        "",
        f"Missing object: `{gap['missing_foundational_object']}`",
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
    closure = _load_json(args.closure_summary if args.closure_summary.is_absolute() else ROOT / args.closure_summary)
    post = _review_payload(closure)
    post["overall_class"] = "endogenous_support_generator_gap_after_probe_and_proxy_review"
    checks = {
        "p30i_exists": (args.p30i if args.p30i.is_absolute() else ROOT / args.p30i).exists(),
        "p30g_exists": (args.p30g if args.p30g.is_absolute() else ROOT / args.p30g).exists(),
        "closure_summary_loaded": bool(closure),
        "step50_closed": closure.get("claim_boundary", {}).get("step50_cuda_closed") is True,
        "next_step_defined": post["next_step"]["step_id"] == "51B",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    interpretation = (
        "Step 51A classifies the Step 49/50 gap as an endogenous support generator gap. Step 49 exposed capacities "
        "under bounded support. Step 50 showed that translating that support into local proxy gates did not naturalize "
        "the capacity and created a proxy-localization trap. The next object must be a generator taxonomy, not another "
        "selector/focus tuning step."
    )
    summary = {
        "schema_name": "P30Step51AStep49Step50FoundationalGapReviewSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51A",
        "phase_status": "completed_step49_50_foundational_gap_review"
        if check_pass == len(checks)
        else "incomplete_step49_50_foundational_gap_review",
        "promotion_status": "analysis_only_non_promoting_method_reset",
        "verdict": "step51a_endogenous_support_generator_gap_classified_non_promoting",
        "intro": INTRO,
        "source_artifacts": {
            "p30i": _rel(args.p30i if args.p30i.is_absolute() else ROOT / args.p30i),
            "p30g": _rel(args.p30g if args.p30g.is_absolute() else ROOT / args.p30g),
            "closure_summary": _rel(args.closure_summary if args.closure_summary.is_absolute() else ROOT / args.closure_summary),
        },
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": interpretation,
        "claim_boundary": {
            "analysis_only": True,
            "no_cuda": True,
            "step50_closed": True,
            "no_naturalization_claim": True,
            "no_native_generator_claim": True,
            "no_reproduction_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51AStep49Step50FoundationalGapReviewConfig",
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
                "missing_object": post["gap_classification"]["missing_foundational_object"],
                "next_step": post["next_step"]["step_id"],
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
