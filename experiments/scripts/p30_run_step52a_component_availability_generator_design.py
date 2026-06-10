#!/usr/bin/env python3
"""P30 Step 52A: component-availability generator design."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
SOURCE_51ZP_SUMMARY = (
    ROOT
    / "outputs/p30/step51zp-step51-closure-fixed-capture-need-classifier-v1"
    / "p30_step51zp_step51_closure_fixed_capture_need_classifier_summary.json"
)
OUT_ROOT = ROOT / "outputs/p30/step52a-component-availability-generator-design-v1"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step52a_component_availability_generator_design_summary_v1.json"


INTRO = """\
Step 52A starts the next arc after Step 51 closure.

Step 51 found a conditioned support boundary, not a generator. The next object
is therefore not another validation of the same separated phases. It is the
generator function that could make field-rich, near-overlap, and selector-rich
components co-available in one topology/phase neighborhood.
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
        description="Define the Step 52 component-availability generator design.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--source-51zp-summary", type=Path, default=SOURCE_51ZP_SUMMARY)
    parser.add_argument("--out-root", type=Path, default=OUT_ROOT)
    parser.add_argument("--artifact-stem", default="p30_step52a_component_availability_generator_design")
    parser.add_argument("--summary-config", type=Path, default=SUMMARY_CONFIG)
    return parser.parse_args()


def _generator_ladder() -> list[dict[str, str]]:
    return [
        {
            "rung": "CA0_separated_components",
            "definition": "Field-rich, near-overlap, and selector-rich components exist only in separated phases or topologies.",
        },
        {
            "rung": "CA1_two_component_coavailability",
            "definition": "Two required components become co-available in the same topology and phase neighborhood.",
        },
        {
            "rung": "CA2_three_component_coavailability",
            "definition": "Field-rich, near-overlap, and selector-rich functions are all available in one topology/phase neighborhood.",
        },
        {
            "rung": "CA3_aligned_component_candidate",
            "definition": "The co-available components express an aligned selector-field candidate before coupling.",
        },
        {
            "rung": "CA4_recurrent_component_availability",
            "definition": "The component-availability pattern recurs across seeds or equivalent topology instances.",
        },
        {
            "rung": "CA5_native_component_availability_pool",
            "definition": "The regime naturally produces multiple eligible component-availability candidates without hand-picking one surface.",
        },
    ]


def _candidate_generator_classes() -> list[dict[str, Any]]:
    return [
        {
            "class_id": "phase_retention_component_availability_generator",
            "function": "retain field/neighborhood focus into the later selector-rich phase",
            "why_from_step51": "Step51 topology A shows near-high field first, near-overlap next, selector-rich later.",
            "risk": "can become focus-retention proxy tuning if not checked against co-availability.",
        },
        {
            "class_id": "selector_acceleration_component_availability_generator",
            "function": "bring selector competence earlier while field focus is still available",
            "why_from_step51": "The field-rich window appears before strict selector competence.",
            "risk": "can overfit selector score and lose field/body support.",
        },
        {
            "class_id": "carrier_reflux_component_availability_generator",
            "function": "use carrier/body reflux to return field support toward the split neighborhood during selector maturation",
            "why_from_step51": "Earlier P30 carrier ecology showed peak/body and body/reflux distinctions that may supply persistence without explicit probes.",
            "risk": "must not become a split-feedback or local C/polarity probe in disguise.",
        },
        {
            "class_id": "dual_reservoir_exchange_topology_generator",
            "function": "create a topology with one support region maintaining field focus while another matures selector polarity, with exchange between them",
            "why_from_step51": "Topology, not phase alone, gates whether components exist.",
            "risk": "too many geometry degrees of freedom unless reduced to one fixed contrast against Step51 anchors.",
        },
    ]


