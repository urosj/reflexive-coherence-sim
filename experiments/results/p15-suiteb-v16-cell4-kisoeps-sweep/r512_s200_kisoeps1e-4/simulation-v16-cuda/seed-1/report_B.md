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
- FRG1_B: `6.549914504357451`
- FRG2_B: `3.408916104340749`
- FRG_ratio_B: `0.5204520001096784`
- FRG_inc_delta_to_2delta: `5.816831514162871`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.27954799989032164`
- margin_ratio_max_B: `0.7295479998903216`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.05586672916743857`
- OCR_global_B: `0.008068752343340566`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.005866729167438564`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026991641148924828`
- log_detK_mean_median_ref: `-3.612229261667954`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011377757618902251` / `0.00011377757618902251`
- traceK_median_ref / froK_median_ref: `0.00022755515237804502` / `0.0001609089013072662`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011377757618902251` / `0.00011377757618902251`
- lambda2_raw_q10/q50/q90 medians: `0.00011377749251550995` / `0.00011377757618902251` / `0.25317707657814026`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02601887304335833` / `0.029920851811766624`
- detK_raw_q10/q50/q90 medians: `1.2946646865685807e-08` / `1.294666596152183e-08` / `0.06544850021600723`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `1.52587890625e-05` / `0.5635871887207031`
- detK_postshift_q10/q50/q90 medians: `4.570214606758327e-08` / `4.570217981836322e-08` / `0.06549966707825661`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5633869171142578`
- lambda2_post_q10/q50/q90 medians: `0.00021377749362727627` / `0.00021377757366281003` / `0.2532770335674286`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5633869171142578` / `0.5633869171142578`
- detK_used_floor_frac_median_ref: `0.5633869171142578`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `65.0694580078125`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0018891068757511675` / `0.05736244656145573` / `0.005388899706304073`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.027364755980670452` / `5.948957920074463`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-4/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps1e-4/simulation-v16-cuda/seed-1/report.md`
