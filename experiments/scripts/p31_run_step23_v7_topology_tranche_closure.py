#!/usr/bin/env python3
"""P31 Step 23: v7 topology-constitutive tranche closure.

This is an analysis-only closure over the v7 topology tranche. It separates the
original fixed-dx substrate hypothesis from the result actually earned by
Steps 16-22: a contract-safe implementation pattern for coupling generated
adaptive topology into the already-existing RC constitutive loop.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step23-v7-topology-tranche-closure-v1"

SOURCES = {
    "step10": ROOT / "outputs" / "p31" / "step10-claim-review-v1" / "summary.json",
    "step11": ROOT / "outputs" / "p31" / "step11-bounded-dx-substrate-comparison-v1" / "summary.json",
    "step12": ROOT / "outputs" / "p31" / "step12-boundary-reclassification-v1" / "summary.json",
    "step12d": ROOT / "outputs" / "p31" / "step12d-bounded-dx-substrate-comparison-v5-v1" / "summary.json",
    "step12f": ROOT / "outputs" / "p31" / "step12f-clean-envelope-fixed-adaptive-fine-comparison-v1" / "summary.json",
    "step15": ROOT / "outputs" / "p31" / "step15-qualitative-v22-fixed-dx-comparison-v1" / "summary.json",
    "step16e": ROOT / "outputs" / "p31" / "step16e-v7-constitutive-bridge-validation-v1" / "summary.json",
    "step17b": ROOT / "outputs" / "p31" / "step17b-v7-topology-coupling-control-ladder-v1" / "summary.json",
    "step18a": ROOT / "outputs" / "p31" / "step18a-v7-self-generated-topology-fixture-diversification-v1" / "summary.json",
    "step19": ROOT / "outputs" / "p31" / "step19-topology-response-taxonomy-claim-review-v1" / "summary.json",
    "step20": ROOT / "outputs" / "p31" / "step20-legacy-readback-reuse-audit-v1" / "summary.json",
    "step21": ROOT / "outputs" / "p31" / "step21-topology-efficacy-audit-packet-v1" / "summary.json",
    "step22": ROOT / "outputs" / "p31" / "step22-topology-negative-control-completion-v1" / "summary.json",
}


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def source_classifications(sources: dict[str, dict[str, Any]]) -> dict[str, str]:
    return {step: str(summary.get("classification", "missing_classification")) for step, summary in sources.items()}


def build_summary(sources: dict[str, dict[str, Any]]) -> dict[str, Any]:
    classifications = source_classifications(sources)
    fixed_dx_line = {
        "original_question": (
            "Does fixed Cartesian dx materially limit PDE-RC by forcing active authority into peak/ghost "
            "collapse instead of richer distributed adaptive carrier structure?"
        ),
        "status": "unresolved_not_promoted",
        "evidence": {
            "step11": {
                "classification": classifications["step11"],
                "meaning": "bounded comparison did not isolate adaptive support as a fixed-dx material limiter",
            },
            "step12": {
                "classification": classifications["step12"],
                "meaning": "initial comparison was reclassified as a Q_E integrator contract failure",
            },
            "step12d": {
                "classification": classifications["step12d"],
                "meaning": "Q_E conservation was repaired, but severe limiter dependence blocked promotion",
            },
            "step12f": {
                "classification": classifications["step12f"],
                "meaning": (
                    "clean adaptive rows conserved Q_E and carried active refined flux, but did not beat fixed "
                    "coarse/fine controls on distributed active carrier authority"
                ),
            },
            "step15": {
                "classification": classifications["step15"],
                "meaning": (
                    "fixed dx remains a credible narrow substrate-capacity suspect, especially for local topology "
                    "and split support, but not a proven broad cause of missing transport/readback consequence"
                ),
            },
        },
        "safe_statement": (
            "P31 does not yet establish fixed dx as the material limiter. Quantitative fixed-dx comparison remains "
            "future work under matched mass, time, boundary, and topology-coupling semantics."
        ),
    }
    topology_tranche = {
        "question_actually_answered": (
            "Can generated adaptive topology be admitted into the existing PDE-RC constitutive loop as a "
            "contract-safe derived surface rather than remaining inert metadata?"
        ),
        "status": "closed_as_contract_safe_relation_specific_implementation_pattern",
        "evidence_ladder": [
            {
                "rung": "formal_topology_bridge",
                "source": "step16e",
                "classification": classifications["step16e"],
                "meaning": (
                    "topology coupling preserves Q_E, keeps conservative antisymmetric face updates, separates "
                    "owner/split topology from coarse-fine topology, and validates gain-calibrated readback/K-g bridges"
                ),
            },
            {
                "rung": "fixed_topology_control_ladder",
                "source": "step17b",
                "classification": classifications["step17b"],
                "meaning": (
                    "metadata alone is neutral when tension is zero; the active object is the declared "
                    "permeability/tension surface. Readback-only signal lacks independent fixed-topology consequence"
                ),
            },
            {
                "rung": "self_generated_topology_participation",
                "source": "step18a",
                "classification": classifications["step18a"],
                "meaning": (
                    "generated split/refinement topology participates in transport, metric/operator, and fixture-sensitive "
                    "readback policy-loop effects across multiple fixtures"
                ),
            },
            {
                "rung": "claim_taxonomy",
                "source": "step19",
                "classification": classifications["step19"],
                "meaning": (
                    "topology transport, metric/operator, readback policy-loop, Q-locality, and native-memory claims "
                    "are separated"
                ),
            },
            {
                "rung": "method_reuse_guard",
                "source": "step20",
                "classification": classifications["step20"],
                "meaning": (
                    "Paper-14 readback audit discipline is reusable for efficacy packets, but experience/identity "
                    "language and old fixed-grid thresholds are not imported"
                ),
            },
            {
                "rung": "efficacy_packet",
                "source": "step21",
                "classification": classifications["step21"],
                "meaning": (
                    "generated topology channel is present, transport and metric/operator channels are material across "
                    "fixtures, lagged aggregate/operator/flux response is visible, and core controls do not reproduce "
                    "the same packet"
                ),
            },
            {
                "rung": "relation_specific_negative_controls",
                "source": "step22",
                "classification": classifications["step22"],
                "meaning": (
                    "wrong-boundary and shuffled-owner controls do not reproduce the packet in the true topology region; "
                    "effects localize to their artificial or scrambled relations"
                ),
            },
        ],
        "frozen_result": (
            "v7 validates a contract-safe, relation-specific implementation pattern for coupling generated adaptive "
            "topology into PDE-RC constitutive surfaces."
        ),
        "clean_earned_statement": (
            "Generated voxel topology can be coupled into conservative face transport and metric/operator terms "
            "without manual redistribution, while passing relation-specific wrong-boundary and shuffled-owner controls."
        ),
        "publishable_conclusion": (
            "The v7 contribution is architectural and evidential: adaptive cell topology can be represented as a "
            "derived constitutive modifier inside the existing RC loop without breaking the voxel conservation contract."
        ),
        "what_this_does_not_mean": {
            "not_new_rc_theory": (
                "Fixed-dx PDE-RC already implements C -> K[C] -> g[K] -> J -> continuity -> C. "
                "Geometry affecting future transport is not new."
            ),
            "not_fixed_dx_disproof": (
                "The result does not show that fixed dx lacks RC geometry/transport feedback or that fixed dx is "
                "the material limiter."
            ),
            "not_native_capacity": (
                "Topology coupling coefficients remain declared; no native topology memory or self-calibrated "
                "geometry is shown."
            ),
        },
    }
    blocked_claims = {
        "fixed_dx_material_limiter": "not proven by current P31 evidence",
        "native_topology_memory": "blocked: coupling surfaces and gains remain declared",
        "self_calibrated_topology_geometry": "blocked: no endogenous calibration of topology coupling weights",
        "identity": "blocked",
        "reproduction": "blocked",
        "abundance": "blocked",
        "experience": "blocked",
    }
    closure_decision = {
        "decision": "freeze_v7_topology_tranche_as_substrate_control_result",
        "continue_experimentally": (
            "only if the next branch declares a new target, such as native topology-function naturalization, "
            "quantitative v7-vs-fixed-dx comparison, or recurrent topology generation"
        ),
        "do_not_do_next": [
            "add another v7 mechanism without a declared native-function target",
            "relabel topology efficacy as native memory",
            "relabel relation-specific topology efficacy as fixed-dx proof",
            "claim identity, reproduction, abundance, or experience from this tranche",
        ],
    }
    checks = {
        "all_sources_available_with_classification": all(
            bool(summary.get("classification")) for summary in sources.values()
        ),
        "fixed_dx_line_not_promoted": classifications["step12f"]
        == "step12f_clean_envelope_active_refinement_without_fixed_dx_signal",
        "step15_keeps_fixed_dx_narrow": classifications["step15"]
        == "step15_fixed_dx_impact_narrow_topology_capacity_bottleneck_transport_unproven",
        "topology_tranche_relation_specific": classifications["step22"]
        == "topology_efficacy_relation_specific_negative_controls_pass",
        "step21_packet_passed": classifications["step21"]
        == "topology_local_efficacy_packet_pass_readback_policy_fixture_sensitive",
        "blocked_claims_recorded": len(blocked_claims) >= 7,
    }
    classification = (
        "step23_v7_topology_constitutive_tranche_closed_fixed_dx_unresolved"
        if all(checks.values())
        else "step23_v7_topology_tranche_closure_incomplete"
    )
    interpretation = (
        "Step 23 freezes the v7 topology tranche as a contract-safe implementation validation result. P31 did not "
        "prove fixed dx is the material limiter, and v7 does not add a new RC-theory claim that geometry affects "
        "transport. What it did show is narrower: generated adaptive topology can be coupled into the already-existing "
        "RC constitutive loop as a relation-specific derived surface without violating Q_E conservation or relying on "
        "manual redistribution."
        if classification == "step23_v7_topology_constitutive_tranche_closed_fixed_dx_unresolved"
        else "Step 23 did not satisfy tranche-closure checks."
    )
    return {
        "schema_id": "p31_step23_v7_topology_tranche_closure_summary",
        "status": "completed",
        "classification": classification,
        "interpretation": interpretation,
        "checks": checks,
        "source_artifacts": {step: str(path.relative_to(ROOT)) for step, path in SOURCES.items()},
        "source_classifications": classifications,
        "fixed_dx_line": fixed_dx_line,
        "topology_tranche": topology_tranche,
        "blocked_claims": blocked_claims,
        "closure_decision": closure_decision,
        "claim_ceiling": (
            "P31 analysis-only closure over existing evidence. Supports a contract-safe, relation-specific v7 "
            "implementation pattern for coupling generated adaptive topology into existing RC constitutive surfaces. "
            "Does not support fixed-dx material-limiter conclusions, new RC theory, native topology memory, "
            "self-calibrated geometry, identity, reproduction, abundance, or experience."
        ),
    }


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 23 - v7 Topology-Constitutive Tranche Closure",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Interpretation:",
        "",
        "```text",
        summary["interpretation"],
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "Fixed-dx line:",
        "",
        "```json",
        json.dumps(summary["fixed_dx_line"], indent=2, sort_keys=True),
        "```",
        "",
        "Topology tranche:",
        "",
        "```json",
        json.dumps(summary["topology_tranche"], indent=2, sort_keys=True),
        "```",
        "",
        "Blocked claims:",
        "",
        "```json",
        json.dumps(summary["blocked_claims"], indent=2, sort_keys=True),
        "```",
        "",
        "Closure decision:",
        "",
        "```json",
        json.dumps(summary["closure_decision"], indent=2, sort_keys=True),
        "```",
        "",
        "Claim ceiling:",
        "",
        "```text",
        summary["claim_ceiling"],
        "```",
        "",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sources = {step: load_json(path) for step, path in SOURCES.items()}
    summary = build_summary(sources)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": summary["classification"]}, indent=2))


if __name__ == "__main__":
    main()
