# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v16-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `6.870984137988588`
- FRG2_B: `3.5587576697063543`
- FRG_ratio_B: `0.5179400211434089`
- FRG_inc_delta_to_2delta: `6.952912685672382`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2820599788565912`
- margin_ratio_max_B: `0.7320599788565911`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.04090673822304802`
- OCR_global_B: `0.04121160730370101`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.00909326177695198`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.027133699506521225`
- log_detK_mean_median_ref: `-3.606978803738909`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025862452760338786` / `0.029869759269058705`
- detK_raw_q10/q50/q90 medians: `1.2949034289277961e-08` / `1.2949047611954256e-08` / `0.06523897126317024`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `7.62939453125e-06` / `0.5635700225830078`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5635700225830078` / `0.5635700225830078`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `7.725488651577628e-11` / `1.0000018164646463e-06`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `65.05573272705078`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0017952310154214501` / `0.07180283218622208` / `0.004832838429138064`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.019594834186136723` / `5.97273063659668`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_spdshift/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-detk-regmode-ablation/r512_s200_spdshift/simulation-v16-cuda/seed-1/report.md`
