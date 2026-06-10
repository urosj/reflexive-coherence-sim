from experiments.scripts.p30_run_step15_background_history_bridge import _classify


def test_step15_classifies_pocket_contraction() -> None:
    row = {
        "top1pct_mask_fraction_delta": 0.05,
        "near_to_mask_ratio_delta": -0.01,
        "mask_mean_delta": 0.001,
    }
    assert _classify(row) == "pocket_contraction"


def test_step15_classifies_redistributive_lane_rescue() -> None:
    row = {
        "top1pct_mask_fraction_delta": 0.0,
        "near_to_mask_ratio_delta": -0.04,
        "mask_mean_delta": 0.01,
    }
    assert _classify(row) == "redistributive_lane_rescue"


def test_step15_classifies_broad_mask_growth_without_contraction() -> None:
    row = {
        "top1pct_mask_fraction_delta": 0.0,
        "near_to_mask_ratio_delta": -0.01,
        "mask_mean_delta": 0.10,
    }
    assert _classify(row) == "broad_mask_growth_without_contraction"


def test_step15_classifies_pocket_depletion_or_spill() -> None:
    row = {
        "top1pct_mask_fraction_delta": -0.03,
        "near_to_mask_ratio_delta": 1.20,
        "mask_mean_delta": -0.001,
    }
    assert _classify(row) == "pocket_depletion_or_spill"


def test_step15_classifies_background_takeover() -> None:
    row = {
        "top1pct_mask_fraction_delta": -0.01,
        "near_to_mask_ratio_delta": 0.04,
        "mask_mean_delta": -0.01,
    }
    assert _classify(row) == "reservoir_or_background_takeover"
