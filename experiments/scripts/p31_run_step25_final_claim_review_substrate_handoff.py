#!/usr/bin/env python3
"""P31 Step 25: final claim review and substrate handoff.

This is an analysis-only closure over the late P31 voxel tranche. It reads the
matched-control result from Step 24F and the source-fixture replication result
from Step 24G, then writes the final bounded substrate handoff:

fixed-dx PDE:
  baseline field substrate

adaptive voxels:
  substrate-capacity witness / diagnostic bridge

LGRC:
  strongest execution substrate for full RC dynamics

No new simulation is run here.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step25-final-claim-review-substrate-handoff-v1"

STEP23_SUMMARY = ROOT / "outputs" / "p31" / "step23-v7-topology-tranche-closure-v1" / "summary.json"
STEP24F_SUMMARY = (
    ROOT / "outputs" / "p31" / "step24f-adaptive-support-capacity-carrier-relation-control-v1" / "summary.json"
)
STEP24G_SUMMARY = (
    ROOT / "outputs" / "p31" / "step24g-adaptive-policy-source-fixture-replication-v1" / "summary.json"
)


def load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def late_margin_table(step24g: dict[str, Any]) -> dict[str, dict[str, dict[str, float | bool]]]:
    table: dict[str, dict[str, dict[str, float | bool]]] = {}
    for seed, rows in step24g["compact_rows"].items():
        table[str(seed)] = {}
        for branch, row in rows.items():
            table[str(seed)][branch] = {
                "target_specific_full_gate": bool(row["target_specific_full_gate"]),
                "target_minus_max_null_flux": float(row["target_minus_max_null_flux"]),
                "target_minus_max_null_active": float(row["target_minus_max_null_active"]),
                "target_minus_max_null_refined": float(row["target_minus_max_null_refined"]),
                "refined_area_fraction": float(row["refined_area_fraction"]),
                "topology_readback_tension_signal_l1": float(row["topology_readback_tension_signal_l1"]),
                "topology_tensor_norm_max": float(row["topology_tensor_norm_max"]),
            }
    return table


def build_summary() -> dict[str, Any]:
    step23 = load_json(STEP23_SUMMARY) if STEP23_SUMMARY.exists() else {}
    step24f = load_json(STEP24F_SUMMARY)
    step24g = load_json(STEP24G_SUMMARY)

    checks = {
        "step23_topology_tranche_closed_or_available": bool(step23.get("classification")),
        "step24f_candidate_isolated": (
            step24f.get("classification")
            == "step24f_adaptive_policy_support_capacity_changes_carrier_relation_candidate"
            and bool(step24f.get("checks", {}).get("adaptive_policy_only"))
            and bool(step24f.get("checks", {}).get("adaptive_support_capacity_specific"))
            and not bool(step24f.get("checks", {}).get("fixed_any_target_specific"))
        ),
        "step24g_candidate_replicated": (
            step24g.get("classification")
            == "step24g_adaptive_policy_carrier_relation_replicates_across_source_fixtures_candidate"
            and bool(step24g.get("checks", {}).get("all_fresh_adaptive_policy_pass"))
            and bool(step24g.get("checks", {}).get("all_fresh_fixed256_policy_fail"))
            and bool(step24g.get("checks", {}).get("all_rows_clean"))
            and bool(step24g.get("checks", {}).get("all_topology_active"))
        ),
        "fixed256_controls_negative_across_source_fixtures": all(
            not bool(value)
            for value in step24g.get("checks", {}).get("fixed256_policy_target_specific", {}).values()
        ),
        "adaptive_policy_positive_across_source_fixtures": all(
            bool(value)
            for value in step24g.get("checks", {}).get("adaptive_policy_target_specific", {}).values()
        ),
        "claim_ceiling_preserved": True,
        "handoff_declared": True,
    }
    complete = all(checks.values())
    classification = (
        "step25_p31_substrate_handoff_complete_adaptive_capacity_bridge_to_lgrc"
        if complete
        else "step25_p31_substrate_handoff_incomplete"
    )

    substrate_roles = {
        "fixed_dx_pde": {
            "role": "baseline_field_substrate",
            "use": (
                "Reference PDE-RC substrate for field behavior, concentration pressure, and fixed spatial-sampling "
                "comparisons. It remains useful and is not declared obsolete."
            ),
        },
        "adaptive_voxels": {
            "role": "substrate_capacity_witness_diagnostic_bridge",
            "use": (
                "Bounded substrate-control line for asking whether local adaptive support capacity changes carrier "
                "expression relative to matched fixed dx controls."
            ),
        },
        "lgrc": {
            "role": "strongest_execution_substrate_for_full_rc_dynamics",
            "use": (
                "Preferred continuation substrate for causal histories, proper time, identity persistence, packet loops, "
                "route arbitration, movement, topology mutation, lineage, event ordering, and native graph-level continuation."
            ),
        },
    }

    earned = {
        "v7_constitutive_surface": (
            "Adaptive topology can be coupled into conservative face transport and metric/operator surfaces as a "
            "relation-specific declared constitutive surface without manual redistribution."
        ),
        "v8_adaptive_capacity_axis": (
            "In the tested support-ecology class, adaptive support capacity plus declared topology/readback policy "
            "produces a replicated target-specific carrier-relation candidate that matched fixed256 policy controls "
            "do not reproduce."
        ),
        "substrate_difference": (
            "Higher fixed resolution plus the same declared policy surface was not equivalent to adaptive local support "
            "capacity in the tested support-ecology class."
        ),
    }
    not_earned = {
        "broad_fixed_dx_material_limiter": "not proven",
        "voxels_as_final_rc_substrate": "not adopted",
        "voxels_solve_abundance": "not supported",
        "native_topology_memory": "not supported",
        "self_calibrated_geometry": "not supported",
        "identity": "not supported",
        "reproduction": "not supported",
        "experience": "not supported",
    }
    handoff = {
        "decision": "freeze_adaptive_voxels_as_bridge_proof_substrate",
        "continue_voxels_when": [
            "a targeted substrate-control question is declared",
            "fixed-dx PDE conclusions need an adaptive-support-capacity check",
            "LGRC abstractions need finite-volume field-side validation",
        ],
        "do_not_continue_voxels_for": [
            "full RC identity runtime",
            "abundance/reproduction mainline",
            "native graph/event causality",
            "movement and route arbitration",
            "lineage and proper-time persistence",
        ],
        "lgrc_handoff_questions": [
            "How should adaptive support capacity be represented natively in LGRC?",
            "What graph/event object corresponds to topology/readback policy surfaces?",
            "Can LGRC generate carrier relations without declared voxel policy scaffolds?",
            "Can LGRC express abundance, identity, lineage, packet loops, and movement without finite-volume baggage?",
        ],
        "closure_phrase": "Voxels showed why substrate capacity matters. LGRC is where the full RC organism should be built.",
    }
    interpretation = (
        "P31 closes the adaptive-voxel tranche as a substrate-capacity bridge. Steps 24F/24G make the voxel result "
        "stronger than a mere implementation smoke: adaptive support capacity plus declared topology/readback policy "
        "changes the carrier relation relative to matched fixed-dx policy controls in the tested support-ecology class. "
        "The result is still bounded and does not promote broad fixed-dx material-limiter, identity, abundance, "
        "reproduction, or experience claims. Full RC-capacity work should move to LGRC."
    )
    return {
        "schema_id": "p31_step25_final_claim_review_substrate_handoff_v1",
        "status": "completed" if complete else "incomplete",
        "classification": classification,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step25_final_claim_review_substrate_handoff.py",
        "source_artifacts": {
            "step23": str(STEP23_SUMMARY.relative_to(ROOT)),
            "step24f": str(STEP24F_SUMMARY.relative_to(ROOT)),
            "step24g": str(STEP24G_SUMMARY.relative_to(ROOT)),
        },
        "source_classifications": {
            "step23": step23.get("classification", "missing"),
            "step24f": step24f.get("classification", "missing"),
            "step24g": step24g.get("classification", "missing"),
        },
        "checks": checks,
        "interpretation": interpretation,
        "substrate_roles": substrate_roles,
        "earned_claims": earned,
        "not_earned_claims": not_earned,
        "step24f_key_checks": step24f.get("checks", {}),
        "step24g_key_checks": step24g.get("checks", {}),
        "step24g_late_margin_table": late_margin_table(step24g),
        "handoff": handoff,
        "claim_ceiling": (
            "Analysis-only closure over P31 evidence. Supports adaptive support capacity as a material substrate axis "
            "for PDE-RC carrier expression in the tested support-ecology class and validates adaptive voxels as a "
            "diagnostic bridge between fixed-dx PDEs and LGRC. Does not prove broad fixed-dx material limitation, native "
            "topology memory, self-calibrated geometry, abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "Move full-capacity RC work to LGRC. Keep voxel Step 24H only as optional control-matrix hardening if the "
            "P31 claim needs additional defensibility."
        ),
    }


def write_report(summary: dict[str, Any]) -> None:
    lines = [
        "# P31 Step 25 - Final Claim Review and Substrate Handoff",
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
        "Substrate roles:",
        "",
        "```json",
        json.dumps(summary["substrate_roles"], indent=2, sort_keys=True),
        "```",
        "",
        "Earned claims:",
        "",
        "```json",
        json.dumps(summary["earned_claims"], indent=2, sort_keys=True),
        "```",
        "",
        "Not earned:",
        "",
        "```json",
        json.dumps(summary["not_earned_claims"], indent=2, sort_keys=True),
        "```",
        "",
        "24G late margin table:",
        "",
        "```json",
        json.dumps(summary["step24g_late_margin_table"], indent=2, sort_keys=True),
        "```",
        "",
        "Handoff:",
        "",
        "```json",
        json.dumps(summary["handoff"], indent=2, sort_keys=True),
        "```",
        "",
        "Claim ceiling:",
        "",
        "```text",
        summary["claim_ceiling"],
        "```",
        "",
        "Next step:",
        "",
        "```text",
        summary["next_step"],
        "```",
        "",
    ]
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": summary["classification"]}, indent=2))


if __name__ == "__main__":
    main()
