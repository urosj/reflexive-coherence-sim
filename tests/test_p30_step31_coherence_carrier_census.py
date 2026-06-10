import numpy as np

from experiments.scripts.p30_build_step31_coherence_carrier_census import (
    _components,
    _lineage_score,
    _summarize,
    _top_mask,
    _track_components,
)


def test_step31_top_mask_selects_global_high_values() -> None:
    arr = np.arange(100, dtype=float).reshape(10, 10)
    mask = _top_mask(arr, 0.10)
    assert int(mask.sum()) == 10
    assert mask[-1, -1]
    assert not mask[0, 0]


def test_step31_components_are_eight_connected() -> None:
    mask = np.zeros((6, 6), dtype=bool)
    mask[1, 1] = True
    mask[2, 2] = True
    mask[5, 5] = True

    comps = _components(mask, min_area=1)

    areas = sorted(int(comp.sum()) for comp in comps)
    assert areas == [1, 2]


def test_step31_lineage_score_prefers_overlap_and_low_shift() -> None:
    good = _lineage_score(jaccard=0.8, mass_ratio=1.0, centroid_shift=1.0)
    bad = _lineage_score(jaccard=0.0, mass_ratio=0.2, centroid_shift=40.0)
    assert good > bad


def test_step31_tracks_stable_component() -> None:
    p0 = np.zeros((8, 8), dtype=float)
    p1 = np.zeros((8, 8), dtype=float)
    c0 = np.zeros((8, 8), dtype=bool)
    c1 = np.zeros((8, 8), dtype=bool)
    c0[2:4, 2:4] = True
    c1[2:4, 2:4] = True
    p0[c0] = 2.0
    p1[c1] = 2.0
    p0_metrics = [{"component_id": "p0_c000", "label": "authored_target_carrier", "mass": 8.0, "centroid_xy": [2.5, 2.5]}]
    p1_metrics = [{"component_id": "p1_c000", "label": "authored_target_carrier", "mass": 8.0, "centroid_xy": [2.5, 2.5]}]

    lineages = _track_components(p0, p1, [c0], [c1], p0_metrics, p1_metrics)

    assert len(lineages) == 1
    assert lineages[0]["stable_lineage"]
    assert lineages[0]["jaccard"] == 1.0


def test_step31_summary_detects_active_null_dominance() -> None:
    rows = []
    for _index in range(6):
        rows.append(
            {
                "top_fraction": 0.01,
                "pulse_fraction_under_test": 0.0,
                "p0_component_count": 3,
                "p1_component_count": 3,
                "stable_lineage_count": 1,
                "p0_label_counts": {"active_null_carrier::west": 1},
                "p1_label_counts": {"active_null_carrier::west": 1},
                "stable_lineage_label_counts": {"active_null_carrier::west": 1},
                "top_lineage": {"p0_label": "active_null_carrier::west", "lineage_score": 0.7},
            }
        )

    summary = _summarize(rows, source_manifest=__import__("pathlib").Path("manifest.json"), top_fractions=[0.01])

    assert summary["verdict"] == "active_null_or_background_carriers_dominate"
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]


def test_step31_summary_detects_sharp_target_broad_background_split() -> None:
    rows = []
    for _index in range(8):
        rows.append(
            {
                "top_fraction": 0.01,
                "pulse_fraction_under_test": 0.0,
                "p0_component_count": 1,
                "p1_component_count": 1,
                "stable_lineage_count": 1,
                "p0_label_counts": {"authored_target_carrier": 1},
                "p1_label_counts": {"authored_target_carrier": 1},
                "stable_lineage_label_counts": {"authored_target_carrier": 1},
                "top_lineage": {"p0_label": "authored_target_carrier", "lineage_score": 0.7},
            }
        )
        rows.append(
            {
                "top_fraction": 0.05,
                "pulse_fraction_under_test": 0.0,
                "p0_component_count": 1,
                "p1_component_count": 1,
                "stable_lineage_count": 1,
                "p0_label_counts": {"background_or_unmapped_carrier": 1},
                "p1_label_counts": {"background_or_unmapped_carrier": 1},
                "stable_lineage_label_counts": {"background_or_unmapped_carrier": 1},
                "top_lineage": {"p0_label": "background_or_unmapped_carrier", "lineage_score": 0.7},
            }
        )

    summary = _summarize(rows, source_manifest=__import__("pathlib").Path("manifest.json"), top_fractions=[0.01, 0.05])

    assert summary["verdict"] == "sharp_target_peak_broad_background_carrier_split"
