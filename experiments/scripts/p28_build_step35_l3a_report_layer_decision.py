#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SUMMARY_PATH = ROOT / "experiments" / "configs" / "p28_step35_l3a_report_layer_decision_v1.json"
OUTPUT_DIR = ROOT / "outputs" / "p28" / "step35-l3a-report-layer-decision-v1"
MARKDOWN_PATH = OUTPUT_DIR / "p28_step35_l3a_report_layer_decision.md"


def _artifact_ref(path: str) -> str:
    artifact = ROOT / path
    if not artifact.exists():
        raise FileNotFoundError(path)
    return path


def build_summary() -> dict:
    return {
        "schema_id": "p28_step35_l3a_report_layer_decision_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_28",
        "step_id": "step_35",
        "generated_at_utc": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "purpose": "Formalize the Step-34 targeted L3a update-correlation result as an optional narrow report layer.",
        "source_refs": {
            "step31_ladder_closeout": _artifact_ref(
                "experiments/configs/p28_step31_flux_curvature_classification_ladder_closeout_summary_v1.json"
            ),
            "step33_l3a_replication": _artifact_ref(
                "experiments/configs/p28_step33_l3a_update_correlation_replication_summary_v1.json"
            ),
            "step34_targeted_l3a_confirmation": _artifact_ref(
                "experiments/configs/p28_step34_targeted_l3a_stratum_confirmation_summary_v1.json"
            ),
            "report_schema": _artifact_ref("experiments/schemas/p28/p28_flux_curvature_experience_report_schema_v1.json"),
            "report_validator": _artifact_ref("experiments/scripts/p28_flux_curvature_experience_report_contract.py"),
        },
        "verdict": {
            "status": "L3a_targeted_update_correlation_report_layer_formalized",
            "summary": (
                "The optional L3a_targeted_update_correlation_cell4_E1 layer is formalized for the predeclared "
                "cell-4/E1 stratum only. General L3a and L3b remain blocked."
            ),
        },
        "formalized_layer": {
            "layer_key": "L3a_targeted_update_correlation_cell4_E1",
            "status": "optional_reportable_targeted_region",
            "source_family": "p26h_stage_b_envelope_replicate::cell_4_stable_withtransit",
            "envelope": "E1_p21e_dt_drop_adaptive_homeostat_i3",
            "accepted_scalars": [
                "direction_stability",
                "hessian_frobenius",
                "max_abs_eigenvalue",
            ],
            "update_windows": [1, 2, 3],
            "claim_scope": "targeted_update_correlation_cell4_E1_only",
        },
        "required_region_fields": [
            "l3a_emission_status",
            "l3a_step34_confirmation_ref",
            "l3a_target_source_family",
            "l3a_target_envelope",
            "l3a_target_region_id",
            "l3a_accepted_scalars",
            "l3a_update_windows",
            "l3a_correlation_count",
            "l3a_correlation_win_count",
            "l3a_mean_corr_delta",
            "l3a_real_corr_mean",
            "l3a_active_null_corr_mean",
            "l3a_claim_scope",
        ],
        "blocked_claims": [
            "general_l3a_from_targeted_l3a",
            "l3b_reinforcement_erosion_no_change_from_l3a",
            "subjective_experience",
            "agency",
            "formal_spark",
            "formal_collapse",
            "semantic_transfer",
            "pygrc_equivalent_event_semantics",
            "L2_semantic_basin_ridge_saddle_classes",
        ],
        "next_step_decision": {
            "recommended_step": "Step 36 - L4 Operator-Provenance Feasibility Inventory",
            "reason": (
                "Step 35 locks the current targeted L3a result. Higher-cadence L3a/L3b telemetry is deferred; "
                "the next step inventories whether L4 has sufficient operator/induced-geometry provenance."
            ),
        },
    }


def render_markdown(summary: dict) -> str:
    layer = summary["formalized_layer"]
    lines = [
        "# P28 Step 35 - L3a Report-Layer Decision",
        "",
        f"Verdict: `{summary['verdict']['status']}`",
        "",
        summary["verdict"]["summary"],
        "",
        "## Formalized Layer",
        "",
        f"- Layer key: `{layer['layer_key']}`",
        f"- Status: `{layer['status']}`",
        f"- Source family: `{layer['source_family']}`",
        f"- Envelope: `{layer['envelope']}`",
        f"- Claim scope: `{layer['claim_scope']}`",
        "",
        "## Accepted Scalars",
        "",
    ]
    lines.extend(f"- `{item}`" for item in layer["accepted_scalars"])
    lines.extend(["", "## Blocked Claims", ""])
    lines.extend(f"- `{item}`" for item in summary["blocked_claims"])
    lines.extend(
        [
            "",
            "## Next Step",
            "",
            f"Recommended: `{summary['next_step_decision']['recommended_step']}`",
            "",
            summary["next_step_decision"]["reason"],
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
