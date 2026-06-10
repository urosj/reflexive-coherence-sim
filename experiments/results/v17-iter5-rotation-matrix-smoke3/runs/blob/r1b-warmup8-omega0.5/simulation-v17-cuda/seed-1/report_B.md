# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `64,64,0.1`
- steps: `12`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `0.28536573697908596`
- FRG2_B: `0.20600702474163113`
- FRG_ratio_B (ratio-of-medians): `0.7219052536640276`
- FRG_ratio_B (per-step ratio median): `0.633411325295034`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.08849392836899361`
- FRG_inc_delta_to_2delta: `0.430183961592362`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.07809474633597246`
- margin_ratio_max_B: `0.5280947463359724`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.09979149351366445`
- OCR_global_B: `0.06633809433175179`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9498599439775831` / `0.9196510560146849` / `0.9345188861317817`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.04979149351366445`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `3.3018616437911987`
- log_detK_mean_median_ref: `1.1939721322060102`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.638996422290802` / `1.6421626806259155`
- traceK_median_ref / froK_median_ref: `3.4814258813858032` / `2.5809117555618286`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `2.246896982192993` / `1.1099255084991455`
- lambda2_raw_q10/q50/q90 medians: `0.7708444893360138` / `1.1099255084991455` / `1.6262053847312927`
- detK_mean_q10_ref / detK_mean_q90_ref: `2.5864771604537964` / `4.1124231815338135`
- detK_raw_q10/q50/q90 medians: `1.0584660768508911` / `2.637509822845459` / `6.225607872009277`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `1.0584660768508911` / `2.637509822845459` / `6.225607872009277`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.7708444893360138` / `1.1099255084991455` / `1.6262053847312927`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.931105375289917`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.1101982593536377` / `1.842894196510315` / `0.4172367602586746`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0599716380238533` / `0.6508239805698395`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r1b-warmup8-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke3/runs/blob/r1b-warmup8-omega0.5/simulation-v17-cuda/seed-1/report.md`
