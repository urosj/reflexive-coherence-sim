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
- FRG1_B: `4.150848415654725`
- FRG2_B: `1.9651086465684662`
- FRG_ratio_B: `0.47342337030585846`
- FRG_inc_delta_to_2delta: `2.3067194507260016`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.3265766296941416`
- margin_ratio_max_B: `0.7765766296941415`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.04745132763476337`
- OCR_global_B: `0.0489587898662998`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0025486723652366344`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025247405283153057`
- log_detK_mean_median_ref: `-3.679031907335091`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011705012366292067` / `0.00011705012366292067`
- traceK_median_ref / froK_median_ref: `0.00023410024732584134` / `0.0001655368905630894`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011705012366292067` / `0.00011705011274898425`
- lambda2_raw_q10/q50/q90 medians: `0.00011705001088557765` / `0.00011705011274898425` / `0.24842441082000732`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.024875463359057905` / `0.028847851976752284`
- detK_raw_q10/q50/q90 medians: `1.3702130985393524e-08` / `1.3702157186656905e-08` / `0.06225799024105072`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `1.9073486328125e-05` / `0.5635776519775391`
- detK_postshift_q10/q50/q90 medians: `1.2478022881623474e-06` / `1.2478025155360228e-06` / `0.06275802105665207`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011170500656589866` / `0.0011170501238666475` / `0.24942442029714584`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.72529983520508`
- deg_detK_frac_ref: `0.68`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0010244105360470712` / `0.025767678394913673` / `0.003001526230946183`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.046107154339551926` / `6.288828611373901`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p03/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p03/simulation-v16-cuda/seed-1/report.md`
