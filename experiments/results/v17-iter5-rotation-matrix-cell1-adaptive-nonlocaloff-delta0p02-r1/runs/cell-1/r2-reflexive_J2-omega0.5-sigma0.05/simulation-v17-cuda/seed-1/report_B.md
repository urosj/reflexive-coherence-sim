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
- FRG1_B: `2.9272862196555884`
- FRG2_B: `1.0511378298284564`
- FRG_ratio_B (ratio-of-medians): `0.3590826967209819`
- FRG_ratio_B (per-step ratio median): `0.385573348031284`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.026490651310302094`
- FRG_inc_delta_to_2delta: `3.599906088367229`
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
- margin_ratio_min_B: `-0.4409173032790181`
- margin_ratio_max_B: `0.8909173032790181`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.004808893729419019`
- OCR_global_B: `0.005505084704362987`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9616881173301404` / `0.9729078868151713` / `0.9511759452217919`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.04519110627058098`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.020209521986544132`
- log_detK_mean_median_ref: `-3.9016014005687314`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `6.296510036918335e-05` / `6.296510036918335e-05`
- traceK_median_ref / froK_median_ref: `0.0001259302007383667` / `8.905171489459462e-05`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `6.296510036918335e-05` / `6.296510036918335e-05`
- lambda2_raw_q10/q50/q90 medians: `6.296509309322573e-05` / `6.296510036918335e-05` / `0.22251904755830765`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020055438205599786` / `0.021093484573066236`
- detK_raw_q10/q50/q90 medians: `3.9657899186806844e-09` / `3.965790806859104e-09` / `0.049565065652132034`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5933914184570312`
- detK_postshift_q10/q50/q90 medians: `1.1298960771455313e-06` / `1.1298960771455313e-06` / `0.05001132935285568`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0010629651369526982` / `0.0010629651369526982` / `0.22351904958486557`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.93064498901367`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `1.474976443205378e-06` / `0.00026615090609993786` / `1.3321778624231229e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.005731472745537758` / `0.9504178613424301`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_J2-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
