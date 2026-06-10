# 15G — Coherence Landscape User's Guide

Date: 2026-02-16

Companion to:
- `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- `experiments/papers/15B-CoherenceLandscape-BaselineFreeze.md`
- `experiments/papers/15C-CoherenceLandscape-Runbook.md`
- `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
- `experiments/papers/15E-CoherenceLandscape-ExperimentationLog-Iteration5.md`
- `experiments/papers/15F-CoherenceLandscape-AgenticParameterExplorationProtocol.md`
- `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`
- `experiments/papers/15I-CoherenceLandscape-SpecV2-S5S6Extension.md`

## 1) Purpose and scope

This is the operator manual for Paper-15 landscape experiments.  
Use it to:
- compile and validate canonical composed seeds (`Cell-0..Cell-4`),
- compile and validate strict v2 substrate defaults (`S5`, `S6`) and bridge variants,
- run reproducible efficacy comparisons against blob baseline,
- interpret strict Paper-15 decisions and failures,
- navigate parameter tuning safely.

Decision policy:
- exploration label: `decision_loose`
- claim-grade label (Suite A): `decision_strict` / `paper15_effective`
- gain-stability label (Suite B): `decision_gain_stability`
- for Paper-15 claims, always use Suite-A strict.
- never mix Suite A and Suite B rows in one table; always group by `frg_suite`.

## 2) Quick map: which document to use

- Concept + implementation gap: `experiments/papers/15-CoherenceLandscape-GapAndPlan.md`
- Checklist/status by iteration: `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- Frozen baseline envelope: `experiments/papers/15B-CoherenceLandscape-BaselineFreeze.md`
- Canonical build/run steps: `experiments/papers/15C-CoherenceLandscape-Runbook.md`
- Iteration-5 summary findings: `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
- Detailed experiment trail: `experiments/papers/15E-CoherenceLandscape-ExperimentationLog-Iteration5.md`
- Agentic search protocol: `experiments/papers/15F-CoherenceLandscape-AgenticParameterExplorationProtocol.md`
- Agentic single-request execution guide: `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`
- v2 S5/S6 extension design and schema patch proposal: `experiments/papers/15I-CoherenceLandscape-SpecV2-S5S6Extension.md`

Named strict v2 defaults:
- `configs/landscapes/s5-asymmetric-annulus.json`
- `configs/landscapes/s6-periodic-seam-ring.json`

Named strict v2 bridge variants:
- `configs/landscapes/cell-1-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-1-s6-periodic-seam-ring.json`
- `configs/landscapes/cell-4-s5-asymmetric-annulus.json`
- `configs/landscapes/cell-4-s6-periodic-seam-ring.json`

Role split:
- Primary authoritative strict family anchors: `s5-asymmetric-annulus`, `s6-periodic-seam-ring`.
- Secondary bridge/comparator families only: `cell-1-s5`, `cell-1-s6`, `cell-4-s5`, `cell-4-s6`.
- Bridge variants are not replacements for canonical S5/S6 family definitions.

## 2A) Agent usage quickstart

If you want an agent to execute a single landscape task (visualization or analysis), use `15H` plus one of these two paths.

Path 1: prompt-driven agent run
- Tell the agent to follow `experiments/papers/15H-CoherenceLandscape-AgenticGuide.md`.
- Provide mode, input, grid, steps, and output root.

Example prompt (visualization):

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: visualize.
Input type: spec.
Input path: configs/landscapes/cell-4.json.
Run on grid 512x512, dx=0.1, seed=1, steps=200.
Write artifacts under outputs/p15-agent-vis-cell4/.
Return executed commands and artifact paths.
```

Example prompt (analysis):

```text
Use experiments/papers/15H-CoherenceLandscape-AgenticGuide.md.
Mode: analyze.
Input type: init_field.
Input path: outputs/p15-iter5-efficacy/compiled-fields/cell-3-nx128-ny128/init_field.npz.
Run 200 steps on 128x128 grid, dx=0.1, seed=1.
Use strict Paper-15 thresholds and interpret scores.json.
Write artifacts under outputs/p15-agent-analysis-cell3/.
```

Example prompt (Suite B gain-stability):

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
Return gain-stability decision and margins. OCR is informational only.
Write artifacts under outputs/p15-agent-analysisB-cell4/.
```

