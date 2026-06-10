# Tier C Gain-Stability Report (Suite B)

#### 0) Run metadata
- sim_script: `simulations/active/simulation-v17-cuda.py`
- seed: `1`
- nx,ny,dx: `64,64,0.1`
- steps: `12`

#### 1) Suite and beta envelope
- frg_suite: `B`
- beta_star: `1.0`
- beta_delta: `0.1`
- beta_triplet: `[1.0, 1.1, 1.2]`

#### 2) Gain-stability outputs
- FRG1_B: `3.3043489909851598`
- FRG2_B: `1.6528470910783848`
- FRG_ratio_B (ratio-of-medians): `0.5002035485922158`
- FRG_ratio_B (per-step ratio median): `0.5059262610898034`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.005722712497587601`
- FRG_inc_delta_to_2delta: `3.2673861922795733`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `False`
- decision_gain_stability_B: `Fail`
- decision_gain_stability: `Fail`
- regime_B_base: `concave/kink`
- regime_B: `transport-dominated concavity`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `-0.2997964514077842`
- margin_ratio_max_B: `0.7497964514077842`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `3.654453816817536`
- OCR_global_B: `3.570541558040114`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.21641586867304807` / `0.1620474406991243` / `0.19540229885057248`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `3.604453816817536`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `6.385185241699219`
- log_detK_mean_median_ref: `1.853480695795433`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.9222887754440308` / `1.8304245471954346`
- traceK_median_ref / froK_median_ref: `4.258669376373291` / `3.2351304292678833`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `2.941757917404175` / `1.2546954154968262`
- lambda2_raw_q10/q50/q90 medians: `0.8511074781417847` / `1.2546954154968262` / `2.261838436126709`
- detK_mean_q10_ref / detK_mean_q90_ref: `5.152692556381226` / `8.002969980239868`
- detK_raw_q10/q50/q90 medians: `0.990888774394989` / `3.789661169052124` / `14.993619918823242`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `0.990888774394989` / `3.789661169052124` / `14.993619918823242`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.8511074781417847` / `1.2546954154968262` / `2.261838436126709`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.9056142568588257`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `3.055654287338257` / `0.9111916720867157` / `0.1513071209192276`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `3.326211452484131` / `0.9084572196006775`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
