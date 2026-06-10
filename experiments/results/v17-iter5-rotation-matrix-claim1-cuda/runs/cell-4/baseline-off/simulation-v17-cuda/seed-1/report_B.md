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
- FRG1_B: `2.0586550133954367`
- FRG2_B: `1.1591595333932307`
- FRG_ratio_B (ratio-of-medians): `0.5630664321365877`
- FRG_ratio_B (per-step ratio median): `0.5653226183785265`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.0022561862419387957`
- FRG_inc_delta_to_2delta: `1.084352774300994`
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
- margin_ratio_min_B: `-0.23693356786341235`
- margin_ratio_max_B: `0.6869335678634123`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0665817679971887`
- OCR_global_B: `0.05096907710447085`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8061674008810538` / `0.7943193135677586` / `0.9069767441860423`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.016581767997188704`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.025965794920921326`
- log_detK_mean_median_ref: `-3.650975596316325`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0031689066672697663` / `0.003160840133205056`
- traceK_median_ref / froK_median_ref: `0.006334386998787522` / `0.004484559642150998`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.003172708675265312` / `0.0031551795545965433`
- lambda2_raw_q10/q50/q90 medians: `6.335172201943351e-06` / `0.0031551795545965433` / `0.2603233605623245`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.024398307129740716` / `0.0304132204502821`
- detK_raw_q10/q50/q90 medians: `4.0231226336451265e-11` / `1.001689179247478e-05` / `0.07208546251058578`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000518798828125` / `0.458831787109375`
- detK_postshift_q10/q50/q90 medians: `4.0231226336451265e-11` / `1.001689179247478e-05` / `0.07208546251058578`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.458831787109375`
- lambda2_post_q10/q50/q90 medians: `6.335172201943351e-06` / `0.0031551795545965433` / `0.2603233605623245`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.458831787109375` / `0.458831787109375`
- detK_used_floor_frac_median_ref: `0.458831787109375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `30.439671516418457`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0016996149206534028` / `0.03647665120661259` / `0.00017451128223910928`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.04717422462999821` / `3.720343828201294`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/baseline-off/simulation-v17-cuda/seed-1/report.md`
