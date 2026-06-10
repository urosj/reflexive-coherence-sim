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
- FRG1_B: `6.823043878095342`
- FRG2_B: `2.800000175449626`
- FRG_ratio_B: `0.4103740537912`
- FRG_inc_delta_to_2delta: `5.787568875520224`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.38962594620880003`
- margin_ratio_max_B: `0.8396259462088`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06245607059420999`
- OCR_global_B: `0.031774491605878905`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.012456070594209986`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.026150228455662727`
- log_detK_mean_median_ref: `-3.6438973585119894`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0001149129711848218` / `0.0001149129711848218`
- traceK_median_ref / froK_median_ref: `0.0002298259423696436` / `0.0001625145596335642`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0001149129711848218` / `0.0001149129711848218`
- lambda2_raw_q10/q50/q90 medians: `0.00011491287659737282` / `0.0001149129711848218` / `0.2516423612833023`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.025694177858531474` / `0.02962806522846222`
- detK_raw_q10/q50/q90 medians: `1.320633025159168e-08` / `1.3206352011962963e-08` / `0.06431656330823898`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `2.6702880859375e-05` / `0.5635795593261719`
- detK_postshift_q10/q50/q90 medians: `1.2430322726686427e-06` / `1.2430322726686427e-06` / `0.0648256354033947`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011149129713885486` / `0.0011149129713885486` / `0.25264234840869904`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.31576156616211`
- deg_detK_frac_ref: `0.69`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001437611412256956` / `0.04789365269243717` / `0.005300709046423435`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03292597457766533` / `6.350752115249634`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p025/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p025/simulation-v16-cuda/seed-1/report.md`
