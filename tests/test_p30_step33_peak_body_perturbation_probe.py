import numpy as np

from experiments.scripts.p30_run_step33_peak_body_perturbation_probe import (
    _body_for_peak,
    _profile_mask,
    _region_top_mask,
    _summary_from_rows,
    _upsample_bool,
)


def test_step33_profile_masks_select_expected_parts() -> None:
    target = np.zeros((6, 6), dtype=bool)
    peak = np.zeros((6, 6), dtype=bool)
    body = np.zeros((6, 6), dtype=bool)
    active = np.zeros((6, 6), dtype=bool)
    target[1:5, 1:5] = True
    peak[2:4, 2:4] = True
    body[1:5, 1:5] = True
    active[0:2, 0:2] = True
    masks = {
        "peak": peak,
        "body": body,
        "body_only": body & ~peak,
        "active_null_body": active,
    }

    assert np.array_equal(_profile_mask("authored_mask_load", target, masks), target)
    assert np.array_equal(_profile_mask("peak_only_load", target, masks), peak)
    assert np.array_equal(_profile_mask("body_only_load", target, masks), body & ~peak)
    assert np.array_equal(_profile_mask("peak_body_union_load", target, masks), body)
    assert np.array_equal(_profile_mask("active_null_body_load", target, masks), active)


def test_step33_body_for_peak_selects_component_with_overlap() -> None:
    peak = np.zeros((8, 8), dtype=bool)
    body_a = np.zeros((8, 8), dtype=bool)
    body_b = np.zeros((8, 8), dtype=bool)
    peak[2:4, 2:4] = True
    body_a[0:2, 0:2] = True
    body_b[1:5, 1:5] = True

    assert np.array_equal(_body_for_peak(peak, [body_a, body_b]), body_b)


def test_step33_region_top_mask_stays_inside_region() -> None:
    arr = np.arange(100, dtype=float).reshape(10, 10)
    region = np.zeros((10, 10), dtype=bool)
    region[:5, :5] = True

    mask = _region_top_mask(arr, region, 0.20)

    assert int(mask.sum()) == 5
    assert np.all(mask <= region)


def test_step33_upsample_bool_restores_native_shape() -> None:
    mask = np.array([[True, False], [False, True]])
    out = _upsample_bool(mask, (4, 4))

    assert out.shape == (4, 4)
    assert out[0, 0]
    assert out[1, 1]
    assert not out[0, 2]
    assert out[3, 3]


def test_step33_summary_detects_peak_body_profile_advantage() -> None:
    rows = []
    for profile, body_score in [
        ("authored_mask_load", 0.4),
        ("peak_body_union_load", 0.8),
        ("active_null_body_load", 0.5),
    ]:
        rows.append(
            {
                "profile_under_test": profile,
                "row_id": profile,
                "peak_body_coupled": True,
                "relation_class": "persistent_target_peak_on_background_body",
                "peak_lineage": {"available": True, "stable": True, "lineage_score": 0.6},
                "body_lineage": {"available": True, "stable": True, "lineage_score": body_score},
            }
        )

    summary = _summary_from_rows(rows, manifest_path=__import__("pathlib").Path("manifest.json"))

    assert summary["verdict"] == "peak_body_intervention_outperforms_controls_non_promoting"
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]
