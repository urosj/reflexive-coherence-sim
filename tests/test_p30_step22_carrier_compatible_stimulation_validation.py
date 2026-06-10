import numpy as np

from experiments.scripts.p30_run_step22_carrier_compatible_stimulation_validation import (
    _rank_submask,
    _summary_from_rows,
)


def test_step22_rank_submasks_are_nonempty_and_distinct() -> None:
    c0 = np.zeros((32, 32), dtype=np.float32)
    c0[10:14, 10:14] = 1.0
    c0[18:22, 18:22] = 0.2
    pocket = np.zeros((32, 32), dtype=bool)
    pocket[8:24, 8:24] = True
    inverse = _rank_submask(c0, pocket, mode="inverse", seed=1)
    shuffled = _rank_submask(c0, pocket, mode="shuffled", seed=1)
    assert inverse.any()
    assert shuffled.any()
    assert inverse.sum() == shuffled.sum()
    assert not np.array_equal(inverse, shuffled)


def test_step22_supported_verdict_requires_curvature_to_beat_controls() -> None:
    rows = [
        {
            "row_id": "curvature",
            "profile_under_test": "curvature_strength_weighted_load",
            "paired_placement_outcome_class": "replicated_target_preserving_candidate",
            "replay_deltas": {
                "p_at_s1_minus_p_at_s0_mask_mean_final": 0.1,
                "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.1,
            },
            "support_replay_deltas": {"p_at_s1_minus_p_at_s0_support_mean_final": -0.1},
        },
        {
            "row_id": "uniform",
            "profile_under_test": "uniform_region_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
            "replay_deltas": {
                "p_at_s1_minus_p_at_s0_mask_mean_final": -0.1,
                "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": 0.0,
            },
            "support_replay_deltas": {"p_at_s1_minus_p_at_s0_support_mean_final": -0.1},
        },
        {
            "row_id": "inverse",
            "profile_under_test": "inverse_curvature_submask_uniform_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
            "replay_deltas": {
                "p_at_s1_minus_p_at_s0_mask_mean_final": -0.1,
                "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": 0.0,
            },
            "support_replay_deltas": {"p_at_s1_minus_p_at_s0_support_mean_final": -0.1},
        },
        {
            "row_id": "shuffled",
            "profile_under_test": "shuffled_curvature_submask_uniform_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
            "replay_deltas": {
                "p_at_s1_minus_p_at_s0_mask_mean_final": -0.1,
                "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": 0.0,
            },
            "support_replay_deltas": {"p_at_s1_minus_p_at_s0_support_mean_final": -0.1},
        },
    ]
    summary = _summary_from_rows(rows, manifest_path=__import__("pathlib").Path("manifest.json"))
    assert summary["verdict"] == "carrier_compatible_stimulation_supported_non_promoting"
