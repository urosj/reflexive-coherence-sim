from pathlib import Path

from experiments.scripts.p30_build_step17_background_bridge_synthesis import _bridge_synthesis


def test_step17_blocks_uniform_background_when_no_contraction() -> None:
    step15 = {
        "verdict": "background_history_bridge_emitted_non_promoting",
        "rows": [{"bridge_outcome_class": "broad_mask_growth_without_contraction"}],
    }
    step16 = {
        "verdict": "full_p29_replay_background_control_bridge_emitted_non_promoting",
        "rows": [
            {
                "background_floor": 0.25,
                "full_replay_outcome_class": "full_replay_background_or_auxiliary_takeover",
            }
        ],
    }
    summary = _bridge_synthesis(step15, step16, Path("step15.json"), Path("step16.json"))
    assert summary["verdict"] == "uniform_background_not_sufficient_structured_substrate_required"
    assert summary["frozen_findings"]["uniform_background_floors_are_not_primary_path"] is True
    assert summary["next_branch"]["step"] == "Step 18 - Structured Support Substrate Probe"


def test_step17_recognizes_background_floor_contraction_if_present() -> None:
    step15 = {"verdict": "x", "rows": []}
    step16 = {
        "verdict": "x",
        "rows": [
            {
                "background_floor": 0.10,
                "full_replay_outcome_class": "full_replay_pocket_contraction",
            }
        ],
    }
    summary = _bridge_synthesis(step15, step16, Path("step15.json"), Path("step16.json"))
    assert summary["verdict"] == "uniform_background_floor_recovered_pocket_contraction"
    assert summary["frozen_findings"]["uniform_background_floors_are_not_primary_path"] is False
