import numpy as np

from pathlib import Path

from experiments.scripts.p30_run_step19_shifted_pocket_pair_replication import _shift_no_overlap, _summary_from_rows


def _pocket() -> np.ndarray:
    mask = np.zeros((64, 64), dtype=bool)
    mask[28:36, 28:36] = True
    return mask


def test_step19_shifted_masks_do_not_overlap() -> None:
    pocket = _pocket()
    for placement in ("east", "west", "north", "south"):
        shifted = _shift_no_overlap(pocket, placement)
        assert shifted.any()
        assert not np.any(shifted & pocket)


def test_step19_different_placements_are_distinct() -> None:
    pocket = _pocket()
    east = _shift_no_overlap(pocket, "east")
    west = _shift_no_overlap(pocket, "west")
    north = _shift_no_overlap(pocket, "north")
    assert not np.array_equal(east, west)
    assert not np.array_equal(east, north)


def test_step19_mixed_seed_protocol_result_is_non_promoting() -> None:
    rows = [
        {
            "seed": 2702,
            "placement": "east",
            "pulse_profile": "uniform_region_load",
            "paired_placement_outcome_class": "paired_support_non_promoting",
        },
        {
            "seed": 2703,
            "placement": "east",
            "pulse_profile": "curvature_strength_weighted_load",
            "paired_placement_outcome_class": "replicated_target_preserving_candidate",
        },
    ]
    summary = _summary_from_rows(rows, Path("manifest.json"))
    assert summary["verdict"] == "shifted_pocket_pair_source_protocol_dependent_mixed_non_promoting"
    assert summary["aggregate"]["pure_seed_replication"] is False
    assert summary["claim_boundary"]["source_protocol_dependent_unless_matched_controls"] is True
