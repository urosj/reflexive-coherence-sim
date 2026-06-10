# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v12-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.05`
- beta_triplet: `[1.0, 1.05, 1.1]`

#### 2) Gain-stability outputs
- FRG1_B: `6.360771019874102`
- FRG2_B: `3.3445491623573202`
- FRG_ratio_B: `0.5258087662496916`
- FRG_inc_delta_to_2delta: `6.1383714186265665`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2741912337503084`
- margin_ratio_max_B: `0.7241912337503084`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.05338347806174791`
- OCR_global_B: `0.00964186643228584`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0033834780617479077`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.027989879250526428`
- log_detK_mean_median_ref: `-3.5759125023604295`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `None` / `None`
- traceK_median_ref / froK_median_ref: `None` / `None`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `None` / `None`
- lambda2_raw_q10/q50/q90 medians: `None` / `None` / `None`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026959723234176634` / `0.02989991642534733`
- detK_raw_q10/q50/q90 medians: `None` / `None` / `None`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00060272216796875` / `0.5637321472167969`
- detK_postshift_q10/q50/q90 medians: `None` / `None` / `None`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `None` / `None` / `None`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.5591888427734375`
- detK_used_floor_frac_median_ref: `0.5591888427734375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `64.99919509887695`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0019264533184468746` / `0.37562164664268494` / `0.008557503577321768`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.004283415153622627` / `6.662924528121948`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps1e-3/simulation-v12-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-cross-version-bestcmd-cell4-512-s200-seed1-rerun2/kisoeps1e-3/simulation-v12-cuda/seed-1/report.md`