Path 2: one-command wrapper
- Run `experiments/scripts/run_landscape_agent_request.sh` directly.
- wrapper path defaults to Suite A analysis; for Suite B use direct `run_readback_tierC.py` (see Sections 4 and 6).

```bash
# visualize from spec
bash experiments/scripts/run_landscape_agent_request.sh \
  --mode visualize \
  --input-type spec \
  --input-path configs/landscapes/cell-4.json \
  --nx 512 --ny 512 --dx 0.1 \
  --steps 200 \
  --out-root outputs/p15-agent-vis-cell4

# analyze from precompiled init field
bash experiments/scripts/run_landscape_agent_request.sh \
  --mode analyze \
  --input-type init_field \
  --input-path outputs/p15-iter5-efficacy/compiled-fields/cell-3-nx128-ny128/init_field.npz \
  --nx 128 --ny 128 --dx 0.1 \
  --steps 200 \
  --seed 1 \
  --out-root outputs/p15-agent-analysis-cell3
```

JSON request-file mode (repeatable agent requests):

```json
{
  "mode": "analyze",
  "input_type": "spec",
  "input_path": "configs/landscapes/cell-2.json",
  "family": "cell-2",
  "nx": 128,
  "ny": 128,
  "dx": 0.1,
  "steps": 200,
  "seed": 1,
  "out_root": "outputs/p15-agent-analysis-cell2"
}
```

```bash
bash experiments/scripts/run_landscape_agent_request.sh --request-json path/to/request.json
```

Expected outputs:
- `request_manifest.json`
- logs (`compile.log`, `detectability.log`, `visualize.log` or `analyze.log`)
- visualization artifact (`visualization/simulation_output.mp4` or `.gif`) or analysis packet (`analysis/.../scores.json`)
- Suite B direct path emits `analysisB/.../tierC_scores.json` and `analysisB/.../report_B.md`
- `analysis_interpretation.md` (analyze mode)

## 3) Prerequisites and preflight

Environment:
- run from repo root.
- use `./venv/bin/python` when available.
- use a CUDA-capable host for `simulation-v*-cuda.py`.

Preflight:

```bash
pwd
test -x ./venv/bin/python && echo "venv ok" || python -m venv venv
./venv/bin/python -m pytest -q tests/test_landscape_spec_contract.py
nvidia-smi || true
```

## 4) Minimal end-to-end quickstart (single cell)

This path validates the stack without running the full campaign.

1. Validate specs.

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py
```

2. Compile and detect one seed (`cell-4` example).

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/cell-4.json \
  --nx 128 --ny 128 --dx 0.1 \
  --out outputs/landscapes/cell-4-nx128-quick

./venv/bin/python experiments/scripts/check_landscape_detectability.py \
  --init-field outputs/landscapes/cell-4-nx128-quick/init_field.npz \
  --spec configs/landscapes/cell-4.json \
  --family cell-4 \
  --strict
```

3. Run one strict Tier-B Suite-A comparison (`baseline` off branch vs `beta_rb=1` branch).

```bash
./venv/bin/python experiments/scripts/run_readback_tierB.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --python-bin ./venv/bin/python \
  --seed 1 --nx 128 --ny 128 --dx 0.1 \
  --steps 200 --snapshot-interval 20 --storage-mode memory \
  --beta-rb-baseline 0.0 \
  --beta-rb 1.0 --frg-beta2 2.0 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-quickstart/cell-4 \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/landscapes/cell-4-nx128-quick/init_field.npz --init-field-key C0 --init-flux-hints off"
```

4. Inspect output:
- `outputs/p15-quickstart/cell-4/simulation-v16-cuda/seed-1/scores.json`
- `outputs/p15-quickstart/cell-4/simulation-v16-cuda/seed-1/report.md`

5. Optional Suite-B gain-stability diagnostic (same envelope):

```bash
./venv/bin/python experiments/scripts/run_readback_tierC.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --python-bin ./venv/bin/python \
  --seed 1 --nx 128 --ny 128 --dx 0.1 \
  --steps 200 --snapshot-interval 20 --storage-mode memory \
  --beta-star 1.0 --beta-delta 0.1 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-quickstart/cell-4-suiteB \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/landscapes/cell-4-nx128-quick/init_field.npz --init-field-key C0 --init-flux-hints off"
```

