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
- FRG1_B: `0.7605798693619586`
- FRG2_B: `0.6050908897742349`
- FRG_ratio_B (ratio-of-medians): `0.7955652182604344`
- FRG_ratio_B (per-step ratio median): `0.6981109452347896`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.0974542730256448`
- FRG_inc_delta_to_2delta: `0.9396286482750862`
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
- margin_ratio_min_B: `-0.004434781739565685`
- margin_ratio_max_B: `0.45443478173956564`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.4152892014307581`
- OCR_global_B: `0.18281458819453372`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8477987421383495` / `0.7285714285714162` / `0.7979135618479742`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.3652892014307581`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `2.5797613859176636`
- log_detK_mean_median_ref: `0.9475260502434907`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.4303404092788696` / `1.4442750215530396`
- traceK_median_ref / froK_median_ref: `2.992332696914673` / `2.1763514280319214`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `1.8069028854370117` / `1.1077945828437805`
- lambda2_raw_q10/q50/q90 medians: `0.7902244627475739` / `1.1077945828437805` / `1.6319339275360107`
- detK_mean_q10_ref / detK_mean_q90_ref: `2.140467405319214` / `3.1897205829620363`
- detK_raw_q10/q50/q90 medians: `0.8934052884578705` / `2.0776045322418213` / `4.829476594924927`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `0.8934052884578705` / `2.0776045322418213` / `4.829476594924927`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.7902244627475739` / `1.1077945828437805` / `1.6319339275360107`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.9438163340091705`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.17772280424833298` / `1.0746314525604248` / `0.2594698667526245`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.16513504087924957` / `1.0628615021705627`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
