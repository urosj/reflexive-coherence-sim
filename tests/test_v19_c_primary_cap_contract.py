from __future__ import annotations

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SIM_PATH = ROOT / "simulations" / "active" / "simulation-v19-cuda.py"


def test_v19_c_primary_path_has_no_fixed_upper_cap_clamp() -> None:
    text = SIM_PATH.read_text(encoding="utf-8")
    assert "torch.clamp_(C_tilde, min=C_min)" in text
    assert "torch.clamp_(C_tilde, min=C_min, max=C_" not in text
    assert "torch.clamp_(C, min=C_min)" in text
    assert 'C_primary_upper_cap_mode": "nonneg_only_primary"' in text
    # Emergency branch may still use upper cap for non-finite containment.
    assert "torch.clamp_(C_new, min=C_min, max=C_emergency_abs_cap)" in text
