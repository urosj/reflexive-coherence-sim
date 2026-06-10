# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `128,128,0.1`
- steps: `120`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `0.1013855688655165`
- FRG2_B: `0.08813623571821368`
- FRG_ratio_B (ratio-of-medians): `0.8693173664020487`
- FRG_ratio_B (per-step ratio median): `0.8808179294117112`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.011500563009662512`
- FRG_inc_delta_to_2delta: `0.10788265165985372`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `True`
- decision_gain_stability_B: `Pass`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `0.06931736640204866`
- margin_ratio_max_B: `0.3806826335979513`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.12979612489780926`
- OCR_global_B: `0.09685843303406205`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9806763285024107` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.07979612489780925`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.022930401377379894`
- log_detK_mean_median_ref: `-3.7752917409924525`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0020684951450675726` / `0.002056628349237144`
- traceK_median_ref / froK_median_ref: `0.0041376156732439995` / `0.00292573613114655`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0020697623258456588` / `0.0020536083029583097`
- lambda2_raw_q10/q50/q90 medians: `9.891796253214125e-07` / `0.0020536083029583097` / `0.24842456728219986`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.022500978782773018` / `0.028282577171921734`
- detK_raw_q10/q50/q90 medians: `9.790946807648748e-13` / `4.280176426618709e-06` / `0.06200610287487507`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00018310546875` / `0.475738525390625`
- detK_postshift_q10/q50/q90 medians: `9.790946807648748e-13` / `4.280176426618709e-06` / `0.06200610287487507`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.475738525390625`
- lambda2_post_q10/q50/q90 medians: `9.891796253214125e-07` / `0.0020536083029583097` / `0.24842456728219986`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.475738525390625` / `0.475738525390625`
- detK_used_floor_frac_median_ref: `0.475738525390625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.471550941467285`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0005716253363061696` / `0.00472782040014863` / `3.717406616488006e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.08806946128606796` / `5.3952789306640625`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
