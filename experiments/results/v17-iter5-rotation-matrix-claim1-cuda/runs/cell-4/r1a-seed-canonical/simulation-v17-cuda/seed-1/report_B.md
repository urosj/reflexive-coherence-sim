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
- FRG1_B: `1.3804278303374535`
- FRG2_B: `0.45840975836948317`
- FRG_ratio_B (ratio-of-medians): `0.3320780328350017`
- FRG_ratio_B (per-step ratio median): `0.43554412244257534`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.10346608960757364`
- FRG_inc_delta_to_2delta: `1.4118729143509154`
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
- margin_ratio_min_B: `-0.46792196716499834`
- margin_ratio_max_B: `0.9179219671649983`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.06424545427595736`
- OCR_global_B: `0.043574142710866`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.8721461187214572` / `0.898148148148144` / `0.8552036199094984`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.014245454275957359`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.029102835804224014`
- log_detK_mean_median_ref: `-3.5369258670696246`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00012870067439507693` / `0.0001286834230995737`
- traceK_median_ref / froK_median_ref: `0.0002572557714302093` / `0.00018201293278252706`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0001293038367293775` / `0.00012660105858230963`
- lambda2_raw_q10/q50/q90 medians: `6.596943421754986e-06` / `0.00012660105858230963` / `0.2634405195713043`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.026934679225087167` / `0.0374927718192339`
- detK_raw_q10/q50/q90 medians: `4.363768721371564e-11` / `1.633902790842967e-08` / `0.07478909939527512`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.00054931640625` / `0.5421142578125`
- detK_postshift_q10/q50/q90 medians: `4.363768721371564e-11` / `1.633902790842967e-08` / `0.07478909939527512`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.5421142578125`
- lambda2_post_q10/q50/q90 medians: `6.596943421754986e-06` / `0.00012660105858230963` / `0.2634405195713043`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.5421142578125` / `0.5421142578125`
- detK_used_floor_frac_median_ref: `0.5421142578125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `28.106417655944824`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0021533999824896455` / `0.0551508367061615` / `0.0036719123600050807`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.03810413368046284` / `3.7229676246643066`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-canonical/simulation-v17-cuda/seed-1/report.md`
