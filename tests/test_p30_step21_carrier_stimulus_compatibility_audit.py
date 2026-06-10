from experiments.scripts.p30_build_step21_carrier_stimulus_compatibility_audit import _summarize_profile


def test_step21_profile_summary_counts_strict_target_preservation() -> None:
    rows = [
        {
            "pulse_profile": "curvature_strength_weighted_load",
            "target_preserved": True,
            "support_competes": False,
            "near_not_amplified": True,
            "target_final_delta": 0.1,
            "support_final_delta": -0.1,
            "support_minus_target_delta": -0.2,
            "near_ratio_final_delta": -0.1,
            "pulse_diagnostics": {
                "status": "emitted",
                "profile_effective_fraction_of_mask": 0.5,
                "weighted_C_enrichment": 1.2,
                "weighted_curvature_enrichment": 2.0,
                "pulse_weight_fraction_on_top10_C": 0.3,
                "pulse_weight_fraction_on_top10_curvature": 0.4,
            },
        },
        {
            "pulse_profile": "curvature_strength_weighted_load",
            "target_preserved": True,
            "support_competes": False,
            "near_not_amplified": False,
            "target_final_delta": 0.05,
            "support_final_delta": -0.05,
            "support_minus_target_delta": -0.1,
            "near_ratio_final_delta": 0.1,
            "pulse_diagnostics": {"status": "unavailable"},
        },
    ]
    summary = _summarize_profile(rows, "curvature_strength_weighted_load")
    assert summary["row_count"] == 2
    assert summary["target_preserved_count"] == 2
    assert summary["strict_target_preserved_count"] == 1
    assert summary["emitted_pulse_diagnostics_count"] == 1
