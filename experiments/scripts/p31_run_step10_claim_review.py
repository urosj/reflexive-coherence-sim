#!/usr/bin/env python3
"""P31 Step 10: claim review after voxel-v4 parity readiness.

This step is analysis-only. It reviews Steps 7, 7A, 8, 9, and 9A to decide
what P31 can now claim, what remains only implementation readiness, and how the
metric-mass/Q_E distinction should constrain the first fixed-dx comparison.
"""

from __future__ import annotations

import json
from pathlib import Path
from statistics import mean
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step10-claim-review-v1"


INPUTS = {
    "step7": ROOT / "outputs" / "p31" / "step7-matched-blob-substrate-comparison-v1" / "summary.json",
    "step7a": ROOT / "outputs" / "p31" / "step7a-response-window-ghost-control-classifier-v1" / "summary.json",
    "step8": ROOT / "outputs" / "p31" / "step8-active-carrier-diagnostics-v1" / "summary.json",
    "step9": ROOT / "outputs" / "p31" / "step9-split-without-manual-redistribution-v1" / "summary.json",
    "step9a": ROOT / "outputs" / "p31" / "step9a-voxel-v4-v22-core-parity-readiness-v1" / "summary.json",
}


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def classify_mass_semantics(step9a: dict[str, Any]) -> dict[str, Any]:
    rows = step9a["rows"]
    metric_errors = [float(row["final"]["metric_mass_rel_error"]) for row in rows]
    q_errors = [float(row["final"]["q_e_rel_error"]) for row in rows]
    level1_q = [float(row["final"]["q_e_by_level"].get("1", 0.0)) for row in rows]
    level1_metric_mass = [float(row["final"]["metric_mass_by_level"].get("1", 0.0)) for row in rows]
    level1_flux = [float(row["final"]["flux_by_level"].get("1", 0.0)) for row in rows]

    metric_preserved = all(value <= 1.0e-9 for value in metric_errors)
    substrate_mass_retained = all(value <= 0.05 for value in q_errors)
    distributed_level1_activity = all(value > 0.0 for value in level1_q) and all(value > 0.0 for value in level1_flux)
    metric_volume_dominant = metric_preserved and not substrate_mass_retained

    if metric_volume_dominant and distributed_level1_activity:
        classification = "metric_invariant_preserved_with_active_but_nonconserved_substrate_mass"
    elif metric_volume_dominant:
        classification = "metric_only_preservation_with_substrate_mass_loss"
    elif metric_preserved and substrate_mass_retained:
        classification = "metric_and_substrate_mass_retained"
    else:
        classification = "unresolved_mass_semantics_mismatch"

    return {
        "classification": classification,
        "metric_invariant_preserved": metric_preserved,
        "substrate_mass_retained": substrate_mass_retained,
        "distributed_level1_activity": distributed_level1_activity,
        "metric_volume_dominant": metric_volume_dominant,
        "metric_mass_rel_error_max": max(metric_errors),
        "metric_mass_rel_error_mean": mean(metric_errors),
        "q_e_rel_error_min": min(q_errors),
        "q_e_rel_error_max": max(q_errors),
        "q_e_rel_error_mean": mean(q_errors),
        "level1_q_e_values": level1_q,
        "level1_metric_mass_values": level1_metric_mass,
        "level1_flux_values": level1_flux,
    }


def classify_adaptive_capacity(step7: dict[str, Any], step7a: dict[str, Any], step8: dict[str, Any], step9: dict[str, Any]) -> dict[str, Any]:
    step7_all_candidates = step7["classification"] == "step7_all_sources_adaptive_refined_active_carrier_candidates_cpu_reference"
    step7a_ghost_rejected = (
        step7a["classification"] == "step7a_response_window_candidate_stable_and_passive_ghost_control_rejected"
    )
    step8_metric_only = step8["classification"] == "step8_active_carrier_diagnostic_pass_metric_only_readback_unimplemented"
    step9_split_material = step9["classification"] == "step9_mixed_conservative_split_pair_candidates"
    topology_separated_count = int(step9["class_counts"].get("split_refined_active_pair_topology_separated_candidate", 0))
    barrier_coupled_count = int(step9["class_counts"].get("split_refined_active_pair_barrier_coupled_candidate", 0))

    if step7_all_candidates and step7a_ghost_rejected and step8_metric_only and step9_split_material:
        classification = "adaptive_spatial_capacity_material_axis_cpu_reference_non_promoting"
    else:
        classification = "adaptive_spatial_capacity_incomplete_or_unresolved"

    return {
        "classification": classification,
        "step7_all_candidates": step7_all_candidates,
        "step7a_ghost_rejected": step7a_ghost_rejected,
        "step8_metric_only_boundary": step8_metric_only,
        "step9_split_material": step9_split_material,
        "topology_separated_count": topology_separated_count,
        "barrier_coupled_count": barrier_coupled_count,
    }


