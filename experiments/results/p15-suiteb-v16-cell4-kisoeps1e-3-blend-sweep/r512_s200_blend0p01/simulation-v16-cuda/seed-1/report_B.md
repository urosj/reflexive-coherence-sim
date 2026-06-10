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
- FRG1_B: `7.6827880235510015`
- FRG2_B: `3.859061123975555`
- FRG_ratio_B: `0.5022995704352892`
- FRG_inc_delta_to_2delta: `7.436320710455483`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2977004295647109`
- margin_ratio_max_B: `0.7477004295647108`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0061936334456756574`
- OCR_global_B: `0.002809868051506225`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.04380636655432434`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.04542875103652477`
- log_detK_mean_median_ref: `-3.0916100953767005`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011074808571720496` / `0.00011074808571720496`
- traceK_median_ref / froK_median_ref: `0.00022149617143440992` / `0.00015662464284105226`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011074808935518377` / `0.00011074804933741689`
- lambda2_raw_q10/q50/q90 medians: `0.00011074794747401029` / `0.00011074804933741689` / `0.283702090382576`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.035294740647077556` / `0.05109819620847702`
- detK_raw_q10/q50/q90 medians: `1.2266225812851417e-08` / `1.2266255122739267e-08` / `0.09721960872411728`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0002651214599609375` / `0.5648059844970703`
- detK_postshift_q10/q50/q90 medians: `1.2337621910774033e-06` / `1.2337624752944976e-06` / `0.09785472974181175`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011107479804195464` / `0.0011107480968348682` / `0.2847020775079727`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.015`
- detg_mean_median_ref: `62.2514591217041`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.004046064568683505` / `1.5866550207138062` / `0.1261221244931221`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0026289724046364427` / `3.440789818763733`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p01/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p01/simulation-v16-cuda/seed-1/report.md`
