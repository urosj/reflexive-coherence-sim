#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[2]
STEP8 = ROOT / "outputs/p30/step8-unperturbed-survivability-v1/p30_step8_unperturbed_survivability.json"
STEP9 = ROOT / "outputs/p30/step9-null-comparability-audit-v1/p30_step9_null_comparability_audit.json"
STEP10 = ROOT / "outputs/p30/step10-envelope-ecology-comparison-v1/p30_step10_envelope_ecology_comparison.json"
PYGRC = ROOT / "outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.json"
OUT_DIR = ROOT / "outputs/p30/step11-landscape-survivability-scorecard-v1"
SUMMARY_JSON = OUT_DIR / "p30_step11_landscape_survivability_scorecard.json"
SUMMARY_MD = OUT_DIR / "p30_step11_landscape_survivability_scorecard.md"
SUMMARY_CONFIG = ROOT / "experiments/configs/p30_step11_landscape_survivability_scorecard_v1.json"


def _load_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return payload


def _fmt(value: Any, digits: int = 4) -> str:
    if isinstance(value, (int, float)):
        return f"{float(value):.{digits}f}"
    return "null"


def _candidate_selected_baffle(step8: dict[str, Any], step10: dict[str, Any]) -> dict[str, Any]:
    selected8 = step8["selected_baffle_robustness_candidate"]
    selected10 = step10["setting_summaries"]["good_middle_bg0p25_ratio0p10"]
    return {
        "candidate_id": "selected_baffle_bg0p25_ratio0p10",
        "candidate_class": "selected-shape robustness candidate",
        "candidate_status": "suitable",
        "suitable_scope": [
            "same-shape unperturbed support-survivability anchor",
            "first P30 design-rule calibration substrate",
        ],
        "not_suitable_scope": [
            "P29 aftereffect or local-specificity claims without new local-null-comparable controls",
            "global landscape-quality ranking",
        ],
        "evidence_refs": [
            str(STEP8.relative_to(ROOT)),
            str(STEP10.relative_to(ROOT)),
        ],
        "metrics": {
            "rows_step8": selected8["n"],
            "rows_step10_matched": selected10["n"],
            "mean_target_retention_step8": selected8["mean_target_retention"],
            "mean_final_contrast_step10": selected10["overall"]["mean_final_contrast"],
            "positive_final_contrast_count_step10": selected10["overall"]["n"],
            "survivable_count_step10": selected10["overall"]["survivability_status_counts"].get("survivable", 0),
            "migrating_count_step10": selected10["overall"]["survivability_status_counts"].get("migrating", 0),
        },
        "dimensions": {
            "support_retention": "strong_positive_across_tested_envelopes",
            "support_localization": "mixed_retained_scaffold_and_migrating_lane",
            "migration_stability": "lane_sensitive_migration_present",
            "null_comparability": "not_yet_p29_ready_local_specificity_blocked_in_pressure_branch",
            "envelope_stability": "positive_but_lane_class_envelope_conditioned",
            "mask_authority": "source_defined_selected_baffle_mask",
            "artifact_resolution": "512x512_step1h_available",
            "cadence_sufficiency": "600_step_unperturbed_screen_available",
            "operating_regime_calibration": "calibrated_selected_shape_prior",
            "lane_class_stability": "mixed_survivable_and_migrating",
            "envelope_conditioned_viability": "viable_as_anchor_with_envelope_declared",
        },
        "decision": (
            "Use as the current first-choice same-shape robustness anchor, "
            "but require local/null comparability and envelope declaration before P29 use."
        ),
    }


