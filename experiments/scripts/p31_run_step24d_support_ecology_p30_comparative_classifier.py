#!/usr/bin/env python3
"""P31 Step 24D: support ecology and P30 comparative classifier.

Step 24B compared fixed/adaptive/fixed-fine support ecology with explicit
topology policies off. Step 24C repeated the same comparison with the v7-derived
split/topology/readback/metric policy stack enabled.

This step does not run new simulation. It classifies both results together and
compares them with the P30 evidence boundary: fixed-grid runs struggled to name
the evolved area because authored masks, active nulls, peak/body carriers, and
passive metric/readback ghosts had to be separated after observation.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "outputs" / "p31" / "step24d-support-ecology-p30-comparative-classifier-v1"

STEP24B = ROOT / "outputs" / "p31" / "step24b-v8-high-res-support-ecology-comparison-v1" / "summary.json"
STEP24C = ROOT / "outputs" / "p31" / "step24c-v8-policy-enabled-support-ecology-comparison-v1" / "summary.json"
P30_MAIN = ROOT / "experiments" / "papers" / "30-CoherenceEcologyAndLandscapeSurvivabilityInPDE-RC.md"
P30_LOG = ROOT / "experiments" / "papers" / "30G-ObservationDrivenClassificationsExperimentsLog.md"
P31_MAIN = ROOT / "experiments" / "papers" / "31-AdaptiveVoxelSubstrateForPDE-RC.md"


def load_json(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(path)
    return json.loads(path.read_text(encoding="utf-8"))


def read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8") if path.exists() else ""


def get_path(data: dict[str, Any], path: list[str], default: Any = None) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict) or key not in current:
            return default
        current = current[key]
    return current


def row(summary: dict[str, Any], row_id: str) -> dict[str, Any]:
    rows = summary.get("rows", {})
    if row_id not in rows:
        raise KeyError(f"missing row {row_id}")
    return rows[row_id]


def compact_row(summary: dict[str, Any], row_id: str) -> dict[str, Any]:
    item = row(summary, row_id)
    support = item["support"]
    final = support["final"]
    parts = support["global_parts"]
    margins = support["target_margins"]
    return {
        "row_id": row_id,
        "leaf_count": int(final["leaf_count"]),
        "face_count": int(final["face_count"]),
        "q_e_rel_error": float(final["q_e_rel_error"]),
        "limiter_fraction_max": float(support["limiter"]["global_flux_limited_fraction_max"]),
        "refinement_event_count": int(final["refinement_event_count"]),
        "split_event_count": int(final.get("split_event_count", 0)),
        "topology_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0))
        + int(final.get("topology_split_boundary_face_count", 0)),
        "topology_owner_boundary_face_count": int(final.get("topology_owner_boundary_face_count", 0)),
        "topology_split_boundary_face_count": int(final.get("topology_split_boundary_face_count", 0)),
        "topology_readback_tension_signal_l1": float(final.get("topology_readback_tension_signal_l1", 0.0)),
        "topology_tensor_norm_max": float(final.get("topology_tensor_norm_max", 0.0)),
        "topology_boundary_tension_l1": float(final.get("topology_boundary_tension_l1", 0.0)),
        "active_area_fraction": float(parts["active_support"]["area_fraction"]),
        "active_flux_fraction": float(parts["active_support"]["flux_fraction"]),
        "peak_q_fraction": float(parts["peak_top01"]["q_fraction"]),
        "body_flux_fraction": float(parts["body_top10_minus_peak"]["flux_fraction"]),
        "ghost_flux_fraction": float(parts["low_c_metric_ghost"]["flux_fraction"]),
        "ghost_q_fraction": float(parts["low_c_metric_ghost"]["q_fraction"]),
        "refined_area_fraction": float(parts["refined_support"]["area_fraction"]),
        "refined_flux_fraction": float(parts["refined_support"]["flux_fraction"]),
        "refined_active_area_coverage": float(parts["refined_support"]["active_area_coverage"]),
        "target_minus_max_null_flux": float(margins["target_minus_max_active_null_flux_fraction"]),
        "target_minus_max_null_q": float(margins["target_minus_max_active_null_q_fraction"]),
        "target_minus_max_null_active": float(margins["target_minus_max_active_null_active_coverage"]),
        "target_minus_max_null_refined": float(margins["target_minus_max_active_null_refined_coverage"]),
    }


def comparison(summary: dict[str, Any], key: str) -> dict[str, float]:
    return {k: float(v) for k, v in summary["comparisons"][key].items()}


def delta(a: float, b: float) -> float:
    return float(a - b)


def normalized_step24_class(classification: str) -> str:
    if "support_ecology_difference_fixed_dx_unresolved" in classification:
        return "support_ecology_difference_fixed_dx_unresolved"
    if "target_specific_difference_candidate" in classification:
        return "target_specific_difference_candidate"
    if "invalid_limiter_or_mass" in classification:
        return "invalid_limiter_or_mass"
    return classification


def p30_anchor_checks() -> dict[str, Any]:
    p30_main = read_text(P30_MAIN)
    p30_log = read_text(P30_LOG)
    p31_main = read_text(P31_MAIN)
    checks = {
        "p30_object_ladder_present": "authored proposal != observed carrier" in p30_main
        and "active_null_body_load" in p30_main,
        "p30_concentration_body_ghost_present": "accessible_field_dumps_support_concentration_body_ghost_fingerprint"
        in p30_main,
        "p30_active_vs_passive_support_present": "active distributed support" in p30_main
        and "passive ghost support" in p30_main,
        "p30_fixed_dx_boundary_present": "fixed dx substrate" in p30_main
        and "higher authority in fewer cells" in p30_main,
        "p30_classification_log_active_null_floor_present": "active-null floor" in p30_log,
        "p31_support_capacity_hypothesis_present": "adaptive spatial capacity" in p31_main
        and "support capacity" in p31_main,
    }
    return {
        "sources": {
            "p30_main": str(P30_MAIN.relative_to(ROOT)),
            "p30_log": str(P30_LOG.relative_to(ROOT)),
            "p31_main": str(P31_MAIN.relative_to(ROOT)),
        },
        "checks": checks,
        "all_anchor_checks_present": all(checks.values()),
    }


def build_summary(step24b: dict[str, Any], step24c: dict[str, Any]) -> dict[str, Any]:
    b_adaptive = compact_row(step24b, "adaptive_128_l1")
    b_fixed128 = compact_row(step24b, "fixed_128")
    b_fixed256 = compact_row(step24b, "fixed_256")
    c_adaptive = compact_row(step24c, "policy_adaptive_128_l1")
    c_fixed128 = compact_row(step24c, "policy_fixed_128")
    c_fixed256 = compact_row(step24c, "policy_fixed_256")

    b_checks = step24b["checks"]
    c_checks = step24c["checks"]
    both_support_diff = (
        step24b["classification"] == "step24b_adaptive_support_ecology_difference_fixed_dx_unresolved"
        and step24c["classification"] == "step24c_policy_enabled_support_ecology_difference_fixed_dx_unresolved"
    )
    both_clean = bool(b_checks["all_branches_clean"]) and bool(c_checks["all_branches_clean"])
    both_not_target_specific = not bool(b_checks["adaptive_target_specific_margin_positive"]) and not bool(
        c_checks["adaptive_target_specific_margin_positive"]
    )
    policy_active = bool(c_checks["policy_active"])
    adaptive_refined_flux_material_b = b_adaptive["refined_flux_fraction"] >= 0.25
    adaptive_refined_flux_material_c = c_adaptive["refined_flux_fraction"] >= 0.25
    topology_pattern_explicit_c = (
        c_adaptive["topology_boundary_face_count"] > 0
        and c_adaptive["topology_readback_tension_signal_l1"] > 0.0
        and c_adaptive["topology_tensor_norm_max"] > 0.0
    )
    active_area_not_larger_than_fixed_fine = (
        b_adaptive["active_area_fraction"] < b_fixed256["active_area_fraction"]
        and c_adaptive["active_area_fraction"] < c_fixed256["active_area_fraction"]
    )

    b_adapt_vs_fine = comparison(step24b, "adaptive_vs_fixed256")
    c_adapt_vs_fine = comparison(step24c, "adaptive_vs_fixed256")
    b_fine_vs_coarse = comparison(step24b, "fixed256_vs_fixed128")
    c_fine_vs_coarse = comparison(step24c, "fixed256_vs_fixed128")
    fixed_fine_resolution_shift_material = (
        b_fine_vs_coarse["active_jaccard"] < 0.98
        or c_fine_vs_coarse["active_jaccard"] < 0.98
        or b_fine_vs_coarse["flux_density_l1_mean"] > 1.0
        or c_fine_vs_coarse["flux_density_l1_mean"] > 1.0
    )

    raw_classification_changed = step24b["classification"] != step24c["classification"]
    semantic_classification_changed = normalized_step24_class(step24b["classification"]) != normalized_step24_class(
        step24c["classification"]
    )
    readback_policy_effect = {
        "24b_policy_boundary": "split/topology/readback/metric policy modes off; ordinary base-loop rb_x/rb_y/rb_term present",
        "24c_policy_boundary": "execute split + topology permeability + topology tension readback + topology metric tensor enabled",
        "raw_classification_label_changed": raw_classification_changed,
        "semantic_support_class_changed": semantic_classification_changed,
        "adaptive_refined_flux_delta_24c_minus_24b": delta(
            c_adaptive["refined_flux_fraction"], b_adaptive["refined_flux_fraction"]
        ),
        "adaptive_refined_area_delta_24c_minus_24b": delta(
            c_adaptive["refined_area_fraction"], b_adaptive["refined_area_fraction"]
        ),
        "adaptive_target_flux_margin_delta_24c_minus_24b": delta(
            c_adaptive["target_minus_max_null_flux"], b_adaptive["target_minus_max_null_flux"]
        ),
        "adaptive_target_active_margin_delta_24c_minus_24b": delta(
            c_adaptive["target_minus_max_null_active"], b_adaptive["target_minus_max_null_active"]
        ),
        "24c_adaptive_topology_boundary_face_count": c_adaptive["topology_boundary_face_count"],
        "24c_adaptive_owner_boundary_face_count": c_adaptive["topology_owner_boundary_face_count"],
        "24c_adaptive_split_boundary_face_count": c_adaptive["topology_split_boundary_face_count"],
        "24c_adaptive_topology_readback_tension_signal_l1": c_adaptive[
            "topology_readback_tension_signal_l1"
        ],
        "24c_adaptive_topology_tensor_norm_max": c_adaptive["topology_tensor_norm_max"],
    }

    classifications = {
        "24b": step24b["classification"],
        "24c": step24c["classification"],
        "joint_class": "voxel_support_capacity_observable_topology_policy_active_specificity_unresolved",
        "support_capacity": (
            "adaptive_refined_flux_material_support_capacity"
            if adaptive_refined_flux_material_b and adaptive_refined_flux_material_c
            else "adaptive_refined_support_capacity_weak_or_absent"
        ),
        "support_area": (
            "support_area_preservation_is_capacity_and_flux_concentration_not_area_expansion"
            if active_area_not_larger_than_fixed_fine
            else "support_area_expansion_candidate"
        ),
        "topology_pattern": (
            "topology_pattern_preserved_as_explicit_substrate_relation_under_declared_policy"
            if topology_pattern_explicit_c
            else "topology_pattern_not_material_in_24c"
        ),
        "readback_policy": (
            "readback_policy_activates_topology_surface_without_changing_joint_class"
            if policy_active and not readback_policy_effect["semantic_support_class_changed"]
            else "readback_policy_changes_joint_class_or_is_inactive"
        ),
        "active_null_specificity": (
            "active_null_specificity_blocker_persists"
            if both_not_target_specific
            else "active_null_specificity_candidate"
        ),
        "fixed_dx": (
            "fixed_dx_material_limiter_unresolved_resolution_effect_material"
            if fixed_fine_resolution_shift_material
            else "fixed_dx_material_limiter_unresolved_resolution_control_neutral"
        ),
        "p30_evolved_area": "p30_evolved_area_ambiguity_reduced_not_eliminated_by_voxels",
    }

    p30_comparison = {
        "p30_problem": (
            "In fixed-grid P30 runs, the evolved area was not a single object. Authored masks, evolved pockets, "
            "active-null pockets, peak-only supports, carrier bodies, and passive metric/readback ghosts had to be "
            "distinguished after observation."
        ),
        "24b_answer": (
            "The adaptive branch creates a refined support object: about "
            f"{b_adaptive['refined_area_fraction']:.4f} physical area fraction carries "
            f"{b_adaptive['refined_flux_fraction']:.4f} of flux authority. That makes support capacity visible, "
            "but without explicit topology/readback policy and without target-specific active-null success."
        ),
        "24c_answer": (
            "The policy-enabled adaptive branch keeps a refined support object and adds explicit generated topology "
            f"({c_adaptive['topology_owner_boundary_face_count']} owner-boundary faces and "
            f"{c_adaptive['topology_split_boundary_face_count']} split-boundary faces) with nonzero tension readback "
            "and metric tensor signal. This preserves a topology pattern as a substrate relation, but the active-null "
            "blocker still persists."
        ),
        "what_voxels_improve": [
            "They make support capacity auditable as leaves, levels, refined area, and refined flux rather than only post-hoc masks.",
            "They make topology patterns auditable as owner/split/coarse-fine face relations.",
            "With v7/v8 policy enabled, topology can enter readback and metric/operator surfaces without manual mass redistribution.",
        ],
        "what_voxels_do_not_solve_yet": [
            "They do not select which support object is semantically the target; active nulls still compete.",
            "They do not prove fixed dx is the material limiter because fixed-fine controls also materially change masks.",
            "They do not show native topology memory; 24C uses declared policy surfaces.",
            "They do not yet show abundance, reproduction, identity, or experience.",
        ],
    }

    checks = {
        "both_inputs_clean": both_clean,
        "both_inputs_support_difference_fixed_dx_unresolved": both_support_diff,
        "24c_policy_active": policy_active,
        "24b_adaptive_refined_flux_material": adaptive_refined_flux_material_b,
        "24c_adaptive_refined_flux_material": adaptive_refined_flux_material_c,
        "24c_topology_pattern_explicit": topology_pattern_explicit_c,
        "adaptive_active_area_not_larger_than_fixed_fine": active_area_not_larger_than_fixed_fine,
        "active_null_specificity_blocker_persists": both_not_target_specific,
        "fixed_fine_resolution_shift_material": fixed_fine_resolution_shift_material,
    }
    if all(
        [
            both_clean,
            both_support_diff,
            policy_active,
            adaptive_refined_flux_material_b,
            adaptive_refined_flux_material_c,
            topology_pattern_explicit_c,
            both_not_target_specific,
        ]
    ):
        overall = "step24d_voxel_support_capacity_observable_topology_preserved_specificity_unresolved"
        interpretation = (
            "24B and 24C both show adaptive support-ecology differences, and 24C shows the full declared "
            "topology/readback/metric policy surface is active. Voxels improve observability and preserve topology "
            "relations as first-class substrate objects, but the result remains active-null-generic and does not "
            "prove fixed dx is the material limiter."
        )
    else:
        overall = "step24d_joint_support_ecology_classifier_incomplete_or_mixed"
        interpretation = (
            "The joint 24B/24C packet is mixed or incomplete; inspect checks before using the comparison."
        )

    summary = {
        "schema_id": "p31_step24d_support_ecology_p30_comparative_classifier_v1",
        "classification": overall,
        "artifact": str(OUT.relative_to(ROOT)),
        "script": "experiments/scripts/p31_run_step24d_support_ecology_p30_comparative_classifier.py",
        "sources": {
            "step24b": str(STEP24B.relative_to(ROOT)),
            "step24c": str(STEP24C.relative_to(ROOT)),
        },
        "checks": checks,
        "classifications": classifications,
        "interpretation": interpretation,
        "rows_compact": {
            "24b_fixed_128": b_fixed128,
            "24b_adaptive_128_l1": b_adaptive,
            "24b_fixed_256": b_fixed256,
            "24c_policy_fixed_128": c_fixed128,
            "24c_policy_adaptive_128_l1": c_adaptive,
            "24c_policy_fixed_256": c_fixed256,
        },
        "mask_comparisons": {
            "24b_adaptive_vs_fixed256": b_adapt_vs_fine,
            "24c_adaptive_vs_fixed256": c_adapt_vs_fine,
            "24b_fixed256_vs_fixed128": b_fine_vs_coarse,
            "24c_fixed256_vs_fixed128": c_fine_vs_coarse,
        },
        "readback_policy_effect": readback_policy_effect,
        "p30_anchor": p30_anchor_checks(),
        "p30_comparison": p30_comparison,
        "claim_ceiling": (
            "Analysis-only classifier over 24B/24C plus P30 document anchors. Supports that adaptive voxels make "
            "support capacity and topology patterns more observable and can preserve topology relations under a "
            "declared policy surface. Does not support target-specific preservation, fixed-dx material-limiter proof, "
            "native topology memory, abundance, reproduction, identity, or experience."
        ),
        "next_step": (
            "Use this as the boundary for the next comparative test: ask whether refined support/topology remains "
            "active through a longer concentration window and whether active-null-generic refined support can be "
            "separated from target/local-specific support without turning the branch into parameter search."
        ),
    }
    return summary


def write_report(summary: dict[str, Any]) -> None:
    rows = summary["rows_compact"]
    lines = [
        "# P31 Step 24D - Support Ecology and P30 Comparative Classifier",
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
        "Joint classifications:",
        "",
        "```json",
        json.dumps(summary["classifications"], indent=2, sort_keys=True),
        "```",
        "",
        "Checks:",
        "",
        "```json",
        json.dumps(summary["checks"], indent=2, sort_keys=True),
        "```",
        "",
        "What changed from 24B to 24C:",
        "",
        "```json",
        json.dumps(summary["readback_policy_effect"], indent=2, sort_keys=True),
        "```",
        "",
        "Compact row comparison:",
        "",
    ]
    for key in (
        "24b_adaptive_128_l1",
        "24c_policy_adaptive_128_l1",
        "24b_fixed_128",
        "24c_policy_fixed_128",
        "24b_fixed_256",
        "24c_policy_fixed_256",
    ):
        row_data = rows[key]
        lines.extend(
            [
                f"## {key}",
                "",
                "```text",
                f"leaf_count: {row_data['leaf_count']}",
                f"refinement_event_count: {row_data['refinement_event_count']}",
                f"split_event_count: {row_data['split_event_count']}",
                f"topology_boundary_face_count: {row_data['topology_boundary_face_count']}",
                f"topology_readback_tension_signal_l1: {row_data['topology_readback_tension_signal_l1']}",
                f"topology_tensor_norm_max: {row_data['topology_tensor_norm_max']}",
                f"active_area_fraction: {row_data['active_area_fraction']:.6f}",
                f"active_flux_fraction: {row_data['active_flux_fraction']:.6f}",
                f"body_flux_fraction: {row_data['body_flux_fraction']:.6f}",
                f"ghost_flux_fraction: {row_data['ghost_flux_fraction']:.6f}",
                f"refined_area_fraction: {row_data['refined_area_fraction']:.6f}",
                f"refined_flux_fraction: {row_data['refined_flux_fraction']:.6f}",
                f"target_minus_max_null_flux: {row_data['target_minus_max_null_flux']:.6f}",
                f"target_minus_max_null_active: {row_data['target_minus_max_null_active']:.6f}",
                f"target_minus_max_null_refined: {row_data['target_minus_max_null_refined']:.6f}",
                "```",
                "",
            ]
        )
    lines.extend(
        [
            "Mask comparisons:",
            "",
            "```json",
            json.dumps(summary["mask_comparisons"], indent=2, sort_keys=True),
            "```",
            "",
            "P30 comparison:",
            "",
            "```json",
            json.dumps(summary["p30_comparison"], indent=2, sort_keys=True),
            "```",
            "",
            "P30 anchor checks:",
            "",
            "```json",
            json.dumps(summary["p30_anchor"], indent=2, sort_keys=True),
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
    )
    (OUT / "report.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    summary = build_summary(load_json(STEP24B), load_json(STEP24C))
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_report(summary)
    print(json.dumps({"output_dir": str(OUT.relative_to(ROOT)), "classification": summary["classification"]}, indent=2))


if __name__ == "__main__":
    main()
