from __future__ import annotations

import numpy as np

from experiments.scripts.p30_run_step13_reservoir_shoulder_refinement import build_variant_masks


def test_step13_variant_masks_keep_target_separate_from_buffers() -> None:
    target = np.zeros((64, 64), dtype=bool)
    target[28:36, 28:36] = True

    masks = build_variant_masks(target, "side_reservoir_pockets")

    assert masks["target_mask"].sum() == target.sum()
    assert np.any(masks["buffer_mask"])
    assert np.any(masks["reservoir_mask"])
    assert not np.any(masks["buffer_mask"] & masks["target_mask"])
    assert not np.any(masks["reservoir_mask"] & masks["target_mask"])
    assert np.all(masks["support_mask"] >= masks["target_mask"])


def test_step13_local_null_does_not_overlap_target() -> None:
    target = np.zeros((64, 64), dtype=bool)
    target[28:36, 28:36] = True

    masks = build_variant_masks(target, "soft_shoulder_buffer")

    assert np.any(masks["local_null_mask"])
    assert not np.any(masks["local_null_mask"] & masks["target_mask"])


def test_step13b_far_reservoir_is_gap_separated_from_target() -> None:
    target = np.zeros((128, 128), dtype=bool)
    target[58:70, 58:70] = True

    masks = build_variant_masks(target, "far_side_reservoir_0p25x")

    assert np.any(masks["reservoir_mask"])
    assert not np.any(masks["reservoir_mask"] & masks["target_mask"])
    assert not np.any(masks["reservoir_mask"] & masks["buffer_mask"])
    assert masks["support_mask"].sum() == masks["target_mask"].sum() + masks["reservoir_mask"].sum()
