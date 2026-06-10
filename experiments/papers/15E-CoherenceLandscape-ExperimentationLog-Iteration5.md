# 15E — Coherence Landscape Iteration-5 Experimentation Log

Date: 2026-02-16

Companion to:
- `experiments/papers/15A-CoherenceLandscape-ImplementationChecklist.md`
- `experiments/papers/15C-CoherenceLandscape-Runbook.md`
- `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
- `experiments/papers/15F-CoherenceLandscape-AgenticParameterExplorationProtocol.md`

## Purpose

This document is the detailed experimentation log behind Iteration-5 conclusions.
It captures:
- what was tested,
- which scripts/parameters were used,
- where artifacts are stored,
- what was observed,
- how to interpret outcomes and select next parameter moves.

This is the path record; 15D is the high-level summary.
For forward parameter-search operations (agent loops, objective ranking, stop rules), use 15F.

## Locked Evaluation Contract (Iteration-5 Final)

Strict claim path (Paper-15):
- threshold file: `experiments/scripts/landscape_readback_thresholds.json`
- strict gates:
  - `OCR_active >= 0.05`
  - `FRG1 >= 0.005`
  - `FRG2 >= 0.005`
  - `FRG_saturation_ratio >= 0.6`
  - `LCE_auc >= 0.01`
  - `|DeltaRLI_auc| >= 0.01`

Decision fields (do not conflate):
- `decision_loose`: legacy Tier-B classifier (exploration-oriented).
- `decision_strict`: strict Paper-15 classifier (`Effective` or `Not-effective`).
- `paper15_effective`: boolean strict result.
- `strict_failed_thresholds`: explicit list of failed strict gates.
- `strict_margin_*`: distance-to-threshold fields for tuning.
- `thresholds_source`: absolute path of thresholds file used by scorer.

Active-mask definition:
- `OCR_active` uses baseline-derived top-q mask of `|J|` per step in `run_readback_tierB.py` (`_compute_ocr_active_series`); no union mask.

## Experiment Index

| ID | Question | Script(s) | Primary artifact root |
|---|---|---|---|
| E5-01 | Do composed seeds pass fixed-profile efficacy? | `run_landscape_iteration5_efficacy_pack.sh` | `outputs/p15-iter5-efficacy/` |
| E5-02 | Does operator sensitivity (`kappa_grad`) unlock coupling? | `run_landscape_iteration5_diag_tests.sh` (Test 1) | `outputs/p15-iter5-diagnostic-tests/` |
| E5-03 | Does reducing reaction scale (`dV`) unlock efficacy? | `run_landscape_iteration5_diag_tests.sh` (Test 2) | `outputs/p15-iter5-diagnostic-tests/` |
| E5-04 | Is there a blend sweet spot for Cell-4 at `kappa x10`? | `run_landscape_iteration5_blend_ablation.sh` | `outputs/p15-iter5-blend-ablation-cell-4/` |
| E5-05 | Is the same blend optimal for Cell-1..4? | `run_landscape_iteration5_blend_ablation.sh` per cell | `outputs/p15-iter5-blend-ablation-cell-{1..4}/` |
| E5-06 | How strong is seed dependence? | seed robustness batch + `summarize_seed_robustness.py` | `outputs/p15-iter5-seed-robustness/` |
| E5-07 | Why do loose and strict disagree? | focused fixed-0225 audit (cell-1, seeds 1..3) | `outputs/p15-iter5-threshold-audit-cell1-fixed0225-v2/` |
| E5-08 | How to make tuning actionable? | blend summary nearest-pass + strict-fail counts | blend and robustness summaries |
| E5-09 | Can Suite A efficacy and Suite B gain-stability diverge in the same envelope? | `run_readback_tierB.py` + `run_readback_tierC.py` | `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/` |
| E5-10 | Is Suite-B instability localized to `beta*=1`, and does blend nudge fix it? | `run_readback_tierC.py` (`beta*` sweep + blend nudge) | `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/` |
| E5-11 | Does lowering detK floor release Suite-B saturation at `512x512`, `200` steps? | `run_readback_tierC.py` + `simulation-v16-cuda.py --detk-min 1e-8` | `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/` |
| E5-12 | Does regularizer form (`abs_clamp/pos_floor/spd_shift`) change Suite-B behavior? | `run_readback_tierC.py` + `simulation-v16-cuda.py --detk-reg-mode ...` | `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/` |
| E5-13 | Does unconditional isotropic lift (`K += epsI`) remove floor-use and restore Suite-B gain stability? | `run_readback_tierC.py` + `simulation-v16-cuda.py --k-iso-eps ...` | `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/` |
| E5-14 | If floor use is removed, does blend sweep recover Suite-B gain linearity? | `run_readback_tierC.py` + blend sweep at `k_iso_eps=1e-3` | `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/` |
| E5-15 | Do versions diverge under each file-header best profile in Suite B? | `run_readback_tierC.py` (`v12..v16`, `k_iso_eps in {0,1e-3}`) | `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/` |
| E5-16 | Does Suite A strict efficacy unlock only for versions separated by Suite B? | `run_readback_tierB.py` on `v14..v16` | `outputs/p15-suitea-interesting-v14-v16-bestcmd-cell4-512-s200-seed1/` |
| E5-17 | Do adaptive-domain/nonlocal gates cause a scale-dependent Suite-B kink (`delta=0.01` vs `delta=0.02`)? | `run_readback_tierC.py` gate toggles on `v16` | `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/`, `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/` |
| E5-18 | For `v12..v15`, does Suite-B behavior change materially between `delta=0.05` and `delta=0.1` under best profiles? | `run_readback_tierC.py` (`v12..v15`, `delta in {0.05,0.1}`) | `outputs/p15-suiteb-v12-v15-delta0p05-0p1-bestcmd-cell4-512-s200-seed1/` |
| E5-19 | At fixed v16 settings and `delta=0.02`, is gain stability determined by version or by cell state (`cell-1..4`)? | `run_readback_tierC.py` (`v16`, `cell-1..4`) | `outputs/p15-suiteb-v16-cell1-4-delta0p02-bestcmd-512-s200-seed1/` |
| E5-20 | For v16 Cell-1, how do domain/nonlocal gates decompose across micro vs meso Suite-B probes? | `run_readback_tierC.py` gate toggles on `cell-1` (`delta in {0.01,0.02}`) | `outputs/p15-suiteb-v16-cell1-delta0p01-0p02-gateablation-bestcmd-512-s200-seed1-rerun2/` |

## E5-01 — Fixed-Profile Efficacy Pack

Command:

```bash
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh
```

Artifacts:
- `outputs/p15-iter5-efficacy/summary/comparison_metrics.tsv`
- `outputs/p15-iter5-efficacy/summary/comparison_summary.md`

Observed:
- all conditions failed strict all-pass in fixed v16 profile.
- `OCR_active` was uniformly far below 0.05 (largest `blob=0.00607`).

Interpretation:
- under fixed profile, composed seeds are structurally valid but strict efficacy is OCR-limited.
- baseline test motivated regime diagnostics (kappa/blend) rather than seed redesign.

## E5-02 — Test 1 (`kappa_grad` Sweep)

Command:

```bash
bash experiments/scripts/run_landscape_iteration5_diag_tests.sh
```

Test-1 rows (`outputs/p15-iter5-diagnostic-tests/summary.tsv`):

| kappa factor | OCR_active | FRG1 | FRG_ratio | LCE_auc | corr(DeltaPhi,DeltaG preblend) |
|---:|---:|---:|---:|---:|---:|
| x1 | 4.42e-06 | 0.1663 | 0.8185 | 0.1523 | 0.3514 |
| x3 | 2.72e-05 | 0.1771 | 0.5855 | 0.4792 | 0.0901 |
| x10 | 2.21e-03 | 0.0993 | 0.7168 | 2.7879 | 0.8586 |

Interpretation:
- higher `kappa_grad` clearly amplifies metric-sensitive coupling and lag accumulation.
- this alone did not cross strict OCR gate in this test pack, but it opened a viable regime for blend search.

## E5-03 — Test 2 (`dV` Scale Sweep)

Test-2 rows (`outputs/p15-iter5-diagnostic-tests/summary.tsv`):

| dV scale alpha | OCR_active | FRG1 | FRG_ratio | LCE_auc |
|---:|---:|---:|---:|---:|
| 1.0 | 0.001279 | 0.03138 | 0.6680 | 0.02018 |
| 0.3 | 0.001206 | 0.03065 | 1.0577 | 0.01759 |
| 0.1 | 0.001182 | 0.01145 | 0.9766 | 0.01755 |

Interpretation:
- lowering `dV` did not unlock strict efficacy in this short-horizon diagnostic.
- primary lever remained operator-conditioning/blend, not simple reaction attenuation.

## E5-04 — Cell-4 Blend Sweep (`kappa x10`)

Command template:

```bash
OUT_ROOT=... \
INIT_FIELD=outputs/p15-iter5-efficacy/compiled-fields/cell-4-nx128-ny128/init_field.npz \
BLENDS_CSV='0.0125,0.015,0.0175,0.02,0.0225,0.025,0.03' \
bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh
```

Artifact:
- `outputs/p15-iter5-blend-ablation-cell-4/summary.tsv`

Observed (strict view):
- only `blend=0.0225` was strict-effective for Cell-4 in this sweep.

Interpretation:
- blend is a stability-expressivity control; too low or too high blend misses strict gates through different failure modes.

## E5-05 — Cross-Cell Blend Sweep (Cell-1..4)

Artifacts:
- `outputs/p15-iter5-blend-ablation-cell-1/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-2/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-3/summary.tsv`
- `outputs/p15-iter5-blend-ablation-cell-4/summary.tsv`

Strict-optimal blend by cell (highest OCR among strict passes):
- Cell-1: `0.0175`
- Cell-2: `0.03` (also strict passes at `0.0175`, `0.025`)
- Cell-3: `0.025` (strict passes at `0.015`, `0.02`, `0.0225`, `0.025`)
- Cell-4: `0.0225`

Interpretation:
- there is a shared effective window, but optimum shifts by seed topology.
- one fixed blend is not universally strict-optimal.

## E5-06 — Seed Robustness (3 Seeds)

Run design:
- profile A: best-per-cell blends (`0.0175`, `0.03`, `0.025`, `0.0225`)
- profile B: fixed `0.0225` across all four cells
- seeds: `1,2,3`

Artifacts:
- `outputs/p15-iter5-seed-robustness/seed_robustness_rows.tsv`
- `outputs/p15-iter5-seed-robustness/seed_robustness_aggregate.tsv`

Aggregate strict result:
- best-per-cell: `7/12`
- fixed-0225: `5/12`

Per-cell strict pass rates:
- best-per-cell: Cell-1 `2/3`, Cell-2 `2/3`, Cell-3 `2/3`, Cell-4 `1/3`
- fixed-0225: Cell-1 `0/3`, Cell-2 `1/3`, Cell-3 `3/3`, Cell-4 `1/3`

Interpretation:
- fixed `0.0225` is transferable but not robust for all cells.
- per-cell tuning materially improves strict robustness for Cell-1 and Cell-2.

## E5-07 — Strict vs Loose Disagreement Audit (Cell-1 @ Fixed 0.0225)

Artifacts:
- `outputs/p15-iter5-threshold-audit-cell1-fixed0225-v2/disagreement_by_seed.tsv`

Per-seed strict failures:
- seed 1: `OCR_active`, `|DeltaRLI_auc|`
- seed 2: `OCR_active`
- seed 3: `OCR_active`

Strict margins:
- `strict_margin_OCR`: `-0.00522`, `-0.00462`, `-0.00438`

Interpretation:
- strict miss is systematic (not seed noise): this configuration sits just below OCR threshold.
- loose efficacy signals can coexist with strict failure.

## E5-08 — Auto-Tuning and Failure-Count Instrumentation

New blend summary outputs now include:
- `nearest_pass_blend`
- `nearest_pass_delta_blend`
- `nearest_pass_note`
- `strict_failed_counts` (summary JSON)

Example at fixed `0.0225`:
- Cell-1: nearest strict pass `0.0175` (delta `-0.0050`)
- Cell-2: nearest strict pass `0.0250` (delta `+0.0025`)

New robustness summary outputs include strict gate fail counters:
- `fail_OCR_active_count`
- `fail_FRG1_count`
- `fail_FRG2_count`
- `fail_FRG_ratio_count`
- `fail_LCE_auc_count`
- `fail_abs_DeltaRLI_count`

## E5-09 — Suite A/B Disambiguation Run (Log Entry)

Run intent:
- validate whether the same v16 envelope can show:
  - strong Suite-A efficacy signal,
  - but weak Suite-B local gain stability.

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `nx=512`, `ny=512`, `dx=0.1`, `steps=500`, `seed=1`
- `kappa_grad=2.0`, `metric_blend=0.0225`
- `--closure-mode soft --nonlocal-mode off --domain-mode fixed`

Runs:
- Suite A:
  - `beta_rb_baseline=0.0`, `beta_rb=1.0`, `frg_beta2=2.0`
- Suite B:
  - `beta_star=1.0`, `beta_delta=0.1` (`1.0,1.1,1.2`)
  - follow-up `beta_delta=0.05` (`1.0,1.05,1.1`)

Artifacts:
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteA/simulation-v16-cuda/seed-1/scores.json`
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p1/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p05/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/summary.md`

Result snapshot:
- Suite A:
  - strict `Not-effective` (failed: `OCR_active`, `FRG_ratio`)
  - high efficacy indicators (`LCE_C_auc`, `DeltaRLI_auc`) present
- Suite B:
  - `FRG_ratio_B=0.4557` (`delta=0.1`) and `0.4687` (`delta=0.05`)
  - both `decision_gain_stability=Fail`

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — v16 Cell-4 Suite A vs Suite B Disambiguation (512x512, steps=500)`

