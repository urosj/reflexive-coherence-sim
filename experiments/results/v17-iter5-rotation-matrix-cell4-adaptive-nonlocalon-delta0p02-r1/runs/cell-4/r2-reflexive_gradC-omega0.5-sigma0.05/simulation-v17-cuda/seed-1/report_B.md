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
- FRG1_B: `5.006403208075392`
- FRG2_B: `2.776096273288461`
- FRG_ratio_B (ratio-of-medians): `0.5545091271933567`
- FRG_ratio_B (per-step ratio median): `0.5624377422393627`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.00792861504600606`
- FRG_inc_delta_to_2delta: `5.8184421969371405`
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
- margin_ratio_min_B: `-0.2454908728066434`
- margin_ratio_max_B: `0.6954908728066433`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0987112074907105`
- OCR_global_B: `0.09641779661161021`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9587567244471008` / `0.94567319115394` / `0.9523383973786116`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.04871120749071049`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02505011297762394`
- log_detK_mean_median_ref: `-3.6868769416139724`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00010019271576311439` / `0.00010019271576311439`
- traceK_median_ref / froK_median_ref: `0.00020038543152622879` / `0.00014169742644298822`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00010019271576311439` / `0.00010019271576311439`
- lambda2_raw_q10/q50/q90 medians: `0.00010018987450166605` / `0.00010019271576311439` / `0.2524198293685913`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.024912493862211706` / `0.028343484550714493`
- detK_raw_q10/q50/q90 medians: `1.0039739706257933e-08` / `1.0040308140446541e-08` / `0.06621997058391571`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5703582763671875`
- detK_postshift_q10/q50/q90 medians: `1.210419611652469e-06` / `1.210425750741706e-06` / `0.06673578545451164`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011001899256370962` / `0.00110019271960482` / `0.25341981649398804`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `65.57315444946289`
- deg_detK_frac_ref: `0.355`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0011456211213953793` / `0.011448359582573175` / `0.0020056997891515493`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.09395206719636917` / `5.2822253704071045`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell4-adaptive-nonlocalon-delta0p02-r1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
