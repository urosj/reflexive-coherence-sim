"""
Sweet-spot launcher for v16.

Runs `simulation-v16-cuda.py` with patched internal defaults:
  - kappa_grad = 2.0
  - metric_blend = 0.0225

CLI arguments are passed through unchanged.
"""

from pathlib import Path
import re
import sys


BASE_SCRIPT = Path(__file__).with_name("simulation-v16-cuda.py")


def _patch_defaults(src: str) -> str:
    src, n_kappa = re.subn(
        r"(?m)^(\s*kappa_grad\s*=\s*)([-+0-9.eE]+)\s*$",
        r"\g<1>2.0",
        src,
        count=1,
    )
    if n_kappa != 1:
        raise RuntimeError("Failed to patch kappa_grad in simulation-v16-cuda.py")

    src, n_blend = re.subn(
        r"(?m)^(\s*metric_blend\s*=\s*)([-+0-9.eE]+)\s*$",
        r"\g<1>0.0225",
        src,
        count=1,
    )
    if n_blend != 1:
        raise RuntimeError("Failed to patch metric_blend in simulation-v16-cuda.py")

    return src


def main() -> None:
    source = BASE_SCRIPT.read_text(encoding="utf-8")
    source = _patch_defaults(source)
    code = compile(source, str(BASE_SCRIPT), "exec")
    sys.argv = [str(BASE_SCRIPT)] + sys.argv[1:]
    globals_dict = {
        "__name__": "__main__",
        "__file__": str(BASE_SCRIPT),
        "__package__": None,
        "__cached__": None,
    }
    exec(code, globals_dict)


if __name__ == "__main__":
    main()
