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
- FRG1_B: `0.28437855516634586`
- FRG2_B: `0.1967934817545362`
- FRG_ratio_B (ratio-of-medians): `0.6920123834187526`
- FRG_ratio_B (per-step ratio median): `0.7476795292003295`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.05566714578157694`
- FRG_inc_delta_to_2delta: `0.35109642473676195`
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
- margin_ratio_min_B: `-0.10798761658124745`
- margin_ratio_max_B: `0.5579876165812474`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.2046050423332632`
- OCR_global_B: `0.12163640003449855`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9711538461538415` / `0.9806763285024107` / `0.9711538461538415`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.15460504233326322`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02300685178488493`
- log_detK_mean_median_ref: `-3.7719632365666333`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0008568742778152227` / `0.0008591489749960601`
- traceK_median_ref / froK_median_ref: `0.0017170736682601273` / `0.0012153018033131957`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0008679223828949034` / `0.0008568587363697588`
- lambda2_raw_q10/q50/q90 medians: `5.387772432641214e-07` / `0.0008568587363697588` / `0.2517951428890228`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.022687966562807558` / `0.02564537897706032`
- detK_raw_q10/q50/q90 medians: `2.904581143745727e-13` / `7.363179292951827e-07` / `0.06379319354891777`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.506134033203125`
- detK_postshift_q10/q50/q90 medians: `2.904581143745727e-13` / `7.363179292951827e-07` / `0.06379319354891777`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.506134033203125`
- lambda2_post_q10/q50/q90 medians: `5.387772432641214e-07` / `0.0008568587363697588` / `0.2517951428890228`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.506134033203125` / `0.506134033203125`
- detK_used_floor_frac_median_ref: `0.506134033203125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `25.33940315246582`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.00047564072883687913` / `0.0036935872631147504` / `4.9767602831707336e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.10975749418139458` / `5.111394643783569`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
