#!/usr/bin/env python3
"""Run simulation-v22-cuda.py with deterministic Torch/JIT backend controls."""

from __future__ import annotations

import os
import runpy
import sys
from pathlib import Path


os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")

import torch  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
SIM = ROOT / "simulations/active/simulation-v22-cuda.py"


def _call_jit_switch(name: str, value: bool) -> str:
    fn = getattr(torch._C, name, None)
    if fn is None:
        return "unavailable"
    try:
        fn(bool(value))
    except Exception as exc:  # pragma: no cover - diagnostic path only
        return f"error:{type(exc).__name__}:{exc}"
    return "set"


def main() -> int:
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False
    profiling_executor = _call_jit_switch("_jit_set_profiling_executor", False)
    profiling_mode = _call_jit_switch("_jit_set_profiling_mode", False)
    print(
        "[P30_BACKEND_CONTROL] "
        f"deterministic_algorithms={torch.are_deterministic_algorithms_enabled()} "
        f"cudnn.benchmark={torch.backends.cudnn.benchmark} "
        f"cuda.matmul.allow_tf32={torch.backends.cuda.matmul.allow_tf32} "
        f"cudnn.allow_tf32={torch.backends.cudnn.allow_tf32} "
        f"float32_matmul_precision={getattr(torch, 'get_float32_matmul_precision', lambda: 'n/a')()} "
        f"cublas_workspace_config={os.environ.get('CUBLAS_WORKSPACE_CONFIG', '')} "
        f"jit_profiling_executor={profiling_executor} "
        f"jit_profiling_mode={profiling_mode}"
    )
    sys.argv = [str(SIM), *sys.argv[1:]]
    runpy.run_path(str(SIM), run_name="__main__")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