## E5-10 — Suite-B Operating-Point Sweep + Blend Nudge (Log Entry)

Run intent:
- test whether low `FRG_ratio_B` is specific to `beta*=1.0` or persistent across operating points.
- test whether a small blend nudge can restore gain stability.

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `nx=512`, `ny=512`, `dx=0.1`, `steps=500`, `seed=1`
- base blend `0.0225`
- Suite-B sweep: `beta_delta=0.05`, `beta* in {0.2, 0.5, 1.0, 1.5}`
- blend nudge case: `beta*=1.0`, `beta_delta=0.05`, `blend=0.025`

Artifacts:
- sweep:
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/summary.md`
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar*/simulation-v16-cuda/seed-1/tierC_scores.json`
- blend nudge:
  - `outputs/p15-suiteb-v16-cell4-512-s500-seed1-blend-nudge/betaStar1p0-blend0p025/simulation-v16-cuda/seed-1/tierC_scores.json`

Result snapshot:
- sweep `FRG_ratio_B` values: `0.5129`, `0.4960`, `0.4687`, `0.4872` (all `decision_gain_stability=Fail`)
- blend nudge (`0.0225 -> 0.025` at `beta*=1`):
  - `FRG_ratio_B: 0.4687 -> 0.5012` (`+0.0325`), still `Fail`
