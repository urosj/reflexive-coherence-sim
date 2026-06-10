#!/usr/bin/env python3
"""P30 Step 51ZP: classify Step 51 closure and fixed-capture need."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZO_SUMMARY = (
    ROOT
    / "outputs/p30/step51zo-fixed-two-stage-existing-row-validation-v1"
    / "p30_step51zo_fixed_two_stage_existing_row_validation_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step51zp-step51-closure-fixed-capture-need-classifier-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step51zp_step51_closure_fixed_capture_need_classifier_summary_v1.json"


INTRO = """\
Step 51ZP decides what 51ZO means for the Step 51 arc.

The question is not whether another fixed capture is allowed. The question is
whether it would add reusable understanding. If the missing cells are an
observed topology-gate absence rather than missing data, rerunning the same
surface would be process drift.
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
        description="Classify whether Step 51 should close or run another fixed capture.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zo-summary", type=Path, default=SOURCE_51ZO_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step51zp_step51_closure_fixed_capture_need_classifier")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _post_result(source_51zo: dict[str, Any]) -> dict[str, Any]:
    post_51zo = source_51zo.get("post_result_classification") or {}
    topology_supported = bool(post_51zo.get("topology_gate_supported"))
    phase_supported = bool(post_51zo.get("phase_gate_supported_within_available_topology"))
    no_alignment = int(post_51zo.get("aligned_cell_count") or 0) == 0
    missing_cells = int(post_51zo.get("missing_cell_count") or 0)
    if topology_supported and phase_supported and no_alignment:
        step_class = "step51_closes_as_conditioned_support_boundary_not_generator"
        fixed_capture_decision = "do_not_rerun_same_fixed_surface_now"
        reason = (
            "51ZO already answered the fixed validation question at the current evidence level: topology gates component availability, and phase separates components where they are available. "
            "The missing cells are the observed weak-topology absence, not a file or capture failure."
        )
    elif missing_cells > 0:
        step_class = "step51_fixed_capture_incomplete_due_to_missing_evidence"
        fixed_capture_decision = "consider_true_fixed_capture_only_if_missing_cells_are_capture_gaps"
        reason = "51ZO left missing cells that may be evidence gaps rather than topology absences."
    else:
        step_class = "step51_two_stage_boundary_not_supported"
        fixed_capture_decision = "do_not_expand_panel_reclassify_or_close"
        reason = "51ZO did not support the declared two-stage boundary."
    return {
        "class": step_class,
        "fixed_capture_decision": fixed_capture_decision,
        "reason": reason,
        "step51_closed": step_class == "step51_closes_as_conditioned_support_boundary_not_generator",
        "closed_as": "conditioned_support_hierarchy_boundary",
        "not_closed_as": [
            "support generator",
            "support abundance",
            "native expression",
            "naturalization",
            "identity",
            "learning",
            "basin objecthood",
        ],
        "reusable_result": {
            "substrate": "role_resolved_support_hierarchy",
            "topology_gate": "component_availability_or_strength",
            "phase_gate": "component_alignment_after_availability",
            "current_blocker": "no topology found that naturally makes field/near/selector components co-available and aligned",
        },
        "next_arc": {
            "step_id": "52A",
            "title": "Component-Availability Generator Design",
            "mode": "analysis_only_design",
            "purpose": (
                "Start from the Step 51 boundary and design for topology that naturally makes field, near-overlap, and selector components co-available before any validation run."
            ),
            "cuda_gate": "No CUDA until the generator function and reusable object are defined.",
        },
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    lines = [
        "# P30 Step 51ZP - Step 51 Closure / Fixed Capture Need Classifier",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Classification",
        "",
        f"- Class: `{post['class']}`",
        f"- Fixed capture decision: `{post['fixed_capture_decision']}`",
        f"- Step 51 closed: {post['step51_closed']}",
        "",
        "## Interpretation",
        "",
        summary["interpretation"],
        "",
        "## Next Arc",
        "",
        f"{post['next_arc']['step_id']} - {post['next_arc']['title']}",
        "",
    ]
    _write_text(path, "\n".join(lines))


def main() -> int:
    args = _parse_args()
    out_root = args.out_root if args.out_root.is_absolute() else ROOT / args.out_root
    out_root.mkdir(parents=True, exist_ok=True)

    source_path = args.source_51zo_summary if args.source_51zo_summary.is_absolute() else ROOT / args.source_51zo_summary
    source_51zo = _load_json(source_path)
    post = _post_result(source_51zo)
    checks = {
        "source_51zo_loaded": source_51zo.get("verdict")
        == "step51zo_existing_rows_validate_topology_gate_and_phase_split_without_alignment_non_promoting",
        "topology_gate_supported_in_51zo": bool(
            (source_51zo.get("post_result_classification") or {}).get("topology_gate_supported")
        ),
        "phase_gate_supported_in_available_topology": bool(
            (source_51zo.get("post_result_classification") or {}).get("phase_gate_supported_within_available_topology")
        ),
        "no_alignment_promoted": int((source_51zo.get("post_result_classification") or {}).get("aligned_cell_count") or 0)
        == 0,
        "same_surface_rerun_rejected": post["fixed_capture_decision"] == "do_not_rerun_same_fixed_surface_now",
        "next_arc_is_design_before_cuda": post["next_arc"]["mode"] == "analysis_only_design",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step51ZPStep51ClosureFixedCaptureNeedClassifierSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "51ZP",
        "phase_status": "completed_step51_closure_fixed_capture_need_classifier"
        if check_pass == len(checks)
        else "incomplete_step51_closure_fixed_capture_need_classifier",
        "promotion_status": "analysis_only_closure_classifier",
        "verdict": "step51zp_step51_closed_as_conditioned_support_boundary_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zo_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "Step 51 should close here. It produced a reusable conditioned support boundary: a recurring role hierarchy exists, topology gates component availability, and phase gates alignment only after availability. "
            "Rerunning the same fixed surface would not answer the next question. The next object is a generator design: what topology or regime naturally makes field, near-overlap, and selector components co-available?"
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "step51_closed": post["step51_closed"],
            "no_support_solution_claim": True,
            "no_naturalization_claim": True,
        },
    }
    summary_path = out_root / f"{args.artifact_stem}_summary.json"
    report_path = out_root / f"{args.artifact_stem}_report.md"
    _write_json(summary_path, summary)
    _write_report(report_path, summary)
    _write_json(
        args.summary_config if args.summary_config.is_absolute() else ROOT / args.summary_config,
        {
            "schema_name": "P30Step51ZPStep51ClosureFixedCaptureNeedClassifierConfig",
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
                "check_pass_count": check_pass,
                "check_total_count": len(checks),
                "class": post["class"],
                "next_step": post["next_arc"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
