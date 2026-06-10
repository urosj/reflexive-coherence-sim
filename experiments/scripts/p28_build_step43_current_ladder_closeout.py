#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP31_PATH = ROOT / "experiments" / "configs" / "p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
STEP35_PATH = ROOT / "experiments" / "configs" / "p28_step35_l3a_report_layer_decision_v1.json"
STEP42_PATH = ROOT / "experiments" / "configs" / "p28_step42_l4rb_report_layer_decision_v1.json"
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step43_current_ladder_closeout_with_l4rb_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step43-current-ladder-closeout-with-l4rb-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step43_current_ladder_closeout_with_l4rb.md"


def _rel(path: Path) -> str:
    return str(path.relative_to(ROOT))


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def build_summary() -> dict[str, Any]:
    step31 = _load_json(STEP31_PATH)
    step35 = _load_json(STEP35_PATH)
    step42 = _load_json(STEP42_PATH)

    working_layers = [
        {
            "layer": "L0",
            "status": "reportable",
            "diagnostic": "flux-gradient geometry-use, tension, and persistence under runtime envelope",
            "claim_scope": "diagnostic geometry-use only",
            "source_step": "Steps 7-8",
        },
        {
            "layer": "L1d",
            "status": "reportable",
            "diagnostic": "structure-tensor direction-channel proxy",
            "claim_scope": "direction-channel proxy, not Hessian curvature",
            "source_step": "Steps 13-16",
        },
        {
            "layer": "L1r",
            "status": "optional_reportable_selected_region",
            "diagnostic": "geometry-qualified, active-null-replicated true Hessian-direction alignment",
            "claim_scope": "selected-region direction only",
            "source_step": "Steps 21-28",
        },
        {
            "layer": "L3a",
            "status": "optional_reportable_targeted_region",
            "diagnostic": "targeted curvature-update correlation in cell-4/E1 stratum",
            "claim_scope": step35["formalized_layer"]["claim_scope"],
            "source_step": "Steps 32-35",
        },
        {
            "layer": "L4rb",
            "status": "optional_reportable_selected_region",
            "diagnostic": "selected-region readback-term tensor-direction contrast",
            "claim_scope": step42["formalized_layer"]["claim_scope"],
            "source_step": "Steps 36-42",
        },
    ]
    exploratory_or_blocked_layers = [
        {
            "layer": "L2-neutral",
            "status": "exploratory_stable_but_non_discriminating",
            "reason": "neutral Hessian classes are stable in L1r regions but mostly shared with active nulls",
        },
        {
            "layer": "L2-indefinite-refined",
            "status": "exploratory_partial_signal",
            "reason": "within-indefinite refinement shows partial signal, strongest in pressure-baffle, but is not reportable",
        },
        {
            "layer": "L2-semantic",
            "status": "blocked",
            "reason": "basin/ridge/saddle semantic classing remains blocked",
        },
        {
            "layer": "L3b",
            "status": "blocked",
            "reason": "reinforcement/erosion/no-change classes remain mixed and unpromoted",
        },
        {
            "layer": "broad_L4_induced_geometry",
            "status": "blocked",
            "reason": "full induced-geometry alignment is not emitted; Step 42 formalizes only selected-region rb_term direction",
        },
        {
            "layer": "post_g_postblend_alignment",
            "status": "blocked",
            "reason": "post_g_postblend was null-competitive in Step 40 and is not equivalent to post_K_raw::rb_term",
        },
    ]
    checks = {
        "step31_static_directional_ladder_closed": step31["verdict"]["status"] == "flux_curvature_classification_ladder_closed_current_state",
        "step35_targeted_l3a_formalized": step35["verdict"]["status"] == "L3a_targeted_update_correlation_report_layer_formalized",
        "step42_l4rb_formalized": step42["verdict"]["status"] == "L4rb_readback_term_direction_selected_region_formalized",
        "broad_L4_kept_blocked": step42["not_formalized"]["L4_induced_geometry"] == "kept_unavailable_broad_layer",
        "post_g_postblend_kept_blocked": step42["not_formalized"]["post_g_postblend"] == "blocked_null_competitive_in_step40",
    }
    step43_pass = all(checks.values())
    return {
        "schema_id": "p28_step43_current_ladder_closeout_with_l4rb_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_43",
        "generated_at_utc": _now(),
        "purpose": "Freeze the current P28 flux-curvature diagnostic ladder after L4rb formalization.",
        "source_refs": {
            "step31_ladder_closeout": _rel(STEP31_PATH),
            "step35_l3a_report_layer": _rel(STEP35_PATH),
            "step42_l4rb_report_layer": _rel(STEP42_PATH),
        },
        "working_diagnostic_layers": working_layers,
        "exploratory_or_blocked_layers": exploratory_or_blocked_layers,
        "current_ladder_sentence": (
            "P28 supports selected-region flux-curvature/operator-direction readback across L0, L1d, L1r, targeted L3a, "
            "and L4rb, while broad L2 semantic curvature classes and full induced-geometry L4 remain blocked."
        ),
        "claim_boundary": {
            "paper_status": "diagnostic_classification_ladder_current_state",
            "not_claimed": [
                "subjective experience",
                "agency",
                "semantic transfer",
                "formal spark",
                "formal collapse",
                "global true L1",
                "semantic L2 curvature classes",
                "general L3 reinforcement/erosion/no-change",
                "broad L4 induced-geometry alignment",
                "post_g_postblend alignment",
                "PyGRC-equivalent event semantics",
            ],
        },
        "checks": checks,
        "deferred_followups": [
            {
                "followup": "L2 narrowing pass",
                "status": "deferred",
                "scope": "return to L2 using the cell_4_stable_withtransit/E1 narrowing strategy; no semantic curvature names unless separately gated",
            },
            {
                "followup": "higher-cadence L3a/L3b telemetry",
                "status": "deferred",
                "scope": "use Step-35 target scope; do not widen L3a/L3b language",
            },
            {
                "followup": "broader L4 validation",
                "status": "deferred",
                "scope": "requires active-region/tensor-shuffle/cross-stage controls before any broadening beyond L4rb",
            },
        ],
        "verdict": {
            "status": "P28_current_flux_curvature_diagnostic_ladder_closed_with_L4rb"
            if step43_pass
            else "P28_current_ladder_closeout_blocked",
            "step43_pass": step43_pass,
            "summary": (
                "Step 43 freezes the current P28 ladder: L0, L1d, L1r, targeted L3a, and L4rb are working diagnostic layers; "
                "L2, L3b, broad L4, post_g_postblend, and all semantic/experience claims remain blocked or deferred."
                if step43_pass
                else "Step 43 closeout is blocked; inspect checks."
            ),
        },
        "next_step_decision": {
            "recommended_step": "P28 closeout/retrospective update or deferred L2/L3/L4 followup selection",
            "guard": "Do not expand the ladder until the current closeout is reflected in the paper narrative.",
        },
    }


def render_markdown(summary: dict[str, Any]) -> str:
    lines = [
        "# P28 Step 43 - Current Ladder Closeout With L4rb",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["current_ladder_sentence"],
        "",
        "## Working Layers",
        "",
    ]
    for layer in summary["working_diagnostic_layers"]:
        lines.append(f"- `{layer['layer']}`: `{layer['status']}` - {layer['diagnostic']}")
    lines.extend(["", "## Exploratory Or Blocked", ""])
    for layer in summary["exploratory_or_blocked_layers"]:
        lines.append(f"- `{layer['layer']}`: `{layer['status']}` - {layer['reason']}")
    lines.extend(["", "## Deferred Followups", ""])
    for item in summary["deferred_followups"]:
        lines.append(f"- `{item['followup']}`: `{item['status']}` - {item['scope']}")
    return "\n".join(lines) + "\n"


def main() -> None:
    summary = build_summary()
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    MARKDOWN_PATH.write_text(render_markdown(summary), encoding="utf-8")
    print(SUMMARY_PATH)
    print(MARKDOWN_PATH)


if __name__ == "__main__":
    main()
