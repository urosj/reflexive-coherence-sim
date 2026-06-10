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
- FRG1_B: `0.5951370935556031`
- FRG2_B: `0.2175464256402156`
- FRG_ratio_B (ratio-of-medians): `0.3655400209389316`
- FRG_ratio_B (per-step ratio median): `0.39893342992561376`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.03339340898668214`
- FRG_inc_delta_to_2delta: `0.3702766973792334`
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
- margin_ratio_min_B: `-0.4344599790610684`
- margin_ratio_max_B: `0.8844599790610683`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.03733363707309347`
- OCR_global_B: `0.043128478128614374`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.961722488038273` / `0.9711538461538415` / `0.9711538461538415`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.012666362926906531`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.021271863020956516`
- log_detK_mean_median_ref: `-3.8503703693317033`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0019154392066411674` / `0.0019154702895320952`
- traceK_median_ref / froK_median_ref: `0.003839139244519174` / `0.002714681555517018`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0019195838831365108` / `0.0018991702236235142`
- lambda2_raw_q10/q50/q90 medians: `6.180187256177305e-06` / `0.0018991702236235142` / `0.23834799230098724`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.020195963233709334` / `0.02591784726828337`
- detK_raw_q10/q50/q90 medians: `3.8286169373735746e-11` / `3.6652722883445676e-06` / `0.05910353362560272`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000274658203125` / `0.46923828125`
- detK_postshift_q10/q50/q90 medians: `3.8286169373735746e-11` / `3.6652722883445676e-06` / `0.05910353362560272`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.46923828125`
- lambda2_post_q10/q50/q90 medians: `6.180187256177305e-06` / `0.0018991702236235142` / `0.23834799230098724`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.46923828125` / `0.46923828125`
- detK_used_floor_frac_median_ref: `0.46923828125`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `30.62086009979248`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0013173147453926504` / `0.03033956792205572` / `5.1519402404665016e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.04243221506476402` / `5.114699363708496`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1a-seed-canonical/simulation-v17-cuda/seed-1/report.md`
