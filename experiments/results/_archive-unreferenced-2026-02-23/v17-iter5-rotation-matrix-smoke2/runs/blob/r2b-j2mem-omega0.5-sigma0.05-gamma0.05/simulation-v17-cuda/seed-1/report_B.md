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
- FRG1_B: `0.5966292327076792`
- FRG2_B: `0.3386143921444347`
- FRG_ratio_B (ratio-of-medians): `0.5675457613887528`
- FRG_ratio_B (per-step ratio median): `0.5357882039058495`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.03175755748290332`
- FRG_inc_delta_to_2delta: `0.5138548569862336`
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
- margin_ratio_min_B: `-0.23245423861124725`
- margin_ratio_max_B: `0.6824542386112472`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `4.088994167752285`
- OCR_global_B: `1.9938260113573998`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.7936366339577621` / `0.7936366339577621` / `0.8915343915343752`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `4.038994167752286`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `3.212223768234253`
- log_detK_mean_median_ref: `1.1658793564741168`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `1.5654353499412537` / `1.5202604532241821`
- traceK_median_ref / froK_median_ref: `3.201433300971985` / `2.3337149620056152`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `1.9596830606460571` / `1.1945794820785522`
- lambda2_raw_q10/q50/q90 medians: `0.8238538503646851` / `1.1945794820785522` / `1.803968369960785`
- detK_mean_q10_ref / detK_mean_q90_ref: `2.0615126132965087` / `4.635434532165528`
- detK_raw_q10/q50/q90 medians: `0.8746994435787201` / `2.4012588262557983` / `6.585503816604614`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.0`
- detK_postshift_q10/q50/q90 medians: `0.8746994435787201` / `2.4012588262557983` / `6.585503816604614`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.8238538503646851` / `1.1945794820785522` / `1.803968369960785`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.0`
- detg_mean_median_ref: `0.9406115412712097`
- deg_detK_frac_ref: `0.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `1.152285099029541` / `0.626992791891098` / `0.11300376057624817`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `1.8349316120147705` / `1.072052240371704`
- conditioning_samples_ref: `12`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-smoke2/runs/blob/r2b-j2mem-omega0.5-sigma0.05-gamma0.05/simulation-v17-cuda/seed-1/report.md`
