from experiments.scripts.p30_run_step25_e4_slow_adaptive_operating_map import (
    ENVELOPE,
    _row_id,
    _setting_id,
)


def test_step25_setting_id_encodes_background_and_ratio() -> None:
    assert _setting_id(0.25, 0.10) == "e4_bg0p25_ratio0p1"
    assert _row_id(0.25, 0.10, 2701) == "e4_bg0p25_ratio0p1__seed2701"


def test_step25_uses_e4_slow_adaptive_envelope() -> None:
    assert ENVELOPE == "E4_p21e_adaptive_homeostat_i50_counterexample"
