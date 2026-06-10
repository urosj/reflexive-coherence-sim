import numpy as np

from experiments.scripts.p30_build_step28_e4_replay_evolution_audit import (
    _classify,
    _jaccard,
    _top_mask,
)


def test_step28_top_mask_selects_high_values() -> None:
    arr = np.arange(100, dtype=float).reshape(10, 10)
    mask = _top_mask(arr, 0.10)
    assert int(mask.sum()) == 10
    assert mask[-1, -1]
    assert not mask[0, 0]


def test_step28_jaccard() -> None:
    a = np.array([[True, False], [True, False]])
    b = np.array([[True, True], [False, False]])
    assert _jaccard(a, b) == 1.0 / 3.0


def test_step28_classifies_authored_subpocket_survival() -> None:
    row = {
        "authored_mask_mean_delta": -0.1,
        "p1_top1_overlap_authored": 0.2,
        "p1_top1_overlap_near": 0.0,
        "top1_p0_p1_jaccard": 0.0,
        "top1_centroid_shift_px": 100.0,
    }
    assert _classify(row) == "authored_subpocket_survives"


def test_step28_classifies_relocation() -> None:
    row = {
        "authored_mask_mean_delta": -0.1,
        "p1_top1_overlap_authored": 0.0,
        "p1_top1_overlap_near": 0.0,
        "top1_p0_p1_jaccard": 0.0,
        "top1_centroid_shift_px": 100.0,
    }
    assert _classify(row) == "authored_mask_depleted_structure_relocates"
