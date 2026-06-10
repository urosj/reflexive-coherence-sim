from __future__ import annotations

import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "experiments" / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import run_v21_readback_persistence_controls as wrapper  # noqa: E402


def test_build_forward_argv_injects_v21_sim_script_default() -> None:
    out = wrapper.build_forward_argv(["--run-id", "x", "--out-root", "outputs"])
    assert out[:2] == ["--sim-script", "simulations/active/simulation-v21-cuda.py"]


def test_build_forward_argv_preserves_explicit_sim_script() -> None:
    out = wrapper.build_forward_argv(
        [
            "--sim-script",
            "simulations/active/simulation-v19-cuda.py",
            "--run-id",
            "x",
        ]
    )
    assert out.count("--sim-script") == 1
    idx = out.index("--sim-script")
    assert out[idx + 1] == "simulations/active/simulation-v19-cuda.py"


def test_build_forward_argv_preserves_explicit_sim_script_equals_form() -> None:
    out = wrapper.build_forward_argv(
        [
            "--sim-script=simulations/active/simulation-v21-cuda.py",
            "--run-id",
            "x",
        ]
    )
    assert out[0] == "--sim-script=simulations/active/simulation-v21-cuda.py"
