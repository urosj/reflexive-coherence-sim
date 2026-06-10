from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STEP7 = ROOT / "experiments/configs/p28_step7_retrospective_comparison_summary_v1.json"
DEFAULT_STEP7B = ROOT / "experiments/configs/p28_step7b_envelope_stratified_localized_reanalysis_summary_v1.json"
DEFAULT_STEP7C = ROOT / "experiments/configs/p28_step7c_envelope_mechanism_decomposition_summary_v1.json"
DEFAULT_OUT_ROOT = ROOT / "outputs/p28/step7d-l0-boundary-synthesis-v1"
DEFAULT_SUMMARY = ROOT / "experiments/configs/p28_step7d_l0_diagnostic_boundary_synthesis_v1.json"


def _rel(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(ROOT))
    except ValueError:
        return str(path)


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _finding(summary: dict[str, Any], finding_id: str) -> dict[str, Any] | None:
    for finding in summary.get("result_interpretation", []) + summary.get("findings", []):
        if finding.get("finding_id") == finding_id:
            return finding
    return None


def _build_synthesis(step7: dict[str, Any], step7b: dict[str, Any], step7c: dict[str, Any]) -> dict[str, Any]:
    hypothesis = step7c["hypothesis_verdict"]
    return {
        "schema_id": "p28_step7d_l0_diagnostic_boundary_synthesis_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_7d",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "source_artifacts": {
            "step7_summary_ref": "experiments/configs/p28_step7_retrospective_comparison_summary_v1.json",
            "step7b_summary_ref": "experiments/configs/p28_step7b_envelope_stratified_localized_reanalysis_summary_v1.json",
            "step7c_summary_ref": "experiments/configs/p28_step7c_envelope_mechanism_decomposition_summary_v1.json",
        },
        "claim_ceiling": "diagnostic",
        "synthesis_sentence": (
            "P28 L0 flux-gradient alignment is a runtime-pressure-sensitive geometry-use diagnostic whose alignment, "
            "tension, and persistence channels can separate under domain-envelope changes."
        ),
        "frozen_findings": [
            {
                "finding_id": "whole_field_l0_does_not_detect_leaky_controls",
                "status": "frozen_boundary",
                "evidence_refs": ["step7"],
                "summary": "Whole-field L0 does not detect known leaky controls.",
                "details": _finding(step7, "whole_field_l0_does_not_detect_leaky_control_failure"),
            },
            {
                "finding_id": "localized_l0_does_not_make_leakage_separable",
                "status": "frozen_boundary",
                "evidence_refs": ["step7b"],
                "summary": "Localized L0 still does not make stable-vs-leaky controls separable.",
                "details": _finding(step7b, "stable_vs_leaky_controls_remains_weak_after_mask_stratification"),
            },
            {
                "finding_id": "a10_positive_is_active_tensioned_not_relaxed",
                "status": "frozen_boundary",
                "evidence_refs": ["step7"],
                "summary": "A10 positive is active/tensioned and region-specific, not cleanly relaxed-compatible geometry.",
                "details": _finding(step7, "a10_positive_is_engaged_under_tension_relative_to_control_and_holdout"),
            },
            {
                "finding_id": "transit_remains_exploratory",
                "status": "frozen_boundary",
                "evidence_refs": ["step7", "step7b"],
                "summary": "Transit remains exploratory and region/resolution-dependent.",
                "details": {
                    "step7": _finding(step7, "b17_b21_transport_probe_not_separated_from_b8_b10_by_whole_field_L0"),
                    "step7b": _finding(step7b, "transit_probe_requires_region_and_resolution_caution"),
                },
            },
            {
                "finding_id": "runtime_envelope_is_major_l0_driver",
                "status": "frozen_boundary",
                "evidence_refs": ["step7", "step7b"],
                "summary": "Runtime/domain envelope is a major L0 alignment/tension/persistence driver.",
                "details": {
                    "step7": _finding(step7, "p26h_runtime_envelope_strongly_changes_flux_alignment"),
                    "step7b": _finding(step7b, "envelope_effect_survives_localized_masks"),
                },
            },
            {
                "finding_id": "adaptive_i3_cadence_dominates_homeostasis",
                "status": "frozen_boundary",
                "evidence_refs": ["step7c"],
                "summary": "Adaptive i3/domain cadence is the dominant envelope disruption; homeostasis modulates but does not dominate.",
                "details": hypothesis,
            },
            {
                "finding_id": "i50_partial_recovery_not_fixed_like",
                "status": "frozen_boundary",
                "evidence_refs": ["step7b", "step7c"],
                "summary": "E4/i50 partially recovers alignment and tension but not E0-like persistence.",
                "details": {
                    "step7b": _finding(step7b, "e4_i50_behaves_as_partial_recovery_condition"),
                    "step7c_conclusion": step7c.get("step7c_conclusion"),
                },
            },
            {
                "finding_id": "l0_channels_separate_under_envelope_change",
                "status": "frozen_boundary",
                "evidence_refs": ["step7c"],
                "summary": "Alignment, tension, and persistence are separable L0 channels under envelope changes.",
                "details": step7c.get("step7c_conclusion"),
            },
            {
                "finding_id": "l1_l2_unavailable_on_real_retrospective_artifacts",
                "status": "frozen_boundary",
                "evidence_refs": ["step7"],
                "summary": "L1/L2 remain unavailable on real retrospective artifacts because Hessian stability is exploratory.",
                "details": _finding(step7, "hessian_layers_blocked_on_all_real_retrospective_runs"),
            },
            {
                "finding_id": "l0_is_not_general_geometry_quality_score",
                "status": "frozen_boundary",
                "evidence_refs": ["step7", "step7b", "step7c"],
                "summary": "L0 must be interpreted by channel, region, and envelope, not as a scalar ranking of authored geometries.",
                "details": {
                    "basis": [
                        "A10 is more tensioned than relaxed controls while still being the event-support lane.",
                        "Stable and leaky controls are weakly separated by L0.",
                        "E4/i50 recovers alignment and tension while persistence remains below E0.",
                    ],
                    "interpretation": (
                        "A single L0 scalar can invert or obscure the actual diagnostic meaning. Use alignment, tension, "
                        "persistence, region, and envelope together."
                    ),
                },
            },
        ],
        "blocked_claims": [
            "subjective_experience",
            "agency",
            "semantic_transfer",
            "formal_collapse",
            "formal_spark",
            "pygrc_equivalent_event_semantics",
            "leakage_detection_from_l0",
            "transit_proof_from_l0",
            "curvature_class_claim_from_unstable_hessian",
            "fixed_like_e4_without_persistence_qualification",
            "general_geometry_quality_ranking_from_l0",
        ],
        "paper27c_labeling_plan": [
            {
                "label": "measured_outcome",
                "applies_to": [
                    "reported L0 alignment/tension/persistence values",
                    "shifted-mask null deltas",
                    "effect deltas computed from Step-7B localized rows",
                ],
            },
            {
                "label": "inferred_mechanism",
                "applies_to": [
                    "adaptive i3 cadence as main pressure source",
                    "homeostasis as modulator",
                    "i50 as partial recovery",
                ],
            },
            {
                "label": "recorded_design_intent",
                "applies_to": [
                    "A10 event-support geometry intent",
                    "B17/B21 transit-bearing design intent",
                    "P26H envelope definitions inherited from 26H/P21E context",
                ],
            },
            {
                "label": "unsupported_speculation",
                "applies_to": [
                    "subjective experience",
                    "agency",
                    "formal spark/collapse",
                    "semantic transfer",
                    "leakage or transit proof from L0 alone",
                ],
            },
        ],
        "step8_ready": True,
        "implementation_boundary": [
            "Step 7D is synthesis-only.",
            "No new analysis, simulation, runtime change, detector change, source change, or claim gate change is performed.",
            "Step 7D freezes the L0 diagnostic boundary so Step 8 can apply Paper-27C evidence/inference labels.",
        ],
    }


