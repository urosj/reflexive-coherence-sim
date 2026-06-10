from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RUNNER_PATH = ROOT / "experiments" / "scripts" / "run_p18_campaign.py"


def _function_block(text: str, fn_name: str) -> str:
    marker = f"def {fn_name}("
    start = text.find(marker)
    if start < 0:
        raise AssertionError(f"Missing function: {fn_name}")
    next_def = text.find("\ndef ", start + len(marker))
    return text[start:] if next_def < 0 else text[start:next_def]


def test_v19_allowlist_hard_error_is_enforced_in_1c_2a_2d() -> None:
    text = RUNNER_PATH.read_text(encoding="utf-8")

    baseline_block = _function_block(text, "_evaluate_baseline_health")
    assert "failed_claim_gate_allowlist" in baseline_block

    robustness_block = _function_block(text, "_phase_robustness")
    assert "failed_claim_gate_allowlist" in robustness_block

    operator_block = _function_block(text, "_phase_operator_diagnostics")
    assert "failed_claim_gate_allowlist" in operator_block
