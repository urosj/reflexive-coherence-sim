# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `500`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `10.962864377465861`
- FRG2_B: `5.137943178235218`
- FRG_ratio_B: `0.46866795039403913`
- FRG_inc_delta_to_2delta: `11.43733260395156`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.3313320496059609`
- margin_ratio_max_B: `0.7813320496059608`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.026234618430887764`
- OCR_global_B: `0.0056452968511047415`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.02376538156911224`

#### 4) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 5) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p05/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteab-v16-cell4-512-s500-seed1-rerun1/suiteB-delta0p05/simulation-v16-cuda/seed-1/report.md`
