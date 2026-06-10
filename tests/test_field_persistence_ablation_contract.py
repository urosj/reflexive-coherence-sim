from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ABLATION_SCRIPT = ROOT / "experiments" / "scripts" / "run_field_persistence_ablation.py"
SMOKE_SCRIPT = ROOT / "experiments" / "scripts" / "run_field_persistence_smoke.sh"
CHECKLIST = ROOT / "experiments" / "papers" / "13B-FieldPersistence-ImplementationChecklist.md"


def test_ablation_runner_exists_and_exposes_required_knobs() -> None:
    assert ABLATION_SCRIPT.exists(), "Missing field-persistence ablation runner"
    text = ABLATION_SCRIPT.read_text(encoding="utf-8")

    assert "--domain-modes" in text
    assert "--nonlocal-modes" in text
    assert "--adaptive-min-radius-args" in text
    assert "--adaptive-inertia-args" in text
    assert "--fixed-homeostasis-args" in text
    assert "--fixed-curvature-args" in text
    assert "--delta-values" in text


def test_ablation_summary_contract_includes_composite_and_source_columns() -> None:
    text = ABLATION_SCRIPT.read_text(encoding="utf-8")
    assert "score_id" in text
    assert "score_field" in text
    assert "score_org" in text
    assert "id_score" in text
    assert "fp_score_field" in text
    assert "fp_score_org" in text
    assert "mode_classifier" in text
    assert "data_source_field" in text
    assert "fp_data_source_field" in text
    assert "fp_mode_classifier" in text
    assert "fp_failure_detected" in text
    assert "fp_mask_available" in text
    assert "fp_mask_is_synthetic" in text
    assert "fp_mask_evidence_source" in text
    assert "fp_mode_evidence_missing" in text
    assert "undetermined_reason" in text
    assert "fp_mask_frames_seen" in text
    assert "fp_tail_samples" in text
    assert "fp_mask_update_events" in text
    assert "fp_mask_update_event_frac" in text
    assert "slope_RM_full" in text
    assert "slope_RM_tail" in text
    assert "slope_Rg_full" in text
    assert "slope_Rg_tail" in text
    assert "corr_RM_lag1_Rg_full" in text
    assert "corr_RM_lag2_Rg_full" in text
    assert "corr_RM_lag5_Rg_full" in text
    assert "delta_Rg_after_update_mean" in text
    assert "delta_RM_at_update_mean" in text
    assert "mask_update_event_count_from_churn" in text
    assert "mask_update_steps_str" in text
    assert "delta_RM_per_update_str" in text
    assert "delta_Rg_per_update_str" in text
    assert "delta_RM_update_min" in text
    assert "delta_RM_update_max" in text
    assert "delta_RM_update_mean" in text
    assert "delta_RM_update_mean_abs" in text
    assert "delta_RM_update_mean_signed" in text
    assert "delta_RM_update_frac_negative" in text
    assert "delta_RM_update_frac_positive" in text
    assert "delta_Rg_update_mean" in text
    assert "delta_Rg_update_mean_given_RM_shrink" in text
    assert "contractile_evidence" in text
    assert "fp_mask_update_attempts_observed" in text
    assert "fp_mask_attempts_are_real" in text
    assert "mask_churn_fullrun_mean" in text
    assert "mask_churn_max" in text
    assert "corr_RM_Rg_full" in text
    assert "avoid mixing `C_direct` and `J_proxy` rows" in text
    assert "summary_C_direct.tsv" in text
    assert "summary_J_proxy.tsv" in text
    assert "summary_detailed.md" in text


def test_smoke_script_exists_and_calls_ablation_runner() -> None:
    assert SMOKE_SCRIPT.exists(), "Missing field-persistence smoke script"
    text = SMOKE_SCRIPT.read_text(encoding="utf-8")
    assert "run_field_persistence_ablation.py" in text
    assert "--domain-modes \"fixed,adaptive\"" in text
    assert "--nonlocal-modes \"off,on\"" in text
    assert "INCLUDE_ADAPTIVE_STRESS" in text
    assert "ADAPTIVE_STRESS_PRESET" in text
    assert "force-contractile" in text
    assert "EXPECTED_MIN_MASK_UPDATE_EVENTS" in text
    assert "EXPECTED_MIN_MASK_CHURN_MAX" in text


def test_checklist_references_iteration4_harness() -> None:
    text = CHECKLIST.read_text(encoding="utf-8")
    assert "run_field_persistence_ablation.py" in text
