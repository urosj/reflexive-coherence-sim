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
- FRG1_B: `1.31481257535918`
- FRG2_B: `0.42650274421776946`
- FRG_ratio_B (ratio-of-medians): `0.3243829213459821`
- FRG_ratio_B (per-step ratio median): `0.40518965203488233`
- FRG_ratio_B aggregation gap (stepwise - ratio-of-medians): `0.08080673068890021`
- FRG_inc_delta_to_2delta: `1.3094927463406996`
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
- margin_ratio_min_B: `-0.4756170786540179`
- margin_ratio_max_B: `0.9256170786540179`

#### 3) OCR (informational only)
- OCR in Suite B is informational and uses reference-branch active mask.
- OCR_active_B: `0.047788527386690254`
- OCR_global_B: `0.03790185549441874`
- active_mask_overlap rb/ref, rb2/ref, rb2/rb (medians): `0.898148148148144` / `0.9069767441860423` / `0.9069767441860423`
- ocr_mask_source: `reference`
- ocr_mask_q: `5.0`
- informational_margin_OCR: `-0.0022114726133097493`
- FRG_noise (same-beta repeat): `None` (enabled: `False`, samples: `0`)
- FRG_noise_over_FRG1_B / FRG_noise_over_FRG2_B: `None` / `None`

#### 4) Conditioning witness (reference branch)
- op_condK_max_median_ref: `None`
- detK_mean_median_ref: `0.029731934890151024`
- log_detK_mean_median_ref: `-3.515533601030265`
- K_xx_abs_median_ref / K_yy_abs_median_ref: `0.0034657263895496726` / `0.003467581234872341`
- traceK_median_ref / froK_median_ref: `0.0069277838338166475` / `0.004898682935163379`
- lambda1_raw_median_ref / lambda2_raw_median_ref: `0.0035062719834968448` / `0.003427696065045893`
- lambda2_raw_q10/q50/q90 medians: `6.3696038523630705e-06` / `0.003427696065045893` / `0.261562705039978`
- detK_mean_q10_ref / detK_mean_q90_ref: `0.02614133358001709` / `0.03502810746431351`
- detK_raw_q10/q50/q90 medians: `4.066997606744227e-11` / `1.1882273156516021e-05` / `0.07343283668160439`
- detK_raw_neg_frac_median_ref / detK_raw_abs_lt_floor_frac_median_ref: `0.000579833984375` / `0.4466552734375`
- detK_postshift_q10/q50/q90 medians: `4.066997606744227e-11` / `1.1882273156516021e-05` / `0.07343283668160439`
- detK_postshift_abs_lt_floor_frac_median_ref: `0.4466552734375`
- lambda2_post_q10/q50/q90 medians: `6.3696038523630705e-06` / `0.003427696065045893` / `0.261562705039978`
- detK_clamp_hit_frac_median_ref / detK_reg_floor_frac_median_ref: `0.4466552734375` / `0.4466552734375`
- detK_used_floor_frac_median_ref: `0.4466552734375`
- eig_shift_mean_median_ref / eig_shift_max_median_ref: `0.0` / `0.0`
- detK_floor_value / pin_threshold: `1e-06` / `1.0000009999999998e-06`
- detK_floor_pinned_q10 / detK_floor_pinned_frac: `True` / `1.0`
- detg_mean_median_ref: `29.74860668182373`
- deg_detK_frac_ref: `1.0`
- deg_detg_frac_ref: `0.0`
- T_rb_rms_median_ref / T_grad_rms_median_ref / T_id_rms_median_ref: `0.002649824833497405` / `0.06370477005839348` / `0.0002887726732296869`
- rb_vs_grad_median_ref / T_rb_cv_median_ref: `0.035737890750169754` / `3.78531014919281`
- conditioning_samples_ref: `120`

#### 5) Interpretation
- Normalized FRG expectation under linear-ish local gain: `FRG_ratio_B ~= 1`.
- Ratios below band suggest concavity; above band suggest superlinear/kink-like response.
- Regime refinement:
  - `clamp-dominated concavity`: low ratio with high detK floor usage.
  - `transport-dominated concavity`: low ratio with near-zero detK floor usage.
  - `mixed-source concavity`: low ratio with intermediate floor usage.

#### 6) Linked TierB artifacts
- tierB scores: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/scores.json`
- tierB report: `outputs/v17-iter5-rotation-matrix-claim1-cuda/runs/cell-4/r1a-seed-stronger/simulation-v17-cuda/seed-1/report.md`
