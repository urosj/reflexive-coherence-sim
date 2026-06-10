from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP7D = ROOT / "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step8-evidence-inference-labels-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step8_evidence_inference_labeling_summary_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _label_for_finding(finding_id: str) -> dict[str, Any]:
    measured = ["measured_outcome"]
    inferred = ["measured_outcome", "inferred_mechanism"]
    if finding_id in {
        "whole_field_l0_does_not_detect_leaky_controls",
        "localized_l0_does_not_make_leakage_separable",
        "a10_positive_is_active_tensioned_not_relaxed",
        "transit_remains_exploratory",
        "runtime_envelope_is_major_l0_driver",
        "i50_partial_recovery_not_fixed_like",
        "l0_channels_separate_under_envelope_change",
        "l1_l2_unavailable_on_real_retrospective_artifacts",
        "l0_is_not_general_geometry_quality_score",
    }:
        return {
            "labels": measured,
            "label_basis": "Computed Step-7/7B/7C L0 reports, null deltas, effect deltas, or contract availability status.",
            "allowed_language": "diagnostic readback",
            "blocked_language": ["causal mechanism", "claim promotion"],
        }
    if finding_id == "adaptive_i3_cadence_dominates_homeostasis":
        return {
            "labels": inferred,
            "label_basis": "Mechanism inferred from matched E0/E1/E2/E3/E4 L0 effect decomposition.",
            "allowed_language": "bounded inferred mechanism",
            "blocked_language": ["causal proof", "event semantics"],
        }
    return {
        "labels": ["unsupported_speculation"],
        "label_basis": "No Paper-27C-safe mapping was declared for this finding.",
        "allowed_language": "unsupported",
        "blocked_language": ["measured outcome", "mechanism claim"],
    }


def _build_summary(step7d: dict[str, Any]) -> dict[str, Any]:
    labeled_findings = []
    for finding in step7d["frozen_findings"]:
        label = _label_for_finding(finding["finding_id"])
        labeled_findings.append(
            {
                "finding_id": finding["finding_id"],
                "summary": finding["summary"],
                **label,
                "evidence_refs": finding.get("evidence_refs", []),
            }
        )
    return {
        "schema_id": "p28_step8_evidence_inference_labeling_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_8",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_step7d_ref": "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json",
        "claim_ceiling": "diagnostic",
        "current_state_only": True,
        "not_p28_completion": True,
        "current_state_boundary": (
            "Step 8 records the current L0 evidence discipline. It does not declare P28 complete, and it does not "
            "prevent later P28 steps from adding better telemetry, higher-resolution readback, L1/L2 Hessian-stable runs, "
            "L3 curvature-update analysis, or new envelope tests."
        ),
        "synthesis_sentence": step7d["synthesis_sentence"],
        "labeled_findings": labeled_findings,
        "paper27c_category_rules": {
            "measured_outcome": [
                "reported L0 alignment/tension/persistence values",
                "shifted-mask null deltas",
                "Step-7B localized effect deltas",
                "Step-7C envelope effect deltas",
                "availability/unavailability status such as L1/L2 Hessian gate failure",
            ],
            "recorded_design_intent": [
                "A10 event-support geometry intent",
                "B17/B21 transit-bearing geometry intent",
                "P26H/P21E envelope definitions",
            ],
            "inferred_mechanism": [
                "adaptive i3 cadence as dominant pressure source",
                "homeostasis as modulator",
                "i50 as partial recovery",
                "alignment/tension/persistence channel separation as interpretation of measured deltas",
            ],
            "unsupported_speculation": [
                "subjective experience",
                "agency",
                "formal spark/collapse",
                "semantic transfer",
                "leakage proof from L0",
                "transit proof from L0",
                "general geometry-quality ranking from L0",
            ],
        },
        "language_contract": {
            "prefer": [
                "diagnostic readback",
                "bounded L0 evidence",
                "runtime-pressure-sensitive geometry-use",
                "alignment/tension/persistence channel separation",
                "partial recovery with persistence caveat",
            ],
            "avoid_or_block": step7d["blocked_claims"],
            "required_qualifications": [
                "L0 is not a general geometry-quality score.",
                "E4/i50 is alignment/tension recovered but persistence not recovered.",
                "Leakage and transit are not proven by L0.",
                "Adaptive i3 cadence is an inferred pressure source from matched L0 contrasts, not causal proof.",
                "This is the current L0 state, not the end of P28.",
            ],
        },
        "future_p28_open_paths": [
            "higher-resolution telemetry/readback for route and membrane masks",
            "Hessian-stable L1/L2 runs or alternative second-derivative smoothing gates",
            "L3 curvature-update analysis with sufficient cadence",
            "operator/geometry-provenance-safe L4 induced-geometry alignment",
            "new envelope tests that isolate domain adaptation from time-step, homeostasis, and boundary effects",
            "new source families only after preserving envelope-stratified comparisons",
        ],
        "step9_ready": True,
        "implementation_boundary": [
            "Step 8 is a labeling and language-discipline artifact.",
            "Step 8 does not rerun analysis, simulation, or validation campaigns.",
            "Step 8 is not the final P28 capstone.",
        ],
    }


def _markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 8 Evidence and Inference Labeling",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        f"- current_state_only: `{summary['current_state_only']}`",
        f"- not_p28_completion: `{summary['not_p28_completion']}`",
        f"- step9_ready: `{summary['step9_ready']}`",
        "",
        "## Boundary",
        "",
        summary["current_state_boundary"],
        "",
        "## Synthesis Sentence",
        "",
        summary["synthesis_sentence"],
        "",
        "## Labeled Findings",
        "",
        "| finding | labels | allowed language |",
        "|---|---|---|",
    ]
    for finding in summary["labeled_findings"]:
        lines.append(
            "| `{}` | `{}` | `{}` |".format(
                finding["finding_id"],
                ", ".join(finding["labels"]),
                finding["allowed_language"],
            )
        )
    lines.extend(
        [
            "",
            "## Required Qualifications",
            "",
        ]
    )
    for item in summary["language_contract"]["required_qualifications"]:
        lines.append(f"- {item}")
    lines.extend(["", "## Future P28 Open Paths", ""])
    for item in summary["future_p28_open_paths"]:
        lines.append(f"- {item}")
    lines.extend(["", "Boundary: Step 8 labels current L0 evidence; it does not complete P28.", ""])
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step7d = _load(Path(args.step7d_summary))
    summary = _build_summary(step7d)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step8_evidence_inference_labeling_summary.md"
    md_path.write_text(_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Paper-28 Step-8 evidence/inference labeling artifact.")
    parser.add_argument("--step7d-summary", default=str(DEFAULT_STEP7D))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(
        "[P28] Step 8 complete: "
        f"{len(summary['labeled_findings'])} labeled findings, summary={_rel(Path(args.summary_out))}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
