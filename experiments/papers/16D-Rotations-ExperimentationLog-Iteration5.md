# 16D - Rotations Iteration-5 Experimentation Log

Date: 2026-02-23

Companion to:
- `experiments/papers/16A-Rotations-ImplementationChecklist.md`
- `experiments/papers/16B-Rotations-Runbook.md`
- `experiments/papers/16C-Rotations-ComparisonNote-Iteration5.md`
- `experiments/papers/16F-Rotations-AgenticParameterExplorationProtocol.md`
- `experiments/papers/16G-Rotations-UsersGuide.md`
- `experiments/papers/16H-Rotations-AgenticGuide.md`

## Purpose

This log records the targeted Paper-16 matrix reruns requested against two Paper-15 adaptive-domain envelopes that were previously identified as best-behaving but still Suite-B-failing.

## Locked Setup

Common runtime:
- lane: `simulation-v17-cuda.py`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Tier-C: `beta_star=1.0`, `beta_delta=0.02`, `ocr_mask_q=5.0`
- conditioning: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`, `operator_diagnostics=on`, `domain_adapt_strength=0.3`
- matrix family: baseline + R1a + R1b + R2 + R2B
  - `warmup_steps=200`, `omega=0.5`, `sigma=0.05`, `memory_gamma=0.05`
- storage: `memory`

Execution note:
- packs were launched in parallel on two CUDA devices (`GPU0` + `GPU1`) to reduce wall time.

## Experiment Index

| ID | Envelope | Solver gates | Output root |
|---|---|---|---|
| E16-01 | Cell-1 (from Paper-15 E5-20) | `closure=soft`, `domain=adaptive`, `nonlocal=off` | `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/` |
| E16-02 | Cell-4 (from Paper-15 E5-17 control) | `closure=soft`, `domain=adaptive`, `nonlocal=on` | `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/` |

## Reproduction Commands

E16-01 (cell-1):

```bash
PYTHON_BIN=venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1 \
CONDITIONS='cell-1=outputs/landscapes/cell-1-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
WARMUP_STEPS=200 OMEGAS=0.5 SIGMAS=0.05 MEMORY_GAMMAS=0.05 INCLUDE_R2B=1 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode off --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

E16-02 (cell-4):

```bash
CUDA_VISIBLE_DEVICES=1 \
PYTHON_BIN=venv/bin/python \
SIM_SCRIPT=simulations/active/simulation-v17-cuda.py \
OUT_DIR=outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1 \
CONDITIONS='cell-4=outputs/landscapes/cell-4-nx512/init_field.npz' \
NX=512 NY=512 DX=0.1 STEPS=200 SNAPSHOT_INTERVAL=20 STORAGE_MODE=memory \
BETA_STAR=1.0 BETA_DELTA=0.02 OCR_MASK_Q=5.0 \
WARMUP_STEPS=200 OMEGAS=0.5 SIGMAS=0.05 MEMORY_GAMMAS=0.05 INCLUDE_R2B=1 \
COMMON_SIM_EXTRA_ARGS='--closure-mode soft --nonlocal-mode on --domain-mode adaptive --operator-diagnostics --domain-adapt-strength 0.3 --metric-blend 0.0225 --detk-reg-mode abs_clamp --detk-min 1e-6 --k-iso-eps 1e-3' \
bash experiments/scripts/run_rotation_iteration5_pack.sh
```

## E16-01 Results (Cell-1)

Envelope hash:
- `d746d44e3276a21e6ccda4e33004d0afcc84ea5886178cc8a061000e0b048ec0`

| case_id | rotation_mode | decision_strict | validity_label | FRG_ratio_B | pass_B | regime_B |
|---|---|---|---|---:|---|---|
| baseline-off | off | Not-effective | warning | 0.30453182142886787 | false | transport-dominated concavity |
| r1a-seed-canonical | seed_only | Effective | valid | 0.8871728987460817 | true | linear-ish |
| r1a-seed-stronger | seed_only | Effective | valid | 0.6805534202963816 | false | transport-dominated concavity |
| r1b-warmup200-omega0.5 | warmup_vortex | Not-effective | warning | 0.28920874997891916 | false | transport-dominated concavity |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | Effective | valid | 0.7871301518577418 | false | transport-dominated concavity |
| r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | Not-effective | warning | 0.3590826967209819 | false | transport-dominated concavity |
| r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | Not-effective | warning | 0.4297527343737105 | false | transport-dominated concavity |

