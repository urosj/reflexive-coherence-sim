#!/usr/bin/env python3
"""Run simulation-v22-cuda.py with Torch TF32 disabled before import."""

from __future__ import annotations

import runpy
import sys
from pathlib import Path

import torch


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations/active/simulation-v22-cuda.py"


def main() -> int:
    torch.backends.cuda.matmul.allow_tf32 = False
    torch.backends.cudnn.allow_tf32 = False
    if hasattr(torch, "set_float32_matmul_precision"):
        torch.set_float32_matmul_precision("highest")
    print(
        "[P30_TF32_CONTROL] "
        f"cuda.matmul.allow_tf32={torch.backends.cuda.matmul.allow_tf32} "
        f"cudnn.allow_tf32={torch.backends.cudnn.allow_tf32} "
        f"float32_matmul_precision={getattr(torch, 'get_float32_matmul_precision', lambda: 'n/a')()}"
    )
    sys.argv = [str(SIM), *sys.argv[1:]]
    runpy.run_path(str(SIM), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
