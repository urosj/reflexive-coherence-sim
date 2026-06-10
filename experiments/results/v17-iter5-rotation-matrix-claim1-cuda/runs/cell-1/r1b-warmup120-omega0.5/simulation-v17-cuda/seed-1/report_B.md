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
- FRG1_B: `0.0477722229212242`
- FRG2_B: `0.04135835247086508`
- FRG_ratio_B (ratio-of-medians): `0.8657405902630645`
- FRG_ratio_B (per-step ratio median): `0.9426961643911593`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.07695557412809484`
- FRG_inc_delta_to_2delta: `0.05570275214971982`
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
- margin_ratio_min_B: `0.06574059026306445`
- margin_ratio_max_B: `0.3842594097369355`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.1088850757623527`
- OCR_global_B: `0.06453127801817449`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.9999999999999951` / `0.9902912621359176` / `0.9902912621359176`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `0.058885075762352704`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.019144396297633648`
- log_detK_mean_median_ref: `-3.955745228949343`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0009436696127522737` / `0.0009350504842586815`
- traceK_median_ref / froK_median_ref: `0.0018328168080188334` / `0.0013010120601393282`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0009519229060970247` / `0.0009155390725936741`
- lambda2_raw_q10/q50/q90 medians: `7.780181761063432e-07` / `0.0009155390725936741` / `0.2252264767885208`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.01888767369091511` / `0.02376257833093405`
- detK_raw_q10/q50/q90 medians: `6.05817886091195e-13` / `8.384075158573978e-07` / `0.05095496587455273`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `9.1552734375e-05` / `0.50244140625`
- detK_postshift_q10/q50/q90 medians: `6.05817886091195e-13` / `8.384075158573978e-07` / `0.05095496587455273`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.50244140625`
- lambda2_post_q10/q50/q90 medians: `7.780181761063432e-07` / `0.0009155390725936741` / `0.2252264767885208`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.50244140625` / `0.50244140625`
- detK_used_floor_frac_median_ref: `0.50244140625`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `26.743337631225586`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.0001721365042612888` / `0.0026331746485084295` / `2.8404415388649795e-05`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.05908557400107384` / `5.752481698989868`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-1/r1b-warmup120-omega0.5/simulation-v17-cuda/seed-1/report.md`
