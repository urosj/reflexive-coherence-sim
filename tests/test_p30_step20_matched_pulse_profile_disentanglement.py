from pathlib import Path

from experiments.scripts.p30_run_step20_matched_pulse_profile_disentanglement import _summary_from_rows


def test_step20_curvature_crossover_positive_is_profile_dominant() -> None:
    rows = [
        {
            "seed": 2702,
            "pulse_profile": "curvature_strength_weighted_load",
            "paired_placement_outcome_class": "replicated_target_preserving_candidate",
        },
        {
            "seed": 2703,
            "pulse_profile": "uniform_region_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
        },
    ]
    summary = _summary_from_rows(rows, Path("manifest.json"), Path("missing_step19.json"))
    assert summary["verdict"] == "pulse_profile_dominant_curvature_weighted_candidate_non_promoting"
    assert summary["claim_boundary"]["no_p29_learning_claim"] is True


def test_step20_no_crossover_recovery_stays_non_promoting() -> None:
    rows = [
        {
            "seed": 2702,
            "pulse_profile": "curvature_strength_weighted_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
        },
        {
            "seed": 2703,
            "pulse_profile": "uniform_region_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
        },
    ]
    summary = _summary_from_rows(rows, Path("manifest.json"), Path("missing_step19.json"))
    assert summary["verdict"] == "pulse_profile_crossover_no_candidate_recovery_non_promoting"