Inspect Suite-B outputs:
- `outputs/p15-quickstart/cell-4-suiteB/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-quickstart/cell-4-suiteB/simulation-v16-cuda/seed-1/report_B.md`

## 4A) Strict v2 S5/S6 quickstart

Use the named strict v2 defaults as primary Wave-1 substrate anchors.

Validate:

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py \
  --spec configs/landscapes/s5-asymmetric-annulus.json \
  --spec configs/landscapes/s6-periodic-seam-ring.json
```

Compile S5:

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/s5-asymmetric-annulus.json \
  --nx 128 --ny 128 --dx 0.1 \
  --out outputs/landscapes/s5-asymmetric-annulus-nx128
```

Compile S6:

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/s6-periodic-seam-ring.json \
  --nx 128 --ny 128 --dx 0.1 \
  --out outputs/landscapes/s6-periodic-seam-ring-nx128
```

Optional bridge compile:

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/cell-1-s5-asymmetric-annulus.json \
  --nx 128 --ny 128 --dx 0.1 \
  --out outputs/landscapes/cell-1-s5-asymmetric-annulus-nx128
```

## 5) Standard workflows (canonical scripts)

| Goal | Command | Primary output |
|---|---|---|
| Baseline freeze (v12..v16) | `bash experiments/scripts/run_landscape_iteration1_baselines.sh` | `outputs/p15-iter1-baseline/` |
| Compile + detectability pack | `bash experiments/scripts/run_landscape_iteration2_build_pack.sh` | `outputs/p15-iter2-compiled-pack/` |
| Loader/provenance smoke | `bash experiments/scripts/run_landscape_iteration3_loader_smoke.sh` | `outputs/p15-iter3-loader-smoke/summary.tsv` |
| Offline K diagnostics pack | `bash experiments/scripts/run_landscape_iteration4_k_diagnostics.sh` | `outputs/p15-iter4-k-diagnostics/` |
| Fixed-profile efficacy pack | `bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh` | `outputs/p15-iter5-efficacy/summary/` |
| Diagnostic probes (kappa, dV) | `bash experiments/scripts/run_landscape_iteration5_diag_tests.sh` | `outputs/p15-iter5-diagnostic-tests/summary.tsv` |
| Blend sweep at kappa x10 | `bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh` | `outputs/p15-iter5-blend-ablation*/summary.tsv` |
| Suite-B gain-stability single-run | `./venv/bin/python experiments/scripts/run_readback_tierC.py ...` | `.../tierC_scores.json`, `.../report_B.md` |

## 6) Landscape script cookbook (purpose + example run)

This section lists each landscape-related script and shows how to run it.

### `experiments/scripts/validate_landscape_spec.py`

Purpose: validate `LandscapeSpec` files (`cell-0..cell-4`) before compile/run.

```bash
./venv/bin/python experiments/scripts/validate_landscape_spec.py
./venv/bin/python experiments/scripts/validate_landscape_spec.py --spec configs/landscapes/cell-4.json
```

### `experiments/scripts/landscape_schema.py`

Purpose: canonical schema contract definitions (`SCHEMA_NAME`, `SCHEMA_VERSION`, validators).  
This is a module, not a standalone CLI.

```bash
PYTHONPATH=experiments/scripts ./venv/bin/python -c "from landscape_schema import SCHEMA_NAME, SCHEMA_VERSION; print(SCHEMA_NAME, SCHEMA_VERSION)"
```

### `experiments/scripts/build_coherence_landscape.py`

Purpose: compile one spec into `init_field.npz` and `meta.json`.

```bash
./venv/bin/python experiments/scripts/build_coherence_landscape.py \
  --spec configs/landscapes/cell-4.json \
  --nx 512 --ny 512 --dx 0.1 \
  --out outputs/landscapes/cell-4-nx512 \
  --preview
```

### `experiments/scripts/landscape_compiler_core.py`

Purpose: compiler internals (rasterization/composition/detectability helpers).  
This is a module, not a standalone CLI.

