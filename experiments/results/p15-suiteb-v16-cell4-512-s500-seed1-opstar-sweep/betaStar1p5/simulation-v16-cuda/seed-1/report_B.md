# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.5`
- beta_delta: `0.05`
- beta_triplet: `[1.5, 1.55, 1.6]`

#### 2) Gain-stability outputs
- FRG1_B: `11.797003722689588`
- FRG2_B: `5.747296087234067`
- FRG_ratio_B: `0.4871826967537193`
- FRG_inc_delta_to_2delta: `11.347733290209108`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.31281730324628076`
- margin_ratio_max_B: `0.7628173032462807`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.006372614060065819`
- OCR_global_B: `0.00609978213622677`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.043627385939934184`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.029337345622479916`
- detg_mean_median_ref: `66.72076797485352`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- conditioning_samples_ref: `500`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar1p5/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar1p5/simulation-v16-cuda/seed-1/report.md`
