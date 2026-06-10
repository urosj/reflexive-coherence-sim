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
- FRG1_B: `1.306336867427326`
- FRG2_B: `4.689503260483335`
- FRG_ratio_B (ratio-of-medians): `3.5898116155254503`
- FRG_ratio_B (per-step ratio median): `3.3711871154391715`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.21862450008627876`
- FRG_inc_delta_to_2delta: `9.081506871830376`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `superlinear/kink`
- regime_B: `superlinear/kink`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `2.7898116155254504`
- margin_ratio_max_B: `-2.3398116155254503`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.13838748782051524`
- OCR_global_B: `0.1335595360501014`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9920972644376896` / `0.9425014819205688` / `0.9445186602078997`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.08838748782051524`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02421624306589365`
- log_detK_mean_median_ref: `-3.7207316699126722`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `5.3386434956337325e-05` / `5.3386434956337325e-05`
- traceK_median_ref / froK_median_ref: `0.00010677286991267465` / `7.550644659204409e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `5.3386434956337325e-05` / `5.3386434956337325e-05`
- lambda2_raw_q10/q50/q90 medians: `5.33842685399577e-05` / `5.3386434956337325e-05` / `0.25770196318626404`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.023919415660202503` / `0.02584088034927845`
- detK_raw_q10/q50/q90 medians: `2.8509004046384234e-09` / `2.8511311089829405e-09` / `0.06700540333986282`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.568695068359375`
- detK_postshift_q10/q50/q90 medians: `1.1096195748905302e-06` / `1.109624122364039e-06` / `0.06752410158514977`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010533843305893242` / `0.001053386484272778` / `0.25870195031166077`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.4846420288086`
- deg_detK_frac_ref: `0.485`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0004945676773786545` / `0.004019083688035607` / `0.000596811471041292`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.13100876659154892` / `11.094850063323975`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/report.md`
