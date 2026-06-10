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
- FRG1_B: `0.17722136071403144`
- FRG2_B: `0.10782859644191617`
- FRG_ratio_B (ratio-of-medians): `0.6084401790329468`
- FRG_ratio_B (per-step ratio median): `0.6227013720635557`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.01426119303060891`
- FRG_inc_delta_to_2delta: `0.09334122349862597`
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
- margin_ratio_min_B: `-0.19155982096705326`
- margin_ratio_max_B: `0.6415598209670532`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.10281149593668204`
- OCR_global_B: `0.0848301726029882`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9902912621359176` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.05281149593668204`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.01922458503395319`
- log_detK_mean_median_ref: `-3.9515653924114753`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0010275276144966483` / `0.0010248126927763224`
- traceK_median_ref / froK_median_ref: `0.0020507812732830644` / `0.001450462150387466`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0010348003124818206` / `0.0010046722600236535`
- lambda2_raw_q10/q50/q90 medians: `1.0811810398081434e-06` / `0.0010046722600236535` / `0.2269676998257637`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.018883856385946276` / `0.023684366047382357`
- detK_raw_q10/q50/q90 medians: `1.1699034753107074e-12` / `1.0439129596306884e-06` / `0.05187779292464256`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `9.1552734375e-05` / `0.499298095703125`
- detK_postshift_q10/q50/q90 medians: `1.1699034753107074e-12` / `1.0439129596306884e-06` / `0.05187779292464256`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.499298095703125`
- lambda2_post_q10/q50/q90 medians: `1.0811810398081434e-06` / `0.0010046722600236535` / `0.2269676998257637`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.499298095703125` / `0.499298095703125`
- detK_used_floor_frac_median_ref: `0.499298095703125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `27.237140655517578`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0003578633040888235` / `0.003563371952623129` / `2.6822247491509188e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.07701574265956879` / `4.0807836055755615`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
