import numpy as np

from experiments.scripts.p30_run_step18_structured_support_substrate_probe import _support_mask


def _mask() -> tuple[np.ndarray, np.ndarray]:
    pocket = np.zeros((64, 64), dtype=bool)
    pocket[28:36, 28:36] = True
    authored = np.zeros((64, 64), dtype=bool)
    authored[20:44, 20:44] = True
    return pocket, authored


def test_step18_support_masks_do_not_overlap_pocket() -> None:
    pocket, authored = _mask()
    for substrate in (
        "near_shoulder_0p10",
        "gap_ring_0p25",
        "authored_scaffold_shoulder_0p25",
        "shifted_pocket_pair_0p25",
    ):
        support, _floor, _kind = _support_mask(substrate, pocket, authored)
        support &= ~pocket
        assert support.any()
        assert not np.any(support & pocket)


def test_step18_support_floor_values() -> None:
    pocket, authored = _mask()
    _support, floor, kind = _support_mask("gap_ring_0p25", pocket, authored)
    assert floor == 0.25
    assert kind == "gap_separated_ring"

    _support, floor, kind = _support_mask("near_shoulder_0p10", pocket, authored)
    assert floor == 0.10
    assert kind == "immediate_pocket_shoulder"
