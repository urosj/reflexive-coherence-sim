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
- FRG1_B: `0.2784444867592293`
- FRG2_B: `0.21989786332180633`
- FRG_ratio_B (ratio-of-medians): `0.789736819286216`
- FRG_ratio_B (per-step ratio median): `0.6718806079331374`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.11785621135307855`
- FRG_inc_delta_to_2delta: `0.3436543011744072`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `clamp-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.01026318071378407`
- margin_ratio_max_B: `0.460263180713784`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06315861542344348`
- OCR_global_B: `0.05585615373133074`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9711538461538415` / `0.9711538461538415` / `0.9711538461538415`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.013158615423443473`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.0207093870267272`
- log_detK_mean_median_ref: `-3.87716856319759`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.001576396869495511` / `0.0015694444882683456`
- traceK_median_ref / froK_median_ref: `0.0031256871297955513` / `0.002210203791037202`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.001579173607751727` / `0.0015560025349259377`
- lambda2_raw_q10/q50/q90 medians: `6.164593287394382e-06` / `0.0015560025349259377` / `0.23743398487567902`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.019318582490086555` / `0.025004526972770693`
- detK_raw_q10/q50/q90 medians: `3.80931397536699e-11` / `2.4216728888859507e-06` / `0.05844072811305523`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000244140625` / `0.484954833984375`
- detK_postshift_q10/q50/q90 medians: `3.80931397536699e-11` / `2.4216728888859507e-06` / `0.05844072811305523`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.484954833984375`
- lambda2_post_q10/q50/q90 medians: `6.164593287394382e-06` / `0.0015560025349259377` / `0.23743398487567902`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.484954833984375` / `0.484954833984375`
- detK_used_floor_frac_median_ref: `0.484954833984375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `31.221885681152344`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001209811365697533` / `0.02340576332062483` / `4.747614002553746e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.051441019400954247` / `4.932936668395996`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/baseline-off/simulation-v17-cuda/seed-1/report.md`
