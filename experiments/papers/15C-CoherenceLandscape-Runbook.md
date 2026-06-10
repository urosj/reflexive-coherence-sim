# 15C — Coherence Landscape Runbook (Build -> Detect -> Run -> Score)

Companion to:
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- `experiments/papers/15G-CoherenceLandscape-UsersGuide.md`

This is the canonical v1 workflow for Paper-15 landscape experiments.

## 1) Validate Specs

```bash
python experiments/scripts/validate_landscape_spec.py
```

Canonical specs:
- `configs/landscapes/cell-0.json`
- `configs/landscapes/cell-1.json`
- `configs/landscapes/cell-2.json`
- `configs/landscapes/cell-3.json`
- `configs/landscapes/cell-4.json`

## 2) Compile and Detectability Gate

Single family:

```bash
python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/cell-4.json \
  --nx 512 --ny 512 --dx 0.1 \
  --out outputs/landscapes/cell-4

python experiments/scripts/check_landscape_detectability.py \
  --init-field outputs/landscapes/cell-4/init_field.npz \
  --spec configs/landscapes/cell-4.json \
  --family cell-4 \
  --strict
```

Canonical packed compile+gate:

```bash
bash experiments/scripts/run_landscape_iteration2_build_pack.sh
```

## 3) Offline K Diagnostics

Single artifact:

```bash
python experiments/scripts/analyze_landscape_k_terms.py \
  --init-field outputs/landscapes/cell-4/init_field.npz \
  --spec configs/landscapes/cell-4.json \
  --out outputs/landscapes/cell-4/k-diagnostics \
  --strict
```

Canonical family batch:

```bash
bash experiments/scripts/run_landscape_iteration4_k_diagnostics.sh
```

## 4) Loader/Provenance Smoke Across Lanes

```bash
bash experiments/scripts/run_landscape_iteration3_loader_smoke.sh
```

This validates default/blob parity and compiled-field load path for `v12`..`v16`.

## 5) Efficacy Pack (Suite A default, claim-grade path)

Run aligned Tier-B sweeps for `blob` and compiled `Cell-0..Cell-4` with fixed solver constants.
Suite A is the default/claim path:
- `frg_suite = A`
- beta triplet: `(beta_rb_baseline, beta_rb, frg_beta2) = (0.0, 1.0, 2.0)`

```bash
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
```

Primary outputs:
- `outputs/p15-iter5-efficacy/run_manifest.json`
- `outputs/p15-iter5-efficacy/runs/<condition>/.../scores.json`
- `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
- `outputs/p15-iter5-efficacy/summary/comparison_panel.png`
- `outputs/p15-iter5-efficacy/summary/comparison_summary.md`

## 5A) Optional Suite B gain-stability check (local controllability)

Use Tier-C when you need local gain-stability around an operating point.
Default Suite B operating-point triplet:
- `beta_triplet = [1.0, 1.1, 1.2]` from `beta_star=1.0`, `beta_delta=0.1`

```bash
python experiments/scripts/run_readback_tierC.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --python-bin ./venv/bin/python \
  --seed 1 --nx 512 --ny 512 --dx 0.1 \
  --steps 500 --snapshot-interval 20 --storage-mode memory \
  --beta-star 1.0 --beta-delta 0.1 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-suiteB-cell-4 \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/landscapes/cell-4/init_field.npz --init-field-key C0 --init-flux-hints off"
```

Primary Suite-B artifacts:
- `outputs/p15-suiteB-cell-4/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteB-cell-4/simulation-v16-cuda/seed-1/scores_B.json`
- `outputs/p15-suiteB-cell-4/simulation-v16-cuda/seed-1/report_B.md`

## 6) Threshold Sources and Interpretation

- Tier-B internal thresholds (OCR/FRG/LCE decision): `experiments/scripts/readback_thresholds.json`
- Paper-15 comparison gates (including `FRG1/FRG2` split + `DeltaRLI`): `experiments/scripts/landscape_readback_thresholds.json`
- Suite A strict efficacy interpretation is claim-grade (`decision_strict`, `paper15_effective`).
- Suite B interpretation is gain-stability (`decision_gain_stability`) with local normalized target `FRG_ratio_B ~= 1`.
- Suite B OCR is informational only; do not use Suite B OCR to claim Paper-15 strict efficacy.

Suite contract fields to keep in summaries:
- always: `frg_suite`, `beta_triplet`, `ocr_mask_source`, `ocr_mask_q`, `thresholds_source`
- Suite A: `decision_strict`, strict margins
- Suite B: `decision_gain_stability`, `FRG_ratio_B`, gain-stability margins

Always archive the exact threshold files used with each output pack.
Never mix Suite A and Suite B rows in one table; publish separate sections/tables grouped by `frg_suite`.

## 7) Canonical Repro Commands

From repository root:

```bash
python -m pytest -q \
  tests/test_landscape_spec_contract.py \
  tests/test_landscape_compiler_contract.py \
  tests/test_landscape_compiler_geometry.py \
  tests/test_landscape_compiler_golden.py \
  tests/test_landscape_detectability_contract.py \
  tests/test_landscape_loader_contract.py \
  tests/test_init_field_loader.py \
  tests/test_landscape_k_diagnostics_contract.py \
  tests/test_readback_frg_suites_contract.py
```

This runbook is versioned for the v1 landscape compiler path only.
