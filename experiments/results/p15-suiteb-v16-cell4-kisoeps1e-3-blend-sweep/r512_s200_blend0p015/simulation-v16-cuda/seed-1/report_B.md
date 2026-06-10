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
- FRG1_B: `8.027555007940004`
- FRG2_B: `3.85716830523274`
- FRG_ratio_B: `0.4804910463294439`
- FRG_inc_delta_to_2delta: `7.613568171102239`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B: `saturated/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.31950895367055615`
- margin_ratio_max_B: `0.7695089536705562`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.046848289225825054`
- OCR_global_B: `0.0038191008868778712`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0031517107741749484`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.032790496945381165`
- log_detK_mean_median_ref: `-3.4176165329421124`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011082994024036452` / `0.00011082994024036452`
- traceK_median_ref / froK_median_ref: `0.00022165988048072904` / `0.0001567403887747787`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011082994024036452` / `0.00011082991841249168`
- lambda2_raw_q10/q50/q90 medians: `0.00011082981654908508` / `0.00011082991841249168` / `0.2643519937992096`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.030073517002165318` / `0.03431369252502918`
- detK_raw_q10/q50/q90 medians: `1.2284427697295541e-08` / `1.2284452122202083e-08` / `0.07516802474856377`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00012969970703125` / `0.5640926361083984`
- detK_postshift_q10/q50/q90 medians: `1.2339440900177578e-06` / `1.2339444879216899e-06` / `0.07571921497583389`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011108298203907907` / `0.0011108299368061125` / `0.2653519809246063`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `63.641822814941406`
- deg_detK_frac_ref: `0.945`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0028616792988032103` / `0.6255973279476166` / `0.01859397627413273`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0040806010365486145` / `5.772784471511841`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest saturation/concavity; above band suggest superlinear/kink-like response.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p015/simulation-v16-cuda/seed-1/scores.json`
- tierB report: `outputs/p15-suiteb-v16-cell4-kisoeps1e-3-blend-sweep/r512_s200_blend0p015/simulation-v16-cuda/seed-1/report.md`
