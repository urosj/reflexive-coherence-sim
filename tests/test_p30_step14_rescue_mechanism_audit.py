from experiments.scripts.p30_build_step14_rescue_mechanism_audit import (
    _case_class,
    _mechanism_class,
)


def test_case_class_detects_rescue_and_loss() -> None:
    spill = {"lane_class": "spill_or_background_lane_competition"}
    viable = {"lane_class": "viable_target_lane"}

    assert _case_class(spill, viable) == "rescued"
    assert _case_class(viable, spill) == "lost"
    assert _case_class(viable, viable) == "both_viable"
    assert _case_class(spill, spill) == "both_spill_or_competing"


def test_mechanism_class_distinguishes_stabilization_from_competition() -> None:
    assert (
        _mechanism_class(
            target_delta_final=0.05,
            reservoir_delta_final=0.005,
            near_ratio_delta=-0.10,
        )
        == "target_stabilized_without_reservoir_takeover"
    )
    assert (
        _mechanism_class(
            target_delta_final=-0.03,
            reservoir_delta_final=0.02,
            near_ratio_delta=0.08,
        )
        == "reservoir_competes_with_target"
    )
    assert (
        _mechanism_class(
            target_delta_final=0.001,
            reservoir_delta_final=-0.002,
            near_ratio_delta=0.01,
        )
        == "mostly_neutral"
    )
