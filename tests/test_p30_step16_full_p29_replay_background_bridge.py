from experiments.scripts.p30_run_step16_full_p29_replay_background_bridge import (
    _classify_replay,
    _parse_floor,
)


def test_step16_parse_floor_raw() -> None:
    assert _parse_floor("raw") is None


def test_step16_parse_floor_numeric() -> None:
    assert _parse_floor("0.25") == 0.25


def test_step16_classifies_replay_pocket_contraction() -> None:
    row = {
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": 0.04,
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.01,
        "p_at_s1_minus_p_at_s0_mask_mean_final": 0.001,
    }
    assert _classify_replay(row) == "full_replay_pocket_contraction"


def test_step16_classifies_replay_broad_growth() -> None:
    row = {
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": 0.0,
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": -0.01,
        "p_at_s1_minus_p_at_s0_mask_mean_final": 0.04,
    }
    assert _classify_replay(row) == "full_replay_broad_mask_growth_without_contraction"


def test_step16_classifies_replay_depletion_or_spill() -> None:
    row = {
        "p_at_s1_minus_p_at_s0_top1pct_mask_fraction_final": -0.03,
        "p_at_s1_minus_p_at_s0_near_to_mask_ratio_final": 0.30,
        "p_at_s1_minus_p_at_s0_mask_mean_final": -0.001,
    }
    assert _classify_replay(row) == "full_replay_pocket_depletion_or_spill"
