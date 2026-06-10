# Simulations Layout

Canonical simulator paths live under:
- `simulations/active/`: maintained CUDA lanes (`simulation-v12-cuda.py` to `simulation-v23-cuda.py`) plus adaptive voxel CPU/reference lanes (`simulation-voxel-v1.py` to `simulation-voxel-v8.py`).
- `simulations/legacy/`: historical/archival lanes kept for provenance.
- `simulations/helpers/`: shared runtime helpers (for example `vispy_viewer.py`, `init_field_loader.py`, `readback_hooks.py`).

Path policy:
- Use canonical paths only (for docs, scripts, and automation).
- Root-level `simulation-*.py` aliases were removed.

Quick run examples:
- v23 scalar-pair feedback extension help:
  - `python simulations/active/simulation-v23-cuda.py --help`
- adaptive voxel reference help:
  - `python simulations/active/simulation-voxel-v8.py --help`
- v16 help:
  - `python simulations/active/simulation-v16-cuda.py --help`
- v16 best-feature interactive run:
  - `python simulations/active/simulation-v16-cuda.py --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50`
- v16 best-feature headless run:
  - `python simulations/active/simulation-v16-cuda.py --headless --headless-steps 2000 --nx 1024 --ny 1024 --dx 0.1 --seed 1 --storage-mode disk --snapshot-interval 50 --closure-mode soft --nonlocal-mode on --operator-diagnostics --operator-diagnostics-interval 10 --domain-mode adaptive --domain-adapt-strength 0.30 --domain-adapt-interval 50`
- v15 headless baseline:
  - `python simulations/active/simulation-v15-cuda.py --headless --headless-steps 2000 --nx 1024 --ny 1024 --dx 0.1 --seed 1 --storage-mode disk --snapshot-interval 50 --closure-mode soft`

Notes:
- `simulations/active/simulation-v12-cuda.py` through `simulations/active/simulation-v23-cuda.py` are CUDA-preferred and fall back to CPU when CUDA is unavailable.
- `simulation-v22-cuda.py` is frozen for existing P24-P30 evidence. New scalar-pair feedback work uses the backward-compatible `simulation-v23-cuda.py` lane.
- `simulation-voxel-v1.py` through `simulation-voxel-v8.py` are Paper-31 adaptive finite-volume prototypes. They are substrate-capacity diagnostics, not the final full-capacity RC runtime.
- CPU fallback works, but large runs are much slower than CUDA.
