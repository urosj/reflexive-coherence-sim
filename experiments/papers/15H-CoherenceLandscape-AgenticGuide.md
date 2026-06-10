# 15H — Coherence Landscape Agentic Guide

Date: 2026-02-16

Companion to:
- `experiments/papers/15G-CoherenceLandscape-UsersGuide.md`
- `experiments/papers/15F-CoherenceLandscape-AgenticParameterExplorationProtocol.md`
- `experiments/papers/15E-CoherenceLandscape-ExperimentationLog-Iteration5.md`

## Purpose

This guide defines how an agent should execute user requests of the form:
- "Use this coherence landscape and visualize it."
- "Run analysis for `N` steps on `X x Y` grid and interpret results."

It supports both inputs:
- `LandscapeSpec` JSON (for example `configs/landscapes/cell-4.json`)
- precompiled `init_field.npz`

## Agent input contract

The agent should collect or infer these fields before running:

- `mode`: `visualize` or `analyze`
- `input_type`: `spec` or `init_field`
- `input_path`: path to spec JSON or `init_field.npz`
- `frg_suite`: `A` or `B` (default `A`)
- `nx`, `ny`, `dx`
- `steps` (required for `analyze`; optional for `visualize`)
- `seed` (default `1`)
- `sim_script` (default `simulations/active/simulation-v16-cuda-sweetspot.py`)
- `out_root` (default under `outputs/`)
- Suite A beta triplet (Tier-B engine defaults):
  - `beta_rb_baseline` (default `0.0`)
  - `beta_rb` (default `1.0`)
  - `frg_beta2` (default `2.0`)
- Suite B operating-point betas (Tier-C wrapper defaults):
  - `beta_star` (default `1.0`)
  - `beta_delta` (default `0.1`)

Optional:
- `family` (`cell-0..cell-4`) for detectability assertions when known
- solver flags override (default keep fixed profile):
  - `--closure-mode soft --nonlocal-mode off --domain-mode fixed`
- Suite safety rule:
  - never mix Suite A and Suite B outputs in the same summary table; group all analysis by `frg_suite`.

## Agent execution rules

1. If input is `spec`, run:
- spec validation,
- compile,
- detectability gate (strict when family is provided).

2. If input is `init_field`, run:
- detectability gate when `spec` + `family` are also provided,
- otherwise continue with a warning that family-level gate was skipped.

3. For claim-grade analysis, always use strict thresholds:
- `experiments/scripts/landscape_readback_thresholds.json`
- 15H must use this thresholds file unless explicitly overridden; any override must be reported alongside `thresholds_source`.

4. Always report:
- exact commands executed,
- artifact paths,
- `frg_suite`,
- beta triplet used,
- `ocr_mask_source`, `ocr_mask_q`,
- `thresholds_source`.

5. Decision reporting is suite-specific:
- Suite A (`frg_suite="A"`): report strict fields (`decision_strict`, `paper15_effective`) and strict failures/margins when strict fails.
- Suite B (`frg_suite="B"`): packet must include `beta_star`, `beta_delta`, `beta_triplet`; interpret local linearity as `FRG_ratio_B ~= 1`; report gain-stability decision and margins.

6. Suite separation behavior:
- if both suites exist in one output root, emit two separate tables/sections (`Suite A`, `Suite B`) and never merge their rows.

## One-command wrapper (recommended)

Use:
- `experiments/scripts/run_landscape_agent_request.sh`

This wrapper executes the 15H flow directly and writes:
- `request_manifest.json`
- logs (`validate_spec.log`, `compile.log`, `detectability.log`, `visualize.log` or `analyze.log`)
- mode artifacts (`visualization/`, `analysis/.../scores.json`, or `analysisB/.../tierC_scores.json`)
- `analysis_interpretation.md` (analyze mode)

Example:

```bash
bash experiments/scripts/run_landscape_agent_request.sh \
  --mode analyze \
  --input-type spec \
  --input-path configs/landscapes/cell-3.json \
  --family cell-3 \
  --nx 128 --ny 128 --dx 0.1 \
  --steps 200 \
  --seed 1 \
  --out-root outputs/p15-agent-analysis-cell3
```

