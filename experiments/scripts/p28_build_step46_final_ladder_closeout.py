#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP43_PATH = ROOT / "experiments" / "configs" / "p28_step43_current_ladder_closeout_with_l4rb_v1.json"
STEP45_PATH = ROOT / "experiments" / "configs" / "p28_step45_l2t_report_layer_decision_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step46_final_flux_curvature_ladder_closeout_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step46-final-flux-curvature-ladder-closeout-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step46_final_flux_curvature_ladder_closeout.md"


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_summary() -> dict[str, Any]:
    step43 = _load_json(STEP43_PATH)
    step45 = _load_json(STEP45_PATH)
    working_layers = [
        {
            "layer": "L0",
            "status": "reportable",
            "diagnostic": "flux-gradient alignment, tension, and persistence under runtime envelope",
            "claim_scope": "diagnostic geometry-use only",
        },
        {
            "layer": "L1d",
            "status": "reportable",
            "diagnostic": "structure-tensor direction-channel proxy",
            "claim_scope": "direction-channel proxy, not Hessian curvature",
        },
        {
            "layer": "L1r",
            "status": "optional_reportable_selected_region",
            "diagnostic": "geometry-qualified, active-null-replicated true Hessian-direction flux alignment",
            "claim_scope": "selected-region direction only",
        },
        {
            "layer": "L2t",
            "status": "optional_reportable_selected_region",
            "diagnostic": "readback-term tensor-shape refinement over post_K_raw::rb_term",
            "claim_scope": step45["formalized_layer"]["claim_scope"],
        },
        {
            "layer": "L3a",
            "status": "optional_reportable_targeted_region",
            "diagnostic": "targeted update-correlation advantage in cell4/E1 stratum",
            "claim_scope": "targeted_update_correlation_cell4_E1_only",
        },
        {
            "layer": "L4rb",
            "status": "optional_reportable_selected_region",
            "diagnostic": "selected-region readback-term operator-direction contrast",
            "claim_scope": "selected_region_readback_term_direction_only",
        },
    ]
    blocked_or_deferred = [
        {
            "item": "semantic_L2",
            "status": "blocked",
            "reason": "basin/ridge/saddle semantic classes remain unavailable; L2t is tensor-shape only",
        },
        {
            "item": "L3b",
            "status": "blocked",
            "reason": "reinforcement/erosion/no-change classes remain mixed and unpromoted",
        },
        {
            "item": "broad_L4_induced_geometry",
            "status": "blocked",
            "reason": "full induced-geometry alignment is not emitted; L4rb is selected-region rb_term only",
        },
        {
            "item": "post_g_postblend_alignment",
            "status": "blocked",
            "reason": "post_g_postblend remains null-competitive and is not equivalent to post_K_raw::rb_term",
        },
        {
            "item": "subjective_experience_or_agency",
            "status": "blocked",
            "reason": "P28 measures flux-curvature diagnostics only",
        },
        {
            "item": "formal_events",
            "status": "blocked",
            "reason": "spark, collapse, transfer, and PyGRC-equivalent event semantics are outside this diagnostic ladder",
        },
    ]
    checks = {
        "step43_prior_closeout_passed": step43["verdict"]["status"] == "P28_current_flux_curvature_diagnostic_ladder_closed_with_L4rb",
        "step45_l2t_formalized": step45["verdict"]["status"] == "L2t_readback_tensor_shape_selected_region_formalized",
        "semantic_L2_still_blocked": step45["not_formalized"]["L2_curvature_classes"] == "kept_unavailable_semantic_classes_blocked",
        "broad_L4_still_blocked": any(item["layer"] == "broad_L4_induced_geometry" for item in step43["exploratory_or_blocked_layers"]),
    }
    step46_pass = all(checks.values())
    return {
        "schema_id": "p28_step46_final_flux_curvature_ladder_closeout_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_46",
        "generated_at_utc": _now(),
        "purpose": "Freeze the final Paper-28 flux-curvature diagnostic ladder after L2t formalization.",
        "source_refs": {
            "step43_ladder_closeout": _rel(STEP43_PATH),
            "step45_l2t_report_layer": _rel(STEP45_PATH),
        },
        "central_result": (
            "PDE-RC artifacts contain measurable flux-curvature phenomena, but they only become visible under geometry qualification, "
            "regional scoping, active-null controls, and stage-specific tensor provenance."
        ),
        "safe_paper_claim": (
            "Paper 28 establishes a diagnostic ladder showing observable flux-curvature relations in PDE-RC, from L0 flux-gradient use "
            "through selected-region Hessian-direction alignment to readback-term tensor-shape and operator-direction signals. "
            "It does not prove subjective experience, agency, semantic events, semantic L2 curvature classes, or broad induced-geometry L4."
        ),
        "working_diagnostic_layers": working_layers,
        "blocked_or_deferred": blocked_or_deferred,
        "blocked_claims": [
            "subjective_experience",
            "agency",
            "semantic_transfer",
            "formal_spark",
            "formal_collapse",
            "global_true_L1",
            "semantic_L2_basin_ridge_saddle_classes",
            "general_L3b_reinforcement_erosion_no_change",
            "broad_L4_induced_geometry_alignment",
            "post_g_postblend_alignment",
            "global_geometry_quality_ranking",
            "pygrc_equivalent_event_semantics",
        ],
        "checks": checks,
        "verdict": {
            "status": "P28_flux_curvature_diagnostic_ladder_final_closeout"
            if step46_pass
            else "P28_final_ladder_closeout_blocked",
            "step46_pass": step46_pass,
            "summary": (
                "P28 now closes as a bounded flux-curvature diagnostic ladder: L0, L1d, L1r, L2t, targeted L3a, and L4rb are working diagnostic layers; "
                "semantic L2, L3b, broad L4, experience/agency, and event claims remain blocked."
                if step46_pass
                else "P28 final closeout blocked; inspect checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "Update Paper 28 narrative and retrospective with the final ladder closeout",
            "guard": "Do not add new P28 layers before the paper text reflects this bounded final state.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 46 - Final Flux-Curvature Ladder Closeout",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["central_result"],
        "",
        "## Working Diagnostic Layers",
        "",
    ]
    for layer in summary["working_diagnostic_layers"]:
        lines.append(f"- `{layer['layer']}`: `{layer['status']}` - {layer['diagnostic']}")
    lines.extend(["", "## Blocked Or Deferred", ""])
    for item in summary["blocked_or_deferred"]:
        lines.append(f"- `{item['item']}`: `{item['status']}` - {item['reason']}")
    lines.extend(["", "## Safe Paper Claim", "", summary["safe_paper_claim"], ""])
    return "\n".join(lines)


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