def _markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 7D L0 Diagnostic Boundary Synthesis",
        "",
        f"- generated_at_utc: `{summary['generated_at_utc']}`",
        f"- claim_ceiling: `{summary['claim_ceiling']}`",
        f"- step8_ready: `{summary['step8_ready']}`",
        "",
        "## Synthesis Sentence",
        "",
        summary["synthesis_sentence"],
        "",
        "## Frozen Findings",
        "",
    ]
    for finding in summary["frozen_findings"]:
        lines.append(f"- `{finding['finding_id']}`: {finding['summary']}")
    lines.extend(
        [
            "",
            "## Blocked Claims",
            "",
        ]
    )
    for claim in summary["blocked_claims"]:
        lines.append(f"- `{claim}`")
    lines.extend(
        [
            "",
            "## Paper-27C Labeling Plan",
            "",
        ]
    )
    for item in summary["paper27c_labeling_plan"]:
        lines.append(f"- `{item['label']}`: {', '.join(item['applies_to'])}")
    lines.extend(
        [
            "",
            "Boundary: Step 7D is synthesis-only and non-promoting.",
            "",
        ]
    )
    return "\n".join(lines)


def run(args: argparse.Namespace) -> dict[str, Any]:
    step7 = _load(Path(args.step7_summary))
    step7b = _load(Path(args.step7b_summary))
    step7c = _load(Path(args.step7c_summary))
    summary = _build_synthesis(step7, step7b, step7c)
    out_root = Path(args.out_root)
    out_root.mkdir(parents=True, exist_ok=True)
    summary_path = Path(args.summary_out)
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    md_path = out_root / "p28_step7d_l0_diagnostic_boundary_synthesis.md"
    md_path.write_text(_markdown(summary), encoding="utf-8")
    return summary


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Paper-28 Step-7D L0 diagnostic boundary synthesis.")
    parser.add_argument("--step7-summary", default=str(DEFAULT_STEP7))
    parser.add_argument("--step7b-summary", default=str(DEFAULT_STEP7B))
    parser.add_argument("--step7c-summary", default=str(DEFAULT_STEP7C))
    parser.add_argument("--out-root", default=str(DEFAULT_OUT_ROOT))
    parser.add_argument("--summary-out", default=str(DEFAULT_SUMMARY))
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    summary = run(args)
    print(f"[P28] Step 7D complete: {len(summary['frozen_findings'])} frozen findings, summary={_rel(Path(args.summary_out))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