## Mode A — Visualization workflow

Goal: generate quick visual artifacts for the provided landscape.

### A1) If input is spec

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py --spec "${SPEC}"

./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec "${SPEC}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --out "${OUT_ROOT}/compiled" \
  --preview
```

Primary artifacts:
- `${OUT_ROOT}/compiled/init_field.npz`
- `${OUT_ROOT}/compiled/meta.json`
- `${OUT_ROOT}/compiled/preview.png`

### A2) Dynamic simulator visualization (spec or init field)

```bash
./venv/bin/python simulations/active/simulation-v16-cuda-sweetspot.py \
  --headless \
  --headless-steps "${STEPS:-200}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --seed "${SEED:-1}" \
  --snapshot-interval 20 \
  --storage-mode memory \
  --closure-mode soft --nonlocal-mode off --domain-mode fixed \
  --init-mode field \
  --init-field "${INIT_FIELD}" \
  --init-field-key C0 \
  --init-flux-hints off
```

Primary artifact (written in repo root by simulator):
- `simulation_output.mp4` (or `.gif`)

Recommended post-step:
- move exported animation into `${OUT_ROOT}/visualization/`.

## Mode B — Analysis workflow (`N` steps on `X x Y`)

Default analysis path is Suite A via Tier-B (backward-compatible strict scoring). Suite B uses Tier-C for local gain-stability.

### B1) Prepare field from spec (if needed)

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py --spec "${SPEC}"

./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec "${SPEC}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --out "${OUT_ROOT}/compiled"
```

Set `INIT_FIELD="${OUT_ROOT}/compiled/init_field.npz"`.

### B2) Optional detectability gate (recommended)

```bash
./venv/bin/python experiments/scripts/check_landscape_detectability.py \
  --init-field "${INIT_FIELD}" \
  --spec "${SPEC}" \
  --family "${FAMILY}" \
  --strict
```

### B3A) Run Suite A via Tier-B (default)

```bash
./venv/bin/python experiments/scripts/run_readback_tierB.py \
  --sim-script "${SIM_SCRIPT:-simulations/active/simulation-v16-cuda-sweetspot.py}" \
  --python-bin ./venv/bin/python \
  --seed "${SEED:-1}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --steps "${STEPS}" \
  --snapshot-interval 20 \
  --storage-mode memory \
  --beta-rb-baseline 0.0 \
  --beta-rb 1.0 \
  --frg-beta2 2.0 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir "${OUT_ROOT}/analysis" \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field ${INIT_FIELD} --init-field-key C0 --init-flux-hints off"
```

Primary artifacts:
- `${OUT_ROOT}/analysis/simulation-v16-cuda-sweetspot/seed-${SEED}/scores.json`
- `${OUT_ROOT}/analysis/simulation-v16-cuda-sweetspot/seed-${SEED}/report.md`

### B3B) Run Suite B via Tier-C (gain stability)

```bash
./venv/bin/python experiments/scripts/run_readback_tierC.py \
  --sim-script "${SIM_SCRIPT:-simulations/active/simulation-v16-cuda-sweetspot.py}" \
  --python-bin ./venv/bin/python \
  --seed "${SEED:-1}" \
  --nx "${NX}" --ny "${NY}" --dx "${DX}" \
  --steps "${STEPS}" \
  --snapshot-interval 20 \
  --storage-mode memory \
  --beta-star 1.0 \
  --beta-delta 0.1 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir "${OUT_ROOT}/analysisB" \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field ${INIT_FIELD} --init-field-key C0 --init-flux-hints off"
```

Primary artifacts:
- `${OUT_ROOT}/analysisB/simulation-v16-cuda-sweetspot/seed-${SEED}/tierC_scores.json`
- `${OUT_ROOT}/analysisB/simulation-v16-cuda-sweetspot/seed-${SEED}/scores_B.json`
- `${OUT_ROOT}/analysisB/simulation-v16-cuda-sweetspot/seed-${SEED}/report_B.md`

## Interpretation contract (what the agent must return)

