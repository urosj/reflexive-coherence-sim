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
- FRG1_B: `1.0146691053170063`
- FRG2_B: `0.34896906917565734`
- FRG_ratio_B (ratio-of-medians): `0.34392401162769937`
- FRG_ratio_B (per-step ratio median): `0.4122014079682894`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.06827739634059005`
- FRG_inc_delta_to_2delta: `1.1441804155226252`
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
- margin_ratio_min_B: `-0.4560759883723007`
- margin_ratio_max_B: `0.9060759883723006`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07958256775413478`
- OCR_global_B: `0.0644464000152501`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9158878504672855` / `0.9158878504672855` / `0.898148148148144`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.029582567754134773`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02512961719185114`
- log_detK_mean_median_ref: `-3.683708351748539`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0014701354666613042` / `0.001484620908740908`
- traceK_median_ref / froK_median_ref: `0.00296827161218971` / `0.002098885364830494`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0014871744206175208` / `0.001464950735680759`
- lambda2_raw_q10/q50/q90 medians: `4.027282557217404e-06` / `0.001464950735680759` / `0.2551124691963196`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.023799094557762145` / `0.02889157868921757`
- detK_raw_q10/q50/q90 medians: `1.6250912074355917e-11` / `2.202754671998264e-06` / `0.06807498633861542`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00030517578125` / `0.48321533203125`
- detK_postshift_q10/q50/q90 medians: `1.6250912074355917e-11` / `2.202754671998264e-06` / `0.06807498633861542`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.48321533203125`
- lambda2_post_q10/q50/q90 medians: `4.027282557217404e-06` / `0.001464950735680759` / `0.2551124691963196`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.48321533203125` / `0.48321533203125`
- detK_used_floor_frac_median_ref: `0.48321533203125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `29.27590274810791`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0016074212617240846` / `0.026755464263260365` / `0.0005159341963008046`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05943726561963558` / `3.678601384162903`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-4/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
