from pathlib import Path

from experiments.scripts.p30_run_step23_carrier_specificity_placement_null_audit import _summary_from_rows


def _row(profile: str, delta: float, support_delta: float = -0.1) -> dict:
    return {
        "row_id": f"{profile}_{delta}",
        "seed": 1,
        "placement": "east",
        "profile_under_test": profile,
        "paired_placement_outcome_class": "replicated_target_preserving_candidate" if delta > 0 else "paired_support_non_promoting",
        "replay_deltas": {
            "p_at_s1_minus_p_at_s0_mask_mean_final": delta,
            "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.1,
        },
        "support_replay_deltas": {
            "p_at_s1_minus_p_at_s0_support_mean_final": support_delta,
        },
    }


def test_step23_supported_verdict_requires_curvature_to_pass_all_and_beat_controls() -> None:
    rows = [
        _row("curvature_strength_weighted_load", 0.2),
        _row("curvature_strength_weighted_load", 0.1),
        _row("inverse_curvature_submask_uniform_load", -0.1),
        _row("inverse_curvature_submask_uniform_load", -0.2),
        _row("shuffled_curvature_submask_uniform_load", -0.1),
        _row("shuffled_curvature_submask_uniform_load", -0.2),
    ]
    summary = _summary_from_rows(rows, manifest_path=Path("manifest.json"))
    assert summary["verdict"] == "carrier_specificity_supported_across_tested_placements_non_promoting"
    assert summary["by_profile"]["curvature_strength_weighted_load"]["target_preserved_count"] == 2


def test_step23_partial_verdict_when_curvature_is_placement_sensitive() -> None:
    rows = [
        _row("curvature_strength_weighted_load", 0.2),
        _row("curvature_strength_weighted_load", -0.1),
        _row("inverse_curvature_submask_uniform_load", -0.1),
        _row("inverse_curvature_submask_uniform_load", -0.2),
        _row("shuffled_curvature_submask_uniform_load", -0.1),
        _row("shuffled_curvature_submask_uniform_load", -0.2),
    ]
    summary = _summary_from_rows(rows, manifest_path=Path("manifest.json"))
    assert summary["verdict"] == "carrier_specificity_partially_supported_placement_sensitive_non_promoting"