def _candidate_high_background(step8: dict[str, Any], step10: dict[str, Any]) -> dict[str, Any]:
    high8 = step8["high_background_comparator"]
    high10 = step10["setting_summaries"]["suppression_bg0p45_ratio0p10"]
    return {
        "candidate_id": "high_background_bg0p45_ratio0p10",
        "candidate_class": "envelope-conditioned candidate",
        "candidate_status": "suitable",
        "suitable_scope": [
            "adaptive-i3 depletion/suppression comparator under E1/E2",
            "fixed or slow-adaptive viability contrast under E0/E3/E4",
        ],
        "not_suitable_scope": [
            "universal suppression control",
            "global high-background design rule",
        ],
        "evidence_refs": [
            str(STEP8.relative_to(ROOT)),
            str(STEP10.relative_to(ROOT)),
        ],
        "metrics": {
            "rows_step8": high8["n"],
            "rows_step10_matched": high10["n"],
            "depleted_count_step10": sum(
                env["survivability_status_counts"].get("depleted", 0)
                for env in high10["by_envelope"].values()
            ),
            "survivable_count_step10": sum(
                env["survivability_status_counts"].get("survivable", 0)
                for env in high10["by_envelope"].values()
            ),
            "migrating_count_step10": sum(
                env["survivability_status_counts"].get("migrating", 0)
                for env in high10["by_envelope"].values()
            ),
            "mean_target_retention_step8": high8["mean_target_retention"],
            "mean_final_contrast_step8": high8["mean_final_contrast"],
        },
        "dimensions": {
            "support_retention": "envelope_split_strong_under_fixed_suppressed_under_adaptive_i3",
            "support_localization": "adaptive_i3_depletion_fixed_slow_viable_or_migrating",
            "migration_stability": "envelope_sensitive",
            "null_comparability": "not_established_as_universal_control",
            "envelope_stability": "not_stable_high_background_effect_is_envelope_conditioned",
            "mask_authority": "source_defined_selected_baffle_mask",
            "artifact_resolution": "512x512_step1h_available",
            "cadence_sufficiency": "600_step_unperturbed_screen_available",
            "operating_regime_calibration": "calibrated_as_comparator_only",
            "lane_class_stability": "depleted_in_E1_E2_viable_or_migrating_in_E0_E3_E4",
            "envelope_conditioned_viability": "must_be_declared_per_envelope",
        },
        "decision": (
            "Use only as an envelope-conditioned comparator. It is not a general high-background rule."
        ),
    }


def _candidate_pressure_branch(step9: dict[str, Any]) -> dict[str, Any]:
    aggregate = step9["aggregate"]
    return {
        "candidate_id": "current_p29_pressure_branch",
        "candidate_class": "calibration-required candidate",
        "candidate_status": "unsuitable",
        "suitable_scope": [
            "diagnostic example of active-null-positive but local-null-blocked pressure response",
        ],
        "not_suitable_scope": [
            "P29 local-specificity claim",
            "P29 readiness claim",
            "retained scaffold survivability claim",
        ],
        "evidence_refs": [str(STEP9.relative_to(ROOT))],
        "metrics": {
            "comparison_rows": aggregate["row_count"],
            "local_null_stronger_than_target_count": aggregate["local_null_stronger_than_target_count"],
            "active_null_comparable_count": aggregate["active_null_comparable_count"],
            "same_support_regime_count": aggregate["support_regime_relation_counts"].get("same_support_regime", 0),
            "different_support_regime_count": aggregate["support_regime_relation_counts"].get("different_support_regime", 0),
            "support_regime_unresolved_count": aggregate["support_regime_relation_counts"].get("support_regime_unresolved", 0),
        },
        "dimensions": {
            "support_retention": "response_positive_context_only",
            "support_localization": "local_specificity_blocked",
            "migration_stability": "unresolved_due_local_null_competition",
            "null_comparability": "active_null_context_preserved_local_null_blocked",
            "envelope_stability": "not_promoted",
            "mask_authority": "mixed_authored_evolved_and_null_masks",
            "artifact_resolution": "retrospective_p29_artifacts_available",
            "cadence_sufficiency": "sufficient_for_diagnostic_audit_not_for_p29_promotion",
            "operating_regime_calibration": "requires_redesign_or_comparable_local_nulls",
            "lane_class_stability": "support_regime_mixed_or_unresolved",
            "envelope_conditioned_viability": "not_ready",
        },
        "decision": (
            "Do not use as a P29-ready substrate in current form. Use it as the warning case "
            "that active-null-positive evidence cannot override local-null blockers."
        ),
    }


def _candidate_pygrc_motif(motif: dict[str, Any]) -> dict[str, Any]:
    return {
        "candidate_id": motif["motif_id"],
        "candidate_class": "design-prior motif",
        "candidate_status": "requires_new_landscape_design",
        "suitable_scope": [
            "future PDE landscape construction hypothesis",
            "P30 Step-12 design-rule discussion",
        ],
        "not_suitable_scope": [
            "current PDE evidence",
            "P29 aftereffect substrate without PDE calibration",
        ],
        "evidence_refs": motif["source_artifacts"],
        "metrics": {
            "priority": motif["priority"],
            "source_artifacts_available": motif["source_artifacts_available"],
        },
        "dimensions": {
            "support_retention": "unresolved_requires_pde_run",
            "support_localization": "unresolved_requires_pde_run",
            "migration_stability": "unresolved_requires_pde_run",
            "null_comparability": "unresolved_requires_pde_run",
            "envelope_stability": "unresolved_requires_pde_run",
            "mask_authority": "pygrc_design_prior_not_pde_mask_evidence",
            "artifact_resolution": "no_pde_survivability_artifact",
            "cadence_sufficiency": "no_pde_survivability_artifact",
            "operating_regime_calibration": "required_before_use",
            "lane_class_stability": "unresolved_requires_lane_audit",
            "envelope_conditioned_viability": "unresolved_requires_envelope_panel",
        },
        "decision": (
            "Keep as design prior only. It needs PDE translation, operating-regime calibration, "
            "lane audit, null comparability, and envelope check before P29 use."
        ),
    }