- conditioning witness snapshot:
  - `deg_detK_frac_ref=1.0` across sweep
  - `deg_detg_frac_ref=0.0` across sweep
  - `corr(FRG_ratio_B, detK_mean_median_ref)=-0.9602`

Interpretation snapshot:
- instability is not localized to `beta*=1.0`; low `FRG_ratio_B` persists across tested operating points.
- blend nudge improves ratio slightly but does not change regime classification.
- evidence supports persistent K-side floor/constrained-manifold behavior as primary limiter in this envelope.
- `rb_vs_grad` variation does not explain the dominant effect by itself; K-floor engagement remains the stronger mechanism indicator.

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — Suite-B Operating-Point Sweep + Conditioning Witness (v16, Cell-4)`

## E5-11 — Suite-B detK-Floor Ablation (`512x512`, `200` steps)

Run intent:
- test the causal hypothesis: if the detK regularization floor is relaxed, does Suite-B local gain ratio move toward linear-ish behavior?

Implementation note:
- added simulator runtime knob in `simulation-v16-cuda.py`:
  - `--detk-min` (default `1e-6`, backward-compatible).

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B: `beta_star=1.0`, `beta_delta=0.05`
- fixed solver profile: `closure=soft`, `nonlocal=off`, `domain=fixed`
- fixed blend: `metric_blend=0.0225`

Command shape (Tier-C):
- same as `r512_s200` baseline, with:
  - simulator extra arg `--detk-min 1e-8`
  - witness thresholds aligned to floor: `--detk-floor-value 1e-8 --deg-detk-floor 1.1e-8`

Artifacts:
- ablation:
  - `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/r512_s200_detk1e-8/simulation-v16-cuda/seed-1/tierC_scores.json`
  - `outputs/p15-suiteb-v16-cell4-detk-floor-ablation/r512_s200_detk1e-8/simulation-v16-cuda/seed-1/report_B.md`
- reference (pre-existing):
  - `outputs/p15-suiteb-v16-cell4-regime-probe-2x2/r512_s200/simulation-v16-cuda/seed-1/tierC_scores.json`

Result snapshot:
- reference (`detK floor=1e-6`):
  - `FRG_ratio_B=0.6429`
  - `detK_min_q10_ref=~1e-6`
- ablation (`detK floor=1e-8`):
  - `FRG_ratio_B=0.4754`
  - `detK_min_q10_ref=~1e-8`
  - `detK_floor_pinned_q10=true`
  - `detK_floor_pinned_frac=1.0`
  - `deg_detK_frac_ref=1.0`

Interpretation snapshot:
- lowering detK floor did change the operating floor (`detK_min_q10_ref` followed `1e-8`),
- but did not release floor-pinned behavior, and did not improve gain stability.
- in this envelope, detK-floor value alone is not sufficient to recover Suite-B pass behavior.

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — Suite-B detK-Floor Ablation (v16, Cell-4, 512x512, steps=200)`

