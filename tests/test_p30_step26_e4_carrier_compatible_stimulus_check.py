import numpy as np

from experiments.scripts.p30_run_step26_e4_carrier_compatible_stimulus_check import (
    ENVELOPE,
    _make_c0,
    _summary_from_rows,
)


def test_step26_uses_e4_design_envelope() -> None:
    assert ENVELOPE == "E4_p21e_adaptive_homeostat_i50_counterexample"


def test_step26_make_c0_adds_foreground_delta_inside_mask() -> None:
    mask = np.zeros((4, 4), dtype=bool)
    mask[1:3, 1:3] = True
    c0 = _make_c0(mask, background=0.45, ratio=0.10)
    assert np.allclose(c0[~mask], 0.45)
    assert np.allclose(c0[mask], 0.495)


def test_step26_supported_verdict_requires_curvature_to_beat_controls() -> None:
    rows = []
    for profile, delta in [
        ("curvature_strength_weighted_load", 0.1),
        ("curvature_strength_weighted_load", 0.2),
        ("uniform_region_load", -0.1),
        ("inverse_curvature_submask_uniform_load", -0.2),
        ("shuffled_curvature_submask_uniform_load", -0.3),
    ]:
        rows.append(
            {
                "row_id": profile,
                "seed": 1,
                "profile_under_test": profile,
                "outcome_class": "target_preserving_near_improved" if delta > 0 else "non_promoting",
                "replay_deltas": {
                    "p_at_s1_minus_p_at_s0_mask_mean_final": delta,
                    "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.1,
                },
            }
        )
    summary = _summary_from_rows(rows, manifest_path=__import__("pathlib").Path("manifest.json"))
    assert summary["verdict"] == "e4_carrier_compatible_stimulation_supported_non_promoting"
