#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step31-flux-curvature-classification-ladder-closeout-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step31_flux_curvature_classification_ladder_closeout.md"


def _artifact_ref(path: str) -> str:
    artifact = ROOT / path
    if not artifact.exists():
        raise FileNotFoundError(path)
    return path


def build_summary() -> dict:
    return {
        "schema_id": "p28_step31_flux_curvature_classification_ladder_closeout_summary_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_31",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Freeze P28 as a measured flux-curvature property classification ladder before any L3 continuation.",
        "source_refs": {
            "step15_l0_l1d_ladder_synthesis": _artifact_ref(
                "experiments/configs/p28_step15_l0_l1d_ladder_synthesis_summary_v1.json"
            ),
            "step25_l1r_report_layer_decision": _artifact_ref(
                "experiments/configs/p28_step25_l1r_report_layer_decision_v1.json"
            ),
            "step27_l1r_closeout": _artifact_ref(
                "experiments/configs/p28_step27_l1r_closeout_summary_v1.json"
            ),
            "step28_l1r_generalization_probe": _artifact_ref(
                "experiments/configs/p28_step28_l1r_generalization_probe_summary_v1.json"
            ),
            "step29_l2_neutral_feasibility": _artifact_ref(
                "experiments/configs/p28_step29_l2_neutral_class_feasibility_summary_v1.json"
            ),
            "step30_indefinite_refinement": _artifact_ref(
                "experiments/configs/p28_step30_indefinite_class_refinement_summary_v1.json"
            ),
        },
        "verdict": {
            "status": "flux_curvature_classification_ladder_closed_current_state",
            "summary": (
                "P28 currently classifies measured flux-curvature properties. It does not classify experience "
                "directly and does not promote semantic curvature or event claims."
            ),
        },
        "classification_ladder": [
            {
                "layer": "L0",
                "name": "flux_gradient_use",
                "status": "reportable",
                "classification": "flux-gradient use, tension, and persistence under runtime envelope",
                "claim_scope": "diagnostic geometry-use only",
            },
            {
                "layer": "L1d",
                "name": "structure_tensor_direction_proxy",
                "status": "reportable",
                "classification": "flux alignment with stable local orientation/channel proxy",
                "claim_scope": "direction-channel proxy, not Hessian curvature",
            },
            {
                "layer": "L1r",
                "name": "selected_region_true_hessian_direction",
                "status": "optional_reportable_selected_region",
                "classification": "geometry-qualified, active-null-replicated regional flux-Hessian direction alignment",
                "claim_scope": "selected-region direction only",
            },
            {
                "layer": "L2-neutral",
                "name": "neutral_hessian_shape_class",
                "status": "exploratory_stable_but_non_discriminating",
                "classification": "neutral Hessian-shape labels stable in L1r regions but shared with active nulls",
                "claim_scope": "neutral class readback only",
            },
            {
                "layer": "L2-indefinite-refined",
                "name": "within_indefinite_refinement",
                "status": "exploratory_partial_signal",
                "classification": "within-indefinite direction, anisotropy, and flux-Hessian refinement",
                "claim_scope": "partial mechanism signal, strongest in pressure-baffle",
            },
            {
                "layer": "L2-semantic",
                "name": "semantic_curvature_classes",
                "status": "blocked",
                "classification": "basin/ridge/saddle semantic mapping not emitted",
                "claim_scope": "blocked pending separate C/energy convention and semantic gate",
            },
        ],
        "frozen_findings": [
            "P28 is now best framed as a flux-curvature property classification ladder.",
            "The ladder classifies measured relations between flux, gradient, orientation, Hessian direction, and neutral curvature structure.",
            "The ladder does not classify subjective experience directly.",
            "L1r remains the highest bounded curvature-direction layer currently formalized.",
            "L2-neutral is stable in real L1r regions but non-discriminating against active nulls.",
            "L2-indefinite refinement adds partial mechanism signal, especially in east_organelle_pressure_baffle, but remains exploratory.",
            "L2 semantic labels remain blocked.",
        ],
        "blocked_claims": [
            "subjective_experience",
            "agency",
            "formal_spark",
            "formal_collapse",
            "semantic_transfer",
            "pygrc_equivalent_event_semantics",
            "global_true_L1",
            "L1c_region_class_true_hessian_direction",
            "L2_semantic_basin_ridge_saddle_classes",
            "experience_classification_from_flux_curvature_ladder",
            "claim_promotion_from_L2_indefinite_partial_signal",
        ],
        "next_step_decision": {
            "recommended_step": "Step 32 - L3 Curvature-Update Classification Feasibility",
            "reason": (
                "Step 31 closes the static/directional ladder. The next useful question is temporal: "
                "whether flux use is followed by curvature reinforcement, erosion, or no-change."
            ),
            "step32_scope": [
                "east_organelle_pressure_baffle",
                "east_organelle_moderate_membrane",
                "same P26H cell-3/cell-4 stable-withtransit strata used by L1r",
                "real masks versus active nulls",
            ],
            "step32_boundary": [
                "classification-only",
                "no subjective experience claim",
                "no event claim",
                "no semantic basin/ridge/saddle promotion",
            ],
        },
    }


def render_markdown(summary: dict) -> str:
    lines = [
        "# P28 Step 31 - Flux-Curvature Classification Ladder Closeout",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Closed Ladder",
        "",
    ]
    for item in summary["classification_ladder"]:
        lines.extend(
            [
                f"### {item['layer']} - {item['name']}",
                "",
                f"- Status: `{item['status']}`",
                f"- Classification: {item['classification']}",
                f"- Claim scope: {item['claim_scope']}",
                "",
            ]
        )

    lines.extend(["## Frozen Findings", ""])
    lines.extend(f"- {finding}" for finding in summary["frozen_findings"])
    lines.extend(["", "## Blocked Claims", ""])
    lines.extend(f"- `{claim}`" for claim in summary["blocked_claims"])
    lines.extend(
        [
            "",
            "## Next Step Decision",
            "",
            f"Recommended: `{summary['next_step_decision']['recommended_step']}`",
            "",
            summary["next_step_decision"]["reason"],
            "",
            "Step 32 should remain classification-only and should test whether flux use is followed by curvature reinforcement, erosion, or no-change in the selected L1r regions.",
            "",
        ]
    )
    return "\n".join(lines)


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
