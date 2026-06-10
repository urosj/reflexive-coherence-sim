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
- FRG1_B: `0.6106203920066897`
- FRG2_B: `0.28438528577201594`
- FRG_ratio_B (ratio-of-medians): `0.4657317205489505`
- FRG_ratio_B (per-step ratio median): `0.38185376160935164`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.08387795893959887`
- FRG_inc_delta_to_2delta: `0.6326755875399708`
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
- margin_ratio_min_B: `-0.33426827945104953`
- margin_ratio_max_B: `0.7842682794510495`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.03129553720496267`
- OCR_global_B: `0.03951626078176607`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9523809523809479` / `0.961722488038273` / `0.9523809523809479`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.018704462795037333`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.021511436440050602`
- log_detK_mean_median_ref: `-3.8391722467434626`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0019154449691995978` / `0.0019154814071953297`
- traceK_median_ref / froK_median_ref: `0.0038351096445694566` / `0.002711832174099982`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0019175676279701293` / `0.0019025739165954292`
- lambda2_raw_q10/q50/q90 medians: `6.191922921061632e-06` / `0.0019025739165954292` / `0.23861275613307953`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.019940624572336675` / `0.026207117363810543`
- detK_raw_q10/q50/q90 medians: `3.843168144834763e-11` / `3.6772149769603857e-06` / `0.05908172018826008`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0003662109375` / `0.46929931640625`
- detK_postshift_q10/q50/q90 medians: `3.843168144834763e-11` / `3.6772149769603857e-06` / `0.05908172018826008`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.46929931640625`
- lambda2_post_q10/q50/q90 medians: `6.191922921061632e-06` / `0.0019025739165954292` / `0.23861275613307953`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.46929931640625` / `0.46929931640625`
- detK_used_floor_frac_median_ref: `0.46929931640625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `30.570249557495117`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013286592438817024` / `0.03599848784506321` / `8.216175046982244e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03732478618621826` / `5.257676362991333`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