## E5-12 — detK Regularizer-Form Probe (`abs_clamp`, `pos_floor`, `spd_shift`)

Run intent:
- test whether changing detK regularization form changes Suite-B gain-stability outcome at fixed envelope.

Implementation note:
- `simulation-v16-cuda.py` now exposes:
  - `--detk-reg-mode {abs_clamp,pos_floor,spd_shift}`
  - `--eig-min`, `--eig-shift-max` (`spd_shift` mode).
- Tier-C witness extraction was extended with raw-det and clamp-hit fields.

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B: `beta_star=1.0`, `beta_delta=0.05`
- fixed profile: `metric_blend=0.0225`, `closure=soft`, `nonlocal=off`, `domain=fixed`, `detk_min=1e-6`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_absclamp/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_posfloor/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_spdshift/simulation-v16-cuda/seed-1/tierC_scores.json`

Result snapshot:
- `abs_clamp` vs `pos_floor`:
  - identical outputs in this run (`FRG_ratio_B=0.6429`, same witness values).
- `spd_shift` (`eig_min=1e-6`):
  - `FRG_ratio_B=0.5179` (still Fail; lower than baseline mode),
  - `eig_shift_mean_median_ref=7.73e-11`,
  - `eig_shift_max_median_ref=1.00e-6`.
- raw witness (all modes):
  - `detK_raw_neg_frac_median_ref ~= 7.63e-06` (near-zero),
  - `detK_raw_abs_lt_floor_frac_median_ref ~= 0.5635` (high floor-hit occupancy).

Interpretation snapshot:
- negative detK is not the dominant branch in this envelope (near-zero median fraction),
- dominant limiter remains widespread near-floor raw detK occupancy,
- changing regularization form at current `detk_min/eig_min` does not recover Suite-B pass behavior.

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — detK Regularizer-Form Probe (abs_clamp vs pos_floor vs spd_shift)`

## E5-13 — Global Isotropic Lift Sweep (`K-iso-eps`) + Postshift Witness

Run intent:
- test whether unconditional diagonal lift (`K += epsI`) reduces effective floor usage and restores Suite-B local gain stability.

Implementation note:
- `simulation-v16-cuda.py` adds:
  - `--k-iso-eps` (default `0.0`)
- Tier-C witness extraction adds postshift and scale metrics:
  - `detK_postshift_abs_lt_floor_frac_median_ref`
  - `detK_used_floor_frac_median_ref`
  - `lambda2_post_q10/q50/q90_median_ref`
  - `K_xx_abs_median_ref`, `K_yy_abs_median_ref`, `traceK_median_ref`, `froK_median_ref`

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B: `beta_star=1.0`, `beta_delta=0.05`
- fixed profile: `metric_blend=0.0225`, `closure=soft`, `nonlocal=off`, `domain=fixed`
- fixed regularizer mode: `detk_reg_mode=abs_clamp`, `detk_min=1e-6`
- sweep: `k_iso_eps in {0, 1e-4, 1e-3, 1e-2}`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps0/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-4/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-3/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-2/simulation-v16-cuda/seed-1/tierC_scores.json`

Result snapshot:
- `eps=0`:
  - `FRG_ratio_B=0.6429`
  - `detK_postshift_abs_lt_floor_frac=0.5635`
  - `detK_used_floor_frac=0.5635`
- `eps=1e-4`:
  - `FRG_ratio_B=0.5205`
  - `detK_postshift_abs_lt_floor_frac=0.5634`
  - `detK_used_floor_frac=0.5634`
- `eps=1e-3`:
  - `FRG_ratio_B=0.4980`
  - `detK_postshift_abs_lt_floor_frac=0.0`
  - `detK_used_floor_frac=0.0`
- `eps=1e-2`:
  - `FRG_ratio_B=0.4987`
  - `detK_postshift_abs_lt_floor_frac=0.0`
  - `detK_used_floor_frac=0.0`

Interpretation snapshot:
- unconditional isotropic lift can remove postshift/final floor use (`eps >= 1e-3`),
- but gain-stability remains failed (`FRG_ratio_B ~ 0.5`).
- this is strong evidence that det-floor usage is not the only source of concavity in this envelope.
- likely residual source is downstream nonlinearity in the full K->g->blend pipeline.

Scale snapshot:
- `traceK_median_ref` is approximately `2.28e-4` in this envelope.
- tested lifts span from sub-trace (`1e-4`) to much larger than trace (`1e-3`, `1e-2`).

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — Global Isotropic Lift Probe (K-iso-eps) with Postshift Witness`

## E5-14 — Blend Sweep with Floor-Use Eliminated (`k_iso_eps=1e-3`)

Run intent:
- determine whether blend is the dominant remaining lever once effective det-floor usage is removed.

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B: `beta_star=1.0`, `beta_delta=0.05`
- fixed conditioning:
  - `detk_reg_mode=abs_clamp`, `detk_min=1e-6`
  - `k_iso_eps=1e-3`
- blend sweep:
  - `metric_blend in {0.01, 0.015, 0.02, 0.0225, 0.025, 0.03}`

