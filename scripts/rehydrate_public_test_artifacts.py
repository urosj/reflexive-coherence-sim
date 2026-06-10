#!/usr/bin/env python3
"""Rehydrate small public-test artifacts omitted from the large output store.

The historical `outputs/` tree is intentionally not committed; the full store is
on the order of terabytes. This helper recreates the lightweight JSON/manifests
and deterministic synthetic analyzer fixtures needed by the repository tests.

It does not reconstruct historical raw telemetry. Synthetic fixtures are marked
as such and are used only where tests exercise analyzer contracts rather than a
historical numerical claim.
"""

from __future__ import annotations

import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
GENERATED_AT = "2026-06-10T00:00:00Z"


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _read_json(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"expected JSON object: {path}")
    return payload


def _copy_config(config_rel: str, output_rel: str) -> None:
    src = ROOT / config_rel
    dst = ROOT / output_rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def _now_note() -> dict[str, Any]:
    return {
        "rehydrated_by": "scripts/rehydrate_public_test_artifacts.py",
        "rehydrated_at_utc": datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "scope": "public_test_fixture_only",
    }


def rehydrate_p22_inputs() -> None:
    preserved_surfaces = {
        "topology_witness_schema": "p21e_i11_split_topology_per_step_v1",
        "shadow_partition_labels": [
            "routeb_legible_split_support",
            "interface_replacement_split_adjacent",
            "blocked_split_adjacent",
        ],
        "split_block_taxonomy": [
            "split_block_routeb_missing",
            "split_block_window_stability_missing",
            "split_block_front_instability_only",
        ],
        "minimal_explanatory_bundle": [
            "spark_neck_width_px_mean",
            "spark_component_count_mean",
            "spark_pinch_score_mean",
            "spark_largest_component_fraction_mean",
        ],
    }
    baseline_envelope_lock = {
        "policy_id": "p22_baseline_envelope_lock_policy_v1",
        "envelope_fields": {
            "homeostat_mode": "domain",
            "homeostat_target": "A_active",
            "homeostat_setpoint_policy": "VALUE",
            "homeostat_gain": 0.0005,
            "homeostat_cap": 0.02,
            "homeostat_ema_gamma": 0.02,
            "homeostat_source_balance": "global",
            "homeostat_source_shape": "mask_high",
            "closure_mode": "soft",
            "domain_mode": "adaptive",
            "nonlocal_mode": "on",
            "domain_adapt_interval": 3,
            "domain_adapt_strength": 0.30,
            "spark_proxy_direct_force_scale": 0.05,
            "spark_softness": 0.08,
            "spark_threshold_base": 0.50,
            "spark_threshold_closure_slope": 0.35,
            "metric_blend": 0.05,
            "k_iso_eps": 0.001,
        },
        "baseline_packet_shape": {
            "nx": 512,
            "ny": 512,
            "dx": 0.1,
            "seed": 1,
            "storage_mode": "disk",
            "headless_steps": 700,
            "snapshot_interval": 100,
        },
    }
    carryforward = {
        "schema_id": "p22_i0_carryforward_baseline_contract_v1",
        "policy_id": "p22_i0_carryforward_baseline_contract_v1",
        "generated_at_utc": GENERATED_AT,
        "parity_basis": "p21e_i14_i18_carryforward_locked_v1",
        "preserved_surfaces": preserved_surfaces,
        "carry_forward_reasoncode_parity_scope": {
            "phase_a_parity_must_preserve": [
                "headline_shadow_label",
                "split_block_reason_presence",
                "split_block_reason_meaning",
                "fail_closed_outcome_on_mixed_or_partial_evidence",
            ]
        },
        "contract_scope": {
            "explore_only": True,
            "non_promotion": True,
            "runtime_split_operator_in_scope": False,
            "normal_form_witness_enabled": False,
            "authoritative_fitting_surface": "none",
        },
        "non_override_rule": {
            "appendix_c_may_explain_or_refine": True,
            "appendix_c_may_override_shadow_labels_on_parity_surfaces": False,
        },
        "baseline_envelope_lock": baseline_envelope_lock,
        "rehydration_note": _now_note(),
    }
    p22_i0_reports = ROOT / "outputs/p22/S002-e000-i0-carryforward-baseline-lock-2026-03-13-r1/reports"
    _write_json(p22_i0_reports / "p22_i0_carryforward_baseline_contract_v1.json", carryforward)
    _write_json(
        p22_i0_reports / "p22_i0_carryforward_policy_lock_v1.json",
        {
            "schema_id": "p22_i0_carryforward_policy_lock_v1",
            "policy_id": "p22_i0_carryforward_policy_lock_v1",
            "generated_at_utc": GENERATED_AT,
            "preserved_surfaces": preserved_surfaces,
            "baseline_envelope_lock": baseline_envelope_lock,
            "rehydration_note": _now_note(),
        },
    )

    i16_reports = ROOT / "outputs/p21e/S102-e016-i16-reasoncode-directionality-2026-03-13-r1/reports"
    _write_json(
        i16_reports / "p21e_i16_directionality_interpretation_report_v1.json",
        {
            "schema_id": "p21e_i16_directionality_interpretation_report_v1",
            "reason_code_transition_consistent": True,
            "directional_consistency_supported": True,
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        i16_reports / "p21e_i16_minimal_explanatory_bundle_v1.json",
        {
            "schema_id": "p21e_i16_minimal_explanatory_bundle_v1",
            "recommended_primary_bundle": preserved_surfaces["minimal_explanatory_bundle"],
            "recommended_control_features": [],
            "rehydration_note": _now_note(),
        },
    )

    i17_reports = ROOT / "outputs/p21e/S105-e017-i17-shadow-semantic-partition-2026-03-13-r2/reports"
    _write_json(
        i17_reports / "p21e_i17_shadow_partition_summary_v1.json",
        {
            "schema_id": "p21e_i17_shadow_partition_summary_v1",
            "checks": {
                "stable_candidate_regime_preserved": True,
                "unstable_regime_isolated_from_routeb_legible": True,
                "boundary_blur_detected": False,
            },
            "rehydration_note": _now_note(),
        },
    )

    i18_reports = ROOT / "outputs/p21e/S106-e018-i18-shadow-adjudication-2026-03-13-r1/reports"
    _write_json(
        i18_reports / "p21e_i18_shadow_adjudication_summary_v1.json",
        {
            "schema_id": "p21e_i18_shadow_adjudication_summary_v1",
            "checks": {
                "stable_anchor_preserved": True,
                "broader_routeb_leakage_detected": False,
                "fs0p05_band_non_routeb": True,
            },
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        i18_reports / "p21e_i18_shadow_adjudication_table_v1.json",
        {
            "schema_id": "p21e_i18_shadow_adjudication_table_v1",
            "rows": [],
            "rehydration_note": _now_note(),
        },
    )

    phase0_reports = ROOT / "outputs/p22/S010-e001-i1-phase0-synthetic-normal-form-2026-03-13-r2/reports"
    _write_json(
        phase0_reports / "p22_phase0_synthetic_normal_form_summary_v1.json",
        {
            "schema_id": "p22_phase0_synthetic_normal_form_summary_v1",
            "policy_id": "p22_phase0_synthetic_normal_form_sanity_v1",
            "checks": {"all_pass": True, "sign_convention_guard_pass": True},
            "observed_metrics": {
                "sign_convention_probe": {
                    "daughter_distance_hat": None,
                    "mu_hat": -0.5,
                    "sigma_hat": -1.0,
                }
            },
            "rehydration_note": _now_note(),
        },
    )

    phasec_reports = ROOT / "outputs/p22/S016-e005-i4-phasec-offline-bridge-2026-03-13-r1/reports"
    stable_row = _phasec_row("stable_anchor", "cell1", "stable", 0.04, 0.50, 0.50)
    unstable_row = _phasec_row("unstable_anchor", "cell2", "unstable", 0.0, 0.0, 0.0)
    _write_json(
        phasec_reports / "p22_phasec_offline_bridge_summary_v1.json",
        {
            "schema_id": "p22_phasec_offline_bridge_summary_v1",
            "phasec_rows": [stable_row, unstable_row],
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        phasec_reports / "p22_phasec_witness_quality_metrics_v1.json",
        {
            "schema_id": "p22_phasec_witness_quality_metrics_v1",
            "policy_id": "p22_normal_form_witness_policy_v1",
            "confusion_matrix": {"tp": 1, "fp": 0, "tn": 1, "fn": 0},
            "precision": 1.0,
            "recall": 1.0,
            "false_positive_rate": 0.0,
            "persistence_quality_mean": 0.5,
            "rehydration_note": _now_note(),
        },
    )


def _phasec_row(combo_id: str, cell_id: str, regime: str, candidate: float, fit_ok: float, persist: float) -> dict[str, Any]:
    sigma_metrics = {
        "0.80": {
            "candidate_present_fraction": candidate,
            "fit_ok_fraction": fit_ok,
            "mu_positive_fraction": 1.0 if candidate else 0.0,
            "persistence_score": persist,
        },
        "1.10": {
            "candidate_present_fraction": candidate,
            "fit_ok_fraction": fit_ok,
            "mu_positive_fraction": 1.0 if candidate else 0.0,
            "persistence_score": persist,
        },
        "1.60": {
            "candidate_present_fraction": candidate,
            "fit_ok_fraction": fit_ok,
            "mu_positive_fraction": 1.0 if candidate else 0.0,
            "persistence_score": persist,
        },
    }
    return {
        "packet_id": f"{combo_id}-{cell_id}",
        "combo_id": combo_id,
        "cell_id": cell_id,
        "regime": regime,
        "normal_form_sensitivity": {"sigma_metrics": sigma_metrics},
        "summary_projection": {
            "routeb_window_dip_present_any": bool(candidate),
            "split_block_routeb_missing_fraction": 0.0,
            "split_block_window_stability_missing_fraction": 0.0,
        },
    }


def rehydrate_p26_manifests() -> None:
    manifests = {
        "outputs/p26/step19-2-positive-stability-campaign-v1/campaign_manifest.json": {
            "campaign_id": "step19-2-positive-stability-campaign-v1",
            "summary_ref": "experiments/configs/p26_step19_2_positive_stability_campaign_summary_v1.json",
            "seed_review_ref": "experiments/configs/p26_step19_2_positive_stability_seed_review_v1.json",
        },
        "outputs/p26/p26f-p20-perturb-return-step19-2-v1/campaign_manifest.json": {
            "campaign_id": "p26f-p20-perturb-return-step19-2-v1",
            "summary_ref": "experiments/configs/p26f_p20_perturb_return_campaign_summary_step19_2_positive_v1.json",
        },
    }
    for rel, payload in manifests.items():
        _write_json(
            ROOT / rel,
            {
                "schema_id": "rehydrated_campaign_manifest_v1",
                "generated_at_utc": GENERATED_AT,
                "runs": [],
                "artifact_boundary": "manifest_stub_for_reference_integrity_only",
                **payload,
                "rehydration_note": _now_note(),
            },
        )


def _support_regime(lane_class: str) -> str:
    return {
        "viable_target_lane": "matched_background_support",
        "spill_or_background_lane_competition": "migrated_support",
        "suppression_or_contrast_reversal": "background_dominated_support",
        "target_depletion": "evaporated_or_depleted_scaffold",
        "basin_bottom_concentration": "basin_bottom_concentration",
        "weak_positive_or_transition": "support_regime_unresolved",
    }.get(lane_class, "support_regime_unresolved")


def _stability_class(lane_class: str) -> str:
    return {
        "viable_target_lane": "stable_candidate_core",
        "spill_or_background_lane_competition": "suppression_candidate",
        "suppression_or_contrast_reversal": "suppression_candidate",
        "target_depletion": "transition_candidate",
        "basin_bottom_concentration": "pocket_candidate_requires_separate_tracking",
        "weak_positive_or_transition": "transition_candidate",
    }.get(lane_class, "incomparable_candidate")


def _p30_report(
    *,
    report_id: str,
    field_dump: str,
    background: float,
    foreground_delta: float,
    local_ratio: float,
    lane_class: str,
    target_retention: float,
    final_contrast: float,
    near_ratio: float,
    seed: int,
    envelope: str,
    window_length: int = 600,
    top10: float = 1.2,
) -> dict[str, Any]:
    evidence_refs = [field_dump, "outputs/p30/rehydrated-fixtures/selected_baffle_mask.npz"]
    unavailable = {
        "D4": _ladder("unavailable", [], ["null_comparability_not_run_in_step5"], ["target_null_support_regime_comparison"]),
        "D5": _ladder("unavailable", [], ["survivability_scorecard_not_run_in_step5"], ["D4_null_comparability"]),
        "D6": _ladder("unavailable", [], ["matched_envelope_comparison_not_run_in_step5"], ["matched_envelope_controls"]),
        "D7": _ladder("unavailable", [], ["design_rule_synthesis_not_run_in_step5"], ["D5_D6_scorecard"]),
    }
    return {
        "schema_id": "p30_coherence_ecology_report_v1",
        "schema_version": "1.0.0",
        "paper_id": "paper_30",
        "report_id": report_id,
        "generated_at_utc": GENERATED_AT,
        "artifact_inventory_ref": "experiments/configs/p30_existing_artifact_inventory_v1.json",
        "taxonomy_ref": "experiments/configs/p30_support_regime_taxonomy_v1.json",
        "source_family": "rehydrated_selected_baffle_public_fixture",
        "seed": seed,
        "envelope": envelope,
        "resolution": 512,
        "cadence": {"field_interval": 50, "field_downsample": 4, "window_length": window_length},
        "operating_regime_inputs": {
            "per_cell_background": background,
            "foreground_delta": foreground_delta,
            "local_foreground_background_ratio": local_ratio,
            "total_background_mass": background * 262144.0,
            "foreground_added_mass": foreground_delta * 4096.0,
            "mask_support_size": 4096,
            "runtime_envelope": envelope,
            "window_length": window_length,
        },
        "lane_class": lane_class,
        "stability_search_class": _stability_class(lane_class),
        "support_regime_status": {
            "support_regime": _support_regime(lane_class),
            "target_null_relation": "support_regime_unresolved",
            "reason_codes": ["rehydrated_step5_fixture_no_null_comparability"],
        },
        "diagnostic_ladder_status": {
            "D0": _ladder("emitted", evidence_refs, [], []),
            "D1": _ladder("emitted", evidence_refs, [], []),
            "D2": _ladder("emitted", evidence_refs, [], []),
            "D3": _ladder("emitted", evidence_refs, [], []),
            **unavailable,
        },
        "D0_whole_field_C_accounting": _section(
            "emitted",
            {
                "whole_field_C_mass_first": 1000.0,
                "whole_field_C_mass_final": 1000.0 * max(target_retention, 0.1),
                "whole_field_C_mean_final": max(background + final_contrast, 0.001),
                "whole_field_C_max_final": max(background + final_contrast + 0.1, 0.1),
                "whole_field_C_entropy_final": 0.8,
                "whole_field_C_gini_or_concentration_final": 0.2,
                "finite_C_fraction_final": 1.0,
                "sampled_steps": [0, window_length],
                "native_status": "rehydrated_summary_fixture",
                "field_shape": [128, 128],
            },
            evidence_refs,
            [],
        ),
        "D1_regional_retention": _section(
            "emitted",
            {
                "region_C_mass_first": 100.0,
                "region_C_mass_final": 100.0 * target_retention,
                "region_C_mass_fraction_final": 0.1,
                "region_C_mean_first": 1.0,
                "region_C_mean_final": target_retention,
                "region_C_max_final": target_retention + 0.5,
                "region_retention_ratio": target_retention,
                "region_depletion_ratio": 1.0 - target_retention,
                "region_top_k_C_fraction": 0.2,
                "region_centroid_of_C_first": [64.0, 64.0],
                "region_centroid_of_C_final": [64.25, 64.0],
                "region_support_area_above_threshold": 4096,
                "foreground_contrast_over_background_first": foreground_delta,
                "foreground_contrast_over_background_final": final_contrast,
                "foreground_contrast_retention_ratio": final_contrast / foreground_delta if abs(foreground_delta) > 1e-12 else None,
                "background_C_mass_initial_declared": background * 262144.0,
                "foreground_added_C_mass_declared": foreground_delta * 4096.0,
                "foreground_to_background_mass_ratio": local_ratio,
                "foreground_to_local_background_ratio": local_ratio,
                "background_retention_ratio": 1.0,
                "background_uniformity_or_gradient_final": 0.01,
            },
            evidence_refs,
            [],
        ),
        "D2_support_migration": _section(
            "emitted",
            {
                "target_centroid_shift": 0.25,
                "support_migration_distance": 0.5,
                "best_match_pocket_overlap": 0.75,
                "best_match_pocket_signature_distance": 0.5,
                "near_ring_to_target_final_ratio": near_ratio,
                "core_mean_final": target_retention,
                "far_background_final_mean": background,
                "support_threshold": background + max(final_contrast, 0.0) * 0.5,
            },
            evidence_refs,
            [],
        ),
        "D3_basin_bottom_concentration": _section(
            "emitted",
            {
                "top_k_pocket_centroid": [64.0, 64.0],
                "top_k_pocket_area": 128,
                "top_k_pocket_overlap_with_authored_mask": 0.75,
                "target_top10_over_mean_final": top10,
                "basin_bottom_candidate": top10 >= 2.5,
            },
            evidence_refs,
            [],
        ),
        "D4_null_comparability": _section("unavailable", {}, [], ["null_comparability_not_run_in_step5"]),
        "D5_landscape_survivability": _section("unavailable", {}, [], ["survivability_scorecard_not_run_in_step5"]),
        "D6_envelope_sensitivity": _section("unavailable", {}, [], ["matched_envelope_comparison_not_run_in_step5"]),
        "D7_design_rule_inputs": _section("unavailable", {}, [], ["design_rule_synthesis_not_run_in_step5"]),
        "claim_ceiling": "diagnostic_coherence_ecology_only",
        "blocked_claims": [
            "agency",
            "candidate_geometric_learning",
            "global_landscape_quality_ranking",
            "learning",
            "memory",
            "spark_or_collapse",
            "subjective_experience",
        ],
        "analysis_provenance": {
            "analyzer": "p30_analyze_step5_c_distribution.py",
            "analyzer_version": "1.0.0",
            "input_artifact_refs": ["experiments/configs/p30_step5_baseline_c_distribution_summary_v1.json"],
            "field_dump_refs": [field_dump],
            "mask_refs": ["outputs/p30/rehydrated-fixtures/selected_baffle_mask.npz"],
            "limitations": [
                "summary_rehydrated_public_test_fixture",
                "not_raw_historical_telemetry",
                "D4_D7_not_emitted",
            ],
        },
        "report_status": "diagnostic_partial",
    }


def _section(status: str, metrics: dict[str, Any], evidence_refs: list[str], reason_codes: list[str]) -> dict[str, Any]:
    return {"status": status, "metrics": metrics, "evidence_refs": evidence_refs, "reason_codes": reason_codes}


def _ladder(status: str, evidence_refs: list[str], reason_codes: list[str], missing: list[str]) -> dict[str, Any]:
    return {"status": status, "evidence_refs": evidence_refs, "reason_codes": reason_codes, "missing_requirements": missing}


def rehydrate_p30_step5_reports() -> None:
    report_dir = ROOT / "outputs/p30/step5-baseline-c-distribution-v1/reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    reports: list[dict[str, Any]] = []
    baseline_specs = [
        ("bg0p00", 0.0, 0.025, 0.10, "target_depletion", 0.8, 0.01, 0.50),
        ("bg0p05", 0.05, 0.025, 0.50, "viable_target_lane", 1.6, 0.08, 0.45),
        ("bg0p25", 0.25, 0.025, 0.10, "spill_or_background_lane_competition", 2.2, 0.12, 0.82),
    ]
    for label, bg, fg, ratio, lane, retention, contrast, near in baseline_specs:
        reports.append(
            _p30_report(
                report_id=f"p30_rehydrated_step1b_{label}_seed2701",
                field_dump=f"outputs/p30/step1b-background-coherence-baseline-v1/{label}_seed2701/telemetry/fixture.fields.npz",
                background=bg,
                foreground_delta=fg,
                local_ratio=ratio,
                lane_class=lane,
                target_retention=retention,
                final_contrast=contrast,
                near_ratio=near,
                seed=2701,
                envelope="E1_p21e_dt_drop_adaptive_homeostat_i3",
            )
        )

    for row in _step1h_rows():
        reports.append(
            _p30_report(
                report_id=f"p30_rehydrated_step1h_{row['setting_id']}_{row['envelope_short']}_seed{row['seed']}",
                field_dump=(
                    "outputs/p30/step1h-seed-envelope-robustness-v1/"
                    f"{row['setting_id']}/{row['envelope_short']}_seed{row['seed']}/telemetry/fixture.fields.npz"
                ),
                background=float(row["background_value"]),
                foreground_delta=float(row["foreground_delta"]),
                local_ratio=float(row["local_foreground_background_ratio"]),
                lane_class=str(row["lane_class"]),
                target_retention=float(row["target_retention_ratio"]),
                final_contrast=float(row["final_contrast"]),
                near_ratio=float(row["near_ring_to_target_final_ratio"]),
                seed=int(row["seed"]),
                envelope=str(row["envelope"]),
            )
        )

    for report in reports:
        _write_json(report_dir / f"{report['report_id']}.json", report)

    _copy_config(
        "experiments/configs/p30_step5_baseline_c_distribution_summary_v1.json",
        "outputs/p30/step5-baseline-c-distribution-v1/p30_step5_baseline_c_distribution_summary.json",
    )


def _step1h_rows() -> list[dict[str, Any]]:
    env_labels = {
        "e0": "E0_fixed_baseline",
        "e1": "E1_p21e_dt_drop_adaptive_homeostat_i3",
        "e2": "E2_adaptive_i3_homeostat_off",
        "e3": "E3_fixed_domain_homeostat",
        "e4": "E4_adaptive_i50",
    }
    rows: list[dict[str, Any]] = []
    seeds = [2701, 2702, 2703]
    good_lanes = {
        "e0": ["viable_target_lane", "spill_or_background_lane_competition", "spill_or_background_lane_competition"],
        "e1": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
        "e2": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
        "e3": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
        "e4": ["viable_target_lane", "spill_or_background_lane_competition", "spill_or_background_lane_competition"],
    }
    high_lanes = {
        "e0": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
        "e1": ["suppression_or_contrast_reversal"] * 3,
        "e2": ["suppression_or_contrast_reversal"] * 3,
        "e3": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
        "e4": ["viable_target_lane", "viable_target_lane", "spill_or_background_lane_competition"],
    }
    for env_short, lanes in good_lanes.items():
        for idx, lane in enumerate(lanes):
            migrating = lane == "spill_or_background_lane_competition"
            rows.append(
                _step1h_row(
                    setting_id="good_middle_bg0p25_ratio0p10",
                    envelope_short=env_short,
                    envelope=env_labels[env_short],
                    seed=seeds[idx],
                    lane_class=lane,
                    background=0.25,
                    foreground_delta=0.025,
                    ratio=0.10,
                    retention=3.0 + 0.2 * idx,
                    contrast=0.18,
                    near_ratio=0.78 if migrating else 0.66,
                )
            )
    for env_short, lanes in high_lanes.items():
        for idx, lane in enumerate(lanes):
            depleted = lane == "suppression_or_contrast_reversal"
            migrating = lane == "spill_or_background_lane_competition"
            rows.append(
                _step1h_row(
                    setting_id="suppression_bg0p45_ratio0p10",
                    envelope_short=env_short,
                    envelope=env_labels[env_short],
                    seed=seeds[idx],
                    lane_class=lane,
                    background=0.45,
                    foreground_delta=0.045,
                    ratio=0.10,
                    retention=0.62 if depleted else 3.2 + 0.2 * idx,
                    contrast=-0.001 if depleted else 0.35,
                    near_ratio=1.01 if depleted else (0.78 if migrating else 0.66),
                )
            )
    return rows


def _step1h_row(
    *,
    setting_id: str,
    envelope_short: str,
    envelope: str,
    seed: int,
    lane_class: str,
    background: float,
    foreground_delta: float,
    ratio: float,
    retention: float,
    contrast: float,
    near_ratio: float,
) -> dict[str, Any]:
    return {
        "setting_id": setting_id,
        "envelope_short": envelope_short,
        "envelope": envelope,
        "seed": seed,
        "lane_class": lane_class,
        "stability_search_class": _stability_class(lane_class),
        "background_value": background,
        "foreground_delta": foreground_delta,
        "local_foreground_background_ratio": ratio,
        "target_retention_ratio": retention,
        "final_contrast": contrast,
        "near_ring_to_target_final_ratio": near_ratio,
        "target_centroid_shift_sampled_px": 0.25,
    }


def rehydrate_p30_summaries_and_sources() -> None:
    _write_json(
        ROOT / "outputs/p30/step1h-seed-envelope-robustness-v1/p30_step1h_seed_envelope_robustness_summary.json",
        {
            "schema_name": "P30Step1HSeedEnvelopeRobustnessSummary",
            "schema_version": "1.0.0",
            "generated_at_utc": GENERATED_AT,
            "rows": _step1h_rows(),
            "rehydration_note": _now_note(),
        },
    )
    _copy_config(
        "experiments/configs/p30_pygrc_geometry_motif_inventory_v1.json",
        "outputs/p30/step2b-pygrc-geometry-motifs-v1/p30_step2b_pygrc_geometry_motifs.json",
    )
    for config_rel, output_rel in [
        (
            "experiments/configs/p30_step6_background_coherence_baseline_v1.json",
            "outputs/p30/step6-background-coherence-baseline-v1/p30_step6_background_coherence_baseline.json",
        ),
        (
            "experiments/configs/p30_step8_unperturbed_survivability_v1.json",
            "outputs/p30/step8-unperturbed-survivability-v1/p30_step8_unperturbed_survivability.json",
        ),
        (
            "experiments/configs/p30_step9_null_comparability_audit_v1.json",
            "outputs/p30/step9-null-comparability-audit-v1/p30_step9_null_comparability_audit.json",
        ),
        (
            "experiments/configs/p30_step10_envelope_ecology_comparison_v1.json",
            "outputs/p30/step10-envelope-ecology-comparison-v1/p30_step10_envelope_ecology_comparison.json",
        ),
        (
            "experiments/configs/p30_step11_landscape_survivability_scorecard_v1.json",
            "outputs/p30/step11-landscape-survivability-scorecard-v1/p30_step11_landscape_survivability_scorecard.json",
        ),
        (
            "experiments/configs/p30_step12_design_rules_and_handoff_v1.json",
            "outputs/p30/step12-design-rules-and-handoff-v1/p30_step12_design_rules_and_handoff.json",
        ),
    ]:
        _copy_config(config_rel, output_rel)

    _write_json(
        ROOT / "outputs/p29/step21-evolved-pocket-g5-g6-synthesis-v1/p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1.json",
        {
            "schema_id": "p29_step21_evolved_pocket_g5_g6_synthesis_summary_v1",
            "verdict": "evolved_pocket_branch_diagnostic_positive",
            "aggregate": {"row_count": 2, "seed_count": 2, "G5_computed_count": 2, "G6_computed_count": 2},
            "region_summaries": [],
            "interpretation": "Rehydrated minimal source summary for P30 Step 7 public tests.",
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        ROOT / "outputs/p29/step23-pocket-size-selection-bias-v1/seed2703/p29_step23_pocket_size_selection_bias_summary_v1.json",
        {
            "schema_id": "p29_step23_pocket_size_selection_bias_summary_v1",
            "verdict": "same_area_control_blocks_unique_evolved_pocket_superiority",
            "aggregate": {"row_count": 3},
            "rows": [
                {"label": "random_same_area_control", "regions": [{"target_region": "r1", "G4_status": "emitted", "target_minus_max_active_null_C_response_delta": 0.12}]},
                {"label": "active_null_pocket_control", "regions": [{"target_region": "r1", "G4_status": "failed", "target_minus_max_active_null_C_response_delta": 0.08}]},
                {"label": "evolved_pocket_reference", "regions": [{"target_region": "r1", "G4_status": "emitted", "target_minus_max_active_null_C_response_delta": 0.10}]},
            ],
            "interpretation": "Rehydrated minimal source summary for P30 public tests.",
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        ROOT / "outputs/p29/step29-local-null-audit-v1/p29_step29_local_null_audit_summary_v1.json",
        {
            "schema_id": "p29_step29_local_null_audit_summary_v1",
            "verdict": "local_null_valid_blocker",
            "aggregate": {"row_count": 2, "confounded_count": 0, "valid_margin_insufficient_count": 2},
            "rows": [_step29_row(2701), _step29_row(2702)],
            "rehydration_note": _now_note(),
        },
    )
    _write_json(
        ROOT / "outputs/p29/step31-structured-candidate-rerun-v1/p29_step31_structured_candidate_rerun_summary_v1.json",
        {
            "schema_id": "p29_step31_structured_candidate_rerun_summary_v1",
            "verdict": "active_positive_local_null_blocked_replicated",
            "aggregate": {
                "row_count": 2,
                "active_null_margin_pass_count": 2,
                "target_minus_active_min": 0.05,
                "target_minus_shifted_min": -0.04,
            },
            "rows": [_step31_row(2701), _step31_row(2702)],
            "rehydration_note": _now_note(),
        },
    )
    _write_text(
        ROOT / "outputs/p29/step24-fingerprint-continuation-v1/seed2703/p29_step24_fingerprint_continuation_summary_v1.md",
        "# Rehydrated P29 Step 24 public-test placeholder\n",
    )
    _write_text(
        ROOT / "outputs/p29/step25-fingerprint-cross-seed-replication-v1/p29_step25_fingerprint_cross_seed_replication_summary_v1.md",
        "# Rehydrated P29 Step 25 public-test placeholder\n",
    )


def _step29_row(seed: int) -> dict[str, Any]:
    return {
        "seed": seed,
        "selector": "selected_pressure_branch",
        "delayed_C_context": {
            "shifted_sum_over_target_sum": 0.20,
            "shifted_mean_over_target_mean": 0.25,
        },
        "fingerprint_affinity_context": {"shifted_mean_over_target_mean": 0.25},
        "step28_metrics": {
            "target_minus_shifted_C_response_delta": -0.03,
            "target_minus_max_active_null_C_response_delta": 0.06,
        },
        "shifted_null_metadata": {"area_ratio": 1.0},
        "mask_geometry": {"centroid_distance_xy": 8.0},
        "shifted_overlap": {
            "jaccard_with_delayed_geometry_times_C_best": 0.1,
            "jaccard_with_delayed_high_C_best": 0.1,
            "fraction_inside_authored_target_region": 0.05,
        },
        "reason_codes": ["rehydrated_valid_local_null_blocker"],
    }


def _step31_row(seed: int) -> dict[str, Any]:
    return {
        "seed": seed,
        "candidate_selector": "selected_pressure_branch",
        "target_minus_max_active_null_C_response_delta": 0.06,
        "target_minus_max_shifted_C_response_delta": -0.04,
        "G3_gate_status": "failed_margin",
        "G4_gate_status": "active_null_margin_pass_G3_failed",
        "active_nulls": [
            {
                "active_null_region_id": "active_null_a",
                "eligibility_status": "eligible",
                "target_minus_active_null_C_response_delta": 0.06,
            }
        ],
    }


def rehydrate_p28_synthetic_field_dump() -> None:
    path = ROOT / (
        "outputs/p26/p26g-step30ac-pressure-lobe-circularized-screen-v1/"
        "plus000-control-seed-2701/telemetry/simulation-v22-cuda-seed-2701-1778336043-90788.fields.npz"
    )
    path.parent.mkdir(parents=True, exist_ok=True)
    steps = np.asarray([0, 10, 20, 30], dtype=np.int64)
    ny = nx = 64
    x = (np.arange(nx, dtype=np.float32) + 0.5) / float(nx)
    xx = np.tile(x[None, :], (ny, 1))
    c = np.stack([(xx + 0.01 * idx).astype(np.float32) for idx in range(len(steps))], axis=0)
    gx = np.ones_like(c, dtype=np.float32)
    gy = np.zeros_like(c, dtype=np.float32)
    jx = -np.ones_like(c, dtype=np.float32)
    jy = np.zeros_like(c, dtype=np.float32)
    np.savez_compressed(
        path,
        post_J_postclamp__Jx_field=jx,
        post_J_postclamp__Jy_field=jy,
        post_gradC__gradC_dx_field=gx,
        post_gradC__gradC_dy_field=gy,
        post_core_pre_closure__C_field=c,
        post_J_postclamp__Jx_field__steps=steps,
        post_J_postclamp__Jy_field__steps=steps,
        post_gradC__gradC_dx_field__steps=steps,
        post_gradC__gradC_dy_field__steps=steps,
        post_core_pre_closure__C_field__steps=steps,
    )
    jsonl_path = path.with_suffix("").with_suffix(".jsonl")
    _write_text(
        jsonl_path,
        json.dumps(
            {
                "seed": 2701,
                "sim_family": "v22",
                "sim_version": "simulation-v22-cuda",
                "sim_script": "simulations/active/simulation-v22-cuda.py",
                "field_metric_downsample": 4,
                "fixture_kind": "synthetic_flux_gradient_public_test_fixture",
            },
            sort_keys=True,
        )
        + "\n",
    )


def main() -> int:
    rehydrate_p22_inputs()
    rehydrate_p26_manifests()
    rehydrate_p30_step5_reports()
    rehydrate_p30_summaries_and_sources()
    rehydrate_p28_synthetic_field_dump()
    print("Rehydrated lightweight public-test artifacts under outputs/.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
