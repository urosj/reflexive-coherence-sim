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
- FRG1_B: `0.26988251579732386`
- FRG2_B: `0.19514186487011095`
- FRG_ratio_B (ratio-of-medians): `0.7230622713474902`
- FRG_ratio_B (per-step ratio median): `0.4760200027810675`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.24704226856642275`
- FRG_inc_delta_to_2delta: `0.6345105101823494`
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
- margin_ratio_min_B: `-0.07693772865250981`
- margin_ratio_max_B: `0.5269377286525098`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.1352834969720143`
- OCR_global_B: `0.1050264835875189`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9711538461538415` / `0.961722488038273` / `0.9523809523809479`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0852834969720143`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02283110935240984`
- log_detK_mean_median_ref: `-3.7796312517868107`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0018290565931238234` / `0.0018291708547621965`
- traceK_median_ref / froK_median_ref: `0.003662486793473363` / `0.0025897695450112224`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0018313105101697147` / `0.0018288828432559967`
- lambda2_raw_q10/q50/q90 medians: `6.383535549048247e-07` / `0.0018288828432559967` / `0.2492133155465126`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.0224960133433342` / `0.02849440909922123`
- detK_raw_q10/q50/q90 medians: `4.0773356641942565e-13` / `3.3537312447151635e-06` / `0.06254372373223305`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0003662109375` / `0.480316162109375`
- detK_postshift_q10/q50/q90 medians: `4.0773356641942565e-13` / `3.3537312447151635e-06` / `0.06254372373223305`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.480316162109375`
- lambda2_post_q10/q50/q90 medians: `6.383535549048247e-07` / `0.0018288828432559967` / `0.2492133155465126`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.480316162109375` / `0.480316162109375`
- detK_used_floor_frac_median_ref: `0.480316162109375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `25.8576602935791`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.00044075360347051173` / `0.003974410472437739` / `3.652855048130732e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.0976908840239048` / `6.301872968673706`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/report.md`
