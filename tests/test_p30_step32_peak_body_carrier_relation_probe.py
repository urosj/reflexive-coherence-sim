import numpy as np

from experiments.scripts.p30_build_step32_peak_body_carrier_relation_probe import (
    _body_for_peak,
    _lineage,
    _relation_class,
    _summarize,
)


def test_step32_body_for_peak_selects_containing_component() -> None:
    peak = np.zeros((8, 8), dtype=bool)
    body_a = np.zeros((8, 8), dtype=bool)
    body_b = np.zeros((8, 8), dtype=bool)
    peak[2:4, 2:4] = True
    body_a[0:2, 0:2] = True
    body_b[1:5, 1:5] = True

    assert _body_for_peak(peak, [body_a, body_b]) == 1


def test_step32_relation_class_detects_persistent_target_peak_background_body() -> None:
    p0 = {
        "relation_available": True,
        "peak": {"label": "authored_target_carrier"},
        "body": {"label": "background_or_unmapped_carrier"},
    }
    p1 = {
        "relation_available": True,
        "peak": {"label": "authored_target_carrier"},
        "body": {"label": "background_or_unmapped_carrier"},
    }

    assert _relation_class(p0, p1) == "persistent_target_peak_on_background_body"


def test_step32_lineage_marks_stable_overlap() -> None:
    comp0 = np.zeros((8, 8), dtype=bool)
    comp1 = np.zeros((8, 8), dtype=bool)
    comp0[2:4, 2:4] = True
    comp1[2:4, 2:4] = True
    p0 = {
        "relation_available": True,
        "_peak_mask": comp0,
        "peak": {"mass": 4.0, "centroid_xy": [2.5, 2.5]},
    }
    p1 = {
        "relation_available": True,
        "_peak_mask": comp1,
        "peak": {"mass": 4.0, "centroid_xy": [2.5, 2.5]},
    }

    out = _lineage(p0, p1, "peak")

    assert out["stable"]
    assert out["jaccard"] == 1.0


def test_step32_summary_confirms_peak_body_relation() -> None:
    rows = []
    for _index in range(8):
        rows.append(
            {
                "relation_class": "persistent_target_peak_on_background_body",
                "peak_body_coupled": True,
                "pulse_fraction_under_test": 0.0,
                "peak_lineage": {"available": True, "stable": True, "lineage_score": 0.7},
                "body_lineage": {"available": True, "stable": True, "lineage_score": 0.7},
                "p0_relation": {
                    "relation_available": True,
                    "peak_mass_fraction_of_body": 0.2,
                },
                "p1_relation": {
                    "relation_available": True,
                    "peak_mass_fraction_of_body": 0.2,
                },
            }
        )

    summary = _summarize(rows, source_manifest=__import__("pathlib").Path("manifest.json"))

    assert summary["verdict"] == "peak_body_carrier_relation_confirmed_non_promoting"
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]