def build_summary() -> dict[str, Any]:
    step8 = _load_json(STEP8)
    step9 = _load_json(STEP9)
    step10 = _load_json(STEP10)
    pygrc = _load_json(PYGRC)

    candidates = [
        _candidate_selected_baffle(step8, step10),
        _candidate_high_background(step8, step10),
        _candidate_pressure_branch(step9),
    ]
    candidates.extend(_candidate_pygrc_motif(motif) for motif in pygrc["motifs"])

    return {
        "schema_name": "P30Step11LandscapeSurvivabilityScorecard",
        "schema_version": "1.0.0",
        "generated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "verdict": "landscape_survivability_scorecard_emitted_no_global_rank",
        "source_refs": [
            str(STEP8.relative_to(ROOT)),
            str(STEP9.relative_to(ROOT)),
            str(STEP10.relative_to(ROOT)),
            str(PYGRC.relative_to(ROOT)),
        ],
        "scorecard_policy": {
            "global_landscape_quality_score_emitted": False,
            "score_dimensions_are_categorical": True,
            "candidate_status_values": [
                "suitable",
                "unsuitable",
                "unresolved",
                "requires_new_telemetry",
                "requires_new_landscape_design",
            ],
            "required_dimension_keys": [
                "support_retention",
                "support_localization",
                "migration_stability",
                "null_comparability",
                "envelope_stability",
                "mask_authority",
                "artifact_resolution",
                "cadence_sufficiency",
                "operating_regime_calibration",
                "lane_class_stability",
                "envelope_conditioned_viability",
            ],
        },
        "candidates": candidates,
        "decision": {
            "best_current_calibration_anchor": "selected_baffle_bg0p25_ratio0p10",
            "best_current_comparator": "high_background_bg0p45_ratio0p10_under_declared_envelope_only",
            "current_pressure_branch": "not_p29_ready_local_specificity_blocked",
            "best_new_design_prior": "reservoir_buffered_basin",
            "step12_handoff_need": (
                "Turn this scorecard into design rules and decide whether to build new reservoir/buffered PDE landscapes."
            ),
        },
        "claim_boundary": {
            "no_learning_claim": True,
            "no_aftereffect_claim": True,
            "no_p29_readiness_claim": True,
            "no_global_landscape_quality_scalar": True,
            "pygrc_motifs_are_design_priors_only": True,
        },
    }


def write_markdown(summary: dict[str, Any]) -> None:
    lines = [
        "# P30 Step 11 - Landscape Survivability Scorecard",
        "",
        f"Date: {summary['generated_at_utc'][:10]}",
        "",
        "## Verdict",
        "",
        "```text",
        summary["verdict"],
        "```",
        "",
        "## Policy",
        "",
        "```text",
        "No global landscape-quality scalar is emitted.",
        "Candidates are scored by categorical dimensions and scoped suitability.",
        "```",
        "",
        "## Candidates",
        "",
        "| candidate | status | class | support | null comparability | envelope | decision |",
        "|---|---|---|---|---|---|---|",
    ]
    for candidate in summary["candidates"]:
        dims = candidate["dimensions"]
        lines.append(
            f"| {candidate['candidate_id']} | {candidate['candidate_status']} | "
            f"{candidate['candidate_class']} | {dims['support_retention']} | "
            f"{dims['null_comparability']} | {dims['envelope_stability']} | "
            f"{candidate['decision']} |"
        )

    lines.extend(
        [
            "",
            "## Current Decision",
            "",
            "```text",
            f"best_current_calibration_anchor: {summary['decision']['best_current_calibration_anchor']}",
            f"best_current_comparator: {summary['decision']['best_current_comparator']}",
            f"current_pressure_branch: {summary['decision']['current_pressure_branch']}",
            f"best_new_design_prior: {summary['decision']['best_new_design_prior']}",
            "```",
            "",
            "## Boundary",
            "",
            "```text",
            "The scorecard is a design-readiness classifier, not a proof of learning or aftereffect.",
            "Selected baffle bg=0.25 ratio=0.10 is suitable only as a current calibration anchor.",
            "High background bg=0.45 ratio=0.10 is suitable only as an envelope-conditioned comparator.",
            "Current pressure branch remains P29-not-ready because local specificity is blocked.",
            "PyGRC motifs remain design priors until PDE survivability artifacts exist.",
            "```",
        ]
    )
    SUMMARY_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    summary = build_summary()
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    SUMMARY_CONFIG.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_CONFIG.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    write_markdown(summary)
    print(SUMMARY_MD)
    print(SUMMARY_JSON)
    print(SUMMARY_CONFIG)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