Artifacts:
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p01/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p015/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p02/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p0225/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p025/simulation-v16-cuda/seed-1/tierC_scores.json`
- `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p03/simulation-v16-cuda/seed-1/tierC_scores.json`

Result snapshot:
- all six points remain `decision_gain_stability=Fail`.
- `FRG_ratio_B` range: `0.4104 .. 0.5023`.
- floor-use witnesses remain zero throughout:
  - `detK_used_floor_frac_median_ref=0.0`
  - `detK_postshift_abs_lt_floor_frac_median_ref=0.0`

Interpretation snapshot:
- with effective floor usage eliminated, blend sweep alone does not recover local gain linearity.
- this strengthens the conclusion that Suite-B concavity is not primarily a det-floor artifact and not resolved by blend tuning alone in this envelope.
- likely dominant nonlinearity remains in broader transport-response dynamics under this operating profile.
- locked-in reading for this envelope:
  - detK floor artifact and blend-window artifact are both exonerated as primary causes of low `FRG_ratio_B`,
  - Suite-B fail reflects intrinsic concave controllability of the coupled system at this operating point.
- interpretive policy:
  - keep Suite-B as regime classifier (controllable-linear-ish vs concave/brittle),
  - do not treat linear-ish pass as prerequisite for read-back efficacy claims in this regime.

Interpretation handoff:
- authoritative interpretation for this run is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — Blend Sweep in Stabilized-K Regime (k_iso_eps=1e-3)`

## E5-15 — Cross-Version Suite-B Matrix Using File-Header Best Profiles

Goal:
- test whether each version transitions into the same stabilized-K regime under the same `k_iso_eps` intervention when run with its own file-header best-profile flags.

Command family:
- `run_readback_tierC.py` per version (`v12..v16`), envelope:
  - `cell-4`, `512x512`, `dx=0.1`, `steps=200`, `seed=1`
  - Suite B: `beta*=1.0`, `delta=0.05`
  - shared: `metric_blend=0.0225`, `detk_reg_mode=abs_clamp`, `detk_min=1e-6`
  - modes: `k_iso_eps=0` and `k_iso_eps=1e-3`

Artifacts:
- `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/summary.md`

Observed summary:
- `k_iso_eps=0`: all versions concave (`FRG_ratio_B ~ 0.49..0.64`), none pass.
- `k_iso_eps=1e-3`:
  - `v12..v15` ratios drop further (`more concave`),
  - `v16` rises from `0.4886 -> 0.6783`.
- conditioning witness split:
  - `v12..v15`: `detK_used_floor_frac_median_ref` remains high (`~0.555..0.559`),
  - `v16`: `detK_used_floor_frac_median_ref=0.0`.

Interpretation:
- same isotropic lift does not induce the same operator regime in all versions.
- v16 uniquely transitions out of floor-used inversion in this envelope.
- this creates a causal fork for Suite-A follow-up.

## E5-16 — Suite-A Follow-up on Interesting Versions (`v14..v16`)

Goal:
- test whether Suite-B separation predicts strict efficacy differences.

Command family:
- `run_readback_tierB.py` on `v14`, `v15`, `v16` with each file-header best profile.
- same envelope as E5-15.
- Suite A betas: `(0,1,2)`.
- modes: `k_iso_eps=0`, `k_iso_eps=1e-3`.

Artifacts:
- `outputs/p15-suitea-interesting-v14-v16-bestcmd-cell4-512-s200-seed1/summary.md`

Observed summary:
- `k_iso_eps=0`:
  - `v14`: strict `Not-effective` (fails `FRG_ratio`),
  - `v15`: strict `Not-effective` (fails `OCR_active`, `FRG_ratio`),
  - `v16`: loose `Effective`, strict `Not-effective` (fails `|DeltaRLI_auc|`).
- `k_iso_eps=1e-3`:
  - `v14`: strict `Not-effective` (fails `FRG_ratio`),
  - `v15`: strict `Not-effective` (fails `FRG_ratio`),
  - `v16`: strict `Effective`.

Interpretation:
- v16 is the only version in this envelope with a strict-effective regime switch under stabilized K.
- v14/v15 remain FRG-ratio-limited.
- Suite B acted as intended: not as a replacement for efficacy, but as a regime discriminator that predicts where strict efficacy can unlock.

Regime-label update:
- Tier-C interpretation now distinguishes:
  - `clamp-dominated concavity`,
  - `transport-dominated concavity`,
  - `linear-ish`.
- this avoids collapsing all low-ratio cases into one bucket and captures the v16 stabilized-K transition semantics.

## E5-17 — Two-Scale Gate-Ablation Sign Flip (`v16` only, Suite B)

Goal:
- test whether the `delta=0.01` low-ratio behavior is caused by adaptive-domain/nonlocal gates.
- repeat same toggles at `delta=0.02` to check scale sensitivity.

