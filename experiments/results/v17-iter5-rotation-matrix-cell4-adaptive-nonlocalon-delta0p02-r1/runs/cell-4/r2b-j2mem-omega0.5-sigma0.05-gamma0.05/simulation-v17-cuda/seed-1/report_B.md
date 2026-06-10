# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `512,512,0.1`
- steps: `200`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.02`
- beta_triplet: `[1.0, 1.02, 1.04]`

#### 2) Gain-stability outputs
- FRG1_B: `1.2182823919780015`
- FRG2_B: `0.5590592880468925`
- FRG_ratio_B (ratio-of-medians): `0.4588913799687655`
- FRG_ratio_B (per-step ratio median): `0.4432378782618708`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.015653501706894724`
- FRG_inc_delta_to_2delta: `0.9960270550466158`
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
- margin_ratio_min_B: `-0.34110862003123454`
- margin_ratio_max_B: `0.7911086200312345`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.14104579760842764`
- OCR_global_B: `0.13079627769844854`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9752863170584687` / `0.9791635661832827` / `0.9770739064856709`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.09104579760842764`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.024105869233608246`
- log_detK_mean_median_ref: `-3.7252999320760436`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `5.2228268032195047e-05` / `5.2228268032195047e-05`
- traceK_median_ref / froK_median_ref: `0.00010445653606439009` / `7.386869765468873e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `5.2228268032195047e-05` / `5.2228268032195047e-05`
- lambda2_raw_q10/q50/q90 medians: `5.2226148909539916e-05` / `5.2228268032195047e-05` / `0.2599107474088669`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.023877892643213272` / `0.026890198700129986`
- detK_raw_q10/q50/q90 medians: `2.7284972059504753e-09` / `2.7287183623769806e-09` / `0.06790084391832352`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5687255859375`
- detK_postshift_q10/q50/q90 medians: `1.1071809922214015e-06` / `1.1071854260080727e-06` / `0.06842298805713654`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010522262309677899` / `0.0010522283264435828` / `0.2609107345342636`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.47001266479492`
- deg_detK_frac_ref: `0.49`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `6.507219950435683e-05` / `0.0005069177714176476` / `0.00011965632802457549`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.1279594674706459` / `24.381999015808105`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
