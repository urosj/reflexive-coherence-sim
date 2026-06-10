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
- FRG1_B: `0.2770429321092346`
- FRG2_B: `0.21074680642872018`
- FRG_ratio_B (ratio-of-medians): `0.7607008950687276`
- FRG_ratio_B (per-step ratio median): `0.6156515633653115`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.14504933170341616`
- FRG_inc_delta_to_2delta: `0.4346801569760982`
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
- margin_ratio_min_B: `-0.03929910493127242`
- margin_ratio_max_B: `0.4892991049312724`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.09834652281132289`
- OCR_global_B: `0.06609472868901531`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9601904761904686` / `0.9269863994273372` / `0.9345134339123569`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.04834652281132289`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `3.327636957168579`
- log_detK_mean_median_ref: `1.201919958261971`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.64089834690094` / `1.642805576324463`
- traceK_median_ref / froK_median_ref: `3.489269733428955` / `2.5927162170410156`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `2.2581082582473755` / `1.1098965406417847`
- lambda2_raw_q10/q50/q90 medians: `0.7706016898155212` / `1.1098965406417847` / `1.6263795495033264`
- detK_mean_q10_ref / detK_mean_q90_ref: `2.5863835334777834` / `4.219679450988769`
- detK_raw_q10/q50/q90 medians: `1.0583560466766357` / `2.6508573293685913` / `6.3178558349609375`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `1.0583560466766357` / `2.6508573293685913` / `6.3178558349609375`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.7706016898155212` / `1.1098965406417847` / `1.6263795495033264`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.9309979379177094`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.1101670153439045` / `1.8607785105705261` / `0.4182571917772293`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05933408997952938` / `0.6508318185806274`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/baseline-off/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/baseline-off/simulation-v17-cuda/seed-1/report.md`
