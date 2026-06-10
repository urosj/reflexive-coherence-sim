# 16B - Rotations Runbook (Iteration-5 Matrix + Report Pack)

Companion to:
- `experiments/papers/16-Rotations-GapAndPlan.md`
- `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- `experiments/papers/16D-Rotations-ExperimentationLog-Iteration5.md`
- `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- `experiments/papers/16G-Rotations-UsersGuide.md`
- `experiments/papers/16H-Rotations-AgenticGuide.md`

This runbook is the canonical v1 workflow for Paper-16 Iteration-5 (sections 9, 10, 10A).

## 1) Canonical Presets (Section 10A)

Pinned presets are defined in:
- `experiments/scripts/rotation_v1_presets.py`

Exact pinned CLI strings:
- `seed_only`:
  - `--rotation-mode seed_only --rot-seed-kind ring --rot-seed-center auto_com --rot-seed-strength 1.0 --rot-seed-radius 0.32 --rot-seed-width 0.03`
- `warmup_vortex`:
  - `--rotation-mode warmup_vortex --rot-warmup-steps 200 --rot-warmup-ramp 20 --rot-warmup-decay 20 --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`
- `reflexive_gradC`:
  - `--rotation-mode reflexive_gradC --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05`
- `reflexive_J2_memory`:
  - `--rotation-mode reflexive_J2_memory --rot-cap-speed auto --rot-omega 0.5 --rot-sigma 0.05 --rot-memory-gamma 0.05`

## 2) Full Matrix Pack (Canonical)

Default canonical pack command:

```bash
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Default pack behavior:
- simulator lane: `simulations/active/simulation-v17-cuda.py`
- conditions: `blob`, `cell-4`, `cell-1`
- matrix families: baseline + R1a + R1b + R2 (+ optional R2B via `INCLUDE_R2B=1`)
- branch policy: strict envelope equality across baseline/rb/rb2 (rotation mismatch opt-out is explicit and off by default)
- fixed solver policy: `--closure-mode soft --nonlocal-mode off --domain-mode fixed`

Prerequisites for default conditions:
- `outputs/landscapes/cell-4-nx512/init_field.npz`
- `outputs/landscapes/cell-1-nx512/init_field.npz`

If compiled fields are unavailable, override conditions (for example `CONDITIONS=blob`) or build fields first via Paper-15 workflows.

## 3) Smoke Matrix Pack (Fast)

```bash
PYTHON_BIN=./venv/bin/python \
NX=64 NY=64 STEPS=12 SNAPSHOT_INTERVAL=6 \
CONDITIONS=blob \
WARMUP_STEPS=8 OMEGAS=0.5 SIGMAS=0.05 MEMORY_GAMMAS=0.05 \
INCLUDE_R2B=1 \
OUT_DIR=outputs/v17-iter5-rotation-matrix-smoke3 \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

## 4) Direct Python Entry Points

Matrix runner:

```bash
python experiments/scripts/run_rotation_iteration5_matrix.py \
  --python-bin ./venv/bin/python \
  --sim-script simulations/active/simulation-v17-cuda.py \
  --out-dir outputs/v17-iter5-rotation-matrix
```

Summarizer (re-run only report generation from manifest):

```bash
python experiments/scripts/summarize_rotation_iteration5.py \
  --manifest-json outputs/v17-iter5-rotation-matrix/matrix_manifest.json \
  --out-dir outputs/v17-iter5-rotation-matrix/summary
```

## 5) Expected Artifacts

At output root:
- `matrix_manifest.json`
- `iteration5_run_ledger.json`
- `iteration5_run_ledger.tsv`
- `runs/<condition>/<case_id>/.../scores.json`
- `logs/*.log`

At summary root:
- `comparison_metrics.tsv`
- `comparison_summary.json`
- `comparison_summary.md`
- `comparison_panel.png`
- `threshold_default_manifest.json`

Reporting rule:
- rows with `frg_envelope_clean=false` are non-attributable and must be rendered as `n/a (envelope-dirty)` (and `null` in machine-readable attributable fields).

Ledger schema highlights (for acceptance evidence):
- `run_id`, `tier`, `cell_id`, `envelope_hash`, `rotation_config_hash`
- `frg_envelope_clean`, `non_implosion_pass`, `forcing_like`, `rot_cfl_status_rb`
- `rotation_config_json_rb`, `packet_dir`

## 6) Contract Tests

```bash
python -m pytest -q \
  tests/test_rotation_iteration5_contract.py \
  tests/test_rotation_hash_canonicalization.py \
  tests/test_rotation_envelope_verifier_contract.py
```