Run envelope:
- `simulation-v16-cuda.py`, `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B with `beta*=1.0`
- fixed profile:
  - `closure=soft`
  - `metric_blend=0.0225`
  - `detk_reg_mode=abs_clamp`
  - `detk_min=1e-6`
  - `k_iso_eps=1e-3`
  - `operator_diagnostics=on`
- quality diagnostics enabled:
  - `run_noise_floor`
  - active-mask overlap witnesses
  - stepwise FRG ratio witness

Gate toggles:
- control: `domain=adaptive`, `nonlocal=on`
- A: `domain=fixed`, `nonlocal=on`
- B: `domain=adaptive`, `nonlocal=off`
- C: `domain=fixed`, `nonlocal=off`

Artifacts:
- `delta=0.01` control:
  - `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-rerun-newdiag/simulation-v16-cuda/seed-1/tierC_scores.json`
- `delta=0.01` gate ablations:
  - `outputs/p15-suiteb-delta0p01-v16-bestcmd-cell4-512-s200-seed1-gateablation/`
- `delta=0.02` control + gate ablations:
  - `outputs/p15-suiteb-delta0p02-v16-bestcmd-cell4-512-s200-seed1-gateablation/`

Observed summary:

`delta=0.01`:
- control: `FRG_ratio_B=0.3767`
- A: `0.5397`
- B: `0.4000`
- C: `0.4467`

`delta=0.02`:
- control: `FRG_ratio_B=0.7515`
- A: `0.4769`
- B: `0.5278`
- C: `0.5807`

Sign-flip (ablation minus control):
- A: `+0.1630` at `delta=0.01`, `-0.2746` at `delta=0.02`
- B: `+0.0233` at `delta=0.01`, `-0.2237` at `delta=0.02`
- C: `+0.0701` at `delta=0.01`, `-0.1708` at `delta=0.02`

Quality checks:
- `detK_used_floor_frac_median_ref=0.0` across all `delta=0.01` and `delta=0.02` runs.
- `FRG_noise=0.0` across all runs.
- active-mask overlaps remained high (`~0.85..0.95`).
- stepwise FRG-ratio witnesses preserved the same ordering as aggregate ratios.

Interpretation:
- gate effect is scale-dependent:
  - at `delta=0.01`, adaptive+nonlocal acts as a micro-kink amplifier (lowest ratio in control).
  - at `delta=0.02`, adaptive+nonlocal acts as a meso-scale stabilizer (highest ratio in control).
- domain adaptivity is the dominant gate contributor; nonlocal is secondary.
- this resolves the apparent inconsistency between earlier `delta=0.01` and `delta=0.02` outcomes.
- recommended reporting policy:
  - treat Suite B as two-scale (`B-micro` at `delta=0.01`, `B-meso` at `delta=0.02`) rather than one scalar pass/fail.

Interpretation handoff:
- authoritative comparison narrative is stored in:
  - `experiments/papers/15D-CoherenceLandscape-ComparisonNote-Iteration5.md`
  - section: `Addendum — Two-Scale Gate-Ablation Sign Flip (v16, Suite B, delta=0.01 vs delta=0.02)`

## E5-18 — v12-v15 Delta Sweep (`delta=0.05` vs `delta=0.1`) Under Best Profiles

Goal:
- test whether `v12..v15` leave the same Suite-B regime when delta increases from `0.05` to `0.1`.

Run envelope:
- lanes: `simulation-v12-cuda.py`, `simulation-v13-cuda.py`, `simulation-v14-cuda.py`, `simulation-v15-cuda.py`
- landscape: `cell-4`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B:
  - `beta*=1.0`
  - `delta in {0.05, 0.1}`
- common controls:
  - `metric_blend=0.0225`
  - `detk_reg_mode=abs_clamp`
  - `detk_min=1e-6`
  - `k_iso_eps=1e-3`
- diagnostics:
  - `run_noise_floor`

Artifacts:
- summary:
  - `outputs/p15-suiteb-v12-v15-delta0p05-0p1-bestcmd-cell4-512-s200-seed1/summary.md`
- per-run packets:
  - `outputs/p15-suiteb-v12-v15-delta0p05-0p1-bestcmd-cell4-512-s200-seed1/delta-*/v*/simulation-v*-cuda/seed-1/tierC_scores.json`

Observed summary (`FRG_ratio_B`):

| delta | v12 | v13 | v14 | v15 |
|---:|---:|---:|---:|---:|
| 0.05 | 0.5258 | 0.5258 | 0.4850 | 0.4009 |
| 0.1  | 0.5743 | 0.5743 | 0.4842 | 0.6118 |

Shared diagnostics:
- all runs: `gain_stability_pass_B=false`, `FRG_noise=0`.
- all runs: high mask overlaps (`~0.80..0.84`).
- all runs: `detK_used_floor_frac_median_ref ~ 0.555..0.559`.

Interpretation:
- all versions remain clamp-dominated at both deltas; no regime switch is observed.
- delta changes modify ratios within the same projected/clamp manifold:
  - `v12/v13`: `0.526 -> 0.574`,
  - `v14`: `0.485 -> 0.484` (flat),
  - `v15`: `0.401 -> 0.612` (largest shift).
- FRG normalization consistency check passes:
  - `FRG1_B` approximately halves when delta doubles (`0.05 -> 0.1`) across versions.

Consequence:
- for `v12..v15`, Suite B is best interpreted as a regime fingerprint (comparative concavity profile), not as a near-term pass path to linear-ish controllability without operator-level conditioning changes.

## E5-19 — v16 Cell-Dependence Test (`cell-1..4`, Suite B `delta=0.02`)

Goal:
- test whether v16 gain-stability outcome at fixed settings is a version-level invariant or a cell/state-dependent regime.

Run envelope:
- lane: `simulation-v16-cuda.py`
- cells: `cell-1`, `cell-2`, `cell-3`, `cell-4`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`, `seed=1`
- Suite B:
  - `beta*=1.0`
  - `delta=0.02` (`1.00/1.02/1.04`)
- fixed profile:
  - `closure=soft`
  - `nonlocal=on`
  - `domain=adaptive`
  - `operator_diagnostics=on`
- fixed conditioning:
  - `metric_blend=0.0225`
  - `detk_reg_mode=abs_clamp`
  - `detk_min=1e-6`
  - `k_iso_eps=1e-3`
- diagnostics:
  - `run_noise_floor`

Artifacts:
- run root:
  - `outputs/p15-suiteb-v16-cell1-4-delta0p02-bestcmd-512-s200-seed1/`
- summary:
  - `outputs/p15-suiteb-v16-cell1-4-delta0p02-bestcmd-512-s200-seed1/summary.md`
- per-cell packets:
  - `outputs/p15-suiteb-v16-cell1-4-delta0p02-bestcmd-512-s200-seed1/cell-*/simulation-v16-cuda/seed-1/{scores.json,tierC_scores.json}`