For `analyze`, the agent response must include:

1. Run envelope:
- `nx`, `ny`, `dx`, `steps`, `seed`, solver flags, input path.
- `frg_suite`
- beta triplet actually used.

2. Provenance fields:
- `ocr_mask_source`, `ocr_mask_q`
- `thresholds_source`

3. Suite A core metrics (`frg_suite="A"`):
- `OCR_active_median_rb` (or alias `OCR_active_A`)
- `FRG1_A`, `FRG2_A`, `FRG_ratio_A`
- `FRG_inc_1to2`
- `LCE_C_auc`
- `DeltaRLI_auc`
- decisions: `decision_loose`, `decision_strict`, `paper15_effective`
- strict diagnostics: `strict_failed_thresholds`, `strict_margin_*`

4. Suite B core metrics (`frg_suite="B"`):
- `beta_star`, `beta_delta`, `beta_triplet`
- `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
- `decision_gain_stability` (and optional alias `decision_gain_stability_B`)
- gain-stability margins (`margin_ratio_min_B`, `margin_ratio_max_B`)
- `informational_margin_OCR`

5. Plain-language interpretation (suite-specific):
- Suite A: `FRG_ratio_A` is a global concavity check across turn-on (`baseline -> rb -> rb2`); do not treat it as a local linear ratio target.
- Suite B: normalized local gain expectation is `FRG_ratio_B ~= 1`; below band implies saturation/concavity, above band implies superlinear/kink-like behavior.
- Suite B OCR (`OCR_active_B`/`OCR_global_B`) is informational by default.
- Suite B OCR must not be used to claim Paper-15 strict efficacy.

6. Next-step suggestion (one actionable move):
- usually nearest blend/kappa adjustment or longer horizon.

### Example summary snippets (suite badge required)

Any `scores.json` excerpt or summary row should start with suite badge fields:

```yaml
frg_suite: A
beta_triplet: [0.0, 1.0, 2.0]
```

```yaml
frg_suite: B
beta_triplet: [1.0, 1.1, 1.2]
```

## User prompt templates (to drive the agent)

### Template 1 — Visualization from spec

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: visualize.
Input type: spec.
Input path: configs/landscapes/cell-4.json.
Run on grid 512x512, dx=0.1, seed=1.
Generate preview and simulator visualization artifacts under outputs/p15-agent-vis-cell4/.
Return commands used and artifact paths.
```

### Template 2 — Analysis from spec

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: analyze.
Input type: spec.
Input path: configs/landscapes/cell-3.json.
Family: cell-3.
Run 200 steps on 128x128 grid, dx=0.1, seed=1.
Use strict Paper-15 thresholds and provide interpretation from scores.json.
Write outputs under outputs/p15-agent-analysis-cell3/.
```

### Template 3 — Analysis from precompiled init field

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: analyze.
Input type: init_field.
Input path: outputs/p15-iter5-efficacy/compiled-fields/cell-2-nx128-ny128/init_field.npz.
Run 400 steps on 256x256 grid, dx=0.1, seed=2.
Provide strict decision, failed thresholds (if any), and one next-step recommendation.
Write outputs under outputs/p15-agent-analysis-cell2-s2/.
```

### Template 4 — Run Suite B gain stability

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: analyze.
FRG suite: B.
frg_suite=B.
Input type: spec.
Input path: configs/landscapes/cell-4.json.
Family: cell-4.
Run 500 steps on 512x512 grid, dx=0.1, seed=1.
Use beta_star=1.0, beta_delta=0.1.
Return Suite B gain-stability decision and margins. OCR is informational only.
Write outputs under outputs/p15-agent-analysisB-cell4/.
```

## Notes

- If CUDA is unavailable in the current execution environment, the agent should run on an approved external/GPU host and still preserve the same artifact/report contract.
- For broad parameter search across cells, use `15F`; this guide is for single-request operational execution.
- Suite safety: never aggregate Suite A and Suite B into the same results table; always group by `frg_suite`.
- If both suites are present in one directory, emit two separate result tables/sections (`Suite A`, `Suite B`).
