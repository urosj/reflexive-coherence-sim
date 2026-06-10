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
- FRG1_B: `0.1346708632357037`
- FRG2_B: `0.12449248360231982`
- FRG_ratio_B (ratio-of-medians): `0.9244203282747664`
- FRG_ratio_B (per-step ratio median): `0.8929787765680128`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.03144155170675356`
- FRG_inc_delta_to_2delta: `0.1784620318869295`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- gain_stability_pass_B: `True`
- decision_gain_stability_B: `Pass`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `0.12442032827476635`
- margin_ratio_max_B: `0.3255796717252336`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.16366990488180672`
- OCR_global_B: `0.11959786913393239`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9902912621359176` / `0.9902912621359176` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.11366990488180671`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.019360225647687912`
- log_detK_mean_median_ref: `-3.9445346424788212`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0009767647716216743` / `0.0009754306811373681`
- traceK_median_ref / froK_median_ref: `0.001960397814400494` / `0.001386210904456675`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.000980204320512712` / `0.0009709235746413469`
- lambda2_raw_q10/q50/q90 medians: `6.744430720573291e-07` / `0.0009709235746413469` / `0.2243940681219101`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.018940548039972784` / `0.021407826244831087`
- detK_raw_q10/q50/q90 medians: `4.552564786741362e-13` / `9.60896159085678e-07` / `0.05053430423140526`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00018310546875` / `0.500732421875`
- detK_postshift_q10/q50/q90 medians: `4.552564786741362e-13` / `9.60896159085678e-07` / `0.05053430423140526`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.500732421875`
- lambda2_post_q10/q50/q90 medians: `6.744430720573291e-07` / `0.0009709235746413469` / `0.2243940681219101`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.500732421875` / `0.500732421875`
- detK_used_floor_frac_median_ref: `0.500732421875`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.50367832183838`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.000546107447007671` / `0.004242971073836088` / `3.2288411603076383e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.10950743034482002` / `4.144970893859863`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
