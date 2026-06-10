import numpy as np

from experiments.scripts.p29_run_step7_replay_harness import _external_weighted_profile
from experiments.scripts.p30_run_step35_peak_body_preservation_test import (
    _active_margins,
    _profile_plan,
    _summary_from_rows,
)


def test_step35_profile_plan_marks_density_profile_external() -> None:
    target = np.zeros((4, 4), dtype=bool)
    body = np.zeros((4, 4), dtype=bool)
    body[1:3, 1:3] = True
    masks = {
        "peak": body,
        "body": body,
        "body_only": body,
        "active_null_body": ~body,
    }

    plan = _profile_plan("density_preserving_peak_body_load", target, masks)

    assert plan["harness_pulse_profile"] == "external_weighted_load"
    assert plan["requires_external_profile"]
    assert np.array_equal(plan["perturb_mask"], body)


def test_external_weighted_load_normalizes_inside_mask(tmp_path) -> None:
    raw = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)
    path = tmp_path / "weights.npz"
    np.savez_compressed(path, weight=raw)
    mask = np.array([[True, False], [True, False]])

    weights, meta = _external_weighted_profile(path, key="weight", mask=mask, shape=(2, 2))

    assert np.isclose(float(weights.sum()), 1.0)
    assert weights[0, 1] == 0.0
    assert np.isclose(float(weights[0, 0]), 0.25)
    assert np.isclose(float(weights[1, 0]), 0.75)
    assert meta["profile_source"] == "external_native_grid_weight_npz"


def _row(profile: str, seed: int, score: float, passed: bool = True) -> dict:
    return {
        "row_id": f"{profile}_{seed}",
        "profile_under_test": profile,
        "seed": seed,
        "peak_body_coupled": passed,
        "relation_class": "persistent_target_peak_on_background_body",
        "combined_peak_body_lineage_score": score,
        "step35_pass": passed,
        "peak_lineage": {"stable": passed, "lineage_score": score},
        "body_lineage": {"stable": passed, "lineage_score": score},
        "step35_audit": {"endpoint_body_transition_class": "background_body_split_preserved"},
    }


def test_step35_active_margin_compares_same_seed_against_active_null() -> None:
    rows = [
        _row("density_preserving_peak_body_load", 2701, 0.70),
        _row("active_null_body_load", 2701, 0.60),
        _row("density_preserving_peak_body_load", 2702, 0.50),
        _row("active_null_body_load", 2702, 0.49),
    ]

    out = _active_margins(rows, "density_preserving_peak_body_load", 0.05)

    assert out["margin_count"] == 2
    assert out["margin_pass_count"] == 1
    assert out["margins"][0]["target_minus_active_null"] == 0.09999999999999998


def test_step35_summary_promotes_density_candidate_only_with_seed_and_active_margin_support() -> None:
    rows = []
    for seed in (2701, 2702, 2703):
        rows.append(_row("density_preserving_peak_body_load", seed, 0.70))
        rows.append(_row("active_null_body_load", seed, 0.55))
        rows.append(_row("authored_mask_load", seed, 0.60))
    args = type("Args", (), {"active_margin": 0.05, "seeds": [2701, 2702, 2703]})()

    summary = _summary_from_rows(rows, __import__("pathlib").Path("manifest.json"), args)

    assert summary["verdict"] == "density_preserving_peak_body_preservation_candidate_non_promoting"
    assert summary["claim_boundary"]["no_p29_G_rung_evidence"]
