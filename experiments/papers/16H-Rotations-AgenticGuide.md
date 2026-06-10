# 16H - Rotations Agentic Guide

Date: 2026-02-23

Companion to:
- `experiments/papers/16G-Rotations-UsersGuide.md`
- `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- `experiments/papers/16B-Rotations-Runbook.md`

## Purpose

Execution guide for agent requests such as:
- run a Paper-16 rotation matrix pack,
- compare baseline vs rotation on one cell,
- validate `9.5-A` evidence rows from existing artifacts.

## Agent input contract

Collect/infer before running:
- `mode`: `matrix`, `summarize`, or `inspect`
- `out_dir` (output root)
- `conditions` (for matrix mode)
- `steps`, `nx`, `ny`, `dx`, `seed`
- `sim_script` (default `simulations/active/simulation-v17-cuda.py`)
- `common_sim_extra_args` (default fixed profile unless user overrides)
- claim policy:
  - strict envelope clean required
  - mismatch-allowed rows are non-claim

## Agent rules

1. Use canonical scripts only:
- `experiments/scripts/run_rotation_iteration5_pack.sh`
- `experiments/scripts/run_rotation_iteration5_matrix.py`
- `experiments/scripts/summarize_rotation_iteration5.py`
- `experiments/scripts/run_readback_tierC.py` (targeted per-case diagnostics)

2. Preserve strict policy by default:
- do not pass `--rotation-mode-mismatch-allowed` unless user explicitly requests diagnostic rerun.

3. For claim rows, report required fields:
- `cell_id`, `envelope_hash`, `case_id`, `rotation_mode`
- `rotation_config_hash`, `frg_envelope_clean`
- `forcing_like`, `rot_cfl_status_rb`, `non_implosion_pass`
- `decision_strict`, `FRG_ratio_B`

4. Keep suite semantics clear:
- `decision_strict` for claim-grade checks
- `decision_gain_stability` for local diagnostic context

## Mode A - Matrix execution

Canonical command:

```bash
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Historical-envelope replay examples (Paper-15/16 continuity):

```bash
# cell-1 adaptive, nonlocal=off (historical envelope family)
PYTHON_BIN=./venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1 \
CONDITIONS='cell-1=outputs/landscapes/cell-1-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode off --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh

# cell-4 adaptive, nonlocal=on (historical prior-imploder family)
PYTHON_BIN=./venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1 \
CONDITIONS='cell-4=outputs/landscapes/cell-4-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode on --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

Typical parameterized run:

```bash
PYTHON_BIN=./venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-custom \
CONDITIONS='cell-1=outputs/landscapes/cell-1-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode off --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

## Mode B - Re-summarize existing manifest

```bash
./venv/bin/python experiments/scripts/summarize_rotation_iteration5.py \
  --manifest-json <OUT_DIR>/matrix_manifest.json \
  --out-dir <OUT_DIR>/summary
```

## Mode C - Inspect existing runs for claim evidence

Read:
- `<OUT_DIR>/summary/comparison_metrics.tsv`
- `<OUT_DIR>/summary/comparison_summary.json`
- `<OUT_DIR>/iteration5_run_ledger.tsv`

Then output:
1. strict-clean eligible rows
2. baseline vs candidate comparisons by envelope hash
3. pass/fail against requested policy (for example `9.5-A`)

Complete comparison fields (readback + persistence proxies) to report from `summary/comparison_metrics.tsv`:
- readback: `OCR_active`, `FRG1`, `FRG2`, `FRG_ratio` (`FRG2/FRG1`), `LCE_C_auc`, `DeltaRLI_auc`, `decision_strict`
- persistence/morphology proxies: `R_tail_over_init`, `A_tail_over_init`, `p2r_tail_over_init`, `core_mass_frac_tail`, `ringness_tail`, `non_implosion_pass`
- safety/provenance: `frg_envelope_clean`, `forcing_like`, `rot_cfl_status_rb`, `rotation_config_hash`, `envelope_hash`

Note on Paper-13-style persistence:
- the matrix summarizer reports morphology/persistence proxies above.
- if full Paper-13 score composites are required (`score_org`, identity/mass CV families), run the separate persistence scoring workflow on per-run field artifacts and join by `run_id`/`rotation_config_hash`.

## Interpretation template (agent response)

1. Run identity:
- output root, simulator, envelope controls

2. Completeness:
- manifest present, summary present, row count

3. Claim table:
- compact rows with required fields above

4. Decision:
- accepted/rejected for requested criterion
- exact reason (for example envelope dirty, forcing-like, CFL fail, no baseline comparison)

5. Caveat:
- single-basin vs multi-basin scope

## Prompt templates

Matrix run:

```text
Use experiments/papers/16H-Rotations-AgenticGuide.md.
Mode: matrix.
Run a cell-1 only adaptive envelope rotation matrix with strict policy.
Return commands and comparison_metrics.tsv rows used for decision.
```

Inspection only:

```text
Use experiments/papers/16H-Rotations-AgenticGuide.md.
Mode: inspect.
Evaluate outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1 against 9.5-A.
Return one baseline row and one primary rotation witness row with full safety fields.
```

## Notes

- If CUDA is unavailable in the current runtime, run on approved GPU host and keep same artifact contract.
- Do not invent new scoring fields; use emitted packet/schema fields only.
