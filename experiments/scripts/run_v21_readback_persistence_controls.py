#!/usr/bin/env python3
"""Thin alias wrapper for readback persistence controls with a v21 default simulator."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

DEFAULT_SIM_SCRIPT = "simulations/active/simulation-v21-cuda.py"
LEGACY_ENTRYPOINT = Path(__file__).with_name("run_v19_readback_persistence_controls.py")


def _has_option(argv: list[str], *, option: str) -> bool:
    for token in argv:
        if token == option or token.startswith(f"{option}="):
            return True
    return False


def build_forward_argv(argv: list[str]) -> list[str]:
    forward = list(argv)
    if not _has_option(forward, option="--sim-script"):
        forward = ["--sim-script", DEFAULT_SIM_SCRIPT, *forward]
    return forward


def main(argv: list[str] | None = None) -> int:
    forward = build_forward_argv(list(sys.argv[1:] if argv is None else argv))
    cmd = [sys.executable, str(LEGACY_ENTRYPOINT), *forward]
    proc = subprocess.run(cmd, check=False)
    return int(proc.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
