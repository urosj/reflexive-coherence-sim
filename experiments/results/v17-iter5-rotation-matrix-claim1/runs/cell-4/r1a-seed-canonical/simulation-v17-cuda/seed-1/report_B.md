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
- FRG1_B: `1.5127157128907325`
- FRG2_B: `0.3438247706385453`
- FRG_ratio_B (ratio-of-medians): `0.22728974632073076`
- FRG_ratio_B (per-step ratio median): `0.29551574147689813`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.06822599515616737`
- FRG_inc_delta_to_2delta: `1.4380902663624884`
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
- margin_ratio_min_B: `-0.5727102536792693`
- margin_ratio_max_B: `1.0227102536792692`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.061560268555981665`
- OCR_global_B: `0.04314639959087127`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8468468468468431` / `0.9158878504672855` / `0.8552036199094984`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.011560268555981662`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02776352036744356`
- log_detK_mean_median_ref: `-3.584032561303741`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00014589738566428423` / `0.00014658061263617128`
- traceK_median_ref / froK_median_ref: `0.00029219746647868305` / `0.00020736033911816776`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00014692803233629093` / `0.00014406869740923867`
- lambda2_raw_q10/q50/q90 medians: `6.579864020750392e-06` / `0.00014406869740923867` / `0.2630772143602371`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02699460443109274` / `0.03224181048572064`
- detK_raw_q10/q50/q90 medians: `4.347771795365496e-11` / `2.1259653593119765e-08` / `0.07466046884655952`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00042724609375` / `0.5423583984375`
- detK_postshift_q10/q50/q90 medians: `4.347771795365496e-11` / `2.1259653593119765e-08` / `0.07466046884655952`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5423583984375`
- lambda2_post_q10/q50/q90 medians: `6.579864020750392e-06` / `0.00014406869740923867` / `0.2630772143602371`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5423583984375` / `0.5423583984375`
- detK_used_floor_frac_median_ref: `0.5423583984375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `27.79530143737793`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001858408679254353` / `0.04988851398229599` / `0.003252335009165108`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.037775881588459015` / `3.7128288745880127`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/report.md`
