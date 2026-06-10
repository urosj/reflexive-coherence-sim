# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `2000`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `22.564973918123513`
- FRG2_B: `11.939353234931078`
- FRG_ratio_B (ratio-of-medians): `0.529109994908579`
- FRG_ratio_B (per-step ratio median): `0.543048644836868`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.013938649928288971`
- FRG_inc_delta_to_2delta: `24.371910257955456`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.270890005091421`
- margin_ratio_max_B: `0.720890005091421`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.007612376878587364`
- OCR_global_B: `0.007165683692682175`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.5645738839818571` / `0.48431663096820776` / `0.48886877288176445`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.042387623121412636`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.11530152708292007`
- log_detK_mean_median_ref: `-2.1602051072017425`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.009425711818039417` / `0.009425711818039417`
- traceK_median_ref / froK_median_ref: `0.018851423636078835` / `0.013329969719052315`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.009425711818039417` / `0.009425711818039417`
- lambda2_raw_q10/q50/q90 medians: `0.009425688069313765` / `0.009425711818039417` / `0.28456155955791473`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02515003979206085` / `0.5329976916313172`
- detK_raw_q10/q50/q90 medians: `8.884760245564394e-05` / `8.884804992703721e-05` / `0.0839446671307087`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `3.814697265625e-06` / `4.1961669921875e-05`
- detK_postshift_q10/q50/q90 medians: `0.00010869897960219532` / `0.00010869947436731309` / `0.08452512323856354`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.010425688233226538` / `0.01042571198195219` / `0.28556154668331146`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0005`
- detg_mean_median_ref: `73.82229614257812`
- deg_detK_frac_ref: `0.0765`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.004679012577980757` / `0.7436503171920776` / `1.5198130011558533`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.007715506246313453` / `4.723135232925415`
- conditioning_samples_ref: `2000`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-priorimploder-cell4-rotation-r3/warmup-ring-full-strong-cap1p5-w400/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-priorimploder-cell4-rotation-r3/warmup-ring-full-strong-cap1p5-w400/simulation-v17-cuda/seed-1/report.md`
