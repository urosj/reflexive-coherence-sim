#!/usr/bin/env python3
"""P31 Step 20: legacy Paper-14 readback reuse audit.

This is a docs/source audit only. It does not replicate Paper-14 runs. The goal
is to identify which readback-audit concepts can be reused for P31 v7 topology
response without importing fixed-grid experience claims or old thresholds.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step20-legacy-readback-reuse-audit-v1"

SOURCE_DOCS = [
    "experiments/papers/14-ExperienceReadback-GapAndPlan.md",
    "experiments/papers/14-1-ExperienceReadback-FRGSuites.md",
    "experiments/papers/14A-ExperienceReadback-ImplementationChecklist.md",
    "experiments/papers/14C-ExperienceReadback-AgenticGuide.md",
    "experiments/papers/14D-ExperienceReadback-ProgrammersGuide.md",
    "experiments/papers/14E-ExperienceReadback-InterpretationGuide.md",
]

SOURCE_CODE = [
    "experiments/scripts/readback_schema.py",
    "experiments/scripts/run_readback_tierA.py",
    "experiments/scripts/run_readback_tierB.py",
    "experiments/scripts/run_readback_tierC.py",
    "experiments/scripts/verify_readback_audit_packet.py",
    "simulations/helpers/readback_hooks.py",
]


def exists(path: str) -> bool:
    return (ROOT / path).exists()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    source_audit = {
        "docs": {path: exists(path) for path in SOURCE_DOCS},
        "code": {path: exists(path) for path in SOURCE_CODE},
    }
    reusable_concepts: dict[str, Any] = {
        "formal_vs_effective_channel": {
            "paper14_meaning": (
                "A readback tensor can exist formally while having no causal effect after clamps, "
                "regularization, metric blending, or projection."
            ),
            "p31_reuse": (
                "Topology signal, topology tension, topology tensor, or readback signal should not be promoted "
                "unless matched interventions change operator/transport/lagged state."
            ),
        },
        "tier_a_operator_sensitivity": {
            "paper14_meaning": "Fixed-state counterfactual: does the channel alter J/g/L now?",
            "p31_reuse": (
                "Use same-topology or same-generated-geometry forks to test topology/readback effects on "
                "operator_det_k, face flux, and local transport before claiming topology consequence."
            ),
        },
        "tier_b_lagged_trajectory_effect": {
            "paper14_meaning": "Paired trajectories from identical state test accumulation over lag.",
            "p31_reuse": (
                "Endpoint deltas in Step 18A are not enough for memory or daughter-body claims; response windows "
                "must measure lagged persistence/accumulation after topology/readback intervention."
            ),
        },
        "suite_a_vs_suite_b": {
            "paper14_meaning": (
                "Off/on/amplified Suite A tests global effect; local operating-point Suite B tests gain stability. "
                "Their FRG ratios are not interchangeable."
            ),
            "p31_reuse": (
                "Separate topology coupling off/on/amplified from local gain around an operating surface. Do not "
                "compare permeability, metric weight, and readback weight ladders as one scalar response family."
            ),
        },
        "cai_attenuation_localization": {
            "paper14_meaning": "Locate where the channel effect is destroyed: clamp, K regularization, blend, etc.",
            "p31_reuse": (
                "Define a topology attenuation chain: topology tension -> readback signal/topology tensor -> "
                "K_raw/g -> face flux -> Q_E. If a topology channel is weak, localize the suppression stage."
            ),
        },
        "ali_redundancy_check": {
            "paper14_meaning": "High alignment with gradC can make readback redundant rather than absent.",
            "p31_reuse": (
                "Check whether topology normals/tension/tensor are merely colinear with existing J/grad structure. "
                "High alignment plus low material response should be classified as topology redundancy, not failure."
            ),
        },
        "active_mask_provenance": {
            "paper14_meaning": "Active masks must come from the baseline/reference branch and be reused.",
            "p31_reuse": (
                "Near-topology and active-region masks should be defined from the reference branch before comparing "
                "readback/metric/permeability variants."
            ),
        },
        "negative_control_and_packet_contract": {
            "paper14_meaning": (
                "Required audit packets and negative controls prevent scorer drift and accidental promotion."
            ),
            "p31_reuse": (
                "Continue pairing topology rows with hard-barrier, open-face, label-only, ordinary-face, and "
                "non-topology coefficient controls before promoting a topology response class."
            ),
        },
    }
    do_not_import = {
        "subjective_experience_language": (
            "P31 should not import Paper-14 experience wording as a phenomenological claim. Use readback/channel "
            "efficacy language only."
        ),
        "old_fixed_grid_runtime_or_thresholds": (
            "Do not reuse v12-v16 CUDA wrappers, thresholds, or fixed-dx telemetry expectations as P31 proof rules."
        ),
        "readback_score_as_truth": (
            "Paper 14 explicitly made readback_score a ranking heuristic. P31 should keep topology scores as "
            "classification aids, not truth labels."
        ),
        "closure_identity_semantics": (
            "P31 v7 topology response does not inherit closure, identity, agency, or abundance semantics from Paper 14."
        ),
    }
    p31_current_alignment = {
        "already_aligned": {
            "step17b": (
                "Hard-barrier/open-face controls and label-only neutrality match Paper-14's requirement to separate "
                "formal channel existence from material effect."
            ),
            "step18_post": (
                "Readback policy-loop timing and geometry divergence audit mirrors Paper-14's causal/stage discipline."
            ),
            "step18a": (
                "Fixture diversification and bipolar-neck partial class prevent one-fixture or one-channel promotion."
            ),
            "step19": (
                "Taxonomy consolidation keeps topology transport, metric, readback, Q-locality, and native-memory "
                "claims separate."
            ),
        },
        "missing_for_next_evidence": {
            "topology_cai": "No explicit topology attenuation waterfall exists yet.",
            "topology_ali": "No topology normal/tension alignment or redundancy index exists yet.",
            "lagged_response_windows": "Step 18A is endpoint-heavy; persistent localized Q/daughter-body response remains unaudited.",
            "suite_labels": "P31 gain/permeability/readback panels are not yet labeled as global-effect or local-gain suites.",
        },
    }
    proposed_next_boundary = {
        "id": "Step 21 candidate",
        "title": "Topology Efficacy Audit Packet",
        "purpose": (
            "Adapt Paper-14 effective-readback discipline to v7 topology response: classify topology channels by "
            "presence, immediate operator/transport efficacy, lagged trajectory effect, attenuation stage, redundancy, "
            "and control discrimination."
        ),
        "minimal_outputs": [
            "topology_channel_presence",
            "topology_operator_sensitivity",
            "topology_transport_sensitivity",
            "topology_lagged_effect",
            "topology_cai_attenuation_stage",
            "topology_ali_redundancy",
            "suite_label",
            "negative_control_status",
        ],
        "claim_ceiling": (
            "This would test topology/readback efficacy, not subjective experience, native memory, identity, or "
            "abundance."
        ),
    }
    checks = {
        "all_source_docs_present": all(source_audit["docs"].values()),
        "all_source_code_present": all(source_audit["code"].values()),
        "reusable_concepts_count": len(reusable_concepts),
        "do_not_import_count": len(do_not_import),
        "p31_gap_count": len(p31_current_alignment["missing_for_next_evidence"]),
    }
    classification = (
        "step20_paper14_readback_method_reusable_for_p31_topology_efficacy_not_experience_claims"
        if checks["all_source_docs_present"] and checks["reusable_concepts_count"] >= 6
        else "step20_paper14_readback_reuse_audit_incomplete"
    )
    interpretation = (
        "Paper 14 contributes a reusable audit discipline for P31: separate formal channel presence from effective "
        "causal efficacy, label global-effect and local-gain suites separately, localize attenuation and redundancy, "
        "and require matched controls. It should not be imported as old runtime machinery or as experience/identity "
        "claim language."
    )
    summary = {
        "schema_id": "p31_step20_legacy_readback_reuse_audit_summary",
        "status": "completed",
        "classification": classification,
        "interpretation": interpretation,
        "source_audit": source_audit,
        "checks": checks,
        "reusable_concepts": reusable_concepts,
        "do_not_import": do_not_import,
        "p31_current_alignment": p31_current_alignment,
        "proposed_next_boundary": proposed_next_boundary,
        "claim_ceiling": (
            "P31 analysis-only reuse audit. Reuses Paper-14 method language for topology/readback efficacy only; "
            "does not replicate Paper-14 runs and does not support experience, native memory, identity, or abundance claims."
        ),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 20 - Legacy Paper-14 Readback Reuse Audit",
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
        "Source audit:",
        "",
        "```json",
        json.dumps(summary["source_audit"], indent=2, sort_keys=True),
        "```",
        "",
        "Reusable concepts:",
        "",
    ]
    for concept_id, item in summary["reusable_concepts"].items():
        lines.extend(
            [
                f"## {concept_id}",
                "",
                "```text",
                f"Paper 14: {item['paper14_meaning']}",
                f"P31 reuse: {item['p31_reuse']}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Do not import:",
            "",
            "```json",
            json.dumps(summary["do_not_import"], indent=2, sort_keys=True),
            "```",
            "",
            "P31 current alignment:",
            "",
            "```json",
            json.dumps(summary["p31_current_alignment"], indent=2, sort_keys=True),
            "```",
            "",
            "Proposed next boundary:",
            "",
            "```json",
            json.dumps(summary["proposed_next_boundary"], indent=2, sort_keys=True),
            "```",
            "",
            "Claim ceiling:",
            "",
            "```text",
            summary["claim_ceiling"],
            "```",
            "",
        ]
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