```bash
PYTHONPATH=experiments/scripts ./venv/bin/python - <<'PY'
from pathlib import Path
from landscape_compiler_core import compile_from_spec_path
payload = compile_from_spec_path(Path("configs/landscapes/cell-0.json"), nx=64, ny=64, dx=0.1)
print(payload["spec_sha256"][:12], payload["compiled"]["C0"].shape)
PY
```

### `experiments/scripts/check_landscape_detectability.py`

Purpose: run the pre-PDE detectability gate and emit `detectability_report.json`.

```bash
./venv/bin/python experiments/scripts/check_landscape_detectability.py \
  --init-field outputs/landscapes/cell-4-nx512/init_field.npz \
  --spec configs/landscapes/cell-4.json \
  --family cell-4 \
  --strict
```

### `experiments/scripts/analyze_landscape_k_terms.py`

Purpose: compute offline `K`-proxy diagnostics (`lambda/xi/(optional zeta)` maps and summary).

```bash
./venv/bin/python experiments/scripts/analyze_landscape_k_terms.py \
  --init-field outputs/landscapes/cell-4-nx512/init_field.npz \
  --spec configs/landscapes/cell-4.json \
  --out outputs/landscapes/cell-4-nx512/k-diagnostics \
  --strict
```

### `simulations/helpers/init_field_loader.py`

Purpose: shared loader used by simulation lanes for compiled field init and provenance capture.  
This is a module, not a standalone CLI.

```bash
./venv/bin/python - <<'PY'
import torch
from simulations.helpers.init_field_loader import load_compiled_init_field
C, provenance, hints = load_compiled_init_field(
    init_field_path="outputs/landscapes/cell-4-nx512/init_field.npz",
    key="C0",
    nx=512,
    ny=512,
    device=torch.device("cpu"),
    c_min=0.0,
    c_max=1.0,
    init_flux_hints="off",
)
print(tuple(C.shape), provenance["init_source"], len(hints))
PY
```

### `experiments/scripts/run_landscape_iteration1_baselines.sh`

Purpose: baseline freeze across `v12..v16` with locked envelope.

```bash
bash experiments/scripts/run_landscape_iteration1_baselines.sh
SEED=1 NX=256 NY=256 HEADLESS_STEPS=600 bash experiments/scripts/run_landscape_iteration1_baselines.sh
```

### `experiments/scripts/run_landscape_iteration2_build_pack.sh`

Purpose: compile and detect canonical `Cell-0..Cell-4` batch.

```bash
bash experiments/scripts/run_landscape_iteration2_build_pack.sh
NX=256 NY=256 DX=0.1 STRICT_DETECT=1 bash experiments/scripts/run_landscape_iteration2_build_pack.sh
```

### `experiments/scripts/run_landscape_iteration3_loader_smoke.sh`

Purpose: verify loader parity (`default == blob`) and field-init path across lanes.

```bash
bash experiments/scripts/run_landscape_iteration3_loader_smoke.sh
```

### `experiments/scripts/run_landscape_iteration4_k_diagnostics.sh`

Purpose: canonical batch K-term diagnostics for `Cell-0..Cell-4`.

```bash
bash experiments/scripts/run_landscape_iteration4_k_diagnostics.sh
NX=256 NY=256 HOTSPOT_QUANTILE=0.93 XI_OVERLAP_MIN=0.80 bash experiments/scripts/run_landscape_iteration4_k_diagnostics.sh
```

### `experiments/scripts/run_landscape_iteration5_efficacy_pack.sh`

Purpose: fixed-profile efficacy comparison (`blob` vs `cell-0..cell-4`) with summary panel.

```bash
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
SEED=1 NX=128 NY=128 STEPS=200 bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
```

### `experiments/scripts/run_landscape_iteration5_diag_tests.sh`

Purpose: diagnostic probes (Test-1 `kappa` sweep, Test-2 `dV` scale sweep).

```bash
bash experiments/scripts/run_landscape_iteration5_diag_tests.sh
SEED=1 NX=128 NY=128 THRESHOLDS_JSON=experiments/scripts/landscape_readback_thresholds.json bash experiments/scripts/run_landscape_iteration5_diag_tests.sh
```

### `experiments/scripts/run_landscape_iteration5_blend_ablation.sh`

Purpose: blend sweep in high-sensitivity regime (default script patches `kappa_grad x10` variants).

