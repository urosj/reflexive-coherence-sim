import numpy as np

from experiments.scripts.p30_build_step30_evolved_subpocket_evidence_gate import (
    _continuity_score,
    _region_metrics,
    _region_top_mask,
    _summarize,
)


def test_step30_region_top_mask_is_region_scoped() -> None:
    arr = np.arange(100, dtype=float).reshape(10, 10)
    region = np.zeros((10, 10), dtype=bool)
    region[:5, :5] = True

    top = _region_top_mask(arr, region, fraction=0.20)

    assert int(top.sum()) == 5
    assert np.all(top <= region)
    assert top[4, 4]
    assert not top[9, 9]


def test_step30_region_metrics_tracks_same_pocket() -> None:
    p0 = np.zeros((8, 8), dtype=float)
    p1 = np.zeros((8, 8), dtype=float)
    p0[2:4, 2:4] = 10.0
    p1[2:4, 2:4] = 12.0
    region = np.ones((8, 8), dtype=bool)

    metrics = _region_metrics(p0, p1, region)

    assert metrics["tracking_candidate"]
    assert metrics["region_top10_p0_p1_jaccard"] == 1.0
    assert metrics["region_top10_centroid_shift_px"] == 0.0
    assert _continuity_score(metrics) > 0.60


def test_step30_summary_promotes_only_non_promoting_comparator_candidate() -> None:
    rows = []
    for index in range(10):
        rows.append(
            {
                "pulse_fraction_under_test": 0.01,
                "target_tracking_candidate": True,
                "target_beats_active_null": index < 7,
                "target_minus_max_active_null_continuity_score": 0.08 if index < 7 else -0.01,
                "target_metrics": {"continuity_score": 0.7},
            }
        )

    summary = _summarize(rows, source_manifest=__import__("pathlib").Path("manifest.json"))

    assert summary["verdict"] == "evolved_subpocket_supported_against_active_nulls_non_promoting"
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]
    assert summary["claim_boundary"]["no_candidate_learning_claim"]


def test_step30_summary_keeps_active_null_weakness_explicit() -> None:
    rows = []
    for index in range(8):
        rows.append(
            {
                "pulse_fraction_under_test": 0.0,
                "target_tracking_candidate": True,
                "target_beats_active_null": index < 2,
                "target_minus_max_active_null_continuity_score": -0.03,
                "target_metrics": {"continuity_score": 0.6},
            }
        )

    summary = _summarize(rows, source_manifest=__import__("pathlib").Path("manifest.json"))

    assert summary["verdict"] == "evolved_subpocket_trackable_but_active_null_specificity_weak"