def _preferred_design() -> dict[str, Any]:
    return {
        "class_id": "phase_retention_component_availability_generator",
        "reason": (
            "It is the smallest generator function implied by Step51: the components already appear in one exact-C0 topology, but at different times. "
            "The first reusable design question is whether the regime can retain the field/near component into the selector-rich window without probe support."
        ),
        "not_a_metric_target": (
            "Do not optimize field_focus_score or selector_score separately. The object is co-availability of functions in one topology/phase neighborhood."
        ),
        "first_existing_evidence_question": (
            "Across existing Step50 rows, are there selector-rich rows with above-baseline retained field fraction, or field-rich rows with rising selector fraction?"
        ),
    }


def _post_result() -> dict[str, Any]:
    return {
        "class": "component_availability_generator_design_defined",
        "current_starting_rung": "CA0_separated_components",
        "target_next_rung": "CA1_two_component_coavailability",
        "generator_ladder": _generator_ladder(),
        "candidate_generator_classes": _candidate_generator_classes(),
        "preferred_generator_class": _preferred_design(),
        "validation_rule": (
            "Future CUDA is allowed only after existing rows are audited for retention/acceleration signatures and one fixed generator contrast is declared."
        ),
        "next_step": {
            "step_id": "52B",
            "title": "Existing Component-Retention / Acceleration Evidence Audit",
            "mode": "analysis_only_existing_rows",
            "purpose": (
                "Audit existing Step50 rows for co-availability precursors before designing any new geometry or CUDA run."
            ),
        },
        "not_claimed": [
            "component co-availability found",
            "support generator validated",
            "native expression",
            "naturalization",
            "abundance",
        ],
    }


def _write_report(path: Path, summary: dict[str, Any]) -> None:
    post = summary["post_result_classification"]
    preferred = post["preferred_generator_class"]
    lines = [
        "# P30 Step 52A - Component-Availability Generator Design",
        "",
        "## Verdict",
        "",
        summary["verdict"],
        "",
        "## Preferred Generator",
        "",
        f"`{preferred['class_id']}`",
        "",
        preferred["reason"],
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

    source_path = args.source_51zp_summary if args.source_51zp_summary.is_absolute() else ROOT / args.source_51zp_summary
    source_51zp = _load_json(source_path)
    post = _post_result()
    checks = {
        "source_51zp_loaded": source_51zp.get("verdict")
        == "step51zp_step51_closed_as_conditioned_support_boundary_non_promoting",
        "step51_closed_before_generator_design": bool(
            (source_51zp.get("post_result_classification") or {}).get("step51_closed")
        ),
        "ladder_starts_at_ca0": post["current_starting_rung"] == "CA0_separated_components",
        "target_next_rung_is_two_component": post["target_next_rung"] == "CA1_two_component_coavailability",
        "preferred_generator_declared": post["preferred_generator_class"]["class_id"]
        == "phase_retention_component_availability_generator",
        "next_step_existing_rows_before_cuda": post["next_step"]["mode"] == "analysis_only_existing_rows",
    }
    check_pass = sum(1 for value in checks.values() if bool(value))
    summary = {
        "schema_name": "P30Step52AComponentAvailabilityGeneratorDesignSummary",
        "schema_version": "1.0.0",
        "date": "2026-05-30",
        "step_id": "52A",
        "phase_status": "completed_component_availability_generator_design"
        if check_pass == len(checks)
        else "incomplete_component_availability_generator_design",
        "promotion_status": "analysis_only_design",
        "verdict": "step52a_component_availability_generator_design_defined_non_promoting",
        "intro": INTRO,
        "source_artifacts": {"source_51zp_summary": _rel(source_path)},
        "checks": checks,
        "check_pass_count": check_pass,
        "check_total_count": len(checks),
        "post_result_classification": post,
        "interpretation": (
            "52A converts the Step51 boundary into a generator problem. The next target is not a better score; it is co-availability of the separated functions. "
            "The preferred first generator class is phase retention: keep field/near support available until selector competence appears."
        ),
        "claim_boundary": {
            "analysis_only": True,
            "cuda_dispatched": False,
            "generator_design_only": True,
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
            "schema_name": "P30Step52AComponentAvailabilityGeneratorDesignConfig",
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
                "next_step": post["next_step"]["step_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if check_pass == len(checks) else 2


if __name__ == "__main__":
    raise SystemExit(main())