Takeaway:
- only `r1a-seed-canonical` crossed Suite-B pass for this envelope (`FRG_ratio_B >= 0.8`).

Cell-1 combined persistence + readback table (source: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`):

| case_id | rotation_mode | FRG_ratio_B | decision_strict | R_tail/R_init | A_tail/A_init | p2r_tail/init | core_mass_frac_tail | ringness_tail | non_implosion_pass | forcing_like | rot_cfl_status_rb |
|---|---|---:|---|---:|---:|---:|---:|---:|---|---|---|
| baseline-off | off | 0.3045 | Not-effective | 1.0793 | 1.0000 | 4.2062 | 0.4155 | 0.5845 | true | false | ok |
| r1a-seed-canonical | seed_only | 0.8872 | Effective | 1.0519 | 1.0000 | 1.7018 | 0.4183 | 0.5817 | true | false | ok |
| r1a-seed-stronger | seed_only | 0.6806 | Effective | 0.9940 | 1.0000 | 3.1211 | 0.4220 | 0.5780 | true | false | ok |
| r1b-warmup200-omega0.5 | warmup_vortex | 0.2892 | Not-effective | 1.0292 | 1.0000 | 1.3290 | 0.4058 | 0.5942 | true | false | warn |
| r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | 0.3591 | Not-effective | 1.0617 | 1.0000 | 1.1507 | 0.4051 | 0.5949 | true | false | warn |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | 0.7871 | Effective | 1.0974 | 1.0000 | 1.7713 | 0.4098 | 0.5902 | true | false | ok |
| r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | 0.4298 | Not-effective | 1.0472 | 1.0000 | 1.2681 | 0.4071 | 0.5929 | true | false | ok |

## E16-02 Results (Cell-4)

Envelope hash:
- `8b030ef175e86f1421778147cd6e960d3ecf134ab2c04600c7063da383f68397`

| case_id | rotation_mode | decision_strict | validity_label | FRG_ratio_B | pass_B | regime_B |
|---|---|---|---|---:|---|---|
| baseline-off | off | Effective | valid | 0.7514924215594879 | false | transport-dominated concavity |
| r1a-seed-canonical | seed_only | Effective | valid | 0.7114093534561241 | false | transport-dominated concavity |
| r1a-seed-stronger | seed_only | Not-effective | warning | 0.5164587419768997 | false | transport-dominated concavity |
| r1b-warmup200-omega0.5 | warmup_vortex | Effective | valid | 3.5898116155254503 | false | superlinear/kink |
| r2-reflexive_gradC-omega0.5-sigma0.05 | reflexive_gradC | Not-effective | warning | 0.5545091271933567 | false | transport-dominated concavity |
| r2-reflexive_J2-omega0.5-sigma0.05 | reflexive_J2 | Not-effective | warning | 0.4616697291013075 | false | transport-dominated concavity |
| r2b-j2mem-omega0.5-sigma0.05-gamma0.05 | reflexive_J2_memory | Not-effective | warning | 0.4588913799687655 | false | transport-dominated concavity |

Takeaway:
- no rotation case passed Suite-B for this envelope; warmup moves to superlinear/kink but still outside pass band.

## Artifact Map

Per pack:
- `matrix_manifest.json`
- `iteration5_run_ledger.json`
- `iteration5_run_ledger.tsv`
- `summary/comparison_metrics.tsv`
- `summary/comparison_summary.json`
- `summary/comparison_summary.md`
- `summary/comparison_panel.png`
- `summary/threshold_default_manifest.json`

Primary references:
- `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`
- `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/summary/comparison_metrics.tsv`

## Follow-up: Prior-Imploder 9.5 Probe (`v17-priorimploder-pairs-r2`)

Date: 2026-02-23

Purpose:
- reproduce baseline implosion on two prior-imploder envelopes, then test the lowest-risk rotation mode (`seed_only`) under identical Tier-C pairing.
- establish whether section-9.5 can be closed immediately or remains open.

Output root:
- `outputs/v17-priorimploder-pairs-r2/`

Runs executed:
- `cell1-fixed-on-baseline-off`
- `cell1-fixed-on-seed-only`
- `cell4-adaptive-on-baseline-off`
- `cell4-adaptive-on-seed-only`

Per-run evidence (`scores.json`):

| run_dir | rotation_mode | non_implosion_pass | implosion_detected | forcing_like | rot_cfl_status_rb | frg_envelope_clean |
|---|---|---|---|---|---|---|
| `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-baseline-off/simulation-v17-cuda/seed-1/` | `off` | `false` | `true` | `false` | `ok` | `true` |
| `outputs/v17-priorimploder-pairs-r2/cell1-fixed-on-seed-only/simulation-v17-cuda/seed-1/` | `seed_only` | `false` | `true` | `false` | `ok` | `true` |
| `outputs/v17-priorimploder-pairs-r2/cell4-adaptive-on-baseline-off/simulation-v17-cuda/seed-1/` | `off` | `false` | `true` | `false` | `ok` | `true` |
| `outputs/v17-priorimploder-pairs-r2/cell4-adaptive-on-seed-only/simulation-v17-cuda/seed-1/` | `seed_only` | `false` | `true` | `false` | `ok` | `true` |

Interpretation:
- baseline prior-implosion behavior is reproduced on both target envelopes (`non_implosion_pass=false`, `implosion_detected=true`).
- `seed_only` does not clear morphology non-implosion gate on either envelope.
- section 9.5 is still open and requires additional warmup/reflexive sweeps on these same envelopes.

Traceability note:
- two early matrix roots were partially created during setup (`outputs/v17-iter5-rotation-matrix-cell1-priorimploder-fon-s2000-r1/`, `outputs/v17-iter5-rotation-matrix-cell4-priorimploder-aon-s2000-r1/`) but were not completed as full matrix packs; canonical 9.5 evidence currently comes from `outputs/v17-priorimploder-pairs-r2/`.

## Follow-up: Cell-1 Area Sweep Then Strong-Amplitude Repeat

Date: 2026-02-23

Goal:
- first isolate area (`half` vs `full`) with fixed warmup-vortex amplitude,
- then repeat exactly with stronger rotation amplitude and compare against the weak run.

Common setup:
- lane: `simulation-v17-cuda.py`
- `cell-1`, `512x512`, `steps=1000`, `seed=1`
- envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`
- mode: `warmup_vortex`, `rot-seed-kind=gaussian`, `rot-seed-center=auto_com`, `rot-warmup-steps=200`
- area radii:
  - half: `4.57`
  - full: `6.46`

Run roots:
- weak (`rot-seed-strength=1.0`): `outputs/v17-cell1-rotation-area2-s1000/`
- strong (`rot-seed-strength=2.0`): `outputs/v17-cell1-rotation-area2-strong-s1000/`

Per-case artifacts (both roots):
- `simulation_output.mp4`
- `telemetry.jsonl`
- `fields.npz`
- `persistence_score.json`
- `field_scores.json`
- `field_series.npz`
- `organism_scores.json`

Cross-run comparison:
- `outputs/v17-cell1-rotation-area2-compare/weak_vs_strong_p13.md`
- `outputs/v17-cell1-rotation-area2-compare/weak_vs_strong_p13.tsv`

Summary table:

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | rot_cfl_status weak/strong |
|---|---:|---:|---:|---|---|
| area-half | `0.7122 -> 0.7536` | `0.3369 -> 0.2805` | `0.2447 -> 0.2669` | `False / False` | `ok / ok` |
| area-full | `0.7525 -> 0.7576` | `0.2821 -> 0.2752` | `0.2363 -> 0.2085` | `False / False` | `ok / ok` |

Interpretation:
- amplitude increase is not monotone across area regimes.
- half-area benefits from stronger forcing in this probe; full-area over-drives morphology composite.
- both remain safety-clean (`forcing_like=false`, `rot_cfl_status=ok`).

## Follow-up: Cell-1 Ring Kernel Area Sweep (Weak + Strong)

Date: 2026-02-23

Goal:
- repeat the same `area-half`/`area-full` probe on `cell-1` using `rot-seed-kind=ring`,
- compare weak and strong amplitudes under identical adaptive+nonlocal envelope controls,
- quantify tradeoff between persistence gains and forcing/CFL audit flags.

Common setup:
- lane: `simulation-v17-cuda.py`
- `cell-1`, `512x512`, `steps=1000`, `seed=1`
- envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`
- mode: `warmup_vortex`, `rot-seed-kind=ring`, `rot-seed-center=auto_com`, `rot-warmup-steps=200`
- area radii:
  - half: `4.57`
  - full: `6.46`

Run roots:
- weak (`rot-seed-strength=1.0`): `outputs/v17-cell1-rotation-area2-ring-s1000/`
- strong (`rot-seed-strength=2.0`): `outputs/v17-cell1-rotation-area2-ring-strong-s1000/`

Per-case artifacts (both roots):
- `simulation_output.mp4`
- `telemetry.jsonl`
- `fields.npz`
- `persistence_score.json`
- `field_scores.json`
- `field_series.npz`
- `organism_scores.json`

Cross-run comparison:
- `outputs/v17-cell1-rotation-area2-ring-compare/weak_vs_strong_p13.md`
- `outputs/v17-cell1-rotation-area2-ring-compare/weak_vs_strong_p13.tsv`

Summary table:

| area | id_score (weak->strong) | I_mass_cv (weak->strong) | score_org (weak->strong) | forcing_like weak/strong | rot_cfl_status weak/strong |
|---|---:|---:|---:|---|---|
| area-half | `0.7274 -> 0.7122` | `0.3159 -> 0.3369` | `0.4768 -> 0.6182` | `False / True` | `warn / warn` |
| area-full | `0.7039 -> 0.7056` | `0.3485 -> 0.3461` | `0.4300 -> 0.4539` | `False / True` | `warn / warn` |

Interpretation:
- strong ring improves `score_org` for both areas versus weak ring.
- unlike gaussian probe, strong ring trips forcing-like invalidation (`forcing_like=true`) and therefore is non-claim-grade in current thresholds.
- ring behavior should be treated as a high-gain exploratory branch; weak ring remains the safer candidate for next constrained sweeps.

## Follow-up: Paper-14* Tier-C Readback Sweep on Cell-1 Area/Kernel Cases

Date: 2026-02-23

Goal:
- compute Experience Readback (Paper-14*/14A1 Tier-C Suite-B) on the same cell-1 area/kernel runs,
- compare gain-stability outcomes (`FRG_ratio_B`, `decision_gain_stability`) and attribution cleanliness (`frg_envelope_clean`).

Output root:
- `outputs/v17-cell1-rotation-area2-readback14-s200/`

Comparison outputs:
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_metrics.tsv`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_summary.json`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_summary.md`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/comparison_panel.png`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/tierC_rotation_comparison.tsv`
- `outputs/v17-cell1-rotation-area2-readback14-s200/summary14/tierC_rotation_comparison.md`

Run policy:
- lane: `simulation-v17-cuda.py`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `snapshot_interval=20`, `seed=1`
- Tier-C params: `beta_star=1.0`, `beta_delta=0.02`, `ocr_mask_q=5.0`
- thresholds: `experiments/scripts/landscape_readback_thresholds.json`
- solver envelope: `closure=soft`, `nonlocal=on`, `domain=adaptive`, `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`, `k_iso_eps=1e-3`
- init field: `outputs/landscapes/cell-1-nx512/init_field.npz`

Execution notes:
- launched in parallel across 4 GPUs for 9 conditions (`off` + gaussian/ring weak/strong x half/full).
- two gaussian full-area runs hit strict envelope rejection on first pass:
  - `rot_outside_domain_l1_nonzero:baseline/rb/rb2`
- reran those two with `--rotation-mode-mismatch-allowed` to retain packets as non-attributable rows.

Result snapshot:
- `baseline-off`: `decision_gain_stability=Pass`, `FRG_ratio_B=0.8676`, `frg_envelope_clean=true`
- all rotation variants: `decision_gain_stability=Fail`
- gaussian-full variants: `frg_envelope_clean=false`, `frg_attribution=non_attributable_rotation_envelope`

Interpretation:
- in this operating point, rotation variants that improved persistence/morphology did not improve Paper-14 gain-stability readback signatures.
- readback and morphology are diverging objectives here; follow-up tuning should target both simultaneously (e.g., enforce clean-envelope constraints while raising `FRG_ratio_B` toward band).

Scope note (claim discipline):
- morphology persistence (`score_org` family), readback gain-stability (`FRG_ratio_B` / Suite-B decision), and attribution cleanliness (`frg_envelope_clean`) are tracked as separate axes.
- this readback sweep is evidence about Paper-14 behavior under the cell-1 adaptive+nonlocal operating point; it is not standalone closure of Paper-16 section 9.5.
- 9.5 closure still requires a prior-imploder envelope with baseline non-implosion failure and at least one rotation run that passes non-implosion without forcing-like invalidation.

## Follow-up: Cell-4 Prior-Imploder Rescue Probe (r3)

Date: 2026-02-23

Goal:
- test conservative rotation rescue candidates on the strict prior-imploder envelope (`cell-4`, adaptive+nonlocal, `steps=2000`) and check Paper-16 9.5 predicates:
  - `non_implosion_pass=true`,
  - `forcing_like=false`,
  - strict envelope clean (`frg_envelope_clean=true`).

Output root:
- `outputs/v17-priorimploder-cell4-rotation-r3/`

Summary artifacts:
- `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.tsv`
- `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.md`

Completed strict outcomes:

| case | status | non_implosion_pass | implosion_detected | forcing_like | frg_envelope_clean | FRG_ratio_B | note |
|---|---|---|---|---|---|---:|---|
| `baseline-off` | complete | `false` | `true` | `false` | `true` | `0.5187` | prior-imploder baseline reproduced |
| `warmup-ring-half-cap2` | complete | `false` | `true` | `false` | `true` | `0.6528` | no rescue |
| `warmup-ring-full-cap2` | complete | `false` | `true` | `false` | `true` | `0.5204` | no rescue |
| `warmup-ring-full-strong-cap1p5-w400` | complete | `false` | `true` | `false` | `true` | `0.5291` | stronger capped warmup still no rescue |
| `reflexive-gradc-cap1p5` | failed (strict) | n/a | n/a | n/a | n/a | n/a | strict envelope reject: `rot_outside_domain_l1_nonzero:baseline/rb/rb2` |

Current interpretation:
- no strict-clean rescue yet on this prior-imploder envelope.
- conservative and stronger capped warmup-ring variants preserved forcing cleanliness (`forcing_like=false`) but did not flip implosion status.

## Hypothesis Check: Single Rotation in a Multi-Organelle Cell

Hypothesis:
- injecting a single localized rotation into a multi-organelle cell should not, by itself, be expected to globally resolve implosion/readback failure.

Observed across this log:
- `cell-4` prior-imploder (`outputs/v17-priorimploder-cell4-rotation-r3/`): consistent with hypothesis; all single-rotation candidates remained imploding (`non_implosion_pass=false`).
- `cell-1` adaptive probes (`outputs/v17-cell1-rotation-area2-s1000/`, `outputs/v17-cell1-rotation-area2-ring-s1000/`, `outputs/v17-cell1-rotation-area2-readback14-s200/`): single rotation changed metrics and occasionally improved one axis, but results were mixed and not a robust global fix.

Evidence table:

| envelope | axis | baseline-off | single-rotation outcome | hypothesis result |
|---|---|---|---|---|
| `cell-4` prior-imploder (`outputs/v17-priorimploder-cell4-rotation-r3/`) | non-implosion gate | `non_implosion_pass=false` | `warmup-ring-half/full/strong`: all `non_implosion_pass=false` | supports |
| `cell-1` adaptive+nonlocal (`outputs/v17-cell1-rotation-area2-readback14-s200/`) | Tier-C Suite-B readback | `decision_gain_stability=Pass` (`FRG_ratio_B=0.8676`) | all tested rotation rows `decision_gain_stability=Fail` | supports |
| `cell-1` adaptive+nonlocal (`outputs/v17-cell1-rotation-area2-s1000/`, `outputs/v17-cell1-rotation-area2-ring-s1000/`) | persistence (`score_org`) | baseline reference varies by probe | local up/down shifts by area/kernel/strength; no universal rescue pattern | supports (mixed local effect only) |

Answer:
- for current v1 evidence, a single rotation does not reliably improve the full multi-organelle case; it is useful as a controlled local perturbation, not a guaranteed rescue mechanism.

## End Summary - Iteration-5 Decision (9.5-A)

Decision logged:
- `9.5-A` soft acceptance adopted for v1.

Why accepted:
- single-basin `cell-1` has a strict-clean improvement pair in matrix artifacts:
  - baseline `baseline-off`: `decision_strict=Not-effective`, `FRG_ratio_B=0.3045`, `frg_envelope_clean=true`, `forcing_like=false`
  - primary rotation `r1a-seed-canonical`: `decision_strict=Effective`, `FRG_ratio_B=0.8872`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`
  - supporting rotation `r2-reflexive_gradC-omega0.5-sigma0.05`: `decision_strict=Effective`, `FRG_ratio_B=0.7871`, `frg_envelope_clean=true`, `forcing_like=false`, `rot_cfl_status_rb=ok`
  - source: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/summary/comparison_metrics.tsv`

Why strict 9.5 stays open:
- prior-imploder `cell-4` strict probe still has no rescue row (`non_implosion_pass` remains `false` for tested single-rotation candidates).
- source: `outputs/v17-priorimploder-cell4-rotation-r3/summary/cell4_priorimploder_probe.tsv`

Recorded limitation and next step:
- v1 single-seed rotation is treated as a local perturbation mechanism, not multi-basin-complete geometry control.
- accepted `9.5-A` evidence is for `cell-1` under `nonlocal=off`; no general multi-basin rescue claim is made.
- v2 should introduce multi-seed/segmentation-aware rotation geometry while preserving v1 strict sidecar/hash/verifier contracts.

## Archive Hygiene Note (2026-02-23)

To keep `experiments/results/` focused on cited evidence artifacts, unreferenced exploratory directories were moved (non-destructively) to:
- `experiments/results/_archive-unreferenced-2026-02-23/`

Moved roots:
- `p13b-adapt-churn-probe1`
- `p13b-adapt-churn-probe2`
- `p13b-adapt-churn-probe3`
- `p13b-adapt-churn-search`
- `p13b-field-persistence-smoke-iter4-sec6-rerun15-mode2tight`
- `p13b-field-persistence-smoke-iter4-sec6-rerun2`
- `p15-suiteb-microgate-cross-version-bestcmd-cell4-512-s200-seed1`
- `p15-suiteb-v16-cell1-4-delta0p01-bestcmd-512-s200-seed1`
- `p15-suiteb-v16-cell1-4-delta0p05-bestcmd-512-s200-seed1`
- `p15-suiteb-v16-cell1-4-three-scale-bestcmd-512-s200-seed1`
- `p15-suiteb-v16-cell1-4-two-scale-bestcmd-512-s200-seed1`
- `v17-iter5-rotation-matrix-smoke`
- `v17-iter5-rotation-matrix-smoke2`

Retained in `experiments/results/` because they are referenced evidence:
- `p13b-field-persistence-smoke-iter4-sec6-rerun3`
- `v17-iter5-rotation-matrix-smoke3`
- `v17-cell1-bestp15-rot-seedonly-s1000`
- `v17-cell1-rotation-video-matrix-s1000`
