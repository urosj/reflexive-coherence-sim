# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `0.5`
- beta_delta: `0.05`
- beta_triplet: `[0.5, 0.55, 0.6]`

#### 2) Gain-stability outputs
- FRG1_B: `11.165902086047176`
- FRG2_B: `5.538546531219968`
- FRG_ratio_B: `0.4960232042640242`
- FRG_inc_delta_to_2delta: `9.95655704653101`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.30397679573597586`
- margin_ratio_max_B: `0.7539767957359758`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0025199445937633194`
- OCR_global_B: `0.001836447585202001`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.04748005540623668`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.028138767927885056`
- detg_mean_median_ref: `66.69291305541992`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- conditioning_samples_ref: `500`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar0p5/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-512-s500-seed1-opstar-sweep/betaStar0p5/simulation-v16-cuda/seed-1/report.md`