def build_report(summary: dict[str, Any]) -> str:
    mass = summary["mass_semantics"]
    adaptive = summary["adaptive_capacity"]
    answers = summary["operational_answers"]
    lines = [
        "# P31 Step 10 - Claim Review",
        "",
        "Classification:",
        "",
        "```text",
        summary["classification"],
        "```",
        "",
        "Claim status:",
        "",
        "```text",
        f"adaptive_capacity: {adaptive['classification']}",
        f"mass_semantics: {mass['classification']}",
        f"claim_ceiling: {summary['claim_ceiling']}",
        "```",
        "",
        "Operational answers:",
        "",
        "```text",
        f"Did adaptive voxels preserve the v22 metric invariant? {answers['metric_invariant']}",
        f"Did adaptive voxels retain substrate mass as distributed cell content? {answers['substrate_mass']}",
        f"Did apparent concentration improve because geometry/metric volume changed, or because actual voxel-cell support stayed active? {answers['concentration_reading']}",
        f"Is v22 metric-mass projection an implementation error? {answers['v22_metric_mass_projection']}",
        "```",
        "",
        "Mass semantics diagnostics:",
        "",
        "```text",
        f"metric_mass_rel_error_max: {mass['metric_mass_rel_error_max']:.6e}",
        f"q_e_rel_error_min: {mass['q_e_rel_error_min']:.6e}",
        f"q_e_rel_error_max: {mass['q_e_rel_error_max']:.6e}",
        f"q_e_rel_error_mean: {mass['q_e_rel_error_mean']:.6e}",
        f"level1_q_e_values: {json.dumps(mass['level1_q_e_values'])}",
        f"level1_metric_mass_values: {json.dumps(mass['level1_metric_mass_values'])}",
        f"level1_flux_values: {json.dumps(mass['level1_flux_values'])}",
        "```",
        "",
        "P30 fixed-grid class comparison:",
        "",
        "```text",
        "peak/body/ghost:",
        "  voxel evidence weakens passive-ghost-only reading in Q_E-conserving v2/v3 modes,",
        "  but v22-core metric projection can still move the claim into metric-volume semantics.",
        "",
        "active body retention:",
        "  Step 7A/8 support short-window metric-only active refined carrier candidates.",
        "",
        "delayed-turn window:",
        "  Step 8 distinguishes pre-turn and post-turn candidates, but does not yet establish",
        "  long-window persistence or recurrent regeneration.",
        "",
        "split feedback difference:",
        "  Step 9 shows conservative split topology consequence without manual Q_E redistribution;",
        "  only the legacy blob reaches topology-separated active support.",
        "```",
        "",
        "Conclusion:",
        "",
        "```text",
        "Adaptive spatial capacity is a material implementation axis for RC investigation.",
        "It is not yet proof that fixed dx is a bad RC substrate.",
        "The first fixed-dx comparison is now legitimate only if it treats metric mass and Q_E as separate observables.",
        "```",
        "",
        "Recommended next step:",
        "",
        "```text",
        "Step 11 - Bounded dx-substrate comparison design.",
        "",
        "Run the smallest comparison that keeps the v22-core invariant visible while also",
        "testing whether adaptive cells retain distributed Q_E and flux authority.",
        "Do not promote a voxel result that only preserves metric mass while losing substrate mass.",
        "```",
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    data = {key: load_json(path) for key, path in INPUTS.items()}
    adaptive = classify_adaptive_capacity(data["step7"], data["step7a"], data["step8"], data["step9"])
    mass = classify_mass_semantics(data["step9a"])

    metric_answer = "yes; all Step 9A rows have metric_mass_rel_error <= 1e-9."
    substrate_answer = (
        "not in v22-core metric projection mode; Q_E rel error is large, although remaining level-1 cells carry Q_E and flux. "
        "Earlier Q_E-conserving v2/v3 modes did retain distributed substrate content."
    )
    concentration_answer = (
        "currently mixed: Q_E-conserving voxel runs show active distributed support, but v22-core parity rows show metric-volume "
        "dominance. Any apparent improvement under v22-core must be treated as unpromoted until Q_E retention is shown."
    )
    projection_answer = (
        "not an obvious code bug; v22 explicitly projects the metric-weighted invariant. Step 10 classifies it as a coherent "
        "fixed-mesh implementation semantics boundary, not as proof that the semantics are sufficient for RC abundance."
    )

    classification = "step10_claim_review_material_axis_but_mass_semantics_blocks_substrate_claim"
    summary = {
        "schema_id": "p31_step10_claim_review_summary",
        "classification": classification,
        "status": "completed_analysis_only",
        "claim_ceiling": "P31 diagnostic / design readiness only",
        "adaptive_capacity": adaptive,
        "mass_semantics": mass,
        "operational_answers": {
            "metric_invariant": metric_answer,
            "substrate_mass": substrate_answer,
            "concentration_reading": concentration_answer,
            "v22_metric_mass_projection": projection_answer,
        },
        "input_summaries": {key: str(path.relative_to(ROOT)) for key, path in INPUTS.items()},
        "next_step": {
            "id": "Step 11",
            "title": "Bounded dx-substrate comparison design",
            "rationale": (
                "Step 10 supports adaptive spatial capacity as material, but blocks a substrate claim until "
                "metric mass and Q_E retention are tested together."
            ),
        },
    }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    (OUT / "report.md").write_text(build_report(summary), encoding="utf-8")
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": classification}, indent=2))


if __name__ == "__main__":
    main()
