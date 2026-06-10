from experiments.scripts.p30_build_step29_object_level_survivability_gate import _object_gate


def test_step29_gate_passes_evolved_subpocket_when_authored_mask_fails() -> None:
    rows = []
    for index in range(8):
        rows.append(
            {
                "surviving_structure_class": "authored_subpocket_survives",
                "authored_mask_mean_delta": -0.1,
                "top1_p0_p1_jaccard": 0.7,
                "top5_p0_p1_jaccard": 0.8,
                "p1_top1_overlap_authored": 0.35,
                "top1_centroid_shift_px": 2.0,
            }
        )
    gate = _object_gate({"rows": rows})
    assert gate["authored_target"]["status"] == "failed"
    assert gate["evolved_subpocket"]["status"] == "tracking_candidate_pass"
    assert gate["tracked_best_match"]["status"] == "required_for_future_p29_style_tests"


def test_step29_gate_keeps_weak_subpocket_exploratory() -> None:
    rows = []
    for index in range(4):
        rows.append(
            {
                "surviving_structure_class": "authored_subpocket_survives" if index < 2 else "near_halo_or_edge_survives",
                "authored_mask_mean_delta": -0.1,
                "top1_p0_p1_jaccard": 0.4,
                "top5_p0_p1_jaccard": 0.5,
                "p1_top1_overlap_authored": 0.1,
                "top1_centroid_shift_px": 9.0,
            }
        )
    gate = _object_gate({"rows": rows})
    assert gate["authored_target"]["status"] == "failed"
    assert gate["evolved_subpocket"]["status"] == "exploratory_partial"
    assert gate["near_halo_or_edge_structure"]["status"] == "exploratory_partial"
