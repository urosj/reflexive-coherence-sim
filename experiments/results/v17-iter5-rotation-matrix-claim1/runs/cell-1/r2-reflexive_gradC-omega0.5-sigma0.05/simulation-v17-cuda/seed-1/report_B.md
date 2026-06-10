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
- FRG1_B: `0.26530061866479737`
- FRG2_B: `0.1799225050393239`
- FRG_ratio_B (ratio-of-medians): `0.6781835110078451`
- FRG_ratio_B (per-step ratio median): `0.6251471363906561`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.05303637461718902`
- FRG_inc_delta_to_2delta: `0.19171560558011655`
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
- margin_ratio_min_B: `-0.12181648899215491`
- margin_ratio_max_B: `0.5718164889921549`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.0762329129581267`
- OCR_global_B: `0.068901708040401`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9806763285024107` / `0.9711538461538415` / `0.9806763285024107`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.0262329129581267`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02021568175405264`
- log_detK_mean_median_ref: `-3.901296755581543`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0015024298336356878` / `0.001504651503637433`
- traceK_median_ref / froK_median_ref: `0.0030108813662081957` / `0.002129014814272523`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0015062507009133697` / `0.0014957782696001232`
- lambda2_raw_q10/q50/q90 medians: `3.912037186637463e-06` / `0.0014957782696001232` / `0.23141983151435852`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.019107877649366854` / `0.023835373111069202`
- detK_raw_q10/q50/q90 medians: `1.5333472339063015e-11` / `2.266496721858857e-06` / `0.05488540977239609`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000213623046875` / `0.4849853515625`
- detK_postshift_q10/q50/q90 medians: `1.5333472339063015e-11` / `2.266496721858857e-06` / `0.05488540977239609`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.4849853515625`
- lambda2_post_q10/q50/q90 medians: `3.912037186637463e-06` / `0.0014957782696001232` / `0.23141983151435852`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.4849853515625` / `0.4849853515625`
- detK_used_floor_frac_median_ref: `0.4849853515625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `29.902254104614258`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.001121227105613798` / `0.017225570045411587` / `8.854672705638222e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06265818327665329` / `4.864750385284424`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
