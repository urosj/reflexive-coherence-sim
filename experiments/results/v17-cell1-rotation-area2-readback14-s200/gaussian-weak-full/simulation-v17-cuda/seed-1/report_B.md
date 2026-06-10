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
- FRG1_B: `14.415620463323641`
- FRG2_B: `7.103876641652528`
- FRG_ratio_B (ratio-of-medians): `0.49279021043359084`
- FRG_ratio_B (per-step ratio median): `0.5088197445819265`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.016029534148335634`
- FRG_inc_delta_to_2delta: `10.308276252298526`
- frg_envelope_clean: `False`
- frg_attribution: `non_attributable_rotation_envelope`
- rotation_envelope_issues: `['rot_outside_domain_l1_nonzero:baseline', 'rot_outside_domain_l1_nonzero:rb', 'rot_outside_domain_l1_nonzero:rb2']`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.3072097895664092`
- margin_ratio_max_B: `0.7572097895664092`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0726248129858833`
- OCR_global_B: `0.06623267136199767`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8933998031710293` / `0.8898502148037796` / `0.9231222313076375`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0226248129858833`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020885923877358437`
- log_detK_mean_median_ref: `-3.8686798473843`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00011402849122532643` / `0.00011402849122532643`
- traceK_median_ref / froK_median_ref: `0.00022805698245065287` / `0.00016126374248415232`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00011402849122532643` / `0.00011402849122532643`
- lambda2_raw_q10/q50/q90 medians: `0.00011402651944081299` / `0.00011402849122532643` / `0.227972149848938`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020717839524149895` / `0.02437871675938368`
- detK_raw_q10/q50/q90 medians: `1.3003903287511775e-08` / `1.3004353149881354e-08` / `0.05201609805226326`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5906867980957031`
- detK_postshift_q10/q50/q90 medians: `1.2410570775500673e-06` / `1.2410614544933196e-06` / `0.052473241463303566`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011140265851281583` / `0.0011140285641886294` / `0.2289721593260765`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.01958084106445`
- deg_detK_frac_ref: `0.33`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0007063703669700772` / `0.011790035758167505` / `0.0019184573902748525`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06566236913204193` / `6.831007242202759`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-weak-full/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-cell1-rotation-area2-readback14-s200/gaussian-weak-full/simulation-v17-cuda/seed-1/report.md`