Observed summary:
- `cell-1`: `FRG_ratio_B=0.8676`, `gain_stability_pass_B=true`, `regime_B=linear-ish`, `decision_strict_A=Effective`.
- `cell-2`: `0.4437`, `Fail`, `transport-dominated concavity`, strict-fail `FRG_ratio`.
- `cell-3`: `0.3991`, `Fail`, `transport-dominated concavity`, strict-fail `FRG_ratio`.
- `cell-4`: `0.4630`, `Fail`, `transport-dominated concavity`, strict-fail `FRG_ratio`.

Artifact exclusion checks:
- all cells: `detK_used_floor_frac_median_ref=0.0`.
- all cells: `FRG_noise=0.0`.
- all cells: high active-mask overlap (`~0.86..0.94`).

Counterexample to simple channel-ratio explanations:
- `cell-1` (linear-ish) has lower `rb_vs_grad_median_ref` (`0.0683`) than `cell-2/3` (`~0.075..0.076`).
- `cell-1` has higher `T_rb_cv_median_ref` (`6.79`) than concave cells (`~5.09..5.38`).
- therefore the split is not explained by gross rb-share magnitude or lower rb variability.

Interpretation:
- v16 gain stability is cell/state-dependent under fixed implementation and conditioning.
- this is a strong RC-consistent result:
  - one implementation supports both controllable linear-ish and concave regimes depending on composed field structure.
- likely driver class is structural (geometry/support/gating alignment), not numeric conditioning artifacts.

Telemetry gap identified:
- no explicit domain-adapt activity fields are currently exported in Tier-C scores.
- next telemetry improvement:
  - add per-step/per-run domain-adapt activity witnesses so the cell split can be causally attributed rather than inferred.

## E5-20 — v16 Cell-1 Gate Decomposition at Two Scales (`delta=0.01` and `delta=0.02`)

Goal:
- isolate why `cell-1` fails at micro scale (`delta=0.01`) but passes at meso scale (`delta=0.02`) under the same v16 profile.
- quantify per-gate contributions: domain adaptivity (A), nonlocal coupling (B), both off (C).

Run envelope:
- lane: `simulation-v16-cuda.py`
- landscape: `cell-1`, `seed=1`
- `nx=512`, `ny=512`, `dx=0.1`, `steps=200`
- Suite B:
  - `beta*=1.0`
  - `delta in {0.01, 0.02}`
- fixed profile:
  - `closure=soft`
  - `operator_diagnostics=on`
- fixed conditioning:
  - `metric_blend=0.0225`
  - `detk_reg_mode=abs_clamp`
  - `detk_min=1e-6`
  - `k_iso_eps=1e-3`
  - `domain_adapt_strength=0.3`
- diagnostics:
  - `run_noise_floor`

Artifacts:
- run root:
  - `outputs/p15-suiteb-v16-cell1-delta0p01-0p02-gateablation-bestcmd-512-s200-seed1-rerun2/`
- summary:
  - `outputs/p15-suiteb-v16-cell1-delta0p01-0p02-gateablation-bestcmd-512-s200-seed1-rerun2/summary.md`
- per-case packets:
  - `outputs/p15-suiteb-v16-cell1-delta0p01-0p02-gateablation-bestcmd-512-s200-seed1-rerun2/delta-*/{control,A-domain-fixed,B-nonlocal-off,C-both-off}/simulation-v16-cuda/seed-1/tierC_scores.json`

Observed summary (`FRG_ratio_B`):
- `delta=0.01`:
  - control: `0.3784`
  - A (`domain fixed`): `0.5621`
  - B (`nonlocal off`): `0.2974`
  - C (both off): `0.2977`
- `delta=0.02`:
  - control: `0.8676` (only pass)
  - A (`domain fixed`): `0.5838`
  - B (`nonlocal off`): `0.4974`
  - C (both off): `0.5739`

Gate effect vs control:
- `delta=0.01`:
  - `A-control=+0.1837`
  - `B-control=-0.0811`
  - `C-control=-0.0807`
- `delta=0.02`:
  - `A-control=-0.2838`
  - `B-control=-0.3702`
  - `C-control=-0.2937`

Interpretation:
- domain gate flips sign by scale:
  - micro (`delta=0.01`): domain adaptivity is kink-amplifying.
  - meso (`delta=0.02`): domain adaptivity is stabilizing and needed for the controllability window.
- nonlocal does not flip sign in this cell:
  - nonlocal removal hurts at both scales, with larger harm at meso scale.
- only full adaptive+nonlocal control reaches pass at `delta=0.02`; all ablations fail.

Artifact exclusion checks:
- all 8 runs: `detK_used_floor_frac_median_ref=0.0`.
- all 8 runs: `FRG_noise=0.0`.
- active-mask overlaps remain high (`~0.90..0.96`).

## Interpretation Narrative and Step-Selection Rationale

This section records the exact reasoning path that selected each next experiment.

1. Fixed-profile efficacy failed strict gates (E5-01), mainly on OCR.
- Observation:
  - all conditions missed `OCR_active >= 0.05`; best value was still far below threshold.
- Inference:
  - issue is not compile/load plumbing; bottleneck is dynamic regime under fixed solver profile.
- Why next step:
  - move to mechanism probes (operator sensitivity and reaction scaling) before changing seeds.

2. Kappa probe showed operator sensitivity is real (E5-02).
- Observation:
  - increasing `kappa_grad` increased coupling indicators and lag accumulation; preblend coupling strengthened.
- Inference:
  - geometry can matter when operator sensitivity is high enough; this is a regime issue, not a seed-validity issue.
- Why next step:
  - test whether reaction-term attenuation (`dV`) is the primary blocker, to separate mechanisms.

3. dV scaling did not unlock strict efficacy (E5-03).
- Observation:
  - reducing `dV` did not produce a clear strict gain in the tested horizon.
- Inference:
  - simple “reaction washout” is not the dominant lever in this setup.
