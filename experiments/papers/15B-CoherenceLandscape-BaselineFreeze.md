# 15B — Coherence Landscape Iteration-1 Baseline Freeze

Companion to:
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`

This freeze defines the baseline comparison envelope used before compiled landscapes are introduced.

## Frozen Baseline Profile

Use one aligned profile across all target lanes (`v12-cuda` .. `v16-cuda`):

- `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`
- `headless_steps=2000`
- `snapshot_interval=50`
- `storage_mode=memory`
- `fps=10`, `animate_interval=100`

Lane-specific policy for parity:
- `v14`: fixed soft-closure knobs (`closure_softness=0.6`, `spark_softness=0.08`, `collapse_softness=0.5`)
- `v15`: `closure_mode=soft` with same soft-closure knobs
- `v16`: `closure_mode=soft`, `nonlocal_mode=off`, `domain_mode=fixed`

## Locked Metric Envelope (Paper-14 Bridge)

Paper-14-style read-back thresholds are locked in:

- `experiments/scripts/landscape_readback_thresholds.json`

This includes:
- `OCR_active_min`
- `FRG1_min`, `FRG2_min`
- `FRG_saturation_ratio_min`
- `LCE_auc_min`
- `DeltaRLI_auc_abs_min` (nontrivial RLI gate for Paper-15 comparisons)

## Canonical Artifact Layout

Baseline run root:
- `outputs/p15-iter1-baseline/`

Per-lane artifacts:
- `outputs/p15-iter1-baseline/<lane>/run.log`
- `outputs/p15-iter1-baseline/<lane>/tail.txt`
- `outputs/p15-iter1-baseline/<lane>/headless_done.txt`
- `outputs/p15-iter1-baseline/<lane>/simulation_output.mp4` (or `.gif`)

Root-level summary artifacts:
- `outputs/p15-iter1-baseline/run_manifest.json`
- `outputs/p15-iter1-baseline/readback_thresholds_locked.json`
- `outputs/p15-iter1-baseline/baseline_summary.tsv`

## Command

```bash
bash experiments/scripts/run_landscape_iteration1_baselines.sh
```

This script is the canonical freeze runner for Iteration 1 section-0 completion.
