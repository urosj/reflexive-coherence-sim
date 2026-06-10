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
- FRG1_B: `7.3823122923725055`
- FRG2_B: `2.1350293100313507`
- FRG_ratio_B (ratio-of-medians): `0.28920874997891916`
- FRG_ratio_B (per-step ratio median): `0.3371233762642013`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.04791462628528215`
- FRG_inc_delta_to_2delta: `3.256150994661897`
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
- margin_ratio_min_B: `-0.510791250021081`
- margin_ratio_max_B: `0.9607912500210809`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.1194003220435022`
- OCR_global_B: `0.1356957987903326`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9624251497005986` / `0.968463777685766` / `0.9570020901761718`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0694003220435022`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020172507502138615`
- log_detK_mean_median_ref: `-3.9034346164313938`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `6.414565359591506e-05` / `6.414565359591506e-05`
- traceK_median_ref / froK_median_ref: `0.00012829130719183013` / `9.072116881725378e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `6.414565359591506e-05` / `6.414565359591506e-05`
- lambda2_raw_q10/q50/q90 medians: `6.414565359591506e-05` / `6.414565359591506e-05` / `0.22197356820106506`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02000328041613102` / `0.020822242833673954`
- detK_raw_q10/q50/q90 medians: `4.11590805882156e-09` / `4.11590805882156e-09` / `0.04931622929871082`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5907135009765625`
- detK_postshift_q10/q50/q90 medians: `1.1324071920171264e-06` / `1.1324071920171264e-06` / `0.04976137354969978`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010641456465236843` / `0.0010641456465236843` / `0.22297357022762299`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.91049194335938`
- deg_detK_frac_ref: `0.495`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.00023537524975836277` / `0.0017135745147243142` / `0.0005284147628117353`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.13149134069681168` / `20.33088493347168`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1b-warmup200-omega0.5/simulation-v17-cuda/seed-1/report.md`
