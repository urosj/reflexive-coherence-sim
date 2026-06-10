# P18 Simulator Environment Notes

## Runtime requirements

- CUDA-capable machine for `--execution-backend simulator`.
- Python environment with simulator dependencies (default wrappers use `./venv/bin/python` when present).

## Running on CUDA

When using simulator mode, execute outside restrictive sandboxing so CUDA and device runtime are available.

## Determinism expectations

- `1D` is the determinism gate.
- Row-result hash and report comparisons use normalized payloads to ignore non-semantic path/timestamp noise.
- If `1D` fails under simulator mode, inspect `campaign/reports/1D.failure.json` and rerun logs before changing policies.

## Family comparability note

- Device/runtime determinism checks are necessary but not sufficient for cross-family comparability.
- Treat `v18` and `v19` as separate result families unless compare policy explicitly opts in.
- For v19 guard/calibration semantics, read `experiments/papers/19-ScaleFreeVariables-GapAndPlan.md` and `experiments/papers/19A-ScaleFreeVariables-ImplementationChecklist.md`.

## Output hygiene

- Use fresh output roots (wrappers do this by default).
- Keep animation disabled unless explicitly needed for debugging, or force per-row output paths.
- Replay artifacts are per-row (`replay_row.sh`, `replay_row.cmd.json`) and should be executed without reusing original row output dirs.
