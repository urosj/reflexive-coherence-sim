from experiments.scripts.p30_build_step34_peak_body_relation_change_audit import (
    _audit_row,
    _relation_endpoint_class,
    _summarize,
)


def _relation(peak_label: str, body_label: str, target_overlap: float = 0.1) -> dict:
    return {
        "relation_available": True,
        "peak": {
            "label": peak_label,
            "area": 10,
            "mass": 4.0,
            "region_overlaps": {"east_organelle_pressure_baffle": 0.4},
        },
        "body": {
            "label": body_label,
            "area": 50,
            "mass": 10.0,
            "region_overlaps": {"east_organelle_pressure_baffle": target_overlap},
        },
        "peak_mass_fraction_of_body": 0.4,
        "peak_area_fraction_of_body": 0.2,
        "peak_body_centroid_distance_px": 2.0,
    }


def _row(profile: str, peak_score: float, body_score: float, p0_body: str, p1_body: str) -> dict:
    return {
        "row_id": profile,
        "analysis_status": "emitted",
        "profile_under_test": profile,
        "seed": 2701,
        "relation_class": "persistent_target_peak_on_background_body",
        "peak_body_coupled": True,
        "peak_lineage": {
            "stable": True,
            "lineage_score": peak_score,
            "mass_ratio_p1_over_p0": 0.1,
        },
        "body_lineage": {
            "stable": True,
            "lineage_score": body_score,
            "mass_ratio_p1_over_p0": 0.1,
        },
        "p0_relation": _relation("authored_target_carrier", p0_body, target_overlap=0.2),
        "p1_relation": _relation("authored_target_carrier", p1_body, target_overlap=0.1),
    }


def test_step34_endpoint_transition_detects_target_body_relaxation() -> None:
    assert (
        _relation_endpoint_class("authored_target_carrier", "background_or_unmapped_carrier")
        == "target_body_at_p0_relaxes_to_background_body_at_p1"
    )
    assert (
        _relation_endpoint_class("background_or_unmapped_carrier", "background_or_unmapped_carrier")
        == "background_body_split_preserved"
    )


def test_step34_audit_row_records_relation_change_metrics() -> None:
    row = _row(
        "peak_only_load",
        0.6,
        0.7,
        "authored_target_carrier",
        "background_or_unmapped_carrier",
    )

    out = _audit_row(row, "east_organelle_pressure_baffle")

    assert out["endpoint_body_transition_class"] == "target_body_at_p0_relaxes_to_background_body_at_p1"
    assert out["combined_peak_body_lineage_score"] == 0.6499999999999999
    assert out["deltas"]["body_target_overlap_p1_minus_p0"] == -0.1


def test_step34_summary_keeps_authored_best_non_promoting() -> None:
    step33 = {
        "verdict": "peak_body_perturbation_probe_mixed_non_promoting",
        "source_manifest": "manifest.json",
        "rows": [
            _row(
                "authored_mask_load",
                0.8,
                0.8,
                "background_or_unmapped_carrier",
                "background_or_unmapped_carrier",
            ),
            _row(
                "peak_body_union_load",
                0.6,
                0.6,
                "authored_target_carrier",
                "background_or_unmapped_carrier",
            ),
            _row(
                "active_null_body_load",
                0.5,
                0.5,
                "background_or_unmapped_carrier",
                "background_or_unmapped_carrier",
            ),
        ],
    }

    summary = _summarize(step33, "east_organelle_pressure_baffle")

    assert summary["verdict"] == "relation_change_audit_authored_mask_best_single_seed_non_promoting"
    assert summary["key_findings"]["authored_mask_best_combined_score"]
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]
