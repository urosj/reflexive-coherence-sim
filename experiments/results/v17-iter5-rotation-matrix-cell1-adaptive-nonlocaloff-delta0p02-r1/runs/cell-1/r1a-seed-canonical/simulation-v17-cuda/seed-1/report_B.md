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
- FRG1_B: `7.444460760230285`
- FRG2_B: `6.604523832255849`
- FRG_ratio_B (ratio-of-medians): `0.8871728987460817`
- FRG_ratio_B (per-step ratio median): `0.768275515696119`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `-0.11889738304996278`
- FRG_inc_delta_to_2delta: `13.689767538420238`
- frg_envelope_clean: `True`
- frg_attribution: `beta_only_attributable`
- rotation_envelope_issues: `[]`
- rotation_envelope_warnings: `[]`
- gain_stability_pass_B: `True`
- decision_gain_stability_B: `Pass`
- decision_gain_stability: `Pass`
- regime_B_base: `linear-ish`
- regime_B: `linear-ish`
- ratio_band_min_B: `0.8`
- ratio_band_max_B: `1.25`
- margin_ratio_min_B: `0.0871728987460817`
- margin_ratio_max_B: `0.36282710125391826`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.07216272236940355`
- OCR_global_B: `0.060619929926965944`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9717208182912151` / `0.9628631326744531` / `0.9593423019431986`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.022162722369403545`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.02116630133241415`
- log_detK_mean_median_ref: `-3.855344973301171`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.000114113834570162` / `0.000114113834570162`
- traceK_median_ref / froK_median_ref: `0.000228227669140324` / `0.00016138442879309878`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.000114113834570162` / `0.000114113834570162`
- lambda2_raw_q10/q50/q90 medians: `0.00011411383093218319` / `0.000114113834570162` / `0.2278323546051979`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020841198042035103` / `0.02433868162333965`
- detK_raw_q10/q50/q90 medians: `1.3023989442473294e-08` / `1.3023990330651714e-08` / `0.0519472174346447`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.0` / `0.5943355560302734`
- detK_postshift_q10/q50/q90 medians: `1.2412518231030845e-06` / `1.2412518231030845e-06` / `0.05240405909717083`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.0`
- lambda2_post_q10/q50/q90 medians: `0.0011141138966195285` / `0.0011141138966195285` / `0.22883236408233643`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.0` / `0.0`
- detK_used_floor_frac_median_ref: `0.0`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `False` / `0.005`
- detg_mean_median_ref: `68.03250122070312`
- deg_detK_frac_ref: `0.5`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0009760688117239624` / `0.015403405297547579` / `0.0026952275075018406`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.06333977729082108` / `8.151965379714966`
- conditioning_samples_ref: `200`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-cell1-adaptive-nonlocaloff-delta0p02-r1/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/report.md`
