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
- FRG1_B: `4.091250110803445`
- FRG2_B: `3.220346321005506`
- FRG_ratio_B (ratio-of-medians): `0.7871301518577418`
- FRG_ratio_B (per-step ratio median): `0.595694507254741`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.19143564460300078`
- FRG_inc_delta_to_2delta: `5.553318852797102`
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
- margin_ratio_min_B: `-0.012869848142258222`
- margin_ratio_max_B: `0.4628698481422582`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.09744786257236379`
- OCR_global_B: `0.0940482309455987`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9535022354694483` / `0.9407758365413086` / `0.9381931519425961`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.04744786257236379`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02059955056756735`
- log_detK_mean_median_ref: `-3.8824860221684236`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.00010385988935013302` / `0.00010385988935013302`
- traceK_median_ref / froK_median_ref: `0.00020771977870026603` / `0.00014688347437186167`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.00010385988935013302` / `0.00010385988935013302`
- lambda2_raw_q10/q50/q90 medians: `0.00010385987116023898` / `0.00010385988935013302` / `0.2268400490283966`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020509241335093974` / `0.023436330258846283`
- detK_raw_q10/q50/q90 medians: `1.0788709925435569e-08` / `1.0788714366327667e-08` / `0.05156987905502319`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5934066772460938`
- detK_postshift_q10/q50/q90 medians: `1.2185085438431997e-06` / `1.2185085438431997e-06` / `0.05202505737543106`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011038599186576903` / `0.0011038599186576903` / `0.22784005105495453`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `67.99060821533203`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0005599672440439463` / `0.0067675483878701925` / `0.001484578475356102`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.09210948646068573` / `7.159031391143799`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r2-reflexive_gradC-omega0.5-sigma0.05/simulation-v17-cuda/seed-1/report.md`
