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
- FRG1_B: `4.341018473849845`
- FRG2_B: `2.790866023579622`
- FRG_ratio_B: `0.6429058158565936`
- FRG_inc_delta_to_2delta: `5.536406751256198`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.15709418414340648`
- margin_ratio_max_B: `0.6070941841434064`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.03489343625820557`
- OCR_global_B: `0.014688346001455577`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.015106563741794435`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026415901258587837`
- log_detK_mean_median_ref: `-3.633789164338272`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011379730131011456` / `0.00011379730131011456`
- traceK_median_ref / froK_median_ref: `0.00022759460262022913` / `0.00016093679732875898`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011379730131011456` / `0.00011379730131011456`
- lambda2_raw_q10/q50/q90 medians: `0.00011379727948224172` / `0.00011379730131011456` / `0.25352156162261963`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025941069424152374` / `0.029896427877247334`
- detK_raw_q10/q50/q90 medians: `1.295113927213265e-08` / `1.2951143713024749e-08` / `0.0656033456325531`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `7.62939453125e-06` / `0.5635185241699219`
- detK_postshift_q10/q50/q90 medians: `1.295113927213265e-08` / `1.2951143713024749e-08` / `0.0656033456325531`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5635185241699219`
- lambda2_post_q10/q50/q90 medians: `0.00011379727948224172` / `0.00011379730131011456` / `0.25352156162261963`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5635185241699219` / `0.5635185241699219`
- detK_used_floor_frac_median_ref: `0.5635185241699219`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `65.06093215942383`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0014749375404790044` / `0.051819996908307076` / `0.005114520899951458`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03646179661154747` / `5.527490139007568`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps0/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps-sweep/r512_s200_kisoeps0/simulation-v16-cuda/seed-1/report.md`