- Why next step:
  - focus on blend conditioning at high-kappa regime, where coupling signal exists.

4. Blend ablation revealed a narrow stability/expressivity window (E5-04).
- Observation:
  - Cell-4 strict pass appears in a narrow blend region; outside it, failures return.
- Inference:
  - blend is a control knob between preserving useful metric differences and over-damping/over-conditioning.
- Why next step:
  - test transferability and per-cell optimum shift (same sweep on Cell-1..3).

5. Cross-cell sweep confirmed shared window but shifted optima (E5-05).
- Observation:
  - all strict-optimal blends lie in `0.0175..0.03`, but best point differs by cell.
- Inference:
  - topology-dependent routing shifts the optimum inside a common window.
- Why next step:
  - quantify seed sensitivity and robustness (3-seed evaluation).

6. Seed robustness separated transferable from robust settings (E5-06).
- Observation:
  - fixed `0.0225` is transferable but not uniformly robust; per-cell tuning improves strict pass rate.
- Inference:
  - a single default can be useful for exploration, but strict claims need per-cell robustness checks.
- Why next step:
  - resolve strict-vs-loose interpretation ambiguity so robustness claims are audit-safe.

7. Strict-vs-loose disagreement was systematic, not accidental (E5-07).
- Observation:
  - Cell-1 fixed `0.0225` had loose Effective but strict Not-effective for all 3 seeds.
  - `strict_margin_OCR` stayed negative with low variance.
- Inference:
  - this is a classifier-boundary effect, not logging noise or threshold drift.
- Why next step:
  - add explicit strict failure/margin fields and automated tuning guidance.

8. Instrumentation completed the audit loop (E5-08).
- Observation:
  - nearest strict-pass blend and strict fail counts make next runs actionable.
- Inference:
  - interpretation is now reproducible and low-ambiguity across agents/runs.
- Why next step:
  - shift from discovery to controlled parameter navigation with strict-first reporting.

### Practical interpretation rules derived from Iteration-5

- If strict fails only on `OCR_active`:
  - treat as “present causal signal, insufficient rb dominance in active mask,” and move toward `nearest_pass_blend`.
- If strict fails on `FRG_ratio`:
  - treat as saturation/conditioning issue; adjust blend toward region with stronger ratio support.
- If strict fails on `|DeltaRLI|` only:
  - treat as weak loop-shift visibility; keep regime and test horizon/seed robustness before redesigning seeds.
- If loose is Effective but strict is Not-effective:
  - report both labels and list `strict_failed_thresholds`; do not use loose label for claim-grade conclusion.

## Parameter Exploration Protocol (Reproducible)

1. Start from strict thresholds:
- lock `THRESHOLDS_JSON=experiments/scripts/landscape_readback_thresholds.json`.

2. Find operator-sensitive regime:
- run kappa probe (`x1,x3,x10`) and keep regime with nontrivial FRG/LCE response.

3. Run blend micro-sweep per cell:
- use `0.0125..0.03` around current best.
- inspect `decision_strict`, `strict_failed_thresholds`, and `nearest_pass_*`.

4. Choose candidate blend:
- smallest blend in window that is strict-effective and not obviously degeneracy-dominated.

5. Run 3-seed robustness:
- require acceptable strict pass rate for claim-grade settings.

6. If strict fails, use failure-specific move:
- fail `OCR_active` only: move toward nearest strict-pass blend from summary.
- fail `FRG_ratio`: adjust blend toward non-saturated region (usually away from current failure edge).
- fail `|DeltaRLI|` only: increase horizon or revisit blend after OCR/FRG are stable.

## Next-Step Rationale (Post Iteration-5)

These are the immediate next experiments implied by the Iteration-5 evidence:

1. Strict-first retuning for weak cells at fixed default blend.
- Why:
  - fixed `0.0225` underperforms strictly on Cell-1 and Cell-2 for known gate reasons.
- How:
  - use per-cell nearest-pass suggestions from blend summaries as first candidates.

2. Robustness confirmation at tuned blends.
- Why:
  - strict effectiveness must survive seed variability to support comparison claims.
- How:
  - run 3-seed (or more) checks at selected tuned blends and report strict fail counts per gate.

3. Controlled default-vs-tuned comparison policy.
- Why:
  - both a transferable default and per-cell tuned points are needed for different goals.
- How:
  - use fixed `0.0225` for cross-cell exploratory comparability;
  - use per-cell tuned blends for strict claim-grade tables.

## Interpretation Rules for Reporting

For claims/comparison:
- use `decision_strict` / `paper15_effective`.

For exploratory diagnostics:
- `decision_loose` is valid, but must not be reported as strict efficacy.

On strict failure, always report:
- `strict_failed_thresholds`
- relevant `strict_margin_*`
- `thresholds_source`

## Reproducibility Command Set (Iteration-5)

```bash
# Baseline efficacy pack
bash experiments/scripts/run_landscape_iteration5_efficacy_pack.sh

# Diagnostic tests (kappa + dV)
bash experiments/scripts/run_landscape_iteration5_diag_tests.sh

# Blend sweep (example cell-1)
OUT_ROOT=outputs/p15-iter5-blend-ablation-cell-1 \
INIT_FIELD=outputs/p15-iter5-efficacy/compiled-fields/cell-1-nx128-ny128/init_field.npz \
BLENDS_CSV='0.0125,0.015,0.0175,0.02,0.0225,0.025,0.03' \
THRESHOLDS_JSON=experiments/scripts/landscape_readback_thresholds.json \
bash experiments/scripts/run_landscape_iteration5_blend_ablation.sh

# Seed robustness aggregation
python experiments/scripts/summarize_seed_robustness.py \
  --runs-root outputs/p15-iter5-seed-robustness \
  --out-dir outputs/p15-iter5-seed-robustness
```

This log is the authoritative Iteration-5 experiment trace for reproducing the path from fixed-profile failure to regime-specific strict efficacy.
