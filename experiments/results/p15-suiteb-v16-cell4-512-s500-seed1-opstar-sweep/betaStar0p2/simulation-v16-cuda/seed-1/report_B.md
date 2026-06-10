# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `0.2`
- beta_delta: `0.05`
- beta_triplet: `[0.2, 0.25, 0.30000000000000004]`

#### 2) Gain-stability outputs
- FRG1_B: `10.516025943825102`
- FRG2_B: `5.393841314932107`
- FRG_ratio_B: `0.5129163187448011`
- FRG_inc_delta_to_2delta: `9.619986488512541`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2870836812551989`
- margin_ratio_max_B: `0.7370836812551989`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.006884758011594769`
- OCR_global_B: `0.00697124305988036`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.04311524198840523`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.027540105395019054`
- detg_mean_median_ref: `66.6757583618164`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- conditioning_samples_ref: `500`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar0p2/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar0p2/simulation-v16-cuda/seed-1/report.md`
