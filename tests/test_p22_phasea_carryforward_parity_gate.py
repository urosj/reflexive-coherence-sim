from __future__ import annotations

import subprocess
import sys
from pathlib import Path
import pytest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import p22_phasea_carryforward_parity_gate as phasea  # noqa: E402


def test_phasea_legacy_full_source_parity_guard_is_historical() -> None:
    v21_path = ROOT / "simulations/active/simulation-v21-cuda.py"
    v22_path = ROOT / "simulations/active/simulation-v22-cuda.py"
    v21_source = v21_path.read_text(encoding="utf-8")
    v22_source = v22_path.read_text(encoding="utf-8")

    with pytest.raises(ValueError, match="Phase-A unchanged-PDE guard failed"):
        phasea._assert_legacy_pde_source_hash_unchanged(v21_source, v22_source)


def test_phasea_current_pde_guard_normalizes_v22_witness_event_instrumentation() -> None:
    v21_path = ROOT / "simulations/active/simulation-v21-cuda.py"
    v22_path = ROOT / "simulations/active/simulation-v22-cuda.py"
    v21_source = v21_path.read_text(encoding="utf-8")
    v22_source = v22_path.read_text(encoding="utf-8")

    phasea._assert_pde_unchanged(v21_source, v22_source)


def test_phasea_script_emits_contract_and_gate(tmp_path: Path) -> None:
    out_root = tmp_path / "p22-phasea"
    cmd = [
        str(ROOT / "venv/bin/python"),
        str(ROOT / "experiments/scripts/p22_phasea_carryforward_parity_gate.py"),
        "--out-root",
        str(out_root),
    ]
    proc = subprocess.run(cmd, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, check=False)
    assert proc.returncode == 0, proc.stdout
    assert (out_root / "reports" / "p22_explore_compatibility_contract_v1.json").exists()
    assert (out_root / "reports" / "p22_phasea_carryforward_parity_gate_v1.json").exists()
