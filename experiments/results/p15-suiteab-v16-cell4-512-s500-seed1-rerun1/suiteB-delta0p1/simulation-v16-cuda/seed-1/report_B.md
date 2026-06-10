# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `5.197253635139935`
- FRG2_B: `2.36848308313372`
- FRG_ratio_B: `0.4557182022288379`
- FRG_inc_delta_to_2delta: `5.237998928113907`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.34428179777116213`
- margin_ratio_max_B: `0.794281797771162`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.013046256865915505`
- OCR_global_B: `0.004847236284568877`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0369537431340845`

#### 4) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 5) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p1/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p1/simulation-v16-cuda/seed-1/report.md`
