#!/usr/bin/env python3
"""Build Paper 30 Step 3 support-regime taxonomy."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "outputs/p30/step3-support-regime-taxonomy-v1"
CONFIG_OUT = ROOT / "experiments/configs/p30_support_regime_taxonomy_v1.json"


def metric_refs(*names: str) -> list[str]:
    return list(names)


def taxonomy() -> dict[str, Any]:
    support_regimes = [
        {
            "label": "retained_scaffold_support",
            "meaning": "Coherence remains distributed across the authored mask or scaffold.",
            "required_metrics": metric_refs("region_retention_ratio", "region_C_mass_fraction", "region_top_k_C_fraction"),
            "assignment_rule": "Emit when regional retention is positive and top-k concentration does not indicate collapse into a narrow pocket.",
            "withhold_when": ["top_k_pocket_overlap dominates authored mask support", "near-ring support is target-competitive"],
        },
        {
            "label": "basin_bottom_concentration",
            "meaning": "Coherence concentrates into a smaller high-C pocket inside or near the authored region.",
            "required_metrics": metric_refs("top_k_pocket_area", "top_k_pocket_overlap_with_authored_mask", "region_top_k_C_fraction"),
            "assignment_rule": "Emit when top-k support is compact and explains most target mass while broad authored support weakens.",
            "withhold_when": ["field snapshots are unavailable", "pocket cannot be localized"],
        },
        {
            "label": "evaporated_or_depleted_scaffold",
            "meaning": "Authored region loses coherence support relative to its initial state or background.",
            "required_metrics": metric_refs("region_retention_ratio", "region_depletion_ratio", "foreground_contrast_over_background"),
            "assignment_rule": "Emit when target retention or contrast becomes near-zero/negative without a compensating tracked pocket.",
            "withhold_when": ["same support reappears as a best-match pocket"],
        },
        {
            "label": "migrated_support",
            "meaning": "High-C support moves away from the authored mask into a different lane or region.",
            "required_metrics": metric_refs("support_migration_distance", "region_centroid_of_C", "top_k_pocket_centroid"),
            "assignment_rule": "Emit when centroid/pocket displacement exceeds the declared support-locality tolerance.",
            "withhold_when": ["centroid shift is small", "migration cannot be distinguished from diffusion"],
        },
        {
            "label": "diffuse_background",
            "meaning": "Coherence is broadly distributed and no target-specific support lane is resolved.",
            "required_metrics": metric_refs("whole_field_C_entropy", "whole_field_C_gini_or_concentration", "background_uniformity_or_gradient"),
            "assignment_rule": "Emit when background distribution dominates and target contrast is weak or unresolved.",
            "withhold_when": ["localized target or pocket support is resolved"],
        },
        {
            "label": "foreground_island_support",
            "meaning": "Foreground survives mainly because it is the only or dominant coherence island on a weak/empty background.",
            "required_metrics": metric_refs("background_C_mass", "foreground_added_C_mass", "foreground_to_background_mass_ratio"),
            "assignment_rule": "Emit for empty/near-empty background rows where foreground support cannot be separated from reservoir exclusivity.",
            "withhold_when": ["matched/high background controls show comparable support"],
        },
        {
            "label": "matched_background_support",
            "meaning": "Foreground acts as a shaped modulation on a coherent background of comparable local scale.",
            "required_metrics": metric_refs("per_cell_background", "foreground_delta", "local_foreground_background_ratio"),
            "assignment_rule": "Emit when background and foreground scales are comparable and target lane remains interpretable.",
            "withhold_when": ["background swallows contrast", "foreground is isolated on empty background"],
        },
        {
            "label": "background_dominated_support",
            "meaning": "Background support dominates or swallows foreground distinction.",
            "required_metrics": metric_refs("foreground_contrast_over_background", "near_ring_to_target_final_ratio", "background_retention_ratio"),
            "assignment_rule": "Emit when target contrast is weak/reversed or near/background support is target-competitive.",
            "withhold_when": ["target lane remains clearly separable"],
        },
        {
            "label": "support_regime_unresolved",
            "meaning": "Available evidence is insufficient or ambiguous.",
            "required_metrics": [],
            "assignment_rule": "Emit whenever required metrics, masks, field dumps, or null comparators are unavailable.",
            "withhold_when": [],
        },
    ]

    lane_classes = [
        {
            "label": "viable_target_lane",
            "meaning": "Target remains positive and near-ring/background competition is below the current lane threshold.",
            "required_metrics": metric_refs("final_contrast", "target_retention_ratio", "near_ring_to_target_final_ratio"),
            "assignment_rule": "Diagnostic search label only; does not by itself imply survivability.",
        },
        {
            "label": "spill_or_background_lane_competition",
            "meaning": "Target is positive, but near-ring or background lane becomes competitive.",
            "required_metrics": metric_refs("final_contrast", "near_ring_to_target_final_ratio"),
            "assignment_rule": "Emit when support may be leaving the authored region or null lanes become too similar.",
        },
        {
            "label": "suppression_or_contrast_reversal",
            "meaning": "Foreground contrast is suppressed, near-zero, or reversed.",
            "required_metrics": metric_refs("final_contrast", "foreground_contrast_over_background"),
            "assignment_rule": "Emit when target minus background contrast is non-positive or below declared tolerance.",
        },
        {
            "label": "target_depletion",
            "meaning": "Target loses mass/support relative to early sampled state.",
            "required_metrics": metric_refs("target_retention_ratio", "region_depletion_ratio"),
            "assignment_rule": "Emit when retention falls below the depletion threshold.",
        },
        {
            "label": "basin_bottom_concentration",
            "meaning": "Operating-lane version of compact pocket concentration.",
            "required_metrics": metric_refs("target_top_k_over_mean", "top_k_pocket_area"),
            "assignment_rule": "Emit when compact top-k support dominates target mean.",
        },
        {
            "label": "weak_positive_or_transition",
            "meaning": "Weak positive support that is not yet viable or suppressed.",
            "required_metrics": metric_refs("final_contrast", "target_retention_ratio"),
            "assignment_rule": "Emit for boundary rows between support and failure classes.",
        },
        {
            "label": "pocket_candidate_requires_separate_tracking",
            "meaning": "A smaller pocket may be the actual support carrier.",
            "required_metrics": metric_refs("target_top_k_over_mean", "top_k_pocket_overlap_with_authored_mask"),
            "assignment_rule": "Emit when authored-mask summary is underinterpretable without pocket tracking.",
        },
    ]

    stability_classes = [
        {
            "label": "stable_candidate_core",
            "meaning": "Candidate row for future survivability testing after lane/visual audit.",
            "assignment_rule": "Requires viable lane plus non-dominant near-ring competition in selected-shape screen.",
        },
        {
            "label": "transition_candidate",
            "meaning": "Boundary row useful for mapping operating range but not ready for promotion.",
            "assignment_rule": "Weak/ambiguous positive or mixed lane evidence.",
        },
        {
            "label": "suppression_candidate",
            "meaning": "Candidate failure/suppression row, possibly envelope-conditioned.",
            "assignment_rule": "Suppression, contrast reversal, target depletion, or background-dominated support.",
        },
        {
            "label": "pocket_candidate_requires_separate_tracking",
            "meaning": "Candidate where pocket tracking must precede authored-mask interpretation.",
            "assignment_rule": "Compact high-C substructure dominates interpretation.",
        },
        {
            "label": "incomparable_candidate",
            "meaning": "Candidate whose ecological regime is too different for direct comparison.",
            "assignment_rule": "Resolution/total-mass/background changes create non-comparable operating regime.",
        },
    ]

    null_relations = [
        {
            "label": "same_support_regime",
            "meaning": "Target and null occupy comparable support/lane regimes.",
            "required_metrics": metric_refs("area_ratio", "mass_ratio", "support_centroid_distance", "top_k_overlap_or_distance", "lane_class"),
            "assignment_rule": "Emit only when mass, area, lane class, and pocket/centroid context are comparable.",
        },
        {
            "label": "different_support_regime",
            "meaning": "Target and null are not comparable ecological controls.",
            "required_metrics": metric_refs("area_ratio", "mass_ratio", "support_centroid_distance", "lane_class"),
            "assignment_rule": "Emit when null samples a different lane, stronger pocket, or incompatible support scale.",
        },
        {
            "label": "support_regime_unresolved",
            "meaning": "Cannot determine target/null comparability.",
            "required_metrics": [],
            "assignment_rule": "Emit when masks, field dumps, or required comparison metrics are missing.",
        },
        {
            "label": "local_null_same_regime",
            "meaning": "Shifted/local null is in the same support regime as target.",
            "required_metrics": metric_refs("target_vs_shifted_support_regime_match"),
            "assignment_rule": "Blocks local-specificity promotion if local null is equal or stronger.",
        },
        {
            "label": "local_null_different_regime",
            "meaning": "Shifted/local null samples a different support regime.",
            "required_metrics": metric_refs("target_vs_shifted_support_regime_match"),
            "assignment_rule": "May support G3/D4 interpretation only if other gates pass.",
        },
        {
            "label": "active_null_comparable",
            "meaning": "Active null is flux/readback-active and support-regime comparable.",
            "required_metrics": metric_refs("target_vs_active_support_regime_match"),
            "assignment_rule": "Required before active-null claims can be promoted.",
        },
        {
            "label": "active_null_not_comparable",
            "meaning": "Active null is active but support-regime-incompatible.",
            "required_metrics": metric_refs("target_vs_active_support_regime_match"),
            "assignment_rule": "Blocks active-null-promoted interpretation.",
        },
    ]

    return {
        "schema_name": "p30_support_regime_taxonomy",
        "schema_version": 1,
        "paper_id": "P30",
        "step": "Step 3 - Lock Support-Regime Taxonomy",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "verdict": "support_regime_taxonomy_locked_no_evidence_emitted",
        "namespaces": {
            "support_regimes": support_regimes,
            "operating_lane_classes": lane_classes,
            "stability_search_classes": stability_classes,
            "target_null_relations": null_relations,
        },
        "ambiguity_policy": {
            "default_status": "support_regime_unresolved",
            "rules": [
                "Missing required metrics emit unresolved, not failed.",
                "Ambiguous nulls cannot promote local-specificity claims.",
                "A positive target lane does not imply retained scaffold support.",
                "High target retention does not imply stability without lane audit.",
                "Envelope-conditioned rows must not be collapsed into universal support/suppression labels.",
            ],
        },
        "blocked_interpretations": [
            "learning",
            "memory",
            "candidate_geometric_learning",
            "functional_retuning",
            "agency",
            "spark_or_collapse",
            "global_landscape_quality_ranking",
        ],
        "metric_dictionary": {
            "mass_fraction": "region_C_mass / whole_field_C_mass or declared comparison mass",
            "retention_ratio": "late region metric divided by early sampled region metric",
            "depletion_ratio": "one minus retention or declared loss metric",
            "top_k_support_fraction": "fraction of mass in top-k C support",
            "centroid_migration": "distance between early and late C-weighted centroids",
            "pocket_overlap": "overlap between top-k/best-match pocket and authored mask",
            "target_null_area_ratio": "target mask area divided by null mask area",
            "target_null_mass_ratio": "target C mass divided by null C mass",
        },
        "claim_boundary": [
            "taxonomy only",
            "no new simulations",
            "no D-rung emitted",
            "no aftereffect claim",
            "no learning claim",
        ],
    }


def write_markdown(payload: dict[str, Any], path: Path) -> None:
    lines = [
        "# P30 Step 3 - Support-Regime Taxonomy",
        "",
        f"Date: {payload['created_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        payload["verdict"],
        "```",
        "",
        "Step 3 locks labels and assignment rules only. It emits no new D-rung,",
        "aftereffect, or learning evidence.",
        "",
        "## Namespaces",
        "",
        "| namespace | labels | purpose |",
        "|---|---:|---|",
    ]
    purpose = {
        "support_regimes": "ecological state of target/background support",
        "operating_lane_classes": "Step-1 lane/search diagnostics",
        "stability_search_classes": "candidate triage labels",
        "target_null_relations": "target/null comparability labels",
    }
    for name, labels in payload["namespaces"].items():
        lines.append(f"| `{name}` | {len(labels)} | {purpose[name]} |")

    for name, labels in payload["namespaces"].items():
        lines.extend(["", f"## `{name}`", ""])
        for item in labels:
            lines.append(f"- `{item['label']}`: {item['meaning']}")

    lines.extend(
        [
            "",
            "## Ambiguity Policy",
            "",
            "```text",
            *payload["ambiguity_policy"]["rules"],
            "```",
            "",
            "## Blocked Interpretations",
            "",
            "```text",
            *payload["blocked_interpretations"],
            "```",
            "",
        ]
    )
    path.write_text("\n".join(lines))


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    CONFIG_OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = taxonomy()
    text = json.dumps(payload, indent=2, sort_keys=True)
    CONFIG_OUT.write_text(text)
    (OUT_DIR / "p30_step3_support_regime_taxonomy.json").write_text(text)
    write_markdown(payload, OUT_DIR / "p30_step3_support_regime_taxonomy.md")
    print(CONFIG_OUT)
    print(OUT_DIR / "p30_step3_support_regime_taxonomy.json")
    print(OUT_DIR / "p30_step3_support_regime_taxonomy.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