```bash
OUT_ROOT=outputs/p15-iter5-blend-ablation-cell-4 \
INIT_FIELD=outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz \
BLENDS_CSV='0.0125,0.015,0.0175,0.02,0.0225,0.025,0.03' \
THRESHOLDS_JSON=experiments/scripts/landscape_readback_thresholds.json \
bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh
```

### `experiments/scripts/run_landscape_agent_request.sh`

Purpose: one-command agent wrapper for `visualize` or `analyze` mode from spec/init-field input.

```bash
bash experiments/scripts/run_landscape_agent_request.sh \
  --mode visualize \
  --input-type spec \
  --input-path configs/landscapes/cell-4.json \
  --nx 512 --ny 512 --dx 0.1 \
  --steps 200 \
  --out-root outputs/p15-agent-vis-cell4

bash experiments/scripts/run_landscape_agent_request.sh \
  --mode analyze \
  --input-type init_field \
  --input-path outputs/p15-iter5-efficacy/compiled-fields/cell-3-nx128-ny128/init_field.npz \
  --nx 128 --ny 128 --dx 0.1 \
  --steps 200 \
  --seed 1 \
  --out-root outputs/p15-agent-analysis-cell3
```

### `experiments/scripts/run_readback_tierB.py`

Purpose: core scorer used by landscape pack scripts (paired baseline/rb branches + strict/loose decisions).

```bash
./venv/bin/python experiments/scripts/run_readback_tierB.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --python-bin ./venv/bin/python \
  --seed 1 --nx 128 --ny 128 --dx 0.1 \
  --steps 200 --snapshot-interval 20 --storage-mode memory \
  --beta-rb-baseline 0.0 \
  --beta-rb 1.0 --frg-beta2 2.0 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-tierB-cell4 \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz --init-field-key C0 --init-flux-hints off"
```

### `experiments/scripts/run_readback_tierC.py`

Purpose: Suite-B wrapper for local gain-stability around an operating point (`beta_star`, `beta_delta`).

```bash
./venv/bin/python experiments/scripts/run_readback_tierC.py \
  --sim-script simulations/active/simulation-v16-cuda.py \
  --python-bin ./venv/bin/python \
  --seed 1 --nx 128 --ny 128 --dx 0.1 \
  --steps 200 --snapshot-interval 20 --storage-mode memory \
  --beta-star 1.0 --beta-delta 0.1 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-tierC-cell4 \
  --sim-extra-args "--closure-mode soft --nonlocal-mode off --domain-mode fixed --init-mode field --init-field outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz --init-field-key C0 --init-flux-hints off"
```

### `experiments/scripts/summarize_landscape_efficacy.py`

Purpose: summarize fixed-profile efficacy runs into TSV/JSON/MD + comparison panel.

```bash
./venv/bin/python experiments/scripts/summarize_landscape_efficacy.py \
  --runs-root outputs/p15-iter5-efficacy/runs \
  --sim-stem simulation-v16-cuda \
  --seed 1 \
  --conditions blob,cell-0,cell-1,cell-2,cell-3,cell-4 \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-iter5-efficacy/summary
```

### `experiments/scripts/summarize_seed_robustness.py`

Purpose: aggregate multi-seed packs and emit strict/loose robustness + per-gate failure counts.

```bash
./venv/bin/python experiments/scripts/summarize_seed_robustness.py \
  --runs-root outputs/p15-iter5-seed-robustness \
  --thresholds-json experiments/scripts/landscape_readback_thresholds.json \
  --out-dir outputs/p15-iter5-seed-robustness
```

## 7) Suite-A strict evaluation contract (Paper-15 claims)

Threshold file:
- `experiments/scripts/landscape_readback_thresholds.json`

Suite marker expectations:
- `frg_suite = "A"`
- `beta_triplet = [0.0, 1.0, 2.0]` unless explicitly configured otherwise

Required strict gates:
- `OCR_active >= 0.05`
- `FRG1 >= 0.005`
- `FRG2 >= 0.005`
- `FRG_saturation_ratio >= 0.6`
- `LCE_auc >= 0.01`
- `|DeltaRLI_auc| >= 0.01`

In `scores.json`, always read:
- `decision_strict`
- `paper15_effective`
- `strict_failed_thresholds`
- `strict_margin_*`
- `thresholds_source`

