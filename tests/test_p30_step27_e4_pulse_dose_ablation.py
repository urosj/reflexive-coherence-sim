import numpy as np

from experiments.scripts.p30_run_step27_e4_pulse_dose_ablation import (
    ENVELOPE,
    HARNESS_ZERO_PULSE_FRACTION,
    _harness_fraction,
    _summary_from_rows,
)


def test_step27_uses_e4_design_envelope() -> None:
    assert ENVELOPE == "E4_p21e_adaptive_homeostat_i50_counterexample"


def test_step27_zero_dose_uses_positive_harness_fraction() -> None:
    assert _harness_fraction(0.0) == HARNESS_ZERO_PULSE_FRACTION
    assert _harness_fraction(0.0025) == 0.0025


def test_step27_low_dose_candidate_verdict() -> None:
    rows = []
    for pulse, delta in [(0.0, -0.1), (0.0025, 0.05), (0.005, -0.05), (0.025, -0.2)]:
        rows.append(
            {
                "row_id": f"row_{pulse}",
                "seed": 1,
                "pulse_fraction_under_test": pulse,
                "profile_under_test": "curvature_strength_weighted_load",
                "outcome_class": "target_preserving_near_improved" if delta > 0 else "non_promoting",
                "replay_deltas": {
                    "p_at_s1_minus_p_at_s0_mask_mean_final": delta,
                    "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.1,
                },
            }
        )
    summary = _summary_from_rows(rows, manifest_path=__import__("pathlib").Path("manifest.json"))
    assert summary["verdict"] == "e4_low_dose_band_candidate_non_promoting"


def test_step27_all_positive_doses_negative_verdict() -> None:
    rows = []
    for pulse in [0.0, 0.0025, 0.005, 0.025]:
        rows.append(
            {
                "row_id": f"row_{pulse}",
                "seed": 1,
                "pulse_fraction_under_test": pulse,
                "profile_under_test": "uniform_region_load",
                "outcome_class": "non_promoting",
                "replay_deltas": {
                    "p_at_s1_minus_p_at_s0_mask_mean_final": -0.1,
                    "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": np.nan,
                },
            }
        )
    summary = _summary_from_rows(rows, manifest_path=__import__("pathlib").Path("manifest.json"))
    assert summary["verdict"] == "e4_positive_pulse_disruptive_across_tested_doses"
