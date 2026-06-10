from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_p18_campaign.py"


def test_v19_warning_demotes_claim_eligibility_without_forcing_stop_contract() -> None:
    text = RUNNER_PATH.read_text(encoding="utf-8")

    # 2A verdict-level warning demotion.
    assert "robustness_verdict_payload[\"claim_eligible\"] = bool(robustness_failure_code is None and n_warning == 0)" in text

    # 2D final authoritative surfaces preserve warning demotion and prevent late flip-back.
    assert "campaign_verdict_payload[\"claim_eligible\"] = bool(prior_claim_eligible and v19_run_validity_level == \"valid\")" in text
    assert "campaign_digest_payload[\"claim_eligible\"] = bool(" in text
    assert "v19_run_validity_level == \"valid\"" in text

    # Mapping helper contract keeps warning non-terminal.
    guard_text = (ROOT / "experiments" / "scripts" / "p19_guardrails.py").read_text(encoding="utf-8")
    assert '"validity_level": "warning"' in guard_text
    assert '"claim_eligible": False' in guard_text
    assert '"stop_pipeline": False' in guard_text
