from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_p18_campaign.py"
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_p18_campaign  # noqa: E402


def test_runtime_provenance_emits_identity_fields_for_v19_claim_lane() -> None:
    text = RUNNER_PATH.read_text(encoding="utf-8")
    for key in (
        '"sim_script_name":',
        '"sim_script_hash":',
        '"sim_version":',
        '"sim_family":',
        '"guard_schema_version":',
    ):
        assert key in text
    assert '"runtime_provenance": backend_payload.get("runtime_provenance") or {}' in text


def test_payload_identity_helper_requires_and_matches_lock_identity() -> None:
    expected = {
        "sim_family": "v19",
        "sim_version": "v19",
        "sim_script": "simulations/active/simulation-v19-cuda.py",
        "sim_script_name": "simulation-v19-cuda.py",
        "sim_script_hash": "abc123",
    }
    run_p18_campaign._assert_payload_sim_identity(
        payload={"sim_identity": dict(expected)},
        expected=expected,
        label="artifact.json",
        failure_code="failed_identity_contract",
    )
    with pytest.raises(run_p18_campaign.CampaignError, match="missing required sim_identity payload"):
        run_p18_campaign._assert_payload_sim_identity(
            payload={},
            expected=expected,
            label="artifact.json",
            failure_code="failed_identity_contract",
        )
    with pytest.raises(run_p18_campaign.CampaignError, match="sim_identity.sim_script_hash mismatch"):
        run_p18_campaign._assert_payload_sim_identity(
            payload={
                "sim_identity": {
                    **expected,
                    "sim_script_hash": "def456",
                }
            },
            expected=expected,
            label="artifact.json",
            failure_code="failed_identity_contract",
        )