Do not use `decision` alone for claim-grade conclusions.

### 7A) Suite-B gain-stability contract (diagnostic)

Thresholds source should still be:
- `experiments/scripts/landscape_readback_thresholds.json`

Suite-B required packet fields:
- `frg_suite = "B"`
- `beta_star`, `beta_delta`, `beta_triplet`
- `FRG1_B`, `FRG2_B`, `FRG_ratio_B`
- `decision_gain_stability`
- `margin_ratio_min_B`, `margin_ratio_max_B`
- `ocr_mask_source`, `ocr_mask_q` (OCR is informational only)

Interpretation:
- normalized local linearity target is `FRG_ratio_B ~= 1`.
- do not use Suite-B OCR to claim strict Paper-15 efficacy.

## 8) Interpretation cheat-sheet (failure to action)

If Suite A strict fails on `OCR_active` only:
- treat as insufficient rb dominance in active mask.
- first action: move toward `nearest_pass_blend`.
- second action: test nearby higher `kappa_grad`.

If Suite A strict fails on `FRG_saturation_ratio`:
- treat as saturation/conditioning issue.
- adjust blend away from local edge and re-check operator diagnostics.

If Suite A strict fails on `|DeltaRLI_auc|` only:
- keep regime fixed and increase horizon (`steps`) before redesigning seed.

If Suite B fails on `FRG_ratio_B` band:
- below band: concavity/saturation near operating point.
- above band: superlinear/kink-like behavior.
- action: nudge blend/kappa and rerun Tier-C; do not relabel as strict Paper-15 fail directly.

If loose is Effective but strict is Not-effective:
- this is a classifier boundary case, not a strict pass.
- report exact gate misses using `strict_failed_thresholds`.

## 9) Recommended operating defaults (from Iteration-5)

Transferable exploratory default:
- `kappa_grad x10`, `blend=0.0225`

Per-cell tuned starting points:
- `cell-1`: `blend=0.0175`
- `cell-2`: `blend=0.03`
- `cell-3`: `blend=0.025`
- `cell-4`: `blend=0.0225`

These are starting points for search, not frozen universal optima.  
Use `15F` for full tuning and robustness selection rules.

## 10) Artifact map and audit fields

Core run outputs:
- per-run packet: `<out>/simulation-v16-cuda/seed-<n>/`
- key files (Suite A): `scores.json`, `report.md`, telemetry JSONL paths in `scores["artifacts"]`
- key files (Suite B): `tierC_scores.json`, `scores_B.json`, `report_B.md`

Campaign outputs:
- efficacy summary: `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
- blend summary: `outputs/p15-iter5-blend-ablation-*/summary.tsv`
- robustness summary: `outputs/p15-iter5-seed-robustness/seed_robustness_aggregate.tsv`

Audit-critical fields:
- `frg_suite`
- `beta_triplet`
- `ocr_mask_source`, `ocr_mask_q`
- `thresholds_source`
- `decision_loose`, `decision_strict`, `paper15_effective`
- `decision_gain_stability` (Suite B)
- `strict_failed_thresholds`
- `strict_margin_OCR`, `strict_margin_FRG_ratio`, `strict_margin_LCE`, `strict_margin_abs_DeltaRLI`

## 11) Common mistakes

- Mixing threshold files (`readback_thresholds.json` vs `landscape_readback_thresholds.json`).
- Reporting `decision` as if it were strict.
- Mixing Suite A and Suite B rows in one table without `frg_suite` grouping.
- Using Suite-B OCR values to claim strict Paper-15 efficacy.
- Changing solver flags between compared conditions.
- Recomputing masks or modifying metric definitions mid-campaign.
- Comparing runs with different steps/resolution without labeling the change.

## 12) Reproducibility checklist

Before publishing a table/claim:
- record exact command(s) and output root.
- archive thresholds file used by scorer.
- include `frg_suite`, beta triplet, and OCR provenance fields.
- include strict decision and strict failed gates.
- if Suite B is present, report it in a separate table/section from Suite A.
- include seed robustness summary (`1..3` minimum for claim-grade).
- include one stress check (longer horizon or higher resolution) for finalist profiles.

If this checklist is incomplete, treat result as exploratory only.
