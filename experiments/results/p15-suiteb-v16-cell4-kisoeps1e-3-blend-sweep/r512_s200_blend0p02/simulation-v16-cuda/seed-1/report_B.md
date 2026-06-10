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
- FRG1_B: `8.607852444569879`
- FRG2_B: `3.930984690530031`
- FRG_ratio_B: `0.45667426525292854`
- FRG_inc_delta_to_2delta: `7.794534439669686`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.3433257347470715`
- margin_ratio_max_B: `0.7933257347470715`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0044414818560470064`
- OCR_global_B: `0.0027879005258666083`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.045558518143952995`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02997083030641079`
- log_detK_mean_median_ref: `-3.5075320478146876`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011265660577919334` / `0.00011265660577919334`
- traceK_median_ref / froK_median_ref: `0.00022531321155838668` / `0.00015932363749016076`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011265660577919334` / `0.00011265659122727811`
- lambda2_raw_q10/q50/q90 medians: `0.0001126564820879139` / `0.00011265659122727811` / `0.2558175027370453`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02806575484573841` / `0.031456055119633675`
- detK_raw_q10/q50/q90 medians: `1.2692765505306625e-08` / `1.2692791706570006e-08` / `0.0672655925154686`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `8.0108642578125e-05` / `0.5638504028320312`
- detK_postshift_q10/q50/q90 medians: `1.238005779669038e-06` / `1.23800617757297e-06` / `0.06778530031442642`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011126564932055771` / `0.0011126566678285599` / `0.256817489862442`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `64.66138458251953`
- deg_detK_frac_ref: `0.92`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.002163435099646449` / `0.5891622602939606` / `0.04328198730945587`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.00344548502471298` / `6.2848358154296875`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p02/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p02/simulation-v16-cuda/seed-1/report.md`
